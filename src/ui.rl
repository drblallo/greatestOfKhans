import game
import ui.scene

# images/board.jpg is docs/map/board.svg, 3340 by 2015 map units, shown 1600 pixels wide.
cls Pixel:
    Int x
    Int y

# The middle of a hex. In map units the first one is at 183.75, 191.2, a hex is 145 wide, and rows are 125.57 apart.
fun hex_pixel(Int hex) -> Pixel:
    let pixel : Pixel
    let column = hex % COLUMNS
    let row = hex / COLUMNS
    let x = 18375 + (column * 14500) + ((row % 2) * 7250)
    let y = 19120 + (row * 12557)
    pixel.x = (x * 16) / 3340
    pixel.y = (y * 16) / 3340
    return pixel

fun target_at(Game game, Int hex) -> Pixel:
    return hex_pixel(hex)

fun army_at(Game game, Int army) -> Pixel { game.acting != -1, army < game.players.value }:
    return hex_pixel(game.armies[army].value)

cls Army:
    Int player
    Bool acting

cls Armies:
    Army[4] list

fun armies_shown(Game game) -> Armies:
    let shown : Armies
    let i = 0
    while i != 4:
        shown.list[i].player = i
        shown.list[i].acting = i == game.acting and !game.is_done()
        i = i + 1
    return shown

fun army_color(Army army) -> Rgb:
    if army.player == 0:
        return rgb(38, 92, 168)
    if army.player == 1:
        return rgb(158, 34, 26)
    if army.player == 2:
        return rgb(36, 110, 66)
    return rgb(112, 58, 134)

fun number_of(Army army) -> Int:
    return army.player + 1

fun token_radius(Army army) -> Int:
    return 19

fun halo_radius(Army army) -> Int:
    if army.acting:
        return 26
    return 22

# Gold around the army whose turn it is, cream around the others.
fun halo_color(Army army) -> Rgb:
    if army.acting:
        return rgb(240, 190, 70)
    return rgb(243, 234, 210)

fun status(Game game) -> String:
    if game.is_done():
        return "The test of the board is over"s
    if game.acting < 0:
        return "Test of the board: how many warlords?"s
    let here = game.armies[game.acting].value
    let text = "Test of the board, round "s + to_string(game.round.value + 1) + " of 10.  Warlord "s + to_string(game.acting + 1) + ", "s + ground_name(here)
    let name = hex_name(here)
    if name.size() != 0:
        text = text + " ("s + name + ")"s
    return text + ". Click a hex beside your army, or rest."s

using Token = Tinted<halo_color, Disc<halo_radius, Circle{color: tint},
    Tinted<army_color, Disc<token_radius, Circle{color: tint}, WithSizes<Sizes{color: Rgb{r: 255, g: 255, b: 255}}, Computed<number_of, Label<Text{}>>>>>>>

map to_theme:
    Game -> Theme<Colors{
        background: Rgb{r: 38, g: 53, b: 47},
        text: Rgb{r: 243, g: 234, b: 210},
        button: Rgb{r: 150, g: 38, b: 26}
    }>

map to_scene:
    Game -> Column<
        Computed<status, Label<Text{}>>,
        Layers<
            Picture<"board.jpg", 1600, 965>,
            ActionSpotsAt<GameMarch, target_at, Ring<Circle{radius: 26, width: 4, color: Rgb{r: 240, g: 190, b: 70}}>>,
            Computed<armies_shown, Field<"list", PlacedAt<army_at>>>
        >,
        LegalButtons<GameSetPlayersCount, GameRest>
    >
    Army -> Token
