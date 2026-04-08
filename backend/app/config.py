from functools import lru_cache
from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    analytics_source: str = Field(default="local", alias="ANALYTICS_SOURCE")
    dataset_path: Path = Field(
        default=Path("/Users/abhyudaypurohit/bdatl-project/data/kaggle.zip"),
        alias="POKER_DATASET_PATH",
    )
    hive_host: str = Field(default="localhost", alias="HIVE_HOST")
    hive_port: int = Field(default=10000, alias="HIVE_PORT")
    hive_database: str = Field(default="poker_analytics", alias="HIVE_DATABASE")
    hive_username: str = Field(default="hive", alias="HIVE_USERNAME")
    hive_password: str | None = Field(default=None, alias="HIVE_PASSWORD")
    hive_auth: str = Field(default="NOSASL", alias="HIVE_AUTH")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        populate_by_name=True,
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
