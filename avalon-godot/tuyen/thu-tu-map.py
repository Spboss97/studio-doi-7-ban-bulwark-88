"""The order in which the maps are looked over: writes THU-TU-MAP.md and Thu-tu-map.html (ticks and notes stay in the browser). python3 tuyen/thu-tu-map.py"""
import json, os, re, html
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
J = lambda f: json.load(open('maps/%s.json' % f, encoding='utf-8'))
lands, an, sky = J('danh-sach'), J('an'), J('troi')
foe = open('scripts/foe.gd', encoding='utf-8').read(); names = json.loads(re.search(r'const NAMES := (\[.*?\])', foe)[1]); land = json.loads(re.search(r'const BY_LAND := (\[.*?\])', foe)[1])
riv = open('scripts/rival.gd', encoding='utf-8').read(); homes = {k: int(v) for k, v in re.findall(r'"(c\d\d-m\d\d)": (\d+)', re.search(r'const HOMES := \{.*?\}', riv)[0])}; who = re.findall(r'^\s*\["([^"]+)"', riv[riv.index('const WHO'):], re.M)[:10]; assert len(who) == 10, who
def hour(g): return '%d:%02d' % (int(g), round(g % 1 * 60))
rows = []; n = 0; new = 0
for c, l in enumerate(lands, 1):
    part = []
    for i, m in enumerate(l['maps'], 1):
        n += 1; k = m['key']; s = sky[k]; what = 'Trại' if i == 1 else 'Sân trùm: ' + names[land[c - 1] - 1] if i == 10 else 'Bãi săn'
        if k in homes: what += ', trùm phụ ' + who[homes[k] - 1]
        part.append([n, k, m['name'], what, hour(s['gio']), s['y'], 'trai' if i == 1 else 'trum' if i == 10 else 'phu' if k in homes else ''])
        late = 0      # the old hundred keep their numbers; a new map takes the number of the one it is entered from, and a letter
        for a, q in an.items():
            if q['host'] == k: late += 1; new += 1; part.append(['%d%s' % (n, 'ABC'[late - 1]), a, q['name'], 'Map ẩn, vào từ %s%s' % (m['name'], '' if q['quai'] else ', yên bình'), hour(sky[a]['gio']), q['hint'], 'an'])
    rows.append((c, l['name'], part))
ends = re.findall(r'"(mo-dau-[a-z-]+)": \["([^"]+)", "([^"]+)", (\d+)', open('scripts/land.gd', encoding='utf-8').read()); assert len(ends) == 2
for k, name, what, c in ends:      # the village before the first map, the castle after the hundredth
    first = c == '1'; it = ['Đầu' if first else 'Cuối', k, name, what + (', dẫn vào map 1' if first else ', trùm cuối Vua Không Tên, tới từ map 100'), hour(sky[k]['gio']), sky[k]['y'], 'trai' if first else 'trum']
    rows[int(c) - 1][2].insert(0 if first else len(rows[int(c) - 1][2]), it); new += 1
md = ['# Thứ tự %d map để kiểm tra' % (n + new), '', '100 map cũ giữ nguyên thứ tự, số 1 đến 100. Làng Chài đứng trước map 1, Hắc Thành sau map 100. 20 map mới xen kẽ: 2A là map mới vào từ map 2. Mở `Chon-map.bat`, chọn chương, chọn map. Map ẩn chỉ mở từ lối trong map chính cho đến khi tìm ra.', '', 'Bản có ô đánh dấu và chỗ ghi lỗi: `Thu-tu-map.html`.', '']
for c, nm, p in rows: md += ['## Chương %d · %s' % (c, nm), '', '| Số | Map | Tệp | Là gì | Giờ | Phải thấy được |', '|---|---|---|---|---|---|'] + ['| %s | %s | `%s` | %s | %s | %s |' % (r[0], r[2], r[1], r[3], r[4], r[5]) for r in p] + ['']
open('THU-TU-MAP.md', 'w', encoding='utf-8').write('\n'.join(md))
e = html.escape; body = ''
for c, nm, p in rows:
    body += '<section id="c%d"><h2><span>Chương %d</span> %s <em data-c="%d"></em></h2>' % (c, c, e(nm), c)
    for r in p: body += '<article class="%s" data-k="%s" data-c="%d" data-n="%s" data-t="%s"><b class="so">%s</b><div class="ten"><strong>%s</strong><small>%s · %s</small><p>%s</p></div><div class="nut"><button data-v="tot">Đạt</button><button data-v="loi">Có lỗi</button></div><textarea rows="2" placeholder="Lỗi gì, ở chỗ nào trên map"></textarea></article>' % (r[6], r[1], c, r[0], e(r[2], True), r[0], e(r[2]), e(r[3]), r[4], e(r[5]))
    body += '</section>'
