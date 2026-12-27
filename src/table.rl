import bounded_arg
import collections.vector
import hidden
import cards

# Everything on the table, and what the rules do to it. src/game.rl asks the players.
const PLAYERS = 4
const STANDARDS = 3
const FIRST_ASSEMBLY = 9

# Where a card can be: in the pile of a region (0 to 57), or here. Each player has four places of their own from PILE on.
const GONE = 58
const BOX = 59
const PLAYED = 60
const LOOKED = 61
const PILE = 64
const HAND = 65
const DISCARD = 66

const NOBODY = -1

using ArmyId = BInt<0, 29>
using Slot = BInt<0, 4>

# What happened, for the texts on the screen.
const NEWS_ROUND = 1
const NEWS_BIDS = 2
const NEWS_MOVE = 3
const NEWS_FIGHT_WON = 4
const NEWS_FIGHT_LOST = 5
const NEWS_CAUGHT = 6
const NEWS_KEPT = 7
const NEWS_BOUGHT = 8
const NEWS_FORCED = 9
const NEWS_RESISTED = 10
const NEWS_PILLAGED = 11
const NEWS_RESTED = 12
const NEWS_GAINED = 13
const NEWS_OUT = 14
const NEWS_ASSEMBLY = 15
const NEWS_WINNER = 16
const NEWS_HURT = 17
const NEWS_STANDARD = 18
const NEWS_PAID_OFF = 19

cls News:
    Int what
    # Which people it is about, or -1.
    Int people
    # Kinds of cards, regions or numbers, as the text needs them.
    Int a
    Int b
    Int c
    Int d

# The last fight, for the screen. Cards are kinds, or -1.
cls Duel:
    Int people
    Int army
    Int played
    Int turned
    Int power
    Int foe_people
    Int foe
    Int foe_turned
    Int guard
    Bool forced

cls Army:
    # Which army this is, and the people of the warlord who has it, for the screen.
    Int id
    Int people
    Int owner
    Int region
    Bool hurt
    Bool fought

cls Warlord:
    # Mongols, Kereyit, Naiman or Merkit, 0 to 3. It is also the number of the khan's army.
    Int people
    Bool playing
    Int silver
    Int standards
    # The bid of this round, once everybody has chosen. -1 before that, and after the warlord's turn.
    Int bid
    Bool done
    HiddenInformation<Int>[4] hand
    HiddenInformation<Int> committed
    # A card this player looked at, with Fishermen for example, and where.
    HiddenInformation<Int> peeked
    Int peeked_at

cls Table:
    Int players
    Int round
    Hidden<Int> seed
    # For each copy of a card, where it is, and its order there. The lowest is on top.
    Hidden<Int>[160] place
    Hidden<Int>[160] order
    Army[29] armies
    Warlord[4] warlords
    News[20] news
    Duel duel
    Bool over
    Int winner

    # The turn: whose it is, who has to answer now, the card, its action, and the army that acts.
    Int turn
    Int acting
    Int card
    Int kind
    Int act_code
    Int number
    Int army
    Int foe
    Int attacks
    Bool turn_over
    Bool scouting
    Bool forge
    Bool again
    Bool fighting
    Bool charged
    Bool won
    Bool bo_orchu_used
    Bool ho_elun_used
    Bool barchuq_used
    HiddenInformation<Int>[4] looked
    Bool[58] spots
    Bool[29] targets

# ---- luck. The seed changes only by moves of the game, so a match can be played again.

fun mix(Table t, Int luck):
    t.seed.value = ((t.seed.value * 257) + luck + 1) % 2147483648

fun random(Table t, Int n) -> Int:
    t.seed.value = ((t.seed.value * 1103515245) + 12345) % 2147483648
    return (t.seed.value / 65536) % n

# ---- cards and piles

fun spot_of(Int player, Int what) -> Int:
    return what + (player * 4)

fun kind_of(Int card) -> Int:
    return CARDS.copy[card] + 0

fun count_in(Table t, Int place) -> Int:
    let count = 0
    let i = 0
    while i != COPIES:
        if t.place[i].value == place:
            count = count + 1
        i = i + 1
    return count

# The card on top of a pile, or -1.
fun top_of(Table t, Int place) -> Int:
    let best = -1
    let i = 0
    while i != COPIES:
        if t.place[i].value == place:
            if best == -1 or t.order[i].value < t.order[best].value:
                best = i + 0
        i = i + 1
    return best

fun shuffle(Table t, Int place):
    let i = 0
    while i != COPIES:
        if t.place[i].value == place:
            t.order[i].value = (random(t, 32768) * 32768) + random(t, 32768)
        i = i + 1

fun put(Table t, Int card, Int place):
    t.place[card].value = place + 0

