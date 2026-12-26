"""The furnished houses of Oakheart, its shops, tavern, ruins, stalls (Nguon/nha.json, nha_*.glb out of nha_trong.py) and its farm (Nguon/dong.json, out of dong.py) laid into Amber Vale. Inside Unreal; go(say, stages...).
Stages: stuffs, farm_stuffs, bodies (or ('bodies', name...)), farm_bodies, nha, dong."""
import json, math, os, sys, time, traceback
import unreal
import chat, nhap, dung_rung as d, dung_rong as R
from dung_rung import lib, actors, levels, V, P, put, folder, clear, spawn, dress, body, NAN, SRC, HERE
say = print; CUA = '/Game/Rung/Cua/BP_Cua'; ML = unreal.MathLibrary
mat = lambda n: lib.load_asset(chat.HOME + '/' + n)
H = lambda: json.load(open(SRC + '/nha.json')); G = lambda: json.load(open(SRC + '/dong.json'))
def stuffs(): nhap.surfaces(say); chat.noithat(); lib.save_directory(chat.HOME, False, True); say('indoor stuffs')
def awnings(): chat.awning(); say('awning')
def small_stuffs(): chat.smalls(); say('little things')
def farm_stuffs(): chat.farm(); lib.save_directory(chat.HOME, False, True); say('farm stuffs')
MORE = []; MORE_ONLY = True      # False: dress again what is there already
def bring(names, table, solid=(), leafy=(), most=75):      # in small bites: between two jobs the editor clears its memory
    t = time.time(); k = 0; lost = set(); table = {a: mat(b) for a, b in table.items()}; assert all(table.values()), [a for a, b in table.items() if not b]
    book = SRC + '/nha-da-nhap.json'; had = json.load(open(book)) if os.path.exists(book) else {}
    for n in names:
        f = SRC + '/%s.glb' % n; sign = '%d' % os.path.getmtime(f); fresh = had.get(n) != sign or not lib.does_directory_exist(NAN + n)
        if fresh and time.time() - t > most: say('MORE to do from ' + n); MORE.append(n); break
        if not fresh and MORE_ONLY: continue
        if fresh: nhap.bring([(f, NAN + n)])
        for p in lib.list_assets(NAN + n, True):
            o = lib.load_asset(p)
            if not isinstance(o, unreal.StaticMesh): continue
            lost |= {str(s.material_slot_name) for s in o.static_materials} - set(table); dress(o, table); go_ = n.endswith('_go'); s = o.get_editor_property('nanite_settings'); want = not go_
            leaf = bool(leafy) and n.startswith(tuple(leafy)); area = unreal.NaniteShapePreservation.PRESERVE_AREA
            if s.enabled != want or leaf and s.shape_preservation != area: put(s, enabled=want); leaf and put(s, shape_preservation=area); o.set_editor_property('nanite_settings', s)      # only what differs: each setting builds the body again
            if go_ or n.startswith(tuple(solid)): put(o.get_editor_property('body_setup'), collision_trace_flag=unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
            k += 1
        lib.save_directory(NAN + n, False, True); had[n] = sign; json.dump(had, open(book, 'w'))
    say('bodies', k, 'of', len(names), 'no stuff for', sorted(lost - {'go'}), '%.0f s' % (time.time() - t))
def bodies(*only):
    l = [e + q for n in sorted(H()) for e in ('nha_' + n,) for q in ('', '_go') if os.path.exists(SRC + '/%s%s.glb' % (e, q))] + ['la_cua_%d' % i for i in range(8)]; bring([n for n in l if not only or n.startswith(tuple(only))], chat.INDOORS)
def farm_bodies(*only):
    g = G(); crops = tuple(g['crop']); l = [n for n in g['bodies'] if not only or n.startswith(tuple(only))]; bring([n for n in l if n in crops], chat.CROP, leafy=crops); bring([n for n in l if n not in crops], chat.FARM, solid=g['solid'], leafy=('rao_hoa', 'gio', 'dong_rom', 'chuong'))
# ---- places ----
def sheet(o, T, name, label, far, solid=False, shade=True):      # one body laid many times
    sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); fn = unreal.SubobjectDataBlueprintFunctionLibrary; a = folder(actors.spawn_actor_from_class(unreal.Actor, V()), name, label); h = sub.k2_gather_subobject_data_for_instance(a); new, why = sub.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=h[0], new_class=unreal.InstancedStaticMeshComponent)); c = fn.get_object(sub.k2_find_subobject_data_from_handle(new)); c.set_static_mesh(o)
    if not solid: c.set_collision_profile_name('NoCollision')
    c.set_cast_shadow(shade); c.add_instances(T, False, True); c.set_editor_property('instance_end_cull_distance', far); return c
