import invariants

fun slot(Int n) -> Slot:
    let s : Slot
    s.value = n + 0
    return s

fun disc_id(Int n) -> DiscId:
    let a : DiscId
    a.value = n + 0
    return a

fun kind_id(Int n) -> KindId:
    let a : KindId
    a.value = n + 0
    return a

# For discs of whoever has the turn
fun own_id(Int n) -> OwnDisc:
    let a : OwnDisc
    a.value = n % EACH
    return a

fun seat(Int n) -> Seat:
    let s : Seat
    s.value = n + 0
    return s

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

# A copy of a kind of card that nobody has, or -1
fun free_copy(Game g, Int kind) -> Int:
    let i = 0
    while i != COPIES:
        if kind_of(i) == kind and (g.t.place[i].value < PLAYED):
            return i
        i = i + 1
    return -1

# Puts a card that nobody has into the first place of a hand. What was there is discarded.
fun hold_card(Game g, Int player, Int card):
    ref w = g.t.warlords[player]
    if w.hand[0].value != -1:
        put(g.t, w.hand[0].value, spot_of(player, DISCARD))
    put(g.t, card, spot_of(player, HAND))
    w.hand[0].value = card + 0

fun hold(Game g, Int player, Int kind):
    let card = free_copy(g, kind)
    assert(card != -1, "A copy for this test")
    hold_card(g, player, card)

# Gives a player a card of a unit, discarded. The first one brings the disc, whose number is returned.
fun give(Game g, Int player, Int kind, Int at) -> Int:
    let card = free_copy(g, kind)
    assert(card != -1, "A copy for this test")
    join(g.t, player, card, at)
    return disc_of(player, kind)

# The same, with the card in hand
fun give_in_hand(Game g, Int player, Int kind, Int at) -> Int:
    let disc = give(g, player, kind, at)
    hold_own(g, player, kind)
    return disc

# Takes a card that a player has discarded into the hand.
fun hold_own(Game g, Int player, Int kind):
    let card = card_in(g.t, kind, spot_of(player, DISCARD))
    assert(card != -1, "A discarded card of this kind")
    hold_card(g, player, card)

fun commit_all(Game g):
    let i = 0
    while i != g.t.players:
        let k = 0
        while g.t.warlords[i].hand[k].value == -1:
            k = k + 1
        g.commit(slot(k))
        i = i + 1

fun is_near(Int at, Int place) -> Bool:
    return at == place or within(at, place, 2)

# A game of four on the first turn. Nobody has cards but their khans, who wait far from the places of these tests.
fun ready(Int luck) -> Game:
    let g = start(4, luck)
    commit_all(g)
    let i = 0
    while i != 4:
        let k = 0
        while k != 4:
            g.t.warlords[i].hand[k].value = -1
            k = k + 1
        i = i + 1
    i = 0
    while i != COPIES:
        if g.t.place[i].value >= PILE:
            let owner = (g.t.place[i].value - PILE) / 4
            if kind_of(i) < PLAYERS:
                put(g.t, i, spot_of(owner, DISCARD))
            else:
                put(g.t, i, GONE)
                if i < TROOPS:
                    uncount_card(g.t, disc_of(owner, kind_of(i)))
        i = i + 1
    let at = 0
    i = 0
    while i != PLAYERS:
        while realm_of(at) != STEPPE or is_near(at, KELUREN) or is_near(at, LAKE_BALJUNA) or is_near(at, KEREYIT):
            at = at + 1
        go(g.t, khan_disc(g.t, i), at)
        at = at + 1
        i = i + 1
    # A second card, so that the turn goes on after the first
    let more = free_copy(g, QA_ATAI)
    put(g.t, more, spot_of(g.acting, HAND))
    g.t.warlords[g.acting].hand[1].value = more
    return g

fun other_than(Int player) -> Int:
    return (player + 1) % 4

