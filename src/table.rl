import bounded_arg
import collections.vector
import hidden
import cards

# Everything on the table, and what the rules do to it. src/game.rl asks the players.
const PLAYERS = 4
# How many cards of their khan everybody starts with. Whoever loses the last of them is out.
const KHAN_CARDS = 3
# What a pillaged card or a beaten unit brings on top of its price
const LOOT = 5
# What the winner pays for each card of a fallen khan
const KEEP = 3
# Each player has a disc for their khan and one for each kind of unit, on the map or not. All cards of a kind share it.
const EACH = 34
const DISCS = 136
# After this round whoever has the most cards of their khan wins, so that every game ends.
const LAST_ROUND = 40

# Where a card can be: in the pile of a region (0 to 57), or here. Each player has four places of their own from PILE on.
const GONE = 58
const BOX = 59
const PLAYED = 60
const LOOKED = 61
const PILE = 64
const HAND = 65
const DISCARD = 66

const NOBODY = -1

# What an order of a general does, when it isn't one of the actions of cards.rl.
const RECALL = 10
const GUARD = 11
const PEACE = 12
const BRIBE = 13
const SORT = 14
const TOGETHER = 15
const TAKE = 16
const WARN = 17
const TIRE = 18

using DiscId = BInt<0, 136>
# A disc of whoever has the turn, counted from their khan
using OwnDisc = BInt<0, 34>
# What luck brings. Few values make few moves to try. Three of them before the first cards make 262,144 setups, and each round adds one.
using Luck = BInt<0, 64>
using Slot = BInt<0, 4>
using KindId = BInt<0, 63>
using Seat = BInt<0, 4>

# What happened, for the texts on the screen.
const NEWS_ROUND = 1
const NEWS_MOVE = 3
const NEWS_FIGHT_WON = 4
const NEWS_FIGHT_LOST = 5
const NEWS_LOST = 6
const NEWS_SAVED = 7
const NEWS_BOUGHT = 8
const NEWS_RECRUITED = 9
const NEWS_RESISTED = 10
const NEWS_PILLAGED = 11
const NEWS_RESTED = 12
const NEWS_GAINED = 13
const NEWS_OUT = 14
const NEWS_ORDER = 15
const NEWS_WINNER = 16
const NEWS_TOOK = 17
const NEWS_BEATEN = 18
const NEWS_BRIBED = 19
const NEWS_WARNED = 20
const NEWS_TIRED = 21
const NEWS_PAID = 22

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
    Int mine
    Int turned
    Int power
    Int foe_people
    Int foe
    Int foe_turned
    Int guard
    Bool recruited

# A khan or a unit. disc_of() says which number it has.
cls Piece:
    Int kind
    # The people of the warlord who has it, for the screen.
    Int people
    Int owner
    Int region
    # How many cards of this kind the owner has. Without any, the disc is not on the map and has no owner.
    Int count

cls Warlord:
    # Mongols, Kereyit, Naiman or Merkit, 0 to 3. It is also the kind of the khan's card.
    Int people
    Bool playing
    Int silver
    # Cards of units lost in fights
    Int lost
    # The bid of this round, once everybody has chosen. -1 before that.
    Int bid
    Bool done
    HiddenInformation<Int>[4] hand
    HiddenInformation<Int> committed
    # A card this player looked at, with River Hunters, and where.
    HiddenInformation<Int> peeked
    Int peeked_at
    # The khan was beaten this round.
    Bool shamed
    # Lost a unit since the end of the last turn.
    Bool bereft
    # Orders that last until the next turn: Boroqul, Yeke Cheren, Megüjin's and Terge Emel's region, and whom Dayir Usun paid.
    Bool save
    Bool knives
    Int fort
    Int safe
    Int peace

cls Table:
    Int players
    Int round
    Hidden<Int> seed
    # For each copy of a card, where it is, and its order there. The lowest is on top.
    Hidden<Int>[168] place
    Hidden<Int>[168] order
    Piece[136] discs
    Warlord[4] warlords
    # Whose discs stand in each region, or -1, how many, and how many cards its pile has. They follow from the rest, and save time.
    Int[58] holder
    Int[58] standing
    Int[58] pile
    News[20] news
    Duel duel
    Bool over
    Int winner

    # The turn: whose it is, the card, and what it does. For an order, act_code is what the order does.
    Int turn
    Int card
    Int kind
    Bool ordered
    Int act_code
    Int number
    # The region of an action that needs no disc, the disc that acts, and the one it attacks.
    Int region
    Int disc
    Int foe
    # How many units may still act, and whether the player may stop.
    Int left
    Bool optional
    # Only this disc, or only discs in this region, or -1.
    Int not_disc
    Int only_region
    # How far it shoots, and whether it moves through enemies or tires of the land.
    Int far
    Bool through
    Bool guided
    # Whether a disc is moving or fighting, and whether it may stop because it has won before.
    Bool fighting
    Bool again
    Int attacks
    Bool turn_over
    Bool scouting
    Bool forge
    Bool won
    # Who chooses among the cards of a fallen khan, or whose hand Alaqush looks at
    Int heir
    # Where the discs of the last fallen khan stood
    Int[34] fallen_at
    HiddenInformation<Int>[4] looked
    Bool[58] spots
    Bool[136] targets
    Bool[136] foes
    Bool[4] seats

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

fun kind_or_none(Int card) -> Int:
    if card == -1:
        return -1
    return kind_of(card)

fun is_general(Int kind) -> Bool:
    return CARDS.kind[kind] == GENERAL

fun count_in(Table t, Int place) -> Int:
    if place < REGIONS:
        return t.pile[place] + 0
    let count = 0
    let i = 0
    while i != COPIES:
        if t.place[i].value == place:
            count = count + 1
        i = i + 1
    return count

# The card on top of a pile, or -1.
fun top_of(Table t, Int place) -> Int:
    if place < REGIONS:
        if t.pile[place] == 0:
            return -1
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
    let to = place + 0
    let from = t.place[card].value + 0
    if from < REGIONS:
        t.pile[from] = t.pile[from] - 1
    if to < REGIONS:
        t.pile[to] = t.pile[to] + 1
    t.place[card].value = to

fun put_at_bottom(Table t, Int card, Int place):
    let last = 0
    let i = 0
    while i != COPIES:
        if t.place[i].value == place and t.order[i].value > last:
            last = t.order[i].value + 0
        i = i + 1
    put(t, card, place)
    t.order[card].value = last + 1

