import game
import texts
import outlines
import places
import effects
import ui.scene

# The screen is 1616 by 822 pixels: the question and its buttons on top, the map, the hand under it, and at the right the
# warlords, the last fight and the news. The pictures come from docs/cards/make_cards.py and tools/make_images.js.


# ---- the regions where the player can go

cls Land:
    Int region

fun lands_open(Game game) -> Vector<Land>:
    let lands : Vector<Land>
    let i = 0
    while i != REGIONS:
        let to : RegionId
        to.value = i
        if can game.move_to(to) or can game.retreat_to(to) or can game.pick_region(to) or can game.scout(to):
            let land : Land
            land.region = i
            lands.append(land)
        i = i + 1
    return lands

fun land_corners(Land land) -> Vector<Pixel>:
    let text = outline_text(land.region)
    let corners : Vector<Pixel>
    let i = 0
    while i < text.size():
        corners.append(pixel(digits(text, i), digits(text, i + 4)))
        i = i + 8
    return corners

fun map_corner(Game game, Int i) -> Pixel:
    return pixel(0, 0)

using LandLook = Layers<
    Polygon<land_corners, Stroke{color: Rgb{r: 255, g: 226, b: 110, transparency: 58}}>,
    Polygon<land_corners, Stroke{width: 3, color: Rgb{r: 255, g: 244, b: 190}}>
>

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
    return pixel(place.x - 22, place.y)

# The number is in the middle of the top card, which is a bit left of the middle of the picture.
using PileLook = Layers<
    Picture<"screen/pile.webp", 32, 42>,
    Boxed<Area{width: 27, height: 44, centered: true}, Boxed<Area{width: 20, height: 18, radius: 9, centered: true, color: Rgb{r: 26, g: 38, b: 33}}, WithSizes<Sizes{font: 20, font_name: "fonts/marcellus.ttf", color: Rgb{r: 248, g: 237, b: 208}}, Field<Pile.count, Label<Text{}>>>>>
>

# ---- discs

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

fun disc_color(Piece disc) -> Rgb:
    return people_color(disc.people)

fun disc_radius(Piece disc) -> Int:
    return 21

fun disc_edge(Piece disc) -> Int:
    if disc.kind < PLAYERS:
        return 24
    return 22

fun disc_file(Piece disc) -> String:
    return card_file(disc.kind)

fun has_more(Piece disc) -> Bool:
    return disc.count > 1

using Face = Computed<disc_file, PictureOf<"tokens/{}.webp", 36, 36>>
# The edge of a khan is wide and golden.
fun edge_color(Piece disc) -> Rgb:
    if disc.kind < PLAYERS:
        return rgb(255, 206, 84)
    return rgb(243, 234, 210)

# How many cards the unit has
using CountMark = Boxed<Area{width: 40, height: 40}, Row<Boxed<Area{width: 16, height: 10}, Caption<"">>, Boxed<Area{width: 17, height: 17, centered: true, radius: 8, color: Rgb{r: 20, g: 24, b: 22}}, WithSizes<Sizes{font: 18, font_name: "fonts/marcellus.ttf", color: Rgb{r: 255, g: 226, b: 110}}, Field<Piece.count, Label<Text{}>>>>>>
# The ring has the color of the warlord.
using DiscLook = Tinted<edge_color, Disc<disc_edge, Circle{color: tint}, Tinted<disc_color, Disc<disc_radius, Circle{color: tint}, Layers<Face, When<has_more, CountMark, Unseen>>>>>>

# The card of the disc under the mouse. Not while a card is being played, because it would cover the places to choose from.
fun disc_card(Game game, Int disc) -> String { game.t.players != 0, game.t.card == -1, disc >= 0, disc < DISCS, game.t.discs[disc].count != 0 }:
    return card_file(game.t.discs[disc].kind)

# ---- cards in hand, or those that a warlord looks at while buying

# An action on a card, and whether it can't be used now
cls ActionRow:
    Bool off

cls CardShown:
    ActionRow[4] rows
    Int kind
    Bool looked
    Bool playable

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
    return game.t.players != 0 and looked_count(game.t) != 0 and seat_seen(game, viewer) == game.t.looked[0].owner

fun hand_shown(Game game, Int viewer) -> CardsShown:
    let shown : CardsShown
    let i = 0
    let seat = seat_seen(game, viewer)
    let looks = looks_at_pile(game, viewer)
    while i != 4:
        ref card = shown.list[i]
        card.kind = -1
        card.looked = looks
        let slot : Slot
        slot.value = i
        if looks:
            if game.t.looked[i].value != -1:
                card.kind = kind_of(game.t.looked[i].value)
                card.playable = can game.buy_card(slot) or can game.discard_card(slot) or can game.put_back(slot)
        else if game.t.players != 0 and seat >= 0 and seat < game.t.players:
            if game.t.warlords[seat].hand[i].value != -1:
                card.kind = kind_of(game.t.warlords[seat].hand[i].value)
                card.playable = can game.commit(slot) or can game.end_turn()
        i = i + 1
    if !looks and seat >= 0 and can game.end_turn() and seat == game.t.turn:
        i = 0
        while i != 16:
            let slot : Slot
            slot.value = i / 4
            let choice : Slot
            choice.value = i % 4
            if shown.list[i / 4].kind != -1 and action_of(shown.list[i / 4].kind, i % 4) != 0:
                shown.list[i / 4].rows[i % 4].off = !(can game.play_card(slot, choice))
            i = i + 1
    # The card that is being played stays in sight, in the first free place.
    if !looks and game.t.players != 0 and game.t.card != -1 and seat == game.t.turn and !game.is_done():
        i = 0
        while i != 4:
            if shown.list[i].kind == -1:
                shown.list[i].kind = game.t.kind + 0
                shown.list[i].looked = true
                shown.list[i].playable = true
                return shown
            i = i + 1
    return shown

fun has_card(CardShown card) -> Bool:
    return card.kind != -1

fun shown_file(CardShown card) -> String:
    return card_file(card.kind)

fun is_playable(CardShown card) -> Bool:
    return card.playable

fun is_looked(CardShown card) -> Bool:
    return card.looked

fun commit_at(Game game, Int slot) -> Pixel:
    return pixel(152 + (slot * 312), 116)

fun buy_at(Game game, Int slot) -> Pixel:
    return commit_at(game, slot)

