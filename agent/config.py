import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Settings:
    api_key: str
    folder_id: str
    model: str
    db_path: Path
    tracing: bool


def load_settings() -> Settings:
    load_dotenv(ROOT / ".env")
    key = os.getenv("YANDEX_API_KEY", "").strip()
    folder = os.getenv("YANDEX_FOLDER_ID", "").strip()
    if not key or not folder:
        raise ValueError("Укажите YANDEX_API_KEY и YANDEX_FOLDER_ID в .env")
    public = bool(os.getenv("LANGFUSE_PUBLIC_KEY", "").strip())
    secret = bool(os.getenv("LANGFUSE_SECRET_KEY", "").strip())
    if public != secret:
        raise ValueError("Для Langfuse нужны оба ключа: PUBLIC и SECRET")
    db_path = Path(os.getenv("AGENT_DB_PATH", "data/checkpoints.sqlite"))
    if not db_path.is_absolute():
        db_path = ROOT / db_path
    return Settings(key, folder, os.getenv("YANDEX_MODEL", "yandexgpt-5.1"),
                    db_path, public and secret)
