// 問題文の数値と場面のパラメータの対応（matches の source。v0.7.3・Phase 2-4 第2段階）のテスト
//   1. 下書き MEC-PRJ-003（#7）の図の対応が CI を通る
//   2. わざと誤らせた対応（引用が無い・転記の誤り・式の誤り・例なのに説明が無い・定数でない・出どころの名前の誤り）を見つける
//   3. source の無い第1段階の形は従来どおり
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
import { checkMatches, checkFigure, quoteValue, lastNumber, unitScale } from '../tools/check_scenes.mjs';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
let failed = 0, passed = 0;
const ok = (c, m) => { if (!c) { failed++; console.log('✗', m); } else passed++; };
const find = (id) => { for (const u of fs.readdirSync(path.join(root, 'content/problems'))) { const f = path.join(root, 'content/problems', u, id, 'problem.json'); if (fs.existsSync(f)) return JSON.parse(fs.readFileSync(f, 'utf8')); } };
const p = find('MEC-PRJ-003');
const prop = JSON.parse(fs.readFileSync(path.join(root, 'content/proposals/MEC-PRJ-003.json'), 'utf8'));
const fg0 = prop.figures[0];
const errs0 = await checkMatches(p, fg0);
ok(errs0.length === 0, `#7 の軌道の図の対応：${errs0.join(' / ')}`);

const cases = [
  ['問題文に無い引用（statement）', (f) => { f.matches.find(m => m.param === 'h0').quote = '高さ 0 の台から'; }],
  ['答えに無い引用（answer）', (f) => { f.matches.find(m => m.param === 'g').quote = '9.8\\,\\mathrm{m/s^2}'; }],
  ['答えの値を問題文の値として引く（source を statement に）', (f) => { f.matches.find(m => m.param === 'g').source = 'statement'; }],
  ['式の入力の転記の誤り（10√3 を 17 と書く）', (f) => { f.matches[0].inputs.v_x.value = 17; }],
  ['式の誤り（v0 = vx0 + vy0）', (f) => { f.matches[0].formula = 'v_x+g*T/2'; }],
  ['式に inputs の無い文字', (f) => { f.matches[1].formula = 'atan(v_y/v_x)*180/pi'; }],
  ['場面の値と対応の値が違う', (f) => { f.sim = { ...f.sim, preset: { ...f.sim.preset, theta: 31 } }; f.matches[1].value = 31; }],
  ['例の値なのに「数値は例」の説明が無い', (f) => { f.matches.push({ param: 'h0', value: 0, source: 'example' }); delete f.example; }],
  ['定数でないパラメータを constant にする', (f) => { f.matches.find(m => m.param === 'g').source = 'constant'; }],
  ['問題の図に無い値（figure）', (f) => { f.matches.find(m => m.param === 'g').source = 'figure'; f.matches.find(m => m.param === 'g').figure = 'q-graph'; f.matches.find(m => m.param === 'g').quote = 'g = 10'; }],
  ['知らない source', (f) => { f.matches[2].source = 'guess'; }],
  ['問題のシミュレーションと違う条件', (f) => { f.sim = { ...f.sim, preset: { ...f.sim.preset, h0: 5 } }; f.matches[2].value = 5; }],
];
for (const [name, mut] of cases) {
  const f = structuredClone(fg0); mut(f);
  const e = await checkMatches(p, f);
  ok(e.length > 0, `誤りを見つけられない：${name}`);
}
// 引用の数値の読み取り
for (const [q, v] of [['10\\sqrt3', 10 * Math.sqrt(3)], ['2.0', 2], ['10\\,\\mathrm{m/s^2}', 10], ['1.0\\times10^{5}', 1e5], ['3\\,\\mathrm{s^{-1}}', 3]]) ok(Math.abs(quoteValue(q) - v) < 1e-9 * v, `引用 ${q} を ${v} と読む（${quoteValue(q)}）`);
ok(quoteValue('水平な地面') === null, '数でない引用は null');
// 第1段階の形（source なし）：従来どおり
const legacy = find('ELM-CAP-308');
for (const f of legacy.figures.filter(x => x.matches)) { const e = await checkMatches(legacy, f); ok(e.length === 0, `第1段階の形 ELM-CAP-308 ${f.id}：${e.join(' / ')}`); }

