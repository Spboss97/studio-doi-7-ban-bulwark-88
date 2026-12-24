class_name Hidden
extends Node3D
## The twenty hidden maps, two to a chapter: one full of creatures, one quiet. maps/an.json names each of them and the map in which its way in is hidden.
## The way in is set down by the same rule on every map: off the way, with its back to something, beside a thing its hint speaks of ("by" in maps/an.json: the burnt houses, the lighthouse ...), never where it would shut a way. A map may say it itself: "loi_an": [x, z, turn in degrees].
## A hidden map (maps/cNN-an1.json, cNN-an2.json; made by tuyen/map_an.py) has two mouths; both lead back to where he crept in.

const LIST := "res://maps/an.json"; const REACH := 1.75; const FOOT := 0.8; const CLEAR := 2.5      # CLEAR: no chest and no find so near to the place before a mouth, or it would take the key E for itself
const DOORS := {"khe": ["khe đá", "Có luồng gió lạnh thổi ra từ một khe đá"], "re": ["hốc cây", "Có ánh sáng le lói trong một hốc cây"], "ham": ["cửa hầm", "Có tiếng vọng dưới một cửa hầm đá"]}
static var book := {}
static var came := ""      # the hidden map he comes out of, so that he stands before its way in again

var world: Node3D; var ask := Label.new(); var doors := []; var near := -1; var told := {}      # doors: {at, front, to, text, lamp, key}

static func all() -> Dictionary:
	if book.is_empty(): book = JSON.parse_string(FileAccess.get_file_as_string(LIST))
	return book
static func of_chapter(n: int) -> Array: return all().keys().filter(func(k): return k.begins_with("c%02d-" % n))
static func mark(key: String) -> String: return "an:" + key      # its name in the list of what he has found (Bag.done)

func begin(w: Node3D, ui: CanvasLayer) -> void:
	world = w; world.layer[4].add_child(self); ask.visible = false; ui.add_child(ask)
	ask.add_theme_font_size_override("font_size", 22); ask.add_theme_color_override("font_color", Color("bfe6ff")); ask.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8)); ask.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	if world.words() and world.words()[0] in ["an", "loi-an"]: _check.call_deferred(world.words()[0])
	if world.plan.has("hidden"): _inside(); return
	for k in all():
		if all()[k].host != world.key: continue
		var at := _place(k); if at.is_empty(): push_warning("no room for the way into " + k); continue
		_door(at[0], at[1], all()[k].door, k, "res://maps/%s.json" % k, "E · Chui vào " + DOORS[all()[k].door][0])
		if came == k: _put(doors[-1])
		var bag: Bag = world.story.bag
		if not bag.silent and not bag.done.has(mark(k)): get_tree().create_timer(7.0).timeout.connect(func(): world.story.hud.tell(all()[k].hint, "vp-chia_khoa"))
	came = ""

func _inside() -> void:
	var me: Dictionary = all().get(world.key, {}); var back := "res://maps/%s.json" % me.get("host", ""); var there := FileAccess.file_exists(back); var kind: String = me.get("door", "khe")
	for q in world.plan.mouths: _door(Vector2(q[0], q[1]), deg_to_rad(q[2]), kind, "", back if there else "", "E · Trở ra" if there else "E · Về bảng chọn map", false)
	var bag: Bag = world.story.bag
	if not bag.silent and not bag.done.has(mark(world.key)): bag.done[mark(world.key)] = 1; world.story.unsaved = 1.0; world.story.hud.tell("Đã tìm ra map ẩn: " + str(world.plan.name), "vp-chia_khoa")

func _put(d: Dictionary) -> void: world.hero.place(Vector3(d.front.x, 0, d.front.y), d.turn); world.aim = world.hero.global_position; world._camera(1.0)

func _door(p: Vector2, turn: float, kind: String, key: String, to: String, text: String, foot := true) -> void:
	var q := MeshInstance3D.new(); q.mesh = _shape(kind).mesh(world.sm("thing", {"mossy": 0.7, "window": 1.0})); q.position = Vector3(p.x, Land.h(p.x, p.y) if foot else minf(Land.h(p.x, p.y), 0.25), p.y); q.rotation.y = turn; add_child(q)
	var look := Vector2(sin(turn), cos(turn)); var l := OmniLight3D.new(); l.position = q.position + Vector3(look.x * 0.75, 0.75, look.y * 0.75); l.light_color = Color("8fd0ff"); l.omni_range = 3.4; l.light_energy = 0.0; l.shadow_enabled = false; add_child(l)
	world.solid(Vector3(p.x, 0, p.y), 0.0, Vector2(FOOT, 0))
	if not foot: world.roads.block(p, FOOT); world.herd.way.block(p, FOOT)
	doors.append({"at": p, "front": p + look * (FOOT + 0.65), "turn": turn, "to": to, "text": text, "lamp": l, "key": key, "kind": kind})

