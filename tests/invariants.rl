import game

# Game-specific checks shared by every fuzz driver.
fun check_state(Game g):
    if g.t.players == 0:
        return
    ref t = g.t
    assert(g.is_done() == t.over, "End condition")
    assert(g.is_done() or (g.acting >= -1 and g.acting < t.players), "Somebody's turn")
    assert(t.round <= LAST_ROUND, "Every game ends")
    let hands : Int[4]
    let held_cards : Bool[160]
    let i = 0
    while i != t.players:
        let k = 0
        while k != 4:
            if t.warlords[i].hand[k].value != -1:
                assert(!held_cards[t.warlords[i].hand[k].value], "A card is in hand once")
                held_cards[t.warlords[i].hand[k].value] = true
                assert(t.place[t.warlords[i].hand[k].value].value == spot_of(i, HAND), "Cards in hand")
                hands[i] = hands[i] + 1
            k = k + 1
        if t.warlords[i].committed.value != -1:
            hands[i] = hands[i] + 1
        i = i + 1
    i = 0
    while i != COPIES:
        let place = t.place[i].value + 0
        assert(place >= 0 and place < PILE + 16 and place != 62 and place != 63, "Every card is somewhere")
        assert(place != LOOKED or t.act_code == BUY or t.act_code == SORT, "Nobody forgets cards that were looked at")
        let owner = NOBODY + 0
        if place < REGIONS:
            assert(CARDS.kind[kind_of(i)] != KHAN and kind_of(i) != EXHAUSTION, "Only people wait in a region")
            assert(realm_of(place) == STEPPE, "Only the steppe has piles")
        if place == PLAYED:
            assert(t.card == i, "The card that is played")
            owner = t.turn + 0
        if place >= PILE:
            owner = (place - PILE) / 4
            assert(owner < t.players, "A seat that plays")
            if place == spot_of(owner, HAND):
                hands[owner] = hands[owner] - 1
        if owner != NOBODY:
            assert(t.warlords[owner].playing, "Who is out has no cards")
        if i < DISCS and (place != LOOKED or t.act_code != SORT):
            assert(t.discs[i].owner == owner, "A card and its disc belong together")
            assert(t.discs[i].kind == kind_of(i) and t.discs[i].id == i, "A disc keeps its kind")
        i = i + 1
    i = 0
    while i != t.players:
        ref w = t.warlords[i]
        assert(hands[i] == 0, "The hand, and what is committed")
        assert(w.silver >= 0, "No debts")
        assert(w.playing == (w.standards > 0), "Standards keep a khan in the game")
        assert(w.playing == (t.discs[w.people].owner == i), "The khan is on the board")
        assert(!w.playing or w.standards + (w.lost / ROUT) <= STANDARDS, "Three lost units cost a standard")
        i = i + 1
    i = 0
    while i != DISCS:
        ref a = t.discs[i]
        let stack = 0
        let first = true
        if a.owner != NOBODY:
            assert(t.warlords[a.owner].playing and realm_of(a.region) == STEPPE, "Discs stay on the steppe")
            assert(a.people == t.warlords[a.owner].people, "The colour of the owner")
            let k = 0
            while k != DISCS:
                if t.discs[k].owner != NOBODY and t.discs[k].region == a.region:
                    assert(t.discs[k].owner == a.owner, "Enemies don't share a region")
                    if t.discs[k].kind == a.kind:
                        stack = stack + 1
                        if k < i:
                            first = false
                k = k + 1
        if !first:
            stack = 0
        assert(a.count == stack, "The first disc of a stack stands for all")
        i = i + 1

fun check_transition(Game before, Game after):
    let i = 0
    while i != 4:
        assert(before.t.players == 0 or before.t.warlords[i].standards >= after.t.warlords[i].standards, "Standards don't come back")
        assert(before.t.players == 0 or before.t.warlords[i].lost <= after.t.warlords[i].lost, "Lost units don't come back")
        i = i + 1
    assert(after.t.round == before.t.round or after.t.round == before.t.round + 1, "One round at a time")
    check_state(after)

fun luck_of(Int n) -> BInt<0, 256>:
    let luck : BInt<0, 256>
    luck.value = n % 256
    return luck

fun after_setup() -> Game:
    return start(4, 7)

# A game in which everybody has drawn cards.
fun start(Int count, Int luck) -> Game:
    let g = play()
    let players : BInt<3, 5>
    players.value = count + 0
    g.set_players_count(players)
    g.shuffle_cards(luck_of(luck))
    g.deal_peoples(luck_of(luck / 256))
    g.draw_cards(luck_of(luck * 3))
    return g

# Only the reporting pass retains the actions. Normal fuzzing skips the copies.
cls<A> Trace:
    Bool enabled
    Vector<A> moves
    Vector<Int> phases
    Bool finished

    fun record(Game g, A move):
        if self.enabled:
            self.phases.append(g.resume_index)
            self.moves.append(move)
