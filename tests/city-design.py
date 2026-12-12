#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""설계표 검사기가 규칙마다 제대로 거는지 — 진짜 표는 통과하고, 망가뜨린 사본은 걸린다.
    python -I -X utf8 tests/city-design.py"""
import copy
import importlib.util
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("city_design", os.path.join(ROOT, "tools", "city-design.py"))
cd = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cd)

with open(os.path.join(ROOT, "data", "city-design.json"), encoding="utf-8") as f:
    doc = json.load(f)
errs, warns = cd.check(doc)
assert not errs, "진짜 설계표가 걸린다:\n" + "\n".join(errs)


def broken(mut):
    d = copy.deepcopy(doc)
    mut(d)
    return cd.check(d)[0]


def city(d, k):
    return [c for c in d["cities"] if c["key"] == k][0]


def sw(d, w):
    return city(d, "seoul")["worlds"][w]


def hw(d, w):
    """호놀룰루 — 그림 없는 도시, 세 세계 모두 2안이 있다(2026-11-29)"""
    return city(d, "honolulu")["worlds"][w]


def bk(d, w):
    """방콕 짜뚜짝 — 동양 쪽(Thai) 랜드마크, 2안이 있다"""
    return [l for l in city(d, "bangkok")["landmarks"] if l["key"] == "chatuchak"][0]["worlds"][w]


def lm(d, w=None):
    h = city(d, "seoul")["landmarks"][0]
    return h if w is None else h["worlds"][w]


cases = {
    "세계 열쇠가 셋이 아님": lambda d: d["vocab"].__setitem__("worlds", ["fantasy", "steampunk", "mecha"]),
    "세계 열쇠 넷": lambda d: d["vocab"]["worlds"].append("mecha"),
    "서울 세계 하나 빠짐": lambda d: city(d, "seoul")["worlds"].pop("cyberpunk"),
    "서울 모르는 세계": lambda d: city(d, "seoul")["worlds"].__setitem__("mecha", sw(d, "fantasy")),
    "lat 범위 밖": lambda d: city(d, "tokyo").__setitem__("lat", 95.0),
    "lon 범위 밖": lambda d: city(d, "rio").__setitem__("lon", -190.0),
    "lat 소수 셋째 자리": lambda d: city(d, "paris").__setitem__("lat", 48.856),
    "latlon_src 빔": lambda d: city(d, "cairo").__setitem__("latlon_src", ""),
    "상징 src 빔": lambda d: city(d, "paris")["symbols"][0].__setitem__("src", ""),
    "상징 둘뿐": lambda d: city(d, "rome").__setitem__("symbols", city(d, "rome")["symbols"][:2]),
    "palette hex 꼴": lambda d: city(d, "london")["palette"].__setitem__("hex", ["#zzz", "#112233"]),
    "서울 머리색 겹침": lambda d: sw(d, "steampunk")["look"]["silhouette"].__setitem__("hair_color", sw(d, "fantasy")["look"]["silhouette"]["hair_color"]),
    "서울 체형 겹침": lambda d: sw(d, "cyberpunk")["look"]["silhouette"].__setitem__("body", sw(d, "fantasy")["look"]["silhouette"]["body"]),
    "서울 look.why 빔": lambda d: sw(d, "fantasy")["look"].__setitem__("why", ""),
    "서울 scenes 둘": lambda d: sw(d, "steampunk")["scenes"].pop(),
    "서울 scenes 넷": lambda d: sw(d, "fantasy")["scenes"].append(dict(sw(d, "fantasy")["scenes"][0], key="extra")),
    "motif 없음": lambda d: sw(d, "cyberpunk").pop("motif"),
    "motif.en 에 한국어": lambda d: sw(d, "fantasy")["motif"].__setitem__("en", sw(d, "fantasy")["motif"]["en"] + " 단청"),
    "hold 없음": lambda d: sw(d, "fantasy").pop("hold"),
    "열쇠 10개가 목록과 다름": lambda d: city(d, "rio").__setitem__("key", "sydney"),
    "도시 아홉": lambda d: d["cities"].pop(),
    "판타지에 지금 물건": lambda d: sw(d, "fantasy").__setitem__("en", sw(d, "fantasy")["en"] + ", a woman checking her smartphone"),
    "스팀펑크 장면에 네온": lambda d: sw(d, "steampunk")["scenes"][0].__setitem__("en", sw(d, "steampunk")["scenes"][0]["en"] + " under a neon sign"),
    "스팀펑크 금지에 neon 없음": lambda d: d["vocab"]["markers"]["steampunk"].__setitem__("banned_en", [w for w in d["vocab"]["markers"]["steampunk"]["banned_en"] if "neon" not in w]),
    "사이버펑크 금지 낱말 있음": lambda d: d["vocab"]["markers"]["cyberpunk"].__setitem__("banned_en", ["sword"]),
    "표지 다섯": lambda d: d["vocab"]["markers"]["fantasy"].__setitem__("en", d["vocab"]["markers"]["fantasy"]["en"][:5]),
    "표지 ko · en 수 다름": lambda d: d["vocab"]["markers"]["steampunk"]["ko"].pop(),
    "짧은 말 look 빔": lambda d: sw(d, "fantasy")["card_ko"].__setitem__("look", ""),
    "짧은 말 칸 없음": lambda d: sw(d, "steampunk").pop("card_ko"),
    "짧은 말 motif 김": lambda d: sw(d, "cyberpunk")["card_ko"].__setitem__("motif", "네온 송신탑 귀걸이 · 해치 문신 · 빛줄 비옷 · 긴 손톱"),
    "상징 한 줄 없음": lambda d: city(d, "seoul").pop("card_ko"),
    "상징 한 줄 지어냄": lambda d: city(d, "seoul")["card_ko"].__setitem__("symbols", "경복궁 · 없는 탑"),
    "도시 people 없음": lambda d: city(d, "tokyo").pop("people"),
    "도시 people.en 빔": lambda d: city(d, "paris")["people"].__setitem__("en", ""),
    "도시 people.en 한국어": lambda d: city(d, "rio")["people"].__setitem__("en", "브라질인"),
    "서울 얼굴 칸 하나만 다름": lambda d: [sw(d, "cyberpunk")["look"]["face"].__setitem__(f, sw(d, "fantasy")["look"]["face"][f]) for f in ("eyes", "brows", "nose", "lips")],
    "서울 얼굴 칸 둘만 다름": lambda d: [sw(d, "steampunk")["look"]["face"].__setitem__(f, sw(d, "fantasy")["look"]["face"][f]) for f in ("eyes", "nose", "lips")],
    "옷 말투 빠짐": lambda d: d["vocab"]["wear"]["cyberpunk"].pop("moderate"),
    "일상컷 세계 결 빠짐": lambda d: d["vocab"]["casual_world"]["fantasy"].pop("guard_en"),
    "일상컷 세계 결에 금지 낱말": lambda d: d["vocab"]["casual_world"]["steampunk"].update(en="a gaslamp city of polished brass and glass, warm gaslight and soot on every sill"),
    "미정 도시에 랜드마크": lambda d: (city(d, "rio").__setitem__("worlds", {}), city(d, "rio").__setitem__("landmarks", [dict(lm(d), key="x")])),   # 2026-11-21 리우까지 열 곳이 다 설계돼 사본에서 리우를 미정({})으로 되돌려 본다
    "own_vocab.unban_en 에 금지 낱말 밖의 말": lambda d: city(d, "beijing")["worlds"]["fantasy"]["own_vocab"]["unban_en"].append("Forbidden City"),
    "랜드마크 열쇠에 -": lambda d: lm(d).__setitem__("key", "hae-chi"),
    "동양 쪽 사람에 주근깨": lambda d: lm(d, "steampunk")["look"]["face"].__setitem__("mark", "freckles"),
    "20대 후반 나이": lambda d: lm(d, "fantasy")["look"]["face"].__setitem__("age", "late_20s"),
    "랜드마크 세계 둘뿐": lambda d: lm(d)["worlds"].pop("cyberpunk"),
    "랜드마크 판타지 글에 broadcast tower": lambda d: lm(d, "fantasy").__setitem__("en", lm(d, "fantasy")["en"] + ", beside a broadcast tower"),
    "랜드마크 lat 이 글자": lambda d: lm(d).update(lat="37.57", lon=126.977, latlon_src="https://en.wikipedia.org/wiki/Gwanghwamun"),
    "랜드마크 lon 만 있고 lat 없음": lambda d: (lm(d).pop("lat", None), lm(d).update(lon=126.977, latlon_src="https://en.wikipedia.org/wiki/Gwanghwamun")),
    "랜드마크 좌표가 도시에서 멂": lambda d: city(d, "seoul")["landmarks"][1].update(lat=35.1796, lon=129.0756),
    "랜드마크 좌표 근거 없음": lambda d: city(d, "seoul")["landmarks"][1].pop("latlon_src"),
    "랜드마크 lat 소수 다섯째": lambda d: city(d, "seoul")["landmarks"][1].update(lat=37.57988),
    "랜드마크 latlon_note 빔": lambda d: city(d, "seoul")["landmarks"][1].update(latlon_note=" "),
    "해치 판타지 얼굴이 서울 판타지와 같음": lambda d: lm(d, "fantasy")["look"].__setitem__("face", dict(sw(d, "fantasy")["look"]["face"])),
    # 우리 2안(2026-11-29) — 1안과 다 달라야 하고, 같은 카드 다른 세계와는 어느 짝이든 다른 사람
    "2안 헤어스타일이 1안과 같음": lambda d: hw(d, "fantasy")["look"]["alt"]["silhouette"].__setitem__("hair", hw(d, "fantasy")["look"]["silhouette"]["hair"]),
    "2안 얼굴형이 1안과 같음": lambda d: hw(d, "steampunk")["look"]["alt"]["face"].__setitem__("face_shape", hw(d, "steampunk")["look"]["face"]["face_shape"]),
    "2안 피부가 1안과 같음": lambda d: hw(d, "cyberpunk")["look"]["alt"]["face"].__setitem__("skin_tone", hw(d, "cyberpunk")["look"]["face"]["skin_tone"]),
    "2안 의상 꼴이 1안과 같음": lambda d: hw(d, "fantasy").__setitem__("sil_alt", hw(d, "fantasy")["sil"]),
    "2안 의상 꼴 없음": lambda d: hw(d, "fantasy").pop("sil_alt"),
    "2안 의상 꼴이 다른 세계 표": lambda d: hw(d, "fantasy").__setitem__("sil_alt", hw(d, "cyberpunk")["sil"]),
    "2안에 나이": lambda d: hw(d, "fantasy")["look"]["alt"]["face"].__setitem__("age", "early_20s"),
    "2안 머리색을 비움": lambda d: hw(d, "fantasy")["look"]["alt"]["silhouette"].__setitem__("hair_color", ""),
    "2안 머리색이 다른 세계 1안과 같음": lambda d: hw(d, "fantasy")["look"]["alt"]["silhouette"].__setitem__("hair_color", hw(d, "steampunk")["look"]["silhouette"]["hair_color"]),
    "2안 체형이 다른 세계 2안과 같음": lambda d: hw(d, "fantasy")["look"]["alt"]["silhouette"].__setitem__("body", hw(d, "cyberpunk")["look"]["alt"]["silhouette"]["body"]),
    "2안 눈 크기 부딪침": lambda d: hw(d, "fantasy")["look"]["alt"]["face"].update(eyes="fox", eye_size="large"),
    "2안 광대가 얼굴형에 안 맞음": lambda d: hw(d, "fantasy")["look"]["alt"]["face"].update(face_shape="round", cheeks="lean"),
    "2안 화면 짧은 말 없음": lambda d: hw(d, "fantasy")["card_ko"].pop("look_alt"),
    # 아기 얼굴형 빼기(2026-12-01 — NO_FACE) · 무거운 눈꺼풀에 눈 작게 하는 값 여럿(LIDS_MAX)
    "1안 얼굴형 baby_face": lambda d: lm(d, "fantasy")["look"]["face"].__setitem__("face_shape", "baby_face"),
    "2안 얼굴형 baby_face": lambda d: hw(d, "fantasy")["look"]["alt"]["face"].__setitem__("face_shape", "baby_face"),
    "2안 무거운 눈꺼풀 겹침": lambda d: hw(d, "fantasy")["look"]["alt"]["face"].update(eyes="droopy_soft", eye_size="small", eye_tilt="down", eye_detail="heavy_lids", impression="languid"),
    "동양 쪽 2안에 해 탄 볼": lambda d: bk(d, "fantasy")["look"]["alt"]["face"].__setitem__("mark", "sun_kissed"),
    "2안 얼굴 다섯 칸 조합이 남과 같음": lambda d: hw(d, "fantasy")["look"]["alt"]["face"].update({k: sw(d, "fantasy")["look"]["face"][k] for k in cd.FACE_KEYS}),
    "2안 없이 고른 안 2": lambda d: (sw(d, "fantasy")["look"].pop("alt"), sw(d, "fantasy").pop("sil_alt"), sw(d, "fantasy")["card_ko"].pop("look_alt"), sw(d, "fantasy")["look"].__setitem__("pick", {"fantasy": 2})),   # 2026-11-29 부터 서울도 2안이 있다 — 사본에서 2안을 빼고
    "고른 안의 세계가 다름": lambda d: hw(d, "fantasy")["look"].__setitem__("pick", {"steampunk": 2}),
    "고른 안 값 3": lambda d: hw(d, "fantasy")["look"].__setitem__("pick", {"fantasy": 3}),
    "2안 없이 sil_alt": lambda d: (sw(d, "fantasy")["look"].pop("alt"), sw(d, "fantasy")["card_ko"].pop("look_alt"), sw(d, "fantasy").__setitem__("sil_alt", "priestess")),
    # 의상 디테일(2026-11-29) — 둘 · 표 안 · 부위가 다름 · 실루엣과 안 부딪침 · 2안은 1안과 안 겹침 · 2안이 있으면 반드시
    "2안 의상 디테일 없음": lambda d: hw(d, "fantasy").pop("outfit_detail_alt"),
    "2안 없이 의상 디테일 2안": lambda d: (sw(d, "fantasy")["look"].pop("alt"), sw(d, "fantasy").pop("sil_alt"), sw(d, "fantasy")["card_ko"].pop("look_alt")),
    "의상 디테일 하나": lambda d: hw(d, "fantasy").__setitem__("outfit_detail_alt", hw(d, "fantasy")["outfit_detail_alt"][:1]),
    "의상 디테일 같은 열쇠 둘": lambda d: hw(d, "fantasy").__setitem__("outfit_detail_alt", [hw(d, "fantasy")["outfit_detail_alt"][0]] * 2),
    "의상 디테일 표에 없음": lambda d: hw(d, "fantasy").__setitem__("outfit_detail_alt", ["trailing_sleeves", "glow_soles"]),
    "의상 디테일 같은 부위": lambda d: hw(d, "fantasy").__setitem__("outfit_detail_alt", ["laced_cuffs", "gauze_oversleeves"]),
    "의상 디테일이 실루엣과 부딪침": lambda d: (hw(d, "fantasy").__setitem__("sil_alt", "full_plate") if hw(d, "fantasy")["sil"] != "full_plate" else hw(d, "fantasy").__setitem__("sil_alt", "dark_spiked"), hw(d, "fantasy").__setitem__("outfit_detail_alt", ["laced_cuffs", "tassel_hem"])),
    "2안 의상 디테일이 1안과 겹침": lambda d: (hw(d, "fantasy").__setitem__("outfit_detail", ["jewel_gorget", "tassel_hem"]), hw(d, "fantasy").__setitem__("outfit_detail_alt", ["jewel_gorget", "pouch_belt"])),
}


def who(d, pred, n=1):
    """조건에 맞는 첫 사람의 세계 몸 — 가르마 · 머리 길이 검사용(2026-11-29)"""
    return next(b for _, _, b, _ in cd.people_of(d) if (n == 1 or isinstance(b["look"].get("alt"), dict)) and pred(cd.merged(b, n)["silhouette"], b))


# 가르마 · 머리 길이(2026-11-29 core v10) — 길이는 길이 없는 헤어스타일에 맞는 것만, 가르마는 드러난 앞머리에 맞는 것만, 값은 어휘
cases.update({
    "길이 낱말이 있는 헤어스타일에 머리 길이": lambda d: who(d, lambda s, b: s["hair"] == "long_straight")["look"]["silhouette"].__setitem__("hair_length", "waist"),
    "올림머리에 머리 길이": lambda d: who(d, lambda s, b: s["hair"] in ("updo_bun", "chignon", "messy_bun", "tilted_bun", "cloud_updo"))["look"]["silhouette"].__setitem__("hair_length", "shoulder"),
    "울프컷에 허리 길이": lambda d: who(d, lambda s, b: s["hair"] == "wolf_cut")["look"]["silhouette"].__setitem__("hair_length", "waist"),
    "머리 길이 어휘 밖": lambda d: who(d, lambda s, b: s["hair"] == "twin_tails")["look"]["silhouette"].__setitem__("hair_length", "knee"),
    "가르마를 덮는 앞머리에 가르마": lambda d: who(d, lambda s, b: s.get("bangs") == "straight")["look"]["silhouette"].__setitem__("parting", "center"),
    "가운데 가르마 앞머리에 옆 가르마": lambda d: who(d, lambda s, b: s.get("bangs") == "parted")["look"]["silhouette"].__setitem__("parting", "deep_side"),
    "옆 앞머리에 가운데 가르마": lambda d: who(d, lambda s, b: s.get("bangs") == "side_swept")["look"]["silhouette"].__setitem__("parting", "center"),
    "옆으로 넘긴 언더컷에 가운데 가르마": lambda d: who(d, lambda s, b: s["hair"] == "undercut_sweep" and s.get("bangs") == "none")["look"]["silhouette"].__setitem__("parting", "center"),
    "가르마 어휘 밖": lambda d: who(d, lambda s, b: s.get("bangs") == "none")["look"]["silhouette"].__setitem__("parting", "zigzag"),
    "2안 가르마가 2안 앞머리와 안 맞음": lambda d: who(d, lambda s, b: s.get("bangs") in ("straight", "choppy", "curtain"), 2)["look"]["alt"]["silhouette"].__setitem__("parting", "center"),
    "2안이 1안 머리 길이를 물려받음": lambda d: who(d, lambda s, b: (b["look"].get("alt") or {}).get("silhouette", {}).get("hair_length") == "" and b["look"]["silhouette"].get("hair_length"))["look"]["alt"]["silhouette"].pop("hair_length"),
    "2안 머리 길이에 숫자": lambda d: who(d, lambda s, b: s["hair"] == "lion_mane", 2)["look"]["alt"]["silhouette"].__setitem__("hair_length", 3),
})
for name, mut in cases.items():
    assert broken(mut), "검사기가 못 걸었다: " + name
# 머리 · 눈 색 갈래 고루(2026-12-12 「도시공방도 색 비율 검토해줘」 → 「응 셋 다 해줘」) — 그림 없는 자리만: 1안 · 2안 다른 갈래, 카드 여섯 자리에 같은 갈래 둘까지(갈색 눈 · 검은 머리 빼고), 새 열쇠는 갈래를 적는다
_L1, _L2 = cd.locks()
_und = [(k, w) for k, w, b, _ in cd.people_of(doc) if (k, w) not in _L1 and isinstance(b["look"].get("alt"), dict)]
_ucard = next(k for k in sorted({k for k, _ in _und}) if all((k, w) in _und for w in ("fantasy", "steampunk", "cyberpunk")))


def _body(d, k, w):
    return next(b for kk, ww, b, _ in cd.people_of(d) if kk == k and ww == w)


def _col(mut, want, none=False):
    es = [e for e in broken(mut) if want in e]
    assert (not es) if none else es, ("검사기가 걸면 안 된다: " if none else "검사기가 못 걸었다: ") + want + ("\n" + "\n".join(es) if none else "")


def _same_fam(d):
    b = _body(d, *_und[0])
    e1 = cd.merged(b, 1)["face"]["eye_color"]
    fam = cd.EYE_FAMILY[e1]
    b["look"]["alt"].setdefault("face", {})["eye_color"] = next(k for k, f in cd.EYE_FAMILY.items() if f == fam and k != e1 and k not in cd.YELLOW_EYES)


def _card3(d, keys):
    for w, k in zip(("fantasy", "steampunk", "cyberpunk"), keys):
        _body(d, _ucard, w)["look"]["alt"].setdefault("face", {})["eye_color"] = k


_col(_same_fam, "가 같은")
_col(lambda d: _card3(d, ("teal", "aqua", "turquoise")), "카드 여섯 자리에")
_col(lambda d: _card3(d, ("dark_brown", "soft_brown", "black_brown")), "갈색 갈래가 카드 여섯 자리에", none=True)
_fam_g = cd.HAIR_FAMILY.pop("ginger")
_col(lambda d: None, "ginger 의 색 갈래가 없다")
cd.HAIR_FAMILY["ginger"] = _fam_g
# 도시 r2 고른 결과로 다듬기(2026-12-10 — 센 얼굴 낱말 · 인상 · 볼 · 디자인 아이디어) — 새 판에 그림 없는 사람(랜드마크 · 새 도시)만 본다
# 시험 대상은 새 판(locks()[1])에 그림 없는 랜드마크 사람 하나 — 해치 판타지는 2026-12-10 13:10 자동 등록(4b172ce)으로 새 판 그림이 생겨 검사 밖이 됐다
_SOFT = next((k, w) for k, w, b, _ in cd.people_of(doc) if "-" in k and (k, w) not in _L2 and isinstance((b["look"].get("alt") or {}).get("face"), dict)
             and isinstance(b.get("idea"), dict) and isinstance(b.get("idea_alt"), dict))


def _slm(d):
    return _body(d, *_SOFT)


def _lm_face(d, n):
    b = _slm(d)
    return b["look"]["face"] if n == 1 else b["look"]["alt"]["face"]


def _soft(mut, want):
    es = [e for e in broken(mut) if want in e]
    assert es, "검사기가 못 걸었다: " + want
    return es


_soft(lambda d: _lm_face(d, 1).update(eyes="fox", lips="cat_mouth", brows="low_heavy"), "센 얼굴 낱말")
_soft(lambda d: (_lm_face(d, 1).update(lips="cat_mouth"), _lm_face(d, 2).update(lips="downturned")), "두 안 모두 센 얼굴 낱말")
_soft(lambda d: _lm_face(d, 2).update(impression="fierce"), "덜 뽑힌 인상")
_soft(lambda d: _lm_face(d, 1).update(face_shape="oval", cheeks=""), "볼이 비었거나")
_soft(lambda d: _slm(d).pop("idea"), "디자인 아이디어 1안")
_soft(lambda d: _slm(d).pop("idea_alt"), "디자인 아이디어 2안")
_soft(lambda d: _slm(d)["idea"].update(en="Her bodice panels carry the palace name in gilded lettering across the front."), "글자 · 문구 말")
_soft(lambda d: _slm(d).__setitem__("idea_alt", dict(_slm(d)["idea"])), "idea_alt 가 idea 와 같다")
_seoul = lambda d: sw(d, "fantasy")["look"]["face"].update(impression="fierce", eyes="fox", lips="cat_mouth", brows="low_heavy")
assert not [e for e in broken(_seoul) if "인상" in e and "IMP_BAN" in e or "센 얼굴 낱말" in e], "새 판에 그린 도시 사람은 다듬기 검사를 안 한다"
assert all(not [x for x in cd.STRONG[a] if x not in cd.vocab()["en"][a] and x not in ("angular", "phoenix", "cat", "hooded")] for a in cd.STRONG), "STRONG 값은 어휘 열쇠"
assert not set(cd.IMP_BAN) - set(cd.vocab()["fd"]["impression"]) and not set(cd.IMP_GOOD) - set(cd.vocab()["fd"]["impression"]), "IMP_BAN · IMP_GOOD 는 인상 열쇠"
# 좌표는 고를 수 있는 칸 — 없는 랜드마크는 오류가 아니다(한 자리에 없는 상징은 비워 둔다)
assert not broken(lambda d: [l.pop(k, None) for l in city(d, "seoul")["landmarks"] for k in ("lat", "lon", "latlon_src", "latlon_note")]), "좌표 없는 랜드마크가 걸린다"
assert sum(1 for l in city(doc, "seoul")["landmarks"] if "lat" in l) >= 7, "서울 랜드마크 좌표(2026-11-24)"
# 미정 도시(worlds {})는 그것만으로는 오류가 아니다(알림) — 위 「미정 도시에 랜드마크」 가 랜드마크 규칙으로 걸린 것인지 본다
assert not broken(lambda d: (city(d, "rio").__setitem__("worlds", {}), city(d, "rio").pop("landmarks", None))), "설계 미정 도시 하나가 오류로 걸린다"   # 2026-11-21 리우에도 랜드마크가 생겨 같이 비운다

# 고른 안 2 는 2안이 있을 때 된다 · 합치기(merged)는 2안 값을 덮고 빈 글은 칸을 지운다
assert not broken(lambda d: hw(d, "fantasy")["look"].__setitem__("pick", {"fantasy": 2})), "2안이 있는 사람의 고른 안 2 가 걸린다"
_h = hw(doc, "fantasy")
_m = cd.merged(_h, 2)
assert _m["silhouette"]["hair"] == _h["look"]["alt"]["silhouette"]["hair"] and _m["face"]["age"] == _h["look"]["face"]["age"] and _m["sil"] == _h["sil_alt"], "2안 합치기"
_h0 = copy.deepcopy(_h)
_h0["look"].pop("pick", None)   # 호놀룰루 판타지는 2026-12-10 11:53 자동 등록(5e249d3)이 고른 안 2 를 적었다 — 「고른 안 없으면 1」 은 pick 을 뺀 사본으로 본다
assert cd.merged(_h, 1)["silhouette"] == _h["look"]["silhouette"] and cd.pick_of(_h0, "fantasy") == 1, "1안 그대로 · 고른 안 없으면 1"
# 고른 안 읽기(그림 등록 워크플로 「고른 안」 — 2026-11-29): ours2 → 2, ours1 · gpt1 · gpt2 → 1, 옛 ours · gpt_free 만 있는 기록은 세지 않는다, 묶음 기록의 variant
assert [cd.rec_variant(r) for r in ({"generation": {"design": "ours2"}}, {"generation": {"design": "gpt2"}}, {"generation": {"design": "ours1"}}, {"generation": {"design": "gpt_free"}},
        {"generation": {"design": "ours"}}, {"variant": 2}, {"variant": 2, "generation": {"design": "gpt1"}}, {})] == [2, 1, 1, None, None, 2, 1, None], "기록 → 고른 안"
assert cd.REC_WORLD.match("fantasy.kr_drawn_rim_dewy-ui.json") and not cd.REC_WORLD.match("fantasy-casual3.kr_drawn_rim_dewy-ui.json") and not cd.REC_WORLD.match("fantasy-vista.kr_drawn_rim_dewy-api.json"), "세계 그림 기록 이름만"
_n = sum(1 for _, _, b, _ in cd.people_of(doc) if b["look"].get("alt"))
assert _n == len(cd.people_of(doc)), "2안 %d명 — 모두(2026-11-29 그림 없는 72명 + 옛 판에서 그린 222명, 기본 화풍 새 판)" % _n
# 「그린 사람」 = 기본 화풍(새 판) 그림이 있는 사람 — 옛 판 그림은 2안을 잠그지 않고(drawn_set), 1안 잠금(any_edition)만 옛 판까지 본다
assert cd.default_style() == "kr_drawn_rim_dewy_r2" and cd.drawn_set() <= cd.drawn_set(any_edition=True) and ("seoul", "fantasy") in cd.drawn_set(any_edition=True), "새 판 · 옛 판 잠금"
# 가르마 · 머리 길이 — 길이 없는 헤어스타일은 어휘 글에서 뽑고(LENGTH_FIT 에 다 있다), 그림 없는 사람은 채워져 있다 · 2안의 빈 글은 칸을 지운다
_lf = cd.length_free()
assert "twin_tails" in _lf and "wolf_cut" in _lf and "side_braid" in _lf and not {"long_straight", "bob", "lob", "pixie_cut", "finger_waves", "flipped_shoulder", "mermaid_waves"} & _lf and _lf <= set(cd.LENGTH_FIT), "길이 없는 헤어스타일 %s" % sorted(_lf)
assert cd.hair_opts({"hair": "chignon", "bangs": "straight"}) == ((), ()) and cd.hair_opts({"hair": "twin_tails", "bangs": "side_swept"}) == (("shoulder", "mid_back", "waist"), ("off_center", "deep_side")), "hair_opts"
assert cd.hair_opts({"hair": "slicked_back", "bangs": "none"}) == ((), ("none",)) and cd.hair_opts({"hair": "slicked_back", "bangs": "side_swept"})[1] == (), "올백은 가르마 없음만"
_np = sum(1 for _, _, b, _ in cd.people_of(doc) for v in cd.variants(b) if v["silhouette"].get("parting"))
_nl = sum(1 for _, _, b, _ in cd.people_of(doc) for v in cd.variants(b) if v["silhouette"].get("hair_length"))
assert _np >= 60 and _nl >= 36, "가르마 %d · 머리 길이 %d(그림 없는 사람 1안 · 2안, 2026-11-29)" % (_np, _nl)
_c = who(doc, lambda s, b: (b["look"].get("alt") or {}).get("silhouette", {}).get("parting") == "" and b["look"]["silhouette"].get("parting"))
assert "parting" not in cd.merged(_c, 2)["silhouette"] and cd.merged(_c, 1)["silhouette"]["parting"], "2안의 빈 가르마는 1안 값을 지운다"
# 의상 디테일 — 2안 모두 · 그림이 하나도 없는 사람의 1안만(그린 사람 1안은 그대로 — 2026-11-29), 새 헤어스타일 길이(core v11)
_drawn = cd.drawn_set(any_edition=True)
assert all(isinstance(b.get("outfit_detail_alt"), list) for _, _, b, _ in cd.people_of(doc)), "2안 모두 의상 디테일"
# 「그린 사람 1안엔 의상 디테일이 없다」 는 뺐다(2026-12-10) — 11-29 뒤에 설계해 디테일을 단 새 도시(뉴올리언스 · 밴쿠버 · 쿠스코 …)도 이제 그려졌다
assert all("outfit_detail" in b for k, w, b, _ in cd.people_of(doc) if (k, w) not in _drawn), "그림 없는 사람 1안 의상 디테일"
assert {"high_ponytail", "french_braid"} <= _lf and not {"braided_pigtails", "wavy_bob", "bob_tails", "blunt_long"} & _lf and cd.hair_opts({"hair": "side_shaved_braid", "bangs": "none"})[1] == ("off_center", "deep_side"), "core v11 헤어스타일 길이 · 가르마"
assert not [(k, w) for k, w, b, _ in cd.people_of(doc) for v in cd.variants(b) if v["face"].get("face_shape") in cd.NO_FACE] and "baby_face" not in cd.SOFT_FACE, "아기 얼굴형 없음(2026-12-01)"
assert cd.lids_stack({"eye_size": "small", "eye_tilt": "down", "eyes": "droopy_soft", "impression": "languid"}) == 4 and cd.lids_stack({"eyes": "fox"}) == 0, "lids_stack"
# 눈 색 노란 계열(2026-12-02) — 몫 YELLOW_MAX 아래 · 안 그린 2안 40명을 꿀빛으로 바꾸면 걸림 · 다시 고를 때 노랑 · 금빛 든 글 없음 · 갈색 무리
for _n, _t, _y, _u, _uy in cd.yellow_eyes(doc):
    assert _y <= cd.YELLOW_MAX * _t, "%d안 노란 눈 %d/%d" % (_n, _y, _t)
_l2 = cd.locks()[1]
_d = copy.deepcopy(doc)
for _k, _w, _b, _ in [p for p in cd.people_of(_d) if (p[0], p[1]) not in _l2][:40]:
    _b["look"]["alt"]["face"]["eye_color"] = "honey"
assert any("노란 계열" in e for e in cd.check(_d)[0]), "노란 눈 몫 오류"
_o = cd.eye_order(cd.vocab()["en"], "Korean", {"dark_brown"}, set(), "t", (), "fantasy")
assert _o and not set(_o) & set(cd.YELLOW_EYES + cd.GOLDISH_EYES + ("dark_brown",)) and set(cd.BROWN_EYES) <= set(cd.vocab()["en"]["eye_color"]), "eye_order"
assert cd.brown_fit("Korean") == cd.EYE_BROWN_FIT["east"] and cd.brown_fit("French", "deep_brown") == cd.EYE_BROWN_FIT["warm"], "brown_fit"
# 각진 얼굴 + 아이 같은 값 겹침(2026-12-02 「… 앞으로는 같은 조합 안나오게해줘.」) — 안 그린 설계 오류 · 그린 설계 알림 · 고르는 도구는 안 만든다
_l1, _l2 = cd.locks()
assert cd.child_hits({"impression": "cute", "eye_size": "large", "nose": "snub", "mark": "blush", "eye_detail": "aegyo_sal"}, {"body": "petite_voluptuous"}) == ["impression", "eyes", "nose", "blush", "petite", "aegyo_sal"], "child_hits"
assert cd.child_hits({"mark": "sun_kissed", "eyes": "fox", "eye_size": "medium"}, {"body": "curvy"}) == [], "해 탄 볼 · 보통 눈은 아이 같은 값이 아니다"
assert cd.child_clash({"face_shape": "square_soft", "impression": "shy", "eyes": "doe", "nose": "snub"}, {}) and not cd.child_clash({"face_shape": "oval", "impression": "shy", "eyes": "doe", "nose": "snub"}, {}), "각진 얼굴 셋 · 둥근 얼굴 셋"
assert cd.child_clash({"face_shape": "oval", "impression": "shy", "eyes": "doe", "nose": "snub", "mark": "blush"}, {}) and cd.child_clash({"face_shape": "diamond", "mark": "blush", "eye_detail": "aegyo_sal"}, {"body": "petite"}), "아무 얼굴 넷 · 다이아몬드 셋"
assert not [x for x in cd.check(doc)[0] if "아이 같은 값" in x], "진짜 표에 안 그린 겹침이 없다"


def _childish(n, pred, lock):
    """조건에 맞는 첫 사람의 n안을 아이 같은 값 넷으로 — 그 사람의 다른 안과 겹치지 않는 값으로(1안 ≠ 2안 규칙은 다른 오류라 메시지로만 본다)"""
    def mut(d):
        for k, w, b, _ in cd.people_of(d):
            if ((k, w) in lock) != pred or not isinstance(b["look"].get("alt"), dict):
                continue
            box = b["look"]["face"] if n == 1 else b["look"]["alt"]["face"]
            box.update(impression="shy", eyes="doe", nose="snub", mark="blush")
            mut.who = (k, w)
            return
    return mut


for _n, _lock in ((1, _l1), (2, _l2)):
    _m = _childish(_n, False, _lock)
    _d = copy.deepcopy(doc)
    _m(_d)
    assert any("%s %s %d안 아이 같은 값 겹침" % (_m.who[0], _m.who[1], _n) in e for e in cd.check(_d)[0]), "안 그린 %d안 겹침이 오류로 안 걸린다" % _n
_m = _childish(2, True, _l2)
_d = copy.deepcopy(doc)
_m(_d)
_e, _w = cd.check(_d)
_tag = "%s %s 2안 아이 같은 값 겹침" % _m.who
assert any(_tag in x for x in _w) and not any(_tag in x for x in _e), "새 판에서 그린 2안 겹침은 알림(오류 아님)"
# 2안 짓기(_alt_one)는 겹침을 안 만든다 — 그림 없는 사람 몇에게 씨앗 여럿
_V = cd.vocab()
for _k, _w2, _b, _p in [p for p in cd.people_of(doc) if (p[0], p[1]) not in _l2][:12]:
    for _s in range(8):
        _got = cd._alt_one(doc, _V, _k, _w2, _b, _p, _s)
        if _got:
            assert not cd.child_clash(_got[0]["face"], _got[0]["silhouette"]), "2안 짓기가 겹침을 만든다 — %s %s 씨앗 %d" % (_k, _w2, _s)
# 고치기 수(child_moves) — 값 적은 차례(표식 → 애교살 → 눈 크기 → 코 → 인상 → 눈 모양 → 체형)
_mv = cd.child_moves({"impression": "cute", "eye_size": "large", "nose": "snub", "mark": "blush", "eye_detail": "aegyo_sal"}, {"body": "petite_curvy"}, "t")
assert [m[1] for m in sorted(_mv)] == ["blush", "aegyo_sal", "eyes", "nose", "impression", "petite"] and all(o not in cd.CHILD_IMP for o in sum(cd.CHILD_IMP_TO.values(), ())), "child_moves"
# 나이 나누기(2026-12-06) — 무리(도시 · 랜드마크 × 세계)마다 넷을 몫대로 · 다시 돌리면 바뀜 0 · 새 사람은 가장 모자란 값 · 동안 · 열아홉은 오류 아님
assert cd.AGES == ("nineteen", "baby_faced", "early_20s", "mid_20s") and sum(cd.AGE_SHARE.values()) == 100 and set(cd.AGE_KO) == set(cd.AGES), "나이 표"
assert not cd.age_plan(copy.deepcopy(doc), True) and not cd.age_plan(copy.deepcopy(doc)) and not cd.age_warns(doc), "나이 몫 — ages --rebalance 를 다시 돌리면 바뀜 0"
assert len(cd.age_groups(doc)) == 6 and all(max(c.values()) - min(c.values()) <= 1 for c in cd.age_count(doc).values()), "무리 여섯 · 몫 고르게"
assert cd.age_quota(45) == {"nineteen": 12, "baby_faced": 11, "early_20s": 11, "mid_20s": 11} and sum(cd.age_quota(53).values()) == 53, "age_quota"
_d = copy.deepcopy(doc)
_new = [b for k, b in cd.age_groups(_d)[("city", "fantasy")] if k == "honolulu"][0]
_was = _new["look"]["face"].pop("age")
_p = cd.age_plan(_d)
assert len(_p) == 1 and _p[0][1] == "honolulu" and _p[0][4] in cd.AGES and cd.age_count(doc)[("city", "fantasy")][_p[0][4]] - (_was == _p[0][4]) == min(c - (a == _was) for a, c in cd.age_count(doc)[("city", "fantasy")].items()), "새 사람은 가장 모자란 나이"
assert cd.age_warns({"cities": [dict(c, landmarks=[]) for c in copy.deepcopy(doc)["cities"]]}) == [] and cd.age_warns(json.loads(json.dumps(doc).replace('"nineteen"', '"mid_20s"'))), "몫 알림"
_b = {"look": {"why": "흰 피부, 20대 초반, 차가운 미소"}}
cd.age_why(_b, "early_20s", "baby_faced")
assert _b["look"]["why"] == "흰 피부, 동안, 차가운 미소", "why 나이 말"
cd.age_why(_b, "baby_faced", "nineteen")
assert _b["look"]["why"] == "흰 피부, 열아홉(성인), 차가운 미소", "why 나이 말(새 값에서 다시)"
# 2안 색 구성(2026-12-07) — 진짜 표: 덧색 갈래 규칙 걸림 0 · 고른 그림이 2안인 사람엔 없음 · 같은 palette 안 짝 겹침 없음
assert not [e for e in cd.check(doc)[0] if "덧색" in e or "palette_alt" in e or "2안 색 구성" in e], "진짜 표 2안 색 구성 오류 0"
# 「고른 그림이 2안이면 palette_alt 없음」 은 뺐다(2026-12-10) — 12-07 뒤 새 도시는 palette_alt 로 2안을 그려 고른 그 색이 설계에 남아야 한다
assert cd.pal_hues("polished brass") == {"yellow"} and cd.pal_hues("new-penny copper") == {"orange"} and cd.pal_hues("warm tower bronze") == {"brown"} and cd.pal_hues("moon silver") == set(), "금속 갈래"
assert cd.pal_hues("red marble") == {"red"} and cd.pal_hues("warm pale marble") == {"white"} and cd.pal_hues("ochre") == {"brown"} and cd.pal_hues("clear crystal light") == set() and cd.pal_hues("rose-window red") == {"red"}, "색 갈래 읽기"
assert cd.pal_accent_one("white, taegeuk red and taegeuk blue, with black accents") == "black accents" and cd.pal_accent_one("a, b; with c") == "", "1안 덧색 마디(; 뒤 말 빼고)"


def _pal_break(want, fit):
    """palette_alt 가 있는 첫 사람의 덧색 · 금속을 fit(plan, pa, src) 가 주는 값으로 — rest 는 맞춰 둬서 갈래 오류만 남게. want 는 기대 오류 조각"""
    d = copy.deepcopy(doc)
    for k, w, b, _ in cd.people_of(d):
        pa = b.get("palette_alt")
        if not isinstance(pa, dict):
            continue
        src = cd.pal_src(d, k, w)
        plan = cd.pal_plan(src, w)
        got = fit(plan, pa, src)
        if not got:
            continue
        pa["accent"], pa["metal"] = got[:2]
        pa["lead"] = got[2] if len(got) > 2 else pa["lead"]
        pa["rest"] = cd.pal_rest(plan, pa["lead"], pa["accent"])
        es = [e for e in cd.check(d)[0] if e.startswith("%s %s " % (k, w))]
        assert any(want in e for e in es), "%s %s 망가뜨린 2안 색(%s)이 안 걸린다: %s" % (k, w, want, es)
        return "%s %s" % (k, w)
    raise AssertionError("망가뜨릴 사람이 없다 — " + want)


def _acc(test):
    def fit(plan, pa, src):
        for a in plan["items"]:
            if a not in (pa["lead"], plan["metal_item"]) and test(plan, pa, src, a):
                return a, pa["metal"]
    return fit


_pb = [
    _pal_break("2안 주색 · 둘째 색 · 금속과 같은 갈래", lambda pl, pa, src: next(((a, pa["metal"], l) for l in pl["leads"] for a in pl["items"]
                                                                          if a not in (l, pl["metal_item"]) and cd.pal_hues(a) & cd.pal_hues(l)), None)),   # 진홍 옷에 짙은 빨강 덧색(주색을 같은 갈래로)
    _pal_break("2안 주색 · 둘째 색 · 금속과 같은 갈래", lambda pl, pa, src: next(((a, pa["metal"], l) for l in pl["leads"] for a in pl["items"] if a not in (l, pl["metal_item"])
                                                                          and not cd.pal_hues(a) & cd.pal_hues(l) and any(cd.pal_hues(a) & cd.pal_hues(x) for x in cd.pal_rest(pl, l, a))), None)),   # 흰 셔츠에 진주 흰 덧색(둘째 색과 같은 갈래)
    _pal_break("2안 주색 · 둘째 색 · 금속과 같은 갈래", lambda pl, pa, src: next(((a, m) for a in pl["items"] if a not in (pa["lead"], pl["metal_item"])
                                                                          and not cd.pal_hue_errs(pl, pa["lead"], None, a, src) for m in pl["metals"] if cd.PAL_METAL_HUE.get(m) in cd.pal_hues(a)), None)),   # 금 장식에 노랑 덧색(구리에 주황 · 청동에 갈색)
    _pal_break("1안 덧색", _acc(lambda pl, pa, src, a: cd.pal_hues(a) & cd.pal_hues(cd.pal_accent_one(src)))),   # 1안 끝 with 마디 덧색과 같은 갈래
    _pal_break("색 갈래를 못 읽는다", lambda pl, pa, src: next(((a, pa["metal"], l) for l in pl["leads"] for a in pl["items"] if a not in (l, pl["metal_item"]) and not cd.pal_hues(a)), None)),   # clear crystal light
]
# 2안 주색 자리(2026-12-07 — 1안 덧색 자리 색 · palette why 가 바탕에 두지 말라 한 갈래는 주색 X)
assert cd.pal_parse("deep evergreen, polished brass and snow white, with a touch of brownstone red")["accent_only"] == ["brownstone red"] and "black" in cd.pal_parse("white, taegeuk red and taegeuk blue, with black accents")["accent_only"], "1안 덧색 자리 읽기"
_sp = cd.pal_plan("white, taegeuk red and taegeuk blue, with black accents", "fantasy")
assert _sp["leads"] == ["taegeuk blue"], "서울 판타지 2안 주색은 태극 파랑만(흰은 1안 첫 색) — %s" % _sp["leads"]
_pb.append(_pal_break("덧색 자리 색", lambda pl, pa, src: next(((a, pa["metal"], l) for l in pl["accent_only"] if l in pl["items"] and not cd.pal_metal(l) and l != pl["first"]
                                                       for a in pl["items"] if a not in (l, pl["metal_item"]) and not cd.pal_hue_errs(pl, l, pa["metal"], a, src)), None)))   # 「with black accents」 의 black 이 주색
_pb.append(_pal_break("주색이 되면 안 되는 갈래", lambda pl, pa, src: next(((a, pa["metal"], l) for l in pl["items"] if pl["ban"] and pl["ban"] in cd.pal_hues(l) and l != pl["first"] and l not in pl["accent_only"]
                                                       for a in pl["items"] if a not in (l, pl["metal_item"]) and not cd.pal_hue_errs(pl, l, pa["metal"], a, src)), None)))   # 서울 판타지 태극 빨강 주색
_d = copy.deepcopy(doc)
sw(_d, "fantasy")["palette"]["en"] = "white, taegeuk red and taegeuk blue, with black trim"
assert any("PAL_LEAD_BAN 열쇠" in e for e in cd.check(_d)[0]), "palette 글을 고치면 주색 금지 열쇠가 걸린다"
print("  2안 색 망가뜨린 표 — " + " · ".join(_pb))
print("PASS 설계표 검사기: 진짜 표 통과 · 망가뜨린 %d가지 다 걸림 · 노란 눈 몫 · 아이 같은 값 겹침 · 나이 몫 · 2안 색 덧색 갈래(망가뜨린 %d가지)" % (len(cases), len(_pb)))
