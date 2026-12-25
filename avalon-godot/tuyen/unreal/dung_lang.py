"""Run inside Unreal, beside Nguon/ made by lang.py: brings the village in, dresses it, lights a low autumn sun, saves the level /Game/Avalon/Oakheart, takes one picture for each of the four cameras (Anh/*.png), measures frames a second (Anh/fps.txt), closes.
UnrealEditor.exe AvalonThu.uproject -ExecCmds="py E:/AI/Avalon-Unreal/dung_lang.py"   (add -LangGiu to keep the window open; -LangChup to skip building and only take pictures)"""
import hashlib, json, math, os, random, sys, time, traceback
import unreal
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); SRC = HERE + '/Nguon'; ROOT = '/Game/Avalon'; OUT = HERE + '/Anh'; os.makedirs(OUT, exist_ok=True)
import dung_map as D
from dung_map import lib, mel, actors, levels, tools, custom, link, NOISE
M = json.load(open(SRC + '/map.json')); LINE = unreal.SystemLibrary.get_command_line(); NOTE = open(OUT + '/nhat-ky.txt', 'a')
def say(s): NOTE.write('%s %s\n' % (time.strftime('%H:%M:%S'), s)); NOTE.flush(); unreal.log('AVALON ' + s)
U3 = lambda v: unreal.Vector(v[0] * 100, v[2] * 100, v[1] * 100)
# stuff: roughness, metallic, height of the grain in cm (HLSL; p in cm, u in metres along the grain), how deep it bites
W_ = 'f.b(float3(u.x * 1.6, u.y * 34, s)) * .8 + f.b(float3(u.x * .7, u.y * 6, s + 4)) * .3'; ST = 'f.b(p * .035) * .8 + f.b(p * .16) * .35 + f.b(p * .6) * .12'
KIND = dict(plank=(.82, 0, W_, .9), timber=(.86, 0, W_, 1.), shingle=(.86, 0, W_, 1.), char=(.95, 0, W_, 1.), thatch=(.96, 0, 'f.b(float3(u.x * 1.8, u.y * 62, 1)) + f.b(float3(u.x * .8, u.y * 17, 7)) * .5', 1.6), rope=(.95, 0, 'f.b(p * .8)', .5), bark=(.96, 0, 'f.b(float3(u.x * 3, u.y * 24, 2)) + f.b(p * .1) * .4', 1.8), charbark=(.93, 0, 'f.b(float3(u.x * 9, u.y * 30, 2))', 1.8), birch=(.8, 0, 'f.b(float3(u.x * 14, u.y * 3, 2))', .5), cut=(.9, 0, 'f.b(p * .3)', .4),
    stone=(.9, 0, ST, 1.5), cobble=(.74, 0, ST, 1.3), rock=(.93, 0, ST + ' + f.b(p * .009) * .8', 2.4), mortar=(.97, 0, 'f.b(p * .4)', .8), plaster=(.94, 0, 'f.b(p * .02) * .9 + f.b(p * .09) * .3 + f.b(p * .7) * .1', .9), earth=(.95, 0, 'f.b(p * .02) * .7 + f.b(p * .1) * .4 + f.b(p * .45) * .25', 2.6), wool=(.94, 0, 'f.b(p * .25) + sin(p.z * 14) * sin(p.x * 14) * .05', .25), hide=(.6, 0, 'f.b(p * .35)', .25), steel=(.38, .9, 'f.b(p * .25)', .1), haft=(.75, 0, 'f.b(p * .3)', .2), skin=(.52, 0, '.5 + .2 * (f.b(p * .5) - .5)', .05), hair=(.6, 0, 'f.b(float3(u.x * 14, u.y * 420, 3))', .3), bone=(.6, 0, '.5', 0), gem=(.18, 0, '.6', 0), lantern=(.6, 0, '.5', 0), cloth=(.95, 0, 'f.b(p * .03) + sin(p.x * 9) * sin(p.y * 9) * .06', .6), metal=(.48, .8, 'f.b(p * .12)', .4), dark=(1, 0, '.5', 0), coal=(.95, 0, 'f.b(p * .5)', .6), glow=(.6, 0, '.5', 0), fruit=(.45, 0, 'f.b(p * .2)', .1))
