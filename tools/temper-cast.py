#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""기질 쌍 배역표(2026-12-03) — 사람마다 기질 쌍(base · second)을 정해 data/temper-cast.json 에 적는다.

    python -I -X utf8 tools/temper-cast.py build    규칙 → 손 고침(FIX) → data/temper-cast.json
    python -I -X utf8 tools/temper-cast.py check    낱말 · base ≠ second · 사람 빠짐/남음만 본다
    python -I -X utf8 tools/temper-cast.py stats    base · second · 쌍 분포

- 사람 열쇠 = 「<카드>_<세계>」(카드 = 도시 열쇠 또는 <도시>-<랜드마크>) — 그림 잠금 · 파일 이름(tools/image-claim.cjs)과 같다.
  우리 1안 · 2안은 같은 인물의 다른 설계(AGENTS.md 8절 「같은 인물의 다른 설계」)라 한 사람 한 쌍.
- 근거: 설계표 look.why 의 「… 사람」 글 · 인상(impression) · 표정(expr) · 하는 일 · 손에 든 것(hold), 카드 persona.
  규칙(낱말)이 먼저 고르고, 애매한 사람은 FIX 에 손으로 적었다(src 는 근거 글 한 토막).
- 기질 엔진은 포켓몬 공방에서 짓는 중 — 다 되면 이 표를 읽게 옮긴다.
"""
import json, os, re, sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DESIGN = os.path.join(ROOT, 'data', 'city-design.json')
OUT = os.path.join(ROOT, 'data', 'temper-cast.json')

BASE = {'shy': '수줍음', 'bold': '대담', 'calm': '침착', 'cheerful': '명랑', 'haughty': '도도', 'gentle': '다정',
        'mischievous': '장난', 'curious': '호기심', 'drowsy': '나른', 'fiery': '다혈질', 'aloof': '시크', 'earnest': '성실'}
SECOND = {'glutton': '먹보', 'elegant': '우아', 'defiant': '맞받아침', 'sulky': '삐침', 'nimble': '날렵', 'wary': '경계',
          'bravado': '허세', 'frugal': '절제', 'charming': '애교', 'tenacious': '집념', 'clumsy': '덜렁', 'tidy': '깔끔',
          'collector': '수집욕', 'timid': '겁', 'caring': '보살핌'}

# ── 규칙 1: base — 「… 사람」 글의 낱말(먼저 나온 것), 없으면 인상 · 표정 ──
BASE_KW = [
    ('shy', r'수줍'),
    ('mischievous', r'장난|짓궂|여우|새침'),
    ('curious', r'호기심|궁금'),
    ('drowsy', r'나른|졸린|느긋|퇴폐|물린|느리'),
    ('fiery', r'사나|맹렬|거칠|매서|불꽃처럼'),
    ('haughty', r'도도|콧대|위엄|자부'),
    ('gentle', r'다정|푸근|포근|상냥|따뜻|순한|부드러운'),
    ('cheerful', r'밝|명랑|활달|생기|발랄|쾌활|붙임성|또랑'),
    ('bold', r'당당|당찬|당돌|대담|겁 없|거침없|도발|자신만만|씩씩|홀리'),
    ('aloof', r'차갑|서늘|쿨|차고|무심|무뚝뚝|말수 적|속을 알 수 없|속을 읽을 수 없|신비|시크|냉미녀'),
    ('earnest', r'꼼꼼|야무|성실|부지런|묵묵|꿋꿋|정확|깐깐|듬직|든든|믿음직|흔들림 없|집중'),
    ('calm', r'차분|고요|침착|단아|우아|단정'),
]
IMP_BASE = {'elegant': 'calm', 'mischievous': 'mischievous', 'mysterious': 'aloof', 'dreamy': 'drowsy', 'fierce': 'fiery',
            'confident': 'bold', 'sassy': 'bold', 'sharp': 'earnest', 'mature': 'calm', 'cool': 'aloof', 'coquettish': 'mischievous',
            'haughty': 'haughty', 'seductive': 'bold', 'stoic': 'earnest', 'icy': 'aloof', 'cheerful': 'cheerful', 'wistful': 'shy',
            'provocative': 'bold', 'languid': 'drowsy', 'regal': 'haughty', 'soft': 'gentle', 'glamorous': 'haughty',
            'decadent': 'drowsy', 'femme_fatale': 'aloof', 'melancholic': 'shy', 'boyish': 'bold', 'shy': 'shy',
            'innocent': 'gentle', 'cute': 'cheerful'}

# ── 규칙 2: second — 하는 일 · 손에 든 것 · 「… 사람」 글 ──
SECOND_KW = [
    ('glutton', r'쌀국수|스트룹와플|셰이브 아이스|오코노미야키|과일|야식|noodle|stroopwafel|shave ice|milk tea'),
    ('nimble', r'날렵|재빠른|날랜|손 빠른|손이 빠른|빠른|배달|곡예|줄타기|비행사|라이더|달리는|달려|스케이트|서핑|등반|rescue'),
    ('wary', r'파수|순찰|경계|수비|감시|문지기|열쇠지기|관제|spear|lance|shield'),
    ('bravado', r'허세|단장|챔피언|쇼우먼|무패|레뷰|우쭐|뽐내|여유만만'),
    ('charming', r'애교|붙임성|승무원|맞이|맞는|손님'),
    ('tenacious', r'끈질|끈기|꿋꿋|끝까지|굽힘 없|버틴|물러서지'),
    ('tidy', r'단정|반듯|정돈|꼼꼼|정확|깐깐'),
    ('collector', r'큐레이터|보관|수집|표본|박물관|기억|감정|골동품|specimen'),
    ('caring', r'돌보|치유|구조|정원|숲지기|보살'),
    ('elegant', r'무희|발레|왈츠|프리마|가희|부채|궁정|의전|귀부인|우아|fan'),
    ('timid', r'겁'),
]

# ── 손 고침: 규칙이 틀리거나 근거가 하는 일 · persona 에 있는 사람(사람마다 다시 읽고 적음) ──
# 한 줄 = 「<사람> <base> <second> | <근거 글 토막>」. 294명 모두 읽고 적었다 — 규칙과 같으면 그대로, 다르면 고쳤다.
FIX_TABLE = """
seoul_fantasy haughty elegant | 왕도의 여왕 — 단정하고 위엄 있게
seoul_steampunk curious bold | 비행선 항해사 — 망원경 · 자신 있는 표정
seoul_cyberpunk aloof defiant | 네온 골목의 밤 사람 — 날 선
seoul-haechi_fantasy fiery tenacious | 한 번 지키기로 한 것은 끝까지 지킨다
seoul-haechi_steampunk calm caring | 태엽 해치를 돌보는 수호수지기
seoul-haechi_cyberpunk gentle wary | 도시를 지키는 AI … 부드럽고 차분한 사람
seoul-gyeongbokgung_fantasy gentle elegant | 달빛 궁궐에서 춤추는 궁중 무희
seoul-gyeongbokgung_steampunk bold charming | 가스등 궁궐 연회의 안주인 — 화려한 사람
seoul-gyeongbokgung_cyberpunk shy collector | 마지막 궁궐 관리자 — 쓸쓸한 사람
seoul-namsantower_fantasy mischievous fiery | 불꽃처럼 가볍고 활달한 사람
seoul-namsantower_steampunk earnest tenacious | 한 번 받은 신호는 끝까지 이어 주는 사람
seoul-namsantower_cyberpunk cheerful nimble | 시원하게 쓸어 올린 활동적인 사람
seoul-hangangbridge_fantasy gentle caring | 나무다리의 수호자 — 푸근한 사람
seoul-hangangbridge_steampunk cheerful clumsy | 밝고 둥글둥글한 사람
seoul-hangangbridge_cyberpunk aloof tidy | 궤도 관제사 — 시크한 인상
seoul-citywall_fantasy earnest wary | 성곽 순찰 기사 — 묵직하고 곧은 사람
seoul-citywall_steampunk calm tidy | 가스등 문지기 — 키 크고 차분한 사람
seoul-citywall_cyberpunk shy caring | 빛의 방어막 관리자 — 수줍은 인상
seoul-changdeokgung_fantasy drowsy elegant | 나른하고 생각에 잠긴 사람
seoul-changdeokgung_steampunk curious collector | 식물학자 — 호기심 많고 귀여운 사람
seoul-changdeokgung_cyberpunk gentle caring | 생태 조율사 — 맑고 순한 사람
seoul-cheonggyecheon_fantasy shy gentle | 물처럼 부드럽고 아련한 사람
seoul-cheonggyecheon_steampunk earnest curious | 숙녀 발명가 — 작고 야무진 사람
seoul-cheonggyecheon_cyberpunk bold bravado | 화려하게 무대를 이끄는 사람
seoul-bukchon_fantasy calm elegant | 귀족 댁 아가씨 — 단아하고 차분한 사람
seoul-bukchon_steampunk mischievous nimble | 기와지붕 위를 나는 골목 전령 — 가볍고 장난기 있는 사람
seoul-bukchon_cyberpunk aloof collector | 옛 골목의 기억 보관인 — 말수 적은 사람
tokyo_fantasy gentle earnest | 벚꽃 문을 지키는 무녀 기사 — 곧고 가는 사람
tokyo_steampunk cheerful charming | 가스등 점등원 — 작고 동그란 사람
tokyo_cyberpunk shy elegant | 사나운 인상대신 아련한 느낌
tokyo-tokyostation_fantasy bold earnest | 전령관 — 당당한 사람 · 시간에 정확하다
tokyo-tokyostation_steampunk calm tidy | 여역장 — 풍만하고 성숙한 사람 · 시간에 정확하다
tokyo-tokyostation_cyberpunk aloof nimble | 시간 관제사 — 탄탄하고 날렵한 사람
tokyo-rainbowbridge_fantasy calm wary | 빛의 다리를 지키는 수호 기사
tokyo-rainbowbridge_steampunk cheerful nimble | 줄타기 정비사 — 활달한 사람
tokyo-rainbowbridge_cyberpunk bold caring | 만 위 다리를 지키는 구조대원
tokyo-uenopark_fantasy gentle drowsy | 배움과 꽃놀이를 함께 즐기는 느긋하고 다정한 사람
tokyo-uenopark_steampunk curious collector | 자연과학 박물관의 학예사 — 생각 많은 사람
tokyo-uenopark_cyberpunk shy caring | 벚나무의 기억을 보관하는 숲 관리자
beijing_fantasy calm elegant | 제사 공주 — 길고 고요하게 선 사람
beijing_steampunk cheerful earnest | 시보 북지기 — 동그랗고 생기 있는 사람
beijing_cyberpunk drowsy wary | 봉화 관제사 — 나른하게 퇴폐적인 인상
beijing-forbiddencity_fantasy haughty wary | 엄격한 격식 … 문을 쉽게 열지 않는다
beijing-forbiddencity_steampunk earnest caring | 시계를 돌보는 젊은 시계 장인 — 작고 부지런한 사람
beijing-forbiddencity_cyberpunk calm collector | 오백 년 보물의 금을 메우는 차분한 사람
beijing-summerpalace_fantasy drowsy gentle | 물안개처럼 부드러운 사람 · 느긋하고 다정
beijing-summerpalace_steampunk drowsy charming | 찻집 안주인 — 화려하고 느긋한 사람
beijing-summerpalace_cyberpunk cheerful caring | 물길 관리자 — 밝고 단단한 사람
beijing-greatwall_fantasy earnest tenacious | 굳세고 묵묵한 사람 · 물러서지 않는다
beijing-greatwall_steampunk bold nimble | 산악 철도의 기관사 — 시원하고 씩씩한 사람
beijing-greatwall_cyberpunk calm tenacious | 바람을 오래 맞아 온 차분한 사람
paris_fantasy gentle elegant | 빛 공주 — 길고 우아하게 흐르는 사람
paris_steampunk cheerful mischievous | 작고 풍만하고 생기 있는 사람 · 장난스러운 인상
paris_cyberpunk bold tenacious | 강물에 흔들려도 가라앉지 않는다
paris-eiffeltower_fantasy aloof defiant | 흉물이라는 손가락질을 견디고
paris-eiffeltower_steampunk mischievous nimble | 점등원 — 작고 재빠른 사람
paris-eiffeltower_cyberpunk bold tidy | 시보 송신관 — 곧고 매끈하게 빛나는 사람
paris-louvre_fantasy haughty wary | 궁전을 지키는 여기사 — 단단하면서 기품 있는 사람
paris-louvre_steampunk curious collector | 큐레이터 — 차분하고 눈이 밝은 사람
paris-louvre_cyberpunk calm tidy | 보존관 — 맑고 조용히 빛나는 사람
paris-opera_fantasy haughty elegant | 프리마 돈나 — 풍성하고 화려한 사람
paris-opera_steampunk calm earnest | 무대 기계 감독 — 손이 크고 침착한 사람
paris-opera_cyberpunk gentle nimble | 프리마 발레리나 — 가볍고 부드럽게 빛나는 사람
london_fantasy haughty tidy | 시간 여군주 — 길고 위엄 있게 선 사람
london_steampunk cheerful charming | 다리의 신호수 — 작고 동글동글하고 생기 있는 사람
london_cyberpunk aloof wary | 열쇠지기 — 탄탄하고 서늘한 사람
london-bigben_fantasy calm earnest | 늘 제시간이고, 그 시간을 지키는 일을 자랑으로 여긴다
london-bigben_steampunk earnest nimble | 시계 조율사 — 작고 야무지고 손이 빠른 사람
london-bigben_cyberpunk drowsy collector | 유산 복원가 — 길고 부드러운 사람
london-towerbridge_fantasy earnest tenacious | 비켜 줄 줄 알면서도 물러서지 않는다
london-towerbridge_steampunk bold nimble | 비행사 — 작고 날렵하고 겁 없는 사람
london-towerbridge_cyberpunk shy curious | 다리의 음향 조각가 — 가늘고 아련한 사람
london-buckingham_fantasy gentle elegant | 궁정 의전 귀부인 — 화사하고 다정한 사람
london-buckingham_steampunk bold tidy | 마차 기관사 — 키 있고 늠름한 사람
london-buckingham_cyberpunk gentle caring | 정원 숲지기 — 맑고 부드러운 사람
rome_fantasy haughty drowsy | 당당하고 느긋하며 분수 곁에서 해를 즐긴다
rome_steampunk mischievous charming | 분수 기관사 아가씨 — 작고 동그랗고
rome_cyberpunk drowsy elegant | 길잡이 — 느긋하고 매끈한 곡선의 사람
rome-colosseum_fantasy bold bravado | 무패 여검투사 챔피언
rome-colosseum_steampunk haughty bravado | 투기장 저녁 공연의 단장 — 매끈하고 화려한 무대의 사람
rome-colosseum_cyberpunk calm tidy | 빛의 관리자 — 길고 고요한 선의 사람
rome-spanishsteps_fantasy cheerful shy | 밝고 사랑스러운 봄의 사람 · 수줍은 인상
rome-spanishsteps_steampunk gentle caring | 꽃 장수 — 작고 다정한 사람
rome-spanishsteps_cyberpunk bold charming | 밤 시사회의 진행자 — 날렵하고 세련된 무대의 사람
rome-navona_fantasy mischievous bravado | 가면극의 주연 여배우 — 연극적이고 장난기 있는 사람
rome-navona_steampunk haughty bold | 증기선 선장 — 당당하고 시원한 사람
rome-navona_cyberpunk fiery nimble | 빛 트랙의 경주 선수 — 빠르고 날 선 사람
newyork_fantasy haughty calm | 항구의 빛을 다스리는 여군주 — 위로 길게 솟는 사람
newyork_steampunk gentle charming | 가스등 아가씨 — 둥글고 포근한 사람
newyork_cyberpunk bold nimble | 착륙 유도원 — 날렵하고 탄탄한 사람
newyork-liberty_fantasy bold caring | 횃불을 높이 든 단단하고 너그러운 사람
newyork-liberty_steampunk earnest nimble | 구리 장인 — 손이 바쁘고 눈이 밝은 사람
newyork-liberty_cyberpunk earnest tidy | 보존 기술자 — 조용하고 꼼꼼한 사람
newyork-centralpark_fantasy shy caring | 숲 정원을 돌보는 숲지기 — 둥글고 다정한 사람
newyork-centralpark_steampunk cheerful nimble | 스케이트 선생 — 화사한 사람
newyork-centralpark_cyberpunk aloof calm | 기상관 — 서늘하고 차분한 사람
newyork-grandcentral_fantasy aloof collector | 수많은 발걸음을 다 기억하는 · 신비롭고 우아한 사람
newyork-grandcentral_steampunk haughty bravado | 역장 — 작지만 당당한 사람
newyork-grandcentral_cyberpunk cheerful charming | 승무원 — 작고 상냥한 사람
istanbul_fantasy bold elegant | 튤립 궁정의 등불 공주 — 풍만하고 화려한 사람
istanbul_steampunk bold curious | 비행사 — 탄탄하고 날렵한 사람 · 바람개비
istanbul_cyberpunk aloof wary | 건너는 길을 지키는 횡단 관제사 — 길고 고요한 사람
istanbul-cistern_fantasy shy collector | 잊혔다 다시 찾아진 것을 조용히 지킨다 · 쓸쓸한 사람
istanbul-cistern_steampunk earnest tenacious | 물길 기사 — 날 선 인상에 일에 집중한 얼굴
istanbul-cistern_cyberpunk calm collector | 빛의 전당 큐레이터 — 작고 풍만하며 반듯한 사람
istanbul-grandbazaar_fantasy cheerful collector | 보석 상인 — 입을 다문 채 눈까지 웃는 얼굴
istanbul-grandbazaar_steampunk bold defiant | 경매사 — 말솜씨 좋은 사람
istanbul-grandbazaar_cyberpunk drowsy collector | 보석 감정사 — 느긋한 사람
istanbul-dolmabahce_fantasy haughty elegant | 의전장 — 도도한 인상에 자부의 미소
istanbul-dolmabahce_steampunk shy curious | 가스등 기사 — 수줍은 인상에 궁금한 듯한 얼굴
istanbul-dolmabahce_cyberpunk calm tidy | 외교 의전 통역사 — 성숙한 인상에 차분한 얼굴
cairo_fantasy haughty earnest | 물때 수호자 — 힘 있고 당당한 사람
cairo_steampunk gentle earnest | 등불 장인 — 다정하고 손이 야무진 사람
cairo_cyberpunk aloof curious | 별빛 측량사 — 길고 서늘한 사람
cairo-pyramids_fantasy earnest wary | 흰 돌 수호 기사 — 곧고 흔들림 없는 사람
cairo-pyramids_steampunk calm nimble | 바지선 기관장 — 손이 빠르고 듬직한 사람
cairo-pyramids_cyberpunk aloof tidy | 보존 기술자 — 조용하고 꼼꼼한 사람
cairo-sphinx_fantasy drowsy tenacious | 파수 무희 — 느긋하고 끈질긴 사람
cairo-sphinx_steampunk earnest nimble | 증기 모래 펌프 기관사 — 끈기 있고 날렵한 사람
cairo-sphinx_cyberpunk gentle tidy | 색 복원가 — 다정하고 섬세한 사람
cairo-cairotower_fantasy drowsy curious | 다정하고 꿈꾸는 사람 · 느긋하게 모두를 둘러보는
cairo-cairotower_steampunk mischievous elegant | 식물학자 — 재치 있고 멋을 아는 사람
cairo-cairotower_cyberpunk bold bravado | 빛 연출가 — 무대 위에서 빛나는 당찬 사람
rio_fantasy cheerful charming | 해넘이 전령 — 화려하고 따뜻한 사람 · 축제에서 숨을 쉰다
rio_steampunk bold mischievous | 곤돌라 조종사 — 씩씩하고 장난기 있는 사람
rio_cyberpunk fiery bravado | 바테리아 지휘자 — 날카롭고 당당한 사람 · 밝고 뜨거우며
rio-sugarloaf_fantasy haughty wary | 파수 기사 — 오르는 이에게만 꼭대기를 내준다
rio-sugarloaf_steampunk aloof tenacious | 등반가 — 줄을 타고 벽을 오르는 사람
rio-sugarloaf_cyberpunk calm wary | 보전 구역 관리자 — 고요하고 단정한 사람
rio-copacabana_fantasy cheerful elegant | 불꽃 축제의 여왕 — 길고 우아한 사람
rio-copacabana_steampunk calm caring | 바다 구조대장 — 차분하고 든든한 사람
rio-copacabana_cyberpunk fiery nimble | 풋발리 챔피언 — 작고 빠른 사람
rio-lapaarches_fantasy shy gentle | 물길의 마법사 — 수줍은 인상에 다정한 표정
rio-lapaarches_steampunk earnest elegant | 전차의 차장 — 날렵하고 맵시 있는 사람
rio-lapaarches_cyberpunk drowsy elegant | 밤 가수 — 느긋하고 깊은 사람
busan_fantasy bold bravado | 불꽃 마법사 — 화려하고 여유 있는 사람 · 거침없으며
busan_steampunk cheerful charming | 증기 전차의 차장 — 밝고 붙임성 있는 사람
busan_cyberpunk calm tidy | 크레인 지휘자 — 차분하고 손이 정확한 사람
busan-gwanganbridge_fantasy calm elegant | 바다 바람의 음유시인 — 길고 고요한 사람
busan-gwanganbridge_steampunk bold nimble | 등불지기 — 탑을 오르내리는 탄탄한 사람
busan-gwanganbridge_cyberpunk aloof tidy | 조명 작곡가 — 가늘고 서늘하게 정돈된 사람
busan-gamcheon_fantasy gentle mischievous | 손재주 좋고 다정하며 골목마다 이야기를 숨겨 둔 사람
busan-gamcheon_steampunk curious tidy | 골목 지도 제작자 — 차분히 걷고 살피는 사람
busan-gamcheon_cyberpunk drowsy caring | 공중 정원을 돌보는 정원사 — 부드럽고 느긋한 사람
busan-taejongdae_fantasy aloof wary | 순찰 궁수 — 서늘한 인상에 결연한 표정
busan-taejongdae_steampunk calm tenacious | 등대지기 — 바닷바람에 단련된 고요한 사람
busan-taejongdae_cyberpunk bold caring | 구조대원 — 거친 바다로 뛰어드는 날렵한 사람
bangkok_fantasy calm caring | 등불 물길지기 — 우아하고 고요한 사람
bangkok_steampunk cheerful bold | 증기 툭툭 기관사 — 씩씩하고 밝은 사람
bangkok_cyberpunk aloof nimble | 긴 꼬리 배 조종사 — 차갑고 당당한 사람
bangkok-lumphini_fantasy gentle drowsy | 정원 수호자 · 느긋하고 다정한 쉼터 같은 사람
bangkok-lumphini_steampunk shy tidy | 시계탑 태엽지기 — 작고 수줍은 사람
bangkok-lumphini_cyberpunk cheerful nimble | 새벽 러닝 페이스메이커 — 가볍게 달리는 사람
bangkok-chatuchak_fantasy mischievous defiant | 정원 마녀 상인 — 장난기 있는 사람 · 흥정을 즐기는
bangkok-chatuchak_steampunk haughty collector | 골동품 감정사 — 도도하고 화려한 사람
bangkok-chatuchak_cyberpunk bold frugal | 옛 옷을 빛 실로 고쳐 새로 짓는 — 도발적인 사람
bangkok-democracymonument_fantasy aloof wary | 문서함을 지키는 날개 전령 — 곧고 높이 선 신비로운 사람
bangkok-democracymonument_steampunk bold bravado | 교차로 신호 지휘수 — 작고 당찬 사람
bangkok-democracymonument_cyberpunk shy tidy | 기념탑 빛 복원가 — 가늘고 아련한 사람
barcelona_fantasy calm collector | 깨진 조각을 모아 반짝이는 하나로 쌓는 · 우아하고 고요한 사람
barcelona_steampunk haughty drowsy | 분수 빛 기관사 — 화려하고 여유로운 사람
barcelona_cyberpunk fiery tenacious | 그랄라 신호수 — 사납고 단단한 사람
barcelona-palaumusica_fantasy drowsy calm | 첫째 목소리 — 꿈꾸는 인상에 고요한 얼굴
barcelona-palaumusica_steampunk shy earnest | 오르간 조율사 — 파이프 뒤에 숨어 소리만 내보내는 사람
barcelona-palaumusica_cyberpunk aloof earnest | 소리 · 빛 지휘자 — 차갑고 곧은 사람
barcelona-boqueria_fantasy bold charming | 노래하듯 손님을 부르는 — 거침없고 당찬 사람
barcelona-boqueria_steampunk mischievous charming | 향신료 저울지기 — 애교 있고 셈이 빠른 사람
barcelona-boqueria_cyberpunk mischievous glutton | 가장 싱싱한 것을 먼저 알아보는 · 장난기 많고 날랜 사람
barcelona-arctriomf_fantasy bold tidy | 월계관을 건네는 전령 — 당당하고 반듯한 사람
barcelona-arctriomf_steampunk haughty charming | 시상 진행자 — 시선을 끄는 관능적인 사람
barcelona-arctriomf_cyberpunk calm charming | 맞이 안내자 — 침착하고 시원한 사람
sydney_fantasy gentle elegant | 돛 궁전의 가희 — 우아하고 따뜻한 사람
sydney_steampunk earnest bold | 리벳 장인 — 씩씩하고 시원한 사람
sydney_cyberpunk earnest caring | 새벽 순찰 구조대장 — 날카롭고 굳센 사람
sydney-therocks_fantasy bold defiant | 고집 세고 정이 많으며 · 시원시원하고 당찬 사람
sydney-therocks_steampunk aloof glutton | 차 · 양모 · 향신료를 맛보고 값을 매기는 — 위험할 만큼 침착한 사람
sydney-therocks_cyberpunk gentle collector | 기억 보존가 — 아련하고 다정한 사람
sydney-botanicgarden_fantasy drowsy collector | 씨앗지기 — 꿈꾸듯 고요한 사람 · 씨앗 하나도 기록해 둔다
sydney-botanicgarden_steampunk curious mischievous | 장난기 어린 눈의 호기심 많은 사람
sydney-botanicgarden_cyberpunk drowsy caring | 생명 정원의 관리자 — 느리고 관능적인 사람
sydney-fortdenison_fantasy aloof tenacious | 홀로 섬 탑의 등불을 지키는 — 차갑고 꼿꼿한 사람
sydney-fortdenison_steampunk haughty tidy | 시보포 포수 — 자부심 높고 콧대 센 사람
sydney-fortdenison_cyberpunk aloof wary | 물때 파수꾼 — 속을 알 수 없이 고요한 사람
mexicocity_fantasy haughty gentle | 꽃배 여왕 — 위엄 있고 따뜻한 사람
mexicocity_steampunk calm tidy | 유리 막 기관사 — 우아하고 손이 정확한 사람
mexicocity_cyberpunk cheerful nimble | 하늘 배달부 — 밝고 장난기 있는 사람
mexicocity-chapultepec_fantasy drowsy gentle | 정원 마법사 — 생각에 잠기는 부드러운 사람
mexicocity-chapultepec_steampunk aloof curious | 별 · 날씨 관측사 — 밤하늘을 읽는 속을 알 수 없는 사람
mexicocity-chapultepec_cyberpunk shy collector | 기억 보관소의 큐레이터 — 아련한 사람
mexicocity-zocalo_fantasy bold charming | 음유 전령 — 당차고 말솜씨 좋은 사람
mexicocity-zocalo_steampunk mischievous sulky | 빙상 곡예사 — 새침하고 장난스러운 사람
mexicocity-zocalo_cyberpunk haughty charming | 빛의 무대의 가수 — 군중을 한눈에 홀리는 사람
mexicocity-postalpalace_fantasy haughty collector | 우편 총관 — 왕도의 모든 소식을 쥔 도도한 사람
mexicocity-postalpalace_steampunk earnest bold | 우편 분류 담당관 — 도시의 편지를 다 맡는 당당한 사람
mexicocity-postalpalace_cyberpunk aloof collector | 종이 편지를 끝까지 지키는 차가운 사람
daejeon_fantasy gentle calm | 비를 부르는 마법사 — 고요하고 다정한 사람
daejeon_steampunk calm tidy | 차분하고 꼼꼼한 철도 차장
daejeon_cyberpunk earnest caring | 인공 태양을 돌보는 — 차분하고 정확한 사람
daejeon-hanbittower_fantasy curious elegant | 별을 읽는 이 — 생각에 잠기는 우아한 사람 · 호기심 많고 밝다
daejeon-hanbittower_steampunk cheerful charming | 박람회의 안주인이자 길잡이 — 손님을 이끄는 사람
daejeon-hanbittower_cyberpunk cheerful mischievous | 빛의 연출가 — 밝고 장난스러운 사람
daejeon-yuseongspa_fantasy gentle caring | 따뜻한 샘의 치유자 — 맑고 다정한 사람
daejeon-yuseongspa_steampunk earnest calm | 온천장 기관사 — 손이 야무지고 침착한 사람
daejeon-yuseongspa_cyberpunk drowsy caring | 온천 치유사 — 느긋하고 나른한 사람
daejeon-daecheonglake_fantasy shy collector | 물에 잠긴 마을들의 노래를 부르는 — 조용하고 쓸쓸한 사람
daejeon-daecheonglake_steampunk aloof tenacious | 둑지기 — 말수 적고 꿋꿋한 사람
daejeon-daecheonglake_cyberpunk cheerful nimble | 물길 순찰 라이더 — 발랄하고 장난기 있는 사람
venice_fantasy aloof mischievous | 가면장 — 속을 알 수 없는 신비로운 사람
venice_steampunk shy mischievous | 가면 뒤에서 웃고
venice_cyberpunk haughty tenacious | 고물 위에 꼿꼿이 선 도도한 사람 · 노를 저어 나아가는
prague_fantasy haughty charming | 크리스털 마도사 — 화려하고 매혹적인 사람
prague_steampunk curious shy | 시계지기 — 수줍고 호기심 많은 사람
prague_cyberpunk mischievous aloof | 줄인형사 — 신비롭고 속을 알 수 없는 사람 · 득의한 표정
dubai_fantasy drowsy collector | 진주 감정사 — 화려하고 느긋한 사람
dubai_steampunk fiery bravado | 증기 나룻배 선장 — 거침없고 당찬 사람
dubai_cyberpunk drowsy aloof | 화려함에 지친 듯 나른하고 차가운 사람
hongkong_fantasy drowsy elegant | 침향 조향사 — 나른하고 느긋한
hongkong_steampunk bold tenacious | 대나무 비계 장인 — 겁 없고 다부진 사람
hongkong_cyberpunk bold bravado | 빛 돛 정크선 선장 — 도발적이고 여유만만한 사람
sanfrancisco_fantasy shy wary | 안개 나팔 지기 — 고요하고 쓸쓸한 아름다움의 사람
sanfrancisco_steampunk bold nimble | 케이블카 그립 조종사 — 당차고 손 빠른 사람
sanfrancisco_cyberpunk curious drowsy | 빛 벽화가 — 몽환적이고 호기심 많은 사람
vienna_fantasy mischievous elegant | 부채 너머로 곁눈질하는 새침하고 장난스러운 사람
vienna_steampunk mischievous charming | 손님을 객차로 부르는 여우 같고 장난스러운 사람
vienna_cyberpunk drowsy caring | 말없이 찬물을 다시 갖다 주는, 느긋하고 나른한 사람
edinburgh_fantasy fiery bold | 불지기 — 맹렬하고 당당한 사람
edinburgh_steampunk mischievous curious | 렌즈지기 — 장난기 많고 호기심 어린 사람
edinburgh_cyberpunk bold mischievous | 빛 백파이프 연주자 — 도발적이고 장난스러운 사람
kyoto_fantasy mischievous gentle | 염색 마녀 — 곁눈으로 웃으며 · 말씨는 부드럽고
kyoto_steampunk curious elegant | 새것은 먼저 들인다 · 우아하고 세련된 인상
kyoto_cyberpunk haughty tidy | 빛 직조공 — 손끝의 솜씨는 깐깐하다
capetown_fantasy drowsy calm | 구름처럼 나른하고 고요한 아름다움의 사람
capetown_steampunk cheerful tidy | 시보구 지기 — 정확한 순간에 놓는, 또랑또랑한 사람
capetown_cyberpunk fiery wary | 빛 깃발로 사람들을 물가로 부르는 — 사납고 단단한 사람
moscow_fantasy gentle collector | 겹겹 인형 속에 작은 빛을 담는 화공 — 맑고 다정한 사람
moscow_steampunk earnest curious | 빛 연금술사 — 날카롭고 집중하는 사람
moscow_cyberpunk aloof elegant | 프리마 발레리나 — 차갑고 아름다운 사람
buenosaires_fantasy drowsy elegant | 탱고 — 팜파탈 인상에 눈꺼풀을 반쯤 내린 얼굴
buenosaires_steampunk mischievous nimble | 필레테 화공 — 손 빠르고 장난기 많은 사람
buenosaires_cyberpunk drowsy caring | 좋은 공기지기 — 바람 속에서 먼 곳을 보는 꿈꾸는 사람
havana_fantasy shy tenacious | 파도에서 도시를 지키는 말레콘 — 우수 어린 아름다움의 사람
havana_steampunk aloof tidy | 시가 토르세도르 — 차갑고 솜씨 좋은 사람
havana_cyberpunk mischievous frugal | 고치고 또 고쳐 — 새침하고 손 빠른 사람
marrakech_fantasy aloof charming | 광장의 이야기꾼 — 속을 알 수 없는 신비한 사람
marrakech_steampunk bold bravado | 물장수 — 당차고 시원시원한 사람 · 뽐내듯 다문 입
marrakech_cyberpunk gentle curious | 맑고 순한 인상에 한쪽 눈썹을 든 궁금한 얼굴
reykjavik_fantasy aloof earnest | 얼음 결정처럼 차고 곧은 아름다움의 사람
reykjavik_steampunk bold nimble | 지열 밸브 — 손 빠르고 당찬 사람
reykjavik_cyberpunk drowsy curious | 꿈꾸는 인상에 생각 잠긴 얼굴
taipei_fantasy aloof drowsy | 신비로운 인상에 나른하게 내리뜬 눈
taipei_steampunk aloof tidy | 우롱차 감별사 — 쌀쌀하고 깐깐한 사람
taipei_cyberpunk bold glutton | 야시장 주문을 나르는 하늘 배달부 — 기 세고 당돌한 사람
lisbon_fantasy shy elegant | 파두 마녀 — 조용히 서글픈 사람
lisbon_steampunk bold cheerful | 승강기지기 — 당차고 쾌활한 사람
lisbon_cyberpunk haughty tidy | 타일 복원가 — 말없이 타일을 맞추는, 차갑고 도도한 사람
berlin_fantasy drowsy shy | 빛 그림 마도사 — 꿈꾸는 듯 아득한 사람
berlin_steampunk bold defiant | 손님에게 눈썹을 치켜드는 당돌하고 씩씩한 사람
berlin_cyberpunk aloof drowsy | 테크노 DJ — 퇴폐적이고 무심한 사람
gyeongju_fantasy bold wary | 금을 제 몸으로 지킨다는 당당한 사람
gyeongju_steampunk curious drowsy | 책력지기 — 늘 먼 하늘을 보는 몽환적인 사람
gyeongju_cyberpunk mischievous bravado | 벌칙 주사위를 굴려 벌칙을 매기는 짓궂은 사람
lasvegas_fantasy haughty bravado | 깃털 여왕 — 객석을 내려다보는 화려하고 당당한 사람
lasvegas_steampunk drowsy gentle | 밸브 오르간 연주자 — 순하고 몽상적인 사람
lasvegas_cyberpunk aloof nimble | 간판 복원가 — 줄 하나로 오르내리는 쿨한 사람
amsterdam_fantasy haughty aloof | 튤립 감정관 — 도도하고 서늘한 사람
amsterdam_steampunk cheerful glutton | 스트룹와플을 굽는 풍차 아가씨 — 장난스럽고 밝은 사람
amsterdam_cyberpunk earnest bold | 하늘 배달부 — 늦는 법이 없는, 자신만만하고 거침없는 사람
budapest_fantasy fiery wary | 온천을 지키는 기사 — 사납고 거침없는 사람
budapest_steampunk calm tidy | 다리 기술자 — 속을 읽을 수 없는 침착한 사람
budapest_cyberpunk drowsy bravado | 체스 고수 — 졸린 듯 느긋하게 두면서도 늘 이기는 사람
seville_fantasy fiery elegant | 그림자 무희 — 플라멩코의 불꽃을 속에 감춘
seville_steampunk mischievous nimble | 점등수 — 곁눈질이 장난스러운 사람
seville_cyberpunk bold defiant | 플라멩코 아이돌 — 관객을 똑바로 보며 도발하는, 대담한 사람
hanoi_fantasy fiery wary | 연꽃 파수꾼 — 날 서고 매서운 사람
hanoi_steampunk curious nimble | 물인형 — 손 빠르고 호기심 많은 사람
hanoi_cyberpunk drowsy glutton | 쌀국수 — 졸린 듯 나른하지만 국물 맛은 안 흐트러지는 사람
osaka_fantasy fiery tenacious | 돌담 기사 — 사납고 굽힘 없는 사람
osaka_steampunk mischievous defiant | 만자이 둘이 말을 받아친다 · 장난기 많은 사람
osaka_cyberpunk aloof glutton | 먹다 쓰러진다 · 뒤집개를 휘두르는 날카로운 사람
jaipur_fantasy earnest nimble | 바람을 타고 분홍 지붕 위를 나는, 눈매가 날카롭고 단호한 사람
jaipur_steampunk curious aloof | 천문 기구 — 속을 알 수 없는 신비한 사람
jaipur_cyberpunk drowsy mischievous | 날염 — 나른하고 퇴폐적인 멋 · 다 안다는 듯한 옅은 비웃음
neworleans_fantasy fiery defiant | 대장장이 기사 — 사납고 날 선 사람 · 다 안다는 듯한 웃음
neworleans_steampunk drowsy haughty | 큰 계단 꼭대기에서 가면 무도객을 내려다보는 나른하고 퇴폐적인 사람
neworleans_cyberpunk drowsy shy | 몸은 어둠에 녹이고 트럼펫 소리로만 답하는 나른하고 고요한 사람
vancouver_fantasy fiery tenacious | 비와 눈을 맞으며 산과 숲을 지키는 거칠고 곧은 사람
vancouver_steampunk bold tidy | 수상 비행장 · 증기 시계 — 손 크고 자신만만한 사람
vancouver_cyberpunk calm caring | 빗속과 눈 속에서 말없이 사람을 찾아내는 흔들림 없는 사람
cusco_fantasy fiery wary | 성벽을 지키는 사나운 사람
cusco_steampunk cheerful curious | 밝고 활짝 열린 인상에 호기심 어린 얼굴
cusco_cyberpunk aloof collector | 키푸 — 속을 읽을 수 없는 신비로운 사람
honolulu_fantasy drowsy nimble | 파도 전령 — 무역풍에 몸을 맡긴 듯 느긋하고 나른한 사람
honolulu_steampunk cheerful glutton | 셰이브 아이스 장인 — 귀엽고 장난기 있는 사람
honolulu_cyberpunk bold bravado | 서핑 강사 — 빛나는 보드를 끼고 도발적으로 웃는 대담한 사람
"""
FIX = {}
for _line in FIX_TABLE.strip().splitlines():
    _head, _src = _line.split('|', 1)
    _id, _b, _s = _head.split()
    FIX[_id] = (_b, _s, _src.strip() or None)


def trim(s, n=40):
    s = re.sub(r'\s+', ' ', s or '').strip()
    return s if len(s) <= n else s[:n].rstrip() + '…'


def people(D):
    out = []
    for c in D['cities']:
        rows = [(c['key'], c)] + [(c['key'] + '-' + l['key'], l) for l in c.get('landmarks', [])]
        for k, r in rows:
            for w in ('fantasy', 'steampunk', 'cyberpunk'):
                b = (r.get('worlds') or {}).get(w)
                if not b:
                    continue
                why = re.sub(r'\([^)]*\)|https?://\S+', '', (b.get('look') or {}).get('why', ''))
                m = re.search(r'— ([^—.]{0,50}?사람)', why)
                trait = m.group(1).strip() if m else ''
                if not trait:
                    ms = re.findall(r'[^.,—·]{0,30}사람', why)
                    trait = ms[-1].strip() if ms else ''
                trait = re.sub(r'^.*[와과] 달리 ', '', trait)   # 「… 와 달리」 앞은 다른 사람 이야기
                imp = re.findall(r'[^.,—·]{0,20}인상', why)
                f = (b.get('look') or {}).get('face') or {}
                role = why.split(' — ')[0] if ' — ' in why[:200] else ''
                out.append({'id': k + '_' + w, 'card': k, 'world': w, 'persona': r.get('persona', ''), 'trait': trait,
                            'imp_text': imp[0].strip() if imp else '', 'role': role, 'why': why,
                            'impression': f.get('impression', ''), 'expr': f.get('expr', ''),
                            'hold': ((b.get('hold') or {}).get('en') or '')})
    return out


def first_kw(rules, text, skip=()):
    best = None
    for key, rx in rules:
        if key in skip:
            continue
        m = re.search(rx, text)
        if m and (best is None or m.start() < best[1]):
            best = (key, m.start())
    return best[0] if best else None


def rule(p):
    base = first_kw(BASE_KW, p['trait']) or IMP_BASE.get(p['impression']) or 'calm'
    src = p['trait'] or p['imp_text'] or trim(p['persona'])
    # second: 「… 사람」 글의 다른 base 낱말이 먼저, 없으면 하는 일 · 손에 든 것
    sec = first_kw(SECOND_KW, p['trait'] + ' ' + p['role'] + ' ' + p['hold'])
    if not sec:
        sec = first_kw(BASE_KW, p['trait'], skip=(base,))
    if not sec:
        sec = {'playful': 'mischievous', 'curious': 'curious', 'smug': 'bravado', 'focused': 'tidy',
               'determined': 'tenacious', 'gentle': 'caring', 'proud': 'bravado'}.get(p['expr'], 'tidy')
    if sec == base:
        sec = 'tidy' if base != 'tidy' else 'caring'
    return base, sec, trim(src)


def cast(D):
    out = {}
    for p in people(D):
        b, s, src = rule(p)
        if p['id'] in FIX:
            fb, fs, fsrc = FIX[p['id']]
            b, s, src = fb, fs, (fsrc or src)
        out[p['id']] = {'base': b, 'second': s, 'src': src}
    return dict(sorted(out.items()))


def check(D, T):
    errs = []
    ids = {p['id'] for p in people(D)}
    for k, v in T.items():
        if k not in ids:
            errs.append(k + ': 설계표에 없는 사람')
        b, s = v.get('base'), v.get('second')
        if b not in BASE:
            errs.append(k + ': base 낱말 밖 ' + str(b))
        if s not in SECOND and s not in BASE:
            errs.append(k + ': second 낱말 밖 ' + str(s))
        if b == s:
            errs.append(k + ': base = second ' + str(b))
        if not (v.get('src') or '').strip():
            errs.append(k + ': src 없음')
        if set(v) - {'base', 'second', 'src'}:
            errs.append(k + ': 모르는 칸 ' + ','.join(sorted(set(v) - {'base', 'second', 'src'})))
    for k in sorted(ids - set(T)):
        errs.append(k + ': 배역 없음')
    if list(T) != sorted(T):
        errs.append('열쇠가 정렬되지 않았다')
    return errs


def stats(T):
    n = len(T)
    bc = Counter(v['base'] for v in T.values())
    sc = Counter(v['second'] for v in T.values())
    pc = Counter((v['base'], v['second']) for v in T.values())
    print('사람', n)
    print('\nbase')
    for k, c in bc.most_common():
        print('  %-12s %-4s %3d  %4.1f%%' % (k, BASE[k], c, 100 * c / n))
    print('\nsecond')
    for k, c in sc.most_common():
        print('  %-12s %-4s %3d  %4.1f%%' % (k, SECOND.get(k) or BASE.get(k), c, 100 * c / n))
    print('\n쌍 위 12')
    for (b, s), c in pc.most_common(12):
        print('  %-12s + %-12s %3d  %4.1f%%' % (b, s, c, 100 * c / n))
    return bc, pc


def main(argv):
    D = json.load(open(DESIGN, encoding='utf-8'))
    cmd = argv[0] if argv else 'check'
    if cmd == 'build':
        T = cast(D)
        errs = check(D, T)
        if errs:
            print('\n'.join(errs)); return 1
        with open(OUT, 'w', encoding='utf-8') as f:
            json.dump(T, f, ensure_ascii=False, indent=1, sort_keys=True); f.write('\n')
        print('썼다', len(T), '→', os.path.relpath(OUT, ROOT))
        stats(T); return 0
    if cmd == 'check':
        T = json.load(open(OUT, encoding='utf-8'))
        errs = check(D, T)
        print('\n'.join(errs) if errs else '통과 — %d 사람, 낱말 · base ≠ second · 빠짐 없음' % len(T))
        return 1 if errs else 0
    if cmd == 'stats':
        stats(json.load(open(OUT, encoding='utf-8'))); return 0
    if cmd == 'review':   # 규칙 결과와 근거를 한 줄씩(손 고침용)
        for p in people(D):
            b, s, src = rule(p)
            mark = '*' if p['id'] in FIX else ' '
            print('%s %-38s %-11s %-11s | %s/%s | %s' % (mark, p['id'], b, s, p['impression'], p['expr'], trim(p['trait'] or p['imp_text'], 50)))
        return 0
    print(__doc__); return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
