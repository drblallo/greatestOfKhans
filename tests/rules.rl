import invariants

fun slot(Int n) -> Slot:
    let s : Slot
    s.value = n + 0
    return s

fun army_id(Int n) -> ArmyId:
    let a : ArmyId
    a.value = n + 0
    return a

fun region(Int id) -> RegionId:
    let h : RegionId
    h.value = id + 0
    return h

# Borders read the same from both sides.
fun check_borders():
    let a = 0
    while a != REGIONS:
        assert(!are_neighbours(a, a), "Not its own neighbour")
        assert(region_name(a).size() != 0, "Every region has a name")
        assert(ground_of(a) >= PLAIN and ground_of(a) <= FOREST and realm_of(a) >= STEPPE and realm_of(a) <= KORYO, "Ground and realm")
        let b = 0
        while b != REGIONS:
            assert(are_neighbours(a, b) == are_neighbours(b, a), "There and back")
            let what = 0
            while what != 5:
                assert(lies_between(a, b, what) == lies_between(b, a, what), "The same border from both sides")
                assert(are_neighbours(a, b) or !lies_between(a, b, what), "Nothing lies between regions that don't touch")
                what = what + 1
            b = b + 1
        a = a + 1

# Every region can be reached from every other.
fun check_connected():
    let seen : Bool[58]
    let found : Vector<Int>
    found.append(KELUREN + 0)
    seen[KELUREN] = true
    let at = 0
    while at != found.size():
        let here = found.get(at) + 0
        let other = 0
        while other != REGIONS:
            if are_neighbours(here, other) and !seen[other]:
                seen[other] = true
                found.append(other + 0)
            other = other + 1
        at = at + 1
    assert(found.size() == REGIONS, "One connected land")

fun check_places():
    assert(realm_of(ZHONGDU) == JIN and realm_of(KELUREN) == STEPPE, "Who rules where")
    assert(lies_between(ZHONGDU, FUZHOU, ROAD), "The road through Juyong Pass")
    assert(are_neighbours(KELUREN, LAKE_BALJUNA) and !are_neighbours(KELUREN, ZHONGDU), "Near and far")
    assert(region_name(ZHONGDU) == "Zhongdu"s, "Names")

# A copy of a kind of card, wherever it is.
fun copy_of(Int kind) -> Int:
    return card_of_army(kind)

# Gives a player a card as the first one in hand. What was there goes to the discarded cards.
fun hold(Game g, Int player, Int kind):
    ref w = g.t.warlords[player]
    if w.hand[0].value != -1:
        put(g.t, w.hand[0].value, spot_of(player, DISCARD))
    let card = copy_of(kind)
    let i = 0
    while i != COPIES:
        if kind_of(i) == kind and g.t.place[i].value != spot_of(player, HAND):
            card = i + 0
        i = i + 1
    put(g.t, card, spot_of(player, HAND))
    w.hand[0].value = card

fun place_army(Game g, Int kind, Int player, Int at):
    g.t.armies[kind].owner = player + 0
    g.t.armies[kind].region = at + 0
    g.t.armies[kind].fought = false
    g.t.armies[kind].hurt = false
    if CARDS.kind[kind] == GENERAL:
        put(g.t, card_of_army(kind), spot_of(player, DISCARD))

# Everybody commits the first card they hold.
fun commit_all(Game g):
    let i = 0
    while i != g.t.players:
        let k = 0
        while g.t.warlords[i].hand[k].value == -1:
            k = k + 1
        g.commit(slot(k))
        i = i + 1

fun ready(Int luck) -> Game:
    let g = start(4, luck)
    commit_all(g)
    return g

fun check_setup():
    let g = play()
    assert(g.acting == -1 and !(can g.end_turn()), "First the number of players")
    let i = 0
    while i != 12:
        let count = 3 + (i % 2)
        g = start(count, i * 77)
        assert(g.t.round == 1 and g.acting == 0, "Everybody commits first")
        let total = 0
        let k = 0
        while k != count:
            assert(hand_size(g.t, k) == 4 and count_in(g.t, spot_of(k, PILE)) == 4, "Eight cards, four of them in hand")
            assert(generals_of(g.t, k) == 1 and g.t.warlords[k].standards == 3, "A general and three standards")
            total = total + 8
            k = k + 1
        assert(count_in(g.t, BOX) == 30, "Exhaustion waits in the box")
        assert(count_in(g.t, GONE) == 4 - count, "The khan of the unused people is out")
        check_state(g)
        i = i + 1

