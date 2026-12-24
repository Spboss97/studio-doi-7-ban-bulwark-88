"""Third step, run inside Unreal (UnrealEditor.exe AvalonThu.uproject -ExecutePythonScript=".../dung_map.py"): brings the meshes in, makes the materials, puts every copy where the game has it, lights the land."""
import json, math, os
import unreal
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, 'Nguon'); ROOT = '/Game/Avalon'
M = json.load(open(os.path.join(SRC, 'map.json'))); W = M['wide']
tools = unreal.AssetToolsHelpers.get_asset_tools(); lib = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
def say(s): unreal.log('AVALON ' + s)

def bring(files):
    tasks = []
    for f, to in files:
        t = unreal.AssetImportTask(); t.set_editor_property('filename', f); t.set_editor_property('destination_path', to); t.set_editor_property('automated', True); t.set_editor_property('replace_existing', True); t.set_editor_property('save', False); tasks.append(t)
    tools.import_asset_tasks(tasks)

def custom(m, code, inputs, size, x, y):
    c = mel.create_material_expression(m, unreal.MaterialExpressionCustom, x, y); c.set_editor_property('code', code); c.set_editor_property('output_type', getattr(unreal.CustomMaterialOutputType, 'CMOT_FLOAT%d' % size)); l = []
    for n in inputs: q = unreal.CustomInput(); q.set_editor_property('input_name', n); l.append(q)
    c.set_editor_property('inputs', l); return c

NOISE = 'struct F { float h(float3 p) { p = frac(p * 0.1031); p += dot(p, p.zyx + 31.32); return frac((p.x + p.y) * p.z); } float n(float3 p) { float3 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(lerp(h(i), h(i + float3(1,0,0)), f.x), lerp(h(i + float3(0,1,0)), h(i + float3(1,1,0)), f.x), f.y), lerp(lerp(h(i + float3(0,0,1)), h(i + float3(1,0,1)), f.x), lerp(h(i + float3(0,1,1)), h(i + float3(1,1,1)), f.x), f.y), f.z); } float b(float3 p) { return n(p) * 0.5 + n(p * 2.03) * 0.25 + n(p * 4.1) * 0.125 + n(p * 8.3) * 0.0625; } } f; '
# stuff: how rough, how metallic, how its grain runs (HLSL, P in metres, U the uv)
KIND = {'wood': (.8, 0, '.62 + .62 * f.b(float3(U.x * 1.6, U.y * 26, 0))'), 'timber': (.86, 0, '.5 + .8 * f.b(float3(U.x * 1.5, U.y * 38, 0))'), 'stone': (.88, 0, '.6 + .5 * f.b(P * 2.3) + .28 * f.b(P * 9)'), 'cutstone': (.85, 0, '.55 + .45 * f.b(P * 6) + .4 * f.b(P * .9)'),
    'rock': (.92, 0, '.5 + .5 * f.b(P * 1.7) + .32 * f.b(P * 9) + .18 * f.b(P * 24)'), 'cloth': (.95, 0, '.72 + .42 * f.b(P * 4)'), 'metal': (.5, .75, '.75 + .4 * f.b(P * 7)'), 'bark': (.95, 0, '.4 + .85 * f.b(float3(U.x * 1.3, U.y * 7, 0))'),
    'skin': (.65, 0, '1'), 'straw': (1, 0, '.4 + 1.05 * f.b(float3(U.x * 1.6, U.y * 75, 0))'), 'leather': (.6, 0, '.75 + .45 * f.b(P * 11)'), 'mushroom': (.5, 0, '.6 + .7 * f.b(P * 8)')}

