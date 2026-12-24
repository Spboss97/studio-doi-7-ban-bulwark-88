"""Everything there is about each chapter on one page, put together from the game's own files: THONG-TIN-TUNG-CHUONG.md. Run again when they change."""
import json, os, re
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
R = lambda p: open(p).read()
J = lambda p: json.loads(R(p))
cell = lambda l: [c.strip() for c in l.strip().strip('|').split(' | ')]
mo, phu, an, tp, cast = R('COT-TRUYEN-MO-DAU.md'), R('COT-TRUYEN-PHU.md'), R('COT-TRUYEN-AN.md'), R('TRUM-PHU.md'), R('scripts/cast.gd')
plain = lambda s: re.sub(r'\s*\*\*\[(chủ|cũ|mới)\]\*\*', '', s)
sec6 = mo[mo.index('## 6. Mười mảnh'):mo.index('## 7. ')]
main = {int(m[1]): cell(m[0]) for m in re.finditer(r'^\| (\d+) .*$', sec6, re.M)}
tales = {int(m[1]): cell(m[0]) for m in re.finditer(r'^\| (\d+) .*$', an[an.index('## Từng chương'):an.index('## Mười nhiệm vụ ẩn')], re.M)}
hid = {int(m[1]): cell(m[0]) for m in re.finditer(r'^\| (\d+) .*$', an[an.index('## Mười nhiệm vụ ẩn'):], re.M)}
kinds = {m[0]: (m[1], m[2]) for m in re.findall(r'"(\w+)": \["([^"]+)", "([^"]+)"\]', cast[cast.index('const KINDS'):cast.index('const CLANS')])}
clans = re.findall(r'"([^"]+)"', cast[cast.index('const CLANS'):].split('\n')[0])
q = J('maps/quai.json'); hidden = J('maps/an.json')
out = ['# Nội dung và thông tin từng chương', '', 'Ghép tự động từ dữ liệu game bằng `tuyen/thong_tin_chuong.py`. Tài liệu này lộ hết bí mật, chỉ dành cho người làm game. Danh sách map là bản **đang có trong game**, chưa phải 100 map mới đang chờ duyệt.', '']
for n in range(1, 11):
    m, p, v = main[n], q['choi']['chuong'][str(n)], q['vung'][str(n)]
    king = 'Kẻ Gác Cổng (Vua Không Tên chờ ở Hắc Thành sau map 100)' if n == 10 else m[1]
    out += ['## Chương ' + re.sub(r'^(\d+) ', r'\1: ', m[0]), '', '**Trùm chương:** ' + king, '', '**Truyện chính:** ' + (plain(m[2]) if n < 10 else 'Cai qua cổng, trở lại đúng mảnh sân ở Hắc Thành và đánh trận cuối') + '.', '']
    if n < 10: out += ['**Mảnh ký ức sau khi thắng:** ' + plain(m[3]), '']
    out += ['### Trùm phụ', '', re.sub(r'^## \d+\. (.+)$', r'**\1**', re.search(r'^## %d\. .*?(?=^## |\Z)' % n, tp, re.M | re.S)[0].strip(), flags=re.M).replace('\n---', ''), '']
    out += ['### Quái', '', 'Tộc chính: %s. Số quái mỗi map: %d đến %d.' % (', '.join(clans[i] for i in v['toc']), *p['so']), '', '| Quái | Cách đánh |', '|---|---|'] + ['| %s | %s |' % kinds[k] for k in v['loai']] + ['']
    out += ['### Mười map đang có', ''] + ['%d. %s' % (i, J('maps/c%02d-m%02d.json' % (n, i))['name']) for i in range(1, 11)] + ['', '### Map ẩn', '']
    out += ['- **%s:** %s' % (h['name'], h['hint']) for k, h in hidden.items() if k.startswith('c%02d-' % n)] + ['', '- Người kể: %s. %s' % (tales[n][2], tales[n][3]), '- Nhiệm vụ ẩn **%s:** %s.' % (hid[n][1], hid[n][2]), '', '### Nhiệm vụ phụ', '', '| Nhiệm vụ | Ở đâu, ai nhờ | Phải làm | Truyện hé ra |', '|---|---|---|---|']
    s = phu[phu.index('## Chương %d:' % n):].split('\n## ')[0]
    for l in s.split('\n'):
        if l.startswith('| **'):
            c = cell(l); a, _, who = c[1].partition(', ')
            k = re.match(r'c(\d\d)-m(\d\d)$', a); a = J('maps/%s.json' % a)['name'] if k else a
            out.append('| %s | %s, %s | %s | %s |' % (re.sub(r' `[^`]+`', '', c[0]), who.strip('`') if '`' not in who else 'người trong thành', a, re.sub(r' \([^)]*\)$', '', c[2]), c[4]))
    out.append('')
open('THONG-TIN-TUNG-CHUONG.md', 'w').write('\n'.join(out)); print(len(out), 'lines')
