// ホール効果のモデル elm.hall のテスト（v0.7.3・Phase 2-4 第2段階。設計 docs/phase2-4_stage2_design.md §3-2・§4）
//   定常モデルと過渡モデルを別々のテスト対象にする
//   A. 定常：符号の表の5行（I・B・キャリアの符号を独立に与える）、力のつり合い、V = −IB/(qnd)、過渡の条件（τ_m・τ_H・金属）に左右されない
//   B. 過渡（発展・一次遅れ近似）：極限（t = 0・t → ∞）、単調性、過減衰近似 v_y = (τ_m/m)F_y、dE/dt と v_y の比、
//      慣性を残した解析解と数値解（RK4）の一致、誤差の上界（基準 |A|・t ≥ t*）、t < t* の扱い、τ_H を変えたときのふるまい
//   C. 表示の制御：近似を使えない条件（ε > 0.01・金属）ではグラフ・数値を出さない、発展の注記、面電荷密度を出さない
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
import model, { steady, quantitative, tStar, E as e, EPS_MAX } from '../js/sim/models/electromagnetism/hall.js';
import { resolveScene } from '../js/sim/scene.js';
import { plotData } from '../js/sim/plot/data.js';
import { plotSVG } from '../js/sim/plot/svgplot.js';
import { renderSceneFigure } from '../js/figs/index.js';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const sims = Object.fromEntries(JSON.parse(fs.readFileSync(path.join(root, 'content/simulations.json'), 'utf8')).simulations.map(s => [s.id, s]));
let failed = 0, passed = 0;
const ok = (c, m) => { if (!c) { failed++; console.log('✗', m); } else passed++; };
const rel = (a, b, r = 1e-12) => Math.abs(a - b) <= r * Math.max(Math.abs(a), Math.abs(b), 1e-300);
const base = { s: -1, I: 1, B: 0.5, n: 1e22, w: 10, d: 1, mu: 0.1, tauH: 100, taum: 0.1, metal: 0 };
const P = (o = {}) => ({ ...base, ...o });
const sg = Math.sign;

// ---------- A. 定常モデル ----------
// 符号の表（設計書 §3-2）：s, I, B → v_x, F_y(0)・v_y の向き, E_y,∞, 電位の高い面
const TABLE = [
  [-1, +1, +1, -1, -1, -1, 'w'],
  [-1, +1, -1, -1, +1, +1, '0'],
  [+1, +1, +1, +1, -1, +1, '0'],
  [+1, +1, -1, +1, +1, -1, 'w'],
  [-1, -1, +1, +1, +1, +1, '0'],
];
for (const [s, I, B, svx, sF, sE, high] of TABLE) {
  const p = P({ s, I, B: 0.5 * B }), S = steady(p);
  const tag = `符号の表 s=${s} I=${I} B=${B}`;
  ok(sg(S.vx) === svx, `${tag}：v_x の向き`);
  ok(sg(S.FB) === sF, `${tag}：はじめの横向きの力（ローレンツ力）の向き`);
  ok(sg(model.at(p, 0).vy) === sF, `${tag}：はじめの横速度の向き＝力の向き`);
  ok(sg(S.Ey) === sE, `${tag}：定常のホール電場の向き`);
  ok(S.high === high, `${tag}：電位の高い面 ${S.high}`);
  ok(rel(S.V, -p.I * p.B / (S.q * p.n * p.d * 1e-3)), `${tag}：V(w) − V(0) = −IB/(qnd)`);
  ok(S.Fy === 0 && S.vy === 0 && rel(S.FE, -S.FB), `${tag}：定常で横向きの力がつり合い、横速度 0`);
  ok(rel(S.VH, Math.abs(p.I * p.B) / (e * p.n * p.d * 1e-3)), `${tag}：V_H = IB/(end)`);
}
{
  // キャリアの符号の反転（I・B は同じ）：v_x と E_y が反転、曲がる向き（v_y・F_y）は同じ。同じ面に逆符号の電荷
  const a = steady(P({ s: -1 })), b = steady(P({ s: 1 }));
  ok(sg(a.vx) === -sg(b.vx) && sg(a.Ey) === -sg(b.Ey) && sg(a.FB) === sg(b.FB) && a.collect === b.collect, 'キャリアの符号の反転：v_x・E_y が反転し、曲がる向きと集まる面は同じ');
  ok(rel(model.at(P({ s: -1 }), 0).vy, model.at(P({ s: 1 }), 0).vy), 'キャリアの符号の反転：はじめの横速度は同じ（式から）');
  // B の反転：F・v_y・E が反転、v_x は同じ
  const c = steady(P({ B: -0.5 }));
  ok(rel(c.vx, a.vx) && sg(c.FB) === -sg(a.FB) && sg(c.Ey) === -sg(a.Ey), 'B の反転：v_x は同じで、力と電場が反転');
  // 定常は過渡の条件に左右されない
  for (const o of [{ metal: 1 }, { taum: 100, tauH: 1 }, { tauH: 1000 }, { mu: 5 }]) {
    const x = steady(P(o));
    ok(JSON.stringify(x) === JSON.stringify(a), `定常モデルは ${JSON.stringify(o)} に左右されない`);
  }
  // B → 0、n → 大で V_H → 0
  ok(steady(P({ B: 0 })).VH === 0 && steady(P({ n: 1e30 })).VH < steady(P()).VH * 1e-7, 'B = 0 で V_H = 0、n が大きいと V_H は小さい');
}
// 定常の図：τ_m・τ_H・金属に左右されない（同じ SVG）
for (const stage of ['initial', 'steady']) {
  const fig = async (o) => (await renderSceneFigure(sims, { sim: { id: 'elm.hall', preset: P(o) }, figure: { type: 'field-motion', stage } })).out.svg;
  const ref = await fig({});
  for (const o of [{ metal: 1 }, { taum: 100, tauH: 1 }, { tauH: 1 }]) ok(await fig(o) === ref, `定常の図（${stage}）は ${JSON.stringify(o)} でも同じ`);
}

