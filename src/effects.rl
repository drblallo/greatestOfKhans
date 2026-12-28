import game
import texts
import places

# What the screen shows for a moment after each move. The rules know nothing of it: the move is made on a copy of the game,
# and what differs afterwards is shown. So every rule that moves a disc or pays silver is shown, also those that come later.

# How long everything after one move lasts at most, in milliseconds
const SHOW_MOMENT = 2600
# When an attacker reaches the enemy
const SHOW_IMPACT = 450

# What an effect looks like
const SHOW_DISC_THERE = 0
const SHOW_DISC_BACK = 1
const SHOW_ARROW = 2
const SHOW_TRAIL = 3
const SHOW_CLASH = 4
const SHOW_ARRIVAL = 5
const SHOW_NOTE = 6
const SHOW_TURNED_UP = 7
const SHOW_PLAYED_CARD = 8
const SHOW_BIG_NOTE = 9

# The colour of a note
const SHOW_PLAIN_NOTE = 0
const SHOW_GOOD = 1
const SHOW_BAD = 2

cls Effect:
    Int look
    Pixel start
    Pixel end
    # When it begins and how long it lasts, in milliseconds
    Int wait
    Int time
    Piece disc
    Int people
    Int card
    # The action on a played card
    Int choice
    String text
    Int tone

fun effect(Int look, Pixel start, Pixel end, Int wait, Int time) -> Effect:
    let e : Effect
    e.look = look
    e.start = start
    e.end = end
    e.wait = wait
    e.time = time
    e.text = ""s
    return e

# Where an effect is at a moment, from 0 to 1000 of the whole. Nowhere before it begins and after it ends.
fun effect_at(Effect e, Int progress) -> Pixel { ((progress * SHOW_MOMENT) / 1000) >= e.wait, ((progress * SHOW_MOMENT) / 1000) < (e.wait + e.time) }:
    let part = ((((progress * SHOW_MOMENT) / 1000) - e.wait) * 1000) / e.time
    # There and back
    if e.look == SHOW_DISC_BACK:
        part = part * 2
        if part > 1000:
            part = 2000 - part
    # Notes and cards rise quickly, and then stay to be read.
    if e.look == SHOW_NOTE or e.look == SHOW_TURNED_UP or e.look == SHOW_PLAYED_CARD:
        part = part * 5
        if part > 1000:
            part = 1000
    return pixel(e.start.x + (((e.end.x - e.start.x) * part) / 1000), e.start.y + (((e.end.y - e.start.y) * part) / 1000))

fun within_map(Int x, Int y) -> Pixel:
    let place = pixel(x, y)
    if place.x < 110:
        place.x = 110
    if place.x > 1110:
        place.x = 1110
    if place.y < 62:
        place.y = 62
    if place.y > 560:
        place.y = 560
    return place

fun note(Pixel at, Int wait, Int time, String text, Int tone) -> Effect:
    let e = effect(SHOW_NOTE, within_map(at.x, at.y - 14), within_map(at.x, at.y - 40), wait, time)
    e.text = text
    e.tone = tone
    return e

fun signed(Int n) -> String:
    if n > 0:
        return "+"s + number(n)
    return "-"s + number(0 - n)

fun tone_of(Int n) -> Int:
    if n > 0:
        return SHOW_GOOD + 0
    return SHOW_BAD + 0

# The game after a move, with nothing in the news but this move
fun made(Game game, AnyGameAction action) -> Game:
    let after = game
    let i = 0
    while i != 20:
        after.t.news[i].what = 0
        i = i + 1
    apply(action, after)
    return after

# The end of a round is part of the last move, but it is shown when the next round begins. Then the news still says it.
fun paid_by(Game after, Int seat) -> Int:
    let i = 0
    while i != 20:
        ref news = after.t.news[i]
        if news.what == NEWS_PAID and news.people == after.t.warlords[seat].people:
            return news.a + 0
        i = i + 1
    return 0

fun lost_for_pay(Game after, Int seat) -> Bool:
    let i = 0
    while i != 20:
        ref news = after.t.news[i]
        if news.what == NEWS_BEATEN and news.b == 1 and news.people == after.t.warlords[seat].people:
            return true
        i = i + 1
    return false