fun put_on_top(Table t, Int card, Int place):
    let first = 1
    let i = 0
    while i != COPIES:
        if t.place[i].value == place and t.order[i].value < first:
            first = t.order[i].value + 0
        i = i + 1
    put(t, card, place)
    t.order[card].value = first - 1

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

fun belongs_to(Table t, Int card, Int player) -> Bool:
    let place = t.place[card].value + 0
    if place == PLAYED:
        return player == t.turn
    return place == spot_of(player, PILE) or place == spot_of(player, HAND) or place == spot_of(player, DISCARD)

fun cards_of(Table t, Int player) -> Int:
    let count = 0
    let i = 0
    while i != COPIES:
        if belongs_to(t, i, player):
            count = count + 1
        i = i + 1
    return count

fun generals_of(Table t, Int player) -> Int:
    let count = 0
    let i = TROOPS + 0
    while i != COPIES:
        if is_general(kind_of(i)) and belongs_to(t, i, player):
            count = count + 1
        i = i + 1
    return count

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

# ---- discs

# The disc of a khan or a unit of a player
fun disc_of(Int player, Int kind) -> Int:
    if kind < PLAYERS:
        return player * EACH
    return (player * EACH) + kind - UNITS + 1

fun own_disc(Table t, Int disc) -> Int:
    return (t.turn * EACH) + disc

fun is_shown(Table t, Int disc) -> Bool:
    return t.discs[disc].owner != NOBODY

fun is_khan(Int disc) -> Bool:
    return disc % EACH == 0

fun khan_disc(Table t, Int player) -> Int:
    return player * EACH

# How many cards of their khan a player has left
fun khan_cards(Table t, Int player) -> Int:
    return t.discs[player * EACH].count + 0

fun discs_of(Table t, Int player) -> Int:
    let count = 0
    let i = player * EACH
    let end = i + EACH
    while i != end:
        if t.discs[i].owner == player:
            count = count + 1
        i = i + 1
    return count

fun enter(Table t, Int disc, Int region):
    let to = region + 0
    t.discs[disc].region = to
    t.holder[to] = t.discs[disc].owner + 0
    t.standing[to] = t.standing[to] + 1

fun leave(Table t, Int disc):
    let from = t.discs[disc].region + 0
    t.standing[from] = t.standing[from] - 1
    if t.standing[from] == 0:
        t.holder[from] = NOBODY + 0

# A disc goes to another region.
fun go(Table t, Int disc, Int region):
    let to = region + 0
    leave(t, disc)
    enter(t, disc, to)

# A player gets a card of a khan or a unit. If it is the first of its kind, the disc comes to the region.
fun count_card(Table t, Int player, Int kind, Int region):
    let disc = disc_of(player, kind)
    ref d = t.discs[disc]
    d.count = d.count + 1
    if d.owner == NOBODY:
        d.owner = player + 0
        d.people = t.warlords[player].people + 0
        d.kind = kind + 0
        enter(t, disc, region)

# The owner of a disc has lost a card of its kind. With the last one, the disc leaves the map.
fun uncount_card(Table t, Int disc):
    ref d = t.discs[disc]
    d.count = d.count - 1
    if d.count == 0:
        leave(t, disc)
        d.owner = NOBODY + 0

fun is_free(Table t, Int region, Int player) -> Bool:
    return realm_of(region) == STEPPE and (t.holder[region] == NOBODY or t.holder[region] == player)

fun is_hard(Int region) -> Bool:
    return ground_of(region) == MOUNTAIN or ground_of(region) == DESERT

fun no_spots(Table t):
    let i = 0
    while i != REGIONS:
        t.spots[i] = false
        i = i + 1

cls Reach:
    # How many hard regions there are on the easiest way to each region, or 9 if one can't go there.
    Int[58] hard

fun reach_of(Table t, Int from, Int owner, Int steps, Bool through) -> Reach:
    let reach : Reach
    let i = 0
    while i != REGIONS:
        reach.hard[i] = 9
        i = i + 1
    reach.hard[from] = 0
    let step = 0
    while step < steps:
        let before = reach
        i = 0
        while i != REGIONS:
            if before.hard[i] != 9:
                let k = 0
                let many = near_count(i)
                while k != many:
                    let to = near(i, k)
                    if through or t.holder[to] == NOBODY or t.holder[to] == owner:
                        let hard = before.hard[i] + 0
                        if is_hard(to):
                            hard = hard + 1
                        if hard < reach.hard[to]:
                            reach.hard[to] = hard
                    k = k + 1
            i = i + 1
        step = step + 1
    if through:
        i = 0
        while i != REGIONS:
            if t.holder[i] != NOBODY and t.holder[i] != owner:
                reach.hard[i] = 9
            i = i + 1
    return reach

# Marks where somebody can go. Returns how many regions that are.
fun mark_reach(Table t, Int from, Int owner, Int steps, Bool through) -> Int:
    no_spots(t)
    let reach = reach_of(t, from, owner, steps, through)
    let count = 0
    let i = 0
    while i != REGIONS:
        if reach.hard[i] != 9 and i != from:
            t.spots[i] = true
            count = count + 1
        i = i + 1
    return count

fun can_leave(Table t, Int from, Int owner, Int steps, Bool through) -> Bool:
    let i = 0
    let many = near_count(from)
    while i != many:
        let to = near(from, i)
        if t.holder[to] == NOBODY or t.holder[to] == owner:
            return true
        i = i + 1
    if !through or steps < 2:
        return false
    let reach = reach_of(t, from, owner, steps, through)
    i = 0
    while i != REGIONS:
        if reach.hard[i] != 9 and i != from:
            return true
        i = i + 1
    return false

fun only_spot(Table t) -> Int:
    let i = 0
    while i != REGIONS:
        if t.spots[i]:
            return i
        i = i + 1
    return -1

