"""Second step to Unreal: the raw meshes of xuat.gd become .glb files (one slot for every stuff), and an Unreal project beside them. python3 goi_glb.py DIR_OF_XUAT PROJECT_DIR [engine version, e.g. 5.7]"""
import json, os, shutil, struct, sys
import numpy as np
src, dst = sys.argv[1], sys.argv[2]; ver = sys.argv[3] if len(sys.argv) > 3 else ''
M = json.load(open(src + '/map.json')); W = M['wide']; out = dst + '/Nguon'; os.makedirs(out, exist_ok=True)
STUFF = ['wood', 'stone', 'cloth', 'metal', 'bark', 'skin', 'straw', 'leather', 'cutstone', 'timber', 'rock', 'mushroom']
def arr(raw, at, kind, wide):
    return np.frombuffer(raw, kind, at[1] // 4, at[0]).reshape(-1, wide) if wide > 1 else np.frombuffer(raw, kind, at[1] // 4, at[0])
tri_all = 0; slots = {}
for no, m in enumerate(M['meshes']):
    V, N, C, U, I, K = [], [], [], [], [], []; base = 0
    for s, p in enumerate(m['parts']):
        raw = open(f'{src}/{no}_{s}.raw', 'rb').read(); n = p['n']
        v = arr(raw, p['v'], '<f4', 3); nn = arr(raw, p['nn'], '<f4', 3) if 'nn' in p else np.tile([0, 1, 0], (n, 1)).astype('<f4')
        c = arr(raw, p['c'], '<f4', 4) if 'c' in p else np.ones((n, 4), '<f4'); u2 = arr(raw, p['u2'], '<f4', 2) if 'u2' in p else np.zeros((n, 2), '<f4')
        u = arr(raw, p['u'], '<f4', 2) if 'u' in p else np.zeros((n, 2), '<f4'); i = arr(raw, p['i'], '<i4', 1) if 'i' in p else np.arange(n)
        if m['kind'] == 'ground': u = np.stack([v[:, 0] / W + .5, v[:, 2] / W + .5], 1).astype('<f4')
        i = i.reshape(-1, 3)[:, [0, 2, 1]]      # the other way round: Godot counts its faces clockwise
        k = np.clip(np.round(u2[i[:, 0], 0]), 0, 11).astype(int) if m['kind'] == 'thing' else np.zeros(len(i), int)
        V.append(v); N.append(nn); C.append(c); U.append(u); I.append(i + base); K.append(k); base += n
    V, N, C, U, I, K = map(np.concatenate, (V, N, C, U, I, K)); l = np.linalg.norm(N, axis=1, keepdims=True); N = np.where(l > 1e-6, N / np.maximum(l, 1e-6), [0, 1, 0]).astype('<f4')
    blob = b''; views, acc, prims, mats = [], [], [], []
    def put(a, comp, typ, n, target, **more):
        global blob
        b = a.tobytes(); views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b), target=target)); acc.append(dict(bufferView=len(views) - 1, componentType=comp, count=n, type=typ, **more)); blob += b + b'\0' * (-len(b) % 4); return len(acc) - 1
    for k in sorted(set(K)):
        f = I[K == k]; used, idx = np.unique(f, return_inverse=True); idx = idx.reshape(-1).astype('<u4'); v = V[used].astype('<f4')
        name = STUFF[k] if m['kind'] == 'thing' else ('grass' if m['kind'] == 'plant' and m['grassy'] > .5 else m['kind']); slots[name] = slots.get(name, 0) + len(f); mats.append(dict(name=name))
        col = np.round(np.clip(C[used], 0, 1) * 255).astype('u1')
        a = dict(POSITION=put(v, 5126, 'VEC3', len(v), 34962, min=v.min(0).tolist(), max=v.max(0).tolist()), NORMAL=put(N[used], 5126, 'VEC3', len(v), 34962), TEXCOORD_0=put(U[used].astype('<f4'), 5126, 'VEC2', len(v), 34962), COLOR_0=put(col, 5121, 'VEC4', len(v), 34962, normalized=True))
        prims.append(dict(attributes=a, indices=put(idx, 5125, 'SCALAR', len(idx), 34963), material=len(mats) - 1)); tri_all += len(f)
    j = json.dumps(dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name=f'm_{no}')], meshes=[dict(name=f'm_{no}', primitives=prims)], materials=mats, accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(blob))])).encode(); j += b' ' * (-len(j) % 4)
    open(f'{out}/m_{no}.glb', 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + blob)
for f in ('ground.png', 'grass.png', 'map.json'): shutil.copy(f'{src}/{f}', out)
here = os.path.dirname(os.path.abspath(__file__)); shutil.copy(here + '/dung_map.py', dst)
json.dump(dict(FileVersion=3, EngineAssociation=ver, Category='', Description='Avalon: one map tried in Unreal', Plugins=[dict(Name='PythonScriptPlugin', Enabled=True), dict(Name='EditorScriptingUtilities', Enabled=True)]), open(dst + '/AvalonThu.uproject', 'w'), indent=1)
os.makedirs(dst + '/Config', exist_ok=True)
open(dst + '/Config/DefaultEngine.ini', 'w').write('[/Script/EngineSettings.GameMapsSettings]\nEditorStartupMap=/Game/Avalon/Willowfield\nGameDefaultMap=/Game/Avalon/Willowfield\n\n[/Script/Engine.RendererSettings]\nr.DynamicGlobalIlluminationMethod=1\nr.ReflectionMethod=1\nr.Shadow.Virtual.Enable=1\nr.GenerateMeshDistanceFields=True\nr.AntiAliasingMethod=4\n\n[/Script/WindowsTargetPlatform.WindowsTargetSettings]\nDefaultGraphicsRHI=DefaultGraphicsRHI_DX12\n')
print(len(M['meshes']), 'glb,', tri_all, 'triangles, slots', slots)