fun check_setup():
    let g = play()
    assert(g.acting == -1 and !(can g.end_turn()), "First the number of players")
    let i = 0
    while i != 12:
        let count = 3 + (i % 2)
        g = start(count, i * 77)
        assert(g.t.round == 1 and g.acting == 0, "Everybody commits first")
        let k = 0
        while k != count:
            assert(hand_size(g.t, k) == 4 and count_in(g.t, spot_of(k, PILE)) == 2, "Six cards, four of them in hand")
            assert(generals_of(g.t, k) == 0 and khan_cards(g.t, k) == 3, "Three cards of the khan, and no general")
            assert(discs_of(g.t, k) == 3 or discs_of(g.t, k) == 4, "A disc for the khan and for each kind of unit")
            let i = 0
            let units = 0
            while i != EACH:
                if i != 0:
                    units = units + g.t.discs[(k * EACH) + i].count
                i = i + 1
            assert(units == 3, "Three units")
            k = k + 1
        assert(count_in(g.t, BOX) == 30, "Exhaustion waits in the box")
        assert(count_in(g.t, GONE) == (4 - count) * 3, "The khan of the unused people is out")
        check_state(g)
        i = i + 1

# The highest bid goes first.
fun check_order():
    let g = start(4, 5)
    commit_all(g)
    let turns = 0
    let last = 99
    while g.acting != -1:
        let bid = g.t.warlords[g.acting].bid + 0
        assert(bid <= last, "From the highest bid to the lowest")
        last = bid
        g.end_turn()
        turns = turns + 1
    assert(turns == 4 and g.acting == -1, "Four turns, then new cards")

# Makes sure that a player turns over nothing but exhaustion, or nothing but strong units.
fun weaken(Game g, Int player):
    let left = 6
    let i = TROOPS + 0
    while left != 0:
        if g.t.place[i].value == BOX:
            put(g.t, i, spot_of(player, PILE))
            left = left - 1
        i = i + 1

# Kelüren and Lake Baljuna are neighbours, on the plain.
fun check_fights():
    # Uru'ut attack with 5 + 2, and nothing turned over. River Hunters have 2.
    let g = ready(3)
    let me = g.acting + 0
    let you = other_than(me)
    let mine = give_in_hand(g, me, URUUT, KELUREN)
    let first = give(g, you, RIVER_HUNTERS, LAKE_BALJUNA)
    assert(give(g, you, RIVER_HUNTERS, KEREYIT) == first and g.t.discs[first].region == LAKE_BALJUNA and g.t.discs[first].count == 2, "Cards of a kind share a disc, which stays where it is")
    let third = give(g, you, BODYGUARDS, LAKE_BALJUNA)
    weaken(g, me)
    weaken(g, you)
    hold_own(g, you, RIVER_HUNTERS)
    check_state(g)
    let silver = g.t.warlords[me].silver + 0
    g.play_card(slot(0), slot(0))
    assert(can g.attack(disc_id(first)) and can g.attack(disc_id(third)), "Any disc beside")
    assert(!(can g.end_turn()), "One question at a time")
    g.attack(disc_id(first))
    assert(g.t.discs[first].owner == you and g.t.discs[first].count == 1 and g.t.discs[first].region == LAKE_BALJUNA, "One card is lost, and the disc stays with the other")
    assert(count_in(g.t, GONE) != 0 and hand_size(g.t, you) == 0, "From the hand first")
    assert(g.t.warlords[you].lost == 1 and khan_cards(g.t, you) == 3, "One unit lost")
    assert(g.t.discs[mine].region == KELUREN, "They still hold the region")
    check_state(g)
    # The last card takes the disc with it, but somebody else is there
    hold_own(g, me, URUUT)
    g.play_card(slot(0), slot(0))
    g.attack(disc_id(first))
    assert(g.t.discs[first].owner == NOBODY and g.t.discs[mine].region == KELUREN, "Gone with the last card")
    check_state(g)
    # Now against the last one there
    hold_own(g, me, URUUT)
    g.play_card(slot(0), slot(0))
    g.attack(disc_id(third))
    assert(g.t.discs[mine].region == LAKE_BALJUNA, "The winner moves in")
    assert(khan_cards(g.t, you) == 3 and g.t.warlords[you].lost == 3, "Lost units cost no card of the khan")
    assert(g.t.warlords[me].silver == silver + CARDS.price[RIVER_HUNTERS] + CARDS.price[RIVER_HUNTERS] + CARDS.price[BODYGUARDS] + 15, "Silver for each beaten unit")
    check_state(g)
    # A failed attack costs nothing: Smiths would need more than 4
    g = ready(3)
    let weak = give(g, me, SMITHS, KELUREN)
    third = give(g, you, BODYGUARDS, LAKE_BALJUNA)
    weaken(g, me)
    weaken(g, you)
    hold(g, me, QORI_SHILEMUN)
    g.play_card(slot(0), slot(0))
    g.attack(disc_id(third))
    assert(!g.t.won and g.t.discs[weak].owner == me and g.t.discs[third].owner == you, "A failed attack costs nothing")
    assert(g.t.discs[weak].region == KELUREN, "And nobody moves")
    check_state(g)

