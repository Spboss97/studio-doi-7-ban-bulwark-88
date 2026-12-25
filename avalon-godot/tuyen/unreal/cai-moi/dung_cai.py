"""Cai anew, step 6, inside Unreal: brings cai.glb and the hair in, gives them their stuffs, sets him in a yard of stone under an evening sky, takes pictures (Anh/cai-moi_*.png).
UnrealEditor.exe AvalonThu.uproject -ExecCmds="py E:/AI/Avalon-Unreal/cai-moi/dung_cai.py"   (add -ini:EditorPerProjectUserSettings:[/Script/UnrealEd.EditorPerformanceSettings]:bThrottleCPUWhenNotForeground=False, or behind another window it goes at three frames a second; -LangGiu keeps the window open, -LangChup only takes pictures, -CaiMau only makes the stuffs and the light anew, -CaiXuongMoi when the bones have changed: what stood on the old ones is taken away first)"""
import os, sys, time, traceback, json, unreal
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); import dung_lang as L; from dung_lang import lib, mel, actors, levels, tools, custom, link, NOISE, say, put_, fresh, LINE, D
RA = HERE + '/ra'; TO = '/Game/Avalon/CaiMoi'; P = unreal.MaterialProperty; MODE = unreal.MaterialShadingModel
def tex(n, kind='colour'):
    o = lib.load_asset(TO + '/Anh/' + n)
    if kind != 'colour': o.set_editor_property('srgb', False); o.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_NORMALMAP if kind == 'normal' else unreal.TextureCompressionSettings.TC_MASKS); o.set_editor_property('flip_green_channel', kind == 'normal')
    return o
def new(n):
    p = TO + '/Mat/' + n
    if lib.does_asset_exist(p): m = lib.load_asset(p); mel.delete_all_material_expressions(m)
    else: m = tools.create_asset(n, TO + '/Mat', unreal.Material, unreal.MaterialFactoryNew())
    E = lambda c, x, y, **k: (lambda e: ([e.set_editor_property(a, b) for a, b in k.items()], e)[1])(mel.create_material_expression(m, c, x, y)); return m, E
