import guided
import raw

fun main() -> Int:
    let input : Vector<Byte>
    assert(decode_moves(input).acting == -1, "Empty input")
    input.append(byte(1))
    assert(decode_moves(input).acting == -1, "Truncated action")
    assert(walk(input, true).t.players == 0, "Still shuffling")
    let i = 0
    while i != 6000:
        input.append(byte((i * 37) % 100))
        i = i + 1
    let g = walk(input, false)
    assert(g.is_done() and g.t.winner >= 0, "Through a whole game")
    let encoded : Vector<Byte>
    let commit : GameCommit
    let any : AnyGameAction
    any = commit
    append_to_byte_vector(any, encoded)
    assert(decode_moves(encoded, after_setup()).acting == 1, "Replay from setup")
    return 0
