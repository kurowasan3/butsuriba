import { mountFigures, setFigureEsc } from './problem/figures.js';
import { bigOps, formatSolution, solutionSections } from './problem/solution.js';
// 版の確認用（古いファイルに FILE_VERSION が無くても読み込みが止まらないよう名前空間で取り込む）
import * as M_FIG from './problem/figures.js';
import * as M_SCHED from './scheduler.js';
import * as M_PARSER from './parser.js';
import * as M_CAT from './catalog.js';
import * as M_ANS from './answer.js';
import * as M_UI from './ui.js';
import * as M_STORE from './store.js';
import * as M_PRED from './predict.js';
import * as M_EXPV from './views/experiment.js';
import * as M_EXP from './sim/experiment.js';
import * as M_GRADE from './grading.js';
import * as M_UNITS from './units.js';
import { KEY, freshState, createStore, audit, makeBackup, readBackup, restoreState, counts, mergeState, BROKEN_PREFIX } from './store.js';
import { gradeField, sigHintOf, matchWrong, splitUserUnit, VERDICTS, VERDICT_CODE } from './grading.js';
import { parseSpec, checkField, fieldHint, fieldUnit, fieldTeX, condTeX, exprTeX, splitAnswerHTML } from './answer.js';
import { ICON, play, setSound, applyTheme, stopPageBounce, MASCOT_SVG, MASCOT_NAME, mascotMessage } from './ui.js';
import { review, retrievability, dayKey } from './scheduler.js';
import {
  LEVELS, SUBJECT_ORDER, FIELDS, ENTRIES, META, fieldByKey, entryById, loadCatalog, ensureBodies, getBody,
  subjectsWithFields, pool, pickPractice, pickReview, dueEntries, nextReviewTime, loadKnowledge, pickToday, similarTo, valueOf, VALUES,
} from './catalog.js';
import { currentView, archivedOf, logTag, statTag, currentStat, isCurrentLog } from './revisions.js';

const VERSION = '0.10.0';
let sync = null, syncApplying = false, syncStatus = null;   // アカウントと同期（initSync で用意）
const $ = (sel, el = document) => el.querySelector(sel);
const $$ = (sel, el = document) => [...el.querySelectorAll(sel)];

// ---------- 保存（v0.6：読み書き・移行・控えは js/store.js。Lemma v0.28 と同じ仕組み） ----------
//   読めない記録は上書きせずに退避、保存に失敗したら前の記録のまま、別のタブの保存とは合わせてから保存する。
//   保存キーは celestia.v1（同じドメインの Lemma の lemma.v2・SPINOZA（旧名ぶつりば）の lemma-physics.v1 と混ざらない）。
// localStorage そのものを使えない環境（一部のプライベートモード・保存を禁止した設定）だけ、この画面の中だけで動く。
//   getItem の一時的な失敗はここでは判定しない（store.js が「読めない」として扱い、保存のときに読み直す）
let LS, noStorage = false;
try { LS = window.localStorage; if (!LS) throw new Error('no localStorage'); } catch {
  noStorage = true;
  const m = new Map();
  LS = { getItem: k => (m.has(k) ? m.get(k) : null), setItem: (k, v) => m.set(k, String(v)), removeItem: k => m.delete(k), key: i => [...m.keys()][i] ?? null, get length() { return m.size; } };
}
const store = createStore(LS, { app: VERSION });
const boot = store.load();
let state = boot.state;
// 設定・選んだ分野などが変わった時刻（端末どうしで食い違ったら新しい方を採る）
let lwwSig = null;
let saveWarned = false;
let persistAsked = false;
const SAVE_MSG = {
  quota: 'この端末の保存領域がいっぱいで、記録を保存できませんでした（前に保存した記録は残っています）。設定から書き出しておいてください。',
  write: 'この端末に記録を書き込めませんでした（前に保存した記録は残っています）。設定から書き出しておいてください。',
  read: 'この端末に保存した記録を読めないため、上書きしないよう保存を止めています。しばらくしてから再読み込みしてください。',
  verify: '記録を保存できたか確かめられませんでした。設定から書き出しておいてください。',
  verify_read: '記録を保存できたか確かめられませんでした。設定から書き出しておいてください。',
  conflict: 'ほかの画面と同時に保存が重なりました。この画面の記録は残っています。もう一度操作すると保存します。',
  invalid: '記録の形が正しくないため、保存を止めました（前に保存した記録は残っています）。設定から書き出しておいてください。',
  broken: '読めなかった記録を退避できなかったため、この端末への保存を止めています。設定から書き出しておいてください。',
  migrate: '記録を新しい形に移せなかったため、元の記録を守るよう保存を止めています。アプリを更新してから再読み込みしてください。',
  newer: '新しい版のぶつりばで保存された記録なので、この版では保存しません（元の記録はそのまま）。ページを再読み込みしてアプリを更新してください。',
  serialize: '記録を保存できませんでした。設定から書き出しておいてください。',
};
const BIG = 3e6;   // 保存している記録がこの文字数を超えたら1回知らせる（localStorage は多くのブラウザで約500万文字）
let bigWarned = false;
const lwwOf = (st) => JSON.stringify([st.settings, st.practice, st.simPrefs, st.cardPrefs]);
// 今の版の記録（v0.9.1。js/revisions.js・Lemma v0.70.14 と同じ）：本質的に改題した問題の、改題前の記録を除いた見かけの記録。
//   読む（集計・出題・復習の選び方・定着度）ときは cur()、書くときは state 本体。保存はしない。
//   state を書きかえたら save() が viewRev を進めるので、次の cur() で作り直す。
let viewRev = 0, viewMemo = null;
function cur() {
  if (viewMemo && viewMemo.st === state && viewMemo.rev === viewRev && viewMemo.n === state.log.length && viewMemo.size === entryById.size) return viewMemo.v;
  const v = currentView(state, entryById);
  viewMemo = { st: state, rev: viewRev, n: state.log.length, size: entryById.size, v };
  return v;
}
function save() {
  viewRev++;
  const sig = lwwOf(state);
  if (lwwSig !== null && sig !== lwwSig) state.settingsAt = Date.now();
  lwwSig = sig;
  const r = store.save(state);
  // 別のタブが先に保存していた：その記録と合わせた結果を、この画面の記録にも入れる（同じオブジェクトのまま）
  if (r.merged) {
    for (const k of Object.keys(state)) if (!(k in r.merged)) delete state[k];
    for (const k of Object.keys(r.merged)) state[k] = r.merged[k];
    lwwSig = lwwOf(state);   // ほかのタブで変えた設定を、この画面で変えたことにしない
  }
  if (!r.ok && !saveWarned) {   // 黙って失うと気づけないので、1回だけ知らせる
    saveWarned = true; setTimeout(() => toast(SAVE_MSG[r.reason] || SAVE_MSG.serialize), 0);
  }
  if (r.ok) saveWarned = false;
  if (r.ok && r.size > BIG && !bigWarned) { bigWarned = true; setTimeout(() => toast('保存している学習記録が大きくなり、この端末の保存領域の上限に近づいています。設定から書き出しておいてください。'), 0); }
  if (sync && !syncApplying) sync.schedule();
  return r.ok;
}
// 設定（ログアウトして消す・アカウントの記録に切り替える・すべて消す、で残すもの）
const keepSettings = (st) => ({ settings: st.settings, practice: st.practice, simPrefs: st.simPrefs, cardPrefs: st.cardPrefs, settingsAt: st.settingsAt });

// ---------- アカウントと同期（js/sync.js を読めないときは、この機能なしで動く）
function initSync() {
  import('./sync.js').then((M) => {
    if (M.FILE_VERSION !== VERSION) showBanner(`<b>古いファイルが混ざっています（v${VERSION}）</b>js/sync.js が更新されていません。リポジトリにzipの中身をすべて上書きアップロードしてください。`);
    if (!M.enabled()) return;
    sync = M.createSync({
      getState: () => state,
      applyState: (merged) => {
        syncApplying = true;
        // 通信している間にこの端末で解いた分を落とさないよう、今の記録ともう一度合わせてから入れる
        merged = mergeState(state, merged);
        for (const k of Object.keys(merged)) state[k] = merged[k];
        save();
        syncApplying = false;
        // 解いている途中でなければ、画面を描き直して新しい記録を見せる
        const tab = (location.hash || '#today').slice(1).split('=')[0];
        if (!session && ['today', 'map', 'settings'].includes(tab) && !document.activeElement?.matches('input, textarea')) route();
      },
      onStatus: (s) => { syncStatus = s; const el = $('#acct'); if (el) drawAccount(); },
    });
    syncStatus = sync.status();
    if ((location.hash || '').startsWith('#settings')) renderSettings();
    if (sync.loggedIn()) sync.syncNow({ auto: true });
    document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'hidden') sync.syncNow({ auto: true }); });
    window.addEventListener('online', () => sync.syncNow({ auto: true }));
  }).catch(() => { /* 同期なし */ });
}
// ログイン直後：端末とアカウントの両方に記録があるときだけ、合わせるかを聞く（共用の端末で他人の記録が混ざらないように）
async function firstSyncAfterLogin() {
  let remote = null;
  try { remote = await sync.peek(); } catch { /* 取れなければいつもの同期に任せる */ }
  if (remote && remote.n && hasRecords(state)) {
    const ln = state.log.length, last = remote.last ? new Date(remote.last).toLocaleDateString('ja-JP') : '';
    const k = await choose({ title: 'この端末の記録をアカウントに合わせますか？',
      body: `この端末に解答の記録が ${ln}件、アカウントに ${remote.n}件（最後は ${esc(last)}）あります。`,
      options: [{ key: 'merge', label: '合わせる（両方の記録を残す）', cls: 'primary' },
        { key: 'remote', label: 'アカウントの記録だけを使う（この端末の分は書き出してから消す）' }] });
    if (k === 'remote') {
      download(`butsuriba-この端末の記録-${dayKey()}.json`, JSON.stringify(makeBackup(state, VERSION), null, 1), 'application/json');
      // 端末の記録を空にしてから同期すると、アカウントの記録だけになる（設定は端末のまま）
      //   fence：ほかのタブに残っている古い記録が、あとで持ち込まれないようにする
      const r = store.replace(state, { ...freshState(), ...keepSettings(state) }, null, { fence: true });
      if (!r.ok) { toast(`${SAVE_MSG[r.reason] || SAVE_MSG.write}（切り替えていません）`); await sync.logout(); return; }
      state = r.state; lwwSig = null; session = null; clearSavedSession();
      await sync.syncNow(); toast('アカウントの記録に切り替えました'); route(); return;
    }
    if (!k) { await sync.logout(); toast('ログインを取りやめました'); return; }
  }
  await sync.syncNow(); toast('ログインしました'); route();
}
function drawAccount() {
  const box = $('#acct');
  if (!box) return;
  if (!sync) { box.innerHTML = '<p class="muted" style="margin:0">この版では同期を使えません。</p>'; return; }
  const s = syncStatus || sync.status();
  if (!sync.loggedIn()) {
    box.innerHTML = `
      <p style="margin:0 0 10px">ログインすると、学習記録を複数の端末で使え、サーバーにも保存されます。ログインしなくても、今まで通りこの端末だけで使えます。</p>
      <div id="acct-step1">
        <input class="field-in" type="email" id="acct-email" placeholder="メールアドレス" autocomplete="email" inputmode="email">
        <button class="btn primary block" id="acct-send" style="margin-top:8px">ログイン用のコードを送る</button>
      </div>
      <div id="acct-step2" hidden>
        <p class="muted" style="margin:0 0 6px"><span id="acct-to"></span> に届いたコード（数字）を入れてください（届くまで1分ほどかかることがあります）。</p>
        <input class="field-in code" type="text" id="acct-code" placeholder="123456" inputmode="numeric" autocomplete="one-time-code" maxlength="10">
        <button class="btn primary block" id="acct-verify" style="margin-top:8px">ログイン</button>
        <button class="linkbtn" id="acct-back" style="margin-top:6px">メールアドレスを入れ直す</button>
      </div>
      <p class="acct-err" id="acct-err">${s.error ? esc(s.error) : ''}</p>
      <p class="muted small" style="margin:6px 0 0">保存するのはメールアドレスと学習記録だけです。アカウントは Lemma（受験数学）と共通です。<a href="privacy.html">プライバシーポリシー</a>・<a href="terms.html">利用規約</a></p>`;
    const err = (m) => { $('#acct-err').textContent = m || ''; };
    $('#acct-send').addEventListener('click', async (ev) => {
      const email = $('#acct-email').value.trim();
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) { err('メールアドレスを確かめてください。'); return; }
      ev.target.disabled = true; err('');
      try {
        await sync.sendCode(email);
        $('#acct-step1').hidden = true; $('#acct-step2').hidden = false; $('#acct-to').textContent = email;
        $('#acct-code').focus();
      } catch (e) { err(e.message); }
      ev.target.disabled = false;
    });
    $('#acct-email').addEventListener('keydown', (ev) => { if (ev.key === 'Enter') $('#acct-send').click(); });
    $('#acct-code').addEventListener('keydown', (ev) => { if (ev.key === 'Enter') $('#acct-verify').click(); });
    $('#acct-back').addEventListener('click', () => { $('#acct-step1').hidden = false; $('#acct-step2').hidden = true; err(''); });
    $('#acct-verify').addEventListener('click', async (ev) => {
      ev.target.disabled = true; err('');
      try {
        await sync.verify($('#acct-email').value.trim(), $('#acct-code').value, { autoSync: false });
        await firstSyncAfterLogin();
        drawAccount();
      } catch (e) { err(e.message); ev.target.disabled = false; }
    });
    return;
  }
  const when = s.lastSync ? new Date(s.lastSync).toLocaleString('ja-JP', { month: 'numeric', day: 'numeric', hour: '2-digit', minute: '2-digit' }) : 'まだ';
  const label = { syncing: '同期しています…', ok: `最後の同期：${when}`, idle: `最後の同期：${when}`, offline: `オフラインのため同期待ち（最後の同期：${when}）`, error: '同期できませんでした' }[s.status] || '';
  box.innerHTML = `
    <div class="setting" style="padding-top:0"><span><b>${esc(s.email || '')}</b><br><span class="muted small" id="acct-state">${esc(label)}</span></span>
      <button class="btn" id="acct-now" ${s.status === 'syncing' ? 'disabled' : ''}>今すぐ同期</button></div>
    ${s.error && s.status !== 'offline' ? `<p class="acct-err">${esc(s.error)}${s.halted ? '<br>同じ失敗を繰り返さないよう、自動の同期を止めています。対処したら「今すぐ同期」を押してください。' : ''}</p>` : ''}
    <p class="muted small" style="margin:8px 0">アカウントは Lemma と共通です（記録は別々に保存）。この端末の記録とサーバーの記録は、解答の記録を足し合わせ、復習の予定は両方の解答から計算し直して合わせます。</p>
    <div class="btn-row" style="margin-top:4px"><button class="btn ghost" id="acct-out">ログアウト</button><button class="btn ghost danger" id="acct-del">退会する</button></div>
    <p class="muted small" style="margin:6px 0 0"><a href="privacy.html">プライバシーポリシー</a>・<a href="terms.html">利用規約</a></p>`;
  $('#acct-now').addEventListener('click', () => sync.syncNow());
  $('#acct-out').addEventListener('click', async () => {
    const k = await choose({ title: 'ログアウト', body: 'サーバーの記録はそのまま残ります。この端末の記録をどうしますか？（家族や学校の共用の端末なら、消すのがおすすめです）',
      options: [{ key: 'keep', label: 'この端末の記録は残してログアウト', cls: 'primary' }, { key: 'wipe', label: 'この端末の記録も消してログアウト' }] });
    if (!k) return;
    const synced = await sync.syncNow();
    // 消す前に、サーバーに送れたことを確かめる（送れていない記録を消さない）
    if (k === 'wipe' && !synced) { toast('サーバーと同期できなかったため、この端末の記録は消していません（ログアウトもしていません）'); drawAccount(); return; }
    await sync.logout();
    if (k === 'wipe') {
      const r = store.replace(state, { ...freshState(), settings: state.settings }, null, { fence: true });
      if (!r.ok) { toast(`${SAVE_MSG[r.reason] || SAVE_MSG.write}（この端末の記録は消していません）`); route(); return; }
      state = r.state; lwwSig = null; session = null; clearSavedSession();
    }
    toast(k === 'wipe' ? 'ログアウトし、この端末の記録を消しました' : 'ログアウトしました'); route();
  });
  $('#acct-del').addEventListener('click', async () => {
    if (!confirm('アカウントは Lemma（受験数学）と共通です。退会すると、アカウントと、ぶつりば・Lemma の両方でサーバーに保存した学習記録がすべて消えます（この端末の記録は残ります）。元に戻せません。')) return;
    try { await sync.deleteAccount(); toast('退会しました'); } catch (e) { toast(e.message); }
    drawAccount();
  });
}

// ---------- 表示ユーティリティ ----------
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const rich = (s) => esc(s).replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
function math(el) {
  if (!window.renderMathInElement) { setTimeout(() => math(el), 60); return; }
  window.renderMathInElement(el, {
    delimiters: [
      { left: '$$', right: '$$', display: true }, { left: '\\[', right: '\\]', display: true },
      { left: '\\(', right: '\\)', display: false }, { left: '$', right: '$', display: false },
    ],
    throwOnError: false,
  });
  requestAnimationFrame(() => markScrollable(el));
}
// 横にはみ出す答え・式（答の枠・別行立ての式）に、横にスワイプできる印（右端のぼかし）を付ける（v0.7.4）
function markScrollable(root) {
  if (!root || !root.querySelectorAll) return;
  for (const x of root.querySelectorAll('.ansrow > .aa, .katex-display, .anskey .akf, .akrow > span:last-child, .qhtml .dm')) {
    const over = x.scrollWidth > x.clientWidth + 2;
    x.classList.toggle('scroll-hint', over);
    if (over && !x.dataset.sh) {
      x.dataset.sh = '1';
      x.addEventListener('scroll', () => x.classList.toggle('at-end', x.scrollLeft + x.clientWidth >= x.scrollWidth - 2), { passive: true });
    }
  }
}
window.addEventListener('resize', () => { clearTimeout(markScrollable.t); markScrollable.t = setTimeout(() => markScrollable(document.getElementById('view') || document.body), 150); });
function tex(el, src, display = false) {
  if (!window.katex) { el.textContent = src; return; }
  window.katex.render(src, el, { throwOnError: false, displayMode: display });
}
function toast(msg) {
  let t = $('.toast');
  if (!t) { t = document.createElement('div'); t.className = 'toast'; document.body.appendChild(t); }
  t.textContent = msg; t.classList.add('show');
  clearTimeout(toast.tm); toast.tm = setTimeout(() => t.classList.remove('show'), 1800);
}
function relTime(t) {
  const d = (t - Date.now()) / 86400000;
  if (d <= 0) return '今';
  if (d < 1 / 24) return `${Math.max(1, Math.round(d * 1440))}分後`;
  if (d < 1) return `${Math.round(d * 24)}時間後`;
  return `${Math.round(d)}日後`;
}

const view = $('#view');
let knowledgeCache = null;   // data/knowledge.json（概念・法則・誤概念・シミュレーション）
let activeGraphs = [];   // 画面を移るときに止めるもの（シミュレーションなど。destroy() を持つ）
function clearGraphs() { activeGraphs.forEach(g => g.destroy()); activeGraphs = []; }

// ---------- ルーティング ----------
let session = null; // { steps, i, results: [], cfg }
// 中断した演習：端末の中だけに保存（同期はしない）。答え終えた問題の次から再開する
const SKEY = 'celestia.session.v1';
function saveSession() {
  if (!session) return;
  const step0 = session.steps[session.i];
  const answered = step0 && session.results.length && session.results[session.results.length - 1].pid === step0.pid;
  const i = session.i + (answered ? 1 : 0);
  try {
    if (i >= session.steps.length) LS.removeItem(SKEY);
    else LS.setItem(SKEY, JSON.stringify({ steps: session.steps, i, results: session.results, cfg: session.cfg, t: Date.now() }));
  } catch { /* 保存できない環境では再開できないだけ */ }
}
function clearSavedSession() { try { LS.removeItem(SKEY); } catch { /* なし */ } }
function savedSession() {
  try {
    const d = JSON.parse(LS.getItem(SKEY) || 'null');
    if (!d || !Array.isArray(d.steps) || !Number.isInteger(d.i) || d.i >= d.steps.length) return null;
    if (Date.now() - d.t > 14 * 86400000) { clearSavedSession(); return null; }   // 2週間たったら捨てる
    const left = d.steps.slice(d.i).filter(st => st.kind !== 'problem' || entryById.has(st.pid));
    return left.some(st => st.kind === 'problem') ? d : null;
  } catch { return null; }
}

