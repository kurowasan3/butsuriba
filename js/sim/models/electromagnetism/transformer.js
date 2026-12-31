// 理想変圧器（v0.7.5）
//   1次コイル N₁ 巻き・2次コイル N₂ 巻き。鉄心の磁束はすべて両方のコイルを貫き（漏れ磁束なし）、
//   コイルの抵抗・鉄心の損失・励磁電流は無視する（理想変圧器）。
//   1次側に交流電圧 v₁ = √2 V₁ sin ωt（V₁ は実効値）。巻き数比 n = N₂/N₁
//     電圧：v₂/v₁ = N₂/N₁ = n（同じ磁束の変化 dΦ/dt が両方のコイルを貫く：v = N dΦ/dt）
//     電流：i₂ = v₂/R、i₁ = n i₂（電力が等しい：v₁ i₁ = v₂ i₂）
//     1次側から見た抵抗 R₁ = v₁/i₁ = R/n²
//   向きの約束：v₂・i₂ は v₁ と同じ位相になる向き（負荷の抵抗の電圧の向き）を正とする。
//   鉄心の磁束 Φ = −(√2 V₁/(N₁ω)) cos ωt（v₁ = N₁ dΦ/dt から。平均 0）
// p = { V1 [V]（実効値）, n（N₂/N₁）, R [Ω]（負荷）, f [Hz], N1（1次の巻き数。磁束の大きさのため） }
export const FILE_VERSION = '0.7.5';
const TAU = 2 * Math.PI;

export function parts(p) {
  const V2 = p.n * p.V1, I2 = V2 / p.R, I1 = p.n * I2;
  return { V2, I2, I1, P1: p.V1 * I1, P2: V2 * I2, R1: p.R / (p.n * p.n), w: TAU * p.f, Phi0: Math.SQRT2 * p.V1 / (p.N1 * TAU * p.f) };
}

export default {
  id: 'elm.transformer',
  integrator: 'analytic',
  parts,
  duration(p) { return 3 / p.f; },
  sample(p) { return 1 / p.f / 240; },
  playRate(p) { return 1 / (2 * p.f); },   // 1 周期を 2 秒で見せる
  at(p, t) {
    const P = parts(p), s = Math.sin(P.w * t);
    const v1 = Math.SQRT2 * p.V1 * s, v2 = p.n * v1, i2 = v2 / p.R, i1 = p.n * i2;
    return { t, ph: t * p.f, v1, v2, i1, i2, p1: v1 * i1, p2: v2 * i2, Phi: -P.Phi0 * Math.cos(P.w * t) * 1e3 };
  },
  measures(p) { const P = parts(p); return { V2: P.V2, I1: P.I1, I2: P.I2, P1: P.P1, P2: P.P2, R1: P.R1, Phi0: P.Phi0 * 1e3 }; },
  validity() { return ['理想変圧器（漏れ磁束・コイルの抵抗・鉄心の損失・励磁電流を無視）のモデルです。実際の変圧器では、2次側の電力は1次側より少し小さくなります。']; },
};
