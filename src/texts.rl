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
    if code == RECRUIT:
        return "Recruit +"s + number(count)
    if code == PILLAGE:
        return "Pillage "s + number(count)
    if code == REST:
        return "Rest "s + number(count)
    return "Gain "s + number(count)

fun some(Int count, String one, String more) -> String:
    if count == 1:
        return "1 "s + one
    return number(count) + " "s + more

# Who acts with a card, and where
fun actor(Int kind) -> String:
    if kind < PLAYERS:
        return "Your khan"s
    return "One of your "s + card_name(kind)

fun place_text(Int kind) -> String:
    if kind < PLAYERS:
        return " where your khan is"s
    if is_general(kind):
        return " in a region where you have a disc"s
    return " in a region with your "s + card_name(kind)

fun action_text(Int kind, Int code, Int count) -> String:
    if code == MOVE:
        return actor(kind) + " moves up to "s + some(count, "region"s, "regions"s) + ", but not into or through enemies. You get an exhaustion card for each region of mountains or desert."s
    if code == ATTACK:
        return actor(kind) + " fights an enemy in a region beside, with +"s + number(count) + " Strength. If you win, the enemy loses a card, and you get the price of a unit and "s + number(LOOT) + " more in silver. If nobody is left there, you move in. If you fail, nothing happens."s
    if code == SHOOT:
        return actor(kind) + " fights an enemy in a region beside, with +"s + number(count) + " Strength. The enemy turns over only one card. If you win, the enemy loses a card, and you get the price of a unit and "s + number(LOOT) + " more in silver. You don't move in."s
    if code == BUY:
        if count == 1:
            return "Look at the top card"s + place_text(kind) + ". You may buy it. If you don't, it goes to the bottom."s
        return "Look at the top "s + number(count) + " cards"s + place_text(kind) + ". You may buy one. The others go to the bottom."s
    if code == RECRUIT:
        return "Fight the top card"s + place_text(kind) + ", with +"s + number(count) + " Strength. If you win, it joins you. You get an exhaustion card either way."s
    if code == PILLAGE:
        if count == 1:
            return "The top card"s + place_text(kind) + " leaves the game. You get its price and "s + number(LOOT) + " more in silver."s
        return "The top "s + number(count) + " cards"s + place_text(kind) + " leave the game. You get their prices in silver, and "s + number(LOOT) + " more for each."s
    if code == REST:
        return "Give back "s + some(count, "exhaustion card"s, "exhaustion cards"s) + " from your hand or discard pile."s
    return "Take "s + number(count) + " silver."s

fun why_not(Int code) -> String:
    if code == MOVE:
        return "Not now: nobody who could move has a free region beside them."s
    if is_fight(code):
        return "Not now: there is no enemy in reach whom you may attack."s
    if code == PEACE:
        return "Not now: this costs 2 silver."s
    if code == BRIBE:
        return "Not now: there is no enemy unit beside your discs that you can pay for."s
    if code == RECALL:
        return "Not now: there is no unit in your discard pile."s
    if code == WARN:
        return "Not now: no other khan has cards in hand."s
    if code == TIRE:
        return "Not now: no enemy is beside your discs."s
    if code == TOGETHER:
        return "Not now: no region beside your discs is free."s
    return "Not now: there are no cards left there."s

# How a question speaks of a disc of the one who is asked
fun own_name(Int kind) -> String:
    if kind < 4:
        return "your khan"s
    return card_name(kind)

fun question(Game game) -> String:
    ref t = game.t
    if can game.end_turn():
        return "click an action on a card, or end the turn."s
    if t.turn_over or t.card == -1:
        return "commit a card to initiative. The highest number goes first."s
    if can game.buy_nothing():
        return "buy one of these cards, or nothing."s
    if can game.scout_nowhere():
        return "look at the top card of a location, or don't."s
    if t.act_code == WARN and t.heir != NOBODY:
        return "which of their cards is discarded?"s
    if t.heir != NOBODY:
        return "keep cards of the fallen khan, for "s + number(KEEP) + " silver each. You have "s + number(t.warlords[t.heir].silver) + "."s
    if t.act_code == SORT:
        return "put them back on your pile one by one. The last one will be on top."s
    if game.acting != t.turn:
        return "your khan was beaten. Where does he go?"s
    if t.act_code == PEACE:
        return "click the khan you pay for peace."s
    if t.act_code == WARN:
        return "click the khan whose hand you want to see."s
    if t.act_code == TIRE:
        return "click the khan who gets 2 exhaustion cards."s
    if t.act_code == RECALL:
        return "click a unit to take its card back."s
    if t.act_code == BRIBE and t.foe != -1:
        return "to which of your regions does it come?"s
    if t.act_code == BRIBE:
        return "which enemy unit do you buy off?"s
    if t.act_code == TOGETHER and t.region != -1:
        return "where do they all go?"s
    if t.disc == -1 and t.left == 0:
        return "in which region?"s
    if t.disc == -1 and t.optional:
        return "which other unit, if any?"s
    if t.disc == -1:
        return "which unit does this?"s
    let name = own_name(t.discs[t.disc].kind)
    if t.again:
        return "attack once more with "s + name + "?"s
    if is_fight(t.act_code):
        return "whom does "s + name + " attack?"s
    if t.kind == MUQALI:
        return "where does "s + name + " go, or whom do they attack?"s
    return "where does "s + name + " go?"s