# A disc moves, or all discs of the player in its region.
fun march(Table t, Int to):
    let owner = t.discs[t.disc].owner + 0
    let from = t.discs[t.disc].region + 0
    let reach = reach_of(t, from, owner, t.number, t.through)
    let hard = reach.hard[to] + 0
    if t.guided:
        hard = 0
    tell(t, NEWS_MOVE, owner, t.discs[t.disc].kind, to, hard, 0)
    if t.act_code == TOGETHER:
        let i = owner * EACH
        let end = i + EACH
        while i != end:
            if t.discs[i].owner == owner and t.discs[i].region == from:
                go(t, i, to)
            i = i + 1
    else:
        go(t, t.disc, to)
    while hard != 0:
        exhaust(t, owner)
        hard = hard - 1

# ---- what a card can do

# What the order of a general does: one of the actions, or one of the codes above.
fun order_code(Int kind) -> Int:
    if kind == BO_ORCHU:
        return RECALL + 0
    if kind == JEBE or kind == QASAR:
        return SHOOT + 0
    if kind == JURCHEDEI or kind == QUYILDAR or kind == QUDU or kind == QORI_SHILEMUN:
        return ATTACK + 0
    if kind == MUQALI or kind == SUBE_ETEI or kind == QA_ATAI or kind == QADAQ or kind == QUDUQA:
        return MOVE + 0
    if kind == BOROQUL or kind == MEGUJIN or kind == YEKE_CHEREN or kind == TERGE_EMEL:
        return GUARD + 0
    if kind == DAYIR_USUN:
        return PEACE + 0
    if kind == SENGGUM:
        return BRIBE + 0
    if kind == KOKSE_U:
        return SORT + 0
    if kind == GUCHULUK:
        return TOGETHER + 0
    if kind == HO_ELUN:
        return TAKE + 0
    if kind == ALAQUSH:
        return WARN + 0
    if kind == BOTOQUI:
        return TIRE + 0
    if kind == YEDI_INAL:
        return GAIN + 0
    return REST + 0

fun order_number(Table t, Int player, Int kind) -> Int:
    if kind == MUQALI:
        return 1
    if kind == SUBE_ETEI:
        return 4
    if kind == QASAR or kind == JURCHEDEI or kind == YEDI_INAL:
        return 3
    if kind == QUYILDAR:
        return 5
    if kind == QUDU:
        if t.warlords[player].bereft:
            return 4
        return 1
    if kind == QORI_SHILEMUN:
        if t.attacks != 0:
            return 3
        return 1
    return 2

fun code_of(Int kind, Int slot) -> Int:
    let code = action_of(kind, slot)
    if code == ORDER:
        return order_code(kind)
    return code

fun number_of(Table t, Int player, Int kind, Int slot) -> Int:
    if kind == EXHAUSTION:
        return 1
    if action_of(kind, slot) == ORDER:
        return order_number(t, player, kind)
    return number_of_action(kind, slot)

fun is_order(Int kind, Int slot) -> Bool:
    return action_of(kind, slot) == ORDER

fun goes_through(Int kind) -> Bool:
    return kind == QA_ATAI or kind == QADAQ

fun within(Int from, Int to, Int far) -> Bool:
    if from == to:
        return false
    if are_neighbours(from, to):
        return true
    if far < 2:
        return false
    let i = 0
    while i != REGIONS:
        if are_neighbours(from, i) and are_neighbours(i, to):
            return true
        i = i + 1
    return false

# How many units of its holder stand in a region, without the khan
fun units_in(Table t, Int region) -> Int:
    let count = t.standing[region] + 0
    if count != 0:
        ref khan = t.discs[t.holder[region] * EACH]
        if khan.owner != NOBODY and khan.region == region:
            count = count - 1
    return count

# Whether other units of its owner stand with a disc.
fun has_company(Table t, Int disc) -> Bool:
    let mates = units_in(t, t.discs[disc].region)
    if !is_khan(disc):
        mates = mates - 1
    return mates > 0

fun can_be_attacked(Table t, Int player, Int foe) -> Bool:
    if !is_shown(t, foe) or t.discs[foe].owner == player:
        return false
    ref w = t.warlords[t.discs[foe].owner]
    if w.peace == player or w.safe == t.discs[foe].region:
        return false
    if is_khan(foe):
        return !w.shamed and !has_company(t, foe)
    return true

# Whether somebody in a region can be attacked by a player.
fun has_prey(Table t, Int player, Int region) -> Bool:
    let owner = t.holder[region] + 0
    if owner == NOBODY or owner == player:
        return false
    ref w = t.warlords[owner]
    if w.peace == player or w.safe == region:
        return false
    return !w.shamed or units_in(t, region) != 0

fun has_foe(Table t, Int player, Int from, Int far) -> Bool:
    let i = 0
    if far == 1:
        let many = near_count(from)
        while i != many:
            if has_prey(t, player, near(from, i)):
                return true
            i = i + 1
        return false
    while i != REGIONS:
        if has_prey(t, player, i):
            if within(from, i, far):
                return true
        i = i + 1
    return false

fun is_fight(Int code) -> Bool:
    return code == ATTACK or code == SHOOT

fun needs_disc(Int code) -> Bool:
    return code == MOVE or is_fight(code)

fun needs_region(Int code) -> Bool:
    return code == BUY or code == RECRUIT or code == PILLAGE or code == TAKE or code == TOGETHER

# Which discs a card can use: a unit those of its kind, the khan himself, and a general any unit. Qadaq moves his khan.
fun is_actor(Table t, Int player, Int kind, Int disc) -> Bool:
    if !is_shown(t, disc) or t.discs[disc].owner != player:
        return false
    if kind == QADAQ:
        return is_khan(disc)
    if is_general(kind):
        return !is_khan(disc)
    return t.discs[disc].kind == kind

# Whether a disc can do the action of a card. Muqali's units may move or attack.
fun can_act(Table t, Int player, Int kind, Int code, Int number, Int disc) -> Bool:
    if !is_actor(t, player, kind, disc):
        return false
    let from = t.discs[disc].region + 0
    if is_fight(code):
        let far = 1
        if kind == JEBE:
            far = 2
        return has_foe(t, player, from, far)
    if kind == MUQALI:
        if has_foe(t, player, from, 1):
            return true
    return can_leave(t, from, player, number, goes_through(kind))

# Whether a card can buy, recruit, pillage and so on in a region.
fun can_work_in(Table t, Int player, Int kind, Int code, Int region) -> Bool:
    if t.holder[region] != player:
        return false
    if code == TOGETHER:
        return can_leave(t, region, player, 1, false)
    if t.pile[region] == 0:
        return false
    return is_general(kind) or t.discs[disc_of(player, kind)].region == region