## Where the way in is: [place, turn], or nothing when the map has no room for it.
func _place(key: String) -> Array:
	var plan: Dictionary = world.plan; var way: Way = world.herd.way; var r := RandomNumberGenerator.new(); r.seed = hash(key); var a := Vector2(plan.start[0], plan.start[1]); var b := Vector2(plan.exit[0], plan.exit[1])
	if plan.get("loi_an"): var p := Vector2(plan.loi_an[0], plan.loi_an[1]); way.block(p, FOOT); world.roads.block(p, FOOT); return [p, deg_to_rad(plan.loi_an[2])]
	var busy: Array = world.story.boxes.filter(func(q): return not q.breaks()).map(func(q): return [Vector2(q.to.x, q.to.z), 3.0]) + world.story.foes.map(func(f): return [f.home, 6.0]) + world.folk.map(func(f): return [Vector2(f.position.x, f.position.z), 2.4]) + world.story.laid.map(func(q): return [Vector2(q[1], q[2]), 1.9]) + doors.map(func(d): return [d.at, 6.0]); var spots := []
	var goods: Array = world.story.laid.map(func(q): return Vector2(q[1], q[2])) + world.story.boxes.map(func(q): return Vector2(q.to.x, q.to.z))
	var by := landmarks(key)
	for k in 6000:
		var p := Vector2(way.x0 + r.randf() * way.nx * Way.CELL, way.z0 + r.randf() * way.nz * Way.CELL); var room := way.room(p); var off: float = world.off(p)
		if room < FOOT + 0.1 or world.walked[way.cell(p)] == Way.FAR or p.distance_to(a) < 6.0 or p.distance_to(b) < 4.0 or off < 1.9 or Land.deck(p.x, p.y) > -9 or Land.depth(p.x, p.y) > -0.05 or absf(Land.h(p.x + 0.7, p.y) - Land.h(p.x - 0.7, p.y)) > 0.3 or busy.any(func(q): return p.distance_to(q[0]) < q[1]): continue
		var best := -9.0; var turn := 0.0      # its mouth looks to the viewer, as far as there is room before it
		for i in range(-3, 4): var t := i * 0.35; var d := Vector2(sin(t), cos(t)); if way.room(p + d * (FOOT + 0.65)) > 0.42 and Land.open(p.x + d.x * 1.45, p.y + d.y * 1.45): var w := -absf(t) * 0.12; if w > best: best = w; turn = t
		if best < -1.0: continue
		var front := p + Vector2(sin(turn), cos(turn)) * (FOOT + 0.65); if goods.any(func(q): return front.distance_to(q) < CLEAR): continue
		var back := 0; for i in 9: if way.room(p + Vector2.from_angle(-PI / 2 + (i - 4) * 0.3) * 1.9) < 0.35: back += 1
		spots.append([minf(off, 8.0) / 8.0 * 0.5 + back / 9.0 * 0.4 + best - maxf(room - 1.2, 0.0) * 0.3 + (clampf((5.5 - _gap(p, by)) / 4.0, 0.0, 1.0) if by else 0.0), p, turn])
	spots.sort_custom(func(x, y): return x[0] > y[0])
	for s in spots.slice(0, 60): if _leaves_open(s[1], s[2]): return [s[1], s[2]]
	return []

## The things its hint speaks of, on this map: [place, how far it reaches].
func landmarks(key: String) -> Array: return world.plan.things.filter(func(q): return q[0] in all()[key].get("by", [])).map(func(q): var f: Vector2 = world.KINDS[q[0]][1]; return [Vector2(q[1], q[2]), (maxf(f.x, f.y) / 2 if f.y else f.x) * (float(q[4]) if q.size() > 4 and q[4] != null else 1.0)])
func _gap(p: Vector2, by: Array) -> float: return by.map(func(q): return p.distance_to(q[0]) - q[1]).min()