# The middle of an action on a card in hand, as docs/cards/make_cards.py draws it at three times the size.
fun action_at(Game game, Int slot, Int choice) -> Pixel:
    return pixel((slot * 312) + 208, 62 + (choice * 31))

using CardPicture = Computed<shown_file, PictureOf<"hand/{}.webp", 304, 232>>
using EmptyPlace = Boxed<Area{width: 304, height: 232}, Caption<"">>
using Shade = Filled<Rectangle{width: 304, height: 232, radius: 10, color: Rgb{r: 20, g: 30, b: 26, transparency: 45}}>
using LookedMark = Boxed<Area{width: 304, height: 232, radius: 10, border: Rgb{r: 255, g: 206, b: 84}}, Caption<"">>
fun is_off(ActionRow row) -> Bool:
    return row.off

using RowShades = WithSizes<Sizes{gap: 0}, Column<Boxed<Area{width: 10, height: 47}, Caption<"">>, Row<Boxed<Area{width: 121, height: 10}, Caption<"">>, WithSizes<Sizes{gap: 2}, Field<CardShown.rows, Grid<1>>>>>>
using CardLook = When<has_card, InputBlocking<Layers<CardPicture, RowShades, When<is_playable, Unseen, Shade>, When<is_looked, LookedMark, Unseen>>>, EmptyPlace>

# ---- what an action does, shown while the mouse is on it. Places count from 0 to 15, four for each card.

cls Tip:
    String title
    String text
    String why_not

fun has_tip(Game game, Int place, Int viewer) -> Bool:
    let hand = hand_shown(game, viewer)
    return hand.list[place / 4].kind != -1 and action_of(hand.list[place / 4].kind, place % 4) != 0

fun action_tip(Game game, Int place, Int viewer) -> Tip:
    let hand = hand_shown(game, viewer)
    ref card = hand.list[place / 4]
    let code = action_of(card.kind, place % 4)
    let count = 1
    if card.kind != EXHAUSTION:
        count = number_of_action(card.kind, place % 4) + 0
    let tip : Tip
    if code == ORDER:
        tip.title = order_name(card.kind)
        tip.text = card_text(card.kind)
        code = order_code(card.kind)
    else:
        tip.title = action_title(code, count)
        tip.text = action_text(card.kind, code, count)
    if card.kind == EXHAUSTION:
        tip.text = "Give back this exhaustion card."s
    if card.rows[place % 4].off:
        tip.why_not = why_not(code)
        if card.kind == JURKIN and game.t.warlords[game.t.turn].silver < 1:
            tip.why_not = "Not now: this card costs 1 silver to play."s
    return tip

fun has_reason(Tip tip) -> Bool:
    return tip.why_not.size() != 0

using TipLook = Boxed<Area{width: 320, padding: 12, radius: 9, color: Rgb{r: 246, g: 231, b: 192}, border: Rgb{r: 200, g: 150, b: 46}, shadow: 10}, WithSizes<Sizes{gap: 5, font: 24, font_name: "fonts/alegreya.ttf", color: Rgb{r: 48, g: 32, b: 20}}, Column<
    WithSizes<Sizes{font: 32, font_name: "fonts/marcellus.ttf", color: Rgb{r: 138, g: 47, b: 35}}, Field<Tip.title, Label<Text{}>>>,
    Field<Tip.text, Paragraph<296>>,
    When<has_reason, WithSizes<Sizes{color: Rgb{r: 176, g: 56, b: 38}}, Field<Tip.why_not, Paragraph<296>>>, Unseen>
>>>
# One for each place, because only a function of this kind knows who looks. Nobody can read the cards of others this way.
fun tip_0(Game game, Int viewer) -> Tip { has_tip(game, 0, viewer) }:
    return action_tip(game, 0, viewer)
fun tip_1(Game game, Int viewer) -> Tip { has_tip(game, 1, viewer) }:
    return action_tip(game, 1, viewer)
fun tip_2(Game game, Int viewer) -> Tip { has_tip(game, 2, viewer) }:
    return action_tip(game, 2, viewer)
fun tip_3(Game game, Int viewer) -> Tip { has_tip(game, 3, viewer) }:
    return action_tip(game, 3, viewer)
fun tip_4(Game game, Int viewer) -> Tip { has_tip(game, 4, viewer) }:
    return action_tip(game, 4, viewer)
fun tip_5(Game game, Int viewer) -> Tip { has_tip(game, 5, viewer) }:
    return action_tip(game, 5, viewer)
fun tip_6(Game game, Int viewer) -> Tip { has_tip(game, 6, viewer) }:
    return action_tip(game, 6, viewer)
fun tip_7(Game game, Int viewer) -> Tip { has_tip(game, 7, viewer) }:
    return action_tip(game, 7, viewer)
fun tip_8(Game game, Int viewer) -> Tip { has_tip(game, 8, viewer) }:
    return action_tip(game, 8, viewer)
fun tip_9(Game game, Int viewer) -> Tip { has_tip(game, 9, viewer) }:
    return action_tip(game, 9, viewer)
fun tip_10(Game game, Int viewer) -> Tip { has_tip(game, 10, viewer) }:
    return action_tip(game, 10, viewer)
fun tip_11(Game game, Int viewer) -> Tip { has_tip(game, 11, viewer) }:
    return action_tip(game, 11, viewer)
fun tip_12(Game game, Int viewer) -> Tip { has_tip(game, 12, viewer) }:
    return action_tip(game, 12, viewer)
fun tip_13(Game game, Int viewer) -> Tip { has_tip(game, 13, viewer) }:
    return action_tip(game, 13, viewer)
fun tip_14(Game game, Int viewer) -> Tip { has_tip(game, 14, viewer) }:
    return action_tip(game, 14, viewer)
fun tip_15(Game game, Int viewer) -> Tip { has_tip(game, 15, viewer) }:
    return action_tip(game, 15, viewer)

