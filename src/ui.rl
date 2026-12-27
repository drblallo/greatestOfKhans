import game
import texts
import ui.scene

# images/steppe.jpg is the part of the map that part one uses, shown 1500 pixels wide. tools/make_images.js cuts it out.
cls Pixel:
    Int x
    Int y

fun pixel(Int x, Int y) -> Pixel:
    let place : Pixel
    place.x = x
    place.y = y
    return place

# board_data.rl counts in pixels of the whole map at 1600 wide.
fun region_pixel(Int region) -> Pixel:
    return pixel((BOARD.x[region] * 10746) / 10000, (BOARD.y[region] * 10746) / 10000)

# ---- piles of cards on the map

cls Pile:
    Int region
    Int count

cls Piles:
    Pile[58] list

fun piles_shown(Game game) -> Piles:
    let shown : Piles
    let i = 0
    while i != REGIONS:
        shown.list[i].region = i
        i = i + 1
    if game.t.players != 0:
        i = 0
        while i != COPIES:
            let place = game.t.place[i].value + 0
            if place < REGIONS:
                shown.list[place].count = shown.list[place].count + 1
            i = i + 1
    return shown

fun pile_at(Game game, Int region) -> Pixel { game.t.players != 0, count_in(game.t, region) != 0 }:
    let place = region_pixel(region)
    return pixel(place.x - 26, place.y)

using PileLook = Layers<
    Picture<"cards/back.webp", 30, 42>,
    Boxed<Area{width: 30, height: 42, centered: true}, WithSizes<Sizes{font: 17, weight: bold, color: Rgb{r: 150, g: 38, b: 26}}, Field<"count", Label<Text{}>>>>
>

# ---- armies

cls Token:
    Int army
    Int owner
    Bool hurt

cls Tokens:
    Token[29] list

fun tokens_shown(Game game) -> Tokens:
    let shown : Tokens
    let i = 0
    while i != ARMIES:
        shown.list[i].army = i
        shown.list[i].owner = -1
        if game.t.players != 0 and game.t.armies[i].owner != NOBODY:
            shown.list[i].owner = game.t.warlords[game.t.armies[i].owner].people
            shown.list[i].hurt = game.t.armies[i].hurt
        i = i + 1
    return shown

# Armies in the same region stand side by side, in rows of three.
fun token_at(Game game, Int army) -> Pixel { game.t.players != 0, game.t.armies[army].owner != NOBODY }:
    let before = 0
    let i = 0
    while i != army:
        if game.t.armies[i].owner != NOBODY and game.t.armies[i].region == game.t.armies[army].region:
            before = before + 1
        i = i + 1
    let place = region_pixel(game.t.armies[army].region)
    return pixel(place.x + 18 + ((before % 3) * 44), place.y + ((before / 3) * 44))

fun people_color(Int people) -> Rgb:
    if people == 0:
        return rgb(30, 100, 190)
    if people == 1:
        return rgb(190, 40, 30)
    if people == 2:
        return rgb(30, 130, 70)
    if people == 3:
        return rgb(130, 60, 165)
    return rgb(70, 60, 50)

fun token_color(Token token) -> Rgb:
    return people_color(token.owner)

fun token_radius(Token token) -> Int:
    return 24

fun token_edge(Token token) -> Int:
    return 26

fun token_file(Token token) -> String:
    return card_file(token.army)

fun is_hurt(Token token) -> Bool:
    return token.hurt

using Face = Computed<token_file, PictureOf<"tokens/{}.webp", 40, 40>>
# The ring has the color of the warlord. The edge is cream, or red for a hurt general.
using TokenLook = Tinted<token_color, When<is_hurt,
    Disc<token_edge, Circle{color: Rgb{r: 255, g: 40, b: 20}}, Disc<token_radius, Circle{color: tint}, Layers<Face, Boxed<Area{width: 40, height: 15, centered: true, radius: 4, color: Rgb{r: 200, g: 20, b: 10}}, WithSizes<Sizes{font: 12, weight: bold, color: Rgb{r: 255, g: 255, b: 255}}, Caption<"hurt">>>>>>,
    Disc<token_edge, Circle{color: Rgb{r: 243, g: 234, b: 210}}, Disc<token_radius, Circle{color: tint}, Face>>>>

