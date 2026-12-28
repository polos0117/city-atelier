#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""도시 설계표 검사 — 원소 검사기(나라 › 가문 › 주민)를 도시 한 층으로 줄였다.

    python -I -X utf8 tools/city-design.py check
    python -I -X utf8 tools/city-design.py reface   외형 문구 늘리기(2026-11-29, core v9) — 그림 없는 사람(도시 · 랜드마크 × 세계 — 어느 화풍 판에도 그림 없는, 1안을 고치므로)만 한 번: 비슷한 옛 값을 새 값으로 다듬고 광대 · 눈 간격 · 눈매 디테일을 더한다
    python -I -X utf8 tools/city-design.py reshape   아기 얼굴형 빼기(2026-12-01) — 얼굴형이 NO_FACE(baby_face)인 1안 · 2안을 다시 고르고, 새 판에 그림 없는 2안의 겹친 무거운 눈꺼풀을 지운다
    python -I -X utf8 tools/city-design.py child [--drawn]   각진 얼굴 + 아이 같은 값 겹침 고치기(2026-12-02) — 겹친 1안(그린 사람도 — 바꾼 칸만) · 2안(새 판에 그림 없는 사람만)의 가장 적은 칸을 바꾼다(CHILD_* · child_moves), check 가 겹침을 막는다(안 그린 설계 오류 · 그린 설계 알림), alt · reface · reshape 는 겹침을 만들지 않는다
        (--drawn: 새 판에서 그린 2안도 child_moves 가 만지는 칸만 풀어 — 사용자 「설계만 고쳐줘」(CHILD_DRAWN_QUOTE), 그림은 그대로 · 다음에 다시 그릴 때 새 설계. 사용자가 부탁할 때만)
    python -I -X utf8 tools/city-design.py colors [--make | --dry]   머리 · 눈 색 갈래 고루(2026-12-12) — 인자 없으면 갈래 몫 세기, --make 는 그림 없는 자리를 COLOR_GOAL 쪽으로 다시 나누기(머리는 2안만 · 1안 눈은 자연색만), check 가 color_errors 를 본다
    python -I -X utf8 tools/city-design.py eyes [--drawn]   (--drawn: 그린 1안도 눈 색 칸만 풀어 — 사용자 「응 그 칸만 풀어서 바꿔줘」, EYE_KEEP 은 그대로) 눈 색 노란 계열 줄이기(2026-12-02) — 아직 안 그린 1안(어느 판에도 그림 없음 · EYE_KEEP 빼고) · 2안(새 판에 그림 없음)의 노란 눈(YELLOW_EYES)을 갈색(그 나라 사람에 맞게) · 다른 색으로(eye_order), check 가 몫 YELLOW_MAX 를 본다
    python -I -X utf8 tools/city-design.py detail [<카드> [<세계>]]   의상 디테일 1안(2026-11-29) — 그림이 하나도 없는 사람(어느 판에도) 가운데 outfit_detail 이 없는 사람 모두(2안 짓기 전에)
    python -I -X utf8 tools/city-design.py alt [<카드> [<세계>]] [--redo]   --redo 는 받을 사람의 2안을 다 빼고 다시 짓는다(2026-11-29 세계컷 확장 — 고른 안이 2인 사람은 건너뜀)
    python -I -X utf8 tools/city-design.py alt [<카드> [<세계>]]   우리 2안(2026-11-29) — 인자 없으면 그림 없는 사람(기본 화풍 새 판에 그림 없는 — 옛 판에서 그린 사람도) 가운데 2안이 없는 사람 모두, 카드(· 세계)를 주면 그 사람에게(그린 사람도 — 다시 그릴 때, 사용자가 부탁할 때만)
    python -I -X utf8 tools/city-design.py chest   세계컷 가슴 재단(2026-12-09) — 칸이 빈 1안(그림 하나도 없는 사람) · 2안(고른 안이 2 아닌 사람)에 cleavage · underboob · sideboob 를 세계마다 다섯에 하나씩(CHEST_SHARE). 다시 돌리면 바뀜 0
    python -I -X utf8 tools/city-design.py soften   도시 r2 고른 결과로 다듬기(2026-12-10) — 새 판에 그림 없는 사람(랜드마크 · 새 도시)의 덜 뽑힌 인상(IMP_BAN) · 센 얼굴 낱말(STRONG — 한 안 STRONG_MAX 개까지, 두 안 가운데 하나는 0개) · 빈 볼(CHEEK_OF)을
        한 칸씩 바꾸고 그 도시 검사가 새 오류 없이 통과할 때만 둔다. 디자인 아이디어(idea · idea_alt)는 손으로 쓴다. check 가 넷 다 본다(soften_errors)
    python -I -X utf8 tools/city-design.py pick <카드> <세계> <1|2>   고른 안 적기(등록 때 — 2안을 골라 올렸으면 2). worlds.<세계>.look.pick = {<세계>: 2}, 1 이면 지운다
    python -I -X utf8 tools/city-design.py picks [--check] [--repos <그림 저장소 폴더>,…]   그림 저장소 기록(generation.design ours1 · ours2 · gpt1 · gpt2)에서 세계마다 고른 안을 look.pick 에 — 그림 등록 워크플로가 돌린다(GPT 세션은 설계표를 손대지 않는다)
    python -I -X utf8 tools/city-design.py ages [--rebalance]   나이(2026-12-06) — 무리(도시 · 랜드마크 × 세계)마다 열아홉 · 동안 · 20대 초 · 중반을 AGE_SHARE 몫으로. 기본은 빈 칸 · 표 밖 나이(새 사람)만 가장 모자란 값으로,
        --rebalance 는 모두(그린 사람도 — AGE_QUOTE) 지금 나이 차례 + 해시로 줄 세워 몫대로 자른다. 다시 돌리면 바뀜 0. check 는 몫에서 한 명 넘게 벗어나면 알림
    python -I -X utf8 tools/city-design.py hair [<카드> [<세계>]] [--only2]   가르마 · 머리 길이(2026-11-29, core v10) — 인자 없으면 그림 없는 사람 모두의 1안 · 2안에서 빈 칸만(옛 판에서 그린 사람은 2안만), 카드(· 세계)를 주면 그 사람에게(그린 사람도 — 사용자가 부탁할 때만, --only2 면 2안만)

가르마 · 머리 길이(2026-11-29 사용자 「머리길이, 가르마는 설계에서 안들어갔구나」 → 「둘 다 넣어주고 다른 공방도 같이 작업해줘.」):
- silhouette.parting(FACE_DESIGN.parting — center · off_center · deep_side · none)은 앞머리가 가르마를 드러낼 때만(PARTING_BANGS — none · side_swept · one_eye,
  옆으로 넘긴 머리는 옆 가르마만 · 올백은 가르마 없음만 PARTING_HAIR). 가르마를 덮거나 이미 말하는 앞머리(straight · curtain · parted · choppy)엔 없다.
- silhouette.hair_length(FACE_DESIGN.hair_length — chin · shoulder · mid_back · waist)는 헤어스타일 글에 길이가 없는 것만(length_free — 어휘 글에 LENGTH_WORDS 가 없는 열쇠),
  그 가운데 길이가 말이 되는 것만(LENGTH_FIT — 올림머리 · 번은 길이 없음). 헤어스타일 글과 부딪치지 않는다.
- 조립기 머리 토막은 「<헤어스타일>[, <길이>] with <앞머리>[ and <가르마>]」(lib/prompt-city.js hairPhrase) — 빈 칸은 아무것도 안 더해 그린 사람 지시문은 그대로.
- 정하는 법은 카드 · 세계 열쇠 해시 + 값 수 고르게(적게 쓰인 값 먼저). 2안은 그 안의 헤어스타일 · 앞머리로 따로 — 1안 값을 물려받지 않게 안 맞으면 빈 글('')로 지운다.

우리 2안(2026-11-29 사용자 「A1 추천대로 · A2 삼국지랑 도시는 지금 설계처럼 손설계 식 자유 … A5 1안도 남기는식으로」 · 「세계컷은 세계별 1안 2장, 2안 2장, gpt1,2 각 1장. 총 6장」):
- 같은 인물의 다른 설계 하나. 1안은 그대로 두고 worlds.<세계>.look.alt = { face, silhouette, why, made } 에 1안과 다른 값만(빈 글 '' 은 「그 칸을 비운다」 — 광대 · 눈 간격 · 눈매 디테일),
  옷의 꼴은 worlds.<세계>.sil_alt, 화면 짧은 말은 card_ko.look_alt. 고른 안은 look.pick = {<세계>: 2}(없거나 1 이면 1안).
- 2안은 1안과 얼굴 칸 전부(인상 · 피부 · 얼굴형 · 눈 · 눈 색 · 눈썹 · 코 · 입 · 눈 크기 · 눈꼬리 · 표식 · 광대 · 눈 간격 · 눈매 디테일 — 1안이 비운 칸은 비어도 된다) ·
  헤어스타일 · 앞머리 · 머리색 · 체형 · 옷의 꼴이 다 다르다. 나이 · 표정 · 세계 · 장면 · 소품 · 색 · 노출은 그대로.
- 색은 어휘 전체에서(손설계처럼 자유 — 1안과만 다르게), 그 세계 금지 낱말(banned_en · casual_banned_en)이 든 글은 안 고른다. 피부는 그 나라 사람 설계에 쓰인 피부 가운데 1안 아닌 것.
- 도시 규칙을 2안에도 — 같은 카드 세 세계의 머리색 · 체형 · 얼굴형 · 헤어스타일은 1안 · 2안 어느 짝이든 다르고, 얼굴 칸 셋 이상이 세 세계 모두 다른 것도 어느 짝이든,
  랜드마크는 같은 세계의 도시 사람 · 다른 랜드마크와 어느 짝이든 얼굴 칸 셋 이상 다르고, 다섯 얼굴 칸 조합은 다른 누구(1안 · 2안)와도 같지 않다. 동양 쪽은 주근깨 · 해 탄 볼 없음, 눈 크기 · 눈꼬리 부딪침 없음, 광대는 얼굴형에 맞게.
- 정하는 법은 카드 · 세계 열쇠 해시(손으로 쓰지 않는다) — 규칙에 걸리면 다음 씨앗으로 다시.

