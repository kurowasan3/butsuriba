// エネルギー準位のモデル atom.hydrogen と図 levels のテスト（v0.7.3・Phase 2-4 第2段階。設計 docs/phase2-4_stage2_design.md §3-3）
//   準位・遷移・光子・振動数・波長は、同じエネルギー状態のデータ（levels・transition）から作る
//   1. 同じ準位の間の吸収と放出：光子のエネルギーの大きさが等しく、ΔE の符号が逆
//   2. 準位の差が大きいほど、振動数が大きく波長が短い
//   3. はじめとあとの状態を入れかえると、矢印の向きと吸収・放出の分類が反転する
//   4. 準位の値（E₁）を変えると、矢印・光子のエネルギー・波長がすべて連動する
//   5. 存在しない準位への遷移、準位の差と合わない光子を CI（図の検査・場面の範囲）が見つける
//   ほか：E = hν = hc/λ、n → ∞ で E → 0、バルマー α、定数（h）を変えると波長だけ変わる、水素の式であることの表示
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
import model, { levels, transition, energy } from '../js/sim/models/atomic/hydrogen.js';
import { renderSceneFigure, FIGURE_TYPES } from '../js/figs/index.js';
import { resolveScene } from '../js/sim/scene.js';
import { toModel, merge } from '../js/sim/core/params.js';
import { PHYS } from '../js/sim/core/constants.js';
import { unitScale } from '../tools/check_scenes.mjs';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const sims = Object.fromEntries(JSON.parse(fs.readFileSync(path.join(root, 'content/simulations.json'), 'utf8')).simulations.map(s => [s.id, s]));
let failed = 0, passed = 0;
const ok = (c, m) => { if (!c) { failed++; console.log('✗', m); } else passed++; };
const rel = (a, b, r = 1e-12) => Math.abs(a - b) <= r * Math.max(Math.abs(a), Math.abs(b), 1e-300);
const sim = sims['atom.hydrogen'];
const P = (o = {}) => toModel(sim, { ...merge(sim), ...o });
const fig = async (o, opts = {}) => (await renderSceneFigure(sims, { sim: { id: 'atom.hydrogen', preset: o }, figure: { type: 'levels', ...opts } }));
const pairs = [];
for (let a = 1; a <= 7; a++) for (let b = 0; b <= 7; b++) if (a !== b) pairs.push([a, b]);

// 同じデータ：図の値＝モデルの値（transition・measures・profile）
for (const [ni, nf] of [[3, 2], [1, 0], [2, 5]]) {
  const r = await fig({ ni, nf }), t = transition(P({ ni, nf })), m = model.measures(P({ ni, nf })), st = model.profile(P({ ni, nf })).state;
  const F = r.out.facts;
  ok(JSON.stringify(F.t) === JSON.stringify(t), `${ni}→${nf}：図の遷移のデータ＝モデルの transition`);
  ok(rel(F.photon.E, m.Eph) && rel(F.photon.lam * 1e9, m.lam) && rel(F.photon.nu / 1e14, m.nu) && rel(st.lam, m.lam), `${ni}→${nf}：図の光子・振動数・波長＝モデルの measures・profile`);
  ok(r.check().length === 0, `${ni}→${nf}：図の検査を通る`);
}

// 1. 吸収と放出
for (const [a, b] of pairs.filter(([a, b]) => b !== 0)) {
  const up = transition(P({ ni: Math.min(a, b), nf: Math.max(a, b) })), dn = transition(P({ ni: Math.max(a, b), nf: Math.min(a, b) }));
  if (!(rel(up.Eph, dn.Eph) && rel(up.dE, -dn.dE) && up.kind === 'absorption' && dn.kind === 'emission' && rel(up.lam, dn.lam))) { ok(false, `吸収と放出 ${a}↔${b}`); }
}
ok(true, '同じ準位の間の吸収と放出：光子のエネルギー・波長が等しく、ΔE の符号が逆（すべての組）');

