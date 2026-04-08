from __future__ import annotations

import json
import re
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable


HAND_HEADER_RE = re.compile(
    r"PokerSite Hand #(?P<hand_id>\d+): Hold'em No Limit \(\$(?P<sb>\d+)/\$(?P<bb>\d+)\) - (?P<timestamp>.+)"
)
SEAT_RE = re.compile(r"Seat (?P<seat>\d+): (?P<player>.+) \((?P<stack>[\d.]+) in chips\)")
DEALT_RE = re.compile(r"Dealt to (?P<player>.+) \[(?P<cards>.+)\]")
ACTION_RE = re.compile(
    r"(?P<player>[^:]+): (?P<action>posts small blind|posts big blind|raises|bets|calls|checks|folds)(?: (?P<detail>.+))?"
)
COLLECTED_RE = re.compile(r"(?P<player>.+) collected (?P<amount>[\d.]+) from pot")
BUTTON_RE = re.compile(r"Table '(.+)' \d+-max \(USD\) Seat #(?P<button>\d+) is the button")
SUMMARY_SEAT_RE = re.compile(
    r"Seat (?P<seat>\d+): (?P<player>.+?) \((?P<position>.+?)\)(?: collected \((?P<amount>[\d.]+)\))?"
)


@dataclass
class PlayerHandStats:
    player_name: str
    position: str = "unknown"
    vpip: bool = False
    pfr: bool = False
    postflop_bets_raises: int = 0
    postflop_calls: int = 0
    won_chips: float = 0.0
    invested_chips: float = 0.0
    actions: list[dict] = field(default_factory=list)

    @property
    def net_chips(self) -> float:
        return self.won_chips - self.invested_chips


@dataclass
class ParsedHand:
    hand_id: str
    table_id: str
    timestamp: str
    small_blind: float
    big_blind: float
    players: dict[str, PlayerHandStats]
    metadata: dict


class HandHistoryParser:
    def __init__(self, dataset_path: Path):
        self.dataset_path = dataset_path

    def list_player_files(self) -> dict[str, list[str]]:
        player_files: dict[str, list[str]] = {}
        if self.dataset_path.suffix != ".zip":
            return player_files

        with zipfile.ZipFile(self.dataset_path) as archive:
            text_files = sorted(
                name for name in archive.namelist() if name.endswith(".txt") and "PokerData/" in name
            )
            for name in text_files:
                stem = Path(name).stem
                if "_vs_" not in stem:
                    continue
                left, right = stem.split("_vs_", 1)
                for raw_player in (left, right):
                    player_name = raw_player.replace("_", " ")
                    player_files.setdefault(player_name, []).append(name)

        return player_files

    def iter_hands(
        self,
        max_hands: int | None = None,
        source_files: list[str] | None = None,
    ) -> Iterable[ParsedHand]:
        count = 0
        if self.dataset_path.suffix == ".zip":
            with zipfile.ZipFile(self.dataset_path) as archive:
                text_files = source_files or sorted(
                    name for name in archive.namelist() if name.endswith(".txt") and "PokerData/" in name
                )
                for name in text_files:
                    with archive.open(name) as handle:
                        content = handle.read().decode("utf-8")
                    for hand in self._parse_file(content):
                        yield hand
                        count += 1
                        if max_hands is not None and count >= max_hands:
                            return
        else:
            for hand in self._parse_file(self.dataset_path.read_text(encoding="utf-8")):
                yield hand
                count += 1
                if max_hands is not None and count >= max_hands:
                    return

    def _parse_file(self, content: str) -> Iterable[ParsedHand]:
        chunks = [chunk.strip() for chunk in content.split("\n\n") if "PokerSite Hand #" in chunk]
        for chunk in chunks:
            hand = self._parse_hand(chunk)
            if hand:
                yield hand

    def _parse_hand(self, chunk: str) -> ParsedHand | None:
        lines = [line.strip() for line in chunk.splitlines() if line.strip()]
        if len(lines) < 5:
            return None

        metadata = {}
        idx = 0
        if lines[0].startswith("# "):
            try:
                metadata = json.loads(lines[0][2:])
            except json.JSONDecodeError:
                metadata = {}
            idx = 1

        header_match = HAND_HEADER_RE.match(lines[idx])
        if not header_match:
            return None

        hand_id = header_match.group("hand_id")
        small_blind = float(header_match.group("sb"))
        big_blind = float(header_match.group("bb"))
        timestamp = header_match.group("timestamp")

        table_match = BUTTON_RE.match(lines[idx + 1]) if idx + 1 < len(lines) else None
        table_id = table_match.group(1) if table_match else hand_id
        button_seat = table_match.group("button") if table_match else None

        players: dict[str, PlayerHandStats] = {}
        seat_to_player: dict[str, str] = {}
        current_street = "preflop"

        for line in lines[idx + 2 :]:
            seat_match = SEAT_RE.match(line)
            if seat_match:
                player_name = seat_match.group("player")
                seat = seat_match.group("seat")
                players[player_name] = PlayerHandStats(player_name=player_name)
                seat_to_player[seat] = player_name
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

            action_match = ACTION_RE.match(line)
            if action_match:
                player_name = action_match.group("player")
                action = action_match.group("action")
                detail = action_match.group("detail") or ""
                player = players.setdefault(player_name, PlayerHandStats(player_name=player_name))
                amount = self._extract_amount(action, detail)
                player.actions.append({"street": current_street, "action": action, "amount": amount})

                if current_street == "preflop" and action in {"calls", "raises"}:
                    player.vpip = True
                if current_street == "preflop" and action == "raises":
                    player.pfr = True
                if current_street != "preflop" and action in {"bets", "raises"}:
                    player.postflop_bets_raises += 1
                if current_street != "preflop" and action == "calls":
                    player.postflop_calls += 1
                if action in {"posts small blind", "posts big blind", "calls", "bets", "raises"}:
                    player.invested_chips += amount
                continue

            collected_match = COLLECTED_RE.match(line)
            if collected_match:
                player_name = collected_match.group("player")
                players.setdefault(player_name, PlayerHandStats(player_name=player_name)).won_chips += float(
                    collected_match.group("amount")
                )
                continue

            summary_match = SUMMARY_SEAT_RE.match(line)
            if summary_match:
                player_name = summary_match.group("player")
                position_text = summary_match.group("position")
                player = players.setdefault(player_name, PlayerHandStats(player_name=player_name))
                player.position = self._normalize_position(position_text)
                continue

        if button_seat and len(players) == 2 and len(seat_to_player) == 2:
            button_player = seat_to_player.get(button_seat)
            for seat, player_name in seat_to_player.items():
                player = players[player_name]
                if player.position == "unknown":
                    player.position = "button" if player_name == button_player else "big_blind"

        return ParsedHand(
            hand_id=hand_id,
            table_id=table_id,
            timestamp=timestamp,
            small_blind=small_blind,
            big_blind=big_blind,
            players=players,
            metadata=metadata,
        )

    @staticmethod
    def _extract_amount(action: str, detail: str) -> float:
        if action in {"checks", "folds"}:
            return 0.0
        matches = re.findall(r"[\d.]+", detail)
        if not matches:
            return 0.0
        return float(matches[-1])

    @staticmethod
    def _normalize_position(position_text: str) -> str:
        lower = position_text.lower()
        if "button" in lower:
            return "button"
        if "small blind" in lower:
            return "small_blind"
        if "big blind" in lower:
            return "big_blind"
        return lower.replace(" ", "_")
