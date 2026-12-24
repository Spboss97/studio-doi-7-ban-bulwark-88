class_name Heft
extends Node3D
## The weight of a king: what his weapon or claws leave in the air, the dust under his feet, and the ground that breaks where his blow lands or where he comes down from a leap. Only for the eye, it harms nobody; so no ring and no circle here, those are warnings.
## Which bones cut the air stands in the body itself (meta "vet": [bone, tip, root of the edge], worked out by nan/bosses.py finish).

const CUT := 4.6      # metres a second: slower than this a weapon leaves nothing behind
var foe: Foe; var worn: Actor; var trails: Array[Streak] = []; var edges := []; var soles := []; var old := []; var hot := []; var fast := []; var up := false; var top_ := 0.0; var el := "da"

static func on(f: Foe) -> Heft: var h := Heft.new(); h.foe = f; h.el = Spells.CHAPTER[f.throne - 1]; f.add_child(h); return h

func _take() -> void:      # he wears another body now
	if is_instance_valid(worn) and worn.struck.is_connected(_lands): worn.struck.disconnect(_lands)
	for t in trails: t.queue_free()
	trails.clear(); edges.clear(); soles.clear(); old.clear(); hot.clear(); fast.clear(); worn = foe.body; worn.struck.connect(_lands); up = false
	for q: Array in worn.body.meta.get("vet", []):
		var i := worn.skel.find_bone(q[0]); if i < 0: continue
		var t := Streak.new(); add_child(t); t.tint(el, 0.62 if foe.act == 1 else 1.1); trails.append(t); edges.append([i, _v(q[1]), _v(q[2])]); old.append(Vector3.INF); hot.append(0.0); fast.append(0.0)
	for n: String in worn.body.meta.get("feet", []): if n.begins_with("foot") or n.contains("paw"): var k := worn.skel.find_bone(n); if k >= 0: soles.append([k, worn.skel.get_bone_global_rest(k).origin.y, false])
static func _v(a: Array) -> Vector3: return Vector3(a[0], a[1], a[2])

func _process(dt: float) -> void:
	if foe.body != worn: _take()
	if dt <= 0: return
	var busy := worn.acting != "" and worn.acting != "hit" and not foe.dead
	for i in edges.size():
		var g := worn.skel.global_transform * worn.skel.get_bone_global_pose(edges[i][0]); var a: Vector3 = g * edges[i][1]; var b: Vector3 = g * edges[i][2]; var v: float = 0.0 if old[i] == Vector3.INF else a.distance_to(old[i]) / dt; old[i] = a
		hot[i] = 0.09 if busy and v > CUT and v < 90.0 else maxf(0.0, hot[i] - dt); trails[i].feed(dt, hot[i] > 0.0, a, b); fast[i] = maxf(v if v < 90.0 else 0.0, fast[i] * exp(-14.0 * dt))      # how fast it has just been
	if foe.dead or not worn.visible: return
	var ground := foe.global_position.y
	for q in soles:      # a foot set down: it was lifted, and is back at the height it has at rest
		var o := (worn.skel.global_transform * worn.skel.get_bone_global_pose(q[0])).origin; var h := (o.y - ground) / worn.size - float(q[1])
		if h > 0.14: q[2] = true
		elif q[2] and h < 0.05: q[2] = false; if worn.acting != "" or worn.pace > 0.3: _puff(o, 0.32 if worn.acting == "" else 0.5)
	var r := worn.skel.get_bone_pose_position(0).y - worn.skel.get_bone_rest(0).origin.y
	if r > 0.16: up = true; top_ = maxf(top_, r)
	elif up and r < 0.05: up = false; _down((worn.skel.global_transform * worn.skel.get_bone_global_pose(0)).origin, clampf(0.8 + top_, 0.9, 2.0)); top_ = 0.0      # under his feet, wherever the leap has taken him

func _new(at: Vector3) -> Spells: var s := Spells.new(); s._set_up(foe.global_position, at); foe.get_parent().add_child(s); return s
func _puff(at: Vector3, r: float) -> void: var s := _new(at); s._smoke(Fx.down(at), r, 0.0, Color("a09078"), Color("564c3e"), 0.55)
func _down(at: Vector3, r: float) -> void:
	var s := _new(at); at = Fx.down(at); s.ground(5, at, r * 1.15, 0.0, 1.8, {el = el, power = 0.55}); s._clods(at, r, 0.0); s._smoke(at, r * 1.2, 0.0, Color("9a8a72"), Color("4a4034"), 0.8); s.jolt(0.0, 0.12 + 0.16 * r); Sound.at("no-da", at, -9.0)

func _lands(_move: String) -> void:      # the blow: if his weapon is down at the ground, the ground breaks there
	var best := 0.0; var done := 0; for v: float in fast: best = maxf(best, v)
	for i in edges.size():      # only what struck: the fastest of his edges, and at most one more as fast as it
		if fast[i] < best * 0.72 or done > 1: continue
		done += 1; var g := worn.skel.global_transform * worn.skel.get_bone_global_pose(edges[i][0]); var a: Vector3 = g * edges[i][1]; var s: Spells
		if a.y - foe.global_position.y < 0.55 * worn.size: _down(a, 1.0 if foe.act == 1 else 1.35); s = _new(a); a = Fx.down(a) + Vector3(0, 0.12, 0)
		else: s = _new(a)
		s.sparks(1, 0, a, 22 if foe.act == 1 else 36, 0.0, 0.55, {el = el, cone = 1.4, speed = 6.0, grav = 7.0, grow = Vector2(0.06, 0.02), stretch = 1.5}); s.jolt(0.0, 0.16)
