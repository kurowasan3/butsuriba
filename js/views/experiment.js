// 予測 → 実験 → 比較 → 誤概念の記録 → 確かめ直し の画面（v0.7）
//   app.js から分けた画面のモジュール。記録の規則は js/predict.js、実験の計算は js/sim/experiment.js。
//   ctx（app.js が渡す）= { state, save, K, esc, math, toast, openIds, problemPredicts(): Promise<[{ e, body }]> }
//
// 1つの予測は「選択式の予測」（問題の predict・content/experiments.json）か「自由実験」（シミュレーションの条件と測る量を自分で選ぶ）。
// 流れ：予測を選ぶ → 理由（任意）→ 確定（ここまで結果は出さない）→ 実験（2つの条件で測る）→ 比較と説明 → 誤概念の記録 → 次の一歩
import {
  recordPrediction, updatePrediction, gradeChoice, detectMisconception, recheckMisconception, MISC_TYPES, REL_LABEL,
  needsBasics, prerequisites, recheckItems, dueMisconceptions, predictionStats, REASON_MAX, canRecheck,
} from '../predict.js';
import { runExperiment, judge, comparable } from '../sim/experiment.js';
import { clamp, merge } from '../sim/core/params.js';
export const FILE_VERSION = '0.10.0';

const fmt = (v) => {
  if (v == null || !Number.isFinite(v)) return '—';
  const a = Math.abs(v);
  if (a !== 0 && (a < 1e-3 || a >= 1e5)) { const [m, e] = v.toExponential(3).split('e'); return `${+m}×10<sup>${+e}</sup>`; }
  return String(+v.toPrecision(4));
};
const unitText = (u) => (!u || u === '1') ? '' : u === 'deg' ? '°' : u.replace('^2', '²').replace('^3', '³').replace('*', '·');
const relWord = { up: '増えた（大きくなった）', down: '減った（小さくなった）', same: '変わらなかった' };

// 選択式の予測を、問題の predict と登録した実験とで同じ形にそろえる
export function itemFromExperiment(x) {
  return { p: x.id, k: 'exp', title: x.title, html: x.html, choices: x.choices, answer: x.answer,
    experiment: { sim: x.sim, base: x.base, vary: x.vary, measure: x.measure }, explain: x.explain, concepts: x.concepts || [] };
}
export function itemFromProblem(e, body, esc) {
  const pr = body.predict;
  return { p: e.id, k: 'problem', title: e.th || e.id, html: esc(pr.prompt), choices: pr.choices, answer: pr.answer,
    experiment: pr.experiment && Object.keys(pr.experiment.vary || {}).length ? { base: {}, ...pr.experiment } : null,
    explain: pr.explain || {}, concepts: e.c || [] };
}

function conditionHTML(sim, ex, esc) {
  if (!sim || !ex) return '';
  const [k, vals] = Object.entries(ex.vary)[0];
  const d = sim.params[k];
  const fixed = Object.entries(sim.params).filter(([n]) => n !== k)
    .map(([n, q]) => `${esc(q.label)} ${fmt(n in (ex.base || {}) ? ex.base[n] : q.default)}${unitText(q.unit) ? ' ' + esc(unitText(q.unit)) : ''}`);
  const m = (sim.measures || {})[ex.measure] || (sim.labels || {})[ex.measure];
  return `<div class="pred-cond">
    <div><b>変える条件</b>${esc(d.label)}：${vals.map(v => `${fmt(v)}${unitText(d.unit) ? ' ' + esc(unitText(d.unit)) : ''}`).join(' → ')}</div>
    ${m ? `<div><b>測る量</b>${esc(m.label || m)}</div>` : ''}
    ${fixed.length ? `<div class="muted small"><b>そのほかの条件</b>${fixed.join('・')}</div>` : ''}
  </div>`;
}