let ready = false;
let greeted = false;
let timer = null;
function stopTimer() { if (timer) { clearInterval(timer); timer = null; } }
function route() {
  stopTimer();
  if (!ready) { view.innerHTML = '<p class="muted" style="padding:40px 4px">問題データを読み込んでいます…</p>'; return; }
  let tab = (location.hash || '#today').slice(1);
  let arg = '';
  if (tab.includes('=')) { arg = decodeURIComponent(tab.slice(tab.indexOf('=') + 1)); tab = tab.slice(0, tab.indexOf('=')); }
  // 共有リンク：#set=<問題セットID>、#ids=<問題ID,…>（開いたら「今日」に戻してから出題）
  if (tab === 'set' || tab === 'ids') {
    history.replaceState(null, '', '#today');
    if (tab === 'set') openCollection(arg); else openIds(arg.split(',').map(x => x.trim()).filter(Boolean));
    return;
  }
  const tabOf = { practice: 'today', search: 'today', concept: 'cards', concepts: 'cards', law: 'cards', deck: 'cards', study: 'cards', exp: 'sim', misc: 'map' };
  $$('.tabbar a').forEach(a => a.classList.toggle('on', a.dataset.tab === (tabOf[tab] || tab)));
  document.body.dataset.tab = tab;
  clearGraphs();
  document.body.classList.remove('immersive');
  window.scrollTo(0, 0);
  $('#mascot')?.classList.remove('talk'); // 画面を移ったら吹き出しは閉じる
  if (tab === 'sim') return renderSimPage(arg);
  if (tab === 'exp') return renderExperimentPage(arg);
  if (tab === 'misc') return renderMiscPage();
  // v0.9.0：「概念」タブ（定義・法則の一覧）は、ALCHEMIA と同じ「暗記」タブ（定義・法則のカード）にした。古いリンクは暗記へ
  if (tab === 'concepts' || tab === 'concept') { history.replaceState(null, '', '#cards'); return renderCardsTab('cards'); }
  if (tab === 'cards' || tab === 'deck' || tab === 'study') return renderCardsTab(tab, arg);
  if (tab === 'law') return renderLaw(arg);
  if (tab === 'map') return renderMap();
  if (tab === 'settings') return renderSettings();
  if (tab === 'practice') return renderPractice();
  if (tab === 'search') return renderSearch(arg);
  // 結果画面を見たあとに「今日」へ戻ったら、ホームを出す
  if (session && session.shown && !session.steps[session.i]) session = null;
  if (session) return renderStep();
  return renderToday();
}
window.addEventListener('hashchange', route);

// ---------- 今日 ----------
function levelToolbar(pr, onChange) {
  return {
    html: `<div class="toolbar">
        <div class="toggles" id="lv">${Object.entries(LEVELS).map(([k, v]) => `<button class="tog lv${k} ${pr.levels.includes(+k) ? 'on' : ''}" data-l="${k}">${v}</button>`).join('')}</div>
        <select id="tsize" aria-label="問題数">${[4, 6, 8, 10, 15, 20].map(k => `<option value="${k}" ${k === pr.size ? 'selected' : ''}>${k}問</option>`).join('')}</select>
      </div>`,
    bind() {
      $$('#lv .tog').forEach(b => b.addEventListener('click', () => {
        const k = +b.dataset.l, set = new Set(pr.levels);
        if (set.has(k) && set.size === 1) { toast('難易度は1つ以上選んでください'); return; }
        set.has(k) ? set.delete(k) : set.add(k);
        pr.levels = [...set].sort((x, y) => x - y); save(); onChange();
      }));
      $('#tsize').addEventListener('change', (e) => { pr.size = +e.target.value; save(); onChange(); });
    },
  };
}

// 今日の演習：復習（scheduler）＋苦手な単元＋新しい問題（catalog.js の pickToday）
function todayPlan(pr, weak) {
  return pickToday(cur(), { levels: pr.levels.slice(), size: pr.size, weak: weak ? weak.f.key : null, weakName: weak ? weak.f.name : '' });
}
function planSummary(plan) {
  const c = plan.count;
  return [c.due ? `復習 ${c.due}問` : '', c.weak ? `苦手な単元 ${c.weak}問` : '', c.fresh ? `新しい問題 ${c.fresh}問` : ''].filter(Boolean).join('・')
    + (plan.short ? `（${plan.short.text}）` : '');
}
// 難易度の範囲の名前（Lemma と同じ）
function levelsLabel(levels) {
  const ls = [...levels].sort((x, y) => x - y);
  if (ls.length === Object.keys(LEVELS).length) return '全難易度';
  if (ls.length === 1) return LEVELS[ls[0]];
  const run = ls.every((v, i) => !i || v === ls[i - 1] + 1);
  return run ? `${LEVELS[ls[0]]}〜${LEVELS[ls.at(-1)]}` : ls.map(k => LEVELS[k]).join('・');
}
// 出題の設定（難易度・問題数）を下から出すシートで変える（v0.10.0。Lemma と同じ）。保存先は今と同じ practice.levels・practice.size
function openLevelSheet(onChange) {
  const pr = state.practice;
  const opener = document.activeElement;
  const el = document.createElement('div');
  el.className = 'c-sheet';
  el.innerHTML = `<div class="c-sheet__box" role="dialog" aria-modal="true" aria-labelledby="lvsheet-t">
    <div class="sheet-head"><b id="lvsheet-t">出題の設定</b><button class="c-btn c-btn--ghost" id="lvdone">閉じる</button></div>
    <div class="sheet-body" id="lvsheet"></div></div>`;
  document.body.appendChild(el);
  const draw = () => {
    const bar = levelToolbar(pr, () => { draw(); onChange(); });
    $('#lvsheet').innerHTML = `<p class="sheet-label">難易度（複数選べます）</p>${bar.html}
      <p class="sheet-note">今日の演習・全分野ランダム・分野から選ぶ演習に使います。いまの範囲：<b>${levelsLabel(pr.levels)}・${pr.size}問</b>（${pool({ levels: pr.levels }).length}問から）</p>`;
    bar.bind();
  };
  draw();
  const close = () => { el.remove(); document.removeEventListener('keydown', onKey); if (opener && document.contains(opener)) opener.focus(); else $('#lvopen')?.focus(); };
  const onKey = (ev) => { if (ev.key === 'Escape') close(); };
  document.addEventListener('keydown', onKey);
  el.addEventListener('click', (ev) => { if (ev.target === el) close(); });
  $('#lvdone', el).addEventListener('click', close);
  $('#lv button', el)?.focus();
}
function renderToday() {
  const pr = state.practice;
  const solved = (list) => list.filter(e => cur().problems[e.id]).length;
  const all = pool({ levels: pr.levels });
  const due = dueEntries(cur()).length;
  const marked = markedIds();
  const today = dayKey();
  const doneN = state.log.filter(l => dayKey(l.t) === today).length;
  const goal = pr.size;
  const resume = savedSession();
  const weak = weakestField();
  // 今日の演習の中身をここで決め、ボタンの説明と実際の出題を一致させる
  const plan = todayPlan(pr, weak);
  const firstRun = !state.log.length && !resume;   // 初めて：説明と「まず8問」を大きく出す
  const planText = planSummary(plan);
  const miscDue = M_PRED.dueMisconceptions(state).length;   // v0.7：予測で見つかった考え方のくせ（確かめ直す時期のもの）
  const row = (attrs, title, desc = '', count = '') => `<button class="c-row" ${attrs}><span class="c-row__body"><span class="c-row__title">${title}</span>${desc ? `<span class="c-row__desc">${desc}</span>` : ''}</span>${count ? `<span class="c-row__count">${count}</span>` : ''}<span class="c-row__chev" aria-hidden="true">›</span></button>`;
  // 今日の演習のカード（v0.10.0。Lemma v0.70.22 と同じ）：大きなボタンの下に難易度を6つ並べ、1回押すとその難易度だけ。
  //   その難易度だけのときにもう一度押すとすべてに戻す。組み合わせと問題数は「〇問 ›」のシートで
  const todayCard = `
      <section class="today-card${firstRun ? ' is-sub' : ''}" aria-label="今日の演習">
        <button class="${firstRun ? 'hero alt' : 'hero'}" id="todaygo" ${plan.steps.length ? '' : 'disabled'}>
          <b>今日の演習を始める</b>
          <span>${planText || '今は出題できる問題がありません'}。単元を混ぜて出すので、どの法則を使うかを見抜く練習になります。</span>
        </button>
        <div class="lv-quick" id="lvq" role="group" aria-label="難易度をすぐ選ぶ（選んでいる難易度をもう一度押すとすべて）">${Object.entries(LEVELS).map(([k, v]) => { const on = pr.levels.includes(+k); return `<button class="tog lv${k} ${on ? 'on' : ''}" data-l="${k}" aria-pressed="${on}" aria-label="${v}">${v.length > 2 ? `${v.slice(0, 2)}<br>${v.slice(2)}` : v}</button>`; }).join('')}<button class="tog lv-more" id="lvopen" aria-haspopup="dialog" aria-label="出題の設定：${levelsLabel(pr.levels)}・${pr.size}問（細かく選ぶ）" title="出題の設定：${levelsLabel(pr.levels)}・${pr.size}問">${pr.size}問<br>›</button></div>
      </section>`;
  view.innerHTML = `
    <div class="fade-in home">
      <h1 class="home-h1">今日</h1>
      ${state.streak.count && !firstRun ? `<p class="sub" style="margin:-4px 0 6px">連続 ${state.streak.count}日${state.streak.last === today ? '（今日の分 ✓）' : ''}</p>` : ''}
      ${firstRun ? '' : `<div class="goal" aria-label="今日の進み具合">
        <span>今日 <b>${doneN}</b> / ${goal}問${doneN >= goal ? '　目標達成' : ''}${due ? `<span class="goal-due">・復習待ち ${due}問</span>` : ''}</span>
        <span class="bar"><div style="width:${Math.min(100, Math.round(doneN / Math.max(1, goal) * 100))}%"></div></span>
      </div>`}
      ${firstRun ? `<div class="panel first-run">
        <p style="margin:0;line-height:1.8"><b>ぶつりばは、図・シミュレーション・問題演習で、現象から物理を理解するアプリです。</b>解いた結果から、問題ごとに解き直す時期を記録し、次に解く問題を選びます。</p>
        <button class="hero" id="firstgo" style="margin-top:12px"><b>まず8問解いてみる</b><span>基礎〜入試基礎の問題を、単元を混ぜて出します。紙と鉛筆を用意してください。</span></button>
        <p class="muted small" style="margin:8px 0 0">慣れてきたら、「出題の設定」で難易度と問題数を変えられます。シミュレーションと法則の導出は、タブの「シミュレーション」「暗記」から見られます。</p>
      </div>` : ''}
      ${firstRun ? '' : todayCard}
      ${resume ? `<div class="resume-row">
        <button class="c-row resume" id="resume"><span class="c-row__body"><span class="c-row__title">前回の続き</span><span class="c-row__desc">全${resume.steps.length}問の ${resume.i + 1}問目から再開します</span></span><span class="c-row__chev" aria-hidden="true">›</span></button>
        <button class="linkbtn" id="dropresume">続きを破棄</button>
      </div>` : ''}
      ${firstRun ? '' : `<div class="c-list home-list">
        ${due ? row('id="review"', `復習待ち ${due}問`, '解き直す時期が来た問題だけを解く') : `<div class="c-row is-empty"><span class="c-row__body"><span class="c-row__title">復習待ちはありません</span></span></div>`}
        ${weak ? row('id="weakgo"', `苦手な単元：${esc(weak.f.name)}`, `得意度 ${Math.round(weak.score * 100)}・${weak.n}問の結果${weak.n < 10 ? '・暫定' : ''}。この単元だけ演習する`) : ''}
        ${miscDue ? `<a class="c-row" href="#misc"><span class="c-row__body"><span class="c-row__title">確かめ直したい考え方 ${miscDue}件</span><span class="c-row__desc">前に外れた予測を、別の問いでもう一度予測して確かめる</span></span><span class="c-row__chev" aria-hidden="true">›</span></a>` : ''}
      </div>`}
      ${firstRun && miscDue ? `<div class="c-list home-list"><a class="c-row" href="#misc"><span class="c-row__body"><span class="c-row__title">確かめ直したい考え方 ${miscDue}件</span><span class="c-row__desc">前に外れた予測を、別の問いでもう一度予測して確かめる</span></span><span class="c-row__chev" aria-hidden="true">›</span></a></div>` : ''}
      <div id="cardsT"></div>
      <form class="search home-search" id="sform" role="search">
        <input type="search" id="sq" placeholder="問題を探す（番号・語。例：斜面 摩擦、MEC-INC-001）" enterkeyhint="search" autocomplete="off" aria-label="問題を探す">
        <button class="btn" type="submit">検索</button>
      </form>
      ${firstRun ? todayCard : ''}
      <div class="c-section"><h2 class="c-section__title">分野から選ぶ</h2><a class="c-section__more" href="#practice" id="pick">組み合わせて選ぶ ›</a></div>
      ${subjectsWithFields().map(sub => {
        const subAll = pool({ fields: sub.fields.map(f => f.key), levels: pr.levels });
        return `<div class="field-subj"><span>${esc(sub.name)}</span><span class="ct">${solved(subAll)} / ${subAll.length}</span>
          <button class="linkbtn subj-all" data-s="${esc(sub.name)}" ${subAll.length ? '' : 'disabled'}>まとめて ›</button></div>
        <div class="subj-grid">${sub.fields.map(f => {
          const list = pool({ fields: [f.key], levels: pr.levels }), d = solved(list);
          return `<button class="subj-cell field-cell" data-f="${esc(f.key)}" ${list.length ? '' : 'disabled'}>
            <b>${esc(f.name)}</b><span class="ct">${d} / ${list.length}</span>
            <span class="bar"><div style="width:${list.length ? Math.round(d / list.length * 100) : 0}%"></div></span></button>`;
        }).join('')}</div>`;
      }).join('')}
      <div class="c-section"><h2 class="c-section__title">その他</h2></div>
      <div class="c-list home-list">
        ${marked.length ? row('id="bmset"', `★ ブックマーク ${marked.length}問`, '混ぜて出題') : ''}
        ${row('id="random"', '全分野ランダム', `${levelsLabel(pr.levels)}から${pr.size}問`)}
      </div>
      <div id="sets"></div>
      <details class="howto">
        <summary>このアプリの学び方</summary>
        <ol style="margin:0;padding-left:1.2em">
          <li><strong>図を見て、現象を思い浮かべてから解く。</strong>どんな力がはたらき、どう動くかを先に言葉にします。</li>
          <li><strong>紙に解いてから答え合わせ。</strong>解答の図と解説は、答え合わせのあとで開きます。</li>
          <li><strong>ヒントは答えを出さない。</strong>詰まったら「考え方」だけを見られます。</li>
          <li><strong>答え合わせの前に自信度を選ぶ。</strong>「わかったつもり」とのズレを定着度ページで見られます。</li>
          <li><strong>忘れかけた頃に復習。</strong>解けなかった問題・自信なく正解した問題ほど早く、解けた問題は間をあけて復習に出します。</li>
        </ol>
      </details>
    </div>`;
  if (!greeted) { greeted = true; setTimeout(() => mascotSay(mascotMessage('greet'), { sound: false }), 700); }
  const go = (fields) => {
    const cfg = { fields, levels: pr.levels.slice(), size: pr.size };
    const st = pickPractice(cur(), cfg);
    if (st.length) startSession(st, cfg); else toast('この条件の問題はありません');
  };
  $('#random').addEventListener('click', () => go(null));
  cardsTeaser($('#cardsT'));
  // ホームの難易度：1回押すとその難易度だけ、その難易度だけのときにもう一度押すとすべて（Lemma v0.70.22 と同じ）
  $$('#lvq .tog[data-l]').forEach(b => b.addEventListener('click', () => {
    const k = +b.dataset.l;
    pr.levels = pr.levels.length === 1 && pr.levels[0] === k ? Object.keys(LEVELS).map(Number) : [k];
    save(); renderToday();
    $(`#lvq .tog[data-l="${k}"]`)?.focus();
  }));
  $('#lvopen')?.addEventListener('click', () => openLevelSheet(renderToday));
  $('#todaygo').addEventListener('click', () => {
    if (plan.steps.length) startSession(plan.steps, { today: true, levels: pr.levels.slice(), size: pr.size }); else toast('今は出題できる問題がありません');
  });
  $('#resume')?.addEventListener('click', () => resumeSession(resume));
  $('#firstgo')?.addEventListener('click', () => {
    const steps = pickPractice(cur(), { levels: [0, 1, 2], size: 8 }).map(s => ({ ...s, why: 'はじめての演習（基礎〜入試基礎）' }));
    if (steps.length) startSession(steps, { levels: [0, 1, 2], size: 8 });
  });
  $('#dropresume')?.addEventListener('click', () => { if (confirm('中断した演習の続きを破棄しますか？（解いた記録は残ります）')) { clearSavedSession(); renderToday(); } });
  $('#weakgo')?.addEventListener('click', () => go([weak.f.key]));
  // 分野から選ぶ：単元を1つ押せばすぐ演習（Lemma v0.70.19 と同じ）。「まとめて」は科目の全単元から
  $$('.field-cell').forEach(b => b.addEventListener('click', () => go([b.dataset.f])));
  $$('.subj-all').forEach(b => b.addEventListener('click', () => go(FIELDS.filter(f => f.subject === b.dataset.s).map(f => f.key))));
  $('#sform').addEventListener('submit', (ev) => { ev.preventDefault(); const q = $('#sq').value.trim(); if (q) location.hash = '#search=' + encodeURIComponent(q); });
  drawSets();
  $('#review')?.addEventListener('click', () => {
    const st = pickReview(cur(), { size: pr.size });
    if (st.length) startSession(st, { review: true, size: pr.size });
  });
  // ブックマーク：混ぜて最大30問（交互練習になるように、付けた順ではなく混ぜる）
  $('#bmset')?.addEventListener('click', () => openIds(shuffle(marked).slice(0, 30)));
}

