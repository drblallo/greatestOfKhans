import game

fun hex(Int id) -> HexId:
    let h : HexId
    h.value = id
    return h

fun start(Int count) -> Game:
    let g = play()
    let players : BInt<3, 5>
    players.value = count
    assert(can g.set_players_count(players), "Three or four can play")
    g.set_players_count(players)
    return g

# Neighbours, walls and roads read the same from both sides.
fun check_board():
    let land = 0
    let i = 0
    while i != HEXES:
        if is_land(i):
            land = land + 1
            assert(realm_of(i) != NOWHERE, "Land belongs somewhere")
        let k = 0
        while k != 6:
            let other = neighbour(i, k)
            if other != -1:
                assert(neighbour(other, (k + 3) % 6) == i, "There and back")
                assert(wall_between(i, other) == wall_between(other, i), "Wall from both sides")
                assert(old_wall_between(i, other) == old_wall_between(other, i), "Old wall from both sides")
                assert(road_between(i, other) == road_between(other, i), "Road from both sides")
                assert(trail_between(i, other) == trail_between(other, i), "Trail from both sides")
            k = k + 1
        i = i + 1
    assert(land == 258, "Hexes of land")
    assert(neighbour(0, 3) == -1 and neighbour(0, 4) == -1 and neighbour(0, 5) == -1, "The top left corner")
    assert(neighbour(0, 1) == 21 and neighbour(21, 1) == 43 and neighbour(21, 5) == 1, "Rows are shifted")
    assert(neighbour(293, 0) == -1 and !are_neighbours(20, 21), "Rows don't wrap around")

# Every hex of land can be reached from every other.
fun check_connected():
    let seen : Bool[294]
    let found : Vector<Int>
    found.append(MONGOLS + 0)
    seen[MONGOLS] = true
    let at = 0
    while at != found.size():
        let here = found.get(at) + 0
        let k = 0
        while k != 6:
            let other = neighbour(here, k)
            if other != -1:
                if is_land(other) and !seen[other]:
                    seen[other] = true
                    found.append(other)
            k = k + 1
        at = at + 1
    assert(found.size() == 258, "One connected land")

fun check_places():
    assert(realm_of(ZHONGDU) == JIN and realm_of(JUYONG_PASS) == JIN and realm_of(MONGOLS) == STEPPE, "Who rules where")
    assert(road_between(ZHONGDU, JUYONG_PASS), "The road through the pass")
    assert(hex_name(ZHONGDU) == "Zhongdu"s and hex_name(0) == ""s, "Names")

fun check_turns():
    let g = play()
    assert(!(can g.rest()) and g.acting == -1, "First the number of players")
    g = start(3)
    assert(g.acting == 0 and g.armies[0].value == MONGOLS, "Opening")
    let east = neighbour(MONGOLS, 0)
    assert(can g.march(hex(east)), "One hex")
    assert(!(can g.march(hex(neighbour(east, 0)))), "Not two")
    assert(!(can g.march(hex(MONGOLS))), "Not to where it is")
    g.march(hex(east))
    assert(g.armies[0].value == east and g.acting == 1, "The next warlord")
    g.rest()
    g.rest()
    assert(g.acting == 0 and g.round.value == 1, "The next round")
    # No army enters the sea, or a hex with another army.
    let shore = 0
    while is_land(shore) or ground_of(shore) != SEA:
        shore = shore + 1
    let beside = 0
    while !(is_land(beside) and are_neighbours(beside, shore)):
        beside = beside + 1
    g.armies[0].value = beside
    assert(!(can g.march(hex(shore))), "Not into the sea")
    g.armies[0].value = MONGOLS
    g.armies[1].value = east
    assert(!(can g.march(hex(east))), "Not onto another army")
    let turns = 0
    while !g.is_done():
        g.rest()
        turns = turns + 1
    assert(turns == 27, "Ten rounds of three")

fun main() -> Int:
    check_board()
    check_connected()
    check_places()
    check_turns()
    return 0
