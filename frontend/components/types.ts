export type PositionMetric = {
  position: string;
  hands: number;
  net_bb: number;
  bb_per_100: number;
};

export type OpponentProfile = {
  player_name: string;
  hands_played: number;
  vpip_pct: number;
  pfr_pct: number;
  aggression_factor: number;
  bb_per_100: number;
  persona: string;
  advice: string[];
  position_breakdown: PositionMetric[];
};

export type LeakInsight = {
  title: string;
  severity: "low" | "medium" | "high";
  description: string;
};

export type LeakReport = {
  player_name: string;
  overall_bb_per_100: number;
  position_breakdown: PositionMetric[];
  insights: LeakInsight[];
};

export type TableStrategy = {
  players: string[];
  average_vpip: number;
  average_pfr: number;
  dominant_persona: string;
  recommendation: string;
  profile_summaries: OpponentProfile[];
};