// ---------- B. 過渡モデル（発展） ----------
for (const [s, I, B] of TABLE.map(r => r.slice(0, 3))) {
  const p = P({ s, I, B: 0.5 * B }), S = steady(p), tH = p.tauH * 1e-12, tag = `過渡 s=${s} I=${I} B=${B}`;
  const q = s * e, m = e * p.taum * 1e-12 / p.mu;   // τ_m と μ から決まる質量
  const z = model.at(p, 0);
  ok(z.Ey === 0 && rel(z.Fy, -q * S.vx * p.B), `${tag}：t = 0 で E_y = 0、横向きの力はローレンツ力だけ`);
  const inf = model.at(p, 60 * tH);
  ok(rel(inf.Ey, S.Ey, 1e-12) && Math.abs(inf.Fy) <= 1e-12 * Math.abs(z.Fy) && Math.abs(inf.vy) <= 1e-12 * Math.abs(z.vy), `${tag}：t → ∞ で E_y → v_x B、F_y → 0、v_y → 0`);
  let prev = null, mono = true, ratio = null, ratioOK = true, odOK = true, signOK = true;
  for (let k = 0; k <= 200; k++) {
    const t = 8 * tH * k / 200, st = model.at(p, t);
    if (Math.abs(st.vy - (p.taum * 1e-12 / m) * st.Fy) > 1e-12 * Math.abs(z.vy)) odOK = false;          // v_y = (τ_m/m) F_y
    if (st.vy !== 0 && sg(st.vy) !== sg(st.Fy)) signOK = false;
    if (sg(st.Ey) !== 0 && sg(st.Ey) !== sg(S.Ey)) signOK = false;
    if (prev && !(Math.abs(st.Ey) >= Math.abs(prev.Ey) && Math.abs(st.Fy) <= Math.abs(prev.Fy) && Math.abs(st.vy) <= Math.abs(prev.vy))) mono = false;
    const dEdt = S.Ey / tH * Math.exp(-t / tH);
    if (Math.abs(st.vy) > 1e-200) { const r = dEdt / st.vy; if (ratio == null) ratio = r; else if (!rel(r, ratio, 1e-9)) ratioOK = false; }
    prev = st;
  }
  ok(odOK, `${tag}：過減衰近似 v_y = (τ_m/m) q(E_y − v_x B) がすべての時刻で成り立つ`);
  ok(signOK, `${tag}：v_y はいつも F_y と同じ向き、E_y の向きは変わらない`);
  ok(mono, `${tag}：|E_y| は単調に増え、|F_y|・|v_y| は単調に減る`);
  ok(ratioOK && rel(ratio, -m / (q * p.taum * 1e-12 * tH), 1e-9), `${tag}：dE_y/dt と v_y の比が時間によらず −m/(qτ_mτ_H)（${ratio}）`);
}
// 慣性を残した解：解析式と数値解（RK4）が一致する
function rk4(p, tEnd, h) {
  const tm = p.taum * 1e-12, S = steady(p), q = Math.sign(p.s) * e, m = e * tm / p.mu;
  const f = (t, v) => (q * (model.at(p, t).Ey - S.vx * p.B)) / m - v / tm;
  let v = 0, t = 0, worst = 0, A = Math.abs(model.at(p, 0).vy);
  while (t < tEnd - 1e-30) {
    const k1 = f(t, v), k2 = f(t + h / 2, v + h * k1 / 2), k3 = f(t + h / 2, v + h * k2 / 2), k4 = f(t + h, v + h * k3);
    v += h * (k1 + 2 * k2 + 2 * k3 + k4) / 6; t += h;
    worst = Math.max(worst, Math.abs(v - model.at(p, t).vyi) / A);
  }
  return worst;
}
for (const o of [{ taum: 0.1 }, { taum: 1 }, { taum: 5, s: 1, B: -0.3 }, { taum: 50, tauH: 100 }, { taum: 100, tauH: 100 }]) {
  const p = P(o), h = p.taum * 1e-12 / 40;
  const worst = rk4(p, Math.min(3 * p.tauH * 1e-12, 4000 * p.taum * 1e-12 * 40 / 40), h);
  ok(worst < 1e-7, `慣性を残した解の解析式と数値解（RK4）の差 ${worst.toExponential(2)}（${JSON.stringify(o)}。ε = 1 の極限の式も含む）`);
  const z = model.at(p, 0);
  ok(z.vyi === 0, `慣性を残した解は v_y(0) = 0（${JSON.stringify(o)}）`);
}
// 誤差の上界：基準 |A|（過減衰近似の v_y(0)）、t ≥ t* = τ_m ln(τ_H/τ_m) で |v_y^慣性 − v_y^近似| ≤ 2ε/(1−ε)。t < t* は除外
for (const eps of [0.001, 0.003, 0.01]) {
  const p = P({ taum: 100 * eps, tauH: 100 }), tH = 100e-12, ts = tStar(p), A = Math.abs(model.at(p, 0).vy);
  const bound = 2 * eps / (1 - eps);
  ok(rel(ts, p.taum * 1e-12 * Math.log(1 / eps), 1e-12), `ε = ${eps}：t* = τ_m ln(1/ε) = ${(ts / tH).toPrecision(3)} τ_H`);
  let worst = 0, early = true, prevAbs = 0;
  for (let k = 0; k <= 4000; k++) {
    const t = ts * k / 4000, st = model.at(p, t);
    // t < t*：許容差は適用しない。単調な立ち上がり・向き・|A| を超えない、だけを確かめる
    if (!(Math.abs(st.vyi) >= prevAbs - 1e-15 * A && (st.vyi === 0 || sg(st.vyi) === sg(st.Fy)) && Math.abs(st.vyi) <= A * (1 + 1e-12))) early = false;
    prevAbs = Math.abs(st.vyi);
  }
  for (let k = 0; k <= 4000; k++) { const t = ts + (12 * tH - ts) * k / 4000, st = model.at(p, t); worst = Math.max(worst, Math.abs(st.vyi - st.vy) / A); }
  ok(early, `ε = ${eps}：t < t* で慣性を残した解は 0 から単調に立ち上がり、向きは力と同じ、|A| を超えない`);
  ok(worst <= bound, `ε = ${eps}：t ≥ t* で誤差 ${worst.toPrecision(3)} ≤ 2ε/(1−ε) = ${bound.toPrecision(3)}（基準 |A|）`);
  ok(worst >= 0.5 * eps, `ε = ${eps}：誤差は ε の程度（${worst.toPrecision(3)}。上界がゆるすぎない）`);
  const e0 = Math.abs(model.at(p, 0).vyi - model.at(p, 0).vy) / A;
  ok(e0 === 1, `ε = ${eps}：t = 0 では近似の誤差が 100%（だから t* より前を誤差の評価から外す）`);
}
// τ_H を変えたとき：大きいほど立ち上がりが遅い、定常値は同じ、ε と適用範囲が変わる
{
  const ts = [20, 100, 500].map(tauH => P({ tauH, taum: 0.5 }));
  const t = 50e-12;
  const Es = ts.map(p => Math.abs(model.at(p, t).Ey));
  ok(Es[0] > Es[1] && Es[1] > Es[2], `τ_H が大きいほど、同じ時刻の電場は小さい（立ち上がりが遅い）${Es.map(x => x.toPrecision(3))}`);
  ok(ts.every(p => rel(model.at(p, 80 * p.tauH * 1e-12).Ey, steady(p).Ey, 1e-12)) && ts.every(p => rel(steady(p).Ey, steady(ts[0]).Ey)), 'τ_H によらず定常値は同じ');
  ok(ts.every(p => rel(model.at(p, p.tauH * 1e-12).Er, 1 - Math.exp(-1), 1e-12)), 't = τ_H で E/E_∞ = 1 − 1/e（τ_H の意味）');
  ok(!quantitative(ts[0]).ok && quantitative(ts[1]).ok && quantitative(ts[2]).ok, `τ_m = 0.5 ps のとき、τ_H = 20 ps（ε = 0.025）は適用範囲外、100・500 ps は範囲内`);
  ok(rel(quantitative(ts[1]).eps, 0.005) && rel(quantitative(ts[2]).eps, 0.001), 'ε = τ_m/τ_H');
  // 形は t/τ_H と ε だけで決まる
  const a = model.at(P({ tauH: 100, taum: 0.1 }), 37e-12), b = model.at(P({ tauH: 200, taum: 0.2 }), 74e-12);
  ok(rel(a.Er, b.Er, 1e-12) && rel(a.vr, b.vr, 1e-12) && rel(a.vir, b.vir, 1e-12), '形は t/τ_H と ε だけで決まる');
}

