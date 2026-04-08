from __future__ import annotations

from collections import Counter, defaultdict
from contextlib import contextmanager
from functools import lru_cache
from typing import Any

from app.models.schemas import (
    LeakInsight,
    LeakReport,
    OpponentProfile,
    PositionMetric,
    TableStrategyResponse,
)
from app.services.hand_history_parser import HandHistoryParser


class AnalyticsMixin:
    @staticmethod
    def _position_breakdown(rows: list[dict[str, Any]]) -> list[PositionMetric]:
        metrics: list[PositionMetric] = []
        for row in rows:
            metrics.append(
                PositionMetric(
                    position=str(row["position"]),
                    hands=int(row["hands"]),
                    net_bb=round(float(row["net_bb"]), 2),
                    bb_per_100=round(float(row["bb_per_100"]), 2),
                )
            )
        return metrics

    @staticmethod
    def _derive_persona(vpip_pct: float, pfr_pct: float) -> str:
        if vpip_pct >= 34 and pfr_pct >= 24:
            return "Maniac"
        if vpip_pct <= 20 and pfr_pct <= 12:
            return "Nit"
        if vpip_pct >= 34 and pfr_pct < 20:
            return "Loose Passive"
        if 20 <= vpip_pct <= 30 and pfr_pct >= 18:
            return "TAG"
        return "Balanced"

    @staticmethod
    def _profile_advice(persona: str, vpip_pct: float, pfr_pct: float) -> list[str]:
        base: dict[str, list[str]] = {
            "Maniac": [
                "Play a tighter value-heavy range and let them bluff into strong hands.",
                "Widen your bluff-catching thresholds, especially when their line is over-aggressive.",
            ],
            "Nit": [
                "Steal blinds aggressively when they are in the blinds.",
                "Give extra respect to strong raises and 3-bets from early positions.",
            ],
            "Loose Passive": [
                "Value-bet thinner because they call too much and raise too little.",
                "Reduce pure bluffs; they continue too wide without applying pressure.",
            ],
            "TAG": [
                "Avoid autopilot steals against them because they defend and isolate well.",
                "Pressure capped lines post-flop, but respect well-timed 3-bets.",
            ],
            "Balanced": [
                "Use position and board texture to create edge rather than relying on generic exploits.",
                "Look for timing and sizing deviations instead of broad profile-based assumptions.",
            ],
        }
        advice = list(base[persona])
        if vpip_pct - pfr_pct > 15:
            advice.append("They call far more than they raise, so punish capped ranges with bigger value bets.")
        return advice

    def _build_profile(self, row: dict[str, Any], position_rows: list[dict[str, Any]]) -> OpponentProfile:
        vpip_pct = round(float(row["vpip_pct"]), 2)
        pfr_pct = round(float(row["pfr_pct"]), 2)
        persona = self._derive_persona(vpip_pct, pfr_pct)
        return OpponentProfile(
            player_name=str(row["player_name"]),
            hands_played=int(row["hands_played"]),
            vpip_pct=vpip_pct,
            pfr_pct=pfr_pct,
            aggression_factor=round(float(row["aggression_factor"]), 2),
            bb_per_100=round(float(row["bb_per_100"]), 2),
            persona=persona,
            advice=self._profile_advice(persona, vpip_pct, pfr_pct),
            position_breakdown=self._position_breakdown(position_rows),
        )

    def _build_leak_report(self, profile: OpponentProfile) -> LeakReport:
        insights: list[LeakInsight] = []
        position_lookup = {metric.position: metric for metric in profile.position_breakdown}
        small_blind = position_lookup.get("small_blind")
        big_blind = position_lookup.get("big_blind")

        if small_blind and small_blind.bb_per_100 < -25:
            insights.append(
                LeakInsight(
                    title="Small blind losses are too steep",
                    severity="high",
                    description="You are bleeding chips from the small blind. Tighten your calling range and prefer 3-bet-or-fold decisions out of position.",
                )
            )
        if profile.vpip_pct - profile.pfr_pct > 18:
            insights.append(
                LeakInsight(
                    title="Too much flat calling",
                    severity="medium",
                    description="Your VPIP is far above your PFR, which usually means you are entering too many pots passively. Add more raises or fold more marginal hands.",
                )
            )
        if profile.aggression_factor < 1.2:
            insights.append(
                LeakInsight(
                    title="Post-flop pressure is too low",
                    severity="medium",
                    description="You call much more often than you bet or raise after the flop. Look for more value bets and pressure spots against capped ranges.",
                )
            )
        if big_blind and big_blind.bb_per_100 < -40:
            insights.append(
                LeakInsight(
                    title="Big blind defense is costly",
                    severity="medium",
                    description="Your big blind results are significantly negative. Defend selectively and avoid dominated offsuit hands against stronger opens.",
                )
            )

        if not insights:
            insights.append(
                LeakInsight(
                    title="No major automated leak flagged",
                    severity="low",
                    description="Current samples do not show an obvious structural leak. Review hand clusters around your biggest losing spots for finer-grained improvements.",
                )
            )

        return LeakReport(
            player_name=profile.player_name,
            overall_bb_per_100=profile.bb_per_100,
            position_breakdown=profile.position_breakdown,
            insights=insights,
        )

    def _build_table_strategy(self, players: list[str], profiles: list[OpponentProfile]) -> TableStrategyResponse:
        average_vpip = round(sum(profile.vpip_pct for profile in profiles) / max(len(profiles), 1), 2)
        average_pfr = round(sum(profile.pfr_pct for profile in profiles) / max(len(profiles), 1), 2)
        dominant_persona = Counter(profile.persona for profile in profiles).most_common(1)[0][0]

        if average_vpip >= 34 and average_pfr >= 24:
            recommendation = "This table is highly aggressive. Play tighter pre-flop, 4-bet for value more often, and trap wide-barreling opponents."
        elif average_vpip >= 34 and average_pfr < 20:
            recommendation = "This table is loose and passive. Isolate limpers, value-bet relentlessly, and avoid fancy bluffs into calling-heavy ranges."
        elif average_vpip < 22 and average_pfr < 16:
            recommendation = "This table is tight. Attack blinds, open more buttons, and give extra credit when a passive player shows aggression."
        else:
            recommendation = "This table looks balanced. Stay adaptive, identify the weakest defender, and target positional edges."

        return TableStrategyResponse(
            players=players,
            average_vpip=average_vpip,
            average_pfr=average_pfr,
            dominant_persona=dominant_persona,
            recommendation=recommendation,
            profile_summaries=profiles,
        )


