import game
import texts
import places
import rng
import experiment_types

# Each experiment plays the game again from its start, move by move. What happened comes from the news, which the rules
# write and never read. So replay_move() empties them before each move, and afterwards they hold the events of that move,
# the newest first.

fun replay_move(AnyGameAction move, Game now):
    let i = 0
    while i != 20:
        now.t.news[i].what = 0
        i = i + 1
    apply(move, now)

fun seat_of(Game g, Int people) -> Int:
    let i = 0
    while i != g.t.players:
        if g.t.warlords[i].people == people:
            return i
        i = i + 1
    return -1

fun people_won(Game g, Int people) -> Bool:
    return seat_of(g, people) == g.t.winner

# Whether a line of a chart is about the winner
fun line_of(Game g, Int seat) -> String:
    if seat == g.t.winner:
        return "Winner"s
    return "Others still in the game"s

fun code_name(Int code) -> String:
    if code == MOVE:
        return "Move"s
    if code == ATTACK:
        return "Attack"s
    if code == SHOOT:
        return "Shoot"s
    if code == BUY:
        return "Buy"s
    if code == RECRUIT:
        return "Recruit"s
    if code == PILLAGE:
        return "Pillage"s
    if code == REST:
        return "Rest"s
    if code == GAIN:
        return "Gain"s
    return "Order of a general"s

fun hand_kind(Game now, Int seat, Int slot) -> Int:
    return kind_of(now.t.warlords[seat].hand[slot].value)

# How many exhaustion cards are in a player's deck, hand and discard pile
fun tired_of(Game now, Int seat) -> Int:
    let count = 0
    let i = TROOPS + 0
    while i != COPIES:
        if kind_of(i) == EXHAUSTION and belongs_to(now.t, i, seat):
            count = count + 1
        i = i + 1
    return count

# The map of the game, as large as on the screen, with the name of every region where the steppe is played
fun start_map(PictureHeatmap result):
    result.picture = "steppe.jpg"s
    result.width = 1371
    result.height = 827
    result.radius = 40
    let region = 0
    while region != REGIONS:
        if realm_of(region) == STEPPE:
            let at = region_pixel(region)
            result.place(at.x, at.y, region_name(region))
        region = region + 1

fun add_region(PictureHeatmap result, Int region, Float count):
    let at = region_pixel(region)
    result.add(at.x, at.y, count)

# ---- who wins

# Win rate by people
# How often each people wins the games it plays in. With 4 players 25% is fair, and with 3 players 33%.
fun experiment_peoples(Game g, Vector<AnyGameAction> moves, Game start) -> WinRate:
    let result : WinRate
    result.unit = "games"s
    let i = 0
    while i != g.t.players:
        result.add(people_name(g.t.warlords[i].people) + ", "s + to_string(g.t.players) + " players"s, i == g.t.winner)
        i = i + 1
    return result

# Win rate by discs at the start of round 6
# Whether whoever is ahead early also wins. If "Most discs" wins far more often than the others, the game is decided too soon.
fun experiment_lead(Game g, Vector<AnyGameAction> moves, Game start) -> WinRate:
    let result : WinRate
    result.unit = "khans"s
    let now = start
    for move in moves:
        replay_move(move, now)
        if move is GameDrawCards and now.t.round == 6:
            let most = 0
            let fewest = 999
            let i = 0
            while i != now.t.players:
                if now.t.warlords[i].playing:
                    let count = discs_of(now.t, i)
                    if count > most:
                        most = count + 0
                    if count < fewest:
                        fewest = count + 0
                i = i + 1
            i = 0
            while i != now.t.players:
                if now.t.warlords[i].playing:
                    let count = discs_of(now.t, i)
                    if most == fewest:
                        result.add("All have the same"s, i == g.t.winner)
                    else if count == most:
                        result.add("Most discs"s, i == g.t.winner)
                    else if count == fewest:
                        result.add("Fewest discs"s, i == g.t.winner)
                    else:
                        result.add("In between"s, i == g.t.winner)
                i = i + 1
            return result
    return result

# Win rate by place in the turn order
# Each round counts once for every khan. If all are close to the average, a high bid is worth little.
fun experiment_turn_order(Game g, Vector<AnyGameAction> moves, Game start) -> WinRate:
    let result : WinRate
    result.unit = "rounds"s
    let now = start
    for move in moves:
        replay_move(move, now)
        if move is GameCommit and can now.end_turn():
            let t = now.t
            let place = 0
            while next_in_turn(t) != -1:
                let seat = next_in_turn(t)
                t.warlords[seat].done = true
                place = place + 1
                if place == 1:
                    result.add("Goes first"s, seat == g.t.winner)
                else if next_in_turn(t) == -1:
                    result.add("Goes last"s, seat == g.t.winner)
                else:
                    result.add("In the middle"s, seat == g.t.winner)
    return result