using TipCard0 = Boxed<Area{width: 304, height: 232}, WithSizes<Sizes{gap: 0}, Column<Boxed<Area{width: 10, height: 47}, Caption<"">>, Row<Boxed<Area{width: 121, height: 10}, Caption<"">>, WithSizes<Sizes{gap: 2}, Column<WithEvents<Filled<Rectangle{width: 173, height: 29, color: Rgb{r: 0, g: 0, b: 0, transparency: 100}}>, OnHover<Select<"action0">, Constant<0>>>, WithEvents<Filled<Rectangle{width: 173, height: 29, color: Rgb{r: 0, g: 0, b: 0, transparency: 100}}>, OnHover<Select<"action1">, Constant<0>>>, WithEvents<Filled<Rectangle{width: 173, height: 29, color: Rgb{r: 0, g: 0, b: 0, transparency: 100}}>, OnHover<Select<"action2">, Constant<0>>>, WithEvents<Filled<Rectangle{width: 173, height: 29, color: Rgb{r: 0, g: 0, b: 0, transparency: 100}}>, OnHover<Select<"action3">, Constant<0>>>>>>>>>
using TipCard1 = Boxed<Area{width: 304, height: 232}, WithSizes<Sizes{gap: 0}, Column<Boxed<Area{width: 10, height: 47}, Caption<"">>, Row<Boxed<Area{width: 121, height: 10}, Caption<"">>, WithSizes<Sizes{gap: 2}, Column<WithEvents<Filled<Rectangle{width: 173, height: 29, color: Rgb{r: 0, g: 0, b: 0, transparency: 100}}>, OnHover<Select<"action4">, Constant<0>>>, WithEvents<Filled<Rectangle{width: 173, height: 29, color: Rgb{r: 0, g: 0, b: 0, transparency: 100}}>, OnHover<Select<"action5">, Constant<0>>>, WithEvents<Filled<Rectangle{width: 173, height: 29, color: Rgb{r: 0, g: 0, b: 0, transparency: 100}}>, OnHover<Select<"action6">, Constant<0>>>, WithEvents<Filled<Rectangle{width: 173, height: 29, color: Rgb{r: 0, g: 0, b: 0, transparency: 100}}>, OnHover<Select<"action7">, Constant<0>>>>>>>>>
using TipCard2 = Boxed<Area{width: 304, height: 232}, WithSizes<Sizes{gap: 0}, Column<Boxed<Area{width: 10, height: 47}, Caption<"">>, Row<Boxed<Area{width: 121, height: 10}, Caption<"">>, WithSizes<Sizes{gap: 2}, Column<WithEvents<Filled<Rectangle{width: 173, height: 29, color: Rgb{r: 0, g: 0, b: 0, transparency: 100}}>, OnHover<Select<"action8">, Constant<0>>>, WithEvents<Filled<Rectangle{width: 173, height: 29, color: Rgb{r: 0, g: 0, b: 0, transparency: 100}}>, OnHover<Select<"action9">, Constant<0>>>, WithEvents<Filled<Rectangle{width: 173, height: 29, color: Rgb{r: 0, g: 0, b: 0, transparency: 100}}>, OnHover<Select<"action10">, Constant<0>>>, WithEvents<Filled<Rectangle{width: 173, height: 29, color: Rgb{r: 0, g: 0, b: 0, transparency: 100}}>, OnHover<Select<"action11">, Constant<0>>>>>>>>>
using TipCard3 = Boxed<Area{width: 304, height: 232}, WithSizes<Sizes{gap: 0}, Column<Boxed<Area{width: 10, height: 47}, Caption<"">>, Row<Boxed<Area{width: 121, height: 10}, Caption<"">>, WithSizes<Sizes{gap: 2}, Column<WithEvents<Filled<Rectangle{width: 173, height: 29, color: Rgb{r: 0, g: 0, b: 0, transparency: 100}}>, OnHover<Select<"action12">, Constant<0>>>, WithEvents<Filled<Rectangle{width: 173, height: 29, color: Rgb{r: 0, g: 0, b: 0, transparency: 100}}>, OnHover<Select<"action13">, Constant<0>>>, WithEvents<Filled<Rectangle{width: 173, height: 29, color: Rgb{r: 0, g: 0, b: 0, transparency: 100}}>, OnHover<Select<"action14">, Constant<0>>>, WithEvents<Filled<Rectangle{width: 173, height: 29, color: Rgb{r: 0, g: 0, b: 0, transparency: 100}}>, OnHover<Select<"action15">, Constant<0>>>>>>>>>

# ---- the warlords

cls Plaque:
    Int seat
    String picture
    String silver
    String cards
    String generals
    String khan
    Int khan_cards
    String bid
    String people
    String names
    String pay
    Bool now
    Bool out

# The generals of a warlord. Everybody has seen them join.
fun names_of(Table t, Int player) -> String:
    let text = ""s
    let i = TROOPS + 0
    while i != COPIES:
        if is_general(kind_of(i)) and belongs_to(t, i, player):
            if text.size() != 0:
                text = text + ", "s
            text = text + card_name(kind_of(i))
        i = i + 1
    return text

fun plaques(Game game) -> Vector<Plaque>:
    let shown : Vector<Plaque>
    let i = 0
    while i < game.t.players:
        ref w = game.t.warlords[i]
        let p : Plaque
        p.seat = i
        p.picture = people_file(w.people)
        p.silver = number(w.silver)
        p.cards = number(cards_of(game.t, i))
        p.generals = number(generals_of(game.t, i))
        p.khan = card_file(w.people)
        p.khan_cards = khan_cards(game.t, i)
        p.people = people_name(w.people)
        p.names = names_of(game.t, i)
        p.pay = "Pay "s + number(pay_of(game.t, i))
        p.out = !w.playing
        p.now = !game.is_done() and game.acting == i
        p.bid = ""s
        if w.bid != -1 and !w.done and w.playing:
            p.bid = "Bid "s + number(w.bid)
        else if w.done and w.playing:
            p.bid = "Done"s
        shown.append(p)
        i = i + 1
    return shown

fun is_now(Plaque p) -> Bool:
    return p.now

fun is_out(Plaque p) -> Bool:
    return p.out

# A card of the khan, and whether it is left
cls KhanCard:
    String file
    Bool is_left

cls KhanCards:
    KhanCard[3] list

fun cards_of_khan(Plaque p) -> KhanCards:
    let shown : KhanCards
    let i = 0
    while i != 3:
        shown.list[i].file = p.khan
        shown.list[i].is_left = i < p.khan_cards
        i = i + 1
    return shown

fun card_left(KhanCard card) -> Bool:
    return card.is_left

# What the tooltips of a plaque say
fun tip_of(String title, String text) -> Tip:
    let tip : Tip
    tip.title = title
    tip.text = text
    tip.why_not = ""s
    return tip

fun tip_people(Plaque p) -> Tip:
    return tip_of("The "s + p.people, "One of the warlords. Discs with an edge of this color are theirs. A golden frame around this plaque says whose choice it is."s)

