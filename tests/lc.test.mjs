// 理想 LC 回路のモデル elm.lc のテスト（v0.7.3・Phase 2-4 第2段階。設計 docs/phase2-4_stage2_design.md §3-5）
//   向きの約束：q は C₁ の電気量、i は C₁ が放電する向きが正 → i = −dQ/dt（Q = q₁ + q₂）
//   1. i = −dQ/dt（数値微分）、切りかえの前後も
//   2. 電気量と電流の位相差：電流は電気量より 1/4 周期遅れる（この向きの約束で）。電気量が最大 ⇔ 電流 0、電流が最大 ⇔ 電気量 0
//   3. 静電エネルギー＋磁気エネルギーが一定（切りかえの前後も）
//   4. 初期条件（V₀・I₀）を変えると、波形・エネルギー・位相が一貫して変わる
//   5. 切りかえ：電流最大（q = 0）の瞬間につなぐ。電荷・電流が連続、T' = 2π√(2LC)、V' = V₀/√2
//   6. 理想 LC と RLC を混同しない（減衰しない・抵抗のパラメータが無い・別のモデル）
//   7. 符号を反転させた電流・エネルギーを入れかえたデータを、整合の検査（CI と同じ consistency）が見つける
//   8. #6 の答え（T・I_max・t₁・I₁・T'・V'）をモデルで再現
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
import model, { parts, consistency } from '../js/sim/models/electromagnetism/lc.js';
import { resolveScene } from '../js/sim/scene.js';
import { toModel, merge } from '../js/sim/core/params.js';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const sims = Object.fromEntries(JSON.parse(fs.readFileSync(path.join(root, 'content/simulations.json'), 'utf8')).simulations.map(s => [s.id, s]));
let failed = 0, passed = 0;
const ok = (c, m) => { if (!c) { failed++; console.log('✗', m); } else passed++; };
const rel = (a, b, r = 1e-9) => Math.abs(a - b) <= r * Math.max(Math.abs(a), Math.abs(b), 1e-300);
const sim = sims['elm.lc'];
const P = (o = {}) => toModel(sim, { ...merge(sim), ...o });
const series = (p, n = 2000) => { const T = model.duration(p); return Array.from({ length: n + 1 }, (_, k) => model.at(p, T * k / n)); };
const CASES = [{}, { V0: -5 }, { I0: 300 }, { V0: 3, I0: -200, L: 200, C: 2 }, { sw: 1 }, { sw: 1, I0: 150 }, { sw: 1, k: 3, V0: 20 }];

for (const o of CASES) {
  const p = P(o), tag = JSON.stringify(o), P0 = parts(p);
  // 1. i = −dQ/dt
  const T = model.duration(p), h = T * 1e-6;
  let worst = 0;
  for (let k = 1; k < 400; k++) {
    const t = T * k / 400;
    if (P0.ts != null && Math.abs(t - P0.ts) < 2 * h) continue;
    const dQ = (model.at(p, t + h).Q - model.at(p, t - h).Q) / (2 * h);   // μC/s
    worst = Math.max(worst, Math.abs(-dQ * 1e-3 - model.at(p, t).i) / (P0.A * P0.w * 1e3));
  }
  ok(worst < 1e-6, `${tag}：i = −dQ/dt（ずれ ${worst.toExponential(1)}）`);
  // 3. エネルギー一定
  const S = series(p), U0 = S[0].U;
  ok(S.every(s => rel(s.U, U0, 1e-9) && rel(s.UC + s.UL, s.U, 1e-12)), `${tag}：U_C + U_L が一定（${U0.toPrecision(4)} μJ）`);
  ok(rel(U0, (P0.q0 ** 2 / (2 * P0.C) + P0.L * P0.i0 ** 2 / 2) * 1e6, 1e-12), `${tag}：エネルギー＝はじめの q₀²/2C + L i₀²/2`);
  // 2・7. 整合の検査（CI と同じ）を通る
  const errs = consistency(S);
  ok(errs.length === 0, `${tag}：整合の検査を通る ${errs.join(' / ')}`);
}

