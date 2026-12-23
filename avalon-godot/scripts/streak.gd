class_name Streak
extends MeshInstance3D
## What the edge of a weapon leaves in the air: a smooth sheet through its last places (fx_bolt, what = 4).

const LAST := 0.15
var line := []; var m: ShaderMaterial; var clock := 0.0

func _init() -> void:
	m = Fx._mat("fx_bolt"); mesh = Fx.grid; material_override = m; top_level = true; cast_shadow = SHADOW_CASTING_SETTING_OFF; custom_aabb = AABB(Vector3.ONE * -60, Vector3.ONE * 120); m.set_shader_parameter("what", 4); visible = false

func tint(el: String, power := 1.0) -> void: var c := Fx.pair(el); m.set_shader_parameter("c1", c[0]); m.set_shader_parameter("c2", c[1]); m.set_shader_parameter("power", power)

func feed(dt: float, on: bool, tip: Vector3, low: Vector3) -> void:
	clock += dt; global_transform = Transform3D.IDENTITY
	if on: line.append([clock, tip, low])
	while line and clock - line[0][0] > LAST: line.pop_front()
	while line.size() > 24: line.pop_front()
	visible = line.size() > 1
	if not visible: return
	var a := PackedVector3Array(); var b := PackedVector3Array()
	for q in line: a.append(q[1]); b.append(q[2])
	while a.size() < 24: a.append(a[-1]); b.append(b[-1])
	m.set_shader_parameter("pa", a); m.set_shader_parameter("pb", b); m.set_shader_parameter("count", float(line.size())); m.set_shader_parameter("fade", 1.0 if on else clampf(1.0 - (clock - line[-1][0]) / LAST, 0, 1))
