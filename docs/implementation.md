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

150 games of the warlord bot against itself for each number of players. With 3 players each people played about 112 of them.

| Players | Mongols | Kereyit | Naiman | Merkit | Even |
| --- | --- | --- | --- | --- | --- |
| 3 | 48% | 53% | 14% | 19% | 33% |
| 4 | 35% | 27% | 16% | 22% | 25% |

A game took 18 rounds on average with 4 players, and 17 with 3. **The Mongols and Kereyit are too strong, above all with 3 players.**

## The screen

`src/ui.rl` lays it out on 1616 by 843 pixels, so that it fits a laptop. The question and its buttons are on top, then the map and the hand. The warlords, the last fight and the news are at the right.

- `docs/cards/make_cards.py` also draws `hand/`, a wide version of each card with large actions, and `screen/`, the plaques, the frame of a fight and the cover. `tools/make_images.js` turns them into `images/`.
- Regions where a disc can go light up. Their outlines come from the map: `docs/map/outlines.json`, then `tools/make_board.py` writes `src/outlines.rl`.
- Discs show their Strength, and how many are in a stack. The ring has the colour of the warlord, and khans have a golden edge.
- The mouse shows the card of a disc, and what an action does. Actions that can't be used are pale, and the tooltip says why. There is one function for each place in the hand, because only those know who looks.
- The website keeps no font files. So Marcellus is only in the pictures, and text that changes uses a serif font of the computer: Palatino, or Georgia.

## Browser

`bash web/build.sh build/web` builds the page with `ziglang`, without Emscripten. `node tests/browser.js [folder] [width] [height]` then plays it. The fuzzers need `libclang-rt-18-dev`.