PEOPLE = ('wool', 'hide', 'steel', 'haft', 'skin', 'hair', 'eye', 'bone', 'gem', 'lantern'); MORE = ['water', 'eye', 'falling']
LEAFY = dict(leaf=(10, .30), grass=(16, .35), straw=(0, .25))
def blank(name):      # the same asset filled anew, so that the meshes keep it
    path = ROOT + '/Mat/' + name
    if lib.does_asset_exist(path): m = lib.load_asset(path); mel.delete_all_material_expressions(m); return m
    return tools.create_asset(name, ROOT + '/Mat', unreal.Material, unreal.MaterialFactoryNew())
def material(n):
    m = blank('L_' + n); E = lambda c, x, y: mel.create_material_expression(m, c, x, y); P = unreal.MaterialProperty; m.set_editor_property('used_with_instanced_static_meshes', True); m.set_editor_property('used_with_nanite', True)
    def num(v, prop): c = E(unreal.MaterialExpressionConstant, -200, 300); c.set_editor_property('r', v); mel.connect_material_property(c, '', prop)
    vc = E(unreal.MaterialExpressionVertexColor, -1100, 0); wp = E(unreal.MaterialExpressionWorldPosition, -1100, 250); ti = E(unreal.MaterialExpressionTime, -1100, 700)
    if n == 'water':
        c = E(unreal.MaterialExpressionConstant3Vector, -300, 0); c.set_editor_property('constant', unreal.LinearColor(.01, .02, .02, 1)); mel.connect_material_property(c, '', P.MP_BASE_COLOR); num(.05, P.MP_ROUGHNESS); mel.recompile_material(m); return m
    if n in LEAFY:
        wind, thin = LEAFY[n]; m.set_editor_property('two_sided', True); m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE); col = custom(m, NOISE + 'return pow(max(V.rgb, 0), 2.2) * (.75 + .6 * f.n(W * .004));', ['V', 'W'], 3, -500, 0); link(vc, '', col, 'V'); link(wp, '', col, 'W'); mel.connect_material_property(col, '', P.MP_BASE_COLOR)
        k = E(unreal.MaterialExpressionMultiply, -200, 150); k.set_editor_property('const_b', thin * 2); link(col, '', k, 'A'); mel.connect_material_property(k, '', P.MP_SUBSURFACE_COLOR); num(.8, P.MP_ROUGHNESS)
        if wind:
            up = 'saturate(L.z / 45)' if n == 'grass' else 'saturate((L.z - 12) / 700)'; lp = E(unreal.MaterialExpressionLocalPosition, -1100, 900); w = custom(m, NOISE + 'float g = f.n(float3(W.xy * .0016 - T * float2(.5, .14), 0)); float s = sin(T * 2.4 + W.x * .021 + W.y * .017); float a = %s; return float3(float2(.9, .4) * (g * g + s * .18 * (.3 + g)), s * .05) * a * a * %d;' % (up, wind), ['W', 'T', 'L'], 3, -500, 600); link(wp, '', w, 'W'); link(ti, '', w, 'T'); link(lp, '', w, 'L'); mel.connect_material_property(w, '', P.MP_WORLD_POSITION_OFFSET)
        mel.recompile_material(m); return m
    if n == 'eye':      # u: the way from its axis; the colour is that of the iris
        uv = E(unreal.MaterialExpressionTextureCoordinate, -1100, 400); c = custom(m, 'float r = length(U) * .8; float3 w = float3(.44, .40, .36) * (1 - .45 * smoothstep(.55, 1.15, r)); float3 q = pow(max(V, 0), 2.2) * lerp(1.5, .75, smoothstep(.18, .46, r)); q = lerp(q, q * .18, smoothstep(.38, .5, r)); q = lerp(.004, q, smoothstep(.17, .22, r)); return lerp(q, w, smoothstep(.47, .54, r));', ['V', 'U'], 3, -500, 0); link(vc, '', c, 'V'); link(uv, '', c, 'U'); mel.connect_material_property(c, '', P.MP_BASE_COLOR); num(.08, P.MP_ROUGHNESS); mel.recompile_material(m); return m
    if n == 'falling':
        m.set_editor_property('two_sided', True); m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE); uv = E(unreal.MaterialExpressionTextureCoordinate, -1100, 400); c = custom(m, 'float3 a = lerp(float3(.30, .12, .025), float3(.36, .20, .035), V.z); return a * (.7 + .5 * V.y);', ['V'], 3, -500, 0); link(vc, '', c, 'V'); mel.connect_material_property(c, '', P.MP_BASE_COLOR); mel.connect_material_property(c, '', P.MP_SUBSURFACE_COLOR); num(.8, P.MP_ROUGHNESS)
        w = custom(m, '''float a = frac(V.x + T * lerp(.045, .075, V.y)); float2 k = float2(U.x + U.y - 1, U.x - U.y) * float2(6.5, 3.8); float3 c0 = W - float3((U.x - .5) * 12, -(U.y - .5) * 12, 0); float t = T * lerp(1.6, 3.4, V.z) + V.x * 40;
            float3 c = c0 + float3(float2(.9, .4) * (a - 1) * 420 + float2(sin(t * .8), cos(t * .63)) * 38 * (1 - a * a), (1 - a) * 1000); float s1 = sin(t), c1 = cos(t), s2 = sin(t * .7 + 2), c2 = cos(t * .7 + 2); float3 x = float3(c1, s1 * c2, s1 * s2), y = float3(-s1, c1 * c2, c1 * s2); return c + (x * k.x + y * k.y) * smoothstep(0, .06, a) * smoothstep(1, .97, a) - W;''', ['V', 'T', 'U', 'W'], 3, -500, 500)
        for a, i in ((vc, 'V'), (ti, 'T'), (uv, 'U'), (wp, 'W')): link(a, '', w, i)
        mel.connect_material_property(w, '', P.MP_WORLD_POSITION_OFFSET); mel.recompile_material(m); return m
    if n in ('wool', 'hair'): m.set_editor_property('two_sided', True)
    if n in PEOPLE: m.set_editor_property('used_with_skeletal_mesh', True)
    if n == 'cloth':
        w = custom(m, NOISE + 'float a = f.n(float3(W.xy * .012 - T * float2(1.5, .6), T * .7)) - .5, b = f.n(float3(W.xy * .035 - T * float2(3.1, 1.2), 5)) - .5; return float3(.4, .2, 1) * (a * 9 + b * 3.5);', ['W', 'T'], 3, -500, 1100); link(wp, '', w, 'W'); link(ti, '', w, 'T'); mel.connect_material_property(w, '', P.MP_WORLD_POSITION_OFFSET)
    rough, metal, grain, deep = KIND[n]; uv = E(unreal.MaterialExpressionTextureCoordinate, -1100, 400); no = E(unreal.MaterialExpressionVertexNormalWS, -1100, 550); code = NOISE + 'struct Q { float h(float3 p, float2 u) { float s = 0; F f; return %s; } } q; ' % grain
    col = custom(m, code + 'float h = q.h(W, U); float d = f.b(W * .006) ; float3 c = pow(max(V, 0), 2.2) * lerp(.55, 1.45, smoothstep(.22, .72, h)); c *= .8 + .45 * d; return c;', ['V', 'W', 'U'], 3, -500, 0)
    for a, o, i in ((vc, '', 'V'), (wp, '', 'W'), (uv, '', 'U')): link(a, o, col, i)
    mel.connect_material_property(col, '', P.MP_BASE_COLOR)
    r = custom(m, code + 'return saturate(%f + .16 * (.5 - q.h(W, U)));' % rough, ['W', 'U'], 1, -500, 300); link(wp, '', r, 'W'); link(uv, '', r, 'U'); mel.connect_material_property(r, '', P.MP_ROUGHNESS)
    if metal: num(metal, P.MP_METALLIC)
    if deep:      # bumps out of the same grain: how the height changes from one pixel to the next (Mikkelsen)
        m.set_editor_property('tangent_space_normal', False); b = custom(m, code + 'float h = q.h(W, U) * %f; float3 dx = ddx(W), dy = ddy(W); float hx = ddx(h), hy = ddy(h); float3 a = cross(dy, N), b = cross(N, dx); float k = dot(dx, a); float3 g = sign(k) * (hx * a + hy * b); float far = saturate(1.4 - length(dx) * .55); return normalize(max(abs(k), 1e-5) * N - g * far);' % deep, ['W', 'U', 'N'], 3, -500, 500)
        for a, i in ((wp, 'W'), (uv, 'U'), (no, 'N')): link(a, '', b, i)
        mel.connect_material_property(b, '', P.MP_NORMAL)
    if n in ('coal', 'glow', 'lantern'): g = custom(m, NOISE + 'return pow(max(V, 0), 2.2) * saturate(1 - A) * %f * (.7 + .6 * f.n(float3(W.xy * .03, T * 1.7)));' % (60 if n == 'glow' else 14), ['V', 'A', 'W', 'T'], 3, -500, 850); link(vc, '', g, 'V'); link(vc, 'A', g, 'A'); link(wp, '', g, 'W'); link(ti, '', g, 'T'); mel.connect_material_property(g, '', P.MP_EMISSIVE_COLOR)
    mel.recompile_material(m); return m
