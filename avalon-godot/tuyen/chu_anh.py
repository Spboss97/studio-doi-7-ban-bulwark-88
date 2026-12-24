"""The book of all that is written in the game but is no name: Vietnamese as it stands in the scripts and maps -> English as it is shown (maps/anh/giao-dien.json). The names stand in maps/ten.json (ten_rieng.py).
python3 tuyen/chu_anh.py            tells what is written in Vietnamese and has no English yet; ends with CHU OK or a list
python3 tuyen/chu_anh.py them FILE  adds lines "Vietnamese|English" from FILE to the book
While the game is being made it runs in English; TranslationServer.set_locale("vi") shows the Vietnamese again."""
import re, glob, json, sys, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); BOOK = 'maps/anh/giao-dien.json'
V = re.compile('[ăâđêôơưàảãáạằẳẵắặầẩẫấậèẻẽéẹềểễếệìỉĩíịòỏõóọồổỗốộờởỡớợùủũúụừửữứựỳỷỹýỵ]', re.I)
def literals(s):
    i = 0; n = len(s)
    while i < n:
        c = s[i]
        if c == '#': j = s.find('\n', i); i = n if j < 0 else j
        elif c in '"\'':
            q = s[i:i+3] if s[i:i+3] in ('"""', "'''") else c; j = i + len(q)
            while s[j:j+len(q)] != q: j += 2 if s[j] == '\\' else 1
            yield s[i+len(q):j].replace('\\n', '\n').replace('\\"', '"'); i = j + len(q)
        else: i += 1
def load(f): return json.load(open(f, encoding='utf8'))
def written():
    for f in sorted(glob.glob('scripts/*.gd')):
        if not re.search('trial|names.gd$', f): yield from ((f, t) for t in literals(open(f, encoding='utf8').read()))
    def walk(o):
        for v in o.values() if isinstance(o, dict) else o if isinstance(o, list) else ():
            if isinstance(v, str): yield v
            else: yield from walk(v)
    for f in sorted(glob.glob('maps/**/*.json', recursive=True)):
        if '/anh/' not in f and not f.endswith('ten.json'): yield from ((f, t) for t in walk(load(f)))
def missing():
    en = {}; [en.update(load(f)) for f in glob.glob('maps/anh/*.json')]; T = load('maps/ten.json'); names = {**T['trong_cau'], **T['mot_minh']}; seen = set(); out = []
    fit = [re.compile('^' + re.sub(r'%[.\d]*[dfs]', '.+', re.escape(k).replace('\\%', '%')) + '$', re.S) for k in en if '%s' in k and len(k) > 7]
    def have(t):
        s = re.sub(r'^(Hồi|Chương) \d+', r'\1 %d', t.strip())
        if not V.search(s) or s in en or t in en or s in names or s.removeprefix('Cai: ') in en: return True
        p = re.split(r' · |\n', s); return len(p) > 1 and all(have(x) for x in p)
    for f, t in written():
        if t not in seen and not have(t): seen.add(t); out.append((f, t))
    return out
if __name__ == '__main__':
    if len(sys.argv) > 2:
        b = load(BOOK) if os.path.exists(BOOK) else {}
        for l in open(sys.argv[2], encoding='utf8'):
            if '|' in l: k, v = l.rstrip('\n').split('|', 1); b[k.replace('\\n', '\n').replace('\\"', '"')] = v.replace('\\n', '\n').replace('\\"', '"')
        json.dump(b, open(BOOK, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    m = missing(); [print(f, '|', t.replace('\n', '\\n')) for f, t in m[:60]]; print('CHU OK' if not m else '%d without English' % len(m)); sys.exit(bool(m))