// ---------- 選択式の予測（問題の中・実験のページ・確かめ直し） ----------
// opts: { recheck: 誤概念ID（確かめ直しとして開いたとき）, defer: true（問題の中：答え合わせまで実験と説明を出さない）, onDone(result) }
//   返す値の unlock() で、defer の実験・説明を出せるようにする（問題の答え合わせのとき app.js が呼ぶ）
export function mountChoicePredict(host, item, ctx, opts = {}) {
  const { esc, math, K } = ctx;
  const sim = item.experiment && K.simulation[item.experiment.sim];
  const measurable = comparable(sim, item.experiment);       // 2つの条件で測って比べられる。そうでなければ見るだけ
  // 確かめ直し：記録があり時期が来ているときだけ数える。時期の前は練習として記録する（同じ日に何度も答えて解消にしない）
  const miscRec = opts.recheck && (ctx.state.misc || {})[opts.recheck];
  let recheck = opts.recheck && canRecheck(ctx.state, opts.recheck) ? opts.recheck : null;
  const early = !!(opts.recheck && miscRec && !recheck);
  const detected = new Set();                                   // この画面で一度記録した誤概念（やり直しで回数を水増ししない）
  let locked = !!opts.defer;
  const st = { phase: 'predict', pick: null, reason: '', rec: null, res: null, grade: null, player: null };
  const choiceHTML = (id) => (item.choices.find(c => c.id === id) || {}).html || '';
  const draw = () => {
    if (st.phase === 'predict') {
      host.innerHTML = `<div class="pred-card">
        <div class="pred-head"><span class="chip">予測</span><b>${esc(item.title)}</b></div>
        <div class="qhtml pred-q">${item.html}</div>
        ${conditionHTML(sim, item.experiment, esc)}
        <div class="choices pred-choices">${item.choices.map(c => `<button class="choice ${st.pick === c.id ? 'on' : ''}" data-c="${esc(c.id)}"><span class="qhtml">${c.html}</span></button>`).join('')}</div>
        <label class="pred-reason"><span>そう考えた理由（任意）</span><textarea rows="2" maxlength="${REASON_MAX}" placeholder="例：周期の式に振幅が入っていないから">${esc(st.reason)}</textarea></label>
        <button class="btn primary block pred-go" ${st.pick ? '' : 'disabled'}>予測を確定する</button>
        <p class="muted small pred-note">確定するまで結果は出しません。外れた予測は、理解を直す手がかりとして記録します（減点ではありません）。</p>
      </div>`;
      math(host);
      host.querySelectorAll('.pred-choices .choice').forEach(b => b.addEventListener('click', () => { st.reason = host.querySelector('textarea').value; st.pick = b.dataset.c; draw(); }));
      host.querySelector('textarea').addEventListener('input', (ev) => { st.reason = ev.target.value; });
      host.querySelector('.pred-go').addEventListener('click', confirm);
      return;
    }
    const mine = `<div class="pred-row"><b>あなたの予測</b><span class="qhtml">${choiceHTML(st.pick)}</span>${st.reason ? `<span class="muted small">理由：${esc(st.reason)}</span>` : ''}</div>`;
    if (st.phase === 'locked') {
      host.innerHTML = `<div class="pred-card">
        <div class="pred-head"><span class="chip">予測</span><b>${esc(item.title)}</b><span class="chip plain">確定済み</span></div>
        <div class="qhtml pred-q">${item.html}</div>
        ${conditionHTML(sim, item.experiment, esc)}
        ${mine}
        ${locked ? '<button class="btn block pred-run" disabled>答え合わせのあとで確かめる</button><p class="muted small pred-note">予測を記録しました。問題を解いて答え合わせをすると，実験と考え方を見られます（答えを先に見ないように）。</p>'
          : measurable ? `<button class="btn primary block pred-run">シミュレーションで実験する</button><p class="muted small pred-note">2つの条件で実際に計算して，測った値を比べます。</p>`
          : '<button class="btn primary block pred-run">答えと考え方を見る</button>'}
      </div>`;
      math(host);
      if (!locked) host.querySelector('.pred-run').addEventListener('click', run);
      return;
    }
    // 比較
    const g = st.grade, mc = g.mc && K.misconception[g.mc];
    const res = st.res;
    const resultRows = res ? `<table class="pred-table"><thead><tr><th>${esc(sim.params[res.key].label)}</th><th>${esc((sim.measures[res.measure] || {}).label || res.measure)}</th></tr></thead><tbody>
      ${res.runs.map(r => `<tr><td>${fmt(r.values[res.key])} ${esc(unitText(sim.params[res.key].unit))}</td><td>${fmt(r.value)} ${esc(unitText((sim.measures[res.measure] || {}).unit))}</td></tr>`).join('')}</tbody></table>
      <p class="pred-rel">結果：${esc((sim.measures[res.measure] || {}).label || res.measure)}は<b>${relWord[res.relation] || '測れなかった'}</b>${res.ratio != null && res.relation !== 'same' && Math.abs(res.ratio) < 1e6 ? `（${fmt(res.ratio)} 倍）` : ''}</p>
      ${res.validity.length ? `<p class="muted small">モデルの注意：${res.validity.map(esc).join(' ')}</p>` : ''}` : '';
    const laws = (item.explain.laws || []).map(id => K.law[id]).filter(Boolean);
    host.innerHTML = `<div class="pred-card done ${g.ok ? 'is-ok' : 'is-ng'}">
      <div class="pred-head"><span class="chip">予測と実験</span><b>${esc(item.title)}</b></div>
      ${mine}
      ${resultRows ? `<div class="pred-result">${resultRows}<div class="sim-host pred-sim"></div></div>`
        : sim ? `<div class="pred-result"><p class="muted small">シミュレーションで，この条件の現象を見て確かめよう。</p><div class="sim-host pred-sim"></div></div>` : ''}
      <div class="pred-verdict">${g.ok ? '予測どおりでした' : '予測と違いました。ここが理解を深めるところです'}</div>
      <div class="pred-row"><b>正しい答え</b><span class="qhtml">${choiceHTML(item.answer)}</span></div>
      ${item.explain.html ? `<h3>なぜそうなるか</h3><div class="qhtml pred-explain">${item.explain.html}</div>` : ''}
      ${laws.length ? `<div class="methods pred-laws">${laws.map(l => `<a class="chip plain" href="#law=${esc(l.id)}">法則：${esc(l.name)}</a>`).join('')}</div>` : ''}
      ${mc ? miscCardHTML(mc, ctx, { justFound: !opts.recheck }) : ''}
      ${st.wasRecheck ? `<p class="pred-recheck">${g.ok ? '別の問いでも正しく予測できました。確かめ直しの記録に残しました。' : '今回も外れました。次は前提の概念から確かめましょう（「考え方のくせ」のページ）。'}</p>` : ''}
      ${st.wasEarly ? `<p class="muted small">確かめ直しの時期（${Math.max(1, Math.ceil((miscRec.due - Date.now()) / 86400000))}日後）の前なので，今回は練習として記録しました。時間をあけて予測し直すほど，定着を確かめられます。</p>` : ''}
      <div class="btn-row pred-next">
        ${mc || opts.recheck ? '<a class="btn" href="#misc">考え方のくせを見る</a>' : ''}
        ${mc && (mc.remedy || []).length ? `<button class="btn" data-remedy="${esc(mc.id)}">この考え方の問題を解く</button>` : ''}
        <button class="btn ghost pred-again">もう一度予測する</button>
      </div>
    </div>`;
    math(host);
    // もう一度予測する：同じ画面のやり直しは確かめ直しにも新しい検出にも数えない（予測としては記録する）
    host.querySelector('.pred-again').addEventListener('click', () => { recheck = null; st.phase = 'predict'; st.pick = null; st.reason = ''; st.res = null; st.grade = null; st.wasRecheck = false; st.wasEarly = false; draw(); });
    host.querySelector('[data-remedy]')?.addEventListener('click', () => ctx.openIds(mc.remedy));
    if (res && sim) mountMini(host.querySelector('.pred-sim'), sim, res, ctx);
    else if (sim && !res) mountMini(host.querySelector('.pred-sim'), sim, { key: null, runs: [{ values: merge(sim, item.experiment.base || {}, Object.fromEntries(Object.entries(item.experiment.vary || {}).map(([k, v]) => [k, v[v.length - 1]]))) }] }, ctx);
  };
  function confirm() {
    st.reason = host.querySelector('textarea').value.trim().slice(0, REASON_MAX);
    st.rec = recordPrediction(ctx.state, { p: item.p, k: item.k, c: st.pick, r: st.reason, ...(recheck ? { re: recheck } : {}) });
    ctx.save();
    st.phase = 'locked'; draw();
  }
  async function run() {
    const btn = host.querySelector('.pred-run'); if (btn) { btn.disabled = true; btn.textContent = '計算しています…'; }
    if (measurable) {
      try { st.res = await runExperiment(sim, item.experiment); }
      catch (err) { ctx.toast('実験を計算できませんでした：' + err.message); st.res = null; }
    }
    if (!host.isConnected) return;
    st.grade = gradeChoice(item, st.pick);
    const patch = { ok: st.grade.ok };
    if (st.res) Object.assign(patch, { ran: 1, res: { rel: st.res.relation, ratio: st.res.ratio, v: st.res.runs.map(r => r.value) } });
    if (st.grade.mc) patch.mc = st.grade.mc;
    updatePrediction(ctx.state, st.rec, patch);
    st.wasRecheck = !!recheck; st.wasEarly = early && !st.wasRecheck && !!opts.recheck;
    const detect = (id) => { if (!detected.has(id)) { detected.add(id); detectMisconception(ctx.state, id, st.rec); } };
    if (recheck) {
      const same = st.grade.mc === recheck;
      recheckMisconception(ctx.state, recheck, st.grade.ok, st.rec, Date.now(), { same });
      detected.add(recheck);
      if (st.grade.mc && !same) detect(st.grade.mc);
      recheck = null;                                           // 1つの画面で数える確かめ直しは1回だけ
    } else if (st.grade.mc && !(early && st.grade.mc === opts.recheck)) detect(st.grade.mc);
    ctx.save();
    st.phase = 'compare'; draw();
    opts.onDone && opts.onDone({ ok: st.grade.ok, mc: st.grade.mc });
  }
  draw();
  return {
    get phase() { return st.phase; },
    unlock() { if (!locked) return; locked = false; if (st.phase === 'locked') draw(); },
  };
}

