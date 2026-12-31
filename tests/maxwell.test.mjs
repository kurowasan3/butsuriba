// 気体分子の速さの分布 thermo.maxwell のテスト（v0.7.3・Phase 2-4 第2段階。設計 docs/phase2-4_stage2_design.md §3-6）
//   1. 確率密度が非負、全体の面積が 1（数値積分の刻みを変えても一致）
//   2. 代表的な速さ：式の値＝分布からの数値（最大の位置・平均・二乗平均の平方根）。刻みを変えても一致。v_p < v̄ < v_rms、比 √2 : √(8/π) : √3
//   3. 温度・分子量：代表値は √(T/M) に比例、温度が上がると分布が広がり山が低くなる、分子量が大きいと速さが小さい
//   4. 確率密度の高さと確率の区別：単位 s/m、範囲の割合＝面積（累積の差）、高さ×幅は狭い範囲でだけ割合に近い、高さは単位を変えると変わる
//   5. 速さの分布と速度の成分の分布の区別：f(v) = 4πv² g(v_x)g(v_y)g(v_z)|_{|v|=v}、成分の分布は 0 で最大・平均 0
//   6. わざと誤らせた分布（v² を落とす・正規化しない・代表値の取り違え・g/mol を kg/mol にし忘れ・負の値）を整合の検査（CI と同じ）が見つける
//   7. 脱出速度より速い割合：解析式＝数値積分、温度・分子量で単調。#10 の M_min・保てる気体
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
import model, { speeds, density, above, logAbove, cumulative, distribution, consistency, erfc, erfcx, escape } from '../js/sim/models/thermo/maxwell.js';
import { resolveScene, variantScene } from '../js/sim/scene.js';
import { plotData } from '../js/sim/plot/data.js';
import { plotSVG } from '../js/sim/plot/svgplot.js';
import { toModel, merge } from '../js/sim/core/params.js';
import { PHYS } from '../js/sim/core/constants.js';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const sims = Object.fromEntries(JSON.parse(fs.readFileSync(path.join(root, 'content/simulations.json'), 'utf8')).simulations.map(s => [s.id, s]));
let failed = 0, passed = 0;
const ok = (c, m) => { if (!c) { failed++; console.log('✗', m); } else passed++; };
const rel = (a, b, r) => Math.abs(a - b) <= r * Math.max(Math.abs(a), Math.abs(b), 1e-300);
const sim = sims['thermo.maxwell'];
const P = (o = {}) => toModel(sim, { ...merge(sim), ...o });
// シンプソン則（偶数分割）で ∫₀^{vmax} g(v) dv
const simpson = (g, a, b, n) => { const h = (b - a) / n; let s = g(a) + g(b); for (let k = 1; k < n; k++) s += (k % 2 ? 4 : 2) * g(a + k * h); return s * h / 3; };

