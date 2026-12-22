class_name Hero
extends CharacterBody3D
## Cai: a young spearman in a plain breastplate, a crimson scarf, and a shard of the melted sword in the tip of his spear.
## His body hangs on joints that code moves; the scarf is a chain of points that falls, flies and lags behind him.

const WALK := 2.6; const RUN := 4.7
var body := Node3D.new(); var j := {}          # joints by name
var spear := Node3D.new(); var facing := 0.0; var phase := 0.0; var speed := 0.0; var strike := -1.0; var life := 0.0; var wading := false; var driven := false; var spear_b := Basis.IDENTITY
var tails := []; var scarf := MeshInstance3D.new(); var trail := MeshInstance3D.new()
var mat: ShaderMaterial
const STEEL := Color("9aa3ad"); const STEELD := Color("5d6670"); const TUNIC := Color("39505f"); const TROUS := Color("4e4238"); const HIDE := Color("6b452b"); const SKINC := Color("e6b08c"); const HAIR := Color("5b3823"); const CRIMSON := Color("8c2226")

func joint(nm: String, parent: Node3D, p: Vector3) -> Node3D: var q := Node3D.new(); q.position = p; parent.add_child(q); j[nm] = q; return q
func skin(parent: Node3D, m: MB) -> void: var q := MeshInstance3D.new(); q.mesh = m.mesh(mat); parent.add_child(q)

func _init() -> void:
	motion_mode = CharacterBody3D.MOTION_MODE_FLOATING; var cs := CollisionShape3D.new(); var sh := CapsuleShape3D.new(); sh.radius = 0.28; sh.height = 1.7; cs.shape = sh; cs.position.y = 0.95; add_child(cs); add_child(body)

