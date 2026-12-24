class_name Loot
extends Node3D
## Something to be taken: it hangs there with a few small stars about it in the colour of its rank. A chest, a barrel or a jar gives several of them.

const NEAR := 1.7
var id := ""; var thing: Thing; var lid: Thing; var clock := 0.0; var from := Vector3.ZERO; var to := Vector3.ZERO; var flying := 0.0; var turn_ := 0.0; var glows: Array[ShaderMaterial] = []; var taken := false; var holds := []; var opened := false; var key := ""; var stays := INF; var wild := false; var secret := 0; var shown := 0.0      # secret 1 to 3: how well it is hidden; it does not shine until he is near

static func drop(id_: String, from_: Vector3, to_: Vector3) -> Loot: var l := Loot.new(); l.id = id_; l.from = from_; l.to = Vector3(to_.x, Land.floor_at(to_.x, to_.z), to_.z); l.flying = 0.55 if from_ != to_ else 0.0; return l

## holds: what is in it; key_: its name in the list of what was opened already.
static func chest(id_: String, at: Vector3, turn: float, holds_: Array, key_ := "") -> Loot: var l := Loot.new(); l.id = id_; l.to = Vector3(at.x, Land.floor_at(at.x, at.z), at.z); l.from = l.to; l.turn_ = turn; l.holds = holds_; l.key = key_; return l

## Something that grows there and can be gathered (E); it stands on the ground and does not come to him by itself.
static func growing(id_: String, at: Vector3, turn: float, key_: String) -> Loot: var l := Loot.drop(id_, at, at); l.from = l.to; l.wild = true; l.turn_ = turn; l.key = key_; return l
func is_box() -> bool: return id.contains("ruong") or breaks()
func breaks() -> bool: return id in ["vp-thung", "vp-chum"]
func gear() -> bool: return Items.ALL.has(id)
func title() -> String: return "Rương ẩn" if secret else {"vp-ruong_go": "Rương gỗ", "vp-ruong_sat": "Rương sắt", "vp-ruong_vang": "Rương vàng", "vp-thung": "Thùng gỗ", "vp-chum": "Chum gốm"}.get(id, "") if is_box() else Items.name_of(id)

func _ready() -> void:
	thing = Thing.make(id, 1); add_child(thing); position = from
	if is_box():
		rotation.y = turn_; if breaks(): add_to_group("prey")
		if thing.body.meta.has("lid"): lid = Thing.make("vp-" + String(thing.body.meta.lid), 1); add_child(lid); var h: Array = thing.body.meta.hinge; lid.position = Vector3(h[0], h[1], h[2])
		if id.contains("ruong"): _glow(Color("ffd98a") if id == "vp-ruong_vang" else Color("8fc8ff") if id == "vp-ruong_sat" else Color("c9a878"), 0.62, id != "vp-ruong_go")
		return
	add_to_group("loot"); var r := Items.rank(id); var box := thing.look.mesh.get_aabb(); var big := maxf(box.size.x, maxf(box.size.y, box.size.z)); var s := clampf((1.25 if id.begins_with("vk-") else 0.62 if gear() else 0.42) / big, 0.5, 2.6); thing.scale = Vector3.ONE * s; thing.rotation = Vector3(0.0, 0.0, -0.5 if id.begins_with("vk-") else 0.0); thing.position = Vector3(0, 0.30 + box.size.y * s * 0.5, 0) - thing.basis * box.get_center(); _glow(Items.COLS[r], 0.46 if gear() else 0.30, gear() and r >= 2)
	if wild: s = clampf(0.70 / big, 0.8, 5.0); thing.scale = Vector3.ONE * s; thing.rotation = Vector3.ZERO; thing.position = Vector3(-box.get_center().x * s, -box.position.y * s - 0.02, -box.get_center().z * s); rotation.y = turn_; position = to; for g in glows: g.set_shader_parameter("k", 0.55)      # what grows there: barely a glint

static var stars: ArrayMesh; static var twinkle: Shader
static func _stars() -> ArrayMesh:      # six small squares; the shader turns them to the eye and lets them come and go
	if stars == null:
		var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in 6: for q in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]: st.set_uv(q); st.set_uv2(Vector2(i + 1.0, 0)); st.add_vertex(Vector3.ZERO)
		stars = st.commit(); twinkle = load("res://shaders/twinkle.gdshader")
	return stars
