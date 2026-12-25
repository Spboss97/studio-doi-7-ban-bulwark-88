"""The stuffs of the forest map as materials of Unreal, made in code: ground of five painted layers, rock with moss on what faces the sky, wood along its grain, leaves, stream, lake, and things that shine. Textures: Poly Haven (CC0)."""
import unreal
lib = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary; tools = unreal.AssetToolsHelpers.get_asset_tools(); P = unreal.MaterialProperty; X = lambda n: getattr(unreal, 'MaterialExpression' + n); HOME = '/Game/Rung/Vat'; CHAT = '/Game/Rung/Chat/'
NOISE = 'struct F { float h(float3 p) { p = frac(p * 0.1031); p += dot(p, p.zyx + 31.32); return frac((p.x + p.y) * p.z); } float n(float3 p) { float3 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(lerp(h(i), h(i + float3(1,0,0)), f.x), lerp(h(i + float3(0,1,0)), h(i + float3(1,1,0)), f.x), f.y), lerp(lerp(h(i + float3(0,0,1)), h(i + float3(1,0,1)), f.x), lerp(h(i + float3(0,1,1)), h(i + float3(1,1,1)), f.x), f.y), f.z); } float b(float3 p) { return n(p) * 0.5 + n(p * 2.03) * 0.25 + n(p * 4.1) * 0.125 + n(p * 8.3) * 0.0625; } } f; '
S = 'GetMaterialSharedSampler(%sSampler, View.MaterialTextureBilinearWrapedSampler)'
def tex(t, uv): return 'Texture2DSample(%s, %s, %s)' % (t, S % t, uv)
def bump(t, uv): return 'float3(%s.rg * 2 - 1, 0)' % tex(t, uv)
def plain_tex(path):      # a streamed ("virtual") picture cannot be read by code nodes: a plain copy of it can
    o = lib.load_asset(path); assert o, path
    if not o.get_editor_property('virtual_texture_streaming'): return o
    to = HOME + '/Anh/' + o.get_name()
    if not lib.does_asset_exist(to): o = lib.duplicate_asset(path, to); o.set_editor_property('virtual_texture_streaming', False); lib.save_loaded_asset(o)
    return lib.load_asset(to)
class Mat:
    """a material being made: nodes by name, code in between"""
    def __init__(s, name, **props):
        p = HOME + '/' + name; s.m = lib.load_asset(p) if lib.does_asset_exist(p) else tools.create_asset(name, HOME, unreal.Material, unreal.MaterialFactoryNew()); mel.delete_all_material_expressions(s.m); s.at = {}; s.y = 0
        for k, v in dict(used_with_instanced_static_meshes=True, used_with_nanite=True, **props).items(): s.m.set_editor_property(k, v)
    def node(s, cls, **k):
        e = mel.create_material_expression(s.m, X(cls), -1400, s.y); s.y += 130; [e.set_editor_property(a, b) for a, b in k.items()]; return e
    def get(s, n):
        if n not in s.at: s.at[n] = {'W': lambda: s.node('WorldPosition'), 'N': lambda: s.node('VertexNormalWS'), 'T': lambda: s.node('Time'), 'U': lambda: s.node('TextureCoordinate'), 'V': lambda: s.node('VertexColor'), 'A': lambda: s.at.setdefault('A', s.get('V')), 'C': lambda: s.node('CameraPositionWS'), 'O': lambda: s.node('ObjectPositionWS'), 'I': lambda: s.node('PerInstanceRandom'), 'Q': lambda: s.node('PixelDepth'), 'D': lambda: s.node('SceneDepth')}[n]()
        return s.at[n]
    def texture(s, n, path, kind='Color'): o = plain_tex(path); s.at[n] = s.node('TextureObject', texture=o, sampler_type=getattr(unreal.MaterialSamplerType, 'SAMPLERTYPE_' + kind.upper())); return s
    def surface(s, n, chat, rough='arm'): s.texture(n + 'c', CHAT + chat + '/Diffuse'); s.texture(n + 'n', CHAT + chat + '/nor_dx', 'Normal'); s.texture(n + 'a', CHAT + chat + '/' + rough, 'Masks'); return s
    def scalar(s, n, v): s.at[n] = s.node('ScalarParameter', parameter_name=n, default_value=v); return s
    def colour(s, n, v): s.at[n] = s.node('VectorParameter', parameter_name=n, default_value=unreal.LinearColor(*v)); return s
    def layer(s, n): s.at[n] = s.node('LandscapeLayerSample', parameter_name=n); return s
    def code(s, text, inputs, size, more=()):
        c = mel.create_material_expression(s.m, unreal.MaterialExpressionCustom, -500, s.y); s.y += 260; c.set_editor_property('code', text); c.set_editor_property('output_type', getattr(unreal.CustomMaterialOutputType, 'CMOT_FLOAT%d' % size)); l = []
        for n in inputs: q = unreal.CustomInput(); q.set_editor_property('input_name', n); l.append(q)
        c.set_editor_property('inputs', l); l = []
        for n, k in more: q = unreal.CustomOutput(); q.set_editor_property('output_name', n); q.set_editor_property('output_type', getattr(unreal.CustomMaterialOutputType, 'CMOT_FLOAT%d' % k)); l.append(q)
        if l: c.set_editor_property('additional_outputs', l)
        for n in inputs: assert mel.connect_material_expressions(s.get(n), 'A' if n == 'A' else '', c, n), n
        return c
    def out(s, e, prop, pin=''): assert mel.connect_material_property(e, pin, getattr(P, 'MP_' + prop)), (pin, prop); return s
    def done(s): mel.layout_material_expressions(s.m); mel.recompile_material(s.m); lib.save_loaded_asset(s.m); return s.m
