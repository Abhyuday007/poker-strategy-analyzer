USE poker_analytics;

SELECT *
FROM player_aggregates
ORDER BY bb_per_100 DESC
LIMIT 20;

SELECT
  player_name,
  position,
  hands_played,
  net_bb,
  bb_per_100
FROM player_position_aggregates
ORDER BY player_name, position;

SELECT
  CASE
    WHEN vpip_pct >= 34 AND pfr_pct >= 24 THEN 'Maniac'
    WHEN vpip_pct <= 20 AND pfr_pct <= 12 THEN 'Nit'
    WHEN vpip_pct >= 34 AND pfr_pct < 20 THEN 'Loose Passive'
    WHEN vpip_pct BETWEEN 20 AND 30 AND pfr_pct >= 18 THEN 'TAG'
    ELSE 'Balanced'
  END AS persona,
  ROUND(AVG(bb_per_100), 2) AS avg_bb_per_100,
  COUNT(*) AS players
FROM player_aggregates
GROUP BY
  CASE
    WHEN vpip_pct >= 34 AND pfr_pct >= 24 THEN 'Maniac'
    WHEN vpip_pct <= 20 AND pfr_pct <= 12 THEN 'Nit'
    WHEN vpip_pct >= 34 AND pfr_pct < 20 THEN 'Loose Passive'
    WHEN vpip_pct BETWEEN 20 AND 30 AND pfr_pct >= 18 THEN 'TAG'
    ELSE 'Balanced'
  END
ORDER BY avg_bb_per_100 DESC;
