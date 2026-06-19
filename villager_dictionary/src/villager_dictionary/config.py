"""애플리케이션 공통 설정 / 경로."""
from pathlib import Path

# 프로젝트 루트 (.../villager_dictionary/)
ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR / "data"
DB_PATH = DATA_DIR / "villagers.duckdb"

NOOKIPEDIA_BASE = "https://api.nookipedia.com"
NOOKIPEDIA_ACCEPT_VERSION = "1.7.0"