def link(a, out, b, name): assert mel.connect_material_expressions(a, out, b, name), (out, name)
def material(name):
    path = ROOT + '/Mat/M_' + name
    if lib.does_asset_exist(path): lib.delete_asset(path)
    m = tools.create_asset('M_' + name, ROOT + '/Mat', unreal.Material, unreal.MaterialFactoryNew()); E = lambda c, x, y: mel.create_material_expression(m, c, x, y); P = unreal.MaterialProperty
    m.set_editor_property('used_with_instanced_static_meshes', True); rough = E(unreal.MaterialExpressionConstant, -200, 300)
    if name == 'water':
        c = E(unreal.MaterialExpressionConstant3Vector, -300, 0); c.set_editor_property('constant', unreal.LinearColor(.012, .03, .032, 1)); mel.connect_material_property(c, '', P.MP_BASE_COLOR); rough.set_editor_property('r', .06); mel.connect_material_property(rough, '', P.MP_ROUGHNESS)
        w = E(unreal.MaterialExpressionWorldPosition, -900, 500); t = E(unreal.MaterialExpressionTime, -900, 600); n = custom(m, NOISE + 'float3 p = float3(W.xy * .012, T * .35); float e = .15; float a = f.b(p); return normalize(float3((a - f.b(p + float3(e, 0, 0))) * .35, (a - f.b(p + float3(0, e, 0))) * .35, 1));', ['W', 'T'], 3, -500, 500)
        link(w, '', n, 'W'); link(t, '', n, 'T'); mel.connect_material_property(n, '', P.MP_NORMAL); mel.recompile_material(m); return m
    if name == 'ground':
        t = E(unreal.MaterialExpressionTextureSample, -500, 0); t.set_editor_property('texture', lib.load_asset(ROOT + '/Tex/ground')); mel.connect_material_property(t, 'RGB', P.MP_BASE_COLOR); rough.set_editor_property('r', .92); mel.connect_material_property(rough, '', P.MP_ROUGHNESS); mel.recompile_material(m); return m
    vc = E(unreal.MaterialExpressionVertexColor, -1100, 0); wp = E(unreal.MaterialExpressionWorldPosition, -1100, 250)
    if name in ('grass', 'plant'):
        m.set_editor_property('two_sided', True); m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
        if name == 'grass':      # takes its colour from the land under it, so the two never part
            uv = custom(m, 'return W.xy / %f + .5;' % (W * 100), ['W'], 2, -900, 120); link(wp, '', uv, 'W'); t = E(unreal.MaterialExpressionTextureSample, -700, 120); t.set_editor_property('texture', lib.load_asset(ROOT + '/Tex/grass')); link(uv, '', t, 'UVs')
            col = custom(m, 'return T * lerp(.42, 1.1, smoothstep(0, 1, A)) * lerp(1, V * 2, .6);', ['T', 'V', 'A'], 3, -400, 0); link(t, 'RGB', col, 'T')
        else: col = custom(m, 'return pow(max(V, 0), 2.2);', ['V', 'A'], 3, -400, 0)
        link(vc, '', col, 'V'); link(vc, 'A', col, 'A'); half = E(unreal.MaterialExpressionMultiply, -150, 150); half.set_editor_property('const_b', .45); link(col, '', half, 'A'); mel.connect_material_property(half, '', P.MP_SUBSURFACE_COLOR)
        ti = E(unreal.MaterialExpressionTime, -900, 600); wind = custom(m, NOISE + 'float g = f.n(float3(W.xy * .0016 - T * float2(.55, .12), 0)); float s = sin(T * 2.6 + W.x * .017 + W.y * .023) * .5; float2 w = float2(.92, .38) * (g * g * 1.25 + s * .16 * (.4 + g)) * %f; return float3(w * A * A, -dot(w, w) * .0045 * A * A);' % (26 if name == 'grass' else 14), ['W', 'T', 'A'], 3, -400, 500)
        link(wp, '', wind, 'W'); link(ti, '', wind, 'T'); link(vc, 'A', wind, 'A'); mel.connect_material_property(wind, '', P.MP_WORLD_POSITION_OFFSET); rough.set_editor_property('r', .85)
    else:
        r, metal, grain = KIND[name]; uv = E(unreal.MaterialExpressionTextureCoordinate, -1100, 400); col = custom(m, NOISE + 'float3 P = W * .01; return pow(max(V, 0), 2.2) * (%s);' % grain, ['V', 'W', 'U'], 3, -400, 0); link(vc, '', col, 'V'); link(wp, '', col, 'W'); link(uv, '', col, 'U')
        own = custom(m, 'return pow(max(V, 0), 2.2) * saturate(1 - A) * 9;', ['V', 'A'], 3, -400, 350); link(vc, '', own, 'V'); link(vc, 'A', own, 'A'); mel.connect_material_property(own, '', P.MP_EMISSIVE_COLOR); rough.set_editor_property('r', r)
        if metal: k = E(unreal.MaterialExpressionConstant, -200, 400); k.set_editor_property('r', metal); mel.connect_material_property(k, '', P.MP_METALLIC)
    mel.connect_material_property(col, '', P.MP_BASE_COLOR); mel.connect_material_property(rough, '', P.MP_ROUGHNESS); mel.recompile_material(m); return m

def place(a):      # Godot: x right, y up, z towards us, metres. Unreal: x, z, y, centimetres
    ax, ay, az, o = a[0:3], a[3:6], a[6:9], a[9:12]; s = lambda v: unreal.Vector(v[0], v[2], v[1]); q = unreal.Matrix(unreal.Plane(ax[0], ax[2], ax[1], 0), unreal.Plane(az[0], az[2], az[1], 0), unreal.Plane(ay[0], ay[2], ay[1], 0), unreal.Plane(o[0] * 100, o[2] * 100, o[1] * 100, 1)); return q.transform()