fun khans_meet(Game g, Int me, Int you) -> Int:
    let khan = khan_disc(g.t, you)
    go(g.t, khan, LAKE_BALJUNA)
    weaken(g, me)
    weaken(g, you)
    give_in_hand(g, me, URUUT, KELUREN)
    return khan

fun check_khans():
    let g = ready(11)
    let me = g.acting + 0
    let you = other_than(me)
    let khan = khans_meet(g, me, you)
    let guard = give(g, you, UAS, LAKE_BALJUNA)
    g.play_card(slot(0), slot(0))
    assert(can g.attack(disc_id(guard)) and !(can g.attack(disc_id(khan))), "Units guard their khan")
    # Alone
    g = ready(11)
    khans_meet(g, me, you)
    let mine = disc_of(me, URUUT)
    g.play_card(slot(0), slot(0))
    g.attack(disc_id(khan))
    assert(g.t.won and khan_cards(g.t, you) == 2 and g.t.warlords[you].playing, "A beaten khan loses one of his cards")
    assert(g.acting == you and !(can g.retreat_to(region(KELUREN))), "He chooses where to go, but not to the winner")
    let to = only_spot(g.t)
    g.retreat_to(region(to))
    assert(g.t.discs[khan].region == to and g.t.discs[mine].region == LAKE_BALJUNA and g.acting == me, "He leaves, and the winner moves in")
    assert(!can_be_attacked(g.t, me, khan), "Only once in a round")
    check_state(g)
    # The last card. The winner chooses one of two generals.
    g = ready(11)
    khans_meet(g, me, you)
    let one = free_copy(g, JEBE)
    put(g.t, one, spot_of(you, DISCARD))
    put(g.t, free_copy(g, SENGGUM), spot_of(you, PILE))
    give(g, you, UAS, KEREYIT)
    let lost = card_in(g.t, UAS, spot_of(you, DISCARD))
    let cards = 3
    while cards != 1:
        put(g.t, take_card(g.t, khan), GONE)
        uncount_card(g.t, khan)
        cards = cards - 1
    g.t.warlords[you].silver = 7
    let silver = g.t.warlords[me].silver + 0
    g.play_card(slot(0), slot(0))
    g.attack(disc_id(khan))
    assert(!g.t.warlords[you].playing and g.t.warlords[me].silver == silver + 7, "Out, and the winner has the silver")
    assert(g.acting == me and can g.keep_card(kind_id(JEBE)) and can g.keep_card(kind_id(SENGGUM)) and can g.keep_card(kind_id(UAS)) and !(can g.keep_card(kind_id(BODYGUARDS))), "All his cards, and no others")
    g.t.warlords[me].silver = 8
    let had = generals_of(g.t, me)
    g.keep_card(kind_id(JEBE))
    assert(generals_of(g.t, me) == had + 1 and g.t.place[one].value == spot_of(me, DISCARD) and g.t.warlords[me].silver == 5, "One joins for 3 silver")
    g.keep_card(kind_id(UAS))
    let rider = disc_of(me, UAS)
    assert(g.t.place[lost].value == spot_of(me, DISCARD) and g.t.discs[rider].owner == me and g.t.discs[rider].region == KEREYIT and g.t.warlords[me].silver == 2, "A unit changes sides where it stands")
    assert(!(can g.keep_no_more()) and count_in(g.t, LOOKED) == 0 and g.t.heir == NOBODY, "No silver, no more cards")
    assert(cards_of(g.t, you) == 0 and discs_of(g.t, you) == 0, "Everything else leaves the game")
    assert(!g.t.over, "Three khans go on")
    check_state(g)
    # The last khan
    let i = 0
    while i != 4:
        if i != me and g.t.warlords[i].playing:
            end_warlord(g.t, i, me)
        i = i + 1
    assert(g.t.over and g.t.winner == me, "The last khan wins")

