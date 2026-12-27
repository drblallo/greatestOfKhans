# Cards

First draft: 4 khans, 38 generals and 50 units from 13 origins, plus exhaustion and a card back. The cards of the steppe have actions, for the rules in [steppe.md](../steppe.md). Those of the Jin and Western Xia still have only a text. **The game doesn't use them yet**, because the rules aren't agreed.

- [cards.csv](cards.csv) holds every card. It is the only file to edit.
- [decks.csv](decks.csv) says which cards lie face down in each place, and with which cards each khan starts.
- [orders.csv](orders.csv) has the generals of the [second draft](../steppe.md), shown in [orders.md](orders.md). The pictures show them.
- [list.md](list.md) shows them in a table, with the source of each one and what we made up about it.
- `make_cards.py` draws `svg/` (cards of 63 by 88 mm), `tokens/` (discs of khans and units), `hand/` (wide cards for the screen) and `screen/` (other parts of the screen, and the cover). `figures.py` has the people, horses and land. All is drawn from code, with no pictures made by AI:

```bash
python make_cards.py ../../build/map-data
```

It needs the fonts that `../map/make_illustrated_map.py` downloads. Add card ids to draw only those.

## What is on a card

| Part | Meaning | Status |
| --- | --- | --- |
| Number at the top | The bid for initiative. The highest goes first | Bidding a card is agreed. The numbers and "highest first" are a proposal |
| Name, general or unit, origin | Colour and seal show the origin | Agreed that units have an origin |
| Clan, after the origin | The clan or people within the origin | From the source |
| Picture | The background is the ground of the region where the card is met | Invented |
| Actions | You do one of them when you play the card | Different actions on each card are agreed. Which ones, and their numbers, are a proposal |
| Text | A special rule of this card | Proposal, built on the source |
| Line in italics | What the source says | From the source |
| Strength | For fights | Proposal |
| Met in | The region where a warlord or official meets this card | A proposal, from the source where it says |
| Silver | The price to buy it | Buying is agreed. Silver and the prices are a proposal |

## Sources

- **SH** is *The Secret History of the Mongols*, translated by Igor de Rachewiltz. Lines in quotation marks from it are his words.
- **JS** is the *History of Jin*, **YS** the *History of Yuan* and **SoS** the *History of Song*, by chapter (juan). Lines in quotation marks from these are our own translations. We read uncorrected digital copies.
- Longer notes are in [units.md](../units.md) and [references.md](../references.md).

## What we made up

- **Every number and every effect.** None has been tested.
- **Every face.** We found no portrait of these people from their lifetime.
- **Clothes and hair.** They follow what is generally known: loops of braided hair for the steppe, a shaved crown for Khitan and Jurchen, a tall hat for married women, the winged hat of officials, and golden petals for Tangut nobles. We did not check them against finds or paintings. The Uighur crown and the forest hoods are the least certain.
- **Weapons and armour in the pictures**, unless the text names them, and the colours of robes and horses.
- **Origins as groups.** "Mongol" includes clans that were often enemies, and also the Jalayir and Uriangqai. "Forest Peoples" joins the Oyirat, Tumat and Kirgisut.
- **The seals.** They are the names of the peoples as Chinese writers wrote them, in modern type. They are not real seals. 林木中 is short for "the hundred clans in the forest".
- **The Tangut units** come from descriptions of the 11th and early 12th century.

## Left out on purpose

- Temüjin, Ong Khan, Tayang Khan, Toqto'a and Jamuqa are khans, and may fit the players' own warlords. Those stay unnamed for now.
- Several Jin generals here, such as Chenghui, Gaoqi and Hushahu, could also become the officials that beaten players take.

## The cover

`cover.py` draws it, and `make_cards.py` calls it. A Jin soldier on the wall of Zhongdu, seen from behind, watches Chinggis Khan ride up out of the low sun. The designer chose green as the main colour, yellow as the accent, and a khan whose face is lost in the light behind him. It shows part two of the game, which isn't written yet.

**From sources** (search results and summaries, unless a text is named):

- The wall was mainly rammed earth, partly faced with brick, about 16 to 18 m high. Towers stood out from it, and a moat 66 m wide ran before it: excavations, [China Daily](https://www.chinadaily.com.cn/a/202309/07/WS64f9053ea310d2dce4bb4546_3.html).
- Jin soldiers wore lamellar armour: [Heavy Jin Dynasty Armor](https://dragonsarmory.blogspot.com/2017/07/heavy-jin-dynasty-armor.html), a blog.
- The white standard with nine tails: *Secret History*, §202, read.
- No portrait of the khan from his lifetime is known, so a hidden face also claims nothing. He was tall: [Genghis Khan](https://en.wikipedia.org/wiki/Genghis_Khan), after Zhao Hong and Juzjani.

**What we made up:**

- The scene itself. The city was besieged and fell in 1215, but we have no source for the khan riding up to the wall like this.
- The khan's hat, and both cloaks.
- The exact cut of the soldier's armour, and his helmet with the yellow plume.
- The guardhouse on the tower, the brick breastwork with its holes, and how near the army stands. The wall and the moat are not to scale.
- The low sun, and all colours. They follow the picture, not a source.