class LocalAnalyticsService(AnalyticsMixin):
    def __init__(self, parser: HandHistoryParser, max_hands_per_player: int | None = 5000):
        self.parser = parser
        self.max_hands_per_player = max_hands_per_player
        self.player_files = parser.list_player_files()

    @staticmethod
    def _empty_record() -> dict:
        return {
            "hands": 0,
            "vpip": 0,
            "pfr": 0,
            "postflop_bets_raises": 0,
            "postflop_calls": 0,
            "net_bb": 0.0,
            "positions": defaultdict(lambda: {"hands": 0, "net_bb": 0.0}),
        }

    @lru_cache(maxsize=32)
    def _compute_for_player(self, player_name: str) -> dict:
        if player_name not in self.player_files:
            raise KeyError(player_name)

        record = self._empty_record()
        source_files = self.player_files[player_name]

        for hand in self.parser.iter_hands(
            max_hands=self.max_hands_per_player,
            source_files=source_files,
        ):
            if player_name not in hand.players:
                continue
            stats = hand.players[player_name]
            record["hands"] += 1
            record["vpip"] += int(stats.vpip)
            record["pfr"] += int(stats.pfr)
            record["postflop_bets_raises"] += stats.postflop_bets_raises
            record["postflop_calls"] += stats.postflop_calls
            net_bb = stats.net_chips / hand.big_blind if hand.big_blind else 0.0
            record["net_bb"] += net_bb
            position = stats.position or "unknown"
            record["positions"][position]["hands"] += 1
            record["positions"][position]["net_bb"] += net_bb

        return record

    @lru_cache(maxsize=1)
    def _compute_all(self) -> dict[str, dict]:
        players: dict[str, dict] = defaultdict(self._empty_record)

        for hand in self.parser.iter_hands(max_hands=self.max_hands_per_player):
            for player_name, stats in hand.players.items():
                record = players[player_name]
                record["hands"] += 1
                record["vpip"] += int(stats.vpip)
                record["pfr"] += int(stats.pfr)
                record["postflop_bets_raises"] += stats.postflop_bets_raises
                record["postflop_calls"] += stats.postflop_calls
                net_bb = stats.net_chips / hand.big_blind if hand.big_blind else 0.0
                record["net_bb"] += net_bb
                position = stats.position or "unknown"
                record["positions"][position]["hands"] += 1
                record["positions"][position]["net_bb"] += net_bb

        return players

    def list_players(self) -> list[str]:
        if self.player_files:
            return sorted(self.player_files.keys())
        return sorted(self._compute_all().keys())

    def get_profile(self, player_name: str) -> OpponentProfile:
        record = self._compute_for_player(player_name) if self.player_files else self._compute_all()[player_name]
        hands = record["hands"] or 1
        row = {
            "player_name": player_name,
            "hands_played": record["hands"],
            "vpip_pct": round(record["vpip"] / hands * 100, 2),
            "pfr_pct": round(record["pfr"] / hands * 100, 2),
            "aggression_factor": round(record["postflop_bets_raises"] / max(record["postflop_calls"], 1), 2),
            "bb_per_100": round(record["net_bb"] / hands * 100, 2),
        }
        position_rows = []
        for position, values in sorted(record["positions"].items()):
            position_hands = values["hands"] or 1
            position_rows.append(
                {
                    "position": position,
                    "hands": values["hands"],
                    "net_bb": values["net_bb"],
                    "bb_per_100": round(values["net_bb"] / position_hands * 100, 2),
                }
            )
        return self._build_profile(row, position_rows)

    def get_leak_report(self, player_name: str) -> LeakReport:
        return self._build_leak_report(self.get_profile(player_name))

    def get_table_strategy(self, players: list[str]) -> TableStrategyResponse:
        profiles = [self.get_profile(player) for player in players]
        return self._build_table_strategy(players, profiles)