GROUND = NOISE + '''float2 p = W.xy * .01; float n1 = f.b(float3(p * .33, 1)), n2 = f.b(float3(p * 1.7, 4)), n3 = f.n(float3(p * .09, 9)); float far = saturate(length(W - C) / 9000 - .3);
struct G { float2 r(float2 v, float a) { float c = cos(a), s = sin(a); return float2(c * v.x - s * v.y, s * v.x + c * v.y); } } g; float m = smoothstep(.36, .56, f.n(float3(p * .6, 3)));
#define C2(X, k) lerp(%s.rgb, %s.rgb, m)
#define N1(X, k) (%s.rg * 2 - 1)
#define A1(X, k) %s.rgb
float3 ec = C2(E, 2.3), pc = C2(H, 2.7), lc = C2(L, 2.1), mc = C2(M, 2.6), gc = C2(R, 2.4), kc = C2(K, 1.9); lc = lerp(lc, kc * 1.15, smoothstep(.42, .56, f.b(float3(p * .8, 14))) * .75);
float3 k = float3(.299, .587, .114); float we = saturate(1 - WP - WG - WM - WL); float5_
float a0 = we * (.45 + dot(ec, k) * 1.6), a1 = WP * (.55 + dot(pc, k) * 1.2), a2 = WG * (.4 + dot(gc, k) * 2), a3 = WM * (.45 + dot(mc, k) * 1.5), a4 = WL * (.3 + dot(lc, k) * 2.4); float top = max(max(max(a0, a1), max(a2, a3)), a4) - .16; a0 = max(a0 - top, 0); a1 = max(a1 - top, 0); a2 = max(a2 - top, 0); a3 = max(a3 - top, 0); a4 = max(a4 - top, 0); float s = a0 + a1 + a2 + a3 + a4 + 1e-5;
float3 c = (ec * float3(.33, .32, .31) * a0 + pc * float3(.80, .765, .72) * a1 + gc * float3(.50, .49, .47) * a2 + mc * float3(.17, .23, .15) * a3 + lc * float3(.25, .235, .215) * a4) / s; c *= lerp(.62, 1.35, smoothstep(.25, .7, n1)) * lerp(.8, 1.15, n2);
float2 b = (N1(E, 2.3) * a0 * .7 + N1(H, 2.7) * a1 * .7 + N1(R, 2.4) * a2 * 1. + N1(M, 2.6) * a3 * .9 + N1(L, 2.1) * a4 * 1.) / s; float ro = (A1(E, 2.3).g * a0 + A1(H, 2.7).g * a1 + A1(R, 2.4).g * a2 + A1(M, 2.6).g * a3 + A1(L, 2.1).g * a4) / s; float ao = (A1(E, 2.3).r * a0 + A1(H, 2.7).r * a1 + A1(R, 2.4).r * a2 + A1(M, 2.6).r * a3 + A1(L, 2.1).r * a4) / s;
float st = smoothstep(.93, .76, N.z + (n2 - .5) * .2); float2 sw = abs(N.x) > abs(N.y) ? W.yz : W.xz; float3 rk = Texture2DSample(Ec, GetMaterialSharedSampler(EcSampler, View.MaterialTextureBilinearWrapedSampler), sw * .0065).rgb; c = lerp(c, dot(rk, k).xxx * float3(.62, .60, .56) * lerp(.6, 1.3, f.b(W * float3(.011, .011, .03))), st); b *= 1 - st; float wet = smoothstep(-20, -62, W.z) * (W.y < 3000); c *= lerp(1, .5, wet); ro = lerp(ro, .38, wet * .8); Nor = normalize(float3(b, 1)); Rou = lerp(saturate(max(ro * 1.1, .86)), .42, wet * .8); Occ = ao; return c;'''
def ground():
    m = Mat('M_Dat'); [m.surface(n, c) for n, c in (('E', 'brown_mud_03'), ('H', 'brown_mud_02'), ('L', 'forest_leaves_04'), ('M', 'forest_leaves_02'), ('R', 'river_small_rocks'), ('K', 'leaves_forest_ground'))]; [m.layer(n) for n in ('Path', 'Gravel', 'Moss', 'Leaf', 'Earth')]; m.at.update(WP=m.at['Path'], WG=m.at['Gravel'], WM=m.at['Moss'], WL=m.at['Leaf'])
    q = lambda t, uv: 'Texture2DSample(X##%s, GetMaterialSharedSampler(X##%sSampler, View.MaterialTextureBilinearWrapedSampler), %s)' % (t, t, uv); code = GROUND.replace('float5_', '') % (q('c', 'p / k'), q('c', 'g.r(p, 2.1) / k * .83 + .37'), q('n', 'p / k'), q('a', 'p / k'))
    c = m.code(code, ['W', 'N', 'C', 'WP', 'WG', 'WM', 'WL'] + [a + b for a in 'EHLMRK' for b in 'cna' if a != 'K' or b == 'c'], 3, (('Nor', 3), ('Rou', 1), ('Occ', 1))); m.out(c, 'BASE_COLOR').out(c, 'NORMAL', 'Nor').out(c, 'ROUGHNESS', 'Rou').out(c, 'AMBIENT_OCCLUSION', 'Occ').out(m.node('Constant', r=.22), 'SPECULAR'); return m.done()
