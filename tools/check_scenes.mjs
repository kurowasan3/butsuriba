// 場面から描く図・グラフの検査（v0.7.2・Phase 2-2/2-3）
//   node tools/check_scenes.mjs
//   content/problems の figures のうち、sim-plot（グラフ）と sim-figure（物理図）を、アプリと同じエンジン（js/sim・js/figs）で作り、
//     ・図：図の型の検査（つり合い・運動方程式・キルヒホッフ・レンズの式・状態方程式・向き・作用点・極性など）
//     ・グラフ：軸の量と単位（登録簿の観測量だけ）、比較の条件、注記の値、解析式がモデルと一致するか
//   を確かめる。1つでも矛盾があれば終了コード 1
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
import { resolveScene, variantScene } from '../js/sim/scene.js';
import { plotData } from '../js/sim/plot/data.js';
import { plotSVG } from '../js/sim/plot/svgplot.js';
import { renderSceneFigure } from '../js/figs/index.js';
import { parse, compile, freeVars, latexToPlain, normalizeInput } from '../js/parser.js';
// 引用（TeX の数）を数にする。読めなければ null
// 引用の中の最後の数（10 の累乗の形 \times10^{-34} を含む）。無ければ null
//   単位（\mathrm{...}）と添字（C_2・C$_2$）の数字は数として読まない
export function lastNumber(q) {
  const str = String(q).replace(/\\mathrm\{(?:[^{}]|\{[^{}]*\})*\}/g, ' ').replace(/_\{?\$?\{?\d+\}?/g, ' ').replace(/\$_\d+/g, ' ');
  const re = /(\d+(?:\.\d+)?)(?:\s*\\times\s*10\^\{?(-?\d+)\}?)?/g;
  let m, last = null;
  while ((m = re.exec(str))) last = m;
  return last ? +last[1] * (last[2] != null ? 10 ** +last[2] : 1) : null;
}
// 登録簿の単位の「×10ⁿ」の倍率（例「×10⁻³⁴ J·s」→ 1e-34）
const SUPN = { '⁻': '-', '⁰': '0', '¹': '1', '²': '2', '³': '3', '⁴': '4', '⁵': '5', '⁶': '6', '⁷': '7', '⁸': '8', '⁹': '9' };
export function unitScale(u) { const m = String(u || '').match(/×10([⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+)/); return m ? 10 ** +[...m[1]].map(c => SUPN[c]).join('') : 1; }
//   単位（\,\mathrm{m/s^2} など）は外して読む
export function quoteValue(q) {
  const num = String(q).replace(/\\[,;!:]?\s*\\mathrm\{(?:[^{}]|\{[^{}]*\})*\}/g, '').replace(/\\[,;!:]\s*$/, '').trim();
  try { const v = compile(parse(normalizeInput(latexToPlain(num))))({}); return Number.isFinite(v) ? v : null; } catch { return null; }
}
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const sims = Object.fromEntries(JSON.parse(fs.readFileSync(path.join(root, 'content/simulations.json'), 'utf8')).simulations.map(s => [s.id, s]));

export async function checkFigure(fg) {
  const errs = [];
  try {
    if (fg.format === 'sim-figure') {
      const r = await renderSceneFigure(sims, { sim: fg.sim, figure: fg.figure });
      errs.push(...r.check());
    } else if (fg.format === 'sim-plot') {
      const sc = await resolveScene(sims, fg.sim);
      if (sc.model.consistency) errs.push(...sc.model.consistency(sc.trace.states, { trace: sc.trace, p: sc.p }));   // モデルの時系列の整合（elm.lc の i = −dQ/dt・エネルギーなど。v0.7.3）
      const spec = { ...(fg.plot || {}), snap: !!(fg.plot || {}).snap };
      const variants = [];
      for (const c of spec.compare || []) variants.push(await variantScene(sims, sc, c.preset || {}, c.t ?? null));
      const d = plotData(sc, spec, { variants });
      for (const a of [d.axes.x, ...d.axes.y]) if (!a.unit) errs.push(`軸 ${a.key} に単位がありません`);
      if (d.fnMatches === false) errs.push('解析式が場面のモデルと一致しません');
      if (d.blocked) errs.push(`発展的な近似モデルを使えない条件のグラフです（${d.blocked}）`);   // v0.7.3：出しても線が描かれない図は置かない
      for (const a of d.annotations) if (a.value == null || !Number.isFinite(a.value)) errs.push(`注記 ${a.kind} の値を計算できません`);
      if (spec.view && spec.view.x && !(spec.view.x[1] > spec.view.x[0])) errs.push('表示範囲 view.x が逆です');
      plotSVG(d);
    }
  } catch (e) { errs.push(e.message); }
  return errs;
}

// 問題文の条件と場面のパラメータ：matches の値が場面の値と同じで、quote が問題文にあること。
// 問題にシミュレーションがつながっていて、同じシミュレーションの図なら、共通のパラメータが同じこと（variant の図は除く）
// 問題のフォルダ（content/problems/<単元>/<ID>）
function problemDir(id) {
  const base = path.join(root, 'content', 'problems');
  for (const u of fs.readdirSync(base)) { const d = path.join(base, u, id); if (fs.existsSync(d)) return d; }
  return null;
}
// 文字列を全部集める（問題文・答えの中の文字。JSON のエスケープを外した形で探す）
const textsOf = (o) => typeof o === 'string' ? [o] : Array.isArray(o) ? o.flatMap(textsOf) : o && typeof o === 'object' ? Object.values(o).flatMap(textsOf) : [];
const SOURCES = ['statement', 'figure', 'answer', 'derived', 'example', 'constant'];

// 値の出どころ（source）ごとの検査（docs/phase2-4_stage2_design.md §2）
//   statement・constant：quote が問題文にある（constant は登録簿で constant: true のパラメータだけ）
//   answer：quote が答えにある　figure：quote が問題の図（figure で指定）の文字にある
//   derived：formula を inputs（問題文・答えの値。quote を確かめる）で計算した値が場面の値と同じ
//   example：図に「例」の説明（example）がある
//   source の無い第1段階の形は、従来どおり（値の一致と、quote があれば問題文にあること）
export async function checkMatches(p, fg, { dir = null } = {}) {
  const errs = [];
  const st = textsOf(p.statement).join('\n'), an = textsOf(p.answer || {}).join('\n');
  const inText = (q, src) => (src === 'answer' ? an : st).includes(q);
  let sc;
  try { sc = await resolveScene(sims, fg.sim); } catch (e) { return [e.message]; }
  if (!fg.variant) {
    if (!(fg.matches || []).length && !fg.example && !fg.caption) errs.push('問題文の条件との対応（matches）も、例であることの説明（example）もありません');
    for (const m of fg.matches || []) {
      const v = sc.values[m.param];
      const src = m.source || null;
      if (v == null) { errs.push(`matches のパラメータ ${m.param} が場面にありません`); continue; }
      if (Math.abs(v - m.value) > 1e-9 * Math.max(1, Math.abs(m.value))) errs.push(`${src === 'example' ? '例の値' : '問題の条件'} ${m.param} = ${m.value} と場面の値 ${v} が違います`);
      if (src && !SOURCES.includes(src)) { errs.push(`matches の source ${src} が分かりません`); continue; }
      if (src === 'statement' || src === 'answer' || src === 'constant') {
        if (!m.quote) errs.push(`${m.param}（${src}）に quote がありません`);
        else if (!inText(m.quote, src)) errs.push(`${src === 'answer' ? '答え' : '問題文'}に「${m.quote}」がありません（${m.param}）`);
        if (src === 'constant' && !sc.sim.params[m.param].constant) errs.push(`${m.param} は登録簿で定数（constant: true）のパラメータではありません`);
        // 問題文・答えの数値：引用の中の最後の数が、場面の値（登録簿の単位 ×10ⁿ を考えて）と同じ（v0.7.3）
        //   引用の数が値そのものでないとき（「t=0 にスイッチを閉じて」で I₀ = 0 を表すなど）は numeric: false。選択肢の書き方（terms・quoteForm）のあるパラメータは除く
        const pd = sc.sim.params[m.param];
        if ((src === 'statement' || src === 'answer') && m.quote && m.numeric !== false && !pd.terms && !pd.quoteForm) {
          const qv = lastNumber(m.quote), scale = unitScale(pd.unit);
          if (qv != null && Math.abs(qv - m.value * scale) > 1e-9 * Math.max(Math.abs(qv), 1e-300)) errs.push(`${m.param} = ${m.value}（×${scale}）が、引用「${m.quote}」の値 ${qv} と違います（値そのものでない引用なら numeric: false）`);
        }
        if (src === 'constant' && m.quote) {
          // 定数の値：引用の中の数（例「E_1≒13.6 eV」「6.4×10^{-34}」）が、場面の値（登録簿の単位 ×10ⁿ を考えて）と同じ
          const qv = lastNumber(m.quote), scale = unitScale(sc.sim.params[m.param].unit);
          if (qv == null) errs.push(`${m.param}（定数）の引用「${m.quote}」に数がありません`);
          else if (Math.abs(qv - m.value * scale) > 1e-9 * Math.abs(qv)) errs.push(`${m.param}（定数）= ${m.value}（×${scale}）が、引用「${m.quote}」の値 ${qv} と違います`);
        }
        // 選択肢のパラメータ（電子・正孔など）：引用がその値の呼び名を含み、ほかの値の呼び名を含まない
        const terms = sc.sim.params[m.param].terms, forms = sc.sim.params[m.param].quoteForm;
        // 書き方の決まったパラメータ（遷移の始め・終わりなど）：引用が「n=3$ から」のような形で値を含む（始めと終わりの取り違えを見つける）
        if (forms && m.quote && !(terms && terms[String(m.value)]) && !forms.some(fm => m.quote.includes(fm.replace('{v}', String(m.value)))))
          errs.push(`${m.param} = ${m.value}：引用「${m.quote}」に「${forms.map(fm => fm.replace('{v}', String(m.value))).join('」か「')}」がありません`);
        if (terms && m.quote && (terms[String(m.value)] || !forms)) {
          const mine = terms[String(m.value)] || [], others = Object.entries(terms).filter(([k]) => k !== String(m.value)).flatMap(([, t]) => t);
          if (!mine.some(t => m.quote.includes(t)) || others.some(t => m.quote.includes(t))) errs.push(`${m.param} = ${m.value}（${mine.join('・') || '呼び名なし'}）と、引用「${m.quote}」が合いません`);
        }
      } else if (src === 'figure') {
        const pf = (p.figures || []).find(x => x.id === m.figure);
        let txt = pf ? textsOf(pf).join('\n') : null;
        const pdir = dir || problemDir(p.id), file = pf && (pf.src || pf.file);   // 問題の図の SVG（src）の文字も読む（v0.7.3：以前は file だけで、src の図を読めていなかった）
        if (pf && file && pdir && fs.existsSync(path.join(pdir, file))) txt += '\n' + fs.readFileSync(path.join(pdir, file), 'utf8').replace(/<[^>]+>/g, ' ');
        if (!pf) errs.push(`${m.param}：問題の図 ${m.figure} がありません`);
        else if (!m.quote || !txt.includes(m.quote)) errs.push(`問題の図 ${m.figure} に「${m.quote}」がありません（${m.param}）`);
        // 問題の図の数値も、引用の中の数と値を照合（例「2P₀」→ 2。v0.7.3）
        const pdf = sc.sim.params[m.param], qf = m.quote && m.numeric !== false && !pdf.terms && !pdf.quoteForm ? lastNumber(m.quote) : null;
        if (qf != null && Math.abs(qf - m.value * unitScale(pdf.unit)) > 1e-9 * Math.abs(qf)) errs.push(`${m.param} = ${m.value} が、問題の図の「${m.quote}」の値 ${qf} と違います`);
      } else if (src === 'derived') {
        try {
          const ast = parse(m.formula || '');
          const scope = {};
          for (const [name, inp] of Object.entries(m.inputs || {})) {
            scope[name] = inp.value;
            if (!inText(inp.quote, inp.source)) errs.push(`${m.param} の式の ${name}：${inp.source === 'answer' ? '答え' : '問題文'}に「${inp.quote}」がありません`);
            const qv = quoteValue(inp.quote);   // 引用した文字の数値と、式に入れる値が同じ（転記の誤りを見つける）
            if (qv == null) errs.push(`${m.param} の式の ${name}：引用「${inp.quote}」を数として読めません`);
            else if (Math.abs(qv - inp.value) > 1e-9 * Math.max(1, Math.abs(qv))) errs.push(`${m.param} の式の ${name} = ${inp.value} が、引用「${inp.quote}」の値 ${qv} と違います`);
          }
          const free = [...freeVars(ast)].filter(x => !(x in scope));
          if (free.length) errs.push(`${m.param} の式 ${m.formula} に inputs の無い文字 ${free.join('・')} があります`);
          else {
            const val = compile(ast)(scope);
            if (!(Math.abs(val - v) <= 1e-9 * Math.max(1, Math.abs(v)))) errs.push(`${m.param} の式 ${m.formula} = ${val} が場面の値 ${v} と違います`);
          }
        } catch (e) { errs.push(`${m.param} の式 ${m.formula} を読めません：${e.message}`); }
      } else if (src === 'example') {
        if (!fg.example) errs.push(`${m.param} は例の値なのに、図に「数値は例」の説明（example）がありません`);
      } else if (m.quote && !JSON.stringify(p.statement).includes(m.quote)) errs.push(`問題文に「${m.quote}」がありません（${m.param}）`);   // 第1段階の形：quote は JSON の書き方（\\ を含む）のまま探す
    }
    // expects：モデルから出る量（登録簿の measures）が、問題文・答えの値と一致する（例：ドップラー効果の遠い極限 720・640 Hz。v0.7.3）
    for (const x of fg.expects || []) {
      const mv = sc.measures()[x.measure];
      if (!Number.isFinite(mv)) { errs.push(`expects の量 ${x.measure} がモデルにありません`); continue; }
      if (!x.quote || !inText(x.quote, x.source)) errs.push(`expects ${x.measure}：${x.source === 'answer' ? '答え' : '問題文'}に「${x.quote}」がありません`);
      const qv = lastNumber(x.quote || '');
      if (qv == null || Math.abs(qv - x.value) > 1e-9 * Math.abs(qv)) errs.push(`expects ${x.measure} = ${x.value} が引用「${x.quote}」の値と違います`);
      if (Math.abs(mv - x.value) > (x.tol ?? 1e-6) * Math.abs(x.value)) errs.push(`モデルの ${x.measure} = ${mv} が、問題の値 ${x.value} と一致しません`);
    }
    const link = p.simulation;
    if (link && link.id === fg.sim.id) {
      const lv = { ...sims[link.id] && Object.fromEntries(Object.entries(sims[link.id].params).map(([k, d]) => [k, d.default])), ...(link.preset || {}) };
      for (const [k, v] of Object.entries(sc.values)) if (k !== 't' && Math.abs(v - lv[k]) > 1e-9 * Math.max(1, Math.abs(v))) errs.push(`問題のシミュレーション（${link.id}）の条件 ${k} = ${lv[k]} と図の場面 ${v} が違います`);
    }
  }
  return errs;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) {
  let n = 0, bad = 0;
  const dir = path.join(root, 'content/problems');
  for (const unit of fs.readdirSync(dir)) for (const pid of fs.readdirSync(path.join(dir, unit))) {
    const f = path.join(dir, unit, pid, 'problem.json');
    if (!fs.existsSync(f)) continue;
    const p = JSON.parse(fs.readFileSync(f, 'utf8'));
    for (const fg of p.figures) {
      if (!['sim-plot', 'sim-figure'].includes(fg.format)) continue;
      n++;
      const errs = await checkFigure(fg);
      if (fg.matches) errs.push(...await checkMatches(p, fg));   // 問題文の条件との対応（下書きから移した図など。v0.7.2）
      if (errs.length) { bad++; console.log(`✗ ${pid} 図 ${fg.id}：${errs.join(' / ')}`); }
    }
  }
  // AI の下書き（content/proposals）の図：同じ検査に加えて、問題文の条件と場面の一致（matches）・問題のシミュレーションとの一致
  const pdir = path.join(root, 'content/proposals');
  const byId = {};
  for (const unit of fs.readdirSync(dir)) for (const pid of fs.readdirSync(path.join(dir, unit))) {
    const f = path.join(dir, unit, pid, 'problem.json'); if (fs.existsSync(f)) byId[pid] = JSON.parse(fs.readFileSync(f, 'utf8'));
  }
  let np = 0;
  for (const name of fs.existsSync(pdir) ? fs.readdirSync(pdir).filter(x => x.endsWith('.json')) : []) {
    const prop = JSON.parse(fs.readFileSync(path.join(pdir, name), 'utf8')), p = byId[prop.id];
    if (!p) continue;
    for (const fg of prop.figures || []) {
      n++; np++;
      const errs = await checkFigure(fg);
      errs.push(...await checkMatches(p, fg));
      if (errs.length) { bad++; console.log(`✗ proposals/${name} 図 ${fg.id}：${errs.join(' / ')}`); }
    }
  }
  console.log(`場面から描く図・グラフ ${n} 枚（うち AI の下書き ${np} 枚）を検査：矛盾 ${bad} 枚`);
  process.exit(bad ? 1 : 0);
}