fun tip_silver(Plaque p) -> Tip:
    return tip_of("Silver: "s + p.silver, "It pays the horde, and cards that you buy. It comes from Pillage, Gain and beaten units, and from a khan whom you finish."s)

fun tip_cards(Plaque p) -> Tip:
    return tip_of("Cards: "s + p.cards, "All cards of this warlord: in hand, in the deck and in the discard pile. Exhaustion counts too."s)

fun tip_generals(Plaque p) -> Tip:
    if p.names.size() == 0:
        return tip_of("Generals: none"s, "Generals are cards without a disc. Buy or recruit them from the piles on the map."s)
    return tip_of("Generals: "s + p.generals, p.names + "."s)

fun tip_khan(Plaque p) -> Tip:
    return tip_of("Cards of the khan: "s + number(p.khan_cards), "One leaves the game each time the khan is beaten, and at the end of each round in which the horde isn't paid. Whoever loses the last one is out."s)

fun tip_pay(Plaque p) -> Tip:
    return tip_of(p.pay + " silver"s, "What this khan owes the horde at the end of the round: 1 silver for each card. Whoever has less keeps it, but loses a card of the khan."s)

fun tip_bid(Plaque p) -> Tip:
    if p.bid == "Done"s:
        return tip_of("Done"s, "This warlord has had their turn in this round."s)
    if p.bid.size() == 0:
        return tip_of("Bid"s, "Shown when everybody has committed a card. The highest bid goes first."s)
    return tip_of(p.bid, "The number of the card that was committed. The highest goes first. On a tie, whoever has fewer discs."s)

# The last layer has nothing to see but tooltips.
using PlaqueLook = Layers<
    Field<Plaque.picture, PictureOf<"screen/plaque-{}.webp", 352, 57>>,
    WithSizes<Sizes{gap: 0, font: 26, font_name: "fonts/marcellus.ttf", color: Rgb{r: 248, g: 237, b: 208}}, Column<Boxed<Area{width: 10, height: 32}, Caption<"">>, Row<Boxed<Area{width: 84, height: 10}, Caption<"">>, Boxed<Area{width: 58, height: 20}, Field<Plaque.silver, Label<Text{}>>>, Boxed<Area{width: 61, height: 20}, Field<Plaque.cards, Label<Text{}>>>, Boxed<Area{width: 24, height: 20}, Field<Plaque.generals, Label<Text{}>>>>>>,
    WithSizes<Sizes{gap: 0}, Row<Boxed<Area{width: 224, height: 10}, Caption<"">>, Column<Boxed<Area{width: 4, height: 28}, Caption<"">>, Computed<cards_of_khan, Field<KhanCards.list, Grid<3>>>>>>,
    WithSizes<Sizes{gap: 0, font: 24, font_name: "fonts/marcellus.ttf", color: Rgb{r: 255, g: 206, b: 84}}, Column<Boxed<Area{width: 10, height: 30}, Caption<"">>, Row<Boxed<Area{width: 288, height: 10}, Caption<"">>, Field<Plaque.bid, Label<Text{}>>>>>,
    WithSizes<Sizes{gap: 0, font: 18, font_name: "fonts/alegreya.ttf", color: Rgb{r: 248, g: 237, b: 208}}, Column<Boxed<Area{width: 10, height: 8}, Caption<"">>, Row<Boxed<Area{width: 274, height: 10}, Caption<"">>, Field<Plaque.pay, Label<Text{}>>>>>,
    When<is_out, Boxed<Area{width: 352, height: 57, radius: 7, centered: true, color: Rgb{r: 20, g: 24, b: 22, transparency: 10}}, WithSizes<Sizes{font: 28, font_name: "fonts/marcellus.ttf", color: Rgb{r: 248, g: 237, b: 208}}, Caption<"Out of the game">>>, Unseen>,
    When<is_now, Boxed<Area{width: 352, height: 57, radius: 7, border: Rgb{r: 255, g: 206, b: 84}}, Boxed<Area{width: 348, height: 53, radius: 6, border: Rgb{r: 255, g: 206, b: 84}}, Caption<"">>>, Unseen>,
    WithSizes<Sizes{gap: 0}, Row<
        WithTooltip<Boxed<Area{width: 56, height: 57}, Caption<"">>, Computed<tip_people, TipLook>>,
        Column<
            WithTooltip<Boxed<Area{width: 160, height: 28}, Caption<"">>, Computed<tip_people, TipLook>>,
            Row<
                WithTooltip<Boxed<Area{width: 60, height: 29}, Caption<"">>, Computed<tip_silver, TipLook>>,
                WithTooltip<Boxed<Area{width: 64, height: 29}, Caption<"">>, Computed<tip_cards, TipLook>>,
                WithTooltip<Boxed<Area{width: 36, height: 29}, Caption<"">>, Computed<tip_generals, TipLook>>
            >
        >,
        WithTooltip<Boxed<Area{width: 70, height: 57}, Caption<"">>, Computed<tip_khan, TipLook>>,
        Column<
            WithTooltip<Boxed<Area{width: 66, height: 24}, Caption<"">>, Computed<tip_pay, TipLook>>,
            WithTooltip<Boxed<Area{width: 66, height: 33}, Caption<"">>, Computed<tip_bid, TipLook>>
        >
    >>
>

# ---- your discard pile

# Cards of the same kind in the discard pile
cls Discarded:
    Int kind
    Int count

cls DiscardPile:
    String title
    Vector<Discarded> cards

# Only the pile of whoever looks at the screen
fun discard_shown(Game game, Int viewer) -> DiscardPile { game.t.players != 0, seat_seen(game, viewer) >= 0, seat_seen(game, viewer) < game.t.players }:
    let pile : DiscardPile
    let here = spot_of(seat_seen(game, viewer), DISCARD)
    let all = 0
    let i = 0
    while i != COPIES:
        if game.t.place[i].value == here:
            all = all + 1
            let k = 0
            while k < pile.cards.size() and pile.cards.get(k).kind != kind_of(i):
                k = k + 1
            if k == pile.cards.size():
                let one : Discarded
                one.kind = kind_of(i)
                pile.cards.append(one)
            pile.cards.get(k).count = pile.cards.get(k).count + 1
        i = i + 1
    pile.title = "Your discard pile: "s + number(all)
    return pile

fun no_discards(DiscardPile pile) -> Bool:
    return pile.cards.size() == 0

