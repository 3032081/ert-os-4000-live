"""Check a translated file before it is delivered: python3 tools/check_translation.py docs/translate/src/full-01.json docs/translate/out/th/full-01.json th
Exit code 0 = may be delivered. Anything printed as BAD must be corrected first."""
import json, re, sys
S = {'ru': 'Ѐ-ӿ', 'uk': 'Ѐ-ӿ', 'el': 'Ͱ-Ͽἀ-῿', 'hi': 'ऀ-ॿ', 'th': '฀-๿', 'fa': '؀-ۿ', 'ur': '؀-ۿ', 'zh': '一-鿿', 'ja': '぀-ヿ一-鿿', 'ko': '가-힣'}
src, out, lang = json.load(open(sys.argv[1], encoding='utf-8')), json.load(open(sys.argv[2], encoding='utf-8')), sys.argv[3]; help_ = 'help' in sys.argv[1]; bad = 0
def no(k, why):
    global bad; bad += 1; print('BAD', why, '|', k[:90], '|', str(out.get(k))[:90])
words = lambda t: re.findall(r'[A-Za-z]{4,}', t)
for k, v in src.items():
    en = v if help_ else k; t = out.get(k)
    if not t or not str(t).strip(): no(k, 'missing'); continue
    if sorted(re.findall(r'\{\}|\d+(?:[.,]\d+)?', en)) != sorted(re.findall(r'\{\}|\d+(?:[.,]\d+)?', t)): no(k, 'numbers or {} differ')
    if re.search('[٠-٩۰-۹०-९๐-๙]', t): no(k, 'digits must be 0-9')
    if t.strip() == en.strip() and len(words(en)) > 1: no(k, 'still English')
    elif len(en) > 12 and en in t: no(k, 'the English text stands inside the translation')
    if lang in S and len(words(en)) > 2 and not re.search(f'[{S[lang]}]', t): no(k, 'not written in the script of the language')
    if lang in S and len(words(en)) > 3 and len([w for w in words(t) if w in words(en) and w.islower()]) > max(1, .25 * len(words(en))): no(k, 'mostly English')
    if lang in S and re.search(f'[a-z][{S[lang]}]|[{S[lang]}][a-z]{{3,}}', t): no(k, 'half of a word is English')
    if lang not in ('fa', 'ur') and re.search('[؀-ۿ]', t): no(k, 'Arabic letters')
for k in out:
    if k not in src: no(k, 'key that is not in the source')
v = [t for t in out.values() if isinstance(t, str) and len(t) > 25]
if len(v) - len(set(v)) > max(3, len(v) * .03): bad += 1; print('BAD many translations are the same')
print('lines', len(src), 'bad', bad); sys.exit(bool(bad))