fun put_at_bottom(Table t, Int card, Int place):
    let last = 0
    let i = 0
    while i != COPIES:
        if t.place[i].value == place and t.order[i].value > last:
            last = t.order[i].value + 0
        i = i + 1
    t.place[card].value = place + 0
    t.order[card].value = last + 1

# A card leaves its owner: shuffled into the pile where it is met, or back to the box.
fun send_home(Table t, Int card):
    let kind = kind_of(card)
    if CARDS.kind[kind] == EXHAUSTED:
        put(t, card, BOX)
    else if CARDS.kind[kind] == KHAN:
        put(t, card, GONE)
    else:
        let home = CARDS.home[kind] + 0
        put(t, card, home)
        shuffle(t, home)

# The next card of a player's pile, or -1. An empty pile is made from the discarded cards.
fun next_card(Table t, Int player) -> Int:
    let pile = spot_of(player, PILE)
    let top = top_of(t, pile)
    if top != -1:
        return top
    let discard = spot_of(player, DISCARD)
    let i = 0
    while i != COPIES:
        if t.place[i].value == discard:
            t.place[i].value = pile + 0
        i = i + 1
    shuffle(t, pile)
    return top_of(t, pile)

# Turns over the next card for a fight. It goes to the discarded cards.
fun turn_over_card(Table t, Int player) -> Int:
    let card = next_card(t, player)
    if card != -1:
        put(t, card, spot_of(player, DISCARD))
    return card

fun strength_of(Int card) -> Int:
    if card == -1:
        return 0
    return CARDS.strength[kind_of(card)] + 0

fun exhaust(Table t, Int player):
    let card = top_of(t, BOX)
    if card != -1:
        put(t, card, spot_of(player, DISCARD))

# Gives back exhaustion cards, first the discarded ones and then those in hand.
fun give_back_exhaustion(Table t, Int player, Int count) -> Int:
    let left = count + 0
    let i = 0
    while i != COPIES and left != 0:
        if t.place[i].value == spot_of(player, DISCARD) and kind_of(i) == EXHAUSTION:
            put(t, i, BOX)
            left = left - 1
        i = i + 1
    i = 0
    while i != 4 and left != 0:
        let card = t.warlords[player].hand[i].value + 0
        if card != -1:
            if kind_of(card) == EXHAUSTION:
                put(t, card, BOX)
                t.warlords[player].hand[i].value = -1
                left = left - 1
        i = i + 1
    return count - left

fun cards_of(Table t, Int player) -> Int:
    return count_in(t, spot_of(player, PILE)) + count_in(t, spot_of(player, HAND)) + count_in(t, spot_of(player, DISCARD))

fun tell(Table t, Int what, Int player, Int a, Int b, Int c, Int d):
    let i = 19
    while i != 0:
        t.news[i] = t.news[i - 1]
        i = i - 1
    let news : News
    news.what = what + 0
    news.people = NOBODY + 0
    if player != NOBODY:
        news.people = t.warlords[player].people + 0
    news.a = a + 0
    news.b = b + 0
    news.c = c + 0
    news.d = d + 0
    t.news[0] = news

# ---- armies

fun origin_of(Int army) -> Int:
    return CARDS.origin[army] + 0

fun generals_of(Table t, Int player) -> Int:
    let count = 0
    let i = PLAYERS + 0
    while i != ARMIES:
        if t.armies[i].owner == player:
            count = count + 1
        i = i + 1
    return count

fun is_free(Table t, Int region, Int player) -> Bool:
    if realm_of(region) != STEPPE:
        return false
    let i = 0
    while i != ARMIES:
        if t.armies[i].owner != NOBODY and t.armies[i].owner != player and t.armies[i].region == region:
            return false
        i = i + 1
    return true

fun is_hard(Int region) -> Bool:
    return ground_of(region) == MOUNTAIN or ground_of(region) == DESERT

fun no_spots(Table t):
    let i = 0
    while i != REGIONS:
        t.spots[i] = false
        i = i + 1

# How far this army can go: a general of the enemy beside it can slow it down.
fun steps_of(Table t, Int army, Int steps) -> Int:
    ref senggum = t.armies[SENGGUM]
    if senggum.owner != NOBODY and senggum.owner != t.armies[army].owner:
        if are_neighbours(senggum.region, t.armies[army].region):
            return steps - 1
    return steps + 0

cls Reach:
    # How many hard regions the army enters on the easiest way to each region, or 9 if it can't get there.
    Int[58] hard

