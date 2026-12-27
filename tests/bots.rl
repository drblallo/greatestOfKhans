import training
import bot
import experiments
import rng

# Whole games of the wanderer. The same moves have to give the same game again.
fun main() -> Int:
    let game = 0
    while game != 40:
        let seed = game + 1
        let rng = make_rng(seed)
        let g = play()
        let players : BInt<3, 5>
        players.value = 3 + (game % 2)
        g.set_players_count(players)
        let start = g
        let moves : Vector<AnyGameAction>
        let marches = 0
        while !g.is_done():
            let copy = g
            let move = bot_wanderer(copy, get_current_player(g), rng.randint(0, 1000))
            assert(can apply(move, g), "A bot chose an illegal move")
            if move is GameMarch:
                marches = marches + 1
            apply(move, g)
            moves.append(move)
        assert(moves.size() == players.value * 10, "Ten rounds")
        for move in moves:
            apply(move, start)
        let i = 0
        while i != 4:
            assert(start.armies[i].value == g.armies[i].value, "Replay")
            i = i + 1
        assert(experiment_marches(g, moves).columns.size() == marches, "Every march counts")
        game = game + 1
    return 0
