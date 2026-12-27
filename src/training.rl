import game
import machine_learning

cls PlayersCount:
    Int min
    Int max

fun get_num_players() -> PlayersCount:
    let count : PlayersCount
    count.min = 3
    count.max = 4
    return count

fun get_current_player(Game g) -> Int:
    if g.is_done():
        return -4
    return g.acting

# The last khan wins.
fun score(Game g, Int player_id) -> Float:
    if g.is_done() and g.t.winner == player_id:
        return 1.0
    return 0.0
