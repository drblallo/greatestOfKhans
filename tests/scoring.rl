import training

fun main() -> Int:
    let g = play()
    let count = get_num_players()
    assert(count.min == 3 and count.max == 4, "Three or four players")
    assert(get_current_player(g) == -1, "The number of players comes first")
    let players : BInt<3, 5>
    players.value = 4
    g.set_players_count(players)
    let turn = 0
    while !g.is_done():
        assert(get_current_player(g) == turn % 4, "Warlords take turns")
        g.rest()
        turn = turn + 1
    assert(turn == 40 and get_current_player(g) == -4, "Finished")
    assert(score(g, 0) == 0.0 and score(g, 3) == 0.0, "Nobody wins the test")
    return 0
