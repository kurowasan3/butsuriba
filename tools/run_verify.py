"""検算スクリプトをまとめて実行する

    python3 tools/run_verify.py ID…          指定した verify/<ID>.py を並列に実行する
    python3 tools/run_verify.py PHY-NUC      前方一致でもよい
    python3 tools/run_verify.py --todo       登録した答えと比べていないスクリプトを、単元ごとの本数つきで一覧する

リポジトリ直下で、scipy・sympy の入った Python で実行する。失敗か時間切れ（60秒）があれば終了コード 1。
「通った」は、照合の入ったスクリプトでだけ「答えと一致した」を意味する。
"""
import collections, glob, os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

IDS = sorted(os.path.basename(f)[:-3] for f in glob.glob('verify/*.py'))
CHECKED = re.compile(r'assert|sys\.exit|raise |import check')


def run(i):
    t = time.time()
    try:
        r = subprocess.run([sys.executable, f'verify/{i}.py'], capture_output=True, text=True, timeout=60)
        e, o = r.returncode, (r.stderr or '').strip().split('\n')[-1][:200]
    except subprocess.TimeoutExpired:
        e, o = '時間切れ', ''
    return i, time.time() - t, e, o


if __name__ == '__main__':
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    if args == ['--todo']:
        todo = [i for i in IDS if not CHECKED.search(open(f'verify/{i}.py', encoding='utf-8').read())]
        for unit, n in collections.Counter(i.rsplit('-', 1)[0] for i in todo).most_common():
            print(n, unit, ' '.join(i.rsplit('-', 1)[1] for i in todo if i.startswith(unit + '-')))
        print('合計', len(todo))
        sys.exit()
    ids = [i for i in IDS if any(i == a or i.startswith(a + '-') for a in args)]
    if not ids:
        sys.exit('当てはまるスクリプトがありません')
    bad = 0
    for i, t, e, o in ThreadPoolExecutor(5).map(run, ids):
        bad += e != 0
        if e != 0 or t > 10:
            print(i, f'{t:.1f}s', e, o)
    print(f'{len(ids)}本中 {len(ids) - bad}本が通りました')
    sys.exit(1 if bad else 0)
