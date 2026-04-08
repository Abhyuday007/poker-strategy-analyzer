#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import re
import sys


HAND_RE = re.compile(r"PokerSite Hand #(?P<hand_id>\d+): Hold'em No Limit \(\$(?P<sb>\d+)/\$(?P<bb>\d+)\) - (?P<played_at>.+)")
TABLE_RE = re.compile(r"Table '(.+)' \d+-max \(USD\) Seat #(?P<button>\d+) is the button")
ACTION_RE = re.compile(
    r"(?P<player>[^:]+): (?P<action>posts small blind|posts big blind|raises|bets|calls|checks|folds)(?: (?P<detail>.+))?"
)
SEAT_RE = re.compile(r"Seat (?P<seat>\d+): (?P<player>.+) \((?P<stack>[\d.]+) in chips\)")
COLLECT_RE = re.compile(r"(?P<player>.+) collected (?P<amount>[\d.]+) from pot")
SUMMARY_SEAT_RE = re.compile(
    r"Seat (?P<seat>\d+): (?P<player>.+?) \((?P<position>.+?)\)(?: collected \((?P<amount>[\d.]+)\))?"
)


def flush_hand(lines: list[str]) -> None:
    if not lines:
        return

    metadata = {}
    idx = 0
    if lines[0].startswith("# "):
        try:
            metadata = json.loads(lines[0][2:])
        except json.JSONDecodeError:
            metadata = {}
        idx = 1

    header = HAND_RE.match(lines[idx])
    if not header:
        return

    table = TABLE_RE.match(lines[idx + 1]) if idx + 1 < len(lines) else None
    table_id = table.group(1) if table else header.group("hand_id")
    button_seat = table.group("button") if table else None
    hand_id = header.group("hand_id")
    big_blind = float(header.group("bb"))
    played_at = header.group("played_at")
    source_file = os.environ.get("mapreduce_map_input_file") or os.environ.get("map_input_file") or "unknown"

    seat_map: dict[str, str] = {}
    player_positions: dict[str, str] = {}
    pending_rows: list[list[str]] = []
    current_street = "preflop"

    for line in lines[idx + 2 :]:
        seat_match = SEAT_RE.match(line)
        if seat_match:
            seat_map[seat_match.group("seat")] = seat_match.group("player")
            continue

        if line == "*** HOLE CARDS ***":
            current_street = "preflop"
            continue
        if line.startswith("*** FLOP ***"):
            current_street = "flop"
            continue
        if line.startswith("*** TURN ***"):
            current_street = "turn"
            continue
        if line.startswith("*** RIVER ***"):
            current_street = "river"
            continue
        if line.startswith("*** SUMMARY ***"):
            current_street = "summary"
            continue

        action = ACTION_RE.match(line)
        if action:
            detail = action.group("detail") or ""
            amount = extract_amount(action.group("action"), detail)
            pending_rows.append(
                [
                    source_file,
                    hand_id,
                    table_id,
                    played_at,
                    str(metadata.get("episode_id", "")),
                    action.group("player"),
                    "",
                    current_street,
                    action.group("action").replace(" ", "_"),
                    str(amount),
                    str(big_blind),
                ]
            )
            continue

        collected = COLLECT_RE.match(line)
        if collected:
            pending_rows.append(
                [
                    source_file,
                    hand_id,
                    table_id,
                    played_at,
                    str(metadata.get("episode_id", "")),
                    collected.group("player"),
                    "",
                    "summary",
                    "collected",
                    collected.group("amount"),
                    str(big_blind),
                ]
            )
            continue

        summary_seat = SUMMARY_SEAT_RE.match(line)
        if summary_seat:
            player_positions[summary_seat.group("player")] = normalize_position(summary_seat.group("position"))

    if button_seat and len(seat_map) == 2:
        button_player = seat_map.get(button_seat)
        for seat, player in seat_map.items():
            player_positions.setdefault(player, "button" if player == button_player else "big_blind")

    for row in pending_rows:
        row[6] = player_positions.get(row[5], "unknown")
        print("\t".join(row))


def extract_amount(action: str, detail: str) -> float:
    if action in {"checks", "folds"}:
        return 0.0
    matches = re.findall(r"[\d.]+", detail)
    return float(matches[-1]) if matches else 0.0


def normalize_position(position: str) -> str:
    lower = position.lower()
    if "button" in lower:
        return "button"
    if "small blind" in lower:
        return "small_blind"
    if "big blind" in lower:
        return "big_blind"
    return lower.replace(" ", "_")


def main() -> None:
    buffer: list[str] = []
    for raw_line in sys.stdin:
        line = raw_line.rstrip("\n")
        if not line.strip():
            flush_hand(buffer)
            buffer = []
            continue
        buffer.append(line)

    flush_hand(buffer)


if __name__ == "__main__":
    main()