TRI = NOISE + '''struct T3 { float3 w(float3 n) { float3 a = pow(abs(n), 5); return a / (a.x + a.y + a.z); } } t3; float3 w = t3.w(N); float3 p = W * .01 / Size; float2 ux = p.yz * float2(1, -1), uy = p.xz * float2(1, -1), uz = p.xy;
float3 c = %s.rgb * w.x + %s.rgb * w.y + %s.rgb * w.z; float2 nx = %s.rg * 2 - 1, ny = %s.rg * 2 - 1, nz = %s.rg * 2 - 1; float3 b = normalize(float3(0, nx.x, -nx.y) * w.x + float3(ny.x, 0, -ny.y) * w.y + float3(nz.x, nz.y, 0) * w.z + N * .8); b = normalize(lerp(N, b, Bite)); float3 a = %s.rgb * w.x + %s.rgb * w.y + %s.rgb * w.z;
float l = dot(c, float3(.3, .6, .1)); c = lerp(l.xxx, c, .62) * Tint.rgb * (V * 2); float h = f.b(W * .021); float under = saturate(b.z * .55 + .45); c *= lerp(.62, 1.12, under) * lerp(.7, 1.2, h);
float g = smoothstep(.50, .62, saturate(b.z) * .62 + f.b(W * .012) * .52 + f.b(W * .07) * .18 - (1 - Moss) * .6); float3 gr = lerp(float3(.026, .034, .010), float3(.078, .092, .028), f.b(W * .16) * 1.1) ; gr *= .75 + .6 * f.n(W * .9); c = lerp(c, gr, g * .93); b = normalize(lerp(b, N + (float3(f.n(W * .5), f.n(W * .5 + 9), f.n(W * .5 + 21)) - .5) * .9, g * .7));
float wet = smoothstep(-42, -70, W.z); c *= lerp(1, .45, wet); Nor = b; Rou = saturate(lerp(a.g * 1.05, .95, g) - wet * .4); Occ = a.r; return c;''' % (*[tex('Rc', u) for u in ('ux', 'uy', 'uz')], *[tex('Rn', u) for u in ('ux', 'uy', 'uz')], *[tex('Ra', u) for u in ('ux', 'uy', 'uz')])
def rock(name, chat='mossy_rock', size=1.9, moss=.6, tint=(1, 1, 1, 1), bite=1.):
    m = Mat(name, tangent_space_normal=False).surface('R', chat).scalar('Size', size).scalar('Moss', moss).scalar('Bite', bite).colour('Tint', tint); c = m.code(TRI, ['W', 'N', 'V', 'Size', 'Moss', 'Bite', 'Tint', 'Rc', 'Rn', 'Ra'], 3, (('Nor', 3), ('Rou', 1), ('Occ', 1))); m.out(c, 'BASE_COLOR').out(c, 'NORMAL', 'Nor').out(c, 'ROUGHNESS', 'Rou').out(c, 'AMBIENT_OCCLUSION', 'Occ'); return m.done()
