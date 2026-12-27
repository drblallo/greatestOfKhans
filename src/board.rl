import bounded_arg
import board_data
import string

# The board: 21 columns and 14 rows of hexes with a corner at the top. Rows 1, 3, 5... stand half a hex further right.
# Hexes are numbered from the top left, row by row. Directions: 0 east, 1 south-east, 2 south-west, 3 west, 4 north-west, 5 north-east.
const COLUMNS = 21
const ROWS = 14
const HEXES = 294

using HexId = BInt<0, 294>

# What a hex is. The order is that of ground_text in board_data.rl.
const OFF_BOARD = 0
const SEA = 1
const PLAIN = 2
const MOUNTAIN = 3
const DESERT = 4
const FOREST = 5

# Whose land it is, as in realm_text.
const NOWHERE = 0
const STEPPE = 1
const JIN = 2
const XIA = 3
const KORYO = 4

cls Board:
    Int[294] ground
    Int[294] realm
    Int[294] wall
    Int[294] old_wall
    Int[294] road
    Int[294] trail

fun digit(String text, Int at) -> Int:
    return int(text.get(at)) - 48

fun make_board() -> Board:
    let board : Board
    let ground = ground_text()
    let realm = realm_text()
    let wall = wall_text()
    let old_wall = old_wall_text()
    let road = road_text()
    let trail = trail_text()
    let i = 0
    while i != 294:
        let k = i * 2
        board.ground[i] = digit(ground, i)
        board.realm[i] = digit(realm, i)
        board.wall[i] = (digit(wall, k) * 8) + digit(wall, k + 1)
        board.old_wall[i] = (digit(old_wall, k) * 8) + digit(old_wall, k + 1)
        board.road[i] = (digit(road, k) * 8) + digit(road, k + 1)
        board.trail[i] = (digit(trail, k) * 8) + digit(trail, k + 1)
        i = i + 1
    return board

# Made once. It never changes, so it isn't part of the state of the game.
const BOARD = make_board()

fun ground_of(Int hex) -> Int:
    return BOARD.ground[hex]

fun realm_of(Int hex) -> Int:
    return BOARD.realm[hex]

# An army can stand on every hex but the sea and those under the key.
fun is_land(Int hex) -> Bool:
    return BOARD.ground[hex] >= PLAIN

# The hex next to this one, or -1 beyond the edge of the map.
fun neighbour(Int hex, Int direction) -> Int:
    let column = hex % COLUMNS
    let row = hex / COLUMNS
    let odd = row % 2
    if direction == 0:
        column = column + 1
    else if direction == 3:
        column = column - 1
    else:
        # Going up or down, a hex in an odd row stands further right.
        if direction == 1 or direction == 5:
            column = column + odd
        else:
            column = column - 1 + odd
        if direction == 1 or direction == 2:
            row = row + 1
        else:
            row = row - 1
    if column < 0 or column >= COLUMNS or row < 0 or row >= ROWS:
        return -1
    return (row * COLUMNS) + column

# The direction from one hex to the one beside it, or -1 if they aren't neighbours.
fun direction_to(Int from, Int to) -> Int:
    let k = 0
    while k != 6:
        if neighbour(from, k) == to:
            return k
        k = k + 1
    return -1

fun are_neighbours(Int from, Int to) -> Bool:
    return direction_to(from, to) != -1

fun has_direction(Int directions, Int direction) -> Bool:
    let left = directions + 0
    let k = 0
    while k != direction:
        left = left / 2
        k = k + 1
    return left % 2 == 1

# What lies between two neighbours: the Jin border wall, an old earth wall, a road, or a steppe trail.
fun wall_between(Int from, Int to) -> Bool:
    let k = direction_to(from, to)
    return k != -1 and has_direction(BOARD.wall[from], k)

fun old_wall_between(Int from, Int to) -> Bool:
    let k = direction_to(from, to)
    return k != -1 and has_direction(BOARD.old_wall[from], k)

fun road_between(Int from, Int to) -> Bool:
    let k = direction_to(from, to)
    return k != -1 and has_direction(BOARD.road[from], k)

fun trail_between(Int from, Int to) -> Bool:
    let k = direction_to(from, to)
    return k != -1 and has_direction(BOARD.trail[from], k)

fun ground_name(Int hex) -> String:
    let ground = ground_of(hex)
    if ground == PLAIN:
        return "open land"s
    if ground == MOUNTAIN:
        return "mountains"s
    if ground == DESERT:
        return "desert"s
    if ground == FOREST:
        return "forest"s
    return "sea"s