def smoke_stuff():
    m = blank('L_smoke'); m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property('two_sided', True); E = lambda c, x, y: mel.create_material_expression(m, c, x, y); P = unreal.MaterialProperty
    m.set_editor_property('translucency_lighting_mode', unreal.TranslucencyLightingMode.TLM_VOLUMETRIC_NON_DIRECTIONAL)
    uv, ti, op, vc, wp, cam = [E(getattr(unreal, 'MaterialExpression' + q), -1100, 150 * k) for k, q in enumerate(('TextureCoordinate', 'Time', 'ObjectPositionWS', 'VertexColor', 'WorldPosition', 'CameraPositionWS'))]
    AGE = 'float o = dot(O.xy, .0137); float a = frac(V.x + T * lerp(.085, .062, V.z) + frac(o)); '
    way = custom(m, NOISE + AGE + """float up = V.z * (260 * a + 900 * sqrt(a) * .55 + 420 * a); float2 blow = float2(.92, .38) * V.z * (120 * a + 620 * a * a) * (.75 + .5 * f.n(float3(T * .12, o, 3)));
        float3 curl = float3(f.n(float3(a * 5 - T * .1, V.y * 9, o)) - .5, f.n(float3(a * 5 - T * .1, V.y * 9 + 30, o)) - .5, 0) * 300 * a * V.z; float3 c = O + float3(blow, up) + curl; float size = V.z * lerp(48, 400, pow(a, .8)) * (.8 + .4 * V.y);
        float3 to = normalize(C - c), r = normalize(cross(float3(0, 0, 1), to)), u = cross(to, r); float t = V.y * 6.28 + (V.y - .5) * a * 2.2; float2 q = float2(U.x - .5, .5 - U.y); q = float2(q.x * cos(t) - q.y * sin(t), q.x * sin(t) + q.y * cos(t)); return c + (r * q.x + u * q.y) * size - W;""", ['U', 'T', 'O', 'V', 'W', 'C'], 3, -500, 500)
    see = custom(m, NOISE + AGE + """float2 q = U - .5; float d = length(q) * 2; float n = f.b(float3(U * 3.2 + V.y * 40, a * 2.5)); float s = smoothstep(1, .15, d + (n - .47) * 1.5); return saturate(s * smoothstep(0, .05, a) * pow(1 - a, 1.7) * lerp(.20, .34, V.z));""", ['U', 'T', 'O', 'V'], 1, -500, 100)
    for a, i in ((uv, 'U'), (ti, 'T'), (op, 'O'), (vc, 'V')): link(a, '', way, i); link(a, '', see, i)
    link(wp, '', way, 'W'); link(cam, '', way, 'C'); mel.connect_material_property(way, '', P.MP_WORLD_POSITION_OFFSET); fade = E(unreal.MaterialExpressionDepthFade, -200, 100); fade.set_editor_property('fade_distance_default', 60.0); link(see, '', fade, 'Opacity'); mel.connect_material_property(fade, '', P.MP_OPACITY)
    c = E(unreal.MaterialExpressionConstant3Vector, -300, 0); c.set_editor_property('constant', unreal.LinearColor(.34, .33, .32, 1)); mel.connect_material_property(c, '', P.MP_BASE_COLOR); mel.recompile_material(m); return m

