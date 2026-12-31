#!/usr/bin/env python3
"""問題の内容の版の台帳（content/revisions.json）を点検・記録する（ぶつりば v0.9.1。Lemma v0.70.14 の仕組みを移したもの）。

学習記録（解答の記録・復習状態・解いた回数）は問題 ID で紐づく。同じ ID のまま問題の中身が変わると、
古い問題を解いた記録が新しい問題の記録として扱われる。これを防ぐため、問題ごとに「内容の値」（content hash）を
台帳に記録し、変わったときは「軽微（minor）」か「本質的（major）」かを人が決めて記録する。

  軽微 minor：誤字・LaTeX の表記・言い回しの修正など、学習上の意味が変わらないもの。版（epoch）は変えない。
              それまでの学習記録はそのまま使う。
  本質的 major：問題の作り直し・条件や答えの変更・小問の追加削除など。版（epoch）を 1 つ上げ、時刻（since）を記録する。
              アプリは、その版より前の記録を消さずに「旧版の記録」として残し、復習・定着度・統計には使わない
              （js/revisions.js）。

内容の値の対象：解答の形式（format）・問題文（statement）・問題の図（figures）・答えと入力用の答え（answer）。
  解説（solutions）・考え方（idea）・タグ・難易度・法則との結びつきは対象外（記録の意味は変わらない）。

使い方
  python3 tools/check_revisions.py              点検（テスト）。台帳に無い問題・値の変わった問題があれば失敗する
  python3 tools/check_revisions.py --record minor ID [ID...] --reason "誤字の修正"
  python3 tools/check_revisions.py --record major ID [ID...] --reason "類題として作り直し" [--at 2026-12-31T11:35:37Z]
  python3 tools/check_revisions.py --record new  ID [ID...]       新しく追加した問題を台帳に載せる
  python3 tools/check_revisions.py --init       台帳を今の内容で作る（最初の1回だけ。既にあれば失敗）
  python3 tools/check_revisions.py --record major ID --force --reason "…"
        内容の値が変わらない変更（解説だけ）でも、学習記録を分けるべきときに版を上げる。

--at を省くと major の since は記録した時刻（UTC）。公開の時刻に合わせたいときは --at を使う。
"""
import argparse
import datetime as dt
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEDGER = ROOT / 'content' / 'revisions.json'
FIELDS = ('format', 'statement', 'figures', 'answer')
LEVELS = ('minor', 'major')


def content_hash(p):
    obj = {k: p[k] for k in FIELDS if k in p}
    s = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(',', ':'))
    return hashlib.sha256(s.encode('utf-8')).hexdigest()[:16]


def load_problems(root=ROOT):
    out = {}
    for f in sorted((root / 'content' / 'problems').glob('*/*/problem.json')):
        p = json.loads(f.read_text(encoding='utf-8'))
        if p['id'] in out:
            sys.exit(f'問題 ID {p["id"]} が重複しています')
        out[p['id']] = p
    return out


def now_iso():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace('+00:00', 'Z')


def valid_iso(s):
    try:
        return dt.datetime.fromisoformat(s.replace('Z', '+00:00')).tzinfo is not None
    except ValueError:
        return False


def load_ledger(path=LEDGER):
    return json.loads(path.read_text(encoding='utf-8'))


