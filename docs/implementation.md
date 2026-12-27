# Implementation status

**Built:** part one, as drafted in [steppe-first-draft.md](steppe-first-draft.md), the first draft. **Not built:** the [second draft](steppe.md), and part two with the Jin officials and Zhongdu, because its rules aren't written.

| Part | Implementation | Evidence |
| --- | --- | --- |
| 58 regions with ground, realm, name and neighbours | `src/board.rl`, and `src/board_data.rl` made by `tools/make_board.py` | `tests/rules.rl` checks borders from both sides, and that all regions are connected |
| 59 cards of the steppe and exhaustion, with 160 copies | `src/cards.rl`, and `src/cards_data.rl` made by `tools/make_cards.py` from `docs/cards` | `tests/invariants.rl`: every copy is always in exactly one place that makes sense |
| The rules, with the special text of every card but Alaqush's | `src/table.rl` does things, `src/game.rl` asks the players | `tests/rules.rl` for setup, order, fights, khans, piles, moves, the assembly and some special texts. Other texts only ran in whole games |
| Two bots, `warlord` and `gatherer` | `src/bot.rl` | `tests/bots.rl`: 60 whole games, each played again from its moves |
| The screen | `src/ui.rl`, `src/texts.rl`, pictures from `tools/make_images.js` | `tests/browser.js` plays a whole game in Chromium with the mouse |

## Choices made while building

- Luck decides who leads which people.
- Shuffles come from a number that changes with one luck move at the start of each round, so a match can be played again from its moves.
- There are 30 exhaustion cards. If the box is empty, nobody gets more.
- On a tied bid, fewer generals go first, then the lower seat.
- On a tie at the assembly after generals and cards, the lower bid loses.
- A khan who is beaten and has nowhere to go stays where he is.
- Quyildar's charge works only when his own card is played.
- Yeke Cheren sends the attacker's card home only if it is a unit.
- Qadaq's text changed: only your khan may leave before the fight, not any army.
- Alaqush's text has no effect yet, because no border wall can be crossed in part one.

## Balance

600 games of the warlord bot against itself for each number of players. With 3 players each people played about 450 of them.

| Players | Mongols | Kereyit | Naiman | Merkit | Even |
| --- | --- | --- | --- | --- | --- |
| 3 | 35% | 43% | 26% | 29% | 33% |
| 4 | 26% | 24% | 24% | 26% | 25% |

A game took 12 rounds on average with 4 players, and 11 with 3.

## The screen

`src/ui.rl` lays it out on 1616 by 843 pixels, so that it fits a laptop. The question and its buttons are on top, then the map and the hand. The warlords, the last fight and the news are at the right.

- `docs/cards/make_cards.py` also draws `hand/`, a wide version of each card with large actions, and `screen/`, the plaques, the frame of a fight and the cover. `tools/make_images.js` turns them into `images/`.
- Regions where an army can go light up. Their outlines come from the map: `docs/map/outlines.json`, then `tools/make_board.py` writes `src/outlines.rl`.
- The mouse shows the card of an army, and what an action does. Actions that can't be used are pale, and the tooltip says why. There is one function for each place in the hand, because only those know who looks.
- The website keeps no font files. So Marcellus is only in the pictures, and text that changes uses a serif font of the computer: Palatino, or Georgia.

## Browser

`bash web/build.sh build/web` builds the page with `ziglang`, without Emscripten. `node tests/browser.js [folder] [width] [height]` then plays it. The fuzzers need `libclang-rt-18-dev`.
