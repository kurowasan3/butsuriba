// ホイートストンブリッジ（v0.7.5）
//   点 A（電池の正極側）・B（負極側、電位 0）の間に2つの枝：A–C に R₁、C–B に R₂、A–D に可変抵抗 R₃、D–B に R_x。
//   C と D の間に検流計（内部抵抗 R_G）。電池は起電力 E・内部抵抗 r。
//   キルヒホッフの法則（節点 C・D の電流の和 = 0、A の電位 = E − r I）を連立して解く（近似なし）。
//   検流計の電流 I_G は C → D を正。つり合い（I_G = 0）の条件 R₁ R_x = R₂ R₃ → R₃ = R₁R_x/R₂
//   時刻 0〜T で可変抵抗を 0 から R_max まで一定の速さで動かす（ゆっくり：回路はいつも定常）
// p = { E [V], r [Ω], R1 [Ω], R2 [Ω], Rx [Ω], Rmax [Ω], RG [Ω] }
export const FILE_VERSION = '0.7.5';
export const DUR = 8;

// 可変抵抗が R3 のときの回路（すべて SI）
export function solve(p, R3) {
  const g1 = 1 / p.R1, g2 = 1 / p.R2, gx = 1 / p.Rx, gG = 1 / p.RG;
  // 未知数 VA・VC・VD（VB = 0）。R3 = 0 のときは VD = VA（導線）として扱う
  //   A：(E − VA)/r = (VA − VC)g1 + I3      C：(VA − VC)g1 = VC g2 + (VC − VD)gG      D：I3 = VD gx + (VD − VC)gG
  //   I3 = (VA − VD)/R3（R3 > 0）
  let VA, VC, VD;
  if (R3 > 0) {
    const g3 = 1 / R3, gr = p.r > 0 ? 1 / p.r : null;
    // 行列 M [VA, VC, VD] = b
    const M = gr != null
      ? [[gr + g1 + g3, -g1, -g3], [-g1, g1 + g2 + gG, -gG], [-g3, -gG, g3 + gx + gG]]
      : [[1, 0, 0], [-g1, g1 + g2 + gG, -gG], [-g3, -gG, g3 + gx + gG]];
    const b = gr != null ? [p.E * gr, 0, 0] : [p.E, 0, 0];
    [VA, VC, VD] = gauss(M, b);
  } else {
    // VD = VA：未知数 VA・VC。A と D をまとめた節点：(E − VA)/r = (VA − VC)g1 + VA gx + (VA − VC)gG
    const gr = p.r > 0 ? 1 / p.r : null;
    const M = gr != null ? [[gr + g1 + gx + gG, -g1 - gG], [-g1 - gG, g1 + g2 + gG]] : [[1, 0], [-g1 - gG, g1 + g2 + gG]];
    const b = gr != null ? [p.E * gr, 0] : [p.E, 0];
    [VA, VC] = gauss(M, b); VD = VA;
  }
  const I1 = (VA - VC) / p.R1, I2 = VC / p.R2, Ix = VD / p.Rx, IG = (VC - VD) / p.RG;
  const I3 = R3 > 0 ? (VA - VD) / R3 : Ix - IG;   // R3 = 0：D の節点の電流の和から
  const I = I1 + I3;
  return { VA, VC, VD, I1, I2, I3, Ix, IG, I };
}

function gauss(M, b) {
  const n = b.length, A = M.map((r, i) => [...r, b[i]]);
  for (let c = 0; c < n; c++) {
    let piv = c; for (let r = c + 1; r < n; r++) if (Math.abs(A[r][c]) > Math.abs(A[piv][c])) piv = r;
    [A[c], A[piv]] = [A[piv], A[c]];
    for (let r = c + 1; r < n; r++) { const f = A[r][c] / A[c][c]; for (let k = c; k <= n; k++) A[r][k] -= f * A[c][k]; }
  }
  const x = new Array(n).fill(0);
  for (let r = n - 1; r >= 0; r--) { let s = A[r][n]; for (let k = r + 1; k < n; k++) s -= A[r][k] * x[k]; x[r] = s / A[r][r]; }
  return x;
}

export const balance = (p) => p.R1 * p.Rx / p.R2;

export default {
  id: 'elm.wheatstone',
  integrator: 'analytic',
  solve, balance,
  duration() { return DUR; },
  sample() { return DUR / 800; },
  at(p, t) {
    const R3 = p.Rmax * Math.min(1, t / DUR), c = solve(p, R3);
    return { t, R3, VC: c.VC, VD: c.VD, VA: c.VA, IG: c.IG * 1e3, I: c.I * 1e3, I1: c.I1 * 1e3, I3: c.I3 * 1e3, Ix: c.Ix * 1e3, I2: c.I2 * 1e3 };
  },
  measures(p) {
    const Rb = balance(p), inside = Rb <= p.Rmax;
    return { Rbal: Rb, tbal: inside ? DUR * Rb / p.Rmax : null, Rx: p.R2 * Rb / p.R1, IG0: solve(p, 0).IG * 1e3, IG1: solve(p, p.Rmax).IG * 1e3 };
  },
  validity(p) {
    const Rb = balance(p);
    return Rb > p.Rmax ? [`可変抵抗の最大値 ${p.Rmax} Ω では、つり合いません（つり合うのは R₃ = R₁R_x/R₂ = ${+Rb.toPrecision(3)} Ω）。R_max を大きくするか、R₁・R₂ を変えてください。`] : [];
  },
};
