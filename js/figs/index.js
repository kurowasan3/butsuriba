// 物理図のエンジン（v0.7.2・Phase 2-3）：図の型の一覧と、場面から図を作る入口
//   図の指定（problem.json の figures[]）：{ format: "sim-figure", sim: { id, preset, t }, figure: { type, ...options } }
//   図の数値は場面（js/sim/scene.js）のモデルから作り、図ごとの check で物理的な矛盾を機械的に調べる（tools/check_scenes.mjs）
import { resolveScene } from '../sim/scene.js';
import { setViewWidth } from './svg.js';
import spring from './spring.js';
import fbd from './incline.js';
import { traveling, standing } from './wave.js';
import rays from './lens.js';
import circuit from './circuit.js';
import pv from './pv.js';
import trajectory from './trajectory.js';
import fieldMotion from './field-motion.js';
import levels from './levels.js';
import doppler2d from './doppler2d.js';
import cycleFig from './cycle.js';
export const FILE_VERSION = '0.7.2';

export const FIGURE_TYPES = Object.fromEntries([spring, fbd, traveling, standing, rays, circuit, pv, trajectory, fieldMotion, levels, doppler2d, cycleFig].map(t => [t.type, t]));

// sims：{ ID: 登録簿の定義 }、spec：{ sim: { id, preset, t }, figure: { type, ... } }
export async function renderSceneFigure(sims, spec, { width = null } = {}) {
  const T = FIGURE_TYPES[spec.figure.type];
  if (!T) throw new Error(`図の型 ${spec.figure.type} がありません`);
  if (!T.sims.includes(spec.sim.id)) throw new Error(`図の型 ${T.type} はシミュレーション ${spec.sim.id} には使えません（${T.sims.join('・')}）`);
  const scene = await resolveScene(sims, spec.sim);
  const { type, ...opts } = spec.figure;
  setViewWidth(width);
  let out;
  try { out = T.render(scene, opts); } finally { setViewWidth(null); }
  return { scene, out, check: () => T.check(scene, out) };
}