// 結果の下に小さなシミュレーション（2つの条件を切り替えて見る）
async function mountMini(box, sim, res, ctx) {
  if (!box) return;
  const M = await import('../sim/ui/player.js');
  if (!box.isConnected) return;
  const pl = await M.mountPlayer(box, sim, { values: res.runs[res.runs.length - 1].values, maxPlots: 2, compact: true });
  if (!box.isConnected) { pl.destroy(); return; }               // 計算している間に画面を移った
  ctx.track && ctx.track(pl);
  if (!res.key || res.runs.length < 2) return;
  const tabs = document.createElement('div');
  tabs.className = 'segment pred-switch';
  tabs.innerHTML = res.runs.map((r, i) => `<button data-i="${i}" class="${i === res.runs.length - 1 ? 'on' : ''}">条件${i + 1}（${fmt(r.values[res.key])}）</button>`).join('');
  box.prepend(tabs);
  tabs.querySelectorAll('button').forEach(b => b.addEventListener('click', () => {
    tabs.querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b));
    pl.set(res.runs[+b.dataset.i].values);
  }));
}

// ---------- 自由実験：条件と測る量を自分で選んで予測する ----------
export function mountFreeExperiment(host, sim, ctx) {
  const { esc, math, K } = ctx;
  const keys = Object.keys(sim.params).filter(k => !sim.params[k].discrete);
  const ms = Object.entries(sim.measures || {});
  const st = { key: keys[0], a: null, b: null, measure: ms[0] && ms[0][0], rel: null, ratio: '', reason: '', phase: 'predict', rec: null, res: null };
  const prm = () => sim.params[st.key];
  // はじめの値は既定値、変えたあとは範囲の4分の1ほど先を、刻みにそろえて
  const initVals = () => { const d = prm(); st.a = d.default; const span = (d.max - d.min) || 1; st.b = clamp(sim, st.key, d.default + Math.max(d.step || 0, span * 0.25)); if (st.b === st.a) st.b = clamp(sim, st.key, d.min); };
  initVals();
  const draw = () => {
    const d = prm();
    if (st.phase === 'predict') {
      host.innerHTML = `<div class="pred-card free">
        <div class="pred-head"><span class="chip">自由実験</span><b>条件を1つ変えて，結果を予測する</b></div>
        <div class="free-grid">
          <label>変える条件<select class="f-key">${keys.map(k => `<option value="${esc(k)}" ${k === st.key ? 'selected' : ''}>${esc(sim.params[k].label)}</option>`).join('')}</select></label>
          <label>はじめ<input class="f-a" type="number" inputmode="decimal" min="${d.min}" max="${d.max}" step="${d.step || 'any'}" value="${st.a}"><span class="muted small">${esc(unitText(d.unit))}</span></label>
          <label>変えたあと<input class="f-b" type="number" inputmode="decimal" min="${d.min}" max="${d.max}" step="${d.step || 'any'}" value="${st.b}"><span class="muted small">${esc(unitText(d.unit))}</span></label>
          <label>測る量<select class="f-m">${ms.map(([k, m]) => `<option value="${esc(k)}" ${k === st.measure ? 'selected' : ''}>${esc(m.label)}</option>`).join('')}</select></label>
        </div>
        <p class="muted small">範囲：${fmt(d.min)}〜${fmt(d.max)} ${esc(unitText(d.unit))}（刻み ${fmt(d.step)}）。範囲の外の値は使えません。</p>
        <div class="segment f-rel">${Object.entries(REL_LABEL).map(([k, l]) => `<button data-r="${k}" class="${st.rel === k ? 'on' : ''}">${esc(l)}</button>`).join('')}</div>
        <label class="pred-reason"><span>何倍になると思う？（任意）</span><input class="f-ratio" type="number" inputmode="decimal" step="any" value="${esc(st.ratio)}" placeholder="例：1.41"></label>
        <label class="pred-reason"><span>そう考えた理由（任意）</span><textarea rows="2" maxlength="${REASON_MAX}">${esc(st.reason)}</textarea></label>
        <button class="btn primary block pred-go" ${st.rel ? '' : 'disabled'}>予測を確定する</button>
        <p class="err small f-err" hidden></p>
      </div>`;
      const keep = () => { st.a = host.querySelector('.f-a').value; st.b = host.querySelector('.f-b').value; st.ratio = host.querySelector('.f-ratio').value; st.reason = host.querySelector('textarea').value; st.measure = host.querySelector('.f-m').value; };
      host.querySelector('.f-key').addEventListener('change', (ev) => { keep(); st.key = ev.target.value; initVals(); draw(); });
      host.querySelectorAll('.f-rel button').forEach(b => b.addEventListener('click', () => { keep(); st.rel = b.dataset.r; draw(); }));
      host.querySelector('.pred-go').addEventListener('click', () => { keep(); confirm(); });
      return;
    }
    const pred = `<div class="pred-row"><b>あなたの予測</b><span>${esc(sim.measures[st.measure].label)}は${esc(REL_LABEL[st.rel])}${st.ratioN != null ? `（${fmt(st.ratioN)} 倍）` : ''}</span>${st.reason ? `<span class="muted small">理由：${esc(st.reason)}</span>` : ''}</div>`;
    const cond = `<div class="pred-cond"><div><b>変える条件</b>${esc(d.label)}：${fmt(st.aN)} → ${fmt(st.bN)} ${esc(unitText(d.unit))}</div><div><b>測る量</b>${esc(sim.measures[st.measure].label)}</div></div>`;
    if (st.phase === 'locked') {
      host.innerHTML = `<div class="pred-card free"><div class="pred-head"><span class="chip">自由実験</span><b>${esc(sim.name)}</b><span class="chip plain">確定済み</span></div>
        ${cond}${pred}<button class="btn primary block pred-run">シミュレーションで実験する</button></div>`;
      host.querySelector('.pred-run').addEventListener('click', run);
      return;
    }
    const res = st.res, ok = st.ok;
    const laws = K.laws.filter(l => (l.simulations || []).includes(sim.id));
    host.innerHTML = `<div class="pred-card free done ${ok ? 'is-ok' : ok === false ? 'is-ng' : ''}">
      <div class="pred-head"><span class="chip">予測と実験</span><b>${esc(sim.name)}</b></div>
      ${cond}${pred}
      <div class="pred-result"><table class="pred-table"><thead><tr><th>${esc(d.label)}</th><th>${esc(sim.measures[st.measure].label)}</th></tr></thead><tbody>
        ${res.runs.map(r => `<tr><td>${fmt(r.values[res.key])} ${esc(unitText(d.unit))}</td><td>${fmt(r.value)} ${esc(unitText(sim.measures[st.measure].unit))}</td></tr>`).join('')}</tbody></table>
        <p class="pred-rel">結果：<b>${relWord[res.relation] || '測れなかった'}</b>${res.ratio != null && res.relation !== 'same' && Math.abs(res.ratio) < 1e6 ? `（${fmt(res.ratio)} 倍）` : ''}</p>
        ${res.validity.length ? `<p class="muted small">モデルの注意：${res.validity.map(esc).join(' ')}</p>` : ''}
        <div class="sim-host pred-sim"></div></div>
      <div class="pred-verdict">${ok ? '予測どおりでした' : ok === false ? '予測と違いました。どの式で決まる量かを確かめよう' : 'この条件では測れませんでした'}</div>
      ${laws.length ? `<h3>理論で確かめる</h3><div class="methods pred-laws">${laws.map(l => `<a class="chip plain" href="#law=${esc(l.id)}">法則：${esc(l.name)}</a>`).join('')}</div>` : ''}
      <div class="btn-row pred-next"><button class="btn ghost pred-again">別の条件で予測する</button></div>
    </div>`;
    math(host);
    host.querySelector('.pred-again').addEventListener('click', () => { st.phase = 'predict'; st.rel = null; st.ratio = ''; st.reason = ''; draw(); });
    mountMini(host.querySelector('.pred-sim'), sim, res, ctx);
  };
  function confirm() {
    const d = prm(), err = host.querySelector('.f-err');
    const num = (v) => (String(v).trim() === '' ? NaN : Number(v));
    const a0 = num(st.a), b0 = num(st.b);
    const bad = (v) => !Number.isFinite(v) || v < d.min - 1e-12 || v > d.max + 1e-12;
    if (bad(a0) || bad(b0)) { err.hidden = false; err.textContent = `値は ${fmt(d.min)}〜${fmt(d.max)} の範囲で入れてください`; return; }
    // シミュレーションは刻みにそろえた値で計算するので，予測の前にそろえた値を見せる（黙って別の条件にしない）
    const a = clamp(sim, st.key, a0), b = clamp(sim, st.key, b0);
    if (a !== a0 || b !== b0) { st.a = a; st.b = b; draw(); const e2 = host.querySelector('.f-err'); e2.hidden = false; e2.textContent = `刻み ${fmt(d.step)} に合わせて ${fmt(a)} → ${fmt(b)} にしました。この値で予測を確定してください`; return; }
    if (a === b) { err.hidden = false; err.textContent = 'はじめと変えたあとが同じ値です'; return; }
    st.aN = a; st.bN = b;
    const r = Number(st.ratio);
    st.ratioN = st.ratio !== '' && Number.isFinite(r) && r > 0 ? r : null;
    st.rec = recordPrediction(ctx.state, { p: 'free:' + sim.id, k: 'free', sim: sim.id, vary: { [st.key]: [a, b] }, measure: st.measure, rel: st.rel, ...(st.ratioN != null ? { ratio: st.ratioN } : {}), r: st.reason });
    ctx.save();
    st.phase = 'locked'; draw();
  }
  async function run() {
    const btn = host.querySelector('.pred-run'); btn.disabled = true; btn.textContent = '計算しています…';
    try { st.res = await runExperiment(sim, { base: {}, vary: { [st.key]: [st.aN, st.bN] }, measure: st.measure }); }
    catch (err) { ctx.toast('実験を計算できませんでした：' + err.message); btn.disabled = false; btn.textContent = 'シミュレーションで実験する'; return; }
    if (!host.isConnected) return;
    st.ok = judge({ rel: st.rel, ratio: st.ratioN }, st.res);
    updatePrediction(ctx.state, st.rec, { ok: st.ok, ran: 1, res: { rel: st.res.relation, ratio: st.res.ratio, v: st.res.runs.map(r => r.value) } });
    ctx.save();
    st.phase = 'compare'; draw();
  }
  draw();
}