# ---- cards in hand, or those that a warlord looks at while buying

cls CardShown:
    Int kind

cls CardsShown:
    CardShown[4] list

# Whose cards somebody sees who looks at the screen: their own, or those of whoever has to choose.
fun seat_seen(Game game, Int viewer) -> Int:
    if viewer >= 0 or viewer == -1:
        return viewer
    return game.acting

fun may_choose(Game game, Int viewer) -> Bool:
    return !game.is_done() and game.acting != -1 and (viewer == game.acting or viewer == -2)

fun looks_at_pile(Game game, Int viewer) -> Bool:
    return game.t.players != 0 and game.t.act_code == BUY and seat_seen(game, viewer) == game.t.turn and game.t.looked[0].value != -1

fun hand_shown(Game game, Int viewer) -> CardsShown:
    let shown : CardsShown
    let i = 0
    let seat = seat_seen(game, viewer)
    while i != 4:
        shown.list[i].kind = -1
        if looks_at_pile(game, viewer):
            if game.t.looked[i].value != -1:
                shown.list[i].kind = kind_of(game.t.looked[i].value)
        else if game.t.players != 0 and seat >= 0 and seat < game.t.players:
            if game.t.warlords[seat].hand[i].value != -1:
                shown.list[i].kind = kind_of(game.t.warlords[seat].hand[i].value)
        i = i + 1
    return shown

fun has_card(CardShown card) -> Bool:
    return card.kind != -1

fun shown_file(CardShown card) -> String:
    return card_file(card.kind)

fun commit_at(Game game, Int slot) -> Pixel:
    return pixel(135 + (slot * 276), 186)

fun buy_at(Game game, Int slot) -> Pixel:
    return commit_at(game, slot)

fun count_actions(Int kind) -> Int:
    let count = 0
    while count != 4 and action_of(kind, count) != 0:
        count = count + 1
    return count

# The middle of an action box, as docs/cards/make_cards.py draws it on a card that is 630 wide.
fun action_at(Game game, Int slot, Int choice) -> Pixel:
    let kind = kind_of(game.t.warlords[game.t.turn].hand[slot].value)
    let left = slot * 276
    let count = count_actions(kind)
    if choice >= count:
        return pixel(left + 135, 290)
    let wide = (570 / count) - 8
    return pixel(left + (((34 + (choice * (wide + 8)) + (wide / 2)) * 270) / 630), 237)

using CardLook = When<has_card, Computed<shown_file, PictureOf<"cards/{}.webp", 270, 377>>, Boxed<Area{width: 270, height: 377, radius: 12, border: Rgb{r: 70, g: 92, b: 82}}, Caption<"">>>

# ---- the screen

using Spot = Ring<Circle{radius: 30, width: 5, color: Rgb{r: 255, g: 205, b: 60}}>
using Foe = Ring<Circle{radius: 30, width: 5, color: Rgb{r: 235, g: 40, b: 20}}>
using CardFrame = Boxed<Area{width: 270, height: 377, radius: 12, border: Rgb{r: 255, g: 205, b: 60}}, Caption<"">>
using ActionFrame = Boxed<Area{width: 58, height: 36, radius: 5, border: Rgb{r: 235, g: 150, b: 20}}, Caption<"">>
# The color of a warlord in the list beside the cards
cls NewsLine:
    String text

cls NewsLines:
    NewsLine[10] list

fun news_shown(Game game) -> NewsLines:
    let shown : NewsLines
    let i = 0
    while i != 10:
        shown.list[i].text = news_text(game.t.news[i])
        i = i + 1
    return shown

fun has_text(NewsLine line) -> Bool:
    return line.text.size() != 0

fun row_color(Game game, Int seat) -> Rgb:
    return people_color(game.t.warlords[seat].people)

fun army_spot(Game game, Int army) -> Pixel { game.t.players != 0, game.t.armies[army].owner != NOBODY }:
    return token_at(game, army)

fun region_spot(Game game, Int region) -> Pixel:
    return region_pixel(region)