// 2. 位相差
{
  const p = P(), P0 = parts(p), T = P0.T0;
  const S = series(p, 4000).filter(s => s.t <= T);
  const tq = S.reduce((a, b) => (b.q < a.q ? b : a)).t, ti = S.reduce((a, b) => (b.i > a.i ? b : a)).t;   // q の最小（t = T/2）と、i の最大（t = T/4）
  ok(Math.abs(ti - T / 4) < T / 2000 && Math.abs(tq - T / 2) < T / 2000, `電流の最大は t = T/4、電気量の最小は t = T/2（q = CV₀ cos ωt、i = ωCV₀ sin ωt）`);
  ok(Math.abs(model.at(p, 0).i) < 1e-12 && Math.abs(model.at(p, T / 4).q) < 1e-9 * Math.abs(model.at(p, 0).q), '電気量が最大（t = 0）のとき電流 0、電流が最大（t = T/4）のとき電気量 0');
  // 電流は電気量より 1/4 周期遅れる：i(t) ∝ q(t − T/4)
  ok([0.1, 0.37, 0.8, 1.3].every(f => rel(model.at(p, f * T + T / 4).ir, model.at(p, f * T).qr, 1e-9) || Math.abs(model.at(p, f * T + T / 4).ir - model.at(p, f * T).qr) < 1e-12), 'i/I_max は q/q_max を 1/4 周期遅らせた形（位相差 π/2）');
}

// 4. 初期条件
{
  const a = P(), b = P({ V0: 20 }), c = P({ I0: 300 });
  ok([0.13, 0.5, 1.7].every(f => { const t = f * parts(a).T0; return rel(model.at(b, t).q, 2 * model.at(a, t).q) && rel(model.at(b, t).i, 2 * model.at(a, t).i) && rel(model.at(b, t).U, 4 * model.at(a, t).U); }), 'V₀ を2倍：電気量・電流は2倍、エネルギーは4倍、位相は同じ');
  const Pc = parts(c);
  ok(rel(Pc.A, Math.hypot(Pc.q0, Pc.i0 / Pc.w)) && rel(Pc.phi, Math.atan2(Pc.i0 / Pc.w, Pc.q0)) && Pc.phi > 0, `I₀ ≠ 0：振幅 √(q₀² + (i₀/ω)²)、位相 φ = ${Pc.phi.toFixed(4)} rad（q = A cos(ωt + φ)）`);
  ok([0.2, 0.9].every(f => { const t = f * Pc.T0; return rel(model.at(c, t).q * 1e-6, Pc.A * Math.cos(Pc.w * t + Pc.phi), 1e-9); }), 'I₀ ≠ 0 の波形が q = A cos(ωt + φ)');
  ok(rel(model.at(c, 0).i, 300, 1e-12) && rel(model.at(c, 0).q, Pc.q0 * 1e6, 1e-12), 'はじめの電気量・電流が初期条件どおり');
  ok(rel(parts(P({ L: 40 })).T0, 2 * parts(a).T0) && rel(parts(P({ C: 40 })).T0, 2 * parts(a).T0), 'L・C を4倍にすると周期は2倍（初期条件によらない）');
}

// 5. 切りかえ
{
  const p = P({ sw: 1 }), P0 = parts(p), ts = P0.ts;
  ok(rel(ts, P0.T0 / 4), `つなぐ時刻 t_s = T/4（電流が初めて最大。${ts}）`);
  const b = model.at(p, ts * (1 - 1e-12)), a = model.at(p, ts);
  ok(Math.abs(b.Q) < 1e-6 * P0.A * 1e6 && Math.abs(a.Q) < 1e-6 * P0.A * 1e6 && rel(a.i, b.i, 1e-9) && a.q2 === 0, '切りかえの瞬間に電荷は 0 で連続、電流も連続、C₂ は帯電していない');
  ok(rel(a.i, P0.A * P0.w * 1e3, 1e-9), 'つないだ瞬間の電流は I_max');
  ok(rel(P0.Tp, 2 * Math.PI * Math.sqrt(2 * P0.L * P0.C)), `T' = 2π√(2LC)`);
  const after = series(p).filter(s => s.sw);
  const Vmax = Math.max(...after.map(s => Math.abs(s.V)));
  ok(Math.abs(Vmax - p.V0 / Math.SQRT2) < 1e-3 * p.V0 && rel(model.measures(p).Vp, p.V0 / Math.SQRT2, 1e-9), `V' = V₀/√2（${Vmax.toFixed(4)} V）`);
  ok(after.every(s => rel(s.q, s.q2, 1e-9) || Math.abs(s.q - s.q2) < 1e-12), 'つないだ後、C₁ と C₂（同じ容量）の電気量は等しい');
  ok(rel(model.at(p, ts + P0.Tp).i, a.i, 1e-9) && !rel(model.at(p, ts + P0.T0).i, a.i, 1e-3), "つないだ後の周期は T'（T ではない）");
}