def number(E, v, prop, y=300): c = E(unreal.MaterialExpressionConstant, -200, y, r=v); mel.connect_material_property(c, '', prop)
def sample(E, t, x, y, kind=None): return E(unreal.MaterialExpressionTextureSample, x, y, texture=t, sampler_type=getattr(unreal.MaterialSamplerType, dict(normal='SAMPLERTYPE_NORMAL', masks='SAMPLERTYPE_MASKS').get(kind, 'SAMPLERTYPE_COLOR')))
def done(m, k): mel.recompile_material(m); return m
def stuffs():
    out = {}
    for n, metal, tint in (('leather', 0, 1.15), ('linen', 0, 1.25), ('wool', 0, 1.15), ('brass', 1, 1.6)):
        m, E = new('C_' + n); m.set_editor_property('used_with_skeletal_mesh', True); m.set_editor_property('two_sided', n in ('linen', 'wool')); d = sample(E, tex(n + '_d', 'masks'), -900, 0, 'masks'); q = sample(E, tex(n + '_n', 'normal'), -900, 400, 'normal'); vc = E(unreal.MaterialExpressionVertexColor, -900, -250)
        c = custom(m, 'return pow(max(V.rgb, 0), 2.2) * pow(max(T.r, .02) * 2, 1.15) * %f;' % tint, ['V', 'T'], 3, -500, 0); link(vc, '', c, 'V'); link(d, 'RGB', c, 'T'); mel.connect_material_property(c, '', P.MP_BASE_COLOR); mel.connect_material_property(d, 'B', P.MP_ROUGHNESS); mel.connect_material_property(q, 'RGB', P.MP_NORMAL); number(E, metal, P.MP_METALLIC, 500)
        if n in ('linen', 'wool'): m.set_editor_property('shading_model', MODE.MSM_CLOTH); f = custom(m, 'return C * .55 + .012;', ['C'], 3, -300, 200); link(c, '', f, 'C'); mel.connect_material_property(f, '', P.MP_SUBSURFACE_COLOR); number(E, .55, P.MP_CUSTOM_DATA0, 650)
        out[n] = done(m, n)
    pr = TO + '/Mat/Da'; prof = lib.load_asset(pr) if lib.does_asset_exist(pr) else tools.create_asset('Da', TO + '/Mat', unreal.SubsurfaceProfile, unreal.SubsurfaceProfileFactory())
    try: s = prof.get_editor_property('settings'); s.set_editor_property('mean_free_path_distance', 1.1); s.set_editor_property('surface_albedo', unreal.LinearColor(.86, .62, .52, 1)); s.set_editor_property('mean_free_path_color', unreal.LinearColor(1., .42, .28, 1)); prof.set_editor_property('settings', s)
    except Exception as e: say('profile: %s' % e)
    for n, t, rough in (('skin_torso', 'than_6', .50), ('skin_limb', 'than_0', .50), ('skin_face', 'than_7', .49), ('lip', 'than_7', .34)):
        m, E = new('C_' + n); m.set_editor_property('used_with_skeletal_mesh', True); m.set_editor_property('shading_model', MODE.MSM_SUBSURFACE_PROFILE); m.set_editor_property('subsurface_profile', prof); d = sample(E, tex(t), -900, 0); vc = E(unreal.MaterialExpressionVertexColor, -900, -250); uv = E(unreal.MaterialExpressionTextureCoordinate, -1200, 300)
        c = custom(m, 'float3 c = T * lerp(float3(.42, .30, .27), 1, saturate(V.r * 1.15)); return lerp(c * float3(.90, .80, .74), float3(.030, .014, .008), V.g * .85);', ['V', 'T'], 3, -500, 0); link(vc, '', c, 'V'); link(d, 'RGB', c, 'T'); mel.connect_material_property(c, '', P.MP_BASE_COLOR)
        r = custom(m, NOISE + 'return %f + .05 * (f.b(float3(U * 260, 1)) - .47) + .10 * (f.b(float3(U * 14, 5)) - .47) + V.g * .3;' % rough, ['U', 'V'], 1, -500, 300); link(uv, '', r, 'U'); link(vc, '', r, 'V'); mel.connect_material_property(r, '', P.MP_ROUGHNESS); number(E, .28, P.MP_SPECULAR, 420); number(E, .22, P.MP_OPACITY, 460)
        b = custom(m, NOISE + 'float2 p = U * 520; float e = .6; float a = f.n(float3(p, 3)); float2 g = float2(f.n(float3(p + float2(e, 0), 3)) - a, f.n(float3(p + float2(0, e), 3)) - a); return normalize(float3(-g * .035, 1));', ['U'], 3, -500, 600); link(uv, '', b, 'U'); mel.connect_material_property(b, '', P.MP_NORMAL); out[n] = done(m, n)
    for n, t, rough, k in (('eyewhite', 'than_2', .22, '.80'), ('iris', 'than_3', .08, '1.9'), ('mouth', 'than_4', .4, '.5'), ('teeth', 'than_4', .3, '.7'), ('gums', 'than_5', .4, '.6')):
        m, E = new('C_' + n); m.set_editor_property('used_with_skeletal_mesh', True); d = sample(E, tex(t), -900, 0); vc = E(unreal.MaterialExpressionVertexColor, -900, -250); c = custom(m, 'return T * %s * lerp(.35, 1, V.r);' % k, ['V', 'T'], 3, -500, 0); link(vc, '', c, 'V'); link(d, 'RGB', c, 'T'); mel.connect_material_property(c, '', P.MP_BASE_COLOR); number(E, rough, P.MP_ROUGHNESS); out[n] = done(m, n)
    m, E = new('C_lash'); m.set_editor_property('used_with_skeletal_mesh', True); m.set_editor_property('two_sided', True); m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED); d = sample(E, tex('than_1'), -900, 0); a = E(unreal.MaterialExpressionMultiply, -400, 200, const_b=1.2); link(d, 'A', a, 'A'); mel.connect_material_property(a, '', P.MP_OPACITY_MASK); c = E(unreal.MaterialExpressionConstant3Vector, -400, 0, constant=unreal.LinearColor(.012, .007, .005, 1)); mel.connect_material_property(c, '', P.MP_BASE_COLOR); number(E, .7, P.MP_ROUGHNESS); out['lash'] = done(m, 'lash')
    m, E = new('C_cornea'); m.set_editor_property('used_with_skeletal_mesh', True); m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED); number(E, 0., P.MP_OPACITY_MASK); out['cornea'] = done(m, 'cornea')
    m, E = new('C_toc'); m.set_editor_property('shading_model', MODE.MSM_HAIR); m.set_editor_property('used_with_hair_strands', True); h = E(unreal.MaterialExpressionHairAttributes, -900, 0); c = custom(m, 'float3 a = float3(.052, .021, .0085), b = float3(.150, .064, .025); return lerp(a, b, S * S) * lerp(.72, 1.22, U.y);', ['S', 'U'], 3, -500, 0)
    ok = [mel.connect_material_expressions(h, o, c, i) for o, i in (('Seed', 'S'), ('Root UV', 'U'))]
    if not all(ok): say('hair outputs %s %s' % (ok, [str(x) for x in mel.get_material_expression_output_names(h)] if hasattr(mel, 'get_material_expression_output_names') else '')); mel.disconnect_material_expressions if 0 else None; c = custom(m, 'return float3(.085, .035, .014);', [], 3, -500, 0)
    mel.connect_material_property(c, '', P.MP_BASE_COLOR); number(E, .36, P.MP_ROUGHNESS); number(E, .45, P.MP_SPECULAR, 400); number(E, .35, P.MP_METALLIC, 500); out['toc'] = done(m, 'toc')
    for n, c in (('may', (.050, .0085, .0045, 1)), ('mi', (.004, .0025, .002, 1))): m, E = new('C_' + n); m.set_editor_property('shading_model', MODE.MSM_HAIR); m.set_editor_property('used_with_hair_strands', True); mel.connect_material_property(E(unreal.MaterialExpressionConstant3Vector, -400, 0, constant=unreal.LinearColor(*c)), '', P.MP_BASE_COLOR); number(E, .45, P.MP_ROUGHNESS); number(E, .3, P.MP_SPECULAR, 400); out[n] = done(m, n)
    m, E = new('C_san'); wp = E(unreal.MaterialExpressionWorldPosition, -900, 0); S_ = 'float2 g = W.xy / 74; g.x += .5 * fmod(abs(floor(g.y)), 2); float2 i = floor(g), q = abs(frac(g) - .5); float ed = .5 - max(q.x, q.y); float w = f.n(float3(W.xy * .06, 2)) * .014; float gap = smoothstep(.008 + w, .030 + w, ed); float tone = f.h(float3(i, 3)); float h = f.b(W * .035) * .8 + f.b(W * .16) * .35 + f.b(W * .7) * .15; '
    c = custom(m, NOISE + S_ + 'return lerp(float3(.022, .019, .015), float3(.150, .138, .122) * (.62 + .45 * tone) * (.45 + .85 * h), gap);', ['W'], 3, -500, 0); link(wp, '', c, 'W'); mel.connect_material_property(c, '', P.MP_BASE_COLOR); r = custom(m, NOISE + S_ + 'return lerp(.95, .60 + .30 * h, gap);', ['W'], 1, -500, 200); link(wp, '', r, 'W'); mel.connect_material_property(r, '', P.MP_ROUGHNESS)
    m.set_editor_property('tangent_space_normal', False); b = custom(m, NOISE + S_ + 'float H = h * .9 + gap * 1.1; float3 dx = ddx(W), dy = ddy(W); float3 N = float3(0, 0, 1), a = cross(dy, N), c = cross(N, dx); float k = dot(dx, a); float3 G = sign(k) * (ddx(H) * a + ddy(H) * c); return normalize(max(abs(k), 1e-5) * N - G);', ['W'], 3, -500, 500); link(wp, '', b, 'W'); mel.connect_material_property(b, '', P.MP_NORMAL); out['san'] = done(m, 'san'); return out
