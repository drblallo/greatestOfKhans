# Part one: the steppe (third draft)

Status: a proposal. **Bold** marks what the designer decided. The rest is ours, and is listed under [What we made up](#what-we-made-up). The game in `src` plays these rules. The [first draft](steppe-first-draft.md) is kept to compare. Until version 9 on the website, every third lost unit cost a card of the khan. Versions 4 and 5 had the second: standards, eight cards at the start, and a disc for every single unit card.

3 or 4 khans fight over the steppe until one is left.

## What you have

- **A deck of 6 cards: 3 of your khan, and 3 weak units.** Any more you have to win.
- **The cards of your khan are his lives.** There are no standards any more. When the last card is gone, you are out.
- **One disc for each kind of card you have.** Identical cards refer to the same disc. They all start in your home region.
- **Generals are only cards.** They have no disc, and nobody can attack them. You start without any.
- **Silver.** Mongols 5, Merkit 4, Kereyit 3, Naiman 3.

| People | Units at the start |
| --- | --- |
| Mongols | Quiverbearers, Nightguards, Reserve Horses |
| Kereyit | Tümen Tübegen, Olon Dongqayit twice |
| Naiman | Naiman Riders twice, Naiman Patrol |
| Merkit | Uduyit Merkit, U'as Merkit, River Hunters |

Each place of a tribe has a face-down deck, as before. [decks.csv](cards/decks.csv) has the contents. With 3 players, the cards of the fourth people, without the khan, go into the deck of their home.

## A round

1. **Draw 4 cards.** When your deck is empty, shuffle your discard pile.
2. **Bid 1 of them**, face down. All show them together. The highest goes first. On a tie, the khan with fewer discs goes first.
3. **In that order, each khan plays the other 3 cards.** For each card, **do one of the actions on it.**

A **unit card** acts with the disc of that unit. **Your khan's card** acts with your khan. A **general's card** gives an order.
4. **Everybody pays their horde.** See [below](#the-unity-of-the-horde).

## The actions

| Action | What it does |
| --- | --- |
| **Move 2** | Move the disc up to 2 regions, not into or through enemies. For each region of mountains or desert you enter, you get an exhaustion card |
| **Attack +1** | Fight an enemy disc in a region beside yours |
| Shoot +1 | The same, but the defender turns over only one card, and you don't move in |
| **Buy 2** | Look at the top 2 cards where your disc is. You may buy one. The rest go to the bottom |
| **Recruit +1** | Turn over the top card where your disc is, and fight it. If you win, it joins you for free. If not, it goes to the bottom. You get an exhaustion card either way. This was Force |
| **Pillage 1** | The top card where your disc is leaves the game. Take its price **and more** in silver: 5 more |
| Rest 2 | Give back 2 exhaustion cards from your hand or discard pile |
| Gain 1 | Take 1 silver |

A new card goes to your discard pile. **A new unit's disc goes to the region where you got it.** If you already have that unit, the card joins it and the disc stays where it is, however far that is. A new general has no disc.

## Generals

**A general has an order that only they can give. Some fit what the person did. The rest of the card is Buy, Recruit, Rest, Gain or Pillage**, in any one region where you have a disc. [orders.md](cards/orders.md) lists all 25.

Fighting units don't Buy or Recruit any more, so generals matter. That is every unit with Strength 3 or more, except the Onggirat Riders. The Tayichi'ut lose their only other action by this, so they get Shoot +0. **Most units can pillage, and rest is rare.** Every unit with Strength 3 or more has Pillage 1, again except the Onggirat Riders. Only Reserve Horses, Camel Carts and Boroqul still have Rest, and Barchuq's order gives back exhaustion too. An exhaustion card always gives itself back when it is played.

Your khan's card is Move 2, Attack +1, Buy 2, Pillage 1. It had Rest 2 instead of Pillage before.

## A fight

- **Attacker:** Strength of the card + the number on the action + the top card of your deck.
- **Defender:** Strength of the disc attacked + the better of the top two cards of their deck. +1 in mountains or forest.
- The attacker must be higher. Turned cards go to the discard pile, and aren't lost.
- Against a card you recruit, the defender is that card + the next one in its deck.

**If the attacker wins against a unit, one card of that unit leaves the game.** Take it from the hand, else the discard pile, else the deck. The disc stays until the last card is gone. After an Attack, you may move in if no enemy is left there.

**If the attacker fails, nothing happens.**

**The khan** can't be attacked while one of his units stands with him. If he is beaten, he loses one of his cards and moves to a region beside, if he can. This happens to him at most once a round.

**Whoever beats a unit gets silver:** its price and 5 more. A beaten khan brings none, unless it was his last card.

## The unity of the horde

**At the end of each round, pay silver equal to the size of your deck.** All your cards count, wherever they are, and exhaustion and the khan too. **If you can't, you lose a card of your khan.** You keep the silver you have.

If several can't pay, whoever lacks most goes first, then the lower seat. A khan who loses his last card like this is out, and his silver and generals leave the game.

## When a khan falls

A khan without cards is out. **The winner takes all his silver, and may then keep any of his cards for 3 silver each.** Kept cards go to the winner's discard pile. The disc of a kept unit changes sides where it stands, or the card joins the disc of the same unit. Everything else he had leaves the game. The last khan is khan of khans. There is no assembly any more.

If more than one khan is left after round 40, the one with the most khan cards wins, then the most discs, then the most silver. Only so that every game ends.

## How it plays

`python tools/experiments.py 1000 4` plays 1000 games with the bots of the game. [implementation.md](implementation.md#balance) has the results: about 18 rounds with 4 players.

**Khans have to lose cards by something other than fights.** We first left out every such rule together with the standards. Then games took 37 rounds on average, and half of them ran into the limit of 40. Nothing else we tried helped as much (300 games each, 4 players, no price for lost units):

| Change | Rounds |
| --- | --- |
| None | 37 |
| A khan can be beaten more than once a round | 36 |
| Units don't guard their khan | 35 |
| Both | 34 |
| Both, and 2 khan cards | 29 |
| Every third lost unit costs a khan card | 22 |
| **The horde wants its pay** | **18** |

**The pay needs more silver than there was.** With the old prices for pillaging, no silver for beaten units and Rest 2 on the khan's card (300 games each, 4 players):

| Silver | Rounds | The horde is paid |
| --- | --- | --- |
| As before | 4 | 17% |
| 5 more for pillaging and beaten units | 12 | 75% |
| 3 more, and the khan can pillage | 15 | 84% |
| **5 more, and the khan can pillage** | **18** | **88%** |
| 8 more, and the khan can pillage | 22 | 92% |

`tools/try_discs.py` still has the rules of the second draft.

**Still wrong:** the Naiman win far too often, and the Kereyit too rarely. Other amounts of silver at the start hardly changed that. We still have to balance this.

## What we made up

- **Every number**, all orders, and all texts on units.
- **The 5 silver** on top of the price, for a pillaged card and for a beaten unit.
- **Pillage 1 instead of Rest 2 on the khan's card.** The Mongols and Kereyit had no unit at the start that could get silver.
- **Who keeps Rest:** Reserve Horses, Camel Carts and Boroqul. The Smiths, the Uighur Scribes, Megüjin and Mother Hö'elün lost it and got nothing for it. The other generals have Pillage 1 instead.
- **Where kept units stand:** where they stood before. Exhaustion can't be kept, and goes back to the box. When the last two khans fight, nothing is left to choose.
- **Exhaustion and the khan count for the pay**, it is paid without asking, and whoever can't pay keeps the silver.
- **Whoever lacks most silver goes first**, so that one khan always remains.
- **Three cards of the khan**, and which three weak units each people has. The rest of the old starting decks, with the four first generals, went into the pile of their home.
- **A new card joins its disc wherever that is**, and a beaten disc stays until its last card is gone.
- **Units guard their khan.** Khans had bodyguards (SH §170), but this rule is ours.
- **One khan card a round** at most when the khan is beaten.
- **Shoot**, now that a failed attack costs nothing.
- **Fighting units don't buy or recruit.**
- **The order in which a lost card is looked for:** hand, discard pile, deck.
- **Buying off enemy units**, as Senggüm's order. The unit comes to a region beside where you have a disc, because enemies never share a region.
- **Bo'orchu's card comes to your hand**, so that you may also play it later in the turn.
- **The end after round 40.**

## Texts on units that changed

- **Uru'ut** saved themselves when an attack failed. Now: "+1 Strength when attacked, if another of your units stands with it", for "their battle array holds" (SH §170).
- **Exhaustion** no longer moves Barchuq. His order does that now.
- Same people no longer gives +1, because a unit doesn't follow a general any more.

## Open questions

- **What does a beaten khan's player do until part two?** With 4 players, the bots' beaten khans wait 6 rounds on average, and one in ten waits 15 or more.
- Does "buying off units" mean buying cards from the tribes, or also bribing enemy units? We did the first for most generals, and the second only for Senggüm.
- May khans make deals, trade or give silver?