fun left_text(Int cards) -> String:
    if cards == 0:
        return ", the last one"s
    return ", "s + number(cards) + " left"s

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
            text = text + ", "s + number(news.c) + " exhaustion"s
        return text
    if what == NEWS_FIGHT_WON:
        return people + card_name(news.a) + " beat "s + card_name(news.b) + ", "s + number(news.c) + " to "s + number(news.d)
    if what == NEWS_FIGHT_LOST:
        return people + card_name(news.a) + " failed against "s + card_name(news.b) + ", "s + number(news.c) + " to "s + number(news.d)
    if what == NEWS_LOST:
        return people + "lost a card of "s + card_name(news.a) + left_text(news.b)
    if what == NEWS_SAVED:
        return people + "Boroqul saved "s + card_name(news.a)
    if what == NEWS_BOUGHT:
        if news.c == 0:
            return people + card_name(news.a) + " joined for free"s
        return people + card_name(news.a) + " joined for "s + number(news.c) + " silver"s
    if what == NEWS_RECRUITED:
        return people + "recruited "s + card_name(news.a) + ", "s + number(news.c) + " to "s + number(news.d)
    if what == NEWS_RESISTED:
        if news.c == 0:
            return people + card_name(news.a) + " did not join"s
        return people + card_name(news.a) + " resisted, "s + number(news.d) + " to "s + number(news.c)
    if what == NEWS_PILLAGED:
        return people + "pillaged "s + card_name(news.a) + " for "s + number(news.c) + " silver"s
    if what == NEWS_RESTED:
        return people + "rested, and gave back "s + number(news.a) + " exhaustion"s
    if what == NEWS_GAINED:
        return people + "gained "s + number(news.a) + " silver"s
    if what == NEWS_OUT:
        return people + "the khan is out of the game"s
    if what == NEWS_ORDER:
        return people + card_name(news.a) + ", "s + order_name(news.a)
    if what == NEWS_WINNER:
        return people + "khan of khans"s
    if what == NEWS_TOOK:
        return people + "kept "s + card_name(news.a) + " for "s + number(news.b) + " silver"s
    if what == NEWS_BEATEN and news.b == 1:
        return people + "no silver for the horde, which costs a card of the khan"s + left_text(news.a)
    if what == NEWS_BEATEN:
        return people + "the khan was beaten, and lost a card"s + left_text(news.a)
    if what == NEWS_PAID:
        return people + "paid the horde "s + number(news.a) + " silver"s
    if what == NEWS_BRIBED:
        return people + "bought off "s + card_name(news.a) + " for "s + number(news.b) + " silver"s
    if what == NEWS_WARNED:
        return people + "had to discard "s + card_name(news.a)
    if what == NEWS_TIRED:
        return people + "got 2 exhaustion cards"s
    return ""s

# The round, orders that still count, and what the viewer saw with River Hunters.
fun memory(Game game, Int viewer) -> String:
    let text = ""s
    if game.t.players == 0:
        return text
    text = "Round "s + number(game.t.round) + ". "s
    if game.t.round == 1:
        text = text + "The mouse wheel zooms the map, and dragging moves it. "s
    let i = 0
    while i != game.t.players:
        ref o = game.t.warlords[i]
        if o.playing:
            let name = people_name(o.people)
            if o.fort != -1:
                text = text + name + ": +2 when attacked in "s + region_name(o.fort) + ". "s
            if o.safe != -1:
                text = text + name + ": can't be attacked in "s + region_name(o.safe) + ". "s
            if o.save:
                text = text + name + ": the next unit lost is saved. "s
            if o.knives:
                text = text + name + ": a unit that beats theirs loses a card too. "s
            if o.peace != -1:
                text = text + name + ": peace with the "s + people_name(game.t.warlords[o.peace].people) + ". "s
        i = i + 1
    let seat = viewer + 0
    if viewer == -2:
        seat = game.acting + 0
    if seat >= 0 and seat < game.t.players:
        ref w = game.t.warlords[seat]
        if w.peeked.value != -1:
            text = text + "You saw "s + card_name(kind_of(w.peeked.value)) + " on top in "s + region_name(w.peeked_at) + "."s
    return text