func _leaves_open(p: Vector2, turn: float) -> bool:      # the way out, every chest and the place before the door itself can still be walked to; then both grids know of it
	var r: Way = world.roads; var way: Way = world.herd.way; var land := r.land.duplicate(); var air := r.air.duplicate(); r.block(p, FOOT); var far := r.spread(Vector2(world.plan.start[0], world.plan.start[1]), 0.34); var ok := far[r.cell(Vector2(world.plan.exit[0], world.plan.exit[1]))] != Way.FAR and far[r.cell(p + Vector2(sin(turn), cos(turn)) * (FOOT + 0.65))] != Way.FAR
	for q in world.story.boxes:
		if not ok: break
		if not q.breaks(): ok = range(32).any(func(i): return far[r.cell(Vector2(q.to.x, q.to.z) + Vector2.from_angle(i * TAU / 16) * (0.95 if i < 16 else 1.25))] != Way.FAR)
	if ok: way.block(p, FOOT)
	else: r.land = land; r.air = air
	return ok

func _process(dt: float) -> void:
	if world == null: return
	var h: Vector2 = world.herd.here(); near = -1; var free: bool = world.near_one == null and world.partner == null and world.story.near == null and not world.hero.down
	for i in doors.size():
		var d: Dictionary = doors[i]; var l := h.distance_to(d.at); d.lamp.light_energy = move_toward(d.lamp.light_energy, 1.6 if l < 4.6 or d.key == "" else 0.0, dt * 1.6)
		if d.key and l < 4.6 and not told.has(d.key) and not world.story.bag.silent and not world.story.bag.done.has(mark(d.key)): told[d.key] = 1; Sound.flat("bi-mat"); world.story.hud.tell(DOORS[d.kind][1], "vp-chia_khoa")
		if free and minf(l, h.distance_to(d.front)) < REACH: near = i
	ask.visible = near >= 0 and world.hint.visible and world.layer[4].visible
	if ask.visible: var at: Vector2 = doors[near].at; ask.text = doors[near].text; ask.position = world.cam.unproject_position(Vector3(at.x, Land.h(at.x, at.y) + 2.0, at.y)) - Vector2(ask.size.x / 2, ask.size.y)

func _unhandled_input(e: InputEvent) -> void:
	if near >= 0 and e is InputEventKey and e.pressed and not e.echo and Keys.of(e) in [KEY_E, KEY_ENTER]: get_viewport().set_input_as_handled(); go(near)

func go(i: int) -> void:
	var d: Dictionary = doors[i]; came = world.key if world.plan.has("hidden") else ""
	if d.to == "": came = ""; get_tree().change_scene_to_file("res://menu.tscn"); return
	Land.file = d.to; get_tree().change_scene_to_file("res://main.tscn")

# ---------------------------------------------------------------- tests, headless (tuyen/thu-map-an.py)
static var trip := []      # the maps the test walks through one after the other: loi-an