fun reach_of(Table t, Int army, Int steps) -> Reach:
    let reach : Reach
    let owner = t.armies[army].owner + 0
    let i = 0
    while i != REGIONS:
        reach.hard[i] = 9
        i = i + 1
    reach.hard[t.armies[army].region] = 0
    let step = 0
    while step < steps:
        let before = reach
        i = 0
        while i != REGIONS:
            if before.hard[i] != 9:
                let to = 0
                while to != REGIONS:
                    if are_neighbours(i, to):
                        let hard = before.hard[i] + 0
                        if is_hard(to):
                            hard = hard + 1
                        if hard < reach.hard[to]:
                            if is_free(t, to, owner):
                                reach.hard[to] = hard
                    to = to + 1
            i = i + 1
        step = step + 1
    return reach

# Marks where an army can go. Returns how many regions that are.
fun mark_reach(Table t, Int army, Int steps) -> Int:
    no_spots(t)
    let reach = reach_of(t, army, steps)
    let count = 0
    let i = 0
    while i != REGIONS:
        if reach.hard[i] != 9 and i != t.armies[army].region:
            t.spots[i] = true
            count = count + 1
        i = i + 1
    return count

fun can_leave(Table t, Int army) -> Bool:
    let i = 0
    while i != REGIONS:
        if are_neighbours(t.armies[army].region, i):
            if is_free(t, i, t.armies[army].owner):
                return true
        i = i + 1
    return false

fun is_beside(Table t, Int army, Int other) -> Bool:
    return t.armies[other].owner != NOBODY and are_neighbours(t.armies[army].region, t.armies[other].region)

# Moves an army on its own turn, with what the land and others do to it.
fun march(Table t, Int army, Int to, Int steps, Bool guided):
    let owner = t.armies[army].owner + 0
    let reach = reach_of(t, army, steps)
    let hard = reach.hard[to] + 0
    if guided or army == SUBE_ETEI:
        hard = 0
    if t.armies[QUDUQA].owner == owner and is_beside(t, army, QUDUQA):
        hard = 0
    tell(t, NEWS_MOVE, owner, army, to, hard, 0)
    t.armies[army].region = to + 0
    while hard != 0:
        exhaust(t, owner)
        hard = hard - 1
    if t.armies[BOTOQUI].owner != NOBODY and t.armies[BOTOQUI].owner != owner and is_beside(t, army, BOTOQUI):
        exhaust(t, owner)

# ---- which cards can be played

fun price_to_attack(Table t, Int foe, Int kind) -> Int:
    let price = 0
    if foe == TERGE_EMEL:
        price = 1
    return price

fun can_fight(Table t, Int army, Int foe, Int act_code, Int silver) -> Bool:
    if t.armies[foe].owner == NOBODY or t.armies[foe].owner == t.armies[army].owner or t.armies[foe].fought:
        return false
    if foe == TERGE_EMEL and silver < 1:
        return false
    let from = t.armies[army].region + 0
    let to = t.armies[foe].region + 0
    if are_neighbours(from, to):
        return true
    if act_code == SHOOT and army == QASAR and from != to:
        let i = 0
        while i != REGIONS:
            if are_neighbours(from, i) and are_neighbours(i, to):
                return true
            i = i + 1
    return false

# Whether an army can do the action of a card.
fun can_use(Table t, Int player, Int kind, Int act_code, Int number, Int army) -> Bool:
    if t.armies[army].owner != player:
        return false
    if !is_unit(kind) and kind != army and kind != EXHAUSTION:
        return false
    if act_code == MOVE:
        return steps_of(t, army, number) > 0 and can_leave(t, army)
    if act_code == ATTACK or act_code == SHOOT:
        if t.armies[army].fought:
            return false
        let silver = t.warlords[player].silver + 0
        if kind == JURKIN and t.card == -1:
            silver = silver - 1
        let foe = 0
        while foe != ARMIES:
            if can_fight(t, army, foe, act_code, silver):
                return true
            foe = foe + 1
        return false
    return count_in(t, t.armies[army].region) != 0

fun needs_army(Int act_code) -> Bool:
    return act_code != REST and act_code != GAIN

# What an action slot of a card in hand does now. The exhaustion card has a second one while Barchuq Art Tegin can use it.
fun action_in_hand(Table t, Int player, Int kind, Int slot) -> Int:
    if kind == EXHAUSTION and slot == 1 and t.armies[BARCHUQ].owner == player and !t.barchuq_used:
        return MOVE + 0
    return action_of(kind, slot)

fun number_in_hand(Int kind, Int slot) -> Int:
    if kind == EXHAUSTION:
        return 1
    return number_of_action(kind, slot)

fun can_play(Table t, Int slot, Int action_slot) -> Bool:
    let card = t.warlords[t.turn].hand[slot].value + 0
    if card == -1:
        return false
    let kind = kind_of(card)
    let act_code = action_in_hand(t, t.turn, kind, action_slot)
    if act_code == 0:
        return false
    if kind == JURKIN and t.warlords[t.turn].silver < 1:
        return false
    if !needs_army(act_code):
        return true
    if kind == EXHAUSTION:
        return can_use(t, t.turn, kind, act_code, 1, BARCHUQ)
    let army = 0
    while army != ARMIES:
        if can_use(t, t.turn, kind, act_code, number_in_hand(kind, action_slot), army):
            return true
        army = army + 1
    return false

