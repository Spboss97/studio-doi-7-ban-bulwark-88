"""Vải thật, thả rơi bằng Blender. Hai nửa trong một tệp:
- người nặn gọi drape(tên, vải, thân): lưới vải được thả lên thân trong Blender rồi trả về; kết quả cất ở nan/vai/TÊN.npz, nên ai không có Blender vẫn nặn lại được y như cũ.
- Blender chạy chính tệp này (python có gói bpy): BPY=/đường/dẫn/python python3 lunet.py
Tọa độ như trong game: y lên trên, mặt nhìn về +z, mét."""
import sys, os, json, hashlib, subprocess, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))


def drape(name, cloths, body, **o):
    """cloths: danh sách dict(g=lưới (hàng, cột, 3), pin=(hàng, cột) 0..1, closed=vòng kín, frames, ...); tấm sau rơi lên tấm trước. body: (điểm, mặt)."""
    f = os.path.join(HERE, 'vai', name + '.npz'); key = hashlib.md5()
    for c in cloths: key.update(np.round(c['g'], 4).tobytes()); key.update(np.round(c['pin'], 3).tobytes()); key.update(json.dumps({k: v for k, v in c.items() if k not in ('g', 'pin')}, sort_keys=True).encode())
    key = key.hexdigest(); old = np.load(f) if os.path.exists(f) else None; py = os.environ.get('BPY')
    if old is not None and (str(old['key']) == key or not py):
        if str(old['key']) != key: print('vải của', name, 'không khớp với lần thả trước; đặt BPY để thả lại')
        return [old['g%d' % i].astype(float) for i in range(len(cloths))]
    if not py: raise SystemExit('Cần Blender để thả vải lần đầu: BPY=/đường/dẫn/python (đã cài gói bpy)')
    with tempfile.TemporaryDirectory() as d:
        a, b = d + '/in.npz', d + '/out.npz'; q = {}
        for i, c in enumerate(cloths): q['g%d' % i] = c['g']; q['p%d' % i] = c['pin']; q['o%d' % i] = json.dumps({k: v for k, v in c.items() if k not in ('g', 'pin')})
        np.savez(a, n=len(cloths), bv=body[0], bf=body[1], **q); subprocess.run([py, os.path.abspath(__file__), a, b], check=True); r = np.load(b); out = [r['g%d' % i] for i in range(len(cloths))]
    os.makedirs(os.path.dirname(f), exist_ok=True); np.savez_compressed(f, key=key, **{'g%d' % i: np.round(g, 4).astype('f4') for i, g in enumerate(out)}); return out


def _blender(a, b):
    import bpy, time
    z = np.load(a); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.gravity = (0, -9.81, 0); sc.render.fps = 25; res = {}

    def mesh(n, v, f): m = bpy.data.meshes.new(n); m.from_pydata(v.tolist(), [], f.tolist()); m.update(); o = bpy.data.objects.new(n, m); sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o; return o

    def solid(o, thick=.006): o.modifiers.new('c', 'COLLISION'); o.collision.thickness_outer = thick; o.collision.thickness_inner = .02; o.collision.cloth_friction = 2.; o.collision.use_culling = False; o.collision.use_normal = False
    solid(mesh('than', z['bv'], z['bf']))
    for i in range(int(z['n'])):
        g, pin, o = z['g%d' % i], z['p%d' % i], json.loads(str(z['o%d' % i])); R, C = g.shape[:2]; closed = o.get('closed', False); n = C - 1 if closed else C; v = g[:, :n].reshape(-1, 3); r, c = np.meshgrid(np.arange(R - 1), np.arange(C - 1), indexing='ij'); k = lambda r_, c_: r_ * n + c_ % n; f = np.stack([k(r, c), k(r, c + 1), k(r + 1, c + 1), k(r + 1, c)], -1).reshape(-1, 4)
        ob = mesh('vai%d' % i, v, f); vg = ob.vertex_groups.new(name='pin'); w = pin[:, :n].ravel(); [vg.add([int(j)], float(w[j]), 'REPLACE') for j in np.nonzero(w > 0)[0]]
        m = ob.modifiers.new('cloth', 'CLOTH'); s = m.settings; s.quality = o.get('quality', 5); s.mass = o.get('mass', .25); s.tension_stiffness = s.compression_stiffness = o.get('stiff', 18.); s.shear_stiffness = o.get('shear', 8.); s.bending_stiffness = o.get('bend', .4); s.air_damping = o.get('air', 1.5); s.vertex_group_mass = 'pin'; s.pin_stiffness = 1.; k_ = m.collision_settings; k_.distance_min = o.get('gap', .006); k_.collision_quality = 2; k_.use_self_collision = o.get('self', False); k_.self_distance_min = .003
        N = o.get('frames', 70); m.point_cache.frame_start = 1; m.point_cache.frame_end = N; t = time.time()
        for q in range(1, N + 1):
            sc.frame_set(q)
            if q % 10 == 0: print('  khung', q, '%.0f s' % (time.time() - t), flush=True)
        e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); p = np.empty(len(v) * 3, 'f4'); e.vertices.foreach_get('co', p); p = p.reshape(R, n, 3); out = np.concatenate([p, p[:, :1]], 1) if closed else p; res['g%d' % i] = out; print('vải %d: %d điểm, %d khung, %.0f s, xê dịch %.3f m' % (i, len(v), N, time.time() - t, np.abs(out - g).max()), flush=True)
        ob.modifiers.remove(m); ob.data.vertices.foreach_set('co', p.ravel()); ob.data.update(); solid(ob, .009); sc.frame_set(1)
    np.savez(b, **res)


if __name__ == '__main__' and len(sys.argv) == 3: _blender(sys.argv[1], sys.argv[2])