def main():
    levels.new_level(ROOT + '/Willowfield'); say('begin')
    bring([(SRC + '/ground.png', ROOT + '/Tex'), (SRC + '/grass.png', ROOT + '/Tex')] + [(SRC + '/m_%d.glb' % i, ROOT + '/Mesh/m_%d' % i) for i in range(len(M['meshes']))])
    mats = {}; mesh = []
    for i in range(len(M['meshes'])):
        found = [q for q in (lib.load_asset(p) for p in lib.list_assets(ROOT + '/Mesh/m_%d' % i, True)) if isinstance(q, unreal.StaticMesh)]
        if not found: say('no mesh %d' % i); mesh.append(None); continue
        o = found[0]; mesh.append(o)
        for k, s in enumerate(o.get_editor_property('static_materials')):
            n = str(s.get_editor_property('material_slot_name')).lower(); n = next((x for x in sorted(list(KIND) + ['grass', 'plant', 'ground'], key=len, reverse=True) if x in n), None)
            if n is None: say('mesh %d has a slot nobody knows' % i); continue
            if n not in mats: mats[n] = material(n)
            o.set_material(k, mats[n])
    say('%d meshes, %d materials' % (len([q for q in mesh if q]), len(mats)))
    sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); fn = unreal.SubobjectDataBlueprintFunctionLibrary; count = 0
    together = {}
    for p in M['places']: together.setdefault(p['mesh'], []).extend(p['at'])
    for i, at in together.items():
        if mesh[i] is None: continue
        if len(at) == 1:
            t = place(at[0]); a = actors.spawn_actor_from_object(mesh[i], t.translation); a.set_actor_transform(t, False, False); a.set_actor_label('%s_%d' % (M['meshes'][i]['kind'], i)); count += 1; continue
        a = actors.spawn_actor_from_class(unreal.Actor, unreal.Vector()); a.set_actor_label('%s_%d' % (M['meshes'][i]['kind'], i)); h = sub.k2_gather_subobject_data_for_instance(a); new, why = sub.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=h[0], new_class=unreal.HierarchicalInstancedStaticMeshComponent))
        c = fn.get_object(sub.k2_find_subobject_data_from_handle(new)); c.set_static_mesh(mesh[i]); c.add_instances([place(q) for q in at], False, True); count += len(at)
        if M['meshes'][i]['grassy'] > .5: c.set_editor_property('cast_shadow', False)
    say('%d copies stand' % count)
    for x, y, z, w, d in M['water']:
        a = actors.spawn_actor_from_object(lib.load_asset('/Engine/BasicShapes/Plane'), unreal.Vector(x * 100, z * 100, y * 100)); a.set_actor_scale3d(unreal.Vector(w, d, 1)); a.static_mesh_component.set_material(0, material('water')); a.set_actor_label('water')
    sun = next((l for l in M['lights'] if l['kind'] == 'DirectionalLight3D'), None); d = [-q for q in sun['at'][6:9]] if sun else [-.5, -.7, .4]
    a = actors.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 2000), unreal.MathLibrary.make_rot_from_x(unreal.Vector(d[0], d[2], d[1]))); c = a.light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_intensity(8.0); c.set_editor_property('atmosphere_sun_light', True); c.set_editor_property('use_temperature', True); c.set_editor_property('temperature', 4900.0)
    actors.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector()); a = actors.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 1000)); a.light_component.set_mobility(unreal.ComponentMobility.MOVABLE); a.light_component.set_editor_property('real_time_capture', True)
    a = actors.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, -50)); f = a.component; f.set_editor_property('fog_density', .02); f.set_editor_property('enable_volumetric_fog', True); actors.spawn_actor_from_class(unreal.VolumetricCloud, unreal.Vector())
    for l in M['lights']:
        if l['kind'] != 'OmniLight3D': continue
        o = l['at'][9:12]; a = actors.spawn_actor_from_class(unreal.PointLight, unreal.Vector(o[0] * 100, o[2] * 100, o[1] * 100)); c = a.point_light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_intensity(l['energy'] * 900); c.set_light_color(unreal.LinearColor(*l['colour'], 1)); c.set_attenuation_radius(l['wide'] * 100); c.set_cast_shadows(False)
    a = actors.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(1800, 2500, 1150)); a.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(unreal.Vector(1800, 2500, 1150), unreal.Vector(-100, -300, 0)), False); a.set_actor_label('Canh')
    unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(unreal.Vector(1800, 2500, 1150), a.get_actor_rotation())
    lib.save_directory(ROOT, False, True); levels.save_current_level(); say('DONE')
if __name__ == '__main__': main()