// ---------- 誤概念のカード ----------
export function miscCardHTML(mc, ctx, { justFound = false, rec = null } = {}) {
  const { esc, K } = ctx;
  const type = MISC_TYPES[mc.type] || '';
  const concepts = (mc.concepts || []).map(id => K.concept[id]).filter(Boolean);
  return `<div class="misc-card">
    <div class="misc-head">${type ? `<span class="chip misc-type">${esc(type)}</span>` : ''}${justFound ? '<span class="muted small">この予測から見つかった考え方のくせ</span>' : ''}${rec ? rec : ''}</div>
    <p class="misc-wrong"><span aria-hidden="true">✗</span>${esc(mc.wrong)}</p>
    <p class="misc-right"><span aria-hidden="true">✓</span>${esc(mc.right)}</p>
    ${concepts.length ? `<p class="muted small">関係する概念：${concepts.map(c => esc(c.name)).join('・')}</p>` : ''}
    ${justFound ? '<p class="muted small">記録しました。1日あけて，別の問いでもう一度予測して確かめます。</p>' : ''}
  </div>`;
}

// ---------- 「考え方のくせ」のページ（誤概念の一覧と確かめ直し） ----------
export async function renderMisc(view, ctx) {
  const { esc, math, K, state } = ctx;
  const now = Date.now();
  const due = new Set(dueMisconceptions(state, now).map(m => m.id));
  const all = Object.entries(state.misc || {}).map(([id, m]) => ({ id, ...m })).filter(m => K.misconception[m.id]);
  const order = { open: 0, checking: 1, cleared: 2 };
  all.sort((a, b) => (due.has(b.id) - due.has(a.id)) || ((order[a.s] ?? 0) - (order[b.s] ?? 0)) || (b.last || 0) - (a.last || 0));
  const S = predictionStats(state);
  const items = await allItems(ctx);
  if (ctx.stillHere && !ctx.stillHere()) return;               // 読み込んでいる間に画面を移った
  const statusLabel = (m) => m.s === 'cleared' ? '確かめられた' : m.s === 'checking' ? '1回確かめられた' : '確かめ直す';
  const dayText = (t) => { const d = Math.round((t - now) / 86400000); return d <= 0 ? '今日' : `${d}日後`; };
  view.innerHTML = `
    <div class="fade-in misc-page">
      <a class="back" href="#map">‹ 定着度</a>
      <div class="kicker">予測と実験</div>
      <h1>考え方のくせ</h1>
      <p class="sub">予測が外れたときに見つかった考え方です。時間をおいて別の問いで予測し直し，2回続けて正しく予測できたら「確かめられた」になります。</p>
      <div class="stat-row">
        <div class="stat"><b>${S.n}</b><span>予測した</span></div>
        <div class="stat"><b>${S.ran}</b><span>実験で確かめた</span></div>
        <div class="stat"><b>${S.cleared}</b><span>外れから学んで確かめた</span></div>
      </div>
      ${all.length ? all.map(m => {
        const mc = K.misconception[m.id];
        const basics = needsBasics(m) ? prerequisites(K, mc.concepts || []) : [];
        const its = recheckItems(items, m.id, (m.src || []).map(x => x.p));
        const laws = (mc.laws || []).map(id => K.law[id]).filter(Boolean);
        return `<section class="misc-item ${m.s || 'open'} ${due.has(m.id) ? 'due' : ''}" data-mc="${esc(m.id)}">
          ${miscCardHTML(mc, ctx, { rec: `<span class="chip ${m.s === 'cleared' ? 'st-learning' : 'st-due'}">${statusLabel(m)}</span><span class="muted small">外れた回数 ${m.n}・${m.s === 'cleared' ? '次の確認' : '確かめ直す日'} ${m.due ? dayText(m.due) : '—'}</span>` })}
          ${basics.length ? `<div class="misc-basics"><b>同じ考え方で${m.n}回外れています。先に前提を確かめよう</b>
            <ul>${basics.map(c => `<li>${esc(c.name)}${(c.laws || []).map(id => K.law[id]).filter(Boolean).map(l => ` <a href="#law=${esc(l.id)}">${esc(l.name)}</a>`).join('')}</li>`).join('')}</ul></div>` : ''}
          <div class="btn-row">
            ${its.length && due.has(m.id) ? `<a class="btn primary" href="#exp=${esc(its[0].p)}~${esc(m.id)}">${m.s === 'cleared' ? 'もう一度確かめる' : '別の問いで予測し直す'}</a>` : ''}
            ${laws.map(l => `<a class="btn ghost" href="#law=${esc(l.id)}">法則：${esc(l.name)}</a>`).join('')}
            ${(mc.remedy || []).length ? `<button class="btn ghost" data-remedy="${esc(m.id)}">関連する問題を解く</button>` : ''}
          </div>
        </section>`;
      }).join('') : `<div class="panel"><p style="margin:0">まだ記録はありません。シミュレーションの「予測してから実験」や，問題の中の予測で外れると，ここに考え方のくせが記録されます。</p>
        <a class="btn" href="#sim" style="margin-top:12px">シミュレーションへ</a></div>`}
    </div>`;
  math(view);
  view.querySelectorAll('[data-remedy]').forEach(b => b.addEventListener('click', () => ctx.openIds(K.misconception[b.dataset.remedy].remedy)));
}

