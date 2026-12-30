// tests/run.mjs と同じ検査を並列に実行する（手元用。GitHub Actions は tests/run.mjs を使う）
//   node tools/run_checks.mjs          データと単体テスト（6本ずつ）
//   node tools/run_checks.mjs --e2e    ブラウザでの通し操作だけ（5本同時。Playwright が必要）
// 検査の一覧は tests/run.mjs から読む。どれか1つでも失敗したら終了コード 1。
import fs from 'fs';
import os from 'os';
import path from 'path';
import { spawn } from 'child_process';
import { fileURLToPath } from 'url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const src = fs.readFileSync(path.join(root, 'tests/run.mjs'), 'utf8');
const s = src.indexOf('const steps = ['), e = src.indexOf('let failed = 0');
if (s < 0 || e < s) throw new Error('tests/run.mjs から検査の一覧を読めない');
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'cel-'));
const list = argv => new Function('py', 'tmp', 'path', 'process', src.slice(s, e) + ';return steps')(process.env.PYTHON || 'python3', tmp, path, { argv });
const base = list([]);
const steps = process.argv.includes('--e2e') ? list(['--e2e']).slice(base.length) : base;
if (!steps.length) throw new Error('検査が1つも無い');
const queue = [...steps].sort((a, b) => /sync/.test(b[2]) - /sync/.test(a[2]));   // 長いものを先に
const t0 = Date.now();
let failed = 0;
const one = ([name, cmd, args]) => new Promise(done => {
  let out = '';
  const p = spawn(cmd, args, { cwd: root });
  p.stdout.on('data', d => out += d); p.stderr.on('data', d => out += d);
  p.on('error', err => out += err);
  p.on('close', code => {
    const tail = out.split('\n').filter(l => l.trim());
    if (code !== 0) { failed++; console.log('✗', name, '\n' + tail.slice(-25).join('\n')); }
    else if (process.argv.includes('--e2e')) console.log('✓', tail.at(-1));
    done();
  });
});
await Promise.all(Array.from({ length: 6 }, async () => { while (queue.length) await one(queue.shift()); }));
fs.rmSync(tmp, { recursive: true, force: true });
console.log(failed ? `${failed} 件失敗` : `すべて通りました（${steps.length}項目）`, ((Date.now() - t0) / 1000).toFixed(1) + '秒');
process.exitCode = failed ? 1 : 0;
