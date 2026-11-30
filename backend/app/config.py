import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")

APP_NAME = "KHOABYTE"
APP_VERSION = "1.0.0"
# Aceita várias chaves separadas por vírgula ou ponto e vírgula.
# Mantém compatibilidade com a variável antiga GEMINI_API_KEY.
_raw_gemini_keys = os.getenv("GEMINI_API_KEYS", "")
GEMINI_API_KEYS = [key.strip() for key in _raw_gemini_keys.replace(";", ",").split(",") if key.strip()]
if not GEMINI_API_KEYS:
    _single_key = os.getenv("GEMINI_API_KEY", "").strip()
    if _single_key:
        GEMINI_API_KEYS = [_single_key]
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
DATABASE_PATH = ROOT / "data" / "khoabyte.db"
