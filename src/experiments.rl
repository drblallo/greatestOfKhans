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

# What do generals and units do?
# How often each of these was chosen.
fun experiment_ways(Game g, Vector<AnyGameAction> moves) -> Percentage:
    let result : Percentage
    result.unit = "choices"s
    for move in moves:
        if move is GameBuyCard:
            result.add("Bought a card"s)
        if move is GameBuyNothing:
            result.add("Looked and bought nothing"s)
        if move is GameAttack:
            result.add("Attacked or shot"s)
        if move is GameBuyOff:
            result.add("Bought off an enemy unit"s)
    return result

# How many units does a game cost?
# Units lost in fights by all khans. Every third unit that a khan loses costs him a standard.
fun experiment_lost(Game g, Vector<AnyGameAction> moves) -> Distribution:
    let result : Distribution
    let count = 0
    let i = 0
    while i != g.t.players:
        count = count + g.t.warlords[i].lost
        i = i + 1
    result.add(count)
    return result

# How many rounds does a game last?
# After round 40, the khan with the most standards wins.
fun experiment_rounds(Game g, Vector<AnyGameAction> moves) -> Distribution:
    let result : Distribution
    result.add(g.t.round)
    return result
