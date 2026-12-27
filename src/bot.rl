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

# How far the nearest khan of another warlord is, less for those who have lost cards.
fun nearest_prey(Table t, Int player, Int region) -> Int:
    let best = 99
    let i = 0
    while i != t.players:
        if i != player and t.warlords[i].playing:
            let far = (DISTANCES.steps[(region * REGIONS) + t.discs[i * EACH].region] * 10) - (5 * (KHAN_CARDS - khan_cards(t, i)))
            best = at_most(best, far)
        i = i + 1
    return best

fun enemies_beside(Table t, Int player, Int region) -> Int:
    let count = 0
    let i = 0
    let many = near_count(region)
    while i != many:
        let at = near(region, i)
        if t.holder[at] != player:
            count = count + t.standing[at]
        i = i + 1
    return count

# All values are in hundredths. `peace` is 0 for a warlord who seeks fights, and higher for one who avoids them.
# How good it is for a disc of a player to stand in a region.
fun pull(Table t, Int player, Bool khan, Int here, Int region, Int peace) -> Int:
    let value = 35 * at_most(count_in(t, region), 3)
    let mates = 0
    if t.holder[region] == player:
        mates = units_in(t, region)
    if khan:
        return value + (90 * at_most(mates, 2)) - (50 * enemies_beside(t, player, region))
    if region == here:
        mates = mates - 1
    if peace == 0:
        value = value - ((nearest_prey(t, player, region) * (20 + (5 * t.round))) / 10)
    else:
        value = value - (30 * enemies_beside(t, player, region))
    if mates < 1 and t.discs[khan_disc(t, player)].region == region:
        value = value + 160
    return value

fun worth_of_move(Table t, Int disc, Int to, Int hard, Int peace) -> Int:
    let here = t.discs[disc].region + 0
    let owner = t.discs[disc].owner + 0
    return pull(t, owner, is_khan(disc), here, to, peace) - pull(t, owner, is_khan(disc), here, here, peace) - (70 * hard)

# How much silver a player still needs to pay the horde
fun lacks(Table t, Int player) -> Int:
    return pay_of(t, player) - t.warlords[player].silver

fun worth_of_fight(Table t, Int code, Int number, Int disc, Int foe, Int peace) -> Int:
    let edge = (CARDS.strength[t.discs[disc].kind] + number - defence_of(t, foe)) * 100
    if code != SHOOT:
        edge = edge - 80
    # The chance to win, in hundredths, more or less
    let chance = 50 + (edge / 5)
    if chance > 95:
        chance = 95
    if chance < 4:
        chance = 4
    let prize = 150 + (60 * CARDS.price[t.discs[foe].kind])
    if lacks(t, t.discs[disc].owner) > 0:
        prize = prize + (55 * LOOT)
    if is_khan(foe):
        prize = 400 + (250 * (KHAN_CARDS - khan_cards(t, t.discs[foe].owner)))
    else if t.discs[foe].region == t.discs[khan_disc(t, t.discs[foe].owner)].region:
        prize = prize + 100
    if is_khan(disc):
        prize = (prize * 3) / 4
    if peace != 0:
        prize = prize / 2
    return (prize * chance) / 100

fun best_foe(Table t, Int code, Int number, Int disc, Int far, Int peace) -> Int:
    let best = -1
    let most = 0
    let foe = 0
    while foe != DISCS:
        if is_shown(t, foe) and t.discs[foe].owner != t.discs[disc].owner:
            if within(t.discs[disc].region, t.discs[foe].region, far):
                if can_be_attacked(t, t.discs[disc].owner, foe):
                    let value = worth_of_fight(t, code, number, disc, foe, peace)
                    if best == -1 or value > most:
                        best = foe + 0
                        most = value
        foe = foe + 1
    return best

# What the best move or fight of a disc is worth
fun worth_of_disc(Table t, Int kind, Int code, Int number, Int disc, Int peace) -> Int:
    let most = -900
    let power = number + 0
    let far = 1
    if kind == JEBE:
        far = 2
    if code == MOVE:
        let reach = reach_of(t, t.discs[disc].region, t.discs[disc].owner, number, goes_through(kind))
        let i = 0
        while i != REGIONS:
            if reach.hard[i] != 9 and i != t.discs[disc].region:
                let hard = reach.hard[i] + 0
                if kind == SUBE_ETEI or kind == QUDUQA or kind == OYIRAT_GUIDES:
                    hard = 0
                let value = worth_of_move(t, disc, i, hard, peace)
                if value > most:
                    most = value
            i = i + 1
        power = 0
        if kind != MUQALI:
            return most
    let foe = best_foe(t, code, power, disc, far, peace)
    if foe != -1:
        let value = worth_of_fight(t, code, power, disc, foe, peace)
        if value > most:
            most = value
    return most