func _check(what: String) -> void:
	await get_tree().physics_frame; await get_tree().physics_frame; var bad := []; var a := Vector2(world.plan.start[0], world.plan.start[1]); var b := Vector2(world.plan.exit[0], world.plan.exit[1])
	if what == "loi-an": _walk(bad); return
	if world.plan.has("hidden"):      # an map.json: can everything be walked to? are the creatures there, and none where none should be?
		var far: PackedInt32Array = world.roads.spread(a, 0.34); var r: Way = world.roads; var near_ := func(p: Vector2, wide: float) -> bool: return range(24).any(func(i): return [0.0, 0.5, 1.0].any(func(k): return far[r.cell(p + Vector2.from_angle(i * TAU / 24) * wide * k)] != Way.FAR))
		if far[r.cell(b)] == Way.FAR: bad.append("no way from the start to the exit")
		if doors.size() != 2: bad.append("%d mouths" % doors.size())
		for d in doors: if far[r.cell(d.front)] == Way.FAR or not Hero.dry(d.front): bad.append("nobody can stand before the mouth at %s" % d.at)
		for d in doors: for q in world.story.laid: if d.front.distance_to(Vector2(q[1], q[2])) < CLEAR: bad.append("%s at %s %s is too near the mouth at %s" % [q[0], q[1], q[2], d.at])
		for q in world.story.laid: if not near_.call(Vector2(q[1], q[2]), 1.25 if q[0].contains("ruong") else 0.6): bad.append("nobody gets to %s at %s %s" % [q[0], q[1], q[2]])
		var chests: int = world.story.laid.filter(func(q): return q[0].contains("ruong")).size(); var set_down: int = world.story.boxes.filter(func(q): return not q.breaks() and not q.secret).size(); if chests != set_down: bad.append("%d chests of %d found room" % [set_down, chests])
		var rich: Array = world.story.secrets.map(func(c): return Vector2(c.to.x, c.to.z)); if rich.size() != 1: bad.append("%d rich chests" % rich.size())
		for q in rich: if not near_.call(q, 1.25) or doors.any(func(d): return d.front.distance_to(q) < CLEAR): bad.append("the rich chest at %s is out of reach or too near a mouth" % q)
		for c in world.story.boxes: if not c.breaks() and c.holds.filter(func(id): return Items.ALL.has(id)).size() < (6 if c.secret else 4): bad.append("a poor chest at %s: %s" % [c.to, c.holds])
		for f in world.folk: if not near_.call(Vector2(f.position.x, f.position.z), 1.2): bad.append("nobody gets to " + f.who)
		var spots := 0; for i in far.size(): spots += int(far[i] != Way.FAR)
		world.creatures(-1, true); await get_tree().physics_frame; var n: int = world.herd.all.size(); var chiefs: int = world.herd.all.filter(func(o): return o.elite).size(); if n - chiefs != int(world.plan.quai): bad.append("%d creatures and %d elites, there should be %d" % [n - chiefs, chiefs, int(world.plan.quai)])
		var sorts := {}; for o in world.herd.all: sorts[o.kind] = sorts.get(o.kind, 0) + 1
		if world.herd.all.any(func(o): return o.at.distance_to(a) < 5.0): bad.append("a creature stands where he comes in")
		if world.story.foes.size(): bad.append("a king is here")
		print("AN %s: %.1f x %.1f m, %d m2 he can reach, %d creatures %s (%d of them elites), %d people, %d finds, rich chest %s" % ["OK" if bad.is_empty() else "BAD %s" % [bad], Land.EDGE.size.x - 1.0, Land.EDGE.size.y - 1.0, roundi(spots * Way.CELL * Way.CELL), n, sorts, chiefs, world.folk.size(), world.story.laid.size(), rich.map(func(q): return q.snapped(Vector2.ONE * 0.1))])
	else:      # an main-map.json: does the rule find a place for each of the twenty ways in?
		var r: Way = world.roads; var way: Way = world.herd.way; var l1 := r.land.duplicate(); var a1 := r.air.duplicate(); var l2 := way.land.duplicate(); var a2 := way.air.duplicate(); var real := doors.duplicate(); doors.clear(); var got := []      # real: the way in that is on this map already; it stands in the best place, so the rule is not asked again for it
		for k in all():
			r.land = l1.duplicate(); r.air = a1.duplicate(); way.land = l2.duplicate(); way.air = a2.duplicate(); var t := Time.get_ticks_msec(); var own: Array = real.filter(func(d): return d.key == k); var at := [own[0].at, own[0].turn] if own else _place(k); t = Time.get_ticks_msec() - t
			if at.is_empty(): bad.append("no room for " + k)
			else: got.append([k, snappedf(at[0].x, 0.1), snappedf(at[0].y, 0.1), roundi(rad_to_deg(at[1])), snappedf(world.off(at[0]), 0.1), t, snappedf(_gap(at[0], landmarks(k)), 0.1) if landmarks(k) else -1.0])
		print("AN %s: %s" % ["OK" if bad.is_empty() else "BAD %s" % [bad], got])
	get_tree().quit(int(not bad.is_empty()))

func _walk(bad: Array) -> void:      # loi-an: from a main map into each hidden map of the list and back, through the doors, with the keys a player presses. loi-an c04-an1: into this one, from its own main map. The one main map kept with the code is c03-m01: with no name the way in is put there.
	if trip.is_empty():
		var k: String = world.words()[1] if world.words().size() > 1 else "c03-an2"
		if world.words().size() < 2: all()[k].host = "c03-m01"
		trip = ["res://maps/%s.json" % all()[k].host, "res://maps/%s.json" % k, "res://maps/%s.json" % all()[k].host]; Land.file = trip[0]; get_tree().change_scene_to_file("res://main.tscn"); return
	if world.key != trip[0].get_file().get_basename(): bad.append("came to %s, not to %s" % [world.key, trip[0]])
	var h: Vector2 = world.herd.here(); print("in ", world.key, " at ", h, ", ways: ", doors.map(func(d): return [d.at, d.to.get_file()]))
	if trip.size() == 1 and (doors.is_empty() or h.distance_to(doors[0].front) > 0.5): bad.append("does not stand before the way in again")
	trip.pop_front()
	if trip.is_empty() or bad: print("LOI-AN ", "OK" if bad.is_empty() else "BAD %s" % [bad]); get_tree().quit(int(not bad.is_empty())); return
	world.hero.place(Vector3(doors[0].front.x, 0, doors[0].front.y)); await get_tree().process_frame; await get_tree().process_frame
	if near != 0: print("LOI-AN BAD: standing before the way in nothing is offered"); get_tree().quit(1); return
	var e := InputEventKey.new(); e.keycode = KEY_E; e.physical_keycode = KEY_E; e.pressed = true; Input.parse_input_event(e)