fun has_news(Game game, Int what) -> Bool:
    let i = 0
    while i != 20:
        if game.t.news[i].what == what:
            return true
        i = i + 1
    return false

# A dotted line behind a disc that has moved
fun add_trail(Vector<Effect> shown, Pixel from, Pixel to, Int people, Int wait):
    let i = 1
    while i != 9:
        let at = pixel(from.x + (((to.x - from.x) * i) / 9), from.y + (((to.y - from.y) * i) / 9))
        let dot = effect(SHOW_TRAIL, at, at, wait + (i * 45), 1300)
        dot.people = people + 0
        shown.append(dot)
        i = i + 1

# A card of a pile, and what became of it
fun add_turned(Vector<Effect> shown, Int kind, Int region, String text, Int tone):
    let at = region_pixel(region)
    let e = effect(SHOW_TURNED_UP, pixel(at.x, at.y), within_map(at.x, at.y - 20), 0, 2300)
    if e.end.y < 128:
        e.end.y = 128
    if e.end.y > 490:
        e.end.y = 490
    e.card = kind + 0
    e.text = text
    e.tone = tone
    shown.append(e)

fun on_map(Game game, AnyGameAction action) -> Vector<Effect>:
    let shown : Vector<Effect>
    if game.t.players == 0:
        return shown
    let after = made(game, action)
    let foe = -1
    let wait = 0
    if action is GameAttack:
        # The attacker rides there, or shoots. Whoever loses falls when he arrives.
        foe = action.foe.value + 0
        wait = SHOW_IMPACT + 0
        let mine = game.t.disc + 0
        let from = disc_at(game, mine)
        let to = disc_at(game, foe)
        let shoots = game.t.act_code == SHOOT
        if shoots:
            let i = 0
            while i != 3:
                shown.append(effect(SHOW_ARROW, pixel(from.x, from.y + (i * 9) - 9), pixel(to.x, to.y + (i * 9) - 9), i * 60, SHOW_IMPACT - 60))
                i = i + 1
        else if after.t.discs[mine].region == game.t.discs[mine].region:
            let rider = effect(SHOW_DISC_BACK, from, pixel(((from.x * 1) + (to.x * 3)) / 4, ((from.y * 1) + (to.y * 3)) / 4), 0, SHOW_IMPACT * 2)
            rider.disc = game.t.discs[mine]
            rider.disc.count = 1
            shown.append(rider)
        let target = effect(SHOW_DISC_THERE, to, to, 0, SHOW_IMPACT + 150)
        target.disc = game.t.discs[foe]
        if after.t.discs[foe].region != game.t.discs[foe].region or after.t.discs[foe].count == 0:
            shown.append(target)
        shown.append(effect(SHOW_CLASH, to, to, 0, SHOW_MOMENT))
        let result = number(after.t.duel.power) + " to "s + number(after.t.duel.guard)
        let tone = SHOW_BAD + 0
        if after.t.won:
            tone = SHOW_GOOD + 0
            if is_khan(foe):
                result = result + ": the khan is beaten!"s
            else if has_news(after, NEWS_SAVED):
                result = result + ": beaten, but saved"s
            else:
                result = result + ": a card is lost"s
        else:
            result = result + ": they hold"s
        shown.append(note(to, SHOW_IMPACT, 2000, result, tone))
    let i = 0
    while i != DISCS:
        ref old = game.t.discs[i]
        ref new = after.t.discs[i]
        let ended = false
        if old.count != 0:
            ended = lost_for_pay(after, old.owner)
        if ended:
            i = i + 0
        else if old.count != 0 and new.count != 0:
            if old.region != new.region:
                add_trail(shown, disc_at(game, i), disc_at(after, i), new.people, 0)
            else if new.count > old.count:
                shown.append(note(disc_at(after, i), 300, 1500, "+1 card"s, SHOW_GOOD))
            else if new.count < old.count and i != foe:
                shown.append(note(disc_at(after, i), wait, 1500, "-1 card"s, SHOW_BAD))
        else if new.count != 0:
            let place = disc_at(after, i)
            shown.append(effect(SHOW_ARRIVAL, place, place, 0, SHOW_MOMENT))
        else if old.count != 0 and i != foe:
            let place = disc_at(game, i)
            let ghost = effect(SHOW_DISC_THERE, place, place, 0, SHOW_IMPACT + 150)
            ghost.disc = old
            shown.append(ghost)
            shown.append(effect(SHOW_CLASH, place, place, 0, SHOW_MOMENT))
        i = i + 1
    i = 0
    while i != 20:
        ref news = after.t.news[i]
        if news.what == NEWS_BOUGHT:
            if news.c == 0:
                add_turned(shown, news.a, news.b, "Joins for free"s, SHOW_GOOD)
            else:
                add_turned(shown, news.a, news.b, "Joins for "s + number(news.c) + " silver"s, SHOW_GOOD)
        if news.what == NEWS_RECRUITED:
            add_turned(shown, news.a, news.b, number(news.c) + " to "s + number(news.d) + ": joins!"s, SHOW_GOOD)
        if news.what == NEWS_RESISTED:
            if news.c == 0:
                add_turned(shown, news.a, news.b, "Doesn't join"s, SHOW_BAD)
            else:
                add_turned(shown, news.a, news.b, number(news.c) + " to "s + number(news.d) + ": resists"s, SHOW_BAD)
        if news.what == NEWS_PILLAGED:
            add_turned(shown, news.a, news.b, "Pillaged: +"s + number(news.c) + " silver"s, SHOW_PLAIN_NOTE)
        if news.what == NEWS_MOVE and news.c > 0:
            let to = region_pixel(news.b)
            shown.append(note(pixel(to.x + 16, to.y), 450, 1700, "+"s + number(news.c) + " exhaustion"s, SHOW_BAD))
        i = i + 1
    return shown

