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
| A khan falls | Whoever kills him takes his silver, and may keep each of his cards for 3 silver. The rest leave the game | Designer | `tests/rules.rl` |
| Unity of the horde | Each round every khan pays silver equal to the size of the deck, or loses a card of the khan. It replaces the rule about every third lost unit | Designer | `tests/rules.rl` |
| Silver | Pillaging and beating units give more. 5 on top of the price, and Pillage on the khan's card, are our numbers | Designer, numbers from us | `tests/rules.rl` |
| Pillage and rest | Most units can pillage instead of rest, and rest is rare. Which cards keep it is our choice | Designer | `docs/cards/cards.csv` |
| Balance | Not tuned from experiments, unless the designer asks | Designer | |