// ---------- C. 表示の制御 ----------
{
  ok(quantitative(P({ metal: 1 })).ok === false && quantitative(P({ taum: 1.01, tauH: 100 })).ok === false && quantitative(P({ taum: 1, tauH: 100 })).ok === true, `適用の条件：金属は不可、ε > ${EPS_MAX} は不可、ε = ${EPS_MAX} は可`);
  const spec = { x: 'tau', y: ['Er', 'vr'] };
  for (const [o, blocked] of [[{}, false], [{ metal: 1 }, true], [{ taum: 5, tauH: 100 }, true], [{ taum: 0.5, tauH: 20 }, true], [{ taum: 0.5, tauH: 100 }, false]]) {
    const sc = await resolveScene(sims, { id: 'elm.hall', preset: P(o) });
    const d = plotData(sc, spec);
    const svg = plotSVG(d);
    ok(!!d.blocked === blocked, `${JSON.stringify(o)}：グラフを${blocked ? '出さない' : '出す'}`);
    ok(blocked ? d.series.length === 0 && !/polyline/.test(svg) && /data-blocked="1"/.test(svg) && !/\d\.\d/.test(svg.replace(/aria-label="[^"]*"|viewBox="[^"]*"|width="[^"]*"|height="[^"]*"|x="[^"]*"|y="[^"]*"/g, '')) : d.series.length === 2 && /polyline/.test(svg), `${JSON.stringify(o)}：${blocked ? 'グラフも数値も描かない' : '線を描く'}`);
    ok(d.notice && d.notice.startsWith('発展：'), `${JSON.stringify(o)}：発展の注記がつく`);
    if (blocked) ok(/金属|τ_m/.test(d.blocked), `${JSON.stringify(o)}：理由が出る（定性的な説明と定量的な予測を分ける）`);
  }
  // 比べる条件の一部が範囲外でも出さない
  const sc = await resolveScene(sims, { id: 'elm.hall', preset: P() });
  const { variantScene } = await import('../js/sim/scene.js');
  const v = await variantScene(sims, sc, { metal: 1 });
  ok(!!plotData(sc, { x: 'tau', y: ['Er'], compare: [{ preset: { metal: 1 } }] }, { variants: [v] }).blocked, '比べる条件に金属があれば出さない');
  // 定常の量だけのグラフは advanced ではない：注記も制御もしない（τ はモデルの時間だが、x 軸だけでは制御しない）
  ok(!sims['elm.hall'].advanced.observables.includes('vx'), 'v_x（定常の量）は発展の量ではない');
  // 面電荷密度を出さない
  const keys = [...Object.keys(model.at(P(), 1e-11)), ...Object.keys(steady(P())), ...Object.keys(model.measures(P())), ...Object.keys(sims['elm.hall'].observables)];
  ok(!keys.some(k => /sigma|density|surface|面密度/i.test(k)), `出力に面電荷密度が無い（${keys.join('・')}）`);
  // v0.7.5：一覧・プレーヤーで遊べる（status: ready）。プレーヤーでも発展の注意を出し、近似を使えない条件では時間変化のグラフを止める（tests/sim_s2_ready.test.mjs・tests/e2e_sim_s2.mjs）
  ok(sims['elm.hall'].status === 'ready' && !!sims['elm.hall'].advanced.notice, 'elm.hall は遊べるシミュレーション（status: ready）で、発展の注意を持つ');
}

console.log(`hall.test：${passed} 件 OK、${failed} 件 NG`);
process.exit(failed ? 1 : 0);
