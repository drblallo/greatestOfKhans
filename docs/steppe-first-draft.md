# Part one: the steppe (first draft, replaced)

Status: replaced by the [second draft](steppe.md). Version 3 on the website still plays these rules. **Bold** marks what the designer asked for. The rest is ours, and is listed under [What we made up](#what-we-made-up). It is playable: [implementation.md](implementation.md) has the choices made while building it, and how the real game balances.

3 or 4 khans fight over the steppe until one is left. Here nobody plays a Jin official yet: a khan who is out waits for part two (see the open questions).

## What you have

- **A deck of cards.** You start with 8: your khan, one general and six units.
- **Armies on the board.** Your khan and each of your generals is a token. That token is an army.
- **Three standards** for your khan. When the last one is gone, you are out.
- **Silver.** The Mongols start with 5, the Merkit with 4, the Kereyit and Naiman with 3.

**Each place of a tribe has a face-down deck** of its people: 23 of the 29 steppe regions. [decks.csv](cards/decks.csv) has the contents. With 3 players, shuffle the units and the general of the unused khan into the deck of that place.

Nobody can enter the Jin Empire, the land up to its walls, or Western Xia in this part.

## A round

1. **Draw 4 cards.** When your deck is empty, shuffle your discard pile.
2. **Choose 1 of them for initiative**, face down. All show them together. The highest bid goes first. On a tie, the khan with fewer generals goes first.
3. **In that order, each khan plays the other 3 cards**, one after another. For each card, **do one of the actions printed on it.**
4. All cards go to your discard pile, also the one you bid.

A **general's card** (or your khan's) acts with that token. A **unit card** acts with any one of your armies. If the unit and that army have the same origin, the unit has +1 Strength.

## The actions

| Action | What it does |
| --- | --- |
| **Move** 2 | Move the army up to 2 regions. It can't pass through or enter a region with an enemy. For each region of mountains or desert it enters, put an exhaustion card in your discard pile |
| **Attack** +1 | Fight an enemy army in a region beside yours |
| Shoot +1 | Attack without risk: you lose nothing if you fail, but your army doesn't move in if you win |
| **Buy** 2 | Look at the top 2 cards where your army stands. You may buy one for its silver. The rest go to the bottom |
| Force +1 | Turn over the top card where your army stands, and fight it. If you win, it joins you for free. You get an exhaustion card either way |
| **Pillage** 1 | Turn over the top card where your army stands. Take as much silver as its price, at least 1. The card leaves the game |
| Rest 2 | Give back 2 exhaustion cards from your hand or discard pile. In place of one, you may heal a hurt general |
| Gain 1 | Take 1 silver |

So each card in a tribe's deck can become three things: a friend you pay, a subject you force, or silver that is gone for good.

New cards go to your discard pile. A new general also puts a token in that region.

**Exhaustion** cards fill your hand. Their bid is 0, and all they do is Rest 1, which gives back that card itself.

## A fight

- **Attacker:** Strength of the card you play + the number on the action + the Strength of the top card of your deck.
- **Defender:** Strength of the khan or general attacked + the best of the top two cards of their deck. +1 in mountains or forest.
- The attacker must be higher. Turned cards go to the discard pile.
- Against a tribe (Force), the defender is the card you turned over + the next card of that deck, which then goes to the bottom. If you fail, the first card goes to the bottom too.

**If the attacker wins:**

- The best card the defender turned goes home if it is a unit: shuffle it into the deck of the place where it is met.
- A general is hurt. If already hurt, or if there is nowhere to go, the general is captured. The winner may pay the price and keep the card and the token, hurt. If not, the general goes home.
- A khan loses a standard.
- The loser moves to a free region beside, and the winner moves in.

**If the attacker fails:** the unit card you played goes home. If you attacked with a general's own card, the general is hurt. A khan loses a standard, but never the last one.

Each army fights once a round, as attacker or as defender. Forcing a tribe doesn't count.

**When a khan's last standard falls in a fight,** the winner takes the loser's silver and most valuable unit. All other cards go home.

## The assembly

At the end of round 9, and of each round after it, the khans count their followers. The one with the fewest generals loses a standard. On a tie, it is the one with the fewest cards. If that was the last standard, all their cards go home and their silver is lost.

The last khan is proclaimed khan of khans, and part two begins.

## How it plays

This is an earlier simulation, before the special texts were built. The table in [implementation.md](implementation.md#balance) is newer.

(the script is only in the history of git) `python tools/try_steppe.py 400 4` plays 400 games with simple bots. They follow the rules above, but ignore the special texts on the cards. So this tests the frame, not the cards.

| Players | Games | Usual length | First khan out | Mongols win | Kereyit | Naiman | Merkit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 3 | 450 | 12 rounds (10 to 14) | round 10 (7 to 11) | 22% | 49% | 32% | 29% |
| 4 | 1050 | 13 rounds (11 to 15) | round 9 (6 to 11) | 20% | 31% | 27% | 22% |

The ranges leave out the shortest and longest tenth of the games. An even share is 33% with 3 players and 25% with 4. The Kereyit are too strong, above all with 3 players, and still need work. These bots play simply, so take the shares as a rough check.

With 4 players, the assembly takes about as many standards as fights do. If that feels wrong, it can start later.

Earlier drafts that failed:

- Without khans on the board, and with weaker defenders, the first player was out in round 2.
- With stronger defenders but generals that could always be replaced, two out of three games didn't end within 80 rounds.
- With standards but no assembly, a third of the games didn't end within 40 rounds.

## What we made up

- **Every number**, and all special texts.
- **The khan as a token with three standards.** A white standard with nine tails was raised in 1206 (SH §202). That a khan has three, and loses them, is ours.
- **Fights by turning cards**, with no dice.
- **Hurt, captured, going home.** Conquered people were shared out among the winners (SH §185 to §187). Going back to their own land is ours.
- **Force, Shoot, Rest and Gain.** Forcing people was asked for. How it works is ours.
- **Pillaged cards leave the game.**
- **The assembly** and its round. The great assembly is real (1206, SH §202), but no source has khans lose standing by counting generals.
- **Which decks hold what.** Most people are in the region where a source puts them. How many copies there are, and which units each khan starts with, is ours. So is putting Naiman units at Bayidaraq, Tamir River and Uluq Taq.
- **No entry** to the Jin Empire and Western Xia. So Alaqush's text about walls has no use until part two.

## Open questions

- What does a beaten khan's player do until part two? Waiting may take 3 to 6 rounds. They could already gather cards in China, as you once said officials do.
- Is the assembly welcome? Without it, games drag on.
- May khans make deals, trade or give silver?