def bring():
    pics = [f for f in os.listdir(RA) if f.endswith(('.png', '.jpg'))]; D.bring([(RA + '/' + f, TO + '/Anh') for f in pics] + [(RA + '/' + f, TO + '/Than/' + f[:-4]) for f in os.listdir(RA) if f.endswith('.glb') and f != 'cai.glb']); say('body in'); tasks = []
    for f in ('toc.abc', 'may.abc', 'mi.abc'):
        t = unreal.AssetImportTask(); o = unreal.GroomImportOptions()
        for k, v in dict(filename=RA + '/' + f, destination_path=TO + '/Toc', automated=True, replace_existing=True, save=False, options=o).items(): t.set_editor_property(k, v)
        tasks.append(t)
    tools.import_asset_tasks(tasks); say('hair in: %s' % [str(p) for p in lib.list_assets(TO + '/Toc', True)])
PARTS = ('body', 'base_top', 'base_rolls', 'base_legs', 'gear_chest', 'gear_boots', 'gear_bracers', 'gear_shoulders', 'gear_scarf', 'gear_cloak', 'gear_strap'); GEAR = PARTS[4:]
HIDES = dict(base_top=('gear_chest',), base_rolls=('gear_chest', 'gear_bracers'), base_legs=('gear_boots',))      # the common clothes show where no gear lies over them
def worn(parts, on):      # parts: name -> component; on: the gear he wears
    for n, c in parts.items():
        v = n == 'body' or n in on or (n in HIDES and not any(g in on for g in HIDES[n])); c.set_visibility(v); c.set_hidden_in_game(not v)