# ---- beside the map

# The corner of a plaque
fun plaque_corner(Int seat) -> Pixel:
    return pixel(1240, 48 + (seat * 62))

fun add_change(Vector<Effect> shown, Int seat, Int x, Int change, Int wait):
    if change == 0:
        return
    let corner = plaque_corner(seat)
    let e = effect(SHOW_NOTE, pixel(corner.x + x, corner.y + 44), pixel(corner.x + x, corner.y + 6), wait, 1900)
    e.text = signed(change)
    e.tone = tone_of(change)
    shown.append(e)

# A card of the khan is lost
fun add_burst(Vector<Effect> shown, Int seat):
    let corner = plaque_corner(seat)
    let at = pixel(corner.x + 254, corner.y + 38)
    shown.append(effect(SHOW_CLASH, at, at, 0, SHOW_MOMENT))

fun add_big(Vector<Effect> shown, String text, Int y, Int wait):
    let e = effect(SHOW_BIG_NOTE, pixel(520, y), pixel(520, y), wait, 1300)
    e.text = text
    shown.append(e)

fun beside_map(Game game, AnyGameAction action) -> Vector<Effect>:
    let shown : Vector<Effect>
    if game.t.players == 0:
        return shown
    let after = made(game, action)
    let wait = 0
    if action is GameAttack:
        wait = SHOW_IMPACT + 0
    let bids = false
    let i = 0
    while i != game.t.players:
        ref old = game.t.warlords[i]
        ref new = after.t.warlords[i]
        if old.playing and !lost_for_pay(after, i):
            add_change(shown, i, 100, new.silver + paid_by(after, i) - old.silver, wait)
            # Cards that he only looks at, to sort them, are still his.
            if new.playing and game.t.act_code != SORT and after.t.act_code != SORT:
                add_change(shown, i, 166, cards_of(after.t, i) - cards_of(game.t, i), wait)
            if khan_cards(after.t, i) != khan_cards(game.t, i):
                add_burst(shown, i)
            if !new.playing:
                add_big(shown, "The khan of the "s + people_name(old.people) + " has fallen"s, 430, wait)
        if old.bid == -1 and new.bid != -1:
            bids = true
        i = i + 1
    if bids and after.acting >= 0:
        add_big(shown, people_name(after.t.warlords[after.acting].people) + " go first"s, 430, 0)
    if action is GamePlayCard:
        let card = effect(SHOW_PLAYED_CARD, pixel(1112, 640), pixel(1112, 496), 0, 1900)
        card.card = kind_of(game.t.warlords[game.t.turn].hand[action.card.value].value)
        card.choice = action.choice.value + 0
        card.people = game.t.warlords[game.t.turn].people + 0
        card.text = people_name(card.people) + " play"s
        shown.append(card)
    return shown

