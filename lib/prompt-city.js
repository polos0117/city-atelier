/* 지시문 조립 — 표(lib/prompt-spec.js)와 설계표(data/city-design.json)·화풍 판(data/style.json)으로 영어 지시문을 짓는다.
   ES 모듈도 빌드도 쓰지 않는다. window.AtelierPrompt(생성기 · 도구 · 검사가 쓰는 함수 묶음)와 window.PromptCity(계획 Task 3 의 꼴) 둘을 붙인다.

   원소 공방(lib/prompt-element.js)에서 옮겼다(2026-11-19, 계획 Task 3). 원소의 나라 › 가문 › 주민 세 층은 걷어 내고 도시 한 층 — 카드 열쇠 = 도시 열쇠(seoul …).
   원소 조립기의 「원소 성질 = 시각 언어 한 줄」 자리에 「도시 motif + 세계 표지」 — 세계는 장르 이름이 아니라 설계표 vocab.markers.<세계>.en 을 사람에게(옷 · 몸 · 소품 · 빛) 싣는다.
   배경은 그 세계의 그 도시(worlds.<세계>.en)가 거든다. 구도 기본은 원소 그대로(사람이 주인공, 전신 2:3).

   PromptCity.vista({ design, styles, city, world, style }) → { text, file } — 전경(2026-11-24, 사람 없는 도시 풍경 3:2 — 도시 무대 배경). 도구 tools/vista-prompt.cjs.
   PromptCity.build({ design, styles, city, world, style, kind, look, shot, notes }) → { text, sections } — 설계 미정 도시(worlds: {})는 { text: '', sections: {}, missing: ['worlds'] }.
     world 가 세 세계(fantasy · steampunk · cyberpunk)가 아니면(옛 mecha 포함) 던진다.
     kind 'casual'(Task 4) — o.casual = { scene, tree, tree2, life, props, n } → 일상컷 지시문. sections = head · body · negative(맨 끝 「Avoid:」 단락 — 화풍 금지 + 그 세계 banned_en).
     sections — 기본 화풍의 칸 꼴: head · s1(STYLE) · s2(CHARACTER) · s3(COSTUME) · s4(SCENE) · s5(CONSTRAINTS) · negative(5칸의 Avoid 줄 — 금지 낱말은 이 줄에만 나온다).
     칸 꼴이 아닌 화풍은 head · body. 둘 다 style_undecided(화풍 판의 undecided — 생성기가 「화풍 미정」 을 보일 수 있게).
   AtelierPrompt.build(D, S, key, world, opts) → 지시문 글. opts = { style, notes: {scene, outfit, custom}, look: {params, faceDesignOn, silhouetteOn, exposure}, shot: {scene, time, pose, expr, frame} }.
     shot.scene 은 설계표 worlds.<세계>.scenes 의 열쇠(비우면 첫 장면), time 은 T.WORLD_TIMES, pose 는 T.WORLD_POSES, expr 은 T.EXPRESSION_DETAIL, frame 은 T.SILHOUETTES.<세계>.
   buildCasual(D, S, key, scene, opts) → 일상컷 지시문(트리 버전2). opts = { world, style, tree, tree2, life(data/city-life.json), props(data/world-props.json) }.
     일상컷 = 그 세계의 그 도시의 하루(설계 3-1절, Task 4): 생활 장면표의 장면은 트리 장소 <도시>_<장면>(lifeTree — 받침은 base 장소 것)이 되고, Place 줄은 그 장면의 그 세계 글,
     Around her 줄은 그 장면 소품의 그 세계 낱말, PROP 의 물건 · 옷의 결도 그 세계 것. 시간 · 계절 · 날씨는 생활 장면표(times · seasons · weather). */