def one(folder, cls): return next((q for q in (lib.load_asset(p) for p in lib.list_assets(TO + '/' + folder, True)) if isinstance(q, cls)), None)
def parts_():      # who -> the pieces he is made of, all following his bones
    r = {}
    for a in actors.get_all_level_actors():
        who, _, n = a.get_actor_label().partition('_'); n = n or 'body'
        if n in PARTS and isinstance(a, unreal.SkeletalMeshActor): r.setdefault(who, {})[n] = a.skeletal_mesh_component
    [k.set_leader_pose_component(d['body'], True) for d in r.values() for n, k in d.items() if n != 'body']; return r
def stand(who, at, on, body, an, mesh, mats):
    a = actors.spawn_actor_from_class(unreal.SkeletalMeshActor, at); a.set_actor_label(who); c = a.skeletal_mesh_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_skinned_asset_and_update(body); head = c.get_socket_transform('head', unreal.RelativeTransformSpace.RTS_COMPONENT); say('head at %s' % head.translation)
    for n in PARTS[1:]:      # every thing follows the bones of the body
        g = actors.spawn_actor_from_class(unreal.SkeletalMeshActor, at); g.set_actor_label(who + '_' + n); k = g.skeletal_mesh_component; k.set_mobility(unreal.ComponentMobility.MOVABLE); k.set_skinned_asset_and_update(mesh[n]); g.attach_to_component(c, '', unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.SNAP_TO_TARGET, False); k.set_leader_pose_component(c, True); k.set_update_animation_in_editor(True); k.set_editor_property('bounds_scale', 1.5); k.set_forced_lod(1)
    for n in ('toc', 'may', 'mi'):
        g = next((q for q in (lib.load_asset(p) for p in lib.list_assets(TO + '/Toc', True)) if isinstance(q, unreal.GroomAsset) and n in q.get_name()), None)
        if g is None: say('no hair ' + n); continue
        h = actors.spawn_actor_from_class(unreal.GroomActor, at); h.set_actor_label(who + '_' + n); k = h.groom_component; k.set_groom_asset(g); k.set_material(0, mats[n]); k.set_cast_shadow(n != 'mi'); k.set_mobility(unreal.ComponentMobility.MOVABLE); h.attach_to_component(c, 'head', unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.SNAP_TO_TARGET, False); h.set_actor_relative_transform(unreal.MathLibrary.make_relative_transform(unreal.Transform(), head), False, False); say('%s stands at %s' % (n, h.get_actor_location()))
    c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE); c.override_animation_data(an, True, True, 0., 1.); c.set_update_animation_in_editor(True); c.set_editor_property('bounds_scale', 1.5); c.set_forced_lod(1); worn(parts_()[who], on)
