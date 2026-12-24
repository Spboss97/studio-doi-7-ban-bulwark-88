class_name Egg
extends Node3D
## The egg of a small creature and the nest it lies in. Six kinds of shell in eleven colours of the clans; it rocks when it is nearly hatched, cracks along the borders of its pieces, and bursts into just these.

const LOOK := {      # half its width, half its height, the deep and the pale colour of the shell
	"soi": [0.150, 0.215, "34373c", "8d9096"], "qua_sat": [0.125, 0.180, "121722", "3a4660"], "coc_dam": [0.165, 0.165, "16240f", "7f9a4c"],
	"doi_do": [0.120, 0.175, "3a0d12", "8a2c30"], "dom_lua": [0.140, 0.195, "0b0a0d", "2c2730"], "nhen_dem": [0.140, 0.190, "57505f", "d9d4de"]}
const PIECES := 14
static var shells := {}; static var stuff: ShaderMaterial; static var nests := {}
var kind := ""; var clan := 0; var shell := MeshInstance3D.new(); var mat := ShaderMaterial.new(); var t := 0.0; var rocks := 0.0; var warm := 0.0      # rocks: 0 still, 1 it nearly falls over

static func V(x: float, y: float, z: float) -> Vector3: return Vector3(x, y, z)
static func half(k: String) -> Vector3: return V(LOOK[k][0], LOOK[k][1], LOOK[k][0])
static func seeds() -> PackedVector3Array:      # fourteen points spread evenly over a ball
	var out := PackedVector3Array(); for i in PIECES: var y := 1.0 - (i + 0.5) * 2.0 / PIECES; var r := sqrt(1.0 - y * y); out.append(V(cos(i * 2.39996), 0, sin(i * 2.39996)) * r + V(0, y, 0))
	return out
static func at(k: String, d: Vector3) -> Vector3: var h := half(k); return V(d.x * h.x * (1.0 - 0.16 * d.y), d.y * h.y, d.z * h.z * (1.0 - 0.16 * d.y))      # a little narrower above

static func body(k: String) -> ArrayMesh:
	if shells.has(k): return shells[k]
	var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for j in 29: for i in 41:
		var a := PI * j / 28.0; var b := TAU * i / 40.0; var d := V(sin(a) * cos(b), cos(a), sin(a) * sin(b)); var h := half(k); s.set_normal(V(d.x / h.x, d.y / h.y + 0.16 / h.y * (d.x * d.x + d.z * d.z), d.z / h.z).normalized()); s.set_uv(Vector2(i / 40.0, j / 28.0)); s.add_vertex(at(k, d))
	for j in 28: for i in 40: var q := j * 41 + i; for x in [q, q + 1, q + 41, q + 1, q + 42, q + 41]: s.add_index(x)
	shells[k] = s.commit(); return shells[k]

static func make(k: String, c: int, warm_ := 0.0) -> Egg:
	var e := Egg.new(); e.kind = k; e.clan = c; e.warm = warm_; e.shell.mesh = body(k); e.add_child(e.shell); e.shell.position.y = LOOK[k][1]; paint(e.mat, k, c, warm_); e.shell.material_override = e.mat; return e
static func paint(m: ShaderMaterial, k: String, c: int, warm_ := 0.0) -> void:
	m.shader = load("res://shaders/egg.gdshader"); var clan_ := Color(Spells.CLANS[c]); m.set_shader_parameter("kind", LOOK.keys().find(k)); m.set_shader_parameter("deep", Color(LOOK[k][2]).lerp(clan_.darkened(0.6), 0.22)); m.set_shader_parameter("pale", Color(LOOK[k][3]).lerp(clan_, 0.20)); m.set_shader_parameter("tint", clan_); m.set_shader_parameter("seeds", seeds()); m.set_shader_parameter("half_", half(k)); m.set_shader_parameter("warm", warm_)

func heat(x: float) -> void: warm = x; mat.set_shader_parameter("warm", x)
func crack(x: float) -> void: mat.set_shader_parameter("crack", x)
func _process(dt: float) -> void:
	t += dt; if rocks <= 0.0 and warm < 0.8: return
	var k := maxf(rocks, (warm - 0.8) * 0.9); var w := maxf(0.0, sin(t * 1.7)) if rocks <= 0 else 1.0; shell.rotation = V(sin(t * 23.0) * 0.10, 0, sin(t * 17.0 + 1.0) * 0.16) * k * w

