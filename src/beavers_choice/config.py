from __future__ import annotations

import os
from pathlib import Path

DEFAULT_DB_PATH = Path(os.getenv("BEAVERS_DB_PATH", "data/munder_difflin.db"))
DEFAULT_MODEL_ID = os.getenv("BEAVERS_MODEL_ID", "gpt-4o-mini")
DEFAULT_OPENAI_BASE_URL = os.getenv("BEAVERS_OPENAI_BASE_URL", "https://openai.vocareum.com/v1")


def resolve_db_path(db_path: str | Path | None = None) -> Path:
    if db_path is None:
        return DEFAULT_DB_PATH
    return Path(db_path)