def fresh(path):      # a level that exists is emptied: new_level does not write over it, and all would stand there twice
    if not lib.does_asset_exist(path): levels.new_level(path); return
    levels.load_level(path); old = [a for a in actors.get_all_level_actors() if not isinstance(a, (unreal.WorldSettings, unreal.Brush))]; actors.destroy_actors(old); say('%d old things taken away, %d left' % (len(old), len(actors.get_all_level_actors())))
def put_(s, k, x):
    try: s.set_editor_property('override_' + k, True); s.set_editor_property(k, x)
    except Exception as e: say('%s: %s' % (k, e))
def bring_people(mats):      # {who: (mesh, {clip: moves})}
    book = OUT + '/nguoi-da-nhap.json'; had = json.load(open(book)) if os.path.exists(book) else {}; got = {}
    for who in sorted({q['who'] for q in M['people']}):
        f = SRC + '/nguoi/%s.glb' % who; to = ROOT + '/Nguoi/' + who
        if not os.path.exists(f): say('no file for ' + who); continue
        sign = hashlib.md5(open(f, 'rb').read()).hexdigest()
        if had.get(who) != sign: D.bring([(f, to)])
        all_ = [lib.load_asset(p) for p in lib.list_assets(to, True)]; o = next((q for q in all_ if isinstance(q, unreal.SkeletalMesh)), None); an = {}
        if o is None: say('%s: no body (%s)' % (who, [type(q).__name__ for q in all_][:9])); continue
        for q in all_:
            if isinstance(q, unreal.AnimSequence): an[next((c for c in ('idle', 'talk', 'work', 'walk') if c in q.get_name().lower()), q.get_name())] = q
        if had.get(who) != sign:
            new = []
            for s in list(o.get_editor_property('materials')):
                q = str(s.get_editor_property('material_slot_name')).lower(); t = next((x for x in PEOPLE if x == q), None) or next((x for x in PEOPLE if x in q), None)
                if t: s.set_editor_property('material_interface', mats[t])
                else: say('%s: slot unknown: %s' % (who, q))
                new.append(s)
            o.set_editor_property('materials', new); lib.save_directory(to, False, True); had[who] = sign; json.dump(had, open(book, 'w'))
        got[who] = (o, an); say('%s: %s' % (who, sorted(an)))
    return got