fun hand_size(Table t, Int player) -> Int:
    let count = 0
    let i = 0
    while i != 4:
        if t.warlords[player].hand[i].value != -1:
            count = count + 1
        i = i + 1
    return count

# ---- setup and rounds

fun set_up(Table t, Int players):
    t.players = players + 0
    t.winner = NOBODY + 0
    let i = 0
    while i != ARMIES:
        t.armies[i].owner = NOBODY + 0
        t.armies[i].id = i + 0
        i = i + 1
    t.duel.army = -1
    # Luck decides who leads which people. With three players, one people has no khan.
    let people : Int[4]
    i = 0
    while i != 4:
        people[i] = i + 0
        i = i + 1
    i = 3
    while i != 0:
        let k = random(t, i + 1)
        let other = people[i] + 0
        people[i] = people[k] + 0
        people[k] = other
        i = i - 1
    let leader : Int[4]
    i = 0
    while i != 4:
        leader[people[i]] = i + 0
        ref w = t.warlords[i]
        w.people = people[i] + 0
        w.bid = -1
        w.committed.owner = i + 0
        w.committed.value = -1
        w.peeked.owner = i + 0
        w.peeked.value = -1
        let k = 0
        while k != 4:
            w.hand[k].owner = i + 0
            w.hand[k].value = -1
            k = k + 1
        if i < players:
            w.playing = true
            w.silver = CARDS.silver[people[i]] + 0
            w.standards = STANDARDS + 0
        i = i + 1
    i = 0
    while i != COPIES:
        let start = CARDS.start[i] + 0
        let kind = kind_of(i)
        if start >= 60:
            let player = leader[start - 60] + 0
            if player < players:
                put(t, i, spot_of(player, PILE))
                if kind < ARMIES:
                    t.armies[kind].owner = player
                    t.armies[kind].people = people[player] + 0
                    t.armies[kind].region = CARDS.home[start - 60] + 0
            else if CARDS.kind[kind] == KHAN:
                put(t, i, GONE)
            else:
                put(t, i, CARDS.home[start - 60] + 0)
        else:
            put(t, i, start)
        i = i + 1
    i = 0
    while i != REGIONS:
        shuffle(t, i)
        i = i + 1
    i = 0
    while i != players:
        shuffle(t, spot_of(i, PILE))
        i = i + 1
    clear_turn(t)

fun clear_turn(Table t):
    t.card = -1
    t.kind = -1
    t.act_code = 0
    t.number = 0
    t.army = -1
    t.foe = -1
    t.fighting = false
    t.again = false
    t.scouting = false
    t.charged = false
    no_spots(t)
    let i = 0
    while i != ARMIES:
        t.targets[i] = false
        i = i + 1
    i = 0
    while i != 4:
        t.looked[i].value = -1
        t.looked[i].owner = NOBODY + 0
        i = i + 1

fun start_round(Table t):
    t.duel.army = -1
    t.round = t.round + 1
    t.bo_orchu_used = false
    t.ho_elun_used = false
    t.barchuq_used = false
    let i = 0
    while i != ARMIES:
        t.armies[i].fought = false
        i = i + 1
    i = 0
    while i != t.players:
        t.warlords[i].bid = -1
        t.warlords[i].done = false
        if t.warlords[i].playing:
            let k = 0
            while k != 4:
                let card = next_card(t, i)
                t.warlords[i].hand[k].value = card
                if card != -1:
                    put(t, card, spot_of(i, HAND))
                k = k + 1
        i = i + 1
    tell(t, NEWS_ROUND, NOBODY, t.round, 0, 0, 0)

fun commit_card(Table t, Int player, Int slot):
    t.warlords[player].committed.value = t.warlords[player].hand[slot].value + 0
    t.warlords[player].hand[slot].value = -1

# Everybody shows what they committed.
fun show_bids(Table t):
    let i = 0
    while i != t.players:
        ref w = t.warlords[i]
        if w.playing:
            let card = w.committed.value + 0
            w.bid = CARDS.bid[kind_of(card)] + 0
            put(t, card, spot_of(i, DISCARD))
        i = i + 1

# The highest bid goes first, then whoever has fewer generals, then the lower seat.
fun next_in_turn(Table t) -> Int:
    let best = -1
    let i = 0
    while i != t.players:
        if t.warlords[i].playing and !t.warlords[i].done:
            if best == -1:
                best = i + 0
            else if t.warlords[i].bid > t.warlords[best].bid:
                best = i + 0
            else if t.warlords[i].bid == t.warlords[best].bid and generals_of(t, i) < generals_of(t, best):
                best = i + 0
        i = i + 1
    return best

