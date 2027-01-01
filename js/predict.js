// 予測 → 実験 → 比較 → 誤概念の記録 → 確かめ直し（画面を持たない。記録の形と規則だけ）
//
// 記録の形（state.predictions・state.misc。v0.6 で入れ物・同期・サーバーの保護は用意済み。v0.7 から書き込む）
//   predictions[] = { p, t, k, … }   p＋t の組で1件（消えない。サーバーの CE010）
//     p   … 予測した対象：問題ID（問題の予測）・実験ID（EXP-…）・自由実験は "free:<シミュレーションID>"
//     k   … 'problem' | 'exp' | 'free'
//     c   … 選んだ選択肢の id（選択式の予測）。rel/ratio … 自由実験の予測（'up'|'down'|'same'、比）
//     r   … 予測の理由（任意、200字まで）
//     ok  … 予測が合っていたか（true/false。比べる前は null）
//     mc  … 選んだ選択肢に結びついた誤概念の ID（外れたときだけ）
//     ran … 実験を実行した（1）。res … 実験の結果 { rel, ratio, v: [測った値…] }
//     re  … 確かめ直しとして解いた誤概念の ID（復習から開いたとき）
//     u   … 最後に書き足した時刻（端末どうしで合わせるとき、新しい方の項目を採る）
//   misc[誤概念ID] = { n, last, u, s, due, src[], chk[] }
//     n    … 予測で検出した回数（減らない。サーバーの CE007）。last … 最後に検出した時刻（戻らない）
//     s    … 'open'（確かめ直しが必要）| 'checking'（1回確かめられた）| 'cleared'（続けて2回確かめられた）
//     due  … 次に確かめ直す時刻。src … 検出したときの予測 [{p, t}]（新しい5件）。chk … 確かめ直しの結果 [{t, ok, p}]（新しい10件）
//
// 方針：予測が外れることは失敗ではなく、学習の行動として記録する（予測した・実験した回数を数え、外れから学んだものを見せる）。
//       同じ誤概念で2回以上外れたら、同じ問いを繰り返す前に、前提となる概念を確かめるよう案内する。
export const FILE_VERSION = '0.10.1';

const DAY = 86400000;
export const REASON_MAX = 200;
export const MISC_TYPES = {
  condition: '公式の適用条件',
  meaning: '物理量の意味',
  direction: 'ベクトルの向き',
  conservation: '保存則',
  graph: 'グラフの読み方',
  math: '数学的な処理',
  causality: '現象の因果関係',
  idealization: '近似・理想化',
};
export const REL_LABEL = { up: '増える（大きくなる）', down: '減る（小さくなる）', same: '変わらない' };

const keyOf = (x) => `${x.p}|${x.t}`;

// 予測を確定する（結果を見る前）。同じ対象・同じ時刻は1件
export function recordPrediction(state, pred, now = Date.now()) {
  if (!pred || typeof pred.p !== 'string' || !pred.p) throw new Error('予測の対象がありません');
  const t = Number.isFinite(pred.t) ? pred.t : now;
  const r = typeof pred.r === 'string' ? pred.r.trim().slice(0, REASON_MAX) : '';
  const entry = { ...pred, t, ok: null, u: now };
  if (r) entry.r = r; else delete entry.r;
  if (!Array.isArray(state.predictions)) state.predictions = [];
  if (state.predictions.some(x => keyOf(x) === keyOf(entry))) entry.t = t + 1;   // 同じ時刻に2件（連打）は1ms ずらす
  state.predictions.push(entry);
  return entry;
}

// 予測の記録に結果を書き足す（消さない。項目を足すか上書きするだけ）
export function updatePrediction(state, ref, patch, now = Date.now()) {
  const x = (state.predictions || []).find(e => e.p === ref.p && e.t === ref.t);
  if (!x) return null;
  Object.assign(x, patch, { u: Math.max(now, (x.u || 0) + 1) });
  return x;
}

// 選択式の予測を答え合わせする：合っていたか・選んだ選択肢の誤概念
export function gradeChoice(item, choiceId) {
  const ch = (item.choices || []).find(c => c.id === choiceId);
  if (!ch) return { ok: null, mc: null };
  const ok = choiceId === item.answer;
  return { ok, mc: ok ? null : (ch.misconception || null) };
}

// 誤概念を検出した（予測が外れ、その選択肢が誤概念に結びついていた）
export function detectMisconception(state, id, src, now = Date.now()) {
  if (!id) return null;
  if (!state.misc || typeof state.misc !== 'object') state.misc = {};
  const m = state.misc[id] || { n: 0, last: 0 };
  const next = {
    ...m,
    n: (Number.isInteger(m.n) ? m.n : 0) + 1,
    last: Math.max(now, m.last || 0),
    u: Math.max(now, (m.u || 0) + 1),
    s: 'open',
    due: now + DAY,                       // 1日あけて確かめ直す
    src: [...(m.src || []), { p: src.p, t: src.t }].slice(-5),
    chk: m.chk || [],
  };
  state.misc[id] = next;
  return next;
}

