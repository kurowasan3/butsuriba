// C₂ をつなぐ瞬間の物理の独立テスト（v0.7.3・2026-12-21 の独立検証をリポジトリに残したもの）
//   モデル elm.lc の通常の動作テスト（tests/lc.test.mjs）とは分けて管理する。lc.js の式は使わない
//   回路：C₁ の一方の極板とコイル L の一端が節点 A、もう一方どうしが共通線。スイッチを閉じると C₂ が A と共通線の間に入る（C₁ と並列）
//   Ⅰ. 接続条件の仕様（必須）：節点 A の電荷保存、接続後は同電圧、コイルの電流は連続、
//       静電エネルギーの差 ΔU = C₁C₂(v₁ − v₂)²/2(C₁ + C₂)（電流によらない）、磁気エネルギーは不変
//       ケース ①〜⑤（②〜⑤は今のモデルの入力の範囲外：物理の仕様として確かめる）
//   Ⅱ. 独立検証（抵抗 R を入れた回路の数値積分）：電磁気のエネルギー＋ジュール熱の収支が閉じる、
//       R → 0 で熱が ΔU に、接続直後の状態が Ⅰ の値に近づく
//   Ⅲ. モデルの範囲（C₂ 未充電・q₁ = 0 で接続）で、モデルの接続直後の状態が Ⅰ の値と一致する
//   Ⅳ. 長い時間の極限（R > 0 を固定して t → ∞）：Ⅱ とは別の極限で、熱は ΔU ではなく、はじめの全エネルギー（磁気エネルギーも含む）になる
//
//   極限の取り方（2026-12-21 のレビューで明文化）
//     - 抵抗 R は接続の枝（C₁ と C₂ の間）だけに入れる。電荷の分け直しの時定数は τ_s = R C₁C₂/(C₁ + C₂)
//     - Ⅱ の「熱 → ΔU」は、接続から t_s + 40τ_s までの熱を測り、そのあとで R → 0⁺ とする極限（測る時間の幅も R とともに 0 へ）。
//       τ_s ≪ 振動の周期 T' のとき（時間の尺度が分かれているとき）、この幅の間の熱は ΔU に近づき、コイルの電流はほとんど変わらない
//     - R > 0 を固定して t → ∞ とすると、分け直しのあとの LC 振動でも、電流の一部（C₂/(C₁ + C₂)）が R を流れ続けるので、
//       最後はすべての電荷・電流が 0 になり、熱は「はじめの静電エネルギー＋磁気エネルギー」の全部になる（Ⅳ）。
//       ΔU だけが熱になるのは、コイルの枝が無い（C₁ と C₂ と R だけの）回路で t → ∞ とする場合
//     - はじめから R = 0 とすると、v₁ ≠ v₂ のときの分け直しは瞬間に起こり、回路の式（有限の電流）では表せない。
//       モデル（lc.js）は v₁ = v₂ の瞬間にだけつなぐので、この場合を扱わない
const { default: model, parts } = await import('../js/sim/models/electromagnetism/lc.js');
let failed = 0, passed = 0;
const ok = (c, m) => { if (!c) { failed++; console.log('✗', m); } else passed++; };
const rel = (a, b, r) => Math.abs(a - b) <= r * Math.max(Math.abs(a), Math.abs(b), 1e-300);
const L = 10e-3, C1 = 10e-6, V0 = 10, w = 1 / Math.sqrt(L * C1), T0 = 2 * Math.PI / w;