fun can_bribe(Table t, Int player, Int foe) -> Bool:
    if is_khan(foe) or !is_shown(t, foe) or t.discs[foe].owner == player:
        return false
    if CARDS.price[t.discs[foe].kind] >= t.warlords[player].silver:
        return false
    return is_beside(t, player, t.discs[foe].region)

# Whether a player has a disc beside a region.
fun is_beside(Table t, Int player, Int region) -> Bool:
    let i = 0
    let many = near_count(region)
    while i != many:
        if t.holder[near(region, i)] == player:
            return true
        i = i + 1
    return false

# Whether an order can be given to, or against, another warlord.
fun can_choose_seat(Table t, Int player, Int code, Int other) -> Bool:
    if other == player or other >= t.players:
        return false
    if !t.warlords[other].playing:
        return false
    if code == WARN:
        return hand_size(t, other) != 0
    if code == TIRE:
        let i = 0
        while i != REGIONS:
            if t.holder[i] == other:
                if is_beside(t, player, i):
                    return true
            i = i + 1
        return false
    return true

fun can_recall(Table t, Int player, Int disc) -> Bool:
    if is_khan(disc) or !is_shown(t, disc) or t.discs[disc].owner != player:
        return false
    return card_in(t, t.discs[disc].kind, spot_of(player, DISCARD)) != -1

fun card_in(Table t, Int kind, Int place) -> Int:
    let i = CARDS.first[kind] + 0
    let end = i + CARDS.many[kind]
    while i != end:
        if t.place[i].value == place:
            return i
        i = i + 1
    return -1

fun can_do(Table t, Int player, Int kind, Int code, Int number) -> Bool:
    let i = player * EACH
    let end = i + EACH
    if needs_disc(code) or needs_region(code):
        # Only generals can use more than one disc
        if !is_general(kind):
            i = disc_of(player, kind)
            end = i + 1
        while i != end:
            if t.discs[i].owner == player:
                if needs_disc(code):
                    if can_act(t, player, kind, code, number, i):
                        return true
                else if can_work_in(t, player, kind, code, t.discs[i].region):
                    return true
            i = i + 1
        return false
    if code == PEACE or code == WARN or code == TIRE:
        if code == PEACE and t.warlords[player].silver < 2:
            return false
        i = 0
        while i != PLAYERS:
            if can_choose_seat(t, player, code, i):
                return true
            i = i + 1
        return false
    if code == RECALL:
        while i != end:
            if can_recall(t, player, i):
                return true
            i = i + 1
        return false
    if code == BRIBE:
        i = 0
        while i != DISCS:
            if can_bribe(t, player, i):
                return true
            i = i + 1
        return false
    return true

fun can_play(Table t, Int slot, Int action_slot) -> Bool:
    let card = t.warlords[t.turn].hand[slot].value + 0
    if card == -1:
        return false
    let kind = kind_of(card)
    if action_of(kind, action_slot) == 0:
        return false
    if kind == JURKIN and t.warlords[t.turn].silver < 1:
        return false
    return can_do(t, t.turn, kind, code_of(kind, action_slot), number_of(t, t.turn, kind, action_slot))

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
    while i != DISCS:
        t.discs[i].owner = NOBODY + 0
        i = i + 1
    i = 0
    while i != COPIES:
        t.place[i].value = GONE + 0
        i = i + 1
    i = 0
    while i != REGIONS:
        t.holder[i] = NOBODY + 0
        i = i + 1
    t.duel.mine = -1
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
        w.fort = -1
        w.safe = -1
        w.peace = -1
        let k = 0
        while k != 4:
            w.hand[k].owner = i + 0
            w.hand[k].value = -1
            k = k + 1
        if i < players:
            w.playing = true
            w.silver = CARDS.silver[people[i]] + 0
        i = i + 1
    i = 0
    while i != COPIES:
        let start = CARDS.start[i] + 0
        if start >= 60:
            let player = leader[start - 60] + 0
            let home = CARDS.home[start - 60] + 0
            if player < players:
                put(t, i, spot_of(player, PILE))
                if i < TROOPS:
                    count_card(t, player, kind_of(i), home)
            else if CARDS.kind[kind_of(i)] == KHAN:
                put(t, i, GONE)
            else:
                put(t, i, home)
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

fun no_targets(Table t):
    no_spots(t)
    let i = 0
    while i != DISCS:
        t.targets[i] = false
        t.foes[i] = false
        i = i + 1

fun clear_turn(Table t):
    t.card = -1
    t.kind = -1
    t.ordered = false
    t.act_code = 0
    t.number = 0
    t.region = -1
    t.disc = -1
    t.foe = -1
    t.left = 0
    t.optional = false
    t.not_disc = -1
    t.only_region = -1
    t.far = 1
    t.through = false
    t.guided = false
    t.again = false
    t.fighting = false
    t.scouting = false
    t.heir = NOBODY + 0
    no_targets(t)
    let i = 0
    while i != 4:
        t.seats[i] = false
        t.looked[i].value = -1
        t.looked[i].owner = NOBODY + 0
        i = i + 1

fun start_round(Table t):
    t.duel.mine = -1
    t.round = t.round + 1
    let i = 0
    while i != t.players:
        t.warlords[i].bid = -1
        t.warlords[i].done = false
        t.warlords[i].shamed = false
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
            w.committed.value = -1
            w.bid = CARDS.bid[kind_of(card)] + 0
            put(t, card, spot_of(i, DISCARD))
        i = i + 1

# The highest bid goes first, then whoever has fewer discs, then the lower seat.
fun next_in_turn(Table t) -> Int:
    let best = -1
    let i = 0
    while i != t.players:
        if t.warlords[i].playing and !t.warlords[i].done:
            if best == -1:
                best = i + 0
            else if t.warlords[i].bid > t.warlords[best].bid:
                best = i + 0
            else if t.warlords[i].bid == t.warlords[best].bid and discs_of(t, i) < discs_of(t, best):
                best = i + 0
        i = i + 1
    return best

fun start_turn(Table t, Int player):
    t.turn = player + 0
    t.attacks = 0
    t.forge = false
    t.turn_over = false
    ref w = t.warlords[player]
    w.save = false
    w.knives = false
    w.fort = -1
    w.safe = -1
    w.peace = -1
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
    t.warlords[t.turn].bereft = false

