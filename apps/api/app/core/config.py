from functools import lru_cache
from pathlib import Path
from typing import Annotated

from pydantic import field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

_here = Path(__file__).resolve()
# In the source tree apps/api/app/core/config.py -> repo root is parents[4].
# In the Docker image the code lives at /app/app/core/config.py (only 4 parents),
# so fall back to the app root; DATABASE_URL / QDRANT_PATH come from env there.
_REPO_ROOT = _here.parents[4] if len(_here.parents) > 4 else _here.parents[2]
_DATA_DIR = _REPO_ROOT / "data"
_REPO_ROOT_ENV = _REPO_ROOT / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=_REPO_ROOT_ENV, env_file_encoding="utf-8", extra="ignore"
    )

    app_env: str = "development"
    app_secret_key: str = "change-me"

    # Cross-origin browser origins allowed to call the API. Not needed when the
    # frontend is served same-origin behind the reverse proxy (production). In
    # .env, set a comma-separated list, e.g.
    # CORS_ORIGINS=https://arch.example.edu,https://www.arch.example.edu
    cors_origins: Annotated[list[str], NoDecode] = ["http://localhost:5173"]

    @field_validator("cors_origins", mode="before")
    @classmethod
    def _split_cors(cls, value):
        if isinstance(value, str):
            return [v.strip() for v in value.split(",") if v.strip()]
        return value

    ollama_base_url: str
    ollama_username: str | None = None
    ollama_password: str | None = None
    ollama_model: str = "llama3.1:8b"

    # --- RAG / retrieval ---
    embedding_model_id: str = "nomic-embed-text"
    embedding_dim: int = 768  # nomic-embed-text; change if you swap models

    # Local embedded Qdrant (a folder, no server). On Windows/Docker, set
    # QDRANT_URL instead and it will connect to the Qdrant service.
    qdrant_path: str = str(_DATA_DIR / "qdrant")
    qdrant_url: str | None = None
    qdrant_collection: str = "code_chunks"

    # Retrieval knobs (spec section 20: enforce retrieval limits).
    retrieval_top_k: int = 8
    require_code_citations: bool = True
    allow_uncited_code_answers: bool = False

    # --- Database ---
    # SQLite locally (absolute path so API and CLI agree, like qdrant_path).
    # On Windows/Docker set DATABASE_URL to a Postgres async URL, e.g.
    # postgresql+asyncpg://user:pass@postgres:5432/architecture_ai
    database_url: str = "sqlite+aiosqlite:///" + str(
        _DATA_DIR / "architecture_ai.db"
    )

    # --- Auth ---
    # Signs JWTs. MUST be set to a strong random value in .env for any non-local
    # deployment; the default here is only a dev fallback.
    auth_secret_key: str = "dev-insecure-change-me"
    auth_token_expire_minutes: int = 60 * 24 * 7  # 7 days (small trusted group)
    # Seed account created on first startup if it does not already exist.
    auth_bootstrap_email: str | None = None
    auth_bootstrap_password: str | None = None

    # --- Stripe (watermark-unlock paywall) ---
    # Test-mode keys from https://dashboard.stripe.com/test/apikeys. Checkout
    # is disabled (400) until stripe_secret_key is set.
    stripe_secret_key: str | None = None
    stripe_webhook_secret: str | None = None
    stripe_price_usd_cents: int = 10000
    stripe_success_url: str = (
        "https://baumhaus.rubyrecon.com/?session_id={CHECKOUT_SESSION_ID}&plan_id={plan_id}"
    )
    stripe_cancel_url: str = "https://baumhaus.rubyrecon.com/"


@lru_cache
def get_settings() -> Settings:
    return Settings()