const CASES = [{}, { T: 1000, M: 2 }, { T: 1000, M: 28 }, { T: 400, M: 44 }, { T: 20, M: 4 }, { T: 5000, M: 300 }];
// 1・2. 正規化と代表値（刻みを変えて）
for (const o of CASES) {
  const p = P(o), S = speeds(p), vmax = 12 * S.vp, tag = JSON.stringify(o);
  const res = [200, 2000, 20000].map(n => ({ n, I0: simpson(v => density(p, v), 0, vmax, n), I1: simpson(v => v * density(p, v), 0, vmax, n), I2: simpson(v => v * v * density(p, v), 0, vmax, n) }));
  ok(res.every(r => Math.abs(r.I0 - 1) < 1e-6), `${tag}：全体の面積 = 1（刻み ${res.map(r => `${r.n}: ${(r.I0 - 1).toExponential(1)}`).join('、')}）`);
  ok(res.every(r => rel(r.I1, S.vmean, 1e-6) && rel(Math.sqrt(r.I2), S.vrms, 1e-6)), `${tag}：数値の平均・二乗平均の平方根が式の v̄・v_rms と一致（どの刻みでも）`);
  ok(Math.abs(res[2].I0 - res[1].I0) < 1e-9 && Math.abs(res[1].I1 - res[2].I1) < 1e-9 * S.vmean, `${tag}：刻みを細かくしても値が変わらない（収束している）`);
  // 最大の位置（細かい格子）
  let best = 0, vb = 0;
  for (let k = 0; k <= 200000; k++) { const v = 4 * S.vp * k / 200000, d = density(p, v); if (d > best) { best = d; vb = v; } }
  ok(Math.abs(vb - S.vp) <= 4 * S.vp / 200000, `${tag}：分布の最大の位置 = v_p = √(2RT/M)`);
  ok(S.vp < S.vmean && S.vmean < S.vrms, `${tag}：v_p < v̄ < v_rms`);
  ok(rel(S.vmean / S.vp, 2 / Math.sqrt(Math.PI), 1e-12) && rel(S.vrms / S.vp, Math.sqrt(1.5), 1e-12), `${tag}：比 v_p : v̄ : v_rms = √2 : √(8/π) : √3`);
  const d = distribution(p);
  ok(d.f.every(x => x >= 0) && d.f[0] === 0, `${tag}：確率密度は非負（v = 0 で 0）`);
  ok(consistency(d, p).length === 0, `${tag}：整合の検査（CI と同じ）を通る ${consistency(d, p).join(' / ')}`);
  ok(d.P.every((x, k) => k === 0 || x >= d.P[k - 1]) && Math.abs(d.P[0]) < 1e-7 && d.P[d.P.length - 1] > 0.999, `${tag}：累積の割合は 0 から単調に増える`);
}
// 3. 温度と分子量
{
  const a = P({ T: 300, M: 28 }), b = P({ T: 1200, M: 28 }), c = P({ T: 300, M: 112 });
  ok(['vp', 'vmean', 'vrms'].every(k => rel(speeds(b)[k], 2 * speeds(a)[k], 1e-12) && rel(speeds(c)[k], speeds(a)[k] / 2, 1e-12)), '代表値は √(T/M) に比例：温度 4 倍で 2 倍、分子量 4 倍で 1/2');
  ok(rel(density(b, speeds(b).vp), density(a, speeds(a).vp) / 2, 1e-12), '温度 4 倍で山の高さ（v_p での確率密度）は 1/2（面積 1 のまま広がる）');
  const width = (p) => { const S = speeds(p), half = density(p, S.vp) / 2; let lo = 0, hi = 0; for (let k = 0; k <= 100000; k++) { const v = 5 * S.vp * k / 100000; if (density(p, v) >= half) { if (!lo) lo = v; hi = v; } } return hi - lo; };
  ok(rel(width(b), 2 * width(a), 1e-3), `温度 4 倍で分布の幅（半値幅）は 2 倍（${width(a).toFixed(1)} → ${width(b).toFixed(1)} m/s）`);
  ok(above(b, 1000) > above(a, 1000) && above(c, 1000) < above(a, 1000), '温度が高いほど、分子量が小さいほど、ある速さより速い分子の割合が大きい');
  ok(rel(speeds(P({ T: 300, M: 28, R: PHYS.R })).vrms, Math.sqrt(3 * PHYS.R * 300 / 0.028), 1e-12), 'R は共通の定数を使える（問題が R = 8.31 と指定すれば上書き）');
}
// 4. 確率密度の高さと確率
{
  const p = P({ T: 300, M: 2 }), S = speeds(p);
  ok(sim.observables.f === 's/m' && sim.labels.f.includes('確率ではない'), '縦軸の単位は s/m（1 m/s あたり）で、ラベルに「高さは確率ではない」');
  const v1 = 0.8 * S.vp, v2 = 1.3 * S.vp, area = simpson(v => density(p, v), v1, v2, 2000);
  ok(rel(area, cumulative(p, v2) - cumulative(p, v1), 1e-6), `速さが v₁〜v₂ の分子の割合＝面積＝累積の差（${area.toFixed(4)}）`);
  const fp = density(p, S.vp);
  ok(Math.abs(fp * 1 - (cumulative(p, S.vp + 0.5) - cumulative(p, S.vp - 0.5))) < 1e-6 && Math.abs(fp * 1000 - (cumulative(p, S.vp + 500) - cumulative(p, S.vp - 500))) > 0.02,
    '高さ×幅は幅が狭いときだけ割合に近い（1 m/s 幅では一致、1000 m/s 幅では違う）');
  const sc = await resolveScene(sims, { id: 'thermo.maxwell', preset: { T: 300, M: 28 } });
  const pd = plotData(sc, { x: 'v', y: ['f'], annotate: [{ kind: 'area', at: [300, 600] }] });
  ok(pd.annotations[0].meaning && pd.annotations[0].meaning.key === 'P' && rel(pd.annotations[0].meaning.value, cumulative(sc.p, 600) - cumulative(sc.p, 300), 2e-4), `グラフの面積の注記 = 割合 P の変化（${pd.annotations[0].meaning.value.toFixed(4)}）`);
}
// 5. 速さの分布と速度の成分の分布
{
  const p = P(), m = p.M * 1e-3, kT = p.R * p.T;   // 1 mol あたり：m → M、k → R
  const g1 = (vx) => Math.sqrt(m / (2 * Math.PI * kT)) * Math.exp(-m * vx * vx / (2 * kT));   // 成分の分布（ガウス分布）
  ok([100, 400, 900].every(v => rel(density(p, v), 4 * Math.PI * v * v * g1(v / Math.sqrt(3)) ** 3, 1e-12)), 'f(v) = 4πv² × g(v_x)g(v_y)g(v_z)（成分の分布の積を、同じ速さの球面で集めたもの）');
  ok(g1(0) > g1(100) && Math.abs(simpson(v => v * g1(v), -3000, 3000, 4000)) < 1e-9 && density(p, 0) === 0, '成分の分布は 0 で最大・平均 0。速さの分布は 0 で 0（別の量）');
  ok(model.validity().some(v => v.includes('速さ') && v.includes('成分') && v.includes('別')) && sim.note.includes('速度ベクトル'), 'モデルの注意と登録簿に「速さの分布で、速度の成分の分布とは別」');
}
// 6. わざと誤らせた分布を見つける
{
  const p = P({ T: 1000, M: 28 }), d = distribution(p), S = speeds(p);
  const bad = (mut) => { const x = structuredClone(d); mut(x); return consistency(x, p); };
  const gauss = (v) => 2 * Math.sqrt(p.M * 1e-3 / (2 * Math.PI * p.R * p.T)) * Math.exp(-(p.M * 1e-3) * v * v / (2 * p.R * p.T));
  ok(bad(x => { x.f = x.v.map(gauss); x.P = x.v.map(v => simpson(gauss, 0, v || 1e-9, 50)); }).length > 0, 'v² を落とした分布（成分の分布の半分）を見つける');
  ok(bad(x => { x.f = x.f.map(y => 2 * y); }).some(e => e.includes('面積')), '正規化していない分布（2 倍）を見つける');
  ok(bad(x => { [x.vmean, x.vrms] = [x.vrms, x.vmean]; }).length > 0, '平均の速さと二乗平均の平方根を取り違えたデータを見つける');
  ok(bad(x => { x.vp = Math.sqrt(2 * p.R * p.T / p.M); }).length > 0, 'g/mol を kg/mol に直し忘れた代表値（√1000 倍ずれる）を見つける');
  ok(bad(x => { x.f[100] = -1e-6; }).some(e => e.includes('負')), '負の確率密度を見つける');
  ok(bad(x => { x.vp = S.vrms; x.vrms = S.vp; }).length > 0, '最も多い速さを v_rms と取り違えたデータを見つける');
  ok(bad(x => { x.P = x.P.map(y => y * 0.9); }).some(e => e.includes('累積')), '確率密度と合わない累積の割合を見つける');
}
// 7. 脱出速度より速い割合と #10
{
  const p = P({ T: 1000, M: 2 }), ve = escape(p);
  ok(rel(ve, Math.sqrt(2 * 9.8 * 6.4e6), 1e-12), `地球の脱出速度 √(2ga) = ${ve.toFixed(0)} m/s`);
  ok(rel(above(p, ve), simpson(v => density(p, v), ve, 30 * speeds(p).vp, 20000), 1e-6), `v_e より速い割合：解析式 ${above(p, ve).toExponential(3)}＝数値積分`);
  ok([0.5, 1, 2, 3, 5, 8].every(x => Math.abs(erfc(x) - [0.4795001222, 0.1572992071, 0.004677734981, 2.209049700e-5, 1.537459794e-12, 1.122429718e-29][[0.5, 1, 2, 3, 5, 8].indexOf(x)]) <= 1.3e-7 * erfc(x)), 'erfc の相対誤差 1.3×10⁻⁷ 以下（裾の小さい割合も相対精度で）');
  ok(above(P({ T: 1500, M: 2 }), ve) > above(p, ve) && above(P({ T: 1000, M: 4 }), ve) < above(p, ve), '温度が高いと v_e より速い割合が増え、分子量が大きいと減る');
  // #10 の (3)(4)(5)：v_rms ≤ v_e/6 ⇔ M ≥ 54RT/(ga)
  const Mmin = (T, g, a) => 54 * 8.31 * T / (g * a) * 1e3;   // g/mol
  const me = Mmin(1000, 9.8, 6.4e6), mm = Mmin(400, 1.6, 1.7e6);
  ok(Math.abs(me - 7.15) < 0.01 && Math.abs(mm - 66.0) < 0.1, `M_min：地球 ${me.toFixed(2)}・月 ${mm.toFixed(1)} g/mol`);
  for (const [M, keepE, keepM] of [[2, false, false], [4, false, false], [28, true, false], [32, true, false], [44, true, false]]) {
    const e = model.measures(P({ T: 1000, M, R: 8.31, g: 9.8, a: 6.4 })), m = model.measures(P({ T: 400, M, R: 8.31, g: 1.6, a: 1.7 }));
    ok((e.ratio <= 1 / 6) === keepE && (m.ratio <= 1 / 6) === keepM, `M = ${M}：地球 v_rms/v_e = ${e.ratio.toFixed(3)}（${keepE ? '保てる' : '保てない'}）、月 ${m.ratio.toFixed(3)}（${keepM ? '保てる' : '保てない'}）`);
  }
}
// 8. 補集合の関係と、極めて小さい割合（桁落ち・アンダーフロー）
{
  const p = P({ T: 1000, M: 28 }), vp = speeds(p).vp;
  // P(v ≥ v_e) = 1 − F(v_e)：割合が小さくない範囲で、累積の数値積分（独立）と比べる
  for (const x of [0.5, 1, 1.5, 2, 3]) {
    const ve = x * vp, F = simpson(v => density(p, v), 0, ve, 20000);
    ok(Math.abs(above(p, ve) - (1 - F)) < 2e-7 && Math.abs(cumulative(p, ve) - F) < 2e-7, `x = v/v_p = ${x}：P(v ≥ v_e) = ${above(p, ve).toExponential(4)} ＝ 1 − F（数値積分）`);
  }
  // 裾の数値積分を、f(v_e) を外に出した形で（極めて小さくても相対精度で）独立に計算
  const tail = (ve) => { const lf0 = Math.log(density(p, ve)), Lw = 40 * vp * vp / ve + 8 * vp; return { ln: lf0 + Math.log(simpson(v => Math.exp(Math.log(density(p, v)) - lf0), ve, ve + Lw, 40000)) }; };
  for (const x of [3, 6, 10, 14.54, 20, 25]) {
    const ve = x * vp, t = tail(ve), la = logAbove(p, ve);
    ok(Math.abs(la - t.ln) < 1e-6 * Math.abs(t.ln) + 2e-7, `x = ${x}：ln P(v ≥ v_e) = ${la.toFixed(6)}、裾の数値積分 ${t.ln.toFixed(6)}（P ≈ 10^${(la / Math.LN10).toFixed(2)}）`);
    if (x <= 25) ok(Math.abs(above(p, ve) - Math.exp(t.ln)) <= 2e-7 * Math.exp(t.ln), `x = ${x}：above() の相対誤差 2×10⁻⁷ 以下（桁落ちなし）`);
  }
  // 1 − F を引き算で作ると、割合が小さいと桁落ちする（だからモデルは above() を直接使う）
  const ve6 = 6 * vp;
  ok(Math.abs((1 - cumulative(p, ve6)) - above(p, ve6)) / above(p, ve6) > 1e-3 && rel(model.measures({ ...p, g: ve6 ** 2 / 2 / (p.a * 1e6) }).frac, above(p, ve6), 1e-12),
    `x = 6：1 − F（引き算）の相対誤差は ${(Math.abs((1 - cumulative(p, ve6)) - above(p, ve6)) / above(p, ve6)).toExponential(1)} と大きいので、割合は above() で直接出す`);
  // 漸近展開（独立）：Q(x) ≈ e^{−x²}/√π · (2x + 1/x − 1/(2x³) + 3/(4x⁵) − 15/(8x⁷))
  for (const x of [10, 15, 25, 30, 100, 3000]) {
    const lnAsym = -x * x + Math.log((2 * x + 1 / x - 1 / (2 * x ** 3) + 3 / (4 * x ** 5) - 15 / (8 * x ** 7)) / Math.sqrt(Math.PI));
    ok(Math.abs(logAbove(p, x * vp) - lnAsym) < 3e-7, `x = ${x}：ln P と漸近展開の差 ${(logAbove(p, x * vp) - lnAsym).toExponential(1)}`);
  }
  ok(above(p, 30 * vp) === 0 && Number.isFinite(logAbove(p, 30 * vp)) && logAbove(p, 30 * vp) / Math.LN10 < -380, `x = 30 では割合（約 10^${(logAbove(p, 30 * vp) / Math.LN10).toFixed(0)}）が倍精度の範囲より小さく above() は 0 になるが、対数 log10frac は有限`);
  const mx = model.measures(P({ T: 10, M: 300, g: 30, a: 100 }));
  ok(mx.frac === 0 && Number.isFinite(mx.log10frac) && mx.log10frac < -1e6, `極端な条件（v_e/v_p ≈ ${(escape(P({ g: 30, a: 100 })) / speeds(P({ T: 10, M: 300 })).vp).toFixed(0)}）でも log10frac = ${mx.log10frac.toExponential(3)}（アンダーフローしない）`);
  ok([0, 0.3, 2, 8, 40].every(x => Math.abs(erfcx(x) - erfc(x) * Math.exp(x * x)) <= 1e-12 * erfcx(x) || x > 26), 'erfcx(x) = erfc(x)·e^{x²}（重なる範囲で一致）');
}
// グラフ：代表的な速さの縦線は同じ分布の場面から
{
  const sc = await resolveScene(sims, { id: 'thermo.maxwell', preset: { T: 1000, M: 28 } });
  const d = plotData(sc, { x: 'v', y: ['f'], annotate: [{ kind: 'mark', measure: 'vp' }, { kind: 'mark', measure: 'vmean' }, { kind: 'mark', measure: 'vrms' }] });
  const S = speeds(sc.p);
  ok(rel(d.annotations[0].value, S.vp, 1e-12) && rel(d.annotations[1].value, S.vmean, 1e-12) && rel(d.annotations[2].value, S.vrms, 1e-12), 'グラフの代表値の縦線＝場面の代表値');
  const svg = plotSVG(d);
  ok((svg.match(/data-ann="mark"/g) || []).length === 3 && svg.includes('最も多い速さ'), 'グラフに縦線3本と名前');
  const v2 = await variantScene(sims, sc, { T: 4000 });
  const dc = plotData(sc, { x: 'v', y: ['f'], compare: [{ preset: { T: 4000 }, label: '4000 K' }] }, { variants: [v2] });
  ok(dc.series.length === 2 && Math.max(...dc.series[1].ys) < Math.max(...dc.series[0].ys), '温度を比べるグラフ：高温の山は低く広い');
  let threw = false;
  try { plotData(sc, { x: 'v', y: ['f'], annotate: [{ kind: 'mark', measure: 'frac' }] }); } catch { threw = true; }
  ok(threw, '横軸と単位の違う測定値（割合）は縦線にできない');
  ok(sim.status === 'ready', 'thermo.maxwell は一覧・プレーヤーで遊べる（v0.7.5 から status: ready。params は解説の図のまま：tests/sim_s2_ready.test.mjs）');
}

console.log(`maxwell.test：${passed} 件 OK、${failed} 件 NG`);
process.exit(failed ? 1 : 0);
