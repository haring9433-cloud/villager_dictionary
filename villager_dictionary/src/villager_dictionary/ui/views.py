"""설계서 4장 UI Design - 4개 화면 빌더.

각 화면은 build_* 함수로 컨트롤을 만들고, 콜백으로 라우팅한다.
통계 화면은 flet-charts 의 PieChart(도넛) + BarChart 를 사용한다.
"""
import flet as ft
import flet_charts as fc

from . import theme as T


# ======================================================================
# 4.1 주민 목록 화면
# ======================================================================
def build_villager_list(state, services, on_open_detail, on_toggle_fav, on_filter_change):
    villager_svc, filter_svc, _, _ = services
    df = villager_svc.list_villagers(**state)

    search = ft.TextField(
        hint_text="주민 이름 검색...", value=state["keyword"],
        expand=True, height=46, content_padding=12, border_radius=10,
        on_submit=lambda e: on_filter_change(keyword=e.control.value),
    )
    sp_opts = [ft.DropdownOption(key="", text="종족 전체")] + \
              [ft.DropdownOption(key=s, text=s) for s in filter_svc.species_names()]
    pe_opts = [ft.DropdownOption(key="", text="성격 전체")] + \
              [ft.DropdownOption(key=p, text=p) for p in filter_svc.personality_names()]
    sp_dd = ft.Dropdown(options=sp_opts, value=state["species"], width=140,
                        on_select=lambda e: on_filter_change(species=e.control.value))
    pe_dd = ft.Dropdown(options=pe_opts, value=state["personality"], width=140,
                        on_select=lambda e: on_filter_change(personality=e.control.value))
    order_dd = ft.Dropdown(width=140, value=state["order_by"], options=[
        ft.DropdownOption(key="name_ko", text="이름순"),
        ft.DropdownOption(key="birthday_month", text="생일순"),
        ft.DropdownOption(key="species", text="종족순")],
        on_select=lambda e: on_filter_change(order_by=e.control.value))

    cards = [
        _villager_card(r, on_open_detail, on_toggle_fav)
        for _, r in df.iterrows()
    ]
    grid = ft.Row(wrap=True, spacing=12, run_spacing=12, controls=cards)

    return ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, spacing=12, controls=[
        ft.Row([search, sp_dd, pe_dd, order_dd], spacing=8),
        ft.Text(f"총 {len(df)}명의 주민", size=13, color=T.TEXT),
        grid,
    ])


