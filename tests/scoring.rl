import training
import invariants

fun main() -> Int:
    let count = get_num_players()
    assert(count.min == 3 and count.max == 4, "Three or four players")
    assert(get_current_player(play()) == -1, "The number of players comes first")
    let g = start(3, 9)
    assert(get_current_player(g) == 0 and score(g, 0) == 0.0, "Nobody has won yet")
    let i = 0
    while i != 3:
        let k = 0
        assert(get_current_player(g) == i, "Commits go around")
        let first : Slot
        g.commit(first)
        i = i + 1
    # Nobody does anything, so the game ends after the last round.
    while !g.is_done():
        if get_current_player(g) == -1:
            g.draw_cards(luck_of(g.t.round))
        else if can g.end_turn():
            g.end_turn()
        else:
            let slot : Slot
            while !(can g.commit(slot)):
                slot.value = slot.value + 1
            g.commit(slot)
    assert(get_current_player(g) == -4, "Finished")
    assert(g.t.round == LAST_ROUND, "The last round")
    assert(score(g, 0) + score(g, 1) + score(g, 2) == 1.0 and score(g, g.t.winner) == 1.0, "The last khan wins")
    return 0
