import guided
import raw

fun main() -> Int:
    let input : Vector<Byte>
    assert(decode_moves(input).acting == -1, "Empty input")
    input.append(byte(1))
    assert(decode_moves(input).acting == -1, "Truncated action")
    assert(walk(input, true).players.value == 4, "The second choice is four players")
    let i = 0
    while i != 400:
        input.append(byte(i * 7 % 100))
        i = i + 1
    assert(walk(input, false).is_done(), "Through a whole game")
    let move : GameMarch
    move.to.value = neighbour(MONGOLS, 0)
    let any : AnyGameAction
    any = move
    let encoded : Vector<Byte>
    append_to_byte_vector(any, encoded)
    assert(encoded.size() >= 8 and decode_moves(encoded, after_setup()).acting == 1, "Replay from setup")
    return 0
