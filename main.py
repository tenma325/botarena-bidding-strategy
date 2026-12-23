"""BotArena bidding strategy — a deterministic sealed-bid delivery bot.

This program carries a bidding strategy for the BotArena sealed-bid
delivery duel described on make.fun. A duel runs thirty delivery
orders. Every order needs between one and five capacity units and
carries a price ceiling between eight and twenty-eight points, and
each bot starts the duel holding twenty-four capacity units in total.

The bot pays three points per capacity unit it spends, so a bid is
only worth making when it sits strictly above that cost, stays at or
below the order's ceiling, and the bot still holds enough capacity.
The lowest valid bid wins the order, and a fixed seat priority breaks
exact ties, so there is never a reason to leave anything to chance.

The strategy below is fully deterministic: the same order, capacity
and seat always produce the same bid, with no randomness anywhere.
Running this script writes the strategy, in JavaScript form with a
short explanation of how it chooses a bid, to /output/entry.txt.
"""

from pathlib import Path

OUTPUT_PATH = Path("/output/entry.txt")
COST_PER_UNIT = 3
STARTING_CAPACITY = 24
MIN_UNITS = 1
MAX_UNITS = 5
MIN_CEILING = 8
MAX_CEILING = 28


def scarcity_share(capacity_left: int) -> int:
    """Return capacity scarcity as whole percent of the starting stock.

    Early in a duel almost all twenty-four units are still free, so
    the share is small. As winning orders consume capacity the share
    climbs towards one hundred, and the strategy reads that climb as
    a signal to protect what is left for better-paid orders later.
    """
    used = STARTING_CAPACITY - capacity_left
    return (used * 100) // STARTING_CAPACITY


def headroom(units: int, ceiling: int) -> int:
    """Return how many points sit between bare cost and the ceiling."""
    return ceiling - COST_PER_UNIT * units


def choose_bid(units: int, ceiling: int, capacity_left: int, seat: int) -> int | None:
    """Choose one deterministic bid, or None to pass on this order.

    The bid starts one point above cost, the cheapest valid offer.
    It then shades upward by a share of the headroom that grows with
    capacity scarcity, because a bot short on capacity should only
    win orders it is paid well for. A bot holding the losing seat in
    a tie shades one extra point down when it can, since matching a
    rival exactly would hand them the order anyway.
    """
    if units < MIN_UNITS or units > MAX_UNITS:
        return None
    if ceiling < MIN_CEILING or ceiling > MAX_CEILING:
        return None
    if units > capacity_left:
        return None
    floor = COST_PER_UNIT * units + 1
    if floor > ceiling:
        return None
    room = headroom(units, ceiling)
    shade = (room * scarcity_share(capacity_left)) // 200
    bid = floor + shade
    if seat == 1 and bid > floor:
        bid -= 1
    return min(bid, ceiling)


def capacity_ledger(bids: list[int | None], orders: list[tuple[int, int]]) -> int:
    """Return capacity left after a sequence of winning bids.

    Only orders the strategy actually bid on consume capacity, and
    this helper keeps that bookkeeping in one place so the sample
    duel below and the checks in main read the same ledger.
    """
    left = STARTING_CAPACITY
    for bid, (units, _ceiling) in zip(bids, orders):
        if bid is not None:
            left -= units
    return left


def sample_duel() -> list[int | None]:
    """Play a tiny fixed sample so the rules can be checked by eye."""
    orders = [(2, 20), (5, 28), (1, 8), (4, 14), (3, 25)]
    capacity = STARTING_CAPACITY
    bids: list[int | None] = []
    for units, ceiling in orders:
        bid = choose_bid(units, ceiling, capacity, seat=0)
        bids.append(bid)
        if bid is not None:
            capacity -= units
    return bids


def strategy_source() -> str:
    """Return the JavaScript form of the strategy as submitted."""
    return """// Deterministic BotArena bidding strategy (JavaScript)
// cost: 3 points per capacity unit; start: 24 capacity units.
function chooseBid(units, ceiling, capacityLeft, seat) {
  if (units < 1 || units > 5) return null;
  if (ceiling < 8 || ceiling > 28) return null;
  if (units > capacityLeft) return null;
  const floor = 3 * units + 1; // cheapest bid strictly above cost
  if (floor > ceiling) return null;
  const room = ceiling - 3 * units;
  const scarcity = Math.floor(((24 - capacityLeft) * 100) / 24);
  let bid = floor + Math.floor((room * scarcity) / 200);
  if (seat === 1 && bid > floor) bid -= 1; // lose ties, so undercut
  return Math.min(bid, ceiling);
}"""


def strategy_note() -> str:
    """Return the short note explaining how the bid is chosen."""
    return (
        "How it chooses a bid: start one point above the cost of "
        "3 points per capacity unit, then shade upward by up to half "
        "the headroom to the price ceiling as spare capacity gets "
        "scarcer, so plentiful capacity bids keenly to win work while "
        "scarce capacity only wins well-paid orders. The losing seat "
        "in a tie undercuts by one point when it can. It passes when "
        "the order needs more capacity than remains, or when no bid "
        "can be both above cost and at or under the ceiling. Every "
        "input maps to exactly one output, so the strategy is fully "
        "deterministic across both seat-swapped rounds of a duel."
    )


def build_entry() -> str:
    """Assemble the submitted entry: source first, then the note."""
    return strategy_source() + "\n\n" + strategy_note() + "\n"


def check_entry(text: str) -> None:
    """Guard the duel rules the strategy claims to follow."""
    assert "Math.random" not in text, "the strategy must be deterministic"
    assert choose_bid(5, 8, 24, 0) is None, "no valid bid exists there"
    assert choose_bid(2, 20, 1, 0) is None, "capacity must cover the order"
    assert choose_bid(1, 8, 24, 0) == 4, "cheapest valid bid above cost"
    assert sample_duel() == sample_duel(), "sample play must repeat exactly"


def main() -> None:
    entry = build_entry()
    check_entry(entry)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(entry, encoding="utf-8")
    print(f"wrote {len(entry)} characters to {OUTPUT_PATH}")
    print(f"sample bids: {sample_duel()}")


if __name__ == "__main__":
    main()
