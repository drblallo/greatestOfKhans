# Implementation status

**Built:** the board. **Not built:** the game, because its rules are not agreed yet.

| Part | Implementation | Evidence |
| --- | --- | --- |
| 294 hexes, 258 of them land, with ground, realm, names, walls, roads and trails | `src/board.rl`, and `src/board_data.rl` made by `tools/make_board.py` | `tests/rules.rl` checks that neighbours, walls and roads agree from both sides, and that all land is connected |
| Placeholder: 3 or 4 warlords with one army each | `src/game.rl` | `tests/rules.rl`, `tests/scoring.rl`, `tests/bots.rl` (40 whole games) and the fuzzers |
| The map with armies to click | `src/ui.rl` | `tests/clicks.py` plays a whole game |

## Placeholders, not rules

These only exist to try the board. The designer has not asked for them.

- Warlords start at the Mongols, Kereyit, Naiman and Merkit.
- An army moves one hex or rests. Mountains, desert, walls and roads change nothing.
- An army can go anywhere on land, also into the Jin Empire, Western Xia and Koryo.
- Two armies can't share a hex.
- It ends after ten rounds, and nobody wins.

## Checks

The browser version was not built here, because Emscripten is not installed. The fuzzers need `libclang-rt-18-dev`.
