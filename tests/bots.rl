import training
import bot
import experiments
import invariants
import rng

# Every experiment counts something, and those that count the same things agree.
# Returns how many orders were counted, because a short game may have none.
# Every region is on a map with nothing counted yet, so the counts are added up.
fun total(PictureHeatmap map_of) -> Float:
    let sum = 0.0
    for count in map_of.counts:
        sum = sum + count
    return sum

fun check_experiments(Game g, Vector<AnyGameAction> moves, Game start) -> Int:
    let attacks = 0
    for move in moves:
        if move is GameAttack:
            attacks = attacks + 1
    let peoples = 0.0
    for won in experiment_peoples(g, moves, start).wins:
        peoples = peoples + won
    assert(peoples == 1.0, "One winner to count")
    assert(experiment_margins(g, moves, start).values.size() == attacks, "Every attack has a margin")
    assert(experiment_attackers(g, moves, start).choices.size() == attacks and experiment_defenders(g, moves, start).choices.size() == attacks, "Two sides of each fight")
    assert(total(experiment_fight_map(g, moves, start)) == float(attacks), "Every fight is on the map")
    assert(experiment_waiting(g, moves, start).values.size() == g.t.players - 1 or g.t.round == LAST_ROUND, "Everybody else has fallen")
    let lost = 0
    let i = 0
    while i != g.t.players:
        lost = lost + g.t.warlords[i].lost + KHAN_CARDS - khan_cards(g.t, i)
        i = i + 1
    assert(experiment_lost_cards(g, moves, start).labels.size() == lost, "Every card that was lost")
    assert(experiment_paid(g, moves, start).labels.size() >= g.t.round, "Every round the hordes want their pay")
    assert(experiment_turn_order(g, moves, start).choices.size() != 0, "experiment_turn_order")
    assert(experiment_drawn(g, moves, start).labels.size() != 0, "experiment_drawn")
    assert(experiment_played(g, moves, start).choices.size() != 0, "experiment_played")
    assert(experiment_new_cards(g, moves, start).labels.size() != 0, "experiment_new_cards")
    assert(experiment_fights(g, moves, start).choices.size() != 0, "experiment_fights")
    assert(total(experiment_disc_map(g, moves, start)) > 0.0, "experiment_disc_map")
    assert(experiment_deck(g, moves, start).names.size() >= g.t.round * 4, "Two khans or more in every round, each on two lines")
    let left = experiment_khan_cards(g, moves, start)
    assert(left.names.size() == g.t.round * g.t.players * 2, "Every player in every round, also on two lines")
    assert(left.ys.get(0) == 3.0, "All khan cards at first")
    assert(experiment_silver(g, moves, start).names.size() != 0, "experiment_silver")
    assert(experiment_rounds(g, moves, start).values.size() != 0, "experiment_rounds")
    assert(experiment_lead(g, moves, start).choices.size() != 0 or g.t.round < 6, "experiment_lead")
    return experiment_orders(g, moves, start).choices.size()

# Whole games of the bots. The same moves have to give the same game again.
fun main() -> Int:
    let wins : Int[4]
    let games = 0
    let orders = 0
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
        let begin = g
        let moves : Vector<AnyGameAction>
        while !g.is_done():
            let copy = g
            let move : AnyGameAction
            let who = get_current_player(g)
            if who == -1:
                let shuffle : GameShuffleCards
                shuffle.luck.value = rng.randint(0, 64)
                move = shuffle
                if !(can apply(move, g)):
                    let cut : GameCutCards
                    cut.luck.value = shuffle.luck.value
                    move = cut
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
        if games < 8:
            orders = orders + check_experiments(g, moves, begin)
        wins[g.t.warlords[g.t.winner].people] = wins[g.t.warlords[g.t.winner].people] + 1
        rounds = rounds + g.t.round
        if moves.size() > longest:
            longest = moves.size()
        games = games + 1
    assert(orders != 0, "experiment_orders")
    print("Average rounds "s + to_string(rounds / games) + ", most moves "s + to_string(longest) + ", wins "s + to_string(wins[0]) + " "s + to_string(wins[1]) + " "s + to_string(wins[2]) + " "s + to_string(wins[3]))
    return 0
