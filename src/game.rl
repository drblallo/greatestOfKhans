import action
import bounded_arg
import board

# The greatest of Khans. So far this is only a test of the board: every warlord has one army, and moves it by one hex or
# rests. None of it is a rule that the designer has given. It ends after ten rounds without a winner.
const TEST_ROUNDS = 10

# Where the armies stand at the start of the test.
fun test_camp(Int player) -> Int:
    if player == 0:
        return MONGOLS
    if player == 1:
        return KEREYIT
    if player == 2:
        return NAIMAN
    return MERKIT

fun has_army(HexId[4] armies, Int players, Int hex) -> Bool:
    let i = 0
    while i != players:
        if armies[i].value == hex:
            return true
        i = i + 1
    return false

@classes
act play() -> Game:
    frm acting = -1
    act set_players_count(frm BInt<3, 5> players)
    frm armies : HexId[4]
    frm round : BInt<0, 11>
    let i = 0
    while i != 4:
        armies[i].value = test_camp(i)
        i = i + 1
    acting = 0
    while round.value != TEST_ROUNDS:
        actions:
            act march(HexId to) {
                is_land(to.value),
                are_neighbours(armies[acting].value, to.value),
                !has_army(armies, players.value, to.value)
            }
                armies[acting].value = to.value
            act rest()
        acting = acting + 1
        if acting == players.value:
            acting = 0
            round.value = round.value + 1
