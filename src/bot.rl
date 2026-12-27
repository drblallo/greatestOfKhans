import game

# How far regions of the steppe are from each other, or 9.
cls Distances:
    Int[3364] steps

fun make_distances() -> Distances:
    let d : Distances
    let from = 0
    while from != REGIONS:
        let i = 0
        while i != REGIONS:
            d.steps[(from * REGIONS) + i] = 9
            i = i + 1
        d.steps[(from * REGIONS) + from] = 0
        let far = 0
        while far != 8:
            i = 0
            while i != REGIONS:
                if d.steps[(from * REGIONS) + i] == far:
                    let to = 0
                    while to != REGIONS:
                        if d.steps[(from * REGIONS) + to] == 9 and are_neighbours(i, to) and realm_of(to) == STEPPE:
                            d.steps[(from * REGIONS) + to] = far + 1
                        to = to + 1
                i = i + 1
            far = far + 1
        from = from + 1
    return d

const DISTANCES = make_distances()

fun at_most(Int a, Int b) -> Int:
    if a < b:
        return a + 0
    return b + 0

fun nearest_enemy(Table t, Int player, Int region) -> Int:
    let best = 9
    let i = 0
    while i != ARMIES:
        if t.armies[i].owner != NOBODY and t.armies[i].owner != player:
            best = at_most(best, DISTANCES.steps[(region * REGIONS) + t.armies[i].region])
        i = i + 1
    return best

fun enemies_beside(Table t, Int player, Int region) -> Int:
    let count = 0
    let i = 0
    while i != ARMIES:
        if t.armies[i].owner != NOBODY and t.armies[i].owner != player and are_neighbours(region, t.armies[i].region):
            count = count + 1
        i = i + 1
    return count

# All values are in hundredths. `peace` is 0 for a warlord who seeks fights, and higher for one who avoids them.
fun worth_of_move(Table t, Int army, Int to, Int hard, Int peace) -> Int:
    let player = t.armies[army].owner + 0
    let here = t.armies[army].region + 0
    let value = 50 * (at_most(count_in(t, to), 3) - at_most(count_in(t, here), 3))
    value = value - (90 * hard)
    let closer = (nearest_enemy(t, player, here) - nearest_enemy(t, player, to)) * (15 + (t.round * 5))
    let beside = 30 * enemies_beside(t, player, to)
    if t.armies[army].hurt:
        return value - ((closer * 3) / 2) - (beside * 2)
    if CARDS.kind[army] == KHAN or peace != 0:
        return value - ((closer * 3) / 10) - beside
    return value + closer + beside

fun worth_of_fight(Table t, Int kind, Int code, Int number, Int army, Int foe, Int peace) -> Int:
    let edge = CARDS.strength[kind] + number - CARDS.strength[foe]
    if is_unit(kind) and CARDS.origin[kind] == origin_of(army):
        edge = edge + 1
    let ground = ground_of(t.armies[foe].region)
    if ground == MOUNTAIN or ground == FOREST:
        edge = edge - 1
    if foe == MUQALI or foe == QA_ATAI:
        edge = edge - 2
    let value = (edge * 100) + 20 - peace
    if t.armies[foe].hurt:
        value = value + 180
    if code == SHOOT:
        value = value + 120
    if CARDS.kind[foe] == KHAN:
        value = value + 100 + (120 * (STANDARDS - t.warlords[t.armies[foe].owner].standards))
    return value

fun best_foe(Table t, Int kind, Int code, Int number, Int army, Int peace) -> Int:
    let best = -1
    let most = 0
    let foe = 0
    while foe != ARMIES:
        if can_fight(t, army, foe, code, t.warlords[t.turn].silver):
            let value = worth_of_fight(t, kind, code, number, army, foe, peace)
            if best == -1 or value > most:
                best = foe + 0
                most = value
        foe = foe + 1
    return best

