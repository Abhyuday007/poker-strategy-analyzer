from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.models.schemas import PlayerListResponse, SourceInfo, TableStrategyRequest
from app.services.analytics import HiveAnalyticsService, LocalAnalyticsService
from app.services.hand_history_parser import HandHistoryParser


settings = get_settings()
parser = HandHistoryParser(settings.dataset_path)

if settings.analytics_source == "hive":
    analytics_service = HiveAnalyticsService(
        host=settings.hive_host,
        port=settings.hive_port,
        database=settings.hive_database,
        username=settings.hive_username,
        password=settings.hive_password,
        auth=settings.hive_auth,
    )
else:
    analytics_service = LocalAnalyticsService(parser=parser)

app = FastAPI(title="Poker Strategy Analyzer", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/meta/source", response_model=SourceInfo)
def get_source_info() -> SourceInfo:
    return SourceInfo(source=settings.analytics_source, dataset_path=str(settings.dataset_path))


@app.get("/api/players", response_model=PlayerListResponse)
def list_players() -> PlayerListResponse:
    return PlayerListResponse(players=analytics_service.list_players())


@app.get("/api/opponents/{player_name}")
def get_opponent_profile(player_name: str):
    try:
        return analytics_service.get_profile(player_name)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=f"Unknown player: {player_name}") from exc
    except NotImplementedError as exc:
        raise HTTPException(status_code=501, detail=str(exc)) from exc


@app.get("/api/players/{player_name}/leaks")
def get_leak_report(player_name: str):
    try:
        return analytics_service.get_leak_report(player_name)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=f"Unknown player: {player_name}") from exc
    except NotImplementedError as exc:
        raise HTTPException(status_code=501, detail=str(exc)) from exc


@app.post("/api/table-strategy")
def get_table_strategy(payload: TableStrategyRequest):
    try:
        return analytics_service.get_table_strategy(payload.players)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=f"Unknown player: {exc.args[0]}") from exc
    except NotImplementedError as exc:
        raise HTTPException(status_code=501, detail=str(exc)) from exc
