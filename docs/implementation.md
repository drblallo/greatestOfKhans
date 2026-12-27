# Implementation status

**Built:** part one, as in [steppe.md](steppe.md). **Not built:** part two with the Jin officials and Zhongdu, because its rules aren't written.

| Part | Implementation | Evidence |
| --- | --- | --- |
| 58 regions with ground, realm, name and neighbours | `src/board.rl`, and `src/board_data.rl` made by `tools/make_board.py` | `tests/rules.rl` checks borders from both sides, and that all regions are connected |
| 59 cards of the steppe and exhaustion, with 160 copies | `src/cards.rl`, and `src/cards_data.rl` made by `tools/make_cards.py` from `docs/cards` | `tests/invariants.rl`: every copy is always in exactly one place that makes sense |
| The rules, with 25 orders and the texts of units | `src/table.rl` does things, `src/game.rl` asks the players | `tests/rules.rl` for setup, order, fights, khans, piles, moves and orders. River Hunters, Smiths, Storm Callers and Oyirat Guides only ran in whole games |
| Two bots, `warlord` and `gatherer` | `src/bot.rl` | `tests/bots.rl`: 60 whole games, each played again from its moves |
| The screen | `src/ui.rl`, `src/texts.rl`, pictures from `tools/make_images.js` | `tests/browser.js` plays a whole game in Chromium with the mouse |

## Choices made while building

- Luck decides who leads which people.
- Shuffles come from a number that changes with one luck move at the start of each round, so a match can be played again from its moves.
- There are 30 exhaustion cards. If the box is empty, nobody gets more.
- The disc of a unit has the number of its card. Which copy of a card goes with which disc never matters: when a unit is lost, a card of its kind from the hand changes places with the disc's own card.
- A khan who is beaten and has nowhere to go stays where he is.
- The winner chooses among the four dearest generals of a fallen khan. With more than four, the cheapest are left out.
- Yeke Cheren's order doesn't touch a khan who attacks.
- For Kökse'ü, the card that is put back last is on top.

## Balance

`src/experiments.rl` has 20 experiments and 2 other starts. The website shows them as charts, and `python tools/experiments.py 1000 4` prints the same here. These are 1000 games of the warlord bot against itself, for each number of players. They say what happens when these bots play, not what good players do.

| Players | Mongols win | Kereyit | Naiman | Merkit | Even | Rounds |
| --- | --- | --- | --- | --- | --- | --- |
| 3 | 56% | 51% | 11% | 15% | 33% | 16 |
| 4 | 38% | 29% | 16% | 18% | 25% | 18 |
| 4, all with 5 silver | 35% | 34% | 13% | 18% | 25% | 18 |
| 4, two standards each | 30% | 40% | 15% | 16% | 25% | 12 |

With 4 players:

- **Silver isn't what makes peoples unequal.** The same silver for all hardly changes who wins.
- **Weak units are a burden.** Khans with the most discs at round 6 win 18%, those with the fewest 28%.
- **Units decide the game, not khans.** 86% of lost standards come from every third lost unit.
- **Exhaustion hardly matters.** A khan has less than 1 such card on average, in every round.
- **Orders are used** for 38% of played generals, and buying for 41%.
- **Attacks that cost nothing are tried a lot.** Naiman Riders start 17% of all attacks and shots, and win 19% of theirs.

## The screen

`src/ui.rl` lays it out on 1616 by 843 pixels, so that it fits a laptop. The question and its buttons are on top, then the map and the hand. The warlords, the last fight and the news are at the right.

- `docs/cards/make_cards.py` also draws `hand/`, a wide version of each card with large actions, and `screen/`, the plaques, the frame of a fight and the cover. `tools/make_images.js` turns them into `images/`.
- The map is the bottom layer and fills the window; the bar, the panel and the cards lie on it. It is in a `Viewport`, new in Rulebook 0.5.7, and zooms to four times its size. So `images/steppe.jpg` is 5484 pixels wide, and discs and piles are drawn that large too.
- At first all land in play is clear of the cards and the panel. When zoomed in, land under them can be dragged out.
- **Workaround:** Rulebook 0.5.7 sends clicks through a panel to what is behind it. An invisible widget behind each panel takes them (`CoverLook` in `src/ui.rl`). The wheel and dragging still move the map there.
- Regions where a disc can go light up. Their outlines come from the map: `docs/map/outlines.json`, then `tools/make_board.py` writes `src/outlines.rl`.
- Discs show their Strength, and how many are in a stack. The ring has the colour of the warlord, and khans have a golden edge.
- The mouse shows the card of a disc, and what an action does. Actions that can't be used are pale, and the tooltip says why. There is one function for each place in the hand, because only those know who looks.
- The website keeps no font files. So Marcellus is only in the pictures, and text that changes uses a serif font of the computer: Palatino, or Georgia.

## Browser

`bash web/build.sh build/web` builds the page with `ziglang`, without Emscripten. `node tests/browser.js [folder] [width] [height]` then plays it. The fuzzers need `libclang-rt-18-dev`.