fun turn_goes_on(Table t) -> Bool:
    return !t.over and !t.turn_over and t.warlords[t.turn].playing and hand_size(t, t.turn) != 0

# ---- playing a card

fun start_card(Table t, Int slot, Int action_slot):
    ref w = t.warlords[t.turn]
    let card = w.hand[slot].value + 0
    let kind = kind_of(card)
    clear_turn(t)
    w.peeked.value = -1
    t.ordered = is_order(kind, action_slot)
    t.act_code = code_of(kind, action_slot)
    t.number = number_of(t, t.turn, kind, action_slot)
    t.kind = kind
    t.card = card
    w.hand[slot].value = -1
    put(t, card, PLAYED)
    if kind == JURKIN:
        w.silver = w.silver - 1
    if kind == SMITHS:
        t.forge = true
    t.scouting = kind == RIVER_HUNTERS
    t.guided = kind == OYIRAT_GUIDES
    if needs_disc(t.act_code):
        t.left = 1
    if t.ordered:
        tell(t, NEWS_ORDER, t.turn, kind, 0, 0, 0)
        t.through = goes_through(kind)
        t.guided = kind == SUBE_ETEI or kind == QUDUQA
        if kind == JEBE:
            t.far = 2
        if kind == MUQALI or kind == QUDUQA:
            t.left = 2

# Whether a unit may move, attack or shoot with this card now. The second unit is another one.
fun may_act(Table t, Int disc) -> Bool:
    if t.only_region != -1 and t.discs[disc].region != t.only_region:
        return false
    return can_act(t, t.turn, t.kind, t.act_code, t.number, disc)

# Marks which discs can act, and returns how many.
fun mark_actors(Table t) -> Int:
    no_targets(t)
    let count = 0
    let i = t.turn * EACH
    let end = i + EACH
    while i != end:
        if i != t.not_disc and may_act(t, i):
            t.targets[i] = true
            count = count + 1
        i = i + 1
    return count

fun only_target(Table t) -> Int:
    let i = 0
    while i != DISCS:
        if t.targets[i]:
            return i
        i = i + 1
    return -1

fun choose_disc(Table t, Int disc):
    t.disc = disc + 0
    t.left = t.left - 1
    if t.kind == MUQALI:
        t.only_region = t.discs[t.disc].region + 0
    mark_choices(t)

# Güchülük: everybody of the player in the region goes.
fun choose_group(Table t):
    let i = t.turn * EACH
    while t.discs[i].owner != t.turn or t.discs[i].region != t.region:
        i = i + 1
    t.disc = i
    mark_choices(t)

# Marks where the disc can go, and whom it can attack.
fun mark_choices(Table t):
    no_targets(t)
    ref d = t.discs[t.disc]
    if t.act_code == MOVE or t.act_code == TOGETHER:
        mark_reach(t, d.region, t.turn, t.number, t.through)
    if is_fight(t.act_code) or (t.kind == MUQALI and t.ordered):
        mark_foes(t)

fun mark_foes(Table t) -> Bool:
    let any = false
    let from = t.discs[t.disc].region + 0
    let i = 0
    while i != DISCS:
        t.foes[i] = false
        if is_shown(t, i) and t.discs[i].owner != t.turn:
            if within(from, t.discs[i].region, t.far):
                t.foes[i] = can_be_attacked(t, t.turn, i)
        any = any or t.foes[i]
        i = i + 1
    return any

# A move or a fight is over. Another unit may follow.
fun next_unit(Table t):
    if t.left != 0:
        t.not_disc = t.disc + 0
        t.optional = true
        t.disc = -1

fun finish_card(Table t):
    if t.card != -1:
        if t.place[t.card].value == PLAYED:
            if t.ordered and t.kind == QUYILDAR:
                put(t, t.card, GONE)
            else:
                put(t, t.card, spot_of(t.turn, DISCARD))
    clear_turn(t)

# ---- the location decks

fun mark_regions(Table t) -> Int:
    no_spots(t)
    let count = 0
    let i = 0
    while i != REGIONS:
        if can_work_in(t, t.turn, t.kind, t.act_code, i):
            t.spots[i] = true
            count = count + 1
        i = i + 1
    return count

fun choose_region(Table t, Int region):
    t.region = region + 0
    no_spots(t)

fun look(Table t):
    let i = 0
    while i != 4 and i < t.number:
        let card = top_of(t, t.region)
        if card != -1:
            put(t, card, LOOKED)
        t.looked[i].value = card
        t.looked[i].owner = t.turn + 0
        i = i + 1

fun can_buy(Table t, Int slot) -> Bool:
    if t.act_code != BUY or t.looked[slot].value == -1:
        return false
    return CARDS.price[kind_of(t.looked[slot].value)] <= t.warlords[t.turn].silver

# A card comes to a player. The first of a kind of unit brings its disc to the region.
fun join(Table t, Int player, Int card, Int region):
    put(t, card, spot_of(player, DISCARD))
    if card < TROOPS:
        count_card(t, player, kind_of(card), region)

# Buys one of the cards that were looked at, or none with -1. The others go to the bottom.
fun buy(Table t, Int slot):
    if slot != -1:
        let card = t.looked[slot].value + 0
        let price = CARDS.price[kind_of(card)] + 0
        t.warlords[t.turn].silver = t.warlords[t.turn].silver - price
        join(t, t.turn, card, t.region)
        tell(t, NEWS_BOUGHT, t.turn, kind_of(card), t.region, price, 0)
    let i = 0
    while i != 4:
        if t.looked[i].value != -1 and i != slot:
            put_at_bottom(t, t.looked[i].value, t.region)
        t.looked[i].value = -1
        i = i + 1

fun use_forge(Table t) -> Int:
    if t.forge:
        t.forge = false
        return 2
    return 0

fun recruit(Table t):
    let card = top_of(t, t.region)
    put(t, card, LOOKED)
    let next = top_of(t, t.region)
    let turned = turn_over_card(t, t.turn)
    let power = CARDS.strength[t.kind] + t.number + strength_of(turned) + use_forge(t)
    let guard = strength_of(card) + strength_of(next)
    show_duel(t, t.kind, kind_of(card), NOBODY, turned, next, power, guard, true)
    if next != -1:
        put_at_bottom(t, next, t.region)
    if power > guard:
        join(t, t.turn, card, t.region)
        tell(t, NEWS_RECRUITED, t.turn, kind_of(card), t.region, power, guard)
    else:
        put_at_bottom(t, card, t.region)
        tell(t, NEWS_RESISTED, t.turn, kind_of(card), t.region, power, guard)
    exhaust(t, t.turn)