# ---- cards

# What happens to the cards that are drawn
# "Not played" is what is left in hand at the end of a turn. Many of those mean cards that are of no use when they come.
fun experiment_drawn(Game g, Vector<AnyGameAction> moves, Game start) -> Percentage:
    let result : Percentage
    result.unit = "cards"s
    let now = start
    for move in moves:
        if move is GameCommit:
            if hand_kind(now, now.acting, move.card.value) == EXHAUSTION:
                result.add("Exhaustion, as a bid"s)
            else:
                result.add("Bid"s)
        if move is GamePlayCard:
            if hand_kind(now, now.t.turn, move.card.value) == EXHAUSTION:
                result.add("Exhaustion, played"s)
            else:
                result.add("Played"s)
        if move is GameEndTurn:
            let i = 0
            while i != 4:
                if now.t.warlords[now.t.turn].hand[i].value != -1:
                    if hand_kind(now, now.t.turn, i) == EXHAUSTION:
                        result.add("Exhaustion, not played"s)
                    else:
                        result.add("Not played"s)
                i = i + 1
        replay_move(move, now)
    return result

# Win rate by action played
# How often each action is chosen, and how often whoever plays it wins the game. An action that is hardly chosen needs help.
fun experiment_played(Game g, Vector<AnyGameAction> moves, Game start) -> WinRate:
    let result : WinRate
    result.unit = "cards"s
    let now = start
    for move in moves:
        if move is GamePlayCard:
            let code = action_of(hand_kind(now, now.t.turn, move.card.value), move.choice.value)
            result.add(code_name(code), now.t.turn == g.t.winner)
        replay_move(move, now)
    return result

# Win rate by order given
# Which orders of generals are used, and how often whoever gives them wins the game. The rarest are under "Other".
fun experiment_orders(Game g, Vector<AnyGameAction> moves, Game start) -> WinRate:
    let result : WinRate
    result.unit = "orders"s
    let now = start
    for move in moves:
        replay_move(move, now)
        let i = 0
        while i != 20:
            ref news = now.t.news[i]
            if news.what == NEWS_ORDER:
                result.add(order_name(news.a), people_won(g, news.people))
            i = i + 1
    return result

# How khans get new cards
# Recruited are those who lost a fight against a card with "Recruit". Joined for free is the order of Hö'elün.
fun experiment_new_cards(Game g, Vector<AnyGameAction> moves, Game start) -> Percentage:
    let result : Percentage
    result.unit = "cards"s
    let now = start
    for move in moves:
        replay_move(move, now)
        let i = 0
        while i != 20:
            ref news = now.t.news[i]
            if news.what == NEWS_BOUGHT:
                if news.c == 0:
                    result.add("Joined for free"s)
                else:
                    result.add("Bought"s)
            if news.what == NEWS_RECRUITED:
                result.add("Recruited"s)
            if news.what == NEWS_BRIBED:
                result.add("Bought off from an enemy"s)
            if news.what == NEWS_TOOK:
                result.add("Kept from a fallen khan"s)
            i = i + 1
    return result

# ---- fights

# How often fights are won
# By whoever starts them. A low rate for recruiting means that buying is better.
fun experiment_fights(Game g, Vector<AnyGameAction> moves, Game start) -> WinRate:
    let result : WinRate
    result.unit = "fights"s
    let now = start
    for move in moves:
        let shoots = now.t.act_code == SHOOT
        replay_move(move, now)
        let i = 0
        while i != 20:
            ref news = now.t.news[i]
            if news.what == NEWS_FIGHT_WON or news.what == NEWS_FIGHT_LOST:
                let name = "Attack"s
                if shoots:
                    name = "Shoot"s
                if news.b < PLAYERS:
                    name = name + " a khan"s
                else:
                    name = name + " a unit"s
                result.add(name, news.what == NEWS_FIGHT_WON)
            if news.what == NEWS_RECRUITED:
                result.add("Recruit"s, true)
            if news.what == NEWS_RESISTED and news.c != 0:
                result.add("Recruit"s, false)
            i = i + 1
    return result