# Before a round begins, the newest news are who paid the horde and who couldn't.
fun beside_round(Game game) -> Vector<Effect>:
    let shown : Vector<Effect>
    let lines = 0
    let i = 0
    while i != 20:
        ref news = game.t.news[i]
        let unpaid = news.what == NEWS_BEATEN and news.b == 1
        if news.what != NEWS_PAID and news.what != NEWS_OUT and !unpaid:
            i = 20
        else:
            let seat = 0
            while seat != game.t.players:
                if game.t.warlords[seat].people == news.people:
                    if news.what == NEWS_PAID:
                        add_change(shown, seat, 100, 0 - news.a, 0)
                    if unpaid:
                        add_change(shown, seat, 166, -1, 0)
                        add_burst(shown, seat)
                        let text = "The horde of the "s + people_name(news.people) + " wasn't paid"s
                        if news.a == 0:
                            text = text + ": their khan has fallen"s
                        add_big(shown, text, 430 - (lines * 80), 0)
                        lines = lines + 1
                seat = seat + 1
            i = i + 1
    let wait = 0
    if lines != 0:
        wait = 1300
    add_big(shown, "Round "s + number(game.t.round + 1), 430, wait)
    return shown

# What is shown beside the map has a type of its own, because it is drawn in fewer ways.
cls Beside:
    Effect effect

fun beside(Vector<Effect> effects) -> Vector<Beside>:
    let shown : Vector<Beside>
    let i = 0
    while i != effects.size():
        let one : Beside
        one.effect = effects.get(i)
        shown.append(one)
        i = i + 1
    return shown

# An animation belongs to one kind of move, so every move of a player has two: one on the map and one beside it.

fun side_draw_cards(Game game, GameDrawCards action) -> Vector<Beside>:
    return beside(beside_round(game))

fun map_commit(Game game, GameCommit action) -> Vector<Effect>:
    let any : AnyGameAction
    any = action
    return on_map(game, any)

fun side_commit(Game game, GameCommit action) -> Vector<Beside>:
    let any : AnyGameAction
    any = action
    return beside(beside_map(game, any))

fun map_play_card(Game game, GamePlayCard action) -> Vector<Effect>:
    let any : AnyGameAction
    any = action
    return on_map(game, any)

fun side_play_card(Game game, GamePlayCard action) -> Vector<Beside>:
    let any : AnyGameAction
    any = action
    return beside(beside_map(game, any))

fun map_end_turn(Game game, GameEndTurn action) -> Vector<Effect>:
    let any : AnyGameAction
    any = action
    return on_map(game, any)

fun side_end_turn(Game game, GameEndTurn action) -> Vector<Beside>:
    let any : AnyGameAction
    any = action
    return beside(beside_map(game, any))

fun map_pick_region(Game game, GamePickRegion action) -> Vector<Effect>:
    let any : AnyGameAction
    any = action
    return on_map(game, any)

fun side_pick_region(Game game, GamePickRegion action) -> Vector<Beside>:
    let any : AnyGameAction
    any = action
    return beside(beside_map(game, any))

fun map_pick_warlord(Game game, GamePickWarlord action) -> Vector<Effect>:
    let any : AnyGameAction
    any = action
    return on_map(game, any)

fun side_pick_warlord(Game game, GamePickWarlord action) -> Vector<Beside>:
    let any : AnyGameAction
    any = action
    return beside(beside_map(game, any))

fun map_discard_card(Game game, GameDiscardCard action) -> Vector<Effect>:
    let any : AnyGameAction
    any = action
    return on_map(game, any)

fun side_discard_card(Game game, GameDiscardCard action) -> Vector<Beside>:
    let any : AnyGameAction
    any = action
    return beside(beside_map(game, any))

fun map_buy_card(Game game, GameBuyCard action) -> Vector<Effect>:
    let any : AnyGameAction
    any = action
    return on_map(game, any)

fun side_buy_card(Game game, GameBuyCard action) -> Vector<Beside>:
    let any : AnyGameAction
    any = action
    return beside(beside_map(game, any))

fun map_buy_nothing(Game game, GameBuyNothing action) -> Vector<Effect>:
    let any : AnyGameAction
    any = action
    return on_map(game, any)

