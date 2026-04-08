#!/usr/bin/env python3
from __future__ import annotations

import sys
from collections import defaultdict


def emit(player_name: str, stats: dict[str, float]) -> None:
    hands = max(stats["hands"], 1)
    vpip_pct = round(stats["vpip"] / hands * 100, 2)
    pfr_pct = round(stats["pfr"] / hands * 100, 2)
    bb_per_100 = round(stats["net_bb"] / hands * 100, 2)
    af = round(stats["bets_raises"] / max(stats["calls"], 1), 2)
    print(f"{player_name}\t{hands}\t{vpip_pct}\t{pfr_pct}\t{af}\t{bb_per_100}")


def main() -> None:
    stats_by_player: dict[str, dict[str, float]] = defaultdict(
        lambda: {"hands": 0, "vpip": 0, "pfr": 0, "calls": 0, "bets_raises": 0, "net_bb": 0.0}
    )
    seen_hands: set[tuple[str, str]] = set()

    for line in sys.stdin:
        hand_id, _table_id, _played_at, _episode_id, player, street, action, amount, big_blind = line.rstrip("\n").split("\t")
        amount_float = float(amount)
        bb = float(big_blind)
        stats = stats_by_player[player]

        if (hand_id, player) not in seen_hands:
            seen_hands.add((hand_id, player))
            stats["hands"] += 1

        if street == "preflop" and action in {"calls", "raises"}:
            stats["vpip"] += 1
        if street == "preflop" and action == "raises":
            stats["pfr"] += 1
        if street in {"flop", "turn", "river"} and action in {"bets", "raises"}:
            stats["bets_raises"] += 1
        if street in {"flop", "turn", "river"} and action == "calls":
            stats["calls"] += 1
        if action == "collected":
            stats["net_bb"] += amount_float / bb
        elif action in {"posts_small_blind", "posts_big_blind", "calls", "bets", "raises"}:
            stats["net_bb"] -= amount_float / bb

    for player_name in sorted(stats_by_player):
        emit(player_name, stats_by_player[player_name])


if __name__ == "__main__":
    main()
