// 棒（剛体）のつり合いと力のモーメント。一様な棒（長さ L、質量 M）に、おもり（質量 m = mr·M）をのせて少しずつ動かす
//   setup = 0：はしご。なめらかな鉛直の壁に立てかけ、下端はあらい床（静止摩擦係数 μ）。床となす角 θ
//     力：重力 Mg（中点）・mg（下端から sL）、床の垂直抗力 N₁・静止摩擦力 f（壁の向き）、壁の垂直抗力 N₂（水平）
//     つり合い：N₁ = (M + m)g、f = N₂、下端のまわりのモーメント N₂ L sinθ = g cosθ (M L/2 + m s L)
//     すべらない条件：f ≤ μN₁  ⇔  tanθ ≥ (M/2 + m s)/(μ(M + m))
//   setup = 1：2つの支えにのせた板（てこ）。左端 A（x = 0）と台の角 B（x = dL）で支え、おもりを右へ動かす
//     つり合い：N₁ + N₂ = (M + m)g、B のまわりのモーメント N₁ dL = Mg(d − 1/2)L + mg(d − s)L
//     倒れない条件：N₁ ≥ 0（A から離れると、B を軸に回って倒れる）
//   どちらも「倒そう・すべらせようとするモーメント」と「支えが出せる最大のモーメント」を比べる形に書ける：
//     はしご（下端のまわり）：τ_倒 = g cosθ L (M/2 + m s)、τ_支 = μN₁ L sinθ（壁の力の最大 μN₁ による）
//     板（B のまわり）：τ_倒 = mg L max(0, s − d)、τ_支 = Mg L (d − 1/2) + mg L max(0, d − s)
//   おもりは時刻とともに下端（左端）から位置 s まで一定の速さで動く。つり合えなくなった時刻で止める
// p = { setup, theta [rad], mu, mr, s（棒の長さに対する割合）, d（板：台の角の位置の割合） }
export const FILE_VERSION = '0.7.4';
export const L = 2, M = 5, G = 9.8;   // 棒の長さ [m]・質量 [kg]、重力加速度 [m/s²]
const SPEED = 0.2;   // おもりの動く速さ（棒の長さの割合 / s）

export default {
  id: 'mech.rigid',
  integrator: 'analytic',
  endName: 'つり合えなくなる',
  // おもりが位置 s（割合）にあるときの力
  forces(p, s) {
    const m = p.mr * M;
    if (!p.setup) {
      const N1 = (M + m) * G, N2 = G * (M / 2 + m * s) / Math.tan(p.theta), f = N2, fmax = p.mu * N1;
      const tauTip = G * Math.cos(p.theta) * L * (M / 2 + m * s), tauHold = fmax * L * Math.sin(p.theta);
      return { N1, N2, f, fmax, tauTip, tauHold, ok: f <= fmax * (1 + 1e-12) ? 1 : 0 };
    }
    const N1 = G * (M * (p.d - 0.5) + m * (p.d - s)) / p.d, N2 = (M + m) * G - N1;
    const tauTip = m * G * L * Math.max(0, s - p.d), tauHold = M * G * L * (p.d - 0.5) + m * G * L * Math.max(0, p.d - s);
    return { N1, N2, f: 0, fmax: 0, tauTip, tauHold, ok: N1 >= -1e-9 ? 1 : 0 };
  },
  // つり合えなくなるおもりの位置（割合）。0〜1 の中で起こらなければ null。はじめからつり合えないなら 0
  critical(p) {
    const m = p.mr * M;
    if (!this.forces(p, 0).ok) return 0;
    let sc;
    if (!p.setup) sc = m > 0 ? (p.mu * (M + m) * Math.tan(p.theta) - M / 2) / m : Infinity;
    else sc = m > 0 ? p.d + M * (p.d - 0.5) / m : Infinity;
    return sc >= 0 && sc <= 1 ? sc : null;
  },
  pos(p, t) { return Math.min(p.s, SPEED * t); },
  duration(p) { return Math.max(1, p.s / SPEED + 0.6); },
  endTime(p) { const sc = this.critical(p); return sc != null && sc > 0 && sc < p.s ? sc / SPEED : null; },
  at(p, t) { const s = this.pos(p, t); return { t, xw: s * L, ...this.forces(p, s) }; },
  // はしご：おもりが位置 s のとき、すべらない最小の角度
  minAngle(p) { const m = p.mr * M; return p.mu > 0 ? Math.atan((M / 2 + m * p.s) / (p.mu * (M + m))) * 180 / Math.PI : 90; },
  measures(p) {
    const sc = this.critical(p);
    return { xCrit: sc == null ? null : sc * L, thetaMin: p.setup ? null : this.minAngle(p) };
  },
  validity(p) {
    const out = [];
    if (p.setup) out.push('板（2つの支え）では、角度と摩擦係数は使いません（力はすべて鉛直なので、摩擦力ははたらきません）。');
    else if (p.mu === 0) out.push('μ = 0 では摩擦力がはたらかないので、はしごはどんな角度でも立てかけられません。');
    if (!this.forces(p, 0).ok) out.push('おもりを置く前から、つり合えません。');
    return out;
  },
};