fun discarded_file(Discarded card) -> String:
    return card_file(card.kind)

fun is_repeated(Discarded card) -> Bool:
    return card.count > 1

using DiscardTab = Boxed<Area{width: 352, height: 34, centered: true, radius: 7, color: Rgb{r: 60, g: 74, b: 66}, border: Rgb{r: 200, g: 150, b: 46}}, WithSizes<Sizes{font: 25, font_name: "fonts/marcellus.ttf", color: Rgb{r: 248, g: 237, b: 208}}, Field<DiscardPile.title, Label<Text{}>>>>
using DiscardedLook = Layers<
    Computed<discarded_file, PictureOf<"hand/{}.webp", 228, 174>>,
    When<is_repeated, WithSizes<Sizes{gap: 0}, Column<Boxed<Area{width: 10, height: 98}, Caption<"">>, Row<Boxed<Area{width: 8, height: 10}, Caption<"">>, Boxed<Area{width: 30, height: 30, centered: true, radius: 15, color: Rgb{r: 20, g: 24, b: 22}}, WithSizes<Sizes{font: 28, font_name: "fonts/marcellus.ttf", color: Rgb{r: 255, g: 226, b: 110}}, Field<Discarded.count, Label<Text{}>>>>>>>, Unseen>
>
using DiscardLook = Boxed<Area{width: 200, padding: 12, radius: 9, color: Rgb{r: 246, g: 231, b: 192}, border: Rgb{r: 200, g: 150, b: 46}, shadow: 10}, WithSizes<Sizes{gap: 8, font: 24, font_name: "fonts/alegreya.ttf", color: Rgb{r: 48, g: 32, b: 20}}, Column<
    WithSizes<Sizes{font: 32, font_name: "fonts/marcellus.ttf", color: Rgb{r: 138, g: 47, b: 35}}, Field<DiscardPile.title, Label<Text{}>>>,
    When<no_discards, Caption<"Nothing yet. Cards come here when they are played.">, Wrap<940, Field<DiscardPile.cards, List<>>>>
>>>

# ---- the cards of a fallen khan, for the winner to choose from

cls FallenCards:
    Discarded[63] list

fun fallen_shown(Game game, Int viewer) -> FallenCards { can game.keep_no_more(), may_choose(game, viewer) }:
    let shown : FallenCards
    let i = PLAYERS + 0
    while i != KINDS:
        shown.list[i].kind = i
        shown.list[i].count = fallen_count(game.t, i)
        i = i + 1
    return shown

# The middle of a card: in three rows at most, the dearest first. With more than 15 kinds they overlap.
fun fallen_at(Game game, Int kind) -> Pixel { can game.keep_no_more(), kind >= PLAYERS, fallen_count(game.t, kind) != 0 }:
    let all = 0
    let before = 0
    let i = PLAYERS + 0
    while i != KINDS:
        if fallen_count(game.t, i) != 0:
            all = all + 1
            if CARDS.price[i] > CARDS.price[kind] or (CARDS.price[i] == CARDS.price[kind] and i < kind):
                before = before + 1
        i = i + 1
    let row = 5
    if all > 15:
        row = (all + 2) / 3
    return pixel(124 + (((before % row) * 976) / (row - 1)), 134 + ((before / row) * 182))

using FallenPanel = InputBlocking<Boxed<Area{width: 1232, height: 595, color: Rgb{r: 24, g: 35, b: 31, transparency: 14}}, Caption<"">>>
using KeepFrame = Boxed<Area{width: 228, height: 174, radius: 8, border: Rgb{r: 255, g: 206, b: 84}}, Boxed<Area{width: 224, height: 170, radius: 7, border: Rgb{r: 255, g: 206, b: 84}}, Caption<"">>>

# ---- what happens after a move. effects.rl says what, where and when.

fun is_disc(Effect e) -> Bool:
    return e.look == SHOW_DISC_THERE or e.look == SHOW_DISC_BACK
fun is_arrow(Effect e) -> Bool:
    return e.look == SHOW_ARROW
fun is_trail(Effect e) -> Bool:
    return e.look == SHOW_TRAIL
fun is_clash(Effect e) -> Bool:
    return e.look == SHOW_CLASH
fun is_arrival(Effect e) -> Bool:
    return e.look == SHOW_ARRIVAL
fun is_note(Effect e) -> Bool:
    return e.look == SHOW_NOTE
fun is_played(Effect e) -> Bool:
    return e.look == SHOW_PLAYED_CARD

fun effect_file(Effect e) -> String:
    return card_file(e.card)

fun effect_people(Effect e) -> Rgb:
    return people_color(e.people)

fun effect_tone(Effect e) -> Rgb:
    if e.tone == SHOW_GOOD:
        return rgb(34, 110, 62)
    if e.tone == SHOW_BAD:
        return rgb(168, 44, 30)
    return rgb(120, 84, 22)

# The frame around the action that is played, on a card at three quarters of its size
fun chosen_at(Effect e, Int progress) -> Pixel { action_of(e.card, e.choice) != 0, ((progress * SHOW_MOMENT) / 1000) >= e.wait, ((progress * SHOW_MOMENT) / 1000) < (e.wait + e.time) }:
    let middle = effect_at(e, progress)
    return pixel(middle.x + 42, middle.y - 41 + ((e.choice * 47) / 2) + 17)

using NoteLook = Tinted<effect_tone, Boxed<Area{width: 30, height: 28, padding: 5, radius: 8, centered: true, color: tint, border: Rgb{r: 248, g: 237, b: 208}, shadow: 6}, WithSizes<Sizes{font: 25, font_name: "fonts/marcellus.ttf", color: Rgb{r: 255, g: 250, b: 232}}, Field<Effect.text, Label<Text{}>>>>>
using BigNoteLook = Boxed<Area{width: 200, height: 70, padding: 18, radius: 12, centered: true, color: Rgb{r: 24, g: 35, b: 31, transparency: 12}, border: Rgb{r: 255, g: 206, b: 84}, shadow: 14}, WithSizes<Sizes{font: 58, font_name: "fonts/marcellus.ttf", color: Rgb{r: 255, g: 206, b: 84}}, Field<Effect.text, Label<Text{}>>>>
using TurnedUpLook = WithSizes<Sizes{gap: 3}, Column<Computed<effect_file, PictureOf<"hand/{}.webp", 190, 145>>, NoteLook>>
using PlayedLook = WithSizes<Sizes{gap: 0}, Column<
    Tinted<effect_people, Boxed<Area{width: 228, height: 32, radius: 7, centered: true, color: tint, border: Rgb{r: 255, g: 206, b: 84}}, WithSizes<Sizes{font: 27, font_name: "fonts/marcellus.ttf", color: Rgb{r: 255, g: 250, b: 232}}, Field<Effect.text, Label<Text{}>>>>>,
    Computed<effect_file, PictureOf<"hand/{}.webp", 228, 174>>
