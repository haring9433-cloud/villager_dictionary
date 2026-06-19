"""DuckDB 단일 파일 연결 관리."""
import duckdb

from ..config import DB_PATH
from .schema import SCHEMA_SQL


def get_connection(db_path=None) -> duckdb.DuckDBPyConnection:
    """DuckDB 커넥션 반환. 스키마가 없으면 생성한다."""
    path = str(db_path or DB_PATH)
    from pathlib import Path
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(path)
    con.execute(SCHEMA_SQL)
    return con
