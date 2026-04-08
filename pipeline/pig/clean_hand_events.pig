%default INPUT '/data/staging/hand_events_raw'
%default OUTPUT '/warehouse/curated/hand_events'

raw_events = LOAD '$INPUT'
USING PigStorage('\t')
AS (
  source_file:chararray,
  hand_id:chararray,
  table_id:chararray,
  played_at:chararray,
  episode_id:chararray,
  player_name:chararray,
  position:chararray,
  street:chararray,
  action_type:chararray,
  amount:double,
  big_blind:double
);

filtered_events = FILTER raw_events BY
  hand_id IS NOT NULL AND
  player_name IS NOT NULL AND
  action_type IS NOT NULL;

normalized_events = FOREACH filtered_events GENERATE
  source_file AS source_file,
  TRIM(hand_id) AS hand_id,
  TRIM(table_id) AS table_id,
  played_at AS played_at,
  episode_id AS episode_id,
  TRIM(player_name) AS player_name,
  LOWER(position) AS position,
  LOWER(street) AS street,
  LOWER(action_type) AS action_type,
  amount AS amount,
  big_blind AS big_blind;

STORE normalized_events
INTO '$OUTPUT'
USING PigStorage('\t');