def wood(name, chat, tint=(1, 1, 1, 1), moss=0., turn=False, scale=1., grey=.5, bite=1.):      # along its own uv (the grain); moss and dust on what faces the sky
    m = Mat(name).surface('R', chat).colour('Tint', tint).scalar('Moss', moss); uv = '(U.yx' if turn else '(U.xy'
    c = m.code(NOISE + 'float2 u = %s * %f); float3 c = %s.rgb; float l = dot(c, float3(.3, .6, .1)); c = lerp(c, l.xxx, %f) * Tint.rgb * (V * 2); c *= lerp(.6, 1.35, f.b(W * .013)); float3 a = %s.rgb; float g = smoothstep(.5, .66, N.z * .55 + f.b(W * .02) * .75 - (1 - Moss) * .7); c = lerp(c, float3(.07, .075, .016) * (.6 + f.b(W * .2)), g * .85); float2 n = (%s.rg * 2 - 1) * %f; Nor = normalize(float3(n, 1)); Rou = saturate(a.g * 1.08 + g * .2); Occ = a.r; return c;' % (uv, scale, tex('Rc', 'u'), grey, tex('Ra', 'u'), tex('Rn', 'u'), bite), ['W', 'N', 'U', 'V', 'Moss', 'Tint', 'Rc', 'Rn', 'Ra'], 3, (('Nor', 3), ('Rou', 1), ('Occ', 1))); m.out(c, 'BASE_COLOR').out(c, 'NORMAL', 'Nor').out(c, 'ROUGHNESS', 'Rou').out(c, 'AMBIENT_OCCLUSION', 'Occ'); return m.done()
WIND = 'float g = f.n(float3(W.xy * .0016 - T * float2(.5, .14), 0)); float s = sin(T * 2.2 + W.x * .021 + W.y * .017); return float3(float2(.9, -.4) * (g * g + s * .16 * (.3 + g)), 0) * %f * saturate((W.z - O.z) / %f);'
def leaf(name='M_La', glow=0., wind=5.):
    m = Mat(name, two_sided=True, shading_model=unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE); c = m.code(NOISE + 'float2 q = abs(U - .5) * 2; float rib = 1 - smoothstep(0, .12, q.x); return pow(max(V, 0), 2.2) * (.7 + .6 * f.n(W * .35)) * (1 - .25 * rib);', ['V', 'U', 'W'], 3); m.out(c, 'BASE_COLOR'); s = m.code('return C2 * .55;', ['C2'], 3) if 0 else None
    k = m.node('Multiply', const_b=.6); mel.connect_material_expressions(c, '', k, 'A'); m.out(k, 'SUBSURFACE_COLOR'); r = m.node('Constant', r=.72); m.out(r, 'ROUGHNESS'); w = m.code(NOISE + WIND % (wind, 60.), ['W', 'T', 'O'], 3); m.out(w, 'WORLD_POSITION_OFFSET')
    if glow: e = m.code(NOISE + 'return pow(max(V, 0), 2.6) * %f * (.75 + .35 * sin(T * 1.3 + O.x * .01 + O.y * .013));' % glow, ['V', 'T', 'O', 'W'], 3); m.out(e, 'EMISSIVE_COLOR')
    return m.done()
