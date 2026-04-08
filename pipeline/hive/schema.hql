CREATE DATABASE IF NOT EXISTS poker_analytics;
USE poker_analytics;

CREATE EXTERNAL TABLE IF NOT EXISTS hand_events (
  source_file STRING,
  hand_id STRING,
  table_id STRING,
  played_at STRING,
  episode_id STRING,
  player_name STRING,
  position STRING,
  street STRING,
  action_type STRING,
  amount DOUBLE,
  big_blind DOUBLE
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY '\t'
STORED AS TEXTFILE
LOCATION '/warehouse/curated/hand_events';

DROP VIEW IF EXISTS player_hand_facts;
CREATE VIEW player_hand_facts AS
SELECT
  source_file,
  hand_id,
  player_name,
  COALESCE(MAX(position), 'unknown') AS position,
  MAX(big_blind) AS big_blind,
  MAX(CASE WHEN street = 'preflop' AND action_type IN ('calls', 'raises') THEN 1 ELSE 0 END) AS vpip_flag,
  MAX(CASE WHEN street = 'preflop' AND action_type = 'raises' THEN 1 ELSE 0 END) AS pfr_flag,
  SUM(CASE WHEN street IN ('flop', 'turn', 'river') AND action_type IN ('bets', 'raises') THEN 1 ELSE 0 END) AS postflop_bets_raises,
  SUM(CASE WHEN street IN ('flop', 'turn', 'river') AND action_type = 'calls' THEN 1 ELSE 0 END) AS postflop_calls,
  ROUND(
    SUM(
      CASE
        WHEN action_type = 'collected' THEN amount / big_blind
        WHEN action_type IN ('posts_small_blind', 'posts_big_blind', 'calls', 'bets', 'raises') THEN -amount / big_blind
        ELSE 0
      END
    ),
    2
  ) AS net_bb
FROM hand_events
GROUP BY source_file, hand_id, player_name;

DROP VIEW IF EXISTS player_aggregates;
CREATE VIEW player_aggregates AS
SELECT
  player_name,
  COUNT(*) AS hands_played,
  ROUND(
    100.0 * AVG(vpip_flag),
    2
  ) AS vpip_pct,
  ROUND(
    100.0 * AVG(pfr_flag),
    2
  ) AS pfr_pct,
  ROUND(
    SUM(postflop_bets_raises) / GREATEST(SUM(postflop_calls), 1),
    2
  ) AS aggression_factor,
  ROUND(
    100.0 * AVG(net_bb),
    2
  ) AS bb_per_100,
  ROUND(SUM(net_bb), 2) AS total_net_bb
FROM player_hand_facts
GROUP BY player_name;

DROP VIEW IF EXISTS player_position_aggregates;
CREATE VIEW player_position_aggregates AS
SELECT
  player_name,
  position,
  COUNT(*) AS hands_played,
  ROUND(SUM(net_bb), 2) AS net_bb,
  ROUND(100.0 * AVG(net_bb), 2) AS bb_per_100
FROM player_hand_facts
GROUP BY player_name, position;
