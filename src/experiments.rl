import game
import texts
import experiment_types

# Who becomes khan of khans?
# Which people the winner led. In a game of four, a quarter each is fair. In a game of three, one people has no khan.
fun experiment_winners(Game g, Vector<AnyGameAction> moves) -> Percentage:
    let result : Percentage
    result.unit = "games"s
    if g.is_done():
        result.add(people_name(g.t.warlords[g.t.winner].people))
    return result

# How do warlords get people?
# How often each of these was chosen.
fun experiment_ways(Game g, Vector<AnyGameAction> moves) -> Percentage:
    let result : Percentage
    result.unit = "choices"s
    for move in moves:
        if move is GameBuyCard:
            result.add("Bought a card"s)
        if move is GameBuyNothing:
            result.add("Looked and bought nothing"s)
        if move is GameKeepGeneral:
            result.add("Kept a captured general"s)
    return result

# How many rounds does a game last?
# From round 9 on, the assembly takes a standard each round.
fun experiment_rounds(Game g, Vector<AnyGameAction> moves) -> Distribution:
    let result : Distribution
    result.add(g.t.round)
    return result
