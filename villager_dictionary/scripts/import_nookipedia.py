#!/usr/bin/env python
"""Nookipedia API에서 동물의 숲 NH 주민 데이터를 받아 로컬에 저장한다.

사용법:
    # 1) API 키로 받아서 로컬 JSON 캐시 + DuckDB에 적재
    python scripts/import_nookipedia.py --api-key YOUR_KEY

    # 2) 환경변수로 키 전달
    NOOKIPEDIA_API_KEY=YOUR_KEY python scripts/import_nookipedia.py

    # 3) 이미 받아둔 JSON 캐시만 DuckDB에 적재 (API 호출 없음)
    python scripts/import_nookipedia.py --from-cache

API 키 발급: https://api.nookipedia.com  (무료, 신청 폼 작성)
"""
import argparse
import os
import sys
from pathlib import Path

# src 를 import 경로에 추가
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from villager_dictionary.repository.db import get_connection
from villager_dictionary.repository.importer import (
    fetch_and_cache, load_from_cache, CACHE_PATH,
)


def main():
    parser = argparse.ArgumentParser(description="Nookipedia 주민 데이터 임포트")
    parser.add_argument("--api-key", default=os.environ.get("NOOKIPEDIA_API_KEY"),
                        help="Nookipedia API 키 (또는 NOOKIPEDIA_API_KEY 환경변수)")
    parser.add_argument("--from-cache", action="store_true",
                        help="API 호출 없이 로컬 JSON 캐시만 DuckDB에 적재")
    args = parser.parse_args()

    con = get_connection()

    if not args.from_cache:
        if not args.api_key:
            print("오류: --api-key 가 필요합니다 (또는 --from-cache 사용).")
            print("API 키 발급: https://api.nookipedia.com")
            sys.exit(1)
        print("Nookipedia API에서 주민 데이터를 받는 중...")
        n = fetch_and_cache(args.api_key)
        print(f"  {n}명 수신 → 로컬 저장: {CACHE_PATH}")

    print("DuckDB에 적재하는 중...")
    inserted = load_from_cache(con)
    total = con.execute("SELECT COUNT(*) FROM villager").fetchone()[0]
    sp = con.execute("SELECT COUNT(*) FROM species").fetchone()[0]
    pe = con.execute("SELECT COUNT(*) FROM personality").fetchone()[0]
    print(f"완료: 주민 {total}명, 종족 {sp}종, 성격 {pe}종 (이번에 {inserted}건 처리)")


if __name__ == "__main__":
    main()
