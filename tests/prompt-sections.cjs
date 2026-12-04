/* 칸 꼴 세계 그림 — 화풍이 core 칸 틀(AtelierSpec.CORE_FRAME, 화풍공방 core v4~)로 짓는다(원소 공방 2026-11-11 3단계에서 옮김, 도시 꼴 2026-11-19 Task 3).
   글은 짧은 판 그대로 칸에 나눠 싣고, 원소 때 정한 걸림 다섯: ① 빛 한 줄 ② 얼굴 비율 줄 「described below」 ③ 노출 줄은 세계 옷 말투 그대로(「WORLD describes」 없음)
   ④ 「No …」 금지는 5칸 Avoid ⑤ 5칸에서 손가락 말 빼기(해부 줄과 겹침). 옛 줄 이름(WORLD · SILHOUETTE · CONCEPT · TIME & WEATHER · EXPOSURE · CITY MOTIF …)이 남지 않는다.
   도시 칸: 3칸에 의상 · 도시 motif · 세계 표지 · 색 · 손에 드는 것 · 노출, 4칸에 그 세계의 그 도시 · 장면. 화풍은 미정(Task 11)이라 살아 있는 화풍 전부로 본다.
   Run: node tests/prompt-sections.cjs */
const fs = require('node:fs'), vm = require('node:vm'), assert = require('node:assert/strict');
const ctx = { window: {}, console }; vm.createContext(ctx);
for (const f of ['lib/prompt-spec.js', 'lib/look-spec.js', 'lib/casual-tree.js', 'lib/casual-tree-v2.js', 'lib/prompt-city.js']) vm.runInContext(fs.readFileSync(f, 'utf8'), ctx);
const T = ctx.window.AtelierSpec, P = ctx.window.AtelierPrompt, CF = T.CORE_FRAME;
/* 기질(2026-12-03, lib/temper.js — 네 공방 같은 사본) — 생성기처럼 표 · 배역표(<카드>_<세계>)를 읽어 낱말 상한도 기질 세계컷으로 잰다 */
const TM = require('../lib/temper.js'); ctx.window.AtelierTemper = TM;
const CHIN = 'her head level, chin neither raised nor tucked — ';
const D = JSON.parse(fs.readFileSync('data/city-design.json', 'utf8')), S = JSON.parse(fs.readFileSync('data/style.json', 'utf8'));
assert(CF && CF.s1 && CF.anatomy && CF.avoid, 'core 칸 틀(CORE_FRAME) — core v4 블록');
const LIVE = Object.keys(S.styles).filter(k => !S.styles[k].retired);
let n = 0, maxW = 0, tmW = 0;
for (const style of LIVE) {
  assert(P.worldSectionsOn(S, style), style + ' 는 칸 꼴');
  const styleNo = P.splitNo(P.shortStyle(S, style));
  const sv = S.styles[style].versions.find(v => v.v === S.styles[style].current);   /* 판 몫 얼굴 비율(worldFace)이 있으면 그 글 */
  for (const key of P.cards(D)) for (const w of P.worldsOf(D, key)) for (const v of P.altOf(D, key, w) ? [1, 2] : [1]) {   /* 우리 2안(2026-11-29)도 같은 칸 꼴 */
    const t = P.build(D, S, key, w, { style, variant: v }), B = t.split('\n\n'), id = key + ' ' + w + ' ' + style + (v === 2 ? ' 2안' : ''), lines = t.split('\n');
    assert.equal(B.length, 6, id + ' 머리말 + 다섯 칸');
    assert(B[0].startsWith('A full-body vertical 2:3 (1024×1536) character card image of an adult ' + P.card(D, key).people + ' woman — the personification of ') && !/ Age: /.test(B[0]), id + ' 머리말(나이는 2칸 · 그 나라 사람)');
    assert(B[1].includes(T.WORLD_SHORT.beauty) && B[1].indexOf(T.WORLD_SHORT.beauty) > B[1].indexOf(styleNo.text), id + ' 1칸 — 화풍 뒤 미형 · 다른 얼굴 줄');
    assert.deepEqual(B.slice(1).map(b => b.split('\n')[0]), [CF.s1, CF.s2, CF.s3.replace('{costume}', 'COSTUME').replace('{genre}', T.WORLDS.find(x => x.key === w).en), CF.s4, CF.s5], id + ' 칸 머리 차례');
    assert(B[1].includes(styleNo.text) && (sv.worldFace ? B[1].includes('Face proportions: ' + sv.worldFace) : B[1].includes('described below')) && !B[1].includes('described above'), id + ' 1칸 — 화풍 · 얼굴 비율(②)');
    assert(/^Age: /m.test(B[2]) && /^Face — her own: /m.test(B[2]) && /^Body and hair: /m.test(B[2]) && B[2].endsWith(CF.anatomy), id + ' 2칸 — 나이 · 얼굴 · 몸과 머리 · 해부');
    assert(/^Costume: /m.test(B[3]) && /^City motif: /m.test(B[3]) && /^World marks on her: /m.test(B[3]) && /^Colours: /m.test(B[3]) && /^Prop: in one hand she holds /m.test(B[3]) && /^Exposure \(/m.test(B[3]) && !B[3].includes('WORLD describes'), id + ' 3칸 — 의상 · motif · 표지 · 색 · 소품 · 노출(③)');
    assert(/^World: /m.test(B[4]) && /^This card: /m.test(B[4]) && /^Pose: /m.test(B[4]) && /^Composition: /m.test(B[4]), id + ' 4칸 — 세계 · 장면 · 자세 · 구도');
    assert.equal(lines.filter(l => /^Light: /.test(l)).length, 1, id + ' 빛 줄 하나(①)');
    assert(/^One figure only; no text/m.test(B[5]) && !/five fingers/.test(B[5]) && /^Avoid: /m.test(B[5]), id + ' 5칸 — 손가락 말 없음 · Avoid(④⑤)');
    assert(!lines.some(l => !/^Avoid: /.test(l) && /(?:^|[.;:] )No [a-z]/.test(l) && !/unless/.test(l)), id + ' 「No …」 금지 문장은 Avoid 로(조건 unless 마디만 남김)');
    assert(!/\b(?:CONCEPT|WORLD|SILHOUETTE|TIME & WEATHER|TRAITS|EXPOSURE|IDENTITY|CITY MOTIF|WORLD MARKS|PROP|SETTING)\b/.test(t) && !/\.\./.test(t) && !/: \./.test(t), id + ' 옛 줄 이름 · 찌꺼기 없음');
    if (TM.castOf(key + '_' + w)) {   /* 기질 세계컷 — 기본 자세 줄 그대로에 base 의 world.<든 것> 쥐는 법 · 엷은 표정(2026-12-04 「기본서기도 이전 자세로 해줘」), 턱 말 그대로 · 설계 표정 줄 없음 */
      const pose = (t.match(/^Pose: .*$/m) || [''])[0];
      assert(pose && pose.startsWith('Pose: ' + T.WORLD_SHORT.pose.replace(/^./, x => x.toUpperCase()) + ', ') && t.includes(CHIN) && !/^Expression: /m.test(t) && !/\{held\}|dramatic while her design/.test(t), id + ' 기질 세계컷 자세 줄\n' + pose);
      tmW++;
    }
    const wc = t.split(/\s+/).length; maxW = Math.max(maxW, wc); assert(wc > 450 && wc < 1150, id + ' 낱말 ' + wc);   /* 상한 950 → 1150(2026-11-20 — 카드마다 실루엣 줄이 붙고 뉴욕 · 서울 판타지가 넘었다, 글은 줄이지 않는다) */
    n++;
  }
}
/* 스팀펑크 HAIR 조각은 2칸 Hair 줄로, 고른 시간대가 있으면 빛 줄이 그것을 가리킨다 */
const sp = P.build(D, S, 'seoul', 'steampunk', {});
assert(/^Hair: her hair is worn exactly as described above/m.test(sp) && /^Costume: gaslamp-fantasy dress of a storybook steam city/m.test(sp) && /^Avoid: /m.test(sp) && /^Silhouette: /m.test(sp), '서울 스팀펑크 — Hair 줄 · 의상 글 · Avoid · 실루엣 줄');   /* 2026-11-20 옷 말투의 「No armor plates, no crown, no corset」 을 뺐다 — 옷의 꼴은 카드 실루엣이 정한다(철갑 실루엣도 있다) */
const times = T.WORLD_TIMES || [];
/* 판에 빛 줄(worldLight)이 있는 화풍(기본 kr_drawn_rim_dewy, 2026-11-20)은 그 줄이 이긴다 — 세계 글 빛 조각을 쓰는 painterly_concept 로 본다 */
const tt = P.build(D, S, 'seoul', 'steampunk', { style: 'painterly_concept', shot: { time: times[0].key } });
assert(tt.includes(times[0].en.replace(/^TIME & WEATHER:/, 'Time & weather:')) && /unless the time and weather above say otherwise/.test(tt), '시간대를 고르면 빛 줄이 그것을 따른다');
/* 시간대 · 덧붙임을 고른 판 — 4칸 줄 이름도 칸 꼴. 칸 꼴을 끈 옛 꼴(줄 꼴)은 옛 이름 그대로 */
const ts = P.build(D, S, 'seoul', 'steampunk', { shot: { time: times[0].key }, notes: { scene: 'a windy ridge' } }), T4 = ts.split('\n\n')[4];
assert(/^Time & weather: /m.test(T4) && /^Scene note: a windy ridge$/m.test(T4) && !/TIME & WEATHER|SCENE NOTE/.test(ts), '시간대 · 덧붙임 — 4칸에 칸 꼴 이름');
const SO = Object.assign({}, S, { worldSections: false, worldShort: false }), to = P.build(D, SO, 'seoul', 'steampunk', { shot: { time: times[0].key }, notes: { scene: 'a windy ridge' } });
assert(!P.worldSectionsOn(SO, SO['default']) && to.includes(times[0].en) && to.includes('SCENE NOTE: a windy ridge') && /^CITY MOTIF of Seoul, worn on her: /m.test(to) && /^WORLD MARKS, carried on her clothes, body, props and light: /m.test(to), '칸 꼴을 끈 줄 꼴 — 옛 이름 그대로 · 도시 줄');
/* 기질 세계컷(2026-12-03) — pkm tests/prompt-engine.cjs 기질 칸을 도시 꼴로: 사람마다 늘 같은 반응(base), 든 것(hold)에 맞는 갈래 · 쥐는 법, 자세 · 턱 · 표정 줄만 바뀌고 나머지는 글자 그대로,
   고른 자세(shot.pose) · 기질 없는 사람은 그대로, 낱말은 대략 그대로(+15 까지) */
assert(tmW > 2000, '기질 세계컷 ' + tmW);
{
  const TB = TM.table(), WS = T.WORLD_SHORT;
  assert(WS.composition.includes(CHIN), '구도 줄의 턱 말(뺄 글)');
  /* 2판(2026-12-03) — 든 것을 무기 · 도구 · 그릇 · 작은 물건 · 빈손으로(TM.heldKind), 이름은 그 물건(「her orb」 · 「her chalice」) */
  const WRX = /\b(?:sword|sabre|saber|blade|spear|lance|halberd|glaive|axe|bow|crossbow|rifle|pistol|gun|revolver|musket|dagger|katana|whip|trident|rapier|scythe|mace|pike)s?\b/i, isW = h => WRX.test(String(h).split(/\s(?:on|with|of|topped|holding|showing|that|which|whose|hung|carried|sprouting|in|from)\s/)[0]);
  for (const [key, w, held] of [['venice', 'steampunk', 'tool'], ['rio', 'fantasy', 'tool'], ['seoul-haechi', 'fantasy', 'item'], ['rome', 'fantasy', 'vessel']]) {
    const hk = TM.heldKind(P.holdOf(P.card(D, key), w), isW); assert.equal(hk.kind, held, key + ' ' + w + ' 든 것 갈래');
    const id = key + '_' + w, r = TM.worldFor(id, held), t = P.build(D, S, key, w, {}), where = id + ' 세계컷 기질';
    assert(r && r.row.trait === TM.castOf(id).base && r.row.sit === 'world.' + held, where + ' — base 의 world.' + held);
    assert.deepEqual(TM.worldFor(id, held), r, where + ' — 늘 같은 반응');
    const pose = TM.worldPose(r, held, false, hk.noun, hk.placed, WS.pose), tail = TB.lines.world.split('{en}')[1], want = (pose.slice(0, -tail.length)).replace(/^./, x => x.toUpperCase());
    assert(t.includes('Pose: ' + want + '.') && (hk.placed ? !want.includes(r.row.grip) : want.includes(r.row.grip)) && want.includes(hk.noun + ' '), where + ' 자세 줄 · 쥐는 법\n' + want);
    for (const v of P.altOf(D, key, w) ? [1, 2] : [1]) {
      const a = P.build(D, S, key, w, { variant: v });
      const CAST = TM.castAll(); TM.use({ cast: {} }); const b = P.build(D, S, key, w, { variant: v }), bl = P.worldLines(D, S, key, w, { variant: v }), chose = P.build(D, S, key, w, { variant: v, shot: { pose: 'stride' } }); TM.use({ cast: CAST });
      const ex = (b.match(/^Expression: .*\n/m) || [''])[0];
      /* 4판(2026-12-03) — 쥐는 법이 붙으면 Prop 줄의 받침 · 수평 말(stripProp), 눈에 기대는 기질이면 얼굴 줄의 어긋나는 눈 말(worldFace)도 뺀다 */
      const h0 = P.holdOf(P.card(D, key), w), h1 = TM.worldGrips(r, hk) ? TM.stripProp(h0) : h0;
      let exp = TM.worldFace(b.replace('Pose: ' + WS.pose + '.', 'Pose: ' + want + '.').replace(ex, ''), r);
      if (h1 !== h0) exp = exp.split(h0).join(h1);
      assert.equal(a, exp, where + ' 안 ' + v + ' — 나머지는 글자 그대로');
      assert(a.split(/\s+/).length <= b.split(/\s+/).length + 15 && a.split(/\s+/).length < 1150, where + ' 낱말 ' + a.split(/\s+/).length + ' / ' + b.split(/\s+/).length);
      assert.equal(P.build(D, S, key, w, { variant: v, shot: { pose: 'stride' } }), chose, where + ' — 고른 자세는 그대로');
      assert(!bl.some(x => x[1].includes('her tool')), where + ' — 기질이 없으면 옛 글');
      const L = P.worldLines(D, S, key, w, { variant: v }), out = L.find(x => x[0] === 'output')[1];
      const wantL = TM.worldPose(r, held, false, hk.noun, hk.placed, T.POSE_DEFAULT).slice(0, -tail.length).replace(/^./, x => x.toUpperCase());
      assert(out.includes(wantL + '; the environment may be rich') && wantL.startsWith('Standing, card-ready pose, ') && !L.some(x => x[0] === 'expr'), where + ' — 긴 판 OUTPUT 줄 · 설계 표정 없음');
    }
  }
  /* 4판(2026-12-03 다시 그리기 — 하노이 국수 그릇: 자세는 엉덩이 높이인데 Prop 줄 「a warming ring glowing softly beneath it」 이 손바닥 위 수평으로 붙들었다) */
  {
    const t = P.build(D, S, 'hanoi', 'cyberpunk', {}), CAST = TM.castAll();
    assert(TM.castOf('hanoi_cyberpunk').base === 'drowsy' && /Prop: in one hand she holds a steaming bowl [^;]*resting across it; her other hand is free\./.test(t) && !/beneath it/.test(t) && /her bowl held loosely at her hip, softly drowsy eyes\./.test(t), '하노이 사이버펑크 — Prop 받침 말 빼기 · 기울어진 그릇\n' + t);
    TM.use({ cast: {} }); assert(/a warming ring glowing softly beneath it/.test(P.build(D, S, 'hanoi', 'cyberpunk', {})), '기질이 없으면 Prop 줄 그대로'); TM.use({ cast: CAST });
  }
  /* 든 것 — 머리 명사가 무기면 weapon(창 · 검 …), 등불 · 지팡이 · 부채는 tool. 무기를 든 사람이 있다 */
  const helds = P.cards(D).flatMap(k => P.worldsOf(D, k).map(w => [k, w, P.worldLines(D, S, k, w, {}).temper]));
  assert(helds.every(([, , x]) => x && x.held !== 'empty') && helds.some(([, , x]) => x.held === 'weapon') && helds.filter(([, , x]) => x.held === 'weapon').length < helds.length / 5, '든 것 갈래 — ' + helds.filter(([, , x]) => x.held === 'weapon').map(([k, w]) => k + '_' + w).slice(0, 5));
}
console.log('PASS 칸 꼴 세계 그림: ' + n + '장(화풍 ' + LIVE.length + ') · 기질 세계컷 ' + tmW + ' · 칸 머리 = core 칸 틀 · 걸림 다섯 · 도시 칸(motif · 표지 · 소품) · 옛 줄 이름 없음 · 가장 긴 것 ' + maxW + '낱말');