func build() -> void:
	mat = ShaderMaterial.new(); mat.shader = load("res://shaders/thing.gdshader"); mat.set_shader_parameter("grounded", 0.0); mat.set_shader_parameter("flicker", 0.25)
	var m := MB.new(5); var V := func(x: float, y: float, z: float) -> Vector3: return Vector3(x, y, z)
	var hips := joint("hips", body, Vector3(0, 0.90, 0))
	m.tube([V.call(0, -0.10, 0), V.call(0, 0.0, 0), V.call(0, 0.12, 0)], [Vector2(0.15, 0.12), Vector2(0.172, 0.135), Vector2(0.155, 0.12)], TROUS, MB.CLOTH, 14)
	for i in 9:   # the skirt of the tunic, in panels that overlap
		var a := TAU * i / 9 + 0.2; var d := Vector3(cos(a) * 1.12, 0, sin(a) * 0.92); var s := d.cross(Vector3.UP).normalized(); m.sheet(func(u: float, w: float): return d * lerpf(0.158, 0.245, w) + s * (u - 0.5) * lerpf(0.13, 0.205, w) + Vector3(0, 0.08 - w * 0.36, 0) + d * 0.012 * sin(u * PI), 4, 5, func(_u: float, w: float): return TUNIC.lerp(Color("c9a45a"), 1.0 if w > 0.9 else 0.0), MB.CLOTH, Vector2(0.3, 0.5), d)
	m.tube([V.call(0, 0.055, 0), V.call(0, 0.125, 0)], [Vector2(0.183, 0.147), Vector2(0.176, 0.140)], HIDE, MB.LEATHER, 16); m.box(Transform3D(Basis.IDENTITY, V.call(0, 0.09, 0.148)), V.call(0.075, 0.07, 0.025), Color("c9a45a"), MB.METAL, 0.01); m.box(Transform3D(Basis(Vector3.UP, 0.9), V.call(0.165, 0.03, 0.07)), V.call(0.10, 0.12, 0.06), HIDE.lightened(0.08), MB.LEATHER, 0.02); m.box(Transform3D(Basis(Vector3.UP, -2.4), V.call(-0.12, 0.03, -0.12)), V.call(0.12, 0.10, 0.06), HIDE, MB.LEATHER, 0.02)
	skin(hips, m)
	for sg in [-1.0, 1.0]:
		var S := "L" if sg > 0 else "R"; var th := joint("thigh" + S, hips, Vector3(sg * 0.093, -0.04, 0)); m = MB.new(6)
		m.tube([V.call(0, 0.05, 0), V.call(0, -0.12, 0.006), V.call(0, -0.30, 0.0), V.call(0, -0.42, 0)], [0.088, 0.092, 0.074, 0.066], TROUS, MB.CLOTH, 11); m.ball(V.call(0, -0.41, 0.03), V.call(0.074, 0.085, 0.066), STEELD, MB.METAL, 10, 6); skin(th, m)
		var sh := joint("shin" + S, th, Vector3(0, -0.41, 0)); m = MB.new(7)
		m.tube([V.call(0, 0.02, 0), V.call(0, -0.10, -0.012), V.call(0, -0.26, 0), V.call(0, -0.38, 0)], [0.070, 0.079, 0.066, 0.062], HIDE, MB.LEATHER, 11); m.tube([V.call(0, -0.03, 0.02), V.call(0, -0.14, 0.024), V.call(0, -0.30, 0.018)], [Vector2(0.066, 0.066), Vector2(0.071, 0.074), Vector2(0.056, 0.058)], STEEL, MB.METAL, 11, 0.0, Vector3.RIGHT); m.tube([V.call(0, 0.0, 0), V.call(0, -0.055, 0)], [0.086, 0.083], HIDE.darkened(0.2), MB.LEATHER, 11)
		skin(sh, m); var ft := joint("foot" + S, sh, Vector3(0, -0.40, 0)); m = MB.new(8)
		m.tube([V.call(0, -0.015, -0.085), V.call(0, 0.0, -0.03), V.call(0, -0.012, 0.07), V.call(0, -0.03, 0.15), V.call(0, -0.04, 0.185)], [Vector2(0.045, 0.045), Vector2(0.063, 0.062), Vector2(0.066, 0.05), Vector2(0.056, 0.034), Vector2(0.03, 0.016)], HIDE.darkened(0.15), MB.LEATHER, 10, 0.0, Vector3.RIGHT); m.box(Transform3D(Basis.IDENTITY, V.call(0, -0.062, 0.045)), V.call(0.115, 0.024, 0.26), Color("2c211b"), MB.LEATHER, 0.01); skin(ft, m)
	var chest := joint("chest", hips, Vector3(0, 0.12, 0)); m = MB.new(9)
	m.tube([V.call(0, -0.03, 0), V.call(0, 0.10, 0), V.call(0, 0.26, 0), V.call(0, 0.38, 0), V.call(0, 0.445, 0), V.call(0, 0.50, 0)], [Vector2(0.150, 0.118), Vector2(0.158, 0.124), Vector2(0.196, 0.140), Vector2(0.190, 0.122), Vector2(0.115, 0.09), Vector2(0.062, 0.06)], TUNIC, MB.CLOTH, 16)
	m.tube([V.call(0, 0.035, 0.0), V.call(0, 0.11, 0.004), V.call(0, 0.24, 0.012), V.call(0, 0.33, 0.008), V.call(0, 0.395, 0)], [Vector2(0.166, 0.134), Vector2(0.172, 0.140), Vector2(0.208, 0.162), Vector2(0.203, 0.150), Vector2(0.150, 0.118)], STEEL, MB.METAL, 18); m.tube([V.call(0, 0.02, 0), V.call(0, 0.05, 0)], [Vector2(0.176, 0.143), Vector2(0.172, 0.139)], Color("c9a45a"), MB.METAL, 18)
	m.board(V.call(0, 0.08, 0.145), V.call(0, 0.35, 0.163), 0.02, 0.02, STEELD, Vector3.FORWARD, MB.METAL, 0.006); m.board(V.call(-0.17, 0.05, 0.10), V.call(0.13, 0.37, 0.118), 0.045, 0.014, HIDE, Vector3.FORWARD, MB.LEATHER, 0.004)
	skin(chest, m)
	var neck := joint("head", chest, Vector3(0, 0.49, 0.0)); m = MB.new(10); m.tube([V.call(0, -0.05, 0), V.call(0, 0.07, 0.006)], [0.055, 0.052], SKINC, MB.SKIN, 10)
	m.tube([V.call(0, 0.035, 0.050), V.call(0, 0.055, 0.045), V.call(0, 0.10, 0.028), V.call(0, 0.17, 0.014), V.call(0, 0.24, 0.006), V.call(0, 0.30, 0), V.call(0, 0.335, -0.004), V.call(0, 0.345, -0.004)], [Vector2(0.026, 0.02), Vector2(0.066, 0.055), Vector2(0.104, 0.098), Vector2(0.131, 0.128), Vector2(0.134, 0.134), Vector2(0.105, 0.108), Vector2(0.05, 0.05), Vector2(0.01, 0.01)], SKINC, MB.SKIN, 18, 0.0, Vector3.RIGHT)
	for sg in [-1.0, 1.0]:
		m.ball(V.call(sg * 0.046, 0.150, 0.1165), V.call(0.0225, 0.0265, 0.0125), Color("e9ded2"), MB.LEATHER, 11, 7); m.ball(V.call(sg * 0.0445, 0.150, 0.1215), V.call(0.0165, 0.0240, 0.0105), Color("33231c"), MB.LEATHER, 11, 7); m.ball(V.call(sg * 0.0445 + 0.005, 0.160, 0.1305), V.call(0.0042, 0.0052, 0.0028), Color(1, 1, 1, 0.8), MB.SKIN, 6, 4); m.tube([V.call(sg * 0.022, 0.170, 0.1295), V.call(sg * 0.046, 0.178, 0.1275), V.call(sg * 0.069, 0.166, 0.1165)], [0.003, 0.0052, 0.003], HAIR.darkened(0.5), MB.LEATHER, 5)
		m.tube([V.call(sg * 0.020, 0.200, 0.1315), V.call(sg * 0.048, 0.209, 0.126), V.call(sg * 0.076, 0.199, 0.109)], [0.006, 0.0085, 0.003], HAIR.darkened(0.3), MB.STRAW, 5); m.ball(V.call(sg * 0.134, 0.155, -0.002), V.call(0.018, 0.034, 0.023), SKINC.darkened(0.06), MB.SKIN, 8, 5)
	m.ball(V.call(0, 0.122, 0.137), V.call(0.0125, 0.017, 0.015), SKINC, MB.SKIN, 7, 5); m.tube([V.call(-0.020, 0.082, 0.120), V.call(0, 0.079, 0.125), V.call(0.020, 0.083, 0.120)], [0.003, 0.0048, 0.003], Color("99523f"), MB.SKIN, 5)
	m.tube([V.call(0, 0.12, -0.055), V.call(0, 0.20, -0.026), V.call(0, 0.27, -0.012), V.call(0, 0.34, -0.006), V.call(0, 0.378, -0.008), V.call(0, 0.396, -0.008)], [Vector2(0.118, 0.095), Vector2(0.148, 0.130), Vector2(0.143, 0.138), Vector2(0.108, 0.108), Vector2(0.060, 0.060), Vector2(0.005, 0.005)], HAIR, MB.STRAW, 16, 0.03, Vector3.RIGHT)
	for i in 34:   # locks of hair, combed from the crown outwards
		var a := TAU * i / 17.0 + (0.18 if i >= 17 else 0.0); var low := i < 17; var d := Vector3(sin(a), 0, cos(a)); var front := maxf(d.z, 0.0); var p := Vector3(0, 0.375 if low else 0.388, -0.008) + d * (0.03 if low else 0.012); var drop := (0.21 - 0.105 * front) if low else 0.105 - 0.02 * front; var e := Vector3(0, 0.345 - drop, 0) + d * (0.162 if low else 0.158) + Vector3(m.r(-0.02, 0.02), m.r(-0.02, 0.02), 0)
		m.tube([p, p.lerp(e, 0.45) + d * 0.030 + Vector3(0, 0.035, 0), e, e + d * m.r(0.0, 0.03) + Vector3(m.r(-0.015, 0.015), -0.05 + 0.02 * front, 0)], [Vector2(0.026, 0.016), Vector2(0.036, 0.021), Vector2(0.026, 0.015), Vector2(0.003, 0.003)], HAIR.lightened(m.r(0.0, 0.16)), MB.STRAW, 6, 0.0, d.cross(Vector3.UP))
	skin(neck, m); m = MB.new(11)
	m.tube([V.call(0, 0.405, 0.0), V.call(0, 0.435, 0.0), V.call(0, 0.470, 0.002), V.call(0, 0.500, 0.002)], [Vector2(0.115, 0.105), Vector2(0.122, 0.112), Vector2(0.100, 0.096), Vector2(0.070, 0.068)], CRIMSON, MB.CLOTH, 16, 0.05); m.tube([V.call(-0.115, 0.415, 0.02), V.call(-0.055, 0.400, 0.118), V.call(0.05, 0.408, 0.120), V.call(0.115, 0.435, 0.02)], [0.024, 0.036, 0.034, 0.024], CRIMSON.lightened(0.05), MB.CLOTH, 8, 0.08); m.ball(V.call(-0.07, 0.445, -0.125), V.call(0.045, 0.04, 0.04), CRIMSON.darkened(0.1), MB.CLOTH, 8, 6); skin(chest, m)
	for sg in [-1.0, 1.0]:
		var S := "L" if sg > 0 else "R"; var ua := joint("arm" + S, chest, Vector3(sg * 0.205, 0.365, 0)); m = MB.new(12)
		m.tube([V.call(0, 0.03, 0), V.call(sg * 0.012, -0.08, 0), V.call(0, -0.20, 0), V.call(0, -0.28, 0)], [0.066, 0.068, 0.056, 0.052], TUNIC, MB.CLOTH, 10)
		for i in 3: var y := 0.045 - i * 0.052; m.tube([V.call(sg * 0.004, y + 0.045, 0), V.call(sg * 0.012, y + 0.015, 0), V.call(sg * 0.020, y - 0.045, 0)], [0.035 if i == 0 else 0.082, 0.083, 0.098 - i * 0.006], STEEL if i != 1 else STEEL.lightened(0.06), MB.METAL, 13)
		skin(ua, m); var fa := joint("fore" + S, ua, Vector3(0, -0.275, 0)); m = MB.new(13)
		m.tube([V.call(0, 0.03, 0), V.call(0, -0.08, 0), V.call(0, -0.22, 0)], [0.053, 0.052, 0.042], TUNIC, MB.CLOTH, 10); m.tube([V.call(0, -0.07, 0), V.call(0, -0.13, 0), V.call(0, -0.225, 0)], [0.062, 0.060, 0.050], HIDE, MB.LEATHER, 10); m.tube([V.call(0, -0.055, 0), V.call(0, -0.08, 0)], [0.067, 0.066], Color("c9a45a"), MB.METAL, 10)
		m.ball(V.call(0, -0.265, 0.008), V.call(0.040, 0.050, 0.044), HIDE.darkened(0.15), MB.LEATHER, 9, 6); m.ball(V.call(-sg * 0.034, -0.25, 0.026), V.call(0.014, 0.032, 0.016), HIDE.darkened(0.15), MB.LEATHER, 7, 5); skin(fa, m); joint("hand" + S, fa, Vector3(0, -0.268, 0.012))
	# the spear, its middle at the hand, its head to +y
	m = MB.new(14); m.tube([V.call(0, -0.95, 0), V.call(0, 0.2, 0), V.call(0, 1.02, 0)], [0.018, 0.0195, 0.0165], Color("6d4a30"), MB.WOOD, 8); m.tube([V.call(0, -1.0, 0), V.call(0, -0.93, 0), V.call(0, -0.86, 0)], [0.006, 0.024, 0.021], STEELD, MB.METAL, 8); m.tube([V.call(0, -0.10, 0), V.call(0, 0.12, 0)], [0.023, 0.023], HIDE, MB.LEATHER, 8, 0.05); m.tube([V.call(0, 0.92, 0), V.call(0, 1.03, 0), V.call(0, 1.08, 0)], [0.024, 0.027, 0.018], Color("c9a45a"), MB.METAL, 8)
	m.tube([V.call(0, 1.06, 0), V.call(0, 1.13, 0), V.call(0, 1.22, 0), V.call(0, 1.36, 0), V.call(0, 1.50, 0)], [Vector2(0.018, 0.010), Vector2(0.058, 0.014), Vector2(0.050, 0.013), Vector2(0.032, 0.009), Vector2(0.002, 0.002)], STEEL.lightened(0.15), MB.METAL, 4, 0.0, Vector3.RIGHT); m.tube([V.call(0, 1.12, 0), V.call(0, 1.20, 0), V.call(0, 1.40, 0)], [Vector2(0.006, 0.013), Vector2(0.019, 0.0175), Vector2(0.004, 0.008)], Color(0.55, 0.85, 1.0, 0.45), MB.SKIN, 4, 0.0, Vector3.RIGHT)
	for i in 9: var a := TAU * i / 9; m.tube([V.call(cos(a) * 0.02, 0.97, sin(a) * 0.02), V.call(cos(a) * 0.045, 0.90, sin(a) * 0.045), V.call(cos(a) * 0.036, 0.79 + m.r(-0.02, 0.02), sin(a) * 0.036)], [0.008, 0.011, 0.003], CRIMSON, MB.CLOTH, 5)
	skin(spear, m); add_child(spear); spear.top_level = true
	scarf.top_level = true; add_child(scarf); scarf.mesh = ArrayMesh.new(); trail.top_level = true; add_child(trail); trail.mesh = ImmediateMesh.new(); trail.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var tm := StandardMaterial3D.new(); tm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; tm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; tm.vertex_color_use_as_albedo = true; tm.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; tm.cull_mode = BaseMaterial3D.CULL_DISABLED; trail.material_override = tm
	for i in 2: tails.append({"p": [], "o": []})

