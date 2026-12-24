class_name Traces
extends Node3D
## What feet leave behind: rings and drops where they wade, prints in snow and on wet earth. Two tables of marks for the whole land, two draws; each mark reckons its own age in the shader.
static var me: Traces
const FLAT := 640; const FLY := 200
var white := 0.0; var made := {"ring": 0, "print": 0, "drop": 0}; var clock := 0.0; var tables := []      # table: [marks, next place, its paint, until when each lives]

func _init() -> void: me = self; name = "Traces"
func _exit_tree() -> void: if me == self: me = null
func begin(snowy: bool) -> Traces: white = 1.0 if snowy else 0.0; _table(FLAT, "trace", false); _table(FLY, "trace_drop", true); return self
func _table(n: int, paint: String, tint: bool) -> void:
	var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.use_custom_data = true; m.use_colors = tint; var q := QuadMesh.new(); q.size = Vector2.ONE; q.orientation = PlaneMesh.FACE_Y; m.mesh = q; m.instance_count = n
	for i in n: m.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ZERO), Vector3.ZERO)); m.set_instance_custom_data(i, Color(0, 0, 0, 0))
	var s := ShaderMaterial.new(); s.shader = load("res://shaders/%s.gdshader" % paint); var g := MultiMeshInstance3D.new(); g.multimesh = m; g.material_override = s; g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; g.custom_aabb = AABB(Vector3(-60, -5, -60), Vector3(120, 12, 120)); add_child(g); var till := PackedFloat32Array(); till.resize(n); tables.append([m, 0, s, till, 0])

func _process(dt: float) -> void:
	clock += dt
	for t in tables:
		t[2].set_shader_parameter("now", fmod(clock / 64.0, 1.0)); var n: int = t[3].size()
		for i in 4:      # a few places a picture are looked at, whether what lies there is over
			t[4] = (t[4] + 1) % n
			if t[3][t[4]] > 0.0 and t[3][t[4]] < clock: t[3][t[4]] = 0.0; t[0].set_instance_transform(t[4], Transform3D(Basis.from_scale(Vector3.ZERO), Vector3.ZERO))

func _put(which: int, at: Vector3, turn: float, size: Vector3, life: float, c: float, d := 0.0, v := Vector3.ZERO) -> void:
	var t: Array = tables[which]; var i: int = t[1]; t[1] = (i + 1) % t[3].size(); t[3][i] = clock + life; t[0].set_instance_transform(i, Transform3D(Basis(Vector3.UP, turn) * Basis.from_scale(size), at)); t[0].set_instance_custom_data(i, Color(fmod(clock / 64.0, 1.0), life, c, d))
	if which == 1: t[0].set_instance_color(i, Color(v.x, v.y, v.z, 1))

## One step of somebody: where the foot comes down, whither it points, how big and how fast he is. people: with boots; beasts leave a rounder print.
func step(at: Vector3, turn: float, size: float, pace: float, people: bool) -> void:
	if not Prefs.now.tracks: return
	var deep := 0.0
	if Land.deck(at.x, at.z) < -9: deep = Land.depth(at.x, at.z)
	if deep > 0.03 and Land.DEEP > 0:
		var y := Land.WATER + 0.02; _put(0, Vector3(at.x, y, at.z), 0, Vector3.ONE * (0.75 + 0.16 * pace) * size, 1.5, 0.0); made.ring += 1
		for i in clampi(int(pace * 1.4), 1, 6): var a := randf() * TAU; _put(1, Vector3(at.x, y, at.z), 0, Vector3.ONE, 0.6, randf_range(0.03, 0.07), 0.0, Vector3(sin(a) * 0.5, randf_range(0.8, 1.2 + 0.35 * pace), cos(a) * 0.5) + Vector3(sin(turn), 0, cos(turn)) * pace * 0.25); made.drop += 1
		return
	if deep > -0.06 or Land.deck(at.x, at.z) > -9: return
	var lies: float = maxf(white, Air.lying); var y := Land.h(at.x, at.z) + 0.022; var form := (Vector3(0.17, 1, 0.33) if people else Vector3(0.20, 1, 0.22)) * size
	if lies > 0.35:
		_put(0, Vector3(at.x, y, at.z), turn, form, 22.0, 1.0 if people else 3.0); made.print += 1
		if pace > 2.2: for i in 2: _put(1, Vector3(at.x, y, at.z), 0, Vector3.ONE, 0.7, randf_range(0.05, 0.11), 1.0, Vector3(randf_range(-0.4, 0.4), randf_range(0.5, 1.1), randf_range(-0.4, 0.4)) - Vector3(sin(turn), 0, cos(turn)) * 0.5)
	elif Air.damp > 0.2 and Land.trodden(at.x, at.z) > 0.35: _put(0, Vector3(at.x, y, at.z), turn, form, 12.0, 2.0 if people else 4.0); made.print += 1