fun deck_worth(Table t, Int player, Int value) -> Int:
    if cards_of(t, player) > 16:
        return (value * 2) / 5
    return value

# How many enemies stand beside the discs of a player, where that is worst
fun worst_region(Table t, Int player) -> Int:
    let best = -1
    let most = -1
    let i = 0
    while i != REGIONS:
        if t.holder[i] == player:
            let count = enemies_beside(t, player, i)
            if count > most:
                most = count
                best = i + 0
        i = i + 1
    return best

fun tired_cards(Table t, Int player) -> Int:
    let count = 0
    let i = TROOPS + 0
    while i != COPIES:
        if kind_of(i) == EXHAUSTION and (t.place[i].value == spot_of(player, DISCARD) or t.place[i].value == spot_of(player, HAND)):
            count = count + 1
        i = i + 1
    return count

# The value of an action of a card in hand, or -1000 if it can't be played.
fun worth_of_play(Table t, Int slot, Int choice, Int peace) -> Int:
    if !can_play(t, slot, choice):
        return -1000
    let me = t.turn + 0
    let kind = kind_of(t.warlords[me].hand[slot].value)
    let code = code_of(kind, choice)
    let number = number_of(t, me, kind, choice)
    let silver = t.warlords[me].silver + 0
    let short = lacks(t, me)
    # Silver for the horde comes first
    if short > 0 and code == PILLAGE:
        return 480 + (60 * number)
    if short > 0 and code == GAIN:
        return 150 + (100 * number)
    if code == BUY and short > -2:
        return 20
    if code == BUY and silver >= 2 and cards_of(t, me) > 5:
        return 60
    if code == GAIN:
        return (660 * number) / (6 + silver)
    if code == REST:
        return 5 + (110 * at_most(number, tired_cards(t, me)))
    if code == BUY:
        if silver >= 2:
            return deck_worth(t, me, 190 + (30 * number))
        return deck_worth(t, me, 30 + (30 * number))
    if code == RECRUIT:
        return deck_worth(t, me, 130 + (35 * (CARDS.strength[kind] + number - 4)))
    if code == TAKE:
        return deck_worth(t, me, 240)
    if code == PILLAGE:
        return (640 * number) / (4 + silver)
    if code == RECALL:
        return 170
    if code == WARN or code == TIRE:
        return 160
    if code == SORT:
        return 40
    if code == BRIBE:
        return 300
    if code == TOGETHER:
        return 90 - (3 * peace) / 10
    if code == GUARD or code == PEACE:
        return 45 * enemies_beside(t, me, worst_region(t, me))
    let most = -900
    let i = me * EACH
    let end = i + EACH
    if !is_general(kind):
        i = disc_of(me, kind)
        end = i + 1
    while i != end:
        if can_act(t, me, kind, code, number, i):
            let value = worth_of_disc(t, kind, code, number, i, peace)
            if value > most:
                most = value
        i = i + 1
    if is_order(kind, choice) and (kind == MUQALI or kind == QUDUQA or kind == JURCHEDEI):
        most = (most * 7) / 5
    if is_order(kind, choice) and kind == QUYILDAR:
        most = most - 80
    return most

fun best_worth(Table t, Int slot, Int peace) -> Int:
    let most = -1000
    let choice = 0
    while choice != 4:
        let value = worth_of_play(t, slot, choice, peace)
        if value > most:
            most = value
        choice = choice + 1
    return most

# The marked region that is best for a khan or for working there.
fun best_spot(Table t, Int player, Bool khan, Int peace) -> Int:
    let best = -1
    let most = 0
    let i = 0
    while i != REGIONS:
        if t.spots[i]:
            let value = pull(t, player, khan, -1, i, peace)
            if best == -1 or value > most:
                best = i + 0
                most = value
        i = i + 1
    return best

# The marked disc that costs most, or with `cheap` the cheapest card that was looked at
fun dearest_looked(Table t, Bool cheap) -> Int:
    let best = -1
    let i = 0
    while i != 4:
        if t.looked[i].value != -1:
            if best == -1:
                best = i + 0
            else if (strength_of(t.looked[i].value) < strength_of(t.looked[best].value)) == cheap:
                best = i + 0
        i = i + 1
    return best

