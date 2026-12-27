# Design decisions

Record agreed interpretations here and reflect the final rule in [the brief](brief.md) and in [the rules for players](../rules/game.md). Keep open questions separate from confirmed rules.

| Rule or question | Decision and reason | Confirmed by | Test |
| --- | --- | --- | --- |
| Lost units | The card leaves the game, instead of going home. The disc goes with the last one | Designer | `src/table.rl` |
| Discs | Identical cards refer to the same disc on the map. The khan has one too | Designer | `tests/rules.rl` |
| Start | The khan and three weak units | Designer | `tests/rules.rl` |
| Lives of a khan | No standards: the copies of the khan's card in the deck | Designer | `tests/rules.rl` |
| Generals | Only cards. They have an order that fits the person, or buy, recruit and so on | Designer | `src/table.rl` |
| Failed attack | Costs nothing | Designer, from our suggestions | `src/table.rl` |
| A khan falls | The winner takes one of his generals. The others leave the game | Designer, from our suggestions | `src/table.rl` |


