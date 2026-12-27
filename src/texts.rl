import game
import string

# What the screen says: the question for whoever has to choose, the state of each warlord, and what happened last.

fun people_name(Int people) -> String:
    if people == 0:
        return "Mongols"s
    if people == 1:
        return "Kereyit"s
    if people == 2:
        return "Naiman"s
    return "Merkit"s

fun number(Int n) -> String:
    return to_string(n)

fun who(Game game, Int seat) -> String:
    return people_name(game.t.warlords[seat].people)

fun prompt(Game game) -> String:
    if game.t.players == 0:
        return "How many warlords?"s
    if game.is_done():
        return "The khan of the "s + who(game, game.t.winner) + " is khan of khans!"s
    if game.acting == -1:
        return "Shuffling and drawing cards"s
    return who(game, game.acting) + ": "s + question(game)

fun question(Game game) -> String:
    ref t = game.t
    if can game.end_turn():
        return "click an action on a card, or end the turn."s
    if can game.buy_nothing():
        return "buy one of these cards, or nothing."s
    if can game.heal_nobody():
        return "heal a hurt general, or only give back exhaustion."s
    if can game.keep_general():
        return card_name(t.foe) + " is captured. Pay "s + number(CARDS.price[t.foe]) + " silver to keep them?"s
    if can game.pay_them():
        return "Dayir Usun is beaten. Pay 2 silver, or let him be hurt?"s
    if can game.hold_back():
        return "charge for 3 more Strength? Quyildar goes home after it."s
    if can game.khan_stays():
        return "Qadaq holds them off. Your khan may leave first."s
    if can game.stay():
        return "Jebe may ride on to a region beside him."s
    if can game.scout_nowhere():
        return "look at the top card of a location, or don't."s
    if t.turn_over or t.card == -1:
        return "commit a card to initiative. The highest number goes first."s
    if must_choose_army(t):
        return "which army does this?"s
    if t.acting != game.acting or game.acting != t.turn:
        return card_name(t.foe) + " is beaten. Where to?"s
    if t.act_code == MOVE:
        return "where does "s + card_name(t.army) + " go?"s
    return "whom does "s + card_name(t.army) + " attack?"s

fun standards_word(Int count) -> String:
    if count == 1:
        return " standard   "s
    return " standards   "s

# One line for each warlord.
fun row_text(Game game, Int seat) -> String:
    ref w = game.t.warlords[seat]
    let text = number(seat + 1) + ". "s + people_name(w.people)
    if !w.playing:
        return text + " - out of the game"s
    if !game.is_done() and game.acting == seat:
        text = "> "s + text
    text = text + "   "s + number(w.silver) + " silver   "s + number(w.standards) + standards_word(w.standards) + number(cards_of(game.t, seat)) + " cards"s
    if w.bid != -1 and !w.done:
        text = text + "   Bid "s + number(w.bid)
    return text

fun news_text(News news) -> String:
    let what = news.what
    let people = ""s
    if news.people >= 0:
        people = people_name(news.people) + ": "s
    if what == NEWS_ROUND:
        return "- Round "s + number(news.a) + " -"s
    if what == NEWS_MOVE:
        let text = people + card_name(news.a) + " goes to "s + region_name(news.b)
        if news.c != 0:
            text = text + ", and is exhausted"s
        return text
    if what == NEWS_FIGHT_WON:
        return people + card_name(news.a) + " beats "s + card_name(news.b) + ", "s + number(news.c) + " to "s + number(news.d)
    if what == NEWS_FIGHT_LOST:
        return people + card_name(news.a) + " fails against "s + card_name(news.b) + ", "s + number(news.c) + " to "s + number(news.d)
    if what == NEWS_CAUGHT:
        return people + card_name(news.a) + " is captured and sent home"s
    if what == NEWS_KEPT:
        return people + card_name(news.a) + " is captured and changes sides"s
    if what == NEWS_BOUGHT:
        return people + card_name(news.a) + " joins for "s + number(news.c) + " silver"s
    if what == NEWS_FORCED:
        return people + card_name(news.a) + " is forced to join, "s + number(news.c) + " to "s + number(news.d)
    if what == NEWS_RESISTED:
        return people + card_name(news.a) + " resists, "s + number(news.d) + " to "s + number(news.c)
    if what == NEWS_PILLAGED:
        return people + "pillages "s + card_name(news.a) + " for "s + number(news.c) + " silver"s
    if what == NEWS_RESTED:
        if news.b > 0:
            return people + card_name(news.b) + " is healed"s
        return people + "rests, and gives back "s + number(news.a) + " exhaustion"s
    if what == NEWS_GAINED:
        return people + "gains "s + number(news.a) + " silver"s
    if what == NEWS_OUT:
        return people + "the khan is out of the game"s
    if what == NEWS_ASSEMBLY:
        return people + "the assembly takes a standard, "s + number(news.a) + " left"s
    if what == NEWS_WINNER:
        return people + "khan of khans"s
    if what == NEWS_HURT:
        return people + card_name(news.a) + " is hurt"s
    if what == NEWS_STANDARD:
        return people + "the khan loses a standard, "s + number(news.a) + " left"s
    if what == NEWS_PAID_OFF:
        return people + "Dayir Usun pays 2 silver and gets away"s
    return ""s

# The round, and what the viewer saw with River Hunters.
fun memory(Game game, Int viewer) -> String:
    let text = ""s
    if game.t.players == 0:
        return text
    text = "Round "s + number(game.t.round)
    if game.t.round < FIRST_ASSEMBLY:
        text = text + ". The assembly begins with round "s + number(FIRST_ASSEMBLY)
    else:
        text = text + ". The assembly takes a standard after each round"s
    let seat = viewer + 0
    if viewer == -2:
        seat = game.acting + 0
    if seat >= 0 and seat < game.t.players:
        ref w = game.t.warlords[seat]
        if w.peeked.value != -1:
            text = text + ". You saw "s + card_name(kind_of(w.peeked.value)) + " on top in "s + region_name(w.peeked_at)
    return text