def move(mesh, got):      # the sails and the walkers, on one round that begins by itself and never ends
    s = M['sails']; sails = actors.spawn_actor_from_object(mesh[[q['name'] for q in M['meshes']].index('mill_sails')], U3(s['eye'])); sails.set_actor_label('mill_sails'); sails.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE); sails.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=s['yaw']), False)
    path = ROOT + '/Nhip'
    if lib.does_asset_exist(path): lib.delete_asset(path)
    seq = tools.create_asset('Nhip', ROOT, unreal.LevelSequence, unreal.LevelSequenceFactoryNew()); seq.set_display_rate(unreal.FrameRate(30, 1)); end = M['long'] * 30; seq.set_playback_start(0); seq.set_playback_end(end)
    def goes(a, keys):      # keys: (frame, x, y, z, roll, pitch, yaw)
        t = seq.add_possessable(a).add_track(unreal.MovieScene3DTransformTrack); c = t.add_section(); c.set_range(0, end); ch = c.get_all_channels(); k0 = a.get_actor_scale3d()
        for f, *v in keys:
            for i, x in enumerate([*v]): ch[i].add_key(unreal.FrameNumber(f), float(x), 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE, unreal.MovieSceneKeyInterpolation.LINEAR)
        for i in (6, 7, 8): ch[i].set_default(1.0)
    e = U3(s['eye']); goes(sails, [(f, e.x, e.y, e.z, 360.0 * 11 * f / end, 0, s['yaw']) for f in range(0, end + 1, 30)])
    for q in M['people']:
        if q['who'] not in got: continue
        o, an = got[q['who']]; a = actors.spawn_actor_from_class(unreal.SkeletalMeshActor, U3(q['eye'])); a.set_actor_label('nguoi_' + q['who']); a.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=q['yaw']), False); c = a.skeletal_mesh_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_skinned_asset_and_update(o); clip = an.get(q['clip']) or an.get('idle')
        if clip: c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE); c.override_animation_data(clip, True, True, random.random(), q['rate'])
        else: say('%s has no %s' % (q['who'], q['clip']))
        try: c.set_update_animation_in_editor(True)
        except Exception as x: say('editor moves: %s' % x)
        if 'way' in q: goes(a, [(i * 30, v[0] * 100, v[2] * 100, v[1] * 100, 0, 0, v[3]) for i, v in enumerate(q['way'])])
    a = actors.spawn_actor_from_class(unreal.LevelSequenceActor, unreal.Vector()); a.set_actor_label('Nhip'); a.set_sequence(seq); p = a.get_editor_property('playback_settings'); p.set_editor_property('auto_play', True); l = unreal.MovieSceneSequenceLoopCount(); l.set_editor_property('value', -1); p.set_editor_property('loop_count', l); a.set_editor_property('playback_settings', p); say('people %d, sails and walkers go' % len(got))
