# Part one: the steppe (second draft)

Status: a proposal. **Bold** marks what the designer decided. The rest is ours, and is listed under [What we made up](#what-we-made-up). The game in `src` plays these rules. Version 3 on the website had the [first draft](steppe-first-draft.md).

3 or 4 khans fight over the steppe until one is left.

## What you have

- **A deck of cards.** You start with 8: your khan, one general and six units.
- **A disc on the map for each unit card, and one for your khan.** They all start in your home region.
- **Generals are only cards.** They have no disc, and nobody can attack them.
- **Three standards** for your khan.
- **Silver.** Mongols 5, Merkit 4, Kereyit 3, Naiman 3.

Your discs always match your unit cards: two cards of Nightguards, two discs of Nightguards. Discs of the same kind in one region make a stack. Any copy of a card can use any of your discs of that kind.

Each place of a tribe has a face-down deck, as before. [decks.csv](cards/decks.csv) has the contents. With 3 players, the cards of the fourth people, without the khan, go into the deck of their home.

## A round

1. **Draw 4 cards.** When your deck is empty, shuffle your discard pile.
2. **Bid 1 of them**, face down. All show them together. The highest goes first. On a tie, the khan with fewer discs goes first.
3. **In that order, each khan plays the other 3 cards.** For each card, **do one of the actions on it.**

A **unit card** acts with one disc of that unit. **Your khan's card** acts with your khan. A **general's card** gives an order.

## The actions

| Action | What it does |
| --- | --- |
| **Move 2** | Move the disc up to 2 regions, not into or through enemies. For each region of mountains or desert you enter, you get an exhaustion card |
| **Attack +1** | Fight an enemy disc in a region beside yours |
| Shoot +1 | The same, but the defender turns over only one card, and you don't move in |
| **Buy 2** | Look at the top 2 cards where your disc is. You may buy one. The rest go to the bottom |
| **Recruit +1** | Turn over the top card where your disc is, and fight it. If you win, it joins you for free. If not, it goes to the bottom. You get an exhaustion card either way. This was Force |
| **Pillage 1** | The top card where your disc is leaves the game. Take its price in silver, at least 1 |
| Rest 2 | Give back 2 exhaustion cards from your hand or discard pile |
| Gain 1 | Take 1 silver |

A new card goes to your discard pile. **A new unit's disc goes to the region where you got it.** A new general has no disc.

## Generals

**A general has an order that only they can give. Some fit what the person did. The rest of the card is Buy, Recruit, Rest, Gain or Pillage**, in any one region where you have a disc. [orders.md](cards/orders.md) lists all 25.

Fighting units don't Buy or Recruit any more, so generals matter. That is every unit with Strength 3 or more, except the Onggirat Riders. The Tayichi'ut lose their only other action by this, so they get Shoot +0. Your khan's card stays Move 2, Attack +1, Buy 2, Rest 2.

## A fight

- **Attacker:** Strength of the card + the number on the action + the top card of your deck.
- **Defender:** Strength of the disc attacked + the better of the top two cards of their deck. +1 in mountains or forest.
- The attacker must be higher. Turned cards go to the discard pile, and aren't lost.
- Against a card you recruit, the defender is that card + the next one in its deck.

**If the attacker wins against a unit, that disc and one card of that unit leave the game.** Take the card from the hand, else the discard pile, else the deck. After an Attack, you may move in if no enemy is left there.

**If the attacker fails, nothing happens.**

**The khan** can't be attacked while one of his units stands with him. If he is beaten, he loses a standard and moves to a region beside, if he can. This happens to him at most once a round.

**Every third unit you lose costs a standard too.** Keep the lost cards in rows of three beside your standards.

## When a khan falls

A khan without standards is out. **The winner takes all his silver and one of his generals. Everything else he had leaves the game.** The last khan is khan of khans. There is no assembly any more.

If more than one khan is left after round 40, the one with the most standards wins, then the most discs, then the most silver. Only so that every game ends.

## How it plays

`python tools/try_discs.py 500 4` plays 500 games with simple bots. The orders count, but Alaqush's and Kökse'ü's are left out, and some others are simpler. Texts on units are left out. So these are rough numbers.

| Players | Games | Usual length | First khan out | Mongols win | Kereyit | Naiman | Merkit | Even |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3 | 1000 | 15 rounds (11 to 21) | round 10 (6 to 16) | 48% | 54% | 16% | 15% | 33% |
| 4 | 1000 | 17 rounds (13 to 23) | round 9 (6 to 13) | 26% | 35% | 21% | 17% | 25% |

The ranges leave out the shortest and longest tenth of the games. In a game with 4 players, about 29 units are lost.

What we tried and left (150 or 200 games each, 4 players):

- **No assembly, and no price for lost units:** 70% of 40 test games weren't over after 40 rounds.
- **The assembly from round 9, for the khan with the fewest discs:** 16 rounds, but it took five times as many standards as fights did, and the Naiman won 75%.
- **A standard for every fourth or fifth lost unit:** 22 and 26 rounds.

The bots in the game itself play better, with all orders and all texts on units. 150 games each:

| Players | Rounds on average | Mongols win | Kereyit | Naiman | Merkit |
| --- | --- | --- | --- | --- | --- |
| 3 | 17 | 54 games | 59 | 16 | 21 |
| 4 | 18 | 53 games | 40 | 24 | 33 |

**Still wrong:** the Mongols and Kereyit are far too strong with 3 players. A lost unit costs the same whether it is strong or weak, so peoples with strong units gain. We still have to balance this.

## What we made up

- **Every number**, all orders, and all texts on units.
- **Every third lost unit costs a standard.** It replaces the assembly.
- **Units guard their khan.** Khans had bodyguards (SH §170), but this rule is ours.
- **One standard a round** at most when the khan is beaten.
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

- **What does a beaten khan's player do until part two?** With 4 players the first one is out about 8 rounds before the end.
- Does "buying off units" mean buying cards from the tribes, or also bribing enemy units? We did the first for most generals, and the second only for Senggüm.
- May khans make deals, trade or give silver?