규칙(docs/superpowers/specs/2026-11-19-city-atelier-design.md 3 · 6절, 계획 Task 2):
- vocab.worlds 는 정확히 fantasy · steampunk · cyberpunk. world_ko · markers · wear 가 세계마다.
- markers.<세계> = { ko, en(8~12, 같은 수), banned_en } — 판타지 · 스팀펑크는 금지 낱말 10개 이상(스팀펑크는 neon 포함), 사이버펑크는 빈 배열.
- wear.<세계> = { costume, bold, moderate, low } — 영어 옷 말투(원소 prompt-spec 의 COSTUME · EXPOSURE 꼴).
- casual_world.<세계> = { en, guard_en } — 일상컷 「World:」 줄의 세계 결(명소 없이)과 다음 줄 guard. en 에 그 세계 금지 낱말이 없다.
- cities 열쇠는 CITY_KEYS 와 같은 열 개 같은 차례. 도시마다 ko · en · country · persona, lat · lon(범위 안, 소수 둘째 자리까지) · latlon_src(주소),
  palette { en, hex 2~3개 #RRGGBB }, symbols 3~5개(ko · en · src 주소).
- landmarks(고를 수 있는 칸) 가 있으면 랜드마크마다 key(소문자 · 숫자 — '-' '_' 없음, 도시 안에서 겹침 없음) · ko · en · persona · src(주소) · worlds 를
  도시 worlds 와 같은 검사로 보고(좌표 lat · lon · latlon_src 는 고를 수 있는 칸 — 있으면 숫자 · 소수 넷째 자리까지 · 도시에서 0.5도 안 · 근거 주소, latlon_note 는 대표점을 쓴 까닭), 같은 도시 · 같은 세계 사람끼리(도시 사람 + 랜드마크 전부) 얼굴 칸이 FACE_DIFF_MIN 개 이상 다르지 않으면 오류.
- worlds 가 {} 면 설계 미정. 채우면 세 세계 다: ko · en(40자 이상, 한국어 없음) · scenes 셋(key · ko · en) ·
  look { face 여섯, silhouette 셋, why } · hold.en · motif { ko, en }. 세 세계는 다른 사람 — 머리색 · 체형 · 얼굴형 · 헤어스타일이 세계끼리 모두 다르고, 얼굴 칸(face_shape · eyes · brows · nose · lips) 가운데
  셋 이상이 세 세계 모두 다르다(미형이되 같은 얼굴은 피한다 — 사용자 2026-11-19). 도시마다 people { ko, en }(그 나라 사람, 조립기 머리 줄 「an adult <en> woman」).
- 판타지 · 스팀펑크의 글(en · scenes · hold · motif)에 그 세계 banned_en 낱말이 없다.
- 화면 짧은 말(도시 무대 · Task 8): 설계된 도시는 card_ko.symbols(상징 한 줄, SHORT_SYMBOLS 자 이하 — " · " 로 나눈 낱말마다
  symbols[].ko 하나의 머리), 세계마다 card_ko { look(머리 · 몸), motif(무늬) } 각 SHORT_WORLD 자 이하. 화면은 이 칸을 그대로 읽는다.
- look 값은 소문자 열쇠까지만 본다 — 어휘 대조는 tests/look-spec.cjs(lib/look-spec.js VOCAB_EN · FACE_DESIGN).
"""
import collections
import itertools
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORLDS = ["fantasy", "steampunk", "cyberpunk"]
LANDMARK_NEAR = 0.5   # 랜드마크 좌표는 그 도시 lat · lon 에서 각 0.5도 안(2026-11-24)
CITY_KEYS = ["seoul", "tokyo", "beijing", "paris", "london", "rome", "newyork", "istanbul", "cairo", "rio", "busan", "bangkok", "barcelona", "sydney", "mexicocity", "daejeon", "venice", "prague", "dubai", "hongkong", "sanfrancisco", "vienna", "edinburgh", "kyoto", "capetown", "moscow", "buenosaires", "havana", "marrakech", "reykjavik", "taipei", "lisbon", "berlin", "gyeongju", "lasvegas", "amsterdam", "budapest", "seville", "hanoi", "osaka", "jaipur", "neworleans", "vancouver", "cusco", "honolulu"]
KEY = re.compile(r"^[a-z0-9]+$")
HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")
URL = re.compile(r"^https?://\S+$")
HANGUL = re.compile(r"[가-힣]")
LOOK = {"face": ("face_shape", "eyes", "brows", "nose", "lips", "eye_color"), "silhouette": ("body", "hair", "hair_color")}
# 나이 — 어린 쪽만(2026-11-23 사용자 「그냥 다 동안이나 20대초중반으로 맞춰주면 안되나」): 열아홉 성인(core v14) · 동안(core v15) · 20대 초 · 중반.
# 차례는 어린 쪽부터(ages 가 이 차례로 나눈다). 몫은 AGE_SHARE — 2026-12-06 사용자 「설계표에 19세랑 동안 값도 같이 넣고 기존 이미지 있는것도 포함해서 재분배 시켜줘」
AGES = ("nineteen", "baby_faced", "early_20s", "mid_20s")
AGE_KO = {"nineteen": "열아홉(성인)", "baby_faced": "동안", "early_20s": "20대 초반", "mid_20s": "20대 중반"}
AGE_SHARE = {"nineteen": 25, "baby_faced": 25, "early_20s": 25, "mid_20s": 25}   # 무리(도시 · 랜드마크 × 세계)마다 % — 합 100
AGE_QUOTE = "사용자 「설계표에 19세랑 동안 값도 같이 넣고 기존 이미지 있는것도 포함해서 재분배 시켜줘」(2026-12-06 — 그린 사람도, 새 화풍으로 다시 그린다)"
FACE_DESIGN = {"face": ("age", "impression", "skin_tone", "eye_size", "eye_tilt", "mark", "expr", "cheeks", "eye_spacing", "eye_detail"), "silhouette": ("bangs", "parting", "hair_length")}   # 광대 · 눈 간격 · 눈매 디테일(2026-11-29 core v9) · 가르마 · 머리 길이(core v10)
FACE_KEYS = ("face_shape", "eyes", "brows", "nose", "lips")
# 어두운 피부엔 도톰한 입술 · 붉은 립 없음(2026-12-07 사용자 「어두운톤 계열 피부일때는 도톰한입술과 붉은 립스틱 느낌은 안하는게 좋을거 같아 … 다른 곳도 마찬가지」) — 네 공방 같은 규칙
DARK_SKIN = ("bronze", "deep_brown")
DARK_NO_LIPS = ("full_wide", "heart_full", "plush_pout", "m_lip")
DARK_NO_MARK = ("red_lip", "dark_lip")
def dark_lip_errs(face):
    if (face or {}).get("skin_tone") not in DARK_SKIN: return []
    out = []
    if face.get("lips") in DARK_NO_LIPS: out.append("도톰한 입술(%s)" % face["lips"])
    if face.get("mark") in DARK_NO_MARK: out.append("붉은 립(%s)" % face["mark"])
    return out
FACE_DIFF_MIN = 3
NO_FRECKLES = ("Korean", "Japanese", "Chinese", "Thai", "Taiwanese", "Vietnamese", "Indian")   # 동양 쪽은 주근깨 없음(사용자 2026-11-22 「설계에 동양쪽은 주근깨 안나오게 해줘」 · 타이베이 2026-11-27 · 하노이 · 자이푸르 2026-11-29)
# 이 공방에선 안 쓰는 얼굴형(2026-12-01 사용자 「아기얼굴형은 도시랑 삼국지에선 빼자. 화풍이 반실사쪽인데 너무 이상하게 나온다.」) —
# core 어휘(VOCAB_EN.face_shape)엔 남아 있다. 고르는 도구 · GPT 칸 채우기 목록(lib/prompt-city.js FACE_NO)에서 빼고 check 가 어느 안이든 걸러낸다
NO_FACE = ("baby_face",)
# 눈을 작게 만드는 값 — 무거운 눈꺼풀(heavy_lids)에 이것이 둘 이상 겹치면 눈이 묻힌다(2026-12-01 카이로 스팀펑크 2안: small · down · droopy_soft · languid + heavy_lids)
SHUT_EYES, SHUT_IMP = ("droopy_soft", "sleepy"), ("languid", "provocative")


def lids_stack(f):
    """눈을 작게 만드는 값 수(무거운 눈꺼풀 빼고) — 작은 눈 · 처진 눈꼬리 · 처진 · 졸린 눈 · 반쯤 감긴 인상"""
    return sum((f.get("eye_size") == "small", f.get("eye_tilt") == "down", f.get("eyes") in SHUT_EYES, f.get("impression") in SHUT_IMP))


LIDS_MAX = 1   # heavy_lids 와 같이 둘 수 있는 눈 작게 하는 값 — 이보다 많으면 무거운 눈꺼풀을 주지 않는다(2안 check · alt · reface)
# ── 각진 얼굴 + 아이 같은 값 겹침(2026-12-02 사용자 「베네치아 1안 설계 너무 이상해..」 → 「응 올려줘. 나머지 다른 설계도 고쳐주고, 앞으로는 같은 조합 안나오게해줘.」) ──
# 반실사 화풍에서 각진 턱에 아이 같은 값(귀여운 인상 · 크고 둥근 눈 · 단추 코 · 홍조 · 작은 키에 큰 가슴 · 애교살)이 몰리면 어색하다(베네치아 스팀펑크 1안).
# 한 안(1안 · 2안 — 합친 값)에서 무리 여섯 가운데 몇이 아이 같은가를 센다: 인상 · 눈(둥근 큰 눈 · 사슴 눈 · 큰 눈 크기) · 코 · 홍조(blush 만 — sun_kissed 아님) · 작은 체구(petite 든 체형) · 애교살.
# 각진 얼굴형(CHILD_ANGULAR)은 CHILD_MAX_ANGULAR 까지, 아무 얼굴형이든 CHILD_MAX 까지 — 넘으면 겹침(check: 안 그린 설계는 오류 · 그린 설계는 알림, 고르는 도구는 만들지 않는다)
CHILD_IMP = ("cute", "innocent", "shy", "cheerful", "coquettish", "dreamy")
CHILD_EYES = ("round_large", "doe")
CHILD_NOSE = ("small_button", "snub", "upturned")
CHILD_ANGULAR = ("square_soft", "long", "diamond")
CHILD_MAX_ANGULAR, CHILD_MAX = 2, 3
CHILD_QUOTE = "사용자 「베네치아 1안 설계 너무 이상해..」 → 「응 올려줘. 나머지 다른 설계도 고쳐주고, 앞으로는 같은 조합 안나오게해줘.」"
# 그린 설계도 겹침 칸만 풀기(2026-12-02 사용자 「설계만 고쳐줘」 — child --drawn): 새 판에서 그린 2안의 잠금을 child_moves 가 만지는 칸(mark · eye_detail · eyes · eye_size · nose · impression · body)만 푼다.
# 그림은 그대로 두고 다음에 다시 그릴 때 새 설계로 — 다른 칸 · 다른 규칙(1안 ≠ 2안 · 한 도시 DIFFER · 랜드마크 얼굴 · 눈 노랑 몫 · 낱말 상한)은 그대로
CHILD_DRAWN_QUOTE = "사용자 「설계만 고쳐줘」"


def child_hits(f, s):
    """그 안(합친 face · silhouette)의 아이 같은 값 무리 — 목록(impression · eyes · nose · blush · petite · aegyo_sal)"""
    return [n for n, hit in (("impression", f.get("impression") in CHILD_IMP), ("eyes", f.get("eyes") in CHILD_EYES or f.get("eye_size") == "large"),
                             ("nose", f.get("nose") in CHILD_NOSE), ("blush", f.get("mark") == "blush"), ("petite", "petite" in (s.get("body") or "")),
                             ("aegyo_sal", f.get("eye_detail") == "aegyo_sal")) if hit]


def child_clash(f, s):
    """각진 얼굴에 아이 같은 값 셋 이상 · 아무 얼굴형에 넷 이상"""
    return len(child_hits(f, s)) > (CHILD_MAX_ANGULAR if f.get("face_shape") in CHILD_ANGULAR else CHILD_MAX)
# ── 눈 색 — 노란 계열 줄이기(2026-12-02 사용자 「기분탓인지 모르겠는데 4개공방 눈 색에 노란색이 왜 이렇게 많은거 같아?」 → 「응 … 눈 색 작업해줘」) ──
# 도시 눈 표에 그냥 갈색이 없어 호박 · 꿀 · 헤이즐을 갈색 대신 썼고, 그림 모델은 따뜻한 눈을 금 · 노랑으로 그린다(1안 29% · 2안 19%).
# core v13 갈색 다섯(VOCAB_EN.eye_color)을 이 공방 표에 더하고, 그림 없는 사람의 노란 눈을 갈색 · 다른 색으로 다시 골랐다(eyes 명령), check 가 몫을 본다.
YELLOW_EYES = ("amber", "gold", "honey", "rust_amber", "sodium_yellow", "pale_citrine", "chartreuse", "hazel")
GOLDISH_EYES = ("iridescent", "anodized_violet")   # 글에 금빛이 든 눈(iridescent … gold · … gold rim) — 다시 고를 때 후보에서 뺀다(노란 계열 셈엔 안 든다)
BROWN_EYES = ("dark_brown", "chestnut_brown", "black_brown", "soft_brown", "grey_brown")
YELLOW_MAX = 0.12   # 한 안(1안 · 2안)의 노란 계열 눈 몫 — 넘으면 알림, 아직 안 그린 설계가 넘기면서 EYE_KEEP 아닌 노란 눈이 있으면 오류
YELLOW_BROWN_PCT = 70   # eyes · alt 가 노란 눈 대신(2안은 새로) 고를 때 갈색 몫 %(나머지는 노랑 아닌 다른 색 — 고르게)
EYE_BROWN_FIT = {   # 그 나라 사람에 자연스러운 갈색(앞이 먼저) — 없으면 BROWN_EYES 다
    "east": ("black_brown", "dark_brown", "chestnut_brown"),
    "warm": ("dark_brown", "black_brown", "chestnut_brown"),
    "west": ("chestnut_brown", "soft_brown", "grey_brown", "dark_brown"),
}
# 노란 눈 대신 고를 다른 색 — 자연스러운 파랑 · 초록 · 잿빛(원소 빛 · 불꽃 · 주황 · 빨강 눈은 안 고른다), 사이버펑크는 네온 몇 가지도
OTHER_EYES = ("azure", "emerald", "forest_green", "ice_blue", "navy", "sky_blue", "steel_blue", "teal", "graphite_grey", "storm_grey", "silver_grey", "sapphire",
              "aqua", "turquoise", "aquamarine")   # 청록 셋(2026-12-12 색 갈래 고루) — 적게 쓰인 것이 먼저라 새 2안이 먼저 받는다
OTHER_EYES_CYBER = OTHER_EYES + ("violet", "lilac", "rose", "mint", "ion_blue")
DARK_SKIN = ("bronze", "deep_brown")   # 이 피부면 나라와 상관없이 짙은 갈색 무리(EYE_BROWN_FIT warm)
EYE_PEOPLE = {"east": ("Korean", "Japanese", "Chinese", "Taiwanese", "Thai", "Vietnamese"),
              "warm": ("Indian", "Egyptian", "Turkish", "Moroccan", "Emirati", "Mexican", "Brazilian", "Peruvian", "Cuban", "South African")}
# 노란 눈이 정체성인 그림 없는 1안 — 설계 why 에 그 빛의 까닭이 있거나 팔레트가 금빛이고 설계가 그렇게 말하는 것만 둔다
EYE_KEEP = {
    ("newyork-grandcentral", "fantasy"): "gold — 「천장의 금빛 별」(why)",
    ("vancouver", "steampunk"): "honey — 「놋쇠 시계의 빛」(why)",
    ("honolulu", "steampunk"): "pale_citrine — 「레몬 시럽 빛」(why)",
    ("barcelona-boqueria", "steampunk"): "amber — 「사프란빛」(why)",
    ("bangkok-democracymonument", "fantasy"): "gold — 팔레트 「gilded palace gold」 · why 「금빛 눈」",
    # 그린 1안(eyes --drawn 이 풀어도 둔다 — why 에 그 빛의 까닭)
    ("seoul", "fantasy"): "gold — 「궁궐 금빛」(why)",
    ("beijing-forbiddencity", "fantasy"): "gold — 「금빛 궁성의 여제 · 금빛 유리기와」(why)",
    ("paris-eiffeltower", "steampunk"): "honey — 「가스등 빛 꿀빛 금색」(why)",
    ("paris-eiffeltower", "cyberpunk"): "gold — 「신호 빛 같은 금빛」(why)",
    ("rome", "fantasy"): "honey — 「옛 청동상과 황제의 금빛」(why)",
    ("rome-colosseum", "cyberpunk"): "gold — 「유적의 밤빛을 금빛으로 바꾸는 빛의 관리자」(why)",
    ("sanfrancisco", "fantasy"): "gold — 「금빛 해협의 안개 나팔 지기」(why)",
    ("vienna", "steampunk"): "hazel — 「밤나무 길 같은 헤이즐 눈」(why)",
    ("vienna", "cyberpunk"): "amber — 「커피 같은 호박빛 눈」(why)",
    ("edinburgh", "fantasy"): "rust_amber — 「식은 불씨 같은 녹슨 호박빛 눈」(why)",
    ("seville", "fantasy"): "rust_amber — 「오렌지 금빛의 불씨」(why)",
    ("seville", "cyberpunk"): "gold — 「양산 불빛 같은 금빛 눈」(why)",
    ("hanoi", "cyberpunk"): "sodium_yellow — 「가로등 나트륨빛 노란 눈」(why)",
    ("daejeon", "cyberpunk"): "pale_citrine — 「작은 해 같은 옅은 시트린빛 눈」(why)",
}
# 그린 1안 눈 색 칸만 풀기(2026-12-02 사용자 「응 그 칸만 풀어서 바꿔줘」 — eyes --drawn): 어느 판에서 그린 1안이든 eye_color 한 칸만 바꾼다(다른 칸 · 2안 잠금은 그대로)
EYES_DRAWN_QUOTE = "사용자 「응 그 칸만 풀어서 바꿔줘」"
EYE_KO = {"dark_brown": "짙은 갈색", "chestnut_brown": "밤색", "black_brown": "흑갈색", "soft_brown": "부드러운 갈색", "grey_brown": "회갈색",
          "amber": "호박색", "gold": "금색", "honey": "꿀빛", "rust_amber": "녹슨 호박색", "sodium_yellow": "나트륨 노랑", "pale_citrine": "옅은 시트린",
          "chartreuse": "연두 노랑", "hazel": "헤이즐"}


def brown_fit(ppl, skin=None):
    if skin in DARK_SKIN and ppl not in EYE_PEOPLE["east"]:
        return EYE_BROWN_FIT["warm"]
    for g, names in EYE_PEOPLE.items():
        if ppl in names:
            return EYE_BROWN_FIT[g]
    return EYE_BROWN_FIT["west"]
# ── 머리 · 눈 색 갈래 고루(2026-12-12 사용자 「도시공방도 색 비율 검토해줘」 → 「응 셋 다 해줘」) ──
# 588 자리(사람 294 × 두 안)를 갈래로 세니 머리는 주황 1.5 · 노랑 1.4%, 눈은 파랑 27.2%(그림 없는 자리 30.1%) · 청록 3.6% — 눈 고르기가 열쇠마다 고르게 나눠
# 열쇠가 열인 파랑이 몫을 많이 가져갔다. 그래서 (1) 드문 갈래 열쇠를 더하고(머리 ginger · apricot · persimmon · canary · saffron · butter_yellow,
# 눈 aqua · turquoise · aquamarine · apricot — lib/look-spec.js), (2) 그림 없는 자리를 갈래로 다시 나누고(colors --make), (3) 새 칸이 쏠리지 않게 검사한다(color_errors):
# 한 카드(세 세계 × 두 안 = 여섯 자리)에 같은 갈래는 CARD_FAM_MAX 까지, 한 사람 1안 · 2안은 다른 갈래 — 그림 없는 자리가 걸릴 때만 오류(그린 자리는 그대로).
# 갈래는 그 열쇠 글의 주된 색(끝에만 비치는 색 · 광택은 안 친다 — 은빛 금속은 white, 건메탈 · 납빛은 grey). 새 색 열쇠는 여기 갈래를 꼭 적는다(check 오류).
COLORS_DATE = "2026-12-12"
COLORS_QUOTE = "「도시공방도 색 비율 검토해줘」 → 「응 셋 다 해줘」"
HAIR_FAMILY = {k: f for f, ks in {
    "black": "soot_black cast_iron_black basalt_sulfur iodine_violet boron_green jet_black blue_black ink_green plum_black ombre_crimson",
    "brown": "bronze rust_brown old_brass cedar terracotta chestnut dark_brown honey_brown caramel",
    "blonde": "antique_gold golden_blonde cream brass_gold white_gold bright_gold platinum_blonde strawberry_blonde peach",
    "white": "silver_white tempered_steel violet_white salt_white mirror_steel ice_white prism_white pearl_white moon_silver phosphor_white lithium_crimson "
             "quicksilver anodized_silver flare_white platinum_white chrome_prism xenon_flash bismuth_rainbow radium_glow iridium_white ombre_azure snow_white ombre_pink",
    "grey": "ash_gray iron_grey dark_iron pole_tipped stone_grey rain_grey wafer_iridescent lead_silver zinc_spangle pewter lead_blue titanium_tint meteor_nickel "
            "tungsten_ember selenium_ruby potash_lilac plutonium_ember",
    "red": "bright_red crimson wine_red deep_blood copper neon_red bromine_red dark_auburn burgundy scarlet",
    "orange": "flame_orange rust_orange tangerine ginger apricot persimmon",
    "pink": "sunset_pink rose_gold helium_peach cherry_pink magenta fuchsia hot_pink coral_pink",
    "purple": "royal_purple violet fluorite_violet argon_lilac permanganate neodymium_lavender lavender smoky_lilac vivid_purple amethyst ombre_violet",
    "blue": "navy ocean_blue royal_blue rain_blue glass_clear pastel_sky plasma_blue nitrogen_frost cobalt_blue ink_blue indigo sky_blue electric_blue cobalt",
    "teal": "cyan teal pale_aqua verdigris beryl_aqua turquoise",
    "green": "grass_green chlorine_green uranium_green arsenic_green jade_green mint emerald_green lime",
    "yellow": "lemon_yellow sunflower canary saffron butter_yellow",
}.items() for k in ks.split()}
EYE_FAMILY = {k: f for f, ks in {
    "brown": "black_brown chestnut_brown dark_brown grey_brown soft_brown",
    "amber": "gold honey amber sodium_yellow hazel pale_citrine rust_amber chartreuse",
    "green": "emerald forest_green leaf_green mint chlorophyll_green nickel_green",
    "blue": "sapphire ice_blue steel_blue sky_blue azure navy ion_blue radium_blue blue_flame cherenkov_blue",
    "grey": "silver_grey graphite_grey storm_grey",
    "purple": "violet lilac dichroic anodized_violet tyrian_purple",
    "red": "cinnabar crimson ruby",
    "teal": "teal aqua turquoise aquamarine",
    "pink": "rose peach",
    "orange": "ember coral apricot",
    "multi": "iridescent",
}.items() for k in ks.split()}
FAM_KO = {"black": "검정", "brown": "갈색", "blonde": "금발", "white": "흰·은", "grey": "회색", "red": "빨강", "orange": "주황", "pink": "분홍", "purple": "보라",
          "blue": "파랑", "teal": "청록", "green": "초록", "yellow": "노랑", "amber": "호박·금", "multi": "무지갯빛"}
CARD_FAM_MAX = 2   # 한 카드 여섯 자리에 같은 갈래 몇 번까지
CARD_FAM_FREE = {"hair": {"black"}, "eye": {"brown"}}   # 자연색은 카드 셈에서 뺀다 — 나라 사람의 1안 갈색 눈 · 검은 머리가 세 세계에 겹쳐도 된다(1안 · 2안 다른 갈래는 그대로)
EYE_NATURAL = {"brown", "green", "blue", "grey", "teal"}   # colors --make 가 1안 눈을 바꿀 때 고르는 갈래(분홍 · 주황 · 빨강 · 보라 눈은 2안에만)
SHARE_WARN = {"hair": 0.15, "eye": 0.22}   # 모두 자리 가운데 한 갈래 몫이 넘으면 알림
# colors --make 목표(588 자리 기준 — 넘치는 갈래 cap 아래로 · 모자란 갈래 floor 위로, 그림 없는 자리만 바꾼다)
COLOR_GOAL = {"hair": {"floor": {"orange": 24, "yellow": 20}, "cap": {"white": 80, "blue": 64, "grey": 56, "red": 54}},
              "eye": {"floor": {"teal": 45, "orange": 30, "pink": 32}, "cap": {"blue": 125}}}


def color_slots(doc):
    """(카드, 세계, 안, 몸, 머리 열쇠, 눈 열쇠, 그림 없나) — 1안 잠금은 어느 판, 2안 잠금은 새 판"""
    lock1, lock2 = locks()
    for key, w, body, _ in people_of(doc):
        for n in (1, 2):
            if n == 2 and not isinstance((body.get("look") or {}).get("alt"), dict):
                continue
            v = merged(body, n)
            yield key, w, n, body, v["silhouette"].get("hair_color"), v["face"].get("eye_color"), (key, w) not in (lock1 if n == 1 else lock2)


def color_errors(doc):
    """색 갈래 고루(2026-12-12) — (오류, 알림)"""
    errs, warns = [], []
    V = vocab()
    for axis, tab, F in (("hair_color", V["en"]["hair_color"], HAIR_FAMILY), ("eye_color", V["en"]["eye_color"], EYE_FAMILY)):
        miss = sorted(k for k in tab if k not in F)
        if miss:
            errs.append("%s 열쇠 %s 의 색 갈래가 없다 — tools/city-design.py %s 에 적는다" % (axis, " · ".join(miss), "HAIR_FAMILY" if axis == "hair_color" else "EYE_FAMILY"))
    rows = list(color_slots(doc))
    cards = collections.defaultdict(list)
    for r in rows:
        cards[r[0]].append(r)
    for i, axis, F in ((4, "머리", HAIR_FAMILY), (5, "눈", EYE_FAMILY)):
        for key, rs in cards.items():
            cnt = collections.Counter(F.get(r[i]) for r in rs)
            for fam, c in cnt.items():
                if fam and fam not in CARD_FAM_FREE["hair" if i == 4 else "eye"] and c > CARD_FAM_MAX and any(r[6] and F.get(r[i]) == fam for r in rs):
                    errs.append("%s %s 색 %s 갈래가 카드 여섯 자리에 %d번 — %d번까지(그림 없는 자리를 다른 갈래로, %s): %s" % (
                        key, axis, FAM_KO.get(fam, fam), c, CARD_FAM_MAX, COLORS_DATE,
                        ", ".join("%s %d안 %s" % (r[1], r[2], r[i]) for r in rs if F.get(r[i]) == fam)))
            per = collections.defaultdict(dict)
            for r in rs:
                per[r[1]][r[2]] = r
            for w, d in per.items():
                if 1 in d and 2 in d and d[2][6] and F.get(d[1][i]) == F.get(d[2][i]):
                    errs.append("%s %s %s 색 1안 %s · 2안 %s 가 같은 %s 갈래 — 2안은 다른 갈래로(%s)" % (key, w, axis, d[1][i], d[2][i], FAM_KO.get(F.get(d[1][i]), "?"), COLORS_DATE))
        n = len(rows)
        cnt = collections.Counter(F.get(r[i]) for r in rows)
        lim = SHARE_WARN["hair" if i == 4 else "eye"]
        for fam, c in cnt.most_common():
            if n and c > lim * n:
                warns.append("%s 색 %s 갈래가 %d/%d(%.1f%%) — %d%% 넘음(그린 자리 포함 · tools/city-design.py colors)" % (axis, FAM_KO.get(fam, fam), c, n, 100.0 * c / n, round(lim * 100)))
    return errs, warns


def colors_make(dry=False):
    """그림 없는 자리의 머리 · 눈 색을 갈래로 다시 나누기(2026-12-12) — (1) color_errors 오류를 풀고 (2) COLOR_GOAL 의 넘치는 갈래 → 모자란 갈래로.
    머리는 2안만(1안 화면 짧은 말 card_ko.look 은 손글이라 — 2안 card_ko.look_alt 의 색 말은 color_ko 로 고친다), 눈은 1안(EYE_KEEP 빼고) · 2안.
    갈래 안 열쇠는 적게 쓰인 것 → 해시. 바꿀 때마다 검사기 오류가 늘지 않아야 하고, 끝에 낱말 상한(over_cap)을 본다. why 끝에 한 토막"""
    doc = load()
    V = vocab()
    base = [e for e in check(doc)[0] if "갈래" not in e]
    assert not base, "검사기가 먼저 통과해야 한다(색 갈래 빼고):\n" + "\n".join(base[:5])
    en = V["en"]
    use = {"hair": collections.Counter(), "eye": collections.Counter()}
    for r in color_slots(doc):
        use["hair"][r[4]] += 1
        use["eye"][r[5]] += 1
    F = {"hair": HAIR_FAMILY, "eye": EYE_FAMILY}
    keyf = {"hair": ("silhouette", "hair_color"), "eye": ("face", "eye_color")}
    no_eye = set(YELLOW_EYES) | set(GOLDISH_EYES) | {"multi"}
    changed = {}   # (카드, 세계, 안, 축) → (옛 열쇠, 새 열쇠)

    def fam_count(ax):
        return collections.Counter(F[ax].get(r[4 if ax == "hair" else 5]) for r in color_slots(doc))

    def slots(ax):
        for key, w, n, body, h, e, und in color_slots(doc):
            if not und:
                continue
            if ax == "hair" and n != 2:
                continue
            if ax == "eye" and n == 1 and (key, w) in EYE_KEEP:
                continue
            yield key, w, n, body, (h if ax == "hair" else e)

    def box_of(body, n, ax):
        g = keyf[ax][0]
        return body["look"][g] if n == 1 else body["look"]["alt"].setdefault(g, {})

    def put(key, w, n, body, ax, old, new):
        box_of(body, n, ax)[keyf[ax][1]] = new
        if ax == "hair":
            ck = body.setdefault("card_ko", {})
            la, ok_, nk = ck.get("look_alt") or "", color_ko(en["hair_color"].get(old)), color_ko(en["hair_color"].get(new))
            if ok_ and la.startswith(ok_ + " "):
                la = (nk + " " if nk else "") + la[len(ok_) + 1:]
            elif not ok_ and nk:
                la = nk + " " + la
            ck["look_alt"] = la

    def nerr():
        return len(check(doc)[0])

    def attempt(key, w, n, body, ax, old, fams):
        """fams 차례대로 · 갈래 안은 적게 쓰인 열쇠부터 — 검사기 오류가 줄거나(줄여야 하면) 늘지 않는 첫 열쇠"""
        before = nerr()
        if ax == "eye" and n == 1:
            fams = [f for f in fams if f in EYE_NATURAL]
        for fam in fams:
            ks = sorted((k for k in en[keyf[ax][1]] if F[ax].get(k) == fam and k != old and not (ax == "eye" and k in no_eye)),
                        key=lambda k: (use[ax][k], hkey("%s|%s|%d|%s|%s" % (key, w, n, ax, k))))
            for k in ks:
                put(key, w, n, body, ax, old, k)
                if nerr() <= before:
                    use[ax][old] -= 1
                    use[ax][k] += 1
                    changed[(key, w, n, ax)] = (changed.get((key, w, n, ax), (old,))[0], k)
                    return k
                put(key, w, n, body, ax, k, old)
        return None

    def wanted(ax, cur_fam, avoid):
        g = COLOR_GOAL[ax]
        cnt = fam_count(ax)
        need = sorted((f for f in g["floor"] if cnt[f] < g["floor"][f]), key=lambda f: cnt[f] - g["floor"][f])
        rest = sorted((f for f in set(F[ax].values()) if f not in need and f not in g["cap"] and f not in ("amber", "multi")), key=lambda f: cnt[f])
        return [f for f in need + rest if f != cur_fam and f not in avoid]

    # (1) 걸린 자리 풀기 — 오류 글에 나온 그림 없는 자리
    for _ in range(3):
        errs = [e for e in color_errors(doc)[0] if "갈래가 없다" not in e]
        if not errs:
            break
        for ax, label in (("hair", "머리 색"), ("eye", "눈 색")):
            for key, w, n, body, cur in list(slots(ax)):
                bad = [e for e in color_errors(doc)[0] if e.startswith(key + " ") and label in e and ("%s %d안 %s" % (w, n, cur) in e or (n == 2 and e.startswith("%s %s %s" % (key, w, label))))]
                if not bad:
                    continue
                fam = F[ax].get(cur)
                card = [r for r in color_slots(doc) if r[0] == key]
                full = {f for f, c in collections.Counter(F[ax].get(r[4 if ax == "hair" else 5]) for r in card).items() if c >= CARD_FAM_MAX and f not in CARD_FAM_FREE[ax]}
                mine = {F[ax].get(r[4 if ax == "hair" else 5]) for r in card if r[1] == w and r[2] != n}
                attempt(key, w, n, body, ax, cur, wanted(ax, fam, full | mine))
    # (2) 넘치는 갈래 → 모자란 갈래
    for ax in ("hair", "eye"):
        g = COLOR_GOAL[ax]
        for key, w, n, body, cur in sorted(slots(ax), key=lambda s: hkey("%s|%s|%d|%s|move" % (s[0], s[1], s[2], ax))):
            cnt = fam_count(ax)
            fam = F[ax].get(cur)
            if fam not in g["cap"] or cnt[fam] <= g["cap"][fam]:
                continue
            need = [f for f in g["floor"] if cnt[f] < g["floor"][f]]
            if not need:
                break
            need.sort(key=lambda f: cnt[f] - g["floor"][f])
            card = [r for r in color_slots(doc) if r[0] == key]
            full = {f for f, c in collections.Counter(F[ax].get(r[4 if ax == "hair" else 5]) for r in card).items() if c >= CARD_FAM_MAX and f not in CARD_FAM_FREE[ax]}
            mine = {F[ax].get(r[4 if ax == "hair" else 5]) for r in card if r[1] == w and r[2] != n}
            attempt(key, w, n, body, ax, cur, [f for f in need if f not in full | mine])
    # 낱말 상한 — 넘는 자리는 되돌린다
    for n in (1, 2):
        who = sorted({(k, w) for (k, w, m, _) in changed if m == n})
        for k, w in over_cap(doc, who, n):
            for (kk, ww, m, ax), (old, new) in list(changed.items()):
                if (kk, ww, m) == (k, w, n):
                    body = [b for key, wo, b, _ in people_of(doc) if key == k and wo == w][0]
                    put(k, w, n, body, ax, new, old)
                    del changed[(kk, ww, m, ax)]
                    print("  낱말 상한 — %s %s %d안 %s 되돌림" % (k, w, n, ax))
    # why 한 토막
    for (key, w, n, ax), (old, new) in sorted(changed.items()):
        body = [b for k, wo, b, _ in people_of(doc) if k == key and wo == w][0]
        lk = body["look"]
        box = lk if n == 1 else lk["alt"]
        box["why"] = (box.get("why") or "") + " · %s 색 갈래 고루(%s) — %s %s(%s)→%s(%s)" % (
            COLORS_DATE, COLORS_QUOTE, keyf[ax][1], old, FAM_KO.get(F[ax].get(old)), new, FAM_KO.get(F[ax].get(new)))
    errs = check(doc)[0]
    left = [e for e in errs if "갈래" in e]
    assert not [e for e in errs if "갈래" not in e], "다시 나눈 뒤 다른 검사가 걸린다:\n" + "\n".join(e for e in errs if "갈래" not in e)
    if not dry:
        with open(os.path.join(ROOT, "data", "city-design.json"), "w", encoding="utf-8") as fo:
            fo.write(json.dumps(doc, ensure_ascii=False, indent=2) + "\n")
    print("색 갈래 고루%s — 머리 %d자리 · 눈 %d자리" % (" (--dry)" if dry else "", sum(1 for x in changed if x[3] == "hair"), sum(1 for x in changed if x[3] == "eye")))
    for (key, w, n, ax), (old, new) in sorted(changed.items()):
        print("  %s %s %d안 %s %s → %s (%s → %s)" % (key, w, n, ax, old, new, FAM_KO.get(F[ax].get(old)), FAM_KO.get(F[ax].get(new))))
    for e in left:
        print("  남은 오류: " + e)
    print("\n".join(color_report(doc)))


def color_report(doc):
    rows = list(color_slots(doc))
    out = []
    for i, axis, F in ((4, "머리", HAIR_FAMILY), (5, "눈", EYE_FAMILY)):
        for label, rs in (("모두", rows), ("그림 없는", [r for r in rows if r[6]])):
            c = collections.Counter(F.get(r[i], "?") for r in rs)
            out.append("%s 색 · %s %d자리: %s" % (axis, label, len(rs), " · ".join("%s %d(%.1f%%)" % (FAM_KO.get(k, k), v, 100.0 * v / len(rs)) for k, v in c.most_common())))
    return out


DIFFER = (("silhouette", "hair_color"), ("silhouette", "body"), ("face", "face_shape"), ("silhouette", "hair"))
WEAR = ("costume", "bold", "moderate", "low")
SHORT_SYMBOLS, SHORT_WORLD = 40, 20
# 우리 2안(2026-11-29) — 1안과 달라야 하는 칸(1안이 비운 칸은 2안도 비어도 된다). 나이는 그대로, 표정은 그대로여도 된다
ALT_FACE = ("impression", "skin_tone", "face_shape", "eyes", "eye_color", "brows", "nose", "lips", "eye_size", "eye_tilt", "mark", "cheeks", "eye_spacing", "eye_detail")
ALT_SIL = ("body", "hair", "hair_color", "bangs")
ALT_CLEAR = ("cheeks", "eye_spacing", "eye_detail")   # 2안에서 비울 수 있는 칸(빈 글 '')
ALT_HAIR = ("parting", "hair_length")   # 2안이 따로 정하는 칸(1안과 같아도 된다 · 비울 수 있다 — 그 안의 헤어스타일 · 앞머리에 맞게)
# ── 가르마 · 머리 길이(2026-11-29, core v10) ── 값은 lib/prompt-spec.js FACE_DESIGN.parting · hair_length 열쇠(tests/look-spec.cjs 가 어휘와 대조)
PARTING_KEYS = ("center", "off_center", "deep_side", "none")
LENGTH_KEYS = ("chin", "shoulder", "mid_back", "waist")
# 가르마가 보이는 앞머리 → 맞는 가르마. 여기 없는 앞머리(straight · curtain · parted · choppy · wispy · baby)는 가르마를 덮거나 이미 말한다 — 가르마 없음
PARTING_BANGS = {"none": PARTING_KEYS, "side_locks": PARTING_KEYS, "side_swept": ("off_center", "deep_side"), "one_eye": ("deep_side", "off_center"),
                 "asymmetric": ("off_center", "deep_side"), "swept_back": ("none", "center")}
# 헤어스타일이 가르마를 정하는 것 — 한쪽으로 넘긴 머리는 옆 가르마만, 통째로 넘긴 머리는 가르마 없음만
PARTING_HAIR = {"side_swept": ("off_center", "deep_side"), "undercut_sweep": ("deep_side", "off_center"), "asymmetric_bob": ("deep_side", "off_center"), "slicked_back": ("none",),
                "side_shaved_braid": ("deep_side", "off_center")}   # 한쪽을 민 머리(core v11)는 옆 가르마만
# 헤어스타일 글의 길이 낱말 — 하나라도 있으면 길이를 안 붙인다(「over one shoulder」 는 길이가 아니라서 shoulder 홀로는 안 센다)
LENGTH_WORDS = re.compile(r"\b(?:long|short|crop|cropped|bob|lob|pixie|(?:chin|cheek|shoulder|floor)-length|mid-back|waist|floor|knees?)\b", re.I)
# 길이 없는 헤어스타일(length_free) → 말이 되는 길이. () = 길이를 안 붙인다(올림머리 · 번 · 뿔 머리 — 푼 길이가 안 보인다). 새 길이 없는 열쇠가 생기면 여기 적는다(check 알림)
LENGTH_FIT = {
    "voluminous": ("shoulder", "mid_back", "waist"), "twin_tails": ("shoulder", "mid_back", "waist"), "wolf_cut": ("chin", "shoulder"), "shag_layers": ("chin", "shoulder"),
    "spiky_wild": ("chin", "shoulder"), "side_braid": ("mid_back", "waist"), "side_ponytail": ("mid_back", "waist"), "low_ponytail": ("shoulder", "mid_back", "waist"),
    "drill_curls": ("shoulder", "mid_back", "waist"), "lion_mane": ("shoulder", "mid_back", "waist"), "triple_tails": ("shoulder", "mid_back"),
    "high_ponytail": ("shoulder", "mid_back", "waist"), "french_braid": ("mid_back", "waist"),   # core v11(2026-11-29) — 새 열둘 가운데 길이 낱말이 없는 둘
    "updo_bun": (), "double_buns": (), "chignon": (), "messy_bun": (), "twin_loops": (), "cloud_updo": (), "tilted_bun": (), "slicked_back": (), "horn_locks": (),
}
_LENGTH_FREE = []


def length_free():
    """길이 낱말이 없는 헤어스타일 열쇠 — 도시 어휘(VOCAB_EN.hair 글)에서 코드로 뽑는다(한 번만 node 로 읽는다)"""
    if not _LENGTH_FREE:
        _LENGTH_FREE.append(frozenset(k for k, t in vocab()["en"]["hair"].items() if not LENGTH_WORDS.search(t or "")))
    return _LENGTH_FREE[0]


def hair_opts(sil):
    """그 안의 silhouette(합친 것) → (맞는 길이들, 맞는 가르마들)"""
    h, b = sil.get("hair"), sil.get("bangs")
    lengths = LENGTH_FIT.get(h, ()) if h in length_free() else ()
    keep = PARTING_HAIR.get(h, PARTING_KEYS)
    return tuple(lengths), tuple(p for p in PARTING_BANGS.get(b, ()) if p in keep)


def hair_errors(wh, body):
    """가르마 · 머리 길이 — 1안 · 2안(합친 것) 모두: 어휘 안 · 길이는 길이 없는 헤어스타일에 맞는 것만 · 가르마는 드러난 앞머리(와 헤어스타일)에 맞는 것만"""
    errs = []
    for n, v in enumerate(variants(body), 1):
        s, tag = v["silhouette"], "" if n == 1 else " 2안"
        lengths, partings = hair_opts(s)
        ln, pt = s.get("hair_length"), s.get("parting")
        if ln and ln not in LENGTH_KEYS:
            errs.append("%s%s silhouette.hair_length %r 는 어휘(%s)에 없다" % (wh, tag, ln, " · ".join(LENGTH_KEYS)))
        elif ln and ln not in lengths:
            errs.append("%s%s 머리 길이 %s 가 헤어스타일 %s 와 안 맞는다 — 길이 낱말이 없는 헤어스타일에 맞는 길이만(LENGTH_FIT: %s)" % (wh, tag, ln, s.get("hair"), " · ".join(lengths) or "길이 없음"))
        if pt and pt not in PARTING_KEYS:
            errs.append("%s%s silhouette.parting %r 는 어휘(%s)에 없다" % (wh, tag, pt, " · ".join(PARTING_KEYS)))
        elif pt and pt not in partings:
            errs.append("%s%s 가르마 %s 가 앞머리 %s · 헤어스타일 %s 와 안 맞는다 — 가르마가 보이는 앞머리에 맞는 것만(%s)" % (wh, tag, pt, s.get("bangs"), s.get("hair"), " · ".join(partings) or "가르마 없음"))
    return errs
# ── 의상 디테일(2026-11-29 사용자 「실루엣은 아까 위에 추천한거처럼 의상디테일 칸도 넣자」) ── 표는 lib/prompt-spec.js OUTFIT_DETAILS(세계마다 부위 여덟 × 여섯)
# worlds.<세계>.outfit_detail(1안) · outfit_detail_alt(2안, 2안이 있을 때만 — 2안이 있으면 반드시) = [열쇠, 열쇠]: 그 세계 표에 있고 · 부위가 다르고 · 그 안의 실루엣이 not_with 에 없고 ·
# 글에 그 세계 금지 낱말이 없다. 2안의 둘은 1안의 것과 하나도 겹치지 않는다. 살을 더 드러내는 것(skin)은 조립기가 노출 bold 일 때만 싣는다(검사는 그대로 둔다)
DETAIL_N = 2


def detail_rows(w):
    return {r["key"]: r for r in (vocab().get("det") or {}).get(w) or []}


def detail_errors(wh, w, body, ban):
    errs, rows = [], detail_rows(w)
    has_alt = isinstance(((body or {}).get("look") or {}).get("alt"), dict)
    if "outfit_detail_alt" in body and not has_alt:
        errs.append(wh + " outfit_detail_alt 는 2안(look.alt)이 있을 때만")
    if has_alt and "outfit_detail_alt" not in body:
        errs.append(wh + " 2안에 의상 디테일(outfit_detail_alt)이 없다 — python -I -X utf8 tools/city-design.py alt --redo")
    for f, sil, tag in (("outfit_detail", body.get("sil"), ""), ("outfit_detail_alt", body.get("sil_alt") or body.get("sil"), " 2안")):
        if f not in body:
            continue
        ks = body[f]
        if not isinstance(ks, list) or len(ks) != DETAIL_N or len(set(ks)) != DETAIL_N:
            errs.append("%s%s %s 는 서로 다른 열쇠 %d개 — %r" % (wh, tag, f, DETAIL_N, ks))
            continue
        bad = [k for k in ks if k not in rows]
        if bad:
            errs.append("%s%s %s %s 는 %s 의상 디테일 표에 없다" % (wh, tag, f, bad, w))
            continue
        if rows[ks[0]]["part"] == rows[ks[1]]["part"]:
            errs.append("%s%s 의상 디테일 둘이 같은 부위(%s)" % (wh, tag, rows[ks[0]]["part"]))
        for k in ks:
            if sil in (rows[k].get("not_with") or []):
                errs.append("%s%s 의상 디테일 %s 가 실루엣 %s 와 부딪친다(not_with)" % (wh, tag, k, sil))
            if banned_in(rows[k]["en"], ban):
                errs.append("%s%s 의상 디테일 %s 글에 그 세계 금지 낱말" % (wh, tag, k))
    if isinstance(body.get("outfit_detail"), list) and isinstance(body.get("outfit_detail_alt"), list) and set(body["outfit_detail"]) & set(body["outfit_detail_alt"]):
        errs.append("%s 2안 의상 디테일이 1안과 겹친다 — %s" % (wh, sorted(set(body["outfit_detail"]) & set(body["outfit_detail_alt"]))))
    return errs


# 눈 크기 · 눈꼬리가 눈 모양과 부딪치는 짝 — tests/look-spec.cjs CLASH 와 같다
CLASH = (("eye_size", "small", ("round_large", "almond_wide", "doe", "double_lid")), ("eye_size", "large", ("narrow_upturned", "phoenix", "monolid_long", "fox")),
         ("eye_tilt", "down", ("narrow_upturned", "phoenix", "cat", "fox")), ("eye_tilt", "up", ("droopy_soft",)))


def merged(body, v=1):
    """세계 몸 → 그 안(1안 · 2안)의 { face, silhouette, sil }. lib/prompt-city.js variantBody 와 같은 합치기 — 2안의 빈 글('')은 그 칸을 지운다"""
    lk = (body or {}).get("look") or {}
    out = {"face": dict(lk.get("face") or {}), "silhouette": dict(lk.get("silhouette") or {}), "sil": (body or {}).get("sil"), "chest": (body or {}).get("chest")}
    if v != 2 or not isinstance(lk.get("alt"), dict):
        return out
    for g in ("face", "silhouette"):
        for k, val in ((lk["alt"].get(g) or {}) if isinstance(lk["alt"].get(g), dict) else {}).items():
            if val in ("", None):
                out[g].pop(k, None)
            else:
                out[g][k] = val
    out["sil"] = body.get("sil_alt") or body.get("sil")
    out["chest"] = body.get("chest_alt")   # 가슴 재단 2안(2026-12-09) — 1안 chest 를 물려받지 않는다
    return out


def variants(body):
    """그 사람의 안 — [1안] 또는 [1안, 2안]"""
    return [merged(body, 1)] + ([merged(body, 2)] if isinstance(((body or {}).get("look") or {}).get("alt"), dict) else [])


def pick_of(body, world):
    """고른 안 — look.pick = {<세계>: 2} 이고 2안이 있으면 2, 아니면 1"""
    p = ((body or {}).get("look") or {}).get("pick")
    v = p.get(world) if isinstance(p, dict) else None
    return 2 if v == 2 and isinstance(((body or {}).get("look") or {}).get("alt"), dict) else 1


def alt_errors(wh, w, body, people):
    """2안 한 사람의 꼴 · 1안과 다름 · 부딪침 · 주근깨 · 옷의 꼴 · 고른 안"""
    errs = []
    lk = body.get("look") or {}
    p = lk.get("pick")
    if p is not None:
        if not isinstance(p, dict) or set(p) != {w} or p.get(w) not in (1, 2):
            errs.append("%s look.pick 은 {%r: 1 | 2} — %r" % (wh, w, p))
        elif p.get(w) == 2 and not isinstance(lk.get("alt"), dict):
            errs.append(wh + " look.pick 이 2 인데 2안(look.alt)이 없다")
    a = lk.get("alt")
    if a is None:
        if body.get("sil_alt") or ((body.get("card_ko") or {}).get("look_alt")):
            errs.append(wh + " sil_alt · card_ko.look_alt 는 2안(look.alt)이 있을 때만")
        return errs
    if not isinstance(a, dict) or not isinstance(a.get("face"), dict) or not isinstance(a.get("silhouette"), dict):
        return errs + [wh + " look.alt 는 { face, silhouette, why } — 1안과 다른 값만"]
    for g, allowed in (("face", ALT_FACE + ("expr",)), ("silhouette", ALT_SIL + ALT_HAIR)):
        for f, val in a[g].items():
            if f not in allowed:
                errs.append("%s look.alt.%s 의 %r 는 2안이 바꾸는 칸이 아니다(나이는 그대로)" % (wh, g, f))
            elif val == "" and f not in ALT_CLEAR + ALT_HAIR:
                errs.append("%s look.alt.%s.%s 는 비울 수 없다" % (wh, g, f))
            elif val != "" and (not isinstance(val, str) or not KEY.match(val.replace("_", ""))):
                errs.append("%s look.alt.%s.%s 값은 소문자 열쇠 — %r" % (wh, g, f, val))
    if not (a.get("why") or "").strip():
        errs.append(wh + " look.alt.why 가 비었다")
    one, two = merged(body, 1), merged(body, 2)
    for g, fields in (("face", ALT_FACE), ("silhouette", ALT_SIL)):
        for f in fields:
            v1 = one[g].get(f)
            if v1 and two[g].get(f) == v1:
                errs.append("%s 2안 %s.%s 가 1안과 같다(%s) — 2안은 얼굴 · 머리 · 머리색 · 체형이 다 다르다" % (wh, g, f, v1))
    for f in LOOK["face"]:
        if not two["face"].get(f):
            errs.append("%s 2안 face.%s 가 비었다" % (wh, f))
    for f in LOOK["silhouette"]:
        if not two["silhouette"].get(f):
            errs.append("%s 2안 silhouette.%s 가 비었다" % (wh, f))
    if body.get("sil_alt") not in SIL_KEYS.get(w, ()) or body.get("sil_alt") == body.get("sil"):
        errs.append("%s sil_alt(2안 옷의 꼴)가 없거나 그 세계 실루엣 표에 없거나 1안과 같다 — %r" % (wh, body.get("sil_alt")))
    t = ((body.get("card_ko") or {}).get("look_alt") or "").strip()
    if not t or len(t) > SHORT_WORLD:
        errs.append("%s card_ko.look_alt(2안 화면 짧은 말)가 비었거나 %d자 넘음" % (wh, SHORT_WORLD))
    f2 = two["face"]
    for axis, v, shapes in CLASH:
        if f2.get(axis) == v and f2.get("eyes") in shapes:
            errs.append("%s 2안 %s %s 가 눈 모양 %s 와 부딪친다" % (wh, axis, v, f2.get("eyes")))
    if f2.get("cheeks") and f2["cheeks"] not in CHEEK_OF.get(f2.get("face_shape"), ()):
        errs.append("%s 2안 광대 %s 가 얼굴형 %s 에 안 맞는다(CHEEK_OF)" % (wh, f2["cheeks"], f2.get("face_shape")))
    if f2.get("eye_detail") == "heavy_lids" and f2.get("eyes") in ("doe", "round_large", "sleepy"):
        errs.append(wh + " 2안 무거운 눈꺼풀이 큰 눈 · 반쯤 감긴 눈과 겹친다")
    if f2.get("eye_detail") == "heavy_lids" and lids_stack(f2) > LIDS_MAX:
        errs.append("%s 2안 무거운 눈꺼풀에 눈을 작게 하는 값이 %d개 겹친다(작은 눈 · 처진 눈꼬리 · 처진 · 졸린 눈 · 반쯤 감긴 인상 — %d개까지)" % (wh, lids_stack(f2), LIDS_MAX))
    if people in NO_FRECKLES and f2.get("mark") in ("freckles", "sun_kissed"):
        errs.append("%s 2안 동양 쪽(%s) 사람에 주근깨 · 해 탄 볼" % (wh, people))
    return errs


def banned_in(text, banned):
    return [b for b in banned if re.search(r"\b" + re.escape(b.lower()) + r"\b", (text or "").lower())]


def _sil_keys():
    """lib/prompt-spec.js 의 세계별 실루엣 열쇠(SILHOUETTES = { fantasy: FANTASY_SILHOUETTES, … })"""
    import re as _re
    src = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib", "prompt-spec.js"), encoding="utf-8").read()
    out = {}
    for w, name in (("fantasy", "FANTASY"), ("steampunk", "STEAMPUNK"), ("cyberpunk", "CYBERPUNK")):
        m = _re.search(r"var " + name + r"_SILHOUETTES = \[(.*?)\n  \];", src, _re.S)
        out[w] = tuple(_re.findall(r"key: '([a-z_]+)'", m.group(1))) if m else ()
    return out


SIL_KEYS = _sil_keys()


def check(doc, extra=True):
    """extra=False 는 soften_errors(2026-12-10) 없이 — soften 이 한 칸씩 바꿀 때 그 도시 꼴만 본다"""
    errs, warns = [], []

    def en(where, s, least=40):
        s = (s or "").strip() if isinstance(s, str) else ""
        if len(s) < least:
            errs.append("%s — 영어 글이 짧다(%d자, %d자 이상)" % (where, len(s), least))
        if HANGUL.search(s):
            errs.append("%s — 영어 칸에 한국어" % where)

    v = doc.get("vocab") or {}
    if v.get("worlds") != WORLDS:
        errs.append("vocab.worlds 는 fantasy · steampunk · cyberpunk 셋 — %r" % (v.get("worlds"),))
    markers, wear, wko = v.get("markers") or {}, v.get("wear") or {}, v.get("world_ko") or {}
    for w in WORLDS:
        if not (wko.get(w) or "").strip():
            errs.append("vocab.world_ko.%s 가 비었다" % w)
        m = markers.get(w) or {}
        ko, ens, ban = m.get("ko") or [], m.get("en") or [], m.get("banned_en")
        if not 8 <= len(ens) <= 12:
            errs.append("vocab.markers.%s.en 은 8~12개 — %d" % (w, len(ens)))
        if len(ko) != len(ens):
            errs.append("vocab.markers.%s ko(%d) · en(%d) 수가 다르다" % (w, len(ko), len(ens)))
        for s in ens:
            en("vocab.markers.%s.en %r" % (w, s), s, 3)
        if not isinstance(ban, list):
            errs.append("vocab.markers.%s.banned_en 이 목록이 아니다" % w)
            ban = []
        if w == "cyberpunk":
            if ban:
                errs.append("vocab.markers.cyberpunk.banned_en 은 빈 배열")
        elif len(ban) < 10:
            errs.append("vocab.markers.%s.banned_en 은 10개 이상 — %d" % (w, len(ban)))
        if w == "steampunk" and not any("neon" in b for b in ban):
            errs.append("vocab.markers.steampunk.banned_en 에 neon 이 없다")
        for s in ens:
            if banned_in(s, ban):
                errs.append("vocab.markers.%s 표지 %r 에 금지 낱말" % (w, s))
        wr = wear.get(w) or {}
        for k in WEAR:
            en("vocab.wear.%s.%s" % (w, k), wr.get(k), 30)
        cw = (v.get("casual_world") or {}).get(w) or {}
        for k in ("en", "guard_en"):
            en("vocab.casual_world.%s.%s" % (w, k), cw.get(k), 40)
        if banned_in(cw.get("en"), ban or []):
            errs.append("vocab.casual_world.%s.en 에 그 세계 금지 낱말 %s" % (w, banned_in(cw.get("en"), ban or [])))
    for w in list(markers) + list(wear):
        if w not in WORLDS:
            errs.append("vocab 의 %r 는 아는 세계가 아니다" % w)

    def worlds_check(here, ws, people=""):
        if sorted(ws) != sorted(WORLDS):
            errs.append(here + " worlds 는 세 세계 다 — %r" % sorted(ws))
        for w, body in ws.items():
            if w not in WORLDS:
                return
            wh = here + " " + w
            if not (body.get("ko") or "").strip():
                errs.append(wh + " ko 가 비었다")
            en(wh + " en", body.get("en"))
            sc = body.get("scenes")
            if not isinstance(sc, list) or len(sc) != 3:
                errs.append(wh + " scenes 는 셋")
                sc = sc if isinstance(sc, list) else []
            seen = set()
            for r in sc:
                rk = (r or {}).get("key")
                if not rk or not KEY.match(rk) or rk in seen:
                    errs.append(wh + " scenes 열쇠 %r 가 꼴이 아니거나 겹친다" % rk)
                seen.add(rk)
                if not (r.get("ko") or "").strip():
                    errs.append(wh + " scenes.%s ko 가 비었다" % rk)
                en(wh + " scenes.%s en" % rk, r.get("en"), 12)
            lk = body.get("look") or {}
            for grp, need in LOOK.items():
                box = lk.get(grp) or {}
                for f in need:
                    if not box.get(f):
                        errs.append("%s look.%s.%s 가 비었다" % (wh, grp, f))
                for f, val in box.items():
                    if f not in need and f not in FACE_DESIGN[grp]:
                        errs.append("%s look.%s 의 %r 는 모르는 칸" % (wh, grp, f))
                    elif not isinstance(val, str) or not KEY.match(val.replace("_", "")):
                        errs.append("%s look.%s.%s 값은 소문자 열쇠 — %r" % (wh, grp, f, val))
            if not (lk.get("why") or "").strip():
                errs.append(wh + " look.why 가 비었다")
            # 나이는 어린 쪽만(2026-11-23 사용자 「그냥 다 동안이나 20대초중반으로 맞춰주면 안되나」 · 2026-12-06 열아홉 · 동안) — 몫은 아래 age_warns(알림)
            if (lk.get("face") or {}).get("age") not in AGES:
                errs.append("%s look.face.age 는 %s 가운데 하나 — %r" % (wh, " · ".join(AGES), (lk.get("face") or {}).get("age")))
            for v, fc in ((1, lk.get("face") or {}), (2, dict(lk.get("face") or {}, **(((lk.get("alt") or {}).get("face")) or {})))):
                if v == 2 and not lk.get("alt"): continue
                for e in dark_lip_errs(fc):
                    errs.append("%s %d안 어두운 피부(%s)에 %s — 보통 · 얇은 입술, 누드 · 연한 입술로" % (wh, v, fc.get("skin_tone"), e))
            if people in NO_FRECKLES and ((lk.get("face") or {}).get("mark") == "freckles" or "주근깨" in (lk.get("why") or "") or "freckl" in json.dumps(body, ensure_ascii=False).lower()):
                errs.append(wh + " 동양 쪽(%s) 사람에 주근깨 — 다른 표시(mark)로" % people)
            # 옷의 꼴 — 세계별 실루엣 한 칸(2026-11-20 사용자 「안에 입는옷은 다 똑같아보이는데」 → 「응 바꿔줘」). 열쇠는 lib/prompt-spec.js 의 그 세계 *_SILHOUETTES
            if body.get("sil") not in SIL_KEYS.get(w, ()):
                errs.append("%s sil 이 없거나 그 세계 실루엣 표에 없다 — %r" % (wh, body.get("sil")))
            en(wh + " hold.en", (body.get("hold") or {}).get("en"), 12)
            mo = body.get("motif")
            if not isinstance(mo, dict) or not (mo.get("ko") or "").strip():
                errs.append(wh + " motif 가 없다(도시 상징을 실은 옷 · 장신구 한 줄)")
            en(wh + " motif.en", (mo or {}).get("en"), 30)
            ck = body.get("card_ko") or {}
            for f in ("look", "motif"):
                t = ck.get(f).strip() if isinstance(ck.get(f), str) else ""
                if not t or len(t) > SHORT_WORLD:
                    errs.append("%s card_ko.%s(화면 짧은 말)가 비었거나 %d자 넘음 — %d자" % (wh, f, SHORT_WORLD, len(t)))
            ban = (markers.get(w) or {}).get("banned_en") or []
            # 도시별로 Avoid 줄에서만 빼는 금지 낱말(2026-11-21 베이징) — 그 세계 banned_en 에 있는 낱말만. 글 검사는 그대로(빼도 글엔 쓰지 않는다)
            for u in (body.get("own_vocab") or {}).get("unban_en") or []:
                if u not in ban:
                    errs.append("%s own_vocab.unban_en %r 는 그 세계 banned_en 에 없다" % (wh, u))
            texts =[body.get("en"), (body.get("hold") or {}).get("en"), (mo or {}).get("en")] + [(r or {}).get("en") for r in sc]
            for t in texts:
                hit = banned_in(t, ban)
                if hit:
                    errs.append("%s 글에 그 세계 금지 낱말 %s" % (wh, hit))
            for n, mv in enumerate(variants(body), 1):
                if mv["face"].get("face_shape") in NO_FACE:
                    errs.append("%s %d안 얼굴형 %s 는 이 공방에서 안 쓴다(NO_FACE — 2026-12-01) — python -I -X utf8 tools/city-design.py reshape" % (wh, n, mv["face"]["face_shape"]))
            errs.extend(alt_errors(wh, w, body, people))
            errs.extend(hair_errors(wh, body))
            errs.extend(detail_errors(wh, w, body, ban))
        # 세 세계는 다른 사람 — 2안이 있으면 1안 · 2안 어느 짝으로 골라도(2026-11-29)
        V = [variants(ws.get(w)) if isinstance(ws.get(w), dict) else [merged({}, 1)] for w in WORLDS]
        for combo in itertools.product(*[list(enumerate(x, 1)) for x in V]):
            tag = "" if all(n == 1 for n, _ in combo) else " (%s)" % " · ".join("%s %d안" % (w, n) for w, (n, _) in zip(WORLDS, combo))
            looks = [x for _, x in combo]
            for grp, f in DIFFER:
                vals = [(l.get(grp) or {}).get(f) for l in looks]
                if len(set(vals)) < len(vals):
                    e = "%s 세 세계가 다른 사람이 아니다%s — look.%s.%s %r" % (here, tag, grp, f, vals)
                    if e not in errs:
                        errs.append(e)
            far = [f for f in FACE_KEYS if len({(l.get("face") or {}).get(f) for l in looks}) == len(WORLDS)]
            if len(far) < FACE_DIFF_MIN:
                errs.append("%s 세 세계 얼굴 칸 가운데 세계마다 다른 것이 %d개뿐(%d개 이상)%s — %s" % (here, len(far), FACE_DIFF_MIN, tag, "·".join(far) or "없음"))

    cities = doc.get("cities") or []
    keys = [c.get("key") for c in cities]
    if keys != CITY_KEYS:
        errs.append("cities 열쇠가 계획 목록과 다르다 — %r" % keys)
    undecided = 0
    for c in cities:
        k = c.get("key")
        here = "도시 %r" % k
        if not k or not KEY.match(k):
            errs.append(here + " 열쇠는 소문자 · 숫자만")
        for col in ("ko", "en", "country", "persona"):
            if not (c.get(col) or "").strip():
                errs.append(here + " %s 가 비었다" % col)
        pp = c.get("people")
        if not isinstance(pp, dict) or not (pp.get("ko") or "").strip() or not (pp.get("en") or "").strip() or HANGUL.search(pp.get("en") or ""):
            errs.append(here + " people { ko, en } 이 없거나 비었다(그 나라 사람 — en 은 한국어 없이 한 낱말)")
        for col, lim in (("lat", 90), ("lon", 180)):
            x = c.get(col)
            if not isinstance(x, (int, float)) or isinstance(x, bool) or not -lim <= x <= lim:
                errs.append(here + " %s 가 범위 밖 — %r" % (col, x))
            elif round(x, 2) != x:
                errs.append(here + " %s 는 소수 둘째 자리까지 — %r" % (col, x))
        if not URL.match(c.get("latlon_src") or ""):
            errs.append(here + " latlon_src 가 주소가 아니다")
        pal = c.get("palette") or {}
        if not (pal.get("en") or "").strip() or HANGUL.search(pal.get("en") or ""):
            errs.append(here + " palette.en 이 비었거나 한국어")
        hx = pal.get("hex") or []
        if not 2 <= len(hx) <= 3 or not all(isinstance(h, str) and HEX.match(h) for h in hx):
            errs.append(here + " palette.hex 는 #RRGGBB 2~3개 — %r" % (hx,))
        sy = c.get("symbols") or []
        if not 3 <= len(sy) <= 5:
            errs.append(here + " symbols 는 3~5개 — %d" % len(sy))
        for i, s in enumerate(sy):
            if not (s.get("ko") or "").strip():
                errs.append(here + " symbols[%d].ko 가 비었다" % i)
            en(here + " symbols[%d].en" % i, s.get("en"), 3)
            if not URL.match(s.get("src") or ""):
                errs.append(here + " symbols[%d].src 가 주소가 아니다" % i)
        ws = c.get("worlds")
        if not isinstance(ws, dict):
            errs.append(here + " worlds 는 {}(미정) 이거나 세 세계")
            continue
        if not ws:
            undecided += 1
            if c.get("landmarks"):
                errs.append(here + " 설계 미정(worlds {})인데 landmarks 가 있다 — 랜드마크는 설계된 도시에만")
            continue
        line = (c.get("card_ko") or {}).get("symbols")
        line = line.strip() if isinstance(line, str) else ""
        if not line or len(line) > SHORT_SYMBOLS:
            errs.append(here + " card_ko.symbols(상징 한 줄)가 비었거나 %d자 넘음 — %d자" % (SHORT_SYMBOLS, len(line)))
        for part in [x.strip() for x in line.split(" · ") if x.strip()]:
            if not any((s.get("ko") or "").startswith(part) for s in sy):
                errs.append(here + " card_ko.symbols 의 %r 가 symbols[].ko 머리에 없다(지어내지 않는다)" % part)
        worlds_check(here, ws, (c.get("people") or {}).get("en") or "")
        lms = c.get("landmarks") or []
        seen_lm = set()
        for l in lms:
            lk = l.get("key")
            lh = here + " 랜드마크 %r" % lk
            if not lk or not KEY.match(lk) or lk in seen_lm:
                errs.append(lh + " 열쇠는 소문자 · 숫자만('-' · '_' 없음)이고 도시 안에서 겹치지 않는다")
            seen_lm.add(lk)
            for col in ("ko", "en", "persona"):
                if not (l.get(col) or "").strip():
                    errs.append(lh + " %s 가 비었다" % col)
            if not URL.match(l.get("src") or ""):
                errs.append(lh + " src 가 주소가 아니다")
            # 좌표(2026-11-24 — 도시 무대의 작은 지도)는 고를 수 있는 칸: 있으면 lat · lon 둘 다 숫자(소수 넷째 자리까지) · 도시에서 LANDMARK_NEAR 도 안 · latlon_src 주소.
            # 한 자리에 없는 것(해치 같은 상징)은 비워 둔다 — 지어내지 않는다
            has = [col for col in ("lat", "lon", "latlon_src", "latlon_note") if col in l]
            if has:
                for col in ("lat", "lon"):
                    x = l.get(col)
                    if not isinstance(x, (int, float)) or isinstance(x, bool):
                        errs.append(lh + " %s 가 숫자가 아니다 — %r(좌표는 lat · lon · latlon_src 셋이 같이)" % (col, x))
                    elif round(x, 4) != x:
                        errs.append(lh + " %s 는 소수 넷째 자리까지 — %r" % (col, x))
                    elif isinstance(c.get(col), (int, float)) and abs(x - c[col]) > LANDMARK_NEAR:
                        errs.append(lh + " %s %r 가 도시(%r)에서 %.1f도 넘게 떨어졌다" % (col, x, c[col], LANDMARK_NEAR))
                if not URL.match(l.get("latlon_src") or ""):
                    errs.append(lh + " latlon_src 가 주소가 아니다(좌표를 둘 때는 근거 주소도)")
                if "latlon_note" in l and not (isinstance(l["latlon_note"], str) and l["latlon_note"].strip()):
                    errs.append(lh + " latlon_note 가 비었다")
            lw = l.get("worlds")
            if not isinstance(lw, dict) or not lw:
                errs.append(lh + " worlds 는 세 세계 다")
                continue
            worlds_check(lh, lw, (c.get("people") or {}).get("en") or "")
            for w in WORLDS:
                for n1, mv in enumerate(variants(lw.get(w) or {}), 1):
                    mine = mv["face"]
                    for other, ow in [(here, ws)] + [("랜드마크 %r" % o.get("key"), o.get("worlds") or {}) for o in lms if o is not l and o.get("key") in seen_lm]:
                        for n2, tv in enumerate(variants(ow.get(w) or {}), 1):
                            diff = [f for f in FACE_KEYS if mine.get(f) != tv["face"].get(f)]
                            if len(diff) < FACE_DIFF_MIN:
                                tag = "" if n1 == n2 == 1 else " (%d안 · %d안)" % (n1, n2)
                                errs.append("%s %s 얼굴이 %s 과 칸 %d개만 다르다(%d개 이상)%s" % (lh, w, other, len(diff), FACE_DIFF_MIN, tag))
    # 2안의 다섯 얼굴 칸 조합은 다른 누구(1안 · 2안)와도 같지 않다(외형 문구 늘리기와 같은 규칙)
    combos = {}
    for key, w, body, _ in people_of(doc):
        for n, v in enumerate(variants(body), 1):
            combos.setdefault(tuple(v["face"].get(k) for k in FACE_KEYS), []).append((key, w, n))
    for who in combos.values():
        if len(who) > 1 and any(n == 2 for _, _, n in who):
            errs.append("2안 얼굴 다섯 칸 조합이 남과 같다 — %s" % ", ".join("%s %s %d안" % x for x in who))
    # 각진 얼굴 + 아이 같은 값 겹침(2026-12-02) — 안 그린 설계(1안: 어느 판에도 그림 없음 · 2안: 새 판에 그림 없음)는 오류, 그린 설계는 알림
    for key, w, body, _ in people_of(doc):
        for n, v in enumerate(variants(body), 1):
            if child_clash(v["face"], v["silhouette"]):
                drawn = (key, w) in locks()[n - 1]
                (warns if drawn else errs).append("%s %s %d안 아이 같은 값 겹침 — 얼굴형 %s 에 %s(%s)%s" % (
                    key, w, n, v["face"].get("face_shape"), " · ".join(child_hits(v["face"], v["silhouette"])),
                    "각진 얼굴은 %d개까지" % CHILD_MAX_ANGULAR if v["face"].get("face_shape") in CHILD_ANGULAR else "%d개까지" % CHILD_MAX,
                    " — 그린 설계라 둔다(사용자가 부탁하면 child --drawn — 그 칸만)" if drawn else " — python -I -X utf8 tools/city-design.py child"))
    if undecided:
        warns.append("설계 미정(worlds {}) 도시 %d곳" % undecided)
    warns += age_warns(doc)   # 나이 몫(2026-12-06)
    ye, yw = yellow_errors(doc)   # 눈 색 노란 계열 몫(2026-12-02)
    errs += ye
    warns += yw
    ce, cw = color_errors(doc)   # 머리 · 눈 색 갈래 고루(2026-12-12)
    errs += ce
    warns += cw
    pe, pw = pal_errors(doc)   # 2안 색 구성(2026-12-07)
    errs += pe
    warns += pw
    errs += chest_errors(doc)   # 가슴 재단(2026-12-09)
    if extra:
        errs += soften_errors(doc)   # 센 얼굴 낱말 · 인상 · 볼 · 디자인 아이디어(2026-12-10) — 새 판에 그림 없는 사람만
    miss = sorted(length_free() - set(LENGTH_FIT))
    if miss:
        warns.append("길이 낱말이 없는 헤어스타일 %s 가 LENGTH_FIT 에 없다 — 길이를 안 붙인다(맞는 길이를 적어 둔다)" % " · ".join(miss))
    return errs, warns


def people_of(doc):
    """(카드 열쇠, 세계, 세계 몸, 나라 사람) — 도시 · 랜드마크 모두"""
    out = []
    for c in doc.get("cities") or []:
        for card in [c] + (c.get("landmarks") or []):
            key = c["key"] if card is c else c["key"] + "-" + card["key"]
            for w, body in (card.get("worlds") or {}).items():
                if isinstance(body, dict):
                    out.append((key, w, body, (c.get("people") or {}).get("en") or ""))
    return out


# ── 외형 문구 늘리기(2026-11-29) ─────────────────────────────────────────────────────
# 사용자 「얼굴이 다 비슷비슷한 느낌」 → 시험 → 「e넣고 2번만 먼저하자」 → 「보조개는 없는게 낫겠어. 나머지는 넣어줘.」(core v9, 삼국지 공방 dd2ff49 를 옮김).
# 그림이 하나도 없는 사람(data/img.json 에 그 카드 · 세계 그림이 없는 것)만 — 그린 사람은 기록 · 지시문과 맞아야 해 그대로.
# 설계 의도(why)를 해치지 않게 비슷한 옛 값만 새 값으로 다듬고(REFINE — 카드 · 세계 열쇠로 정한 몫만), 새 칸 셋은 얼굴형 · 인상에 맞춰 더한다.
# 다듬은 뒤 검사기(check)가 걸리거나 다섯 얼굴 칸 조합이 다른 사람과 같아지면 그 한 칸은 되돌린다.
REFINE = {   # 칸: {옛 값: [(새 값, 몫 %)]} — 도시 어휘(game 표)에 있는 옛 값만
    "eyes": {"narrow_upturned": [("fox", 50)], "round_large": [("doe", 60)], "almond_wide": [("double_lid", 40)], "droopy_soft": [("sleepy", 35)]},
    # face_shape round → baby_face(50%) 는 2026-12-01 뺐다(NO_FACE — 그때 바뀐 1안은 reshape 가 다시 골랐다)
    "brows": {"straight_thick": [("straight_short", 35)], "angled_sharp": [("thick_arched", 35)], "arched_thin": [("faint", 30)], "soft_round": [("faint", 20)]},
    "nose": {"small_button": [("snub", 50)], "straight_narrow": [("pointed_tip", 40)]},
    "lips": {"heart_full": [("m_lip", 40)], "small_bow": [("m_lip", 25), ("cat_mouth", 20)], "thin_long": [("downturned", 30)], "wide_smile": [("cat_mouth", 35)]},
    "mark": {"bare": [("sun_kissed", 30)], "blush": [("sun_kissed", 30)], "mole_eye": [("mole_cheek", 30)]},
}
# 광대 — 얼굴형 글에 이미 볼 · 광대가 있는 것(round · diamond · inverted_triangle · angular)은 더하지 않는다
CHEEK_OF = {"heart": ["high", "full"], "v_line": ["lean"], "long": ["lean", "high"], "square_soft": ["high", "lean", "full"], "oval": ["high", "full", "lean"],
            "diamond": ["lean", "full"]}   # 2026-12-10 하트 · 각진 얼굴 + 통통한 볼, 다이아 · 각진 얼굴 + 팬 볼(도시 r2 GPT 가 이긴 그림 조합 — heart·full 7, diamond·lean 5, square_soft·lean 4, diamond·full 3, square_soft·full 2)
SOFT_IMP = {"cute", "innocent", "cheerful", "soft", "shy", "coquettish", "boyish", "dreamy", "wistful"}
SHARP_IMP = {"sharp", "fierce", "icy", "cool", "stoic", "haughty", "femme_fatale", "rugged", "regal"}
LIDS_IMP = {"languid", "decadent", "seductive", "mature", "femme_fatale", "mysterious", "provocative", "glamorous"}
# 눈 크기 · 눈꼬리가 눈 모양과 부딪치면 고친다(tests/look-spec.cjs CLASH 와 같은 짝 + 새 눈)
EYE_SIZE_FIX = {("small", "round_large"): "large", ("small", "almond_wide"): "medium", ("large", "narrow_upturned"): "medium", ("large", "phoenix"): "medium",
                ("large", "monolid_long"): "medium", ("small", "doe"): "large", ("large", "fox"): "medium", ("small", "double_lid"): "medium"}
EYE_TILT_FIX = {("down", "narrow_upturned"): "up", ("down", "phoenix"): "up", ("down", "cat"): "up", ("up", "droopy_soft"): "down", ("down", "fox"): "up"}


def hkey(s):
    import hashlib
    return int(hashlib.sha1(s.encode("utf-8")).hexdigest()[:8], 16)


def refine(axis, v, key):
    r = hkey(key + "|" + axis) % 100
    for new, pct in REFINE.get(axis, {}).get(v, []):
        if r < pct:
            return new
        r -= pct
    return v


def default_style():
    with open(os.path.join(ROOT, "data", "style.json"), encoding="utf-8") as f:
        return json.load(f)["default"]


def drawn_set(any_edition=False):
    """그림이 하나라도 있는 (카드 열쇠, 세계) — data/img.json 세계 칸 아무 그림(세계 그림 · 일상컷 · 전경).
    기본은 **기본 화풍(새 판)의 그림만**(2026-11-29 기본 화풍 새 판 kr_drawn_rim_dewy_r2 — 사용자 「2안을 추가 했으니 1안은 그대로 두고, 2안만 설계쪽에 추가하는걸로 하자」):
    옛 판 그림은 더는 설계를 잠그지 않는다 — 2안(alt · hair 의 2안)은 새 판에 그림이 없으면 짓는다.
    any_edition=True 는 화풍 아무거나 — 1안 잠금(reface · hair 의 1안): 옛 판에서라도 그린 사람의 1안은 그대로 둔다"""
    with open(os.path.join(ROOT, "data", "img.json"), encoding="utf-8") as f:
        img = json.load(f).get("img") or {}
    want = None if any_edition else default_style()
    return {(k, w) for k, v in img.items() for sk, st in (v.get("byStyle") or {}).items() if want is None or sk == want
            for w, fw in (st.get("byForm") or {}).items() if fw}


def reface():
    doc = load()
    drawn = drawn_set(any_edition=True)   # 1안만 고친다 — 옛 판에서라도 그린 사람은 그대로(2026-11-29)
    people = []   # (카드 열쇠, 세계, 몸, 나라 사람)
    for c in doc["cities"]:
        for card in [c] + (c.get("landmarks") or []):
            key = c["key"] if card is c else c["key"] + "-" + card["key"]
            for w, body in (card.get("worlds") or {}).items():
                people.append((key, w, body, (c.get("people") or {}).get("en") or ""))
    combo = lambda f: tuple(f.get(k) for k in FACE_KEYS)
    todo = [p for p in people if (p[0], p[1]) not in drawn and not p[2]["look"].get("reface")]
    assert not check(doc)[0], "검사기가 먼저 통과해야 한다 — python -I -X utf8 tools/city-design.py check"
    cnt, nwho = {}, 0
    for key, w, body, ppl in todo:
        lk = body["look"]; f = lk["face"]; imp = f.get("impression"); notes = []; k = key + "|" + w
        for axis in ("face_shape", "eyes", "brows", "nose", "lips", "mark"):
            old = f.get(axis); nv = refine(axis, old, k)
            if nv == old or (nv == "sun_kissed" and ppl in NO_FRECKLES):   # 해 탄 볼은 주근깨로 읽힐 수 있어 동양 쪽엔 주지 않는다
                continue
            f[axis] = nv
            if axis in FACE_KEYS and any(combo(b["look"]["face"]) == combo(f) for kk, ww, b, _ in people if b is not body) or child_clash(f, lk["silhouette"]) or check(doc)[0]:
                f[axis] = old; continue
            notes.append("%s %s→%s" % (axis, old, nv)); cnt[nv] = cnt.get(nv, 0) + 1
        opts = CHEEK_OF.get(f.get("face_shape"))
        if opts and hkey(k + "|v9") % 100 < 65:
            f["cheeks"] = opts[hkey(k + "|ck") % len(opts)]
        if hkey(k + "|sp") % 100 < 40:
            f["eye_spacing"] = "wide" if imp in SOFT_IMP else "close" if imp in SHARP_IMP else ["close", "wide"][hkey(k + "|sp2") % 2]
        if hkey(k + "|dt") % 100 < 55:
            det = "aegyo_sal" if imp in SOFT_IMP else "heavy_lids" if imp in LIDS_IMP else "long_lashes"
            if det == "heavy_lids" and (f.get("eyes") in ("doe", "round_large", "sleepy") or lids_stack(f) > LIDS_MAX):   # 큰 눈 · 반쯤 감긴 눈 · 눈 작게 하는 값 여럿에 무거운 눈꺼풀은 겹친다
                det = "long_lashes"
            if det == "aegyo_sal" and child_clash(dict(f, eye_detail=det), lk["silhouette"]):   # 아이 같은 값 겹침(2026-12-02)
                det = "long_lashes"
            f["eye_detail"] = det
        for a in ("cheeks", "eye_spacing", "eye_detail"):
            if f.get(a):
                notes.append("%s %s" % (a, f[a])); cnt[a + ":" + f[a]] = cnt.get(a + ":" + f[a], 0) + 1
        for (sz, ey), nv in EYE_SIZE_FIX.items():
            if f.get("eye_size") == sz and f.get("eyes") == ey:
                notes.append("eye_size %s→%s" % (sz, nv)); f["eye_size"] = nv
        for (tl, ey), nv in EYE_TILT_FIX.items():
            if f.get("eye_tilt") == tl and f.get("eyes") == ey:
                notes.append("eye_tilt %s→%s" % (tl, nv)); f["eye_tilt"] = nv
        lk["reface"] = "2026-11-29"   # 다시 돌려도 두 번 다듬지 않는다
        lk["why"] = (lk.get("why") or "") + " · 2026-11-29 외형 문구 늘리기(core v9, 그림 전) — " + (", ".join(notes) or "그대로")
        nwho += 1
    errs = check(doc)[0]
    assert not errs, "다듬은 뒤 검사기가 걸린다:\n" + "\n".join(errs)
    with open(os.path.join(ROOT, "data", "city-design.json"), "w", encoding="utf-8") as fo:
        fo.write(json.dumps(doc, ensure_ascii=False, indent=2) + "\n")
    print("외형 문구 늘리기 — 그림 없는 사람 %d명 · %s" % (nwho, " ".join("%s %d" % x for x in sorted(cnt.items(), key=lambda x: -x[1]))))


# ── 우리 2안(2026-11-29) ─────────────────────────────────────────────────────────────
# 사용자 「A1 추천대로 · A2 삼국지랑 도시는 지금 설계처럼 손설계 식 자유 · A3 추천대로 · A4 추천대로 · A5 1안도 남기는식으로」 —
# 같은 인물의 다른 설계 하나를 카드 · 세계 열쇠 해시로 짓는다(손으로 쓰지 않는다). 받는 사람은 그림 없는 사람(A4), 그린 사람은 부탁할 때만(alt <카드> [<세계>]).
# 1안은 건드리지 않는다 — look.alt(1안과 다른 값만) · sil_alt · card_ko.look_alt 만 더한다. 규칙은 위 alt_errors · check 가 그대로 본다.
ALT_DATE = "2026-11-29"
HAIR_FAM_KO = {"updo": "올림머리", "braid": "땋은 머리", "tied": "묶은 머리", "twin": "양갈래", "very_long": "긴 머리", "short": "짧은 머리", "shape": "개성 머리", "half": "반묶음"}
BODY_KO = {"petite": "작은 체구", "slender": "가는 몸", "lanky": "길쭉한 몸", "athletic": "탄탄한 몸", "curvy": "굴곡진 몸", "tall_statuesque": "큰 키",
           "broad_strong": "넓은 어깨", "hourglass": "모래시계", "voluptuous": "풍만한 몸", "busty_slender": "가는 글래머", "curvy_athletic": "탄탄한 곡선",
           "tall_curvy": "큰 키 곡선", "strong_curvy": "강한 곡선", "petite_curvy": "작은 곡선", "pear_curvy": "서양배 곡선", "willowy_curvy": "버들 곡선",
           "lean_toned": "날씬한 몸", "petite_voluptuous": "작은 글래머",
           # core v11(2026-11-29) 체형 여섯
           "athletic_hourglass": "탄탄한 모래시계", "soft_plush": "말랑한 곡선", "long_legged_curvy": "긴 다리 곡선", "muscular_curvy": "근육 곡선",
           "wasp_waist": "개미허리", "top_heavy_slim": "윗몸 글래머"}
COLOR_KO = ((r"pink|peach|rose|cherry", "분홍"), (r"violet|purple|lilac|lavender|plum|magenta|indigo", "보라"), (r"teal|aqua|verdigris", "청록"),
            (r"green|mint|jade|emerald|chartreuse", "초록"), (r"navy|blue|azure|cyan|sky", "파랑"), (r"red|crimson|wine|burgundy|blood|copper|auburn|ruby", "붉은"),
            (r"orange|terracotta|rust|ginger|apricot|persimmon", "주황"), (r"black|jet|ink|soot", "검은"), (r"grey|gray|steel|iron|lead|stone", "잿빛"),
            (r"white|silver|platinum|pearl|salt|ice|prism|clear", "은빛"), (r"brown|chestnut|cedar|bronze|caramel", "갈색"),
            (r"canary|saffron|butter", "노란"), (r"gold|blonde|yellow|honey|brass|cream", "금빛"))   # 노란 — 2026-12-12 새 노랑 열쇠(옛 lemon · sunflower 는 그대로 금빛)
SKIN_ORDER = ("porcelain", "fair", "warm_beige", "olive", "golden_tan", "bronze", "deep_brown")
SOFT_FACE = ("round", "heart", "oval")   # 부드러운 얼굴형(baby_face 는 2026-12-01 뺐다 — NO_FACE) — reshape 가 먼저 고른다, 다음은 SOFT_FACE2
SOFT_FACE2 = ("square_soft",)


def vocab():
    """어휘 — lib/prompt-spec.js · lib/look-spec.js 를 node 로 읽는다(설계표 값 = VOCAB_EN · FACE_DESIGN 열쇠, 글은 금지 낱말 거르기에)"""
    js = ("const vm=require('vm'),fs=require('fs'),path=require('path');const R=process.argv[1];const c={window:{}};vm.createContext(c);"
          "for(const f of ['lib/prompt-spec.js','lib/look-spec.js'])vm.runInContext(fs.readFileSync(path.join(R,f),'utf8'),c);"
          "const T=c.window.AtelierSpec,FD={};for(const k of ['impression','skin_tone','eye_size','eye_tilt','mark','cheeks','eye_spacing','eye_detail','bangs','parting','hair_length'])FD[k]=T.FACE_DESIGN[k];"
          "process.stdout.write(JSON.stringify({en:T.VOCAB_EN,fd:FD,fam:T.WORLD_FREE.hairFamilies.map(f=>({key:f.key,keys:f.keys})),det:T.OUTFIT_DETAILS,parts:T.OUTFIT_PARTS.map(p=>p.key),pal:T.PALETTE_ALT,chest:T.CHEST_KEYS}))")
    if not _VOCAB:   # 한 번만 읽는다(check 가 가르마 · 길이에 여러 번 부른다)
        _VOCAB.append(json.loads(subprocess.run(["node", "-e", js, ROOT], capture_output=True, text=True, encoding="utf-8", check=True).stdout))
    return _VOCAB[0]


_VOCAB = []


def color_ko(text):
    for rx, ko in COLOR_KO:
        if re.search(r"\b(?:%s)" % rx, text or ""):
            return ko
    return ""


EYE_USE = {}   # 눈 색 값 수(1안 · 2안 모두) — 적게 쓰인 것 먼저(eye_use_init)


def eye_use_init(doc):
    EYE_USE.clear()
    for _, _, b, _ in people_of(doc):
        for v in variants(b):
            e = v["face"].get("eye_color")
            if e:
                EYE_USE[e] = EYE_USE.get(e, 0) + 1


def eye_order(en, ppl, avoid, taken, seed, ban=(), world=None, skin=None):
    """노란 눈 대신 고를 눈 색 차례(앞이 먼저) — 노란 계열 · 금빛 든 글 · avoid(같은 사람 다른 안) · 금지 낱말 없이.
    씨앗 해시가 YELLOW_BROWN_PCT 아래면 그 나라 사람에 맞는 갈색(brown_fit) 무리가 먼저, 아니면 다른 색 무리가 먼저(뒤 무리도 뒤에 붙는다).
    무리 안은 그 카드 다른 세계가 안 쓴 것 → 적게 쓰인 것(EYE_USE) → 해시"""
    tab = en["eye_color"]
    ok = lambda k: k not in avoid and k not in YELLOW_EYES and k not in GOLDISH_EYES and not banned_in(tab.get(k) or "", ban)
    browns = [k for k in brown_fit(ppl, skin) if k in tab and ok(k)]
    rest = [k for k in (OTHER_EYES_CYBER if world == "cyberpunk" else OTHER_EYES) if k in tab and ok(k)]
    key = lambda k: (k in taken, EYE_USE.get(k, 0), hkey(seed + "|eye|" + k))
    browns.sort(key=key)
    rest.sort(key=key)
    return browns + rest if hkey(seed + "|eyeb") % 100 < YELLOW_BROWN_PCT else rest + browns


_LOCKS = []


def locks():
    """(1안 잠금, 2안 잠금) — drawn_set(any_edition=True) · drawn_set() 를 한 번만 읽는다(check 가 여러 번 부른다)"""
    if not _LOCKS:
        _LOCKS.append((drawn_set(any_edition=True), drawn_set()))
    return _LOCKS[0]


def yellow_eyes(doc):
    """안마다 (n, 모두 수, 노란 수, 안 그린 수, 안 그린 노란 [(카드, 세계, 눈 색)]) — 안 그린 = 1안은 어느 판에도 그림 없음 · 2안은 새 판에 그림 없음"""
    out = []
    for n in (1, 2):
        lock = locks()[n - 1]
        tot = yel = und = 0
        uy = []
        for key, w, body, _ in people_of(doc):
            if n == 2 and not isinstance((body.get("look") or {}).get("alt"), dict):
                continue
            e = merged(body, n)["face"].get("eye_color")
            tot += 1
            yel += e in YELLOW_EYES
            if (key, w) not in lock:
                und += 1
                if e in YELLOW_EYES:
                    uy.append((key, w, e))
        out.append((n, tot, yel, und, uy))
    return out


def yellow_errors(doc):
    """눈 색 노란 계열 몫(2026-12-02) — (오류, 알림). 모두의 몫이 YELLOW_MAX 를 넘으면 알림(그린 사람은 못 바꾼다),
    안 그린 설계 몫이 넘으면서 EYE_KEEP(1안 정체성) 아닌 노란 눈이 있으면 오류 → python -I -X utf8 tools/city-design.py eyes"""
    errs, warns = [], []
    for n, tot, yel, und, uy in yellow_eyes(doc):
        if tot and yel > YELLOW_MAX * tot:
            warns.append("%d안 노란 계열 눈이 %d/%d(%.1f%%) — %d%% 넘음(그린 사람 %d · 안 그린 %d — 그린 사람은 그대로 둔다)" % (n, yel, tot, 100.0 * yel / tot, round(YELLOW_MAX * 100), yel - len(uy), len(uy)))
        bad = [x for x in uy if n == 2 or (x[0], x[1]) not in EYE_KEEP]
        if und and len(uy) > YELLOW_MAX * und and bad:
            errs.append("%d안 아직 안 그린 설계의 노란 계열 눈이 %d/%d(%.1f%%) — %d%% 넘음: %s%s — tools/city-design.py eyes" % (
                n, len(uy), und, 100.0 * len(uy) / und, round(YELLOW_MAX * 100), ", ".join("%s %s %s" % x for x in bad[:6]), " …" if len(bad) > 6 else ""))
    return errs, warns


EYES_DATE = "2026-12-02"


def eyes_make(drawn=False):
    """눈 색 노란 계열 줄이기(2026-12-02) — 아직 안 그린 설계의 노란 계열 눈(YELLOW_EYES)을 eye_order 첫 값(검사기 · 낱말 상한을 지키는)으로.
    1안은 어느 판에도 그림 없는 사람만(EYE_KEEP 은 그대로), 2안은 기본 화풍 새 판에 그림 없는 사람만. 같은 사람 1안 · 2안은 다른 눈 색. why 끝에 한 토막.
    drawn=True(--drawn) 면 그린 1안의 잠금을 eye_color 한 칸만 푼다(EYES_DRAWN_QUOTE — 다른 칸은 손대지 않는다, EYE_KEEP 은 그대로)"""
    doc = load()
    V = vocab()
    lock1, lock2 = locks()
    rest = lambda: [e for e in check(doc)[0] if "노란 계열" not in e]
    assert not rest(), "검사기가 먼저 통과해야 한다(노란 눈 몫 빼고):\n" + "\n".join(rest()[:5])
    eye_use_init(doc)
    cards = {}
    for c in doc["cities"]:
        for card in [c] + (c.get("landmarks") or []):
            cards[c["key"] if card is c else c["key"] + "-" + card["key"]] = card
    done, kept = [], []
    for key, w, body, ppl in people_of(doc):
        lk = body["look"]
        ban = sum(((((doc.get("vocab") or {}).get("markers") or {}).get(w) or {}).get(x) or [] for x in ("banned_en", "casual_banned_en")), [])
        for n in (1, 2):
            has2 = isinstance(lk.get("alt"), dict)
            if n == 2 and not has2:
                continue
            cur = merged(body, n)["face"].get("eye_color")
            if cur not in YELLOW_EYES or (key, w) in (lock1 if n == 1 else lock2) and not (drawn and n == 1):
                continue
            if n == 1 and (key, w) in EYE_KEEP:
                kept.append((key, w, cur))
                continue
            box = lk["face"] if n == 1 else lk["alt"]["face"]
            avoid = {merged(body, 3 - n)["face"].get("eye_color")} if has2 else set()
            taken = {v["face"].get("eye_color") for ow, ob in (cards[key].get("worlds") or {}).items() if ow != w for v in variants(ob)}
            got = None
            for k in eye_order(V["en"], ppl, avoid, taken, "%s|%s|%d|eyes" % (key, w, n), ban, w, merged(body, n)["face"].get("skin_tone")):
                box["eye_color"] = k
                if rest() or over_cap(doc, [(key, w)], n):
                    continue
                got = k
                break
            if not got:
                box["eye_color"] = cur
                raise SystemExit("%s %s %d안 — 규칙을 다 지키는 눈 색이 없다" % (key, w, n))
            EYE_USE[cur] -= 1
            EYE_USE[got] = EYE_USE.get(got, 0) + 1
            note = " · %s 눈 색 노란 계열 줄이기 — eye_color %s(%s)→%s(%s)" % (EYES_DATE, cur, EYE_KO.get(cur, cur), got, EYE_KO.get(got, got))
            if n == 1 and (key, w) in lock1:
                note += "(그린 1안 — 이 칸만 풂, %s)" % EYES_DRAWN_QUOTE
            if n == 1:
                lk["why"] = (lk.get("why") or "") + note
            else:
                lk["alt"]["why"] = (lk["alt"].get("why") or "") + note
            done.append((key, w, n, cur, got, (key, w) in (lock1 if n == 1 else lock2)))
    errs = check(doc)[0]
    assert not errs, "다시 고른 뒤 검사기가 걸린다:\n" + "\n".join(errs)
    with open(os.path.join(ROOT, "data", "city-design.json"), "w", encoding="utf-8") as fo:
        fo.write(json.dumps(doc, ensure_ascii=False, indent=2) + "\n")
    cnt = {}
    for x in done:
        cnt[x[4]] = cnt.get(x[4], 0) + 1
    print("눈 색 노란 계열 줄이기%s — 1안 %d명(그린 1안 %d) · 2안 %d명 · 정체성이라 둔 1안 %d명 · %s" % (" --drawn" if drawn else "", sum(1 for x in done if x[2] == 1), sum(1 for x in done if x[5]), sum(1 for x in done if x[2] == 2), len(kept),
          " ".join("%s %d" % x for x in sorted(cnt.items(), key=lambda x: -x[1]))))
    for key, w, n, cur, got, dr in done:
        print("  %s %s %d안 %s → %s%s" % (key, w, n, cur, got, " (그린 1안)" if dr else ""))
    for key, w, cur in kept:
        print("  둠: %s %s 1안 %s — %s" % (key, w, cur, EYE_KEEP[(key, w)]))
    for n, tot, yel, und, uy in yellow_eyes(doc):
        print("%d안 노란 계열 %d/%d(%.1f%%) · 안 그린 설계 %d/%d" % (n, yel, tot, 100.0 * yel / tot, len(uy), und))


def _alt_one(doc, V, key, w, body, ppl, salt):
    """한 사람의 2안 후보 — (alt, sil_alt, look_alt). 고를 것이 없으면 None"""
    H = lambda tag: hkey("%s|%s|alt%d|%s" % (key, w, salt, tag))
    one = merged(body, 1)
    f1, s1 = one["face"], one["silhouette"]
    mk = ((doc.get("vocab") or {}).get("markers") or {}).get(w) or {}
    ban = (mk.get("banned_en") or []) + (mk.get("casual_banned_en") or [])
    card_key = key.split("-")[0]
    city = [c for c in doc["cities"] if c["key"] == card_key][0]
    card = city if key == card_key else [l for l in city.get("landmarks") or [] if city["key"] + "-" + l["key"] == key][0]
    others = [v for ow, ob in (card.get("worlds") or {}).items() if ow != w for v in variants(ob)]
    taken = lambda g, f: {(o.get(g) or {}).get(f) for o in others}

    def choose(tag, opts, prefer=None):
        opts = sorted(set(o for o in opts if o))
        if prefer:
            pre = [o for o in opts if prefer(o)]
            opts = pre or opts
        return opts[H(tag) % len(opts)] if opts else None

    def ok_text(axis, k):
        return not banned_in(V["en"].get(axis, {}).get(k) or V["fd"].get(axis, {}).get(k) or "", ban)

    en, fd = V["en"], V["fd"]
    fam_of = lambda h: next((f["key"] for f in V["fam"] if h in f["keys"]), "")
    sil = {}
    sil["body"] = choose("body", [k for k in en["body"] if k != s1.get("body") and k not in taken("silhouette", "body") and ok_text("body", k)])
    sil["hair"] = choose("hair", [k for k in en["hair"] if k != s1.get("hair") and k not in taken("silhouette", "hair") and ok_text("hair", k)],
                         prefer=lambda k: fam_of(k) != fam_of(s1.get("hair")))
    # 머리 색은 덜 쓴 갈래 먼저(2026-12-12 색 갈래 고루) — 모두 자리에서 갈래 평균보다 적은 갈래 · 1안과 다른 갈래 · 이 카드에 CARD_FAM_MAX 안 찬 갈래
    fam_n = collections.Counter(HAIR_FAMILY.get(r[4]) for r in color_slots(doc))
    mean = sum(fam_n.values()) / max(1, len(set(HAIR_FAMILY.values())))
    card_n = collections.Counter(HAIR_FAMILY.get(o.get("silhouette", {}).get("hair_color")) for o in others)
    sil["hair_color"] = choose("hcol", [k for k in en["hair_color"] if k != s1.get("hair_color") and k not in taken("silhouette", "hair_color") and ok_text("hair_color", k)],
                               prefer=lambda k: fam_n[HAIR_FAMILY.get(k)] < mean and HAIR_FAMILY.get(k) != HAIR_FAMILY.get(s1.get("hair_color"))
                               and card_n[HAIR_FAMILY.get(k)] < CARD_FAM_MAX)
    sil["bangs"] = choose("bangs", [k for k in fd["bangs"] if k != s1.get("bangs")])
    face = {}
    # 센 얼굴 낱말(STRONG)은 고를 것이 없을 때만 · 인상은 IMP_BAN 없이(2026-12-10 — 도시 r2 고른 결과, SOFTEN_QUOTE)
    soft = lambda a: lambda k: k not in STRONG.get(a, ())
    face["face_shape"] = choose("shape", [k for k in en["face_shape"] if k not in NO_FACE and k != f1.get("face_shape") and k not in taken("face", "face_shape")], prefer=soft("face_shape"))
    for axis in ("eyes", "brows", "nose", "lips"):
        face[axis] = choose(axis, [k for k in en[axis] if k != f1.get(axis) and ok_text(axis, k) and k not in EYE_SHARP.get(axis, ())], prefer=lambda k, a=axis: k not in taken("face", a) and soft(a)(k))
    face["impression"] = choose("imp", [k for k in fd["impression"] if k != f1.get("impression") and k not in IMP_BAN])
    used = sorted({b["look"]["face"].get("skin_tone") for _, _, b, p in people_of(doc) if p == ppl} - {f1.get("skin_tone"), None})
    if not used:
        i = SKIN_ORDER.index(f1["skin_tone"]) if f1.get("skin_tone") in SKIN_ORDER else 2
        used = [SKIN_ORDER[j] for j in (i - 1, i + 1) if 0 <= j < len(SKIN_ORDER)]
    face["skin_tone"] = choose("skin", used)
    # 눈 색(2026-12-02) — 노란 계열 없이, 갈색 몫 YELLOW_BROWN_PCT(그 나라 사람 · 2안 피부에 맞는 갈색) · 나머지는 다른 색, 그 카드 다른 세계가 안 쓴 · 적게 쓰인 것 먼저
    face["eye_color"] = (eye_order(en, ppl, {f1.get("eye_color")}, taken("face", "eye_color"), "%s|%s|alt%d" % (key, w, salt), ban, w, face["skin_tone"]) or [None])[0]
    ey = face["eyes"]
    face["eye_size"] = choose("size", [k for k in fd["eye_size"] if k != f1.get("eye_size") and k not in EYE_SHARP["eye_size"] and not any(a == "eye_size" and v == k and ey in sh for a, v, sh in CLASH)])
    face["eye_tilt"] = choose("tilt", [k for k in fd["eye_tilt"] if k != f1.get("eye_tilt") and k not in EYE_SHARP["eye_tilt"] and not any(a == "eye_tilt" and v == k and ey in sh for a, v, sh in CLASH)])
    face["mark"] = choose("mark", [k for k in fd["mark"] if k != f1.get("mark") and k not in EYE_SHARP["mark"] and not (ppl in NO_FRECKLES and k in ("freckles", "sun_kissed"))
                                   and not (face["skin_tone"] in DARK_SKIN and k in DARK_NO_MARK)])
    if face["skin_tone"] in DARK_SKIN and face.get("lips") in DARK_NO_LIPS:   # 피부가 정해진 뒤 — 어두운 피부엔 도톰한 입술 없이
        face["lips"] = choose("lips", [k for k in en["lips"] if k != f1.get("lips") and ok_text("lips", k) and k not in DARK_NO_LIPS and k != "wide_smile"],
                              prefer=lambda k: k not in taken("face", "lips"))
    if None in face.values() or None in sil.values():
        return None
    # 가르마 · 머리 길이(2026-11-29) — 2안의 헤어스타일 · 앞머리로 따로. 안 맞으면 1안 값을 물려받지 않게 빈 글('')
    lengths, partings = hair_opts(sil)
    for f, opts in (("hair_length", lengths), ("parting", partings)):
        if opts:
            sil[f] = balanced(dict(HAIR_USE), f, opts, "%s|%s|alt%d" % (key, w, salt))
        elif s1.get(f):
            sil[f] = ""
    # 광대 · 눈 간격 · 눈매 디테일 — 외형 문구 늘리기(reface)와 같은 규칙. 1안에 있던 칸은 다른 값이거나 비운다('')
    imp = face["impression"]
    ck = [k for k in CHEEK_PREF if k in CHEEK_OF.get(face["face_shape"], []) and k != f1.get("cheeks")]
    face["cheeks"] = ck[0] if ck else ""   # 볼은 얼굴형이 받으면 늘 — 통통한 볼 먼저(2026-12-10)
    sp = "wide" if imp in SOFT_IMP else "close" if imp in SHARP_IMP else ["close", "wide"][H("sp2") % 2]
    face["eye_spacing"] = sp if sp != f1.get("eye_spacing") and (f1.get("eye_spacing") or H("sp") % 100 < 40) else ""
    det = "aegyo_sal" if imp in SOFT_IMP else "long_lashes"   # 무거운 눈꺼풀은 안 고른다(2026-12-28 EYE_SHARP)
    no_lids = True or ey in ("doe", "round_large", "sleepy") or lids_stack(face) > LIDS_MAX   # 큰 눈 · 반쯤 감긴 눈 · 눈 작게 하는 값 여럿(2026-12-01)
    if det == "heavy_lids" and no_lids:
        det = "long_lashes"
    if det == f1.get("eye_detail"):
        alt_d = [d for d in ("long_lashes", "aegyo_sal", "heavy_lids") if d != det and not (d == "heavy_lids" and no_lids)]
        det = alt_d[H("dt2") % len(alt_d)]
    face["eye_detail"] = det if (f1.get("eye_detail") or H("dt") % 100 < 55) else ""
    for k in ALT_CLEAR:   # 1안도 비웠고 2안도 비면 적지 않는다
        if face[k] == "" and not f1.get(k):
            del face[k]
    if child_clash(face, sil):   # 각진 얼굴 + 아이 같은 값 겹침(2026-12-02) — 다음 씨앗으로
        return None
    sil_alt = choose("sil", [k for k in SIL_KEYS.get(w, ()) if k != body.get("sil")], prefer=lambda k: SIL_USE.get((w, k), 0) <= min(SIL_USE.get((w, x), 0) for x in SIL_KEYS.get(w, ()) if x != body.get("sil")))
    dts = pick_details(w, sil_alt, set(body.get("outfit_detail") or []), ban, "%s|%s|alt%d" % (key, w, salt))
    if not dts:
        return None
    ko = (color_ko(en["hair_color"].get(sil["hair_color"])) + " " + HAIR_FAM_KO.get(fam_of(sil["hair"]), "머리")).strip() + " · " + BODY_KO.get(sil["body"], sil["body"])
    note = ", ".join("%s %s→%s" % (k, (s1 if k in sil else f1).get(k) or "-", v or "-") for k, v in list(sil.items()) + list(face.items()) if k not in ALT_HAIR) + ", sil %s→%s" % (body.get("sil"), sil_alt)
    note += "".join(", %s %s" % (k, sil[k] or "지움") for k in ALT_HAIR if k in sil) + ", 의상 디테일 %s" % " · ".join(dts)
    alt = {"face": face, "silhouette": sil,
           "why": "우리 2안(%s, tools/city-design.py alt — 카드 · 세계 열쇠 해시로 정함, 씨앗 %d): 같은 인물의 다른 설계 — 1안과 얼굴 · 헤어스타일 · 앞머리 · 머리색 · 체형 · 의상 꼴이 다 다르고 나이 · 표정 · 세계 · 소품 · 색은 그대로. %s" % (ALT_DATE, salt, note),
           "made": ALT_DATE}
    return alt, sil_alt, ko[:SHORT_WORLD], dts


SIL_USE = {}
DETAIL_USE = {}   # 의상 디테일 값 수({(세계, 열쇠): 수}) · 부위 수({(세계, "part:" 부위): 수}) — 적게 쓰인 것 먼저


def pick_details(w, sil, avoid, ban, seed):
    """의상 디테일 둘 — 그 실루엣과 안 부딪치고 · avoid(1안 것)에 없고 · 금지 낱말 없는 것 가운데 부위가 다른 둘. 적게 쓰인 부위 · 값 먼저(같으면 해시). 못 고르면 None"""
    rows = [r for r in detail_rows(w).values() if r["key"] not in avoid and sil not in (r.get("not_with") or []) and not banned_in(r["en"], ban)]
    out = []
    for n in range(DETAIL_N):
        cand = [r for r in rows if r["part"] not in {x["part"] for x in out} and not (r.get("skin") and any(x.get("skin") for x in out))]   # 살을 더 드러내는 것은 둘 가운데 하나까지
        if not cand:
            return None
        r = min(cand, key=lambda r: (DETAIL_USE.get((w, "part:" + r["part"]), 0), DETAIL_USE.get((w, r["key"]), 0), hkey("%s|det%d|%s" % (seed, n, r["key"]))))
        out.append(r)
    return [r["key"] for r in out]


def detail_count(w, keys, d=1):
    for k in keys or []:
        DETAIL_USE[(w, k)] = DETAIL_USE.get((w, k), 0) + d
        part = detail_rows(w)[k]["part"]
        DETAIL_USE[(w, "part:" + part)] = DETAIL_USE.get((w, "part:" + part), 0) + d


def detail_use_init(doc):
    DETAIL_USE.clear()
    for _, w, b, _ in people_of(doc):
        for f in ("outfit_detail", "outfit_detail_alt"):
            if isinstance(b.get(f), list):
                detail_count(w, b[f])
HAIR_USE = {}   # 가르마 · 머리 길이 값 수({(칸, 값): 수}) — 적게 쓰인 값 먼저


def hair_use_init(doc):
    HAIR_USE.clear()
    for _, _, b, _ in people_of(doc):
        for v in variants(b):
            for f in ALT_HAIR:
                if v["silhouette"].get(f):
                    HAIR_USE[(f, v["silhouette"][f])] = HAIR_USE.get((f, v["silhouette"][f]), 0) + 1


def balanced(use, f, opts, seed):
    """값 수가 가장 적은 것 — 같으면 카드 · 세계 열쇠 해시. 고른 값을 센다"""
    v = min(opts, key=lambda o: (use.get((f, o), 0), hkey(seed + "|" + f + "|" + o)))
    use[(f, v)] = use.get((f, v), 0) + 1
    return v


WORD_CAP = 1150   # 세계 그림 지시문 낱말 상한 — tests/prompt-sections.cjs 와 같다


def over_cap(doc, who, variant=2):
    """그 안(기본 2안) 지시문(lib/prompt-city.js build)이 살아 있는 화풍 어느 것에서든 WORD_CAP 낱말 이상인 (카드, 세계) — node 한 번"""
    import tempfile
    if not who:
        return []
    js = ("const vm=require('vm'),fs=require('fs'),path=require('path');const [R,F,Wh,CAP,V]=process.argv.slice(1);const c={window:{}};vm.createContext(c);"
          "for(const f of ['lib/prompt-spec.js','lib/look-spec.js','lib/prompt-city.js'])vm.runInContext(fs.readFileSync(path.join(R,f),'utf8'),c);"
          "c.window.AtelierTemper=require(path.join(R,'lib','temper.js'));"   # 기질(2026-12-03) — 세계컷 기본 자세가 반응 줄이라 낱말을 생성기 그대로 센다
          "const P=c.window.AtelierPrompt,D=JSON.parse(fs.readFileSync(F,'utf8')),S=JSON.parse(fs.readFileSync(path.join(R,'data/style.json'),'utf8'));"
          "const L=Object.keys(S.styles).filter(k=>!S.styles[k].retired);"
          "const n=x=>x.split(/\\s+/).length;"   # 기질 짧은 자세(_tform 1)도 상한 안 — 넘으면 build 가 기질 전 글로 물러나 기질 세계컷 자세 줄이 빠진다(tests/prompt-sections.cjs)
          "process.stdout.write(JSON.stringify(JSON.parse(Wh).filter(([k,w])=>L.some(st=>n(P.build(D,S,k,w,{style:st,variant:+V}))>=+CAP||n(P.build(D,S,k,w,{style:st,variant:+V,_tform:1}))>=+CAP))))")
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as fo:
        json.dump(doc, fo, ensure_ascii=False)
        tmp = fo.name
    try:
        out = subprocess.run(["node", "-e", js, ROOT, tmp, json.dumps([list(x) for x in who]), str(WORD_CAP), str(variant)], capture_output=True, text=True, encoding="utf-8", check=True).stdout
    finally:
        os.unlink(tmp)
    return [tuple(x) for x in json.loads(out)]


def strip_alt(body):
    """2안을 통째로 뺀다(look.alt · sil_alt · card_ko.look_alt · outfit_detail_alt) — look.pick 은 건드리지 않는다"""
    body["look"].pop("alt", None)
    for f in ("sil_alt", "outfit_detail_alt", "palette_alt"):
        body.pop(f, None)
    (body.get("card_ko") or {}).pop("look_alt", None)


def alt_make(only_key=None, only_world=None, redo=False):
    """2안을 지어 설계표에 적는다. only_key 가 없으면 그림 없는 사람 가운데 2안 없는 사람 모두 —
    「그림 없는」 = 기본 화풍(새 판)에 그림이 없는(drawn_set, 2026-11-29): 옛 판에서 그린 사람도 받는다. 2안만 적으니 1안 지시문은 글자 하나 안 바뀐다"""
    doc = load()
    drawn = drawn_set()
    picked = []
    if redo:   # 다시 짓기(2026-11-29 세계컷 확장 — 실루엣 · 체형 · 헤어 · 의상 디테일이 늘어 2안을 새 목록으로): 받을 사람의 2안을 먼저 다 뺀다. 고른 안(look.pick = 2)이 있는 사람은 건너뛴다
        for key, w, body, _ in people_of(doc):
            if (only_key and key != only_key) or (only_world and w != only_world) or (not only_key and (key, w) in drawn):
                continue
            if pick_of(body, w) == 2:
                picked.append("%s %s" % (key, w))
                continue
            strip_alt(body)
    assert not check(doc)[0], "검사기가 먼저 통과해야 한다 — python -I -X utf8 tools/city-design.py check\n" + "\n".join(check(doc)[0][:5])
    V = vocab()
    SIL_USE.clear()
    detail_use_init(doc)
    hair_use_init(doc)
    eye_use_init(doc)
    for _, w, b, _ in people_of(doc):
        for s in (b.get("sil"), b.get("sil_alt")):
            if s:
                SIL_USE[(w, s)] = SIL_USE.get((w, s), 0) + 1
    if only_key:
        todo = [p for p in people_of(doc) if p[0] == only_key and (not only_world or p[1] == only_world)]
        if not todo:
            raise SystemExit("그런 카드 · 세계가 없다: %s %s" % (only_key, only_world or ""))
    else:
        todo = [p for p in people_of(doc) if (p[0], p[1]) not in drawn]
    made, kept, salts = [], [], {}

    def find(key, w, body, ppl, start, cap=False):
        for salt in range(start, 400):
            got = _alt_one(doc, V, key, w, body, ppl, salt)
            if not got:
                continue
            body["look"]["alt"], body["sil_alt"], ck, body["outfit_detail_alt"] = got
            body.setdefault("card_ko", {})["look_alt"] = ck
            if not check(doc)[0] and not (cap and over_cap(doc, [(key, w)])):
                SIL_USE[(w, body["sil_alt"])] = SIL_USE.get((w, body["sil_alt"]), 0) + 1
                detail_count(w, body["outfit_detail_alt"])
                EYE_USE[body["look"]["alt"]["face"]["eye_color"]] = EYE_USE.get(body["look"]["alt"]["face"]["eye_color"], 0) + 1
                for f in ALT_HAIR:
                    if body["look"]["alt"]["silhouette"].get(f):
                        HAIR_USE[(f, body["look"]["alt"]["silhouette"][f])] = HAIR_USE.get((f, body["look"]["alt"]["silhouette"][f]), 0) + 1
                return salt
            strip_alt(body)
        raise SystemExit("%s %s — 규칙을 다 지키는 2안을 못 찾았다(씨앗 400)" % (key, w))

    for key, w, body, ppl in todo:
        if isinstance(body["look"].get("alt"), dict):
            kept.append("%s %s" % (key, w))
            continue
        salts[(key, w)] = (find(key, w, body, ppl, 0), body, ppl)
    # 낱말 상한(2026-11-29 — 옛 판에서 그린 222명에게 2안을 지으니 하노이 스팀펑크 2안이 넘었다): 지은 2안 지시문이 어느 화풍에서든 WORD_CAP 을 넘으면 다음 씨앗부터 다시
    for key, w in over_cap(doc, list(salts)):
        salt, body, ppl = salts[(key, w)]
        SIL_USE[(w, body["sil_alt"])] -= 1
        for f in ALT_HAIR:
            v = body["look"]["alt"]["silhouette"].get(f)
            if v:
                HAIR_USE[(f, v)] -= 1
        detail_count(w, body.get("outfit_detail_alt"), -1)
        strip_alt(body)
        salts[(key, w)] = (find(key, w, body, ppl, salt + 1, cap=True), body, ppl)
        print("  낱말 상한 — %s %s 씨앗 %d → %d" % (key, w, salt, salts[(key, w)][0]))
    made = ["%s %s(씨앗 %d)" % (k, w, v[0]) for (k, w), v in salts.items()]
    if salts:   # 새 2안에 색 구성도(2026-12-07 — tools/city-design.py palette 와 같은 고르기)
        palette_make(only=set(salts), doc=doc, write=False)
    errs = check(doc)[0]
    assert not errs, "2안을 넣은 뒤 검사기가 걸린다:\n" + "\n".join(errs)
    with open(os.path.join(ROOT, "data", "city-design.json"), "w", encoding="utf-8") as fo:
        fo.write(json.dumps(doc, ensure_ascii=False, indent=2) + "\n")
    print("우리 2안%s — 새로 %d명%s%s" % (" 다시 짓기" if redo else "", len(made), (" · 이미 있음 %d명" % len(kept)) if kept else "", (" · 고른 안이 2라 건너뜀 %d명: %s" % (len(picked), ", ".join(picked))) if picked else " · 고른 안(look.pick) 있는 사람 없음"))
    for m in made:
        print("  " + m)


RESHAPE_DATE = "2026-12-01"


def reshape():
    """아기 얼굴형 빼기(2026-12-01 사용자 「아기얼굴형은 도시랑 삼국지에선 빼자. 화풍이 반실사쪽인데 너무 이상하게 나온다.」).
    ① 어느 안이든 얼굴형이 NO_FACE 인 사람 — 1안 · 2안 모두, 그림이 있어도(통째로 빼자 했다 — 1안 잠금은 이 칸 하나만 푼다) — 의 얼굴형을 다시 고른다:
       같은 세계 다른 안 · 다른 세계 두 안과 다르고(DIFFER) 광대(CHEEK_OF)와 맞는 것 가운데 부드러운 것(SOFT_FACE → SOFT_FACE2 → 나머지) 먼저, 같은 무리 안은 카드 · 세계 열쇠 해시.
       검사기(check)가 걸리면 다음 값, 세계 그림 지시문이 WORD_CAP 에 닿아도 다음 값.
    ② 기본 화풍 새 판에 그림 없는 사람의 2안 무거운 눈꺼풀(heavy_lids)이 눈 작게 하는 값과 LIDS_MAX 넘게 겹치면 지운다(1안에 눈매 디테일이 있으면 빈 글 '')"""
    doc = load()
    V = vocab()
    shapes = sorted(k for k in V["en"]["face_shape"] if k not in NO_FACE)
    tier = lambda k: 0 if k in SOFT_FACE else 1 if k in SOFT_FACE2 else 2
    rest = lambda: [e for e in check(doc)[0] if "NO_FACE" not in e and "무거운 눈꺼풀에 눈을 작게" not in e]
    assert not rest(), "검사기가 먼저 통과해야 한다(NO_FACE · 눈꺼풀 겹침 빼고):\n" + "\n".join(rest()[:5])
    cards = {}
    for c in doc["cities"]:
        for card in [c] + (c.get("landmarks") or []):
            cards[c["key"] if card is c else c["key"] + "-" + card["key"]] = card
    done, cnt = [], {}
    for key, w, body, ppl in people_of(doc):
        lk = body["look"]
        for n in (1, 2):
            if n == 2 and not isinstance(lk.get("alt"), dict):
                continue
            if merged(body, n)["face"].get("face_shape") not in NO_FACE:
                continue
            box = lk["face"] if n == 1 else lk["alt"]["face"]
            old = box["face_shape"]
            mine = [v["face"].get("face_shape") for i, v in enumerate(variants(body), 1) if i != n]
            taken = {v["face"].get("face_shape") for ow, ob in (cards[key].get("worlds") or {}).items() if ow != w for v in variants(ob)}
            cand = [k for k in shapes if k not in mine and k not in taken]
            h = hkey("%s|%s|%d|reshape" % (key, w, n))
            cand.sort(key=lambda k: (tier(k), (shapes.index(k) - h) % len(shapes)))
            got = None
            for k in cand:
                box["face_shape"] = k
                ck = merged(body, n)["face"].get("cheeks")
                if ck and ck not in CHEEK_OF.get(k, ()):
                    continue
                if child_clash(merged(body, n)["face"], merged(body, n)["silhouette"]):   # 각진 얼굴 + 아이 같은 값 겹침(2026-12-02)
                    continue
                if rest() or over_cap(doc, [(key, w)], n):
                    continue
                got = k
                break
            extra = ""
            if not got:   # 얼굴형만으로는 안 될 때(랜드마크 얼굴 칸 셋 이상 다름 등) — 그 안의 눈썹 · 코 · 입 가운데 한 칸도 다시(1안과 다르게 · 금지 낱말 없이 · 해시 차례)
                ban = sum(((((doc.get("vocab") or {}).get("markers") or {}).get(w) or {}).get(x) or [] for x in ("banned_en", "casual_banned_en")), [])
                f1 = merged(body, 1)["face"]
                for k in cand:
                    box["face_shape"] = k
                    for axis in ("brows", "nose", "lips"):
                        was = box.get(axis)
                        vals = [v for v in sorted(V["en"][axis]) if v != merged(body, n)["face"].get(axis) and (n == 1 or v != f1.get(axis))
                                and not banned_in(V["en"][axis][v], ban) and not (axis == "lips" and v == "wide_smile")
                                and not (axis == "lips" and v in DARK_NO_LIPS and merged(body, n)["face"].get("skin_tone") in DARK_SKIN)]
                        vals.sort(key=lambda v: hkey("%s|%s|%d|reshape|%s|%s" % (key, w, n, axis, v)))
                        for v in vals:
                            box[axis] = v
                            if not rest() and not child_clash(merged(body, n)["face"], merged(body, n)["silhouette"]) and not over_cap(doc, [(key, w)], n):
                                got, extra = k, ", %s %s→%s" % (axis, was or merged(body, 3 - n)["face"].get(axis), v)
                                break
                        if got:
                            break
                        if was is None:
                            box.pop(axis, None)
                        else:
                            box[axis] = was
                    if got:
                        break
            if not got:
                box["face_shape"] = old
                raise SystemExit("%s %s %d안 — 규칙을 다 지키는 얼굴형이 없다(후보 %s)" % (key, w, n, " · ".join(cand) or "없음"))
            note = " · %s 아기 얼굴형 빼기 — face_shape %s→%s%s" % (RESHAPE_DATE, old, got, extra)
            if n == 1:
                lk["why"] = (lk.get("why") or "") + note
            else:
                lk["alt"]["why"] = (lk["alt"].get("why") or "") + note
            done.append((key, w, n, got + extra))
            cnt[(n, got)] = cnt.get((n, got), 0) + 1
    drawn = drawn_set()
    lids = []
    for key, w, body, ppl in people_of(doc):
        a = body["look"].get("alt")
        if (key, w) in drawn or not isinstance(a, dict) or a["face"].get("eye_detail") != "heavy_lids":
            continue
        f2 = merged(body, 2)["face"]
        if lids_stack(f2) <= LIDS_MAX:
            continue
        if body["look"]["face"].get("eye_detail"):
            a["face"]["eye_detail"] = ""
        else:
            del a["face"]["eye_detail"]
        a["why"] = (a.get("why") or "") + " · %s 무거운 눈꺼풀 지움 — 눈 작게 하는 값 %d개와 겹침" % (RESHAPE_DATE, lids_stack(f2))
        lids.append((key, w))
    errs = check(doc)[0]
    assert not errs, "다시 고른 뒤 검사기가 걸린다:\n" + "\n".join(errs)
    with open(os.path.join(ROOT, "data", "city-design.json"), "w", encoding="utf-8") as fo:
        fo.write(json.dumps(doc, ensure_ascii=False, indent=2) + "\n")
    print("아기 얼굴형 빼기 — 1안 %d명 · 2안 %d명 · %s" % (sum(1 for x in done if x[2] == 1), sum(1 for x in done if x[2] == 2),
          " ".join("%d안 %s %d" % (n, k, v) for (n, k), v in sorted(cnt.items()))))
    for key, w, n, k in done:
        print("  %s %s %d안 → %s%s" % (key, w, n, k, " (새 판에 그림 있음)" if (key, w) in drawn else ""))
    print("무거운 눈꺼풀 지움 — 2안 %d명: %s" % (len(lids), ", ".join("%s %s" % x for x in lids)))


CHILD_DATE = "2026-12-02"
# 겹침 고치기(child) — 아이 같은 값 무리마다 바꿀 칸 · 새 값 후보(앞이 먼저 — 그 안의 결을 살리는 쪽) · 값(적을수록 먼저: 표식 → 애교살 → 눈 크기 → 코 → 인상 → 눈 모양 → 체형)
CHILD_IMP_TO = {"cute": ("mischievous", "sassy", "confident"), "innocent": ("soft", "elegant", "wistful"), "shy": ("wistful", "soft", "melancholic"),
                "cheerful": ("confident", "sassy", "mischievous"), "dreamy": ("wistful", "mysterious", "melancholic"), "coquettish": ("sassy", "mischievous", "seductive")}
CHILD_MARK_TO = ("bare", "mole_cheek", "gloss", "mole_eye")
CHILD_NOSE_TO = ("straight_narrow", "pointed_tip", "aquiline", "broad_soft")
CHILD_EYES_TO = ("almond_wide", "double_lid", "deep_set", "monolid_long")
CHILD_BODY_TO = {"petite": ("slender", "lean_toned"), "petite_curvy": ("curvy", "pear_curvy", "willowy_curvy"), "petite_voluptuous": ("voluptuous", "hourglass", "busty_slender")}


def child_moves(f, s, key):
    """그 안의 겹침을 줄이는 수 — [(값, 무리, [(칸 무리 face|silhouette, 칸, 후보들)])]. 후보 None 은 그 칸을 비운다(애교살)"""
    hits, out = child_hits(f, s), []
    rot = lambda opts, tag: sorted(opts, key=lambda o: (opts.index(o) // 2, hkey("%s|child|%s|%s" % (key, tag, o))))   # 앞 둘은 해시로 섞는다(같은 값만 몰리지 않게)
    if "blush" in hits:
        out.append((1, "blush", [("face", "mark", rot(CHILD_MARK_TO, "mark"))]))
    if "aegyo_sal" in hits:
        out.append((2, "aegyo_sal", [("face", "eye_detail", ["long_lashes", None])]))
    if "eyes" in hits:
        big, size = f.get("eyes") in CHILD_EYES, f.get("eye_size") == "large"
        if size and not big:
            out.append((3, "eyes", [("face", "eye_size", ["medium"])]))
        elif big and not size:
            out.append((6, "eyes", [("face", "eyes", rot(CHILD_EYES_TO, "eyes"))]))
        else:
            out.append((8, "eyes", [("face", "eyes", rot(CHILD_EYES_TO, "eyes")), ("face", "eye_size", ["medium"])]))
    if "nose" in hits:
        out.append((4, "nose", [("face", "nose", rot(CHILD_NOSE_TO, "nose"))]))
    if "impression" in hits:
        out.append((5, "impression", [("face", "impression", list(CHILD_IMP_TO[f["impression"]]))]))
    if "petite" in hits:
        out.append((9, "petite", [("silhouette", "body", list(CHILD_BODY_TO.get(s["body"], ("slender", "curvy"))))]))
    return out


def child_make(drawn=False):
    """각진 얼굴 + 아이 같은 값 겹침 고치기(2026-12-02 CHILD_QUOTE) — 겹친 안마다 가장 적은 칸만 바꾼다(child_moves 값 차례 · 후보 차례, 검사기 · 낱말 상한을 지키는 첫 것).
    1안은 그린 사람도(사용자가 이 칸들만 풀었다 — 바꾼 칸만), 2안은 기본 화풍 새 판에 그림 없는 사람만(새 판에서 그린 2안 — 고른 것도 안 고른 것도 — 은 그대로, 알림).
    drawn=True(--drawn — CHILD_DRAWN_QUOTE)면 새 판에서 그린 2안도 같은 칸만 푼다(그림은 그대로 — 다음에 다시 그릴 때 새 설계).
    체형을 바꾸면 화면 짧은 말(card_ko.look · look_alt)의 체형 이름도. why 끝에 날짜 · 사용자 말 · 바꾼 칸 한 토막"""
    doc = load()
    lock1, lock2 = locks()
    rest = lambda: [e for e in check(doc)[0] if "아이 같은 값 겹침" not in e]
    assert not rest(), "검사기가 먼저 통과해야 한다(겹침 빼고):\n" + "\n".join(rest()[:5])
    done, skipped = [], []
    for key, w, body, ppl in people_of(doc):
        lk = body["look"]
        for n in (1, 2):
            if n == 2 and not isinstance(lk.get("alt"), dict):
                continue
            v = merged(body, n)
            if not child_clash(v["face"], v["silhouette"]):
                continue
            if n == 2 and (key, w) in lock2 and not drawn:
                skipped.append((key, w, pick_of(body, w) == 2, child_hits(v["face"], v["silhouette"])))
                continue
            f, s = v["face"], v["silhouette"]
            limit = CHILD_MAX_ANGULAR if f.get("face_shape") in CHILD_ANGULAR else CHILD_MAX
            need = len(child_hits(f, s)) - limit
            moves = child_moves(f, s, "%s|%s|%d" % (key, w, n))
            combos = sorted(itertools.combinations(moves, need), key=lambda c: (sum(m[0] for m in c), [m[0] for m in c]))
            boxes = {"face": lk["face"] if n == 1 else lk["alt"]["face"], "silhouette": lk["silhouette"] if n == 1 else lk["alt"]["silhouette"]}
            got = None
            for combo in combos:
                slots = [x for m in combo for x in m[2]]
                for vals in itertools.islice(itertools.product(*[opts for _, _, opts in slots]), 40):
                    old = [(g, a, boxes[g].get(a, KeyError)) for g, a, _ in slots]
                    for (g, a, _), nv in zip(slots, vals):
                        if nv is None:   # 그 칸을 비운다 — 2안은 1안에 값이 있으면 빈 글(1안 값을 물려받지 않게)
                            if n == 2 and lk["face"].get(a):
                                boxes[g][a] = ""
                            else:
                                boxes[g].pop(a, None)
                        else:
                            boxes[g][a] = nv
                    m2 = merged(body, n)
                    if not child_clash(m2["face"], m2["silhouette"]) and not rest() and not over_cap(doc, [(key, w)], n):
                        got = [(g, a, (o if o is not KeyError else None), vv) for (g, a, o), vv in zip(old, vals)]
                        break
                    for g, a, o in old:
                        if o is KeyError:
                            boxes[g].pop(a, None)
                        else:
                            boxes[g][a] = o
                if got:
                    break
            if not got:
                raise SystemExit("%s %s %d안 — 규칙을 다 지키며 겹침을 푸는 값이 없다(%s)" % (key, w, n, " · ".join(child_hits(f, s))))
            notes = ["%s %s→%s" % (a, o or f.get(a) or "-", vv or "지움") for g, a, o, vv in got]
            for g, a, o, vv in got:   # 체형을 바꾸면 화면 짧은 말의 체형 이름도
                if a == "body":
                    ck = body.setdefault("card_ko", {})
                    fld = "look" if n == 1 else "look_alt"
                    old_ko, new_ko = BODY_KO.get(o or f.get("body"), ""), BODY_KO.get(vv, vv)
                    t = ck.get(fld) or ""
                    parts = t.split(" · ")
                    if old_ko and old_ko in parts:
                        ck[fld] = " · ".join(new_ko if x == old_ko else x for x in parts)
                    elif len(parts) == 2:   # 손으로 쓴 체형 말(「작고 풍만한 몸」 …) — 머리 · 몸 둘째 토막을 갈아 끼운다
                        ck[fld] = parts[0] + " · " + new_ko
                    if len(ck[fld]) > SHORT_WORLD:
                        ck[fld] = ck[fld][:SHORT_WORLD]
                    notes.append("card_ko.%s %s→%s" % (fld, t, ck[fld]))
            note = " · %s 각진 얼굴 + 아이 같은 값 겹침 고치기(%s) — 얼굴형 %s 에 %s → %s" % (
                CHILD_DATE, CHILD_QUOTE, f.get("face_shape"), " · ".join(child_hits(f, s)), ", ".join(notes))
            if n == 1 and (key, w) in lock1:
                note += "(그린 1안 — 이 칸만 풂)"
            elif n == 2 and (key, w) in lock2:
                note += "(새 판에서 그린 2안 — 이 칸만 풂, %s · 그림은 그대로)" % CHILD_DRAWN_QUOTE
            tgt = lk if n == 1 else lk["alt"]
            tgt["why"] = (tgt.get("why") or "") + note
            done.append((key, w, n, f.get("face_shape"), notes, (key, w) in (lock1 if n == 1 else lock2)))
    errs = check(doc)[0]
    assert not errs, "고친 뒤 검사기가 걸린다:\n" + "\n".join(errs)
    with open(os.path.join(ROOT, "data", "city-design.json"), "w", encoding="utf-8") as fo:
        fo.write(json.dumps(doc, ensure_ascii=False, indent=2) + "\n")
    print("각진 얼굴 + 아이 같은 값 겹침 고치기%s — 1안 %d명(그린 1안 %d) · 2안 %d명(새 판에서 그린 2안 %d) · 새 판에서 그린 2안이라 둔 %d명" % (
        " --drawn" if drawn else "", sum(1 for x in done if x[2] == 1), sum(1 for x in done if x[2] == 1 and x[5]), sum(1 for x in done if x[2] == 2),
        sum(1 for x in done if x[2] == 2 and x[5]), len(skipped)))
    for key, w, n, shape, notes, dr in done:
        print("  %s %s %d안(%s) %s%s" % (key, w, n, shape, ", ".join(notes), (" (그린 1안)" if n == 1 else " (새 판에서 그린 2안)") if dr else ""))
    for key, w, pk, hits in skipped:
        print("  둠: %s %s 2안 — 새 판에 그림%s · %s" % (key, w, " · 고른 안 2" if pk else "", " · ".join(hits)))


DETAIL_DATE = "2026-11-29"


def detail_make(only_key=None, only_world=None):
    """의상 디테일 1안(2026-11-29) — 그림이 하나도 없는 사람(어느 화풍 판에도 — 1안을 고치므로) 가운데 outfit_detail 이 없는 사람 모두, 카드(· 세계)를 주면 그 사람에게(사용자가 부탁할 때만).
    1안 지시문 낱말이 상한(WORD_CAP)에 닿으면 다음 씨앗. 2안은 alt(--redo)가 짓는다(1안 디테일과 겹치지 않게 — 그래서 이것을 먼저 돌린다)"""
    doc = load()
    assert not check(doc)[0], "검사기가 먼저 통과해야 한다 — python -I -X utf8 tools/city-design.py check"
    detail_use_init(doc)
    lock = drawn_set(any_edition=True)
    todo = [p for p in people_of(doc) if (p[0] == only_key and (not only_world or p[1] == only_world)) if only_key] if only_key else [p for p in people_of(doc) if (p[0], p[1]) not in lock]
    if only_key and not todo:
        raise SystemExit("그런 카드 · 세계가 없다: %s %s" % (only_key, only_world or ""))
    mk = (doc.get("vocab") or {}).get("markers") or {}
    made = []
    for key, w, body, _ in sorted(todo, key=lambda p: (p[0], p[1])):
        if "outfit_detail" in body:
            continue
        ban = (mk.get(w) or {}).get("banned_en") or []
        avoid = set(body.get("outfit_detail_alt") or [])
        for salt in range(0, 60):
            dts = pick_details(w, body.get("sil"), avoid, ban, "%s|%s|one%d" % (key, w, salt))
            if not dts:
                raise SystemExit("%s %s — 의상 디테일을 못 골랐다" % (key, w))
            body["outfit_detail"] = dts
            if not check(doc)[0] and not over_cap(doc, [(key, w)], 1):
                break
            del body["outfit_detail"]
            avoid |= set(dts)   # 다음 씨앗은 다른 디테일로(낱말이 짧은 쪽을 찾을 때까지)
        else:
            raise SystemExit("%s %s — 낱말 상한 안의 의상 디테일이 없다" % (key, w))
        detail_count(w, dts)
        body["look"]["why"] = (body["look"].get("why") or "") + " · %s 의상 디테일(그림 전 1안) — %s" % (DETAIL_DATE, " · ".join(dts))
        made.append("%s %s %s" % (key, w, " · ".join(dts)))
    errs = check(doc)[0]
    assert not errs, "의상 디테일을 넣은 뒤 검사기가 걸린다:\n" + "\n".join(errs)
    with open(os.path.join(ROOT, "data", "city-design.json"), "w", encoding="utf-8") as fo:
        fo.write(json.dumps(doc, ensure_ascii=False, indent=2) + "\n")
    print("의상 디테일 1안 — %d명(그림 없는 사람 %d명 가운데)" % (len(made), len(todo)))
    for m in made:
        print("  " + m)


HAIR_DATE = "2026-11-29"


def hair_make(only_key=None, only_world=None, only2=False):
    """가르마 · 머리 길이 채우기(2026-11-29) — 그림 없는 사람의 1안 · 2안에서 빈 칸만(이미 있는 값 · 2안의 빈 글은 그대로 — 다시 돌려도 같다).
    「그림 없는」 은 안마다 다르다(2026-11-29 기본 화풍 새 판): 2안은 새 판(기본 화풍)에 그림이 없으면, 1안은 어느 판에도 그림이 없을 때만 — 옛 판에서 그린 사람은 2안만.
    카드(· 세계)를 주면 그 사람에게(그린 사람도 — 사용자가 부탁할 때만, --only2 면 2안만). 1안을 먼저 정하고 2안은 1안을 합친 뒤의 헤어스타일 · 앞머리로"""
    doc = load()
    assert not check(doc)[0], "검사기가 먼저 통과해야 한다 — python -I -X utf8 tools/city-design.py check"
    if only_key:
        todo = [p for p in people_of(doc) if p[0] == only_key and (not only_world or p[1] == only_world)]
        if not todo:
            raise SystemExit("그런 카드 · 세계가 없다: %s %s" % (only_key, only_world or ""))
        lock1 = {(p[0], p[1]) for p in todo} if only2 else set()
    else:
        drawn = drawn_set()
        todo = [p for p in people_of(doc) if (p[0], p[1]) not in drawn]
        lock1 = drawn_set(any_edition=True)   # 옛 판에서 그린 사람 — 1안은 그대로, 2안만
    hair_use_init(doc)
    cnt, nwho = {}, 0
    for key, w, body, _ in sorted(todo, key=lambda p: (p[0], p[1])):
        lk, hit = body["look"], False
        for n in (1, 2):
            if n == 2 and not isinstance(lk.get("alt"), dict):
                continue
            if n == 1 and (key, w) in lock1:
                continue
            box = lk["silhouette"] if n == 1 else lk["alt"].setdefault("silhouette", {})
            s = merged(body, n)["silhouette"]
            lengths, partings = hair_opts(s)
            notes = []
            for f, opts in (("hair_length", lengths), ("parting", partings)):
                if f in box:
                    continue
                if opts:
                    box[f] = balanced(HAIR_USE, f, opts, "%s|%s|%d" % (key, w, n))
                    cnt[(n, f, box[f])] = cnt.get((n, f, box[f]), 0) + 1
                    notes.append("%s %s" % (f, box[f]))
                elif n == 2 and s.get(f):   # 1안 값을 물려받지 않게
                    box[f] = ""
                    notes.append("%s 지움" % f)
            if notes:
                hit = True
                tgt = lk if n == 1 else lk["alt"]
                tgt["why"] = (tgt.get("why") or "") + " · %s 가르마 · 머리 길이(core v10) — %s" % (HAIR_DATE, ", ".join(notes))
        nwho += hit
    errs = check(doc)[0]
    assert not errs, "가르마 · 머리 길이를 넣은 뒤 검사기가 걸린다:\n" + "\n".join(errs)
    with open(os.path.join(ROOT, "data", "city-design.json"), "w", encoding="utf-8") as fo:
        fo.write(json.dumps(doc, ensure_ascii=False, indent=2) + "\n")
    print("가르마 · 머리 길이 — %d명(%d명 가운데)" % (nwho, len(todo)))
    for n in (1, 2):
        for f in ALT_HAIR:
            got = sorted(((v, c) for (nn, ff, v), c in cnt.items() if nn == n and ff == f), key=lambda x: -x[1])
            print("  %d안 %s: %s" % (n, f, " · ".join("%s %d" % x for x in got) or "없음"))


def pick_set(key, world, n):
    """고른 안 적기 — 등록 때(2안을 골라 올렸으면 2). 1 이면 look.pick 을 지운다"""
    doc = load()
    hit = [b for k, w, b, _ in people_of(doc) if k == key and w == world]
    if not hit:
        raise SystemExit("그런 카드 · 세계가 없다: %s %s" % (key, world))
    lk = hit[0]["look"]
    if n == 2 and not isinstance(lk.get("alt"), dict):
        raise SystemExit("%s %s 에 2안이 없다 — 먼저 alt %s %s" % (key, world, key, world))
    if n == 2:
        lk["pick"] = {world: 2}
    else:
        lk.pop("pick", None)
    errs = check(doc)[0]
    assert not errs, "\n".join(errs)
    with open(os.path.join(ROOT, "data", "city-design.json"), "w", encoding="utf-8") as fo:
        fo.write(json.dumps(doc, ensure_ascii=False, indent=2) + "\n")
    print("%s %s — %d안" % (key, world, n))


IMG_REPOS = ["city-atelier-img", "city-atelier-img-2", "city-atelier-img-3"]   # tools/register-images.py SHARDS 와 같은 차례 — 기록(records/)은 첫 저장소에
REC_WORLD = re.compile(r"^(fantasy|steampunk|cyberpunk)\.([a-z0-9_]+)-ui\.json$")


def rec_variant(r):
    """세계 그림 기록 → 고른 안(1 · 2) 또는 None(옛 기록 — 세지 않는다). generation.design 이 ours2 면 2, ours1 · gpt1 · gpt2 면 1,
    그 밖엔 묶음 기록의 variant(2안 자리 <세계>-ui2.json 을 올린 것) — 옛 ours · gpt_free 만 있는 기록은 None"""
    gen = r.get("generation") or {}
    d = gen.get("design")
    if d == "ours2":
        return 2
    if d in ("ours1", "gpt1", "gpt2"):
        return 1
    if d in (None, "", "ours") and r.get("variant") in (1, 2):
        return r["variant"]
    return None


def picks(check=False, repos=None):
    """그림 저장소 기록에서 고른 안 맞추기(2026-11-29 사용자 「워크플로에서 자동으로 고치게해줘. gpt는 저번에 텍스트 잘못고쳐서 사고친 이력이 있거든」) —
    세계 그림 기록(records/<카드>/<세계>.<화풍>-ui.json — 화풍은 기본 화풍만)의 고른 안(rec_variant)을 세계마다 가장 늦게 올린 것으로 look.pick 에. 옛 기록은 안 센다.
    GPT 세션은 설계표를 손대지 않는다 — 그림 등록 워크플로의 「고른 안」 단계가 --repos img-repo 로 돌린다. 2안이 없는 사람에게 2안 기록이 오면 건너뛰고 알린다"""
    doc = load()
    dirs = [os.path.abspath(r) for r in repos if os.path.isdir(r)] if repos else [os.path.join(os.path.dirname(ROOT), r) for r in IMG_REPOS if os.path.isdir(os.path.join(os.path.dirname(ROOT), r))]
    if not dirs:
        raise SystemExit("그림 저장소(%s)를 코드 저장소 옆에 받아 두거나 --repos 로 준다" % " · ".join(IMG_REPOS))
    out, st = [], default_style()   # 기본 화풍(새 판) 기록만 — 옛 판 그림의 안은 새 판 설계를 정하지 않는다(2026-11-29)
    for key, w, body, _ in people_of(doc):
        seen = []
        for base in dirs:
            rd = os.path.join(base, "records", key)
            if not os.path.isdir(rd):
                continue
            for f in sorted(os.listdir(rd)):
                m = REC_WORLD.match(f)
                if not m or m.group(1) != w or m.group(2) != st:
                    continue
                try:
                    with open(os.path.join(rd, f), encoding="utf-8") as fo:
                        r = json.load(fo)
                except ValueError:
                    continue
                v = rec_variant(r if isinstance(r, dict) else {})
                if v:
                    seen.append((str(r.get("imported") or (r.get("generation") or {}).get("date") or r.get("date") or ""), v))
        if not seen:
            continue
        v = max(seen)[1]
        lk = body["look"]
        if v == 2 and not isinstance(lk.get("alt"), dict):
            out.append("%s %s — 2안 그림인데 설계표에 2안이 없다(건너뜀)" % (key, w))
            continue
        if pick_of(body, w) != v:
            out.append("%s %s — %d안" % (key, w, v))
            if v == 2:
                lk["pick"] = {w: 2}
            else:
                lk.pop("pick", None)
    if not check and any(not o.endswith("(건너뜀)") for o in out):
        errs = check_fn(doc)[0]
        assert not errs, "고른 안을 적은 뒤 검사기가 걸린다:\n" + "\n".join(errs)
        with open(os.path.join(ROOT, "data", "city-design.json"), "w", encoding="utf-8") as fo:
            fo.write(json.dumps(doc, ensure_ascii=False, indent=2) + "\n")
    print("고른 안 맞추기%s — %s" % (" (대조만)" if check else "", " · ".join(out) or "바뀐 것 없음"))


# ── 나이 나누기(2026-12-06) ─────────────────────────────────────────────────────────
# 무리 = 도시 사람 · 랜드마크 사람 × 세계(여섯). 무리마다 AGES 를 AGE_SHARE 몫으로 — 그린 사람도(AGE_QUOTE).
# ages --rebalance: 지금 나이 차례(AGES — 어린 쪽부터, 모르는 값 · 빈 칸은 맨 뒤)로 줄 세우고 같은 나이는 카드 · 세계 열쇠 해시로, 앞에서부터 몫대로 자른다.
#   같은 설계표에 다시 돌리면 바뀜 0(이미 그 차례 · 그 몫이라).
# ages(기본): 빈 칸 · AGES 밖 나이(새 사람)만 — 그 무리에서 몫보다 가장 모자란 값(같으면 어린 쪽)을 준다. 남은 그대로.
# 나이를 바꾸면 look.why 의 나이 말(「20대 초반」 꼴 · 옛 값의 AGE_KO)도 새 값 AGE_KO 로 바꾼다(생성기 「왜 이 외형인가」).
AGE_WHY = re.compile(r"20대 ?(?:초반|중반|후반)")


def age_groups(doc):
    """{(도시|랜드마크, 세계): [(카드 열쇠, 세계 몸)]}"""
    out = {}
    for c in doc.get("cities") or []:
        for card in [c] + (c.get("landmarks") or []):
            kind = "city" if card is c else "landmark"
            key = c["key"] if card is c else c["key"] + "-" + card["key"]
            for w, body in (card.get("worlds") or {}).items():
                if isinstance(body, dict) and isinstance(body.get("look"), dict):
                    out.setdefault((kind, w), []).append((key, body))
    return out


def age_quota(n):
    """n 명을 AGES 몫으로 — 앞에서부터 자른 수(큰 나머지 차례, 같으면 어린 쪽)"""
    raw = [n * AGE_SHARE[a] / 100.0 for a in AGES]
    q = [int(r) for r in raw]
    for i in sorted(range(len(AGES)), key=lambda i: (-(raw[i] - q[i]), i))[:n - sum(q)]:
        q[i] += 1
    return dict(zip(AGES, q))


def age_rank(body):
    a = ((body.get("look") or {}).get("face") or {}).get("age")
    return AGES.index(a) if a in AGES else len(AGES)


def age_why(body, old, new):
    lk = body["look"]
    why = lk.get("why") or ""
    m = AGE_WHY.search(why)
    if not m and old in AGE_KO and AGE_KO[old] in why:
        i = why.index(AGE_KO[old])
        m = (i, i + len(AGE_KO[old]))
    elif m:
        m = m.span()
    if m:
        lk["why"] = why[:m[0]] + AGE_KO[new] + why[m[1]:]


def age_plan(doc, rebalance=False):
    """[(무리, 카드, 세계 몸, 옛 나이, 새 나이)] — 바꿀 것만"""
    out = []
    for (kind, w), rows in sorted(age_groups(doc).items()):
        if rebalance:
            rows = sorted(rows, key=lambda r: (age_rank(r[1]), hkey(r[0] + "|" + w + "|age")))
            q, i = age_quota(len(rows)), 0
            for a in AGES:
                for key, body in rows[i:i + q[a]]:
                    old = body["look"]["face"].get("age")
                    if old != a:
                        out.append(((kind, w), key, body, old, a))
                i += q[a]
        else:
            use = {a: 0 for a in AGES}
            for _, body in rows:
                if body["look"]["face"].get("age") in use:
                    use[body["look"]["face"]["age"]] += 1
            for key, body in sorted(rows, key=lambda r: hkey(r[0] + "|" + w + "|age")):
                old = body["look"]["face"].get("age")
                if old in AGES:
                    continue
                n = sum(use.values()) + 1
                a = min(AGES, key=lambda a: (use[a] - n * AGE_SHARE[a] / 100.0, AGES.index(a)))
                use[a] += 1
                out.append(((kind, w), key, body, old, a))
    return out


def age_count(doc):
    return {g: {a: sum(1 for _, b in rows if b["look"]["face"].get("age") == a) for a in AGES} for g, rows in sorted(age_groups(doc).items())}


def age_warns(doc):
    """무리마다 몫에서 한 명 넘게 벗어나면 알림(새 사람은 ages · 다시 나누기는 ages --rebalance)"""
    out = []
    for (kind, w), cnt in age_count(doc).items():
        n = sum(cnt.values())
        off = [a for a in AGES if abs(cnt[a] - n * AGE_SHARE[a] / 100.0) > 1.0]
        if off:
            out.append("나이 몫이 어긋났다 — %s %s %s(몫 %s) — python -I -X utf8 tools/city-design.py ages [--rebalance]" % (
                "도시" if kind == "city" else "랜드마크", w, " · ".join("%s %d" % (AGE_KO[a], cnt[a]) for a in AGES),
                " · ".join("%d%%" % AGE_SHARE[a] for a in AGES)))
    return out


def ages_make(rebalance=False):
    doc = load()
    before = age_count(doc)
    plan = age_plan(doc, rebalance)
    for _, key, body, old, new in plan:
        body["look"]["face"]["age"] = new
        age_why(body, old, new)
    errs = check(doc)[0]
    assert not errs, "나이를 나눈 뒤 검사기가 걸린다:\n" + "\n".join(errs)
    if plan:
        with open(os.path.join(ROOT, "data", "city-design.json"), "w", encoding="utf-8") as fo:
            fo.write(json.dumps(doc, ensure_ascii=False, indent=2) + "\n")
    after = age_count(doc)
    print("나이 %s — 바뀜 %d명" % ("다시 나누기(--rebalance)" if rebalance else "새 사람 채우기", len(plan)))
    for g in after:
        print("  %s %-9s 앞 %s → 뒤 %s" % ("도시" if g[0] == "city" else "랜드마크", g[1],
                                       " ".join("%s %d" % (a, before[g].get(a, 0)) for a in AGES), " ".join("%s %d" % (a, after[g][a]) for a in AGES)))
    return plan


check_fn = check


# ── 실루엣 나누기(2026-12-07) ───────────────────────────────────────────────────────
# 사용자 「실루엣을 많이 늘려줘」 — 세계마다 실루엣 스물일곱 → 서른여덟(lib/prompt-spec.js *_SILHOUETTES). 새 실루엣이 설계에 실제로 나오게 나눈다.
# 2안: 새 판에 그림 없는 사람(drawn_set() 밖)이고 고른 안이 2가 아닌 사람의 sil_alt 를 — 세계마다 실루엣 수(1안 · 2안 합)가 고르게 될 때까지(가장 많은 것과 가장 적은 것 차이 1 이하)
#   가장 많이 쓰인 실루엣의 자리를 가장 적게 쓰인 실루엣으로 옮긴다(1안 실루엣과 같지 않게 · 같은 도시 무리 같은 세계에서 이미 쓴 것은 뒤로, 같으면 해시).
#   2안 의상 디테일이 새 실루엣과 부딪치면(not_with) 그 2안 디테일만 다시 고른다(1안 디테일과 안 겹치게). 2안 why 의 「sil a→b」 · 「의상 디테일 …」 도 새 값으로.
# 1안: 그림이 하나도 없는 사람만 손으로 고른 것(SIL_1AN) — 1안 motif 글이 옷 꼴을 말해서(가죽 비행 재킷 · 연미복 …) 해시로 바꾸면 motif 와 어긋난다. 새 실루엣이 motif 에 맞는 사람만.
SIL_DATE = "2026-12-07"
SIL_QUOTE = "사용자 「실루엣을 많이 늘려줘」"
SIL_1AN = {   # (카드, 세계): (새 실루엣, 까닭) — 그림이 하나도 없는 사람만
    ("london-buckingham", "fantasy"): ("pannier_gown", "왕궁의 크림 · 금빛 궁정 드레스라 양옆으로 넓게 뻗는 파니에 궁정 드레스가 motif(몸판 · 긴 끌림 자락의 궁정 드레스)와 맞는다"),
}


def _sil_why(why, old, new, dts_old, dts_new):
    why = re.sub(r"sil ([a-z_]+)→" + re.escape(old) + r"\b", lambda m: "sil %s→%s" % (m.group(1), new), why)
    if dts_old != dts_new:
        why = why.replace("의상 디테일 " + " · ".join(dts_old), "의상 디테일 " + " · ".join(dts_new))
    return why + " · 실루엣 새 표로 옮김(%s — %s): %s → %s%s" % (SIL_DATE, SIL_QUOTE, old, new, (", 의상 디테일 %s → %s" % (" · ".join(dts_old), " · ".join(dts_new))) if dts_old != dts_new else "")


def sil_spread(dry=False):
    doc = load()
    assert not check(doc)[0], "검사기가 먼저 통과해야 한다"
    drawn_any, drawn_new = drawn_set(any_edition=True), drawn_set()
    markers = ((doc.get("vocab") or {}).get("markers")) or {}
    rows = {w: detail_rows(w) for w in WORLDS}
    moved1, moved2, kept = [], [], []
    detail_use_init(doc)
    # 1안 — 손으로 고른 것만
    for key, w, body, _ in people_of(doc):
        if (key, w) not in SIL_1AN:
            continue
        new, why = SIL_1AN[(key, w)]
        if (key, w) in drawn_any or body.get("sil") == new:
            kept.append("%s %s 1안(그림 있음 · 이미 같음)" % (key, w))
            continue
        old, dts = body["sil"], list(body.get("outfit_detail") or [])
        body["sil"] = new
        if body.get("sil_alt") == new:
            raise SystemExit("%s %s — 2안 실루엣이 이미 %s" % (key, w, new))
        if dts and any(new in (rows[w][k].get("not_with") or []) for k in dts):
            nd = pick_details(w, new, set(body.get("outfit_detail_alt") or []), (markers.get(w) or {}).get("banned_en") or [], "%s|%s|sil1" % (key, w))
            assert nd, (key, w)
            detail_count(w, dts, -1)
            detail_count(w, nd)
            body["outfit_detail"] = nd
        body["look"]["why"] = body["look"]["why"] + " · 실루엣 새 표로 옮김(%s — %s): %s → %s(%s)" % (SIL_DATE, SIL_QUOTE, old, new, why)
        moved1.append((key, w, old, new))
    # 2안 — 고르게
    for w in WORLDS:
        ban = (markers.get(w) or {}).get("banned_en") or []
        count = {k: 0 for k in SIL_KEYS[w]}
        group = {}
        for key, ww, body, _ in people_of(doc):
            if ww != w:
                continue
            for f in ("sil", "sil_alt"):
                if body.get(f):
                    count[body[f]] += 1
                    group.setdefault(key.split("-")[0], []).append(body[f])
        movable = [(key, body) for key, ww, body, _ in people_of(doc) if ww == w and body.get("sil_alt") and (key, w) not in drawn_new and pick_of(body, w) != 2]
        done = set()
        while True:
            lo = min(count.values())
            hi = max([count[b["sil_alt"]] for k, b in movable if k not in done] or [lo])
            if hi - lo <= 1:
                break
            best = None
            for k, b in movable:
                if k in done or count[b["sil_alt"]] != hi:
                    continue
                for t in [x for x in SIL_KEYS[w] if count[x] == lo]:
                    if t == b.get("sil"):
                        continue
                    dts = list(b.get("outfit_detail_alt") or [])
                    clash = any(t in (rows[w][d].get("not_with") or []) for d in dts)
                    nd = pick_details(w, t, set(b.get("outfit_detail") or []), ban, "%s|%s|sil2" % (k, w)) if clash else dts
                    if not nd:
                        continue
                    rank = (t in group.get(k.split("-")[0], []), clash, hkey("%s|%s|spread|%s" % (k, w, t)))
                    if best is None or rank < best[0]:
                        best = (rank, k, b, t, nd)
            if best is None:
                print("  %s — 더 옮길 자리가 없다(차이 %d)" % (w, hi - lo))
                break
            _, k, b, t, nd = best
            old, dts = b["sil_alt"], list(b.get("outfit_detail_alt") or [])
            b["sil_alt"] = t
            if nd != dts:
                detail_count(w, dts, -1)
                detail_count(w, nd)
                b["outfit_detail_alt"] = nd
            b["look"]["alt"]["why"] = _sil_why(b["look"]["alt"]["why"], old, t, dts, nd)
            count[old] -= 1
            count[t] += 1
            group.setdefault(k.split("-")[0], []).append(t)
            done.add(k)
            moved2.append((k, w, old, t))
    # 낱말 상한 — 넘는 사람은 되돌린다
    over1 = over_cap(doc, [(k, w) for k, w, _, _ in moved1], variant=1)
    over2 = over_cap(doc, [(k, w) for k, w, _, _ in moved2])
    if over1 or over2:
        raise SystemExit("낱말 상한을 넘는다 — 1안 %s · 2안 %s" % (over1, over2))
    errs = check(doc)[0]
    assert not errs, "실루엣을 옮긴 뒤 검사기가 걸린다:\n" + "\n".join(errs[:20])
    if not dry:
        with open(os.path.join(ROOT, "data", "city-design.json"), "w", encoding="utf-8") as fo:
            fo.write(json.dumps(doc, ensure_ascii=False, indent=2) + "\n")
    for w in WORLDS:
        c = {}
        for key, ww, body, _ in people_of(doc):
            if ww == w:
                for f in ("sil", "sil_alt"):
                    if body.get(f):
                        c[body[f]] = c.get(body[f], 0) + 1
        new = SIL_KEYS[w][27:]
        print("%s — 1안 %d · 2안 %d 옮김 · 실루엣 수 %d~%d · 새 실루엣 %s" % (w, sum(1 for x in moved1 if x[1] == w), sum(1 for x in moved2 if x[1] == w), min(c.get(k, 0) for k in SIL_KEYS[w]), max(c.values()), " ".join("%s %d" % (k, c.get(k, 0)) for k in new)))
    print("실루엣 나누기%s — 1안 %d · 2안 %d%s" % (" (대조만)" if dry else "", len(moved1), len(moved2), (" · 둠: " + ", ".join(kept)) if kept else ""))
    return moved1, moved2

# ── 2안 색 구성(2026-12-07) ─────────────────────────────────────────────────────────
# 사용자 「세계컷 설계 1,2 안의 색상 구성을 다르게 해줘. 삼국공방처럼」 → 「같은 계열 안에서 바꾸기」(삼국 공방 PALETTE — 계열 · shade · 금속 · 덧색, 「2안 팔레트는 세 칸 모두 1안과 달라야 한다」 를 도시 꼴로).
# 1안은 그대로(그 사람의 palette 글 + 「— one of these as her accent colour」). 2안 = 같은 palette(pal_src — 세계 palette > 랜드마크는 부모 세계 palette > 도시 palette, lib/prompt-city.js row 와 같다)의 색을 다시 짠 것:
#   lead(주색 — 금속 아닌 그 palette 색, 1안 첫 색과 다름) · rest(남은 색, palette 차례 그대로) · metal(PALETTE_ALT.metals 열쇠 — 1안 palette 의 첫 금속 갈래의 near, 금속이 없으면 그 세계 none(기본 금속 implied 빼고)) ·
#   accent(덧색 — 그 palette 의 다른 색 하나, 주색 · 바꾼 금속이 아님) · value(명도 — 주색이 어두운 색이면 밝은 톤 X, 밝은 색이면 짙은 톤 X) · keep(「only …」 자리 말 · 「;」 뒤 말 — 1안 글 그대로).
# 같은 palette 를 쓰는 사람(그 세계 · 같은 글)끼리 (lead, value, metal, accent) 짝은 겹치지 않고, 주색 · 명도 · 금속은 적게 쓰인 것부터(같으면 카드 · 세계 해시).
# 고른 그림이 2안인 사람(look.pick = 2)은 건드리지 않는다(그 그림과 설계가 맞아야). 그 밖의 2안은 다 받는다(1안 지시문은 글자 그대로).
PAL_DATE = "2026-12-07"
PAL_QUOTE = "사용자 「세계컷 설계 1,2 안의 색상 구성을 다르게 해줘. 삼국공방처럼」 → 「같은 계열 안에서 바꾸기」"
PAL_METAL = re.compile(r"(?:^|[\s-])(gold(?: leaf)?|gilt|silver|brass|bronze|copper|chrome|steel|platinum|pewter)$", re.I)
PAL_NOT_METAL = re.compile(r"stone|sand|travertine|dawn|orange|marble|grey|sun-gold", re.I)   # 금빛 돌 · 새벽빛 · 은회색처럼 금속 낱말로 끝나도 색인 것
PAL_DARK = re.compile(r"\b(?:deep|dark|night|black|midnight|indigo|navy|prussian|ink|evergreen|mahogany|wine|dusk|basalt)\b|night-|blue-black", re.I)
PAL_LIGHT = re.compile(r"\b(?:white|cream|ivory|pearl|snow|pale|light|marble|limestone|travertine|blossom|pastel|silver)\b", re.I)


# 2안 주색이 되면 안 되는 갈래(2026-12-07 — palette why 가 그 색을 바탕에 두지 말라고 한 자리. keep 「only …」 말이 아니라 why 글에만 있는 것). 열쇠는 palette 글 그대로(글을 고치면 check 가 건다)
PAL_LEAD_BAN = {
    "white, taegeuk red and taegeuk blue, with black accents": ("red", "서울 판타지 — 사용자 2026-11-20 「판타지 쪽 색상이 너무 붉은색이라 중국 느낌」 → 「의상색을 빨/청에 검정이랑 흰색으로 포인트 — 태극기처럼」: 주색은 파랑 · 흰, 빨강은 둘째 색 · 덧색으로"),
    "honey-gold travertine, burnished gold and crimson sailcloth under a clear Roman sky blue": ("red", "로마 콜로세움 판타지 — palette why 「붉은 금빛으로만 몰리지 않게」: 진홍 주색에 금이면 붉은 금빛 옷"),
}


def pal_metal(item):
    """palette 낱말 하나 → 금속 갈래(gold · silver · brass · bronze · copper · chrome) 또는 None(색)"""
    t = (item or "").strip()
    if PAL_NOT_METAL.search(t):
        return None
    m = PAL_METAL.search(t)
    if not m:
        return None
    n = m.group(1).lower()
    return {"gold leaf": "gold", "gilt": "gold", "platinum": "silver", "pewter": "silver", "steel": "chrome"}.get(n, n)


def _pal_items(s):
    out = []
    for p in re.split(r",\s*(?:and\s+)?|\s+and\s+|\s+(?:on|against|under)\s+", s or ""):
        p = re.sub(r"^(?:a|the)\s+", "", p.strip())
        if p:
            out.append(p)
    return out


def pal_parse(text):
    """palette 글 → { items(차례대로 — 첫 덩이 + with 뒤 덧색), first(1안 첫 색), keep(자리 말 — 그대로 싣는다) }"""
    t = (text or "").strip().rstrip(".")
    keep, tail = "", ""
    i = t.find(";")
    if i >= 0:
        t, tail = t[:i], t[i + 1:].strip()
    m = re.search(r",?\s+with\s+", t)
    main, minor = (t[:m.start()], t[m.end():]) if m else (t, "")
    if minor and re.search(r"\bonly\b| of the |shifting", minor):
        keep, minor = "with " + minor, ""
    if tail:
        keep = (keep + "; " + tail) if keep else tail
    mi = _pal_items(main)
    mn = [re.sub(r"^(?:a\s+)?(?:touch of|little|glint of|gleam of|fine|soft)\s+", "", x).replace(" accents", "").strip() for x in _pal_items(minor)]
    acc = [x for x in mn if x] + [re.sub(r"\s+accents?$", "", x) for x in mi if re.search(r"\saccents?$", x)]   # 1안 덧색 자리(끝 with 마디 · 「X accents」) — 2안 주색이 못 된다
    return {"items": mi + [x for x in mn if x], "first": mi[0] if mi else "", "keep": keep, "accent_only": acc}


def pal_src(doc, key, w):
    """그 사람의 palette 글 — 세계 palette > (랜드마크) 부모 도시 세계 palette > 도시 palette"""
    ck, _, lk = key.partition("-")
    c = next((x for x in doc["cities"] if x["key"] == ck), None)
    if c is None:
        return ""   # 망가진 표 — 다른 검사가 건다
    if lk:
        lw = ((next((x for x in c.get("landmarks") or [] if x["key"] == lk), None) or {}).get("worlds") or {}).get(w) or {}
        if (lw.get("palette") or {}).get("en"):
            return lw["palette"]["en"]
    cw = (c.get("worlds") or {}).get(w) or {}
    return ((cw.get("palette") or {}).get("en")) or (c.get("palette") or {}).get("en") or ""


def pal_plan(text, w):
    """palette 글 → 고를 거리 { items, keep, first, metal_item(바꿀 금속 낱말 또는 None), leads, metals, values(주색마다) }"""
    PA = vocab()["pal"]
    p = pal_parse(text)
    metal_item = next((x for x in p["items"] if pal_metal(x)), None)
    fam = pal_metal(metal_item) if metal_item else None
    metals = [k for k in (PA["near"][fam] if fam else [m for m in PA["none"].get(w, []) if m != PA["implied"].get(w)])]
    ban = PAL_LEAD_BAN.get((text or "").strip(), ("", ""))[0]
    leads = [x for x in p["items"] if not pal_metal(x) and x != p["first"] and x not in p["accent_only"] and not (ban and ban in pal_hues(x))]
    text_l = (text or "").lower()

    def values(lead):
        out = [v["key"] for v in PA["values"]]
        if PAL_DARK.search(lead):
            out = [v for v in out if v != "light"]
        elif PAL_LIGHT.search(lead):
            out = [v for v in out if v != "deep"]
        if "midtones" in text_l:
            out = [v for v in out if v not in ("light", "deep")]
        if "saturated" in text_l:
            out = [v for v in out if v != "muted"]
        return out
    return dict(p, metal_item=metal_item, fam=fam, metals=metals, leads=leads, values=values, ban=ban)


def pal_rest(plan, lead, accent):
    return [x for x in plan["items"] if x not in (lead, accent, plan["metal_item"])]


# 색 갈래(2026-12-07 신수 공방 사용자 「응 그렇게 고쳐줘」 — 공방 공통): 2안 덧색(accent)이 2안 주색 · 둘째 색(rest) · 금속과 같은 갈래면 한 덩어리로 묻힌다
# (진홍 옷에 짙은 빨강 덧색, 흰 셔츠에 진주 흰 덧색, 금 장식에 노랑 덧색, 갈색 가죽에 황갈 바늘땀). 금 · 놋쇠 = 노랑, 로즈골드 = 분홍, 구리 = 주황, 청동 = 갈색, 은 · 크롬 무리는 갈래 없음.
# 갈래를 못 읽는 덧색(clear crystal light 같은 것)은 덧색으로 쓰지 않고, tan · beige · ochre 무리는 갈색으로 읽는다.
# 1안 덧색 = palette 끝 「with …」 마디(「black accents」 · 「vermilion only on the gates」 — 「;」 뒤 말은 빼고) — 2안 덧색은 그 갈래도 피한다.
PAL_HUES = {k: re.compile(r"\b(?:" + v + r")\b", re.I) for k, v in {
    "white": r"white|ivory|cream|pearl|snow|snowcap|alabaster",
    "black": r"black|ink|onyx|obsidian|jet|charcoal",
    "grey": r"grey|gray|slate|ash|smoke",
    "red": r"red|vermilion|crimson|scarlet|ruby|wine|burgundy|cinnabar|maroon|oxblood",
    "orange": r"orange|amber|terracotta|rust|persimmon|coral|apricot|tangerine|marigold",
    "yellow": r"yellow|saffron|honey|mustard|lemon|citrine|gold|golden|gilded|sulphur|ginkgo",
    "brown": r"brown|tan|khaki|beige|tawny|umber|chestnut|sepia|camel|taupe|ochre|mocha|mahogany|tea|bronze",
    "green": r"green|jade|emerald|sage|moss|leaf|olive|pine|forest|malachite|celadon|mint|matcha|verdigris|evergreen",
    "teal": r"teal|aqua|aquamarine|turquoise|cyan|seafoam",
    "blue": r"blue|azure|sapphire|lapis|navy|cobalt|indigo|cerulean|ultramarine|midnight",
    "purple": r"violet|lilac|lavender|plum|purple|amethyst|orchid|mauve|thistle",
    "pink": r"pink|rose|magenta|blush|fuchsia|peony",
}.items()}
PAL_HUES_STUFF = {k: re.compile(r"\b(?:" + v + r")\b", re.I) for k, v in {   # 돌 · 흙 낱말 — 색 낱말이 없을 때만(「red marble」 은 빨강, 「warm pale marble」 은 흰)
    "white": r"marble|limestone|travertine|foam", "brown": r"sand|sandstone|earth", "red": r"brick",
}.items()}
PAL_METAL_HUE = {"gold": "yellow", "antique_gold": "yellow", "pale_gold": "yellow", "brass": "yellow", "rose_gold": "pink", "copper": "orange", "bronze": "brown"}   # 1안 금속 갈래 · 2안 금속 열쇠 → 색 갈래(나머지 없음)
PAL_HUE_KO = {"white": "흰", "black": "검정", "grey": "회색", "red": "빨강", "orange": "주황", "yellow": "노랑", "brown": "갈색", "green": "초록", "teal": "청록", "blue": "파랑", "purple": "보라", "pink": "분홍"}


def pal_hues(item):
    """palette 낱말(또는 마디) 하나 → 색 갈래 모음. 금속 낱말은 그 금속 갈래로(은 · 크롬은 없음)"""
    t = (item or "").strip()
    fam = pal_metal(t)
    if fam:
        m = PAL_METAL.search(t)
        return ({PAL_METAL_HUE[fam]} if fam in PAL_METAL_HUE else set()) | pal_hues(t[:m.start()])
    t = re.sub(r"rose-window", "", t, flags=re.I)   # 장미창(성당 창) — 분홍 아님
    return {k for k, r in PAL_HUES.items() if r.search(t)} or {k for k, r in PAL_HUES_STUFF.items() if r.search(t)}


def pal_accent_one(text):
    """1안 덧색 마디 — palette 끝 「with …」(「;」 뒤 말은 뺀다). 없으면 ''"""
    t = (text or "").strip().rstrip(".").split(";")[0]
    m = re.search(r",?\s+with\s+", t)
    return t[m.end():] if m else ""


def pal_hue_errs(plan, lead, metal, accent, text):
    """2안 덧색 갈래 규칙 — 어긋난 까닭 목록(빈 목록이면 통과)"""
    ga = pal_hues(accent)
    if not ga:
        return ["덧색 %r 의 색 갈래를 못 읽는다(덧색으로 안 쓴다)" % accent]
    out = []
    near = pal_hues(lead) | {PAL_METAL_HUE[metal]} if metal in PAL_METAL_HUE else pal_hues(lead)
    for x in pal_rest(plan, lead, accent):
        near |= pal_hues(x)
    same = ga & near
    if same:
        out.append("덧색 %r 가 2안 주색 · 둘째 색 · 금속과 같은 갈래(%s)" % (accent, " · ".join(PAL_HUE_KO[h] for h in sorted(same))))
    one = ga & pal_hues(pal_accent_one(text))
    if one:
        out.append("덧색 %r 가 1안 덧색(with %s)과 같은 갈래(%s)" % (accent, pal_accent_one(text), " · ".join(PAL_HUE_KO[h] for h in sorted(one))))
    return out


def pal_errors(doc):
    """2안 색 구성 검사 — 꼴 · 그 palette 와 맞음 · 1안과 다름 · 같은 palette 안 짝 겹침. 2안이 있는데 palette_alt 가 없으면(고른 그림이 2안인 사람 말고) 알림"""
    errs, warns, PA = [], [], vocab()["pal"]
    mkeys, vkeys = {m["key"] for m in PA["metals"]}, {v["key"] for v in PA["values"]}
    groups = {}
    for key, w, body, _ in people_of(doc):
        wh, pa = "%s %s" % (key, w), body.get("palette_alt")
        has_alt = isinstance((body.get("look") or {}).get("alt"), dict)
        if pa is None:
            if has_alt and pick_of(body, w) != 2 and pal_pick(doc, key, w, body, {}, {})[2]:   # 덧색 갈래 규칙에 맞는 짝이 아예 없으면 1안 색 줄 그대로(알림 없음)
                warns.append(wh + " 2안 색 구성(palette_alt)이 없다 — python -I -X utf8 tools/city-design.py palette")
            continue
        if not has_alt:
            errs.append(wh + " palette_alt 는 2안(look.alt)이 있을 때만")
            continue
        if not isinstance(pa, dict):
            errs.append(wh + " palette_alt 는 { lead, rest, metal, accent, value, keep, why }")
            continue
        src = pal_src(doc, key, w)
        if not src:
            continue
        plan = pal_plan(src, w)
        lead, acc = pa.get("lead"), pa.get("accent")
        if lead in plan["accent_only"]:
            errs.append("%s 2안 주색 %r 는 1안 palette 의 덧색 자리 색(포인트로만 — %s)" % (wh, lead, src))
        elif plan["ban"] and plan["ban"] in pal_hues(lead or ""):
            errs.append("%s 2안 주색 %r 가 주색이 되면 안 되는 갈래(%s) — %s" % (wh, lead, PAL_HUE_KO[plan["ban"]], PAL_LEAD_BAN[src.strip()][1]))
        elif lead not in plan["leads"]:
            errs.append("%s 2안 주색 %r 가 그 palette(%s)의 금속 아닌 색이 아니거나 1안 첫 색(%s)과 같다" % (wh, lead, src, plan["first"]))
        if acc not in plan["items"] or acc in (lead, plan["metal_item"]):
            errs.append("%s 2안 덧색 %r 가 그 palette 의 다른 색이 아니다(주색 · 바꾼 금속은 안 된다)" % (wh, acc))
        if pa.get("metal") not in mkeys or pa.get("metal") not in plan["metals"]:
            errs.append("%s 2안 금속 %r 는 1안 palette 금속(%s)의 가까운 다른 금속(%s) 가운데 하나" % (wh, pa.get("metal"), plan["metal_item"] or "없음 — 그 세계", " · ".join(plan["metals"])))
        if pa.get("value") not in vkeys or (lead in plan["leads"] and pa.get("value") not in plan["values"](lead)):
            errs.append("%s 2안 명도 %r 가 표에 없거나 주색과 어긋난다" % (wh, pa.get("value")))
        if pa.get("rest") != pal_rest(plan, lead, acc) or (pa.get("keep") or "") != plan["keep"]:
            errs.append("%s palette_alt 의 rest · keep 가 지금 palette 글과 안 맞는다 — palette 를 고쳤으면 python -I -X utf8 tools/city-design.py palette --redo" % wh)
        if not (pa.get("why") or "").strip():
            errs.append(wh + " palette_alt.why 가 비었다")
        if acc in plan["items"] and lead in plan["leads"]:
            errs += ["%s 2안 %s — 덧색은 2안 안에서 다른 갈래로(palette --redo)" % (wh, e) for e in pal_hue_errs(plan, lead, pa.get("metal"), acc, src)]
        tup = (lead, pa.get("value"), pa.get("metal"), acc)
        groups.setdefault((w, src), {}).setdefault(tup, []).append(wh)
    srcs = {pal_src(doc, k, w) for k, w, _, _ in people_of(doc)}
    for t in PAL_LEAD_BAN:
        if t not in srcs:
            errs.append("PAL_LEAD_BAN 열쇠 %r 가 지금 어느 palette 글과도 안 맞는다 — palette 를 고쳤으면 열쇠도" % t)
    for (w, src), tups in groups.items():
        for tup, who in tups.items():
            if len(who) > 1:
                errs.append("같은 palette(%s) 2안 색 구성 짝 %s 가 겹친다 — %s" % (src, " · ".join(tup), ", ".join(who)))
    return errs, warns


def pal_pick(doc, key, w, body, use, taken, salt=0, skip=()):
    """한 사람의 2안 색 구성 후보(차례대로) — 적게 쓰인 주색 · 명도 · 금속 · 덧색 먼저, 같으면 해시. skip 은 앞에서 버린 짝"""
    src = pal_src(doc, key, w)
    plan = pal_plan(src, w)
    g = (w, src)
    cands = []
    for lead in plan["leads"]:
        for val in plan["values"](lead):
            for mt in plan["metals"]:
                for acc in plan["items"]:
                    if acc in (lead, plan["metal_item"]) or pal_hue_errs(plan, lead, mt, acc, src):
                        continue
                    tup = (lead, val, mt, acc)
                    if tup in taken.get(g, set()) or tup in skip:
                        continue
                    u = lambda f, v: use.get((g, f, v), 0)
                    cands.append(((u("lead", lead), u("value", val), u("metal", mt), u("accent", acc), hkey("%s|%s|pal%d|%s" % (key, w, salt, "|".join(tup)))), tup))
    cands.sort()
    return plan, src, [t for _, t in cands]


def pal_count(use, g, tup, d=1):
    for f, v in zip(("lead", "value", "metal", "accent"), tup):
        use[(g, f, v)] = use.get((g, f, v), 0) + d


def palette_make(redo=False, only=None, doc=None, write=True):
    """2안 색 구성 짓기 — 2안이 있고 고른 그림이 2안이 아닌 사람 가운데 palette_alt 가 없는 사람(redo 면 모두 다시). only = {(카드, 세계)} 면 그 사람만"""
    doc = doc or load()
    PA = vocab()["pal"]
    vko = {v["key"]: v["ko"] for v in PA["values"]}
    mko = {m["key"]: m["ko"] for m in PA["metals"]}
    todo, skipped = [], []
    for key, w, body, _ in people_of(doc):
        if not isinstance((body.get("look") or {}).get("alt"), dict) or (only is not None and (key, w) not in only):
            continue
        if pick_of(body, w) == 2:
            skipped.append("%s %s" % (key, w))
            continue
        if redo or not isinstance(body.get("palette_alt"), dict):
            body.pop("palette_alt", None)
            todo.append((key, w, body))
    use, taken = {}, {}
    for key, w, body, _ in people_of(doc):
        pa = body.get("palette_alt")
        if isinstance(pa, dict):
            g = (w, pal_src(doc, key, w))
            tup = (pa.get("lead"), pa.get("value"), pa.get("metal"), pa.get("accent"))
            taken.setdefault(g, set()).add(tup)
            pal_count(use, g, tup)
    todo.sort(key=lambda x: hkey("%s|%s|palorder" % (x[0], x[1])))
    made, cands, none = {}, {}, []

    def put(key, w, body, tup, plan, src):
        lead, val, mt, acc = tup
        body["palette_alt"] = {"lead": lead, "rest": pal_rest(plan, lead, acc), "metal": mt, "accent": acc, "value": val, "keep": plan["keep"],
                               "why": "우리 2안 색 구성(%s, tools/city-design.py palette — 같은 palette 안에서, 카드 · 세계 해시): 1안 「%s」 주색(첫 색) → 2안 주색 「%s」 · %s · 금속 %s → %s(%s) · 덧색 「%s」. %s" % (
                                   PAL_DATE, plan["first"], lead, vko[val], plan["metal_item"] or "(없음)", PA["metals"][[m["key"] for m in PA["metals"]].index(mt)]["en"], mko[mt], acc, PAL_QUOTE)}
        g = (w, src)
        taken.setdefault(g, set()).add(tup)
        pal_count(use, g, tup)

    for key, w, body in todo:
        plan, src, cs = pal_pick(doc, key, w, body, use, taken)
        if not cs and not pal_pick(doc, key, w, body, {}, {})[2]:
            none.append("%s %s" % (key, w))   # 덧색 갈래 규칙(주색 · 둘째 색 · 금속 · 1안 덧색과 다른 갈래)에 맞는 덧색이 그 palette 에 없다 — 2안도 1안 색 줄
            continue
        if not cs:
            raise SystemExit("%s %s — 2안 색 구성 후보가 없다(palette: %s)" % (key, w, src))
        put(key, w, body, cs[0], plan, src)
        made[(key, w)] = body
    # 낱말 상한 — 넘는 사람은 더 짧은 짝(낱말 수 적은 것부터)으로
    over = over_cap(doc, list(made)) if made else []
    for key, w in over:
        body = made[(key, w)]
        old = body.pop("palette_alt")
        g = (w, pal_src(doc, key, w))
        tup0 = (old["lead"], old["value"], old["metal"], old["accent"])
        taken[g].discard(tup0)
        pal_count(use, g, tup0, -1)
        plan, src, cs = pal_pick(doc, key, w, body, use, taken, skip={tup0})
        cs.sort(key=lambda t: len(" ".join([t[0], t[3]] + pal_rest(plan, t[0], t[3])).split()))
        for tup in cs:
            put(key, w, body, tup, plan, src)
            if not over_cap(doc, [(key, w)]):
                print("  낱말 상한 — %s %s 짧은 짝으로" % (key, w))
                break
            taken[g].discard(tup)
            pal_count(use, g, tup, -1)
            body.pop("palette_alt")
        else:
            raise SystemExit("%s %s — 낱말 상한 안의 2안 색 구성이 없다" % (key, w))
    if write:
        errs = check(doc)[0]
        assert not errs, "2안 색 구성을 넣은 뒤 검사기가 걸린다:\n" + "\n".join(errs[:20])
        with open(os.path.join(ROOT, "data", "city-design.json"), "w", encoding="utf-8") as fo:
            fo.write(json.dumps(doc, ensure_ascii=False, indent=2) + "\n")
        print("2안 색 구성%s — %d명 · 고른 그림이 2안이라 건너뜀 %d명%s" % (" 다시 짓기" if redo else "", len(made), len(skipped), (": " + ", ".join(skipped)) if skipped else ""))
        if none:
            print("  덧색 갈래 규칙에 맞는 짝이 없어 1안 색 줄 그대로 %d명: %s" % (len(none), ", ".join(none)))
    return made, skipped


# ── 세계컷 가슴 재단(2026-12-09) ─────────────────────────────────────────────────────
# CHEST_QUOTE. 설계표 worlds.<세계>.chest(1안) · chest_alt(2안 — 2안이 있을 때만) = cleavage(비우면 이것) · underboob · sideboob(lib/prompt-spec.js CHEST · CHEST_KEYS).
# 조립기 lib/prompt-city.js exposureLine 이 그 세계 노출 글(vocab.wear.<세계>.<단계>)의 「(natural )cleavage」 마디만 chestCut 으로 바꾼다 — 그 글이 없으면 못 바꾸므로 check 가 오류.
# chest: 고른 그림이 있는 설계는 건드리지 않는다 — 1안은 그림이 하나도 없는 사람(화풍 아무거나, drawn_set(any_edition=True))만, 2안은 고른 안이 2(look.pick)가 아닌 사람만.
#   그 밖에 칸이 빈(chest · chest_alt 열쇠가 없는) 안을 카드 · 세계 · 안 차례로 세며 세계마다 「몫 대비 가장 적게 쓰인 것」(CHEST_SHARE — 다섯에 하나씩) — 같은 사람 1안 · 2안이 같은
#   non-cleavage 가 되지 않게, 낱말 상한(WORD_CAP)을 넘기면 cleavage. 고른 값은 cleavage 도 적어 두어 다시 돌리면 바뀜 0(난수 없음).
CHEST_DATE = "2026-12-09"
CHEST_QUOTE = "사용자 「세계컷, 일상컷 공통 의상중에 언더붑이나 사이드붑의상도 있음 좋겠는데」 → 「모든 공방」"
CHEST_SHARE = {"underboob": 1, "sideboob": 1, "cleavage": 3}   # 다섯에 하나씩
CHEST_CUE = "cleavage"   # 조립기 chestCut 은 「(natural )cleavage」 든 첫 마디를 바꾼다


def chest_errors(doc):
    """가슴 재단 검사 — 값은 CHEST_KEYS · chest_alt 는 2안이 있을 때만 · 1안 · 2안이 같은 non-cleavage 아님 · non-cleavage 면 그 세계 노출 글에 「cleavage」(바꿀 마디)"""
    errs, keys = [], vocab().get("chest") or []
    wear = (doc.get("vocab") or {}).get("wear") or {}
    for key, w, body, _ in people_of(doc):
        wh, has_alt = "%s %s" % (key, w), isinstance((body.get("look") or {}).get("alt"), dict)
        if "chest_alt" in body and not has_alt:
            errs.append(wh + " chest_alt 는 2안(look.alt)이 있을 때만")
        vals = []
        for f, tag in (("chest", "1안"), ("chest_alt", "2안")):
            if f not in body:
                continue
            v = body[f]
            if v not in keys:
                errs.append("%s %s 가슴 재단 %s=%r 는 %s 가운데 하나" % (wh, tag, f, v, " · ".join(keys)))
                continue
            if v != "cleavage":
                vals.append(v)
                if CHEST_CUE not in ((wear.get(w) or {}).get("bold") or ""):
                    errs.append("%s %s 가슴 재단 %s 인데 %s 노출 글(vocab.wear.%s.bold)에 %r 가 없어 바꾸지 못한다" % (wh, tag, v, w, w, CHEST_CUE))
        if len(vals) == 2 and vals[0] == vals[1]:
            errs.append("%s 1안 · 2안 가슴 재단이 둘 다 %s — 같은 non-cleavage 는 한 안만" % (wh, vals[0]))
    return errs


def chest_make():
    """가슴 재단 나누기 — 칸이 빈 안만(위 규칙). 고른 값 수 · 건너뛴 수를 적는다"""
    doc = load()
    any_drawn, _ = locks()
    use = {}   # {(세계, 값): 수} — 적어 둔 값 모두(그린 사람 것도)
    for key, w, body, _ in people_of(doc):
        for f in ("chest", "chest_alt"):
            if f in body:
                use[(w, body[f])] = use.get((w, body[f]), 0) + 1
    made, skipped = [], {"1안 그림 있음": 0, "2안 고름": 0}
    for key, w, body, _ in people_of(doc):
        has_alt = isinstance((body.get("look") or {}).get("alt"), dict)
        for f, n in (("chest", 1), ("chest_alt", 2)):
            if n == 2 and not has_alt:
                continue
            if n == 1 and (key, w) in any_drawn:
                skipped["1안 그림 있음"] += 1
                continue
            if n == 2 and pick_of(body, w) == 2:
                skipped["2안 고름"] += 1
                continue
            if f in body:
                continue
            other = body.get("chest_alt" if n == 1 else "chest")
            cands = [v for v in CHEST_SHARE if v == "cleavage" or v != other]
            v = min(cands, key=lambda v: ((use.get((w, v), 0) + 1) / CHEST_SHARE[v], list(CHEST_SHARE).index(v)))
            body[f] = v
            use[(w, v)] = use.get((w, v), 0) + 1
            if v != "cleavage":
                made.append((key, w, n, f, v))
    # 낱말 상한 — 넘으면 그 안은 cleavage
    for n in (1, 2):
        who = [(k, w) for k, w, nn, _, _ in made if nn == n]
        for k, w in over_cap(doc, who, n):
            body = [b for kk, ww, b, _ in people_of(doc) if (kk, ww) == (k, w)][0]
            f = "chest" if n == 1 else "chest_alt"
            print("  낱말 상한 — %s %s %d안 %s → cleavage" % (k, w, n, body[f]))
            body[f] = "cleavage"
    errs = check(doc)[0]
    assert not errs, "가슴 재단을 넣은 뒤 검사기가 걸린다:\n" + "\n".join(errs[:20])
    with open(os.path.join(ROOT, "data", "city-design.json"), "w", encoding="utf-8") as fo:
        fo.write(json.dumps(doc, ensure_ascii=False, indent=2) + "\n")
    cnt = {}
    for key, w, body, _ in people_of(doc):
        for f in ("chest", "chest_alt"):
            if f in body:
                cnt[body[f]] = cnt.get(body[f], 0) + 1
    print("가슴 재단 — %s · 건너뜀(고른 그림 있는 설계) %s" % (" · ".join("%s %d" % (k, cnt.get(k, 0)) for k in CHEST_SHARE), " · ".join("%s %d" % kv for kv in skipped.items())))


# ── 도시 r2 고른 결과로 얼굴 다듬기 · 디자인 아이디어(2026-12-10) ─────────────────────────────
# 도시 r2 세계컷 129장에서 고른 안을 세어 보니(사용자 「우선 도시쪽에서 우리안과 gpt 안 선택 비율먼저 확인해주고, 뽑힌 결과에 대해 분석해줘」)
# 센 얼굴 낱말(STRONG)이 한 안에 0개면 63% · 1개 46% · 2개 30% · 3개 26% · 4개 21% · 5개 0% 뽑혔고, 이긴 GPT 설계는 평균 0.6개(우리 2.2개).
# 인상은 사나움 · 장난기 · 새침 쪽이 덜 뽑혔다(IMP_BAN — 우리 안 기준 0~29%, 우아 · 몽환 · 순수는 53~75%), GPT 는 볼을 늘 적었고(통통한 볼 20장),
# 의상 구조에 랜드마크를 한 줄 넣었다(Design idea). → 사용자 「1,2,3,4 만 해줘. 그리고 도시 추가할 때도 같은 룰 적용해주고」(SOFTEN_QUOTE):
# 1 센 얼굴 낱말은 한 안에 STRONG_MAX 개까지 · 한 사람의 두 안 가운데 하나는 0개, 2 인상 IMP_BAN 없이, 3 얼굴형이 받는 볼(CHEEK_OF)은 늘 적고,
# 4 worlds.<세계>.idea(1안) · idea_alt(2안) = { en, ko } — 그 랜드마크 · 도시의 생김새 하나를 옷의 구조(겹침 · 단면 · 트임 · 여밈 · 조각 배열)에 —
# 조립기는 실루엣 줄 뒤 「Design idea: …」(lib/prompt-city.js — 비면 줄 없음, 그린 사람 지시문은 그대로).
# 검사(soften_errors)는 새 판에 그림이 없는 사람(locks()[1])만 — 랜드마크 전부와 앞으로 더할 도시. 그린 도시 사람은 고른 그림이 있어 두었다.
# 랜드마크 1안은 옛 판에서 그렸어도 고쳤다(새 판에서 다시 그린다 — 이 일은 사용자가 랜드마크에 해 달라 한 것, 옛 판 그림 · 기록은 그대로).
SOFTEN_DATE = "2026-12-10"
SOFTEN_QUOTE = "사용자 「1,2,3,4 만 해줘. 그리고 도시 추가할 때도 같은 룰 적용해주고」"
STRONG = {"face_shape": ("square_soft", "long", "angular"),
          "eyes": ("sleepy", "fox", "monolid_long", "narrow_upturned", "phoenix", "cat", "hooded"),
          "brows": ("thick_arched", "straight_short", "low_heavy"),
          "nose": ("aquiline",),
          "lips": ("cat_mouth", "downturned", "wide_smile")}
# 덜 뽑힌 차례(앞이 먼저 바꾼다) — 도시 r2 우리 안 뽑힌 비율(뽑힘/나옴)
STRONG_RANK = ("cat_mouth", "sleepy", "square_soft", "fox", "aquiline", "thick_arched", "long", "monolid_long", "straight_short", "downturned",
               "wide_smile", "low_heavy", "narrow_upturned", "phoenix", "cat", "hooded", "angular")
STRONG_MAX = 1
IMP_BAN = ("androgynous", "sassy", "mature", "fierce", "mischievous", "coquettish", "rugged", "wistful", "icy", "glamorous", "sharp",
           "provocative", "languid")   # 뒤 둘은 2026-12-28 눈매(EYE_SHARP) — 글에 반쯤 감긴 · 졸린 눈이 들어 있다
IMP_TO = {"fierce": ("regal", "cool", "stoic"), "sharp": ("cool", "regal", "elegant"), "icy": ("cool", "elegant", "mysterious"), "rugged": ("stoic", "confident"),
          "androgynous": ("cool", "stoic"), "mature": ("elegant", "femme_fatale"), "sassy": ("confident", "femme_fatale"), "mischievous": ("cheerful", "elegant"),
          "coquettish": ("seductive", "femme_fatale"), "wistful": ("dreamy", "soft", "melancholic"), "glamorous": ("elegant", "femme_fatale", "seductive"),
          "provocative": ("confident", "cheerful"), "languid": ("dreamy", "soft")}
IMP_GOOD = ("elegant", "dreamy", "soft", "femme_fatale", "regal", "seductive", "mysterious", "cool", "innocent", "cute", "stoic", "cheerful", "confident")
SOFT_TO = {"face_shape": {"square_soft": ("oval", "heart", "diamond", "round"), "long": ("oval", "heart", "diamond", "round"), "angular": ("diamond", "oval", "heart")},
           "eyes": {"sleepy": ("droopy_soft", "almond_wide"), "fox": ("almond_wide", "double_lid"), "monolid_long": ("almond_wide", "deep_set"),
                    "narrow_upturned": ("almond_wide", "double_lid"), "phoenix": ("almond_wide",), "cat": ("almond_wide",), "hooded": ("deep_set", "droopy_soft")},
           "brows": {"thick_arched": ("arched_thin", "soft_round"), "straight_short": ("straight_thick", "soft_round"), "low_heavy": ("straight_thick", "soft_round")},
           "nose": {"aquiline": ("straight_narrow", "pointed_tip")},
           "lips": {"cat_mouth": ("small_bow", "heart_full"), "downturned": ("thin_long", "small_bow"), "wide_smile": ("small_bow", "full_wide")}}
# 5 날카로운 · 째진 눈매 없이(2026-12-28 사용자 「도시공방에 눈매가 날카롭거나, 째진 인상이 많은데, 이렇게 나온 얼굴들은 다 이상해. … 민주기념탑 판타지 1,2안이 다 그랬어」) —
# 도시 r2 우리 안 뽑힌 비율: 각진 눈썹 20% · 처진 무거운 눈썹 25% · 치켜 짙은 눈썹 29% · 올라간 눈꼬리 29%(수평 · 처짐 37%) · 작은 눈 27%(큰 눈 40%) · 졸린 눈 20% ·
# 쌍꺼풀 없는 긴 눈 21% · 날개 아이라인 24% — 날카로운 값이 겹칠수록 덜 뽑혔다(0개 41% · 3개 25% · 5개 0%). 그림 없는 사람 · 앞으로 더할 도시에만(soften_errors · soften · alt).
# look.eyes_open: true 면 지시문 얼굴 줄 뒤에 「눈은 힘을 빼고 자연스럽게 뜬다」 한 줄(lib/prompt-spec.js EYES_OPEN) — 그린 사람은 칸이 없어 지시문이 그대로다
EYE_SHARP = {"eyes": ("narrow_upturned", "fox", "monolid_long", "sleepy", "phoenix", "cat", "hooded"), "brows": ("angled_sharp", "low_heavy", "thick_arched"),
             "eye_tilt": ("up",), "eye_size": ("small",), "eye_detail": ("heavy_lids",), "mark": ("winged_liner", "smoky", "scar")}
EYE_QUOTE = "2026-12-28 사용자 「눈매가 날카롭거나, 째진 인상 … 다 이상해」"
CHEEK_PREF = ("full", "lean", "high")   # 통통한 볼이 먼저(GPT 가 이긴 그림 20장)
IDEA_MIN, IDEA_MAX = 40, 240   # idea.en 글자 수
IDEA_NO = re.compile(r"\b(?:text|letters?|lettering|inscriptions?|words?|logos?|signs? reading|written)\b", re.I)   # 글자를 그리게 하지 않는다


def face_put(body, n, a, val):
    """그 안(n)의 얼굴 칸 하나 — val None 은 지운다(2안은 1안에 값이 있으면 '' 로 비운다).
    1안의 비울 수 있는 칸(ALT_CLEAR — 볼 등)을 채울 때 2안에 그 칸이 없으면 '' 를 먼저 둔다(2안이 1안 값을 물려받아 같아지지 않게)"""
    alt = (body["look"].get("alt") or {}).get("face")
    if n == 1:
        if val is None:
            body["look"]["face"].pop(a, None)
        else:
            if isinstance(alt, dict) and a in ALT_CLEAR and a not in alt:
                alt[a] = ""
            body["look"]["face"][a] = val
        return
    if val is None:
        if body["look"]["face"].get(a):
            alt[a] = ""
        else:
            alt.pop(a, None)
    else:
        alt[a] = val


def strong_of(f):
    """그 안의 센 얼굴 낱말 [(칸, 값)]"""
    return [(a, f.get(a)) for a in FACE_KEYS if f.get(a) in STRONG.get(a, ())]


def soften_errors(doc):
    """새 판에 그림 없는 사람(랜드마크 · 앞으로 더할 도시)의 1 · 2 · 3 · 4(SOFTEN_QUOTE) — 오류 목록"""
    errs = []
    drawn = locks()[1]
    mk = (doc.get("vocab") or {}).get("markers") or {}
    for key, w, body, _ in people_of(doc):
        if (key, w) in drawn:
            continue
        vs = variants(body)
        ns = []
        for n, v in enumerate(vs, 1):
            f, wh = v["face"], "%s %s %d안" % (key, w, n)
            s = strong_of(f)
            ns.append(len(s))
            if len(s) > STRONG_MAX:
                errs.append("%s 센 얼굴 낱말 %d개(%s) — %d개까지(%s) · python -I -X utf8 tools/city-design.py soften" % (wh, len(s), " · ".join(x for _, x in s), STRONG_MAX, SOFTEN_DATE))
            if f.get("impression") in IMP_BAN:
                errs.append("%s 인상 %s 는 덜 뽑힌 인상(IMP_BAN — %s)" % (wh, f["impression"], SOFTEN_DATE))
            for a, no in EYE_SHARP.items():
                if f.get(a) in no:
                    errs.append("%s 날카로운 눈매 %s %s(EYE_SHARP — %s) · python -I -X utf8 tools/city-design.py soften" % (wh, a, f[a], EYE_QUOTE))
            al = CHEEK_OF.get(f.get("face_shape"))
            if al and f.get("cheeks") not in al:
                errs.append("%s 볼이 비었거나 얼굴형 %s 에 안 맞는다(%s — CHEEK_OF, %s)" % (wh, f.get("face_shape"), f.get("cheeks") or "없음", SOFTEN_DATE))
        if (body.get("look") or {}).get("eyes_open") is not True:
            errs.append("%s %s look.eyes_open: true 가 없다 — 눈에 힘을 뺀다는 줄(%s) · python -I -X utf8 tools/city-design.py soften" % (key, w, EYE_QUOTE))
        if len(ns) == 2 and min(ns) > 0:
            errs.append("%s %s 두 안 모두 센 얼굴 낱말이 있다(%d · %d) — 한 안은 0개(%s)" % (key, w, ns[0], ns[1], SOFTEN_DATE))
        ban = (mk.get(w) or {}).get("banned_en") or []
        ideas = [("idea", 1)] + ([("idea_alt", 2)] if len(vs) == 2 else [])
        for f, n in ideas:
            x, wh = body.get(f), "%s %s %s" % (key, w, f)
            en = (x or {}).get("en") if isinstance(x, dict) else None
            if not isinstance(en, str) or not IDEA_MIN <= len(en.strip()) <= IDEA_MAX or HANGUL.search(en):
                errs.append("%s(디자인 아이디어 %d안 — { en %d~%d자 영어, ko })가 없거나 꼴이 아니다(%s)" % (wh, n, IDEA_MIN, IDEA_MAX, SOFTEN_DATE))
                continue
            if not ((x.get("ko") or "").strip()):
                errs.append(wh + ".ko 가 비었다")
            if banned_in(en, ban):
                errs.append("%s.en 에 그 세계 금지 낱말 %s" % (wh, banned_in(en, ban)))
            if IDEA_NO.search(en):
                errs.append("%s.en 에 글자 · 문구 말(%s) — 글자를 그리게 하지 않는다" % (wh, IDEA_NO.search(en).group(0)))
        if len(ideas) == 2 and isinstance(body.get("idea"), dict) and isinstance(body.get("idea_alt"), dict) and (body["idea"].get("en") or "").strip() == (body["idea_alt"].get("en") or "").strip():
            errs.append("%s %s idea_alt 가 idea 와 같다 — 2안은 다른 아이디어" % (key, w))
    return errs


def soften():
    """1 · 2 · 3(SOFTEN_QUOTE) — 새 판에 그림 없는 사람의 인상 · 센 얼굴 낱말 · 볼을 고친다. 한 칸씩 바꿔 그 도시 검사(check)가 새 오류 없이 통과할 때만 둔다"""
    import copy
    doc = load()
    drawn = locks()[1]
    fd = vocab()["fd"]
    cities = doc["cities"]
    ci_of = {c["key"]: i for i, c in enumerate(cities)}
    base = {}

    def errs_for(ci):
        return set(check(dict(doc, cities=[cities[ci]]), extra=False)[0])

    use = {}
    targets = [(k, w, b) for k, w, b, _ in people_of(doc) if (k, w) not in drawn]
    for _, _, b in targets:
        for v in variants(b):
            for a in FACE_KEYS + ("impression", "cheeks", "mark", "eye_detail"):
                use[(a, v["face"].get(a))] = use.get((a, v["face"].get(a)), 0) + 1
    done = {"imp": 0, "strong": 0, "cheeks": 0, "eyes": 0}
    left = []
    for key, w, body in targets:
        ci = ci_of[key.split("-")[0]]
        if ci not in base:
            base[ci] = errs_for(ci)
        log = {1: [], 2: []}
        nv = len(variants(body))
        get = lambda n, a: merged(body, n)["face"].get(a)

        def twin(b0, n0):
            """얼굴 다섯 칸이 다른 도시 사람과 똑같은가(그 도시 검사로는 안 보인다, 2026-12-28)"""
            me = tuple(merged(b0, n0)["face"].get(a) for a in FACE_KEYS)
            return any(tuple(v["face"].get(a) for a in FACE_KEYS) == me for _, _, b, _ in people_of(doc) for m, v in enumerate(variants(b), 1) if not (b is b0 and m == n0))

        def attempt(n, sets):
            """sets [(칸, 값)] 를 두고 그 도시 검사 — 새 오류가 있으면 되돌린다"""
            snap = copy.deepcopy(body["look"])
            for a, val in sets:
                face_put(body, n, a, val)
            if errs_for(ci) <= base[ci] and not (any(a in FACE_KEYS for a, _ in sets) and twin(body, n)):
                return True
            body["look"] = snap
            return False

        def with_fixes(n, a, val):
            """한 칸을 바꿀 때 같이 맞출 칸 — 눈 크기 · 눈꼬리(CLASH), 얼굴형이면 볼(CHEEK_OF)"""
            opts = [[(a, val)]]
            if a == "eyes":
                for axis in ("eye_size", "eye_tilt"):
                    cur = get(n, axis)
                    if cur and any(x == axis and v == cur and val in sh for x, v, sh in CLASH):
                        fix = [k for k in fd[axis] if not any(x == axis and v == k and val in sh for x, v, sh in CLASH)]
                        opts = [o + [(axis, k)] for o in opts for k in fix]
            if a == "face_shape":
                al = [c for c in CHEEK_PREF if c in CHEEK_OF.get(val, [])]
                cur = get(n, "cheeks")
                if cur not in al:
                    opts = [o + [("cheeks", c)] for o in opts for c in (al or [None])]
            return opts

        def change(n, a, cands, why):
            old = get(n, a)
            for val in cands:
                if val == old:
                    continue
                for sets in with_fixes(n, a, val):
                    if attempt(n, sets):
                        for x, y in sets:
                            use[(x, y)] = use.get((x, y), 0) + 1
                        log[n].append("%s %s→%s" % (a, old, val) + "".join(", %s %s" % (x, y or "지움") for x, y in sets[1:]) + why)
                        return True
            return False

        # 2 인상
        for n in range(1, nv + 1):
            imp = get(n, "impression")
            if imp in IMP_BAN:
                kin = sorted(IMP_TO.get(imp, ()), key=lambda k: use.get(("impression", k), 0))
                rest = sorted([k for k in IMP_GOOD if k not in kin and k in fd["impression"]], key=lambda k: (use.get(("impression", k), 0), hkey(key + w + k)))
                if change(n, "impression", kin + rest, ""):
                    done["imp"] += 1
                else:
                    left.append("%s %s %d안 인상 %s" % (key, w, n, imp))
        # 1 센 얼굴 낱말 — 적은 안을 0개로(같으면 해시), 다른 안은 STRONG_MAX 개까지. 안 되면 거꾸로
        def soften_strong(order):
            for n, cap in order:
                for a, val in sorted(strong_of(merged(body, n)["face"]), key=lambda x: STRONG_RANK.index(x[1]) if x[1] in STRONG_RANK else 99):
                    if len(strong_of(merged(body, n)["face"])) <= cap:
                        break
                    kin = list(SOFT_TO.get(a, {}).get(val, ()))
                    soft = [k for k in sorted({k for (x, k) in use if x == a and k} | set(kin)) if k not in STRONG.get(a, ()) and k not in NO_FACE]
                    rest = sorted([k for k in soft if k not in kin], key=lambda k: (use.get((a, k), 0), hkey(key + w + a + k)))
                    if change(n, a, sorted(kin, key=lambda k: use.get((a, k), 0)) + rest, ""):
                        done["strong"] += 1
            return all(len(strong_of(merged(body, n)["face"])) <= cap for n, cap in order)
        if nv == 2:
            ns = [len(strong_of(merged(body, n)["face"])) for n in (1, 2)]
            z = 1 if ns[0] < ns[1] else 2 if ns[1] < ns[0] else 1 + hkey(key + w + "z") % 2
            snap, lg = copy.deepcopy(body["look"]), copy.deepcopy(log)
            if not soften_strong([(z, 0), (3 - z, STRONG_MAX)]):
                body["look"], log = snap, lg
                if not soften_strong([(3 - z, 0), (z, STRONG_MAX)]):
                    left.append("%s %s 센 낱말 %s" % (key, w, " / ".join("%d안 %s" % (n, "·".join(x for _, x in strong_of(merged(body, n)["face"]))) for n in (1, 2))))
        elif not soften_strong([(1, STRONG_MAX)]):
            left.append("%s %s 1안 센 낱말" % (key, w))
        # 3 볼
        for n in range(1, nv + 1):
            al = CHEEK_OF.get(get(n, "face_shape"), [])
            if al and get(n, "cheeks") not in al:
                if change(n, "cheeks", [c for c in CHEEK_PREF if c in al], ""):
                    done["cheeks"] += 1
                else:
                    left.append("%s %s %d안 볼" % (key, w, n))
        # 5 눈매(EYE_SHARP) — 센 낱말이 다시 늘지 않는 값으로, 적게 쓴 것 먼저
        body["look"]["eyes_open"] = True
        for n in range(1, nv + 1):
            other = lambda a: get(3 - n, a) if nv == 2 else None
            for a, no in EYE_SHARP.items():
                cur = get(n, a)
                if cur not in no:
                    continue
                tab = fd[a] if a in fd else vocab()["en"][a]
                c = [k for k in tab if isinstance(tab[k], str) and k not in no and k not in STRONG.get(a, ()) and k != other(a) and k not in DARK_NO_MARK]   # 진한 입술로는 안 바꾼다
                c += [k for k in tab if k == other(a) and k not in no]
                # 처진 눈꼬리는 처진 눈에만 어울려 뒤로(수평이 먼저), 눈 크기는 보통 먼저
                rank = lambda k: (k == other(a), (a, k) in (("eye_tilt", "down"),), use.get((a, k), 0) if a not in ("eye_size",) else k != "medium", hkey(key + w + a + k))
                if change(n, a, sorted(c, key=rank) + ([None] if a in ("eye_detail", "mark") else []), " 눈매"):
                    done["eyes"] += 1
                else:
                    left.append("%s %s %d안 눈매 %s %s" % (key, w, n, a, cur))
        note = " · %s 다듬음(도시 r2 고른 결과 — %s): " % (SOFTEN_DATE, SOFTEN_QUOTE)
        if log[1]:
            body["look"]["why"] = (body["look"].get("why") or "") + note + ", ".join(log[1])
        if log[2]:
            body["look"]["alt"]["why"] = (body["look"]["alt"].get("why") or "") + note + ", ".join(log[2])
    # 두 안이 다 센 얼굴형이면(각진 · 긴 — 한 카드 여섯 안이 얼굴형을 다 달리 써서 둘은 남는다) 다른 세계 안의 부드러운 얼굴형과 맞바꾼다
    bodies = {(k, w): b for k, w, b in targets}

    def ok_budget(b):
        ns = [len(strong_of(merged(b, n)["face"])) for n in range(1, len(variants(b)) + 1)]
        return max(ns) <= STRONG_MAX and (len(ns) < 2 or min(ns) == 0)

    def relieve(bb, nn, cap):
        """그 안의 얼굴형 아닌 센 낱말을 cap 개까지 — 부드러운 값으로(그 도시 검사는 맞바꿈 끝에 한 번)"""
        for a, val in sorted(strong_of(merged(bb, nn)["face"]), key=lambda x: STRONG_RANK.index(x[1]) if x[1] in STRONG_RANK else 99):
            if len(strong_of(merged(bb, nn)["face"])) <= cap:
                break
            if a == "face_shape":
                continue
            other = [merged(bb, x)["face"].get(a) for x in range(1, len(variants(bb)) + 1) if x != nn]
            kin = list(SOFT_TO.get(a, {}).get(val, ()))
            soft = kin + sorted([k for (x, k) in use if x == a and k and k not in kin and k not in STRONG.get(a, ())], key=lambda k: use.get((a, k), 0))
            soft = [k for k in soft if k not in other]
            if not soft:
                return False
            face_put(bb, nn, a, soft[0])
            box = bb["look"] if nn == 1 else bb["look"]["alt"]
            box["why"] = (box.get("why") or "") + " · %s %s %s→%s(얼굴형 맞바꿈에 맞춰 센 얼굴 낱말 줄이기)" % (SOFTEN_DATE, a, val, soft[0])
        return len(strong_of(merged(bb, nn)["face"])) <= cap

    cheek_opts = lambda shape: [c for c in CHEEK_PREF if c in CHEEK_OF.get(shape, [])] or [None]
    swapped = 0
    for (key, w), b in bodies.items():
        if ok_budget(b):
            continue
        ci = ci_of[key.split("-")[0]]
        if ci not in base:
            base[ci] = errs_for(ci)
        hit = False
        for n in range(1, len(variants(b)) + 1):
            s1 = merged(b, n)["face"].get("face_shape")
            if hit or s1 not in STRONG["face_shape"]:
                continue
            for w2 in WORLDS:
                b2 = bodies.get((key, w2))
                if hit or w2 == w or not b2:
                    continue
                for m in range(1, len(variants(b2)) + 1):
                    s2 = merged(b2, m)["face"].get("face_shape")
                    if hit or s2 in STRONG["face_shape"]:
                        continue
                    for c1, c2 in itertools.product(cheek_opts(s2), cheek_opts(s1)):
                        snap = copy.deepcopy(b["look"]), copy.deepcopy(b2["look"])
                        face_put(b, n, "face_shape", s2)
                        face_put(b, n, "cheeks", c1)
                        face_put(b2, m, "face_shape", s1)
                        face_put(b2, m, "cheeks", c2)
                        o2 = [(m, STRONG_MAX)] + [(x, 0) for x in range(1, len(variants(b2)) + 1) if x != m]
                        if all(relieve(b2, x, cap) for x, cap in o2) and ok_budget(b) and ok_budget(b2) and errs_for(ci) <= base[ci]:
                            for bb, nn, a, bb2, txt in ((b, n, s1, s2, c1), (b2, m, s2, s1, c2)):
                                box = bb["look"] if nn == 1 else bb["look"]["alt"]
                                box["why"] = (box.get("why") or "") + " · %s 얼굴형 %s→%s(볼 %s — 다른 세계 안과 맞바꿈, 센 얼굴 낱말 줄이기)" % (SOFTEN_DATE, a, bb2, txt or "없음")
                            swapped += 1
                            hit = True
                            break
                        b["look"], b2["look"] = snap
    with open(os.path.join(ROOT, "data", "city-design.json"), "w", encoding="utf-8") as fo:
        fo.write(json.dumps(doc, ensure_ascii=False, indent=2) + "\n")
    left = [e for e in soften_errors(doc) if "디자인 아이디어" not in e and "idea" not in e]
    print("얼굴형 맞바꿈 %d" % swapped)
    print("다듬음 — 사람 %d · 인상 %d · 센 낱말 %d · 볼 %d · 눈매 %d" % (len(targets), done["imp"], done["strong"], done["cheeks"], done["eyes"]))
    for x in left:
        print("남은 것:", x)


def load():
    with open(os.path.join(ROOT, "data", "city-design.json"), encoding="utf-8") as f:
        return json.load(f)


def main(argv):
    if len(argv) >= 2 and argv[1] == "reface":
        reface()
        return 0
    if len(argv) >= 2 and argv[1] == "colors":   # 머리 · 눈 색 갈래 세기 · 다시 나누기(2026-12-12)
        if "--make" in argv[2:] or "--dry" in argv[2:]:
            colors_make("--dry" in argv[2:])
        else:
            print("\n".join(color_report(load())))
        return 0
    if len(argv) >= 2 and argv[1] == "eyes":
        eyes_make("--drawn" in argv[2:])
        return 0
    if len(argv) >= 2 and argv[1] == "reshape":
        reshape()
        return 0
    if len(argv) >= 2 and argv[1] == "child":
        child_make("--drawn" in argv[2:])
        return 0
    if len(argv) >= 2 and argv[1] == "alt":
        pos = [a for a in argv[2:] if not a.startswith("--")]
        alt_make(pos[0] if pos else None, pos[1] if len(pos) > 1 else None, "--redo" in argv[2:])
        return 0
    if len(argv) >= 2 and argv[1] == "palette":
        if "--fix" in argv[2:]:   # 검사에 걸린 palette_alt 만 다시(2026-12-07)
            d0 = load()
            ppl = {(k, w) for k, w, _, _ in people_of(d0)}
            bad = {tuple(e.split(" ")[:2]) for e in pal_errors(d0)[0]} & ppl
            print("검사에 걸린 2안 색 구성 %d명 다시: %s" % (len(bad), ", ".join(sorted("%s %s" % b for b in bad))))
            palette_make(True, only=bad)
            return 0
        palette_make("--redo" in argv[2:])
        return 0
    if len(argv) >= 2 and argv[1] == "soften":
        soften()
        return 0
    if len(argv) >= 2 and argv[1] == "chest":
        chest_make()
        return 0
    if len(argv) >= 2 and argv[1] == "sils":
        sil_spread("--dry" in argv[2:])
        return 0
    if len(argv) >= 2 and argv[1] == "detail":
        pos = [a for a in argv[2:] if not a.startswith("--")]
        detail_make(pos[0] if pos else None, pos[1] if len(pos) > 1 else None)
        return 0
    if len(argv) >= 2 and argv[1] == "hair":
        pos = [a for a in argv[2:] if not a.startswith("--")]
        hair_make(pos[0] if pos else None, pos[1] if len(pos) > 1 else None, "--only2" in argv[2:])
        return 0
    if len(argv) >= 2 and argv[1] == "ages":
        ages_make("--rebalance" in argv[2:])
        return 0
    if len(argv) >= 2 and argv[1] == "picks":
        picks("--check" in argv[2:], argv[argv.index("--repos") + 1].split(",") if "--repos" in argv else None)
        return 0
    if len(argv) == 5 and argv[1] == "pick" and argv[4] in ("1", "2"):
        pick_set(argv[2], argv[3], int(argv[4]))
        return 0
    if len(argv) < 2 or argv[1] != "check":
        print(__doc__)
        return 2
    doc = load()
    errs, warns = check(doc)
    for w in warns:
        print("알림:", w)
    for e in errs:
        print("오류:", e)
    cities = doc.get("cities") or []
    print("도시 %d · 설계 %d · 오류 %d" % (len(cities), sum(1 for c in cities if c.get("worlds")), len(errs)))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