class Later(Exception): pass
KNOWN = sorted([*KIND, *LEAFY, *MORE, 'smoke'], key=len, reverse=True)
def dress(name, mats):      # every setting once: each change makes Unreal build the mesh anew
    o = next((q for q in (lib.load_asset(p) for p in lib.list_assets(ROOT + '/Lang/' + name, True)) if isinstance(q, unreal.StaticMesh)), None)
    if o is None: say('no mesh ' + name); return
    slots = list(o.get_editor_property('static_materials')); new = []
    for s in slots:
        q = str(s.get_editor_property('material_slot_name')).lower(); t = q if q in KNOWN else next((x for x in KNOWN if x in q), None)
        if t is None: say('%s: slot unknown: %s' % (name, q))
        else: s.set_editor_property('material_interface', mats[t])
        new.append(s)
    o.set_editor_property('static_materials', new); s = o.get_editor_property('nanite_settings'); leafy = any(x in name for x in ('tuft', 'leaves', 'autumn', 'birch', 'spruce', 'shrub'))
    if name.startswith(('smoke', 'falling')): s.set_editor_property('enabled', False); o.set_editor_property('nanite_settings', s); return
    if leafy and hasattr(unreal, 'NaniteShapePreservation'): s.set_editor_property('shape_preservation', unreal.NaniteShapePreservation.PRESERVE_AREA)
    if leafy or not s.get_editor_property('enabled'): s.set_editor_property('enabled', True); o.set_editor_property('nanite_settings', s)
def bring_new(n, mats):      # only what has changed since the last time; saved as it goes, so that a run cut short is not lost
    book = OUT + '/da-nhap.json'; had = json.load(open(book)) if os.path.exists(book) else {}; t = time.time(); todo = []
    for i in range(n):
        name = M['meshes'][i]['name']; sign = hashlib.md5(open(SRC + '/m_%d.glb' % i, 'rb').read()).hexdigest()
        if had.get(name) != sign or not lib.does_directory_exist(ROOT + '/Lang/' + name): todo.append((i, name, sign))
    say('%d of %d to bring in' % (len(todo), n))
    for k in range(0, len(todo), 6):
        if time.time() - t > 170: raise Later('%d left, run again' % (len(todo) - k))
        part = todo[k:k + 6]; D.bring([(SRC + '/m_%d.glb' % i, ROOT + '/Lang/' + name) for i, name, _ in part])
        for i, name, sign in part: dress(name, mats); lib.save_directory(ROOT + '/Lang/' + name, False, True); had[name] = sign
        json.dump(had, open(book, 'w')); say('%d brought in, %.0f s' % (k + len(part), time.time() - t))