// #12（ESY-HAL-101）：キャリアの符号は問題文、大きさは例。発展のグラフは近似を使える条件だけ
{
  const ph = find('ESY-HAL-101'), pr = JSON.parse(fs.readFileSync(path.join(root, 'content/proposals/ESY-HAL-101.json'), 'utf8'));
  for (const f of pr.figures) { const e = [...await checkMatches(ph, f), ...await checkFigure(f)]; ok(e.length === 0, `#12 ${f.id}：${e.join(' / ')}`); }
  const st = structuredClone(pr.figures[1]);
  st.sim.preset.s = 1; st.matches[0].value = 1;
  ok((await checkMatches(ph, st)).length > 0, '誤りを見つけられない：#12 の電子を正孔にする（問題文に「+e の粒子（ホール）」はあるが、図 ai-hall-steady の引用は電子のまま）');
  const nx = structuredClone(pr.figures[1]); delete nx.example;
  ok((await checkMatches(ph, nx)).length > 0, '誤りを見つけられない：#12 の例の値なのに「数値は例」の説明が無い');
  const tr = structuredClone(pr.figures[3]); tr.sim.preset.metal = 1; tr.matches.find(m => m.param === 'metal').value = 1;
  ok((await checkFigure(tr)).length > 0, '誤りを見つけられない：#12 の発展のグラフを金属（近似を使えない条件）にする');
  const tr2 = structuredClone(pr.figures[3]); tr2.sim.preset.taum = 5; tr2.matches.find(m => m.param === 'taum').value = 5;
  ok((await checkFigure(tr2)).length > 0, '誤りを見つけられない：#12 の発展のグラフを τ_m/τ_H = 0.05 にする');
}
// #14（ATM-BHR-001）：E₁ は問題が指定する定数、遷移の始めと終わりは問題文、h・c は例
{
  const pa = find('ATM-BHR-001'), pr = JSON.parse(fs.readFileSync(path.join(root, 'content/proposals/ATM-BHR-001.json'), 'utf8'));
  for (const f of pr.figures) { const e = [...await checkMatches(pa, f), ...await checkFigure(f)]; ok(e.length === 0, `#14 ${f.id}：${e.join(' / ')}`); }
  const sw = structuredClone(pr.figures[0]); sw.sim.preset.ni = 2; sw.sim.preset.nf = 3; sw.matches[1].value = 2; sw.matches[2].value = 3;
  ok((await checkMatches(pa, sw)).length > 0, '誤りを見つけられない：#14 の遷移の始めと終わりを取り違える（3 → 2 を 2 → 3 に）');
  const e1 = structuredClone(pr.figures[0]); e1.sim.preset.E1 = 13.0; e1.matches[0].value = 13.0;
  ok((await checkMatches(pa, e1)).length > 0, '誤りを見つけられない：#14 の E₁ を問題の 13.6 eV と違う値にする');
  const io = structuredClone(pr.figures[2]); io.sim.preset.nf = 2; io.matches[2].value = 2;
  ok((await checkMatches(pa, io)).length > 0, '誤りを見つけられない：#14 のイオン化（n = ∞）を n = 2 にする');
  const ex = structuredClone(pr.figures[0]); delete ex.example;
  ok((await checkMatches(pa, ex)).length > 0, '誤りを見つけられない：#14 の h・c が例の値なのに説明が無い');
}
// #6（ELM-ACC-204）：L・C・V₀ は例、はじめの電流 0・切りかえは問題文。グラフは理想 LC のモデルの整合の検査も通る
{
  const pl = find('ELM-ACC-204'), pr = JSON.parse(fs.readFileSync(path.join(root, 'content/proposals/ELM-ACC-204.json'), 'utf8'));
  for (const f of pr.figures) { const e = [...await checkMatches(pl, f), ...await checkFigure(f)]; ok(e.length === 0, `#6 ${f.id}：${e.join(' / ')}`); }
  const nx = structuredClone(pr.figures[0]); delete nx.example;
  ok((await checkMatches(pl, nx)).length > 0, '誤りを見つけられない：#6 の L・C・V₀ が例の値なのに説明が無い');
  const iq = structuredClone(pr.figures[0]); iq.matches.find(m => m.param === 'I0').quote = 'はじめに電流 $I_0$ が流れていた';
  ok((await checkMatches(pl, iq)).length > 0, '誤りを見つけられない：#6 の問題文に無い初期条件の引用');
}
// #10（THM-KIN-207）：T・g・a は問題文、R は問題が指定する定数、気体の M は問題文。比べる 2000 K は例
{
  const pk = find('THM-KIN-207'), pr = JSON.parse(fs.readFileSync(path.join(root, 'content/proposals/THM-KIN-207.json'), 'utf8'));
  for (const f of pr.figures) { const e = [...await checkMatches(pk, f), ...await checkFigure(f)]; ok(e.length === 0, `#10 ${f.id}：${e.join(' / ')}`); }
  const r = structuredClone(pr.figures[0]); r.sim.preset.R = 8.314; r.matches.find(m => m.param === 'R').value = 8.314;
  ok((await checkMatches(pk, r)).length > 0, '誤りを見つけられない：#10 の R を問題指定の 8.31 と違う値にする');
  const t = structuredClone(pr.figures[0]); t.sim.preset.T = 300; t.matches.find(m => m.param === 'T').value = 300;
  ok((await checkMatches(pk, t)).length > 0, '誤りを見つけられない：#10 の T を引用「T=1000 K」と違う 300 K にする（引用の中の数と値を照合）');
  const aa = structuredClone(pr.figures[0]); aa.sim.preset.a = 64; aa.matches.find(m => m.param === 'a').value = 64;
  ok((await checkMatches(pk, aa)).length > 0, '誤りを見つけられない：#10 の a の 10 の累乗の取り違え（6.4×10⁶ m を 64×10⁶ m に）');
  const mm = structuredClone(pr.figures[0]); mm.sim.preset.M = 32; mm.matches.find(m => m.param === 'M').value = 32;
  ok((await checkMatches(pk, mm)).length > 0, '誤りを見つけられない：#10 の窒素（28）を 32 g/mol にする');
}
// #4（WAV-DOP-214）：D・V は問題文、v は (1) の答え、f₀ は 720 と v から計算した値。比べる D = 1 m は例
{
  const pd = find('WAV-DOP-214'), pr = JSON.parse(fs.readFileSync(path.join(root, 'content/proposals/WAV-DOP-214.json'), 'utf8'));
  for (const f of pr.figures) { const e = [...await checkMatches(pd, f), ...await checkFigure(f)]; ok(e.length === 0, `#4 ${f.id}：${e.join(' / ')}`); }
  const d = structuredClone(pr.figures[0]); d.sim.preset.D = 3.4; d.matches.find(m => m.param === 'D').value = 3.4;
  ok((await checkMatches(pd, d)).length > 0, '誤りを見つけられない：#4 の D = 34 m を 3.4 m にする');
  const f0 = structuredClone(pr.figures[0]); f0.sim.preset.f0 = 678; f0.matches.find(m => m.param === 'f0').value = 678;
  ok((await checkMatches(pd, f0)).length > 0, '誤りを見つけられない：#4 の f₀ を丸めた 678 Hz にする（720 と v から計算した値と違う）');
  const fx = structuredClone(pr.figures[0]); fx.matches.find(m => m.param === 'f0').formula = 'f_a*V/(V+v)'; fx.sim.preset.f0 = 720 * 340 / 360; fx.matches.find(m => m.param === 'f0').value = 720 * 340 / 360;
  ok((await checkMatches(pd, fx)).length > 0, '誤りを見つけられない：#4 の f₀ の式を誤る（近づく極限を遠ざかる式で書く）。式と値は合っていても、モデルの遠い極限が問題文の 720・640 Hz と合わない（expects）');
  const vx = structuredClone(pr.figures[0]); vx.sim.preset.vs = 25; vx.matches.find(m => m.param === 'vs').value = 25;
  ok((await checkMatches(pd, vx)).length > 0, '誤りを見つけられない：#4 の v を答えの 20 m/s と違う値にする');
}
// #9（THM-CYC-001）：比 2・2 は問題の図（q-cycle.svg の 2P₀・2V₀）、単原子分子は問題文、P₀・V₀ は例
{
  const pc = find('THM-CYC-001'), pr = JSON.parse(fs.readFileSync(path.join(root, 'content/proposals/THM-CYC-001.json'), 'utf8'));
  for (const f of pr.figures) { const e = [...await checkMatches(pc, f), ...await checkFigure(f)]; ok(e.length === 0, `#9 ${f.id}：${e.join(' / ')}`); }
  const r = structuredClone(pr.figures[0]); r.sim.preset.rP = 3; r.matches.find(m => m.param === 'rP').value = 3;
  ok((await checkMatches(pc, r)).length > 0, '誤りを見つけられない：#9 の圧力の比を問題の図（2P₀）と違う 3 にする');
  const q = structuredClone(pr.figures[0]); q.matches.find(m => m.param === 'rV').quote = '3V₀';
  ok((await checkMatches(pc, q)).length > 0, '誤りを見つけられない：#9 の問題の図に無い文字（3V₀）を引用する');
  const c = structuredClone(pr.figures[0]); c.sim.preset.cv = 2.5; c.matches.find(m => m.param === 'cv').value = 2.5;
  ok((await checkMatches(pc, c)).length > 0, '誤りを見つけられない：#9 の単原子分子を c_v = 5/2（2原子分子）にする');
}
ok(lastNumber('g=9.8\\,\\mathrm{m/s^2}') === 9.8 && lastNumber('コンデンサー C$_2$') === null, '単位の中の数（s^2）と添字（C₂）は数として読まない');
{
  const pl = find('ELM-ACC-204'), pr = JSON.parse(fs.readFileSync(path.join(root, 'content/proposals/ELM-ACC-204.json'), 'utf8'));
  const f = structuredClone(pr.figures[0]); const m = f.matches.find(x => x.param === 'I0'); m.value = 0; delete m.numeric; f.sim.preset.I0 = 0;
  ok(pr.figures[0].matches.find(x => x.param === 'I0').numeric === false, '#6 の I₀ = 0 の引用「t=0 にスイッチを閉じて」は値そのものでないので numeric: false と明示');
}
ok(lastNumber('E_1\\fallingdotseq13.6\\,\\mathrm{eV}') === 13.6 && Math.abs(lastNumber('h=6.4\\times10^{-34}') - 6.4e-34) < 1e-46 && lastNumber('水素') === null, '引用の中の数を読む（10 の累乗を含む）');
ok(unitScale('×10⁻³⁴ J·s') === 1e-34 && unitScale('eV') === 1 && unitScale('×10¹⁴ Hz') === 1e14, '登録簿の単位の倍率');
console.log(`matches.test：${passed} 件 OK、${failed} 件 NG（わざと誤らせた対応 ${cases.length} 件）`);
process.exit(failed ? 1 : 0);
