import game
import experiment_types

# Where do armies go?
# How often an army entered each hex of the board.
fun experiment_marches(Game g, Vector<AnyGameAction> moves) -> Heatmap:
    let result : Heatmap
    result.width = 21
    result.height = 14
    result.cells = HeatmapCells::hexes
    let i = 0
    while i != HEXES:
        if !is_land(i):
            result.leave_out(i % COLUMNS, i / COLUMNS)
        i = i + 1
    for move in moves:
        if move is GameMarch:
            result.add(move.to.value % COLUMNS, move.to.value / COLUMNS)
    return result