>>
using ChosenFrame = Boxed<Area{width: 136, height: 28, padding: 2, radius: 5, border: Rgb{r: 236, g: 100, b: 20}}, Boxed<Area{width: 132, height: 24, radius: 4, border: Rgb{r: 236, g: 100, b: 20}}, Caption<"">>>
using ClashLook = Layers<
    Delayed<450, Lasts<380, Expands<Effect.end, Circle{radius: 40, width: 9, color: Rgb{r: 255, g: 206, b: 84}}>>>,
    Delayed<520, Lasts<420, Expands<Effect.end, Circle{radius: 52, width: 5, color: Rgb{r: 214, g: 58, b: 30}}>>>
>
# On the map, where it is zoomed with it
using EffectLook = Lasts<2600,
    When<is_disc, Follows<effect_at, Field<Effect.disc>>,
    When<is_trail, Follows<effect_at, Tinted<effect_people, Ring<Circle{radius: 5, color: tint}>>>,
    When<is_note, Follows<effect_at, NoteLook>,
    When<is_clash, ClashLook,
    When<is_arrival, Layers<
        Lasts<600, Expands<Effect.end, Circle{radius: 40, width: 6, color: Rgb{r: 255, g: 244, b: 190}}>>,
        Delayed<350, Lasts<600, Expands<Effect.end, Circle{radius: 40, width: 4, color: Rgb{r: 255, g: 206, b: 84}}>>>
    >,
    When<is_arrow, Follows<effect_at, Layers<Ring<Circle{radius: 6, color: Rgb{r: 40, g: 26, b: 16}}>, Ring<Circle{radius: 4, color: Rgb{r: 255, g: 226, b: 110}}>>>,
    Follows<effect_at, TurnedUpLook>>>>>>>
>
# Beside the map, and over it
using BesideLook = Lasts<2600,
    When<is_note, Follows<effect_at, NoteLook>,
    When<is_clash, ClashLook,
    When<is_played, Layers<Follows<effect_at, PlayedLook>, Follows<chosen_at, ChosenFrame>>,
    Follows<effect_at, BigNoteLook>>>>
>

using MapEffects = Layers<
    Animation<GameCommit, map_commit>,
    Animation<GamePlayCard, map_play_card>,
    Animation<GameEndTurn, map_end_turn>,
    Animation<GamePickRegion, map_pick_region>,
    Animation<GamePickWarlord, map_pick_warlord>,
    Animation<GameDiscardCard, map_discard_card>,
    Animation<GameBuyCard, map_buy_card>,
    Animation<GameBuyNothing, map_buy_nothing>,
    Animation<GameRecallUnit, map_recall_unit>,
    Animation<GameBuyOff, map_buy_off>,
    Animation<GamePutBack, map_put_back>,
    Animation<GameUseDisc, map_use_disc>,
    Animation<GameStop, map_stop>,
    Animation<GameMoveTo, map_move_to>,
    Animation<GameAttack, map_attack>,
    Animation<GameStopAttacking, map_stop_attacking>,
    Animation<GameKeepCard, map_keep_card>,
    Animation<GameKeepNoMore, map_keep_no_more>,
    Animation<GameRetreatTo, map_retreat_to>,
    Animation<GameScout, map_scout>,
    Animation<GameScoutNowhere, map_scout_nowhere>
>
using SideEffects = Layers<
    Animation<GameDrawCards, side_draw_cards>,
    Animation<GameCommit, side_commit>,
    Animation<GamePlayCard, side_play_card>,
    Animation<GameEndTurn, side_end_turn>,
    Animation<GamePickRegion, side_pick_region>,
    Animation<GamePickWarlord, side_pick_warlord>,
    Animation<GameDiscardCard, side_discard_card>,
    Animation<GameBuyCard, side_buy_card>,
    Animation<GameBuyNothing, side_buy_nothing>,
    Animation<GameRecallUnit, side_recall_unit>,
    Animation<GameBuyOff, side_buy_off>,
    Animation<GamePutBack, side_put_back>,
    Animation<GameUseDisc, side_use_disc>,
    Animation<GameStop, side_stop>,
    Animation<GameMoveTo, side_move_to>,
    Animation<GameAttack, side_attack>,
    Animation<GameStopAttacking, side_stop_attacking>,
    Animation<GameKeepCard, side_keep_card>,
    Animation<GameKeepNoMore, side_keep_no_more>,
    Animation<GameRetreatTo, side_retreat_to>,
    Animation<GameScout, side_scout>,
    Animation<GameScoutNowhere, side_scout_nowhere>
>

# ---- the last fight

cls Fight:
    String title
    String mine
    String theirs
    String my_power
    String their_power
    String my_turned
    String their_turned
    String result

fun turned_text(Int kind) -> String:
    if kind == -1:
        return "nothing"s
    return card_name(kind) + " "s + number(CARDS.strength[kind])

fun fight_shown(Game game) -> Fight { game.t.players != 0, game.t.duel.mine != -1 }:
    ref d = game.t.duel
    let f : Fight
    f.mine = card_file(d.mine)
    f.theirs = card_file(d.foe)
    f.my_power = number(d.power)
    f.their_power = number(d.guard)
    f.my_turned = turned_text(d.turned)
    f.their_turned = turned_text(d.foe_turned)
    f.title = people_name(d.people)
    if d.recruited:
        f.title = f.title + " recruit"s
    else:
        f.title = f.title + " against "s + people_name(d.foe_people)
    if d.power > d.guard:
        if d.recruited:
            f.result = card_name(d.foe) + " joined!"s
        else:
            f.result = card_name(d.mine) + " won!"s
    else if d.recruited:
        f.result = card_name(d.foe) + " resisted"s
    else:
        f.result = card_name(d.foe) + " held"s
    return f

