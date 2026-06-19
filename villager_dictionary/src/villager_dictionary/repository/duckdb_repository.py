"""
duckdb_repository.py
설계서 7장 Sequence Diagram의 SQL을 그대로 구현한 DuckDB Repository.
3~4개 테이블 LEFT JOIN을 사용한다.
"""
import duckdb
import pandas as pd
from .interfaces import (
    IVillagerRepository, ISpeciesRepository, IPersonalityRepository,
    IFavoriteRepository, IStatsRepository,
)


class DuckDBVillagerRepository(IVillagerRepository):
    def __init__(self, con: duckdb.DuckDBPyConnection):
        self.con = con

    def find_all(self, keyword: str = "", species: str = "",
                 personality: str = "", order_by: str = "name_ko") -> pd.DataFrame:
        # 7.1 주민 목록 조회 (3-table LEFT JOIN)
        sql = """
            SELECT v.id, v.name_ko, v.name_en, v.catchphrase,
                   v.birthday_month, v.birthday_day, v.image_url,
                   s.name AS species,
                   p.name AS personality,
                   (f.id IS NOT NULL) AS is_favorited
            FROM villager v
            LEFT JOIN species     s ON v.species = s.name
            LEFT JOIN personality p ON v.personality = p.name
            LEFT JOIN favorite    f ON v.id = f.villager_id
            WHERE 1=1
        """
        params: list = []
        if keyword:
            sql += " AND v.name_ko LIKE ?"
            params.append(f"%{keyword}%")
        if species:
            sql += " AND v.species = ?"
            params.append(species)
        if personality:
            sql += " AND v.personality = ?"
            params.append(personality)

        order_col = order_by if order_by in ("name_ko", "birthday_month", "species") else "name_ko"
        sql += f" ORDER BY v.{order_col}"
        return self.con.execute(sql, params).df()

    def find_detail(self, villager_id: int) -> pd.DataFrame:
        # 7.2 주민 상세 조회 (4-table LEFT JOIN)
        sql = """
            SELECT v.id, v.name_ko, v.name_en,
                   v.gender, v.birthday_month, v.birthday_day,
                   v.catchphrase, v.quote, v.image_url,
                   s.name        AS species,
                   p.name        AS personality,
                   p.description AS personality_desc,
                   f.memo        AS favorite_memo,
                   f.added_at    AS favorite_added_at,
                   (f.id IS NOT NULL) AS is_favorited
            FROM villager v
            LEFT JOIN species     s ON v.species = s.name
            LEFT JOIN personality p ON v.personality = p.name
            LEFT JOIN favorite    f ON v.id = f.villager_id
            WHERE v.id = ?
        """
        return self.con.execute(sql, [villager_id]).df()


class DuckDBSpeciesRepository(ISpeciesRepository):
    def __init__(self, con: duckdb.DuckDBPyConnection):
        self.con = con

    def find_all(self) -> pd.DataFrame:
        return self.con.execute("SELECT name, name_en FROM species ORDER BY name").df()


class DuckDBPersonalityRepository(IPersonalityRepository):
    def __init__(self, con: duckdb.DuckDBPyConnection):
        self.con = con

    def find_all(self) -> pd.DataFrame:
        return self.con.execute(
            "SELECT name, name_en, gender, description FROM personality ORDER BY name"
        ).df()


class DuckDBFavoriteRepository(IFavoriteRepository):
    def __init__(self, con: duckdb.DuckDBPyConnection):
        self.con = con

    def add(self, villager_id: int, memo: str) -> int:
        # 7.3 즐겨찾기 등록
        self.con.execute(
            "INSERT INTO favorite (villager_id, memo) VALUES (?, ?)",
            [villager_id, memo],
        )
        row = self.con.execute(
            "SELECT id FROM favorite WHERE villager_id = ?", [villager_id]
        ).fetchone()
        return int(row[0])

    def remove(self, villager_id: int) -> None:
        self.con.execute("DELETE FROM favorite WHERE villager_id = ?", [villager_id])

    def update_memo(self, villager_id: int, memo: str) -> None:
        self.con.execute(
            "UPDATE favorite SET memo = ? WHERE villager_id = ?", [memo, villager_id]
        )

    def find_all(self) -> pd.DataFrame:
        # 7.4 즐겨찾기 목록 조회 (4-table LEFT JOIN)
        sql = """
            SELECT f.id, f.memo, f.added_at,
                   v.id AS villager_id, v.name_ko, v.name_en,
                   v.catchphrase, v.birthday_month, v.birthday_day, v.image_url,
                   s.name AS species,
                   p.name AS personality
            FROM favorite f
            LEFT JOIN villager    v ON f.villager_id = v.id
            LEFT JOIN species     s ON v.species = s.name
            LEFT JOIN personality p ON v.personality = p.name
            ORDER BY f.added_at DESC
        """
        return self.con.execute(sql).df()

    def is_favorited(self, villager_id: int) -> bool:
        row = self.con.execute(
            "SELECT 1 FROM favorite WHERE villager_id = ?", [villager_id]
        ).fetchone()
        return row is not None


class DuckDBStatsRepository(IStatsRepository):
    def __init__(self, con: duckdb.DuckDBPyConnection):
        self.con = con

    def count_by_personality(self) -> pd.DataFrame:
        # 7.5 성격별 주민 수 (2-table LEFT JOIN + GROUP BY)
        sql = """
            SELECT p.name, COUNT(v.id) AS cnt
            FROM personality p
            LEFT JOIN villager v ON p.name = v.personality
            GROUP BY p.name
            ORDER BY cnt DESC
        """
        return self.con.execute(sql).df()

    def count_by_species(self, top: int = 10) -> pd.DataFrame:
        # 7.5 종족별 주민 수 Top N (2-table LEFT JOIN + GROUP BY)
        sql = """
            SELECT s.name, COUNT(v.id) AS cnt
            FROM species s
            LEFT JOIN villager v ON s.name = v.species
            GROUP BY s.name
            ORDER BY cnt DESC
            LIMIT ?
        """
        return self.con.execute(sql, [top]).df()

    def summary(self) -> dict:
        villagers = self.con.execute("SELECT COUNT(*) FROM villager").fetchone()[0]
        species = self.con.execute("SELECT COUNT(*) FROM species").fetchone()[0]
        favorites = self.con.execute("SELECT COUNT(*) FROM favorite").fetchone()[0]
        return {"villagers": villagers, "species": species, "favorites": favorites}
