// 問題の内容の版と学習記録（ぶつりば v0.9.1。Lemma v0.70.14 の js/revisions.js をそのまま移したもの）
//
// 学習記録（state.log・pstat・problems）は問題 ID で紐づく。同じ ID のまま問題を本質的に作り直したとき
// （content/revisions.json の major。tools/check_revisions.py）、作り直す前の問題を解いた記録を
// 新しい問題の記録として扱わないために、ここで「今の版の記録」だけを取り出す。
//
// 方針
//   ・保存されている記録は書きかえない・消さない。
//     旧版の記録は「旧版の記録」として残し、読むときに除くだけ。
//   ・問題の索引 entry に ep（版。2 以上のときだけある）と rs（その版の公開時刻・ミリ秒。注記の表示用）がある。
//   ・ぶつりば v0.9.1 からは、新しい解答の記録・メモに、そのとき画面に出した問題の版 v を書く
//     （v はその端末が読んでいる data/index.json の版。本文も同じ索引のハッシュで確かめて読むので、表示した問題と一致する）。
//     改題した問題では、復習状態・解いた回数にも v を書く。
//   ・どの版の記録か（時刻では決めない）：
//       v があれば v、無ければ版 1（v0.9.0 までのアプリの記録）とみなし、それがその問題の今の版と同じときだけ今の版。
//       → 改題した問題（版 2 以上）では、v の無い記録はすべて旧版。更新前のアプリ（古い PWA のキャッシュ・
//         更新していない端末・オフライン中の端末・古いバックアップ）が改題後に書いた記録も、新しい版に混ざらない。
//         代わりに、v0.8.0〜v0.9.0 のアプリで改題後の問題を解いた記録も旧版に数える（混ざるより、数えない方を選ぶ）。
//       → 古いデータのまま v0.9.1 以降のアプリで解いた記録は、古い版の v を持つので、やはり旧版になる。
//   ・軽微な修正（minor）は版を変えないので、記録はそのまま今の版として使う。
//   ・ブックマーク・予測と誤概念の記録・暗記カードは、版で分けない（消えない・持ち越す）。メモは版ごとに分けて見せる（explainsOf）。
//   ・問題データに無い ID（削除・改名）の記録は、今までどおりそのまま通す（点検の警告は store.js の audit）。
export const FILE_VERSION = '0.10.0';

const fin = (v) => typeof v === 'number' && Number.isFinite(v);
export const epochOf = (entry) => (entry && Number.isInteger(entry.ep) && entry.ep > 1 ? entry.ep : 1);
const sinceOf = (entry) => (entry && fin(entry.rs) ? entry.rs : 0);   // 注記の表示用（判定には使わない）

const tagOf = (x) => (Number.isInteger(x.v) && x.v >= 1 ? x.v : 1);
// 1回の解答の記録 l が、問題 entry の今の版のものか
export function isCurrentLog(l, entry) {
  if (!entry) return true;
  return tagOf(l) === epochOf(entry);
}
// 復習状態 pstat・解いた回数 problems の値（{ last, v? }）が今の版のものか
export function isCurrentStat(st, entry) {
  if (!st || !entry) return true;
  return tagOf(st) === epochOf(entry);
}
// メモ（state.explains[pid] = [{ t, text, v? }]）を今の版と旧版に分ける（消さない）
export function explainsOf(state, entry) {
  const all = ((state && state.explains) || {})[entry && entry.id] || [];
  const current = [], archived = [];
  for (const x of all) (isCurrentLog(x, entry) ? current : archived).push(x);
  return { current, archived };
}

// 今の版の記録だけを取り出した「見かけの記録」。保存はしない（書きこみは state 本体へ）。
//   entryById：問題の索引（Map）。改題した問題が1問も無ければ、state をそのまま返す（速い）。
//   problems[pid] の解いた回数 n は、改題した問題では今の版の解答の記録の数に数え直す（保存されている n は減らせないため）。
export function currentView(state, entryById) {
  const revised = [];
  if (entryById) for (const e of entryById.values()) if (epochOf(e) > 1) revised.push(e);
  if (!revised.length || !state) return state;
  const rev = new Map(revised.map(e => [e.id, e]));
  const log = state.log || [];
  let dropped = 0;
  const keep = [];
  const n = new Map(), last = new Map();
  for (const l of log) {
    const e = l && rev.get(l.p);
    if (e && !isCurrentLog(l, e)) { dropped++; continue; }
    keep.push(l);
    if (e) { n.set(l.p, (n.get(l.p) || 0) + 1); last.set(l.p, Math.max(last.get(l.p) || 0, l.t)); }
  }
  const pstat = { ...(state.pstat || {}) }, problems = { ...(state.problems || {}) };
  let changed = dropped > 0;
  for (const [pid, e] of rev) {
    if (pstat[pid] && !isCurrentStat(pstat[pid], e)) { delete pstat[pid]; changed = true; }
    const pr = problems[pid];
    if (!pr) continue;
    if (n.has(pid)) {
      const v = { ...pr, n: n.get(pid), last: last.get(pid) };
      if (v.n !== pr.n || v.last !== pr.last) changed = true;
      problems[pid] = v;
    } else if (!isCurrentStat(pr, e)) { delete problems[pid]; changed = true; }
  }
  // メモ：改題した問題では今の版のメモだけ（旧版のメモは explainsOf で旧版として見せる。消さない）
  const explains = { ...(state.explains || {}) };
  for (const [pid, e] of rev) {
    const x = explains[pid];
    if (!Array.isArray(x)) continue;
    const c = x.filter(m => isCurrentLog(m, e));
    if (c.length !== x.length) { explains[pid] = c; changed = true; }
  }
  if (!changed) return state;
  return { ...state, log: dropped ? keep : log, pstat, problems, explains };
}

// 問題 pid の旧版の記録（画面の注記用）：{ count, last, since, epoch }。旧版の記録が無ければ null
export function archivedOf(state, entry) {
  if (!state || epochOf(entry) === 1) return null;
  let count = 0, last = 0;
  for (const l of state.log || []) if (l && l.p === entry.id && !isCurrentLog(l, entry)) { count++; last = Math.max(last, l.t); }
  return count ? { count, last, since: sinceOf(entry), epoch: epochOf(entry) } : null;
}

// 記録を書くときに付ける版の印。解答の記録・メモには常に v を付ける（1 でも）。
// 復習状態・解いた回数には、改題した問題（版 2 以上）のときだけ v を付ける（データを増やさないため）
export const logTag = (entry) => ({ v: epochOf(entry) });
export const statTag = (entry) => (epochOf(entry) > 1 ? { v: epochOf(entry) } : {});
// 書きこむ前の「今の版の」復習状態（旧版なら無かったものとして扱う＝新しい問題として復習を始める）
export const currentStat = (st, entry) => (isCurrentStat(st, entry) ? st : undefined);
