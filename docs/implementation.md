# Implementation status

**Built:** part one, as in [steppe.md](steppe.md). **Not built:** part two with the Jin officials and Zhongdu, because its rules aren't written.

| Part | Implementation | Evidence |
| --- | --- | --- |
| 58 regions with ground, realm, name and neighbours | `src/board.rl`, and `src/board_data.rl` made by `tools/make_board.py` | `tests/rules.rl` checks borders from both sides, and that all regions are connected |
| 59 cards of the steppe and exhaustion, with 168 copies | `src/cards.rl`, and `src/cards_data.rl` made by `tools/make_cards.py` from `docs/cards` | `tests/invariants.rl`: every copy is always in exactly one place that makes sense |
| The rules, with 25 orders and the texts of units | `src/table.rl` does things, `src/game.rl` asks the players | `tests/rules.rl` for setup, order, fights, khans, piles, moves and orders. River Hunters, Smiths, Storm Callers and Oyirat Guides only ran in whole games |
| Two bots, `warlord` and `gatherer` | `src/bot.rl` | `tests/bots.rl`: 60 whole games, each played again from its moves |
| The screen | `src/ui.rl`, `src/places.rl`, `src/effects.rl`, `src/texts.rl`, pictures from `tools/make_images.js` | `tests/browser.js` plays a whole game in Chromium with the mouse |

## Choices made while building

- Luck decides who leads which people.
- Shuffles come from a number that changes with one luck move at the start of each round, so a match can be played again from its moves.
- There are 30 exhaustion cards. If the box is empty, nobody gets more.
- Each warlord has 34 numbers for discs, one for the khan and one for each kind of unit. A disc knows how many cards it stands for, so the rules never have to search the cards for it.
- A khan who is beaten and has nowhere to go stays where he is.
- The winner chooses among the four dearest generals of a fallen khan. With more than four, the cheapest are left out.
- Yeke Cheren's order doesn't touch a khan who attacks.
- For Kökse'ü, the card that is put back last is on top.

## Balance

`src/experiments.rl` has 20 experiments and 2 other starts. The website shows them as charts, and `python tools/experiments.py 1000 4` prints the same here. Fights and discs are counted on the map itself, at the pixels of `src/places.rl` where the screen puts the discs. These are 1000 games of the warlord bot against itself, for each number of players. They say what happens when these bots play, not what good players do.

| Players | Mongols win | Kereyit | Naiman | Merkit | Even | Rounds |
| --- | --- | --- | --- | --- | --- | --- |
| 3 | 31% | 21% | 45% | 36% | 33% | 17 |
| 4 | 19% | 12% | 39% | 30% | 25% | 18 |
| 4, two khan cards each | 16% | 16% | 40% | 29% | 25% | 16 |

With 4 players:

- **Games are a bit shorter**, 18 rounds instead of 22. One in ten takes 23 or more.
- **The horde is paid 88% of the time.** Of all lost cards, 20% are khan cards for a horde that wasn't paid, and 8% are khans beaten in a fight.
- **The winners have turned around.** The Mongols and Kereyit were the strongest before, and are the weakest now. Why, we don't know yet.
- **A big horde is no longer a safe bet, nor a bad one.** Khans with the most discs at round 6 win 24%, those with the fewest 25%.
- **Exhaustion hardly matters.** A khan has less than 1 such card on average, in every round, even though the khan can't rest any more. The experiment that counted it made room for the one on paying the horde, because the website takes 20.

## Speed

100 games on one core, on the same computer:

| | Before | Now | Moves in a second |
| --- | --- | --- | --- |
| Bots | 0.37 s | 0.08 s | 109,000, now 560,000 |
| Random moves | 0.40 s | 0.23 s | 185,000, now 350,000 |

- The table keeps who holds each region, how many cards are where, and which pile lies there, instead of counting them each time.
- Fewer moves have to be tried: a warlord's own discs are counted from their khan, so there are 34 and not 136, and luck has 64 values and not 256. There are three such moves before the first cards instead of two, so there are 262,144 different setups. Before there were 65,536.

## The screen

`src/ui.rl` lays it out on 1616 by 843 pixels, so that it fits a laptop. The question and its buttons are on top, then the map and the hand. The warlords, the last fight and the news are at the right.

- `docs/cards/make_cards.py` also draws `hand/`, a wide version of each card with large actions, and `screen/`, the plaques, the frame of a fight and the cover. `tools/make_images.js` turns them into `images/`.
- The map is the bottom layer and fills the window; the bar, the panel and the cards lie on it. It is in a `Viewport`, and zooms to four times its size. So `images/steppe.jpg` is 5484 pixels wide, and discs and piles are drawn that large too.
- At first all land in play is clear of the cards and the panel. When zoomed in, land under them can be dragged out.
- The bar, the panel and the cards are in an `InputBlocking`, new in Rulebook 0.5.8. It keeps clicks, tooltips, dragging and the wheel from the map behind them.
- The log shows only as much as fits. A longer one would make the whole screen higher.
- Regions where a disc can go light up. Their outlines come from the map: `docs/map/outlines.json`, then `tools/make_board.py` writes `src/outlines.rl`.
- Discs show their Strength, and how many cards they stand for. The ring has the colour of the warlord, and khans have a golden edge.
- The mouse shows the card of a disc, and what an action does. Actions that can't be used are pale, and the tooltip says why. There is one function for each place in the hand, because only those know who looks.
- Titles and numbers are in Marcellus, other text in Alegreya, from `images/fonts`. Both are under the SIL Open Font License, which is there too.

### What moves

`src/effects.rl` says what is shown for a moment after a move, and `src/ui.rl` how it looks. It makes the move on a copy of the game and shows what differs, so the rules know nothing about it, and new rules that move discs or silver are shown without more work. Nothing waits for it, and it can be clicked through. Everything is over after 2.6 seconds. What the end of a round did, paying the hordes, is shown when the next round begins, apart from the last move.

The website stops compiling after 60 seconds, and an animation for every kind of move took 72. So only moves that can show something have one, 21 in all, and the screen compiles in about 35.

| What happened | What is shown |
| --- | --- |
| A card is played | The card with the chosen action framed, and whose it is, at the right above the hand |
| Attack | The disc rides at the enemy and back, a burst, then the result, such as "9 to 8: a card is lost" |
| Shoot | Three arrows instead of the ride |
| Move or retreat | The disc glides, and leaves a dotted line |
| Buy, recruit, pillage | The card rises from the pile, with what became of it |
| A new disc | Two rings around it |
| Silver or cards change | The change on the warlord's plaque |
| A card of the khan is lost | A burst on his plaque |
| Bids turned over, a new round, a horde not paid, a khan fallen | A sentence in the middle |

These looks, times and sentences are our own. The designer only asked that it is clear what happens. The names of constants begin with `SHOW_`, because Rulebook takes two constants of the same name in two files without an error.

`tests/effects.js` plays matches and checks that every kind of effect comes up, that no move lacks its animation, and that all is over in time.

## Browser

`bash web/build.sh build/web` builds the page with `ziglang`, without Emscripten. `node tests/browser.js [folder] [width] [height]` then plays it. The fuzzers need `libclang-rt-18-dev`.