# The highest bid goes first.
fun check_order():
    let g = ready(5)
    let turns = 0
    let last = 99
    while g.acting != -1:
        let bid = g.t.warlords[g.acting].bid + 0
        assert(bid <= last, "From the highest bid to the lowest")
        last = bid
        g.end_turn()
        turns = turns + 1
    assert(turns == 4 and g.acting == -1, "Four turns, then new cards")

fun quiet(Game g):
    # Only the armies that a test places are near each other.
    let i = PLAYERS + 0
    while i != ARMIES:
        if g.t.armies[i].owner != NOBODY:
            let card = card_of_army(i)
            let k = 0
            while k != 4:
                let w = 0
                while w != g.t.players:
                    if g.t.warlords[w].hand[k].value == card:
                        g.t.warlords[w].hand[k].value = -1
                    w = w + 1
                k = k + 1
            g.t.armies[i].owner = NOBODY + 0
            send_home(g.t, card)
        i = i + 1
    # The khans wait far away: in the first regions that aren't near the places of these tests.
    let at = 0
    i = 0
    while i != PLAYERS:
        while realm_of(at) != STEPPE or at == NAIMAN or near(at, KELUREN) or near(at, LAKE_BALJUNA) or near(at, KEREYIT):
            at = at + 1
        g.t.armies[i].region = at + 0
        at = at + 1
        i = i + 1

# Within two regions
fun near(Int at, Int place) -> Bool:
    if at == place or are_neighbours(at, place):
        return true
    let i = 0
    while i != REGIONS:
        if are_neighbours(at, i) and are_neighbours(i, place):
            return true
        i = i + 1
    return false

# Puts one card on top of a player's pile.
fun stack(Game g, Int player, Int kind):
    let i = 0
    while i != COPIES:
        if kind_of(i) == kind and g.t.place[i].value != spot_of(player, HAND) and g.t.place[i].value != PLAYED:
            put(g.t, i, spot_of(player, PILE))
            g.t.order[i].value = -1
            return
        i = i + 1

fun other_than(Int player) -> Int:
    return (player + 1) % 4

# Kelueren and Lake Baljuna are neighbours, on the plain.
fun check_fights():
    # A win: 4 + 1 + 4 against 3 + 0
    let g = ready(3)
    let me = g.acting + 0
    let you = other_than(me)
    quiet(g)
    place_army(g, YEKE_CHEREN, you, LAKE_BALJUNA)
    place_army(g, g.t.warlords[me].people, me, KELUREN)
    place_army(g, g.t.warlords[you].people, you, NAIMAN)
    hold(g, me, g.t.warlords[me].people)
    stack(g, me, STOCKADE_TATARS)
    g.play_card(slot(0), slot(1))
    assert(can g.attack(army_id(YEKE_CHEREN)) and !(can g.attack(army_id(g.t.warlords[you].people))), "Only armies beside it")
    assert(!(can g.end_turn()), "One question at a time")
    let pile = count_in(g.t, spot_of(you, PILE)) + count_in(g.t, spot_of(you, DISCARD))
    g.attack(army_id(YEKE_CHEREN))
    assert(g.t.news[1].d >= 3 or g.t.news[0].d >= 3, "The defender has at least the Strength of the general")
    if g.t.won:
        assert(g.t.armies[YEKE_CHEREN].hurt, "A beaten general is hurt")
        assert(g.acting == you, "The loser chooses where to go")
        assert(!(can g.retreat_to(region(KELUREN))), "Not to the winner")
        assert(count_in(g.t, spot_of(you, PILE)) + count_in(g.t, spot_of(you, DISCARD)) <= pile, "Losers don't gain cards")
        g.retreat_to(region(safe_spot(g)))
        assert(g.t.armies[g.t.warlords[me].people].region == LAKE_BALJUNA, "The winner moves in")
        assert(g.acting == me, "The turn goes on")

fun safe_spot(Game g) -> Int:
    return only_spot(g.t)