// ---------- 問題セット・共有リンク・検索 ----------
const shareURL = (frag) => location.href.split('#')[0] + '#' + frag;
async function copyLink(url) {
  try { await navigator.clipboard.writeText(url); toast('リンクをコピーしました'); }
  catch { toast(url); }
}
async function drawSets() {
  const box = $('#sets');
  if (!box || !M_CAT.loadCollections) return;
  const cols = await M_CAT.loadCollections();
  if (!cols.length || !document.body.contains(box)) return;
  box.innerHTML = `<h3 class="sets-h">問題セット</h3>${cols.map(c => {
    const done = M_CAT.collectionProgress(cur(), c), n = c.items.length;
    return `<div class="set-card">
      <button class="set-main" data-set="${esc(c.id)}">
        <span class="set-head"><b>${esc(c.title)}</b><span class="ct">${done} / ${n}問</span></span>
        ${c.description ? `<span class="muted set-desc">${esc(c.description)}</span>` : ''}
        <span class="bar"><div style="width:${Math.round(done / n * 100)}%"></div></span>
      </button>
      <div class="set-foot"><span class="set-go">${done >= n ? 'もう一周 ›' : done ? '続きから ›' : '始める ›'}</span><button class="linkbtn" data-share="${esc(c.id)}">リンクをコピー</button></div>
    </div>`;
  }).join('')}`;
  $$('[data-set]', box).forEach(b => b.addEventListener('click', () => openCollection(b.dataset.set)));
  $$('.set-go', box).forEach(x => x.addEventListener('click', () => openCollection(x.closest('.set-card').querySelector('[data-set]').dataset.set)));
  $$('[data-share]', box).forEach(b => b.addEventListener('click', () => copyLink(shareURL('set=' + b.dataset.share))));
}
async function openCollection(id) {
  const col = (await M_CAT.loadCollections()).find(c => c.id === id);
  if (!col) { toast('この問題セットは見つかりません'); route(); return; }
  const steps = M_CAT.pickCollection(cur(), col, state.practice.size);
  startSession(steps, { collection: id, size: state.practice.size });
}
function resRow(e, note = '') {
  const f = fieldByKey[e.f] || {};
  return `<button class="res-row" data-pid="${esc(e.id)}">
        <span class="nm">${e.th || esc(e.id)}${note ? `<span class="muted small note">${esc(note)}</span>` : ''}</span>
        <span class="muted small">${esc(f.subject || '')}・${esc(f.name || '')}　<span class="chip lv${e.lv}">${LEVELS[e.lv]}</span>${valueChip(e)}${isMarked(e.id) ? '　★' : ''}${cur().problems[e.id] ? '　✓ 解いた' : ''}${(e.tg || []).length ? '　' + e.tg.slice(0, 3).map(esc).join('・') : ''}</span>
      </button>`;
}
function openIds(ids) {
  const ok = ids.filter(id => entryById.has(id)).slice(0, 50);
  if (!ok.length) { toast('リンクの問題が見つかりません'); route(); return; }
  startSession(ok.map(pid => ({ kind: 'problem', pid })), { ids: ok, size: ok.length });
}
let searchShown = 30;
// 検索結果の並べ方（関連度＝検索の順。同じ値どうしは関連度の順のまま）
const SORTS = { rel: '関連度', freq: '頻出度', easy: 'やさしい', hard: '難しい' };
const sortKey = () => (SORTS[state.practice.sort] ? state.practice.sort : 'rel');
// 学習状態での絞り込み：未着手・間違えた（最後の結果が完答でない）・復習待ち・ブックマーク
const SFILTERS = { all: 'すべて', fresh: '未着手', wrong: '間違えた', due: '復習待ち', marked: 'ブックマーク' };
const sfilterKey = () => (SFILTERS[state.practice.sfilter] ? state.practice.sfilter : 'all');
function filterResults(res) {
  const k = sfilterKey();
  if (k === 'all') return res;
  if (k === 'fresh') return res.filter(e => !cur().problems[e.id]);
  if (k === 'marked') return res.filter(e => isMarked(e.id));
  if (k === 'due') { const d = new Set(dueEntries(cur()).map(e => e.id)); return res.filter(e => d.has(e.id)); }
  const last = new Map(); for (const l of cur().log) last.set(l.p, l);
  return res.filter(e => { const l = last.get(e.id); return l && l.g < 3; });
}
function sortResults(res) {
  const k = sortKey(), v = valueOf;
  const cmp = { freq: (a, b) => v(b) - v(a) || a.lv - b.lv, easy: (a, b) => a.lv - b.lv || v(b) - v(a), hard: (a, b) => b.lv - a.lv || v(b) - v(a) }[k];
  return cmp ? res.map((e, i) => [e, i]).sort((a, b) => cmp(a[0], b[0]) || a[1] - b[1]).map(x => x[0]) : res;
}
async function renderSearch(q) {
  const pr = state.practice;
  const bar = levelToolbar(pr, () => renderSearch(q));
  view.innerHTML = `<div class="fade-in">
    <div class="kicker">問題を探す</div>
    <h1>検索</h1>
    <form class="search" id="sform" role="search">
      <input type="search" id="sq" value="${esc(q)}" placeholder="例：斜面 摩擦、垂直抗力、ドップラー効果" enterkeyhint="search" autocomplete="off">
      <button class="btn" type="submit">検索</button>
    </form>
    ${bar.html}
    <div id="sres"><p class="muted">探しています…</p></div>
  </div>`;
  bar.bind();
  $('#sform').addEventListener('submit', (ev) => { ev.preventDefault(); const v = $('#sq').value.trim(); searchShown = 30; location.hash = '#search=' + encodeURIComponent(v); });
  const box = $('#sres');
  // v0.9.1：言葉を入れなくても、選んだ難易度の問題を一覧にする（Lemma の検索にならう）。科目でも絞り込める
  let res;
  if (q) {
    try { res = await M_CAT.searchProblems(q, { levels: pr.levels }); }
    catch (e) { box.innerHTML = `<p class="muted">検索の索引を読めませんでした（${esc(e.message)}）。</p>`; return; }
  } else res = pool({ levels: pr.levels });
  dataWarn();
  const subj = pr.ssubj && SUBJECT_ORDER.includes(pr.ssubj) ? pr.ssubj : '';
  if (subj) res = res.filter(e => (fieldByKey[e.f] || {}).subject === subj);
  const found = res.length;
  res = sortResults(filterResults(res));
  const tools = `<div class="sres-tools"><select id="ssubj" aria-label="科目">${['', ...SUBJECT_ORDER].map(k => `<option value="${esc(k)}" ${subj === k ? 'selected' : ''}>${k ? esc(k) : 'すべての科目'}</option>`).join('')}</select>
      <select id="sfilter" aria-label="絞り込み">${Object.entries(SFILTERS).map(([k, v]) => `<option value="${k}" ${sfilterKey() === k ? 'selected' : ''}>${v}</option>`).join('')}</select>
      <select id="ssort" aria-label="並べ方">${Object.entries(SORTS).map(([k, v]) => `<option value="${k}" ${sortKey() === k ? 'selected' : ''}>${v}順</option>`).join('')}</select></div>`;
  const bindTools = () => {
    $('#ssubj').addEventListener('change', (ev) => { pr.ssubj = ev.target.value; save(); searchShown = 30; renderSearch(q); });
    $('#ssort').addEventListener('change', (ev) => { pr.sort = ev.target.value; save(); renderSearch(q); });
    $('#sfilter').addEventListener('change', (ev) => { pr.sfilter = ev.target.value; save(); searchShown = 30; renderSearch(q); });
  };
  if (!found) { box.innerHTML = `${tools}<p class="muted">見つかりませんでした。言葉を短くするか、難易度・科目の選択を広げてみてください。</p>`; bindTools(); return; }
  if (!res.length) { box.innerHTML = `<div class="toolbar" style="margin:4px 0 10px"><p class="sub" style="margin:0">${found}問のうち「${SFILTERS[sfilterKey()]}」の問題はありません</p>${tools}</div>`; bindTools(); return; }
  const fresh = res.filter(e => !cur().problems[e.id]);
  const pickIds = [...fresh, ...res.filter(e => cur().problems[e.id])].slice(0, pr.size).map(e => e.id);
  box.innerHTML = `<div class="toolbar" style="margin:4px 0 10px"><p class="sub" style="margin:0">${sfilterKey() === 'all' ? `${res.length}問 見つかりました（未着手 ${fresh.length}問）` : `${found}問のうち「${SFILTERS[sfilterKey()]}」${res.length}問`}</p>
      ${tools}</div>
    ${q ? '<div class="btn-row" style="margin-top:0"><button class="btn ghost" id="sshare">リンクをコピー</button></div>' : ''}
    <div class="results">${res.slice(0, searchShown).map(e => resRow(e)).join('')}</div>
    ${res.length > searchShown ? `<button class="btn ghost block" id="smore">さらに表示（残り ${res.length - searchShown}問）</button>` : ''}
    <div class="sgo-bar"><button class="btn primary block" id="sgo">この条件で${pickIds.length}問を演習する</button></div>`;
  math(box);
  $('#sgo').addEventListener('click', () => startSession(pickIds.map(pid => ({ kind: 'problem', pid })), { ids: pickIds, size: pickIds.length }));
  bindTools();
  $('#sshare')?.addEventListener('click', () => copyLink(shareURL('search=' + encodeURIComponent(q))));
  $('#smore')?.addEventListener('click', () => { searchShown += 60; renderSearch(q); });
  $$('.res-row', box).forEach(b => b.addEventListener('click', () => openIds([b.dataset.pid])));
}

// 本文と、図・シミュレーションに使う登録簿（knowledge.json）をそろえる
async function loadForSteps(steps) {
  await Promise.all([ensureBodies(steps.map(s => s.pid).filter(Boolean)), loadKnowledge().then(k => { knowledgeCache = k; }).catch(() => {})]);
  dataWarn();
}
async function startSession(steps, cfg = null) {
  view.innerHTML = '<p class="muted" style="padding:40px 4px">問題を読み込んでいます…</p>';
  try { await loadForSteps(steps); }
  catch (e) { showBanner(`<b>問題を読み込めませんでした</b>${esc(e.message)}`); route(); return; }
  session = { steps, i: 0, results: [], cfg };
  saveSession();
  if (!studyStart || Date.now() - lastActivity > 15 * 60000) { studyStart = Date.now(); breakNotified = 0; }
  lastActivity = Date.now();
  const hr = new Date().getHours();
  if (hr >= 0 && hr < 4) setTimeout(() => mascotSay(mascotMessage('late')), 800);
  if (location.hash !== '#today') location.hash = '#today'; else route();
}

async function resumeSession(d) {
  const steps = d.steps.slice(d.i).filter(st => st.kind !== 'problem' || entryById.has(st.pid));
  view.innerHTML = '<p class="muted" style="padding:40px 4px">問題を読み込んでいます…</p>';
  try { await loadForSteps(steps); }
  catch (e) { showBanner(`<b>問題を読み込めませんでした</b>${esc(e.message)}`); route(); return; }
  // 進み具合の表示を保つため、解き終えた分も steps に残して i から始める
  session = { steps: [...d.steps.slice(0, d.i), ...steps], i: d.i, results: Array.isArray(d.results) ? d.results : [], cfg: d.cfg || null };
  saveSession();
  studyStart = Date.now(); breakNotified = 0; lastActivity = Date.now();
  if (location.hash !== '#today') location.hash = '#today'; else route();
}

// ---------- セッション ----------
function renderStep() {
  document.body.classList.add('immersive');
  const step = session.steps[session.i];
  if (!step) { session.shown = true; clearSavedSession(); return renderSummary(); }
  return renderProblem(step);
}

function topBar() {
  const done = session.i, total = session.steps.length;
  return `<div class="player-top">
    <button class="icon-btn" id="quit" aria-label="中断">×</button>
    <div class="progress"><div style="width:${Math.round(done / total * 100)}%"></div></div>
  </div>`;
}
// 演習の上の段（v0.10.0。Lemma と同じ）：×・進み具合・★・n/N・⋯（ブックマーク・頻出度・採点方式・時間はメニューの中）。
// その下に、分野・難易度・目安の1行
function playerHead(e) {
  const done = session.i, total = session.steps.length;
  const p = problemView(e);
  const marked = isMarked(e.id);
  return `<div class="player-top">
      <button class="icon-btn" id="quit" aria-label="中断">×</button>
      <div class="progress" role="progressbar" aria-label="進み具合" aria-valuemin="0" aria-valuemax="${total}" aria-valuenow="${done}"><div style="width:${Math.round(done / total * 100)}%"></div></div>
      <span class="bm-star" data-bmi="${esc(e.id)}" ${marked ? '' : 'hidden'} aria-label="ブックマーク済み">★</span>
      <span class="count">${session.i + 1} / ${total}</span>
      <div class="pmenu">
        <button class="icon-btn" id="pmenu-btn" aria-haspopup="true" aria-expanded="false" aria-controls="pmenu" aria-label="その他（ブックマーク・頻出度・採点方式・時間）">⋯</button>
        <div class="pmenu-panel" id="pmenu" hidden>
          ${bmButton(e.id)}
          ${valueChip(e)}
          <span class="chip plain">${gradingLabel(e, p)}</span>
          <span class="chip plain timer" id="clock" aria-label="経過時間">0:00</span>
        </div>
      </div>
    </div>
    <p class="pmeta"><span class="chip">${esc(p.subject)}・${esc(p.fieldName)}</span><span class="sep" aria-hidden="true">・</span><span class="chip lv${p.level}">${p.levelName}</span>${p.minutes ? `<span class="sep" aria-hidden="true">・</span><span class="chip plain">目安 ${p.minutes}分</span>` : ''}</p>`;
}
function bindPlayerMenu() {
  const btn = $('#pmenu-btn'), panel = $('#pmenu');
  if (!btn) return;
  const set = (open) => { panel.hidden = !open; btn.setAttribute('aria-expanded', String(open)); };
  btn.addEventListener('click', (ev) => { ev.stopPropagation(); set(panel.hidden); if (!panel.hidden) panel.querySelector('button')?.focus(); });
  const onDoc = (ev) => { if (!document.body.contains(btn)) { document.removeEventListener('click', onDoc); document.removeEventListener('keydown', onKey); return; } if (!panel.hidden && !panel.contains(ev.target)) set(false); };
  const onKey = (ev) => { if (ev.key === 'Escape' && !panel.hidden) { set(false); btn.focus(); } };
  document.addEventListener('click', onDoc);
  document.addEventListener('keydown', onKey);
}
// ---------- キーパッドの出し入れ（v0.10.0。Lemma と同じ）：入力欄にフォーカスしているあいだだけ画面の下に出し、そのあいだは下の固定バーを隠す。
// iOS ではキーボードが出ると position:fixed の要素がキーボードの裏に回ることがあるので、visualViewport の下端に合わせて置く
let kpHideTimer = null;
function keypadPlace() {
  const kp = $('#kp');
  if (!kp || !document.body.classList.contains('kp-on')) return;
  const vv = window.visualViewport;
  const off = vv ? Math.max(0, window.innerHeight - (vv.height + vv.offsetTop)) : 0;
  kp.style.bottom = off + 'px';
  document.body.style.setProperty('--kp-h', Math.ceil(kp.getBoundingClientRect().height) + 'px');
}
const KP_TOUCH = typeof matchMedia === 'function' && matchMedia('(pointer: coarse)').matches;   // 指で操作する端末だけ、出し入れする
function keypadShow(inp) {
  clearTimeout(kpHideTimer);
  if (!KP_TOUCH || !$('#kp')) return;
  document.body.classList.add('kp-on');
  keypadPlace();
  requestAnimationFrame(() => { keypadPlace(); if (document.activeElement === inp) inp.scrollIntoView({ block: 'nearest' }); });
}
function keypadHideSoon() {
  clearTimeout(kpHideTimer);
  // 別の入力欄へ移るときは閉じない（blur のすぐ後に次の focus が来る）
  kpHideTimer = setTimeout(() => { if (!document.activeElement || !document.activeElement.matches('#inputs input')) document.body.classList.remove('kp-on'); }, 120);
}
if (window.visualViewport) {
  visualViewport.addEventListener('resize', () => requestAnimationFrame(keypadPlace));
  visualViewport.addEventListener('scroll', () => requestAnimationFrame(keypadPlace));
}
// 下の固定バーの高さを --abar-h に写す（マスコットの吹き出しをその上に出すため）
let abarObs = null;
function watchAnswerBar() {
  abarObs?.disconnect();
  const bar = $('#nbar') || $('#abar');
  if (!bar || !window.ResizeObserver) { document.body.style.setProperty('--abar-h', '0px'); return; }
  let raf = 0;
  abarObs = new ResizeObserver(() => {
    cancelAnimationFrame(raf);
    raf = requestAnimationFrame(() => document.body.style.setProperty('--abar-h', (bar.classList.contains('is-done') || !document.body.contains(bar) ? 0 : Math.ceil(bar.getBoundingClientRect().height)) + 'px'));
  });
  abarObs.observe(bar);
}
function bindQuit() {
  document.body.classList.remove('kp-on');
  watchAnswerBar();
  bindPlayerMenu();
  $('#quit').addEventListener('click', () => {
    if (session.results.length && !confirm('中断しますか？ここまでの結果は保存されています。ホームの「前回の続き」から再開できます。')) return;
    saveSession(); session = null; route();
  });
}
function nextStep() { lastActivity = Date.now(); stopTimer(); session.i++; saveSession(); clearGraphs(); window.scrollTo(0, 0); renderStep(); }

// 入力の書き方（最初の入力欄の下に、たたんで出す）
const FORMAT_NOTE = `<details class="fmt-note"><summary>答えの書き方</summary><ul>
  <li>分数 <code>3/4</code>、累乗 <code>v^2</code>、根号 <code>sqrt(2gh)</code> または <code>√(2gh)</code>、π は <code>pi</code> か <code>π</code></li>
  <li>指数表記 <code>6.6×10^-34</code>・<code>6.6e-34</code>（全角の数字も読めます）</li>
  <li>関数 <code>sin(θ)</code>・<code>cos</code>・<code>tan</code>・<code>exp(x)</code>・<code>log(x)</code>、添字 <code>v_0</code>、プライム <code>μ'</code></li>
  <li>LaTeX も読めます：<code>\\frac{mv^2}{r}</code>・<code>\\sqrt{2gh}</code></li>
  <li>単位は書かなくてかまいません（欄の右の単位とみなします）。書くなら <code>72 km/h</code> や <code>72 [km/h]</code> のように数のあとに。換算して比べます</li>
  <li>有効数字：答えの桁数に丸めて合っていれば正解。丸めの境目で決められないときは、自己採点で聞きます</li>
</ul></details>`;
const CONF = [{ id: 'low', label: '自信なし' }, { id: 'mid', label: 'たぶん' }, { id: 'high', label: '確実' }];
const FEEL = [
  { k: 1, label: '手が出ない' }, { k: 2, label: '苦戦' }, { k: 3, label: 'ふつう' }, { k: 4, label: 'ほぼ解けた' }, { k: 5, label: '余裕' },
];

// ---------- マスコット（うさぎ「ケプラ」）
let mascotTimer = null;
function mascotSay(msg, { sound = true, ms = 9000 } = {}) {
  let el = $('#mascot');
  if (!el) return;
  const bub = $('#mascot .bubble');
  bub.innerHTML = `<b>${MASCOT_NAME}</b>${esc(msg).replace(/\n/g, '<br>')}`;
  el.classList.add('talk');
  if (sound && state.settings.sound !== false) play('mascot');
  clearTimeout(mascotTimer);
  mascotTimer = setTimeout(() => el.classList.remove('talk'), ms);
}
function mountMascot() {
  if ($('#mascot') || state.settings.mascot === false) return;
  const el = document.createElement('div');
  el.id = 'mascot';
  el.innerHTML = `<div class="bubble" role="status"></div><button class="mascot-btn" aria-label="${MASCOT_NAME}に話しかける">${MASCOT_SVG}</button>`;
  document.body.appendChild(el);
  $('.mascot-btn', el).addEventListener('click', () => {
    if (el.classList.contains('talk')) { el.classList.remove('talk'); return; }
    mascotSay(mascotMessage('random'));
  });
  $('.bubble', el).addEventListener('click', () => el.classList.remove('talk'));
}
let studyStart = null, breakNotified = 0, lastActivity = 0;
function mascotCheckBreak() {
  if (!studyStart) return;
  const min = Math.floor((Date.now() - studyStart) / 60000);
  const step = min >= 50 ? 2 : min >= 25 ? 1 : 0;
  if (step > breakNotified) { breakNotified = step; mascotSay(mascotMessage('break', { min }), { ms: 12000 }); }
}

// 共通の問題ビュー（catalog.js が古いときは一覧の項目から作る：一部だけ更新された場合でも動くように）
function problemView(e) {
  if (M_CAT.getProblem) return M_CAT.getProblem(e.id);
  const f = fieldByKey[e.f] || {};
  return { id: e.id, kind: e.kind === 'bank' ? 'written' : 'interactive', subject: f.subject, fieldName: f.name,
    level: e.lv, levelName: LEVELS[e.lv], minutes: e.t || null, grading: e.in ? {} : null };
}
// 頻出度（難易度とは別。高・中・低。付いていない問題は中）
function valueChip(e) {
  const v = valueOf(e);
  return `<span class="chip val v${v}" title="頻出度：入試で繰り返し問われる考え方・現象を扱う問題ほど高い">頻出度 ${VALUES[v]}</span>`;
}
// この問題を出した理由（今日の演習・類題）。理由のない演習（単元・検索など）では出さない
function whyHTML() {
  const st = session && session.steps[session.i];
  const ar = st && archivedNote(entryById.get(st.pid));
  return (st && st.why ? `<p class="why">${esc(st.why)}</p>` : '') + (ar || '');
}
// 改題した問題の注記（v0.9.1。Lemma v0.70.14 と同じ）：作り直す前の問題を解いた記録があるときだけ出す。記録は消していない
function archivedNote(e) {
  const ar = e && archivedOf(state, e);
  if (!ar) return '';
  const d = new Date(ar.since).toLocaleDateString('ja-JP');
  return `<p class="muted small archived-note">この問題は ${esc(d)} に内容を作り直しました。作り直す前の問題（旧版）の解答の記録 ${ar.count}回は記録として残し、今の問題の復習・定着度には使っていません。</p>`;
}
function metaChips(e) {
  const p = problemView(e);
  return `<span class="chip">${esc(p.subject)}・${esc(p.fieldName)}</span>
        <span class="chip lv${p.level}">${p.levelName}</span>
        ${valueChip(e)}
        ${p.minutes ? `<span class="chip plain">目安 ${p.minutes}分</span>` : ''}
        <span class="chip plain">${gradingLabel(e, p)}</span>`;
}
// ---------- ブックマーク：{ 問題ID: { on, t } }（外したときも on:false で残し、同期でよみがえらないようにする）
function isMarked(id) { const b = (state.bookmarks || {})[id]; return !!(b && b.on); }
function markedIds() {
  return Object.entries(state.bookmarks || {}).filter(([id, b]) => b && b.on && entryById.has(id)).sort((a, b) => b[1].t - a[1].t).map(([id]) => id);
}
function bmButton(id) {
  const on = isMarked(id);
  return `<button class="chip bm ${on ? 'on' : ''}" data-bm="${esc(id)}" aria-pressed="${on}" title="ブックマーク">${on ? '★' : '☆'}<span> ブックマーク</span></button>`;
}
document.addEventListener('click', (ev) => {
  const b = ev.target.closest && ev.target.closest('[data-bm]');
  if (!b) return;
  const id = b.dataset.bm, on = !isMarked(id);
  state.bookmarks = { ...(state.bookmarks || {}), [id]: { on, t: Date.now() } };
  save(); play('tap');
  b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); b.firstChild.textContent = on ? '★' : '☆';
  $$(`.bm-star[data-bmi="${CSS.escape(id)}"]`).forEach(x => { x.hidden = !on; });
  toast(on ? 'ブックマークしました' : 'ブックマークを外しました');
});

