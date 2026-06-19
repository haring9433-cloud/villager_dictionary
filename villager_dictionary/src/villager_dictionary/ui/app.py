"""Flet 앱 셸 (설계서 4장). 좌측 NavigationRail + 우측 메인 영역."""
import flet as ft

from ..repository.db import get_connection
from ..repository.duckdb_repository import (
    DuckDBVillagerRepository, DuckDBSpeciesRepository,
    DuckDBPersonalityRepository, DuckDBFavoriteRepository,
    DuckDBStatsRepository,
)
from ..repository.importer import ensure_data
from ..service.services import (
    VillagerService, FilterService, FavoriteService, StatsService,
)
from . import theme as T
from . import views


def main(page: ft.Page):
    # --- DB / Service 초기화 ---
    con = get_connection()
    source = ensure_data(con)   # cache > sample 자동 선택

    villager_svc = VillagerService(DuckDBVillagerRepository(con))
    filter_svc   = FilterService(DuckDBSpeciesRepository(con),
                                 DuckDBPersonalityRepository(con))
    favorite_svc = FavoriteService(DuckDBFavoriteRepository(con))
    stats_svc    = StatsService(DuckDBStatsRepository(con))
    services = (villager_svc, filter_svc, favorite_svc, stats_svc)

    page.title = "Villager Dictionary - 모여봐요 동물의 숲 주민 사전"
    page.bgcolor = T.BG
    page.padding = 0
    page.theme = ft.Theme(font_family="Malgun Gothic")

    state = {"keyword": "", "species": "", "personality": "", "order_by": "name_ko"}
    main_area = ft.Container(expand=True, padding=20, bgcolor=T.BG)

    def snack(msg):
            sb = ft.SnackBar(ft.Text(msg))
            page.overlay.append(sb)
            sb.open = True
            page.update()
            
    # ---------------- 라우팅 ----------------
    def render_list():
        main_area.content = views.build_villager_list(
            state, services, show_detail, toggle_fav_from_list, change_filter)
        page.update()

    def change_filter(**kwargs):
        state.update(kwargs)
        render_list()

    def show_detail(vid):
        v = villager_svc.get_villager(vid)
        if v is None:
            main_area.content = ft.Text("주민을 찾을 수 없습니다 (404).")
            page.update()
            return
        main_area.content = views.build_detail(
            v, render_list, toggle_fav_in_detail, save_memo)
        page.update()

    def render_favorites():
        main_area.content = views.build_favorites(favorite_svc, remove_fav)
        page.update()

    def render_stats():
        main_area.content = views.build_stats(stats_svc)
        page.update()

    # ---------------- 콜백 ----------------
    def toggle_fav_from_list(vid, currently_fav):
        favorite_svc.remove(vid) if currently_fav else favorite_svc.add(vid, "")
        render_list()

    def toggle_fav_in_detail(vid, currently_fav, memo):
        favorite_svc.remove(vid) if currently_fav else favorite_svc.add(vid, memo or "")
        show_detail(vid)

    def save_memo(vid, memo):
        if favorite_svc.is_favorited(vid):
            favorite_svc.update_memo(vid, memo or "")
        else:
            favorite_svc.add(vid, memo or "")
        snack("메모를 저장했습니다.")
        show_detail(vid)

    def remove_fav(vid):
        favorite_svc.remove(vid)
        render_favorites()

    # ---------------- NavigationRail ----------------
    def on_nav(e):
        idx = e.control.selected_index
        (render_list, render_favorites, render_stats)[idx]()

    rail = ft.NavigationRail(
        selected_index=0, label_type=ft.NavigationRailLabelType.ALL,
        bgcolor=T.RAIL, min_width=110, on_change=on_nav,
        destinations=[
            ft.NavigationRailDestination(icon=ft.Icons.PETS, label="주민"),
            ft.NavigationRailDestination(icon=ft.Icons.STAR, label="즐겨찾기"),
            ft.NavigationRailDestination(icon=ft.Icons.BAR_CHART, label="통계"),
        ],
    )

    page.add(ft.Row([rail, ft.VerticalDivider(width=1), main_area],
                    expand=True, spacing=0))
    render_list()
    if source == "sample":
        snack("샘플 데이터로 실행 중입니다. 실제 데이터는 scripts/import_nookipedia.py 로 받으세요.")


def run():
    ft.run(main)
