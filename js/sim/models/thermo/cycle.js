// 熱力学サイクル（理想気体。v0.7.3・Phase 2-4 第2段階。設計 docs/phase2-4_stage2_design.md §3-8）
//   状態と過程を分ける：
//     状態 states：{ name, P, V, T }（PV = nRT）
//     過程 processes：{ from, to, kind（isochoric 定積・isobaric 定圧・isothermal 等温・adiabatic 断熱）, W, Q, dU, path }
//   符号の約束：W は「気体が外部にした仕事」、Q は「気体が吸収した熱」、ΔU = Q − W（第一法則）
//   各過程の W・Q・ΔU は、その過程の種類の式で、始点・終点の状態から計算する（図の座標を別に持たない。path も同じ式から）
//     定積：W = 0、ΔU = C_V n ΔT = c_v Δ(PV)、Q = ΔU
//     定圧：W = P ΔV、ΔU = c_v Δ(PV)、Q = ΔU + W
//     等温：ΔU = 0、W = nRT ln(V₂/V₁) = P₁V₁ ln(V₂/V₁)、Q = W（経路 PV = 一定）
//     断熱：Q = 0、W = −ΔU = −c_v Δ(PV)（経路 PV^γ = 一定、γ = 1 + 1/c_v）
//   c_v = C_V/R（単原子分子 3/2、2原子分子 5/2）
//   形 shape：0 長方形（定積・定圧・定積・定圧。比 rP = P_B/P_A、rV = V_C/V_B）
//            1 カルノー（等温・断熱・等温・断熱。rV = V_B/V_A、rT = T_C/T_H < 1）
//            2 オットー（断熱圧縮・定積・断熱膨張・定積。rc = V_A/V_B、rP = P_C/P_B）
//   dir：+1 は A→B→C→D→A（熱機関の向き）、−1 は逆回り A→D→C→B→A
//   p = { shape, PA [×10⁵ Pa], VA [×10⁻³ m³], n [mol], R（定数）, cv, rP, rV, rT, rc, dir }
export const FILE_VERSION = '0.7.3';
const NPATH = 240;

export function states(p) {
  const nR = p.n * p.R, cv = p.cv, PA = p.PA * 1e5, VA = p.VA * 1e-3;
  const st = (name, P, V) => ({ name, P, V, T: P * V / nR });
  const A = st('A', PA, VA);
  if (p.shape === 0) return [A, st('B', p.rP * PA, VA), st('C', p.rP * PA, p.rV * VA), st('D', PA, p.rV * VA)];
  if (p.shape === 1) {
    const TH = A.T, TC = p.rT * TH, VB = p.rV * VA, VC = VB * (TH / TC) ** cv, VD = VA * (TH / TC) ** cv;   // 断熱：T V^{1/c_v} = 一定
    return [A, st('B', nR * TH / VB, VB), st('C', nR * TC / VC, VC), st('D', nR * TC / VD, VD)];
  }
  const g = 1 + 1 / cv, VB = VA / p.rc, PB = PA * p.rc ** g;
  return [A, st('B', PB, VB), st('C', p.rP * PB, VB), st('D', p.rP * PB * (VB / VA) ** g, VA)];
}
export const KINDS = [['isochoric', 'isobaric', 'isochoric', 'isobaric'], ['isothermal', 'adiabatic', 'isothermal', 'adiabatic'], ['adiabatic', 'isochoric', 'adiabatic', 'isochoric']];

// 1つの過程（種類の式から W・Q・ΔU と経路）
export function process(kind, s1, s2, cv) {
  const g = 1 + 1 / cv, dPV = s2.P * s2.V - s1.P * s1.V;
  let W, dU = cv * dPV, P = (V) => NaN;
  if (kind === 'isochoric') { W = 0; }   // 経路は V 一定の縦の線（下で作る）
  else if (kind === 'isobaric') { W = s1.P * (s2.V - s1.V); P = () => s1.P; }
  else if (kind === 'isothermal') { W = s1.P * s1.V * Math.log(s2.V / s1.V); dU = 0; P = (V) => s1.P * s1.V / V; }
  else if (kind === 'adiabatic') { W = -dU; P = (V) => s1.P * (s1.V / V) ** g; }
  else throw new Error(`過程の種類 ${kind} が分かりません`);
  const path = [];
  if (kind === 'isochoric') for (let k = 0; k <= NPATH; k++) path.push([s1.V, s1.P + (s2.P - s1.P) * k / NPATH]);
  else if (kind === 'isobaric') for (let k = 0; k <= NPATH; k++) { const V = s1.V + (s2.V - s1.V) * k / NPATH; path.push([V, k === NPATH ? s2.P : P(V)]); }
  else for (let k = 0; k <= NPATH; k++) { const V = s1.V * (s2.V / s1.V) ** (k / NPATH); path.push([k === NPATH ? s2.V : V, k === NPATH ? s2.P : P(V)]); }   // 曲線は体積を等比に刻む（大きな圧縮比でも ∫P dV の台形則が正確）
  return { from: s1.name, to: s2.name, kind, W, dU, Q: dU + W, path };
}