# At the end of a round, 1 silver for each card
fun check_pay():
    let g = ready(12)
    ref t = g.t
    let i = 0
    while i != 4:
        t.warlords[i].silver = cards_of(t, i)
        i = i + 1
    t.warlords[1].silver = cards_of(t, 1) - 1
    t.warlords[2].silver = cards_of(t, 2) + 4
    pay_hordes(t)
    assert(t.warlords[0].silver == 0 and khan_cards(t, 0) == 3, "Just enough")
    assert(t.warlords[2].silver == 4 and khan_cards(t, 2) == 3, "The rest is kept")
    assert(t.warlords[1].silver == cards_of(t, 1) and khan_cards(t, 1) == 2, "Not paid: the silver stays, and a card of the khan goes")
    check_state(g)
    # Three rounds without silver, and one who has some
    let rounds = 0
    while !t.over:
        i = 0
        while i != 4:
            t.warlords[i].silver = 0
            i = i + 1
        t.warlords[3].silver = 1
        pay_hordes(t)
        rounds = rounds + 1
        if !t.over:
            check_state(g)
    assert(rounds == 3 and t.winner == 3 and t.warlords[3].playing, "All fail at once: whoever lacks least remains")
    # Nobody takes the generals of a khan whose horde has left
    g = ready(12)
    i = 0
    while i != 4:
        g.t.warlords[i].silver = 30
        i = i + 1
    let general = free_copy(g, JEBE)
    put(g.t, general, spot_of(1, PILE))
    while khan_cards(g.t, 1) != 1:
        put(g.t, take_card(g.t, khan_disc(g.t, 1)), GONE)
        uncount_card(g.t, khan_disc(g.t, 1))
    g.t.warlords[1].silver = 0
    pay_hordes(g.t)
    assert(!g.t.warlords[1].playing and g.t.place[general].value == GONE and g.t.heir == NOBODY and looked_count(g.t) == 0 and !g.t.over, "Out, with everything")
    check_state(g)

fun check_piles():
    # Buying
    let g = ready(21)
    let me = g.acting + 0
    let khan = khan_disc(g.t, me)
    go(g.t, khan, KELUREN)
    let all = count_in(g.t, KELUREN)
    g.t.warlords[me].silver = 9
    hold_own(g, me, g.t.warlords[me].people)
    g.play_card(slot(0), slot(2))
    assert(count_in(g.t, LOOKED) == 2 and g.t.looked[0].owner == me and can g.buy_card(slot(1)) and !(can g.buy_card(slot(2))), "Two cards to look at")
    let card = g.t.looked[1].value + 0
    g.buy_card(slot(1))
    assert(g.t.warlords[me].silver == 9 - CARDS.price[kind_of(card)] and count_in(g.t, KELUREN) == all - 1, "Paid, and the other one is back")
    if card < TROOPS:
        assert(g.t.discs[disc_of(me, kind_of(card))].region == KELUREN, "A bought unit has a disc there")
    check_state(g)
    # Too dear
    g = ready(21)
    go(g.t, khan, KELUREN)
    g.t.warlords[me].silver = 0
    hold_own(g, me, g.t.warlords[me].people)
    g.play_card(slot(0), slot(2))
    assert(!(can g.buy_card(slot(0))) and can g.buy_nothing(), "Not without silver")
    g.buy_nothing()
    # Pillaging
    g = ready(21)
    give_in_hand(g, me, JIRGIN, KELUREN)
    g.t.warlords[me].silver = 0
    let gone = count_in(g.t, GONE)
    let worth = CARDS.price[kind_of(top_of(g.t, KELUREN))] + 0
    g.play_card(slot(0), slot(2))
    assert(g.t.warlords[me].silver == worth + 5 and count_in(g.t, GONE) == gone + 1 and count_in(g.t, KELUREN) == all - 1, "Silver for a card that is gone for good")
    # Recruiting always tires, and a general needs a region where the player has a disc
    g = ready(21)
    give(g, me, UAS, KELUREN)
    give(g, me, JIRGIN, KEREYIT)
    hold(g, me, JEBE)
    g.play_card(slot(0), slot(1))
    assert(can g.pick_region(region(KELUREN)) and can g.pick_region(region(KEREYIT)) and !(can g.pick_region(region(LAKE_BALJUNA))), "Only where one has a disc")
    g.pick_region(region(KELUREN))
    assert(tired(g, me) == 1, "Exhaustion, whether they join or not")
    check_state(g)

