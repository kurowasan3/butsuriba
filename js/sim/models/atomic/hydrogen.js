// 水素原子のエネルギー準位（ボーア模型）と、準位の間の遷移・光子（v0.7.3・Phase 2-4 第2段階。設計 docs/phase2-4_stage2_design.md §3-3）
//   E_n = −E₁/n² は**水素原子（と、電子が1個の水素に似たイオン）**の準位の式。ほかの原子の準位には、そのまま使えない
//   エネルギー状態のデータ（準位の一覧 levels と遷移 transition）を1か所で作り、図・光子のエネルギー・振動数・波長はすべてここから出す
//     遷移 ni → nf：ΔE = E_nf − E_ni（> 0 吸収・< 0 放出・0 遷移なし）、光子のエネルギー E_ph = |ΔE|
//     振動数 ν = E_ph/h、波長 λ = c/ν = hc/E_ph
//   nf = 0 は n = ∞（E = 0。イオン化。ni からのイオン化に要する最小のエネルギー）
//   p = { E1 [eV]（問題が指定する定数）, ni, nf, h [×10⁻³⁴ J·s], c [×10⁸ m/s], e [×10⁻¹⁹ C]（定数。問題の指定がなければ既定値） }
export const FILE_VERSION = '0.7.3';
export const NMAX = 7;   // 図に描く準位の数の上限（遷移はこの範囲と n = ∞）

const k = (p) => ({ h: p.h * 1e-34, c: p.c * 1e8, e: p.e * 1e-19 });
export const energy = (p, n) => (n === 0 ? 0 : -p.E1 / (n * n));   // [eV]。n = 0 は ∞

// 準位の一覧（n = 1〜nmax と ∞）
export function levels(p, nmax = NMAX) {
  const out = [];
  for (let n = 1; n <= nmax; n++) out.push({ n, E: energy(p, n) });
  out.push({ n: 0, E: 0, inf: true });
  return out;
}

// 遷移と光子
// n = ∞（E = 0）は束縛状態ではなく、連続状態（電子が自由に動ける状態）の下端。
//   nf = 0 は「イオン化に必要な最小のエネルギー」（電子が運動エネルギー 0 で離れる場合）の遷移として扱い、ふつうの準位の間の遷移と区別する（type: 'ionization'）
//   n = ∞ から準位への再結合（ni = 0）は扱わない：自由電子の運動エネルギーが光子のエネルギーに加わるので、準位の差だけでは決まらない
export function transition(p) {
  const ni = Math.round(p.ni), nf = Math.round(p.nf);
  if (ni === 0) throw new Error('n = ∞ からの遷移（再結合）は扱いません。自由電子の運動エネルギーが光子のエネルギーに加わるため、準位の差だけでは決まりません');
  const Ei = energy(p, ni), Ef = energy(p, nf), dE = Ef - Ei;
  const { h, c, e } = k(p);
  const Eph = Math.abs(dE);
  const kind = dE > 0 ? 'absorption' : dE < 0 ? 'emission' : 'none';
  const nu = Eph * e / h;
  return { ni, nf, Ei, Ef, dE, Eph, kind, type: nf === 0 ? 'ionization' : kind === 'none' ? 'none' : 'bound', nu, lam: Eph > 0 ? c / nu : Infinity, ionize: nf === 0 };
}

export default {
  id: 'atom.hydrogen',
  static: true,
  energy, levels, transition,
  profile(p) {
    const L = levels(p).filter(l => !l.inf), t = transition(p);
    return {
      state: { ni: t.ni, nf: t.nf, Ei: t.Ei, Ef: t.Ef, dE: t.dE, Eph: t.Eph, nu: t.nu / 1e14, lam: t.lam * 1e9, emit: t.kind === 'emission' ? 1 : 0, absorb: t.kind === 'absorption' ? 1 : 0 },
      obs: { n: L.map(l => l.n), E: L.map(l => l.E), dEn: L.map(l => Math.abs(l.E - t.Ef)) },   // dEn：準位 n と、あとの状態のエネルギーの差（v0.7.5）
    };
  },
  measures(p) { const t = transition(p); return { Eph: t.Eph, nu: t.nu / 1e14, lam: t.lam * 1e9, Eion: -energy(p, Math.round(p.ni)) }; },
  validity() { return ['E_n = −E₁/n² は水素原子（と、電子が1個の水素に似たイオン）の準位の式です。ほかの原子の準位には、そのまま使えません。']; },
};