def build():
    fresh(ROOT + '/Oakheart'); say('begin'); [os.remove(OUT + '/' + f) for f in os.listdir(OUT) if f.startswith('huong_')]; n = len(M['meshes']); mats = {k: material(k) for k in [*KIND, *LEAFY, *MORE]}; mats['smoke'] = smoke_stuff(); say('stuffs made'); bring_new(n, mats); mesh = []
    for i in range(n):
        o = next((q for q in (lib.load_asset(p) for p in lib.list_assets(ROOT + '/Lang/' + M['meshes'][i]['name'], True)) if isinstance(q, unreal.StaticMesh)), None); mesh.append(o)
        if o is None: say('no mesh %d %s' % (i, M['meshes'][i]['name'])); continue
    say('%d meshes' % len([q for q in mesh if q])); sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); fn = unreal.SubobjectDataBlueprintFunctionLibrary; count = 0
    for p in M['places']:
        i, at = p['mesh'], p['at']; name = M['meshes'][i]['name']
        if mesh[i] is None: continue
        if len(at) == 1: t = D.place(at[0]); a = actors.spawn_actor_from_object(mesh[i], t.translation); a.set_actor_transform(t, False, False); a.set_actor_label(name); count += 1; continue
        a = actors.spawn_actor_from_class(unreal.Actor, unreal.Vector()); a.set_actor_label(name); h = sub.k2_gather_subobject_data_for_instance(a); new, why = sub.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=h[0], new_class=unreal.InstancedStaticMeshComponent)); c = fn.get_object(sub.k2_find_subobject_data_from_handle(new)); c.set_static_mesh(mesh[i]); c.add_instances([D.place(q) for q in at], False, True); count += len(at)
        if name.startswith(('tuft', 'leaves')): c.set_editor_property('cast_shadow', not name.startswith('leaves')); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    say('%d copies stand' % count)
    a = actors.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 3000), unreal.MathLibrary.make_rot_from_x(unreal.Vector(-.66, -.42, -.56))); a.set_actor_label('Sun'); c = a.light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_intensity(6.0); c.set_editor_property('atmosphere_sun_light', True); c.set_editor_property('use_temperature', True); c.set_editor_property('temperature', 5600.0); c.set_editor_property('light_source_angle', 1.2)
    actors.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector()); a = actors.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 1000)); a.light_component.set_mobility(unreal.ComponentMobility.MOVABLE); a.light_component.set_editor_property('real_time_capture', True); a.light_component.set_intensity(3.2)
    a = actors.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0)); f = a.component; f.set_editor_property('fog_density', .012); f.set_editor_property('fog_height_falloff', .12); f.set_editor_property('enable_volumetric_fog', True); actors.spawn_actor_from_class(unreal.VolumetricCloud, unreal.Vector())
    v = actors.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector()); v.set_editor_property('unbound', True); s = v.get_editor_property('settings')
    for k, x in dict(auto_exposure_min_brightness=1.2, auto_exposure_max_brightness=1.8, auto_exposure_bias=.35, local_exposure_shadow_contrast_scale=.75, color_saturation=unreal.Vector4(.86, .86, .86, 1), bloom_intensity=.4, vignette_intensity=.25, ambient_occlusion_intensity=.6).items(): put_(s, k, x)
    v.set_editor_property('settings', s)
    for l, power, wide in [(q, 14, 9) for q in M['lamps']] + [(q, 30, 8) for q in M['hearth']]: a = actors.spawn_actor_from_class(unreal.PointLight, U3(l)); c = a.point_light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_editor_property('intensity_units', unreal.LightUnits.CANDELAS); c.set_intensity(power); c.set_light_color(unreal.LinearColor(1, .52, .2, 1)); c.set_attenuation_radius(wide * 100); c.set_editor_property('source_radius', 6.0)
    names = [q['name'] for q in M['meshes']]
    try: move(mesh, bring_people(mats))
    except Exception: say(traceback.format_exc())
    for q in M['smoke']: a = actors.spawn_actor_from_object(mesh[names.index('smoke_strong' if q[3] > .7 else 'smoke_thin')], U3(q)); a.set_actor_label('smoke'); c = a.static_mesh_component; c.set_editor_property('cast_shadow', False); c.set_editor_property('bounds_scale', 60.0); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    for k, q in enumerate(M['cams']): f = q['fw']; a = actors.spawn_actor_from_class(unreal.CameraActor, U3(q['eye'])); a.set_actor_rotation(unreal.MathLibrary.make_rot_from_x(unreal.Vector(f[0], f[2], f[1])), False); a.set_actor_label('Canh_%d' % k); a.camera_component.set_field_of_view(q['fov']); a.camera_component.set_editor_property('constrain_aspect_ratio', False)
    lib.save_directory(ROOT, False, True); levels.save_current_level(); say('SAVED')