fun tired(Game g, Int player) -> Int:
    let count = 0
    let i = 0
    while i != COPIES:
        if kind_of(i) == EXHAUSTION and belongs_to(g.t, i, player):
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
    let up = hard_region(KEREYIT)
    assert(up != -1, "Mountains or desert beside the Kereyit")
    # Any card of a kind moves their disc
    give(g, me, UAS, KEREYIT)
    let disc = give_in_hand(g, me, UAS, KEREYIT)
    assert(g.t.discs[disc].count == 2, "Two cards, one disc")
    g.play_card(slot(0), slot(0))
    assert(!(can g.move_to(region(KEREYIT))) and !(can g.move_to(region(ZHONGDU))), "Not to stay, and not to the Jin")
    let i = 0
    while i != REGIONS:
        assert(!(can g.move_to(region(i))) or realm_of(i) == STEPPE, "Only the steppe is open")
        i = i + 1
    g.move_to(region(up))
    assert(units_there(g, me, up) == 1 and units_there(g, me, KEREYIT) == 0 and tired(g, me) >= 1, "It goes, and hard land tires")
    check_state(g)
    # Playing exhaustion gives back that card
    let before = tired(g, me)
    hold(g, me, EXHAUSTION)
    g.play_card(slot(0), slot(0))
    assert(tired(g, me) == before, "Rest gives it back")

fun units_there(Game g, Int player, Int at) -> Int:
    if g.t.holder[at] != player:
        return 0
    return units_in(g.t, at)

# My unit in the Kelüren, yours at Lake Baljuna, and a general of mine in hand
fun with_general(Int kind) -> Game:
    let g = ready(41)
    weaken(g, g.acting)
    weaken(g, other_than(g.acting))
    give(g, g.acting, NIGHTGUARDS, KELUREN)
    give(g, other_than(g.acting), UAS, LAKE_BALJUNA)
    hold(g, g.acting, kind)
    return g

fun disc_in(Game g, Int kind, Int at) -> Int:
    let i = 0
    while i != DISCS:
        if g.t.discs[i].kind == kind and g.t.discs[i].region == at and g.t.discs[i].count != 0:
            return i
        i = i + 1
    return -1

