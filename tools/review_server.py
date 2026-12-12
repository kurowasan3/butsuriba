#!/usr/bin/env python3
"""問題の品質確認の画面（手元専用・v0.7.1）

    python3 tools/review_server.py [--port 8765]
    → ブラウザで http://127.0.0.1:8765/tools/review/ を開く

- 127.0.0.1 だけで待ち受ける（ほかの端末からは開けない）。公開するアプリ（dist/・service worker）には含めない
- 書き込むのは content/reviews.json だけ（問題文・答え・解説は書き換えない）
- 表示用に、data/（アプリ用データ）・js/・vendor/ をそのまま読む。先に python3 tools/build_data.py を実行しておく
- CSV の書き出し（GET /api/csv）・読み込み（POST /api/csv）：表計算ソフトで確認を分担するとき用

API
  GET  /api/review            台帳（確認項目・状態・queue）と、問題の一覧（ID・単元・レベル・人間確認済みか）
  POST /api/review/<問題ID>     {state, checks, reviewer, notes, note} を保存（履歴に1行足す。日付はサーバーが付ける）
  GET  /api/csv               台帳を CSV で
  POST /api/csv               CSV を読み込んで台帳に反映（列は書き出しと同じ。問題IDのない行・不正な状態は読み飛ばして数を返す）
"""
import argparse
import csv
import datetime
import io
import json
import mimetypes
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
from content_lib import ROOT, load_problems  # noqa: E402
import review_lib as RV  # noqa: E402

SERVE = ('tools/review/', 'data/', 'js/', 'vendor/', 'css/')
LOCK = threading.Lock()   # 読む → 直す → 書く を同時に2つ走らせない
CSV_COLS = ['問題ID', '状態', '確認者', '日付', 'メモ'] + [c[0] for c in RV.CHECKS] + ['該当なし', '確認にかかった分', '確認基準への疑問']


def problems():
    return {p['id']: p for _, p in load_problems()}


def today():
    return datetime.date.today().isoformat()


def hist_entry(st, body, checks):
    """確認1回の記録：状態・確認者・日付・一言に加えて、かかった分・その時点の項目・確認基準への疑問（指標の集計に使う）"""
    h = {'state': st, 'reviewer': str(body.get('reviewer') or '').strip()[:80], 'date': today(), 'note': str(body.get('note') or '')[:500],
         'checks': {k: v for k, v in checks.items()}}
    try:
        m = float(body.get('minutes'))
        if 0 < m <= 600:
            h['minutes'] = round(m, 1)
    except (TypeError, ValueError):
        pass
    if body.get('criteria'):
        h['criteria'] = True
        h['criteriaNote'] = str(body.get('criteriaNote') or '')[:500]
    return h


def apply(led, pid, body, probs):
    """1問の確認結果を台帳に入れる。人間確認済みの条件を満たさなければ保存しない（理由を返す）"""
    if pid not in probs:
        return f'問題 {pid} がありません'
    st = body.get('state', 'unchecked')
    if st not in RV.STATES:
        return f'状態 {st} が不正です'
    checks = {}
    for k in RV.CHECK_IDS:
        v = (body.get('checks') or {}).get(k)
        checks[k] = v if v in (True, False) else None
    na = [k for k in (body.get('checks') or {}).get('na') or [] if k in RV.CHECK_IDS]
    if na:
        checks['na'] = na
    old = led['items'].get(pid, {})
    # 確認したあとで問題が変わった項目は、変更を見たうえで12項目を付け直さないと「人間確認済み」にしない
    stale = bool(old.get('hash')) and old['hash'] != RV.problem_hash(probs[pid])
    if st == 'human_ok' and stale and not body.get('reconfirm'):
        return '確認したあとで問題が変わっています。変更を確かめ、12項目を付け直してから保存してください（再確認待ちにする）'
    if st == 'human_ok' and not str(body.get('reviewer') or '').strip():
        return '人間確認済みには確認者が要ります（前の確認者は引き継ぎません）'
    it = {
        'state': st, 'checks': checks,
        'reviewer': str(body.get('reviewer') or '').strip()[:80],
        'date': today(), 'notes': str(body.get('notes') or '')[:4000],
        'hash': RV.problem_hash(probs[pid]),
        'history': (old.get('history') or []) + [hist_entry(st, body, checks)],
    }
    errs = RV.problems_of(it, probs[pid])
    if errs:
        return '・'.join(errs)
    if not it['reviewer']:
        del it['reviewer']
    led['items'][pid] = it
    return None


def to_csv(led):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(CSV_COLS)
    for pid, it in sorted(led['items'].items()):
        c = it.get('checks', {})
        w.writerow([pid, it.get('state', ''), it.get('reviewer', ''), it.get('date', ''), it.get('notes', '')]
                   + ['' if c.get(k) is None else ('1' if c[k] else '0') for k in RV.CHECK_IDS] + [' '.join(c.get('na') or []), '', ''])
    return '﻿' + buf.getvalue()


def same(it, body):
    """CSV の行が台帳と同じ（読み込んでも変わらない）か。同じなら履歴を増やさない"""
    c = it.get('checks', {})
    b = body['checks']
    if body.get('minutes') or body.get('criteria'):
        return False
    return (it.get('state') == body['state'] and (it.get('reviewer') or '') == (body['reviewer'] or '') and (it.get('notes') or '') == (body['notes'] or '')
            and all(c.get(k) == b.get(k) for k in RV.CHECK_IDS) and sorted(c.get('na') or []) == sorted(b.get('na') or []))


