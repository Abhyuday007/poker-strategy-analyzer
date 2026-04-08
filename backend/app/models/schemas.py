from typing import Literal

from pydantic import BaseModel


class PositionMetric(BaseModel):
    position: str
    hands: int
    net_bb: float
    bb_per_100: float


class OpponentProfile(BaseModel):
    player_name: str
    hands_played: int
    vpip_pct: float
    pfr_pct: float
    aggression_factor: float
    bb_per_100: float
    persona: Literal["Maniac", "Nit", "Loose Passive", "TAG", "Balanced"]
    advice: list[str]
    position_breakdown: list[PositionMetric]


class LeakInsight(BaseModel):
    title: str
    severity: Literal["low", "medium", "high"]
    description: str


class LeakReport(BaseModel):
    player_name: str
    overall_bb_per_100: float
    position_breakdown: list[PositionMetric]
    insights: list[LeakInsight]


class TableStrategyRequest(BaseModel):
    players: list[str]


class TableStrategyResponse(BaseModel):
    players: list[str]
    average_vpip: float
    average_pfr: float
    dominant_persona: str
    recommendation: str
    profile_summaries: list[OpponentProfile]


class PlayerListResponse(BaseModel):
    players: list[str]


class SourceInfo(BaseModel):
    source: str
    dataset_path: str