using Choices = Wrap<370, LegalButtons<GameEndTurn, GameBuyNothing, GameHealNobody, GameStopAttacking, GameCharge, GameHoldBack, GameKhanStays, GameKeepGeneral, GameSendGeneralHome, GamePayThem, GameGetHurt, GameStay, GameScoutNowhere>>

fun row_text_0(Game game) -> String { game.t.players > 0 }:
    return row_text(game, 0)
fun row_text_1(Game game) -> String { game.t.players > 0 }:
    return row_text(game, 1)
fun row_text_2(Game game) -> String { game.t.players > 0 }:
    return row_text(game, 2)
fun row_text_3(Game game) -> String { game.t.players > 3 }:
    return row_text(game, 3)
fun row_color_0(Game game) -> Rgb { game.t.players > 0 }:
    return row_color(game, 0)
fun row_color_1(Game game) -> Rgb { game.t.players > 0 }:
    return row_color(game, 1)
fun row_color_2(Game game) -> Rgb { game.t.players > 0 }:
    return row_color(game, 2)
fun row_color_3(Game game) -> Rgb { game.t.players > 3 }:
    return row_color(game, 3)


map to_theme:
    Game -> Theme<Colors{
        background: Rgb{r: 38, g: 53, b: 47},
        text: Rgb{r: 243, g: 234, b: 210},
        button: Rgb{r: 150, g: 38, b: 26}
    }>

map to_scene:
    Game -> Column<
        Layers<
            Picture<"steppe.jpg", 1500, 677>,
            Computed<piles_shown, Field<"list", PlacedAt<pile_at>>>,
            Computed<tokens_shown, Field<"list", Glides<350, PlacedAt<token_at>>>>,
            When<may_choose, Layers<
                ActionSpotsAt<GameMoveTo, region_spot, Spot>,
                ActionSpotsAt<GameRetreatTo, region_spot, Spot>,
                ActionSpotsAt<GameRideOn, region_spot, Spot>,
                ActionSpotsAt<GameKhanLeaves, region_spot, Spot>,
                ActionSpotsAt<GameScout, region_spot, Spot>,
                ActionSpotsAt<GameUseArmy, army_spot, Spot>,
                ActionSpotsAt<GameHeal, army_spot, Spot>,
                ActionSpotsAt<GameAttack, army_spot, Foe>
            >>
        >,
        Row<
            Layers<
                Computed<hand_shown, Field<"list", Grid<4>>>,
                When<may_choose, Layers<
                    ActionSpotsAt<GameCommit, commit_at, CardFrame>,
                    ActionSpotsAt<GameBuyCard, buy_at, CardFrame>,
                    ActionSpotsAt<GamePlayCard, action_at, ActionFrame>
                >>
            >,
            Column<
                WithSizes<Sizes{font: 18, weight: bold, color: Rgb{r: 255, g: 215, b: 110}}, Computed<prompt, Paragraph<370>>>,
                When<may_choose, Choices>,
                WithSizes<Sizes{font: 15, color: Rgb{r: 255, g: 255, b: 255}}, Column<
                    Tinted<row_color_0, Boxed<Area{width: 370, padding: 4, radius: 5, color: tint}, Computed<row_text_0, Label<Text{}>>>>,
                    Tinted<row_color_1, Boxed<Area{width: 370, padding: 4, radius: 5, color: tint}, Computed<row_text_1, Label<Text{}>>>>,
                    Tinted<row_color_2, Boxed<Area{width: 370, padding: 4, radius: 5, color: tint}, Computed<row_text_2, Label<Text{}>>>>,
                    Tinted<row_color_3, Boxed<Area{width: 370, padding: 4, radius: 5, color: tint}, Computed<row_text_3, Label<Text{}>>>>
                >>,
                WithSizes<Sizes{font: 14, gap: 3}, Column<Computed<memory, Paragraph<370>>, Computed<news_shown, Field<"list", List<>>>>>
            >
        >
    >
    Pile -> PileLook
    Token -> TokenLook
    CardShown -> CardLook
    NewsLine -> When<has_text, Field<"text", Label<Text{}>>>