// ---------- 選択肢つきの確認（confirm の代わり。ボタンの文言で何が起きるかを書けるように）
// choose({ title, body, options: [{ key, label, cls }] }) → 押したボタンの key（閉じたら null）
function choose({ title, body, options }) {
  return new Promise((resolve) => {
    const wrap = document.createElement('div');
    wrap.className = 'chooser';
    wrap.innerHTML = `<div class="chooser-box" role="dialog" aria-modal="true" aria-labelledby="ch-title">
        <h3 id="ch-title">${esc(title)}</h3>
        ${body ? `<p>${body}</p>` : ''}
        <div class="chooser-btns">${options.map(o => `<button class="btn block ${o.cls || ''}" data-k="${esc(o.key)}">${esc(o.label)}</button>`).join('')}
          <button class="btn ghost block" data-k="">キャンセル</button></div>
      </div>`;
    const done = (k) => { wrap.remove(); document.removeEventListener('keydown', onKey); resolve(k || null); };
    const onKey = (e) => { if (e.key === 'Escape') done(null); };
    wrap.addEventListener('click', (e) => {
      if (e.target === wrap) return done(null);
      const btn = e.target.closest('button[data-k]');
      if (btn) done(btn.dataset.k);
    });
    document.addEventListener('keydown', onKey);
    document.body.appendChild(wrap);
    wrap.querySelector('button')?.focus();
  });
}
const hasRecords = (st) => !!(st && ((st.log || []).length || Object.keys(st.pstat || {}).length));

// 解答の形式（設定）：input＝記述式（答えを入力して自動採点）・choice＝選択式・self＝自己採点（紙に解いて答え合わせ）
const ANSWER_MODES = [['input', '記述式'], ['choice', '選択式'], ['self', '自己採点']];
function answerMode() { return ['input', 'choice', 'self'].includes(state.settings.answer) ? state.settings.answer : 'input'; }
function gradingLabel(e, p) {
  const m = answerMode();
  if (m === 'self' || !p.grading) return '自己採点';
  if (m === 'choice' && e.ch) return '選択式';
  return '入力して採点';
}

function recordResult(pid, grade, extra) {
  // 初めて解いたとき：ブラウザに「この記録を勝手に消さないで」と頼む（対応していない環境では何もしない）
  if (!persistAsked) { persistAsked = true; try { navigator.storage?.persist?.(); } catch { /* なし */ } }
  const now = Date.now();
  // 記録には、そのとき画面に出した問題の版 v を付ける（改題した問題では、改題前の復習状態から続けない。js/revisions.js）
  const ent = entryById.get(pid);
  state.pstat[pid] = { ...review(currentStat(state.pstat[pid], ent), grade, now), ...statTag(ent) };
  state.problems[pid] = { last: now, n: ((state.problems[pid] || {}).n || 0) + 1, ...statTag(ent) };
  state.log.push({ p: pid, t: now, g: grade, ...extra, ...logTag(ent) });
  // v0.6：5000件での切り捨てをやめた（古い記録が消えていた）。保存できなくなったら save() が知らせる
  const today = dayKey(now);
  if (state.streak.last !== today) {
    const y = dayKey(now - 86400000);
    state.streak = { last: today, count: state.streak.last === y ? state.streak.count + 1 : 1 };
  }
  save();
  session.results.push({ pid, grade });
  saveSession();
  return state.log[state.log.length - 1];
}

function renderProblem(step) {
  const entry = entryById.get(step.pid);
  if (!entry) { nextStep(); return; }
  return renderWritten(step, entry);
}

// 並びは左から 不正解 → 一部正解 → 完答（良い方が右。Lemma v0.28 と同じ）
const SELF = [
  { id: 'none', label: '不正解', icon: 'none' },
  { id: 'part', label: '一部正解', icon: 'part' },
  { id: 'full', label: '完答', icon: 'full' },
];
const CONF_ICON = { low: 'low', mid: 'mid', high: 'high' };
const KEYS = ['^', '_', '(', ')', '/', '√', 'π', '×10^', 'sin', 'cos', 'tan', 'exp', 'log', "'", ',', '<', '>', '≦', '≧', '±'];

function labelHTML(label) {
  if (!label) return '';
  // 物理量の名前（t_1、v_{max}、θ など）は数式として表示する。$...$ や文章はそのまま
  if (/^[A-Za-zα-ωΑ-Ω](_(\{[A-Za-z0-9]+\}|[A-Za-z0-9]+))?$/.test(label)) {
    const t = exprTeX(label);
    if (t) return `$${t}$`;
  }
  return esc(label);
}

// 解説の下：使う法則（法則のページへ）・確かめる概念・よくある誤解
function conceptBlock(e) {
  const K = knowledgeCache;
  if (!K || !(e.c || e.m)) return '';
  const cs = (e.c || []).map(id => K.concept[id]).filter(Boolean);
  const ms = (e.m || []).map(id => K.misconception[id]).filter(Boolean);
  return `<div class="concept-box">
    ${(getBody(e.id) || {}).laws ? `<div class="methods"><b class="cb-label">使う法則（導出つき）</b>${getBody(e.id).laws.map(id => K.law[id]).filter(Boolean).map(l => `<a class="chip plain" href="#law=${esc(l.id)}">${esc(l.name)}</a>`).join('')}</div>` : ''}
    ${cs.length ? `<div class="methods"><b class="cb-label">確かめる概念</b>${cs.map(c => `<span class="chip plain">${esc(c.name)}</span>`).join('')}</div>` : ''}
    ${ms.length ? `<div class="misc-list"><b class="cb-label">よくある誤解</b>${ms.map(m => `<div class="misc"><span class="wrong">✗ ${esc(m.wrong)}</span><span class="right">→ ${esc(m.right)}</span></div>`).join('')}</div>` : ''}
  </div>`;
}