class Shots:      # looks through each camera, waits until the light has settled, takes the picture, counts frames
    def __init__(s, name='huong'): s.i, s.t, s.step, s.n, s.fps = 0, time.time(), 'wait', 0, []; s.h = unreal.register_slate_post_tick_callback(s.tick); s.cams = sorted([a for a in actors.get_all_level_actors() if a.get_actor_label().startswith('Canh_')], key=lambda a: a.get_actor_label()); s.name = name; s.home = [(a.get_actor_location(), a.get_actor_rotation()) for a in s.cams]; s.look()
    def look(s): a = s.cams[s.i]; levels.eject_pilot_level_actor(); levels.editor_set_viewport_realtime(True); levels.editor_set_game_view(True); s.hold(); s.t = time.time(); s.step = 'wait'; s.n = 0
    def hold(s):      # a picture through a camera leaves the view tied to it, and the next move of the view drags that camera along: every one is put back where it belongs
        for a, (at, turn) in zip(s.cams, s.home):
            if (a.get_actor_location() - at).length() > .1 or abs(a.get_actor_rotation().yaw - turn.yaw) > .01 or abs(a.get_actor_rotation().pitch - turn.pitch) > .01: say('%s had moved' % a.get_actor_label()); a.set_actor_location_and_rotation(at, turn, False, False)
        unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(*s.home[s.i])
    def quiet(s):      # no shader or texture is still being made
        try: return unreal.AssetRegistryHelpers.get_asset_registry() and s.warm()
        except Exception: return time.time() - s.t > 45
    def warm(s):      # frames come steadily: the last 20 all under a tenth of a second
        s.beat = getattr(s, 'beat', []) + [time.time()]; b = s.beat[-21:]; s.beat = b; return len(b) == 21 and b[-1] - b[0] < 2
    def tick(s, dt):
        try:
            past = time.time() - s.t; s.step == 'shoot' and s.hold()
            if s.step == 'wait' and (past > 12 and s.quiet() or past > 200): s.step = 'count'; s.t = time.time(); s.n = 0
            elif s.step == 'count':
                s.n += 1
                if past > 4: s.hold(); s.fps.append(s.n / past); s.file = '%s/%s_%d.png' % (OUT, s.name, s.i); os.path.exists(s.file) and os.remove(s.file); unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, s.file, s.cams[s.i]); s.step = 'shoot'; s.t = time.time()
            elif s.step == 'shoot' and ((os.path.exists(s.file) and past > 3) or past > 90):
                say('picture %d %s fps %.0f' % (s.i, os.path.exists(s.file), s.fps[-1])); s.i += 1
                if s.i < len(s.cams): s.look()
                elif not getattr(s, 'again', 0) and not os.path.exists(OUT + '/%s_0.png' % s.name): s.again = 1; s.i = 0; s.cams = s.cams[:1]; s.look()
                else:
                    open(OUT + '/fps-%s.txt' % s.name, 'w').write(' '.join('%.0f' % q for q in s.fps)); unreal.unregister_slate_post_tick_callback(s.h); say('DONE'); s.step = 'end'
                    if '-LangGiu' not in LINE: unreal.SystemLibrary.quit_editor()
        except Exception: say(traceback.format_exc()); unreal.unregister_slate_post_tick_callback(s.h); unreal.SystemLibrary.quit_editor()
if __name__ == '__main__':
    try:
        levels.load_level(ROOT + '/Oakheart') if '-LangChup' in LINE else build()
        if '-KhongAnh' in LINE: say('DONE without pictures'); unreal.SystemLibrary.quit_editor()
        else: shots = Shots()
    except Later as e: say(str(e)); unreal.SystemLibrary.quit_editor()
    except Exception: say(traceback.format_exc()); unreal.SystemLibrary.quit_editor()
