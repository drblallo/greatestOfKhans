import game

# Game-specific checks shared by every fuzz driver.
fun check_state(Game g):
    if g.t.players == 0:
        return
    ref t = g.t
    assert(g.is_done() == t.over, "End condition")
    assert(g.is_done() or (g.acting >= -1 and g.acting < t.players), "Somebody's turn")
    assert(t.round <= FIRST_ASSEMBLY + (STANDARDS * PLAYERS), "The assembly ends every game")
    let hands : Int[4]
    let khans = 0
    let i = 0
    while i != COPIES:
        let place = t.place[i].value + 0
        assert(place >= 0 and place < PILE + 16 and place != 62 and place != 63, "Every card is somewhere")
        if place < REGIONS:
            assert(CARDS.kind[kind_of(i)] != KHAN and kind_of(i) != EXHAUSTION, "Only people wait in a region")
            assert(realm_of(place) == STEPPE, "Only the steppe has piles")
        if place >= PILE:
            let owner = (place - PILE) / 4
            assert(owner < t.players, "A seat that plays")
            assert(t.warlords[owner].playing, "Who is out has no cards")
            if place == spot_of(owner, HAND):
                hands[owner] = hands[owner] + 1
            if kind_of(i) < ARMIES:
                assert(t.armies[kind_of(i)].owner == owner, "An army and its card belong together")
        i = i + 1
    i = 0
    while i != t.players:
        ref w = t.warlords[i]
        let held = 0
        let k = 0
        while k != 4:
            if w.hand[k].value != -1:
                held = held + 1
                assert(t.place[w.hand[k].value].value == spot_of(i, HAND), "Cards in hand")
            k = k + 1
        assert(held <= hands[i] and hands[i] <= held + 1, "The hand, and what is committed")
        assert(w.silver >= 0, "No debts")
        assert(w.playing == (w.standards > 0), "Standards keep a khan in the game")
        assert(w.playing == (t.armies[w.people].owner == i), "The khan is on the board")
        i = i + 1
    i = 0
    while i != ARMIES:
        ref a = t.armies[i]
        if a.owner != NOBODY:
            assert(t.warlords[a.owner].playing and realm_of(a.region) == STEPPE, "Armies stay on the steppe")
            assert(i >= PLAYERS or !a.hurt, "Khans lose standards instead")
            let k = 0
            while k != ARMIES:
                if t.armies[k].owner != NOBODY and t.armies[k].owner != a.owner:
                    assert(t.armies[k].region != a.region or t.fighting, "Enemies don't share a region")
                k = k + 1
        i = i + 1

fun check_transition(Game before, Game after):
    let i = 0
    while i != 4:
        assert(before.t.players == 0 or before.t.warlords[i].standards >= after.t.warlords[i].standards, "Standards don't come back")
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
