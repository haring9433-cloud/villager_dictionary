"""데이터 임포트 (설계서 1장).

세 가지 소스를 지원한다.
  1. Nookipedia API에서 받아 로컬 JSON으로 저장 (fetch_and_cache)
  2. 로컬 JSON 캐시에서 DuckDB로 적재 (load_from_cache)
  3. API 키가 없을 때 내장 샘플 적재 (load_sample)
"""
import json
from pathlib import Path

import duckdb

from ..config import DATA_DIR, NOOKIPEDIA_BASE, NOOKIPEDIA_ACCEPT_VERSION
from .mappings import (
    SPECIES_KO, PERSONALITY_KO, GENDER_KO,
    species_to_ko, personality_to_ko,
)

CACHE_PATH = DATA_DIR / "nookipedia_villagers.json"


# ----------------------------------------------------------------------
# 1. Nookipedia API → 로컬 JSON 저장
# ----------------------------------------------------------------------
def fetch_and_cache(api_key: str, cache_path: Path = CACHE_PATH) -> int:
    """Nookipedia API에서 NH 주민 전체를 받아 로컬 JSON으로 저장한다."""
    import requests

    headers = {
        "X-API-KEY": api_key,
        "Accept-Version": NOOKIPEDIA_ACCEPT_VERSION,
    }
    resp = requests.get(
        f"{NOOKIPEDIA_BASE}/villagers",
        headers=headers,
        params={"game": "NH", "nhdetails": "true"},
        timeout=60,
    )
    resp.raise_for_status()
    data = resp.json()

    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(data, ensure_ascii=False, indent=2),
                          encoding="utf-8")
    return len(data)


# ----------------------------------------------------------------------
# 공통: API 레코드 → 우리 스키마 행으로 변환
# ----------------------------------------------------------------------
def _normalize(records: list[dict]) -> tuple[set, dict, list]:
    """API 레코드 리스트를 (species_set, personality_dict, villager_rows)로 변환."""
    species_seen: set[tuple[str, str]] = set()
    personality_seen: dict[str, tuple] = {}
    villager_rows: list[tuple] = []

    for r in records:
        sp_en = (r.get("species") or "").strip()
        pe_en = (r.get("personality") or "").strip()
        if not sp_en or not pe_en:
            continue

        sp_ko = species_to_ko(sp_en)
        species_seen.add((sp_ko, sp_en))

        if pe_en in PERSONALITY_KO:
            pe_ko, pe_gender, pe_desc = PERSONALITY_KO[pe_en]
        else:
            pe_ko, pe_gender, pe_desc = pe_en, "남", ""
        personality_seen[pe_ko] = (pe_ko, pe_en, pe_gender, pe_desc)

        try:
            bm = int(r.get("birthday_month") or 1)
            bd = int(r.get("birthday_day") or 1)
        except (ValueError, TypeError):
            bm, bd = 1, 1
        bm = min(max(bm, 1), 12)
        bd = min(max(bd, 1), 31)

        gender = GENDER_KO.get(r.get("gender", ""), "남")
        name_en = (r.get("name") or "").strip()
        name_ko = (r.get("alt_name") or "").strip() or name_en

        villager_rows.append((
            name_ko, name_en, sp_ko, pe_ko, gender, bm, bd,
            (r.get("phrase") or "")[:30],
            r.get("quote") or "",
            r.get("image_url") or "",
        ))

    return species_seen, personality_seen, villager_rows


def _insert(con: duckdb.DuckDBPyConnection, species_set, personality_dict, villager_rows):
    """정규화된 데이터를 DuckDB에 적재한다 (중복 시 무시)."""
    for sp_ko, sp_en in species_set:
        con.execute(
            "INSERT INTO species (name, name_en) VALUES (?, ?) ON CONFLICT DO NOTHING",
            [sp_ko, sp_en],
        )
    for row in personality_dict.values():
        con.execute(
            "INSERT INTO personality (name, name_en, gender, description) "
            "VALUES (?, ?, ?, ?) ON CONFLICT DO NOTHING",
            list(row),
        )
    inserted = 0
    for row in villager_rows:
        try:
            con.execute(
                """INSERT INTO villager
                   (name_ko, name_en, species, personality, gender,
                    birthday_month, birthday_day, catchphrase, quote, image_url)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                   ON CONFLICT DO NOTHING""",
                list(row),
            )
            inserted += 1
        except duckdb.Error:
            continue
    return inserted


# ----------------------------------------------------------------------
# 2. 로컬 JSON 캐시 → DuckDB
# ----------------------------------------------------------------------
def load_from_cache(con: duckdb.DuckDBPyConnection,
                    cache_path: Path = CACHE_PATH) -> int:
    if not cache_path.exists():
        raise FileNotFoundError(
            f"캐시 파일이 없습니다: {cache_path}\n"
            f"먼저 scripts/import_nookipedia.py 로 데이터를 받아주세요."
        )
    records = json.loads(cache_path.read_text(encoding="utf-8"))
    species_set, personality_dict, villager_rows = _normalize(records)
    return _insert(con, species_set, personality_dict, villager_rows)


# ----------------------------------------------------------------------
# 3. 내장 샘플 (API 키 없이 즉시 실행)
# ----------------------------------------------------------------------
from .sample_data import SAMPLE_SPECIES, SAMPLE_PERSONALITY, SAMPLE_VILLAGERS


def load_sample(con: duckdb.DuckDBPyConnection) -> int:
    con.executemany(
        "INSERT INTO species (name, name_en) VALUES (?, ?) ON CONFLICT DO NOTHING",
        SAMPLE_SPECIES,
    )
    con.executemany(
        "INSERT INTO personality (name, name_en, gender, description) "
        "VALUES (?, ?, ?, ?) ON CONFLICT DO NOTHING",
        SAMPLE_PERSONALITY,
    )
    rows = [(*v, "") for v in SAMPLE_VILLAGERS]
    con.executemany(
        """INSERT INTO villager
           (name_ko, name_en, species, personality, gender,
            birthday_month, birthday_day, catchphrase, quote, image_url)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT DO NOTHING""",
        rows,
    )
    return len(rows)


def ensure_data(con: duckdb.DuckDBPyConnection) -> str:
    """데이터가 비어 있으면 캐시→샘플 순으로 적재한다. 적재 소스명을 반환."""
    count = con.execute("SELECT COUNT(*) FROM villager").fetchone()[0]
    if count > 0:
        return "existing"
    if CACHE_PATH.exists():
        load_from_cache(con)
        return "cache"
    load_sample(con)
    return "sample"
