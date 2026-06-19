"""
interfaces.py
설계서 8장 - DBMS에 독립적인 Repository 인터페이스 정의.
구현체(DuckDB)를 갈아끼울 수 있도록 추상 계층을 둔다.
"""
from abc import ABC, abstractmethod
import pandas as pd


class IVillagerRepository(ABC):
    @abstractmethod
    def find_all(self, keyword: str = "", species: str = "",
                 personality: str = "", order_by: str = "name_ko") -> pd.DataFrame:
        """주민 목록 조회. villager LEFT JOIN species LEFT JOIN personality (3-table)."""
        ...

    @abstractmethod
    def find_detail(self, villager_id: int) -> pd.DataFrame:
        """주민 상세 조회. villager + species + personality + favorite (4-table LEFT JOIN)."""
        ...


class ISpeciesRepository(ABC):
    @abstractmethod
    def find_all(self) -> pd.DataFrame: ...


class IPersonalityRepository(ABC):
    @abstractmethod
    def find_all(self) -> pd.DataFrame: ...


class IFavoriteRepository(ABC):
    @abstractmethod
    def add(self, villager_id: int, memo: str) -> int: ...

    @abstractmethod
    def remove(self, villager_id: int) -> None: ...

    @abstractmethod
    def update_memo(self, villager_id: int, memo: str) -> None: ...

    @abstractmethod
    def find_all(self) -> pd.DataFrame:
        """favorite LEFT JOIN villager LEFT JOIN species LEFT JOIN personality (4-table)."""
        ...

    @abstractmethod
    def is_favorited(self, villager_id: int) -> bool: ...


class IStatsRepository(ABC):
    @abstractmethod
    def count_by_personality(self) -> pd.DataFrame: ...

    @abstractmethod
    def count_by_species(self, top: int = 10) -> pd.DataFrame: ...

    @abstractmethod
    def summary(self) -> dict: ...
