import training
import bot
import experiments
import invariants
import rng

# Whole games of the bots. The same moves have to give the same game again.
fun main() -> Int:
    let wins : Int[4]
    let games = 0
    let rounds = 0
    let longest = 0
    while games != 60:
        let seed = games + 1
        let rng = make_rng(seed)
        let g = play()
        let players : BInt<3, 5>
        players.value = 3 + (games % 2)
        g.set_players_count(players)
        let start = g
        let moves : Vector<AnyGameAction>
        while !g.is_done():
            let copy = g
            let move : AnyGameAction
            let who = get_current_player(g)
            if who == -1:
                let shuffle : GameShuffleCards
                shuffle.luck.value = rng.randint(0, 256)
                move = shuffle
                if !(can apply(move, g)):
                    let deal : GameDealPeoples
                    deal.luck.value = shuffle.luck.value
                    move = deal
                if !(can apply(move, g)):
                    let draw : GameDrawCards
                    draw.luck.value = shuffle.luck.value
                    move = draw
            else if games % 3 == 0 and who == 1:
                move = bot_gatherer(copy, who, rng.randint(0, 1000))
            else:
                move = bot_warlord(copy, who, rng.randint(0, 1000))
            assert(can apply(move, g), "A bot chose an illegal move")
            let before = g
            apply(move, g)
            check_transition(before, g)
            moves.append(move)
        for move in moves:
            apply(move, start)
        assert(start.is_done() and start.t.winner == g.t.winner and start.t.round == g.t.round and start.t.seed.value == g.t.seed.value, "Replay")
        let total = 0.0
        let i = 0
        while i != players.value:
            total = total + score(g, i)
            i = i + 1
        assert(total == 1.0, "One winner")
        assert(experiment_winners(g, moves).labels.size() == 1, "One winner to count")
        wins[g.t.warlords[g.t.winner].people] = wins[g.t.warlords[g.t.winner].people] + 1
        rounds = rounds + g.t.round
        if moves.size() > longest:
            longest = moves.size()
        games = games + 1
    print("Average rounds "s + to_string(rounds / games) + ", most moves "s + to_string(longest) + ", wins "s + to_string(wins[0]) + " "s + to_string(wins[1]) + " "s + to_string(wins[2]) + " "s + to_string(wins[3]))
    return 0