func place(p: Vector3, turn := 0.0) -> void:
	global_position = Vector3(p.x, Land.floor_at(p.x, p.z), p.z); facing = turn; body.rotation.y = turn; velocity = Vector3.ZERO; reset_physics_interpolation()
	for t in tails: t.p = []

## Moves by one step. dir: where to on the ground (length up to 1). Deep water and the edge of the map stop him; a bridge carries him.
func step(dir: Vector2, run: bool, dt: float) -> void:
	var dep := Land.depth(global_position.x, global_position.z); var deck := Land.deck(global_position.x, global_position.z); wading = dep > 0.03 and deck < -9
	var top := (RUN if run else WALK) * (0.5 if wading else 1.0) * (0.25 if strike >= 0 else 1.0); var want := dir.limit_length(1.0) * top; var v := Vector2(velocity.x, velocity.z).move_toward(want, 24.0 * dt)
	for ax in 2:   # look ahead on each axis alone, so he slides along a bank instead of sticking to it
		var q := Vector2(global_position.x, global_position.z); q[ax] += v[ax] * dt + signf(v[ax]) * 0.22
		if not dry(q): v[ax] = 0
	var both := Vector2(global_position.x, global_position.z) + v * dt
	if not dry(both): v = Vector2.ZERO
	velocity = Vector3(v.x, 0, v.y); var was := global_position; move_and_slide()
	if not dry(Vector2(global_position.x, global_position.z)): global_position = was; velocity = Vector3.ZERO   # a tree at the bank must not push him out
	var fy := Land.floor_at(global_position.x, global_position.z); global_position.y = lerpf(global_position.y, fy, 1.0 - exp(-22.0 * dt)); speed = Vector2(velocity.x, velocity.z).length()
	if dir.length() > 0.1: facing = lerp_angle(facing, atan2(dir.x, dir.y), 1.0 - exp(-13.0 * dt))