fun start_turn(Table t, Int player):
    t.turn = player + 0
    t.acting = player + 0
    t.attacks = 0
    t.forge = false
    t.turn_over = false
    clear_turn(t)

# What is left in hand is discarded.
fun finish_turn(Table t):
    let i = 0
    while i != 4:
        let card = t.warlords[t.turn].hand[i].value + 0
        if card != -1:
            put(t, card, spot_of(t.turn, DISCARD))
            t.warlords[t.turn].hand[i].value = -1
        i = i + 1
    t.warlords[t.turn].done = true

fun turn_goes_on(Table t) -> Bool:
    return !t.over and !t.turn_over and t.warlords[t.turn].playing and hand_size(t, t.turn) != 0

# ---- playing a card

fun start_card(Table t, Int slot, Int action_slot):
    ref w = t.warlords[t.turn]
    let card = w.hand[slot].value + 0
    let kind = kind_of(card)
    clear_turn(t)
    w.peeked.value = -1
    t.act_code = action_in_hand(t, t.turn, kind, action_slot)
    t.number = number_in_hand(kind, action_slot)
    t.kind = kind
    t.card = card
    w.hand[slot].value = -1
    put(t, card, PLAYED)
    if kind == JURKIN:
        w.silver = w.silver - 1
    if kind == SMITHS:
        t.forge = true
    t.scouting = kind == RIVER_HUNTERS
    if !needs_army(t.act_code):
        return
    if kind == EXHAUSTION:
        t.barchuq_used = true
        t.army = BARCHUQ + 0
        return
    let count = 0
    let i = 0
    while i != ARMIES:
        t.targets[i] = can_use(t, t.turn, kind, t.act_code, t.number, i)
        if t.targets[i]:
            count = count + 1
            t.army = i + 0
        i = i + 1
    if count != 1:
        t.army = -1

fun must_choose_army(Table t) -> Bool:
    return needs_army(t.act_code) and t.army == -1

fun finish_card(Table t):
    if t.card != -1:
        if t.place[t.card].value == PLAYED:
            put(t, t.card, spot_of(t.turn, DISCARD))
    let peeking = t.scouting
    clear_turn(t)
    t.acting = t.turn + 0

# ---- the location decks

fun look(Table t):
    let count = t.number + 0
    if t.army == YEDI_INAL:
        count = count + 1
    let i = 0
    while i != 4 and i < count:
        let card = top_of(t, t.armies[t.army].region)
        if card != -1:
            put(t, card, LOOKED)
        t.looked[i].value = card
        t.looked[i].owner = t.turn + 0
        i = i + 1

fun price_now(Table t, Int card) -> Int:
    let price = CARDS.price[kind_of(card)] + 0
    if t.army == HO_ELUN and !t.ho_elun_used and is_unit(kind_of(card)) and price != 0:
        price = price - 1
    return price

fun can_buy(Table t, Int slot) -> Bool:
    if t.act_code != BUY:
        return false
    if t.looked[slot].value == -1:
        return false
    return price_now(t, t.looked[slot].value) <= t.warlords[t.turn].silver

fun join(Table t, Int player, Int card, Int region, Bool hurt):
    put(t, card, spot_of(player, DISCARD))
    let kind = kind_of(card)
    if kind < ARMIES:
        t.armies[kind].owner = player + 0
        t.armies[kind].people = t.warlords[player].people + 0
        t.armies[kind].region = region + 0
        t.armies[kind].hurt = hurt
        t.armies[kind].fought = hurt

# Buys one of the cards that were looked at, or none with -1. The others go to the bottom.
fun buy(Table t, Int slot):
    let region = t.armies[t.army].region + 0
    if slot != -1:
        let card = t.looked[slot].value + 0
        let price = price_now(t, card)
        if price != CARDS.price[kind_of(card)]:
            t.ho_elun_used = true
        t.warlords[t.turn].silver = t.warlords[t.turn].silver - price
        join(t, t.turn, card, region, false)
        tell(t, NEWS_BOUGHT, t.turn, kind_of(card), region, price, 0)
    let i = 0
    while i != 4:
        if t.looked[i].value != -1 and i != slot:
            put_at_bottom(t, t.looked[i].value, region)
        t.looked[i].value = -1
        i = i + 1

fun use_forge(Table t) -> Int:
    if t.forge:
        t.forge = false
        return 2
    return 0

# Strength of the card that is played, with everything but the card turned over.
fun own_strength(Table t, Int region) -> Int:
    let power = CARDS.strength[t.kind] + t.number
    if is_unit(t.kind) and CARDS.origin[t.kind] == origin_of(t.army):
        power = power + 1
    if t.kind == QORI_SHILEMUN and t.attacks != 0:
        power = power + 2
    if t.army == KOKSE_U and ground_of(region) == MOUNTAIN:
        power = power + 1
    return power

