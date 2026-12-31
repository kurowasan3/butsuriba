// X線管から出る X線：連続X線と特性X線（v0.7.5）
//   電圧 V で加速した電子（運動エネルギー eV）が陽極（ターゲット）に当たって X線が出る。
//   連続X線：電子の運動エネルギーの一部〜全部が1個の光子になる。光子のエネルギーは eV 以下なので、
//     最短波長 λ_min = hc/(eV)（陽極の物質によらない）。
//     強さの形はクラマースの式（近似）：エネルギーあたり I(E) ∝ Z(eV − E) → 波長あたり I(λ) ∝ Z(1/λ_min − 1/λ)/λ²
//   特性X線：電子が陽極の原子の K殻の電子をはじき出すと、外側の殻の電子が K殻に移り、その差のエネルギーの光子が出る。
//     波長は陽極の物質で決まり、加速電圧によらない。eV が K殻の電子をはじき出すエネルギー E_K 以上のときだけ出る。
//     ここでは位置をモーズリーの法則の近似で求める（モデルの値。実測とは数% ずれる）：
//       E_K ≈ R_∞hc (Z − 1)²、E_Kα ≈ R_∞hc (Z − 1)²(1 − 1/2²)、E_Kβ ≈ R_∞hc (Z − 1)²(1 − 1/3²)（R_∞hc = 13.6 eV）
//     線の高さ・幅は見やすさのための目安（モデルの値）
// p = { V [kV], Z（陽極の原子番号） }
import { PHYS } from '../../core/constants.js';
export const FILE_VERSION = '0.7.5';
export const RY = 13.605693;              // リュードベリ定数 × hc [eV]
export const HC = PHYS.h * PHYS.c / PHYS.e * 1e9;   // hc [eV·nm] = 1239.84…
const N = 1200, NV = 111, VMIN = 5, VMAX = 60, REF = { V: 35, Z: 42 };
const WIDTH = 0.0008;                       // 特性X線の線の幅（表示用）[nm]

export const lamMin = (V) => HC / (V * 1e3);                       // [nm]（V は kV）
export function lines(Z) {
  const E = RY * (Z - 1) ** 2;
  return { EK: E, EKa: E * 0.75, EKb: E * 8 / 9, lKa: HC / (E * 0.75), lKb: HC / (E * 8 / 9) };
}
// 連続X線の強さ（相対値。V = 35 kV・Z = 42 の山の高さを 1）
export function continuum(p, lam) {
  const lm = lamMin(p.V);
  if (lam <= lm) return 0;
  const u = lam / lm, ref = lamMin(REF.V);
  return (p.Z / REF.Z) * (ref / lm) ** 3 * (1 - 1 / u) / (u * u) * 27 / 4;
}
// 特性X線の線の高さ（目安。eV > E_K で出始め、電圧とともに強くなる）
export function lineHeights(p) {
  const L = lines(p.Z), over = p.V * 1e3 / L.EK - 1;
  if (over <= 0) return { a: 0, b: 0 };
  const a = 2.5 * (p.Z / REF.Z) * Math.min(over, 3) ** 1.5;
  return { a, b: 0.22 * a };
}
export function spectrum(p) {
  const L = lines(p.Z), lm = lamMin(p.V), H = lineHeights(p);
  const hi = Math.max(3.2 * lm, 1.35 * L.lKa), lam = [], I = [];
  const g = (x, c) => Math.exp(-0.5 * ((x - c) / WIDTH) ** 2);
  for (let k = 0; k <= N; k++) {
    const x = hi * k / N;
    lam.push(x); I.push(continuum(p, x) + (x > lm ? H.a * g(x, L.lKa) + H.b * g(x, L.lKb) : 0));
  }
  return { lam, I, hi };
}

export default {
  id: 'atom.xray',
  static: true,
  lamMin, lines, continuum, lineHeights, spectrum, HC,
  profile(p) {
    const L = lines(p.Z), sp = spectrum(p), on = p.V * 1e3 > L.EK ? 1 : 0;
    const Vs = [], lmV = [];
    for (let k = 0; k < NV; k++) { const v = VMIN + (VMAX - VMIN) * k / (NV - 1); Vs.push(v); lmV.push(lamMin(v)); }
    return {
      state: { lmin: lamMin(p.V), Emax: p.V, lKa: L.lKa, lKb: L.lKb, EK: L.EK / 1e3, on, Vnow: p.V },
      obs: { lam: sp.lam, I: sp.I, Vs, lmV },
    };
  },
  measures(p) {
    const L = lines(p.Z);
    return { lmin: lamMin(p.V), Emax: p.V, lKa: L.lKa, lKb: L.lKb, VK: L.EK / 1e3, EKa: L.EKa / 1e3 };
  },
  validity(p) {
    const L = lines(p.Z), out = ['特性X線の位置はモーズリーの法則による近似（モデルの値）で、実測とは数% ずれます。連続X線の形はクラマースの式による近似、線の高さ・幅は目安です。'];
    if (p.V * 1e3 <= L.EK) out.push(`加速電圧が K殻の電子をはじき出すのに足りない（eV < ${+(L.EK / 1e3).toPrecision(3)} keV）ので、特性X線（K系列）は出ません。`);
    return out;
  },
};
