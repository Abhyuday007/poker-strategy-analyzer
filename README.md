# Online Poker Strategy Analyzer

An end-to-end big data analytics project for poker hand histories. The stack is designed for local development on Apple Silicon and is split into:

- `backend/`: FastAPI middleware that exposes analytics and strategy guidance.
- `frontend/`: Next.js dashboard for opponent profiling, leak tracking, and table setup advice.
- `pipeline/`: MapReduce, Pig, and Hive assets for batch processing.
- `infra/`: Docker and environment scaffolding for a local Hadoop/Hive stack.
- `docs/`: Architecture and data notes.

## Why these datasets

- `kaggle.zip`: realistic no-limit hold'em hand-history text that is ideal for parsing into events.
- `IRCdata.tgz`: large historical poker logs suitable for HDFS storage and large-scale aggregation.
- `poker+hand.zip`: structured supervised-learning dataset that is useful for validation and enrichment, but not a substitute for raw hand-history parsing.

## Project flow

1. Drop raw exports into a landing folder.
2. Use MapReduce to parse hands into structured events.
3. Use Pig to clean and filter incomplete hands.
4. Load curated outputs into Hive external tables.
5. Query Hive from FastAPI and return player guidance JSON.
6. Render profiles, leaks, and table recommendations in Next.js.

## Local development

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

### Backend demo mode

By default the API can analyze hand-history files directly from `kaggle.zip`, so you can develop the dashboard before the Hive cluster is ready.

```bash
export POKER_DATASET_PATH="/Users/abhyudaypurohit/bdatl-project/data/kaggle.zip"
export ANALYTICS_SOURCE="local"
```

### Big data stack

The `infra/` directory now contains custom ARM64 Dockerfiles for Hadoop and Hive so the local cluster can run natively on Apple Silicon instead of falling back to Rosetta-backed x86 images.

```bash
cd infra
cp .env.example .env
docker compose up --build -d
```

### Ingestion pipeline

The repo includes one-command ingestion for your local datasets in `/Users/abhyudaypurohit/bdatl-project/data`.

```bash
cd /Users/abhyudaypurohit/bdatl-project/poker-strategy-analyzer
bash pipeline/scripts/run_full_ingestion.sh /Users/abhyudaypurohit/bdatl-project/data
```

This command:

1. Extracts supported archives into `storage/landing/`
2. Uploads staged files into HDFS
3. Runs the Hadoop Streaming parser
4. Cleans the event rows with Pig
5. Refreshes the Hive schema and aggregate views

## Key API routes

- `GET /api/players`
- `GET /api/opponents/{player_name}`
- `GET /api/players/{player_name}/leaks`
- `POST /api/table-strategy`
- `GET /api/meta/source`

## What the app computes

- VPIP
- PFR
- Aggression factor
- Win rate in big blinds per 100 hands
- Profitability by position
- Persona tags such as `Maniac`, `Nit`, `Loose Passive`, and `TAG`
- Actionable advice and table-level guidance

## Suggested next steps

1. Bring up the backend in local parsing mode and confirm the sample APIs.
2. Install frontend dependencies and view the dashboard.
3. Build the ARM64 Hadoop/Hive containers and load raw logs into HDFS.
4. Switch the backend to `ANALYTICS_SOURCE=hive` after ingestion completes.