// 2. 準位の差が大きいほど振動数が大きく、波長が短い
{
  const ts = pairs.map(([ni, nf]) => transition(P({ ni, nf }))).sort((x, y) => x.Eph - y.Eph);
  let mono = true;
  for (let i = 1; i < ts.length; i++) if (ts[i].Eph > ts[i - 1].Eph * (1 + 1e-12) && !(ts[i].nu > ts[i - 1].nu && ts[i].lam < ts[i - 1].lam)) mono = false;
  ok(mono, `準位の差が大きいほど振動数が大きく波長が短い（${ts.length} 通りの遷移）`);
  ok(ts.every(t => rel(t.nu * t.lam, P().c * 1e8) && rel(t.Eph * P().e * 1e-19, P().h * 1e-34 * t.nu)), 'すべての遷移で E = hν、νλ = c');
}

// 3. 入れかえると矢印と分類が反転
for (const [ni, nf] of [[3, 2], [1, 4], [6, 2]]) {
  const a = (await fig({ ni, nf })).out.facts, b = (await fig({ ni: nf, nf: ni })).out.facts;
  const va = a.arrows.find(x => x.phys === 'transition'), vb = b.arrows.find(x => x.phys === 'transition');
  ok(Math.sign(va.vec[1]) === -Math.sign(vb.vec[1]) && a.t.kind !== b.t.kind && a.photon.dir !== b.photon.dir && rel(va.from[1], vb.from[1] + vb.vec[1]) && rel(vb.from[1], va.from[1] + va.vec[1]),
    `${ni}⇄${nf}：入れかえると矢印の向き・吸収と放出・光子の向きが反転し、始点と終点が入れかわる`);
}

// 4. E₁ を変えると連動（水素に似たイオン He⁺ の E₁ = 54.4 eV など）
for (const E1 of [13.6, 27.2, 54.4]) {
  const r = await fig({ E1, ni: 3, nf: 2 }), F = r.out.facts, k = E1 / 13.6, base = transition(P({ ni: 3, nf: 2 }));
  const a = F.arrows.find(x => x.phys === 'transition');
  ok(r.check().length === 0 && rel(a.vec[1], base.dE * k, 1e-12) && rel(F.photon.E, base.Eph * k, 1e-12) && rel(F.photon.lam, base.lam / k, 1e-12) && rel(F.levels[0].E, -E1),
    `E₁ = ${E1} eV：矢印の長さ・光子のエネルギーは E₁ に比例、波長は反比例、n = 1 の準位は −E₁`);
}
// 定数 h を変えると、光子のエネルギー（準位の差）は同じで、振動数・波長だけ変わる
{
  const a = transition(P({ h: 6.626 })), b = transition(P({ h: 6.63 }));
  ok(rel(a.Eph, b.Eph) && rel(b.lam / a.lam, 6.63 / 6.626, 1e-12) && rel(a.nu / b.nu, 6.63 / 6.626, 1e-12), 'h を変えると光子のエネルギーは同じで、波長は h に比例・振動数は反比例');
  ok(sim.params.h.constant && sim.params.c.constant && sim.params.e.constant && sim.params.E1.constant, 'h・c・e・E₁ は登録簿で定数（問題の指定で変える）');
}