def meshes(key):      # 'model' -> every piece of it; 'model/piece' -> that one
    n, _, m = key.rstrip('!').partition('/')
    if m: return [d.mesh_of(n + '/' + m)]
    return [o for o in map(lib.load_asset, sorted(lib.list_assets(d.MAU + '%s/%s/StaticMeshes' % (n, n), True))) if isinstance(o, unreal.StaticMesh)]
def turned(yaw, pitch, roll):      # mine: about z, then x, then y -> Unreal's (y mirrored)
    a, p, r = yaw, math.radians(pitch), math.radians(roll); ca, sa, cp, sp, cr, sr = math.cos(a), math.sin(a), math.cos(p), math.sin(p), math.cos(r), math.sin(r)
    m = lambda x, y, z: (lambda x, y, z: (lambda x, y, z: (x * ca - y * sa, x * sa + y * ca, z))(x, y * cp - z * sp, y * sp + z * cp))(x * cr + z * sr, y, z * cr - x * sr); f = m(1, 0, 0); u = m(0, 0, 1); return ML.make_rot_from_xz(V(f[0], -f[1], f[2]), V(u[0], -u[1], u[2]))
BIG = ('Bed', 'Cabinet', 'Commode', 'cabinet', 'able', 'bookshelf', 'shelves', 'chest', 'barrel', 'crate', 'spinning', 'Nightstand', 'nightstand', 'drawer', 'planter_box')
TINY = ('food_', 'lemon', 'sweet_potato', 'yellow_onion', 'spoon', 'bowl', 'plate', 'croissant', 'fish_knife', 'candlestick', 'chess', 'compass', 'magnifying', 'dagger', 'jug', 'goblet')
def nha(only=None):
    clear('Nha'); t = time.time(); h = H(); laid = {}; lamps = []; n = 0; bp = unreal.EditorAssetLibrary.load_blueprint_class(CUA); smoke = R.plume(); leafs = [body('la_cua_%d' % i) for i in range(8)]; w0 = [0, 0, 0]
    for name, q in h.items():
        x0, y0, z0, turn, size = q['at']; tr = math.radians(turn); c, s = math.cos(tr), math.sin(tr); at = lambda x, y, z: P(x0 + (x * c - y * s) * size, y0 + (x * s + y * c) * size, z0 + z * size)
        a = spawn(body('nha_' + name), P(x0, y0, z0), -turn, size, 'Nha', 'nha_' + name); g = R.quiet(a, True)
        if os.path.exists(SRC + '/nha_%s_go.glb' % name): b = spawn(body('nha_%s_go' % name), P(x0, y0, z0), -turn, size, 'Nha', 'nha_%s_go' % name); k = b.static_mesh_component; k.set_visibility(False); k.set_cast_shadow(False); k.set_editor_property('hidden_in_game', True); k.set_collision_profile_name('BlockAll')
        for key, x, y, z, yaw, k, pitch, roll in q['do']:
            if key == 'lantern': lamps.append([x0 + (x * c - y * s) * size, y0 + (x * s + y * c) * size, z0 + z * size]); continue
            laid.setdefault(key, []).append(unreal.Transform(at(x, y, z), turned(yaw + tr, pitch, roll), V(k * size, k * size, k * size))); n += 1
        for x, y, z, power, reach, kind in q['den']:
            c_ = R.point(at(x, y, z), power, reach * 100., 'Nha', {'lo': 1900., 'nen': 2050., 'den': 2250.}.get(kind, 2150.)); far = kind == 'ngoai'; put(c_, cast_shadows=not far, max_draw_distance=9000. if far else 4200. if kind == 'lo' else 3000., max_distance_fade_range=1500. if far else 700., source_radius=16. if kind == 'lo' else 2.5, soft_source_radius=30. if kind == 'lo' else 7., volumetric_scattering_intensity=2.5 if far else .4)
            put(c_, light_function_material=mat('M_BapBung_%d' % (w0[0] % 3)), light_function_scale=V(1, 1, 1), light_function_fade_distance=4000.); w0[0] += 1
        for x, y, z, k in q['lua']: a = spawn(body('lua_3'), at(x, y, z), 0, k, 'Nha', 'lua_lo'); put(R.quiet(a), ld_max_draw_distance=4500.)
        for x, y, z, yaw, i, sign, prompt in q['cua']:
            a = folder(actors.spawn_actor_from_class(bp, at(x, y, z), unreal.Rotator(0, 0, -math.degrees(yaw + tr))), 'Nha', 'cua_%s' % name); a.set_actor_scale3d(V(size, size, size)); l = next(e for e in a.get_components_by_class(unreal.StaticMeshComponent) if e.get_name() == 'Leaf'); l.set_static_mesh(leafs[i]); put(a, Angle=-100. if sign > 0 else 100.); w0[1] += 1
            if not prompt: [e.set_editor_property('hidden_in_game', True) for e in a.get_components_by_class(unreal.TextRenderComponent)]
        if smoke: 
            for x, y, z in q['khoi']: a = folder(actors.spawn_actor_from_object(smoke, at(x, y, z)), 'Nha', 'khoi_' + name); a.set_actor_scale3d(V(.55, .55, .8)); [put(e, ld_max_draw_distance=26000.) for e in a.get_components_by_class(unreal.NiagaraComponent)]; w0[2] += 1
        for x, y, z, nx, ny, w, ht in q['win']: R.window(at(x, y, z), at(x + nx, y + ny, z), w, ht, 'Nha', 55., 2.2, 5.)
    for key, T in laid.items():
        big = any(k in key for k in BIG) and '/' not in key; tiny = any(k in key for k in TINY); far = 14000 if key.endswith('!') else 4500 if tiny else 7500
        for o in meshes(key):
            if big: put(o.get_editor_property('body_setup'), collision_trace_flag=unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
            glass = 'glass' in o.get_name(); sheet(o, T, 'Nha', 'do_' + o.get_name(), far, big, not tiny and not glass)
    R.lamps(lamps, 'Nha'); say('houses', len(h), 'things', n, 'in', len(laid), 'kinds; lights %d doors %d smokes %d' % tuple(w0), '%.0f s' % (time.time() - t))
def dong():
    clear('Dong'); t = time.time(); g = G(); n = 0; made = {}; get = lambda k: made.get(k) or made.setdefault(k, body(k))
    for k, x, y, z, turn, size in g['places']:
        o = get(k); a = spawn(o, P(x, y, z), -turn, size, 'Dong', k); c = a.static_mesh_component; n += 1
        if k.endswith('_go'): c.set_visibility(False); c.set_editor_property('hidden_in_game', True); c.set_cast_shadow(False); c.set_collision_profile_name('BlockAll'); continue
        if not k.startswith(tuple(g['solid'])): R.quiet(a, True)
        if k in g['neck']: (px, pz), swing, pace = g['neck'][k]; [c.set_default_custom_primitive_data_float(i, v) for i, v in enumerate((px * 100., pz * 100., swing, pace))]; put(c, bounds_scale=1.2)
    for k, at in g['crop'].items(): sheet(get(k), [unreal.Transform(P(*p[:3]), unreal.Rotator(0, 0, -p[3]), V(p[4], p[4], p[4])) for p in at], 'Dong', k, 26000, False, True); n += len(at)
    for k, at in g['flowers'].items():
        l = [o for o in map(lib.load_asset, sorted(lib.list_assets(d.MAU + k[1:], True))) if isinstance(o, unreal.StaticMesh)] if k[0] == '@' else [get(k)]
        for i, o in enumerate(l): q = at[i::len(l)]; q and sheet(o, [unreal.Transform(P(*p[:3]), unreal.Rotator(0, 0, p[3]), V(p[4], p[4], p[4])) for p in q], 'Dong', 'hoa_' + k, 14000, False, k.startswith(('chuong', 'hong', 'anh', 'co')))
        n += len(at)
    say('farm', n, '%.0f s' % (time.time() - t))
def bites(tell, name, stage, *a):      # a long stage as a chain of short jobs of nghe.py
    global say; say = d.say = R.say = tell; MORE.clear(); globals()[stage](*a); i = int(name.rsplit('_', 1)[1]) + 1 if name.rsplit('_', 1)[-1].isdigit() else 1; base = name.rsplit('_', 1)[0] if i > 1 else name; unreal.SystemLibrary.collect_garbage()
    if MORE and i < 40: n = '%s_%02d' % (base, i); f = HERE + '/lenh/' + n; open(f + '.tmp', 'w').write('import dung_nha as w\nw.bites(say, %r, %r, *%r)\n' % (n, stage, a)); os.replace(f + '.tmp', f + '.py')
    else: say('ALL DONE')
def go(tell, *names):
    global say; say = d.say = R.say = tell
    for n in names: t = time.time(); (globals()[n[0]](*n[1:]) if isinstance(n, tuple) else globals()[n]()); say('   %s %.1f s' % (n, time.time() - t))
    levels.save_current_level()