## The shell bursts: every piece flies its own way and lies about for a while. The lowest ones stay where they are.
func burst() -> void:
	shell.visible = false; var S := seeds(); var parts := []; var src := body(kind).surface_get_arrays(0); var v: PackedVector3Array = src[Mesh.ARRAY_VERTEX]; var n: PackedVector3Array = src[Mesh.ARRAY_NORMAL]; var ix: PackedInt32Array = src[Mesh.ARRAY_INDEX]; var h := half(kind)
	for i in PIECES: parts.append([PackedVector3Array(), PackedVector3Array()])
	for q in range(0, ix.size(), 3):
		var d := ((v[ix[q]] + v[ix[q + 1]] + v[ix[q + 2]]) / 3.0 / h).normalized(); var best := 0; for i in PIECES: if d.distance_squared_to(S[i]) < d.distance_squared_to(S[best]): best = i
		for x in 3: parts[best][0].append(v[ix[q + x]]); parts[best][1].append(n[ix[q + x]])
	var m: ShaderMaterial = mat.duplicate(); m.set_shader_parameter("crack", 0.0); var two := StandardMaterial3D.new(); two.albedo_color = Color(LOOK[kind][3]).lightened(0.45); two.roughness = 0.7; two.cull_mode = BaseMaterial3D.CULL_FRONT; m.next_pass = two      # inside it is pale
	for i in PIECES:
		if parts[i][0].is_empty(): continue
		var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = parts[i][0]; a[Mesh.ARRAY_NORMAL] = parts[i][1]; var me := ArrayMesh.new(); me.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); var p := MeshInstance3D.new(); p.mesh = me; p.material_override = m; add_child(p); p.position = shell.position
		if S[i].y < -0.55: continue
		var mid := S[i] * h; var out := V(S[i].x, 0, S[i].z).normalized() * randf_range(0.35, 0.85); var up := randf_range(0.35, 0.8) * (1.0 + S[i].y); var spin := V(randf_range(-7, 7), randf_range(-4, 4), randf_range(-7, 7)); var end := V(out.x, 0.02 - shell.position.y, out.z) * 1.0
		var w := create_tween(); w.tween_method(func(x: float): var y := lerpf(0.0, end.y - mid.y, x) + up * 4.0 * x * (1.0 - x); p.transform = Transform3D(Basis.from_euler(spin * x * 0.45), shell.position + V(end.x * x, y, end.z * x)) * Transform3D(Basis.IDENTITY, V(0, 0, 0)), 0.0, 1.0, randf_range(0.42, 0.62))
	var w := create_tween(); w.tween_interval(7.0); w.tween_property(self, "position:y", position.y - 0.35, 1.4); w.tween_callback(queue_free)

# ---------------------------------------------------------------- the nests: what each kind lays its egg in
static func nest(k: String, clan_: int, s := 0) -> MeshInstance3D:
	var key := "%s%d%d" % [k, clan_ if k in ["dom_lua", "qua_sat"] else 0, s % 3]; if stuff == null: stuff = ShaderMaterial.new(); stuff.shader = load("res://shaders/thing.gdshader"); stuff.set_shader_parameter("grounded", 0.5)
	if not nests.has(key): nests[key] = _nest(k, Color(Spells.CLANS[clan_]), 900 + (s % 3) * 13 + LOOK.keys().find(k)).mesh(stuff)
	var n := MeshInstance3D.new(); n.mesh = nests[key]; return n

static func _ring(m: MB, rows: Array, w: float, c: Color, stuff_ := MB.BARK, wild := 0.05) -> void:      # rows: [how many, how wide, how high]; each branch leans over the next
	for q in rows:
		for i in int(q[0]):
			var a: float = TAU * (i + 0.37 * q[2] * 10.0) / q[0] + m.r(-0.1, 0.1); var da := m.r(0.42, 0.75); var pts := []
			for e in 4: var x := e / 3.0; var b := a + da * (x - 0.5) * 1.7; var r: float = q[1] + (0.05 * (x - 0.5) if i % 2 else -0.05 * (x - 0.5)) + m.r(-0.015, 0.015); pts.append(V(cos(b) * r, q[2] + 0.06 * (x - 0.4) + m.r(-wild, wild) * 0.4, sin(b) * r))
			var g := w * m.r(0.7, 1.25); m.tube(pts, [g * 0.8, g, g * 0.85, g * 0.35], m.shade(c, 0.2), stuff_, 6, 0.1)
static func _bowl(m: MB, R: float, high: float, c: Color, d: Color, stuff_: int) -> void:      # the hollow in which it lies
	m.sheet(func(u: float, v: float) -> Vector3: var a := u * TAU; var r := R * v; return V(cos(a) * r, 0.02 + high * v * v + 0.02 * Relics.nz(V(cos(a) * r * 6, 0, sin(a) * r * 6)), sin(a) * r), 26, 6, func(_u: float, v: float) -> Color: return c.lerp(d, v), stuff_, Vector2(3, 1))

