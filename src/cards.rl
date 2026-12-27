import cards_data
import board
import string

# The cards of the steppe. tools/make_cards.py makes cards_data.rl from docs/cards.

# What a card is.
const KHAN = 0
const GENERAL = 1
const UNIT = 2
const EXHAUSTED = 3

# What an action does. 0 is no action.
const MOVE = 1
const ATTACK = 2
const SHOOT = 3
const BUY = 4
const RECRUIT = 5
const PILLAGE = 6
const REST = 7
const GAIN = 8
# The own order of a general. order_code() in table.rl says what it does.
const ORDER = 9

cls Cards:
    Int[63] kind
    Int[63] origin
    Int[63] bid
    Int[63] strength
    Int[63] price
    Int[63] home
    # The four actions of each kind, at kind * 4, and their numbers.
    Int[252] code
    Int[252] number
    # The kind of each copy, and where it starts.
    Int[168] copy
    Int[168] start
    # The copies of a kind follow each other: the first of them, and how many there are.
    Int[63] first
    Int[63] many
    Int[4] silver

fun two_digits(String text, Int at) -> Int:
    return (digit(text, at) * 10) + digit(text, at + 1)

fun make_cards() -> Cards:
    let cards : Cards
    let text = kinds_text()
    let i = 0
    while i != KINDS:
        let at = i * 16
        cards.kind[i] = digit(text, at)
        cards.origin[i] = digit(text, at + 1)
        cards.bid[i] = digit(text, at + 2)
        cards.strength[i] = digit(text, at + 3)
        cards.price[i] = digit(text, at + 4)
        cards.home[i] = two_digits(text, at + 6)
        let k = 0
        while k != 4:
            cards.code[(i * 4) + k] = digit(text, at + 8 + (k * 2))
            cards.number[(i * 4) + k] = digit(text, at + 9 + (k * 2))
            k = k + 1
        i = i + 1
    let copies = copies_text()
    i = 0
    while i != COPIES:
        cards.copy[i] = two_digits(copies, i * 4)
        cards.start[i] = two_digits(copies, (i * 4) + 2)
        if cards.many[cards.copy[i]] == 0:
            cards.first[cards.copy[i]] = i
        cards.many[cards.copy[i]] = cards.many[cards.copy[i]] + 1
        i = i + 1
    let silver = silver_text()
    i = 0
    while i != 4:
        cards.silver[i] = digit(silver, i)
        i = i + 1
    return cards

# Made once. It never changes, so it isn't part of the state of the game.
const CARDS = make_cards()

fun action_of(Int kind, Int slot) -> Int:
    return CARDS.code[(kind * 4) + slot]

fun number_of_action(Int kind, Int slot) -> Int:
    return CARDS.number[(kind * 4) + slot]

fun is_unit(Int kind) -> Bool:
    return CARDS.kind[kind] == UNIT
