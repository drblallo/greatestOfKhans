import game

fun region(Int id) -> RegionId:
    let h : RegionId
    h.value = id
    return h

fun start(Int count) -> Game:
    let g = play()
    let players : BInt<3, 5>
    players.value = count
    assert(can g.set_players_count(players), "Three or four can play")
    g.set_players_count(players)
    return g

# Borders read the same from both sides.
fun check_borders():
    let a = 0
    while a != REGIONS:
        assert(!are_neighbours(a, a), "Not its own neighbour")
        assert(region_name(a).size() != 0, "Every region has a name")
        assert(ground_of(a) >= PLAIN and ground_of(a) <= FOREST and realm_of(a) >= STEPPE and realm_of(a) <= KORYO, "Ground and realm")
        let b = 0
        while b != REGIONS:
            assert(are_neighbours(a, b) == are_neighbours(b, a), "There and back")
            let what = 0
            while what != 5:
                assert(lies_between(a, b, what) == lies_between(b, a, what), "The same border from both sides")
                assert(are_neighbours(a, b) or !lies_between(a, b, what), "Nothing lies between regions that don't touch")
                what = what + 1
            b = b + 1
        a = a + 1

# Every region can be reached from every other.
fun check_connected():
    let seen : Bool[58]
    let found : Vector<Int>
    found.append(KELUREN + 0)
    seen[KELUREN] = true
    let at = 0
    while at != found.size():
        let here = found.get(at) + 0
        let other = 0
        while other != REGIONS:
            if are_neighbours(here, other) and !seen[other]:
                seen[other] = true
                found.append(other + 0)
            other = other + 1
        at = at + 1
    assert(found.size() == REGIONS, "One connected land")

fun check_places():
    assert(realm_of(ZHONGDU) == JIN and realm_of(KELUREN) == STEPPE, "Who rules where")
    assert(lies_between(ZHONGDU, FUZHOU, ROAD), "The road through Juyong Pass")
    assert(are_neighbours(KELUREN, LAKE_BALJUNA) and !are_neighbours(KELUREN, ZHONGDU), "Near and far")
    assert(region_name(ZHONGDU) == "Zhongdu"s, "Names")

fun check_turns():
    let g = play()
    assert(!(can g.rest()) and g.acting == -1, "First the number of players")
    g = start(3)
    assert(g.acting == 0 and g.armies[0].value == KELUREN, "Opening")
    assert(can g.march(region(LAKE_BALJUNA)), "The region beside it")
    assert(!(can g.march(region(ZHONGDU))), "Not further")
    assert(!(can g.march(region(KELUREN))), "Not to where it is")
    g.march(region(LAKE_BALJUNA))
    assert(g.armies[0].value == LAKE_BALJUNA and g.acting == 1, "The next warlord")
    g.rest()
    g.rest()
    assert(g.acting == 0 and g.round.value == 1, "The next round")
    g.armies[1].value = KELUREN
    assert(!(can g.march(region(KELUREN))), "Not onto another army")
    let turns = 0
    while !g.is_done():
        g.rest()
        turns = turns + 1
    assert(turns == 27, "Ten rounds of three")

fun main() -> Int:
    check_borders()
    check_connected()
    check_places()
    check_turns()
    return 0