fun worth_of_army(Table t, Int kind, Int code, Int number, Int army, Int peace) -> Int:
    let silver = t.warlords[t.turn].silver + 0
    if code == BUY:
        let value = 30 * (number + 1)
        if silver >= 2:
            value = value + 210
        if cards_of(t, t.turn) > 16:
            value = value - 200
        return value
    if code == FORCE:
        return 130 + (40 * (CARDS.strength[kind] + number - 4))
    if code == PILLAGE:
        return (900 * number) / (5 + silver)
    if code == MOVE:
        let steps = steps_of(t, army, number)
        let reach = reach_of(t, army, steps)
        let most = -900
        let i = 0
        while i != REGIONS:
            if reach.hard[i] != 9 and i != t.armies[army].region:
                let value = worth_of_move(t, army, i, reach.hard[i], peace)
                if value > most:
                    most = value
            i = i + 1
        return most
    let foe = best_foe(t, kind, code, number, army, peace)
    if foe == -1:
        return -900
    return worth_of_fight(t, kind, code, number, army, foe, peace)

fun best_army(Table t, Int kind, Int code, Int number, Int peace) -> Int:
    let best = -1
    let most = 0
    let army = 0
    while army != ARMIES:
        if can_use(t, t.turn, kind, code, number, army):
            let value = worth_of_army(t, kind, code, number, army, peace)
            if best == -1 or value > most:
                best = army + 0
                most = value
        army = army + 1
    return best

fun tired_cards(Table t, Int player) -> Int:
    let count = 0
    let i = 0
    while i != COPIES:
        if kind_of(i) == EXHAUSTION and (t.place[i].value == spot_of(player, DISCARD) or t.place[i].value == spot_of(player, HAND)):
            count = count + 1
        i = i + 1
    return count

fun hurt_army(Table t, Int player) -> Int:
    let i = 0
    while i != ARMIES:
        if t.armies[i].owner == player and t.armies[i].hurt:
            return i
        i = i + 1
    return -1

# The value of an action of a card in hand, or -1000 if it can't be played.
fun worth_of_play(Table t, Int slot, Int choice, Int peace) -> Int:
    if !can_play(t, slot, choice):
        return -1000
    let kind = kind_of(t.warlords[t.turn].hand[slot].value)
    let code = action_in_hand(t, t.turn, kind, choice)
    let number = number_in_hand(kind, choice)
    if code == GAIN:
        return (880 * number) / (8 + t.warlords[t.turn].silver)
    if code == REST:
        if kind != EXHAUSTION and hurt_army(t, t.turn) != -1:
            return 260
        return 10 + (110 * at_most(number, tired_cards(t, t.turn)))
    if kind == EXHAUSTION:
        return worth_of_army(t, kind, code, number, BARCHUQ, peace)
    return worth_of_army(t, kind, code, number, best_army(t, kind, code, number, peace), peace)

fun best_worth(Table t, Int slot, Int peace) -> Int:
    let most = -1000
    let choice = 0
    while choice != 4:
        let value = worth_of_play(t, slot, choice, peace)
        if value > most:
            most = value
        choice = choice + 1
    return most

# The marked region farthest from enemies.
fun safest_spot(Table t, Int player) -> Int:
    let best = -1
    let i = 0
    while i != REGIONS:
        if t.spots[i]:
            if best == -1:
                best = i + 0
            else if nearest_enemy(t, player, i) > nearest_enemy(t, player, best):
                best = i + 0
        i = i + 1
    return best

