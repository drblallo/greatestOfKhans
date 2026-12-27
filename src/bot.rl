import game

fun rest() -> AnyGameAction:
    let move : GameRest
    let any : AnyGameAction
    any = move
    return any

# Wanders to a hex beside its army. It is only here to test the board.
fun bot_wanderer(Game g, Int player, Int luck) -> AnyGameAction:
    let k = 0
    while k != 6:
        let to = neighbour(g.armies[player].value, (luck + k) % 6)
        if to != -1:
            let move : GameMarch
            move.to.value = to
            let any : AnyGameAction
            any = move
            if can apply(any, g):
                return any
        k = k + 1
    return rest()
