import game
import outlines

# Where things are on the map of the screen, in pixels.

cls Pixel:
    Int x
    Int y

fun pixel(Int x, Int y) -> Pixel:
    let place : Pixel
    place.x = x
    place.y = y
    return place

fun digits(String text, Int start) -> Int:
    let number = 0
    let i = start + 0
    while i != start + 4:
        number = (number * 10) + int(text.get(i)) - 48
        i = i + 1
    return number

# Where armies stand in a region, on the map of the screen. outlines.rl is made by tools/make_board.py.
fun region_pixel(Int region) -> Pixel:
    let text = center_text()
    return pixel(digits(text, region * 8), digits(text, (region * 8) + 4))

# Discs in the same region stand side by side, in rows of three. A number says how many cards the unit has, if it is more than one.
fun disc_at(Game game, Int disc) -> Pixel { game.t.players != 0, game.t.discs[disc].count != 0 }:
    let before = 0
    let i = disc - (disc % EACH)
    while i != disc:
        if game.t.discs[i].count != 0 and game.t.discs[i].region == game.t.discs[disc].region:
            before = before + 1
        i = i + 1
    let place = region_pixel(game.t.discs[disc].region)
    return pixel(place.x + 16 + ((before % 3) * 38), place.y + ((before / 3) * 38))