// Ⅰ. 接続条件から（独立の導出）
function junction({ q1, q2, i, C2 }) {
  const Q = q1 + q2, Cp = C1 + C2, v = Q / Cp;
  const UCb = q1 * q1 / (2 * C1) + q2 * q2 / (2 * C2), UCa = Q * Q / (2 * Cp), UL = L * i * i / 2;
  return { Q, v, i, q1a: C1 * v, q2a: C2 * v, UCb, UCa, UL, loss: UCb - UCa };
}
const dU = (C2, v1, v2) => C1 * C2 / (2 * (C1 + C2)) * (v1 - v2) ** 2;
const before = (wt, v2, k = 1) => ({ q1: C1 * V0 * Math.cos(wt), i: C1 * V0 * w * Math.sin(wt), q2: k * C1 * v2, C2: k * C1 });
const CASES = [
  ['① C₂ 未充電・電流最大（q₁ = 0）［#6 の条件・モデルの範囲］', before(Math.PI / 2, 0), true],
  ['② C₂ が C₁ と同電圧（v₁ = v₂ = V₀/2）', before(Math.PI / 3, V0 / 2), true],
  ['③a 電圧が違う（C₂ 未充電・v₁ = V₀/2・i ≠ 0）', before(Math.PI / 3, 0), false],
  ['③b 電圧が逆向き（v₂ = −V₀/2・i ≠ 0）', before(Math.PI / 3, -V0 / 2), false],
  ['④ 電流 0（v₁ = V₀）で C₂ 未充電', before(0, 0), false],
  ['⑤ 電流 ≠ 0・C₂ = 3C・v₂ = 2 V', before(1.0, 2, 3), false],
];
for (const [name, b, equalV] of CASES) {
  const J = junction(b), v1 = b.q1 / C1, v2 = b.q2 / b.C2;
  ok(rel(J.q1a + J.q2a, b.q1 + b.q2, 1e-14), `${name}：電荷保存 q₁ + q₂ が接続の前後で同じ`);
  ok(rel(J.q1a / C1, J.q2a / b.C2, 1e-14), `${name}：接続直後は同電圧`);
  ok(J.i === b.i, `${name}：コイルの電流は連続（磁気エネルギー不変）`);
  ok(rel(J.loss, dU(b.C2, v1, v2), 1e-9) || Math.abs(J.loss) < 1e-18, `${name}：ΔU = C₁C₂(v₁ − v₂)²/2(C₁ + C₂) = ${dU(b.C2, v1, v2).toExponential(3)} J`);
  ok(equalV ? Math.abs(J.loss) < 1e-18 : J.loss > 0, `${name}：${equalV ? '電圧が等しいので静電エネルギーは変わらない' : '電圧が違うので静電エネルギーが減る'}`);
}
// ΔU は電流によらない（同じ v₁・v₂ で i だけ変える）
ok(rel(junction({ q1: 5e-5, q2: 0, i: 0, C2: C1 }).loss, junction({ q1: 5e-5, q2: 0, i: 0.3, C2: C1 }).loss, 1e-14), 'ΔU はコイルの電流によらない（電流が最大かどうかではなく、電圧が等しいかどうかで決まる）');

// Ⅱ. 抵抗 R を入れた回路の数値積分（RK4）
function resistive({ q1, q2, i, C2 }, R, window, dtMax = T0 / 2e5) {
  const tau = R * C1 * C2 / (C1 + C2), dt = Math.min(tau / 40, dtMax);
  let s = [q1, q2, i], heat = 0, t = 0;
  const f = ([a, b, c]) => { const j = (b / C2 - a / C1) / R; return [-c + j, -j, (a / C1) / L, j * j * R]; };
  while (t < window) {
    const k1 = f(s), k2 = f(s.map((x, n) => x + dt / 2 * k1[n])), k3 = f(s.map((x, n) => x + dt / 2 * k2[n])), k4 = f(s.map((x, n) => x + dt * k3[n]));
    s = s.map((x, n) => x + dt / 6 * (k1[n] + 2 * k2[n] + 2 * k3[n] + k4[n]));
    heat += dt / 6 * (k1[3] + 2 * k2[3] + 2 * k3[3] + k4[3]); t += dt;
  }
  const [a, b, c] = s;
  return { q1: a, q2: b, i: c, U: a * a / (2 * C1) + b * b / (2 * C2) + L * c * c / 2, heat, t };
}
const evolve = (Q0, i0, Cp, tau) => { const wp = 1 / Math.sqrt(L * Cp); return { Q: Q0 * Math.cos(wp * tau) - (i0 / wp) * Math.sin(wp * tau), i: Q0 * wp * Math.sin(wp * tau) + i0 * Math.cos(wp * tau) }; };
for (const [name, b, equalV] of CASES) {
  const J = junction(b), Ub = J.UCb + J.UL;
  const Ux = Math.max(Ub, 1e-12);
  const errs = [];
  for (const R of [1e-1, 1e-2, 1e-3]) {
    const tau = R * C1 * b.C2 / (C1 + b.C2), r = resistive(b, R, 40 * tau), id = evolve(J.Q, J.i, C1 + b.C2, r.t);
    errs.push({ R, budget: Math.abs(r.U + r.heat - Ub) / Ux, heat: r.heat, dQ: Math.abs(r.q1 + r.q2 - id.Q) / Math.abs(b.C2 * V0 + C1 * V0), di: Math.abs(r.i - id.i) / (C1 * V0 * w) });
  }
  ok(errs.every(e => e.budget < 1e-7), `${name}：電磁気のエネルギー＋ジュール熱の収支が閉じる（ずれ ${Math.max(...errs.map(e => e.budget)).toExponential(1)}）`);
  const last = errs[errs.length - 1];
  if (equalV) ok(errs[0].heat > errs[1].heat && errs[1].heat > last.heat && last.heat < 1e-8 * Ux, `${name}：R → 0 で熱は 0 に近づく（${errs.map(e => e.heat.toExponential(1)).join(' → ')} J）`);
  else ok(Math.abs(errs[1].heat - J.loss) < Math.abs(errs[0].heat - J.loss) && rel(last.heat, J.loss, 1e-3), `${name}：R → 0 で熱は ΔU に近づき、R によらない（${errs.map(e => e.heat.toExponential(4)).join(' → ')}、ΔU = ${J.loss.toExponential(4)} J）`);
  ok(last.dQ < 1e-6 && last.di < 1e-4 && errs[0].di > last.di, `${name}：R → 0 で接続直後の電気量・電流が接続条件の値に近づく（電流のずれ ${errs.map(e => e.di.toExponential(1)).join(' → ')}）`);
}

