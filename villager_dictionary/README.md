# Villager Dictionary (모여봐요 동물의 숲 주민 사전)

데이터베이스 Term Project — 설계서 기반 구현체.
**Flet**(GUI) + **flet-charts**(차트) + **DuckDB**(in-process DBMS).

## 전체 구성 (설계서 2장 구성도)

```
사용자 ↔ Flet GUI ↔ Service ↔ Repository ↔ DuckDB(villagers.duckdb)
                                   ↑
        [최초 1회] Nookipedia API → import_nookipedia.py → 로컬 JSON → DuckDB
```

## 파일 구조

```
villager_dictionary/
├── main.py                          # 실행 진입점
├── requirements.txt
├── README.md
├── scripts/
│   └── import_nookipedia.py         # Nookipedia 크롤링 → 로컬 저장 → DuckDB 적재
├── data/                            # villagers.duckdb, nookipedia_villagers.json 저장 위치
└── src/villager_dictionary/
    ├── config.py                    # 경로/상수
    ├── repository/
    │   ├── schema.py                # 6장 Logical Design (4 tables, BCNF)
    │   ├── db.py                    # DuckDB 연결
    │   ├── interfaces.py            # 8장 DBMS 독립 Repository 인터페이스
    │   ├── duckdb_repository.py     # 7장 Sequence Diagram SQL 구현
    │   ├── mappings.py              # API(영문) → 한글 매핑
    │   ├── importer.py              # API 크롤링 / 캐시 적재 / 샘플
    │   └── sample_data.py           # 내장 샘플 25명
    ├── service/
    │   └── services.py              # Service 계층
    └── ui/
        ├── theme.py                 # 파스텔 테마 (9.2 미학)
        ├── views.py                 # 4개 화면 (PieChart 도넛 + BarChart 포함)
        └── app.py                   # NavigationRail / 라우팅
```

## 실행

```bash
pip install -r requirements.txt
python main.py
```

최초 실행 시 `data/villagers.duckdb`가 자동 생성됩니다. 데이터가 없으면
로컬 캐시 → 내장 샘플(25명) 순으로 자동 적재되므로 **API 키 없이도 바로 실행**됩니다.

## 실제 417명 데이터 받기 (Nookipedia 크롤링 → 로컬 저장)

1. https://api.nookipedia.com 에서 무료 API 키 발급
2. 아래 명령으로 받아서 로컬(`data/`)에 저장 + DuckDB 적재

```bash
# API 키로 받아서 로컬 JSON 저장 + DuckDB 적재
python scripts/import_nookipedia.py --api-key YOUR_KEY

# 환경변수로 전달
NOOKIPEDIA_API_KEY=YOUR_KEY python scripts/import_nookipedia.py

# 이미 받아둔 로컬 JSON만 다시 적재 (API 호출 없음)
python scripts/import_nookipedia.py --from-cache
```

받은 원본은 `data/nookipedia_villagers.json` 으로 로컬 저장되며, 이후 오프라인에서도
`--from-cache` 로 재적재할 수 있습니다.

## 과제 제한요소 충족

- **테이블 3개 이상**: species, personality, villager (Entity 3) + favorite (Relationship 1) = 4개
- **3개 이상 테이블 LEFT JOIN**:
  - 주민 목록: villager + species + personality (+ favorite)
  - 주민 상세 / 즐겨찾기 목록: 4-table LEFT JOIN
- **Flet GUI + DuckDB 접근**: View → Service → Repository → DuckDB
- **데이터 삽입**: Nookipedia API 임포트 또는 내장 샘플
- **통계 시각화**: 성격별 도넛(PieChart) + 종족별 Top10(BarChart)
```