def from_csv(led, text, probs):
    ok, skipped, unchanged = 0, [], 0
    for i, row in enumerate(csv.DictReader(io.StringIO(text.lstrip('﻿'))), start=2):
        pid = (row.get('問題ID') or '').strip()
        if not pid:
            continue
        checks = {k: (True if (row.get(k) or '').strip() == '1' else False if (row.get(k) or '').strip() == '0' else None) for k in RV.CHECK_IDS}
        na = (row.get('該当なし') or '').split()
        if na:
            checks['na'] = na
        body = {'state': (row.get('状態') or 'unchecked').strip(), 'checks': checks, 'reviewer': row.get('確認者') or '',
                'notes': row.get('メモ') or '', 'note': 'CSV から読み込み', 'minutes': row.get('確認にかかった分') or None,
                'criteria': bool((row.get('確認基準への疑問') or '').strip()), 'criteriaNote': row.get('確認基準への疑問') or ''}
        if pid in led['items'] and same(led['items'][pid], body):
            unchanged += 1
            continue
        err = apply(led, pid, body, probs)
        if err:
            skipped.append(f'{i}行目 {pid}：{err}')
        else:
            ok += 1
    return ok, skipped, unchanged


class H(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *a):
        pass

    def send(self, code, body, ctype='application/json; charset=utf-8'):
        b = body.encode() if isinstance(body, str) else body
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(b)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Connection', 'close')
        self.close_connection = True
        self.end_headers()
        self.wfile.write(b)

    def body(self):
        n = int(self.headers.get('Content-Length') or 0)
        if n < 0 or n > 5_000_000:
            raise ValueError('大きすぎます')
        return self.rfile.read(n).decode('utf-8')

    def same_origin(self):
        # ほかのサイトのページから書き込まれないように、Origin が自分（127.0.0.1 / localhost）のときだけ受ける
        o = self.headers.get('Origin')
        if o is None:
            return True
        u = urlparse(o)
        return u.scheme == 'http' and u.hostname in ('127.0.0.1', 'localhost') and u.port == self.server.server_address[1]

    def do_GET(self):
        path = urlparse(self.path).path
        if path == '/api/review':
            led, probs = RV.load(), problems()
            lst = [{'id': p['id'], 'unit': p['unit'], 'level': p['level'], 'hv': RV.is_human_ok(led['items'].get(p['id']), p),
                    'stale': bool(led['items'].get(p['id'], {}).get('hash')) and led['items'][p['id']]['hash'] != RV.problem_hash(p)}
                   for p in probs.values() if p['quality']['status'] == 'published']
            return self.send(200, json.dumps({'ledger': led, 'states': RV.STATES, 'problems': lst}, ensure_ascii=False))
        if path == '/api/csv':
            return self.send(200, to_csv(RV.load()), 'text/csv; charset=utf-8')
        rel = path.lstrip('/')
        if rel == '' or rel == 'tools/review':
            self.send_response(302); self.send_header('Location', '/tools/review/'); self.send_header('Content-Length', '0'); self.end_headers(); return
        if rel.endswith('/'):
            rel += 'index.html'
        f = (ROOT / rel).resolve()
        # 決めたフォルダの中だけ（"js/../.git/config" のような上がり方は、解決したあとのパスで断る）
        if not any(str(f).startswith(str((ROOT / sdir).resolve()) + '/') for sdir in SERVE) or not f.is_file():
            return self.send(404, 'not found', 'text/plain')
        self.send(200, f.read_bytes(), mimetypes.guess_type(str(f))[0] or 'application/octet-stream')

    def do_POST(self):
        try:
            raw = self.body()                         # 先に読み切る（断るときも、接続を壊さない）
        except Exception as e:  # noqa: BLE001
            return self.send(400, json.dumps({'error': str(e)}, ensure_ascii=False))
        self.body = lambda: raw
        if not self.same_origin():
            return self.send(403, json.dumps({'error': 'この画面からだけ保存できます'}))
        path = urlparse(self.path).path
        try:
            if path.startswith('/api/review/') or path == '/api/csv':
                with LOCK:
                    return self.post_locked(path)
        except Exception as e:  # noqa: BLE001
            return self.send(400, json.dumps({'error': str(e)}, ensure_ascii=False))
        self.send(404, json.dumps({'error': 'not found'}))

    def post_locked(self, path):
        if True:
            if path.startswith('/api/review/'):
                pid = path.rsplit('/', 1)[1]
                led, probs = RV.load(), problems()
                err = apply(led, pid, json.loads(self.body()), probs)
                if err:
                    return self.send(400, json.dumps({'error': err}, ensure_ascii=False))
                RV.save(led)
                return self.send(200, json.dumps({'ok': True, 'item': led['items'][pid], 'hv': RV.is_human_ok(led['items'][pid], probs[pid])}, ensure_ascii=False))
            if path == '/api/csv':
                led, probs = RV.load(), problems()
                ok, skipped, unchanged = from_csv(led, self.body(), probs)
                RV.save(led)
                return self.send(200, json.dumps({'ok': ok, 'skipped': skipped, 'unchanged': unchanged}, ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--port', type=int, default=8765)
    a = ap.parse_args()
    srv = ThreadingHTTPServer(('127.0.0.1', a.port), H)
    print(f'確認の画面：http://127.0.0.1:{a.port}/tools/review/  （終了は Ctrl+C）')
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