// 5. CI が見つける
{
  let threw = false;
  try { await resolveScene(sims, { id: 'atom.hydrogen', preset: { ni: 9, nf: 1 } }); } catch { threw = true; }
  ok(threw, '存在しない準位（n = 9。描ける範囲の外）は場面を作る時点で止まる');
  threw = false;
  try { transition(P({ ni: 0, nf: 1 })); } catch { threw = true; }
  ok(threw, 'はじめの状態に n = ∞ は選べない');
  const T = FIGURE_TYPES.levels;
  const r = await fig({ ni: 3, nf: 2 });
  const bad = (mut) => { const out = { ...r.out, facts: structuredClone(r.out.facts) }; mut(out); return T.check(r.scene, out); };
  ok(bad(o => { o.facts.t.nf = 8; }).length > 0, '存在しない準位（図に無い n = 8）への遷移を見つける');
  ok(bad(o => { o.facts.photon.E = 2.0; }).length > 0, '準位の差と合わない光子（2.0 eV）を見つける');
  ok(bad(o => { o.facts.photon.lam = 600e-9; }).length > 0, '準位の差と合わない波長（600 nm）を見つける');
  ok(bad(o => { o.facts.photon.nu = 5e14; }).length > 0, '準位の差と合わない振動数を見つける');
}

// その他の物理
{
  const L = levels(P(), 7);
  ok(L.filter(l => !l.inf).every(l => rel(l.E, -13.6 / (l.n * l.n))) && L.find(l => l.inf).E === 0, 'E_n = −E₁/n²、n = ∞ で E = 0');
  ok(rel(energy(P(), 1000), -13.6e-6) && Math.abs(energy(P(), 1000)) < 1e-4, 'n が大きいと E → 0');
  const ion = transition(P({ ni: 1, nf: 0 }));
  ok(rel(ion.Eph, 13.6) && ion.kind === 'absorption' && ion.ionize, 'n = 1 からのイオン化に要する最小のエネルギーは E₁ = 13.6 eV');
  const ba = transition(P({ ni: 3, nf: 2 }));
  ok(Math.abs(ba.lam * 1e9 - 656.47) < 0.05 && rel(ba.Eph, 13.6 * 5 / 36), `バルマー α（3 → 2）：5E₁/36 = ${ba.Eph.toFixed(3)} eV、λ = ${(ba.lam * 1e9).toFixed(2)} nm（E₁ = 13.6 eV・h = 6.626×10⁻³⁴ J·s）`);
  const ly = transition(P({ ni: 2, nf: 1 }));
  ok(rel(ly.Eph, 13.6 * 3 / 4) && ly.lam < 400e-9, `ライマン α（2 → 1）：3E₁/4、紫外線（${(ly.lam * 1e9).toFixed(1)} nm）`);
  const none = transition(P({ ni: 2, nf: 2 }));
  ok(none.kind === 'none' && none.Eph === 0, '同じ準位（遷移なし）では光子なし');
  const r = await fig({ ni: 2, nf: 2 });
  ok(r.check().length === 0 && !r.out.facts.photon && !r.out.facts.arrows.length, '遷移なしの図に矢印・光子を描かない');
  // 水素の式であることを図と注意に出す（一般の原子にそのまま使えるように見せない）
  const svg = (await fig({})).out.svg;
  ok(svg.includes('水素原子') && svg.includes('ほかの原子') && model.validity().some(v => v.includes('ほかの原子')), '図とモデルの注意に「水素原子の式で、ほかの原子にはそのまま使えない」と出る');
  ok(sim.status === 'ready', 'atom.hydrogen は一覧・プレーヤーで遊べる（v0.7.5 から status: ready。params は解説の図のまま：tests/sim_s2_ready.test.mjs）');
}

