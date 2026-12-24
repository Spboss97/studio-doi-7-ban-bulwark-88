class_name Nest
extends Loot
## An egg on the map: in its nest beside the pack that laid it, or lying bare where its mother fell. E takes it (Brood.pick); the empty nest stays.
var kind := ""; var clan := 0; var egg: Egg; var bare := false

static func lay(k: String, c: int, at: Vector2, turn: float, key_: String, bare_ := false) -> Nest:
	var n := Nest.new(); n.id = "trung-%s-%02d" % [k, c]; n.kind = k; n.clan = c; n.bare = bare_; n.key = key_; n.turn_ = turn; n.wild = true; n.to = Vector3(at.x, Land.floor_at(at.x, at.y), at.y); n.from = n.to; return n
func title() -> String: return "Trứng %s" % Cast.KINDS[kind][0]
func is_box() -> bool: return false
func breaks() -> bool: return false
func gear() -> bool: return false
func _ready() -> void:
	position = to; rotation.y = turn_; add_to_group("loot"); if not bare: add_child(Egg.nest(kind, clan, int(absf(to.x * 7.0 + to.z * 3.0))))
	egg = Egg.make(kind, clan, 0.0); add_child(egg); egg.position.y = 0.0 if bare else 0.05; egg.rotation = Vector3(0.16, turn_ * 3.0, 0.12); if not bare and kind in ["qua_sat", "nhen_dem", "doi_do"]: egg.position.y = 0.08
	_glow(Color(Spells.CLANS[clan]), 0.62 if not bare else 0.42, false); for g in glows: g.set_shader_parameter("k", 0.35); g.set_shader_parameter("pull", 0.03)
func take(by: Node3D) -> void:
	taken = true; remove_from_group("loot"); for g in glows: g.set_shader_parameter("fade", 0.0)
	var a := egg.global_transform; var t := create_tween(); t.tween_method(func(x: float): egg.global_position = a.origin.lerp(by.global_position + Vector3(0, 0.95, 0), x) + Vector3(0, 0.3 * sin(PI * x), 0); egg.scale = Vector3.ONE * (1.0 - 0.7 * x), 0.0, 1.0, 0.34); t.tween_callback(egg.queue_free)
	if bare: t.tween_callback(queue_free)