def save_ledger(led, path=LEDGER):
    led['hashes'] = dict(sorted(led['hashes'].items()))
    led['problems'] = dict(sorted(led['problems'].items()))
    path.write_text(json.dumps(led, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')


def structure_errors(led):
    """台帳そのものの形の点検"""
    err = []
    if led.get('schema') != 'butsuriba.revisions/1':
        err.append('schema が butsuriba.revisions/1 ではありません')
    for pid, r in led.get('problems', {}).items():
        hist = r.get('history', [])
        majors = [h for h in hist if h.get('level') == 'major']
        if r.get('epoch') != 1 + len(majors):
            err.append(f'{pid}: epoch {r.get("epoch")} が major の回数 + 1（{1 + len(majors)}）と違います')
        if majors and r.get('since') != majors[-1].get('at'):
            err.append(f'{pid}: since が最後の major の at と違います')
        if not majors and 'since' in r:
            err.append(f'{pid}: major が無いのに since があります')
        for h in hist:
            if h.get('level') not in LEVELS:
                err.append(f'{pid}: level {h.get("level")} は minor か major')
            if not valid_iso(h.get('at', '')):
                err.append(f'{pid}: at {h.get("at")} が ISO 8601（タイムゾーンつき）ではありません')
            if not h.get('reason'):
                err.append(f'{pid}: reason（変更の理由）がありません')
        if hist and hist[-1].get('to') != led['hashes'].get(pid):
            err.append(f'{pid}: 最後の変更の to が hashes の値と違います')
        ats = [h['at'] for h in hist if valid_iso(h.get('at', ''))]
        if ats != sorted(ats, key=lambda a: dt.datetime.fromisoformat(a.replace('Z', '+00:00'))):
            err.append(f'{pid}: history が時刻順ではありません')
    return err


def check(problems, led):
    err = structure_errors(led)
    hashes = led.get('hashes', {})
    new = [pid for pid in problems if pid not in hashes]
    changed = [pid for pid, p in problems.items() if pid in hashes and hashes[pid] != content_hash(p)]
    gone = [pid for pid in hashes if pid not in problems]
    gone_rev = [pid for pid in led.get('problems', {}) if pid not in problems]
    return err, new, changed, gone + gone_rev


def record(problems, led, level, ids, reason, at=None, force=False):
    at = at or now_iso()
    if not valid_iso(at):
        sys.exit(f'--at {at} が ISO 8601（タイムゾーンつき）ではありません')
    for pid in ids:
        if pid not in problems:
            sys.exit(f'問題 {pid} が content/problems にありません')
        h = content_hash(problems[pid])
        if level == 'new':
            if pid in led['hashes']:
                sys.exit(f'{pid} は既に台帳にあります（内容を変えたなら minor か major で記録）')
            led['hashes'][pid] = h
            continue
        if pid not in led['hashes']:
            sys.exit(f'{pid} は台帳にありません（新しい問題なら --record new）')
        old = led['hashes'][pid]
        if old == h and not (force and level == 'major'):
            sys.exit(f'{pid} の内容は台帳と同じです（記録することがありません。解説の変更などで版を上げるなら --record major --force）')
        if not reason:
            sys.exit('--reason（変更の理由）を書いてください')
        r = led['problems'].setdefault(pid, {'epoch': 1, 'history': []})
        r['history'].append({'level': level, 'at': at, 'from': old, 'to': h, 'reason': reason})
        if level == 'major':
            r['epoch'] += 1
            r['since'] = at
        led['hashes'][pid] = h


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--record', choices=['minor', 'major', 'new'])
    ap.add_argument('ids', nargs='*')
    ap.add_argument('--reason', default='')
    ap.add_argument('--at')
    ap.add_argument('--init', action='store_true')
    ap.add_argument('--force', action='store_true', help='内容の値が同じでも major を記録する')
    a = ap.parse_args()
    problems = load_problems()
    if a.init:
        if LEDGER.exists():
            sys.exit('content/revisions.json は既にあります')
        save_ledger({'schema': 'butsuriba.revisions/1',
                     'note': '問題の内容の版の台帳。tools/check_revisions.py が書く。hashes は問題ごとの内容の値（解答の形式・問題文・問題の図・答えと入力用の答え）。'
                             'problems は内容を変えた問題の履歴：minor（学習上の意味が変わらない修正。記録はそのまま使う）・major（本質的な改題。epoch を上げ、since より前の記録は旧版として復習・定着度・統計に使わない）。',
                     'hashes': {pid: content_hash(p) for pid, p in problems.items()}, 'problems': {}})
        print(f'台帳を作りました：{len(problems)}問')
        return
    led = load_ledger()
    if a.record:
        if not a.ids:
            sys.exit('問題 ID を指定してください')
        record(problems, led, a.record, a.ids, a.reason, a.at, a.force)
        save_ledger(led)
        print(f'{a.record} として {len(a.ids)}問を記録しました')
        return
    err, new, changed, gone = check(problems, led)
    ok = True
    if err:
        ok = False
        print('台帳の形が正しくありません：'); [print('  ' + e) for e in err]
    if new:
        ok = False
        print(f'台帳に無い問題が {len(new)}問あります：{", ".join(new[:10])}{" ほか" if len(new) > 10 else ""}')
        print('  → 新しい問題なら：python3 tools/check_revisions.py --record new ID ...')
    if changed:
        ok = False
        print(f'内容が台帳と違う問題が {len(changed)}問あります：{", ".join(changed[:10])}{" ほか" if len(changed) > 10 else ""}')
        print('  → 学習上の意味が変わらない修正なら：python3 tools/check_revisions.py --record minor ID ... --reason "…"')
        print('  → 本質的な改題なら：            python3 tools/check_revisions.py --record major ID ... --reason "…"')
    if gone:
        ok = False
        print(f'台帳にあるのに問題データに無い ID が {len(gone)}件あります：{", ".join(sorted(set(gone))[:10])}（ID は消さず、非公開にしてください）')
    if not ok:
        sys.exit(1)
    revised = sum(1 for r in led['problems'].values() if r['epoch'] > 1)
    print(f'内容の版の台帳：{len(problems)}問すべて一致（本質的な改題のある問題 {revised}問・変更の記録 {sum(len(r["history"]) for r in led["problems"].values())}件）')


if __name__ == '__main__':
    main()