// 問題：入力用の答えがあれば入力（または選択）して自動採点、なければ紙に解いて自己採点
function renderWritten(step, e) {
  const b = getBody(e.id);
  if (!b) { showBanner('<b>問題本文がありません</b>' + esc(e.id)); nextStep(); return; }
  let spec = null;
  try { spec = b.in ? parseSpec(b.in) : null; } catch (err) { spec = null; }
  const mode = answerMode();
  if (mode === 'self') spec = null;                       // 自己採点：入力用の答えがあっても使わない
  const useChoice = mode === 'choice' && !!spec && Array.isArray(b.ch) && b.ch.some(Boolean);
  const t0 = Date.now();
  const a = { conf: null, hint: false, revealed: false, sg: null, feel: null, log: null, min: null, attempts: 0, results: null, firstAllOk: null, disputes: [] };
  // 入力欄の状態：fields[k] = { f, part, mode: 'plain'|'cases'|'choice', text, rows }
  const fields = [];
  if (spec) spec.parts.forEach((p, pi) => p.fields.forEach(f => fields.push({ f, part: p.n, pi, mode: 'plain', text: '', rows: [{ cond: '', val: '' }, { cond: '', val: '' }] })));
  // 選択式：選択肢のある欄はボタンで選ぶ（b.ch[k] の先頭が正解。並びは毎回混ぜる）。選択肢のない欄は入力のまま
  if (useChoice) fields.forEach((x, k) => {
    const opts = b.ch[k];
    if (Array.isArray(opts) && opts.length > 1 && x.f.kind !== 'self') { x.mode = 'choice'; x.opts = opts; x.order = shuffle(opts.map((_, i) => i)); x.pick = null; }
  });
  const typedFields = fields.filter(x => x.f.kind !== 'self' && x.mode !== 'choice');
  const inputNote = mode === 'choice' && spec && !useChoice ? '<p class="muted pen">この問題には選択肢がないので、答えを入力します。</p>' : '';
  const autoFields = fields.filter(x => x.f.kind !== 'self');
  const selfParts0 = spec ? [...new Set(fields.filter(x => x.f.kind === 'self').map(x => x.part))] : [];
  // 自己採点に回す小問：自己採点の欄＋自動では判定できなかった欄（答えを見たあとで決まる）
  let selfParts = selfParts0;
  const sigHint = sigHintOf(String(b.q || '').replace(/<[^>]+>/g, ''));
  let focused = null;
  const firstTyped = typedFields.length ? fields.indexOf(typedFields[0]) : -1;

  view.innerHTML = `
    <div class="fade-in written">
      ${playerHead(e)}
      ${whyHTML()}
      ${b.predict ? '<div id="predslot" class="predslot"></div>' : ''}
      <div class="question qhtml">${bigOps(b.q)}</div>
      <div id="simslot"></div>

      ${spec ? inputNote + '<div id="inputs" class="inputs"></div>' : '<p class="muted pen">この問題は紙に解いてから、答え合わせで自己採点します。</p>'}
      <div class="hint-list" id="hints"></div>
      <div class="answer-bar" id="abar">
        <div id="conf"><div class="label">${spec ? '判定の前に' : '答え合わせの前に'}：どのくらい自信がある？</div>
          <div class="segment conf">${CONF.map(c => `<button data-c="${c.id}">${ICON[CONF_ICON[c.id]]}<span>${c.label}</span></button>`).join('')}</div></div>
        <div class="btn-row" id="actions"></div>
      </div>
      <div id="feedback"></div>
      <div class="pid muted">${esc(e.id)}</div>
    </div>`;
  math($('.question'));
  mountFigures($('.question'), b.figs, { onDone: (box) => math(box), sims: knowledgeCache && knowledgeCache.simulation });
  if (b.sim && b.sim.show === 'before') simButton($('#simslot'), b.sim, '図の現象をシミュレーションで見る');
  let predCtl = null;
  if (b.predict) mountProblemPredict($('#predslot'), e, b).then(c => { predCtl = c; if (a.revealed && c) c.unlock(); });
  bindQuit();
  const clock = $('#clock');
  const tick = () => {
    const sec = Math.floor((Date.now() - t0) / 1000);
    clock.textContent = `${Math.floor(sec / 60)}:${String(sec % 60).padStart(2, '0')}`;
    if (e.t && sec > e.t * 60) clock.classList.add('over');
    mascotCheckBreak();
  };
  timer = setInterval(tick, 1000);

  // ---------- 入力欄
  function drawInputs() {
    if (!spec) return;
    const box = $('#inputs');
    const byPart = {};
    fields.forEach((x, k) => { (byPart[x.part] = byPart[x.part] || []).push(k); });
    box.innerHTML = Object.entries(byPart).map(([n, ks]) => `
      <div class="part">
        ${n ? `<div class="pn">(${esc(n)})</div>` : ''}
        <div class="pf">${ks.map(k => fieldHTML(k)).join('')}</div>
      </div>`).join('') + (typedFields.length ? `<div class="keypad sticky" id="kp">${KEYS.map(k => `<button type="button" data-k="${esc(k)}">${esc(k)}</button>`).join('')}${extraKeys()}</div>` : '');
    math(box);
    bindInputs();
  }
  function extraKeys() {
    const letters = new Set();
    for (const x of typedFields) for (const ch of (x.f.src || '').match(/[α-ω]/g) || []) letters.add(ch);
    return [...letters].map(k => `<button type="button" data-k="${k}">${k}</button>`).join('') + '<button type="button" data-k="または" class="wide">または</button>';
  }
  function fieldHTML(k) {
    const x = fields[k], f = x.f;
    const res = a.results && a.results[k];
    const mark = res ? (res.ok === true ? `<span class="fmark ok">${ICON.ok}</span>` : res.ok === false ? `<span class="fmark ng">${ICON.ng}</span>` : res.verdict === 'unknown' ? '<span class="fmark unk" title="自動では判定できない">？</span>' : '') : '';
    const lab = f.label ? `<span class="flabel">${labelHTML(f.label)}</span>` : '';
    if (f.kind === 'self') {
      return `<div class="field self">${lab}<span class="selfnote">${ICON.self} ${esc(f.sub === '証明' ? '証明' : f.sub === '図示' ? '図示' : '記述')}：紙に書いて、答え合わせで自己採点</span></div>`;
    }
    const unit = fieldUnit(f);
    if (x.mode === 'choice') {
      const done = !!res || a.revealed;
      // 選択肢に単位が書かれていなければ、欄の横に単位を出す
      const showUnit = unit && !x.opts.some(o => /\\mathrm|\\text/.test(String(o)));
      return `<div class="field pick ${fieldCls(res)}" data-k="${k}">
        ${lab || mark || showUnit ? `<div class="frow">${lab}${showUnit ? `<span class="unit">${esc(unit)}</span>` : ''}${mark}</div>` : ''}
        <div class="choices opts">${x.order.map(i => {
          const cls = done ? (i === 0 ? 'right' : i === x.pick ? 'wrong' : '') : (i === x.pick ? 'on' : '');
          return `<button class="choice ${cls}" data-k="${k}" data-i="${i}" ${done ? 'disabled' : ''}>$\\displaystyle ${esc(x.opts[i])}$</button>`;
        }).join('')}</div>
      </div>`;
    }
    const canCases = f.kind === 'expr' || f.kind === 'cases';
    const locked = a.revealed || (res && res.ok === true);
    if (x.mode === 'cases') {
      return `<div class="field cases ${fieldCls(res)}" data-k="${k}">
        <div class="frow">${lab}<span class="muted">場合分け</span>${mark}${canCases && !locked ? `<button class="mini" data-act="plain" data-k="${k}">場合分けをやめる</button>` : ''}</div>
        ${x.rows.map((r, i) => `<div class="caserow">
          <input class="answer-input cond" data-k="${k}" data-row="${i}" data-part="cond" value="${esc(r.cond)}" placeholder="条件　例：a<0" ${locked ? 'readonly' : ''} autocomplete="off" autocorrect="off" autocapitalize="off" spellcheck="false">
          <span class="arrow">→</span>
          <input class="answer-input val" data-k="${k}" data-row="${i}" data-part="val" value="${esc(r.val)}" placeholder="値" ${locked ? 'readonly' : ''} autocomplete="off" autocorrect="off" autocapitalize="off" spellcheck="false">
          ${!locked && x.rows.length > 1 ? `<button class="mini del" data-act="delrow" data-k="${k}" data-row="${i}" aria-label="この場合を消す">×</button>` : ''}
        </div>`).join('')}
        ${!locked ? `<button class="mini add" data-act="addrow" data-k="${k}">＋ 場合を追加</button>` : ''}
        ${res && res.error ? `<div class="inline-err">${esc(res.error)}</div>` : ''}
      </div>`;
    }
    return `<div class="field ${fieldCls(res)}" data-k="${k}">
      <div class="answer-row">
        ${lab}
        <input class="answer-input" data-k="${k}" value="${esc(x.text)}" placeholder="${esc(fieldHint(f) || (f.kind === 'expr' ? '答えを入力' : ''))}" ${locked ? 'readonly' : ''} autocomplete="off" autocorrect="off" autocapitalize="off" spellcheck="false" inputmode="text">
        ${unit ? `<span class="unit">${esc(unit)}</span>` : ''}
        ${mark}
      </div>
      <div class="preview" data-pv="${k}"></div>
      ${canCases && !locked ? `<button class="mini" data-act="cases" data-k="${k}">${ICON.cases} 場合分けする</button>` : ''}
      ${res && res.error ? `<div class="inline-err ${res.verdict === 'unknown' ? 'is-unk' : ''}">${verdictTag(res)}${esc(res.error)}</div>` : ''}
      ${!locked && k === firstTyped ? FORMAT_NOTE : ''}
    </div>`;
  }
  function fieldCls(res) {
    return !res ? '' : res.ok === true ? 'is-ok' : res.ok === false ? 'is-ng' : res.verdict === 'unknown' ? 'is-unk' : '';
  }
  function verdictTag(res) {
    return ['unit', 'sign', 'sigfig', 'unknown'].includes(res.verdict) ? `<b class="vtag">${VERDICTS[res.verdict]}</b>` : '';
  }
  function preview(k) {
    const x = fields[k], pv = $(`[data-pv="${k}"]`);
    if (!pv) return;
    const v = x.text.trim();
    if (!v || /^-?\d+(\.\d+)?$/.test(v)) { pv.textContent = ''; pv.className = 'preview'; return; }
    try {
      // 数の答えに単位を書いたとき（12 J・72 km/h）は、単位を文字の積にせず単位として見せる
      const numeric = x.f.kind === 'expr' && x.f.value && M_PARSER.freeVars(x.f.value.ast).size === 0;
      const su = x.f.kind === 'expr' ? splitUserUnit(v, { allowBare: numeric }) : { unit: null };
      const unitTeX = su.unit && M_UNITS.parseUnit(su.unit) ? `\\,\\mathrm{${su.unit.replace(/[\\{}]/g, '').replace(/μ/g, '\\mu ').replace(/Ω/g, '\\Omega ').replace(/%/g, '\\%').replace(/°/g, '^{\\circ}')}}` : null;
      const body = unitTeX ? su.body : v;
      const t = x.f.kind === 'range' ? condTeX(v) : x.f.kind === 'set' ? v.split(/[,，、]/).map(s => exprTeX(s.trim()) ?? s).join(',\\ ') : (exprTeX(body.replace(/^[^=<>]*=(?!=)/, '')) ?? null);
      if (t == null) throw new Error();
      tex(pv, unitTeX ? t + unitTeX : t); pv.className = 'preview';
    } catch { pv.textContent = '…'; pv.className = 'preview err'; }
  }
  function bindInputs() {
    $$('#inputs .choice').forEach(btn => btn.addEventListener('click', () => {
      const x = fields[+btn.dataset.k];
      if (a.results || a.revealed) return;
      x.pick = +btn.dataset.i;
      $$(`#inputs .choice[data-k="${btn.dataset.k}"]`).forEach(o => o.classList.toggle('on', o === btn));
      play('tap');
      actions();
    }));
    $$('#inputs input').forEach(inp => {
      const k = +inp.dataset.k, x = fields[k];
      inp.addEventListener('focus', () => { focused = inp; keypadShow(inp); });
      inp.addEventListener('blur', keypadHideSoon);
      inp.addEventListener('input', () => {
        if (inp.dataset.row != null) x.rows[+inp.dataset.row][inp.dataset.part] = inp.value;
        else { x.text = inp.value; preview(k); }
        if (a.results && a.results[k]) { a.results[k] = null; }
        actions();
      });
      inp.addEventListener('keydown', (ev) => { if (ev.key === 'Enter') { ev.preventDefault(); $('#judge')?.click(); } });
      if (inp.dataset.row == null) preview(k);
    });
    $$('#inputs [data-act]').forEach(btn => btn.addEventListener('click', () => {
      const k = +btn.dataset.k, x = fields[k];
      if (btn.dataset.act === 'cases') { x.mode = 'cases'; if (x.text) x.rows[0].val = x.text; }
      if (btn.dataset.act === 'plain') x.mode = 'plain';
      if (btn.dataset.act === 'addrow') x.rows.push({ cond: '', val: '' });
      if (btn.dataset.act === 'delrow') x.rows.splice(+btn.dataset.row, 1);
      if (a.results) a.results[k] = null;
      drawInputs(); actions();
      const target = $(`#inputs [data-k="${k}"] input:not([readonly])`); target && target.focus();
    }));
    $$('#kp button').forEach(btn => btn.addEventListener('mousedown', (ev) => ev.preventDefault()));
    $$('#kp button').forEach(btn => btn.addEventListener('pointerdown', (ev) => ev.preventDefault()));   // キーを押しても入力欄のフォーカスを外さない（キーパッドが閉じないように）
    $$('#kp button').forEach(btn => btn.addEventListener('click', () => {
      const inp = focused && document.body.contains(focused) ? focused : $('#inputs input:not([readonly])');
      if (!inp || inp.readOnly) return;
      const key = btn.dataset.k;
      const ins = { 'sin': 'sin(', 'cos': 'cos(', 'tan': 'tan(', 'log': 'log(', 'exp': 'exp(', '√': 'sqrt(', '≦': '<=', '≧': '>=', 'または': ' または ' }[key] ?? key;
      const st = inp.selectionStart ?? inp.value.length, en = inp.selectionEnd ?? st;
      inp.value = inp.value.slice(0, st) + ins + inp.value.slice(en);
      inp.focus(); inp.setSelectionRange(st + ins.length, st + ins.length);
      inp.dispatchEvent(new Event('input'));
    }));
  }

  $$('#conf button').forEach(btn => btn.addEventListener('click', () => {
    if (a.revealed || a.attempts) return;
    a.conf = btn.dataset.c;
    $$('#conf button').forEach(x => x.classList.toggle('on', x === btn));
    play('tap');
    actions();
  }));

  function filled() {
    return autoFields.every(x => x.mode === 'choice' ? x.pick !== null : x.mode === 'cases' ? x.rows.some(r => r.cond.trim() && r.val.trim()) : x.text.trim());
  }
  function actions() {
    const box = $('#actions');
    if (a.revealed) { box.innerHTML = ''; return; }
    const hintBtn = b.k && !a.hint ? `<button class="btn ghost" id="hint">${ICON.hint} ヒント：考え方</button>` : '';
    if (!spec) {
      box.innerHTML = `${hintBtn}<button class="btn primary" id="reveal" ${a.conf ? '' : 'disabled'}>答え合わせ</button>`;
      $('#reveal').addEventListener('click', () => reveal());
    } else {
      const ready = a.conf && filled();
      box.innerHTML = `${hintBtn}<button class="btn primary" id="judge" ${ready ? '' : 'disabled'}>${a.attempts ? 'もう一度判定' : '判定'}</button>
        ${a.attempts ? '<button class="btn" id="giveup">答えを見る</button>' : ''}`;
      $('#judge').addEventListener('click', judge);
      $('#giveup')?.addEventListener('click', () => reveal());
    }
    $('#hint')?.addEventListener('click', () => {
      a.hint = true;
      const h = document.createElement('div');
      h.className = 'hint fade-in';
      h.innerHTML = `<b>考え方</b>${b.k}`;
      $('#hints').appendChild(h);
      math(h);
      actions();
    });
  }

  function checkOne(x) {
    if (x.f.kind === 'self') return { ok: null };
    if (x.mode === 'choice') return { ok: x.pick === 0, choice: true, verdict: x.pick === 0 ? 'correct' : 'wrong' };
    // 採点は js/grading.js の純粋関数。message は欄の下に出す（単位・符号・有効数字・判定できない理由）
    const r = gradeField(x.f, x.mode === 'cases' ? { mode: 'cases', rows: x.rows } : { mode: 'plain', text: x.text }, { sigHint });
    return r.message ? { ...r, error: r.message } : r;
  }
  function judge() {
    const res = fields.map(checkOne);
    // 書き方の誤りだけなら、試行に数えずに知らせる
    if (res.some(r => r.syntax)) {
      a.results = res.map(r => r.syntax ? r : null);
      drawInputs(); actions(); play('wrong');
      return;
    }
    a.attempts++;
    a.results = res;
    const auto = res.filter(r => r.ok !== null);
    const allOk = auto.every(r => r.ok);
    if (a.firstAllOk === null) a.firstAllOk = allOk;
    drawInputs();
    if (allOk) { play('correct'); reveal(); return; }
    play('wrong');
    if (useChoice) { reveal(); return; }                    // 選択式はやり直しなし（当てずっぽうで正解にならないように）
    const fb = $('#feedback');
    const nOk = auto.filter(r => r.ok).length;
    fb.innerHTML = `<div class="result ng fade-in"><span class="mark">${ICON.ng}</span><div>${nOk ? `${auto.length}つのうち${nOk}つ正解` : '違うようです'}<small>×の欄を見直して、もう一度判定できます。</small></div></div>`;
    actions();
  }

  function reveal() {
    a.revealed = true;
    predCtl && predCtl.unlock();   // 問題の中の予測：答え合わせのあとで実験と考え方を出す
    a.min = Math.max(1, Math.round((Date.now() - t0) / 60000));
    stopTimer();
    $$('#conf button').forEach(x => x.disabled = true);
    if (spec) {
      // 判定していない欄は、いま判定する（答えを見る前の最終状態）
      a.results = fields.map((x, k) => (a.results && a.results[k]) || checkOne(x));
      drawInputs();
      // 判定できなかった欄（書き方の誤りでなく ok: null）の小問も、自己採点で聞く。誤りとは数えない
      const unk = fields.filter((x, k) => a.results[k] && a.results[k].verdict === 'unknown').map(x => x.part);
      selfParts = [...new Set([...selfParts0, ...unk])];
    }
    actions();
    $('#abar')?.classList.add('is-done');        // 答え合わせのあとは、下の固定バーを外す（「次へ」のバーに替える）
    document.body.classList.remove('kp-on');
    const fb = $('#feedback');
    const autoRes = spec ? a.results.filter(r => r.ok !== null) : [];
    const answerKey = spec ? specAnswerHTML() : `<div class="ans qhtml">${b.a}</div>`;
    const needSelf = !spec || selfParts.length > 0;   // 自己採点がある
    // 階層（v0.10.0。Lemma と同じ）：答え → 解法のカギ → 解説 → 振り返り（自己採点・結果・類題・手応え）→ 下に固定の「次へ」
    fb.innerHTML = `
      ${spec && autoRes.length ? `<div id="autores">${autoBanner()}</div>` : ''}
      <section class="c-callout c-callout--answer ans-callout fade-in" aria-label="答え">
        <span class="ans-tag">答</span><div class="aa">${answerKey}</div>
        ${spec || b.af ? `<details class="orig"><summary>${b.af ? '答えの補足（問題データの表記）' : '答えの表記（問題データ）'}</summary><div class="qhtml">${b.af || b.a}</div></details>` : ''}
      </section>
      ${spec && autoRes.some(r => !r.ok && !r.choice) ? '<p class="muted dispute-note">自分の答えも正しいはずなのに×のときは、欄の横の「判定がおかしい？」を押してください。記録に残り、テスト記録のCSVにも出ます。</p>' : ''}
      ${solutionHTML()}
      <section class="review fade-in" id="review" aria-labelledby="review-h">
        <h2 class="review-h" id="review-h">振り返り</h2>
        ${needSelf ? `<div class="label">${spec ? `解答と見比べて、自己採点の小問（${selfParts.map(n => n ? `(${n})` : '').join('')}）はどうだった？` : '解答と見比べて、自分の答案はどうだった？'}</div>
          <div class="segment self" id="self">${SELF.map(x => `<button data-g="${x.id}">${ICON[x.icon]}<span>${x.label}</span></button>`).join('')}</div>` : ''}
        <div id="after"></div>
        <div id="after2"></div>
      </section>`;
    math(fb);
    // 解答図は答え合わせのあとで初めて読み込む（allowAnswer）
    mountFigures(fb, b.figs, { allowAnswer: true, onDone: (box) => math(box), sims: knowledgeCache && knowledgeCache.simulation });
    if (b.sim && b.sim.show !== 'before' && $('#solbox')) simButton($('#solbox'), b.sim, 'シミュレーションで確かめる');
    mountExplainBlocks(fb, b);
    addDisputeButtons();
    $$('#self button').forEach(btn => btn.addEventListener('click', () => grade(btn.dataset.g)));
    if (spec && !selfParts.length) grade(null);
  }

  function solutionHTML() {
    return `${b.k ? `<section class="c-callout c-callout--key key-callout fade-in" aria-label="解法のカギ"><span class="c-callout__label">解法のカギ</span><div class="qhtml">${b.k}</div></section>` : ''}
      <div class="solution fade-in" id="solbox">
        <div class="title">解説</div>
        <div class="qhtml sol">${solutionSections(formatSolution(b.sa ? (b.s ? `${b.s}<br class="p">${b.sa}` : b.sa) : b.s), { answers: b.ap }) || '（解説なし）'}</div>
        ${conceptBlock(e)}
        ${e.th || e.tg ? `<div class="methods">${e.th ? `<span class="chip plain">${e.th}</span>` : ''}${(e.tg || []).map(t => `<span class="chip plain">${esc(t)}</span>`).join('')}</div>` : ''}
      </div>`;
  }

  function specAnswerHTML() {
    const model = splitAnswerHTML(b.af || b.a, spec.parts.map(p => p.n || ''));   // 自己採点の小問には、見比べる模範解答をそのまま出す
    return `<div class="anskey">${spec.parts.map((p, i) => `<div class="akrow">${p.n ? `<span class="pn">(${esc(p.n)})</span>` : ''}<span>${p.fields.map(f => {
      if (f.kind === 'self' && !f.text && model) return `<span class="akself"><span class="muted">${esc(f.sub)}の解答例：</span>${model[i]}</span>`;
      if (f.kind === 'self') return `<span class="muted">${esc(f.sub)}${f.text ? '：' + esc(f.text) : '（解説を参照）'}</span>`;
      const lab = f.label ? `${labelHTML(f.label)} ＝ ` : '';
      return `<span class="akf">${lab}$\\displaystyle ${esc(fieldTeX(f))}$</span>`;
    }).join('')}</span></div>`).join('')}</div>`;
  }

  function addDisputeButtons() {
    if (!spec || !a.results) return;
    fields.forEach((x, k) => {
      const r = a.results[k];
      if (!r || r.ok !== false || x.mode === 'choice') return;
      const el = $(`#inputs .field[data-k="${k}"]`);
      if (!el || el.querySelector('.dispute')) return;
      const btn = document.createElement('button');
      btn.className = 'mini dispute';
      btn.textContent = '判定がおかしい？';
      btn.addEventListener('click', () => {
        a.results[k] = { ok: true, disputed: true };
        a.disputes.push(`(${x.part || '-'})${x.f.label ? ' ' + x.f.label : ''}：${x.mode === 'cases' ? x.rows.map(r2 => `${r2.cond}→${r2.val}`).join(' | ') : x.text}`);
        btn.replaceWith(Object.assign(document.createElement('span'), { className: 'muted small', textContent: '正解として記録しました' }));
        if (a.log) { a.log.disp = a.disputes.slice(); a.log.vd = vdOf(); if (a.log.mh) a.log.mh = a.log.mh.filter(h => h.part !== (x.part || 'main')); save(); }   // mh は空にしても項目は消さない（サーバー側の規則 CE005）
        el.classList.remove('is-ng'); el.classList.add('is-ok');
        const m = el.querySelector('.fmark'); if (m) { m.className = 'fmark ok'; m.innerHTML = ICON.ok; }
        if (a.sg) regrade();
      });
      el.appendChild(btn);
    });
  }

  function autoScore() {
    const auto = (a.results || []).filter(r => r && r.ok !== null);
    return { n: auto.length, ok: auto.filter(r => r.ok).length };
  }
  function combine(selfSg) {
    const { n, ok } = autoScore();
    if (!spec) return selfSg;
    const autoSg = !n ? null : ok === n ? 'full' : ok === 0 ? 'none' : 'part';
    if (!selfSg) return autoSg;
    if (!autoSg) return selfSg;
    if (autoSg === selfSg) return autoSg;
    return (autoSg === 'none' && selfSg === 'none') ? 'none' : 'part';
  }
  let selfChoice = null;
  function autoBanner() {
    const autoRes = (a.results || []).filter(r => r && r.ok !== null);
    const autoAll = autoRes.every(r => r.ok);
    // 自動では判定できなかった欄（誤りには数えない）：自己採点で聞くことを、正解の表示と並べて知らせる
    const nUnk = (a.results || []).filter(r => r && r.verdict === 'unknown').length;
    const unkNote = nUnk ? `<small>${nUnk}つの欄は自動では判定できなかったので、下で自己採点します</small>` : '';
    return `<div class="result ${autoAll ? 'ok' : 'ng'} fade-in"><span class="mark">${autoAll ? ICON.ok : ICON.ng}</span><div>${autoAll ? (nUnk ? '自動で判定した欄は正解' : a.attempts > 1 ? '正解（2回目以降）' : '正解') : `${useChoice ? '答え' : '入力した答え'}：${autoRes.filter(r => r.ok).length} / ${autoRes.length} 正解`}${unkNote}${a.hint ? '<small>ヒントあり</small>' : ''}</div></div>`;
  }
  // 「判定がおかしい？」で採点が変わったとき：記録と表示を直す（復習の予定は、この回の前の状態から計算し直す）
  function regrade() {
    const sg = combine(selfChoice);
    const ar = $('#autores'); if (ar) ar.innerHTML = autoBanner();
    if (sg === a.sg) return;
    a.sg = sg;
    const v = $('.verdict');
    if (v) { v.className = `verdict v-${sg}`; v.innerHTML = `${ICON[sg]}<b>${SELF.find(x => x.id === sg).label}</b>`; }
    if (a.log) {
      a.log.sg = sg; a.log.ok = sg === 'full';
      if (spec) a.log.vd = vdOf();
      a.log.g = gradeOf(sg);
      state.pstat[e.id] = { ...review(a.prevStat, a.log.g, a.log.t), ...statTag(e) };
      const r = [...session.results].reverse().find(x => x.pid === e.id);
      if (r) r.grade = a.log.g;
      save();
    }
  }
  function vdOf() {
    return spec && a.results ? a.results.map(r => r ? (r.disputed ? 'd' : VERDICT_CODE[r.verdict] || (r.ok === true ? 'c' : r.ok === false ? 'w' : '-')) : '-').join('') : undefined;
  }
  function wrongHints() {
    if (!spec || !a.results || !b.wrong) return [];
    const out = [];
    fields.forEach((x, k) => {
      if (x.mode !== 'plain') return;
      const r = a.results[k];
      if (!r || r.disputed) return;
      const key = x.part || 'main';
      // 1つの小問に入力欄が1つのときだけ（どの欄の誤答か取り違えないように）
      if (fields.filter(y => y.part === x.part && y.f.kind !== 'self').length !== 1) return;
      for (const h of matchWrong(r, { mode: 'plain', text: x.text }, b.wrong[key], { sigHint })) out.push({ mc: h.mc, part: key, cf: h.cf, t: Date.now() });
    });
    return out;
  }
  function wrongHintHTML(mh) {
    const K = knowledgeCache;
    if (!mh || !mh.length || !K) return '';
    const items = mh.map(h => ({ h, m: K.misconception && K.misconception[h.mc] })).filter(x => x.m);
    if (!items.length) return '';
    return `<div class="misc-list hint-mc fade-in"><b class="cb-label">この答えは、次の考え方から出やすい答えと同じです（候補）</b>${items.map(({ h, m }) => `<div class="misc"><span class="muted small">${h.part === 'main' ? '' : `(${esc(h.part)}) `}</span><span class="wrong">✗ ${esc(m.wrong)}</span><span class="right">→ ${esc(m.right)}</span></div>`).join('')}<small class="muted">計算の途中の別の誤りでも同じ値になることがあります。誤概念の記録には入れていません。</small></div>`;
  }
  function gradeOf(sg) {
    // 選択式で正解したときは、思い出して書けたときより定着が弱いとみて「確実」でも 3 まで。
    // 自信なしで正解したときは「ヒントあり」と同じ 2（早めに復習）
    return sg === 'full' ? (a.hint || a.attempts > 1 || a.conf === 'low' ? 2 : a.conf === 'high' && !useChoice ? 4 : 3) : sg === 'part' ? 2 : 1;
  }

  function grade(selfSg) {
    if (a.sg) return;
    selfChoice = selfSg;
    const sg = combine(selfSg);
    a.sg = sg;
    a.prevStat = currentStat(state.pstat[e.id], e);
    $$('#self button').forEach(x => { x.disabled = true; x.classList.toggle('on', x.dataset.g === selfSg); });
    play(sg === 'full' ? 'full' : sg === 'part' ? 'part' : 'wrong');
    // vd：欄ごとの判定（c 正解・w 不正解・u 単位・s 符号・f 有効数字・x 判定不能・- 自己採点。p は書き方）。小問ごとの集計に使う
    const vd = vdOf();
    // mh：典型的な誤答（問題データの wrong）と一致した欄の、誤概念の候補。予測からの誤概念の記録（state.misc）とは分けて、記録に残すだけ
    const mh = wrongHints();
    a.log = recordResult(e.id, gradeOf(sg), { vd, mh: mh.length ? mh : undefined, h: a.hint ? 1 : 0, c: a.conf, ok: sg === 'full', sg, min: a.min, in: spec ? 1 : 0, md: useChoice ? 'choice' : spec ? 'input' : 'self', disp: a.disputes.length ? a.disputes.slice() : undefined });
    const after = $('#after');
    const sim = similarTo(cur(), e.id, session.steps.map(st => st.pid));
    after.innerHTML = `
      <div class="verdict v-${sg} fade-in">${ICON[sg]}<b>${SELF.find(x => x.id === sg).label}</b></div>
      ${wrongHintHTML(mh)}
      ${confNoteHTML(sg, a.conf, '')}`;
    $('#after2').innerHTML = `
      ${sim ? '<button class="btn block" id="similar">類題を1問追加</button>' : ''}
      <div class="label">手応え（任意）</div>
      <div class="feel" id="feel">${FEEL.map(f => `<button data-k="${f.k}"><b>${f.k}</b><span>${f.label}</span></button>`).join('')}</div>
      <div class="label">${sg === 'full' ? 'この問題で最初に気づくべきことを1行で（任意）' : 'どこで詰まった？（任意）'}</div>
      <textarea class="explain" id="explain" placeholder="${sg === 'full' ? '例：斜面に平行・垂直に分解してつり合い' : '例：(2) で摩擦力の向きを逆にした'}"></textarea>`;
    // 「次へ」は下に固定（演習の列の最後に置いて sticky。読み進めても画面の下に残る。Lemma と同じ）
    $('.written').insertAdjacentHTML('beforeend', `<div class="answer-bar next-bar" id="nbar"><button class="btn primary block" id="next">${session.i + 1 < session.steps.length ? '次へ' : '結果を見る'}</button></div>`);
    watchAnswerBar();
    math(after);
    $('#similar')?.addEventListener('click', (ev) => addSimilar(e.id, ev.currentTarget));
    $$('#feel button').forEach(btn => btn.addEventListener('click', () => {
      a.feel = +btn.dataset.k;
      $$('#feel button').forEach(x => x.classList.toggle('on', x === btn));
    }));
    $('#next').addEventListener('click', () => {
      const t = $('#explain').value.trim();
      if (a.log) { if (t) a.log.note = t; if (a.feel) a.log.feel = a.feel; if (a.disputes.length) a.log.disp = a.disputes.slice(); }
      if (t) state.explains[e.id] = [...(state.explains[e.id] || []), { t: Date.now(), text: t, ...logTag(e) }].slice(-5);   // メモにも問題の版 v
      save();
      nextStep();
    });
  }

  drawInputs();
  actions();
}

// 自信度と結果のずれへの一言：正解だが自信なし → 早めに復習／確実なのに解けず → 思い込みの確認
function confNoteHTML(sg, conf, key) {
  if (sg === 'full' && conf === 'low') return `<p class="conf-note fade-in">自信がないまま正解しました。定着しきっていないので、早めに復習に出します。</p>`;
  if (sg !== 'full' && conf === 'high') return `<div class="conf-note warn fade-in"><b>「確実」だったのに解けませんでした。</b>思い込みや見落としがなかったか、「解法のカギ」や「よくある誤解」と照らし合わせてください。復習でも優先して出します。${key ? `<div class="keypoint">${key}</div>` : ''}</div>`;
  return '';
}

