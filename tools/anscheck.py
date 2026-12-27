"""検算スクリプト（verify/<ID>.py）から、登録した答え（problem.json の grading）と計算結果を比べる。

使い方（verify/PHY-XXX-001.py の最後に）:
    import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
    from anscheck import check
    check(__file__, [
        ('1', 'v_1', v1),            # (小問, 欄のラベル。ラベルの無い欄は番号 1,2,…, 計算した値か SymPy の式)
        ('2', 1, 0.35),
    ], vals={m: 1.3, 'g': 9.8},      # 文字の値。式はこの値で数にして比べる。辞書のリストなら全部の組で比べる
       tol=1e-6,                     # 相対誤差。答えが丸めた数値のときは 5e-3 など
       skip={('3', 'T'): '理由'})    # 比べない欄は理由を書く。書かずに残すと失敗する（記述・不等式は自動で除く）

文字 e（反発係数・電気素量）は vals に入れると普通の文字として読む。入れなければネイピア数。
答えの側は採点器と同じ読み方をするので、答えを変えると検算も失敗する。単位は答えの欄の単位で渡す。
"""
import json, math, pathlib, re, subprocess

GREEK = dict(alpha='α', beta='β', gamma='γ', delta='δ', epsilon='ε', eta='η', theta='θ', kappa='κ', lamda='λ', lam='λ', mu='μ', nu='ν',
             rho='ρ', sigma='σ', tau='τ', phi='φ', psi='ψ', omega='ω', Delta='Δ', Phi='Φ', Omega='Ω', **{'lambda': 'λ'})
ROOT = pathlib.Path(__file__).resolve().parents[1]


def _name(s):
    s = re.sub(r"^([^\W\d_]+'*)(\d+)$", r'\1_\2', str(s))     # v0 → v_0
    head, _, sub = s.partition('_')
    n = GREEK.get(head.rstrip("'"), head.rstrip("'")) + '′' * (len(head) - len(head.rstrip("'")))
    return n + ('_' + sub if sub else '')


def _num(v, vals):
    if hasattr(v, 'subs'):
        v = v.subs(vals)
        if getattr(v, 'free_symbols', None):
            raise AssertionError(f'値の無い文字が残っています：{v.free_symbols}')
        v = v.evalf(30)
    elif callable(v):
        v = v(vals)
    return float(v)


def check(script, items, vals=None, tol=1e-6, skip=None):
    pid = pathlib.Path(script).stem
    sets = vals if isinstance(vals, list) else [vals or {}]
    js = [{_name(k): float(v) for k, v in s.items()} for s in sets]
    r = subprocess.run(['node', str(ROOT / 'tools' / 'eval_answers.mjs')], input=json.dumps({'id': pid, 'sets': js}), capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-400:]
    fields = json.loads(r.stdout)
    skip = {(str(a), b): why for (a, b), why in (skip or {}).items()}
    find = lambda part, key: [f for f in fields if f['part'] == str(part) and key in (f['label'], f['no'])]
    done, bad = set(), []
    for part, key, got in items:
        hit = find(part, key)
        assert len(hit) == 1, f'{pid} ({part}) に欄「{key}」が{len(hit)}個あります：' + str([(f["part"], f["label"], f["no"]) for f in fields])
        f = hit[0]
        done.add((f['part'], f['no']))
        assert f.get('values'), f'{pid} ({part}) {key} は比べられない欄です（{f["kind"]}）'
        gs = list(got) if isinstance(got, (list, tuple)) else [got]
        for s, want in zip(sets, f['values']):
            assert None not in want, f'{pid} ({part}) {key}：値の無い文字があります {f["vars"]}'
            have = [_num(g, s) for g in gs]
            if f['kind'] == 'set':
                have, want = sorted(have), sorted(want)
            if f['kind'] == 'ratio':
                have, want = [h / have[0] for h in have], [w / want[0] for w in want]
            scale = max(map(abs, want))
            if len(have) != len(want) or not all(math.isfinite(h) and abs(h - w) <= tol * (abs(w) or scale or 1) for h, w in zip(have, want)):
                bad.append(f'({part}) {key}：計算 {have}  答え {want}  （{f["src"]}）')
    for (a, b), why in skip.items():
        assert why and len(find(a, b)) == 1, f'{pid} の skip ({a}) {b} が正しくありません'
        done.add((a, find(a, b)[0]['no']))
    left = [f'({f["part"]}) {f["label"] or f["no"]}' for f in fields if f['kind'] in ('expr', 'tuple', 'set', 'ratio') and (f['part'], f['no']) not in done]
    assert not bad, f'{pid}：答えと違います\n  ' + '\n  '.join(bad)
    assert not left, f'{pid}：比べていない欄があります：' + '、'.join(left)
    print(f'{pid}：答えの {len(items)} 欄と一致（値の組 {len(sets)}、比べない欄 {len(skip)}）')