static func dry(q: Vector2) -> bool: return Land.EDGE.has_point(q) and (Land.depth(q.x, q.y) < Land.DEEP or Land.deck(q.x, q.y) > -9)

func hit() -> void: if strike < 0: strike = 0.0

func _physics_process(dt: float) -> void:
	if driven: return
	var d := Input.get_vector("left", "right", "up", "down"); step(d, Input.is_action_pressed("run"), dt)
	if Input.is_action_just_pressed("hit"): hit()

func _process(dt: float) -> void: animate(minf(dt, 0.05))

func animate(dt: float) -> void:
	life += dt; var g := clampf(speed / RUN, 0, 1.2); phase += dt * (speed * 2.05 + 0.0001); var s := sin(phase); var c := cos(phase); var amp := smoothstep(0.0, 0.55, g) * lerpf(0.55, 0.98, clampf(g, 0, 1)); var k := 1.0 - exp(-16.0 * dt); body.rotation.y = facing
	var breath := sin(life * 1.9); var pose := {"hips": Vector3(0.05 * g, 0.10 * s * amp, 0.03 * s * amp), "chest": Vector3(0.05 + 0.17 * g + 0.014 * breath, -0.20 * s * amp + 0.10 * (1 - g), 0), "head": Vector3(-0.24 - 0.10 * g, 0.12 * s * amp + 0.10 * sin(life * 0.5) * (1 - g) - 0.10 * (1 - g), 0),
		"thighL": Vector3(-s * amp * 0.80 - 0.10 * g, 0, 0.05 * (1 - g)), "thighR": Vector3(s * amp * 0.80 - 0.10 * g, 0, -0.07 * (1 - g)), "shinL": Vector3(maxf(0, c) * amp * 1.25 + 0.10 * g + 0.04, 0, 0), "shinR": Vector3(maxf(0, -c) * amp * 1.25 + 0.10 * g + 0.04, 0, 0), "footL": Vector3(-0.04 - 0.25 * maxf(0, s) * amp + 0.35 * maxf(0, -s) * amp, 0.12, 0), "footR": Vector3(-0.04 - 0.25 * maxf(0, -s) * amp + 0.35 * maxf(0, s) * amp, -0.16, 0),
		"armL": Vector3(s * amp * 0.75 + 0.05, 0, 0.17 + 0.012 * breath), "foreL": Vector3(-0.28 - 0.95 * g, 0, 0), "armR": Vector3(-0.30 - s * amp * 0.18, 0, -0.42), "foreR": Vector3(-1.18 + 0.25 * g, 0, 0.0)}
	var spear_up := Basis(Vector3.UP, facing) * Basis(Vector3.RIGHT, 0.05 + 0.62 * g) * Basis(Vector3.BACK, 0.06); var lunge := 0.0
	if strike >= 0:
		strike += dt / 0.56; var a := smoothstep(0.0, 0.28, strike) * (1 - smoothstep(0.28, 0.44, strike)); var b := smoothstep(0.28, 0.44, strike) * (1 - smoothstep(0.68, 1.0, strike)); k = 1.0 - exp(-34.0 * dt); lunge = b * 0.42 - a * 0.10
		pose.chest = Vector3(0.10 + 0.22 * b, -0.75 * a + 0.62 * b, 0); pose.hips = Vector3(0, -0.22 * a + 0.22 * b, 0); pose.armR = Vector3(0.75 * a - 1.42 * b - 0.2, 0, -0.35 * a - 0.12); pose.foreR = Vector3(-1.45 * a - 0.12 * b - 0.4 * (1 - a - b), 0, 0); pose.armL = Vector3(-1.05 * a + 0.55 * b, 0, 0.35 + 0.3 * b); pose.foreL = Vector3(-0.8, 0, 0)
		pose.thighL = Vector3(-0.80 * b - 0.15 * a, 0, 0.05); pose.shinL = Vector3(0.72 * b + 0.2 * a, 0, 0); pose.thighR = Vector3(0.55 * b + 0.05, 0, -0.05); pose.shinR = Vector3(0.18 + 0.25 * a, 0, 0); pose.footR = Vector3(0.45 * b, 0, 0); pose.footL = Vector3(0.05, 0, 0); pose.head = Vector3(-0.15, 0.45 * a - 0.4 * b, 0)
		spear_up = Basis(Vector3.UP, facing + 0.10 * a) * Basis(Vector3.RIGHT, PI / 2 - 0.10 * a + 0.04 * b)
		if strike >= 1: strike = -1
	for nm in pose: var q: Node3D = j[nm]; q.quaternion = q.quaternion.slerp(Quaternion.from_euler(pose[nm]), k)
	var bob := absf(c) * 0.045 * amp - 0.03 * g - 0.07 * maxf(lunge, 0) / 0.42; var hp: Node3D = j.hips; hp.position = hp.position.lerp(Vector3(0.012 * (1 - g), 0.90 + bob + 0.004 * breath, lunge), k)
	spear_b = Basis(Quaternion(spear_b.orthonormalized()).slerp(Quaternion(spear_up.orthonormalized()), 1.0 - exp((-40.0 if strike >= 0 else -12.0) * dt))); var hand: Node3D = j.handR; spear.global_transform = Transform3D(spear_b, hand.global_position - spear_b.y * (0.12 if strike < 0 else 0.0))
	_scarf(dt); _trail()