// 類題を今の問題の次に差し込む
async function addSimilar(pid, btn) {
  const sim = similarTo(cur(), pid, session.steps.map(st => st.pid));
  if (!sim) { btn.disabled = true; btn.textContent = '類題が見つかりません'; return; }
  btn.disabled = true; btn.textContent = '読み込んでいます…';
  try { await ensureBodies([sim.id]); } catch (err) { btn.disabled = false; btn.textContent = '類題を1問追加'; toast('類題を読み込めませんでした'); return; }
  const e0 = entryById.get(pid) || {};
  const sharedC = (sim.c || []).find(c => (e0.c || []).includes(c));
  const cName = sharedC && knowledgeCache && knowledgeCache.concept[sharedC] ? knowledgeCache.concept[sharedC].name : '';
  session.steps.splice(session.i + 1, 0, { kind: 'problem', pid: sim.id, why: cName ? `類題（概念「${cName}」が共通）` : '類題（同じ単元・共通のタグ）' });
  saveSession();
  btn.textContent = `類題を追加しました（${LEVELS[sim.lv]}）`;
  const nx = $('#next'); if (nx) nx.textContent = '次へ（類題）';
}

function renderSummary() {
  const r = session.results;
  const solo = r.filter(x => x.grade >= 3).length;
  const withHint = r.filter(x => x.grade === 2).length;
  const missed = r.filter(x => x.grade === 1).length;
  const next = nextReviewTime(cur());
  const today = dayKey();
  const doneN = state.log.filter(l => dayKey(l.t) === today).length, goal = state.practice.size;
  const first = state.log.length === r.length;
  view.innerHTML = `
    <div class="fade-in">
      <div class="kicker">おつかれさま</div>
      <h1>${r.length}問 解きました</h1>
      <div class="stat-row">
        <div class="stat"><b>${solo}</b><span>自力で完答</span></div>
        <div class="stat"><b>${withHint}</b><span>一部・ヒントあり</span></div>
        <div class="stat"><b>${missed}</b><span>解けず</span></div>
      </div>
      <div class="panel">
        <p style="margin:0">解けなかった問題は近いうちに、解けた問題は間をあけて復習に出します。${next ? `次の復習は <strong>${relTime(next)}</strong>。` : ''}</p>
        <p class="muted" style="margin:8px 0 0">難しく感じた日の方が、あとで解ける力は伸びています。</p>
      </div>
      ${first ? `<div class="panel"><p style="margin:0"><b>記録の使われ方</b></p><p class="small" style="margin:6px 0 0;line-height:1.8">いま解いた結果から、問題ごとに次に解き直す時期を決めました。明日からの「今日の演習」は、解き直しの時期が来た問題と、苦手な単元・まだ解いていない問題を組み合わせて出します。様子は<a href="#map">定着度</a>で見られます。</p></div>` : ''}
      <p class="sub" style="margin:14px 2px 0">今日 ${doneN} / ${goal}問${doneN >= goal ? '　今日の目標を達成しました。' : `　あと ${goal - doneN}問で今日の目標です。`}</p>
      <div class="btn-row">
        <button class="btn${doneN < goal ? ' primary' : ''}" id="more">${session.cfg && session.cfg.today ? (doneN < goal ? '続けて今日の演習' : 'もう一度今日の演習') : '同じ条件でもう一度'}</button>
        <button class="btn${doneN >= goal ? ' primary' : ''}" id="home">ホームへ</button>
      </div>
    </div>`;
  math(view);
  play('finish');
  setTimeout(() => mascotSay(mascotMessage('summary', { solo, missed, n: r.length }), { sound: false }), 600);
  $('#home').addEventListener('click', () => { session = null; route(); });
  $('#more').addEventListener('click', () => {
    const cfg = session.cfg || { size: 8 };
    if (cfg.collection) { openCollection(cfg.collection); return; }
    if (cfg.ids) { openIds(cfg.ids); return; }
    const steps = cfg.today ? todayPlan({ levels: cfg.levels, size: cfg.size }, weakestField()).steps : cfg.review ? pickReview(cur(), cfg) : pickPractice(cur(), cfg);
    if (!steps.length) { toast('今は出題できる問題がありません'); return; }
    startSession(steps, cfg);
  });
}

function shuffle(a) {
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}

// ---------- シミュレーション ----------
// 解説ブロック（v0.7.2）：simulation ブロックの場所にシミュレーションのボタン、「式Ａ」の参照を押すとその式へ
function mountExplainBlocks(root, b) {
  $$('.sol .psim', root).forEach(el => {
    if (!b.sim) return;
    let preset = {};
    try { preset = el.dataset.preset ? JSON.parse(el.dataset.preset) : {}; } catch { preset = {}; }
    simButton(el, { ...b.sim, preset: { ...(b.sim.preset || {}), ...preset } }, el.dataset.cap || 'シミュレーションで確かめる');
  });
  $$('.sol .eqref', root).forEach(el => el.addEventListener('click', () => {
    const t = $(`.sol .xb-equation[data-eq="${CSS.escape(el.dataset.eq)}"]`, root);
    if (!t) return;
    t.scrollIntoView({ behavior: 'smooth', block: 'center' });
    t.classList.remove('flash'); void t.offsetWidth; t.classList.add('flash');
  }));
}

// 問題の中に「シミュレーションで確かめる」ボタンを置く（押したら、問題の条件で開く。固定されたパラメータは動かせない）
function simButton(host, simRef, label) {
  if (!host || host.querySelector('.sim-open')) return;
  const box = document.createElement('div');
  box.className = 'sim-inline';
  box.innerHTML = `<button class="btn ghost block sim-open">${ICON_SIM} ${esc(label)}</button><div class="sim-host"></div>`;
  const note = simRef.note ? `<p class="sim-note">${esc(simRef.note)}</p>` : '';   // この問題で何を確かめるか（開いてから出す）
  host.appendChild(box);
  box.querySelector('.sim-open').addEventListener('click', async (ev) => {
    ev.target.closest('button').remove();
    const K = knowledgeCache || await loadKnowledge();
    const sim = K.simulation[simRef.id];
    if (!sim) return;
    if (note) box.insertAdjacentHTML('afterbegin', note);
    const M = await import('./sim/ui/player.js');
    const pl = await M.mountPlayer(box.querySelector('.sim-host'), sim, { values: simRef.preset || {}, locked: simRef.locked || [], maxPlots: 2, compact: true });
    activeGraphs.push(pl);
    box.insertAdjacentHTML('beforeend', `<p class="muted small">条件を変えて、答えの式と同じように変化するか確かめよう。<a href="#sim=${esc(sim.id)}">このシミュレーションを大きく開く</a></p>`);
  });
}
const ICON_SIM = '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M3 19c3-10 6-14 9-14s6 4 9 14M3 19h18"/><circle cx="12" cy="5" r="2"/></svg>';

// ---------- 予測 → 実験 → 誤概念（v0.7。画面は js/views/experiment.js、記録の規則は js/predict.js） ----------
function expCtx(K) {
  return {
    get state() { return state; }, save, K, esc, math, toast,
    // 演習の途中で別の問題に移るときは確かめる（中断した演習の続きを黙って上書きしない）
    openIds: (ids) => {
      if (session && session.steps[session.i] && !confirm('解いている演習を中断して、この問題に移りますか？（解いた記録は残ります）')) return;
      openIds(ids);
    },
    stillHere: ((h) => () => location.hash === h)(location.hash),
    track: (pl) => activeGraphs.push(pl),
    problemPredicts: async () => {
      const es = ENTRIES.filter(e => e.pr);
      await ensureBodies(es.map(e => e.id));
      return es.map(e => ({ e, body: getBody(e.id) })).filter(x => x.body && x.body.predict);
    },
  };
}
// 問題の中の予測：解き始める前に，結果を予測してから実験で確かめる（問題を解くのは予測のあとでも，予測を飛ばしても良い）
//   問題の中では，実験と考え方（予測の正解）は答え合わせのあとで出す（小問の答えを先に見せない）。返す値の unlock() を答え合わせで呼ぶ
async function mountProblemPredict(host, e, b) {
  if (!host) return null;
  let K;
  try { K = knowledgeCache || await loadKnowledge(); knowledgeCache = K; } catch { host.remove(); return null; }
  if (!document.body.contains(host)) return null;
  const item = M_EXPV.itemFromProblem(e, b, esc);
  const last = M_PRED.lastPrediction(state, e.id);
  if (last && last.ok != null && Date.now() - last.t < 6 * 3600000) {   // 直前に予測した問題は，予測を開き直せるボタンだけにする
    host.innerHTML = `<button class="btn ghost block pred-reopen">${ICON_SIM} 解く前の予測をもう一度する</button>`;
    let ctl = null;
    host.querySelector('button').addEventListener('click', () => { ctl = M_EXPV.mountChoicePredict(host, item, expCtx(K), { defer: !host.dataset.revealed }); });
    return { unlock() { host.dataset.revealed = '1'; ctl && ctl.unlock(); } };
  }
  return M_EXPV.mountChoicePredict(host, item, expCtx(K), { defer: true });
}
async function renderExperimentPage(arg) {
  view.innerHTML = '<p class="muted" style="padding:40px 4px">読み込んでいます…</p>';
  let K;
  try { K = await loadKnowledge(); knowledgeCache = K; } catch (e) { view.innerHTML = `<p class="muted">${esc(e.message)}</p>`; return; }
  try { await M_EXPV.renderExperiment(view, expCtx(K), arg); }
  catch (e) { view.innerHTML = `<p class="muted">実験を読み込めませんでした（${esc(e.message)}）</p><a class="btn" href="#sim">シミュレーションへ</a>`; }
}
async function renderMiscPage() {
  view.innerHTML = '<p class="muted" style="padding:40px 4px">読み込んでいます…</p>';
  let K;
  try { K = await loadKnowledge(); knowledgeCache = K; } catch (e) { view.innerHTML = `<p class="muted">${esc(e.message)}</p>`; return; }
  try { await M_EXPV.renderMisc(view, expCtx(K)); }
  catch (e) { view.innerHTML = `<p class="muted">考え方のくせを読み込めませんでした（${esc(e.message)}）</p><a class="btn" href="#map">定着度へ</a>`; }
}

async function renderSimPage(id) {
  view.innerHTML = '<p class="muted" style="padding:40px 4px">読み込んでいます…</p>';
  let K;
  try { K = await loadKnowledge(); knowledgeCache = K; } catch (e) { view.innerHTML = `<p class="muted">${esc(e.message)}</p>`; return; }
  const fieldName = (fk) => (FIELDS.find(f => f.fieldKey === fk) || {}).subject || fk;
  const probs = (sid) => ENTRIES.filter(e => e.sim === sid);
  const sim = id && K.simulation[id] && K.simulation[id].status !== 'figure' ? K.simulation[id] : null;   // figure：解説の図だけに使う場面のモデル（一覧・プレイヤーに出さない。v0.7.3）
  if (sim) {
    const ps = probs(sim.id);
    view.innerHTML = `
      <div class="fade-in sim-page">
        <a class="back" href="#sim">‹ シミュレーション一覧</a>
        <div class="kicker">シミュレーション · ${esc(fieldName(sim.field))}</div>
        <h1>${esc(sim.name)}</h1>
        <div id="player"></div>
        <div id="simexp"></div>
        ${ps.length ? `<button class="btn primary block" id="sprob" style="margin-top:14px">この現象の問題を解く（${ps.length}問）</button>` : ''}
      </div>`;
    // v0.7：予測してから実験（登録した実験・予測つきの問題・自由実験）
    M_EXPV.simExperimentsHTML(sim, expCtx(K)).then(h => { const box = $('#simexp'); if (box) { box.innerHTML = h; math(box); } })
      .catch(err => { const box = $('#simexp'); if (box) box.innerHTML = `<p class="muted small">予測してから実験する一覧を読み込めませんでした（${esc(err.message)}）</p>`; });
    const M = await import('./sim/ui/player.js');
    const pl = await M.mountPlayer($('#player'), sim, { values: (state.simPrefs || {})[sim.id] || {}, onChange: (v) => { state.simPrefs = { ...(state.simPrefs || {}), [sim.id]: v }; save(); } });
    activeGraphs.push(pl);
    $('#sprob')?.addEventListener('click', () => openIds(ps.map(e => e.id)));
    return;
  }
  const listed = K.simulations.filter(s => s.status !== 'figure');
  const fieldKeys = [...new Set(listed.map(s => s.field))].sort((a, b) => SUBJECT_ORDER.indexOf(fieldName(a)) - SUBJECT_ORDER.indexOf(fieldName(b)));
  view.innerHTML = `
    <div class="fade-in">
      <div class="kicker">シミュレーション</div>
      <h1>現象を動かして確かめる</h1>
      <p class="sub">条件を変えると、アニメーションとグラフが同じ物理モデルから一緒に変わります。グラフをなぞると時刻も動きます。</p>
      ${fieldKeys.map(fk => `
        <h2>${esc(fieldName(fk))}</h2>
        <div class="sim-list">${listed.filter(s => s.field === fk).map(sm => `
          <a class="sim-card" href="#sim=${esc(sm.id)}">
            <div class="sim-head"><b>${esc(sm.name)}</b>${sm.status === 'ready' ? '' : '<span class="chip plain">準備中</span>'}</div>
            <div class="sim-params">${Object.values(sm.params).map(p => `<span>${esc(p.label)}</span>`).join('')}</div>
            <div class="sim-plots muted small">グラフ：${sm.plots.map(pl => Array.isArray(pl) ? `${esc(pl[1])}-${esc(pl[0])}` : esc(pl.label || `${(pl.ys || [pl.y]).join('・')}-${pl.x}`)).join('、')}${probs(sm.id).length ? `　関連する問題 ${probs(sm.id).length}問` : ''}</div>
          </a>`).join('')}</div>`).join('')}
    </div>`;
}

// ---------- 暗記カード（js/cards.js。ALCHEMIA と同じ）----------
//   #cards（デッキの一覧と今日の暗記）・#deck=ID（デッキのカード一覧）・#study=ID|all（学習）
//   v0.9.0：「概念」タブ（定義・法則の一覧）をこれに置きかえた。定義・法則のページ（#law=）はカードから開く
let cardsData = null;
let cardIdSet = null;   // 記録の点検用（暗記カードのID）
async function loadCards() {
  if (!cardsData) cardsData = fetch('data/cards.json').then(r => { if (!r.ok) throw new Error(`data/cards.json を読めません（${r.status}）`); return r.json(); })
    .then(d => { cardIdSet = new Set(d.decks.flatMap(dk => dk.cards.map(c => c.id))); return d; }).catch(err => { cardsData = null; throw err; });
  return cardsData;
}
async function renderCardsTab(tab, arg) {
  view.innerHTML = '<p class="muted" style="padding:40px 4px">カードを読み込んでいます…</p>';
  try {
    const [M, D] = await Promise.all([import('./cards.js'), loadCards()]);
    if (M.FILE_VERSION !== VERSION) showBanner(`<b>古いファイルが混ざっています（v${VERSION}）</b>js/cards.js が更新されていません。`);
    if (!state.cards) state.cards = {};
    M.renderCards(view, D, tab, arg, { esc, math, state, save, play, prefs: state.cardPrefs || (state.cardPrefs = {}) });
  } catch (e) { view.innerHTML = `<p class="muted">暗記カードを読めませんでした（${esc(e.message)}）。</p>`; }
}
// 今日の画面に、暗記カードの今日の復習の枚数を出す
async function cardsTeaser(host) {
  if (!host) return;
  try {
    const [M, D] = await Promise.all([import('./cards.js'), loadCards()]);
    if (!host.isConnected) return;
    const n = M.dueCount(D, state), total = D.decks.reduce((a, d) => a + d.cards.length, 0);
    const learned = Object.values(state.cards || {}).filter(r => r.box >= 3).length;
    host.innerHTML = `<a class="cards-teaser" href="${n ? '#study=all' : '#cards'}"><b>暗記カード</b><span>${n ? `今日の復習 ${n}枚` : `覚えた ${learned} / ${total}枚`}</span><i>›</i></a>`;
  } catch { host.remove(); }
}

// 法則の1行（法則のページの「この法則から導かれるもの」）。タップで法則のページへ
const ORIGIN = { fundamental: '出発点となる法則', empirical: '実験から得た法則', derived: '導出できる', definition: '定義' };
function lawRow(l) {
  return `<a class="law" href="#law=${esc(l.id)}"><b>${esc(l.name)}</b><span class="qhtml">${l.html}</span>
    <small class="muted"><span class="origin o-${esc(l.origin)}">${ORIGIN[l.origin] || ''}</span>${l.condHtml || esc(l.conditions)}</small></a>`;
}

// ---------- 法則のページ（式・適用条件・導出または根拠・関連する概念・シミュレーション・問題） ----------
async function renderLaw(id) {
  view.innerHTML = '<p class="muted" style="padding:40px 4px">読み込んでいます…</p>';
  let K;
  try { K = await loadKnowledge(); knowledgeCache = K; } catch (e) { view.innerHTML = `<p class="muted">${esc(e.message)}</p>`; return; }
  const l = K.law[id];
  if (!l) { location.hash = '#cards'; return; }
  const ps = ENTRIES.filter(e => (e.l || []).includes(l.id));
  const uses = K.laws.filter(x => x.id !== l.id && (x.steps || []).join(' ').includes(l.name));
  view.innerHTML = `
    <div class="fade-in law-page">
      <a class="back" id="lawback" href="#cards">‹ 暗記カード</a>
      <div class="kicker">法則 · <span class="origin o-${esc(l.origin)}">${ORIGIN[l.origin] || ''}</span></div>
      <h1>${esc(l.name)}</h1>
      <div class="law-formula qhtml">\\[${l.tex}\\]</div>
      <div class="panel law-cond"><b>成り立つ条件</b><div class="qhtml">${l.condHtml || esc(l.conditions)}</div></div>
      ${l.basisHtml ? `<h2>${l.origin === 'derived' ? 'もとになる事実' : 'この法則の根拠'}</h2><div class="panel qhtml">${l.basisHtml}</div>` : ''}
      ${l.steps ? `<h2>導出</h2>
        <p class="sub">1段ずつ開いて、次の段を自分で考えてから確かめよう。</p>
        <ol class="derivation">${l.steps.map((st, i) => `<li class="${i === 0 ? 'open' : ''}"><div class="qhtml">${st}</div></li>`).join('')}</ol>
        <div class="btn-row"><button class="btn" id="dnext">次の段を見る</button><button class="btn ghost" id="dall">すべて表示</button></div>` : ''}
      ${(l.simulations || []).length ? `<h2>シミュレーションで確かめる</h2><div class="methods">${l.simulations.map(sid => K.simulation[sid]).filter(Boolean).map(sm => `<a class="chip plain" href="#sim=${esc(sm.id)}">${esc(sm.name)}</a>`).join('')}</div>` : ''}
      ${uses.length ? `<h2>この法則から導かれるもの</h2><div class="laws">${uses.map(lawRow).join('')}</div>` : ''}
      ${ps.length ? `<button class="btn primary block" id="lprob" style="margin-top:18px">この法則を使う問題を解く（${ps.length}問）</button>` : ''}
    </div>`;
  math(view);
  const items = $$('.derivation li');
  const reveal = () => { const n = items.find(li => !li.classList.contains('open')); if (n) n.classList.add('open'); if (!items.some(li => !li.classList.contains('open'))) { $('#dnext')?.remove(); $('#dall')?.remove(); } };
  $('#dnext')?.addEventListener('click', reveal);
  $('#dall')?.addEventListener('click', () => { items.forEach(li => li.classList.add('open')); $('#dnext')?.remove(); $('#dall')?.remove(); });
  if (items.length === 1) { $('#dnext')?.remove(); $('#dall')?.remove(); }
  $('#lprob')?.addEventListener('click', () => openIds(ps.map(e => e.id)));
  // もどり先：この定義・法則が入っている暗記カードのデッキ
  loadCards().then(D => { const dk = D.decks.find(d => d.cards.some(c => c.link === `#law=${l.id}`)); const a = $('#lawback'); if (dk && a) { a.href = `#deck=${dk.id}`; a.textContent = '‹ 定義・法則'; } }).catch(() => {});
}


// ---------- 定着度 ----------
function fieldStats(keys) {
  const set = new Set(keys);
  const list = ENTRIES.filter(e => set.has(e.f));
  const logs = cur().log.filter(l => { const e = entryById.get(l.p); return e && set.has(e.f); });
  // 各問題の最新の結果
  const last = new Map();
  for (const l of logs) last.set(l.p, l);
  const latest = [...last.values()];
  return {
    total: list.length,
    solved: list.filter(e => cur().problems[e.id]).length,
    full: latest.filter(l => l.g >= 3).length,
    tried: latest.length,
    due: dueEntries(cur(), { fields: keys }).length,
  };
}

