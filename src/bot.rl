import game

fun rest() -> AnyGameAction:
    let move : GameRest
    let any : AnyGameAction
    any = move
    return any

# Wanders to a region beside its army. It is only here to test the board.
fun bot_wanderer(Game g, Int player, Int luck) -> AnyGameAction:
    let k = 0
    while k != REGIONS:
        let to = (luck + k) % REGIONS
        if are_neighbours(g.armies[player].value, to):
            let move : GameMarch
            move.to.value = to
            let any : AnyGameAction
            any = move
            if can apply(any, g):
                return any
        k = k + 1
    return rest()