using FightLook = Layers<
    Picture<"screen/duel.webp", 352, 274>,
    WithSizes<Sizes{gap: 0}, Column<
        Boxed<Area{width: 352, height: 32, centered: true}, WithSizes<Sizes{font: 25, font_name: "fonts/marcellus.ttf", color: Rgb{r: 248, g: 237, b: 208}}, Field<Fight.title, Label<Text{}>>>>,
        Boxed<Area{width: 10, height: 8}, Caption<"">>,
        Row<Boxed<Area{width: 14, height: 10}, Caption<"">>, Field<Fight.mine, PictureOf<"cards/{}.webp", 90, 126>>, Boxed<Area{width: 72, height: 150, centered: true}, WithSizes<Sizes{font: 62, font_name: "fonts/marcellus.ttf", color: Rgb{r: 138, g: 47, b: 35}}, Field<Fight.my_power, Label<Text{}>>>>, Boxed<Area{width: 72, height: 150, centered: true}, WithSizes<Sizes{font: 62, font_name: "fonts/marcellus.ttf", color: Rgb{r: 48, g: 32, b: 20}}, Field<Fight.their_power, Label<Text{}>>>>, Field<Fight.theirs, PictureOf<"cards/{}.webp", 90, 126>>>,
        Row<Boxed<Area{width: 14, height: 10}, Caption<"">>, Boxed<Area{width: 166, height: 40}, WithSizes<Sizes{font: 20, gap: 0, color: Rgb{r: 48, g: 32, b: 20}}, Column<WithSizes<Sizes{color: Rgb{r: 120, g: 90, b: 60}}, Caption<"turned over">>, Field<Fight.my_turned, Paragraph<158>>>>>, WithSizes<Sizes{font: 20, gap: 0, color: Rgb{r: 48, g: 32, b: 20}}, Column<WithSizes<Sizes{color: Rgb{r: 120, g: 90, b: 60}}, Caption<"turned over">>, Field<Fight.their_turned, Paragraph<158>>>>>,
        Boxed<Area{width: 352, height: 36, centered: true}, WithSizes<Sizes{font: 32, font_name: "fonts/marcellus.ttf", color: Rgb{r: 138, g: 47, b: 35}}, Field<Fight.result, Label<Text{}>>>>
    >>
>

# ---- the news

cls NewsLine:
    String text
    Int people
    Bool round

# The height of a text in the log, in pixels. About 56 letters fit in a line, and wide ones fewer.
fun log_height(String text) -> Int:
    return (((text.size() + 49) / 50) * 18) + 5

# As much of the news as fits. More would make the whole screen higher, and everything in it smaller.
fun news_shown(Game game, Int viewer) -> Vector<NewsLine>:
    let shown : Vector<NewsLine>
    let left = 222 - log_height(memory(game, viewer))
    let i = 0
    while i != 10:
        let line : NewsLine
        line.text = news_text(game.t.news[i])
        line.people = game.t.news[i].people + 0
        line.round = game.t.news[i].what == NEWS_ROUND
        left = left - log_height(line.text)
        if left < 0:
            return shown
        if line.text.size() != 0:
            shown.append(line)
        i = i + 1
    return shown

fun is_round(NewsLine line) -> Bool:
    return line.round

fun line_color(NewsLine line) -> Rgb:
    return people_color(line.people)

using NewsLook = When<is_round,
    WithSizes<Sizes{font: 22, font_name: "fonts/marcellus.ttf", color: Rgb{r: 255, g: 206, b: 84}}, Field<NewsLine.text, Label<Text{}>>>,
    WithSizes<Sizes{gap: 6}, Row<Tinted<line_color, Filled<Rectangle{width: 5, height: 18, radius: 2, color: tint}>>, Field<NewsLine.text, Paragraph<336>>>>>

# ---- the screen

fun disc_spot(Game game, Int disc) -> Pixel { game.t.players != 0, game.t.discs[disc].count != 0 }:
    return disc_at(game, disc)

fun own_spot(Game game, Int disc) -> Pixel { game.t.players != 0, game.t.turn >= 0, game.t.discs[own_disc(game.t, disc)].count != 0 }:
    return disc_at(game, own_disc(game.t, disc))

# Another warlord is chosen by their khan.
fun khan_spot(Game game, Int seat) -> Pixel { seat < game.t.players, game.t.warlords[seat].playing }:
    return disc_at(game, khan_disc(game.t, seat))

fun region_spot(Game game, Int region) -> Pixel:
    let place = region_pixel(region)
    return pixel(place.x + 20, place.y)

using Spot = Layers<Ring<Circle{radius: 21, color: Rgb{r: 255, g: 214, b: 90, transparency: 30}}>, Ring<Circle{radius: 21, width: 4, color: Rgb{r: 120, g: 60, b: 20}}>>
using Mine = Ring<Circle{radius: 25, width: 5, color: Rgb{r: 255, g: 206, b: 84}}>
using Foe = Ring<Circle{radius: 25, width: 5, color: Rgb{r: 240, g: 45, b: 25}}>
using CardFrame = Boxed<Area{width: 304, height: 232, radius: 10, border: Rgb{r: 255, g: 206, b: 84}}, Boxed<Area{width: 300, height: 228, radius: 9, border: Rgb{r: 255, g: 206, b: 84}}, Caption<"">>>
using ActionFrame = Boxed<Area{width: 174, height: 30, radius: 5, border: Rgb{r: 236, g: 140, b: 20}}, Caption<"">>
using Choices = Row<LegalButtons<GameEndTurn, GameBuyNothing, GameStop, GameStopAttacking, GameScoutNowhere, GameKeepNoMore>>

# The map fills the window, and the rest of the screen lies on top. It is narrower than the window, so that no land in play has to stay
# behind the cards or the panel. The wheel or two fingers zoom, dragging moves, and two clicks on the land show all of it again.
using MapWindow = Viewport<View{width: 1600, height: 827, max_zoom: 400}, Layers<
    Boxed<Area{width: 1600, height: 827}, Picture<"steppe.jpg", 1371, 827>>,
    When<may_choose, Computed<lands_open, Stacked<PlacedAt<map_corner>>>, Unseen>,
    Computed<piles_shown, Field<Piles.list, PlacedAt<pile_at>>>,
    Unmarked<Field<Game.t, Field<Table.discs, Glides<450, PlacedAt<disc_at>>>>>,
    When<may_choose, Layers<
        ActionSpotsAt<GameMoveTo, region_spot, Spot>,
        ActionSpotsAt<GameRetreatTo, region_spot, Spot>,
        ActionSpotsAt<GamePickRegion, region_spot, Spot>,
        ActionSpotsAt<GameScout, region_spot, Spot>,
        ActionSpotsAt<GameUseDisc, own_spot, Mine>,
        ActionSpotsAt<GameRecallUnit, own_spot, Mine>,
        ActionSpotsAt<GamePickWarlord, khan_spot, Foe>,
        ActionSpotsAt<GameBuyOff, disc_spot, Foe>,
        ActionSpotsAt<GameAttack, disc_spot, Foe>
    >>,
    MapEffects
