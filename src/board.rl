import bounded_arg
import board_data
import string

# The board: 58 regions, numbered as in docs/map/regions.csv. Their shapes follow the land, so each has its own neighbours.
const REGIONS = 58

using RegionId = BInt<0, 58>

# What a region mostly is, as in ground_text of board_data.rl.
const PLAIN = 1
const MOUNTAIN = 2
const DESERT = 3
const FOREST = 4

# Whose land it is, as in realm_text.
const STEPPE = 1
const JIN = 2
const XIA = 3
const KORYO = 4

# What lies on the border between two regions.
const BORDER_WALL = 0
const OLD_WALL = 1
const RIVER = 2
const ROAD = 3
const TRAIL = 4

cls Board:
    Int[58] ground
    Int[58] realm
    Int[58] x
    Int[58] y
    # For two regions a and b, at a * 58 + b: 0 if they don't touch, or 1 plus what lies between them.
    Int[3364] border
    # The neighbours of each region that are in the steppe, at region * 12, and how many there are.
    Int[696] near
    Int[58] near_count

fun digit(String text, Int at) -> Int:
    return int(text.get(at)) - 48

fun four_digits(String text, Int at) -> Int:
    return (digit(text, at) * 1000) + (digit(text, at + 1) * 100) + (digit(text, at + 2) * 10) + digit(text, at + 3)

fun make_board() -> Board:
    let board : Board
    let ground = ground_text()
    let realm = realm_text()
    let army = army_text()
    let border = border_text()
    let i = 0
    while i != 58:
        board.ground[i] = digit(ground, i)
        board.realm[i] = digit(realm, i)
        board.x[i] = four_digits(army, i * 8)
        board.y[i] = four_digits(army, (i * 8) + 4)
        i = i + 1
    i = 0
    while i != 3364:
        board.border[i] = digit(border, i)
        if board.border[i] != 0 and board.realm[i % 58] == STEPPE:
            let from = i / 58
            board.near[(from * 12) + board.near_count[from]] = i % 58
            board.near_count[from] = board.near_count[from] + 1
        i = i + 1
    return board

# Made once. It never changes, so it isn't part of the state of the game.
const BOARD = make_board()

fun ground_of(Int region) -> Int:
    return BOARD.ground[region]

fun realm_of(Int region) -> Int:
    return BOARD.realm[region]

fun are_neighbours(Int from, Int to) -> Bool:
    return BOARD.border[(from * REGIONS) + to] != 0

# How many regions of the steppe are beside a region, and which
fun near_count(Int region) -> Int:
    return BOARD.near_count[region]

fun near(Int region, Int i) -> Int:
    return BOARD.near[(region * 12) + i]

# Whether two regions touch, with a wall, river, road or trail between them.
fun lies_between(Int from, Int to, Int what) -> Bool:
    let left = BOARD.border[(from * REGIONS) + to] - 1
    if left < 0:
        return false
    let k = 0
    while k != what:
        left = left / 2
        k = k + 1
    return left % 2 == 1

fun ground_name(Int region) -> String:
    let ground = ground_of(region)
    if ground == MOUNTAIN:
        return "mountains"s
    if ground == DESERT:
        return "desert"s
    if ground == FOREST:
        return "forest"s
    return "open land"s