# Wins a fight for sure, against a khan.
fun beat_khan(Game g, Int me, Int you):
    let khan = g.t.warlords[you].people + 0
    let mine = g.t.warlords[me].people + 0
    place_army(g, mine, me, KELUREN)
    place_army(g, khan, you, LAKE_BALJUNA)
    hold(g, me, URUUT)
    # The defender turns over exhaustion only: 4 + 0. The attacker has 5 + 2 or more.
    let i = 0
    while i != COPIES:
        if g.t.place[i].value == spot_of(you, PILE) and kind_of(i) != khan:
            put(g.t, i, spot_of(you, DISCARD))
        i = i + 1
    stack(g, you, EXHAUSTION)
    let k = 0
    let tired = 0
    while k != COPIES and tired != 2:
        if kind_of(k) == EXHAUSTION and g.t.place[k].value != spot_of(you, HAND):
            put(g.t, k, spot_of(you, PILE))
            g.t.order[k].value = -1 - tired
            tired = tired + 1
        k = k + 1
    g.play_card(slot(0), slot(0))
    if g.t.army == -1:
        g.use_army(army_id(mine))
    g.attack(army_id(khan))

fun check_khans():
    let g = ready(11)
    let me = g.acting + 0
    let you = other_than(me)
    quiet(g)
    beat_khan(g, me, you)
    assert(g.t.won and g.t.warlords[you].standards == 2, "A beaten khan loses a standard")
    assert(g.t.warlords[you].playing, "But stays in the game")
    # The last standard
    g = ready(11)
    quiet(g)
    g.t.warlords[you].standards = 1
    g.t.warlords[you].silver = 7
    let silver = g.t.warlords[me].silver + 0
    beat_khan(g, me, you)
    assert(!g.t.warlords[you].playing and g.t.warlords[me].silver == silver + 7, "Out, and the winner has the silver")
    assert(cards_of(g.t, you) == 0 and !g.t.over, "No cards left, and three khans go on")
    check_state(g)
    # The last khan
    let left = 0
    let i = 0
    while i != 4:
        if i != me and g.t.warlords[i].playing:
            left = left + 1
            end_warlord(g.t, i, NOBODY)
        i = i + 1
    assert(left == 2 and g.t.over and g.t.winner == me, "The last khan wins")

fun check_piles():
    # Buying
    let g = ready(21)
    let me = g.acting + 0
    quiet(g)
    let khan = g.t.warlords[me].people + 0
    place_army(g, khan, me, KELUREN)
    let all = count_in(g.t, KELUREN)
    g.t.warlords[me].silver = 9
    hold(g, me, khan)
    g.play_card(slot(0), slot(2))
    assert(count_in(g.t, LOOKED) == 2 and g.t.looked[0].owner == me and can g.buy_card(slot(1)) and !(can g.buy_card(slot(2))), "Two cards to look at")
    let kind = kind_of(g.t.looked[1].value)
    g.buy_card(slot(1))
    assert(g.t.warlords[me].silver == 9 - CARDS.price[kind] and count_in(g.t, KELUREN) == all - 1, "Paid, and the other one is back")
    assert(kind >= ARMIES or g.t.armies[kind].owner == me, "A bought general comes with an army")
    # Too dear
    g = ready(21)
    quiet(g)
    place_army(g, khan, me, KELUREN)
    g.t.warlords[me].silver = 0
    hold(g, me, khan)
    g.play_card(slot(0), slot(2))
    assert(!(can g.buy_card(slot(0))) and can g.buy_nothing(), "Not without silver")
    g.buy_nothing()
    # Pillaging
    g = ready(21)
    quiet(g)
    place_army(g, khan, me, KELUREN)
    all = count_in(g.t, KELUREN)
    g.t.warlords[me].silver = 0
    hold(g, me, JIRGIN)
    let worth = CARDS.price[kind_of(top_of(g.t, KELUREN))] + 0
    g.play_card(slot(0), slot(2))
    assert(g.t.warlords[me].silver == worth and count_in(g.t, GONE) == 1 and count_in(g.t, KELUREN) == all - 1, "Silver for a card that is gone for good")
    # Forcing always tires
    g = ready(21)
    quiet(g)
    place_army(g, khan, me, KELUREN)
    hold(g, me, TAYICHIUT)
    g.play_card(slot(0), slot(1))
    assert(tired(g, me) == 1, "Exhaustion, whether they join or not")
    check_state(g)

fun tired(Game g, Int player) -> Int:
    let count = 0
    let i = 0
    while i != COPIES:
        if kind_of(i) == EXHAUSTION and g.t.place[i].value >= PILE:
            count = count + 1
        i = i + 1
    return count

fun hard_region(Int from) -> Int:
    let i = 0
    while i != REGIONS:
        if are_neighbours(from, i) and is_hard(i) and realm_of(i) == STEPPE:
            return i
        i = i + 1
    return -1