// 6. 理想 LC と RLC
{
  const p = P();
  ok(rel(model.at(p, 50 * parts(p).T0).U, model.at(p, 0).U, 1e-9) && rel(Math.abs(model.at(p, 50 * parts(p).T0).q), Math.abs(model.at(p, 0).q), 1e-6), '50 周期たっても振幅・エネルギーが減らない（減衰しない理想 LC）');
  ok(!('R' in sim.params) && sims['elm.rlc'].model !== sim.model, '抵抗のパラメータが無く、交流の RLC 回路（elm.rlc）とは別のモデル');
  ok(model.validity(p).some(v => v.includes('理想') && v.includes('減衰')), 'モデルの注意に「理想 LC・減衰しない」');
}

// 7. わざと誤らせたデータを見つける
{
  const S = series(P({ sw: 1 }));
  const flip = S.map(s => ({ ...s, i: -s.i }));
  ok(consistency(flip).some(e => e.includes('−dQ/dt')), '電流の符号を反転させたデータを見つける（i = +dQ/dt）');
  const swapE = S.map((s, k) => ({ ...s, UC: s.UL, UL: s.UC, U: k % 2 ? s.U * 1.01 : s.U }));
  ok(consistency(swapE).some(e => e.includes('一定')), 'エネルギーの和が一定でないデータを見つける');
  const lag = S.map((s, k) => ({ ...s, i: S[Math.min(S.length - 1, k + 40)].i }));
  ok(consistency(lag).length > 0, '電流の位相をずらしたデータを見つける');
  const onlyQ1 = S.map(s => ({ ...s, Q: s.q }));
  ok(consistency(onlyQ1).some(e => e.includes('−dQ/dt')), '切りかえの後に C₁ の電気量だけで i = −dq/dt としたデータを見つける（全体の Q で考える）');
  const damp = S.map(s => ({ ...s, U: s.U * Math.exp(-s.t / (5 * parts(P()).T0)), UC: s.UC * Math.exp(-s.t / (5 * parts(P()).T0)), UL: s.UL * Math.exp(-s.t / (5 * parts(P()).T0)) }));
  ok(consistency(damp).some(e => e.includes('一定')), '減衰する（RLC のような）エネルギーを理想 LC として出したデータを見つける');
}

// 8. #6 の答え
{
  const p = P(), P0 = parts(p), L = P0.L, C = P0.C, V0 = p.V0;
  ok(rel(P0.T0, 2 * Math.PI * Math.sqrt(L * C)), '(1) T = 2π√(LC)');
  ok(rel(model.measures(p).Imax * 1e-3, V0 * Math.sqrt(C / L)), '(2) I_max = V₀√(C/L)');
  const t1 = Math.PI / 3 * Math.sqrt(L * C);
  ok(rel(model.at(p, t1).V, V0 / 2, 1e-9), '(3) t₁ = (π/3)√(LC) で電圧 V₀/2');
  ok(rel(model.at(p, t1).i * 1e-3, Math.sqrt(3) / 2 * V0 * Math.sqrt(C / L), 1e-9), '(4) I₁ = (√3/2)V₀√(C/L)');
  const ps = P({ sw: 1 });
  ok(rel(parts(ps).Tp, 2 * Math.PI * Math.sqrt(2 * L * C)) && rel(model.measures(ps).Vp, V0 / Math.SQRT2), "(5) T' = 2π√(2LC)、(6) V' = V₀/√2");
  // 場面からも同じ（登録簿の単位の変換を通して）
  const sc = await resolveScene(sims, { id: 'elm.lc', preset: { L: 10, C: 10, V0: 10 } });
  ok(rel(sc.measures().T, 2 * Math.PI * Math.sqrt(10e-3 * 10e-6)), '場面（mH・μF）からの周期');
}

console.log(`lc.test：${passed} 件 OK、${failed} 件 NG`);
process.exit(failed ? 1 : 0);