static func _nest(k: String, clan_: Color, s: int) -> MB:
	var m := MB.new(s); var BONE := Color("bfb193"); var ash := Color("4a4340")
	match k:
		"soi":      # a lair: straw trodden into a hollow, stones, gnawed bones
			_bowl(m, 0.44, 0.10, Color("6b5a3c"), Color("8a774f"), MB.STRAW); _ring(m, [[15, 0.40, 0.08], [13, 0.36, 0.13]], 0.014, Color("a08a5a"), MB.STRAW)
			for i in 46: var a := m.r(0, TAU); var r := m.r(0.12, 0.44); var b := a + m.r(0.9, 2.2); var p := V(cos(a) * r, 0.05 + 0.35 * r * r + m.r(0, 0.04), sin(a) * r); m.tube([p, p + V(cos(b), m.r(0.0, 0.18), sin(b)) * 0.10, p + V(cos(b), m.r(-0.05, 0.20), sin(b)) * 0.21], [0.006, 0.006, 0.003], m.shade(Color("b29a63"), 0.2), MB.STRAW, 4)
			for i in 8: var a := TAU * i / 8.0 + m.r(-0.2, 0.2); m.stone(V(cos(a) * 0.55, 0.03, sin(a) * 0.55), V(0.10, 0.075, 0.09) * m.r(0.7, 1.35), Color("6f7072"), 9)
			for i in 4: var a := i * 1.7 + 0.5; var p := V(cos(a) * 0.50, 0.07, sin(a) * 0.50); Relics.bone(m, p, p + V(cos(a + 1.3) * 0.26, 0.05, sin(a + 1.3) * 0.26), 0.018, BONE)
		"qua_sat":  # twigs, scraps of iron, and what shone
			_bowl(m, 0.34, 0.13, Color("2c2622"), Color("4a3d32"), MB.STRAW); _ring(m, [[17, 0.36, 0.05], [16, 0.38, 0.11], [15, 0.36, 0.17], [12, 0.33, 0.22]], 0.013, Color("4d3e31"))
			for i in 9: var a := m.r(0, TAU); var p := V(cos(a) * 0.37, m.r(0.08, 0.22), sin(a) * 0.37); m.box(Transform3D(Basis.from_euler(V(m.r(-0.8, 0.8), a, m.r(-0.6, 0.6))), p), V(m.r(0.05, 0.13), 0.008, m.r(0.03, 0.05)), Color("6c6e74") if i % 3 else Color("8a4f2c"), MB.METAL, 0.002)
			for i in 7: var a := i * 0.95 + 0.2; var p := V(cos(a) * 0.34, 0.20, sin(a) * 0.34); var d := V(cos(a + 0.6), 0.55, sin(a + 0.6)) * m.r(0.15, 0.22); var e := V(-sin(a), 0.1, cos(a)); m.sheet(func(u: float, v: float) -> Vector3: return p + d * v + e * (u - 0.5) * 0.055 * sin(PI * clampf(v * 0.94 + 0.05, 0, 1)) - V(0, 0.05 * v * v, 0), 2, 6, Color("1b2030"), MB.LEATHER)
			m.ball(V(0.17, 0.115, 0.12), V(0.022, 0.006, 0.022), Color("d8b45a"), MB.METAL, 9, 4); m.ball(V(-0.19, 0.12, 0.08), V(0.014, 0.014, 0.014), Props.glow(clan_, 0.10), MB.METAL, 7, 5)
		"coc_dam":  # mud, reeds, and the small eggs that will not hatch
			m.sheet(func(u: float, v: float) -> Vector3: var a := u * TAU; var r := 0.60 * v; return V(cos(a) * r, 0.02 + 0.15 * exp(-pow((v - 0.66) / 0.17, 2.0)) * (1.0 + 0.25 * sin(a * 3.0)) - 0.03 * v * v, sin(a) * r), 34, 10, func(_u: float, v: float) -> Color: return Color("23271a").lerp(Color("4c4630"), smoothstep(0.3, 0.7, v)), MB.LEATHER)
			for i in 13: var a := i * 2.4; var r := 0.17 + 0.012 * i; m.ball(V(cos(a) * r, 0.055, sin(a) * r), Vector3.ONE * m.r(0.028, 0.048), Color("6f8a4a").lerp(Color("2a3a1c"), m.r(0, 0.6)), MB.SKIN, 9, 6)
			for i in 16: var a := m.r(0, TAU); var p := V(cos(a), 0, sin(a)) * m.r(0.42, 0.56); m.blade(p, m.r(0.22, 0.46), V(cos(a), 0, sin(a)) * m.r(0.03, 0.16), 0.010, Color("3c4a24"), Color("8a9a52"), 3, 0.0)
		"doi_do":   # a shelf of dark stones and dry roots
			_bowl(m, 0.32, 0.10, Color("241a1a"), Color("3d2c2a"), MB.LEATHER)
			for i in 13: var a := TAU * i / 13.0; m.stone(V(cos(a) * 0.37, 0.05 + 0.05 * (i % 2), sin(a) * 0.37), V(0.085, 0.10 + 0.05 * (i % 3), 0.075) * m.r(0.8, 1.2), Color("4a4347"), 9)
			for i in 7: var a := TAU * i / 7.0 + 0.3; var d := V(cos(a), 0, sin(a)); m.tube([d * 0.52, d * 0.40 + V(0, 0.17, 0), d * 0.26 + V(d.z, 0, -d.x) * 0.10 + V(0, 0.13, 0), d * 0.16 + V(d.z, 0, -d.x) * 0.20 + V(0, 0.07, 0)], [0.022, 0.017, 0.012, 0.004], Color("4a3027"), MB.BARK, 6, 0.12)
			for i in 6: var a := i * 1.1; m.ball(V(cos(a) * 0.24, 0.10, sin(a) * 0.24), V(0.016, 0.014, 0.016), Props.glow(Color("c8283a"), 0.06), MB.SKIN, 7, 5)
		"dom_lua":  # a hearth nobody lit
			m.sheet(func(u: float, v: float) -> Vector3: var a := u * TAU; var r := v * 0.36; return V(cos(a) * r, 0.05 - 0.02 * v, sin(a) * r), 22, 5, func(u: float, v: float) -> Color: return Props.glow(clan_.lerp(Color("ff7a2a"), 0.5), 0.34 * smoothstep(1.0, 0.2, v) * (0.6 + 0.4 * sin(u * 31.0))).lerp(ash, 0.25 * v), MB.STONE)
			for i in 10: var a := TAU * i / 10.0 + m.r(-0.1, 0.1); m.stone(V(cos(a) * 0.42, 0.045, sin(a) * 0.42), V(0.095, 0.085, 0.085) * m.r(0.75, 1.25), Color("39353a"), 9)
			for i in 34: var a := m.r(0, TAU); var r := m.r(0.05, 0.34); m.stone(V(cos(a) * r, 0.055, sin(a) * r), Vector3.ONE * m.r(0.014, 0.034), Props.glow(clan_.lerp(Color("ff8a3a"), m.r(0.2, 0.9)), m.r(0.15, 0.55)) if i % 3 else Color("26211f"), 5)
			for i in 6: var a := TAU * i / 6.0 + 0.4; var d := V(cos(a), 0, sin(a)); m.tube([d * 0.36 + V(0, 0.05, 0), d * 0.27 + V(0, 0.12, 0), d * 0.17 + V(0, 0.15, 0)], [0.026, 0.024, 0.012], [Color("3a2c24"), Color("26211f"), Color("171313")], MB.BARK, 7, 0.14)
		"nhen_dem": # a cup of silk drawn out to the grass around
			var SILK := Color("d5d2dc"); m.sheet(func(u: float, v: float) -> Vector3: var a := u * TAU; var r := 0.10 + 0.28 * v; return V(cos(a) * r, 0.03 + 0.17 * pow(v, 1.6) * (1.0 + 0.14 * sin(a * 9.0)), sin(a) * r), 36, 6, SILK.darkened(0.12), MB.CLOTH, Vector2(3, 1))
			for i in 15: var a := TAU * i / 15.0 + m.r(-0.08, 0.08); var d := V(cos(a), 0, sin(a)); var far := m.r(0.56, 0.80); m.tube([d * 0.36 + V(0, 0.19, 0), d * lerpf(0.36, far, 0.5) + V(0, 0.075, 0), d * far + V(0, 0.005, 0)], [0.006, 0.0035, 0.005], SILK, MB.STRAW, 4)
			for ring in 3: for i in 15: var a := TAU * i / 15.0; var b := TAU * (i + 1) / 15.0; var r := 0.44 + 0.09 * ring; var y := 0.125 - 0.035 * ring; m.tube([V(cos(a) * r, y, sin(a) * r), V(cos((a + b) / 2) * r * 0.965, y - 0.012, sin((a + b) / 2) * r * 0.965), V(cos(b) * r, y, sin(b) * r)], [0.003, 0.0025, 0.003], SILK, MB.STRAW, 3)
			for i in 4: var a := i * 1.6 + 0.7; m.ball(V(cos(a) * 0.50, 0.08, sin(a) * 0.50), V(0.035, 0.03, 0.055), SILK.darkened(0.2), MB.CLOTH, 8, 6, Basis(Vector3.UP, a))      # what was caught
	return m
