import game

# Game-specific checks shared by every fuzz driver.
fun check_state(Game g):
    if g.acting == -1:
        return
    assert(g.is_done() == (g.round.value == TEST_ROUNDS), "End condition")
    assert(g.acting >= 0 and g.acting < g.players.value, "Somebody's turn")
    assert(g.is_done() or can g.rest(), "Stuck game")
    let i = 0
    while i != g.players.value:
        assert(is_land(g.armies[i].value), "Armies stand on land")
        let k = i + 1
        while k != g.players.value:
            assert(g.armies[i].value != g.armies[k].value, "One army in a hex")
            k = k + 1
        i = i + 1

fun check_transition(Game before, Game after):
    if before.acting != -1:
        let i = 0
        while i != before.players.value:
            let from = before.armies[i].value
            let to = after.armies[i].value
            assert(from == to or (i == before.acting and are_neighbours(from, to)), "Only the acting army moves, by one hex")
            i = i + 1
    check_state(after)

fun after_setup() -> Game:
    let g = play()
    let players : BInt<3, 5>
    players.value = 4
    g.set_players_count(players)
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