// 得意度：各問題の最新の結果（完答 1・一部やヒント 0.5・解けず 0）を難易度で重みづけした平均。
// 少ない回数で極端にならないよう 0.5 に2問分寄せる。5問未満は「データ不足」、10問未満は「暫定」（Lemma v0.16 と同じ）。
function strength(keys) {
  const set = new Set(keys);
  const last = new Map();
  for (const l of cur().log) { const e = entryById.get(l.p); if (e && set.has(e.f)) last.set(l.p, { l, e }); }
  let sw = 0, ss = 0;
  for (const { l, e } of last.values()) {
    const w = 1 + 0.25 * e.lv;
    const sc = l.g >= 3 ? 1 : l.g === 2 ? 0.5 : 0;
    sw += w; ss += w * sc;
  }
  const n = last.size;
  return { n, score: n >= MIN_JUDGE ? (ss + 1) / (sw + 2) : null };
}
const MIN_JUDGE = 5;
// いちばん苦手な単元（得意度 0.5 未満で、5問以上の結果があるもの）
function weakestField() {
  let w = null;
  for (const f of FIELDS) {
    const st = strength([f.key]);
    if (st.score != null && st.score < 0.5 && (!w || st.score < w.score)) w = { f, ...st };
  }
  return w;
}
const SUBJ_SHORT = { '分野横断': '融合' };
// 得意度 → タイルの色（苦手＝赤系、得意＝緑系、データ不足＝無地）
function strengthStyle(sc) {
  if (sc == null) return '';
  const t = Math.round(Math.min(1, Math.abs(sc - 0.5) * 2) * 55 + 8);
  return `background:color-mix(in srgb, var(${sc >= 0.5 ? '--good' : '--bad'}) ${t}%, var(--card));`;
}
// 分野のレーダー図（SVG）：外側ほど得意。データ不足の分野は中心に点線
function radarSVG(items) {
  const N = items.length, R = 104, cx = 150, cy = 136;
  const pt = (i, r) => { const a = -Math.PI / 2 + i * 2 * Math.PI / N; return [cx + r * Math.cos(a), cy + r * Math.sin(a)]; };
  const ring = (f) => items.map((_, i) => pt(i, R * f).map(v => v.toFixed(1)).join(',')).join(' ');
  const val = items.map((it, i) => pt(i, R * (it.score ?? 0)).map(v => v.toFixed(1)).join(',')).join(' ');
  const has = items.some(it => it.score != null);
  return `<svg class="radar" viewBox="0 0 300 278" role="img" aria-label="分野ごとの得意度">
    ${[0.25, 0.5, 0.75, 1].map(f => `<polygon points="${ring(f)}" class="rg${f === 0.5 ? ' mid' : ''}"/>`).join('')}
    ${items.map((_, i) => { const [x, y] = pt(i, R); return `<line x1="${cx}" y1="${cy}" x2="${x.toFixed(1)}" y2="${y.toFixed(1)}" class="rg"/>`; }).join('')}
    ${has ? `<polygon points="${val}" class="rv"/>` : ''}
    ${items.map((it, i) => it.score == null ? '' : (() => { const [x, y] = pt(i, R * it.score); return `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="3.5" class="rp"/>`; })()).join('')}
    ${items.map((it, i) => { const [x, y] = pt(i, R + 20); return `<text x="${x.toFixed(1)}" y="${(y + 4).toFixed(1)}" text-anchor="middle" class="rl${it.score == null ? ' none' : ''}">${esc(it.label)}<tspan class="rs" x="${x.toFixed(1)}" dy="13">${it.score == null ? '—' : Math.round(it.score * 100)}</tspan></text>`; }).join('')}
    <text x="${cx + 4}" y="${cy - R * 0.5 + 3}" class="rt">50</text>
  </svg>`;
}
function strengthHTML() {
  const subs = subjectsWithFields();
  const fs = FIELDS.map(f => ({ f, ...strength([f.key]) }));
  const judged = fs.filter(x => x.score != null).sort((a, b) => b.score - a.score);
  const good = judged.filter(x => x.score >= 0.6).slice(0, 3);
  const weak = judged.filter(x => x.score < 0.5).slice(-3).reverse();
  const radar = radarSVG(subs.map(s => ({ label: s.name, ...strength(s.fields.map(f => f.key)) })));
  const name = (x) => `${esc(SUBJ_SHORT[x.f.subject] || x.f.subject)}・${esc(x.f.name)}`;
  return `
    <h2>得意・苦手</h2>
    <div class="panel strength">
      ${judged.length ? '' : `<p class="muted" style="margin:0 0 8px">1つの単元で${MIN_JUDGE}問以上解くと、その単元の得意・苦手が出ます（10問までは暫定）。</p>`}
      ${radar}
      <div class="sw-cols">
        <div><b class="sw-good">得意</b>${good.length ? good.map(x => `<span>${name(x)} <em>${Math.round(x.score * 100)}</em>${x.n < 10 ? '<small>暫定</small>' : ''}</span>`).join('') : '<span class="muted">まだありません</span>'}</div>
        <div><b class="sw-weak">苦手</b>${weak.length ? weak.map(x => `<span>${name(x)} <em>${Math.round(x.score * 100)}</em>${x.n < 10 ? '<small>暫定</small>' : ''}</span>`).join('') : '<span class="muted">まだありません</span>'}</div>
      </div>
      <div class="tiles">${subs.map(s => `<div class="tile-row"><span class="tile-sub">${esc(SUBJ_SHORT[s.name] || s.name)}</span><div class="tile-grid">${s.fields.map(f => {
        const x = fs.find(y => y.f.key === f.key);
        return `<button class="tile" data-f="${esc(f.key)}" style="${strengthStyle(x.score)}"><span>${esc(f.name)}</span><b>${x.score == null ? (x.n ? `${x.n}問` : '—') : Math.round(x.score * 100) + (x.n < 10 ? '?' : '')}</b></button>`;
      }).join('')}</div></div>`).join('')}</div>
      <p class="muted legend"><i class="lg-weak"></i>苦手<i class="lg-mid"></i>ふつう<i class="lg-good"></i>得意　数字は得意度（0〜100）。最後に解いた結果を難しい問題ほど重く数えます。「?」は10問未満の暫定値。タップでその単元を演習。</p>
      ${trendHTML()}
    </div>`;
}
// 最近の伸び：直近14日とそれ以前の完答率。どちらも10回以上あるときだけ比べる
function trendHTML(now = Date.now()) {
  const cut = now - 14 * 86400000;
  const rate = (ls) => ls.filter(l => l.g >= 3).length / ls.length;
  const recent = cur().log.filter(l => l.t >= cut), before = cur().log.filter(l => l.t < cut);
  if (recent.length < 10 || before.length < 10) return `<p class="muted trend">最近の伸びは、直近2週間とそれ以前にそれぞれ10回以上の解答がたまると表示します。</p>`;
  const a = rate(recent), b = rate(before), d = Math.round((a - b) * 100);
  return `<p class="trend">完答率：直近2週間 <b>${Math.round(a * 100)}%</b>（${recent.length}回）／それ以前 ${Math.round(b * 100)}%（${before.length}回）${Math.abs(d) < 5 ? '　ほぼ同じ' : d > 0 ? `　<span class="up">+${d}</span>` : `　<span class="down">${d}</span>`}<br><span class="muted small">解く問題の難易度が変わると完答率も変わります。目安として見てください。</span></p>`;
}

// 定着度の「次にやること」：記録から当てはまる規則を上から3つまで。各規則の根拠をそのまま文にする（Lemma v0.19 から解法カードの規則を除いたもの）
let NEXT_ACTS = [];
function nextActions() {
  const acts = [];
  const n = cur().log.length;
  if (n < 10) return [{ text: `まだ判定に使える記録が少ないため（${n}回）、得意・苦手の判定は保留しています。あと${10 - n}問ほど解くと判定が始まります。`, label: '今日の演習へ', href: '#today' }];
  const now = Date.now(), cut = now - 14 * 86400000;
  const recent = cur().log.filter(l => l.t >= cut), before = cur().log.filter(l => l.t < cut);
  const rate = (ls) => ls.filter(l => l.g >= 3).length / ls.length;
  const lastOf = new Map(); for (const l of cur().log) lastOf.set(l.p, l);
  if (recent.length >= 10 && before.length >= 10 && rate(recent) - rate(before) <= -0.15) {
    const ids = [...lastOf.values()].filter(l => l.t >= cut && l.g < 3 && entryById.has(l.p)).map(l => l.p).slice(-8);
    if (ids.length) acts.push({ text: `直近2週間の完答率（${Math.round(rate(recent) * 100)}%）が、それ以前（${Math.round(rate(before) * 100)}%）より下がっています。`, label: `最近完答できなかった問題を解き直す ${ids.length}問`, steps: ids.map(pid => ({ kind: 'problem', pid, why: '最近完答できなかった問題の解き直し' })) });
  }
  const due = dueEntries(cur()).length;
  if (due > 2 * state.practice.size) acts.push({ text: `復習の時期が来た問題が ${due}問たまっています。今日の演習では新しい問題の枠を残すため、一部しか出しません。`, label: '復習だけ解く', review: true });
  const w = weakestField();
  if (w) {
    const steps = pickPractice(cur(), { fields: [w.f.key], levels: state.practice.levels.slice(), size: state.practice.size }).map(s => ({ ...s, why: `苦手な単元「${w.f.name}」を補う` }));
    if (steps.length) acts.push({ text: `単元「${w.f.name}」の得意度が ${Math.round(w.score * 100)} です（${w.n}問の結果${w.n < 10 ? '・暫定' : ''}）。法則のページで成り立つ条件と導出を確かめてから解くと、同じところでつまずきにくくなります。`, label: 'この単元を演習する', steps });
  }
  if (!acts.length) acts.push({ text: '今のところ、特に手当てが必要な点は見つかっていません。今日の演習を続けてください。', label: '今日の演習へ', href: '#today' });
  return acts.slice(0, 3);
}
function nextActionsHTML() {
  if (!NEXT_ACTS.length) return '';
  return `<div class="next-acts"><h2 style="margin-top:0">次にやること</h2>${NEXT_ACTS.map((a, i) => `<div class="next-act"><p>${esc(a.text)}</p>${a.href ? `<a class="btn small" href="${esc(a.href)}">${esc(a.label)}</a>` : `<button class="btn small primary" data-act="${i}">${esc(a.label)}</button>`}</div>`).join('')}</div>`;
}
document.addEventListener('click', (ev) => {
  const b = ev.target.closest && ev.target.closest('.next-act [data-act]');
  if (!b) return;
  const a = NEXT_ACTS[+b.dataset.act];
  if (!a) return;
  if (a.review) { const steps = pickReview(cur(), { size: state.practice.size }); if (steps.length) startSession(steps, { review: true, size: state.practice.size }); return; }
  if (a.steps && a.steps.length) startSession(a.steps, { size: a.steps.length });
});

// 予測と実験のまとめ（外れた数ではなく，予測した・確かめた・外れから学んだ数を見せる）
function predictSummaryHTML() {
  const S = M_PRED.predictionStats(state);
  const open = M_PRED.openMisconceptions(state).length;
  return `<h2>予測と実験</h2>
    <div class="stat-row">
      <div class="stat"><b>${S.n}</b><span>予測した</span></div>
      <div class="stat"><b>${S.ran}</b><span>実験で確かめた</span></div>
      <div class="stat"><b>${S.cleared}</b><span>外れから学んで確かめた</span></div>
    </div>
    <a class="card-row misc-link" href="#misc"><span><span class="nm">考え方のくせ</span><br><span class="muted">${S.found ? `見つかった ${S.found}件・確かめ直し中 ${open}件` : 'シミュレーションや問題で予測すると，外れた考え方がここに記録されます'}</span></span><span class="chip ${open ? 'st-due' : 'st-new'}">${open ? '確かめ直す' : '一覧'}</span></a>`;
}
function renderMap() {
  const withConf = cur().log.filter(l => l.c);
  NEXT_ACTS = nextActions();
  const high = withConf.filter(l => l.c === 'high');
  const low = withConf.filter(l => l.c === 'low');
  const over = high.filter(l => !l.ok).length;
  const under = low.filter(l => l.ok).length;
  const total = cur().log.length;
  const solo = cur().log.filter(l => l.g >= 3).length;
  const pct = (a, b) => b ? Math.round(a / b * 100) + '%' : '—';
  view.innerHTML = `
    <div class="fade-in">
      <div class="kicker">${FIELDS.length}単元・${ENTRIES.length}問</div>
      <h1>定着度</h1>
      <p class="sub">単元ごとの進み具合と、最後に解いたときに完答できた割合です。</p>
      ${nextActionsHTML()}
      ${predictSummaryHTML()}
      ${strengthHTML()}
      <h2>自信と結果のズレ</h2>
      <div class="calib">
        <div class="stat"><b>${pct(over, high.length)}</b><span>「確実」で完答できず（過信）</span></div>
        <div class="stat"><b>${pct(under, low.length)}</b><span>「自信なし」で完答</span></div>
      </div>
      <p class="muted" style="margin:8px 2px 0">${total ? `これまで ${total}回解答、うち自力で完答 ${solo}回。` : 'まだ記録がありません。'}過信が多いときは、解き終えたら単位と極端な場合で検算する習慣を。</p>
      ${subjectsWithFields().map(sub => `
        <h2>${esc(sub.name)}</h2>
        ${sub.fields.map(f => {
          const st = fieldStats([f.key]);
          const rate = st.tried ? st.full / st.tried : 0;
          return `<button class="card-row" data-f="${esc(f.key)}">
            <span><span class="nm">${esc(f.name)}</span><br>
              <span class="muted">解いた ${st.solved} / ${st.total}問・完答率 ${pct(st.full, st.tried)}${st.due ? `・復習待ち ${st.due}問` : ''}</span></span>
            <span class="chip ${st.due ? 'st-due' : st.tried ? 'st-learning' : 'st-new'}">${st.due ? '復習' : st.tried ? '学習中' : '未着手'}</span>
            <span class="bar"><div style="width:${Math.round(st.solved / Math.max(1, st.total) * 100)}%;background:${rate >= 0.7 ? 'var(--good)' : 'var(--accent)'}"></div></span>
          </button>`;
        }).join('')}`).join('')}
    </div>`;
  $$('.card-row, .tile').forEach(b => b.addEventListener('click', () => {
    const f = b.dataset.f;
    const rev = pickReview(cur(), { fields: [f], size: state.practice.size });
    if (rev.length) { startSession(rev, { review: true, fields: [f], size: state.practice.size }); return; }
    const cfg = { fields: [f], levels: state.practice.levels.slice(), size: state.practice.size };
    const st = pickPractice(cur(), cfg);
    if (st.length) startSession(st, cfg); else toast('この条件の問題はありません');
  }));
}

// ---------- 分野を選ぶ ----------
function renderPractice() {
  const pr = state.practice;
  // v0.4：「分野横断」（SYN-01）は「力学総合」「電磁気学総合」に分かれた。保存された選択を読み替え、ない単元は外す（v0.6 からは記録の移行でも読み替える）
  const saved = (pr.fields || []).flatMap(k => k === 'SYN-01' ? ['MSY-01', 'ESY-01'] : [k]).filter(k => fieldByKey[k]);
  let fields = new Set(saved.length ? saved : FIELDS.map(f => f.key));
  const draw = () => {
    const n = pool({ fields: [...fields], levels: pr.levels }).length;
    const bar = levelToolbar(pr, draw);
    view.innerHTML = `
      <div class="fade-in">
        <div class="kicker">演習モード</div>
        <h1>分野を選ぶ</h1>
        <p class="sub">選んだ範囲から、まだ解いていない問題・久しぶりの問題を優先して、単元を混ぜて出します。</p>
        ${bar.html}
        <div class="btn-row" style="margin-top:4px"><button class="btn ghost" id="all">すべて選択</button><button class="btn ghost" id="none">すべて解除</button></div>
        ${subjectsWithFields().map(sub => {
          const allOn = sub.fields.every(f => fields.has(f.key));
          return `<div class="subject">
            <button class="subj ${allOn ? 'on' : ''}" data-s="${esc(sub.name)}">${esc(sub.name)}</button>
            <div class="toggles">${sub.fields.map(f => `<button class="tog ${fields.has(f.key) ? 'on' : ''}" data-f="${esc(f.key)}">${esc(f.name)}<small>${pool({ fields: [f.key], levels: pr.levels }).length}</small></button>`).join('')}</div>
          </div>`;
        }).join('')}
        <button class="btn primary block" id="go" style="margin-top:20px" ${n ? '' : 'disabled'}>${n ? `始める（該当 ${n}問から ${Math.min(n, pr.size)}問）` : '該当する問題がありません'}</button>
      </div>`;
    bar.bind();
    const persist = () => { pr.fields = [...fields]; save(); draw(); };
    $$('.tog[data-f]').forEach(b => b.addEventListener('click', () => { const k = b.dataset.f; fields.has(k) ? fields.delete(k) : fields.add(k); persist(); }));
    $$('.subj').forEach(b => b.addEventListener('click', () => {
      const ks = FIELDS.filter(f => f.subject === b.dataset.s).map(f => f.key);
      const allOn = ks.every(k => fields.has(k));
      ks.forEach(k => allOn ? fields.delete(k) : fields.add(k));
      persist();
    }));
    $('#all').addEventListener('click', () => { fields = new Set(FIELDS.map(f => f.key)); persist(); });
    $('#none').addEventListener('click', () => { fields = new Set(); persist(); });
    $('#go').addEventListener('click', () => {
      const cfg = { fields: [...fields], levels: pr.levels.slice(), size: pr.size };
      const st = pickPractice(cur(), cfg);
      if (st.length) startSession(st, cfg);
    });
  };
  draw();
}

