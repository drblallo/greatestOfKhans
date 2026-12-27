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

# The name of the picture of a warlord
fun people_file(Int people) -> String:
    if people == 0:
        return "mongol"s
    if people == 1:
        return "kereyit"s
    if people == 2:
        return "naiman"s
    return "merkit"s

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

# What the tooltip of an action says. rules/game.md has the same rules.
fun action_title(Int code, Int count) -> String:
    if code == MOVE:
        return "Move "s + number(count)
    if code == ATTACK:
        return "Attack +"s + number(count)
    if code == SHOOT:
        return "Shoot +"s + number(count)
    if code == BUY:
        return "Buy "s + number(count)
    if code == FORCE:
        return "Force +"s + number(count)
    if code == PILLAGE:
        return "Pillage "s + number(count)
    if code == REST:
        return "Rest "s + number(count)
    return "Gain "s + number(count)

fun some(Int count, String one, String more) -> String:
    if count == 1:
        return "1 "s + one
    return number(count) + " "s + more

fun action_text(Int code, Int count) -> String:
    if code == MOVE:
        return "Move an army up to "s + some(count, "region"s, "regions"s) + ", but not into or through enemies. Each region of mountains or desert that you enter gives you an exhaustion card."s
    if code == ATTACK:
        return "Fight an enemy army in a region beside yours. Add "s + number(count) + " to your Strength. If you win, you move in. If you fail, this card goes home if it is a unit."s
    if code == SHOOT:
        return "Fight an enemy army in a region beside yours. Add "s + number(count) + " to your Strength. You lose nothing if you fail, and don't move in if you win."s
    if code == BUY:
        if count == 1:
            return "Look at the top card where your army is. You may buy it. If you don't, it goes to the bottom."s
        return "Look at the top "s + number(count) + " cards where your army is. You may buy one. The others go to the bottom."s
    if code == FORCE:
        return "Turn over the top card where your army is, and fight it. Add "s + number(count) + " to your Strength. If you win, it joins you. You get an exhaustion card either way."s
    if code == PILLAGE:
        if count == 1:
            return "The top card where your army is leaves the game. You get its price in silver, at least 1."s
        return "The top "s + number(count) + " cards where your army is leave the game. You get their prices in silver, at least 1 for each."s
    if code == REST:
        return "Give back "s + some(count, "exhaustion card"s, "exhaustion cards"s) + ". In place of one, you may heal a hurt general."s
    return "Take "s + number(count) + " silver."s

fun why_not(Int code) -> String:
    if code == MOVE:
        return "Not now: no army that can use this card can move."s
    if code == ATTACK or code == SHOOT:
        return "Not now: no enemy is in reach of an army that can use this card and has not fought yet this round."s
    return "Not now: there are no cards where an army that can use this card is."s

# How a question speaks of an army of the one who is asked
fun own_name(Int kind) -> String:
    if kind < 4:
        return "your khan"s
    return card_name(kind)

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
        return "where does "s + own_name(t.army) + " go?"s
    return "whom does "s + own_name(t.army) + " attack?"s

fun news_text(News news) -> String:
    let what = news.what
    let people = ""s
    if news.people >= 0:
        people = people_name(news.people) + ": "s
    if what == NEWS_ROUND:
        return "Round "s + number(news.a)
    if what == NEWS_MOVE:
        let text = people + card_name(news.a) + " went to "s + region_name(news.b)
        if news.c != 0:
            text = text + ", and was exhausted"s
        return text
    if what == NEWS_FIGHT_WON:
        return people + card_name(news.a) + " beat "s + card_name(news.b) + ", "s + number(news.c) + " to "s + number(news.d)
    if what == NEWS_FIGHT_LOST:
        return people + card_name(news.a) + " failed against "s + card_name(news.b) + ", "s + number(news.c) + " to "s + number(news.d)
    if what == NEWS_CAUGHT:
        return people + card_name(news.a) + " was captured and sent home"s
    if what == NEWS_KEPT:
        return people + card_name(news.a) + " was captured and changed sides"s
    if what == NEWS_BOUGHT:
        return people + card_name(news.a) + " joined for "s + number(news.c) + " silver"s
    if what == NEWS_FORCED:
        return people + "forced "s + card_name(news.a) + " to join, "s + number(news.c) + " to "s + number(news.d)
    if what == NEWS_RESISTED:
        return people + card_name(news.a) + " resisted, "s + number(news.d) + " to "s + number(news.c)
    if what == NEWS_PILLAGED:
        return people + "pillaged "s + card_name(news.a) + " for "s + number(news.c) + " silver"s
    if what == NEWS_RESTED:
        if news.b > 0:
            return people + card_name(news.b) + " was healed"s
        return people + "rested, and gave back "s + number(news.a) + " exhaustion"s
    if what == NEWS_GAINED:
        return people + "gained "s + number(news.a) + " silver"s
    if what == NEWS_OUT:
        return people + "the khan is out of the game"s
    if what == NEWS_ASSEMBLY:
        return people + "the assembly took a standard, "s + number(news.a) + " left"s
    if what == NEWS_WINNER:
        return people + "khan of khans"s
    if what == NEWS_HURT:
        return people + card_name(news.a) + " was hurt"s
    if what == NEWS_STANDARD:
        return people + "the khan lost a standard, "s + number(news.a) + " left"s
    if what == NEWS_PAID_OFF:
        return people + "Dayir Usun paid 2 silver and got away"s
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