// 確かめ直しの結果（別の問い・実験で、同じ誤概念の選択肢を選ばずに正しく予測できたか）
//   正しく予測できた：1回目 → 'checking'（3日後にもう一度）、続けて2回 → 'cleared'（30日後に軽く確かめる）
//   また同じ誤概念の選択肢を選んだ：検出として数え直す（n が増える）
//   別の理由で外れた（same = false）：この誤概念の検出とは数えず、まだ確かめられていないので翌日にもう一度
export function recheckMisconception(state, id, ok, src, now = Date.now(), { same = true } = {}) {
  const m = (state.misc || {})[id];
  if (!m) return null;
  const chk = [...(m.chk || []), { t: now, ok: !!ok, p: src && src.p }].slice(-10);
  if (!ok && same) {
    const d = detectMisconception(state, id, src || { p: 'recheck', t: now }, now);
    d.chk = chk;
    return d;
  }
  if (!ok) {
    state.misc[id] = { ...m, chk, u: Math.max(now, (m.u || 0) + 1), s: 'open', due: now + DAY };
    return state.misc[id];
  }
  // 続けて正しく予測できた回数：最後に外れた（検出した）時刻より後の確かめ直しだけを数える
  //   （外れたあとは数え直し。端末どうしで chk を足し合わせても、検出より前の成功は数えない）
  let streak = 0;
  for (let i = chk.length - 1; i >= 0 && chk[i].ok && chk[i].t > (m.last || 0); i--) streak++;
  const wasCleared = m.s === 'cleared';
  const cleared = wasCleared || streak >= 2;
  // 解消済みを時期が来て確かめ直せた → 90日後。解消したばかり → 30日後。1回目 → 3日後
  state.misc[id] = { ...m, chk, u: Math.max(now, (m.u || 0) + 1), s: cleared ? 'cleared' : 'checking', due: now + (wasCleared ? 90 : cleared ? 30 : 3) * DAY };
  return state.misc[id];
}

// 確かめ直しとして数えてよいか：記録があり、確かめ直す時期が来ている（同じ日に何度も答えて「確かめられた」にしない）
export function canRecheck(state, id, now = Date.now()) {
  const m = (state.misc || {})[id];
  return !!m && Number.isFinite(m.due) && m.due <= now;
}

// 確かめ直しの時期が来た誤概念（新しい検出ほど先）。解消済みのものも、30日・90日後に軽く確かめ直す
export function dueMisconceptions(state, now = Date.now()) {
  return Object.entries(state.misc || {})
    .filter(([, m]) => m && Number.isFinite(m.due) && m.due <= now)
    .sort((a, b) => (b[1].last || 0) - (a[1].last || 0))
    .map(([id, m]) => ({ id, ...m }));
}
// まだ解消していない誤概念（時期に関係なく）
export function openMisconceptions(state) {
  return Object.entries(state.misc || {}).filter(([, m]) => m && m.s !== 'cleared').map(([id, m]) => ({ id, ...m }))
    .sort((a, b) => (b.last || 0) - (a.last || 0));
}
// 同じ誤概念を2回以上検出していて、まだ解消していない → 前提の概念から確かめる
export const needsBasics = (m) => !!m && (m.n || 0) >= 2 && m.s !== 'cleared';

// 前提の概念をたどる（concept.requires。近い順・重複なし・自分は含めない）
export function prerequisites(K, conceptIds, depth = 2) {
  const out = [], seen = new Set(conceptIds);
  let frontier = conceptIds.slice();
  for (let d = 0; d < depth && frontier.length; d++) {
    const next = [];
    for (const id of frontier) for (const r of ((K.concept[id] || {}).requires || [])) {
      if (seen.has(r)) continue;
      seen.add(r); if (K.concept[r]) { out.push(K.concept[r]); next.push(r); }
    }
    frontier = next;
  }
  return out;
}

// 誤概念を確かめ直す問い：その誤概念の選択肢を含む予測（実験・問題）。直前に検出したもの以外を先に
export function recheckItems(items, id, avoid = []) {
  const has = items.filter(it => (it.choices || []).some(c => c.misconception === id));
  const fresh = has.filter(it => !avoid.includes(it.p));
  return fresh.length ? fresh : has;
}

// 予測と実験の記録のまとめ（外れた数を責めない。「予測した」「確かめた」「外れから学んだ」を数える）
export function predictionStats(state) {
  const P = state.predictions || [];
  const misc = Object.values(state.misc || {});
  return {
    n: P.length,
    ran: P.filter(x => x.ran).length,
    hit: P.filter(x => x.ok === true).length,
    miss: P.filter(x => x.ok === false).length,
    found: misc.length,
    cleared: misc.filter(m => m.s === 'cleared').length,
  };
}

// 最後の予測（対象ごと。画面に「前回の予測」を出す）
export function lastPrediction(state, p) {
  let best = null;
  for (const x of state.predictions || []) if (x.p === p && (!best || x.t > best.t)) best = x;
  return best;
}
