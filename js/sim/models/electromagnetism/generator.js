// 交流発電機：一様な磁場の中で一定の角速度で回るコイル（v0.7.5）
//   座標：磁場 B は +x 向き（画面の右向き）。回転軸は z（紙面に垂直）。コイルの面の法線 n が x 軸となす角 θ = ωt（反時計回り）
//   コイル（巻き数 N・面積 S）を貫く磁束 Φ = BS cos θ、鎖交磁束 NΦ
//   誘導起電力 V = −N dΦ/dt = NBSω sin ωt（最大値 V₀ = NBSω）
//   電流 I = V/(R + r)（R：負荷の抵抗、r：コイルの抵抗）。コイルの自己インダクタンスは無視する（電流は起電力と同じ位相）
//   電流が流れるコイルは磁場から力のモーメント −NBSI sin θ を受ける（回転を妨げる向き：レンツの法則）。
//   一定の角速度で回し続けるには、外から N = NBSI sin θ（≥ 0）の力のモーメントを加える必要がある。
//   外からの仕事率 Nω = NBSIω sin θ = VI（発電の電力）= I²(R + r)（抵抗の発熱）
//   平均の電力 P̄ = V₀²/(2(R + r))、負荷で使われる平均の電力 P̄_R = V₀² R/(2(R + r)²)
// p = { N（巻き数）, B [T], S [cm²], f [Hz]（回転数）, R [Ω], r [Ω] }
export const FILE_VERSION = '0.7.5';
const TAU = 2 * Math.PI;

export function parts(p) {
  const S = p.S * 1e-4, w = TAU * p.f, V0 = p.N * p.B * S * w, Rt = p.R + p.r;
  return { S, w, V0, Rt, I0: V0 / Rt, T: 1 / p.f, Pavg: V0 * V0 / (2 * Rt), PRavg: V0 * V0 * p.R / (2 * Rt * Rt) };
}

export default {
  id: 'elm.generator',
  integrator: 'analytic',
  parts,
  duration(p) { return 3 / p.f; },
  sample(p) { return 1 / p.f / 240; },
  playRate(p) { return Math.min(1, 1 / p.f); },   // 速く回すときも、1 回転を 1 秒より速く見せない
  at(p, t) {
    const P = parts(p), th = P.w * t, c = Math.cos(th), s = Math.sin(th);
    const Phi = p.B * P.S * c;                       // 1 巻きを貫く磁束
    const emf = P.V0 * s, I = emf / P.Rt;
    const torque = p.N * p.B * P.S * I * s;          // 外から加える力のモーメント（≥ 0）
    return {
      t, th: (th * 180 / Math.PI) % 360, Phi, NPhi: p.N * Phi, emf, I, VR: I * p.R,
      torque, Tm: -torque,                            // Tm：磁場から受ける力のモーメント（回転と逆向き）
      P: emf * I, Pm: torque * P.w, heat: I * I * P.Rt,
    };
  },
  measures(p) {
    const P = parts(p);
    return { V0: P.V0, I0: P.I0, Ve: P.V0 / Math.SQRT2, Pavg: P.Pavg, PRavg: P.PRavg, Tmax: p.N * p.B * P.S * P.I0, T: P.T };
  },
  validity() { return ['コイルの自己インダクタンスは無視しています（電流は起電力と同じ位相で流れます）。回転の速さは一定に保つとします。']; },
};
