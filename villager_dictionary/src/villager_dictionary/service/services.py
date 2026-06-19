"""
services.py
설계서 2장 구성도의 Service 계층.
Flet View ↔ Service ↔ Repository ↔ DuckDB
"""
import pandas as pd
from ..repository.interfaces import (
    IVillagerRepository, ISpeciesRepository, IPersonalityRepository,
    IFavoriteRepository, IStatsRepository,
)


class VillagerService:
    def __init__(self, repo: IVillagerRepository):
        self.repo = repo

    def list_villagers(self, keyword="", species="", personality="",
                       order_by="name_ko") -> pd.DataFrame:
        return self.repo.find_all(keyword, species, personality, order_by)

    def get_villager(self, villager_id: int) -> dict | None:
        df = self.repo.find_detail(villager_id)
        if df.empty:
            return None
        return df.iloc[0].to_dict()


class FilterService:
    """필터 드롭다운에 쓰일 종족/성격 목록 제공."""
    def __init__(self, species_repo: ISpeciesRepository,
                 personality_repo: IPersonalityRepository):
        self.species_repo = species_repo
        self.personality_repo = personality_repo

    def species_names(self) -> list[str]:
        return self.species_repo.find_all()["name"].tolist()

    def personality_names(self) -> list[str]:
        return self.personality_repo.find_all()["name"].tolist()


class FavoriteService:
    def __init__(self, repo: IFavoriteRepository):
        self.repo = repo

    def add(self, villager_id: int, memo: str = "") -> int:
        if self.repo.is_favorited(villager_id):
            self.repo.update_memo(villager_id, memo)
            return -1
        return self.repo.add(villager_id, memo)

    def remove(self, villager_id: int) -> None:
        self.repo.remove(villager_id)

    def update_memo(self, villager_id: int, memo: str) -> None:
        self.repo.update_memo(villager_id, memo)

    def list_favorites(self) -> pd.DataFrame:
        return self.repo.find_all()

    def is_favorited(self, villager_id: int) -> bool:
        return self.repo.is_favorited(villager_id)


class StatsService:
    def __init__(self, repo: IStatsRepository):
        self.repo = repo

    def by_personality(self) -> pd.DataFrame:
        return self.repo.count_by_personality()

    def by_species(self, top=10) -> pd.DataFrame:
        return self.repo.count_by_species(top)

    def summary(self) -> dict:
        return self.repo.summary()
