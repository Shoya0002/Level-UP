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
    # Needed only to delete the Supabase auth user when a player deletes their account (server-side secret).
    supabase_service_key: str = ""
    cors_origins: str = "http://localhost:3000"
    # Web Push (see README "Push notifications"). Generate a pair with `uv run python -m app.vapid_keys`.
    vapid_public_key: str = ""
    vapid_private_key: str = ""
    # Push services want a contact for the sender; a generic one is fine.
    vapid_subject: str = "mailto:noreply@levelup.invalid"
    # Shared secret of POST /internal/tick (the scheduler sends it in the X-Tick-Secret header).
    tick_secret: str = ""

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