fun pillage(Table t):
    let left = t.number + 0
    while left != 0:
        let card = top_of(t, t.region)
        if card != -1:
            let worth = CARDS.price[kind_of(card)] + LOOT
            t.warlords[t.turn].silver = t.warlords[t.turn].silver + worth
            put(t, card, GONE)
            tell(t, NEWS_PILLAGED, t.turn, kind_of(card), t.region, worth, 0)
        left = left - 1

# Hö'elün: the top card joins if it is a unit.
fun take_top(Table t):
    let card = top_of(t, t.region)
    if is_unit(kind_of(card)):
        join(t, t.turn, card, t.region)
        tell(t, NEWS_BOUGHT, t.turn, kind_of(card), t.region, 0, 0)
    else:
        put_at_bottom(t, card, t.region)
        tell(t, NEWS_RESISTED, t.turn, kind_of(card), t.region, 0, 0)

fun rest(Table t):
    if t.kind == EXHAUSTION:
        put(t, t.card, BOX)
        tell(t, NEWS_RESTED, t.turn, 1, 0, 0, 0)
        return
    let given = give_back_exhaustion(t, t.turn, t.number)
    tell(t, NEWS_RESTED, t.turn, given, 0, 0, 0)
    # Barchuq: one unit may move as far
    if t.kind == BARCHUQ and t.ordered and given != 0:
        t.act_code = MOVE + 0
        t.number = given + 0
        t.left = 1
        t.optional = true

fun gain(Table t):
    t.warlords[t.turn].silver = t.warlords[t.turn].silver + t.number
    tell(t, NEWS_GAINED, t.turn, t.number, 0, 0, 0)

fun peek(Table t, Int region):
    ref w = t.warlords[t.turn]
    w.peeked.value = top_of(t, region)
    w.peeked_at = region + 0

# ---- other orders of generals

fun mark_seats(Table t) -> Int:
    let count = 0
    let i = 0
    while i != PLAYERS:
        t.seats[i] = can_choose_seat(t, t.turn, t.act_code, i)
        if t.seats[i]:
            count = count + 1
        i = i + 1
    return count

fun only_seat(Table t) -> Int:
    let i = 0
    while !t.seats[i]:
        i = i + 1
    return i

fun choose_seat(Table t, Int other):
    ref w = t.warlords[t.turn]
    ref o = t.warlords[other]
    let i = 0
    while i != PLAYERS:
        t.seats[i] = false
        i = i + 1
    if t.act_code == PEACE:
        w.silver = w.silver - 2
        o.silver = o.silver + 2
        w.peace = other + 0
    else if t.act_code == TIRE:
        exhaust(t, other)
        exhaust(t, other)
        tell(t, NEWS_TIRED, other, 0, 0, 0, 0)
    else:
        t.heir = other + 0
        i = 0
        while i != 4:
            t.looked[i].value = o.hand[i].value + 0
            t.looked[i].owner = t.turn + 0
            i = i + 1

fun is_looked_at(Table t, Int slot) -> Bool:
    return t.looked[slot].value != -1

fun forget_looked(Table t):
    let i = 0
    while i != 4:
        t.looked[i].value = -1
        i = i + 1

# Alaqush: a card of another warlord's hand is discarded.
fun discard_theirs(Table t, Int slot):
    let card = t.looked[slot].value + 0
    put(t, card, spot_of(t.heir, DISCARD))
    t.warlords[t.heir].hand[slot].value = -1
    tell(t, NEWS_WARNED, t.heir, kind_of(card), 0, 0, 0)
    t.heir = NOBODY + 0
    forget_looked(t)

# Megüjin and Terge Emel choose a region, the others don't.
fun guard_needs_region(Table t) -> Bool:
    return t.act_code == GUARD and (t.kind == MEGUJIN or t.kind == TERGE_EMEL)

fun mark_own_regions(Table t) -> Int:
    let count = 0
    let i = 0
    while i != REGIONS:
        t.spots[i] = t.holder[i] == t.turn
        if t.spots[i]:
            count = count + 1
        i = i + 1
    return count

fun swear(Table t):
    ref w = t.warlords[t.turn]
    if t.kind == BOROQUL:
        w.save = true
    if t.kind == YEKE_CHEREN:
        w.knives = true
    if t.kind == MEGUJIN:
        w.fort = t.region + 0
    if t.kind == TERGE_EMEL:
        w.safe = t.region + 0

fun mark_recall(Table t) -> Int:
    no_targets(t)
    let count = 0
    let i = 0
    while i != DISCS:
        t.targets[i] = can_recall(t, t.turn, i)
        if t.targets[i]:
            count = count + 1
        i = i + 1
    return count

# Bo'orchu: the card comes to hand, in a place that is free.
fun recall(Table t, Int disc):
    let card = card_in(t, t.discs[disc].kind, spot_of(t.turn, DISCARD))
    put(t, card, spot_of(t.turn, HAND))
    let i = 0
    while t.warlords[t.turn].hand[i].value != -1:
        i = i + 1
    t.warlords[t.turn].hand[i].value = card

fun mark_bribes(Table t):
    no_targets(t)
    let i = 0
    while i != DISCS:
        t.foes[i] = can_bribe(t, t.turn, i)
        i = i + 1

fun choose_bribed(Table t, Int disc):
    no_targets(t)
    t.foe = disc + 0

# Regions beside a unit that was bought off, where its new khan has discs
fun mark_havens(Table t) -> Int:
    let count = mark_own_regions(t)
    let i = 0
    while i != REGIONS:
        if t.spots[i] and !are_neighbours(i, t.discs[t.foe].region):
            t.spots[i] = false
            count = count - 1
        i = i + 1
    return count

# Whether the turn's player has a disc of the unit that is bought off. Then its card needs no region.
fun knows_bribed(Table t) -> Bool:
    return is_shown(t, disc_of(t.turn, t.discs[t.foe].kind))

