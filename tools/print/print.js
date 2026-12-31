// 問題と解答の PDF の中身を作る（v0.7.3）。?subject=力学 の分野の全問を、1ページに1問ずつ（長い解説は次のページに続く）
//   アプリと同じ部品で描く：解説の書式（formatSolution・solutionSections）、図（mountFigures。SVG・場面から描く図・グラフ）、数式（KaTeX）
//   載せないもの：AI の下書き（content/proposals。人が確かめていない補足 sa）、入力欄・選択肢・記録
import { mountFigures } from '/js/problem/figures.js';
import { bigOps, formatSolution, solutionSections } from '/js/problem/solution.js';

const esc = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const qs = new URLSearchParams(location.search);
const SUBJECT = qs.get('subject');
const FROM = +(qs.get('from') || 0), TO = qs.get('to') == null ? Infinity : +qs.get('to');   // 大きい分野はページを分けて印刷し、あとでつなぐ（メモリ）
const FREQ = { 3: '高', 1: '低' };   // 頻出度（data/index.json の v：3 高・1 低、書いていないものは中）

function math(el) {
  window.renderMathInElement(el, {
    delimiters: [{ left: '$$', right: '$$', display: true }, { left: '\\[', right: '\\]', display: true }, { left: '\\(', right: '\\)', display: false }, { left: '$', right: '$', display: false }],
    throwOnError: false,
  });
}
// 答え：「(1) …　(2) …」を小問ごとの行に分ける
function answerHTML(a) {
  if (!a) return '';
  const parts = String(a).split(/　(?=\(\d+\))/);
  return parts.map(p => `<p>${p}</p>`).join('');
}

async function main() {
  const idx = await (await fetch('/data/index.json')).json();
  const K = await (await fetch('/data/knowledge.json')).json();
  const sims = Object.fromEntries((K.simulations || []).map(s => [s.id, s]));
  const units = idx.fields.filter(f => f.subject === SUBJECT);
  const unitName = Object.fromEntries(units.map(u => [u.key, u.name]));
  const probs = idx.problems.filter(e => unitName[e.f]);
  // 並び：単元の順 → 難易度 → ID
  const order = Object.fromEntries(units.map((u, i) => [u.key, i]));
  probs.sort((a, b) => order[a.f] - order[b.f] || a.lv - b.lv || a.id.localeCompare(b.id));
  // 本文（data/f-<単元>.json）
  const bodies = {};
  for (const u of units) Object.assign(bodies, await (await fetch(`/data/f-${u.key}.json`)).json());
  const levels = idx.levels;
  const doc = document.getElementById('doc');
  const count = Object.fromEntries(units.map(u => [u.key, probs.filter(e => e.f === u.key).length]));
  let html = FROM > 0 ? '' : `<section class="cover">
    <div class="brand">ぶつりば ・ 高校物理</div>
    <h1 class="cover-title">${esc(SUBJECT)}</h1>
    <div class="cover-sub">問題と解答（全 ${probs.length} 問）</div>
    <table class="cover-units">${units.filter(u => count[u.key]).map(u => `<tr><td>${esc(u.name)}</td><td>${count[u.key]}問</td></tr>`).join('')}</table>
    <p class="cover-note">各ページに1問ずつ、問題・答え・解答と解説の順に載せています（長い解説は次のページに続きます）。難易度は ${Object.values(levels).map(esc).join('・')} の${Object.keys(levels).length}段階。PDF のしおりから単元・問題に移動できます。</p>
  </section>`;
  for (const [i, e] of probs.entries()) {
    if (i < FROM || i >= TO) continue;
    const b = bodies[e.id] || {};
    const newUnit = i === 0 || probs[i - 1].f !== e.f;
    const sol = solutionSections(formatSolution(b.s || ''), { answers: b.ap }) || '（解説なし）';
    html += `<section class="prob" data-id="${esc(e.id)}">
      ${newUnit ? `<h1 class="unit">${esc(unitName[e.f])}</h1>` : ''}
      <div class="chips"><span class="chip-id">${esc(e.id)}</span><span class="chip">${esc(SUBJECT)}・${esc(unitName[e.f])}</span><span class="chip lv">${esc(levels[e.lv] ?? '')}</span><span class="chip">頻出度 ${FREQ[e.v] || '中'}</span><span class="chip">目安 ${esc(e.t)}分</span></div>
      <h2 class="ptitle"><span class="bm">${esc(e.id)}　</span>${esc(e.th)}</h2>
      <div class="tag tag-q">問題</div>
      <div class="qbox qhtml question">${bigOps(b.q || '')}</div>
      <hr class="sep">
      <div class="akeep"><div class="tag tag-a">答え</div>
      <div class="abox qhtml">${answerHTML(b.a)}</div></div>
      <div class="tag tag-a">解答・解説</div>
      <div class="sbox qhtml sol">${sol}</div>
      ${b.k ? `<div class="keypoint-p"><b>核となる考え方</b>　${b.k}</div>` : ''}
    </section>`;
  }
  doc.innerHTML = html;
  math(doc);
  // 図：問題の図・解答の図とも出す（紙では答え合わせの前に隠さない）
  const jobs = [];
  for (const sec of doc.querySelectorAll('section.prob')) {
    const b = bodies[sec.dataset.id] || {};
    jobs.push(mountFigures(sec, b.figs, { allowAnswer: true, sims, onDone: (box) => math(box) }).catch(err => console.error(sec.dataset.id, err)));
  }
  await Promise.all(jobs);
  // 残った問題（図の枠が空のまま・数式の誤り）を数える
  const missing = [...doc.querySelectorAll('figure.pfig[data-fig]')].filter(f => !f.dataset.mounted || f.querySelector('.fig-missing'));
  window.__report = { subject: SUBJECT, problems: probs.length, printed: doc.querySelectorAll('section.prob').length, units: units.map(u => [u.name, count[u.key]]), missingFigures: missing.map(f => `${f.closest('section').dataset.id}:${f.dataset.fig}`), katexErrors: doc.querySelectorAll('.katex-error').length };
  window.__ready = true;
}
main().catch(e => { window.__error = String(e && e.stack || e); });
