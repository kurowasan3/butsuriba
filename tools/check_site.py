"""公開中のサイト（GitHub Pages）のファイルが origin/main と同じかを調べる

    python3 tools/check_site.py [図などの追加のパス…]

先に git fetch する。data・js・css・index.html・sw.js・manifest を比べる。1つでも違えば終了コード 1。
"""
import re, subprocess, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

URL = 'https://kurowasan3.github.io/butsuriba/'
git = lambda *a: subprocess.run(['git', *a], capture_output=True, check=True).stdout
names = git('ls-tree', '-r', '--name-only', '-z', 'origin/main', '--', 'data', 'js', 'css', 'index.html', 'sw.js', 'manifest.webmanifest').decode().split('\0')
files = [f for f in names if re.search(r'\.(json|js|css|html|webmanifest)$', f)] + sys.argv[1:]


def one(f):
    try:
        got = urllib.request.urlopen(f'{URL}{urllib.parse.quote(f)}?x={time.time_ns()}', timeout=30).read()
    except Exception as e:
        return f'取得失敗 {f} {e}'
    return None if got == git('show', f'origin/main:{f}') else f'違う {f}'


bad = [r for r in ThreadPoolExecutor(6).map(one, files) if r]
print('\n'.join(bad[:20] + [f'{len(files)}ファイル中 {len(files) - len(bad)} が一致']))
sys.exit(1 if bad or not files else 0)