page = '''<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Thứ tự kiểm tra map Avalon</title><style>
:root{color-scheme:dark;--n:#17130f;--o:#211b15;--v:#4a3b28;--c:#ece2cf;--m:#a99a82;--d:#d9a650;--t:#7dc383;--l:#e8836b}*{box-sizing:border-box}body{margin:0;background:var(--n);color:var(--c);font:16px/1.5 system-ui,"Segoe UI",sans-serif}
header{position:sticky;top:0;z-index:2;background:var(--n);border-bottom:1px solid var(--v);padding:14px 20px}header>div,main{max-width:980px;margin:0 auto}h1{font:700 25px/1.2 Georgia,serif;margin:0 0 8px}nav{display:flex;flex-wrap:wrap;gap:6px;align-items:center}nav a,button{font:inherit;font-size:14px;color:var(--c);background:var(--o);border:1px solid var(--v);border-radius:5px;padding:5px 11px;text-decoration:none;cursor:pointer}nav a:hover,button:hover{border-color:var(--d)}:focus-visible{outline:2px solid var(--d);outline-offset:2px}#chep{background:var(--d);color:#1c1408;border-color:var(--d);font-weight:600;margin-left:auto}
#tong{color:var(--m);font-size:14px;margin:8px 0 0;font-variant-numeric:tabular-nums}main{padding:8px 20px 80px}section{scroll-margin-top:150px}h2{font:700 22px Georgia,serif;margin:36px 0 10px;display:flex;gap:10px;align-items:baseline;flex-wrap:wrap}h2 span{color:var(--d)}h2 em{font:14px system-ui;color:var(--m);margin-left:auto}
article{display:grid;grid-template-columns:54px 1fr auto;gap:4px 14px;padding:12px 0;border-top:1px solid #33291d}.so{font:700 20px Georgia,serif;color:var(--m);text-align:right;font-variant-numeric:tabular-nums}.ten strong{font-size:17px}.ten small{display:block;color:var(--m)}.ten p{margin:3px 0 0;font-size:15px;color:#cdbfa8}.an{padding-left:46px}.trum strong{color:var(--l)}.trai strong{color:var(--d)}.phu strong{color:#c99cf0}.nut{display:flex;gap:6px;align-items:flex-start}
textarea{display:none;grid-column:2/4;background:var(--o);color:var(--c);border:1px solid var(--l);border-radius:5px;padding:8px;font:inherit;width:100%}article[data-s=loi] textarea{display:block}article[data-s=tot] [data-v=tot]{background:var(--t);border-color:var(--t);color:#10200f}article[data-s=loi] [data-v=loi]{background:var(--l);border-color:var(--l);color:#2a0f08}article[data-s=tot] .so{color:var(--t)}article[data-s=loi] .so{color:var(--l)}
@media(max-width:620px){article{grid-template-columns:34px 1fr}.nut,textarea{grid-column:2}.an{padding-left:16px}section{scroll-margin-top:210px}}</style></head><body><header><div><h1>Thứ tự kiểm tra SOMAP map</h1><nav>NAV<button id="chep">Chép danh sách lỗi</button></nav><p id="tong"></p></div></header><main><p>100 map cũ giữ nguyên thứ tự. Làng Chài đứng trước map 1, Hắc Thành sau map 100. Map mới xen kẽ: 2A là map mới, vào từ map 2. Bấm “Có lỗi” rồi ghi vài chữ; xong thì chép danh sách và dán cho Chủ Tọa. Dấu được giữ trong trình duyệt này.</p>BODY</main><script>
const K='avalon-map',A=[...document.querySelectorAll('article')];let D={};try{D=JSON.parse(localStorage.getItem(K))||{}}catch(e){}
function save(){try{localStorage.setItem(K,JSON.stringify(D))}catch(e){}show()}
function show(){let t=0,l=0,C={};for(const a of A){const d=D[a.dataset.k]||{};a.dataset.s=d.s||'';C[a.dataset.c]=(C[a.dataset.c]||0)+(d.s?1:0);t+=d.s=='tot';l+=d.s=='loi'}for(const e of document.querySelectorAll('h2 em'))e.textContent=(C[e.dataset.c]||0)+' / '+A.filter(a=>a.dataset.c==e.dataset.c).length+' đã xem';document.getElementById('tong').textContent='Đạt '+t+', có lỗi '+l+', còn '+(A.length-t-l)+' map chưa xem'}
for(const a of A){const k=a.dataset.k,x=a.querySelector('textarea');x.value=(D[k]||{}).g||'';x.oninput=()=>{D[k]={...D[k],g:x.value};save()};for(const b of a.querySelectorAll('button'))b.onclick=()=>{const v=b.dataset.v,d=D[k]||{};D[k]={...d,s:d.s==v?'':v};save();if(D[k].s=='loi')x.focus()}}
document.getElementById('chep').onclick=async e=>{const s=A.filter(a=>a.dataset.s=='loi').map(a=>a.dataset.n+'. '+a.dataset.t+' ('+a.dataset.k+'): '+((D[a.dataset.k]||{}).g||'chưa ghi')).join('\\n')||'Chưa có lỗi nào.';const b=e.target;try{await navigator.clipboard.writeText(s);b.textContent='Đã chép'}catch(x){prompt('Chép đoạn này:',s)}setTimeout(()=>b.textContent='Chép danh sách lỗi',1500)};show()</script></body></html>'''
open('Thu-tu-map.html', 'w', encoding='utf-8').write(page.replace('SOMAP', str(n + new)).replace('NAV', ''.join('<a href="#c%d">%d</a>' % (r[0], r[0]) for r in rows)).replace('BODY', body)); print(n, new, who)
