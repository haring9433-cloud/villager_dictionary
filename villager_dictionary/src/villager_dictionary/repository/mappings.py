"""Nookipedia API(영문) → 한글 매핑 테이블.

API는 종족/성격을 영어로 반환하므로, 우리 스키마(한글 PK)에 맞게 변환한다.
"""

# 35 종족 (영문 → 한글)
SPECIES_KO = {
    "Alligator": "악어", "Anteater": "개미핥기", "Bear": "곰", "Bird": "새",
    "Bull": "황소", "Cat": "고양이", "Cow": "소", "Cub": "아기곰",
    "Chicken": "닭", "Cheetah": "치타", "Deer": "사슴", "Dog": "강아지",
    "Duck": "오리", "Eagle": "독수리", "Elephant": "코끼리", "Frog": "개구리",
    "Goat": "염소", "Gorilla": "고릴라", "Hamster": "햄스터", "Hippo": "하마",
    "Horse": "말", "Koala": "코알라", "Kangaroo": "캥거루", "Lion": "사자",
    "Monkey": "원숭이", "Mouse": "쥐", "Octopus": "문어", "Ostrich": "타조",
    "Penguin": "펭귄", "Pig": "돼지", "Rabbit": "토끼", "Rhinoceros": "코뿔소",
    "Sheep": "양", "Squirrel": "다람쥐", "Tiger": "호랑이", "Wolf": "늑대",
}

# 8 성격 (영문 → 한글) + 성별/설명
# API personality 값: Normal, Peppy, Snooty, Sisterly(=Uchi), Lazy, Jock, Cranky, Smug
PERSONALITY_KO = {
    "Normal":   ("보통",   "여", "차분하고 상냥하며 다른 주민들과 두루 잘 지낸다."),
    "Snooty":   ("언니",   "여", "도도하고 세련됐지만 친해지면 다정한 면을 보인다."),
    "Sisterly": ("누님",   "여", "털털하고 의리 있으며 플레이어를 잘 챙겨준다."),
    "Uchi":     ("누님",   "여", "털털하고 의리 있으며 플레이어를 잘 챙겨준다."),
    "Peppy":    ("우아",   "여", "꿈 많고 발랄하며 감정 표현이 풍부하다."),
    "Cranky":   ("무뚝뚝", "남", "퉁명스럽지만 속정이 깊고 한번 친해지면 든든하다."),
    "Lazy":     ("먹보",   "남", "느긋하고 먹는 것을 좋아하며 마음이 편안하다."),
    "Smug":     ("명랑",   "남", "자신감 넘치고 매너 있으며 멋을 중요시한다."),
    "Jock":     ("활발",   "남", "에너지가 넘치고 운동을 좋아하며 항상 긍정적이다."),
}

GENDER_KO = {"Male": "남", "Female": "여"}


def species_to_ko(name_en: str) -> str:
    return SPECIES_KO.get(name_en, name_en)


def personality_to_ko(name_en: str) -> str:
    info = PERSONALITY_KO.get(name_en)
    return info[0] if info else name_en