# By how much fights are won or lost
# Strength of the attacker minus that of the defender. Above 0 the attacker wins. Numbers near 0 are close fights.
fun experiment_margins(Game g, Vector<AnyGameAction> moves, Game start) -> Distribution:
    let result : Distribution
    result.x_label = "Attacker minus defender"s
    result.unit = "fights"s
    let now = start
    for move in moves:
        replay_move(move, now)
        let i = 0
        while i != 20:
            ref news = now.t.news[i]
            if news.what == NEWS_FIGHT_WON or news.what == NEWS_FIGHT_LOST:
                result.add(news.c - news.d)
            i = i + 1
    return result

# How often each unit wins when it attacks
# With "Attack", "Shoot" or the order of a general. Recruiting is left out. The rarest are under "Other".
fun experiment_attackers(Game g, Vector<AnyGameAction> moves, Game start) -> WinRate:
    let result : WinRate
    result.unit = "fights"s
    let now = start
    for move in moves:
        replay_move(move, now)
        let i = 0
        while i != 20:
            ref news = now.t.news[i]
            if news.what == NEWS_FIGHT_WON or news.what == NEWS_FIGHT_LOST:
                result.add(unit_name(news.a), news.what == NEWS_FIGHT_WON)
            i = i + 1
    return result

# How often each unit holds when it is attacked
# A unit that is attacked often and seldom holds is a burden.
fun experiment_defenders(Game g, Vector<AnyGameAction> moves, Game start) -> WinRate:
    let result : WinRate
    result.unit = "fights"s
    let now = start
    for move in moves:
        replay_move(move, now)
        let i = 0
        while i != 20:
            ref news = now.t.news[i]
            if news.what == NEWS_FIGHT_WON or news.what == NEWS_FIGHT_LOST:
                result.add(unit_name(news.b), news.what == NEWS_FIGHT_LOST)
            i = i + 1
    return result

fun unit_name(Int kind) -> String:
    if kind < PLAYERS:
        return "A khan"s
    return card_name(kind)

# How often the horde is paid at the end of a round, early and late in the game
# Whoever can't pay 1 silver for each card loses a card of the khan.
fun experiment_paid(Game g, Vector<AnyGameAction> moves, Game start) -> Percentage:
    let result : Percentage
    result.unit = "payments"s
    let now = start
    for move in moves:
        let round = now.t.round + 0
        replay_move(move, now)
        let i = 0
        while i != 20:
            ref news = now.t.news[i]
            let paid = news.what == NEWS_PAID
            if paid or (news.what == NEWS_BEATEN and news.b == 1):
                let when = "Round 11 on"s
                if round < 6:
                    when = "Rounds 1 to 5"s
                else if round < 11:
                    when = "Rounds 6 to 10"s
                if paid:
                    result.add(when + ", paid"s)
                else:
                    result.add(when + ", not paid"s)
            i = i + 1
    return result

# Which cards are lost in fights, or because the horde wasn't paid
# A khan is out when his last card is lost. The disc of a unit stays until its last card is lost.
fun experiment_lost_cards(Game g, Vector<AnyGameAction> moves, Game start) -> Percentage:
    let result : Percentage
    result.unit = "cards"s
    let now = start
    for move in moves:
        replay_move(move, now)
        let i = 0
        while i != 20:
            ref news = now.t.news[i]
            if news.what == NEWS_BEATEN:
                if news.b == 1:
                    result.add("Khan, horde not paid"s)
                else:
                    result.add("Khan, beaten"s)
            if news.what == NEWS_LOST:
                if news.b == 0:
                    result.add("Last card of a unit"s)
                else:
                    result.add("Unit that has more"s)
            i = i + 1
    return result

# Where fights happen
# On the map of the game. Counts attacks and shots, in the region of whoever is attacked.
fun experiment_fight_map(Game g, Vector<AnyGameAction> moves, Game start) -> PictureHeatmap:
    let result : PictureHeatmap
    start_map(result)
    result.unit = "fights"s
    let now = start
    for move in moves:
        if move is GameAttack:
            add_region(result, now.t.discs[move.foe.value].region, 1.0)
        replay_move(move, now)
    return result

# Where discs stand
# On the map of the game. Counts the discs in each region at the start of each round. Dim regions are those that nobody has a reason to visit.
fun experiment_disc_map(Game g, Vector<AnyGameAction> moves, Game start) -> PictureHeatmap:
    let result : PictureHeatmap
    start_map(result)
    result.unit = "discs"s
    let now = start
    for move in moves:
        replay_move(move, now)
        if move is GameDrawCards:
            let i = 0
            while i != DISCS:
                if now.t.discs[i].count != 0:
                    add_region(result, now.t.discs[i].region, 1.0)
                i = i + 1
    return result