fun choose(Game g, Int player, Int luck, Int peace) -> AnyGameAction:
    let any : AnyGameAction
    ref t = g.t
    let commit : GameCommit
    let play : GamePlayCard
    let slot = 0
    if can g.end_turn():
        let most = 0
        let found = false
        while slot != 4:
            let choice = 0
            while choice != 4:
                let value = worth_of_play(t, slot, choice, peace)
                if value > most:
                    most = value
                    found = true
                    play.card.value = slot + 0
                    play.choice.value = choice + 0
                choice = choice + 1
            slot = slot + 1
        if found:
            any = play
            return any
        let end : GameEndTurn
        any = end
        return any
    if can g.buy_nothing():
        let buy : GameBuyCard
        let most = -1
        let i = 0
        while i != 4:
            if can_buy(t, i):
                let kind = kind_of(t.looked[i].value)
                let value = CARDS.price[kind] * 2
                if kind < ARMIES:
                    value = value + 3
                if value > most:
                    most = value
                    buy.which.value = i + 0
            i = i + 1
        if most != -1:
            any = buy
            return any
        let nothing : GameBuyNothing
        any = nothing
        return any
    if can g.heal_nobody():
        let heal : GameHeal
        heal.army.value = hurt_army(t, player)
        any = heal
        return any
    if can g.keep_general():
        let keep : GameKeepGeneral
        any = keep
        return any
    if can g.pay_them():
        let pay : GamePayThem
        any = pay
        return any
    if can g.hold_back():
        let charge : GameCharge
        if t.foe < PLAYERS:
            if t.warlords[t.armies[t.foe].owner].standards == 1:
                any = charge
                return any
        let hold : GameHoldBack
        any = hold
        return any
    if can g.khan_stays():
        let leave : GameKhanLeaves
        leave.to.value = safest_spot(t, player)
        if t.warlords[player].standards == 1:
            any = leave
            return any
        let stays : GameKhanStays
        any = stays
        return any
    if can g.stay():
        let ride : GameRideOn
        ride.to.value = safest_spot(t, player)
        if t.armies[JEBE].hurt:
            any = ride
            return any
        let stay : GameStay
        any = stay
        return any
    if can g.scout_nowhere():
        let nowhere : GameScoutNowhere
        any = nowhere
        return any
    let use : GameUseArmy
    let army = 0
    if t.card != -1 and must_choose_army(t):
        army = best_army(t, t.kind, t.act_code, t.number, peace)
        if army != -1:
            use.army.value = army
            if can g.use_army(use.army):
                any = use
                return any
    let to : GameMoveTo
    if t.act_code == MOVE and t.army != -1:
        let reach = reach_of(t, t.army, steps_of(t, t.army, t.number))
        let most = -9999
        let i = 0
        while i != REGIONS:
            if t.spots[i] and reach.hard[i] != 9:
                let value = worth_of_move(t, t.army, i, reach.hard[i], peace) + ((luck / (i + 1)) % 40)
                if value > most:
                    most = value
                    to.to.value = i + 0
            i = i + 1
        if can g.move_to(to.to):
            any = to
            return any
    let back : GameRetreatTo
    let safe = safest_spot(t, player)
    if safe != -1:
        back.to.value = safe
        if can g.retreat_to(back.to):
            any = back
            return any
    let attack : GameAttack
    if t.army != -1:
        let foe = best_foe(t, t.kind, t.act_code, t.number, t.army, peace)
        if foe != -1:
            attack.foe.value = foe
            if can g.attack(attack.foe):
                any = attack
                return any
    if can g.stop_attacking():
        let stop : GameStopAttacking
        any = stop
        return any
    # Commits a high bid that would do little on the board.
    t.turn = player + 0
    let most = -9999
    slot = 0
    while slot != 4:
        if t.warlords[player].hand[slot].value != -1:
            let value = (CARDS.bid[kind_of(t.warlords[player].hand[slot].value)] * 30) - best_worth(t, slot, peace)
            if value > most:
                most = value
                commit.card.value = slot + 0
        slot = slot + 1
    any = commit
    return any

# Buys and forces people to join, and attacks when it looks good. Weak generals and khans short of standards draw it.
fun bot_warlord(Game g, Int player, Int luck) -> AnyGameAction:
    return choose(g, player, luck, 0)

# Gathers people and silver, and keeps away from other warlords. It only fights when it is much stronger.
fun bot_gatherer(Game g, Int player, Int luck) -> AnyGameAction:
    return choose(g, player, luck, 200)