# Senggüm: a card of an enemy unit changes sides.
fun bribe(Table t):
    let kind = t.discs[t.foe].kind + 0
    let price = CARDS.price[kind] + 1
    let owner = t.discs[t.foe].owner + 0
    ref w = t.warlords[t.turn]
    w.silver = w.silver - price
    let card = take_card(t, t.foe)
    uncount_card(t, t.foe)
    join(t, t.turn, card, t.region)
    tell(t, NEWS_BRIBED, t.turn, kind, price, t.warlords[owner].people, 0)

# Kökse'ü: the top three cards of the own pile.
fun look_at_own(Table t):
    let i = 0
    while i != 3:
        let card = next_card(t, t.turn)
        if card != -1:
            put(t, card, LOOKED)
        t.looked[i].value = card
        t.looked[i].owner = t.turn + 0
        i = i + 1

fun looked_count(Table t) -> Int:
    let count = 0
    let i = 0
    while i != 4:
        if t.looked[i].value != -1:
            count = count + 1
        i = i + 1
    return count

# The player says which card comes last, then which before it. So each goes on top of the pile.
fun put_back(Table t, Int slot):
    put_on_top(t, t.looked[slot].value, spot_of(t.turn, PILE))
    t.looked[slot].value = -1

fun first_looked(Table t) -> Int:
    let i = 0
    while i != 4:
        if t.looked[i].value != -1:
            return i
        i = i + 1
    return -1

# ---- fights

fun show_duel(Table t, Int mine, Int foe, Int foe_people, Int turned, Int foe_turned, Int power, Int guard, Bool recruited):
    ref d = t.duel
    d.people = t.warlords[t.turn].people + 0
    d.mine = mine + 0
    d.turned = kind_or_none(turned)
    d.power = power + 0
    d.foe_people = foe_people + 0
    d.foe = foe + 0
    d.foe_turned = kind_or_none(foe_turned)
    d.guard = guard + 0
    d.recruited = recruited

# What the defender has without cards.
fun defence_of(Table t, Int foe) -> Int:
    ref d = t.discs[foe]
    let guard = CARDS.strength[d.kind] + 0
    let ground = ground_of(d.region)
    if ground == MOUNTAIN or ground == FOREST:
        guard = guard + 1
    if t.warlords[d.owner].fort == d.region:
        guard = guard + 2
    if d.kind == URUUT:
        if has_company(t, foe):
            guard = guard + 1
    return guard

fun fight(Table t, Int foe):
    t.foe = foe + 0
    t.again = false
    let mine = t.turn + 0
    let other = t.discs[foe].owner + 0
    let kind = t.discs[t.disc].kind + 0
    let number = t.number + 0
    if t.kind == MUQALI and t.ordered:
        number = 0
    let turned = turn_over_card(t, mine)
    let power = CARDS.strength[kind] + number + strength_of(turned) + use_forge(t)
    let best = turn_over_card(t, other)
    if t.act_code != SHOOT:
        let second = turn_over_card(t, other)
        if strength_of(second) > strength_of(best):
            best = second + 0
    let guard = defence_of(t, foe) + strength_of(best)
    t.attacks = t.attacks + 1
    t.won = power > guard
    show_duel(t, kind, t.discs[foe].kind, t.warlords[other].people, turned, best, power, guard, false)
    if t.won:
        tell(t, NEWS_FIGHT_WON, mine, kind, t.discs[foe].kind, power, guard)
    else:
        tell(t, NEWS_FIGHT_LOST, mine, kind, t.discs[foe].kind, power, guard)
    if t.kind == STORM_CALLERS:
        let storm = turn_over_card(t, mine)
        if storm != -1:
            if CARDS.bid[kind_of(storm)] % 2 == 1:
                exhaust(t, mine)
                exhaust(t, mine)

# What the loser of a fight loses. The region of the fight is kept for moving in.
fun settle(Table t):
    t.region = t.discs[t.foe].region + 0
    if !t.won:
        return
    let other = t.discs[t.foe].owner + 0
    let mine = t.turn + 0
    let knives = t.warlords[other].knives and !is_khan(t.foe) and !is_khan(t.disc)
    if is_khan(t.foe):
        t.warlords[other].shamed = true
        lose_khan_card(t, other, mine, false)
    else if t.warlords[other].save:
        t.warlords[other].save = false
        go(t, t.foe, t.discs[khan_disc(t, other)].region)
        tell(t, NEWS_SAVED, other, t.discs[t.foe].kind, 0, 0, 0)
    else:
        lose_unit(t, t.foe, mine)
    if knives and !t.over and t.warlords[other].playing:
        lose_unit(t, t.disc, other)
        if !is_shown(t, t.disc):
            t.disc = -1

# Takes a card of the kind of a disc from its owner: the one that is played, else from the hand, the discarded cards or the pile.
fun take_card(Table t, Int disc) -> Int:
    let owner = t.discs[disc].owner + 0
    let kind = t.discs[disc].kind + 0
    let best = -1
    let rank = 9
    let i = CARDS.first[kind] + 0
    let end = i + CARDS.many[kind]
    while i != end:
        if belongs_to(t, i, owner):
            let here = 3
            let place = t.place[i].value + 0
            if place == PLAYED:
                here = 0
            if place == spot_of(owner, HAND):
                here = 1
            if place == spot_of(owner, DISCARD):
                here = 2
            if here < rank:
                best = i + 0
                rank = here
        i = i + 1
    i = 0
    while i != 4:
        if t.warlords[owner].hand[i].value == best:
            t.warlords[owner].hand[i].value = -1
        i = i + 1
    return best

# A beaten unit loses a card, for good.
fun lose_unit(Table t, Int disc, Int taker):
    let owner = t.discs[disc].owner + 0
    ref w = t.warlords[owner]
    put(t, take_card(t, disc), GONE)
    uncount_card(t, disc)
    w.lost = w.lost + 1
    w.bereft = true
    tell(t, NEWS_LOST, owner, t.discs[disc].kind, t.discs[disc].count, 0, 0)
    t.warlords[taker].silver = t.warlords[taker].silver + CARDS.price[t.discs[disc].kind] + LOOT

# How much silver a warlord owes the horde at the end of a round: one for each card
fun pay_of(Table t, Int player) -> Int:
    return cards_of(t, player)