// 確かめ直しに使える予測：登録した実験と，予測つきの問題
export async function allItems(ctx) {
  const out = (ctx.K.experiments || []).map(itemFromExperiment);
  for (const { e, body } of await ctx.problemPredicts()) out.push(itemFromProblem(e, body, ctx.esc));
  return out;
}

// ---------- 実験のページ（#exp=<ID>[~<誤概念ID>]） ----------
export async function renderExperiment(view, ctx, arg) {
  const { esc, K } = ctx;
  const [id, recheck] = String(arg || '').split('~');
  if (id.startsWith('free:')) {
    const sim = K.simulation[id.slice(5)];
    if (!sim) { location.hash = '#sim'; return; }
    view.innerHTML = `<div class="fade-in exp-page"><a class="back" href="#sim=${esc(sim.id)}">‹ ${esc(sim.name)}</a><div class="kicker">予測してから実験</div><h1>${esc(sim.name)}</h1><div id="exphost"></div></div>`;
    mountFreeExperiment(view.querySelector('#exphost'), sim, ctx);
    return;
  }
  const list = await allItems(ctx);
  if (ctx.stillHere && !ctx.stillHere()) return;
  const item = list.find(x => x.p === id);
  if (!item) { ctx.toast('この実験は見つかりません'); location.hash = '#sim'; return; }
  const sim = item.experiment && K.simulation[item.experiment.sim];
  const back = recheck ? '<a class="back" href="#misc">‹ 考え方のくせ</a>' : sim ? `<a class="back" href="#sim=${esc(sim.id)}">‹ ${esc(sim.name)}</a>` : '<a class="back" href="#sim">‹ シミュレーション</a>';
  view.innerHTML = `<div class="fade-in exp-page">${back}<div class="kicker">${recheck ? '確かめ直し' : '予測してから実験'}</div><h1>${esc(item.title)}</h1>
    ${recheck && K.misconception[recheck] ? '<p class="sub">前に外れた考え方を，別の問いで確かめます。まず自分で予測してから実験しよう。</p>' : ''}
    <div id="exphost"></div>
    ${item.k === 'problem' ? `<button class="btn ghost block" id="solveprob" style="margin-top:12px">この問題を解く</button>` : ''}</div>`;
  mountChoicePredict(view.querySelector('#exphost'), item, ctx, { recheck: K.misconception[recheck] ? recheck : null });
  // 確かめ直しの時期の前に開いた（古いリンク・同じ日に2回目）：数えないことを先に知らせる
  const mrec = recheck && (ctx.state.misc || {})[recheck];
  if (mrec && !canRecheck(ctx.state, recheck)) view.querySelector('.sub')?.insertAdjacentHTML('afterend', `<p class="muted small">確かめ直しの時期（${Math.max(1, Math.ceil((mrec.due - Date.now()) / 86400000))}日後）の前なので，今回は練習として記録します。</p>`);
  view.querySelector('#solveprob')?.addEventListener('click', () => ctx.openIds([item.p]));
}

// シミュレーションのページに置く一覧：登録した実験・このシミュレーションを使う予測つきの問題・自由実験
export async function simExperimentsHTML(sim, ctx) {
  const { esc } = ctx;
  const its = (await allItems(ctx)).filter(x => x.experiment && x.experiment.sim === sim.id);
  const done = (p) => (ctx.state.predictions || []).some(x => x.p === p && x.ok != null);
  return `<h2>予測してから実験</h2>
    <p class="sub">結果を先に予測し，理由も書いてから，シミュレーションで確かめます。</p>
    <div class="exp-list">${its.map(x => `<a class="exp-row" href="#exp=${esc(x.p)}"><b>${esc(x.title)}</b><span class="muted small">${x.k === 'problem' ? '問題の予測' : '実験'}${done(x.p) ? '・予測済み' : ''}</span></a>`).join('')}
      <a class="exp-row free" href="#exp=free:${esc(sim.id)}"><b>自由に条件を変えて予測する</b><span class="muted small">変える条件と測る量を自分で選ぶ</span></a></div>`;
}