fun check_orders():
    # Suebeetei: far, and never tired
    let g = with_general(SUBE_ETEI)
    let me = g.acting + 0
    let you = other_than(me)
    let before = tired(g, me)
    let mine = disc_in(g, NIGHTGUARDS, KELUREN)
    let theirs = disc_in(g, UAS, LAKE_BALJUNA)
    g.play_card(slot(0), slot(0))
    let far = -1
    let i = 0
    while i != REGIONS:
        if can g.move_to(region(i)) and is_hard(i):
            far = i + 0
        i = i + 1
    assert(far != -1 and !(can g.move_to(region(LAKE_BALJUNA))), "Far, but not to enemies")
    g.move_to(region(far))
    assert(tired(g, me) == before, "Mountains don't tire him")
    # Jebe shoots two regions away
    g = with_general(JEBE)
    go(g.t, theirs, far_from_kelueren())
    g.play_card(slot(0), slot(0))
    g.attack(disc_id(theirs))
    assert(g.t.won and g.t.discs[theirs].owner == NOBODY and g.t.discs[mine].region == KELUREN, "Hit from far, and nobody moves")
    check_state(g)
    # Quyildar leaves the game
    g = with_general(QUYILDAR)
    let card = g.t.warlords[me].hand[0].value + 0
    g.play_card(slot(0), slot(0))
    g.attack(disc_id(theirs))
    assert(g.t.place[card].value == GONE and g.t.discs[mine].region == LAKE_BALJUNA, "First charge")
    check_state(g)
    # Juerchedei attacks twice
    g = with_general(JURCHEDEI)
    let more = give(g, you, UDUYIT, LAKE_BALJUNA)
    g.play_card(slot(0), slot(0))
    g.attack(disc_id(theirs))
    assert(can g.attack(disc_id(more)) and can g.stop_attacking(), "Once more, or not")
    g.attack(disc_id(more))
    assert(g.t.warlords[you].lost == 2 and g.t.discs[mine].region == LAKE_BALJUNA, "Two waves")
    check_state(g)
    # Muqali: one attacks, another one moves
    g = with_general(MUQALI)
    let friend = give(g, me, JIRGIN, KELUREN)
    let away = give(g, me, BODYGUARDS, KEREYIT)
    g.play_card(slot(0), slot(0))
    g.use_disc(own_id(friend))
    g.attack(disc_id(theirs))
    assert(g.t.won and can g.use_disc(own_id(mine)) and !(can g.use_disc(own_id(friend))) and can g.stop(), "Another one from the same region")
    assert(!(can g.use_disc(own_id(away))), "Not from elsewhere")
    g.use_disc(own_id(mine))
    g.move_to(region(LAKE_BALJUNA))
    assert(units_there(g, me, LAKE_BALJUNA) == 2, "Both are there")
    check_state(g)
    # Quduqa: two units, one after the other
    g = with_general(QUDUQA)
    let twin = give(g, me, JIRGIN, KELUREN)
    g.play_card(slot(0), slot(0))
    g.use_disc(own_id(twin))
    g.move_to(region(way_out()))
    assert(units_there(g, me, KELUREN) == 1 and can g.stop() and !(can g.use_disc(own_id(twin))), "The other one is left")
    g.use_disc(own_id(mine))
    g.move_to(region(way_out()))
    assert(units_there(g, me, KELUREN) == 0 and g.t.discs[mine].region == g.t.discs[twin].region, "Together again")
    check_state(g)
    # Gueechueluek: everybody
    g = with_general(GUCHULUK)
    give(g, me, JIRGIN, KELUREN)
    go(g.t, khan_disc(g.t, me), KELUREN)
    g.play_card(slot(0), slot(0))
    g.move_to(region(way_out()))
    assert(units_there(g, me, way_out()) == 2 and g.t.discs[khan_disc(g.t, me)].region == way_out(), "All of them, with the khan")
    check_state(g)
    # Bo'orchu
    g = with_general(BO_ORCHU)
    g.play_card(slot(0), slot(0))
    assert(hand_size(g.t, me) == 2 and kind_of(g.t.warlords[me].hand[0].value) == NIGHTGUARDS, "The unit is back in hand")
    check_state(g)
    # Senggum: a card of the unit changes sides. The first one brings a disc.
    g = with_general(SENGGUM)
    give(g, you, UAS, LAKE_BALJUNA)
    g.t.warlords[me].silver = 1
    assert(!(can g.play_card(slot(0), slot(0))), "One silver isn't enough for a price of 1 and 1 more")
    g.t.warlords[me].silver = 2
    hold_own(g, you, UAS)
    g.play_card(slot(0), slot(0))
    g.buy_off(disc_id(theirs))
    let ours = disc_of(me, UAS)
    assert(g.t.discs[ours].region == KELUREN and g.t.discs[ours].count == 1 and g.t.discs[theirs].count == 1, "One card comes to me")
    assert(g.t.warlords[me].silver == 0 and hand_size(g.t, you) == 0 and g.t.warlords[you].lost == 0, "Bought off, not lost")
    check_state(g)
    # And once more, to the disc that I have now
    hold_own(g, me, SENGGUM)
    if hand_size(g.t, me) != 0 and g.acting == me:
        g.t.warlords[me].silver = 2
        g.play_card(slot(0), slot(0))
        g.buy_off(disc_id(theirs))
        assert(g.t.discs[ours].count == 2 and g.t.discs[theirs].owner == NOBODY, "The last card takes its disc away")
        check_state(g)
    # Hoeeluen: a unit for free, a general not
    g = with_general(HO_ELUN)
    let top = top_of(g.t, KELUREN)
    g.play_card(slot(0), slot(0))
    if can g.pick_region(region(KELUREN)):
        g.pick_region(region(KELUREN))
    assert((g.t.place[top].value == spot_of(me, DISCARD)) == (top < TROOPS), "Only units turn back")
    check_state(g)
    # Alaqush
    g = with_general(ALAQUSH)
    hold_own(g, you, UAS)
    let seen = g.t.warlords[you].hand[0].value + 0
    g.play_card(slot(0), slot(0))
    assert(g.acting == me and g.t.looked[0].value == seen and g.t.looked[0].owner == me, "I see your hand")
    g.discard_card(slot(0))
    assert(hand_size(g.t, you) == 0 and g.t.place[seen].value == spot_of(you, DISCARD), "Discarded")
    check_state(g)
    # Botoqui
    g = with_general(BOTOQUI)
    before = tired(g, you)
    g.play_card(slot(0), slot(0))
    if can g.pick_warlord(seat(you)):
        g.pick_warlord(seat(you))
    assert(tired(g, you) == before + 2, "Lost on the trail")
    # Dayir Usun
    g = with_general(DAYIR_USUN)
    g.t.warlords[me].silver = 2
    g.play_card(slot(0), slot(0))
    assert(!(can g.pick_warlord(seat(me))), "Not with oneself")
    g.pick_warlord(seat(you))
    assert(g.t.warlords[me].silver == 0 and !can_be_attacked(g.t, you, mine) and can_be_attacked(g.t, other_than(you), mine), "Peace with one khan")
    # Terge Emel and Megujin
    g = with_general(TERGE_EMEL)
    give(g, me, JIRGIN, KEREYIT)
    g.play_card(slot(0), slot(0))
    g.pick_region(region(KELUREN))
    assert(!can_be_attacked(g.t, you, mine) and can_be_attacked(g.t, you, disc_in(g, JIRGIN, KEREYIT)), "One region is safe")
    g = with_general(MEGUJIN)
    let defence = defence_of(g.t, mine)
    give(g, me, JIRGIN, KEREYIT)
    g.play_card(slot(0), slot(0))
    g.pick_region(region(KELUREN))
    assert(defence_of(g.t, mine) == defence + 2, "Behind the stockade")
    # Koekseue: the last one is on top
    g = with_general(KOKSE_U)
    give_in_hand(g, me, TUMAT, KELUREN)
    let old = free_copy(g, KOKSE_U)
    if old == -1:
        old = card_in(g.t, KOKSE_U, spot_of(me, DISCARD))
    let tumat = g.t.warlords[me].hand[0].value + 0
    put_on_top(g.t, tumat, spot_of(me, PILE))
    g.t.warlords[me].hand[0].value = -1
    hold_card(g, me, old)
    g.play_card(slot(0), slot(0))
    assert(g.t.looked[0].value == tumat and looked_count(g.t) == 3, "Three cards")
    g.put_back(slot(1))
    g.put_back(slot(0))
    assert(g.t.order[tumat].value > g.t.order[top_of(g.t, spot_of(me, PILE))].value, "The last one is on top")
    assert(looked_count(g.t) == 0 and count_in(g.t, LOOKED) == 0, "All are back")
    # Barchuq rests, and a unit may move
    g = with_general(BARCHUQ)
    i = TROOPS + 0
    while g.t.place[i].value != BOX:
        i = i + 1
    put(g.t, i, spot_of(me, DISCARD))
    g.play_card(slot(0), slot(0))
    assert(can g.stop() and can g.use_disc(own_id(mine)), "May move")
    g.use_disc(own_id(mine))
    assert(g.t.number == 1, "One region for one card")
    # Yedi Inal
    g = with_general(YEDI_INAL)
    g.t.warlords[me].silver = 1
    g.play_card(slot(0), slot(0))
    assert(g.t.warlords[me].silver == 4, "Three silver")
    # Boroqul and Yeke Cheren protect against the next attack
    g = with_general(BOROQUL)
    g.play_card(slot(0), slot(0))
    assert(g.t.warlords[me].save, "The next unit is saved")
    g = with_general(QASAR)
    g.t.warlords[you].save = true
    g.play_card(slot(0), slot(0))
    g.attack(disc_id(theirs))
    assert(g.t.won and g.t.discs[theirs].region == g.t.discs[khan_disc(g.t, you)].region and g.t.warlords[you].lost == 0 and !g.t.warlords[you].save, "Carried to the khan")
    check_state(g)
    g = with_general(YEKE_CHEREN)
    g.play_card(slot(0), slot(0))
    assert(g.t.warlords[me].knives, "Knives in the sleeves")
    g = with_general(QASAR)
    g.t.warlords[you].knives = true
    g.play_card(slot(0), slot(0))
    g.attack(disc_id(theirs))
    assert(g.t.discs[mine].owner == NOBODY and g.t.discs[theirs].owner == NOBODY and g.t.warlords[me].lost == 1, "Both are lost")
    check_state(g)
    # Qudu and Qori Shilemuen
    g = with_general(QUDU)
    assert(order_number(g.t, me, QUDU) == 1 and order_number(g.t, me, QORI_SHILEMUN) == 1, "Without a reason")
    g.t.warlords[me].bereft = true
    g.t.attacks = 1
    assert(order_number(g.t, me, QUDU) == 4 and order_number(g.t, me, QORI_SHILEMUN) == 3, "With one")
    # Qa'atai goes through enemies: here they are on all sides
    let next = URUUT + 0
    i = 0
    while i != REGIONS:
        if are_neighbours(KELUREN, i) and realm_of(i) == STEPPE and i != LAKE_BALJUNA:
            while is_shown(g.t, disc_of(you, next)) or free_copy(g, next) == -1:
                next = next + 1
            give(g, you, next, i)
        i = i + 1
    let through = reach_of(g.t, KELUREN, me, 2, true)
    let around = reach_of(g.t, KELUREN, me, 2, false)
    let gain = 0
    i = 0
    while i != REGIONS:
        assert(around.hard[i] == 9 or i == KELUREN, "Surrounded")
        if through.hard[i] != 9 and i != KELUREN:
            gain = gain + 1
        i = i + 1
    assert(gain != 0 and through.hard[LAKE_BALJUNA] == 9, "Behind the enemy, not onto them")
    assert(is_actor(g.t, me, QADAQ, khan_disc(g.t, me)) and !is_actor(g.t, me, QADAQ, mine), "Qadaq moves the khan")