def card(name, chat, tint, grey=.0, glow=0., lum=1.):      # leaves out of a photographed model, turned to autumn: chat = path of its textures (diff with the cut-out, normal, arm)
    d, n, a = chat; m = Mat(name, two_sided=True, blend_mode=unreal.BlendMode.BLEND_MASKED, shading_model=unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE); m.texture('Rc', d).texture('Rn', n, 'Normal'); m.colour('Tint', tint)
    c = m.code(NOISE + 'float4 t = %s; Cut = t.a; float l = dot(t.rgb, float3(.3, .6, .1)); float h = f.n(float3(O.xy * .013, 3)); float3 k = lerp(Tint.rgb, Tint.rgb * float3(1.12, .84, .7), h * h); float3 o = lerp(t.rgb, l * 2.6 * k, %f) * %f * lerp(.75, 1.25, f.n(W * .03)); Nor = normalize(float3(%s.rg * 2 - 1, 1)); return o;' % (tex('Rc', 'U'), grey, lum, tex('Rn', 'U')), ['U', 'W', 'O', 'Tint', 'Rc', 'Rn'], 3, (('Cut', 1), ('Nor', 3)))
    m.out(c, 'BASE_COLOR').out(c, 'OPACITY_MASK', 'Cut').out(c, 'NORMAL', 'Nor'); k = m.node('Multiply', const_b=.75); mel.connect_material_expressions(c, '', k, 'A'); m.out(k, 'SUBSURFACE_COLOR'); m.out(m.node('Constant', r=.7), 'ROUGHNESS'); return m.done()
def scan(name, pics, grey=.5, tint=(1, 1, 1, 1), moss=.5, lum=1., bite=1.):      # a photographed rock with its own pictures, greyed a little to this place, moss on what faces the sky
    d, n, r = pics; m = Mat(name, tangent_space_normal=True); m.texture('Rc', d).texture('Rn', n, 'Normal'); m.colour('Tint', tint).scalar('Moss', moss); m.at['X'] = m.node('PixelNormalWS') if 0 else m.node('VertexNormalWS')
    c = m.code(NOISE + 'float3 c = %s.rgb; float l = dot(c, float3(.3, .6, .1)); c = lerp(c, l.xxx, %f) * Tint.rgb * %f * lerp(.75, 1.2, f.b(W * .013)); float2 n = %s.rg * 2 - 1; float up = saturate(N.z + n.y * .25); float g = smoothstep(.52, .66, up * .6 + f.b(W * .011) * .5 + f.b(W * .06) * .22 - (1 - Moss) * .6 + (l - .2) * .25); float3 gr = lerp(float3(.026, .034, .010), float3(.076, .090, .028), f.b(W * .13) * 1.1) * (.7 + .6 * f.n(W * .8)); c = lerp(c, gr, g * .92); float wet = smoothstep(-42, -70, W.z); c *= lerp(1, .45, wet); Nor = normalize(float3(n * lerp(%f, .5, g), 1)); Rou = saturate(lerp(.82, .97, g) - wet * .4); return c;' % (tex('Rc', 'U'), grey, lum, tex('Rn', 'U'), bite), ['W', 'N', 'U', 'Moss', 'Tint', 'Rc', 'Rn'], 3, (('Nor', 3), ('Rou', 1))); m.out(c, 'BASE_COLOR').out(c, 'NORMAL', 'Nor').out(c, 'ROUGHNESS', 'Rou'); return m.done()
def plain(name, rough, metal, glow=0.):
    m = Mat(name); c = m.code(NOISE + 'return pow(max(V, 0), 2.2) * (.6 + .8 * f.b(W * .12));', ['V', 'W'], 3); m.out(c, 'BASE_COLOR').out(m.node('Constant', r=rough), 'ROUGHNESS').out(m.node('Constant', r=metal), 'METALLIC')
    if glow: e = m.code(NOISE + 'return pow(max(V, 0), 2.2) * %f * (.8 + .35 * f.n(float3(T * 3.1, O.x, O.y)));' % glow, ['V', 'T', 'O'], 3); m.out(e, 'EMISSIVE_COLOR')
    return m.done()
def flame():      # what glows inside a lantern
    m = Mat('M_Lua'); e = m.code(NOISE + 'return float3(1, .40, .10) * 9 * (.8 + .35 * f.n(float3(T * 3.1, O.x, O.y)));', ['T', 'O'], 3); m.out(e, 'EMISSIVE_COLOR'); return m.done()