fun force(Table t):
    let region = t.armies[t.army].region + 0
    let card = top_of(t, region)
    put(t, card, LOOKED)
    let next = top_of(t, region)
    let turned = turn_over_card(t, t.turn)
    let power = own_strength(t, region) + strength_of(turned) + use_forge(t)
    let guard = strength_of(card) + strength_of(next)
    show_duel(t, kind_of(card), NOBODY, turned, next, power, guard, true)
    if next != -1:
        put_at_bottom(t, next, region)
    if power > guard:
        join(t, t.turn, card, region, false)
        tell(t, NEWS_FORCED, t.turn, kind_of(card), region, power, guard)
    else:
        put_at_bottom(t, card, region)
        tell(t, NEWS_RESISTED, t.turn, kind_of(card), region, power, guard)
    exhaust(t, t.turn)

fun pillage(Table t):
    let region = t.armies[t.army].region + 0
    let left = t.number + 0
    while left != 0:
        let card = top_of(t, region)
        if card != -1:
            let worth = CARDS.price[kind_of(card)] + 0
            if worth < 1:
                worth = 1
            t.warlords[t.turn].silver = t.warlords[t.turn].silver + worth
            put(t, card, GONE)
            tell(t, NEWS_PILLAGED, t.turn, kind_of(card), region, worth, 0)
        left = left - 1

fun has_hurt(Table t, Int player) -> Bool:
    let any = false
    let i = 0
    while i != ARMIES:
        t.targets[i] = t.armies[i].owner == player and t.armies[i].hurt
        any = any or t.targets[i]
        i = i + 1
    return any

# Rests, and heals an army with one of the numbers if it isn't -1.
fun rest(Table t, Int healed):
    let count = t.number + 0
    if t.kind == EXHAUSTION:
        put(t, t.card, BOX)
        tell(t, NEWS_RESTED, t.turn, 1, -1, 0, 0)
        return
    if healed != -1:
        t.armies[healed].hurt = false
        count = count - 1
    let given = give_back_exhaustion(t, t.turn, count)
    tell(t, NEWS_RESTED, t.turn, given, healed, 0, 0)

fun gain(Table t):
    t.warlords[t.turn].silver = t.warlords[t.turn].silver + t.number
    tell(t, NEWS_GAINED, t.turn, t.number, 0, 0, 0)

fun peek(Table t, Int region):
    ref w = t.warlords[t.turn]
    w.peeked.value = top_of(t, region)
    w.peeked_at = region + 0

# ---- fights

fun is_attack(Table t) -> Bool:
    return t.act_code == ATTACK or t.act_code == SHOOT

fun mark_foes(Table t) -> Bool:
    let any = false
    let foe = 0
    while foe != ARMIES:
        t.targets[foe] = can_fight(t, t.army, foe, t.act_code, t.warlords[t.turn].silver)
        any = any or t.targets[foe]
        foe = foe + 1
    return any

fun start_fight(Table t, Int foe):
    t.foe = foe + 0
    t.again = false
    t.charged = false
    if foe == TERGE_EMEL:
        t.warlords[t.turn].silver = t.warlords[t.turn].silver - 1
        t.warlords[t.armies[foe].owner].silver = t.warlords[t.armies[foe].owner].silver + 1

# Qadaq holds the field while his khan escapes.
fun khan_can_leave(Table t) -> Bool:
    if t.foe != QADAQ:
        return false
    let owner = t.armies[QADAQ].owner + 0
    let khan = t.warlords[owner].people + 0
    if !is_beside(t, QADAQ, khan):
        return false
    return mark_reach(t, khan, 1) != 0

# A unit that was lost goes home, unless a general saves it.
fun lose_unit(Table t, Int player, Int card, Int army):
    if t.armies[BO_ORCHU].owner == player and !t.bo_orchu_used:
        t.bo_orchu_used = true
        put(t, card, spot_of(player, DISCARD))
    else if army == BOROQUL:
        put(t, card, spot_of(player, DISCARD))
    else:
        send_home(t, card)

fun lose_standard(Table t, Int player):
    t.warlords[player].standards = t.warlords[player].standards - 1

# Turns over the cards and compares. What the loser loses, apart from the general, is settled here.
fun kind_or_none(Int card) -> Int:
    if card == -1:
        return -1
    return kind_of(card)