// イオン化はふつうの遷移と区別する（n = ∞ は連続状態の下端）。再結合は扱わない
{
  const ion = await fig({ ni: 1, nf: 0 }, { ionization: true }), bound = await fig({ ni: 1, nf: 3 });
  const ai = ion.out.facts.arrows.find(x => x.phys === 'transition'), ab = bound.out.facts.arrows.find(x => x.phys === 'transition');
  ok(ion.out.facts.t.type === 'ionization' && ai.kind === 'ionization' && ab.kind === 'absorption' && bound.out.facts.t.type === 'bound', 'n = ∞ への遷移は「イオン化」、準位の間の吸収とは別の種類');
  ok(ion.out.svg.includes('最小') && ion.out.svg.includes('運動エネルギーが 0') && !bound.out.svg.includes('最小の光子'), 'イオン化の図は「必要な最小のエネルギー（電子の運動エネルギー 0）」と書く');
  ok(ion.out.svg.includes('data-phys="continuum"') && ion.out.svg.includes('連続状態'), 'E > 0 の連続状態を描く');
  const T = FIGURE_TYPES.levels;
  const out = { ...ion.out, facts: structuredClone(ion.out.facts) };
  out.facts.arrows.find(x => x.phys === 'transition').kind = 'absorption';
  ok(T.check(ion.scene, out).length > 0, 'イオン化をふつうの吸収として描いた図を見つける');
  let msg = '';
  try { transition(P({ ni: 0, nf: 1 })); } catch (e) { msg = e.message; }
  ok(msg.includes('再結合') && msg.includes('運動エネルギー'), `n = ∞ → 準位（再結合）は扱わない：${msg}`);
  let threw = false;
  try { await resolveScene(sims, { id: 'atom.hydrogen', preset: { ni: 0, nf: 1 } }); } catch { threw = true; }
  ok(threw, '場面の範囲でも ni = 0（n = ∞ から）は選べない');
}
// 単位：エネルギーは eV、h は J·s。振動数・波長の計算に eV → J（× e）が入っていることを、わざと誤らせたデータで確かめる
{
  const r = await fig({ ni: 3, nf: 2 }), T = FIGURE_TYPES.levels, F = r.out.facts.photon;
  const p = P(), h = p.h * 1e-34, c = p.c * 1e8, e = p.e * 1e-19;
  ok(rel(F.nu, F.E * e / h) && rel(F.lam, h * c / (F.E * e)), 'ν = E[eV]·e/h、λ = hc/(E[eV]·e)');
  const bad = (mut) => { const out = { ...r.out, facts: structuredClone(r.out.facts) }; mut(out.facts.photon); return T.check(r.scene, out); };
  ok(bad(ph => { ph.nu = ph.E / h; ph.lam = c / ph.nu; }).length > 0, 'eV を J に直し忘れた振動数（ν = E/h、E は eV のまま）を見つける');
  ok(bad(ph => { ph.lam = h * c / ph.E; }).length > 0, 'eV を J に直し忘れた波長（λ = hc/E）を見つける');
  ok(bad(ph => { ph.lam = h * c / (ph.E * e) * 1e9; }).length > 0, '波長を nm の数のまま m として扱ったデータを見つける');
  ok(bad(ph => { ph.nu = ph.E * e / (h * 1e34); ph.lam = c / ph.nu; }).length > 0, 'h の 10⁻³⁴ を忘れたデータを見つける');
  ok(Math.abs(F.lam * 1e9 - 656.5) < 0.5 && Math.abs(F.nu / 1e14 - 4.567) < 0.01, `単位をそろえた値：λ = ${(F.lam * 1e9).toFixed(1)} nm、ν = ${(F.nu / 1e14).toFixed(3)}×10¹⁴ Hz`);
  ok(r.out.svg.includes('モデルの値'), '波長は「モデルの値」と書く（ボーア模型の値を実測値と混同させない）');
}
// 定数の一元管理：登録簿の既定値（h・c・e）は共通の物理定数を有効数字4けたに丸めた値
{
  for (const [k, ref] of [['h', PHYS.h], ['c', PHYS.c], ['e', PHYS.e]]) {
    const d = sim.params[k], v = d.default * unitScale(d.unit);
    ok(Math.abs(v - ref) / ref < 5e-4 && +(+ref.toPrecision(4) / unitScale(d.unit)).toPrecision(4) === d.default, `${k} の既定値 ${d.default}（${d.unit}）＝共通の定数 ${ref} の4けた`);
  }
}
console.log(`levels.test：${passed} 件 OK、${failed} 件 NG`);
process.exit(failed ? 1 : 0);