fun check_moves_and_rest():
    let g = ready(31)
    let me = g.acting + 0
    quiet(g)
    let khan = g.t.warlords[me].people + 0
    place_army(g, khan, me, KEREYIT)
    let up = hard_region(KEREYIT)
    assert(up != -1, "Mountains or desert beside the Kereyit")
    hold(g, me, khan)
    let i = 0
    g.play_card(slot(0), slot(0))
    assert(!(can g.move_to(region(KEREYIT))) and !(can g.move_to(region(ZHONGDU))), "Not to stay, and not to the Jin")
    while i != REGIONS:
        assert(!(can g.move_to(region(i))) or realm_of(i) == STEPPE, "Only the steppe is open")
        i = i + 1
    g.move_to(region(up))
    assert(g.t.armies[khan].region == up and tired(g, me) >= 1, "Hard land tires")
    # Playing exhaustion gives back that card
    let before = tired(g, me)
    hold(g, me, EXHAUSTION)
    before = tired(g, me)
    g.play_card(slot(0), slot(0))
    assert(tired(g, me) == before - 1, "Rest gives it back")
    # Suebeetei does not tire
    g = ready(31)
    quiet(g)
    place_army(g, SUBE_ETEI, me, KEREYIT)
    hold(g, me, SUBE_ETEI)
    g.play_card(slot(0), slot(0))
    g.move_to(region(up))
    assert(tired(g, me) == 0, "He crosses mountains fresh")

fun check_specials():
    let g = ready(41)
    let me = g.acting + 0
    let you = other_than(me)
    quiet(g)
    # Terge Emel costs a silver to attack, and Juerkin a silver to use
    place_army(g, g.t.warlords[me].people, me, KELUREN)
    place_army(g, TERGE_EMEL, you, LAKE_BALJUNA)
    g.t.warlords[me].silver = 1
    hold(g, me, JURKIN)
    assert(!(can g.play_card(slot(0), slot(0))), "One silver isn't enough for both")
    g.t.warlords[me].silver = 0
    assert(!(can g.play_card(slot(0), slot(1))), "Juerkin want their silver")
    g.t.warlords[me].silver = 2
    let yours = g.t.warlords[you].silver + 0
    g.play_card(slot(0), slot(0))
    g.attack(army_id(TERGE_EMEL))
    assert(g.t.warlords[you].silver == yours + 1, "Terge Emel is paid")
    # Senggum slows enemies beside him
    g = ready(41)
    quiet(g)
    place_army(g, g.t.warlords[me].people, me, KELUREN)
    place_army(g, SENGGUM, you, LAKE_BALJUNA)
    hold(g, me, MANGQUT)
    assert(!(can g.play_card(slot(0), slot(1))), "One step isn't enough")
    # Qasar shoots over a region
    let khan = g.t.warlords[you].people + 0
    let far = -1
    let i = 0
    while i != REGIONS:
        if are_neighbours(LAKE_BALJUNA, i) and !are_neighbours(KELUREN, i) and i != KELUREN and realm_of(i) == STEPPE:
            far = i + 0
        i = i + 1
    assert(far != -1, "Somewhere two regions away")
    place_army(g, khan, you, far)
    g.t.armies[SENGGUM].owner = NOBODY + 0
    put(g.t, card_of_army(SENGGUM), KEREYIT)
    place_army(g, QASAR, me, KELUREN)
    hold(g, me, QASAR)
    g.play_card(slot(0), slot(0))
    assert(can g.attack(army_id(khan)), "Two regions away")

fun check_assembly():
    let g = ready(51)
    g.t.round = FIRST_ASSEMBLY + 0
    let few = other_than(g.acting)
    let i = PLAYERS + 0
    while i != ARMIES:
        if g.t.armies[i].owner == few:
            let card = card_of_army(i)
            take_from_hand(g.t, few, card)
            g.t.armies[i].owner = NOBODY + 0
            send_home(g.t, card)
        i = i + 1
    while g.acting != -1:
        g.end_turn()
    assert(g.t.warlords[few].standards == 2, "The khan without generals loses a standard")

fun main() -> Int:
    check_borders()
    check_connected()
    check_places()
    check_setup()
    check_order()
    check_fights()
    check_khans()
    check_piles()
    check_moves_and_rest()
    check_specials()
    check_assembly()
    return 0
