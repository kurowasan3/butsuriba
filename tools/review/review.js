// 問題の確認の画面（手元専用・v0.7.1）。tools/review_server.py が配る。保存先は content/reviews.json だけ
import { parseSpec } from '/js/answer.js';
import { gradeField, sigHintOf, VERDICTS } from '/js/grading.js';

const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
let R = null, index = null, cur = null, opened = 0, timer = null;
const bodies = new Map();
const math = (el) => window.renderMathInElement && window.renderMathInElement(el, { delimiters: [{ left: '$$', right: '$$', display: true }, { left: '$', right: '$', display: false }, { left: '\\(', right: '\\)', display: false }, { left: '\\[', right: '\\]', display: true }], throwOnError: false });

async function load() {
  R = await (await fetch('/api/review')).json();
  index = index || await (await fetch('/data/index.json')).json();
  $('#reviewer').value = localStorage.getItem('reviewer') || '';
  summary(); list();
}
function summary() {
  const n = R.problems.length, hv = R.problems.filter(p => p.hv).length;
  const by = {};
  for (const it of Object.values(R.ledger.items)) by[it.state] = (by[it.state] || 0) + 1;
  $('#sum').textContent = `公開 ${n}問・人間確認済み ${hv}問（${Object.entries(by).map(([k, v]) => `${R.states[k]} ${v}`).join('・') || '台帳は空'}）`;
}
function list() {
  const f = $('#filter').value;
  const items = R.ledger.items;
  let rows;
  if (f === 'queue') rows = R.ledger.queue.map(q => ({ ...R.problems.find(p => p.id === q.id), tier: q.tier, reasons: q.reasons }));
  else rows = R.problems.filter(p => f === 'all' || (f === 'hv' ? p.hv : ['needs_fix', 'recheck'].includes((items[p.id] || {}).state)));
  $('#list').innerHTML = rows.map(p => {
    const st = (items[p.id] || {}).state || 'unchecked';
    return `<div class="row ${cur === p.id ? 'on' : ''}" data-id="${esc(p.id)}"><span>${esc(p.id)}</span><span class="st ${st}">${esc(R.states[st])}${p.stale ? '・変更あり' : ''}</span><small>${p.tier ? `段${p.tier}` : `L${p.level}`}</small></div>`;
  }).join('') || '<p class="note" style="padding:12px">該当なし</p>';
  for (const el of document.querySelectorAll('#list .row')) el.addEventListener('click', () => open(el.dataset.id));
}
async function body(id) {
  const e = index.problems.find(p => p.id === id);
  if (!e) return null;
  if (!bodies.has(e.f)) bodies.set(e.f, await (await fetch(`/data/f-${e.f}.json`)).json());
  return { e, b: bodies.get(e.f)[id] };
}
async function open(id) {
  cur = id; list();
  const x = await body(id);
  const it = R.ledger.items[id] || { state: 'unchecked', checks: {} };
  const q = R.ledger.queue.find(q => q.id === id);
  // 確認したあとで問題が変わったときは、前の確認の印を出さない（変更を見て付け直す）
  const stale = !!R.problems.find(p => p.id === id)?.stale;
  const na = new Set(stale ? [] : (it.checks || {}).na || []);
  const v = (k) => (stale ? undefined : (it.checks || {})[k]);
  const b = x ? x.b : {};
  $('#detail').innerHTML = `
    <h2>${esc(id)} <span class="st ${it.state}">${esc(R.states[it.state])}</span></h2>
    ${q ? `<p class="note">選んだ理由：${esc((q.reasons || []).join('／') || '—')}</p>` : ''}
    ${R.problems.find(p => p.id === id)?.stale ? '<p class="msg err">確認したあとで問題が変わりました。もう一度確認してください（アプリでは確認済みに数えません）。</p>' : ''}
    <div class="box"><h3>問題文</h3><div>${b.q || '（本文なし：先に tools/build_data.py）'}</div></div>
    <div class="box"><h3>答え（表示）</h3><div>${b.a || ''}</div></div>
    <div class="box"><h3>入力用の答え（grading）</h3><pre>${esc(b.in || '（なし：自己採点だけ）')}</pre>
      ${b.in ? `<div class="try" style="margin-top:8px"><select id="tf"></select><input type="text" id="tv" placeholder="別の書き方を入れて採点を確かめる（例：72 km/h・6.6e-34・\\frac{mv^2}{r}）"><button id="tb">採点</button><span id="tr"></span></div>` : ''}
      ${b.wrong ? `<pre class="note">典型的な誤答：${esc(JSON.stringify(b.wrong))}</pre>` : ''}</div>
    <div class="box"><h3>解説</h3><div>${b.s || ''}</div>${b.k ? `<p><b>核となる考え方</b> ${b.k}</p>` : ''}</div>
    <div class="box"><h3>確認項目（12・8分類）</h3>
      <table class="chk">${R.ledger.checks.map((c, i) => `${i === 0 || R.ledger.checks[i - 1].group !== c.group ? `<tr><td colspan="2"><b>${esc(c.groupLabel || c.group)}</b></td></tr>` : ''}<tr><td>
        <label><input type="radio" name="c-${c.id}" value="1" ${v(c.id) === true && !na.has(c.id) ? 'checked' : ''}>確認した</label>
        <label><input type="radio" name="c-${c.id}" value="0" ${v(c.id) === false ? 'checked' : ''}>問題あり</label>
        <label><input type="radio" name="c-${c.id}" value="na" ${na.has(c.id) ? 'checked' : ''}>該当なし</label>
        <label><input type="radio" name="c-${c.id}" value="" ${v(c.id) == null && !na.has(c.id) ? 'checked' : ''}>未</label>
      </td><td>${esc(c.label)}</td></tr>`).join('')}</table></div>
    <div class="box"><h3>状態・メモ</h3>
      <select id="state">${Object.entries(R.states).map(([k, l]) => `<option value="${k}" ${k === it.state ? 'selected' : ''}>${esc(l)}</option>`).join('')}</select>
      <textarea id="notes" placeholder="見つけた問題・直し方・根拠（教科書・文献など）">${esc(it.notes || '')}</textarea>
      <input type="text" id="hnote" placeholder="この変更の一言（履歴に残る）" style="width:100%;box-sizing:border-box">
      <p class="try"><label>確認にかかった時間 <input type="number" id="minutes" min="0" max="600" step="0.5" style="width:5em"> 分</label><span class="note">（開いてからの時間を自動で入れます。席を外したら直してください）</span></p>
      <p><label><input type="checkbox" id="criteria"> 判断に迷った（確認基準の見直しが要ると思う）</label>
        <input type="text" id="criteriaNote" placeholder="どの項目で、なぜ迷ったか" style="width:100%;box-sizing:border-box"></p>
      ${stale ? '<p><label><input type="checkbox" id="reconfirm"> 問題の変更を確かめ、12項目を付け直した</label></p>' : ''}
      <p><button id="save">保存</button> <span id="msg" class="msg"></span></p>
      ${(it.history || []).length ? `<details><summary>履歴（${it.history.length}）</summary><pre>${esc(it.history.map(h => `${h.date} ${R.states[h.state]} ${h.reviewer || ''}${h.minutes ? ` ${h.minutes}分` : ''}${h.criteria ? ' 【基準に疑問】' + (h.criteriaNote || '') : ''} ${h.note || ''}`).join('\n'))}</pre></details>` : ''}
    </div>`;
  math($('#detail'));
  opened = Date.now();
  const tick = () => { const m = $('#minutes'); if (m && !m.dataset.touched) m.value = Math.max(0.5, Math.round((Date.now() - opened) / 30000) / 2); };
  tick(); clearInterval(timer); timer = setInterval(tick, 15000);
  $('#minutes').addEventListener('input', (ev) => { ev.target.dataset.touched = '1'; });
  if (b.in) {
    const spec = parseSpec(b.in);
    const fields = spec.parts.flatMap(p => p.fields.map(f => ({ f, n: p.n }))).filter(x => x.f.kind !== 'self');
    $('#tf').innerHTML = fields.map((x, i) => `<option value="${i}">${x.n ? `(${esc(x.n)})` : ''}${esc(x.f.label || '')} ${esc(x.f.src || '')}</option>`).join('');
    const sig = sigHintOf(String(b.q || '').replace(/<[^>]+>/g, ''));
    $('#tb').addEventListener('click', () => {
      const r = gradeField(fields[+$('#tf').value].f, { mode: 'plain', text: $('#tv').value }, { sigHint: sig });
      $('#tr').textContent = `${VERDICTS[r.verdict]}${r.message ? '：' + r.message : ''}`;
    });
  }
  $('#save').addEventListener('click', () => save(id));
}
async function save(id) {
  const checks = { na: [] };
  for (const c of R.ledger.checks) {
    const val = document.querySelector(`input[name="c-${c.id}"]:checked`)?.value ?? '';
    if (val === 'na') checks.na.push(c.id);
    checks[c.id] = val === '1' ? true : val === '0' ? false : null;
  }
  const reviewer = $('#reviewer').value.trim();
  localStorage.setItem('reviewer', reviewer);
  const res = await fetch(`/api/review/${encodeURIComponent(id)}`, { method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ state: $('#state').value, checks, reviewer, notes: $('#notes').value, note: $('#hnote').value, reconfirm: !!$('#reconfirm')?.checked,
      minutes: Number($('#minutes').value) || null, criteria: $('#criteria').checked, criteriaNote: $('#criteriaNote').value }) });
  const j = await res.json();
  if (!res.ok) { $('#msg').className = 'msg err'; $('#msg').textContent = j.error; return; }
  R.ledger.items[id] = j.item;
  const p = R.problems.find(p => p.id === id); if (p) { p.hv = j.hv; p.stale = false; }
  summary(); await open(id);
  $('#msg').className = 'msg ok'; $('#msg').textContent = '保存しました（content/reviews.json）';
}
$('#filter').addEventListener('change', list);
$('#csvin').addEventListener('change', async (ev) => {
  const f = ev.target.files[0]; if (!f) return;
  const j = await (await fetch('/api/csv', { method: 'POST', headers: { 'Content-Type': 'text/csv' }, body: await f.text() })).json();
  alert(`読み込み ${j.ok ?? 0}件${j.skipped && j.skipped.length ? `\n読み飛ばし ${j.skipped.length}件：\n` + j.skipped.slice(0, 10).join('\n') : ''}${j.error ? '\n' + j.error : ''}`);
  ev.target.value = ''; await load();
});
load();
