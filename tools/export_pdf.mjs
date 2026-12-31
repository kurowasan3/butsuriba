// 問題と解答の PDF を分野ごとに書き出す（v0.7.3）
//   node tools/export_pdf.mjs [出力先（既定 dist-pdf）] [分野名…]
//   リポジトリを一時的なサーバーで配り、tools/print/print.html を Chromium で印刷する。
//   しおり（分野 → 単元 → 問題）は tools/pdf_outline.py が付ける（pypdf）。
//   問題データ（content/・data/）は読むだけで、書き換えない。
import fs from 'fs'; import path from 'path'; import http from 'http'; import { execFileSync } from 'child_process';
import { fileURLToPath } from 'url';
import { launchBrowser } from '../tests/browser.mjs';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const out = path.resolve(process.argv[2] || path.join(root, 'dist-pdf'));
const idx = JSON.parse(fs.readFileSync(path.join(root, 'data/index.json'), 'utf8'));
const want = process.argv.slice(3);
const CHUNK = 60;
const subjects = idx.subjects.filter(s => !want.length || want.includes(s));
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.woff2': 'font/woff2', '.woff': 'font/woff', '.ttf': 'font/ttf' };
const server = http.createServer((req, res) => {
  const p = path.join(root, decodeURIComponent(new URL(req.url, 'http://x').pathname));
  if (!p.startsWith(root) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); res.end(); return; }
  res.writeHead(200, { 'content-type': TYPES[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(res);
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const port = server.address().port;
fs.mkdirSync(out, { recursive: true });
const browser = await launchBrowser();
const reports = [];
try {
  for (const subj of subjects) {
    const n = idx.problems.filter(e => idx.fields.find(f => f.key === e.f && f.subject === subj)).length;
    const name = `ぶつりば_${String(idx.subjects.indexOf(subj) + 1).padStart(2, '0')}_${subj}`;
    const pdf = path.join(out, `${name}.pdf`), parts = [];
    let rep = null;
    for (let from = 0; from < n; from += CHUNK) {
      // 1回に印刷する問題は CHUNK 問まで（一度に全部を描くと Chromium のメモリが足りなくなる）
      const page = await browser.newPage({ colorScheme: 'light' });
      page.on('pageerror', e => console.error(subj, 'pageerror', e.message));
      await page.goto(`http://127.0.0.1:${port}/tools/print/print.html?subject=${encodeURIComponent(subj)}&from=${from}&to=${from + CHUNK}`);
      await page.waitForFunction(() => window.__ready || window.__error, null, { timeout: 600000, polling: 500 });
      const err = await page.evaluate(() => window.__error); if (err) throw new Error(`${subj}: ${err}`);
      await page.evaluate(() => document.fonts.ready);
      const r = await page.evaluate(() => window.__report);
      if (!rep) rep = { ...r, printed: 0, missingFigures: [], katexErrors: 0 };
      rep.printed += r.printed; rep.missingFigures.push(...r.missingFigures); rep.katexErrors += r.katexErrors;
      const raw = path.join(out, `.${name}.${parts.length}.raw.pdf`); parts.push(raw);
      await page.pdf({ path: raw, format: 'A4', printBackground: true, displayHeaderFooter: true, headerTemplate: '<span></span>',
        footerTemplate: `<div style="width:100%;text-align:center;font-size:7pt;color:#333;font-family:'Noto Sans CJK JP',sans-serif">ぶつりば　${subj}</div>`,
        margin: { top: '16mm', bottom: '16mm', left: '14mm', right: '14mm' } });
      await page.close();
    }
    execFileSync('python3', [path.join(root, 'tools/pdf_outline.py'), pdf, subj, ...parts], { stdio: 'inherit' });
    parts.forEach(f => fs.unlinkSync(f));
    rep.file = path.relative(root, pdf); reports.push(rep);
    console.log(`${name}.pdf：${rep.printed}/${rep.problems} 問　図の欠け ${rep.missingFigures.length}　数式の誤り ${rep.katexErrors}`);
  }
} finally { await browser.close(); server.close(); }
fs.writeFileSync(path.join(out, 'report.json'), JSON.stringify(reports, null, 1));
