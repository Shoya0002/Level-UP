from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Environment settings. Read from the process environment, then backend/.env."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = "postgresql+psycopg://levelup:levelup@localhost:54329/levelup"
    supabase_url: str = ""
    # Legacy HS256 projects only. Empty = verify with the project's public keys (JWKS).
    supabase_jwt_secret: str = ""
    # Supabase signs user access tokens with this audience.
    jwt_audience: str = "authenticated"
    cors_origins: str = "http://localhost:3000"

    @property
    def jwks_url(self) -> str:
        return f"{self.supabase_url.rstrip('/')}/auth/v1/.well-known/jwks.json"

    @property
    def jwt_issuer(self) -> str:
        return f"{self.supabase_url.rstrip('/')}/auth/v1"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
