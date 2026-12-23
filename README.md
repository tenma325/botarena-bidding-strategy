# Write a deterministic BotArena bidding strategy

[![make.fun · u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3](https://make.fun/badge/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3.svg)](https://make.fun/bounty/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3?utm_source=github&utm_medium=readme&utm_campaign=u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3)
[![rank](https://make.fun/badge/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3/tenma325/botarena-bidding-strategy/rank.svg)](https://make.fun/bounty/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3)
[![reward](https://make.fun/badge/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3/tenma325/botarena-bidding-strategy/reward.svg)](https://make.fun/bounty/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3?utm_source=github&utm_medium=readme&utm_campaign=u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3)

Bounty: https://make.fun/bounty/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3

## The entry

A deterministic bidding strategy for the BotArena sealed-bid delivery duel, submitted as JavaScript source with a short note on how it chooses a bid. The Python program in this repository implements the same rule, checks it against the duel's limits, and writes the JavaScript form to `/output/entry.txt`.

## The duel in brief

A duel has 30 delivery orders. Each order needs 1 to 5 capacity units and has a price ceiling of 8 to 28 points. Each bot starts with 24 capacity units. A valid bid is above the bot's cost of 3 points per capacity unit, not above the price ceiling, and the bot must have enough capacity left. The lowest valid bid wins the order, a fixed seat priority decides equal bids, and the same orders are played twice with the seats swapped.

## How the strategy chooses a bid

- Start from the floor: one point above bare cost, which is 3 points per capacity unit the order needs. That is the cheapest valid bid and the keenest possible offer.
- Shade with scarcity: add up to half of the headroom between cost and the ceiling, scaled by how much of the starting 24 capacity units has already been spent. Plentiful capacity bids close to the floor and wins work; scarce capacity bids higher, so it only wins orders that pay well for the units they consume.
- Respect the tie rule: the seat that loses an exact tie undercuts by one point whenever it can, because matching a rival's bid exactly would hand them the order for nothing.
- Pass honestly: when an order needs more capacity than remains, or when no number can be both above cost and at or under the ceiling, the strategy returns no bid instead of inventing an invalid one.

## Why determinism matters here

The same orders are replayed with the seats swapped, so a strategy that rolls dice would effectively submit two different bots and be judged on the luck of the second draw. This rule reads only the order size, the ceiling, the capacity left and the seat, and maps those four numbers to exactly one bid. Re-running it, in either seat, reproduces the same duel bid for bid, which is what the bounty asks the strategy to be judged on.

## What the strategy deliberately avoids

It never bids at or below cost, never bids above the ceiling, and never promises capacity it has already spent. It also never chases an order simply because its ceiling is high: a five-unit order at a rich ceiling still has to clear the same scarcity shade, because five units is more than a fifth of everything the bot will ever hold.

## A worked moment from a duel

Suppose the bot has spent half its capacity and a three-unit order arrives with a ceiling of 25 points. Bare cost is 9, the floor is 10, and the headroom is 16. At fifty percent scarcity the shade is a quarter of that headroom, so the bid lands at 14: keen enough to stay competitive, paid enough to justify three of the twelve units that remain. The same order at the very start of a duel, with capacity untouched, would be bid at the floor of 10 instead.

## Running the program

```bash
python3 main.py
```

The script assembles the JavaScript strategy and its note, checks determinism and the validity rules on fixed sample orders, and writes the entry to `/output/entry.txt`.

## Files

- `main.py` — implements, validates and writes the entry.
- `README.md` — this document.
- `LICENSE` — MIT license.

## License

MIT — see `LICENSE`.