def _villager_card(row, on_open_detail, on_toggle_fav):
    vid = int(row["id"])
    fav = bool(row["is_favorited"])
    star = ft.IconButton(
        icon=ft.Icons.STAR if fav else ft.Icons.STAR_BORDER,
        icon_color=T.STAR if fav else "#BBBBBB",
        tooltip="즐겨찾기", on_click=lambda e: on_toggle_fav(vid, fav),
    )
    return ft.Container(
        width=240, bgcolor=T.CARD, border_radius=14, padding=14, ink=True,
        on_click=lambda e: on_open_detail(vid),
        shadow=ft.BoxShadow(blur_radius=6, color="#00000014",
                            offset=ft.Offset(0, 2)),
        content=ft.Column(spacing=4, controls=[
            ft.Row([
                ft.Text(f"{row['name_ko']} ({row['name_en']})",
                        weight=ft.FontWeight.BOLD, size=15, color=T.TEXT,
                        expand=True, no_wrap=True),
                star,
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Text(f"{row['species']} · {row['personality']}", size=12, color=T.TEXT),
            ft.Text(f'"~{row["catchphrase"]}"', size=12, color=T.PURPLE, italic=True),
            ft.Text(f"생일: {T.birthday(row['birthday_month'], row['birthday_day'])}",
                    size=11, color=T.SUBTLE),
        ]),
    )


# ======================================================================
# 4.2 주민 상세 화면 (4-table LEFT JOIN)
# ======================================================================
def build_detail(v, on_back, on_toggle_fav, on_save_memo):
    fav = bool(v["is_favorited"])
    memo_field = ft.TextField(label="메모", value=v.get("favorite_memo") or "",
                              multiline=True, min_lines=2, max_lines=3,
                              hint_text="예: 다음에 내 섬에 초대할 친구")

    info = ft.Column(spacing=10, controls=[
        ft.Text(f"{v['name_ko']} ({v['name_en']})",
                size=26, weight=ft.FontWeight.BOLD, color=T.TEXT),
        ft.Row([
            _chip(v["personality"], T.STAR),
            _chip(v["species"], T.ACCENT),
            ft.Text(f"({v['gender']})", color=T.TEXT),
        ], spacing=8),
        ft.Divider(),
        _label("말투 (Catchphrase)"),
        ft.Text(f'"~{v["catchphrase"]}"', size=18, color=T.PURPLE,
                weight=ft.FontWeight.BOLD),
        _label("생일"),
        ft.Text(T.birthday(v["birthday_month"], v["birthday_day"]),
                size=16, weight=ft.FontWeight.BOLD, color=T.TEXT),
        _label("명대사 (Quote)"),
        ft.Text(f'"{v.get("quote") or ""}"', size=14, color=T.TEXT),
        _label("성격 설명"),
        ft.Text(v.get("personality_desc") or "", size=13, color=T.TEXT),
    ])

    image_box = ft.Container(
        width=320, height=420, bgcolor=T.PINK, border_radius=12,
        alignment=ft.Alignment.CENTER,
        content=ft.Column([
            ft.Image(src=v["image_url"], width=240, height=300,
                     fit=ft.BoxFit.CONTAIN, error_content=ft.Icon(
                         ft.Icons.PETS, size=80, color="#E48FA0"))
            if v.get("image_url") else ft.Icon(ft.Icons.PETS, size=80, color="#E48FA0"),
            ft.Text("(Nookipedia 이미지)", size=11, color="#888888"),
        ], alignment=ft.MainAxisAlignment.CENTER,
           horizontal_alignment=ft.CrossAxisAlignment.CENTER),
    )

    fav_box = ft.Container(
        bgcolor="#FFF9E6", border_radius=12, padding=14,
        content=ft.Column([
            ft.Text("★ 즐겨찾기", weight=ft.FontWeight.BOLD, color=T.ORANGE),
            ft.Row([
                ft.ElevatedButton(
                    "즐겨찾기 해제" if fav else "★ 즐겨찾기 추가",
                    bgcolor=T.STAR, color="white",
                    on_click=lambda e: on_toggle_fav(int(v["id"]), fav, memo_field.value),
                ),
                ft.OutlinedButton("메모 저장",
                    on_click=lambda e: on_save_memo(int(v["id"]), memo_field.value)),
            ], spacing=8),
            memo_field,
        ]),
    )

    return ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, spacing=14, controls=[
        ft.OutlinedButton("◀ 목록으로", on_click=lambda e: on_back()),
        ft.Row([image_box, ft.Container(info, expand=True, padding=10)],
               vertical_alignment=ft.CrossAxisAlignment.START),
        fav_box,
    ])


# ======================================================================
# 4.3 즐겨찾기 화면 (4-table LEFT JOIN)
# ======================================================================
def build_favorites(favorite_svc, on_remove):
    df = favorite_svc.list_favorites()
    header = ft.Container(
        bgcolor="#F5A623", border_radius=8, padding=14,
        content=ft.Text(f"★ 즐겨찾기한 주민 ({len(df)}명)",
                        color="white", weight=ft.FontWeight.BOLD, size=18),
    )
    if df.empty:
        return ft.Column([header, ft.Container(
            ft.Text("주민 목록 화면에서 ★ 버튼을 눌러 추가하세요.", color=T.SUBTLE),
            padding=40, alignment=ft.Alignment.CENTER)])

    cards = []
    for _, r in df.iterrows():
        vid = int(r["villager_id"])
        added = str(r["added_at"])[:16]
        cards.append(ft.Container(
            bgcolor=T.CARD, border_radius=10, padding=14,
            content=ft.Row([
                ft.Container(ft.Icon(ft.Icons.PETS, color="#E48FA0", size=40),
                             width=72, height=72, bgcolor=T.PINK,
                             border_radius=8, alignment=ft.Alignment.CENTER),
                ft.Column([
                    ft.Text(f"{r['name_ko']} ({r['name_en']})",
                            weight=ft.FontWeight.BOLD, size=16, color=T.TEXT),
                    ft.Text(f"{r['species']} · {r['personality']} · 생일 "
                            f"{T.birthday(r['birthday_month'], r['birthday_day'])}",
                            size=12, color=T.TEXT),
                    ft.Text(f'"~{r["catchphrase"]}"', size=12, color=T.PURPLE, italic=True),
                    ft.Text(f"메모: {r['memo'] or '-'}", size=12, color=T.TEXT),
                    ft.Text(f"등록: {added}", size=10, color="#AAAAAA"),
                ], expand=True, spacing=2),
                ft.ElevatedButton("즐겨찾기 해제", bgcolor=T.PINK, color=T.TEXT,
                                  on_click=lambda e, i=vid: on_remove(i)),
            ], vertical_alignment=ft.CrossAxisAlignment.START),
        ))
    return ft.Column([header, *cards], scroll=ft.ScrollMode.AUTO, expand=True, spacing=10)


# ======================================================================
# 4.4 통계 화면 - 실제 PieChart(도넛) + BarChart
# ======================================================================
def build_stats(stats_svc):
    per = stats_svc.by_personality()
    spc = stats_svc.by_species(10)
    summ = stats_svc.summary()
    total = int(per["cnt"].sum()) if len(per) else 0

    # --- (1) 성격별: 도넛 차트 ---
    sections = []
    legend = []
    for i, (name, cnt) in enumerate(zip(per["name"], per["cnt"])):
        color = T.CHART_PALETTE[i % len(T.CHART_PALETTE)]
        pct = (cnt / total * 100) if total else 0
        sections.append(fc.PieChartSection(
            value=float(cnt), color=color, radius=55,
            title=f"{int(cnt)}", title_style=ft.TextStyle(
                size=11, color="white", weight=ft.FontWeight.BOLD),
        ))
        legend.append(ft.Row([
            ft.Container(width=12, height=12, bgcolor=color, border_radius=3),
            ft.Text(f"{name} ({int(cnt)})", size=12, color=T.TEXT),
        ], spacing=6))

    donut = fc.PieChart(
        sections=sections, sections_space=2, center_space_radius=48,
        expand=True, height=240,
    )
    donut_stack = ft.Stack([
        ft.Container(donut, alignment=ft.Alignment.CENTER),
        ft.Container(ft.Column([
            ft.Text(str(total), size=22, weight=ft.FontWeight.BOLD, color=T.TEXT),
            ft.Text("명 총합", size=11, color=T.SUBTLE),
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=0,
           alignment=ft.MainAxisAlignment.CENTER),
           alignment=ft.Alignment.CENTER),
    ], height=240)

    personality_card = ft.Container(
        bgcolor=T.CARD, border_radius=12, padding=16, expand=True,
        content=ft.Column([
            ft.Text("성격별 주민 수 (8 categories)",
                    weight=ft.FontWeight.BOLD, color=T.TEXT, size=16),
            ft.Row([
                ft.Container(donut_stack, expand=True),
                ft.Column(legend, spacing=4),
            ]),
        ]),
    )

    # --- (2) 종족별 Top 10: 막대 차트 (큰 값부터 왼쪽) ---
    max_cnt = int(spc["cnt"].max()) if len(spc) else 1
    groups = []
    labels = []
    for i, (name, cnt) in enumerate(zip(spc["name"], spc["cnt"])):
        color = T.CHART_PALETTE[i % len(T.CHART_PALETTE)]
        groups.append(fc.BarChartGroup(x=i, rods=[
            fc.BarChartRod(from_y=0, to_y=float(cnt), width=22, color=color,
                           border_radius=4,
                           tooltip=fc.BarChartRodTooltip(text=f"{name}: {int(cnt)}")),
        ]))
        labels.append(fc.ChartAxisLabel(
            value=i, label=ft.Text(name, size=10, color=T.TEXT)))

    bar = fc.BarChart(
        groups=groups, expand=True, height=320,
        max_y=float(max_cnt + 2),
        left_axis=fc.ChartAxis(label_size=36),
        bottom_axis=fc.ChartAxis(labels=labels, label_size=32),
        horizontal_grid_lines=fc.ChartGridLines(
            interval=max(1, max_cnt // 4), color="#EEEEEE", width=1),
    )
    species_card = ft.Container(
        bgcolor=T.CARD, border_radius=12, padding=16, expand=True,
        content=ft.Column([
            ft.Text("종족별 주민 수 Top 10", weight=ft.FontWeight.BOLD,
                    color=T.TEXT, size=16),
            bar,
        ]),
    )

    # --- 요약 카드 ---
    def summary_card(title, value, sql):
        return ft.Container(bgcolor=T.CARD, border_radius=10, padding=14, expand=True,
            content=ft.Column([
                ft.Text(title, size=12, color=T.SUBTLE),
                ft.Text(value, size=24, weight=ft.FontWeight.BOLD, color=T.ORANGE),
                ft.Text(sql, size=10, color="#BBBBBB"),
            ], spacing=2))

    summary_row = ft.Row([
        summary_card("총 등록 주민", f"{summ['villagers']} 명", "COUNT(*) FROM villager"),
        summary_card("전체 종족 수", f"{summ['species']} 종", "COUNT(*) FROM species"),
        summary_card("내 즐겨찾기", f"{summ['favorites']} 명", "COUNT(*) FROM favorite"),
    ], spacing=12)

    return ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, spacing=16, controls=[
        summary_row,
        ft.Row([personality_card, species_card], spacing=16,
               vertical_alignment=ft.CrossAxisAlignment.START),
    ])


# ---- 작은 헬퍼 ----
def _chip(text, color):
    return ft.Container(ft.Text(text, color="white", size=12),
                        bgcolor=color, padding=ft.Padding(10, 6, 10, 6),
                        border_radius=14)


def _label(text):
    return ft.Text(text, size=12, color=T.SUBTLE)