// Ⅲ. モデルの範囲（C₂ 未充電・q₁ = 0 で接続）での一致
for (const o of [{ I0: 0, k: 1 }, { I0: 150, k: 3, V0: 20 }, { I0: -300, k: 0.5, V0: 3 }]) {
  const p = { L: 10, C: 10, V0: 10, sw: 1, ...o }, P = parts(p);
  const m0 = model.at(p, P.ts * (1 - 1e-12)), m1 = model.at(p, P.ts);
  const J = junction({ q1: m0.q * 1e-6, q2: 0, i: m0.i * 1e-3, C2: P.C2 });
  ok(Math.abs(m0.q * 1e-6 / P.C) < 1e-9 * Math.abs(p.V0 || 1) + 1e-9, `${JSON.stringify(o)}：モデルがつなぐ瞬間、C₁ の電圧は 0（C₂ と同電圧）`);
  ok(Math.abs(J.loss) <= 1e-12 * (m0.U * 1e-6) + 1e-30 && rel(m1.U, m0.U, 1e-12), `${JSON.stringify(o)}：接続条件の ΔU は 0 で、モデルのエネルギーも接続の前後で同じ`);
  ok(rel(m1.i * 1e-3, J.i, 1e-9) && Math.abs(m1.Q * 1e-6 - J.Q) < 1e-9 * P.A && rel(model.at(p, P.ts + 0.3 * P.Tp).q / model.at(p, P.ts + 0.3 * P.Tp).q2, P.C / P.C2, 1e-9), `${JSON.stringify(o)}：接続直後の電流・電気量、q₁ : q₂ = C₁ : C₂ が接続条件と一致`);
}

// Ⅳ. 長い時間の極限（R を固定して t → ∞）
for (const [name, b] of [CASES[0], CASES[4], CASES[5]]) {
  const R = 10, J = junction(b), Ub = J.UCb + J.UL, Cp = C1 + b.C2;
  const gamma = R * (b.C2 / Cp) ** 2 / L;                        // エネルギーの減る速さの目安（平均で <i²> = U/L）
  const r = resistive(b, R, 30 / gamma, T0 / 2000);
  ok(rel(r.heat, Ub, 1e-6) && r.U < 1e-9 * Ub, `${name}：R = ${R} Ω で t → ∞ では、熱＝はじめの全エネルギー ${Ub.toExponential(4)} J（磁気エネルギー ${J.UL.toExponential(2)} J を含む。ΔU = ${J.loss.toExponential(2)} J ではない）、最後のエネルギー ${r.U.toExponential(1)} J`);
  ok(Math.abs(r.q1) < 1e-6 * C1 * V0 && Math.abs(r.q2) < 1e-6 * C1 * V0 && Math.abs(r.i) < 1e-6 * C1 * V0 * w, `${name}：t → ∞ の最後の状態は、電荷・電流がすべて 0`);
}
{
  const b = CASES[4][1], J = junction(b), R = 1;   // τ_s = 5 μs ≪ T' ≈ 2.8 ms（時間の尺度が分かれている）
  const short = resistive(b, R, 40 * R * C1 * b.C2 / (C1 + b.C2)), long = resistive(b, R, 30 / (R * (b.C2 / (C1 + b.C2)) ** 2 / L), T0 / 2000);
  ok(rel(short.heat, J.loss, 0.02) && rel(long.heat, J.UCb, 1e-6) && rel(long.heat, 2 * J.loss, 1e-6), `④（電流 0・C₂ = C₁）：同じ R = 1 Ω でも、分け直しの間（40τ_s）の熱 ${short.heat.toExponential(3)} J ≈ ΔU、t → ∞ の熱 ${long.heat.toExponential(3)} J ＝はじめの全エネルギー（＝ 2ΔU）。二つの極限は違う`);
}

console.log(`lc_connection.test：${passed} 件 OK、${failed} 件 NG`);
process.exit(failed ? 1 : 0);