>>

map to_theme:
    Game -> Theme<Colors{
        background: Rgb{r: 24, g: 35, b: 31},
        text: Rgb{r: 248, g: 237, b: 208},
        button: Rgb{r: 150, g: 42, b: 30},
        hover: Rgb{r: 255, g: 255, b: 255}
    }>

map button_content:
    GameStop -> Caption<"That is all">
    GameStopAttacking -> Caption<"No more attacks">
    GameScoutNowhere -> Caption<"Don't look">
    GameKeepNoMore -> Caption<"Keep no more">

map to_scene:
    Game -> WithSizes<Sizes{font: 23, gap: 8, font_name: "fonts/alegreya.ttf"}, Layers<
        MapWindow,
        Computed<fallen_shown, Layers<FallenPanel, Field<FallenCards.list, PlacedAt<fallen_at>>>>,
        When<may_choose, ActionSpotsAt<GameKeepCard, fallen_at, KeepFrame>, Unseen>,
        InputBlocking<Boxed<Area{width: 1600, height: 40, color: Rgb{r: 24, g: 35, b: 31, transparency: 14}},
                Row<
                    Boxed<Area{width: 40, height: 38, padding: 6}, WithSizes<Sizes{font: 36, font_name: "fonts/marcellus.ttf", color: Rgb{r: 255, g: 206, b: 84}}, Computed<prompt, Label<Text{}>>>>,
                    When<may_choose, WithSizes<Sizes{font: 28, font_name: "fonts/marcellus.ttf"}, WithButtons<Buttons{radius: 8, padding: 7, color: Rgb{r: 176, g: 56, b: 38}, fade: Rgb{r: 128, g: 34, b: 24}}, Unmarked<Choices>>>, Unseen>
                >
        >>,
        WithSizes<Sizes{gap: 0}, Column<
            Boxed<Area{width: 10, height: 40}, Caption<"">>,
            Row<
                Boxed<Area{width: 1232, height: 10}, Caption<"">>,
                InputBlocking<Boxed<Area{width: 368, height: 787, padding: 8, color: Rgb{r: 24, g: 35, b: 31, transparency: 14}}, WithSizes<Sizes{gap: 8},
                        Column<
                            WithSizes<Sizes{gap: 5}, Computed<plaques, List<>>>,
                            Computed<fight_shown, FightLook>,
                            WithSizes<Sizes{font: 20, gap: 4}, Column<WithSizes<Sizes{color: Rgb{r: 176, g: 196, b: 184}}, Computed<memory, Paragraph<352>>>, Computed<news_shown, List<>>>>
                        >
                >>>
            >
        >>,
        WithSizes<Sizes{gap: 0}, Row<Boxed<Area{width: 1240, height: 10}, Caption<"">>, Computed<discard_shown, WithTooltip<DiscardTab, DiscardLook>>>>,
        WithSizes<Sizes{gap: 0}, Column<
            Boxed<Area{width: 10, height: 595}, Caption<"">>,
            WithSizes<Sizes{gap: 8},
                    Layers<
                        Computed<hand_shown, Field<CardsShown.list, Grid<4>>>,
                        Unmarked<Row<TipCard0, TipCard1, TipCard2, TipCard3>>,
                        Layers<
                Tooltip<"action0", Computed<tip_0, TipLook>>,
                Tooltip<"action1", Computed<tip_1, TipLook>>,
                Tooltip<"action2", Computed<tip_2, TipLook>>,
                Tooltip<"action3", Computed<tip_3, TipLook>>,
                Tooltip<"action4", Computed<tip_4, TipLook>>,
                Tooltip<"action5", Computed<tip_5, TipLook>>,
                Tooltip<"action6", Computed<tip_6, TipLook>>,
                Tooltip<"action7", Computed<tip_7, TipLook>>,
                Tooltip<"action8", Computed<tip_8, TipLook>>,
                Tooltip<"action9", Computed<tip_9, TipLook>>,
                Tooltip<"action10", Computed<tip_10, TipLook>>,
                Tooltip<"action11", Computed<tip_11, TipLook>>,
                Tooltip<"action12", Computed<tip_12, TipLook>>,
                Tooltip<"action13", Computed<tip_13, TipLook>>,
                Tooltip<"action14", Computed<tip_14, TipLook>>,
                Tooltip<"action15", Computed<tip_15, TipLook>>
                        >,
                        When<may_choose, Layers<
                            ActionSpotsAt<GameCommit, commit_at, CardFrame>,
                            ActionSpotsAt<GameBuyCard, buy_at, CardFrame>,
                            ActionSpotsAt<GameDiscardCard, buy_at, CardFrame>,
                            ActionSpotsAt<GamePutBack, buy_at, CardFrame>,
                            ActionSpotsAt<GamePlayCard, action_at, ActionFrame>
                        >>
                    >
            >
        >>,
        Tooltip<"looked", ComputedFor<disc_card, PictureOf<"cards/{}.webp", 280, 391>, Selected<"looked">>>,
        SideEffects
    >>
    Land -> LandLook
    Pile -> PileLook
    Piece -> DiscLook
    CardShown -> CardLook
    Plaque -> PlaqueLook
    Discarded -> DiscardedLook
    Effect -> EffectLook
    Beside -> Field<Beside.effect, BesideLook>
    ActionRow -> When<is_off, Filled<Rectangle{width: 173, height: 29, radius: 4, color: Rgb{r: 196, g: 178, b: 140, transparency: 28}}>, Boxed<Area{width: 173, height: 29}, Caption<"">>>
    KhanCard -> When<card_left, Field<KhanCard.file, PictureOf<"tokens/{}.webp", 20, 20>>, Boxed<Area{width: 20, height: 20, radius: 10, border: Rgb{r: 200, g: 185, b: 150}}, Caption<"">>>
    NewsLine -> NewsLook

map simulation_events:
    for<I> Table.discs[I] -> OnHover<Select<"looked">, I>