def stream(still=False):
    """Unreal's own water (Single Layer Water, as the Water plugin has it): it dims what lies under it by depth. The stream has white water where it falls or squeezes under the bridge, carried along by two waves that take turns; the lake lies still under a light wind."""
    m = Mat('M_Ho' if still else 'M_Suoi', blend_mode=unreal.BlendMode.BLEND_OPAQUE, shading_model=unreal.MaterialShadingModel.MSM_SINGLE_LAYER_WATER, tangent_space_normal=False)
    if still: code = NOISE + 'float2 p = W.xy * .01; float t = T * .2; float e = .07; float a = f.b(float3(p * .9 + t * .5, t)), b = f.b(float3((p + float2(e, 0)) * .9 + t * .5, t)), c = f.b(float3((p + float2(0, e)) * .9 + t * .5, t)); float q = f.n(float3(p * 5 - t, t * 2)), r = f.n(float3((p + float2(.03, 0)) * 5 - t, t * 2)), s = f.n(float3((p + float2(0, .03)) * 5 - t, t * 2)); Nor = normalize(float3((a - b) * .5 + (q - r) * .07, (a - c) * .5 + (q - s) * .07, 1)); Rou = .06; Opa = 0; float em = f.b(float3(p * .16, 7)); Sca = lerp(float3(.0012, .0050, .0040), float3(.0014, .0046, .0054), smoothstep(.35, .65, em)); Abs = float3(.0130, .0030, .0036); return float3(.05, .07, .065);'
    else: code = NOISE + '''float v = lerp(.6, 2.2, saturate(V.r * 1.3)); float a = frac(T * .5), b = frac(T * .5 + .5), k = abs(1 - 2 * a); float2 u = U; float2 A = float2(u.x - a * v * 2, u.y), B = float2(u.x - b * v * 2 + 3.7, u.y);
        #define G(p, z) f.b(float3((p).x * 1.6, (p).y * 4.4, z))
        #define H(p, z) f.n(float3((p).x * 5.5, (p).y * 13, z))
        float n = lerp(G(A, 1), G(B, 5), k), nx = lerp(G(A + float2(.08, 0), 1), G(B + float2(.08, 0), 5), k), ny = lerp(G(A + float2(0, .05), 1), G(B + float2(0, .05), 5), k); float h = lerp(H(A, 2), H(B, 8), k);
        float3 along = normalize(float3(L.xy, 0)), side = float3(-along.y, along.x, 0); Nor = normalize(N + (along * (n - nx) + side * (n - ny)) * lerp(.9, 2.4, V.r) + (h - .5) * .16 * (along + side));
        float shallow = 1 - saturate(V.g * 3.2); float fo = smoothstep(.60, .88, V.r * .42 + n * .62 + h * .30 + shallow * .16 - .04) * saturate(V.r * 1.6 + shallow * .5) * lerp(1, .25, V.b); Rou = lerp(.08, .55, fo); Opa = fo * .92; Sca = float3(.0022, .0058, .0068); Abs = float3(.0150, .0046, .0034); return float3(.50, .54, .55);'''
    if not still: m.at['L'] = m.node('VertexTangentWS')
    c = m.code(code, ['W', 'T'] + ([] if still else ['U', 'V', 'N', 'L']), 3, (('Nor', 3), ('Rou', 1), ('Opa', 1), ('Sca', 3), ('Abs', 3))); m.out(c, 'BASE_COLOR').out(c, 'NORMAL', 'Nor').out(c, 'ROUGHNESS', 'Rou').out(c, 'OPACITY', 'Opa'); m.out(m.node('Constant', r=.4), 'SPECULAR'); w = m.node('SingleLayerWaterMaterialOutput'); g = m.node('Constant', r=.1); b = m.node('Constant', r=1.)
    names = [str(q) for q in mel.get_material_expression_input_names(w)]
    for e, pin, key in ((c, 'Sca', 'Scattering'), (c, 'Abs', 'Absorption'), (g, '', 'Phase'), (b, '', 'Color')): to = next(q for q in names if key.lower() in q.lower().replace(' ', '')); assert mel.connect_material_expressions(e, pin, w, to), to
    return m.done()
def all_():
    """the names the sculpted bodies carry -> materials"""
    return dict(bark=wood('M_VoSoi', 'bark_willow_02', (.25, .22, .195, 1), .12, bite=1.6), timber=wood('M_Coc', 'bark_brown_02', (.88, .74, .60, 1), .1, scale=.8, grey=.75, bite=1.2), plank=wood('M_Van', 'weathered_brown_planks', (.75, .62, .50, 1), .12, scale=.7, grey=.35), cut=wood('M_Cat', 'brown_planks_03', (.9, .72, .52, 1), 0., scale=1.4, grey=.8), rope=plain('M_Thung', .95, 0.), iron=plain('M_Sat', .55, .7), glow=plain('M_Den', .6, 0., 38.), rock=rock('M_Da', moss=.52, tint=(.92, .90, .86, 1)), block=rock('M_DaXay', size=1.5, moss=.42, tint=(.95, .92, .84, 1)), leaf=leaf(), shine=leaf('M_LaSang', 1.7), stream=stream())