class HiveAnalyticsService(AnalyticsMixin):
    def __init__(
        self,
        host: str,
        port: int,
        database: str,
        username: str,
        auth: str = "NOSASL",
        password: str | None = None,
    ):
        self.host = host
        self.port = port
        self.database = database
        self.username = username
        self.auth = auth
        self.password = password

    @contextmanager
    def _cursor(self):
        from pyhive import hive

        connection_kwargs: dict[str, Any] = {
            "host": self.host,
            "port": self.port,
            "database": self.database,
            "username": self.username,
            "auth": self.auth,
        }
        if self.password:
            connection_kwargs["password"] = self.password
        connection = hive.Connection(**connection_kwargs)
        cursor = connection.cursor()
        try:
            yield cursor
        finally:
            cursor.close()
            connection.close()

    @staticmethod
    def _escape(value: str) -> str:
        return value.replace("\\", "\\\\").replace("'", "''")

    def _fetch_all(self, query: str) -> list[dict[str, Any]]:
        with self._cursor() as cursor:
            cursor.execute(query)
            columns = [column[0] for column in cursor.description]
            return [dict(zip(columns, row, strict=False)) for row in cursor.fetchall()]

    def _fetch_one(self, query: str) -> dict[str, Any] | None:
        rows = self._fetch_all(query)
        return rows[0] if rows else None

    def list_players(self) -> list[str]:
        rows = self._fetch_all(
            """
            SELECT player_name
            FROM player_aggregates
            ORDER BY player_name
            """
        )
        return [str(row["player_name"]) for row in rows]

    def get_profile(self, player_name: str) -> OpponentProfile:
        escaped_name = self._escape(player_name)
        aggregate_row = self._fetch_one(
            f"""
            SELECT player_name, hands_played, vpip_pct, pfr_pct, aggression_factor, bb_per_100
            FROM player_aggregates
            WHERE player_name = '{escaped_name}'
            """
        )
        if aggregate_row is None:
            raise KeyError(player_name)

        position_rows = self._fetch_all(
            f"""
            SELECT
              position,
              hands_played AS hands,
              net_bb,
              bb_per_100
            FROM player_position_aggregates
            WHERE player_name = '{escaped_name}'
            ORDER BY position
            """
        )

        return self._build_profile(aggregate_row, position_rows)

    def get_leak_report(self, player_name: str) -> LeakReport:
        return self._build_leak_report(self.get_profile(player_name))

    def get_table_strategy(self, players: list[str]) -> TableStrategyResponse:
        profiles = [self.get_profile(player) for player in players]
        return self._build_table_strategy(players, profiles)