(function (root) {
  'use strict';
  var T = root.AtelierSpec;
  /* 반실사 공방 얼굴 낱말(2026-12-01 사용자 「응 고쳐서 다시 그려줘」 — 부산 스팀펑크 1안이 반실사에서 볼 통통한 앳된 얼굴로 나왔다(둥근 얼굴 · 스무 살 앳된 얼굴 · 볼 홍조 겹침)) — core 블록 뒤에 이 공방에서만 덮는다(원소 · 포켓몬은 core 그대로).
     둥근 얼굴형에서 볼 통통 · 작고 둥근 턱을 빼고, 나이 줄의 「앳된 얼굴」 을 성인 여성 얼굴로 */
  if (T && T.VOCAB_EN && T.VOCAB_EN.face_shape && T.VOCAB_EN.face_shape.round) T.VOCAB_EN.face_shape.round = "softly rounded adult face with gentle cheekbones and a defined chin";
  if (T && T.FACE_DESIGN && T.FACE_DESIGN.age && T.FACE_DESIGN.age.early_20s) T.FACE_DESIGN.age.early_20s = "AGE: early twenties — an adult face; no facial lines.";
  /* 열아홉(core v14) · 동안(core v15) — 2026-12-06 나이 다시 나누기(사용자 「설계표에 19세랑 동안 값도 같이 넣고 기존 이미지 있는것도 포함해서 재분배 시켜줘」)에서 이 공방도 쓰게 됐다.
     early_20s 처럼 짧은 성인 얼굴 꼴로 덮는다 — core 동안 글의 「softly rounded cheeks and bright eyes」 는 위 부산 스팀펑크 1안(볼 통통한 앳된 얼굴)과 같은 쪽이고,
     core 글 그대로는 낱말 상한(tests/prompt-sections.cjs 1150)을 넘었다(이스탄불 판타지 2안 1164 · 프라하 스팀펑크 2안 1157) */
  if (T && T.FACE_DESIGN && T.FACE_DESIGN.age && T.FACE_DESIGN.age.nineteen) T.FACE_DESIGN.age.nineteen = "AGE: nineteen — a young adult face; no facial lines.";
  if (T && T.FACE_DESIGN && T.FACE_DESIGN.age && T.FACE_DESIGN.age.baby_faced) T.FACE_DESIGN.age.baby_faced = "AGE: baby-faced, in her twenties — an adult face; no facial lines.";

  function fitO(t, sc, en) { var M = root.AtelierCasualTreeV2; return M && M.fitOutfit && sc && !sc.own && !/^gcm?_/.test(String(sc.item || '')) ? M.fitOutfit(t, sc.frame, en) : en; }   /* 직업컷 · 코스프레 옷 글은 원문 그대로 */   /* 발이 안 보이는 구도면 신발 조각을 뺀다(2026-12-15 지시문 검토 — 공용 fitOutfit) */
  function fill(t, m) { return String(t).replace(/\{(\w+)\}/g, function (_, k) { return m[k] != null ? m[k] : ''; }); }
  function trim(s) { return String(s || '').replace(/\s+/g, ' ').trim(); }
  function noDot(s) { return trim(s).replace(/[.;:]+$/, ''); }
  function byKey(list, k) { return (list || []).filter(function (r) { return r.key === k; })[0] || null; }

  /* ══ 카드 = 도시 ══ */
  function city(D, key) { return ((D && D.cities) || []).filter(function (c) { return c.key === key; })[0] || null; }
  /* 카드 열쇠 <도시>-<랜드마크> 를 푸는 한 곳. 랜드마크 행 = 부모 도시 행 위에 랜드마크 칸을 덮은 새 객체(도시 칸 people · palette · symbols … 은 그대로) */
  function parentOf(key) { return String(key || '').split('-')[0]; }
  function landmarksOf(D, cityKey) { var c = city(D, cityKey); return ((c && c.landmarks) || []).map(function (l) { return { key: c.key + '-' + l.key, ko: l.ko, en: l.en }; }); }
  function row(D, key) {
    var c = city(D, key); if (c) return c;
    var i = String(key || '').indexOf('-'); if (i < 0) return null;
    var p = city(D, key.slice(0, i)), lk = key.slice(i + 1), l = p && (p.landmarks || []).filter(function (x) { return x.key === lk; })[0];
    if (!l) return null;
    /* 랜드마크 세계는 부모 도시 세계의 palette · own_vocab 을 물려받는다(자기 것이 있으면 그것) */
    var lw = {}; Object.keys(l.worlds || {}).forEach(function (w) { var a = l.worlds[w], b = (p.worlds || {})[w] || {}, o = Object.assign({}, a); if (!a.palette && b.palette) o.palette = b.palette; if (!a.own_vocab && b.own_vocab) o.own_vocab = b.own_vocab; lw[w] = o; });
    var r = Object.assign({}, p, { key: key, parent: p.key, landmark: lk, ko: l.ko, en: l.en, persona: l.persona, worlds: lw, card_ko: l.card_ko });
    delete r.landmarks; return r;
  }
  /* variant — 우리 1안 · 2안(2026-11-29): 1 · 2 면 그 안, 비우면 설계표가 고른 안(look.pick). 이 카드로 읽는 세계(worldOf · lookOf · silOf …)가 다 그 안을 본다 */
  function card(D, key, variant) {
    var c = row(D, key); if (!c) return null;
    var p = c.parent ? city(D, c.parent) : c, o = { key: c.key, tier: c.parent ? 'landmark' : 'city', city: c, ko: c.ko, en: c.en, cityKo: p.ko, cityEn: p.en, people: trim((c.people || {}).en) };
    if (c.parent) { o.parent = c.parent; o.landmark = c.landmark; }
    if (variant === 1 || variant === 2) o.variant = variant;
    return o;
  }
  function cards(D) { var out = []; ((D && D.cities) || []).forEach(function (c) { out.push(c.key); landmarksOf(D, c.key).forEach(function (l) { out.push(l.key); }); }); return out; }
  function worldKeys(D) { return ((D && D.vocab) || {}).worlds || T.WORLDS.map(function (w) { return w.key; }); }
  /* 설계한 세계만 — 설계 미정 도시는 [] */
  function worldsOf(D, key) { var c = row(D, key); if (!c) return []; return worldKeys(D).filter(function (w) { return !!(c.worlds || {})[w]; }); }
  function worldRow(world) { return T.WORLDS.filter(function (w) { return w.key === world; })[0] || null; }
  /* 세 세계가 아니면 던진다 — 원소의 mecha 가 기억값 · 옛 기록으로 들어오지 않게 */
  function needWorld(world) { if (!worldRow(world)) throw new Error('unknown world: ' + world + ' (fantasy · steampunk · cyberpunk)'); return worldRow(world); }
  /* ══ 우리 1안 · 2안(2026-11-29 사용자 「A5 1안도 남기는식으로」 · 「세계컷은 세계별 1안 2장, 2안 2장, gpt1,2 각 1장」) ══
     설계표 worlds.<세계>.look.alt = 2안이 1안과 다른 값만(빈 글 '' 은 그 칸을 지운다), sil_alt = 2안 옷의 꼴, card_ko.look_alt = 2안 화면 짧은 말, look.pick = {<세계>: 2} = 고른 안.
     「그 세계의 그 사람」 을 읽는 곳은 모두 이 한 곳(variantBody)을 거친다 — 지시문 · GPT 주문 · 칸 채우기 검사 · 기록 · 묶음 · 계획기 · 생성기 · 도시 무대가 같은 합치기를 본다(tools/city-design.py merged 와 같다) */
  function hasAlt(body) { return !!(body && body.look && body.look.alt && typeof body.look.alt === 'object'); }
  function pickOf(body, world) { var p = ((body || {}).look || {}).pick, v = p && typeof p === 'object' ? p[world] : p; return v === 2 && hasAlt(body) ? 2 : 1; }
  function variantBody(body, world, variant) {
    if (!body) return body || null;
    var n = variant === 1 || variant === 2 ? variant : pickOf(body, world);
    if (n !== 2 || !hasAlt(body)) return body;   /* 1안 = 설계표 그대로(그린 사람 지시문이 글자 하나 안 바뀐다) */
    var a = body.look.alt, merge = function (b, o) { var r = Object.assign({}, b || {}); Object.keys(o || {}).forEach(function (k) { if (o[k] === '' || o[k] == null) delete r[k]; else r[k] = o[k]; }); return r; };
    var look = Object.assign({}, body.look, { face: merge(body.look.face, a.face), silhouette: merge(body.look.silhouette, a.silhouette), why: a.why || body.look.why }), out = Object.assign({}, body, { look: look, variant: 2 });
    delete look.alt;
    if (body.sil_alt) out.sil = body.sil_alt;
    if (Array.isArray(body.outfit_detail_alt)) out.outfit_detail = body.outfit_detail_alt;   /* 의상 디테일 2안(2026-11-29) */
    if (body.idea_alt) out.idea = body.idea_alt; else delete out.idea;   /* 디자인 아이디어 2안(2026-12-10) — 1안 idea 를 물려받지 않는다 */
    if (body.chest_alt) out.chest = body.chest_alt; else delete out.chest;   /* 가슴 재단 2안(2026-12-09) — 2안은 chest_alt 만(1안 chest 를 물려받지 않는다) */
    if (body.card_ko && body.card_ko.look_alt) out.card_ko = Object.assign({}, body.card_ko, { look: body.card_ko.look_alt });
    return out;
  }
  /* 설계표 그대로의 세계 몸(1안 · 2안 둘 다 든 것) */
  function rawWorld(c, world) { return ((c && c.city.worlds) || {})[world] || null; }
  function worldOf(c, world) { return variantBody(rawWorld(c, world), world, c && c.variant); }
  /* 그 카드 · 세계의 안 — opts.variant · opts.look.variant(생성기 · 묶음이 고른 것)가 있으면 그것, 없으면 설계표가 고른 안. 2안이 없으면 늘 1 */
  function variantOpt(opts) { opts = opts || {}; var v = opts.variant != null ? opts.variant : (opts.look || {}).variant; return v === 1 || v === 2 ? v : undefined; }
  function variantOf(D, key, world, opts) { var c = card(D, key); if (!c) return 1; var b = rawWorld(c, world), v = variantOpt(opts); return hasAlt(b) ? (v || pickOf(b, world)) : 1; }
  function altOf(D, key, world) { var c = card(D, key); return hasAlt(rawWorld(c, world)); }
  /* 그 카드 · 세계의 안 둘(2안이 없으면 하나) — GPT 설계는 둘 다와 달라야 한다(B6) */
  function bothOf(c, world) { var b = rawWorld(c, world); return [variantBody(b, world, 1)].concat(hasAlt(b) ? [variantBody(b, world, 2)] : []); }
  function markers(D, world) { return ((((D && D.vocab) || {}).markers || {})[world]) || { en: [], banned_en: [] }; }
  function wearOf(D, world) { return ((((D && D.vocab) || {}).wear || {})[world]) || {}; }
  /* 도시별 말(설계표 worlds.<세계>.own_vocab — 2026-11-20): 있으면 공용 표지 · 옷 말투 · 일상컷 세계 줄 · 소품 글 대신. 공용에 한 도시 것이 섞이지 않게 */
  function ownVocab(c, world) { return (((c && c.worlds) || {})[world] || {}).own_vocab || {}; }
  /* Avoid 줄에 싣는 그 세계 금지 낱말 — own_vocab.unban_en 은 그 도시에서만 뺀다(2026-11-21 베이징 — 서울 때 더한 Chinese-style palace · Great Wall · yellow-glazed roof tiles 가 베이징에선 그 도시 자체). 글 검사는 그대로 */
  function bannedOf(D, c, world, casual) { var off = ownVocab(c, world).unban_en || [], mk = markers(D, world); return (mk.banned_en || []).concat(casual ? mk.casual_banned_en || [] : []).filter(function (b) { return off.indexOf(b) < 0; }); }

  function styleRow(S, styleKey) { var st = (S && S.styles || {})[styleKey || (S && S['default'])]; return st || null; }
  function styleVer(S, styleKey) { var st = styleRow(S, styleKey); return st ? (st.versions || []).filter(function (x) { return x.v === st.current; })[0] || (st.versions || [])[0] || {} : {}; }
  function styleText(S, styleKey, slot) { return styleVer(S, styleKey)[slot || 'text'] || ''; }
  /* 화풍 판의 얼굴 낱말(v3) — {'칸.값': 글}. 옛 판엔 없다 */
  function styleFace(S, styleKey) { return styleVer(S, styleKey).face || {}; }
  function exprText(S, styleKey, k, fallback) { var e = styleVer(S, styleKey).expr || {}; return e[k] || fallback; }
  function styleVersion(S, styleKey) { var st = styleRow(S, styleKey); return st ? st.current : ''; }

  /* ══ 외형 ══ 설계표 worlds.<세계>.look — 세계마다 완전히 다른 사람이라 물려받는 칸이 없다(설계 6절). 표는 lib/look-spec.js.
     opts.look = { params: {열쇠: 값}, faceDesignOn, silhouetteOn, exposure }. 직접 고른 항목이 설계의 그 묶음을 이긴다 */
  function lookOf(c, world, variant) {
    var l = ((variant === 1 || variant === 2 ? variantBody(rawWorld(c, world), world, variant) : worldOf(c, world)) || {}).look || {};
    return { face: Object.assign({}, l.face || {}), silhouette: Object.assign({}, l.silhouette || {}) };
  }
  function en(axis, key) { return ((T.VOCAB_EN || {})[axis] || {})[key] || key || ''; }
  function isHex(v) { return typeof v === 'string' && /^#[0-9a-f]{6}$/i.test(v); }
  /* 외형 칸 {열쇠: 값} → [[열쇠, 값]] — 외형 묶음(base·build·face·hair)의 값 있는 것만. 직접 입력(__custom__)은 그 글(열쇠_custom)로 */
  function identityParams(params) {
    var out = [];
    if (!T.PARAM_DEFS) return out;
    Object.keys(params || {}).forEach(function (k) {
      var d = T.PARAM_DEFS.filter(function (x) { return x.key === k; })[0], v = params[k];
      if (!d || T.IDENTITY_GROUPS.indexOf(d.group) < 0 || T.IDENTITY_EXCLUDED.indexOf(k) >= 0) return;
      if (v === '__custom__') v = trim(params[k + '_custom']);
      if (!v || v === 'AUTO') return;
      out.push([k, v]);
    });
    return out;
  }
  function chosenKeys(params) { var out = {}; identityParams(params).forEach(function (p) { out[p[0]] = 1; }); return out; }
  /* game 의 paramValues — 저장된 열쇠는 그대로, 풀이만 붙인다 */
  function paramValues(raw) {
    var out = raw.map(function (p) { return p.slice(); });
    var value = function (k) { var p = raw.filter(function (p) { return p[0] === k; })[0]; return p ? p[1] : ''; };
    var has = function (k) { return !!value(k); };
    out = out.map(function (p) {
      var guide = T.PARAM_GUIDES[p[0]] && T.PARAM_GUIDES[p[0]][p[1]];
      if (p[0] === 'hair length' && guide && T.HAIR_LENGTH_LIMITS[value('hairstyle')]) return [p[0], T.HAIR_LENGTH_LIMITS[value('hairstyle')][1]];
      if (p[0] === 'eye shape' && ((p[1] === 'large' && has('eye size')) || (p[1] !== 'large' && has('eye tilt'))) && T.EYE_CONTOURS[p[1]]) return [p[0], T.EYE_CONTOURS[p[1]]];
      if (T.COLOR_KEYS[p[0]] && isHex(p[1])) return [p[0], p[1].toUpperCase()];
      return [p[0], guide ? p[1] + ' — ' + guide[1] : p[1]];
    });
    if (has('body type')) out.push(['body scope', 'Body type sets the build; body details adjust within it. These describe anatomy beneath the costume, not costume volume.']);
    if (has('hairstyle')) out.push(['hair scope', 'Keep the cut and its fixed length; other hair settings adjust within it. Hair choices do not set ethnicity.']);
    if (T.FACE_KEYS.some(has)) out.push(['facial precedence', 'Explicit facial geometry controls the actual outline, above style, ethnicity or demeanor; shading and expression must not reshape it.']);
    if (has('facial character')) out.push(['demeanor scope', 'Facial character affects demeanor only; preserve age and geometry. Explicit scene expression takes priority.']);
    if (has('facial ethnicity')) out.push(['ethnicity scope', 'Broad ancestry cue with individual variation; preserve explicit geometry, skin tone and hair. No stereotyped features.']);
    var right = value('eye color'), left = value('second eye color');
    out = out.filter(function (p) { return p[0] !== 'second eye color'; });
    if (left && left !== right) out.push(['heterochromia', 'Character-relative right eye is ' + (right || 'one chosen primary color, different from ' + left) + '; left eye is ' + left + '. Keep the sides; do not blend colors.']);
    else if (right) out.push(['eye color consistency', 'both eyes are ' + right]);
    return out;
  }
  /* 설계의 얼굴 → FACE 줄 항목. 직접 고른 묶음·끈 경우는 빠진다 */
  function faceItems(c, look, world, fw) {
    look = look || {}; fw = fw || {}; var f = lookOf(c, world).face, chosen = chosenKeys(look.params);
    if (look.faceDesignOn === false || !T.FACE_PARAM) return [];
    var base = Object.keys(T.FACE_PARAM).filter(function (k) { return f[k] && !chosen[T.FACE_PARAM[k]]; }).map(function (k) { return [k, fw[k + '.' + f[k]] || en(k, f[k])]; });
    if (!designedFace(f)) return base.map(function (p) { return p[1]; });
    /* 얼굴 설계 — 인상이 먼저, 피부 · 윤곽 · 눈(크기 · 꼬리 · 모양) · 눈썹 · 코 · 입 · 눈 색 · 표식 */
    var FD = T.FACE_DESIGN, d = function (k) { return f[k] && FD[k][f[k]] && !chosen[FD.param[k]] ? (fw[k + '.' + f[k]] || FD[k][f[k]]) : ''; }, get = function (k) { var p = base.filter(function (x) { return x[0] === k; })[0]; return p ? p[1] : ''; };
    var eyes = [d('eye_size'), get('eyes')].filter(Boolean).join(' — ') + (d('eye_tilt') ? ', ' + d('eye_tilt') : '');
    /* 광대 · 눈 간격 · 눈매 디테일(2026-11-29 core v9 「나머지는 넣어줘」 — 삼국지 공방과 같이) — 얼굴형 뒤 · 눈 뒤에 붙는다. 없으면 그대로라 그린 사람 지시문은 안 바뀐다 */
    eyes += [d('eye_spacing'), d('eye_detail')].filter(Boolean).map(function (x) { return ', ' + x; }).join('');
    var shape = [get('face_shape'), d('cheeks')].filter(Boolean).join(', ');
    var imp = d('impression');
    var mark = f.face_shape === 'round' && f.mark === 'blush' ? '' : d('mark');   /* 둥근 얼굴 + 볼 홍조는 앳되게 겹친다 — 홍조를 뺀다(2026-12-01) */
    return [imp ? 'first impression — ' + imp : '', d('skin_tone'), shape, eyes, get('brows'), get('nose'), get('lips'), get('eye_color'), mark].filter(function (x) { return x && x !== ', '; });
  }
  function designedFace(f) { return !!(T.FACE_DESIGN && f && f.impression && T.FACE_DESIGN.impression[f.impression]); }
  /* 설계의 실루엣 셋 → SILHOUETTE 줄 항목 */
  function silhouetteItems(c, look, world) {
    look = look || {}; var s = lookOf(c, world).silhouette, chosen = chosenKeys(look.params), out = [];
    if (look.silhouetteOn === false || !T.SIL_PARAM) return out;
    if (s.body && !chosen[T.SIL_PARAM.body]) out.push(en('body', s.body) + ' build');
    if (s.hair && !chosen[T.SIL_PARAM.hair]) out.push(hairPhrase(s, chosen));
    if (s.hair_color && !chosen[T.SIL_PARAM.hair_color]) out.push(en('hair_color', s.hair_color));
    return out;
  }
  /* 머리 한 토막 — 「<헤어스타일>[, <길이>] with <앞머리>[ and <가르마>]」(2026-11-29 가르마 · 머리 길이, core v10). 빈 칸은 아무것도 안 더해 그린 사람 지시문은 그대로.
     직접 고른 칸(chosen — 생성기 외형 칸 열쇠)이 이긴다: 길이를 고르면 설계 길이가, 앞머리나 가르마를 고르면 설계 가르마가 빠진다(가르마는 설계 앞머리에 딸린 값) */
  function hairBits(s, chosen) {
    chosen = chosen || {}; var FD = T.FACE_DESIGN || {}, pick = function (g, k) { return k && (FD[g] || {})[k] && !chosen[(FD.param || {})[g]] ? FD[g][k] : ''; };
    var bangs = s.bangs && (FD.bangs || {})[s.bangs] && !chosen.bangs ? FD.bangs[s.bangs] : '';
    return { hair: s.hair ? en('hair', s.hair) : '', length: pick('hair_length', s.hair_length), bangs: bangs, parting: bangs ? pick('parting', s.parting) : '' };
  }
  function hairPhrase(s, chosen) {
    var b = hairBits(s, chosen);
    return b.hair + (b.length ? ', ' + b.length : '') + (b.bangs ? ' with ' + b.bangs + (b.parting ? ' and ' + b.parting : '') : '');
  }
  function ageLine(look, f) {
    var v = ((look || {}).params || {})['apparent age'];
    if (v === '__custom__') v = trim((look.params || {})['apparent age_custom']);
    if ((!v || v === 'AUTO') && f && f.age && T.FACE_DESIGN && T.FACE_DESIGN.age[f.age]) return T.FACE_DESIGN.age[f.age];
    if (!v || v === 'AUTO') v = T.AGE_DEFAULT;
    return T.AGE_LINES ? (T.AGE_LINES[v] || ('AGE: ' + v + '.')) : '';
  }
  /* 가슴 재단 한 마디 바꾸기(2026-12-09) — 표는 T.CHEST(lib/prompt-spec.js) */
  function chestCut(text, cut) {
    /* 가슴 창(「… window with (natural) cleavage」)은 창 자리만 window 글(명사구)로 — 앞 「open by design at」 · 뒤 「, and …」 가 산다. 그 밖엔 첫 cleavage 마디를 en 으로, 꼬리 「framed by …」 · 「and …」 는 쉼표로(2026-12-09 사용자 「응 메카 줄 다듬어줘」) */
    var C = cut && cut !== 'cleavage' ? (T.CHEST || {})[cut] : null;
    if (!C || !text) return text;
    var parts = String(text).split(/(,|;| — )/), i, m, w, tail;
    var WIN = /(?:an? )?(?:deep )?(?:open )?(?:plunging )?(?:diamond )?(?:neckline |chest )?window\b[^,;]*?(?:natural )?cleavage(?: framed by the chest plates)?/;
    for (i = 0; i < parts.length; i += 2) {
      m = /(?:natural )?cleavage/.exec(parts[i]);
      if (!m) continue;
      w = WIN.exec(parts[i]);
      if (w && C.window) {
        tail = parts[i].slice(w.index + w[0].length);
        parts[i] = parts[i].slice(0, w.index) + C.window + tail.replace(/^ and /, ', and ');
      } else {
        tail = parts[i].slice(m.index + m[0].length);
        parts[i] = parts[i].match(/^\s*/)[0] + C.en + tail.replace(/^ framed by (.+)$/, ', $1 framing it').replace(/^ and at /, ', ').replace(/^ and /, ', ');
      }
      return parts.join('');
    }
    return text;
  }
  /* 노출 — 비우면 싣지 않는다. 설계표 vocab.wear.<세계>.<단계>(세계 옷 말투)가 먼저, 없으면 공용 문장(EXPOSURE · EXPOSURE_LAYER).
     chest = 그 안의 가슴 재단(설계표 worlds.<세계>.chest · 2안 chest_alt — 2026-12-09) — 「(natural )cleavage」 마디만 chestCut 으로 바꾼다(그 글이 없는 단계 · 비운 칸은 글자 그대로) */
  function exposureLine(look, world, D, chest) {
    var cut = function (x) { return chestCut(x, chest); };
    var k = (look || {}).exposure, own = wearOf(D, world)[k];
    if (k && own) return cut(trim(own));
    var e = T.EXPOSURE && T.EXPOSURE[k];
    if (!e) return '';
    if (typeof e === 'string') return cut(e);
    return cut(e[T.EXPOSURE_LAYER[world]] || e.open);
  }
  /* 생성기 · 도구가 저장한 외형 칸을 바로잡는다 — 모르는 열쇠는 버리고, 노출은 아는 값만 */
  function normLook(raw) {
    raw = raw && typeof raw === 'object' ? raw : {};
    var out = { params: {}, faceDesignOn: raw.faceDesignOn !== false, silhouetteOn: raw.silhouetteOn !== false, exposure: T.EXPOSURE_DEFAULT || '' };
    if (T.EXPOSURE_KEYS && T.EXPOSURE_KEYS.indexOf(raw.exposure) >= 0) out.exposure = raw.exposure;
    if (raw.variant === 1 || raw.variant === 2) out.variant = raw.variant;   /* 우리 1안 · 2안(2026-11-29) — 비우면 설계표가 고른 안 */
    var p = raw.params && typeof raw.params === 'object' ? raw.params : {};
    Object.keys(p).forEach(function (k) {
      var base = k.replace(/_custom$/, ''), d = (T.PARAM_DEFS || []).filter(function (x) { return x.key === base; })[0];
      if (d && typeof p[k] === 'string' && p[k]) out.params[k] = p[k];
    });
    return out;
  }

  /* 그 도시 · 세계의 장면 셋(설계표 scenes) */
  function scenesOf(c, world) { return ((worldOf(c, world) || {}).scenes || []).slice(); }
  /* 실루엣 — 고른 값(shot.frame)이 먼저, 없으면 카드의 세계별 설계값(worlds.<세계>.sil), 'free' 면 없음.
     2026-11-20 사용자 「사이버펑크는 외투 의상만 다르고 안에 입는옷은 다 똑같아보이는데」 → 「응 바꿔줘」(세 세계 다) — 전엔 카드마다 실루엣 설계값이 없어
     세계 옷 말투 · 노출 줄이 옷 종류까지 정해 모든 카드가 같은 옷이었다. 이제 옷의 꼴은 이 칸이, 세계 옷 말투는 소재 · 결만 */
  function silOf(c, world, shot) {
    var f = trim((shot || {}).frame);
    if (f === 'free' || !c) return null;
    if (!f) f = trim((worldOf(c, world) || {}).sil);
    return f ? byKey((T.SILHOUETTES || {})[world], f) : null;
  }
  /* 의상 디테일(2026-11-29 사용자 「실루엣은 아까 위에 추천한거처럼 의상디테일 칸도 넣자」) — 설계표 worlds.<세계>.outfit_detail(2안은 outfit_detail_alt, variantBody 가 바꿔 끼운다).
     싣는 실루엣(mf — 고른 것이 먼저)과 부딪치는 것(not_with) · 노출이 bold 가 아닐 때 살을 더 드러내는 것(skin)은 빠진다. 비면 [] — 그린 사람 지시문은 그대로 */
  function detailRow(world, k) { return byKey(((T.OUTFIT_DETAILS || {})[world]) || [], k); }
  function detailOk(row, silKey, exposure) { return !!row && !(silKey && (row.not_with || []).indexOf(silKey) >= 0) && !(row.skin && exposure !== 'bold'); }
  function detailsOf(c, world, mf, exposure) {
    var ks = (worldOf(c, world) || {}).outfit_detail;
    return (Array.isArray(ks) ? ks : []).map(function (k) { return detailRow(world, k); }).filter(function (r) { return detailOk(r, mf && mf.key, exposure); });
  }
  /* 색 구성(2026-12-07 사용자 「세계컷 설계 1,2 안의 색상 구성을 다르게 해줘. 삼국공방처럼」 → 「같은 계열 안에서 바꾸기」) — 「그 세계의 그 사람」 의 색을 읽는 한 곳.
     w = worldOf(c, world)(variantBody 를 거친 몸). 1안 = 설계표 palette 그대로(세계 palette > 랜드마크는 부모 세계 palette > 도시 palette — 그린 사람 지시문 글자 그대로),
     2안(w.variant === 2)이고 palette_alt 가 있으면 같은 palette 의 색을 다시 짠 글(T.PALETTE_ALT.tpl — 주색 · 나머지 · 금속 · 덧색 · 자리 말 · 명도). 짓기 · 검사는 tools/city-design.py palette */
  function listEn(a) { return a.length < 2 ? a.join('') : a.slice(0, -1).join(', ') + ' and ' + a[a.length - 1]; }
  function paletteAltText(p) {
    var PA = T.PALETTE_ALT || {}, mt = p && byKey(PA.metals, p.metal), va = p && byKey(PA.values, p.value);
    if (!p || !trim(p.lead) || !trim(p.accent) || !mt || !va || !PA.tpl) return '';
    var rest = (p.rest || []).map(trim).filter(Boolean);
    return fill(PA.tpl, { lead: trim(p.lead), rest: rest.length ? ' with ' + listEn(rest) : '', metal: mt.en, accent: trim(p.accent), keep: trim(p.keep) ? ', ' + trim(p.keep) : '', value: va.en });
  }
  function paletteText(c, w) {
    w = w || {}; var alt = w.variant === 2 && w.palette_alt ? paletteAltText(w.palette_alt) : '';
    return alt ? { text: alt, alt: true } : { text: trim((w.palette || (c && c.city.palette) || {}).en), alt: false };
  }
  /* 세계 그림 칸(장면·시간대·자세·표정·실루엣)을 바로잡는다 — 모르는 열쇠는 비운다 */
  function normShot(D, key, world, raw) {
    raw = raw && typeof raw === 'object' ? raw : {};
    var c = card(D, key), out = { scene: '', time: '', pose: '', expr: '', frame: '' };
    if (raw.frame === 'free' || byKey((T.SILHOUETTES || {})[world], raw.frame)) out.frame = raw.frame;
    if (c && byKey(scenesOf(c, world), raw.scene)) out.scene = raw.scene;
    if (byKey(T.WORLD_TIMES, raw.time)) out.time = raw.time;
    if (byKey(T.WORLD_POSES, raw.pose)) out.pose = raw.pose;
    if (T.EXPRESSION_DETAIL && T.EXPRESSION_DETAIL[raw.expr]) out.expr = raw.expr;
    return out;
  }
  /* 손에 드는 것 — 설계표 worlds.<세계>.hold.en(세계를 안 주면 첫 세계) */
  function holdOf(c, world) { var w = worldOf(c, world) || worldOf(c, Object.keys((c && c.city.worlds) || {})[0]) || {}; return trim((w.hold || {}).en); }
  /* 기질 세계컷(2026-12-03, lib/temper.js worldFor · worldPose — 네 공방 같은 사본) — 그 사람(data/temper-cast.json <카드>_<세계>, 1안 · 2안 같은 줄) base 의 world.<든 것> 행이
     고른 자세가 없을 때의 기본 자세(긴 판 POSE_DEFAULT · 짧은 판 · 칸 꼴 WORLD_SHORT.pose)를 대신한다. 든 것은 세계 그림의 손 물건(hold) — 무기 낱말이 머리 명사면 weapon, 아니면 tool, 없으면 empty.
     쥐는 법(grip)은 자세 글 안에(PROP 줄 그대로). 표의 꼬리(「motion, effects and setting may be dramatic …」)는 뺀다 — 긴 판 OUTPUT 줄이 같은 말을 하고 세계컷 낱말 상한(1150)이 빠듯하다.
     반응이 표정을 정하므로 설계 표정(look.face.expr — 생성기에서 고른 shot.expr 는 그대로)을 뺀다. 기질이 없으면 null(글자 그대로) */
  var WEAPON_RE = /\b(?:sword|sabre|saber|blade|spear|lance|halberd|glaive|axe|bow|crossbow|rifle|pistol|gun|revolver|musket|dagger|katana|whip|trident|rapier|scythe|mace|pike)s?\b/i;
  var isWeaponHead = function (h) { return WEAPON_RE.test(String(h).split(/\s(?:on|with|of|topped|holding|showing|that|which|whose|hung|carried|sprouting|in|from)\s/)[0]); };
  /* 든 것 가르기(2판 2026-12-03) — 무기(이 공방 머리 명사 규칙) · 그릇 · 작은 물건 · 도구 · 빈손(TM.heldKind), 이름은 「her cup」 같이. 3판 — 든 것 글이 손 자리를 정하면(「held up between her fingers」 · 「a raised torch」 — placed) 자세에 쥐는 법 없이 */
  function heldOf(h) { var TM = root.AtelierTemper; if (TM && TM.heldKind) return TM.heldKind(h, isWeaponHead); return { kind: !trim(h) ? 'empty' : isWeaponHead(h) ? 'weapon' : 'tool' }; }
  function worldTemper(key, world, c, shot, opts) {
    var TM = root.AtelierTemper; if (!TM || !c || byKey(T.WORLD_POSES, (shot || {}).pose) || (opts && opts.temper === false)) return null;
    var hk = heldOf(holdOf(c, world)), held = hk.kind, r = TM.worldFor(key + '_' + world, held); if (!r) return null;
    if (opts && opts._tform) r = Object.assign({}, r, { en: String(r.en).split(', ').slice(0, 2).join(', ') });   /* 짧은 자세 — 몸 + 손(표정 마디 뺌) */
    /* 몸 자세는 그 꼴이 기질 전에 쓰던 기본 자세(2026-12-04 「기본서기도 이전 자세로 해줘. 정면보는 포즈말고」) — 짧은 꼴 · 칸 꼴 WORLD_SHORT.pose(pose), 긴 꼴 POSE_DEFAULT(poseLong) */
    var tl = ((TM.table() || {}).lines || {}).world, tail = tl ? tl.split('{en}')[1] || '' : '';
    var mk = function (base) { var p = TM.worldPose(r, held, false, hk.noun, hk.placed, base); if (tail && p.slice(-tail.length) === tail) p = p.slice(0, -tail.length); return noDot(p.charAt(0).toUpperCase() + p.slice(1)); };
    return { row: r, held: held, hk: hk, pose: mk(T.WORLD_SHORT.pose), poseLong: mk(T.POSE_DEFAULT) };
  }

  /* ══ 세계 그림 — 줄 꼴(긴 판) ══ 짧은 판 · 칸 꼴은 이 줄들에서 뽑는다. 원소의 구조판(mmorpg2d · semireal)과 kv 판은 내린 화풍(retired)뿐이라 옮기지 않았다 —
     그 화풍을 열쇠로 주면 판의 text 를 쓰는 줄 꼴로 짓는다(Task 11 에서 새 화풍을 고르면 그 꼴을 다시 본다) */
  function worldLines(D, S, key, world, opts) {
    opts = opts || {};
    var W = needWorld(world), c = card(D, key, variantOpt(opts)); if (!c) return null;
    var w = worldOf(c, world); if (!w) return null;
    var look = normLook(opts.look), shot = normShot(D, key, world, opts.shot), m = { city_en: c.cityEn, city_ko: c.cityKo };
    var lines = [], add = function (t, x) { if (trim(x)) lines.push([t, x]); };
    add('concept', fill(c.tier === 'landmark' ? T.CONCEPT_LANDMARK : T.CONCEPT, Object.assign({ landmark_en: c.en }, m)));
    /* 도시 motif + 상징 색 — 원소의 「ELEMENT TRAITS」 자리 */
    var pal = paletteText(c, w);   /* 세계 palette 가 있으면 그것(서울 판타지 — 빨강이 중국풍으로 읽혀서), 2안은 그 palette 를 다시 짠 색 구성(2026-12-07) */
    add('motif', fill(T.MOTIF_HEAD, m) + noDot((w.motif || {}).en) + '.' + (pal.text ? ' ' + T.PALETTE_HEAD + pal.text + (pal.alt ? '' : T.ACCENT_TAIL) + '.' : ''));
    var mk = ownVocab(c.city, world).marks || markers(D, world).en || [];
    if (mk.length) add('marks', T.MARKS_HEAD + mk.map(noDot).join('; ') + '.');
    /* 외형 — 나이 · 실루엣 · 얼굴 */
    var dzf = look.faceDesignOn === false ? {} : lookOf(c, world).face;
    add('look', ageLine(look, dzf));
    var sil = silhouetteItems(c, look, world); if (sil.length && T.LOOK_LINES) add('look', fill(T.LOOK_LINES.silhouette, { items: sil.join('; ') }));
    var fw = styleFace(S, opts.style), face = faceItems(c, look, world, fw);
    if (face.length && styleVer(S, opts.style).face_tail && designedFace(dzf)) face.push(styleVer(S, opts.style).face_tail);
    if (face.length && T.LOOK_LINES) add('look', fill(designedFace(dzf) ? T.FACE_DESIGN.head : T.LOOK_LINES.face, { items: face.join('; ') }));
    if (face.length && ((worldOf(c, world) || {}).look || {}).eyes_open === true && look.faceDesignOn !== false) add('look', T.EYES_OPEN);   /* 힘을 뺀 눈(2026-12-28) */
    /* WORLD — 그 세계의 그 도시(배경은 거든다) + 세계 옷 말투(설계표 wear.costume) + 빛 · 머리 */
    add('world', trim(W.head + noDot(w.en) + '. ' + trim(ownVocab(c.city, world).costume || wearOf(D, world).costume) + ' ' + W.tail));
    var mf = silOf(c, world, shot);
    if (mf) add('world', T.SILHOUETTE_HEAD[world] + mf.en + '. Only the overall shape is fixed; design the details freely in the city motif, the world marks and the palette. This silhouette overrides the overall shape of the costume above.');
    var dts = detailsOf(c, world, mf, look.exposure);
    if (dts.length) add('detail', T.DETAIL_HEAD.toUpperCase() + dts.map(function (r) { return noDot(r.en); }).join('; ') + '.');
    /* 디자인 아이디어(2026-12-10) — 실루엣 · 디테일 줄 뒤(의상 구조 한 가지). 비면 줄 없음 */
    if (w.idea && trim(w.idea.en)) add('idea', T.IDEA_HEAD.toUpperCase() + noDot(trim(w.idea.en)) + '.');
    /* 장면 — 고른 것, 없으면 첫 장면(세계 장면이 늘 실린다) · 시간대 */
    var sc = scenesOf(c, world), scn = byKey(sc, shot.scene) || sc[0];
    if (scn) add('scene', T.SCENE_HEAD + noDot(scn.en) + '.');
    var tm = byKey(T.WORLD_TIMES, shot.time); if (tm) add('scene', tm.en);
    /* 4판(2026-12-03 — 하노이 국수 그릇: 자세는 엉덩이 높이인데 Prop 줄 「… a warming ring glowing softly beneath it」 이 그릇을 손바닥 위 수평으로 붙들었다) — 기질 쥐는 법이 붙으면
       Prop 줄의 받침 · 수평 말(TM.stripProp)을 빼고, 눈에 기대는 기질이면 얼굴 줄의 어긋나는 눈 말(TM.worldFace)을 뺀다. 짧은 판 · 칸 꼴은 이 줄들을 뽑아 쓴다 */
    var po = byKey(T.WORLD_POSES, shot.pose), WR = worldTemper(key, world, c, shot, opts), TM = root.AtelierTemper;
    var h = holdOf(c, world); if (h && WR && TM.stripProp && TM.worldGrips(WR.row, WR.hk)) h = TM.stripProp(h);
    if (h) add('prop', T.PROP_HEAD + noDot(h) + '; her other hand is free.');
    if (WR && TM.worldFace) lines.forEach(function (x) { if (x[0] === 'look') x[1] = TM.worldFace(x[1], WR.row); });
    add('style', styleText(S, opts.style, 'text') ? 'STYLE: ' + styleText(S, opts.style, 'text') : '');
    add('exposure', exposureLine(look, world, D, w.chest));
    var notes = opts.notes || {};
    T.NOTES.forEach(function (f) { var v = trim(notes[f.id]); if (v) add('note', f.head + v); });
    add('output', fill(T.OUTPUT, { pose: po ? po.en : WR ? WR.poseLong + ';' : T.POSE_DEFAULT }));
    var ex2 = shot.expr || (dzf.expr && T.EXPRESSION_DETAIL[dzf.expr] && !WR ? dzf.expr : '');
    if (ex2) add('expr', T.EXPR_HEAD + exprText(S, opts.style, ex2, T.EXPRESSION_DETAIL[ex2]) + '.');
    add('body', T.BODY_LINE);
    var values = paramValues(identityParams(look.params)).filter(function (p) { return p[0] !== 'apparent age'; });
    if (values.length && T.LOOK_LINES) add('look', T.LOOK_LINES.identity + '\n' + values.map(function (p) { return p[0] + ': ' + p[1]; }).join('\n') +
      (values.some(function (p) { return p[0] === 'body measurements (B/W/H)'; }) ? '\n' + T.LOOK_LINES.measurement : ''));
    T.RULES.forEach(function (r) { add('rules', fill(r, m)); });
    lines.card = c; lines.m = m; lines.temper = WR;
    return lines;
  }
  function longText(D, S, key, world, opts) { var L = worldLines(D, S, key, world, opts); return L ? L.map(function (x) { return x[1]; }).join('\n') : ''; }

  /* ── 짧은 판(삼국지 · 원소에서) — 줄 꼴 긴 지시문에서 설계 칸만 뽑는다 ── */
  function worldShortOn(S, styleKey) { var row = styleVer(S, styleKey) || {}; return row.worldShort === false || row.format === 'structured' ? false : !!(row.worldShort || (S && S.worldShort)); }
  function chosenLine(look) {
    var values = paramValues(identityParams((normLook(look) || {}).params)).filter(function (p) { return p[0] !== 'apparent age'; });
    if (!values.length) return '';
    return 'Chosen look (overrides the automatic look): ' + values.map(function (p) { return p[0] + ': ' + p[1]; }).join('; ') + '.' +
      (values.some(function (p) { return p[0] === 'body measurements (B/W/H)'; }) && T.LOOK_LINES ? ' ' + T.LOOK_LINES.measurement : '');
  }
  function longParts(D, S, key, world, opts) {
    var WL = worldLines(D, S, key, world, opts), L = (WL ? WL.map(function (x) { return x[1]; }).join('\n') : '').split('\n');   /* longText 와 같은 글 — 줄 묶음은 기질 자세(temper)도 같이 */
    var P = {};
    P.line = function (h) { var l = L.filter(function (x) { return x.indexOf(h) === 0; })[0]; return l ? trim(l.slice(h.length)) : ''; };
    P.lineRe = function (re) { var l = L.filter(function (x) { return re.test(x); })[0]; return l ? trim(l.replace(re, '')) : ''; };
    P.all = L; P.temper = (WL && WL.temper) || null;   /* 기질 세계컷 자세(worldTemper) */
    var face = P.line('FACE —'), fi = face.indexOf('first impression — '), fe = face.indexOf('. Whatever');
    P.face = noDot(fi >= 0 ? face.slice(fi + 19, fe > 0 ? fe : undefined) : face);
    P.eyes = L.indexOf(T.EYES_OPEN) >= 0 ? T.EYES_OPEN : '';
    P.motif = P.lineRe(/^CITY MOTIF of [^:]+:\s*/);
    P.marks = P.line(T.MARKS_HEAD.trim());
    P.prop = P.line('PROP:');
    P.world = P.lineRe(/^WORLD \([^)]*\):\s*/);
    P.sil = P.lineRe(/^OUTFIT SILHOUETTE:\s*/);
    P.detail = P.line(T.DETAIL_HEAD.toUpperCase().trim());
    P.idea = P.line(T.IDEA_HEAD.toUpperCase().trim());
    P.scene = P.line(T.SCENE_HEAD.trim());
    P.ex = L.filter(function (x) { return /^EXPOSURE \(/.test(x); })[0] || '';
    return P;
  }
  function first(x) { var i = x.indexOf('. '); return i > 0 ? x.slice(0, i + 1) : x; }
  /* 「… Palette: x.」 → { text, palette } */
  function pal(x) { var m = x.match(/\s*Palette: ([^.]+)\.?$/); return m ? { text: trim(x.slice(0, m.index)), palette: trim(m[1]) } : { text: x, palette: '' }; }
  /* 세계 줄 → 세계 글 · 의상 · 빛 · 머리 */
  function splitWorld(wl) {
    var ci = wl.search(/\sCOSTUME \(/), out = { desc: ci >= 0 ? trim(wl.slice(0, ci)) : wl, costume: '', light: '', hair: '' };
    (ci >= 0 ? wl.slice(ci) : '').split(/\s(?=(?:LIGHT|HAIR): )/).forEach(function (seg) {
      seg = trim(seg);
      if (/^LIGHT: /.test(seg)) out.light = seg.slice(7); else if (/^HAIR: /.test(seg)) out.hair = seg.slice(6); else if (seg) out.costume = seg.replace(/^COSTUME \([^)]*\):\s*/, '');
    });
    return out;
  }
  /* 화풍 판 몫 얼굴 비율(삼국지에서 옮긴 kr_drawn_rim_dewy 의 worldFace, 2026-11-20) — 있으면 「Face proportions:」 줄을 그 글로. 판의 worldStyleAfter(피부 마감)는 얼굴 줄 바로 뒤 */
  function faceLine(row, fallback) { return trim(row.worldFace) ? 'Face proportions: ' + trim(row.worldFace) : fallback; }
  function buildWorldShort(D, S, key, world, opts) {
    var WS = T.WORLD_SHORT, X = longParts(D, S, key, world, opts), shot = normShot(D, key, world, opts.shot), po = byKey(T.WORLD_POSES, shot.pose), row = styleVer(S, opts.style) || {};
    var out = [
      fill(WS.head, { concept: X.line('CONCEPT:'), people: card(D, key).people }) + (X.line('AGE:') ? ' Age: ' + first(X.line('AGE:')) : ''),
      'Style: ' + shortStyle(S, opts.style),
      WS.beauty || '',
      'Her: ' + [X.face, X.line('SILHOUETTE:')].filter(Boolean).join('. '), X.eyes,
      trim(row.worldStyleAfter),
      chosenLine(opts.look),
      faceLine(row, WS.face || ''),
      X.motif ? 'Her city, worn on her: ' + X.motif : '',
      X.marks ? 'Her world, carried on her: ' + X.marks : '',
      X.world ? 'World and costume: ' + X.world : '',
      X.sil ? 'Outfit silhouette: ' + X.sil : '',
      X.detail ? T.DETAIL_HEAD + X.detail : '',
      X.idea ? T.IDEA_HEAD + X.idea : '',
      X.ex ? X.ex.replace(/Chest and pelvis covered/g, 'Intimate areas covered') : '',
      X.prop ? 'Prop: ' + X.prop : '',
      'Pose: ' + noDot(po ? po.en : X.temper ? X.temper.pose : WS.pose) + '.' + (X.line('EXPRESSION:') ? ' Expression: ' + first(X.line('EXPRESSION:')) : ''),
      X.scene ? 'This card: ' + X.scene : ''];
    var tm = byKey(T.WORLD_TIMES, shot.time); if (tm) out.push(tm.en);
    var notes = opts.notes || {}; (T.NOTES || []).forEach(function (f) { var v = trim(notes[f.id]); if (v) out.push(f.head + v); });
    out.push(WS.composition, trim(row.worldLight) || WS.light, WS.end + (WS.guard[world] ? ' ' + WS.guard[world] : ''));
    return out.filter(Boolean).join('\n\n');
  }
  /* 칸 꼴 세계 그림(원소 2026-11-11 3단계 — 기본 화풍) — 짧은 판과 같은 글을 core 칸 틀(AtelierSpec.CORE_FRAME)의 다섯 칸에 나눠 싣는다.
     「No …」 금지는 5칸 Avoid 한 줄로 모인다 — 금지 낱말(설계표 banned_en 포함)이 지시문에 나와도 되는 곳은 그 줄뿐(tests/prompt-city.cjs (d)) */
  function worldSectionsOn(S, styleKey) {
    var row = styleVer(S, styleKey) || {};
    return worldShortOn(S, styleKey) && !!T.CORE_FRAME && row.worldSections !== false && !!(row.worldSections || (S && S.worldSections));
  }
  /* 「No a, b or c.」 · 「no a, no b」 → 금지 낱말 목록, 나머지 글은 그대로 */
  function splitNo(text) {
    var keep = [], avoid = [];
    trim(text).split(/\.\s+(?=[A-Z])/).forEach(function (sen) {
      var k = [], cap = false;
      sen.replace(/\.$/, '').split(/;\s*/).forEach(function (p) {
        if (!/^no\s/i.test(p)) { k.push(p); return; }
        p.replace(/^no\s+/i, '').split(/,\s*(?:no\s+)?|\s+or\s+(?:no\s+)?/i).map(trim).filter(Boolean).forEach(function (x) {
          if (/\bunless\b/.test(x)) { if (!k.length) cap = true; k.push('no ' + x); } else avoid.push(x);
        });
      });
      if (k.length) keep.push((cap ? k.join('; ').replace(/^./, function (c) { return c.toUpperCase(); }) : k.join('; ')) + '.');
    });
    return { text: keep.join(' '), avoid: avoid };
  }
  function buildWorldSections(D, S, key, world, opts) {
    var WS = T.WORLD_SHORT, CF = T.CORE_FRAME, X = longParts(D, S, key, world, opts), wr = worldRow(world) || {};
    var shot = normShot(D, key, world, opts.shot), po = byKey(T.WORLD_POSES, shot.pose), tm = byKey(T.WORLD_TIMES, shot.time), row = styleVer(S, opts.style) || {};
    var ex = X.ex.replace(/^EXPOSURE/, 'Exposure').replace(/Chest and pelvis covered/g, 'Intimate areas covered').replace(/the costume WORLD describes/g, 'the costume above');
    var mo = pal(X.motif), wd = splitWorld(X.world);
    var st = splitNo(shortStyle(S, opts.style)), co = splitNo(wd.costume), rules = splitNo(T.RULES[0]);
    var hair = wd.hair.replace('as SILHOUETTE says', 'as described above').replace('unless SILHOUETTE says an updo', 'unless the hair above is an updo');
    var wlight = tm ? wd.light.replace('unless TIME & WEATHER says otherwise', 'unless the time and weather above say otherwise') : wd.light.replace(/,?\s*unless TIME & WEATHER says otherwise/, '');
    var notes = opts.notes || {}, expr = X.line('EXPRESSION:');
    var p1 = [CF.s1, st.text, WS.beauty || '', faceLine(row, (WS.face || '').replace('described above', 'described below'))];
    var p2 = [CF.s2, X.line('AGE:') ? 'Age: ' + first(X.line('AGE:')) : '', X.face ? 'Face — her own: ' + X.face + '.' : '', X.eyes, trim(row.worldStyleAfter), X.line('SILHOUETTE:') ? 'Body and hair: ' + X.line('SILHOUETTE:') : '',
      hair ? 'Hair: ' + hair : '', chosenLine(opts.look), expr ? 'Expression: ' + first(expr) : '', CF.anatomy];
    var p3 = [fill(CF.s3, { costume: 'COSTUME', genre: wr.en || world.toUpperCase() }), co.text ? 'Costume: ' + co.text : '', mo.text ? 'City motif: ' + mo.text : '',
      X.marks ? 'World marks on her: ' + X.marks : '', X.sil ? 'Silhouette: ' + X.sil.replace('where EXPOSURE allows', 'where the exposure below allows') : '',
      X.detail ? T.DETAIL_HEAD + X.detail : '',
      X.idea ? T.IDEA_HEAD + X.idea : '',
      mo.palette ? 'Colours: ' + mo.palette + '.' : '', X.prop ? 'Prop: ' + X.prop : '', ex];
    var p4 = [CF.s4, wd.desc ? 'World: ' + wd.desc : '', X.scene ? 'This card: ' + X.scene : ''];
    var secHead = function (x) { return x.replace(/^([A-Z][A-Z &]*):/, function (m, h) { return h.charAt(0) + h.slice(1).toLowerCase() + ':'; }); };
    (T.NOTES || []).forEach(function (f) { var v = trim(notes[f.id]); if (v) p4.push(secHead(f.head) + v); });
    p4.push('Pose: ' + noDot(po ? po.en : X.temper ? X.temper.pose : WS.pose) + '.', tm ? secHead(tm.en) : '', trim(row.worldLight) || (wlight ? 'Light: ' + wlight : WS.light), WS.composition);
    var avoid = st.avoid.concat(co.avoid, rules.avoid, row.avoid || [], bannedOf(D, card(D, key).city, world)).filter(function (x, i, a) { return a.indexOf(x) === i; });
    var p5 = [CF.s5, WS.end.replace('One figure only, natural hands with five fingers; ', 'One figure only; ') + (WS.guard[world] ? ' ' + WS.guard[world] : ''),
      avoid.length ? fill(CF.avoid, { list: avoid.join(', ') }) : ''];
    return [fill(WS.head, { concept: X.line('CONCEPT:'), people: card(D, key).people })].concat([p1, p2, p3, p4, p5].map(function (p) { return p.filter(Boolean).join('\n'); })).join('\n\n');
  }
  /* GPT 설계 실루엣 목록 — 그 세계 실루엣 전부(도시는 카드마다 실루엣 묶음이 없다) */
  function silPool(c, world) { return ((T.SILHOUETTES || {})[world] || []).slice(); }
  /* ══ 칸 채우기 세계컷 GPT 설계(삼국지 공방 2026-11-18 · 11-19 를 옮김 — 사용자 2026-11-20 「칸 채우기로 옮겨줘」) ══
     우리 설계 지시문(build)에서 헤어스타일 · 체형 글 자리를 칸으로 비우고, Face 줄을 얼굴 여덟 칸으로, 실루엣 칸 · 디자인 아이디어 줄 · 서는 법 · 배경 줄을 더한다.
     표정 줄은 맡은 쪽이 고쳐도 되고, 나머지 줄은 글자 그대로. 도시는 카드마다 실루엣 설계값이 없어(silOf) 실루엣 칸은 Costume 줄 뒤에 새 줄로, 목록은 그 세계 실루엣 전부 */
  var FILL_HAIR = '[HAIRSTYLE: …]', FILL_HCOL = '[HAIR COLOUR: …]', FILL_SIL = '[COSTUME SILHOUETTE: …]', FILL_DETAIL = '[COSTUME DETAILS: …]', FILL_BODY = '[BUILD: …]', FILL_IDEA = 'Design idea: …', FILL_STANCE = 'Stance and hands: …', FILL_SET = 'Setting detail: …';
  var FILL_FREE = /^(Face —[^:]*:|FACE —[^:]*:|Face:|FACE:|Expression:|EXPRESSION:)/;
  /* 얼굴 칸 열하나(2026-11-29 B8 — 광대 · 눈 간격 · 눈매 디테일을 더함, core v9). 칸마다 규칙(FACE_RULE): 'must' = 우리 두 안(1안 · 2안)과 다르고 두 설계도 서로 다름,
     'keep' = 피부 · 눈 색 — 목록에서 고르거나 우리 것 그대로(B9), 'v9' = 우리 두 안과 다르게(목록에 「보통」 한 줄이 늘 있다 — 우리 안이 비었어도 된다, 2026-12-28 원소 공방과 같게), 두 설계는 같아도 된다 */
  var FACE_SLOTS = [['impression', 'IMPRESSION'], ['skin_tone', 'SKIN TONE'], ['face_shape', 'FACE SHAPE'], ['cheeks', 'CHEEKS'], ['eyes', 'EYE SHAPE'], ['eye_spacing', 'EYE SPACING'], ['eye_detail', 'EYE DETAIL'], ['eye_color', 'EYE COLOUR'], ['brows', 'BROWS'], ['nose', 'NOSE'], ['lips', 'LIPS']];
  var FACE_RULE = { skin_tone: 'keep', eye_color: 'keep', cheeks: 'v9', eye_spacing: 'v9', eye_detail: 'v9' }, FACE_NEAR = 4;   /* 우리 어느 안 · 다른 설계와 얼굴 칸 넷 이상 같으면 걸림(B6) */
  /* 눈 색(2026-12-02 사용자 「4개공방 눈 색에 노란색이 왜 이렇게 많은거 같아?」) — GPT 목록에서 노란 계열 다섯을 빼고(호박 · 금 · 헤이즐만 남김) 갈색 다섯(core v13)을 맨 앞에 */
  var EYE_FIRST = ['dark_brown', 'chestnut_brown', 'black_brown', 'soft_brown', 'grey_brown'];
  var FACE_NO = { lips: ['wide_smile'], face_shape: ['baby_face'], eye_color: ['honey', 'rust_amber', 'sodium_yellow', 'pale_citrine', 'chartreuse'] },   /* 아기 얼굴형은 이 공방 목록에서 뺀다(2026-12-01 사용자 「아기얼굴형은 도시랑 삼국지에선 빼자. 화풍이 반실사쪽인데 너무 이상하게 나온다.」 — core 어휘엔 남음, 설계 도구 NO_FACE) */
      FACE_LINE = /^(Face —[^:]*:|FACE —[^:]*:|Face:|FACE:)/;
  var faceTok = function (lab) { return '[' + lab + ': …]'; };
  function faceTab(k) { var FD = T.FACE_DESIGN || {}; return (k === 'impression' || k === 'skin_tone' || FACE_RULE[k] === 'v9') ? (FD[k] || {}) : ((T.VOCAB_EN || {})[k] || {}); }
  /* 설계 값 → 그 칸의 글(v9 칸이 비었으면 「보통」 글) */
  function slotText(k, v) { var tab = faceTab(k); if (FACE_RULE[k] === 'v9' && !v) return noDot((((T.WORLD_FREE || {}).fill || {}).neutral || {})[k] || ''); return v && typeof tab[v] === 'string' ? noDot(tab[v]) : ''; }
  /* 우리 설계 — 이 세계의 두 안(B6 목록에서 뺄 것) */
  function oursFaces(c, world) { return bothOf(c, world).map(function (b) { return ((b || {}).look || {}).face || {}; }); }
  function faceOpts(c, world) {
    var f = (lookOf(c, world) || {}).face || {}, both = oursFaces(c, world), out = {};
    FACE_SLOTS.forEach(function (sl) {
      var k = sl[0], tab = faceTab(k), rule = FACE_RULE[k] || 'must', seen = {};
      var ours = both.map(function (x) { return slotText(k, x[k]); }).filter(function (x, i, a) { return x && a.indexOf(x) === i; });
      var keys = Object.keys(tab).filter(function (x) { return typeof tab[x] === 'string' && tab[x] && (FACE_NO[k] || []).indexOf(x) < 0; });
      if (k === 'eye_color') keys = EYE_FIRST.filter(function (x) { return keys.indexOf(x) >= 0; }).concat(keys.filter(function (x) { return EYE_FIRST.indexOf(x) < 0; }));
      var list = keys.map(function (x) { return noDot(tab[x]); }).concat(rule === 'v9' ? [slotText(k, '')] : []).filter(function (x) { if (!x || (ours.indexOf(x) >= 0 && !(rule === 'v9' && x === slotText(k, ''))) || seen[x]) return false; seen[x] = 1; return true; });
      out[k] = { label: sl[1], rule: rule, ours: ours, mine: slotText(k, f[k]), list: list };
    });
    return out;
  }
  var SLOTS = {};
  function slotTable() { if (!SLOTS[FILL_HAIR]) { SLOTS[FILL_HAIR] = 'hair'; SLOTS[FILL_HCOL] = 'hcol'; SLOTS[FILL_SIL] = 'sil'; SLOTS[FILL_DETAIL] = 'detail'; SLOTS[FILL_BODY] = 'body'; FACE_SLOTS.forEach(function (sl) { SLOTS[faceTok(sl[1])] = 'face_' + sl[0]; }); } return SLOTS; }
  var escRe = function (x) { return x.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); };
  function slotSplit() { return new RegExp('(' + Object.keys(slotTable()).map(escRe).join('|') + ')'); }
  function hasSlot(tl) { return slotSplit().test(tl); }
  function slotRe(tl, keys) { var ST = slotTable(); return new RegExp('^' + tl.split(slotSplit()).map(function (x) { if (ST[x]) { keys.push(ST[x]); return '(.+?)'; } return escRe(x); }).join('') + '$'); }
  function fillOpts(c, world, exposure) {
    exposure = exposure || T.EXPOSURE_DEFAULT || 'bold';
    var dOurs = []; bothOf(c, world).forEach(function (b) { ((b && b.outfit_detail) || []).forEach(function (k) { dOurs.push(k); }); });
    var h = (lookOf(c, world) || {}).silhouette || {}, both = bothOf(c, world), sh = both.map(function (b) { return ((b || {}).look || {}).silhouette || {}; });
    var oursOf = function (f) { return sh.map(function (x) { return x[f]; }).filter(Boolean); }, sils = both.map(function (b) { return b && b.sil; }).filter(Boolean);
    /* 다른 설계 목록 — 우리 두 안(1안 · 2안)의 것을 다 뺀다(B6). 글이 같은 것도 뺀다 */
    var others = function (axis, f) { var mine = oursOf(f), mineEn = mine.map(function (k) { return noDot(en(axis, k)); }); return Object.keys((T.VOCAB_EN || {})[axis] || {}).filter(function (k) { return mine.indexOf(k) < 0; }).map(function (k) { return noDot(en(axis, k)); }).filter(function (x, i, a) { return x && mineEn.indexOf(x) < 0 && a.indexOf(x) === i; }); };
    var cur = silOf(c, world, {});
    return { hair: h.hair ? en('hair', h.hair) : '', bangs: h.bangs ? (((T.FACE_DESIGN || {}).bangs || {})[h.bangs] || '') : '', hairFull: h.hair ? hairPhrase(h, {}) : '', hairs: oursOf('hair').map(function (k) { return en('hair', k); }), hairKeys: oursOf('hair'),
      sil: cur ? noDot(cur.en) : '', sils: sils, list: silPool(c, world).filter(function (x) { return sils.indexOf(x.key) < 0; }).map(function (x) { return noDot(x.en); }),
      /* 머리색 · 체형도 우리와 다르게(2026-11-20 사용자 「gpt 설계 세계컷에 머리색이랑 눈색, 체형을 우리 설계랑 다 다르게 해줘」 → 「도시 공방에만」, 2026-11-29 B7 · B9 — 2안도 뺀다) */
      body: h.body ? en('body', h.body) : '', bodiesOurs: oursOf('body').map(function (k) { return en('body', k); }), bodies: others('body', 'body'),
      hcol: h.hair_color ? en('hair_color', h.hair_color) : '', hcolsOurs: oursOf('hair_color').map(function (k) { return noDot(en('hair_color', k)); }), hcols: others('hair_color', 'hair_color'),
      /* 의상 디테일(2026-11-29) — 우리 두 안의 디테일을 뺀 그 세계 목록(부위마다), 노출이 bold 가 아니면 살을 더 드러내는 것도 뺀다 */
      details: ((T.OUTFIT_DETAILS || {})[world] || []).filter(function (r) { return dOurs.indexOf(r.key) < 0 && detailOk(r, '', exposure); }) };
  }
  /* 우리 설계 전부 — 그 카드 모든 세계의 1안 · 2안(B6 — 헤어스타일이 겹치지 않고 얼굴 칸 넷 이상 같지 않게) */
  function oursAll(c) { var out = []; Object.keys((c && c.city.worlds) || {}).forEach(function (w) { bothOf(c, w).forEach(function (b, i) { var lk = (b || {}).look || {}; out.push({ world: w, n: i + 1, face: lk.face || {}, hair: ((lk.silhouette || {}).hair) ? en('hair', lk.silhouette.hair) : '' }); }); }); return out; }
  function worldFillTemplate(D, S, key, world, opts) {
    var c = card(D, key, variantOpt(opts)); if (!c || !worldOf(c, world)) return '';
    var o = fillOpts(c, world), t = build(D, S, key, world, Object.assign({}, opts, { shot: {}, notes: {} })), low = t.toLowerCase();
    for (var bi = o.body ? t.indexOf(o.body) : -1; bi >= 0; bi = t.indexOf(o.body, bi + 1)) if (bi === 0 || !/[A-Za-z-]/.test(t[bi - 1])) { t = t.slice(0, bi) + FILL_BODY + t.slice(bi + o.body.length); low = t.toLowerCase(); break; }   /* 우리 체형 글 → [BUILD: …] */
    var hci = o.hcol ? t.indexOf(o.hcol) : -1;   /* 우리 머리색 글 → [HAIR COLOUR: …] */
    if (hci >= 0) { t = t.slice(0, hci) + FILL_HCOL + t.slice(hci + o.hcol.length); low = t.toLowerCase(); }
    var i = o.hair ? low.indexOf(o.hair.toLowerCase()) : -1;
    if (i >= 0) { var end = i + o.hair.length; if (o.hairFull && t.substr(i, o.hairFull.length) === o.hairFull) end = i + o.hairFull.length; else if (o.bangs) { var j = t.indexOf(o.bangs, end); if (j >= 0 && j - end <= 12) end = j + o.bangs.length; } t = t.slice(0, i) + FILL_HAIR + t.slice(end); }
    var L = t.split('\n');
    /* 우리 디자인 아이디어 줄(2026-12-10)은 빼고 그 자리(실루엣 줄 뒤)에 칸 줄을 둔다 — GPT 설계는 제 아이디어를 쓴다 */
    L = L.filter(function (x) { return !(x.indexOf(T.IDEA_HEAD) === 0 || x.indexOf(T.IDEA_HEAD.toUpperCase()) === 0); });
    var ffi = L.findIndex(function (x) { return FACE_LINE.test(x); });   /* Face 줄 → 얼굴 칸 열하나(2026-11-29 — 광대 · 눈 간격 · 눈매 디테일) */
    if (ffi >= 0) L[ffi] = L[ffi].match(FACE_LINE)[1] + ' ' + FACE_SLOTS.map(function (sl) { return faceTok(sl[1]); }).join('; ') + '.';
    else L.splice(1, 0, 'Face: ' + FACE_SLOTS.map(function (sl) { return faceTok(sl[1]); }).join('; ') + '.');
    if (i < 0) { var fi = L.findIndex(function (x) { return FILL_FREE.test(x); }); L.splice(fi >= 0 ? fi + 1 : 1, 0, 'Hairstyle: ' + FILL_HAIR + '.'); }
    var oi = o.sil ? L.findIndex(function (x) { return x.indexOf(o.sil) >= 0; }) : -1;   /* 우리 실루엣 글이 있으면 그 자리를 칸으로(2026-11-20) */
    if (oi >= 0) { L[oi] = L[oi].replace(o.sil, FILL_SIL); L.splice(oi + 1, 0, FILL_IDEA); }
    else { var ci = L.findIndex(function (x) { return /^(Costume:|COSTUME:)/.test(x); });
      L.splice(ci >= 0 ? ci + 1 : L.length, 0, 'Costume silhouette: ' + FILL_SIL + '.', FILL_IDEA); }
    /* 의상 디테일 칸(2026-11-29) — 우리 디테일 줄이 있으면 그 글을, 없으면 Design idea 줄 뒤에 새 줄로 */
    var dli = L.findIndex(function (x) { return x.indexOf(T.DETAIL_HEAD) === 0 || x.indexOf(T.DETAIL_HEAD.toUpperCase()) === 0; });
    if (dli >= 0) L[dli] = L[dli].slice(0, T.DETAIL_HEAD.length) + FILL_DETAIL + '.';
    else L.splice(L.indexOf(FILL_IDEA) + 1, 0, T.DETAIL_HEAD + FILL_DETAIL + '.');
    var pi = L.findIndex(function (x) { return /^(Pose:|POSE:)/.test(x); });
    L.splice(pi >= 0 ? pi + 1 : L.length, 0, FILL_STANCE, FILL_SET);
    return L.join('\n');
  }
  /* 채운 글이 틀을 지켰나 — 틀린 것 목록(빈 목록이면 통과). other — 다른 GPT 설계 글(둘이 헤어스타일 · 실루엣 · 얼굴 칸마다 달라야 한다). 검사 말은 낱말 표 WORLD_FREE.msg */
  var FM = function (k) { return ((T.WORLD_FREE || {}).msg || {})[k] || k; };
  function worldFillErrors(D, S, key, world, filled, opts, other) {
    opts = opts || {};
    var c = card(D, key, variantOpt(opts)); if (!c) return [FM('no_card')];
    var o = fillOpts(c, world, normLook(opts.look).exposure), errs = [], got = {};
    var T0 = worldFillTemplate(D, S, key, world, opts).split('\n').map(trim).filter(Boolean);
    var F = String(filled || '').split('\n').map(trim).filter(Boolean);
    if (!F.length || !/^SUMMARY:\s*\S/.test(F[0])) errs.push(FM('no_summary')); else F = F.slice(1);
    var j = 0;
    for (var i = 0; i < T0.length; i++) {
      var tl = T0[i], fl = F[j];
      if (tl === FILL_STANCE || tl === FILL_SET) { var pre = tl.split(':')[0] + ':'; if (fl && fl.indexOf(pre) === 0) { if (/…/.test(fl)) errs.push(pre + FM('slot_empty')); j++; } continue; }
      if (fl == null) { errs.push(FM('line_missing') + tl.slice(0, 60)); continue; }
      if (tl === FILL_IDEA) { if (!/^Design idea:\s*\S/.test(fl) || /…/.test(fl)) errs.push(FM('idea_empty')); else got.idea = fl; j++; continue; }
      if (hasSlot(tl)) {
        var keys = [], m = slotRe(tl, keys).exec(fl);
        if (!m) errs.push(FM('outside_changed') + tl.slice(0, 60)); else keys.forEach(function (k, n) { got[k] = trim(m[n + 1]); });
        j++; continue;
      }
      var fm = FILL_FREE.exec(tl);
      if (fm) { if (fl.indexOf(fm[1]) !== 0) errs.push(FM('line_head') + tl.slice(0, 40)); j++; continue; }
      if (fl !== tl) errs.push(FM('line_changed') + tl.slice(0, 60)); j++;
    }
    if (j < F.length) errs.push(FM('line_added') + F[j].slice(0, 60));
    /* 헤어스타일 — 그 카드 우리 설계(모든 세계 1안 · 2안) 어느 것과도 같지 않다(B6) */
    var all = oursAll(c);
    if (got.hair != null) { var gh = got.hair.toLowerCase(), same = all.map(function (x) { return x.hair; }).filter(function (x) { return x && gh.indexOf(x.toLowerCase()) >= 0; })[0]; if (/…/.test(gh) || !gh) errs.push(FM('hair_empty')); else if (same) errs.push(FM('hair_same') + same + ')'); }
    if (got.body != null && o.bodies.indexOf(trim(got.body)) < 0) errs.push(FM('body_off') + got.body.slice(0, 60));
    if (got.hcol != null) { if (!trim(got.hcol) || /…/.test(got.hcol)) errs.push(FM('hcol_empty')); else if (o.hcols.indexOf(noDot(got.hcol)) < 0) errs.push(FM('hcol_off') + got.hcol.slice(0, 60)); }
    if (got.sil != null && o.list.indexOf(noDot(got.sil)) < 0) errs.push(FM('sil_off') + got.sil.slice(0, 60));
    var gotSil = got.sil != null ? silPool(c, world).filter(function (x) { return noDot(x.en) === noDot(got.sil); })[0] : null, dRows = got.detail != null ? detailPicks(o, got.detail) : null;
    if (dRows) {   /* 의상 디테일 — 목록에서 둘, 부위가 다르고, 고른 실루엣과 부딪치지 않는다(2026-11-29) */
      if (dRows.length !== 2) errs.push(FM('detail_empty'));
      dRows.forEach(function (r, n) { if (!r.row) errs.push(FM('detail_off') + r.text.slice(0, 60)); else if (gotSil && !detailOk(r.row, gotSil.key, 'bold')) errs.push(FM('detail_clash') + r.text.slice(0, 60)); });
      if (dRows.length === 2 && dRows[0].row && dRows[1].row && dRows[0].row.part === dRows[1].row.part) errs.push(FM('detail_part') + dRows[0].row.part);
    }
    var fo = faceOpts(c, world);
    FACE_SLOTS.forEach(function (sl) { var v = got['face_' + sl[0]], fs = fo[sl[0]]; if (v == null) return;
      if (!trim(v) || /…/.test(v)) errs.push(sl[1] + FM('slot_empty')); else if (fs.list.indexOf(noDot(v)) < 0 && !(fs.rule === 'keep' && fs.ours.indexOf(noDot(v)) >= 0)) errs.push(FM('face_off') + sl[1] + ': ' + v.slice(0, 50)); });
    /* 얼굴 칸 넷 이상이 우리 어느 안과 같으면 걸림(B6 — 모든 세계 1안 · 2안) */
    var gotFace = function (g) { var o2 = {}; FACE_SLOTS.forEach(function (sl) { var v = g['face_' + sl[0]]; if (v != null && trim(v)) o2[sl[0]] = noDot(v); }); return o2; }, gf = gotFace(got);
    var shared = function (a, b) { return FACE_SLOTS.filter(function (sl) { return a[sl[0]] && a[sl[0]] === b[sl[0]] && !(FACE_RULE[sl[0]] === 'v9' && a[sl[0]] === slotText(sl[0], '')); }).map(function (sl) { return sl[1]; }); };   /* v9 칸의 「보통」 은 같은 칸으로 안 센다 */
    all.forEach(function (x) { var t = {}; FACE_SLOTS.forEach(function (sl) { t[sl[0]] = slotText(sl[0], x.face[sl[0]]); }); var sh = shared(gf, t); if (sh.length >= FACE_NEAR) errs.push(fill(FM('near_ours'), { world: x.world, n: x.n }) + sh.join(' · ')); });
    if (other) { var e2 = worldFillPicks(D, S, key, world, other, opts); if (got.hair && e2.hair && got.hair.toLowerCase() === e2.hair.toLowerCase()) errs.push(FM('two_hair')); if (got.sil && e2.sil && noDot(got.sil) === noDot(e2.sil)) errs.push(FM('two_sil'));
      if (got.detail && e2.detail && detailSet(got.detail) === detailSet(e2.detail)) errs.push(FM('two_detail'));
      if (got.hcol && e2.hcol && noDot(got.hcol) === noDot(e2.hcol)) errs.push(FM('two_hcol')); if (got.body && e2.body && trim(got.body) === trim(e2.body)) errs.push(FM('two_body'));
      FACE_SLOTS.forEach(function (sl) { var a = got['face_' + sl[0]], b = e2['face_' + sl[0]]; if (!FACE_RULE[sl[0]] && a && b && noDot(a) === noDot(b)) errs.push(FM('two_face') + sl[1]); });
      var s2 = shared(gf, gotFace(e2)); if (s2.length >= FACE_NEAR) errs.push(FM('two_near') + s2.join(' · ')); }
    return errs;
  }
  /* 의상 디테일 칸 글 → [{ text, row }](목록에 없으면 row 없음) · 견주기 열쇠(차례 없이) */
  function detailPicks(o, text) { var t = noDot(text); if (!t || /…/.test(t)) return []; return t.split(/\s*;\s*/).map(noDot).filter(Boolean).map(function (x) { return { text: x, row: o.details.filter(function (r) { return noDot(r.en) === x; })[0] || null }; }); }
  function detailSet(text) { return noDot(text).split(/\s*;\s*/).map(noDot).filter(Boolean).sort().join('|'); }
  /* 채운 글에서 칸 값 */
  function worldFillPicks(D, S, key, world, filled, opts) {
    var T0 = worldFillTemplate(D, S, key, world, opts || {}).split('\n').map(trim), F = String(filled || '').split('\n').map(trim), out = {};
    T0.forEach(function (tl) {
      if (!hasSlot(tl)) return;
      var keys = [], re = slotRe(tl, keys);
      F.forEach(function (fl) { var m = re.exec(fl); if (m) keys.forEach(function (k, n) { out[k] = trim(m[n + 1]); }); });
    });
    return out;
  }
  /* 설계 주문 = 칸 채우기 안내 + 우리 설계 지시문(칸 표시). 아이디어 영감은 그 도시 motif · 세계 표지 */
  /* 머리 갈래 둘(2026-11-26 — WORLD_FREE.fill.family, 네 공방 같은 꼴) — 카드 · 세계로 돌려 가며, 우리 설계 머리가 든 갈래는 뺀다. 설계 1 · 2 는 다른 갈래 */
  /* ours — 우리 설계 머리 열쇠(1안 · 2안 둘 다, 2026-11-29: 2안의 갈래도 GPT 설계가 안 쓴다) */
  function hairFamilyPair(ours, seed) {
    var F = T.WORLD_FREE.hairFamilies || [], n = F.length; if (n < 3) return null;
    var h = 0; for (var q = 0; q < String(seed).length; q++) h = (h * 31 + String(seed).charCodeAt(q)) % 100003;
    ours = [].concat(ours || []);
    var skip = F.map(function (f) { return ours.some(function (k) { return f.keys.indexOf(k) >= 0; }); }), out = [];
    for (var k = 0; k < n && out.length < 2; k++) { var j = (h + k * 3) % n; if (!skip[j] && out.indexOf(j) < 0) out.push(j); }   /* 3 칸씩 건너 — 이웃 카드와 겹침을 줄인다(8 과 서로소) */
    return out.length === 2 ? [F[out[0]], F[out[1]]] : null;
  }
  /* GPT 설계 몫(2026-12-28, tools/gpt-deal.cjs)이 읽는 목록 — 칸마다 고를 수 있는 글(우리 두 안 것은 이미 빠졌다) · 우리 설계 전부 */
  function worldFillLists(D, key, world) {
    var c = card(D, key, 1); if (!c || !worldOf(c, world)) return null;
    var o = fillOpts(c, world), fo = faceOpts(c, world), face = {}, plain = {};
    FACE_SLOTS.forEach(function (sl) { face[sl[0]] = fo[sl[0]].list; if (FACE_RULE[sl[0]] === 'v9') plain[sl[0]] = slotText(sl[0], ''); });
    return { slots: FACE_SLOTS, face: face, plain: plain, bodies: o.bodies, hcols: o.hcols, sils: silPool(c, world).filter(function (x) { return o.sils.indexOf(x.key) < 0; }).map(function (x) { return { key: x.key, en: noDot(x.en) }; }),
      details: o.details.map(function (r) { return { part: r.part, en: noDot(r.en), not: r.not_with || [] }; }),
      ours: oursAll(c).map(function (x) { var t = {}; FACE_SLOTS.forEach(function (sl) { t[sl[0]] = slotText(sl[0], x.face[sl[0]]); }); return { world: x.world, hair: x.hair, face: t }; }) };
  }
  function buildWorldFree(D, S, key, world, opts) {
    opts = opts || {};
    var FL = T.WORLD_FREE.fill, c = card(D, key, variantOpt(opts)); needWorld(world); if (!c || !worldOf(c, world)) return '';
    var o = fillOpts(c, world, normLook(opts.look).exposure), tpl = worldFillTemplate(D, S, key, world, opts), fo = faceOpts(c, world);
    var X = longParts(D, S, key, world, Object.assign({}, opts, { shot: {}, notes: {} })), mo = pal(X.motif), traits = [mo.text, X.marks].filter(Boolean).join(' ');
    var num = function (a) { return a.map(function (x, i) { return (i + 1) + ') ' + x; }).join('; '); }, both = function (a) { return a.filter(Boolean).join(' / '); };
    var hairOurs = bothOf(c, world).map(function (b) { var hb = hairBits((((b || {}).look || {}).silhouette) || {}); return [hb.hair + (hb.hair && hb.length ? ', ' + hb.length : ''), hb.bangs + (hb.parting ? ' and ' + hb.parting : '')].filter(Boolean).join(', '); });
    if (opts.dealt) return [fill(FL.head, { name_en: c.en }), opts.dealt, fill(FL.idea, { traits: noDot(traits) }), FL.free, opts.near && opts.near.length ? fill(FL.near, { near: num(opts.near) }) : '', FL.out, FL.sep, tpl].filter(Boolean).join('\n\n');   /* 안마다 받은 몫(2026-12-28) — 긴 목록 대신 몫의 글 */
    return [fill(FL.head, { name_en: c.en }), fill(FL.hair, { ours: both(hairOurs) || 'see the prompt' }), (function (hf) { return hf && FL.family ? fill(FL.family, { f1: hf[0].en, f2: hf[1].en }) : ''; })(hairFamilyPair(o.hairKeys, key + '|' + world)),
      o.hcol && tpl.indexOf(FILL_HCOL) >= 0 ? fill(FL.hcol, { ours: both(o.hcolsOurs), list: num(o.hcols) }) : '',
      o.body && tpl.indexOf(FILL_BODY) >= 0 ? fill(FL.body, { ours: both(o.bodiesOurs), list: num(o.bodies) }) : '',
      fill(FL.sil, { list: num(o.list) }),
      FL.detail && tpl.indexOf(FILL_DETAIL) >= 0 ? fill(FL.detail, { lists: (T.OUTFIT_PARTS || []).map(function (pt) { var l = o.details.filter(function (r) { return r.part === pt.key; }).map(function (r) { return noDot(r.en); }); return l.length ? pt.en + ' — ' + num(l) : ''; }).filter(Boolean).join(' | ') }) : '',
      fill(FL.face, { lists: FACE_SLOTS.filter(function (sl) { return fo[sl[0]].rule !== 'keep'; }).map(function (sl) { return sl[1] + ' — ' + num(fo[sl[0]].list); }).join(' | ') }),
      FL.keep ? fill(FL.keep, { lists: FACE_SLOTS.filter(function (sl) { return fo[sl[0]].rule === 'keep'; }).map(function (sl) { return sl[1] + ' (ours: ' + (fo[sl[0]].mine || both(fo[sl[0]].ours)) + ') — ' + num(fo[sl[0]].list); }).join(' | ') }) : '',
      fill(FL.idea, { traits: noDot(traits) }), FL.free, FL.two,
      opts.near && opts.near.length ? fill(FL.near, { near: num(opts.near) }) : '', FL.out, FL.sep, tpl].filter(Boolean).join('\n\n');
  }
  /* 세계컷 낱말 상한 1150(tests/prompt-sections.cjs). 기질은 기질 전에 상한 안이던 세계컷을 넘기지 않는다(2026-12-04 — 원소와 같게):
     넘으면 짧은 자세(표정 마디 뺌), 그래도 넘으면 기질 전 글 그대로. 기질 전에도 넘던 것은 통째 */
  var WORLD_CAP = 1150;
  function build(D, S, key, world, opts) {
    opts = opts || {};
    if (opts._tform !== undefined || opts.temper === false) return build0(D, S, key, world, opts);
    var wc = function (x) { return String(x).split(/\s+/).length; }, t = build0(D, S, key, world, Object.assign({}, opts, { _tform: 0 }));
    if (wc(t) < WORLD_CAP) return t;
    var was = build0(D, S, key, world, Object.assign({}, opts, { temper: false }));
    if (wc(was) >= WORLD_CAP || was === t) return t;
    t = build0(D, S, key, world, Object.assign({}, opts, { _tform: 1 }));
    return wc(t) < WORLD_CAP ? t : was;
  }
  function build0(D, S, key, world, opts) {
    opts = opts || {};
    needWorld(world);
    if (worldSectionsOn(S, opts.style)) return worldLines(D, S, key, world, opts) ? buildWorldSections(D, S, key, world, opts) : '';
    if (worldShortOn(S, opts.style)) return worldLines(D, S, key, world, opts) ? buildWorldShort(D, S, key, world, opts) : '';
    return longText(D, S, key, world, opts);
  }
  /* 칸 꼴 지시문 → sections. 칸 꼴이 아니면 head · body */
  function sectionsOf(text, S, styleKey) {
    var out = { style_undecided: !!(S && S.undecided) };
    if (!text) return out;
    var B = text.split('\n\n');
    if (worldSectionsOn(S, styleKey) && B.length === 6) {
      ['head', 's1', 's2', 's3', 's4', 's5'].forEach(function (k, i) { out[k] = B[i]; });
      out.negative = (B[5].split('\n').filter(function (l) { return /^Avoid: /.test(l); })[0] || '');
    } else { out.head = B[0]; out.body = B.slice(1).join('\n\n'); out.negative = ''; }
    return out;
  }
  /* 계획 Task 3 의 꼴 — { design, styles, city, world, style, kind, look, shot, notes } */
  function buildCity(o) {
    o = o || {};
    var D = o.design, S = o.styles, kind = o.kind || 'world';
    needWorld(o.world);
    var c = card(D, o.city); if (!c) throw new Error('unknown city: ' + o.city);
    if (!Object.keys(c.city.worlds || {}).length) return { text: '', sections: {}, missing: ['worlds'] };
    if (!worldOf(c, o.world)) return { text: '', sections: {}, missing: ['worlds.' + o.world] };
    if (kind === 'casual') {
      var cs = o.casual || {}, ct = buildCasual(D, S, o.city, cs.scene || {}, { world: o.world, style: o.style, tree: cs.tree, tree2: cs.tree2, life: cs.life, props: cs.props, n: cs.n });
      return { text: ct, sections: casualSections(ct, S) };
    }
    if (kind !== 'world') throw new Error('unknown kind: ' + kind);
    var style = o.style || (S && S['default']), text = build(D, S, o.city, o.world, { style: style, look: o.look, shot: o.shot, notes: o.notes });
    return { text: text, sections: sectionsOf(text, S, style) };
  }

  /* 올릴 파일 이름 — IMAGE_RULES.md 3절(도시 꼴은 Task 5). 일상컷도 세계를 탄다(그 세계 그림이 참고 그림) */
  function fileName(key, world, styleKey, casualN) {
    return casualN ? fill(T.FILES.casual, { card: key, world: world, style: styleKey, n: casualN }) : fill(T.FILES.world, { card: key, world: world, style: styleKey });
  }
  /* 기록 내보내기 — 그림 저장소 records/<도시>/<세계>.<화풍>-ui.json */
  function record(D, S, key, world, opts) {
    opts = opts || {};
    var styleKey = opts.style || (S && S['default']), c = card(D, key, variantOpt(opts));
    var r = { atelier: 'city', card: key, world: world, style: styleKey, styleVersion: styleVersion(S, styleKey), styleUndecided: !!(S && S.undecided),
      notes: opts.notes || {}, look: normLook(opts.look), design: c ? lookOf(c, world) : null, shot: normShot(D, key, world, opts.shot), file: fileName(key, world, styleKey), prompt: build(D, S, key, world, opts), date: new Date().toISOString().slice(0, 10) };
    /* 2안이 있는 사람은 어느 안으로 지었는지(2026-11-29) — 고른 그림을 올릴 때 generation.design(ours1 · ours2 · gpt1 · gpt2)과 같이 본다 */
    if (c && hasAlt(rawWorld(c, world))) r.variant = variantOf(D, key, world, opts);
    return r;
  }

  /* ══ 일상컷(트리 버전2) ══ 원소 꼴 그대로 — 도시 카드를 읽게만 했다(2026-11-19 Task 3). 장소 · 시대 · 소품 · 세계 금지 낱말은 Task 4(data/city-life.json · data/world-props.json).
     참고 그림은 그 도시의 세계 그림 하나(opts.world) — 일상컷은 세계를 타고 화풍은 그 그림을 따른다 */
  var SCENE_V2 = ['treeV', 'ostyle', 'era', 'place', 'ofam', 'item', 'posture', 'support', 'frame', 'body', 'head', 'camera', 'right', 'left', 'use', 'kind', 'legs', 'gaze', 'turn',
    'weather', 'time', 'moment', 'event', 'evkind', 'season', 'cityWeather', 'hair', 'own', 'placeText', 'ownProp', 'light', 'spot', 'depth', 'view', 'color', 'shade', 'denier', 'situ', 'ofree', 'sfree', 'gfree', 'gsitu', 'gnot', 'recent', 'often', 'cosplay', 'lifeMust', 'expr', 'preset', 'prop', 'outfit', 'ofeat', 'scene', 'custom', 'axes', 'aspect', 'unlocked', 'unlockedAuto', 'temper', 'reaction', 'poseBy', 'eventPose', 'wcol', 'wdet', 'vary', 'varyLoose', 'staging', 'placeParts'];   /* vary · varyLoose — 새 묶음 판 · staging — 방향형 컷(지시문이 손 · 다리 · 받침 줄 대신 MOMENT · STAGING) · placeParts — 장소 세부 조각(Place 줄이 이 글을 잇는다) — 2026-12-19 일상컷 반복 줄이기, 계획기가 적는다 */   /* shade — 여러 색 묶음의 구체 색(2026-12-07, 계획기 shadeize). temper · reaction — 기질(2026-12-03, 계획기 temperCuts 가 적는다 · 잠그지 않는다 · 트리 대조 C2.ORDER 밖) */
  /* ══ 생활 장면표 → 트리 장소(2026-11-19 Task 4) ══ 장면마다 트리 장소 <도시>_<장면> 을 더한 버전2 표 사본. 받침(장소 특징) · 묶음 · 표의 places 목록은 base 장소 것을 빌리고,
     땅(place_lands)은 그 도시 — 다른 도시 카드에는 안 뽑힌다(카드 land = 도시 열쇠). 같은 표 · 같은 생활 장면표면 같은 사본(메모) */
  var LIFE_MEMO = typeof WeakMap === 'function' ? new WeakMap() : null;
  function lifeKey(city, scene) { return city + '_' + scene; }
  function lifeTree(tree2, tree, life) {
    if (!tree2 || !life || !life.cities) return tree2;
    var hit = LIFE_MEMO && LIFE_MEMO.get(tree2);
    if (hit && hit.life === life && hit.tree === tree) return hit.t;
    var t = JSON.parse(JSON.stringify(tree2)), alias = {}, base = function (k) { return ((tree && tree.places) || []).concat(t.extra_places || []).filter(function (p) { return p.key === k; })[0]; };
    t.extra_places = t.extra_places || []; t.place_lands = t.place_lands || {};
    Object.keys(life.cities).forEach(function (ck) {
      ((life.cities[ck] || {}).scenes || []).forEach(function (s) {
        var b = base(s.base), k = lifeKey(ck, s.key);
        if (!b) throw new Error('city-life ' + k + ': base ' + s.base + ' is not a tree place');
        t.extra_places.push({ key: k, group: b.group, ko: s.ko, en: s.en, eras: ['now'], life: { city: ck, scene: s.key } });
        t.places[k] = (t.places[s.base] || []).slice();
        t.place_lands[k] = [ck];
        (alias[s.base] = alias[s.base] || []).push(k);
      });
    });
    (function walk(o) {
      if (Array.isArray(o)) { o.forEach(walk); return; }
      if (!o || typeof o !== 'object') return;
      Object.keys(o).forEach(function (k) {
        var v = o[k];
        if (k === 'places' && Array.isArray(v)) v.slice().forEach(function (x) { (alias[x] || []).forEach(function (a) { if (v.indexOf(a) < 0) v.push(a); }); });
        else walk(v);
      });
    })(Object.assign({}, t, { places: null, extra_places: null }));
    if (LIFE_MEMO) LIFE_MEMO.set(tree2, { life: life, tree: tree, t: t });
    return t;
  }
  /* 트리 장소 열쇠 → 생활 장면 줄(없으면 null) */
  function lifeScene(life, placeKey) {
    var cities = (life && life.cities) || {}, out = null;
    Object.keys(cities).forEach(function (ck) { ((cities[ck] || {}).scenes || []).forEach(function (s) { if (lifeKey(ck, s.key) === placeKey) out = Object.assign({ city: ck }, s); }); });
    return out;
  }
  /* 세계 소품 사전의 그 세계 낱말 */
  /* 일반 장소의 그 세계 글(트리 장소 worlds.<세계>.en — 2026-11-24 탈 것: 차 → 판타지 짐마차 · 스팀펑크 증기차 · 사이버펑크 호버카). 없으면 장소 글 그대로 */
  function placeEn(p, world) { var w = p && p.worlds && world && p.worlds[world]; return w && w.en ? w.en : (p ? p.en : ''); }
  /* 장소 세부 조각(2026-12-19 일상컷 반복 줄이기 5단계 — 신수 · 원소 공방에서 옮김, 사용자 「같은 옵션이 배정되더라도 장면이 다르게 구성되도록 생성룰을 개선」):
     같은 일반 장소가 뽑혀도 Place 줄이 늘 같은 한 문장이던 것을 필수(core) · 공간 구조(layout — 하나) · 선택 요소(details — 둘이나 셋)로. 표는 data/casual-variety.json place_parts(계획기만 읽는다) —
     계획기 partize 가 고른 조각을 장면 칸 placeParts 에 글 그대로 남기고, 여기서는 그 글을 「core, layout — d1, d2 and d3」 로 잇기만 한다(마침표 없이 — 일반 장소 Place 줄 꼴). 칸이 없는 옛 컷은 지금 문장 그대로 */
  function partsText(pp) {
    pp = pp || {};
    var d = [].concat(pp.details || []).map(trim).filter(Boolean), list = d.length > 1 ? d.slice(0, -1).join(', ') + ' and ' + d[d.length - 1] : d.join('');
    return trim(pp.core) + (trim(pp.layout) ? ', ' + trim(pp.layout) : '') + (list ? ' — ' + list : '');
  }
  function propWorld(props, key, world, own) { if (own && own[key]) return trim(own[key]); var p = ((props && props.props) || {})[key]; return p && p.worlds && p.worlds[world] ? trim(p.worlds[world].en) : ''; }
  function sceneV2(st) { var o = {}; SCENE_V2.forEach(function (k) { if (st && st[k] !== undefined) o[k] = st[k]; }); return o; }
  function quoted(v) { return trim(v).replace(/"/g, "'"); }
  /* 버전2 표정 — 표정 문장 속 시선 말을 뗀다(시선은 GAZE 줄 하나가 정한다) */
  var EXPR_GAZE = [[/,?\s*gaze slightly to the side/, ''], [/\bdirect (\w+) gaze\b/, '$1 eyes'], [/\bhard forward gaze\b/, 'hard eyes'],
    [/\bsoft distant gaze past the camera\b/, 'soft distant eyes'], [/\bsoft distant eyes looking just beside the camera at her own eye level\b/, 'soft distant eyes'], [/\bgaze softened and directed slightly upward or away\b/, 'softened eyes'],
    [/\bgaze direct and unwarm\b/, 'eyes unwarm'], [/ fixed on one point/, ''], [/ looking away/, ''], [/,?\s*eyes off camera/, ''], [/\bgaze angled down and away,\s*/, '']];
  function exprNoGaze(text) { return EXPR_GAZE.reduce(function (t, r) { return t.replace(r[0], r[1]); }, String(text || '')); }
  /* 트리가 보는 「카드」 — 땅 = 도시(생활 장면표의 장소는 그 도시 카드에만 — lifeTree 의 place_lands) · 세계.
     세계 그림의 손 물건(hold)은 일상컷에서 들지 않는다(2026-11-25 사용자 「카페에서 랜치라든가 … 삼국지나 포켓몬처럼 악세사리 형식으로」) — signature 를 비워
     트리가 「그 물건 들기」 소품 동작을 고르지 않게 하고, 그 물건은 SIGNATURE ACCESSORY 줄(holdAccessory)이 작은 장신구 · 곁의 물건으로만 싣는다.
     캐릭터만의 컷(90번)은 직업 도구(scene.ownProp)를 그 자리로 든다(공용 모듈 signatureHold). 생성기 · 계획기 · 묶음 모두 이 카드 */
  function casualCard(c, tree2, world) { return { key: c.key, signature: [], signature_hold: [], land: c.parent || c.key, world: world || '' }; }
  /* SIGNATURE ACCESSORY 줄 — 세계 그림의 손 물건을 본뜬 작은 장신구 또는 곁에 둔 물건. 물건 글은 hold 의 첫 마디(쉼표 · 줄표 앞),
     그 세계 금지 낱말(banned_en)이 들어 있으면 싣지 않는다 */
  function holdAccessory(D, c, world) {
    var h = noDot(String(holdOf(c, world) || '').split(/,\s|\s[—–-]\s/)[0]), ban = bannedOf(D, c.city, world);
    if (!h || ban.some(function (b) { return new RegExp('\\b' + escRe(b) + 's?\\b', 'i').test(h); })) return '';
    return fill(T.CASUAL.accessory, { hold: h });
  }
  function casualVars(c, world, opts) {
    var w = worldOf(c, world) || {}, life = (opts || {}).life, props = (opts || {}).props;
    return { city_en: c.cityEn, city_ko: c.cityKo, people: c.people, traits: '', palette: paletteText(c, w).text, hold: holdOf(c, world),
      world: world || '', worldEn: noDot(w.en), life: life || null, props: props || null, ownProps: ownVocab(c.city, world).props || null,
      clothes: trim((((props || {}).clothes || {})[world] || {}).en),
      times: (life && life.times) || [], seasons: ((life && life.seasons) || {})[c.parent || c.key] || [], weathers: ((life && life.weather) || {})[c.parent || c.key] || [] };
  }
  /* 그 장면의 Place · Around her 줄 — 생활 장면이면 그 세계 글 · 그 세계 소품 */
  function lifeLines(m, placeKey) {
    var s = lifeScene(m.life, placeKey), w = s && (s.worlds || {})[m.world];
    if (!w) return null;
    var things = (w.props || []).map(function (k) { return propWorld(m.props, k, m.world, m.ownProps); }).filter(Boolean);
    return { place: noDot(w.en), around: things.length ? fill(T.CASUAL.life.around, { props: things.join('; ') }) : '' };
  }
  /* 맨 끝 금지 단락 — 화풍 글의 「No …」 + 그 세계 banned_en(설계표). 없으면 '' */
  function casualAvoid(D, S, styleKey, world, cityRow) {
    var L = T.CASUAL.life, st = splitNo(shortStyle(S, styleKey)).avoid, ban = bannedOf(D, cityRow, world, true);   /* 일상컷은 casual_banned_en 도(2026-11-27) */
    var parts = [st.length ? st.join(', ') : '', ban.length ? fill(L.avoidWorld, { list: ban.join(', ') }).replace(/\.$/, '') : ''].filter(Boolean);
    return parts.length ? fill(L.avoid, { list: parts.join('. ') }) : '';
  }
  /* 일상컷 sections — head(첫 단락) · body · negative(맨 끝 Avoid 단락) */
  function casualSections(text, S) {
    var out = { style_undecided: !!(S && S.undecided) };
    if (!text) return out;
    var B = text.split('\n\n'), last = B[B.length - 1];
    out.negative = /^Avoid: /.test(last) ? last : '';
    out.head = B[0]; out.body = B.slice(1, out.negative ? -1 : undefined).join('\n\n');
    return out;
  }
  /* 시대 줄 — 표의 시대 열쇠로 틀을 고른다. 「나라 안」(nation) 은 참고 그림의 세계 글 */
  function casualEraLine(c, eraRow, m, world) {
    var CL = T.CASUAL, tpl = CL.era[eraRow.key];
    if (!tpl) return fill(CL.eraOther, { en: trim(eraRow.en) || eraRow.key });
    return fill(tpl, Object.assign({}, m, { world: m.worldEn || 'its own recognisable places', site: '' })) + (m.worldGuard ? '\n' + m.worldGuard : '');
  }
  /* 자유 설계 칸 — 장면 줄 대신 T.FREE_DESIGN 덩어리 */
  /* 자주 쓴 것 줄(2026-12-03) — 열쇠를 표 이름으로(표에 없는 열쇠는 버린다), 스물다섯 낱말이 넘으면 뒤 것부터 뺀다. 없으면 빈 글 */
  function oftenLine(F, keys) {
    var M = F.often && F.oftenMotifs || [], names = [].concat(keys || []).map(function (k) { var m = M.filter(function (x) { return x.key === k; })[0]; return m && m.en; }).filter(Boolean);
    while (names.length) { var l = fill(F.often, { often: names.join(', ') }); if (l.split(/\s+/).length <= 25) return l; names.pop(); }
    return '';
  }
  function freeDesignLines(sc, t, m) {
    var F = T.FREE_DESIGN, C = root.AtelierCasualTreeV2, recent = (sc.recent || []).map(trim).filter(Boolean);
    var out = [F.head, fill(F.recent, { recent: recent.join('; ') || F.recentNone })], often = oftenLine(F, sc.often);
    if (often) out.push(often);   /* 이 공방에서 요즘 자주 쓴 소품 · 놀이(2026-12-03 — 계획의 often, 표 F.oftenMotifs) */
    /* 사건 종류(2026-11-29 — 계획의 evkind, 표 event_kinds): 그 종류의 사건 하나를 맡은 쪽이 짓는다. 없으면 예전 그대로 */
    var kd = sc.evkind && F.event ? byKey(((t && t.v2) || {}).event_kinds, sc.evkind) : null; if (kd) out.push(fill(F.event, { kind: kd.en }));
    if (kd && F.eventDistance) out.push(F.eventDistance);   /* 사건의 거리 — 가까이도 · 넓게도, 묶음의 다른 사건 컷과 엇갈리게(2026-11-30) */
    var TM = root.AtelierTemper, pair = TM && m && m.temperId ? TM.pairFor(sc, m.temperId) : '';
    if (pair) out.push(pair);   /* 기질 쌍(2026-12-03, lib/temper.js pairFor — 네 공방 같은 사본) — 계획의 temper 가 지금 캐릭터(<카드>_<세계>) 기질과 맞을 때만 한 줄 */
    out = out.concat(F.lines);
    if (sc.gfree) {
      var fam = C.family(t, sc.gfree), si = byKey(T.CASUAL.situations, sc.gsitu);
      out.push(fill(F.family, { family: (F.familyNames || {})[sc.gfree] || trim(fam && fam.en) || sc.gfree }));
      var gn = sc.gnot && C.item(t, sc.gfree, sc.gnot); if (gn && F.familyNot) out.push(fill(F.familyNot, { item: noDot(gn.en) }));   /* 그 갈래 필수 컷의 옷은 피한다(2026-11-20 — 노출 갈래가 다 필수라 같은 갈래) */
      if (sc.gsitu === 'free' && F.situFree) out.push(F.situFree); else if (si) out.push(fill(F.situ, { situ: si.en }));
    }
    /* 시간대(원소 2026-11-18 사용자 B, 도시 2026-11-21) — 자유 설계 칸도 계획기가 고른 시간대를 준다(비면 늘 따뜻한 밤 실내로 그렸다). 시간대 글은 생활 장면표 */
    var tm = byKey((m || {}).times, sc.time) || byKey(T.CASUAL.times, sc.time); if (tm) out.push('Time of day (fixed): ' + noDot(tm.en) + ' — set your scene at this time.');
    out.push(sc.gfree ? F.outfit : F.outfitFree);
    return out;
  }
  /* 게임 코스프레 컷(원소 2026-11-15 에서 옮김, 2026-11-20) — 의상 계열에 cosplay: true(트리 game_cosplay). 장면 칸 cosplay = { game, character, cut, round }(계획기 tools/casual-plan.cjs pickCosplay).
     Outfit 줄은 목록(data/game-cosplay.json — opts.cosplay 로 받는다)의 글: 주인공 하나 게임은 fixed, 등장인물 많은 게임은 1회차 assigned · 2회차 again.
     재단은 트리 옷(gc_<재단>)의 cut, 없으면 cosplay.cut. 게임 · 캐릭터 · 목록이 없으면 트리 옷 글(원소의 옛 pick 칸은 도시엔 없다) */
  function isCosplay(t, sc) { var C = root.AtelierCasualTreeV2, f = C && sc && C.family(t, sc.ofam); return !!(f && f.cosplay); }
  /* 2026-12-01 애니 · 만화 목록(data/anime-cosplay.json — 같은 꼴, opts.anime)과 번갈아: 장면 칸 cosplay.source 가 'anime' 면 그 목록(없으면 게임 목록 — 옛 기록).
     캐릭터 줄(cosplayChar)의 modest(수위 낮춤)면 Outfit 줄은 text.modest(+ modest_text) · 재단 글은 늘 en, 아니면(성인) 재단 글은 en_adult 가 있으면 그것(덮는 재단의 성인판) */
  function cosplayData(m, cos) { return cos && cos.source === 'anime' ? ((m || {}).anime || null) : ((m || {}).cosplay || null); }
  function cosplayChar(g, name) {
    if (!g) return null; if (!g.many) return g;
    var n = String(name || '').trim().toLowerCase().replace(/\s+/g, ' ');
    return (g.characters || []).filter(function (c) { return [c.name].concat(c.aka || []).some(function (a) { return String(a).trim().toLowerCase().replace(/\s+/g, ' ') === n; }); })[0] || null;
  }
  function cosplayModest(data, cos) { var g = data && cos && byKey(data.games, cos.game), ch = cosplayChar(g, cos && cos.character); return !!(ch && ch.modest); }
  function cosplayText(data, cos, itemRow) {
    cos = cos || {};
    var g = data && byKey(data.games, cos.game), cut = data && byKey(data.cuts, (itemRow && itemRow.cut) || cos.cut), X = (data && data.text) || {};
    if (!g || !cut) return itemRow ? trim(itemRow.en) : '';
    var chosen = cos.outfit && (!itemRow || cos.outfit.key === itemRow.key) ? cos.outfit : itemRow && itemRow.outfit;
    if (chosen && g.many && !trim(cos.character)) return fill(X.pick, { game: g.en, used: (cos.used || []).join(', ') || X.none, cut: 'cut as ' + chosen.en });
    if (chosen) return fill(X.variant, { character: g.many ? trim(cos.character) : g.character, game: g.en, outfit: chosen.en });
    var name = g.many ? trim(cos.character) : g.character, modest = cosplayModest(data, cos), cutEn = !modest && trim(cut.en_adult) ? cut.en_adult : cut.en;
    if (g.many && !name) return itemRow ? trim(itemRow.en) : '';
    if (modest && X.modest) return fill(X.modest, { character: name, game: g.en, outfit: g.outfit || '', cut: cutEn, modest: noDot(data.modest_text || '') });
    if (!g.many) return fill(X.fixed, { character: g.character, game: g.en, outfit: g.outfit, cut: cutEn });
    return fill(cos.round === 2 || !X.assigned ? X.again : X.assigned, { character: name, game: g.en, cut: cutEn });
  }
  /* 상징 소품 줄(2026-12-01 사용자 「그래 그렇게 해줘」 — 시라누이 마이 · 블루 메리가 알아볼 수 없었다): 재단이 무엇이든 그 캐릭터를 가장 잘 알아보게 하는 물건 · 디테일 하나를 보이게. 주인공 하나 게임도 싣는다 */
  function cosplaySignature(data, cos) {
    var g = data && cos && byKey(data.games, cos.game), name = g ? (g.many ? trim(cos.character) : g.character) : '';
    return fill(T.CASUAL.cosplay.signature, { character: name || 'the character' });
  }
  /* 버전2 장면 → SCENE 줄들. 손·소품·받침의 관계는 PROP 한 줄에서만, 오른손·왼손은 인물 본인 기준 */
  /* 놀이터(장소 특징 k_kids, 2026-11-25 사용자 — 아이들이 배경에 나올 수 있다): 노출은 적게 · 상황 노출 · 드러내기 없음, 장면 줄 Place 뒤에 배경 아이들 · 덮인 옷 두 줄(표 kids_place) */
  /* 2026-12-03(삼국 유선 일상7 — 놀이터에 누운 비치는 레오타드 곁 배경에 아이들): 놀이터엔 배경 사람을 두지 않는다(표 kids_place.people). 아이들 자리인 캐릭터만의 컷 장소 글
     (유치원 · 어린이집 · 보육실 · 장난감 가게 · 어린이 …)도 빈 곳으로. 아이가 나오는 사건(표 events kids)은 놀이터처럼 덮인 옷 · 노출 적게, 배경 사람 줄은 빼고 덮인 옷 줄만 */
  var KIDS_TEXT = /\b(kindergarten|daycare|day-care|nursery room|playground|toy (?:shop|store)|children's|school ?yard|kids'? (?:zone|corner|room|club|area))\b/i;
  function kidsPlace(t, sc) { var C = root.AtelierCasualTreeV2; return !!(sc && C && sc.place && C.placeHas(t, sc.place).indexOf('k_kids') >= 0); }
  function kidsEvent(t, sc) { var C = root.AtelierCasualTreeV2, r = sc && sc.event && !sc.sfree && C && C.eventRowOf ? C.eventRowOf(t, sc.event) : null; return !!(r && r.kids); }
  function kidsAt(t, sc) { return kidsPlace(t, sc) || kidsEvent(t, sc); }
  function kidsScene(t, sc) { return kidsAt(t, sc) ? Object.assign({}, sc, { axes: Object.assign({}, sc.axes || {}, { skin_exposure: 'low' }), situ: '', ofreeSitu: '', expose: '', denier: '' }) : sc; }   /* 비치는 데니어도 뺀다 — Coverage 줄(sheer 없음)과 부딪혔다(2026-12-03) */
  /* 수위 낮춤 캐릭터 코스프레(2026-12-01) — 노출 low · 상황 노출 없음(생성기에서 손으로 골라도) */
  function modestScene(t, sc, m) { return isCosplay(t, sc) && cosplayModest(cosplayData(m, sc.cosplay), sc.cosplay) ? Object.assign({}, sc, { axes: Object.assign({}, sc.axes || {}, { skin_exposure: 'low' }), situ: '' }) : sc; }
  function kidsLines(t, sc) { var K = (t.v2 && t.v2.kids_place) || {}, ev = kidsEvent(t, sc), own = !!(sc && sc.placeText && KIDS_TEXT.test(sc.placeText)); return ev ? [K.cover].filter(Boolean) : kidsPlace(t, sc) ? [K.people, K.cover].filter(Boolean) : own ? [K.people_own || K.people].filter(Boolean) : []; }
  /* 사건(2026-11-29 포켓몬공방 → 사용자 「다른 공방에도 적용해줘」) — 계획 컷의 event 가 표(data/casual-tree-v2.json events · 틀 사건 「<틀>.<소품>」)에 있으면 그 줄.
     풀이는 공용 모듈(eventRowOf). 틀 사건의 소품은 그 세계 글(세계 소품 사전 — 그 장면 Around her 줄과 같은 낱말). 자유 설계 칸 · 공용 모듈이 옛것이면 null(예전 그대로). 계획기도 이 글로 금지 낱말을 본다 */
  var EVENT_CLOSE = ['face_close', 'chest_up', 'waist_up'];   /* 가까운 사건 컷(2026-11-30 거리 섞기 — 계획기 CLOSE_EVENT_FRAMES 와 같다) */
  var EV_CLOSED = /\beyes (?:half |gently |softly )?(?:closed|shut)\b|\beyes squeezed shut\b|\bcloses? her eyes\b|\basleep\b|\bdozing\b|\bdozes\b/i;   /* 사건 글이 눈을 감게 하면 사건 시선 줄도 감은 눈(2026-12-15) */
  function eventOf(t, sc, props, world, own) {
    var C = root.AtelierCasualTreeV2;
    if (!sc || !sc.event || sc.sfree || !C || !C.eventRowOf) return null;
    var r = C.eventRowOf(t, sc.event); if (!r) return null;
    if (r.template && r.prop) {
      var tp = byKey(((t && t.v2) || t || {}).event_templates, r.template), pw = noDot(String(propWorld(props, r.prop, world, own) || '').split(' — ')[0].split(/,\s/)[0]);   /* 첫 쉼표 앞까지(2026-12-15 검토 C433 — 「…, its brim edge glowing faintly with both hands」) */
      if (tp && pw) {
        var noun = pw.replace(/^(a|an|the)\s+/i, ''), f = function (x) { return String(x).replace(/\{her\}/g, 'her ' + noun).replace(/\{her_gift\}/g, pw); };
        r = Object.assign({}, r, { en: f(tp.en), world: tp.world ? f(tp.world) : '' });
      }
    }
    return r;
  }
  /* 세계컷 색 · 디테일(2026-12-11 사용자 「1,2,3 다 해줘」 — 계획기 worldize 가 묶음에 wcol 넷 · wdet 셋): 이 장면에 실을 것.
     코스프레 · 자유 설계 · 옷 자유 컷엔 없고, 세계컷 색은 옷 이름에 색이 박힌 옷(colorFixed)이면 없다. 둘 다 없으면 지시문은 글자 그대로(옛 기록) */
  function worldWear(t, sc, oen) {
    if (!sc || sc.sfree || sc.ofree || isCosplay(t, sc)) return { col: false, det: false };
    return { col: !!sc.wcol && !!oen && !colorFixed(oen), det: !!sc.wdet };
  }
  /* 세계컷 색 · 디테일 줄 — 우리 안(wcol true)은 고른 안의 palette 글(m.palette — 1안 palette · 2안 palette_alt), GPT 설계(wcol 'gpt')는 palette 글 없이 첨부 그림 옷의 색만 */
  function worldWearLines(sc, ww, m) {
    var WW = T.CASUAL.worldWear || {}, out = [], pal = sc.wcol !== 'gpt' && m && trim(m.palette);
    if (ww.col && WW.color) out.push(fill(WW.color, { palette: pal ? ' — ' + noDot(pal) : '' }));
    if (ww.det && WW.detail) out.push(WW.detail);
    return out;
  }
  /* 이 장면에 세계컷 색 · 디테일 줄이 실리나 — 실리면 { col, det }, 아니면 null. 조립기의 「두고 온다」 · OUTPUT · WARDROBE 말을 바꿀지(casualDetailsV2 의 Outfit 줄과 같은 옷 글) */
  function worldWearOn(t, sc, m) {
    var C = root.AtelierCasualTreeV2; if (!sc || !sc.wcol && !sc.wdet || sc.sfree || sc.ofree || !C) return null;
    var fam = C.family(t, sc.ofam), it = C.item(t, sc.ofam, sc.item), oen = trim(sc.outfit) || (it && it.en) || (fam && fam.en) || '', ww = worldWear(t, sc, oen);
    return oen && worldWearLines(sc, ww, m).length ? ww : null;
  }
  /* 방향형 컷의 순간 글(2026-12-19 일상컷 반복 줄이기 4단계 — 신수 · 원소 공방에서 옮김) — 추천의 손 값 가운데 뜻이 있는 것(표 T.CASUAL.stagingNoMoment 말고)을 어느 손인지 말하지 않는 글로.
     한 손 글은 「her own {side} 손 …」 → 「one 손 …」(둘째는 「her other 손 …」), 두 손 값(both)은 글 그대로, 좌우가 박힌 두 손 값은 표 stagingMomentEn. 소품(prop)은 PROP 줄 몫.
     skip — 기질 반응(REACTION)이 맡은 손(dropSides 의 drop — 그 손은 반응 글이 정한다) */
  var ONE_PART = { fingertips: ['the fingertips of one hand', 'the fingertips of her other hand'], fingertip: ['one fingertip', 'a fingertip of her other hand'], 'index finger': ['one index finger', 'the index finger of her other hand'],
    finger: ['one finger', 'a finger of her other hand'], thumb: ['one thumb', 'the thumb of her other hand'], 'thumb and index finger': ['the thumb and index finger of one hand', 'the thumb and index finger of her other hand'] };
  function oneHand(en, second) {
    var x = /^her own \{side\} (thumb and index finger|index finger|fingertips|fingertip|finger|thumb|hand|arm|palm|forearm|elbow|wrist)\b/.exec(en);
    if (!x) return String(en).replace(/\s*\{side\}\s*/g, ' ');
    return (ONE_PART[x[1]] ? ONE_PART[x[1]][second ? 1 : 0] : (second ? 'her other ' : 'one ') + x[1]) + en.slice(x[0].length);
  }
  function stagingMoment(t, sc, skip) {
    var C = root.AtelierCasualTreeV2, CL = T.CASUAL, no = CL.stagingNoMoment || [], over = CL.stagingMomentEn || {}, out = [], sides = [];
    if (sc.right && sc.right === sc.left) { if ((skip || []).length < 2) sides.push(sc.right); }
    else ['right', 'left'].forEach(function (s) { if ((skip || []).indexOf(s) < 0) sides.push(sc[s]); });
    sides.forEach(function (k) {
      if (!k || k === 'prop' || no.indexOf(k) >= 0) return;
      var h = C.hand(t, k); if (!h) return;
      out.push(over[k] || (h.both ? h.en : oneHand(h.en, out.length > 0)));
    });
    return out;
  }
  function casualDetailsV2(sc, t, m, ex) {
    if (sc.sfree && T.FREE_DESIGN) return freeDesignLines(sc, t, m);
    var C = root.AtelierCasualTreeV2, CL = T.CASUAL, out = [], f = C.frame(t, sc.frame);
    var p = C.place(t, sc.place), fam = C.family(t, sc.ofam), it = C.item(t, sc.ofam, sc.item);
    var po = C.posture(t, sc.posture), su = C.support(t, sc.support), u = C.use(t, sc.use), pr = u && C.prop(t, u.prop);
    var by = function (list, k) { return (list || []).filter(function (r) { return r.key === k; })[0]; };
    var body = by(t.v2.body, sc.body), head = by(t.v2.head, sc.head), cam = by(t.v2.camera, sc.camera);
    var bl = C.backLook(t, sc);
    var gaze = by(t.v2.gaze, sc.gaze || (u && u.gaze) || '');
    var ll = p && m && m.life ? lifeLines(m, p.key) : null;
    if (trim(sc.placeText)) out.push('Place: ' + trim(sc.placeText)); else if (ll) out.push('Place: ' + ll.place + '.'); else if (p && !p.world_place && sc.placeParts && trim(sc.placeParts.core)) out.push('Place: ' + partsText(sc.placeParts)); else if (p) out.push('Place: ' + (p.world_place ? CL.worldPlace : placeEn(p, m && m.world)));   /* placeParts — 장소 세부 조각(2026-12-19 5단계) */
    kidsLines(t, sc).forEach(function (l) { out.push(l); });
    if (ll && ll.around) out.push(ll.around);
    var ev = eventOf(t, sc, m && m.props, m && m.world, m && m.ownProps);   /* 사건 컷(2026-11-29): 몸 쪽 줄 대신 EVENT · ACTION · 사건 GAZE */
    /* 기질 반응(2026-12-03, lib/temper.js · data/temper.json — pkm · sam · element · city 같은 사본) — 계획의 reaction(행 id)을 표에서 다시 지어, 그 행이 대신하는 손 · 시선 · 표정 줄을 빼고 REACTION 한 줄.
       지금 캐릭터(data/temper-cast.json 열쇠 <카드>_<세계> — 1안 · 2안 같은 줄) 기질과 맞을 때만, 아니면 지시문 그대로. 사건 글의 기질 말(「with a squeak」 · 「in surprise」 …)은 뺀다.
       사건 컷은 몸만 된 행(손은 ACTION 줄 몫) — 사건 GAZE 줄 자리에 */
    var TM = root.AtelierTemper, RX = TM && m && m.temperId ? TM.forScene(sc, m.temperId) : null, RD = RX ? TM.dropSides(RX, sc, !!ev, t.v2) : null, rAt = -1;
    if (ev) out.push(fill(CL.event.line, { event: RX ? TM.stripEvent(ev.en, RX) : ev.en }));
    var wt = (t.v2.weather || []).filter(function (r) { return r.key === sc.weather; })[0];
    if (wt) out.push('Weather / season: ' + wt.en + '.');
    var lsn = p && m && m.life ? lifeScene(m.life, p.key) : null, hs = p ? (C.placeHas(t, p.key) || []) : [];
    var indoor = lsn ? !!lsn.indoor : (hs.indexOf('indoor') >= 0 || hs.indexOf('timed') >= 0);   /* 실내 — 생활 장면표 indoor, 일반 장소는 장소 특징(계획기 placeRules 와 같다) */
    var sn = byKey((m || {}).seasons, sc.season); if (sn) out.push(indoor && CL.life.seasonIn ? fill(CL.life.seasonIn, { en: noDot(sn.en.split(' — ')[0]) }) : fill(CL.life.season, { en: noDot(sn.en) }));   /* 실내는 계절 이름만 — 벚꽃 · 낙엽 같은 바깥 풍경 글을 싣지 않는다 */
    var cw = byKey((m || {}).weathers, sc.cityWeather); if (cw) out.push(fill(CL.life.weather, { en: noDot(cw.en) }));
    var X = C.extras(t, sc);   /* 빛의 방향 · 빛 모습 · 순간 · 화면 안 자리 · 옆모습의 가까운 팔 · 실내 여부(lib/casual-tree-v2.js extras) */
    var tm = byKey((m || {}).times, sc.time) || byKey(CL.times, sc.time); if (tm) out.push('Time of day: ' + noDot(tm.en) + (X.look ? '; ' + X.look : '') + '.');   /* 빛 모습(원소 2026-11-18 G — 표 ambience.looks, 도시 시간대 열쇠를 더했다) */
    var hr = byKey(CL.hairs, sc.hair); if (hr) out.push('Hair: ' + hr.en + '.');
    if (X.light) out.push('Light direction: ' + X.light + '.');
    if (X.moment && !ev) out.push('Small moment: ' + X.moment + '.');   /* 순간(원소 2026-11-18 D — 표 moments) — 사건 컷엔 없다 */
    var specs = (sc.ofeat || []).indexOf('glasses') >= 0 ? CL.glasses : '';
    /* 코스프레 컷은 목록 글 — 옷 색 · 데니어 · 세계 평상복 결은 얹지 않는다. 상황 노출은 성인 캐릭터만(2026-12-01 — 맞는지는 트리 옷 글로, 수위 낮춤 캐릭터는 없음) */
    var cos = fam && fam.cosplay, cdata = cos ? cosplayData(m, sc.cosplay) : null, cmodest = cos && cosplayModest(cdata, sc.cosplay);
    var oen = (cos && !trim(sc.outfit) ? cosplayText(cdata, sc.cosplay, it) : '') || trim(sc.outfit) || (it && it.en) || (fam && fam.en) || '', ww = worldWear(t, sc, oen), col = cos || colorFixed(oen) || ww.col ? null : byKey(CL.colors, sc.color), csh = col ? shadeOf(sc, m && m.shadeSeed, m && m.hairHue, m && m.shadeBan) : null, ctx0 = csh ? csh.en : col && col.en;
    var dn = !cos && denierFits(oen) ? byKey(CL.deniers, sc.denier) : null, si = cos ? (!cmodest && it && situFits(sc.situ, it.en) ? byKey(CL.situations, sc.situ) : null) : situFits(sc.situ, oen) ? byKey(CL.situations, sc.situ) : null;
    if (sc.ofree && T.OUTFIT_FREE) out.push(T.OUTFIT_FREE + specs + '.');
    else if (oen) out.push('Outfit: ' + fitO(t, sc, oen) + (col ? fill(col.line || CL.colorLine, { color: ctx0 + patWith(C, t, sc, ctx0) }) : '') + (dn ? fill(CL.denierLine, dn).replace(', denim and ', ' and ') : '') + (C.styleText && C.styleText(t, sc) ? '; ' + C.styleText(t, sc) : '') + (si ? fill(CL.situLine, { en: (X.indoor && si.enIn) || si.en }) : '') + specs);   /* 옷 꾸밈(scene.ostyle, 2026-11-23 — 공용 모듈 styleText) · 여러 색 묶음(2026-12-07)은 제 line — {color} 는 shade 가 있는 묶음(새 넷)이면 shade en, 아니면 묶음 en */
    if (cos && !sc.ofree && CL.cosplay && CL.cosplay.signature) out.push(cosplaySignature(cdata, sc.cosplay) + (root.AtelierCasualTreeV2 && root.AtelierCasualTreeV2.farSignTail ? root.AtelierCasualTreeV2.farSignTail(t, sc) : ''));   /* 상징 소품 줄(2026-12-01) — Outfit 줄 바로 뒤 */
    if (oen && !sc.ofree) worldWearLines(sc, ww, m).forEach(function (l) { out.push(l); });   /* 세계컷 색 · 디테일(2026-12-11) — Outfit 줄 바로 뒤 */
    if (m && m.clothes && !cos) out.push(m.clothes);   /* 옷의 결 — 그 세계의 평상복(세계 소품 사전 clothes) */
    if (ev) { var act = CL.event.actionClose && EVENT_CLOSE.indexOf(sc.frame) >= 0 ? CL.event.actionClose : CL.event.action; out.push(RX && RX.replaces.indexOf('expr') >= 0 && TM.stripAction ? TM.stripAction(act) : act);   /* 반응이 표정을 맡으면 「Her face shows …」 는 뺀다(기질 2판) */   /* 가까운 사건 컷(2026-11-30)은 프레이밍 안의 얼굴 · 손 · 어깨로 */
      if (RX) rAt = out.length; else out.push(CL.event.gazeClosed && EV_CLOSED.test([ev.en, ev.world].join(' ')) ? CL.event.gazeClosed : CL.event.gaze); }
    /* 방향형 컷(sc.staging 'free', 2026-12-19 4단계 — 신수 · 원소 공방에서 옮김) — 두 손 · 다리 · 받침 세부 줄 대신 MOMENT(손동작이 뜻인 추천 — 어느 손인지 말하지 않는다) · STAGING 한 줄.
       소품은 「무엇을 든다」 만(어느 손 · 「그것만 든다」 없음 — 사용자 「시키지 않은 소품 방지는 빼줘봐」). 사건 컷은 늘 고정형(ACTION 줄). 기질 반응은 어느 손인지 말하지 않고(one hand · her other hand) 팔 줄 없이 */
    var stg = sc.staging === 'free' && !ev && CL.staging;
    if (po && !ev) out.push('POSTURE: ' + po.en + '.');
    if (su && su.en && !ev && !stg) out.push('SUPPORT: ' + su.en + '.');
    /* 바로 위 카메라(camera no_body)엔 몸 방향 글을 뺀다 — 엎드린 몸에 「body facing the camera」 가 붙어 몸이 뒤집혔다(2026-11-26) */
    var bodyText = body && !(cam && cam.no_body && !body.far) && body.en + (body.profile_face && head && head.key === 'with_body' ? (gaze && gaze.key === 'camera' ? ', her face in profile too — only her eyes turn toward the camera' : ', her face in profile too, not turned toward the camera') : '')
      + (body.turned_face && head && head.key === 'with_body' ? ', ' + body.turned_face : '')
      + (X.side ? ', ' + X.side.body : '');
    var TT = C.turnText ? C.turnText(t, sc) : null;   /* 고개 · 몸 좌우(scene.turn, 2026-11-20 — 공용 모듈 turnText) */
    if (ev) { var lockText = C.backLock ? C.backLock(t, sc) : '';   /* 사건 컷 — 프레이밍 · 카메라 · 화면 자리만(몸 방향 · 고개 · 뒤쪽 몸 줄 없음), 환경 컷은 인물이 삼분의 일까지 */
      out.push('COMPOSITION: ' + [(f && f.en) || sc.frame, cam && cam.en].concat(X.comp.filter(function (x) { return x !== lockText; }), sc.frame === 'environmental' ? [CL.event.wide] : []).filter(Boolean).join('; ') + '.'); }
    else out.push('COMPOSITION: ' + [(f && f.en) || sc.frame, (TT && TT.body) || bodyText, TT ? TT.head : head && head.key !== 'with_body' && (bl ? bl.head : head.en), cam && cam.en].concat(X.comp, TT ? [TT.lock] : []).filter(Boolean).join('; ') + '.');
    var lens = C.lens(t, sc.frame);
    if (lens) out.push('Lens / perspective: ' + ((T.LENS_GUIDES[lens] || [])[1] || lens));
    var r = C.hand(t, sc.right), both = r && r.both && sc.right === sc.left;
    var mo = stg ? stagingMoment(t, sc, RD ? RD.drop : []) : [];
    if (mo.length) out.push('MOMENT: ' + mo.join('; ') + '.');
    if (ev || stg) { /* 사건 컷 — 손 · 소품 · 다리 · 시선은 사건이 정한다 · 방향형 컷 — 손 · 다리는 STAGING 줄이 모델에 맡긴다 */ }
    else if (both) out.push('BOTH HANDS: ' + r.en + '.');
    else ['right', 'left'].forEach(function (side) {
      var k = sc[side], h = C.hand(t, k), text;
      if (k === 'prop') text = fill(CL.handBusy, { side: side });
      else if (h) text = h.en.replace('{side}', side) + (h.elbow && sc.frame !== 'face_close' ? ', her elbow ' + h.elbow : '');
      if (text && RD && RD.drop.indexOf(side) >= 0) { if (rAt < 0) rAt = out.length; return; }   /* 기질 반응이 이 손을 맡는다 */
      if (text) out.push(side.toUpperCase() + ' HAND: ' + text + X.where(side) + '.');
    });
    if (bl && bl.arm && !both && !ev && !stg) out.push(bl.arm);
    if (u && pr && !ev) {
      var thing = pr.signature ? (trim(sc.ownProp) || fill(CL.signatureProp, m)) : (propWorld(m && m.props, pr.key, m && m.world, m && m.ownProps) || pr.en), action = (root.AtelierCasualTreeV2 && root.AtelierCasualTreeV2.propAction ? root.AtelierCasualTreeV2.propAction(u.en, thing) : u.en.replace('{prop}', thing));   /* 꾸밈은 문장 끝으로(2026-12-15 검토 C433) */
      var side = sc.right === 'prop' ? 'right' : 'left';
      out.push('PROP: ' + (u.hands === 'both' ? fill(CL.propBoth, { action: action, right: (u.grip || {}).right, left: (u.grip || {}).left }) : fill(stg ? CL.propStage : CL.propOne, { side: side, action: action })) + '.');
    }
    if (stg) out.push(CL.staging);
    var lgt = C.legText ? C.legText(t, sc) : ((C.leg(t, sc.legs) || {}).en || '');   /* 다리 줄 — 누운 자세는 그 자세의 다리 글 · 몸 방향(공용 모듈 legText, 2026-12-03) */
    if (lgt && f && f.legs && !ev && !stg) out.push('LEGS: ' + lgt + '.');
    if (gaze && !ev && !RX) out.push('GAZE: ' + gaze.en + '.');
    var faceHidden = !ev && body && body.face_hidden && !(head && head.look_back);   /* 사건 컷은 몸 방향 줄이 없어 얼굴이 가려지지 않는다 */
    if (trim(sc.expr) && !faceHidden && !RX) out.push('EXPRESSION: ' + ((ex || {})[sc.expr] || (t.v2.expressions || {})[sc.expr] || exprNoGaze(T.EXPRESSION_DETAIL[sc.expr] || sc.expr)) + '.');
    if (RX) out.splice(rAt >= 0 ? rAt : out.length, 0, stg ? TM.reactionLine(Object.assign({}, RX, { en: String(RX.en || '').replace(/\{hand\}/g, mo.length ? 'her other hand' : 'one hand').replace(/\{other\}/g, 'her other hand') }), { drop: [], hand: '', other: '', close: !!(RD && RD.close) }) : TM.reactionLine(RX, RD));   /* 방향형 — 손 좌우 · 팔 줄 없이(순간 글이 한 손을 쓰면 반응은 다른 손) */   /* 처음 뺀 줄 자리(브이 손 · 사건 시선), 없으면 표정 자리 — 표정 꼬리(REF_EXPR · 사건 expr)는 EXPRESSION 줄이 없어 안 붙는다 */
    if (trim(sc.scene)) out.push('Scene note: ' + quoted(RX && TM.stripScene ? TM.stripScene(trim(sc.scene)) : sc.scene));   /* 반응이 있으면 장면 메모의 기분 말은 뺀다(기질 2판) */
    if (trim(sc.custom)) out.push('Note: ' + quoted(sc.custom));
    T.LOCAL_AXES.forEach(function (k) {
      var v = sc.axes && sc.axes[k];
      if (!v || v === 'AUTO' || (T.ADVANCED_OPTIONS[k] || []).indexOf(v) < 0) return;
      var closeGuide = f && f.close && T.CLOSE_AXIS_GUIDES[k] && T.CLOSE_AXIS_GUIDES[k][v];
      out.push(k + ': ' + v + ' — ' + (closeGuide || T.SCENE_AXIS_GUIDES[k][v][1]));
    });
    return out;
  }
  /* 고정값 — 두 축과 화면비는 비었거나 AUTO 면 고정값 */
  function casualFixed(scene) {
    var F = T.CASUAL_FIXED, axes = Object.assign({}, scene.axes || {});
    Object.keys(F.axes).forEach(function (k) { if (!axes[k] || axes[k] === 'AUTO') axes[k] = F.axes[k]; });
    /* 자유 설계 칸은 늘 2:3(2026-11-23 — 화면비는 계획의 자세 · 프레이밍이 정하는데 자유 칸은 그것을 맡은 쪽이 짓는다) */
    return { axes: axes, aspect: !scene.sfree && T.ASPECT_FRAME[trim(scene.aspect)] ? trim(scene.aspect) : F.aspect };
  }
  /* 참고 그림의 세계 — 그 도시가 설계한 세계여야 한다. 아니면 '' */
  function casualWorld(D, key, world) { return worldsOf(D, key).indexOf(world) >= 0 ? world : ''; }
  /* 일상컷 — 얼굴 · 화풍은 첨부 그림에 맡긴다(원소 2026-11-03) */
  var REF_STYLE = "STYLE: keep the attached image's rendering exactly — the same finish, skin rendering, line weight, colour palette, saturation and lighting quality. Do not restyle her: no more realistic, no more painterly, no more 2D than the attached image. Only the outfit, pose, expression, framing and place change.";
  var REF_FACE = "FACE: exactly the face of the attached image — the same face shape, jawline, eye shape and size, nose, lips and their proportions, and the same skin rendering. Do not add skin texture, pores, harder nose or lip modelling, or any facial definition the attached image does not have. Keep the same face proportions — the same short midface (eyes to mouth), jaw length and face length-to-width ratio; no camera angle or pose (low or high camera, chin on a hand, profile, looking back), bangs or headpiece may lengthen her face or lower face or make her jaw look heavier than in the attached image.";
  var REF_EXPR = ' Show it mildly, only with her brows, eyelids and mouth corners; her face shape and features stay exactly as in the attached image.';
  function refLock(text) {
    var out = [], faced = false;
    String(text).split('\n\n').forEach(function (p) {
      if (/^STYLE: /.test(p)) { out.push(REF_STYLE); return; }
      if (/^FINAL CHECK: /.test(p)) return;
      if (/^AGE: the same adult woman as in the attached image/.test(p)) { out.push(REF_FACE); faced = true; return; }
      var rx = /^EVENT — /m.test(p) ? T.CASUAL.event.expr : REF_EXPR;   /* 사건 컷(2026-11-29) — 표정은 분명하게(포켓몬공방 API 시험 — 약하게만 주면 첨부 그림의 웃는 얼굴로 돌아갔다) */
      out.push(p.replace(/^EXPRESSION: .*$/m, function (l) { return l.replace(/\s+$/, '') + rx; }));
    });
    if (!faced) { var i = out.findIndex(function (p) { return /^CHARACTER: /.test(p); }); out.splice(i >= 0 ? i + 1 : 1, 0, REF_FACE); }
    return out.join('\n\n');
  }
  function colorFixed(en) { return !!(T.CASUAL.colorFixed && new RegExp(T.CASUAL.colorFixed, 'i').test(en || '')); }
  /* 여러 색 shade(2026-12-07 — 공방 공통 명세 2판 5-2): shades 를 가진 묶음(새 넷 — 투톤 · 톤온톤 · 포인트 · 컬러 블록)만 {color} 에 shade en 을 넣는다(묶음 en 을 넣으면 line 앞말과 같은 말이 두 번).
     무늬 · 기존 묶음은 shades 가 없어 묶음 en 그대로 — 기존 계획 지시문은 글자 그대로. shadeOf — 장면의 shade 가 그 묶음 것이면 그것, 아니면 hash(카드|세계|번호)로 그 묶음 shade 하나.
     그 세계 금지 낱말(설계표 banned_en + casual_banned_en — 계획기 worldOk 와 같은 낱말)이 든 shade 는 빼고(block_mustard 의 rust — 스팀펑크), 머리색 갈래는 hues 로 피한다(다 피하면 안 피함). 같은 입력이면 늘 같은 글 */
  function hueOf(text) { var R = T.CASUAL.hueRx || [], s = String(text || ''); for (var i = 0; i < R.length; i++) if (new RegExp(R[i][1], 'i').test(s)) return R[i][0]; return ''; }
  function hairHue(D, key, world) { var c = card(D, key); return c && world ? hueOf(en('hair_color', (lookOf(c, world).silhouette || {}).hair_color)) : ''; }
  function shadeBan(D, world) { var mk = markers(D, world), b = (mk.banned_en || []).concat(mk.casual_banned_en || []); return b.length ? new RegExp('\\b(?:' + b.map(function (x) { return x.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }).join('|') + ')s?\\b', 'i') : null; }
  function shadeHues(x) { return (x && (x.hues || (x.hue ? [x.hue] : []))) || []; }
  function shadesOf(colorKey, ban) { var g = byKey(T.CASUAL.colors, colorKey); return ((g && g.shades) || []).filter(function (x) { return !ban || !ban.test(x.en); }); }
  function shadeAuto(colorKey, seed, hue, ban) {
    var all = shadesOf(colorKey, ban), pool = all.filter(function (x) { return !hue || shadeHues(x).indexOf(hue) < 0; });
    if (!pool.length) pool = all;
    return pool.length ? pool[hash32(String(seed || '')) % pool.length] : null;
  }
  function hash32(s) { var h = 2166136261; for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0; } return h; }   /* FNV-1a(삼국 공방과 같은 꼴) */
  function shadeSeed(key, world, n) { return [key, world, n || 1].join('|'); }
  function shadeOf(sc, seed, hue, ban) {
    if (!sc || !byKey(T.CASUAL.colors, sc.color)) return null;
    return byKey(shadesOf(sc.color, ban), sc.shade) || shadeAuto(sc.color, seed, hue, ban);
  }
  /* 무늬(2026-11-29 「1~5 다 해줘」 4 — 옷 꾸밈 무늬 축, 공용 모듈 patternText): 옷 색 줄에 「<색> with <무늬>」 로 엮는다(줄 수 그대로). 색 묶음이 무늬(pattern)면 없음 */
  function patWith(C, t, sc, color) { var p = C && C.patternText ? C.patternText(t, sc, sc.color || sc.ocolor) : ''; return p ? (/ with /.test(color || '') ? ' and ' : ' with ') + p : ''; }   /* 색 글에 이미 with 가 있으면(데님과 흰색) and */
  function denierFits(en) { var C = T.CASUAL; return !!(C.denierFit && new RegExp(C.denierFit, 'i').test(en || '') && !(C.denierSkip && new RegExp(C.denierSkip, 'i').test(en || ''))); }
  function situsFor(en) { return (T.CASUAL.situations || []).filter(function (s) { return new RegExp(s.fit || '.', 'i').test(en || '') && !(s.skip && new RegExp(s.skip, 'i').test(en || '')); }).map(function (s) { return s.key; }); }
  function situFits(key, en) { return situsFor(en).indexOf(key) >= 0; }
  function casualShortOn(S, styleKey) { var row = styleVer(S, styleKey) || {}; return row.casualShort === false || row.format === 'structured' ? false : !!(row.casualShort || T.CASUAL.shortAll); }
  /* 짧은 판의 화풍 단락 — 일상 글 > 세계 글, kv 판은 1절에서 머리 · 장르 고정을 뗀 앞 문장들(120낱말까지) */
  function shortStyle(S, styleKey) {
    var row = styleVer(S, styleKey) || {};
    var t = trim((row.casualKit || {}).style) || styleText(S, styleKey, 'casual') || styleText(S, styleKey, 'text') || String(row.section1 || '');
    t = String(t).replace(/^1\. RENDERING STYLE[^\n]*\n/, '').replace(/^STYLE:\s*/, '').split('GENRE LOCK')[0].replace(/\s+/g, ' ').trim();
    t = t.replace(/\s*[—-]\s*the same rendering quality as the attached image\.?/i, '.');
    var w = t.split(' ');
    if (w.length > 120) { var cut = w.slice(0, 120).join(' '); t = cut.lastIndexOf('.') > 0 ? cut.slice(0, cut.lastIndexOf('.') + 1) : cut; }
    return t;
  }
  /* 동물 줄(2026-11-23) — 돌봄 장소(묶음 companion)는 한 사람 + 동물 한 마리, 동물원 · 수족관 · 동물 카페 · 연못(animals)은 배경에만, 나머지는 동물 없음 */
  function creatureKind(t, sc) {
    var C = root.AtelierCasualTreeV2, k = sc && !sc.sfree && sc.place;
    if (!k || !C) return 'none';
    return C.companionAt(t, k) ? 'companion' : C.animalsAt && C.animalsAt(t, k) ? 'background' : 'none';
  }
  /* 사건 컷(2026-11-29) — 사건에 world(주변의 반응)가 있으면 인물 줄이 「주변 사람들이 같은 사건에 반응한다」(ev — eventOf) */
  function creatureEnd(t, sc, ev) {
    var CL = T.CASUAL, SH = CL.short, k = creatureKind(t, sc);
    return k === 'companion' ? SH.endCompanion : (ev && trim(ev.world) ? fill(SH.endEvent, { world: noDot(ev.world) }) : SH.end) + ' ' + CL.creatures[k];
  }
  function creatureFigure(t, sc, m, ev) {
    var CL = T.CASUAL, k = creatureKind(t, sc);
    return k === 'companion' ? fill(CL.figureCompanion, m) : (ev && trim(ev.world) ? fill(CL.event.figure, { world: noDot(ev.world) }) : fill(CL.figure, m)) + ' ' + CL.creatures[k];
  }
  function buildCasualShort(S, opts, c, wr, t, sc, m, close, aspect) {
    var C = root.AtelierCasualTreeV2, CL = T.CASUAL, SH = CL.short, row = styleVer(S, opts.style) || {};
    var ex = SH.expose[((sc.axes || {}).skin_exposure) || 'bold'] || SH.expose.bold, ev = eventOf(t, sc, m && m.props, m && m.world, m && m.ownProps);
    var det = casualDetailsV2(sc, t, m, row.expr).filter(function (l) { return !/^(?:overall_intensity|skin_exposure|action_level|source_influence|separates_preference):/.test(l); }).map(function (l) {
      if (/^Outfit: /.test(l)) return l.replace(/\.?\s*$/, '') + ', ' + ex + ', ' + SH.body + '.';
      if (/^EXPRESSION: /.test(l)) { var i = l.indexOf('. '), e1 = i > 0 ? l.slice(0, i + 1) : l; return ev ? e1 + ' ' + SH.exprEvent : e1; }   /* 사건 컷은 표정을 분명하게(2026-11-29) */
      return l;
    });
    /* 화풍 글의 「No …」 는 맨 끝 Avoid 단락으로(세계 그림 칸 꼴과 같이 — 금지 낱말이 본문에 안 나온다) */
    var lines = [fill(SH.input, Object.assign({}, m, { who: fill(SH.who.city, m) })), (SH.outputs || {})[aspect] || SH.output || '', SH.face, 'Style: ' + splitNo(shortStyle(S, opts.style)).text +
      /* 판에 casualStyleAfter(피부 마감)가 있으면 Style 줄은 화풍 글만, 다음 줄이 그것 — 2026-11-20 서울 일상컷 시험 꼴(SH.keep 없이) */
      (trim(row.casualStyleAfter) ? '\n' + trim(row.casualStyleAfter) : ' ' + SH.keep), SH.beauty || ''];
    /* 그 세계의 그 도시의 하루 — 원소의 「지금 현실」 대신 늘 실린다(시대 = 세계) */
    if (m.worldEn) lines.push(fill(CL.life.world, { city_en: m.city_en, world: m.worldEn }) + (m.worldGuard ? '\n' + m.worldGuard : ''));
    lines.push(det.join('\n'));
    if (close) lines.push(fill(CL.crop, { edge: T.CROP_EDGE[trim(sc.frame)] }));   /* 짧은 꼴도 CROP 줄(2026-12-15 지시문 검토 C001 · E005 — 「Framing:」 만으론 가까운 컷에 치마 · 부츠 · 등트임이 남았다) */
    var cos = isCosplay(t, sc);   /* 게임 코스프레 컷 — 머리 장식 줄 대신 코스튬 줄 */
    var wwOn = worldWearOn(t, sc, m), WW = CL.worldWear || {};   /* 세계컷 색 · 디테일이 실린 컷은 「두고 온다」 줄이 물건만 — 색 · 모티프 하나는 위 줄대로 건너온다(2026-12-11) */
    if (cos && (CL.cosplay || {}).short) lines.push(cosplayModest(cosplayData(m, sc.cosplay), sc.cosplay) && CL.cosplay.shortModest ? CL.cosplay.shortModest : CL.cosplay.short); else if (wwOn && WW.headwear) lines.push(WW.headwear); else if (SH.headwear) lines.push(SH.headwear);
    if (!cos && m.accessory) lines.push(m.accessory);   /* 세계 그림의 손 물건은 장신구 · 곁의 물건으로만(2026-11-25) — 코스프레 컷엔 싣지 않는다 */
    if (m.traits && !cos) lines.push(fill(SH.legend, m));
    lines.push(trim(row.casualLight) || SH.light, creatureEnd(t, sc, ev), m.avoid || '');
    return lines.filter(Boolean).join('\n\n');
  }
  function buildCasual(D, S, key, scene, opts) {
    opts = opts || {}; scene = scene || {};
    var C = root.AtelierCasualTreeV2, C1 = root.AtelierCasualTree, CL = T.CASUAL;
    if (!C || !C1 || !opts.tree || !opts.tree2) throw new Error('Casual tree v2 needs lib/casual-tree.js, lib/casual-tree-v2.js, data/casual-tree.json and data/casual-tree-v2.json');
    var c = card(D, key); if (!c) return '';
    var wr = worldRow(casualWorld(D, key, opts.world)); if (!wr) return '';
    var t = C.make(lifeTree(opts.tree2, opts.tree, opts.life), opts.tree), g = casualCard(c, opts.tree2, wr.key), fx = casualFixed(scene);
    /* 세계 줄 = 그 세계의 결(설계표 vocab.casual_world — 명소 목록인 도시 세계 글을 실으면 일곱 장 뒷배경이 다 같아졌다, 2026-11-19). 없으면 도시 세계 글 */
    var cw = ownVocab(c.city, wr.key).casual_world || (((D && D.vocab) || {}).casual_world || {})[wr.key] || {};
    var m = Object.assign(casualVars(c, wr.key, opts), { world_en: wr.en.charAt(0) + wr.en.slice(1).toLowerCase(), avoid: casualAvoid(D, S, opts.style, wr.key, c.city), worldGuard: trim(cw.guard_en), cosplay: opts.cosplay || null, anime: opts.anime || null, accessory: holdAccessory(D, c, wr.key) },
      trim(cw.en) ? { worldEn: noDot(fill(cw.en, { city_en: c.cityEn })) } : {});
    m.shadeSeed = shadeSeed(key, wr.key, opts.n); m.hairHue = hairHue(D, key, wr.key); m.shadeBan = shadeBan(D, wr.key);   /* 여러 색 shade(2026-12-07) — 계획에 shade 가 없을 때 hash 몫 */
    m.temperId = key + '_' + wr.key;   /* 기질 열쇠(data/temper-cast.json — <카드>_<세계>, 1안 · 2안 같은 줄) */
    var sc = scene.sfree ? Object.assign(sceneV2(scene), { treeV: 2, axes: fx.axes }) : modestScene(t, kidsScene(t, C.repair(t, Object.assign(sceneV2(scene), { axes: fx.axes }), g)), m), f = C.frame(t, sc.frame);
    var body = (t.v2.body || []).filter(function (r) { return r.key === sc.body; })[0] || {};
    var head = (t.v2.head || []).filter(function (r) { return r.key === sc.head; })[0] || {};
    var close = !sc.sfree && T.CLOSE_FRAMES.indexOf(trim(sc.frame)) >= 0, lines = [];
    if (casualShortOn(S, opts.style)) return buildCasualShort(S, opts, c, wr, t, sc, m, close, fx.aspect);   /* 화면비 — Output 줄(2026-11-23) */
    var cos = isCosplay(t, sc) && CL.cosplay;   /* 게임 코스프레 컷 — CHARACTER 끝 「도시는 장신구로만」 · OUTPUT · WARDROBE 를 코스튬 줄로 */
    lines.push(fill(CL.input, m));
    lines.push(cos ? fill(CL.character.city, m).replace(/ Her city shows ONLY [\s\S]*$/, ' ' + cos.city) : fill(CL.character.city, m));
    if (m.traits && !cos) lines.push(fill(CL.design, m));
    if (!cos && m.accessory) lines.push(m.accessory);
    var st = styleText(S, opts.style, 'casual') || styleText(S, opts.style, 'text'); if (st) lines.push('STYLE: ' + st);
    lines.push(CL.age);
    var wwOn = cos ? null : worldWearOn(t, sc, m), WW = CL.worldWear || {};   /* 세계컷 색 · 디테일(2026-12-11) — 「옷에 도시 색 · 무늬 없음」 말을 그 컷만 바꾼다 */
    lines.push(cos ? cos.output : wwOn && WW.output ? WW.output : CL.output);
    lines.push(fill(CL.frame, { frame: T.ASPECT_FRAME[fx.aspect] }));
    if (close) lines.push(fill(CL.crop, { edge: T.CROP_EDGE[trim(sc.frame)] }));
    var era = C.era(t, sc.era); if (era) lines.push(casualEraLine(c, era, m, wr.key));
    if (C1.screens(t.v1, sc.place)) lines.push(fill(CL.screens, m));
    lines.push('SCENE (chosen):\n' + casualDetailsV2(sc, t, m, styleVer(S, opts.style).expr).join('\n'));
    var csk = styleVer(S, opts.style).casualSkin; if (csk) lines.push(csk);
    var wd = close ? CL.wardrobeClose : CL.wardrobe, wcut = wwOn && WW.wardrobeTail ? wd.indexOf(" Do not carry the attached image's palette") : -1;
    if (wcut >= 0) { wd = wd.slice(0, wcut) + ' ' + WW.wardrobeTail; if (wwOn.col) wd = wd.replace(', keeping its own recognisable colours and parts.', ', keeping its own recognisable parts.').replace(' must read at first glance in its own colours.', ' must read at first glance.'); }   /* 세계컷 색 컷은 「제 색」 말도 뺀다 */
    lines.push(cos ? (cosplayModest(cosplayData(m, sc.cosplay), sc.cosplay) && cos.wardrobeModest ? cos.wardrobeModest : cos.wardrobe) : wd);
    lines.push(CL.angle);
    var ev = eventOf(t, sc, m.props, m.world, m.ownProps);   /* 사건 컷(2026-11-29) — 돌아보기 줄 없음, 주변이 사건에 반응(world) */
    if (body.far && head.look_back && !ev) lines.push(CL.lookBack);
    lines.push(creatureFigure(t, sc, m, ev), close ? CL.anatomyClose : CL.anatomy, CL.body, CL.hands);
    return refLock(lines.join('\n\n')) + (m.avoid ? '\n\n' + m.avoid : '');
  }
  function casualFile(key, world, styleKey, n) { return fileName(key, world, styleKey, n || 1); }
  function casualRecord(D, S, key, scene, opts, n) {
    opts = opts || {}; n = n || 1;
    var styleKey = opts.style || (S && S['default']), c = card(D, key), C = root.AtelierCasualTreeV2, world = casualWorld(D, key, opts.world);
    var fx = casualFixed(scene || {}), sc = sceneV2(scene);
    sc.axes = fx.axes; sc.aspect = fx.aspect;
    if (C && opts.tree && opts.tree2 && !sc.sfree) sc = Object.assign(C.repair(C.make(lifeTree(opts.tree2, opts.tree, opts.life), opts.tree), sc, c ? casualCard(c, opts.tree2, world) : null), { aspect: fx.aspect });
    else if (sc.sfree) sc.treeV = 2;
    return { atelier: 'city', card: key, slot: 'casual' + n, treeV: 2, world: world, style: styleKey, styleVersion: styleVersion(S, styleKey),
      ref: world ? fileName(key, world, styleKey) : '', scene: sc, file: world ? casualFile(key, world, styleKey, n) : '', prompt: buildCasual(D, S, key, scene, Object.assign({}, opts, { n: n })), date: new Date().toISOString().slice(0, 10) };
  }

  /* ══ 전경(2026-11-24) ══ 도시 × 세계 × 화풍마다 풍경 한 장 — 사람 없음 · 글자 없음 · 3:2(도시 무대의 배경). 글은 T.VISTA(lib/prompt-spec.js), 장소는 설계표 worlds.<세계>.en,
     화풍 줄은 화풍 판의 vista 칸(없으면 화풍 글 첫 문장으로 T.VISTA.styleFallback), Avoid 는 그 세계 금지 낱말(그 도시 unban_en 뺌)에서 옷 낱말을 뺀 것.
     명소 자리는 그림에 박지 않는다 — 설계표 landmarks[].lat · lon 이 자료(화면의 작은 지도). 도시 열쇠만 — 랜드마크 카드에는 전경이 없다 */
  var CLOTH_RE = null;
  function clothRe() { return CLOTH_RE || (CLOTH_RE = new RegExp('\\b(?:' + T.VISTA.cloth.map(escRe).join('|') + ')s?\\b', 'i')); }
  function vistaAvoid(D, c, world) { return bannedOf(D, c, world).filter(function (b) { return !clothRe().test(b); }); }
  function vistaStyle(S, styleKey) { var v = styleVer(S, styleKey), t = trim(v.vista), head = noDot(first(trim(v.text))); return t || (head ? fill(T.VISTA.styleFallback, { head: head }) : ''); }
  function vistaFile(key, world, styleKey) { return fill(T.FILES.vista, { card: key, world: world, style: styleKey }); }
  function buildVista(D, S, key, world, opts) {
    opts = opts || {}; needWorld(world);
    var c = city(D, key); if (!c) throw new Error('unknown city: ' + key + ' (vista — city keys only, no landmark cards)');
    var b = (c.worlds || {})[world]; if (!b || !trim(b.en)) return '';
    var V = T.VISTA, st = vistaStyle(S, opts.style || (S && S['default'])), ban = vistaAvoid(D, c, world);
    return [fill(V.head, { city_en: c.en, genre: V.genre[world] }), fill(V.place, { place: noDot(b.en) }), (V.flatCities || []).indexOf(c.key) >= 0 && V.flatBehind ? V.composition.replace('mountains and sky far behind', V.flatBehind) : V.composition, st ? fill(V.style, { style: st }) : '', V.none,
      ban.length ? fill(V.avoid, { list: ban.join(', ') }) : '', V.output].filter(Boolean).join('\n\n');
  }
  /* 전경 기록 — 그림 저장소 records/<도시>/<세계>-vista.<화풍>-api.json 의 바탕(그린 뒤 generation 을 더한다) */
  function vistaRecord(D, S, key, world, opts) {
    opts = opts || {};
    var styleKey = opts.style || (S && S['default']);
    return { atelier: 'city', card: key, kind: 'vista', world: world, style: styleKey, styleVersion: styleVersion(S, styleKey), file: vistaFile(key, world, styleKey),
      size: T.VISTA.size.slice(), prompt: buildVista(D, S, key, world, opts), date: new Date().toISOString().slice(0, 10) };
  }

  root.AtelierPrompt = { card: card, cards: cards, landmarksOf: landmarksOf, parentOf: parentOf, city: city, worldsOf: worldsOf,
    build: build, worldLines: worldLines, fileName: fileName, record: record, styleText: styleText, styleVersion: styleVersion,
    lookOf: lookOf, normLook: normLook, variantBody: variantBody, variantOf: variantOf, pickOf: pickOf, altOf: altOf, hasAlt: hasAlt, FACE_SLOTS: FACE_SLOTS, FACE_RULE: FACE_RULE, scenesOf: scenesOf, normShot: normShot, holdOf: holdOf, faceItems: faceItems, silhouetteItems: silhouetteItems, hairPhrase: hairPhrase, identityParams: identityParams, paramValues: paramValues, exposureLine: exposureLine, chestCut: chestCut,
    buildCasual: buildCasual, casualCard: casualCard, holdAccessory: holdAccessory, casualWorld: casualWorld, casualFile: casualFile, casualRecord: casualRecord, casualDetailsV2: casualDetailsV2, stagingMoment: stagingMoment, partsText: partsText, freeDesignLines: freeDesignLines, exprNoGaze: exprNoGaze, sceneV2: sceneV2, casualFixed: casualFixed,
    silOf: silOf, paletteAltText: paletteAltText, paletteOf: function (D, key, world, variant) { var c = card(D, key, variant); return c ? paletteText(c, worldOf(c, world)).text : ''; }, detailsOf: detailsOf, detailRow: detailRow, detailOk: detailOk, buildWorldFree: buildWorldFree, worldFillLists: worldFillLists, worldFillTemplate: worldFillTemplate, worldFillErrors: worldFillErrors, worldFillPicks: worldFillPicks, silPool: silPool, worldShortOn: worldShortOn, worldSectionsOn: worldSectionsOn, splitNo: splitNo, casualShortOn: casualShortOn, shortStyle: shortStyle, colorFixed: colorFixed, hueOf: hueOf, hairHue: hairHue, shadeBan: shadeBan, shadeHues: shadeHues, shadesOf: shadesOf, shadeAuto: shadeAuto, shadeSeed: shadeSeed, shadeOf: shadeOf, denierFits: denierFits, situsFor: situsFor, situFits: situFits, cosplayText: cosplayText, cosplayModest: cosplayModest, cosplaySignature: cosplaySignature, cosplayData: cosplayData, isCosplay: isCosplay,
    sectionsOf: sectionsOf, casualSections: casualSections, lifeTree: lifeTree, lifeScene: lifeScene, lifeKey: lifeKey, propWorld: propWorld, placeEn: placeEn, eventOf: eventOf,
    buildVista: buildVista, vistaFile: vistaFile, vistaRecord: vistaRecord, vistaAvoid: vistaAvoid, vistaStyle: vistaStyle };
  /* PromptCity.vista({ design, styles, city, world, style }) → { text, file } — 설계 전 도시 · 세계는 { text: '', missing: [...] } */
  function vistaCity(o) {
    o = o || {}; needWorld(o.world);
    var c = city(o.design, o.city); if (!c) throw new Error('unknown city: ' + o.city);
    if (!((c.worlds || {})[o.world])) return { text: '', file: '', missing: [Object.keys(c.worlds || {}).length ? 'worlds.' + o.world : 'worlds'] };
    var style = o.style || (o.styles && o.styles['default']);
    return { text: buildVista(o.design, o.styles, o.city, o.world, { style: style }), file: vistaFile(o.city, o.world, style) };
  }
  root.PromptCity = { build: buildCity, vista: vistaCity };
})(typeof window !== 'undefined' ? window : globalThis);
