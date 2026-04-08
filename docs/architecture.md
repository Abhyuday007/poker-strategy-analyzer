# Architecture

## Logical layers

### 1. Storage and batch processing

- Raw hand histories land in HDFS under `/data/raw/poker`.
- MapReduce parses text logs into normalized event rows.
- Pig filters incomplete hands, standardizes player names, and partitions outputs by date or source.
- Hive exposes curated tables for player, hand, and action analytics.

### 2. Middleware

FastAPI serves as the contract boundary between the big-data engine and the UI. It can operate in two modes:

- `local`: parses local raw text directly from `kaggle.zip` for fast iteration.
- `hive`: uses `PyHive` to query HiveServer2 and return the same response schema.

### 3. Experience layer

The Next.js dashboard translates metrics into guidance:

- Opponent profiler
- Personal leak tracker
- Table strategy planner

## Recommended data model

### `hand_events`

One row per player action:

- `hand_id`
- `source_file`
- `table_id`
- `played_at`
- `street`
- `player_name`
- `position`
- `action_type`
- `amount`
- `pot_after_action`
- `is_preflop`

### `player_hand_summary`

One row per player per hand:

- `hand_id`
- `player_name`
- `position`
- `saw_flop`
- `vpip_flag`
- `pfr_flag`
- `net_chips`
- `won_hand`
- `went_to_showdown`

### `player_aggregates`

Precomputed for the API:

- `player_name`
- `hands_played`
- `vpip_pct`
- `pfr_pct`
- `aggression_factor`
- `bb_per_100`
- `button_bb_per_100`
- `small_blind_bb_per_100`
- `big_blind_bb_per_100`
- `persona`

## Guidance logic

- High VPIP and high PFR: `Maniac`
- Low VPIP and low PFR: `Nit`
- High VPIP and low PFR: `Loose Passive`
- Moderate VPIP and high PFR: `TAG`

Leak rules are applied after metrics are computed. Example:

- Strongly negative small-blind win rate -> tighten calling range out of position
- VPIP much higher than PFR -> too much calling, not enough initiative
- Very low aggression factor -> missed value and weak post-flop pressure