# ---- round by round

# Cards in the deck by round
# All cards of a khan at the start of each round: hand, deck and discard pile, with exhaustion and the khan. Only of khans still in the game.
fun experiment_deck(Game g, Vector<AnyGameAction> moves, Game start) -> Lines:
    let result : Lines
    result.x_label = "Round"s
    result.y_label = "Cards of a khan"s
    result.unit = "khans"s
    let now = start
    for move in moves:
        replay_move(move, now)
        if move is GameDrawCards:
            let i = 0
            while i != now.t.players:
                if now.t.warlords[i].playing:
                    let cards = cards_of(now.t, i)
                    result.add("All khans"s, now.t.round, cards)
                    result.add(people_name(now.t.warlords[i].people), now.t.round, cards)
                i = i + 1
    return result

# Khan cards left per player by round
# At the start of each round, for games that are still going on. Whoever is out counts as 0.
fun experiment_khan_cards(Game g, Vector<AnyGameAction> moves, Game start) -> Lines:
    let result : Lines
    result.x_label = "Round"s
    result.y_label = "Khan cards left"s
    result.unit = "players"s
    let now = start
    for move in moves:
        replay_move(move, now)
        if move is GameDrawCards:
            let i = 0
            while i != now.t.players:
                let left = khan_cards(now.t, i)
                result.add("All players"s, now.t.round, left)
                result.add(people_name(now.t.warlords[i].people), now.t.round, left)
                i = i + 1
    return result

# Silver by round
# For the later winner and the others. If it keeps growing, there is too little to buy.
fun experiment_silver(Game g, Vector<AnyGameAction> moves, Game start) -> Lines:
    let result : Lines
    result.x_label = "Round"s
    result.y_label = "Silver of a khan"s
    result.unit = "khans"s
    let now = start
    for move in moves:
        replay_move(move, now)
        if move is GameDrawCards:
            let i = 0
            while i != now.t.players:
                if now.t.warlords[i].playing:
                    result.add(line_of(g, i), now.t.round, now.t.warlords[i].silver)
                i = i + 1
    return result

# ---- length

# Rounds per game
# After round 40 whoever has the most cards of their khan wins, so games of 40 rounds didn't come to an end by themselves.
fun experiment_rounds(Game g, Vector<AnyGameAction> moves, Game start) -> Distribution:
    let result : Distribution
    result.x_label = "Rounds"s
    result.unit = "games"s
    result.add(g.t.round)
    return result

# Rounds that a beaten khan waits
# From the fall of a khan to the end of the game. The last one to fall waits 0 rounds.
fun experiment_waiting(Game g, Vector<AnyGameAction> moves, Game start) -> Distribution:
    let result : Distribution
    result.x_label = "Rounds until the end"s
    result.unit = "khans"s
    let now = start
    for move in moves:
        replay_move(move, now)
        let i = 0
        while i != 20:
            if now.t.news[i].what == NEWS_OUT:
                result.add(g.t.round - now.t.round)
            i = i + 1
    return result

# ---- what if

# A game after its setup, before anybody has drawn cards
fun set_up_game(RNG rng, Int players) -> Game:
    let g = play()
    let count : BInt<3, 5>
    count.value = players + 0
    g.set_players_count(count)
    let luck : Luck
    luck.value = rng.randint(0, 64)
    g.shuffle_cards(luck)
    luck.value = rng.randint(0, 64)
    g.cut_cards(luck)
    luck.value = rng.randint(0, 64)
    g.deal_peoples(luck)
    return g

# Two cards of the khan instead of three
# Shows how much shorter the game gets, and whether the strong peoples win even more.
fun configure_two_khan_cards(RNG rng, Int players) -> Game:
    let g = set_up_game(rng, players)
    let i = 0
    while i != players:
        put(g.t, take_card(g.t, khan_disc(g.t, i)), GONE)
        uncount_card(g.t, khan_disc(g.t, i))
        i = i + 1
    return g

# Five silver for each people
# Mongols have 5, Merkit 4, Kereyit and Naiman 3. Shows whether silver makes the difference between the peoples.
fun configure_same_silver(RNG rng, Int players) -> Game:
    let g = set_up_game(rng, players)
    let i = 0
    while i != players:
        g.t.warlords[i].silver = 5
        i = i + 1
    return g
