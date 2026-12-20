from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ROOT_ENV_FILE,
        extra="ignore",
    )

    database_url: str
    secret_key: str = Field(min_length=32)
    access_token_minutes: int = 15
    sql_echo: bool = False
    graphql_introspection: bool = True


settings = Settings()