export function cycle(p) {
  const S = states(p), K = KINDS[p.shape];
  let seq = [[S[0], S[1], K[0]], [S[1], S[2], K[1]], [S[2], S[3], K[2]], [S[3], S[0], K[3]]];
  if (p.dir < 0) seq = seq.reverse().map(([a, b, k]) => [b, a, k]);
  const pr = seq.map(([a, b, k]) => process(k, a, b, p.cv));
  const W = pr.reduce((s, x) => s + x.W, 0), Qin = pr.reduce((s, x) => s + Math.max(0, x.Q), 0), Qout = pr.reduce((s, x) => s + Math.min(0, x.Q), 0);
  const Ts = S.map(s => s.T);
  return { states: S, processes: pr, W, Qin, Qout, e: Qin > 0 ? W / Qin : NaN, eCarnot: 1 - Math.min(...Ts) / Math.max(...Ts) };
}

// 経路に沿った ∫P dV を、過程の式を使わずに経路の点だけから数値積分する（シンプソン則）
//   体積が等差に並ぶ経路は V で、等比に並ぶ経路は ln V で（∫P dV = ∫PV d(ln V)）。どちらでもなければ台形則
export function pathWork(path) {
  const n = path.length - 1, V = path.map(q => q[0]), P = path.map(q => q[1]);
  if (n < 2 || V.every(v => v === V[0])) return 0;
  const eq = (xs) => xs.every((x, k) => k === 0 || Math.abs((xs[k] - xs[k - 1]) - (xs[1] - xs[0])) <= 1e-9 * Math.abs(xs[1] - xs[0]));
  const simpson = (xs, ys) => { const h = (xs[n] - xs[0]) / n; let s = ys[0] + ys[n]; for (let k = 1; k < n; k++) s += (k % 2 ? 4 : 2) * ys[k]; return s * h / 3; };
  if (n % 2 === 0 && eq(V)) return simpson(V, P);
  const L = V.map(Math.log);
  if (n % 2 === 0 && V.every(v => v > 0) && eq(L)) return simpson(L, P.map((p, k) => p * V[k]));
  let s = 0; for (let k = 1; k <= n; k++) s += (V[k] - V[k - 1]) * (P[k] + P[k - 1]) / 2; return s;
}