## No light on the thing itself nor on the ground: only a few quiet stars in the colour of its rank. fine: something rare has livelier ones.
func _glow(c: Color, r: float, fine: bool) -> void:
	var n := MeshInstance3D.new(); n.mesh = _stars(); var m := ShaderMaterial.new(); m.shader = twinkle; n.material_override = m; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.custom_aabb = AABB(Vector3(-1, -0.2, -1), Vector3(2, 2, 2)); add_child(n); glows.append(m); clock = fmod(absf(to.x * 3.7 + to.z * 5.3), 7.0) if is_box() or wild else clock
	m.set_shader_parameter("c1", c.lightened(0.35)); m.set_shader_parameter("box", Vector3(r * 0.8, 0.75 if is_box() else 0.62, r * 0.8)); m.set_shader_parameter("big", 0.075 if fine else 0.055); m.set_shader_parameter("k", 1.0 if fine else 0.8)
	if thing: thing.heat(0)
	for q in [thing, lid]: if q and q.lamp: q.lamp.queue_free(); q.lamp = null

func _process(dt: float) -> void:
	clock += dt; for g in glows: g.set_shader_parameter("t", clock)
	if secret and not opened and get_viewport().get_camera_3d():
		var h: Node3D = get_tree().get_first_node_in_group("cai"); shown = move_toward(shown, 1.0 if h and h.global_position.distance_to(global_position) < 3.6 else 0.0, dt * 1.5); for g in glows: g.set_shader_parameter("fade", shown)
	if is_box(): return
	if clock > stays: remove_from_group("loot"); scale = Vector3.ONE * maxf(0.01, 1.0 - (clock - stays) * 2.0); if clock > stays + 0.5: queue_free()
	if clock < flying: var x := clock / flying; position = from.lerp(to, x) + Vector3(0, 1.1 * sin(PI * x), 0)
	elif not taken: position = to
	if wild: return
	thing.get_parent().rotation.y = clock * 1.1; thing.position.y += sin(clock * 2.6) * 0.0016 * minf(dt * 60.0, 3.0)

## Opens a chest or breaks a barrel; gives back what jumps out of it.
func open() -> Array[Loot]:
	var out: Array[Loot] = []; if opened: return out
	opened = true; var n := holds.size()
	for i in n:
		var a := rotation.y + (float(i) - (n - 1) / 2.0) * (0.75 if n < 6 else TAU / n); var r := 0.95 + 0.25 * (i % 2); var p: Vector3 = to
		for k in 5:
			p = to + Vector3(sin(a), 0, cos(a)) * r; r *= 0.6
			if Hero.dry(Vector2(p.x, p.z)): break
		out.append(Loot.drop(holds[i], to + Vector3(0, 0.45, 0), p))
	if lid: create_tween().tween_property(lid, "rotation:x", -1.95, 0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	if breaks():
		remove_from_group("prey"); var s := Spells.new(); s._set_up(to, to + Vector3.BACK); s.sparks(12, 0, to + Vector3(0, 0.4, 0), 40, 0, 0.9, {c = [Color("9a6e42") if id == "vp-thung" else Color("a4553a"), Color("3a2616")], cone = 1.3, speed = 4.4, grav = 10.0, radius = 0.3, grow = Vector2(0.11, 0.09)}); s._smoke(to, 0.7, 0, Color("b0a48c"), Color("6a6050"), 0.7); s.jolt(0, 0.12); get_parent().add_child(s)
		create_tween().tween_method(func(x: float): Thing.fade(thing.mat, x), 0.35, 1.0, 0.35); get_tree().create_timer(0.4).timeout.connect(queue_free)
	else: for g in glows: g.set_shader_parameter("fade", 0.0)
	return out

signal broken(who: Loot)
func suffer(_n: float, _from: Vector3, _b := {}) -> void: if breaks() and not opened: broken.emit(self)      # a blow is enough

func take(by: Node3D) -> void:      # it flies to him
	taken = true; remove_from_group("loot"); var a := position; var t := create_tween(); t.tween_method(func(x: float): position = a.lerp(by.global_position + Vector3(0, 1.0, 0), x) + Vector3(0, 0.35 * sin(PI * x), 0); scale = Vector3.ONE * (1.0 - 0.75 * x), 0.0, 1.0, 0.28); t.tween_callback(queue_free)