fun choose(Game g, Int player, Int luck, Int peace) -> AnyGameAction:
    let any : AnyGameAction
    ref t = g.t
    let i = 0
    if can g.end_turn():
        let play : GamePlayCard
        let most = 0
        let found = false
        while i != 16:
            let value = worth_of_play(t, i / 4, i % 4, peace)
            if value > most:
                most = value
                found = true
                play.card.value = i / 4
                play.choice.value = i % 4
            i = i + 1
        if found:
            any = play
            return any
        let end : GameEndTurn
        any = end
        return any
    if can g.buy_nothing():
        let buy : GameBuyCard
        let most = -1
        while i != 4:
            if can_buy(t, i):
                let value = CARDS.price[kind_of(t.looked[i].value)] * 2
                if is_general(kind_of(t.looked[i].value)):
                    value = value + 1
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
    if can g.keep_no_more():
        # The dearest cards, as long as the horde can still be paid
        let keeps : GameKeepCard
        let most = -1
        i = PLAYERS + 0
        while i != KINDS:
            if can_keep(t, i) and CARDS.price[i] > most and t.warlords[player].silver - KEEP > pay_of(t, player):
                most = CARDS.price[i] + 0
                keeps.kind.value = i
            i = i + 1
        if most != -1:
            any = keeps
            return any
        let no_more : GameKeepNoMore
        any = no_more
        return any
    if can g.scout_nowhere():
        let nowhere : GameScoutNowhere
        any = nowhere
        return any
    if looked_count(t) != 0:
        let discard : GameDiscardCard
        discard.which.value = dearest_looked(t, false)
        if can g.discard_card(discard.which):
            any = discard
            return any
        let back : GamePutBack
        back.which.value = dearest_looked(t, true)
        any = back
        return any
    if t.card == -1:
        # Commits a high bid that would do little on the board.
        let commit : GameCommit
        t.turn = player + 0
        let most = -9999
        while i != 4:
            if t.warlords[player].hand[i].value != -1:
                let value = (CARDS.bid[kind_of(t.warlords[player].hand[i].value)] * 30) - best_worth(t, i, peace)
                if value > most:
                    most = value
                    commit.card.value = i + 0
            i = i + 1
        any = commit
        return any
    let retreat : GameRetreatTo
    let region = best_spot(t, player, true, peace)
    if region != -1:
        retreat.to.value = region
        if can g.retreat_to(retreat.to):
            any = retreat
            return any
        let pick : GamePickRegion
        if t.act_code == GUARD:
            region = worst_region(t, player)
        pick.at.value = region
        if can g.pick_region(pick.at):
            any = pick
            return any
    let warlord : GamePickWarlord
    while i != PLAYERS:
        if t.seats[i]:
            warlord.other.value = i + 0
            if can g.pick_warlord(warlord.other):
                any = warlord
                return any
        i = i + 1
    # Which disc: the one that can do most. For Bo'orchu and Senggum, the dearest.
    let best = -1
    let most = -9999
    i = 0
    while i != DISCS:
        if t.targets[i] or (t.act_code == BRIBE and t.foes[i]):
            let value = CARDS.price[t.discs[i].kind] + 0
            if needs_disc(t.act_code):
                value = worth_of_disc(t, t.kind, t.act_code, t.number, i, peace)
            if value > most:
                best = i + 0
                most = value
        i = i + 1
    if best != -1:
        let stop : GameStop
        if t.optional and most <= 0 and can g.stop():
            any = stop
            return any
        let use : GameUseDisc
        let recall : GameRecallUnit
        if t.discs[best].owner == player:
            use.disc.value = best % EACH
            recall.disc.value = best % EACH
        if can g.use_disc(use.disc):
            any = use
            return any
        if can g.recall_unit(recall.disc):
            any = recall
            return any
        let bribe : GameBuyOff
        bribe.disc.value = best
        any = bribe
        return any
    # Where to, or whom
    let to : GameMoveTo
    most = -9999
    if t.act_code == MOVE or t.act_code == TOGETHER:
        let reach = reach_of(t, t.discs[t.disc].region, player, t.number, t.through)
        i = 0
        while i != REGIONS:
            if t.spots[i]:
                let hard = reach.hard[i] + 0
                if t.guided:
                    hard = 0
                let value = worth_of_move(t, t.disc, i, hard, peace) + ((luck / (i + 1)) % 40)
                if value > most:
                    most = value
                    to.to.value = i + 0
            i = i + 1
    let attack : GameAttack
    let power = t.number + 0
    if t.act_code == MOVE:
        power = 0
    let foe = -1
    if t.act_code != TOGETHER:
        foe = best_foe(t, t.act_code, power, t.disc, t.far, peace)
    if foe != -1:
        attack.foe.value = foe
        if can g.attack(attack.foe):
            if worth_of_fight(t, t.act_code, power, t.disc, foe, peace) > most:
                any = attack
                return any
    any = to
    return any

# Buys and recruits, goes for the khans of others and attacks what it can beat.
fun bot_warlord(Game g, Int player, Int luck) -> AnyGameAction:
    return choose(g, player, luck, 0)

# Gathers people and silver, and keeps away from others. It fights when nothing else is better.
fun bot_gatherer(Game g, Int player, Int luck) -> AnyGameAction:
    return choose(g, player, luck, 200)