# At the end of a round every warlord pays the horde. Whoever can't keeps the silver, but loses a card of the khan.
# Whoever lacks most goes first, then the lower seat, so that one khan always remains.
fun pay_hordes(Table t):
    let lack : Int[4]
    let done : Bool[4]
    let i = 0
    while i != t.players:
        done[i] = !t.warlords[i].playing
        lack[i] = pay_of(t, i) - t.warlords[i].silver
        i = i + 1
    let left = t.players + 0
    while left != 0 and !t.over:
        let who = -1
        i = 0
        while i != t.players:
            if !done[i]:
                if who == -1:
                    who = i + 0
                else if lack[i] > lack[who]:
                    who = i + 0
            i = i + 1
        if who == -1:
            return
        done[who] = true
        let pay = pay_of(t, who)
        if lack[who] > 0:
            lose_khan_card(t, who, NOBODY, true)
        else:
            t.warlords[who].silver = t.warlords[who].silver - pay
            tell(t, NEWS_PAID, who, pay, 0, 0, 0)
        left = left - 1

# Because the khan was beaten, or because the horde wasn't paid. Then nobody is the taker.
fun lose_khan_card(Table t, Int player, Int taker, Bool unpaid):
    let khan = khan_disc(t, player)
    put(t, take_card(t, khan), GONE)
    uncount_card(t, khan)
    tell(t, NEWS_BEATEN, player, khan_cards(t, player), int(unpaid), 0, 0)
    if khan_cards(t, player) == 0:
        end_warlord(t, player, taker)

# Ends a warlord's game. The winner, if there is one, takes the silver, and may keep cards for silver. Everything else leaves the game.
fun end_warlord(Table t, Int player, Int taker):
    ref w = t.warlords[player]
    w.playing = false
    let i = 0
    while i != 4:
        w.hand[i].value = -1
        i = i + 1
    w.peeked.value = -1
    if taker != NOBODY:
        t.warlords[taker].silver = t.warlords[taker].silver + w.silver
    w.silver = 0
    i = 0
    while i != COPIES:
        if belongs_to(t, i, player):
            let kind = kind_of(i)
            if kind == EXHAUSTION:
                put(t, i, BOX)
            else if taker != NOBODY and kind >= PLAYERS:
                put(t, i, LOOKED)
            else:
                put(t, i, GONE)
        i = i + 1
    i = player * EACH
    let end = i + EACH
    while i != end:
        if t.discs[i].owner == player:
            t.fallen_at[i % EACH] = t.discs[i].region + 0
            leave(t, i)
            t.discs[i].owner = NOBODY + 0
            t.discs[i].count = 0
        i = i + 1
    t.heir = taker + 0
    tell(t, NEWS_OUT, player, taker, 0, 0, 0)
    let left = 0
    i = 0
    while i != t.players:
        if t.warlords[i].playing:
            left = left + 1
            t.winner = i + 0
        i = i + 1
    if left == 1:
        finish_game(t)
    else:
        t.winner = NOBODY + 0

fun finish_game(Table t):
    t.over = true
    forget_looked(t)
    let_go(t)
    tell(t, NEWS_WINNER, t.winner, 0, 0, 0, 0)

# ---- the cards of a fallen khan. They lie at LOOKED until the winner has chosen.

fun fallen_count(Table t, Int kind) -> Int:
    let count = 0
    let i = CARDS.first[kind] + 0
    let end = i + CARDS.many[kind]
    while i != end:
        if t.place[i].value == LOOKED:
            count = count + 1
        i = i + 1
    return count

fun can_keep(Table t, Int kind) -> Bool:
    if t.heir == NOBODY or t.act_code == WARN:
        return false
    return t.warlords[t.heir].silver >= KEEP and fallen_count(t, kind) != 0

fun can_keep_any(Table t) -> Bool:
    let kind = PLAYERS + 0
    while kind != KINDS:
        if can_keep(t, kind):
            return true
        kind = kind + 1
    return false

# One card of that kind joins the winner. The disc of a unit changes sides where it stands.
fun keep(Table t, Int kind):
    let i = CARDS.first[kind] + 0
    while t.place[i].value != LOOKED:
        i = i + 1
    t.warlords[t.heir].silver = t.warlords[t.heir].silver - KEEP
    let region = 0
    if !is_general(kind):
        region = t.fallen_at[disc_of(0, kind)] + 0
    join(t, t.heir, i, region)
    tell(t, NEWS_TOOK, t.heir, kind, KEEP, 0, 0)

# What nobody keeps leaves the game.
fun let_go(Table t):
    let i = 0
    while i != COPIES:
        if t.place[i].value == LOOKED:
            put(t, i, GONE)
        i = i + 1
    t.heir = NOBODY + 0

# Whether a beaten khan has to go, and how many regions he can go to.
fun mark_retreat(Table t) -> Int:
    no_targets(t)
    if !t.won or t.over or !is_khan(t.foe):
        return 0
    if t.discs[t.foe].owner == NOBODY:
        return 0
    return mark_reach(t, t.discs[t.foe].region, t.discs[t.foe].owner, 1, false)

fun retreat(Table t, Int to):
    go(t, t.foe, to)

# The winner of an attack takes the region, if nobody else holds it.
fun move_in(Table t):
    if !t.won or t.act_code == SHOOT or t.disc == -1 or t.over:
        return
    if t.discs[t.disc].owner == t.turn and is_free(t, t.region, t.turn):
        go(t, t.disc, t.region)

# Jürchedei: a unit that won may attack once more.
fun attacks_again(Table t) -> Bool:
    if !t.won or !t.ordered or t.kind != JURCHEDEI or t.over or t.disc == -1 or t.optional:
        return false
    if t.discs[t.disc].owner != t.turn:
        return false
    t.optional = true
    no_targets(t)
    return mark_foes(t)

# ---- the end of a long game

# Whoever has the most cards of their khan wins, then the one with the most discs, then the most silver, then the lower seat.
fun end_by_time(Table t):
    let best = -1
    let i = 0
    while i != t.players:
        ref w = t.warlords[i]
        if w.playing:
            if best == -1:
                best = i + 0
            else:
                ref b = t.warlords[best]
                let mine = (((khan_cards(t, i) * 200) + discs_of(t, i)) * 1000) + w.silver
                let theirs = (((khan_cards(t, best) * 200) + discs_of(t, best)) * 1000) + b.silver
                if mine > theirs:
                    best = i + 0
        i = i + 1
    t.winner = best
    finish_game(t)