// ---------- 設定 ----------
// 問題管理表の「弟テスト記録」シートと同じ列で書き出す
function testLogCSV(since = 0) {
  const head = ['日付', '問題ID', '科目', '分野', '難易度', '正誤', '所要時間(分)', '手応え(1-5)', 'どこで詰まったか', '感想・改善点', '問題の版'];
  const q = (v) => { const t = v == null ? '' : String(v); return /[",\n]/.test(t) ? `"${t.replace(/"/g, '""')}"` : t; };
  const mark = (l) => l.sg ? { full: '○', part: '△', none: '×' }[l.sg] : (l.g >= 3 ? '○' : l.g === 2 ? '△' : '×');
  const rows = state.log.filter(l => l.t > since).map(l => {
    const e = entryById.get(l.p), f = e && fieldByKey[e.f];
    const d = new Date(l.t);
    const date = `${d.getFullYear()}/${d.getMonth() + 1}/${d.getDate()}`;
    const disp = l.disp && l.disp.length ? `判定に異議：${l.disp.join(' / ')}` : '';
    const comment = [l.sg === 'full' ? (l.note || '') : '', disp].filter(Boolean).join('　');
    return [date, l.p, f ? f.subject : '', f ? f.name : '', e ? e.lv : '', mark(l), l.min || '', l.feel || '', l.sg === 'full' ? '' : (l.note || ''), comment, e && !isCurrentLog(l, e) ? '旧版（改題前）' : ''].map(q).join(',');
  });
  return '﻿' + [head.join(','), ...rows].join('\r\n');
}
function download(name, text, type) {
  const blob = new Blob([text], { type });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob); a.download = name; a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}

// 記録の点検に使う ID の一覧（今の問題データ）
function idContext() {
  return { problemIds: new Set(ENTRIES.map(e => e.id)), ...(cardIdSet ? { cardIds: cardIdSet } : {}) };
}
function backupFile() {
  download(`butsuriba-${dayKey()}.json`, JSON.stringify(makeBackup(state, VERSION), null, 1), 'application/json');
}
const REASON_LABEL = (r) => esc(r || '');
// 読み込み・控えへの復帰の共通部分：今の記録の控えを残す → 新しい記録を保存 → 点検。失敗したら元のまま
async function applyRestore(incoming, mode, reason) {
  const before = counts(state);
  const next = restoreState(state, incoming, mode);
  const rep = audit(next, idContext());
  if (rep.errors.length) { toast('読み込んだ結果に正しくない値があるため、取りやめました（今の記録はそのままです）'); return false; }
  const r = store.replace(state, next, reason);
  if (!r.ok) { toast(`${SAVE_MSG[r.reason] || SAVE_MSG.write}（読み込みは取りやめました。今の記録はそのままです）`); return false; }
  if (!r.snapshotted) backupFile();   // 端末に控えを残せなかったときは、置き換える前の記録をファイルで残す（この時点では保存前の state）
  state = r.state; lwwSig = null; session = null;
  const after = counts(state);
  const warn = rep.warnings.reduce((a, w) => a + w.count, 0);
  await choose({ title: '読み込みました',
    body: `解答の記録 ${before.log} → ${after.log}件、復習状態 ${before.pstat} → ${after.pstat}問、暗記カード ${before.cards} → ${after.cards}枚、ブックマーク ${before.bookmarks} → ${after.bookmarks}件、予測の記録 ${before.predictions} → ${after.predictions}件。${warn ? `注意 ${warn}件（今のデータに無い問題IDの記録など。記録は残してあります）。` : '点検で問題はありませんでした。'}${r.snapshotted ? '読み込む前の記録は、設定の「自動の控え」から戻せます。' : '読み込む前の記録はファイルに書き出しました。'}`,
    options: [{ key: 'ok', label: 'OK', cls: 'primary' }] });
  route();
  if (sync && sync.loggedIn()) sync.syncNow();
  return true;
}

// 設定の「学習記録のバックアップ」：点検の結果・自動の控え・読めなかった記録
function integrityHTML() {
  const rep = audit(state, idContext());
  const nw = rep.warnings.reduce((a, w) => a + w.count, 0), ne = rep.errors.reduce((a, w) => a + w.count, 0);
  const items = [...rep.errors.map(x => ['bad', x]), ...rep.warnings.map(x => ['', x])];
  const snaps = store.snapshots(), broken = store.brokenKeys(), use = store.usage();
  const kb = (n) => `${Math.round(n / 1024).toLocaleString('ja-JP')}KB`;
  return `<details class="integrity" style="margin-top:10px"><summary class="muted small">記録の点検：${ne ? `<b style="color:var(--bad)">正しくない値 ${ne}件</b>` : '正しくない値はありません'}${nw ? `・注意 ${nw}件` : ''}（解答の記録 ${rep.stats.log ?? 0}件）</summary>
      ${items.length ? `<ul class="small" style="margin:6px 0;padding-left:1.1em">${items.map(([c, x]) => `<li${c ? ' style="color:var(--bad)"' : ''}>${esc(x.msg)}：${x.count}件（${esc(x.ids.slice(0, 5).join(', '))}${x.count > 5 ? ' ほか' : ''}）</li>`).join('')}</ul>
        <p class="muted small" style="margin:0">記録は自動では直しません（消える記録が出ないように）。今のデータに無い問題の記録は、そのまま残してあります。</p>` : ''}
      <p class="muted small" style="margin:4px 0 0">この端末に保存している量：記録 ${kb(use.main)}・控え ${kb(use.snaps)}${use.broken ? `・退避 ${kb(use.broken)}` : ''}（多くのブラウザの上限は約5MB）</p>
    </details>
    ${snaps.length || broken.length ? `<div class="small" style="margin-top:10px"><b>自動の控え</b>（この端末の中だけ。移行・読み込み・消去の前に残します）
      <ul style="margin:6px 0;padding-left:1.1em">${snaps.map((sn, i) => `<li>${new Date(sn.at).toLocaleString('ja-JP')}：${esc(sn.reason || '')}（解答 ${sn.n}件） <button class="btn ghost snap-back" data-i="${i}" style="padding:2px 10px">戻す</button></li>`).join('')}
      ${broken.map(k => `<li>読めなかった記録（${new Date(+k.slice(BROKEN_PREFIX.length)).toLocaleString('ja-JP')}） <button class="btn ghost broken-dl" data-k="${esc(k)}" style="padding:2px 10px">書き出す</button></li>`).join('')}</ul>
      <button class="btn ghost" id="snap-clear" style="padding:2px 10px">控えを消す</button></div>` : ''}`;
}

function renderSettings() {
  const since = state.csvExportedAt || 0;
  const newCount = state.log.filter(l => l.t > since).length;
  view.innerHTML = `
    <div class="fade-in">
      <div class="kicker">v${VERSION}</div>
      <h1>設定</h1>
      ${sync ? '<h2>アカウントと同期</h2><div class="panel" id="acct"></div>' : ''}
      <h2>解答の形式</h2>
      <div class="panel">
        <div class="setting"><span>答え方</span>
          <div class="segment amode" id="amode">${ANSWER_MODES.map(([k, v]) => `<button data-m="${k}" class="${answerMode() === k ? 'on' : ''}">${v}</button>`).join('')}</div></div>
        <p class="muted" style="margin:8px 0 0">${{
          input: '<b>記述式</b>：答え（数値・単位・式）を入力して自動で採点します。記述・図示の小問と、入力用の答えがない問題は自己採点です。',
          choice: '<b>選択式</b>：選択肢から選びます（やり直しはなし）。選択肢のない欄は入力、記述・図示は自己採点です。',
          self: '<b>自己採点</b>：紙に解いてから、答えと解説を見て自分で採点します。',
        }[answerMode()]}</p>
      </div>
      <h2>表示と音</h2>
      <div class="panel">
        <div class="setting"><span>画面のテーマ</span>
          <div class="segment theme" id="theme">${[['auto', '自動'], ['light', 'ライト'], ['dark', 'ダーク']].map(([k, v]) => `<button data-t="${k}" class="${(state.settings.theme || 'auto') === k ? 'on' : ''}">${v}</button>`).join('')}</div></div>
        <div class="setting"><span>効果音</span><button class="switch ${state.settings.sound !== false ? 'on' : ''}" id="snd" role="switch" aria-checked="${state.settings.sound !== false}"><i></i></button></div>
        <div class="setting"><span>${MASCOT_NAME}（うさぎ）の声かけ</span><button class="switch ${state.settings.mascot !== false ? 'on' : ''}" id="brd" role="switch" aria-checked="${state.settings.mascot !== false}"><i></i></button></div>
      </div>
      <h2>テスト記録の書き出し</h2>
      <div class="panel">
        <div class="btn-row" style="margin-top:0">
          <button class="btn primary" id="csvnew" ${newCount ? '' : 'disabled'}>新しい${newCount}件</button>
          <button class="btn" id="csvall" ${state.log.length ? '' : 'disabled'}>すべて（${state.log.length}件）</button>
        </div>
        ${since ? `<p class="muted" style="margin:8px 0 0">前回の書き出し：${new Date(since).toLocaleString('ja-JP')}</p>` : ''}
      </div>
      <h2>学習記録のバックアップ</h2>
      <div class="panel">
        <p class="muted" style="margin:0 0 10px">${sync && sync.loggedIn() ? '学習記録はこの端末とアカウント（サーバー）に保存されています。手元にも残したいときは書き出してください。' : '学習記録はこの端末のブラウザ内だけに保存されます。機種変更の前に書き出してください。Safari で使っていて7日以上開かないと、記録が消えることがあります（ホーム画面に追加すると消えにくくなります）。'}</p>
        <div class="btn-row" style="margin-top:0">
          <button class="btn" id="exp">書き出す</button>
          <label class="btn" for="imp">読み込む</label>
          <input type="file" id="imp" accept="application/json" hidden>
        </div>
        ${integrityHTML()}
        <button class="btn ghost block" id="reset" style="margin-top:10px;color:var(--bad)">記録をすべて消す</button>
      </div>
      <h2>設計の根拠</h2>
      <div class="panel">
        <ul class="refs" style="margin:0;padding-left:1.1em">
          <li><strong>想起練習・分散学習</strong>：学習法10種の比較で最も評価が高い2つ。<a href="https://www.psychologicalscience.org/news/releases/which-study-strategies-make-the-grade.html" target="_blank" rel="noopener">Dunlosky ほか 2013</a></li>
          <li><strong>交互練習</strong>：中学1年787人の無作為化試験で、1か月後のテストが 61% 対 38%。<a href="https://www.structural-learning.com/research-briefings/mix-it-up" target="_blank" rel="noopener">Rohrer ほか 2020</a></li>
          <li><strong>答えを出さないヒント</strong>：制限なしのAIで練習した生徒は、AIなしの試験で成績が下がった。<a href="https://papers.ssrn.com/abstract=4895486" target="_blank" rel="noopener">Bastani ほか 2025</a></li>
        </ul>
        <p class="muted" style="margin:10px 0 0">復習間隔は FSRS の考え方を簡略化したモデルで推定しています。入試発展・物理探究レベルでの効果は未検証です。</p>
        <p class="muted small" style="margin:8px 0 0"><a href="privacy.html">プライバシーポリシー</a>・<a href="terms.html">利用規約</a></p>
      </div>
    </div>`;
  drawAccount();
  $$('#amode button').forEach(b => b.addEventListener('click', () => {
    state.settings.answer = b.dataset.m; save(); play('tap'); renderSettings();
  }));
  $$('#theme button').forEach(b => b.addEventListener('click', () => {
    state.settings.theme = b.dataset.t; save(); applyTheme(b.dataset.t); renderSettings();
  }));
  $('#snd').addEventListener('click', () => {
    state.settings.sound = state.settings.sound === false; save(); setSound(state.settings.sound); if (state.settings.sound) play('correct'); renderSettings();
  });
  $('#brd').addEventListener('click', () => {
    state.settings.mascot = state.settings.mascot === false; save();
    if (state.settings.mascot) { mountMascot(); mascotSay('よろしくね。'); } else $('#mascot')?.remove();
    renderSettings();
  });
  const csv = (from) => {
    download(`butsuriba-記録-${dayKey()}.csv`, testLogCSV(from), 'text/csv');
    state.csvExportedAt = Date.now(); save(); renderSettings();
  };
  $('#csvnew').addEventListener('click', () => csv(since));
  $('#csvall').addEventListener('click', () => csv(0));
  $('#exp').addEventListener('click', backupFile);
  $('#imp').addEventListener('change', async (e) => {
    const f = e.target.files[0]; e.target.value = ''; if (!f) return;
    let data;
    try {
      if (f.size > 50e6) throw new Error('大きすぎるファイルです');
      let obj;
      try { obj = JSON.parse(await f.text()); } catch { throw new Error('ファイルが壊れていて読めません（JSON ではありません）'); }
      data = readBackup(obj, idContext());
    } catch (err) { toast(err && err.message ? err.message : '読み込めないファイルです'); return; }
    const k = hasRecords(state) ? await choose({ title: 'バックアップを読み込む',
      body: `ファイルには解答の記録が ${data.state.log.length}件あります${data.meta.createdAt ? `（${new Date(data.meta.createdAt).toLocaleString('ja-JP')} に書き出し）` : ''}。今の記録（${state.log.length}件）をどうしますか？`,
      options: [{ key: 'merge', label: '今の記録と合わせる', cls: 'primary' }, { key: 'replace', label: '今の記録を、ファイルの記録に置き換える' }] }) : 'replace';
    if (!k) return;
    await applyRestore(data.state, k, k === 'merge' ? 'バックアップと合わせる前' : 'バックアップで置き換える前');
  });
  $$('.snap-back').forEach(b => b.addEventListener('click', async () => {
    const sn = store.snapshots()[+b.dataset.i];
    if (!sn) return;
    let data;
    try { data = readBackup(JSON.parse(sn.raw), idContext()); } catch (err) { toast(`この控えは読めません：${err.message}`); return; }
    const k = await choose({ title: '控えの時点に戻す', body: `${new Date(sn.at).toLocaleString('ja-JP')}（${REASON_LABEL(sn.reason)}）の記録 ${data.state.log.length}件に戻します。今の記録（${state.log.length}件）は新しい控えとして残します。`,
      options: [{ key: 'replace', label: 'この時点に戻す', cls: 'primary' }, { key: 'merge', label: '今の記録と合わせる' }] });
    if (!k) return;
    await applyRestore(data.state, k, '控えに戻す前');
  }));
  $('#snap-clear')?.addEventListener('click', async () => {
    const k = await choose({ title: '自動の控えを消す', body: 'この端末に残している控え（と、読めなかった記録の退避）を消します。学習記録の本体は消えません。',
      options: [{ key: 'y', label: '消す', cls: 'danger' }] });
    if (!k) return;
    const r = store.clearSnapshots();
    if (!r.ok) toast(`${r.failed.length}件の控えを消せませんでした（学習記録の本体は変わっていません）`);
    renderSettings();
  });
  $$('.broken-dl').forEach(b => b.addEventListener('click', () => {
    const v = store.get(b.dataset.k);
    if (v) download(`butsuriba-読めなかった記録-${b.dataset.k.slice(BROKEN_PREFIX.length)}.json`, v, 'application/json');
  }));
  $('#reset').addEventListener('click', async () => {
    const logged = sync && sync.loggedIn();
    const k = await choose({ title: '記録をすべて消す',
      body: (logged ? '解答の記録・復習の予定・暗記カードの記録・ブックマーク・メモ・予測と誤概念の記録を消します（設定は残ります）。' : '学習記録をすべて消します（設定は残ります）。')
        + '消す前の記録は、この端末に控えとして残ります（設定の「自動の控え」から戻せます。控えも消すには「控えを消す」）。',
      options: logged
        ? [{ key: 'all', label: 'この端末とアカウントの記録を消す', cls: 'danger' }, { key: 'device', label: 'ログアウトして、この端末の記録だけ消す' }]
        : [{ key: 'all', label: '消す', cls: 'danger' }] });
    if (!k) return;
    const keep = keepSettings(state);
    if (k === 'device') {
      // この端末の分だけ消す：先にサーバーへ送れたことを確かめる（送れていない記録を消さない）
      if (!(await sync.syncNow())) { toast('サーバーと同期できなかったため、消していません'); return; }
      await sync.logout();
      const r = store.replace(state, { ...freshState(), ...keep }, null, { fence: true });
      if (!r.ok) { toast(`${SAVE_MSG[r.reason] || SAVE_MSG.write}（消していません）`); return; }
      state = r.state;
    } else {
      const next = { ...freshState(), ...keep, resetAt: Date.now() };   // 消した印：同期で、ほかの端末・サーバーの古い記録を持ち込まない
      const r = store.replace(state, next, '消去の前');
      if (!r.ok) { toast(`${SAVE_MSG[r.reason] || SAVE_MSG.write}（消していません）`); return; }
      if (!r.snapshotted) backupFile();
      state = r.state;
    }
    lwwSig = null; session = null; clearSavedSession(); toast('消去しました'); route();
    if (k === 'all' && logged) sync.syncNow();
  });
}

// テスト・確認用：指定した問題IDでセットを始める（例：__celestia.open(['MEC-INC-001'])）
window.__celestia = { open: (ids) => startSession(ids.map(pid => ({ kind: 'problem', pid })), { size: ids.length }) };

// ---------- 起動 ----------
applyTheme(state.settings.theme || 'auto');
stopPageBounce();   // ホーム画面アプリ（iPhone）で、ページの端を引っぱったときのはね返りを止める（Lemma v0.70.10 から）
setSound(state.settings.sound !== false);
window.matchMedia('(prefers-color-scheme: dark)').addEventListener?.('change', () => applyTheme(state.settings.theme || 'auto'));
mountMascot();
route();
bootWarn();
loadCatalog().then((meta) => {
  ready = true;
  loadKnowledge().then(k => { knowledgeCache = k; }).catch(() => {});
  route();
  initSync();
  if (meta.ok) dataWarn();
  if (!meta.ok) showBanner(`<b>問題データを読み込めませんでした</b>${esc(meta.error || '')}。リポジトリに data フォルダがアップロードされているか確認してください。`);
});
// アップロード漏れの検出：各ファイルの版が app.js と一致するか
function staleFiles() {
  const cssV = getComputedStyle(document.documentElement).getPropertyValue('--celestia-version').replace(/['"\s]/g, '');
  const list = { 'js/answer.js': M_ANS.FILE_VERSION, 'js/ui.js': M_UI.FILE_VERSION, 'js/store.js': M_STORE.FILE_VERSION, 'js/catalog.js': M_CAT.FILE_VERSION, 'js/scheduler.js': M_SCHED.FILE_VERSION, 'js/parser.js': M_PARSER.FILE_VERSION, 'js/problem/figures.js': M_FIG.FILE_VERSION, 'js/predict.js': M_PRED.FILE_VERSION, 'js/views/experiment.js': M_EXPV.FILE_VERSION, 'js/sim/experiment.js': M_EXP.FILE_VERSION, 'js/grading.js': M_GRADE.FILE_VERSION, 'js/units.js': M_UNITS.FILE_VERSION, 'css/style.css': cssV };
  return Object.entries(list).filter(([, v]) => v !== VERSION).map(([k]) => k);
}
// 起動時の記録の読み込みで起きたこと（読めない・一部壊れていた・新しい版の記録）
function bootWarn() {
  const where = '設定の「学習記録のバックアップ」から書き出せます。';
  const msg = {
    broken: boot.quarantined ? `<b>保存されていた記録を読めませんでした</b>元の記録は消さずに退避してあります（${where}）。` : '<b>保存されていた記録を読めませんでした</b>元の記録を退避できなかったため、この端末への保存を止めています。新しく解いた記録は、この画面を閉じると残りません。',
    salvaged: `<b>記録の一部が壊れていました</b>壊れていた部分（${esc(boot.issues.map(i => i.key || i.code).join('・'))}）だけを初期値に戻し、ほかの記録はそのまま使います。元の記録は退避してあります（${where}）。`,
    newer: '<b>新しい版のぶつりばで保存された記録です</b>この版のアプリは古いため、記録を守るよう<b>保存も同期もしません</b>（解いた結果は残りません）。ページを再読み込みしてアプリを更新してください。',
    migrate_failed: `<b>記録を新しい形に移せませんでした</b>元の記録を守るため、この端末への保存を止めています（解いた結果は残りません）。アプリを更新してから再読み込みすると、もう一度移します。元の記録は退避もしてあります（${where}）。`,
    unavailable: '<b>この端末に保存した記録を読めませんでした</b>記録を上書きしないよう、保存を止めています。しばらくしてから再読み込みしてください（保存できるようになれば、保存されている記録と合わせてから保存します）。',
  }[boot.status] || (noStorage ? '<b>この環境では記録を保存できません</b>プライベートモードなどで、ブラウザの保存領域が使えません。解いた結果は画面を閉じると残りません。' : '');
  if (msg) showBanner(msg);
}
// 同じ端末の別のタブが記録を保存した：この画面の記録と合わせる（解いている途中なら、画面は描き直さない）
window.addEventListener('storage', (e) => {
  if (e.key !== KEY || e.storageArea !== LS) return;
  save();
  if (!session && !document.activeElement?.matches('input, textarea')) route();
});
function showBanner(html) {
  let b = $('.banner');
  if (!b) { b = document.createElement('div'); b.className = 'banner'; document.body.prepend(b); }
  b.innerHTML = html;
}
// 問題データの版の食い違い（一部の data/ ファイルだけ古い、形式が新しすぎる）
function dataWarn() {
  const files = M_CAT.staleDataFiles ? M_CAT.staleDataFiles() : [];
  const msgs = [...(META.warnings || [])];
  if (files.length) msgs.push(`${files.map(esc).join('、')} が data/index.json と違う版です。data フォルダをすべて上書きアップロードしてください。`);
  if (msgs.length) showBanner(`<b>問題データの版が揃っていません</b>${msgs.join('<br>')}`);
}
setTimeout(() => {
  const stale = staleFiles();
  if (stale.length) showBanner(`<b>古いファイルが混ざっています（v${VERSION}）</b>${stale.map(esc).join('、')} が更新されていません。リポジトリにzipの中身をすべて上書きアップロードしてください。`);
}, 400);
// 予期しないエラーを画面に出す（報告用）
window.addEventListener('error', (e) => showBanner(`<b>エラー</b>${esc(e.message || '')} <small>${esc((e.filename || '').split('/').pop())}:${e.lineno || ''}</small>`));
window.addEventListener('unhandledrejection', (e) => showBanner(`<b>エラー</b>${esc(String(e.reason && e.reason.message || e.reason))}`));

if ('serviceWorker' in navigator && (location.protocol === 'https:' || location.hostname === 'localhost') && !/claude|claudeusercontent/.test(location.hostname)) {
  navigator.serviceWorker.register('./sw.js', { updateViaCache: 'none' }).then(r => r.update()).catch(() => {});
}
