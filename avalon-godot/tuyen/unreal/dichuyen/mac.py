"""Dress Cai: his base clothes with some of them changed for things of trang_bi.py.
python mac.py BASE_DIR THINGS_DIR OUT_DIR giap_tam,mu_sat,...   -> OUT_DIR ready for vay.py (then cham.py and san.gd)"""
import sys, os, json, struct, glob
B, T, O, L = sys.argv[1:5]; HIDES = dict(gear_chest=('gear_chest', 'gear_shoulders')); NOSCARF = ('mu_tru', 'mu_gac', 'giap_tam', 'giap_bang', 'giap_vua', 'giap_vay')
os.makedirs(O, exist_ok=True); [os.remove(f) for f in glob.glob(O + '/gear_*.glb') + glob.glob(O + '/toc.raw') if os.path.islink(f)]
def link(a, b): (os.remove(b) if os.path.lexists(b) else None); os.symlink(os.path.abspath(a), b)
def head(f): d = open(f, 'rb'); d.seek(12); n = struct.unpack('<I', d.read(4))[0]; d.read(4); return json.loads(d.read(n))['extras']
for f in glob.glob(B + '/*.png') + glob.glob(B + '/*.jpg') + [B + '/body.glb']: link(f, O + '/' + os.path.basename(f))
new, drop, light = {}, {'gear_strap'}, None
for id in L.split(','):
    f = '%s/%s.glb' % (T, id); e = head(f); new[e['slot']] = f; drop.update(HIDES.get(e['slot'], (e['slot'],))); drop.update(['gear_scarf'] if id in NOSCARF else [])
    if light is None and e.get('light') and str(e['light']).lower() not in ('ffffff', '#ffffff'): light = e['light']
    if os.path.exists(f[:-4] + '.toc'): link(f[:-4] + '.toc', O + '/toc.raw')
for f in glob.glob(B + '/gear_*.glb'):
    if os.path.basename(f)[:-4] not in drop: link(f, O + '/' + os.path.basename(f))
for s, f in new.items(): link(f, '%s/%s.glb' % (O, s))
json.dump(dict(light=light or 'ffffff', things=L.split(',')), open(O + '/bo.json', 'w')); print(O, sorted(os.path.basename(f) for f in glob.glob(O + '/gear_*.glb')))