fun show_duel(Table t, Int foe, Int foe_people, Int turned, Int foe_turned, Int power, Int guard, Bool forced):
    ref d = t.duel
    d.people = t.warlords[t.turn].people + 0
    d.army = t.army + 0
    d.played = t.kind + 0
    d.turned = kind_or_none(turned)
    d.power = power + 0
    d.foe_people = foe_people + 0
    d.foe = foe + 0
    d.foe_turned = kind_or_none(foe_turned)
    d.guard = guard + 0
    d.forced = forced

fun fight(Table t):
    let mine = t.turn + 0
    let other = t.armies[t.foe].owner + 0
    let region = t.armies[t.foe].region + 0
    let turned = turn_over_card(t, mine)
    let power = own_strength(t, region) + strength_of(turned) + use_forge(t)
    if t.charged:
        power = power + 3
    let first = turn_over_card(t, other)
    let second = turn_over_card(t, other)
    let best = first + 0
    if strength_of(second) > strength_of(first):
        best = second + 0
    let guard = CARDS.strength[t.foe] + strength_of(best)
    let ground = ground_of(region)
    if ground == MOUNTAIN or ground == FOREST:
        guard = guard + 1
        if t.foe == QA_ATAI:
            guard = guard + 2
    if t.foe == MUQALI:
        guard = guard + 2
    if t.foe == MEGUJIN:
        guard = guard + 1
    if t.foe == KOKSE_U and ground == MOUNTAIN:
        guard = guard + 1
    t.attacks = t.attacks + 1
    t.armies[t.army].fought = true
    t.armies[t.foe].fought = true
    t.won = power > guard
    show_duel(t, t.foe, t.warlords[other].people, turned, best, power, guard, false)
    if t.won:
        tell(t, NEWS_FIGHT_WON, mine, t.army, t.foe, power, guard)
        if best != -1:
            if is_unit(kind_of(best)):
                lose_unit(t, other, best, t.foe)
        if t.foe == YEKE_CHEREN and is_unit(t.kind):
            send_home(t, t.card)
        if t.foe == GUCHULUK:
            t.warlords[other].silver = t.warlords[other].silver + 1
    else:
        tell(t, NEWS_FIGHT_LOST, mine, t.army, t.foe, power, guard)
        if t.army == GUCHULUK:
            t.warlords[mine].silver = t.warlords[mine].silver + 1
        if t.act_code == ATTACK:
            if is_unit(t.kind):
                if t.kind != URUUT:
                    lose_unit(t, mine, t.card, t.army)
            else if CARDS.kind[t.kind] == KHAN:
                if t.warlords[mine].standards > 1:
                    lose_standard(t, mine)
                    tell(t, NEWS_STANDARD, mine, t.warlords[mine].standards, 0, 0, 0)
            else if !t.charged:
                t.armies[t.army].hurt = true
                tell(t, NEWS_HURT, mine, t.army, 0, 0, 0)
    if t.kind == STORM_CALLERS:
        let storm = turn_over_card(t, mine)
        if storm != -1:
            if CARDS.bid[kind_of(storm)] % 2 == 1:
                exhaust(t, mine)
                exhaust(t, mine)
    if t.charged:
        t.armies[QUYILDAR].owner = NOBODY + 0
        send_home(t, t.card)

# Ends a warlord's game. In a fight, the winner takes the silver and the most valuable unit. Everything else goes home.
fun end_warlord(Table t, Int player, Int taker):
    ref w = t.warlords[player]
    w.playing = false
    w.standards = 0
    w.committed.value = -1
    w.peeked.value = -1
    let i = 0
    while i != 4:
        w.hand[i].value = -1
        i = i + 1
    i = 0
    while i != ARMIES:
        if t.armies[i].owner == player:
            t.armies[i].owner = NOBODY + 0
            t.armies[i].hurt = false
        i = i + 1
    let best = -1
    if taker != NOBODY:
        t.warlords[taker].silver = t.warlords[taker].silver + w.silver
        i = 0
        while i != COPIES:
            if belongs_to(t, i, player) and is_unit(kind_of(i)):
                if best == -1:
                    best = i + 0
                else if CARDS.price[kind_of(i)] > CARDS.price[kind_of(best)]:
                    best = i + 0
            i = i + 1
        if best != -1:
            put(t, best, spot_of(taker, DISCARD))
    w.silver = 0
    i = 0
    while i != COPIES:
        if belongs_to(t, i, player):
            send_home(t, i)
        i = i + 1
    tell(t, NEWS_OUT, player, taker, 0, 0, 0)
    let left = 0
    i = 0
    while i != t.players:
        if t.warlords[i].playing:
            left = left + 1
            t.winner = i + 0
        i = i + 1
    if left == 1:
        t.over = true
        tell(t, NEWS_WINNER, t.winner, 0, 0, 0, 0)
    else:
        t.winner = NOBODY + 0

fun belongs_to(Table t, Int card, Int player) -> Bool:
    let place = t.place[card].value + 0
    return place == spot_of(player, PILE) or place == spot_of(player, HAND) or place == spot_of(player, DISCARD)

