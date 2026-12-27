# The greatest of Khans: game brief

Status: the board is built, but no rules have been agreed yet. `src/` holds the board and a placeholder that moves armies on it. See [implementation.md](implementation.md).

## What the designer has said

- 3 or 4 players. Each is a warlord leading a steppe horde, competing for hegemony.
- The setting is the early Mongol conquest, when Chinggis became khan of khans.
- An eliminated player keeps playing, as a **new character**: a Jin official tasked with defending China. Their old warlord does not change sides.
- When only one khan is left, that player is proclaimed khan of khans.
- The khan of khans must then conquer Beijing to win. The other players defend it together, as allies.

- The game works in the spirit of *Undaunted: Stalingrad*: each player acts through a deck of cards.
- Warlords travel the steppes and meet local people. Those people are cards, and can join the player's deck.
- Jin officials gather cards in the same way, in China. They cannot enter the steppes until a khan of khans is proclaimed.
- **People met on the way** are either bought or forced into submission.
- **Initiative**: each player bids a card. Each card belongs to an army, and it moves that army.
- *Undaunted*'s "fog of war" cards are called **exhaustion** here.
- **Officials rise in rank**: each player who is eliminated becomes a higher-ranked official than the one before, and starts with better cards. The first one out holds the lowest rank.
- The warlords the players control stay **unnamed** for now.
- **Board**: the map on old silk. It is divided into 58 regions based on historical ones. An earlier version with hexes is kept under the git tag `hexes`.
- **A round**: draw 4 cards, commit one to initiative, then in order of initiative play the other 3. For each card, do one of its actions. They differ from card to card: move, attack, buy units where you are, pillage where you are, and so on.
- **Unity of the horde**: each round a khan pays the troops silver equal to the size of the deck, or loses a card of the khan. Pillaging and beating units bring silver.
- **Places of tribes** have a face-down deck of cards. Our proposal for all this: [steppe.md](steppe.md).
- **Cards**: general cards and unit cards. Generals are historical characters. They were tokens on the board at first, and are now only cards with orders. Each unit has a disc on the board. Units are historical units, and each has an origin, such as Merkit or Mongol. First draft: [cards/](cards/README.md).
- The map should be historically accurate. See [map/](map/README.md).
- **Sources**: record where each historical claim comes from. Whatever we make up is listed and told to the designer. For the map, see [What we made up](map/sources.md#what-we-made-up).
- The game needs plenty of military units of the time and area. The pool is in [units.md](units.md).

## Undecided

- **Goal**: do the officials win together if Beijing holds? What makes it hold: a number of rounds, or something else?
- **Elimination**: what eliminates a khan?
- **Between the phases**: officials gather cards in China while warlords still fight. The later ones start with better cards, which may balance the time they missed. To be tested.
- **Generals and units**: does a unit belong to one general, or can it follow any? Does a shared origin help? Is a general the army that a card moves? What happens to a general who loses?
- **Card values**: every number and effect on the draft cards.
- **Recruiting**: what is the price paid in? How is someone forced, and what happens if it fails? Do forced people behave differently from bought ones?
- **Undaunted**: are casualties also paid by losing cards of the army that was hit? How does a deck gain exhaustion cards?
- **The beaten warlord's cards**: the player takes a new deck as an official. *Proposed, not agreed:* the winner takes some of the old cards and the rest return to the steppe.
- **Carry-over**: what does the last khan bring from the steppe to the siege?
- **Map in play**: how far does an army move? What do mountains, desert, walls, roads and trails do? Can armies enter Western Xia or Koryo? Can two armies share a region?
- **Setup, information, one turn, chance, limits**: all open.
- **Presentation**: open.

Historical background and sources: [references.md](references.md).
