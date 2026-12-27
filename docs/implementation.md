# Implementation status

The board has regions. The earlier one with hexes is under the git tag `hexes`. The [cards](cards/README.md) are drawn, but not in the game yet.

**Built:** the board. **Not built:** the game, because its rules are not agreed yet.

| Part | Implementation | Evidence |
| --- | --- | --- |
| 58 regions with ground, realm, name and neighbours, and the walls, rivers, roads and trails between them | `src/board.rl`, and `src/board_data.rl` made by `tools/make_board.py` | `tests/rules.rl` checks that borders agree from both sides, and that all regions are connected |
| Placeholder: 3 or 4 warlords with one army each | `src/game.rl` | `tests/rules.rl`, `tests/scoring.rl`, `tests/bots.rl` (40 whole games) and the fuzzers |
| The map with armies to click | `src/ui.rl` | `tests/clicks.py` plays a whole game |

## Placeholders, not rules

These only exist to try the board. The designer has not asked for them.

- Warlords start in Kelüren (the Mongols), Kereyit, Naiman and Talqun Aral (the Merkit).
- An army moves one region or rests. Mountains, desert, walls and roads change nothing.
- An army can go anywhere, also into the Jin Empire, Western Xia and Koryo.
- Two armies can't share a region.
- It ends after ten rounds, and nobody wins.

## Checks

The browser version was not built here, because Emscripten is not installed. The fuzzers need `libclang-rt-18-dev`.
