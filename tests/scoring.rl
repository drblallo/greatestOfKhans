import training
import invariants

# Nobody does anything until the game ends. With silver, everybody can pay the horde.
fun idle(Bool rich) -> Game:
    let g = start(3, 9)
    let i = 0
    while !g.is_done():
        if get_current_player(g) == -1:
            i = 0
            while rich and i != 3:
                g.t.warlords[i].silver = 50 + i
                i = i + 1
            g.draw_cards(luck_of(g.t.round))
        else if can g.end_turn():
            g.end_turn()
        else:
            let slot : Slot
            while !(can g.commit(slot)):
                slot.value = slot.value + 1
            g.commit(slot)
    assert(get_current_player(g) == -4, "Finished")
    assert(score(g, 0) + score(g, 1) + score(g, 2) == 1.0 and score(g, g.t.winner) == 1.0, "The last khan wins")
    return g

fun main() -> Int:
    let count = get_num_players()
    assert(count.min == 3 and count.max == 4, "Three or four players")
    assert(get_current_player(play()) == -1, "The number of players comes first")
    let g = start(3, 9)
    assert(get_current_player(g) == 0 and score(g, 0) == 0.0, "Nobody has won yet")
    let i = 0
    while i != 3:
        assert(get_current_player(g) == i, "Commits go around")
        let first : Slot
        g.commit(first)
        i = i + 1
    g = idle(true)
    assert(g.t.round == LAST_ROUND and g.t.warlords[0].playing and g.t.warlords[1].playing, "The last round")
    g = idle(false)
    assert(g.t.round < 6, "Hordes that get nothing leave their khans")
    return 0
