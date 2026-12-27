import game
import experiment_types

# Where do armies go?
# How often an army entered each region. The rarest are added up as "Other".
fun experiment_marches(Game g, Vector<AnyGameAction> moves) -> Percentage:
    let result : Percentage
    result.unit = "marches"s
    for move in moves:
        if move is GameMarch:
            result.add(region_name(move.to.value))
    return result
