"""答え欄に出す「答えだけ」を作る（v0.7.4。Lemma と同じく、答えの枠には答えだけを出す）。
   問題データ（content/ の answer.parts）は書き換えない。そこに書いた補足（理由・途中の値・言い換えなど）は、
   アプリでは「答えの表記（問題データ）」と解答・解説で読める。
   ・全角の括弧（…）で言葉が長いもの（補足・理由）は外す
   ・文が2つ以上あるとき、式を含む文を残す。式を含む文がなければ最初の文（結論）だけを残す
   ・式を含む文の中でも、言葉の長い説明の文は外す（式を含む短い文が残るとき）"""
import re

MATH = re.compile(r'\$[^$]*\$|\\\[[\s\S]*?\\\]')


def _mask(t):
    keep = []
    def sub(m):
        keep.append(m.group(0)); return f'\x00{len(keep) - 1}\x00'
    return MATH.sub(sub, t), keep


def _unmask(t, keep):
    return re.sub(r'\x00(\d+)\x00', lambda m: keep[int(m.group(1))], t)


def _words(t):
    """数式・記号・空白を除いた言葉の長さ"""
    return len(re.sub(r'\x00\d+\x00|[\s　，、．。：:;；（）()・→＝=]', '', t))


def drop_notes(m):
    """外側の全角括弧（…）のうち、言葉が 8 文字以上のもの（補足）を外す。数式の中・入れ子の内側は見ない"""
    out, i = [], 0
    while i < len(m):
        if m[i] == '（':
            d, j = 0, i
            while j < len(m):
                if m[j] == '（': d += 1
                elif m[j] == '）':
                    d -= 1
                    if d == 0: break
                j += 1
            if j < len(m) and _words(m[i + 1:j]) >= 8:
                i = j + 1; continue
        out.append(m[i]); i += 1
    return ''.join(out)


EXPLAIN = re.compile(r'説明|理由|なぜ|述べよ|示せ|論じ|どのように|どうなる|どう変わ|考察|根拠|確かめ|判断|ちがい|違い|か．\s*$|か。\s*$')


def asks_explanation(question):
    """小問の問いが、言葉での説明・理由・証明を求めているか（そのときは答えを削らない）"""
    return bool(question and EXPLAIN.search(re.sub(r'\$[^$]*\$', '', question)))


PROOF = re.compile(r'示せ|証明せよ|導け')
ASK_VALUE = re.compile(r'求め|表せ|計算|答えよ|いくら|何倍|何\s*[A-Za-z\u3040-\u30ff]*か|書け|式|値')


def answer_core(tex, question=None):
    """答え欄に出す答え。問いの種類で削り方を変える
       ・証明だけを求める問い → 「証明」（Lemma と同じ）
       ・値・式も求める問い → 式を含む文だけ（説明の文・長い補足は外す）
       ・言葉の説明だけを求める問い → 長い補足（…）を外し、はじめの2文まで"""
    if not tex:
        return tex
    q = re.sub(r'\$[^$]*\$', 'X', question or '')
    if q and PROOF.search(q) and not ASK_VALUE.search(q):
        return '証明'
    if asks_explanation(question) and not ASK_VALUE.search(q):
        m, keep = _mask(tex)
        m = drop_notes(m)
        sents = [x for x in re.split(r'(?<=[．。])', m) if x.strip()]
        return _unmask(''.join(sents[:2]).strip(), keep) or tex
    m, keep = _mask(tex)
    m = drop_notes(m)
    sents = [s for s in re.split(r'(?<=[．。])', m) if s.strip()]
    if len(sents) > 1:
        with_math = [s for s in sents if '\x00' in s]
        if with_math:
            short = [s for s in sents if ('\x00' in s and _words(s) <= 24) or ('\x00' not in s and _words(s) <= 10)]
            sents = short if any('\x00' in s for s in short) else with_math[:1]
        else:
            sents = sents[:1]
    out = ''.join(sents).strip()
    out = re.sub(r'\s*[，、]\s*$', '', out)
    # 答えだけの1文の末の「．」は要らない（Lemma の答え欄にそろえる）
    out = re.sub(r'(\x00\d+\x00)\s*．$', r'\1', out)
    return _unmask(out, keep).strip() or tex
