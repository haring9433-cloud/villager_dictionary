"""동물의 숲 파스텔 테마 (설계서 9.2 미학)."""

BG     = "#FBF6EC"   # 베이지 배경
RAIL   = "#EFE6D4"   # 좌측 메뉴
CARD   = "#FFFFFF"
ACCENT = "#A8D08D"   # 연두
PINK   = "#F6C6D0"   # 연분홍
STAR   = "#F2C14E"   # 별(즐겨찾기)
ORANGE = "#E0892E"
PURPLE = "#9B5DE5"
TEXT   = "#5C5043"
SUBTLE = "#999999"

# 차트 8색 팔레트 (성격 8종)
CHART_PALETTE = [
    "#F2C14E", "#A8D08D", "#7EC8E3", "#C49BE0",
    "#F08C8C", "#B6A48C", "#5BC4A8", "#9B8CE0",
]

MONTHS = ["", "1월", "2월", "3월", "4월", "5월", "6월",
          "7월", "8월", "9월", "10월", "11월", "12월"]


def birthday(month, day) -> str:
    return f"{MONTHS[int(month)]} {int(day)}일"