# Two regions away from the Kelüren
fun far_from_kelueren() -> Int:
    let i = 0
    while are_neighbours(KELUREN, i) or i == KELUREN or !within(KELUREN, i, 2) or realm_of(i) != STEPPE:
        i = i + 1
    return i

# A free region beside the Kelüren
fun way_out() -> Int:
    let i = 0
    while !are_neighbours(KELUREN, i) or i == LAKE_BALJUNA or realm_of(i) != STEPPE:
        i = i + 1
    return i

fun check_unit_rules():
    let g = ready(51)
    let me = g.acting + 0
    let alone = give(g, me, URUUT, KELUREN)
    let defence = defence_of(g.t, alone)
    give(g, me, UAS, KELUREN)
    assert(defence_of(g.t, alone) == defence + 1, "Their battle array holds")
    give(g, other_than(me), UAS, LAKE_BALJUNA)
    give_in_hand(g, me, JURKIN, KELUREN)
    g.t.warlords[me].silver = 0
    assert(!(can g.play_card(slot(0), slot(0))), "Juerkin want their silver")
    g.t.warlords[me].silver = 1
    assert(can g.play_card(slot(0), slot(0)), "And get it")

fun main() -> Int:
    check_borders()
    check_connected()
    check_places()
    check_setup()
    check_order()
    check_fights()
    check_khans()
    check_pay()
    check_piles()
    check_moves_and_rest()
    check_orders()
    check_unit_rules()
    return 0