def build():
    lvl = '/Game/Avalon/CaiMoi/CaiMoi_San'; fresh(lvl); [lib.delete_directory(TO + '/' + q) for q in ('Di', 'Than') if '-CaiXuongMoi' in LINE and lib.does_directory_exist(TO + '/' + q)]; '-CaiMau' in LINE or bring(); mats = stuffs(); say('stuffs made'); body = one('Than/body', unreal.SkeletalMesh); an = one('Than/body', unreal.AnimSequence); mesh = {n: one('Than/' + n, unreal.SkeletalMesh) for n in PARTS}; say('parts %s' % {n: bool(m) for n, m in mesh.items()})
    for b_ in mesh.values():
      new_ = []
      for s in list(b_.get_editor_property('materials')):
          q = str(s.get_editor_property('material_slot_name')).lower(); t = next((x for x in sorted(mats, key=len, reverse=True) if x == q), None) or next((x for x in sorted(mats, key=len, reverse=True) if x in q), None); s.set_editor_property('material_interface', mats[t]) if t else say('slot unknown ' + q); new_.append(s)
      b_.set_editor_property('materials', new_); say('%s, %d slots' % (b_.get_name(), len(new_)))
    stand('Cai', unreal.Vector(), GEAR, body, an, mesh, mats); stand('Dan', unreal.Vector(150, 0, 0), (), body, an, mesh, mats)      # beside him the same Cai with all his gear off
    f = actors.spawn_actor_from_object(lib.load_asset('/Engine/BasicShapes/Plane'), unreal.Vector()); f.set_actor_scale3d(unreal.Vector(400, 400, 1)); f.static_mesh_component.set_material(0, mats['san']); f.set_actor_label('San')
    a = actors.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 900), unreal.MathLibrary.make_rot_from_x(unreal.Vector(-.62, -.66, -.42))); a.set_actor_label('Sun'); k = a.light_component; k.set_mobility(unreal.ComponentMobility.MOVABLE); k.set_intensity(5.); [k.set_editor_property(x, y) for x, y in dict(atmosphere_sun_light=True, use_temperature=True, temperature=5000., light_source_angle=2.).items()]
    actors.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector()); a = actors.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 500)); a.light_component.set_mobility(unreal.ComponentMobility.MOVABLE); a.light_component.set_editor_property('real_time_capture', True); a.light_component.set_intensity(1.8)
    a = actors.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector()); a.component.set_editor_property('fog_density', .35); a.component.set_editor_property('fog_height_falloff', .02); a.component.set_editor_property('start_distance', 700.); a.component.set_editor_property('fog_inscattering_luminance', unreal.LinearColor(.34, .33, .32, 1)); a.component.set_editor_property('sky_atmosphere_ambient_contribution_color_scale', unreal.LinearColor(0, 0, 0, 1))
    for at, power, col, wide in (((-190, -170, 235), 34, (1, .80, .58), 60), ((230, -210, 225), 22, (.62, .78, 1), 60)):
        a = actors.spawn_actor_from_class(unreal.RectLight, unreal.Vector(*at), unreal.MathLibrary.find_look_at_rotation(unreal.Vector(*at), unreal.Vector(0, 0, 135))); k = a.light_component; k.set_mobility(unreal.ComponentMobility.MOVABLE); k.set_editor_property('intensity_units', unreal.LightUnits.CANDELAS); k.set_intensity(power); k.set_light_color(unreal.LinearColor(*col, 1)); k.set_editor_property('source_width', wide * 1.); k.set_editor_property('source_height', wide * 1.5); k.set_attenuation_radius(900.)
    v = actors.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector()); v.set_editor_property('unbound', True); s = v.get_editor_property('settings'); [put_(s, x, y) for x, y in dict(auto_exposure_min_brightness=1.2, auto_exposure_max_brightness=1.8, auto_exposure_bias=-.15, bloom_intensity=.35, vignette_intensity=.3).items()]; v.set_editor_property('settings', s)
    for i, (eye, look, fov) in enumerate((((75, 470, 130), (75, 0, 92), 52), ((280, 400, 130), (150, 0, 92), 46), ((220, -410, 150), (150, 0, 92), 47), ((110, 200, 153), (150, 0, 136), 46), ((-60, 440, 130), (0, 0, 92), 46), ((-150, -400, 150), (0, 0, 92), 47))): a = actors.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(*eye)); a.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(unreal.Vector(*eye), unreal.Vector(*look)), False); a.set_actor_label('Canh_%d' % i); a.camera_component.set_field_of_view(fov); a.camera_component.set_editor_property('constrain_aspect_ratio', False)
    lib.save_directory(TO, False, True); levels.save_current_level(); say('SAVED')
class Off(L.Shots):      # -CaiThao: takes one thing off after another and looks (Anh/thao_0..6.png); saves nothing
    def __init__(s): s.wear = [tuple(g for g in GEAR if g != q) for q in GEAR] + [()]; super().__init__('thao'); c = s.cams[4]; b = s.cams[5]; h = s.home[4]; k = s.home[5]; s.cams = [c] * 5 + [b, c]; s.home = [h] * 5 + [k, h]; s.look()
    def look(s): worn(parts_()['Cai'], s.wear[s.i]); say('off: %s' % ([g for g in GEAR if g not in s.wear[s.i]],)); super().look()
class Shots(L.Shots):      # and at the end the window looks at him from the front
    def tick(s, dt):
        super().tick(dt)
        if s.step == 'end': s.step = 'rest'; s.i = 0; s.hold(); levels.editor_set_game_view(True)
def main():
  try:
      say('Cai begins'); levels.load_level('/Game/Avalon/CaiMoi/CaiMoi_San') if '-LangChup' in LINE or '-CaiThao' in LINE else build(); parts_()
      if '-KhongAnh' in LINE: say('DONE without pictures'); unreal.SystemLibrary.quit_editor(); return
      shots = Off() if '-CaiThao' in LINE else Shots('cai-moi')
  except Exception: say(traceback.format_exc()); '-LangGiu' in LINE or unreal.SystemLibrary.quit_editor()

if __name__ == '__main__': main()