# ---------------------------------------------------------------- what the ways in look like; their mouth looks to +z
static func _shape(kind: String) -> MB:
	var m := MB.new(hash(kind) % 1000); var rock := Props.GREY; var black := Color("060708"); var V := func(x: float, y: float, z: float) -> Vector3: return Vector3(x, y, z)
	match kind:
		"re":      # a stump as wide as a hut, split open between two roots
			var bark := Color("5b4836"); m.tube([V.call(0, -0.2, -0.1), V.call(0, 0.4, -0.1), V.call(0.03, 1.2, -0.12), V.call(0.08, 1.75, -0.16)], [1.02, 0.78, 0.66, 0.60], bark, MB.BARK, 17, 0.10); m.ball(V.call(0.0, 0.52, 0.52), V.call(0.34, 0.62, 0.22), black, MB.LEATHER, 14, 9)
			for sg in [-1.0, 1.0]: m.tube([V.call(sg * 0.12, 1.28, 0.62), V.call(sg * 0.36, 0.95, 0.74), V.call(sg * 0.46, 0.4, 0.80), V.call(sg * 0.72, -0.08, 1.02)], [0.10, 0.13, 0.15, 0.08], bark.lightened(0.08), MB.BARK, 8, 0.12)
			for i in 5: var a := PI * 0.75 + i * 0.95; m.tube([V.call(cos(a) * 0.6, 0.35, sin(a) * 0.6 - 0.1), V.call(cos(a) * 1.0, 0.08, sin(a) * 1.0 - 0.1), V.call(cos(a) * 1.35, -0.1, sin(a) * 1.35 - 0.1)], [0.2, 0.13, 0.04], bark.darkened(0.06), MB.BARK, 7, 0.14)
			for i in 7: var a := i * 0.9; m.blade(V.call(cos(a) * 0.55, 1.68, sin(a) * 0.5 - 0.15), 0.32, V.call(cos(a) * 0.1, 0, sin(a) * 0.1), 0.05, Color("3b4a22"), Color("7d8f3e"))
		"ham":      # a low house of stone over steps that go down
			for sg in [-1.0, 1.0]: m.box(Props2.T(V.call(sg * 0.66, 0.42, -0.02)), V.call(0.26, 1.0, 1.45), rock, MB.STONE, 0.04); m.box(Props2.T(V.call(sg * 0.66, 0.16, 0.82)), V.call(0.30, 0.42, 0.30), rock.darkened(0.1), MB.STONE, 0.04)
			m.box(Props2.T(V.call(0, 0.98, -0.12), V.call(0.10, 0, 0)), V.call(1.72, 0.22, 1.35), rock.lightened(0.05), MB.STONE, 0.05); m.box(Props2.T(V.call(0, 0.42, -0.66)), V.call(1.3, 1.0, 0.24), rock.darkened(0.12), MB.STONE, 0.04); m.box(Props2.T(V.call(0, 0.45, 0.30), V.call(-0.25, 0, 0)), V.call(1.10, 1.02, 0.06), black, MB.STONE, 0.0)
			for i in 3: m.box(Props2.T(V.call(0, 0.02 + i * 0.012, 0.92 - i * 0.16)), V.call(1.06, 0.10, 0.17), rock.darkened(0.08 + i * 0.16), MB.STONE, 0.02)
			m.box(Props2.T(V.call(0, 1.18, 0.38), V.call(0.1, 0, 0)), V.call(0.34, 0.30, 0.12), rock.lightened(0.10), MB.STONE, 0.05); m.stone(V.call(0.98, 0.05, 0.5), V.call(0.22, 0.18, 0.2), rock)
		_:      # two leaning rocks and one across them
			m.stone(V.call(-0.66, 0.72, -0.05), V.call(0.44, 1.18, 0.62), rock.darkened(0.06), 12); m.stone(V.call(0.68, 0.62, -0.08), V.call(0.46, 1.02, 0.60), rock, 12); m.stone(V.call(0.02, 1.62, -0.14), V.call(0.92, 0.36, 0.60), rock.lightened(0.04), 11); m.stone(V.call(0, 0.7, -0.72), V.call(0.8, 1.05, 0.34), rock.darkened(0.16), 10)
			m.ball(V.call(0.01, 0.62, 0.10), V.call(0.36, 0.82, 0.24), black, MB.LEATHER, 14, 9); m.stone(V.call(-0.92, 0.10, 0.62), V.call(0.26, 0.2, 0.24), rock); m.stone(V.call(0.78, 0.06, 0.70), V.call(0.2, 0.15, 0.18), rock.lightened(0.05))
	return m