// サイクルのデータの整合（CI・テスト用）。図の座標ではなく、状態・過程・熱・仕事の収支を確かめる
export function consistency(c, p) {
  const errs = [], nR = p.n * p.R, g = 1 + 1 / p.cv, S = c.states, pr = c.processes;
  const scale = Math.max(...S.map(s => s.P * s.V));
  const tol = 1e-9 * scale;
  for (const s of S) if (Math.abs(s.P * s.V - nR * s.T) > 1e-9 * s.P * s.V) errs.push(`状態 ${s.name} が状態方程式 PV = nRT を満たしません`);
  const by = Object.fromEntries(S.map(s => [s.name, s]));
  for (let i = 0; i < pr.length; i++) {
    const a = pr[i], b = pr[(i + 1) % pr.length];
    if (a.to !== b.from) errs.push(`過程 ${a.from}→${a.to} の終点と、次の過程 ${b.from}→${b.to} の始点が違います`);
    const e = a.path[a.path.length - 1], s = b.path[0];
    if (Math.abs(e[0] - s[0]) > 1e-9 * Math.abs(s[0]) || Math.abs(e[1] - s[1]) > 1e-9 * Math.abs(s[1])) errs.push(`過程 ${a.from}→${a.to} の経路の終点が、次の過程の経路の始点とつながっていません`);
    const s1 = by[a.from], s2 = by[a.to];
    if (!s1 || !s2) { errs.push(`過程 ${a.from}→${a.to} の状態がありません`); continue; }
    const p0 = a.path[0], p1 = a.path[a.path.length - 1];
    if (Math.abs(p0[0] - s1.V) > 1e-9 * s1.V || Math.abs(p0[1] - s1.P) > 1e-9 * s1.P || Math.abs(p1[0] - s2.V) > 1e-9 * s2.V || Math.abs(p1[1] - s2.P) > 1e-9 * s2.P) errs.push(`過程 ${a.from}→${a.to} の経路の両端が、状態の (V, P) と違います`);
    if (Math.abs(a.dU - (a.Q - a.W)) > tol) errs.push(`過程 ${a.from}→${a.to} で ΔU = Q − W が成り立ちません`);
    if (Math.abs(a.dU - p.cv * (s2.P * s2.V - s1.P * s1.V)) > tol) errs.push(`過程 ${a.from}→${a.to} の ΔU が c_v nR ΔT と違います`);
    // 経路に沿った ∫P dV（台形則。過程の式の W とは別に計算）
    const int = pathWork(a.path);
    if (Math.abs(int - a.W) > 1e-7 * scale) errs.push(`過程 ${a.from}→${a.to} の仕事 W = ${a.W} が、経路の ∫P dV = ${int} と違います`);
    if (a.kind === 'isochoric' && (a.W !== 0 || Math.abs(s1.V - s2.V) > 1e-12 * s1.V)) errs.push(`定積の過程 ${a.from}→${a.to} で体積が変わるか、仕事が 0 ではありません`);
    if (a.kind === 'isobaric' && (Math.abs(s1.P - s2.P) > 1e-12 * s1.P || Math.abs(a.W - s1.P * (s2.V - s1.V)) > tol)) errs.push(`定圧の過程 ${a.from}→${a.to} で圧力が変わるか、W ≠ PΔV です`);
    if (a.kind === 'isothermal' && (Math.abs(s1.T - s2.T) > 1e-9 * s1.T || a.dU !== 0 || a.path.some(([V, P]) => Math.abs(P * V - s1.P * s1.V) > 1e-9 * s1.P * s1.V))) errs.push(`等温の過程 ${a.from}→${a.to} で温度が変わるか、ΔU ≠ 0、または経路が PV = 一定ではありません`);
    if (a.kind === 'adiabatic') {
      if (a.Q !== 0 && Math.abs(a.Q) > tol) errs.push(`断熱の過程 ${a.from}→${a.to} で熱の出入りがあります（Q = ${a.Q}）`);
      if (Math.abs(s1.P * s1.V ** g - s2.P * s2.V ** g) > 1e-9 * s1.P * s1.V ** g || a.path.some(([V, P]) => Math.abs(P * V ** g - s1.P * s1.V ** g) > 1e-9 * s1.P * s1.V ** g)) errs.push(`断熱の過程 ${a.from}→${a.to} の状態・経路が PV^γ = 一定（γ = ${g.toFixed(4)}）を満たしません`);
    }
  }
  const sdU = pr.reduce((s, x) => s + x.dU, 0), sQ = pr.reduce((s, x) => s + x.Q, 0), sW = pr.reduce((s, x) => s + x.W, 0);
  if (Math.abs(sdU) > tol) errs.push(`1サイクルの ΣΔU = ${sdU} が 0 ではありません`);
  if (Math.abs(sQ - sW) > tol) errs.push('1サイクルの ΣQ と ΣW が等しくありません');
  if (Math.abs(sW - c.W) > tol) errs.push('正味の仕事 W が各過程の W の和と違います');
  // P-V 図の囲む面積（閉じた経路の ∮P dV。時計回りが正）
  const area = pr.reduce((s, x) => s + pathWork(x.path), 0);
  if (Math.abs(area - c.W) > 1e-7 * scale) errs.push(`正味の仕事 ${c.W} が、P-V 図の囲む面積（∮P dV）${area} と違います`);
  return errs;
}

export default {
  id: 'thermo.cycle',
  static: true,
  states, process, cycle, consistency, pathWork, KINDS,
  profile(p) {
    const c = cycle(p), pts = c.processes.flatMap((x, i) => (i ? x.path.slice(1) : x.path));
    const nR = p.n * p.R;   // T：経路の各点の温度 PV/(nR)（v0.7.5）
    return { state: { W: c.W, Qin: c.Qin, e: c.e }, obs: { V: pts.map(q => q[0] * 1e3), P: pts.map(q => q[1] / 1e5), T: pts.map(q => q[0] * q[1] / nR) } };
  },
  consistency(states_, { p } = {}) { return p ? consistency(cycle(p), p) : []; },
  measures(p) {
    const c = cycle(p), u = p.PA * 1e5 * p.VA * 1e-3;
    return { W: c.W, Qin: c.Qin, Qout: c.Qout, e: c.e, eCarnot: c.eCarnot, Wu: c.W / u, Qinu: c.Qin / u };
  },
  validity(p) { return [`理想気体（c_v = C_V/R = ${p.cv}）の準静的な過程のサイクルです。W は気体が外部にした仕事、Q は気体が吸収した熱、ΔU = Q − W。`]; },
};
