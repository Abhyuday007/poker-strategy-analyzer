# Dataset Notes

## `/Users/abhyudaypurohit/bdatl-project/data/kaggle.zip`

Contains realistic hand-history text files such as:

- `PokerData/GPT-5.2_vs_o3.txt`
- `PokerData/Claude_Opus_4.5_vs_GPT-5.2.txt`

Each file is a sequence of hands with:

- metadata comment line containing JSON
- table and seat information
- blind posting
- street sections such as `*** FLOP ***`
- player actions
- summary block

This is the best source for the parsing pipeline and FastAPI demo mode.

## `/Users/abhyudaypurohit/bdatl-project/data/IRCdata.tgz`

Nested tarballs containing historical IRC poker data. Example inner files:

- `hdb`: hand-level summary
- `hroster`: player roster per hand
- `pdb/*`: player-centric action encodings

This is the best source for HDFS-scale storage and Hive aggregation demonstrations.

## `/Users/abhyudaypurohit/bdatl-project/data/poker+hand.zip`

Structured five-card poker classification dataset. Useful for:

- classification demos
- data quality checks
- optional ML extension

It does not contain betting sequences, so it is not the core source for opponent behavior analytics.