fun side_buy_nothing(Game game, GameBuyNothing action) -> Vector<Beside>:
    let any : AnyGameAction
    any = action
    return beside(beside_map(game, any))

fun map_recall_unit(Game game, GameRecallUnit action) -> Vector<Effect>:
    let any : AnyGameAction
    any = action
    return on_map(game, any)

fun side_recall_unit(Game game, GameRecallUnit action) -> Vector<Beside>:
    let any : AnyGameAction
    any = action
    return beside(beside_map(game, any))

fun map_buy_off(Game game, GameBuyOff action) -> Vector<Effect>:
    let any : AnyGameAction
    any = action
    return on_map(game, any)

fun side_buy_off(Game game, GameBuyOff action) -> Vector<Beside>:
    let any : AnyGameAction
    any = action
    return beside(beside_map(game, any))

fun map_put_back(Game game, GamePutBack action) -> Vector<Effect>:
    let any : AnyGameAction
    any = action
    return on_map(game, any)

fun side_put_back(Game game, GamePutBack action) -> Vector<Beside>:
    let any : AnyGameAction
    any = action
    return beside(beside_map(game, any))

fun map_use_disc(Game game, GameUseDisc action) -> Vector<Effect>:
    let any : AnyGameAction
    any = action
    return on_map(game, any)

fun side_use_disc(Game game, GameUseDisc action) -> Vector<Beside>:
    let any : AnyGameAction
    any = action
    return beside(beside_map(game, any))

fun map_stop(Game game, GameStop action) -> Vector<Effect>:
    let any : AnyGameAction
    any = action
    return on_map(game, any)

fun side_stop(Game game, GameStop action) -> Vector<Beside>:
    let any : AnyGameAction
    any = action
    return beside(beside_map(game, any))

fun map_move_to(Game game, GameMoveTo action) -> Vector<Effect>:
    let any : AnyGameAction
    any = action
    return on_map(game, any)

fun side_move_to(Game game, GameMoveTo action) -> Vector<Beside>:
    let any : AnyGameAction
    any = action
    return beside(beside_map(game, any))

fun map_attack(Game game, GameAttack action) -> Vector<Effect>:
    let any : AnyGameAction
    any = action
    return on_map(game, any)

fun side_attack(Game game, GameAttack action) -> Vector<Beside>:
    let any : AnyGameAction
    any = action
    return beside(beside_map(game, any))

fun map_stop_attacking(Game game, GameStopAttacking action) -> Vector<Effect>:
    let any : AnyGameAction
    any = action
    return on_map(game, any)

fun side_stop_attacking(Game game, GameStopAttacking action) -> Vector<Beside>:
    let any : AnyGameAction
    any = action
    return beside(beside_map(game, any))

fun map_keep_card(Game game, GameKeepCard action) -> Vector<Effect>:
    let any : AnyGameAction
    any = action
    return on_map(game, any)

fun side_keep_card(Game game, GameKeepCard action) -> Vector<Beside>:
    let any : AnyGameAction
    any = action
    return beside(beside_map(game, any))

fun map_keep_no_more(Game game, GameKeepNoMore action) -> Vector<Effect>:
    let any : AnyGameAction
    any = action
    return on_map(game, any)

fun side_keep_no_more(Game game, GameKeepNoMore action) -> Vector<Beside>:
    let any : AnyGameAction
    any = action
    return beside(beside_map(game, any))

fun map_retreat_to(Game game, GameRetreatTo action) -> Vector<Effect>:
    let any : AnyGameAction
    any = action
    return on_map(game, any)

fun side_retreat_to(Game game, GameRetreatTo action) -> Vector<Beside>:
    let any : AnyGameAction
    any = action
    return beside(beside_map(game, any))

fun map_scout(Game game, GameScout action) -> Vector<Effect>:
    let any : AnyGameAction
    any = action
    return on_map(game, any)

fun side_scout(Game game, GameScout action) -> Vector<Beside>:
    let any : AnyGameAction
    any = action
    return beside(beside_map(game, any))

fun map_scout_nowhere(Game game, GameScoutNowhere action) -> Vector<Effect>:
    let any : AnyGameAction
    any = action
    return on_map(game, any)

fun side_scout_nowhere(Game game, GameScoutNowhere action) -> Vector<Beside>:
    let any : AnyGameAction
    any = action
    return beside(beside_map(game, any))