func _scarf(dt: float) -> void:
	var ch: Node3D = j.chest; var back := ch.global_transform; var am: ArrayMesh = scarf.mesh; am.clear_surfaces(); var m := MB.new(3); var fwd := Vector3(sin(facing), 0, cos(facing)); var side := fwd.cross(Vector3.UP); var wd := Vector3(0.92, 0, 0.38) * (0.8 + 0.8 * sin(life * 0.9) * sin(life * 0.37) + 0.35 * sin(life * 3.3))
	for ti in 2:
		var t: Dictionary = tails[ti]; var root := back * Vector3(-0.07 + ti * 0.05, 0.44, -0.150); var seg := 0.098 - 0.014 * ti; var N := 9
		if t.p.is_empty(): for i in N: t.p.append(root - fwd * 0.05 * i + Vector3(0, -seg * i, 0)); t.o = t.p.duplicate()
		var sub := 2; var h := dt / sub
		for q in sub:
			for i in range(1, N): var p: Vector3 = t.p[i]; var vel: Vector3 = (p - t.o[i]) * 0.94; t.o[i] = p; t.p[i] = p + vel + (Vector3(0, -7.5, 0) + wd * (1.6 + 0.5 * i * 0.3) + side * sin(life * 5.0 + i * 0.8 + ti * 2.0) * (0.6 + speed * 0.7) - fwd * speed * 0.9 + Vector3(0, speed * 0.75, 0)) * h * h
			t.p[0] = root
			for it in 4:
				for i in range(1, N): var d: Vector3 = t.p[i] - t.p[i - 1]; t.p[i] = t.p[i - 1] + d.normalized() * seg if i == 1 else t.p[i] - d * 0.5 * (1 - seg / maxf(d.length(), 0.001)); if i > 1: t.p[i - 1] += d * 0.5 * (1 - seg / maxf(d.length(), 0.001)) * (0.0 if i == 1 else 1.0)
				for i in range(1, N):   # keep it out of his back and off the ground
					var o: Vector3 = t.p[i] - global_position; var f := o.dot(fwd); var sd := o.dot(side)
					if o.y > 0.55 and o.y < 1.5 and f > -0.185 and absf(sd) < 0.2: t.p[i] -= fwd * (f + 0.185)
					t.p[i].y = maxf(t.p[i].y, global_position.y + 0.06)
		var pts: Array = t.p; m.sheet(func(u: float, w: float): var f := w * (N - 1); var i := mini(int(f), N - 2); var p: Vector3 = pts[i].lerp(pts[i + 1], f - i); return p + side * (u - 0.5) * lerpf(0.07, 0.145, w) + fwd * 0.012 * sin(u * 9.0 + w * 7), 4, 16, CRIMSON.darkened(0.06 * ti), MB.CLOTH, Vector2(0.15, 0.8), -fwd)
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = m.v; a[Mesh.ARRAY_NORMAL] = m.n; a[Mesh.ARRAY_COLOR] = m.c; a[Mesh.ARRAY_TEX_UV] = m.uv; a[Mesh.ARRAY_TEX_UV2] = m.uv2; a[Mesh.ARRAY_INDEX] = m.ix; am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); am.surface_set_material(0, mat)

func _trail() -> void:   # the pale streak the shard draws through the air behind it
	var im: ImmediateMesh = trail.mesh; im.clear_surfaces(); var a := smoothstep(0.30, 0.40, strike) * (1.0 - smoothstep(0.46, 0.68, strike))
	if a < 0.02: return
	var tip := spear.global_transform * Vector3(0, 1.62, 0); var d := spear_b.y; var c := get_viewport().get_camera_3d(); var wide := d.cross((c.global_position - tip).normalized()).normalized() * 0.045; im.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for i in 9: var t := i / 8.0; var w := wide * sin(PI * pow(t, 0.45)); var col := Color(0.55, 0.85, 1.0, a * 0.38 * pow(1 - t, 1.5)); var p := tip - d * 1.7 * t; im.surface_set_color(col); im.surface_add_vertex(p + w); im.surface_set_color(col); im.surface_add_vertex(p - w)
	im.surface_end()