fun beaten_khan(Table t):
    let owner = t.armies[t.foe].owner + 0
    lose_standard(t, owner)
    tell(t, NEWS_STANDARD, owner, t.warlords[owner].standards, 0, 0, 0)
    if t.warlords[owner].standards == 0:
        end_warlord(t, owner, t.turn)

fun foe_is_general(Table t) -> Bool:
    return t.foe >= PLAYERS

fun foe_is_caught(Table t) -> Bool:
    if t.armies[t.foe].owner == NOBODY or !foe_is_general(t):
        return false
    return t.armies[t.foe].hurt or !can_leave(t, t.foe)

fun hurt_foe(Table t):
    t.armies[t.foe].hurt = true
    tell(t, NEWS_HURT, t.armies[t.foe].owner, t.foe, 0, 0, 0)

fun pay_off(Table t):
    let owner = t.armies[t.foe].owner + 0
    t.warlords[owner].silver = t.warlords[owner].silver - 2
    t.warlords[t.turn].silver = t.warlords[t.turn].silver + 2
    tell(t, NEWS_PAID_OFF, owner, t.foe, 0, 0, 0)

# The card of an army.
fun card_of_army(Int army) -> Int:
    let i = 0
    while i != COPIES:
        if kind_of(i) == army:
            return i
        i = i + 1
    return -1

# The card leaves the loser's hand too, if it is there.
fun take_from_hand(Table t, Int player, Int card):
    let i = 0
    while i != 4:
        if t.warlords[player].hand[i].value == card:
            t.warlords[player].hand[i].value = -1
        i = i + 1

fun settle_caught(Table t, Bool keep):
    let owner = t.armies[t.foe].owner + 0
    let card = card_of_army(t.foe)
    take_from_hand(t, owner, card)
    if keep:
        t.warlords[t.turn].silver = t.warlords[t.turn].silver - CARDS.price[t.foe]
        join(t, t.turn, card, t.armies[t.army].region, true)
        tell(t, NEWS_KEPT, t.turn, t.foe, 0, 0, 0)
    else:
        t.armies[t.foe].owner = NOBODY + 0
        t.armies[t.foe].hurt = false
        send_home(t, card)
        tell(t, NEWS_CAUGHT, t.turn, t.foe, 0, 0, 0)

fun can_keep(Table t) -> Bool:
    return t.warlords[t.turn].silver >= CARDS.price[t.foe]

# Marks where the beaten army can go. Returns how many regions that are.
fun mark_retreat(Table t) -> Int:
    if t.armies[t.foe].owner == NOBODY or t.armies[t.foe].owner == t.turn:
        return 0
    let steps = 1
    if t.foe == QUDU:
        steps = 2
    return mark_reach(t, t.foe, steps)

fun only_spot(Table t) -> Int:
    let i = 0
    while i != REGIONS:
        if t.spots[i]:
            return i
        i = i + 1
    return -1

fun retreat(Table t, Int to):
    t.armies[t.foe].region = to + 0

# The winner takes the region, if nobody else holds it.
fun move_in(Table t, Int region):
    if t.act_code == ATTACK and t.armies[t.army].owner == t.turn:
        if is_free(t, region, t.turn):
            t.armies[t.army].region = region + 0

# Whether Jebe was in this fight and is still on the board.
fun jebe_can_ride(Table t) -> Bool:
    if t.army != JEBE and t.foe != JEBE:
        return false
    if t.armies[JEBE].owner == NOBODY or t.over:
        return false
    return mark_reach(t, JEBE, 1) != 0

fun attacks_again(Table t) -> Bool:
    if !t.won or t.army != JURCHEDEI or t.act_code != ATTACK or t.over:
        return false
    if t.place[t.card].value != PLAYED:
        return false
    return mark_foes(t)

# ---- the assembly

# The khan with the fewest generals loses a standard. Then the smallest deck counts, then whoever played last this round.
fun hold_assembly(Table t):
    let worst = -1
    let i = 0
    while i != t.players:
        if t.warlords[i].playing:
            if worst == -1:
                worst = i + 0
            else if generals_of(t, i) < generals_of(t, worst):
                worst = i + 0
            else if generals_of(t, i) == generals_of(t, worst):
                if cards_of(t, i) < cards_of(t, worst):
                    worst = i + 0
                else if cards_of(t, i) == cards_of(t, worst) and t.warlords[i].bid <= t.warlords[worst].bid:
                    worst = i + 0
        i = i + 1
    lose_standard(t, worst)
    tell(t, NEWS_ASSEMBLY, worst, t.warlords[worst].standards, 0, 0, 0)
    if t.warlords[worst].standards == 0:
        end_warlord(t, worst, NOBODY)
