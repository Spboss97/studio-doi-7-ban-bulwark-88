class_name Legend
extends Node3D
## The hidden tales: in each of the ten quiet hidden maps someone tells one, and asks for something in return (maps/ke-an.json; the ten make one story, COT-TRUYEN-AN.md).
## A tale: who (whose body), name, pal or ghost (pale as frost) and scale (how it is changed), wonder (what the map does, scripts/wonder.gd), lines ("Cai: ..." is said by him), after (small talk), quest.
## A quest: kind cham (n places to touch on the map "at"), thu_tu (the same, one after the other as they light up), lang (thu_tu, then stand still), ha (fell its n strongest); ask, remind, thanks, goal.
## prop: what stands at each of those places, whether he was asked or not (scripts/legend_things.gd): "fire", "seed", "bell". It stays as he left it.
## How far he is stays in Bag.done: "ke:KEY" 1 asked, 2 done, 3 thanked; "ke:KEY:i" 1 for each place touched. The places are found by rule, so a map may be redrawn.

const Things := preload("res://scripts/legend_things.gd"); const LIST := "res://maps/ke-an.json"; const REACH := 1.5; const STILL := 3.6
static var book := {}
class Spot extends Node3D:      # the light on the ground and the thin pillar over what is to be touched
	var glows: Array[ShaderMaterial] = []
	func _init(c: Color, r: float) -> void:
		for flat in [true, false]:
			var m := Fx._mat("fx_ground" if flat else "fx_shape"); var n := MeshInstance3D.new(); n.mesh = Fx.sheet if flat else Fx.grid
			if flat: m.set_shader_parameter("what", 17); m.set_shader_parameter("size", Vector2(r, r)); m.set_shader_parameter("arg", 6.0); m.set_shader_parameter("land", Fx.land); m.set_shader_parameter("land_box", Fx.land_box)
			else: m.set_shader_parameter("form", 1); m.set_shader_parameter("what", 2); m.set_shader_parameter("dim", Vector4(r * 0.34, r * 0.42, 2.6, 1.0)); m.set_shader_parameter("power", 0.38)
			m.set_shader_parameter("c1", c.lightened(0.15)); m.set_shader_parameter("c2", c.darkened(0.45)); m.set_shader_parameter("k", 0.8); n.material_override = m; n.custom_aabb = AABB(Vector3(-2, -2, -2), Vector3(4, 5, 4)); n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(n); glows.append(m)

var world: Node3D; var bag: Bag; var tale := {}; var key := ""; var teller: Folk; var wonder: Wonder; var marks := []; var hunts := {}; var near := -1; var ask := Label.new(); var still := -1.0; var was := Vector2.INF; var turn := 0; var from := 0; var places := {}; var props := []; var held := 0.0      # marks: {of, i, at, node, glow, light, done}; places: key -> where; props: {of, i, kind, node, looks, bell, on, swing}

static func all() -> Dictionary:
	if book.is_empty(): book = JSON.parse_string(FileAccess.get_file_as_string(LIST))
	return book
static func of(map: String) -> Dictionary: return all().get(map, {})
static func mark(k: String) -> String: return "ke:" + k
static func at_(b: Bag, k: String) -> int: return int(b.done.get(mark(k), 0))
static func heard(b: Bag) -> int: return all().keys().filter(func(k): return at_(b, k) == 3).size()

## The body of who tells it: one of the bodies there are, in other clothes; or a small one made of light.
static func body(q: Dictionary, land: int) -> Actor:
	var vil: bool = q.who.begins_with("dan_"); var a := Actor.make(q.who, -1, {"pal": q.pal} if q.get("pal", {}) else {}) if not vil or q.has("pal") else Cast.villager(int(q.who.right(1)), land)
	if q.has("scale"): a.size = q.scale; a.skel.scale = Vector3.ONE * float(q.scale)
	if q.get("ghost", false):
		a.mat.set_shader_parameter("frost", 0.75); a.mat.set_shader_parameter("rim", 1.4); a.mat.set_shader_parameter("rim_col", Vector3(0.75, 0.9, 1.0))
	return a

func begin(w: Node3D, ui: CanvasLayer) -> void:
	world = w; bag = w.story.bag; key = w.key; tale = of(key); world.layer[4].add_child(self); ask.visible = false; ui.add_child(ask)
	ask.add_theme_font_size_override("font_size", 22); ask.add_theme_color_override("font_color", Color("ffe9a8")); ask.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8)); ask.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	if tale and world.folk:
		teller = world.folk[0]; teller.id = "ke"; wonder = Wonder.make(world, tale.wonder, Vector2(teller.position.x, teller.position.z)); add_child(wonder); _script(); if at_(bag, key) > 0 or "no" in OS.get_cmdline_user_args(): wonder.bloom(true)
	for a in OS.get_cmdline_user_args(): if a.begins_with("ke="): for k in all(): bag.done[mark(k)] = int(a.substr(3))      # for pictures: 1 asked, 2 done
	for k in all(): if all()[k].quest.at == key and all()[k].quest.has("prop"): _stand(k)
	for k in all(): if all()[k].quest.at == key and at_(bag, k) == 1: _lay(k)
	world.herd.fell.connect(_fell)
	if world.words() and world.words()[0] == "ke": _check.call_deferred()

# ---------------------------------------------------------------- the talk
func _script() -> void:
	var s := at_(bag, key); var q: Dictionary = tale.quest; teller.at = 0; teller.telling = false; teller.deck = []
	teller.lines = tale.lines + q.ask if s == 0 else q.thanks if s == 2 else []; teller.small = [q.remind] if s < 2 else tale.after

func _told() -> void:      # he has heard all of it
	var s := at_(bag, key); if s in [1, 3]: return
	if s == 0:
		bag.done[mark(key)] = 1; _keep(); wonder.bloom(); Sound.flat("bi-mat"); world.story.hud.shout("Nhiệm vụ ẩn: " + tale.quest.name, 2.6); _goal(key); if tale.quest.at == key: _lay(key)
	else:
		bag.done[mark(key)] = 3; _keep(); var n := heard(bag); Sound.flat("ky-uc"); world.story.hud.shout("Mẩu chuyện ẩn %d / %d\n%s" % [n, all().size(), tale.title], 3.0); _give(n == all().size())
	_script()

func _give(last: bool) -> void:      # what they give him flies out before them
	var a: Adventure = world.story; var got: Array = a._riches(3 if last else 2, 2 if last else 1); var p := teller.global_position
	if last: var red := Items.of_rank(4).filter(func(k): return bag.things.all(func(t): return t.id != k)); if red: got.append(red[a.rng.randi() % red.size()])
	for i in got.size():
		var to := p
		for r: float in [1.5, 1.2, 0.9]:
			var d := Vector2.from_angle(TAU * i / got.size() + 0.4) * r; to = p + Vector3(d.x, 0, d.y)
			if Hero.dry(Vector2(to.x, to.z)) and world.free_at(Vector2(to.x, to.z), 0.15): break
		a.add_child(Loot.drop(got[i], p + Vector3(0, 1.0, 0), to))

func _keep() -> void: world.story.unsaved = 1.0
func _goal(k: String) -> void: if not bag.silent: world.story.hud.tell("%s: %s" % [all()[k].quest.name, all()[k].quest.goal], "vp-cuon_giay")

# ---------------------------------------------------------------- the quest
func _lay(k: String) -> void:      # lays down what is to be done on this map
	var q: Dictionary = all()[k].quest
	if k != key: get_tree().create_timer(2.5).timeout.connect(_goal.bind(k))
	if q.kind == "ha": hunts[k] = 0; return
	var spots: Array = places[k] if k in places else _spots(k, int(q.n), q.get("by", []))
	for i in spots.size():
		var p: Vector2 = spots[i]; var at := Vector3(p.x, Land.floor_at(p.x, p.y), p.y); var g := Spot.new(Color("ffd36a"), 0.55); g.position = at; add_child(g); var t: Thing = null
		if q.item: t = Thing.make(q.item, 1); g.add_child(t); t.position.y = 0.35; var b := t.look.mesh.get_aabb().size; t.scale = Vector3.ONE * clampf(0.5 / maxf(b.x, maxf(b.y, b.z)), 0.3, 2.6)
		var l := OmniLight3D.new(); l.position = Vector3(0, 0.9, 0.2); l.light_color = Color("ffcf7a"); l.omni_range = 3.2; l.light_energy = 0.0; l.shadow_enabled = false; g.add_child(l)
		marks.append({"of": k, "i": i, "at": p, "node": g, "thing": t, "light": l, "k": 0.0, "done": q.kind == "cham" and bag.done.has("%s:%d" % [mark(k), i])})
	turn = 0; still = -1.0

func _stand(k: String) -> void:      # the things he will touch; they are there from the first
	var q: Dictionary = all()[k].quest; places[k] = _spots(k, int(q.n), q.get("by", []), 0.62 if q.prop == "fire" else 0.5); var mt: ShaderMaterial = world.sm("thing", {"mossy": 0.35 if q.prop == "bell" else 0.0, "grounded": 0.7})
	for i in places[k].size():
		var p: Vector2 = places[k][i]; var n := Node3D.new(); n.position = Vector3(p.x, Land.floor_at(p.x, p.y), p.y); n.rotation.y = i * 2.4 if q.prop != "bell" else i * 0.7 - 1.4; n.scale = Vector3.ONE * (1.25 if q.prop == "bell" else 1.0); add_child(n); var looks := []; var bells := []
		for state in 2:
			var one := Node3D.new(); n.add_child(one); looks.append(one); one.visible = state == 0; var made := Things.make(q.prop, state, i)
			for j in made.size(): var b := MeshInstance3D.new(); b.mesh = made[j].mesh(mt); one.add_child(b); if j == 1: b.position = Things.PIVOT; bells.append(b)
		props.append({"of": k, "i": i, "kind": q.prop, "node": n, "looks": looks, "bells": bells, "on": false, "swing": 0.0})

## He stands right on a place he is to touch: E is for that, whoever and whatever else is near.
func on_it() -> bool:
	if held > 0.0: return true      # the same press of the key must not also begin a talk
	var h: Vector2 = world.herd.here() if world else Vector2.INF; return marks.any(func(m): return not m.done and (all()[m.of].quest.kind == "cham" or m.i == turn) and h.distance_to(m.at) < 0.8)
func _is_on(t: Dictionary) -> bool: return at_(bag, t.of) >= 2 or marks.any(func(m): return m.of == t.of and m.i == t.i and m.done)
func _turn_on(t: Dictionary) -> void:
	t.on = not t.on; t.looks[0].visible = not t.on; t.looks[1].visible = t.on; t.swing = 1.0 if t.on else 0.4; if not t.on or t.has("lit"): return
	t.lit = true; var p: Vector3 = t.node.position
	if t.kind == "seed": world.lamp(p + Vector3(0, 0.6, 0.1), Color("9fe88a"), 0.7, 2.2, false)
	if t.kind != "fire": return
	world.lamp(p + Vector3(0, 0.85, 0), Color("ff8a35"), 3.6, 7.5, false)
	for i in 3:
		var f := MeshInstance3D.new(); var m := QuadMesh.new(); m.size = Vector2(0.80, 0.95) * (1.0 - 0.18 * i); f.mesh = m; f.material_override = world.sm("flame", {"seed": i * 3.7 + p.x, "power": 2.0}); f.position = p + Vector3((i - 1) * 0.09, 0.46, 0.05 * i); f.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(f)
	world.puffs(p + Vector3(0, 1.3, 0), 12, 3.2, 0.8, 0.65, Color(0.45, 0.45, 0.45, 0.13)); world.puffs(p + Vector3(0, 0.5, 0), 18, 1.6, 0.042, 1.3, Color(1.0, 0.55, 0.15), true, Vector3(0.2, 0.1, 0.2), 0.3, 0.8, false)

## Where they are: free ground he can walk to, far from each other, from the mouths, from chests and people; by: beside things of these kinds.
func _spots(k: String, n: int, by: Array, wide := 0.0) -> Array:      # wide: so much level ground, for what stands there
	var way: Way = world.herd.way; var far := _far(); var r := RandomNumberGenerator.new(); r.seed = hash(k + "ke"); var out := []; var e := Land.EDGE; var some := []; var plan: Dictionary = world.plan
	var shun: Array = world.hidden.doors.map(func(d): return [d.front, 2.6]) + world.story.laid.map(func(q): return [Vector2(q[1], q[2]), 1.9]) + world.story.secrets.map(func(c): return [Vector2(c.to.x, c.to.z), 2.1]) + world.folk.map(func(f): return [Vector2(f.position.x, f.position.z), 3.1]) + (plan.things.filter(func(q): return q[0] == "campfire").map(func(q): return [Vector2(q[1], q[2]), 6.0]) if wide > 0.55 else []) + world.story.beds.map(func(q): return [q, 1.75])      # not beside what grows wild: E would gather that
	var beside: Array = plan.things.filter(func(q): return q[0] in by).map(func(q): return Vector2(q[1], q[2]))
	for ease in [1.0, 0.75, 0.5]:
		some.clear()
		for i in 1800:
			var p := e.position + Vector2(r.randf(), r.randf()) * e.size; if beside: p = beside[i % beside.size()] + Vector2.from_angle(r.randf() * TAU) * r.randf_range(0.5, 1.9)
			var c := way.cell(p); if way.room(p) < maxf(0.42, wide * ease) or wide > 0.0 and not _level(p, wide, 0.09 / ease) or far[c] == Way.FAR or Land.deck(p.x, p.y) > -9 or Land.depth(p.x, p.y) > 0.02 or not Hero.dry(p) or shun.any(func(q): return p.distance_to(q[0]) < q[1] * ease): continue
			some.append(p)
		out.clear(); var gap := INF
		while some and out.size() < n:      # always the one that is farthest from those there are
			var best := Vector2.INF; var most := -1.0
			for p: Vector2 in some:
				var d := 99.0
				for o: Vector2 in out: d = minf(d, p.distance_to(o))
				if d > most: most = d; best = p
			if out: gap = minf(gap, most)
			if gap < 1.3 * ease: break
			out.append(best)
		if out.size() == n: break
	if by: out.sort_custom(func(a, b): return hash(str(a) + k) < hash(str(b) + k))      # those that light up one after the other are not in a row
	return out

func _level(p: Vector2, wide: float, most: float) -> bool: var y := Land.h(p.x, p.y); return range(8).all(func(i): var q := p + Vector2.from_angle(i * TAU / 8.0) * wide; return absf(Land.h(q.x, q.y) - y) < most)
func _far() -> PackedInt32Array: return world.roads.spread(Vector2(world.plan.start[0], world.plan.start[1]), 0.36)      # where he can get to

func _left(k: String) -> int: return marks.filter(func(m): return m.of == k and not m.done).size()

func touch(m: Dictionary) -> void:
	var q: Dictionary = all()[m.of].quest; var hud: Hud = world.story.hud; held = 0.3; world.hero.pick_up()
	if q.kind != "cham" and m.i != turn: _again("Nhầm nhịp rồi, nghe lại từ đầu"); return
	m.done = true; world.hero.cast(Spells.shine(m.node.position, Color("ffd36a"), 0.7)); if m.thing: m.thing.visible = false
	if q.kind == "cham": bag.done["%s:%d" % [mark(m.of), m.i]] = 1; _keep()
	turn += 1; Sound.at("cap", m.node.position, -6.0); hud.tell("%s %d / %d" % [q.what, int(q.n) - _left(m.of), int(q.n)], "vp-manh_chuong")
	if _left(m.of) > 0: return
	if q.kind == "lang": still = 0.0; was = Vector2.INF; hud.shout("Lặng im", STILL); Sound.hush(STILL)
	else: _won(m.of)

func _again(why: String) -> void:
	turn = 0; still = -1.0; Sound.hush(0.0); world.story.hud.tell(why, "vp-manh_chuong")
	for m in marks: m.done = false
func _fell(b: Beast) -> void:
	for k in hunts.keys():
		if not b.elite: continue
		hunts[k] += 1; if hunts[k] >= int(all()[k].quest.n): hunts.erase(k); _won(k)

func _won(k: String) -> void:
	bag.done[mark(k)] = 2; _keep()
	for i in int(all()[k].quest.n): bag.done.erase("%s:%d" % [mark(k), i])
	Sound.flat("cap"); world.story.hud.shout("Xong: " + all()[k].quest.name, 2.4); world.story.hud.tell("Trở lại gặp %s%s" % [all()[k].name, "" if k == key else Names.of(" ở ") + str(Hidden.all()[k].name)], "vp-cuon_giay"); if k == key: _script()

func _process(dt: float) -> void:
	if world == null: return
	held -= dt
	if teller and teller.lines and teller.at >= teller.lines.size() and at_(bag, key) in [0, 2] and (not teller.telling or not teller.talking): _told()
	var h: Vector2 = world.herd.here(); near = -1; var best := REACH; var free: bool = world.near_one == null and world.partner == null and world.story.near == null and not world.hero.down
	for i in marks.size():
		var m: Dictionary = marks[i]; var line: bool = all()[m.of].quest.kind != "cham"; var on: bool = not m.done and (not line or m.i == turn); m.k = move_toward(m.k, 1.0 if on else 0.35 if m.done and line else 0.18 if line else 0.0, dt * 2.0)
		m.light.light_energy = m.k * 1.5; for g in m.node.glows: g.set_shader_parameter("fade", m.k); g.set_shader_parameter("t", Time.get_ticks_msec() / 1000.0)
		if m.thing: m.thing.rotation.y += dt
		if not m.done and h.distance_to(m.at) < best: best = h.distance_to(m.at); near = i
	for t in props:
		if _is_on(t) != t.on: _turn_on(t)
		t.swing = move_toward(t.swing, 0.0, dt * 0.30); for b in t.bells: b.rotation.z = sin(Time.get_ticks_msec() * 0.0062) * 0.42 * t.swing * t.swing + sin(Time.get_ticks_msec() * 0.0011 + t.i * 2.0) * 0.035
	if not free: near = -1
	elif near >= 0: world.hidden.near = -1; world.hidden.ask.visible = false      # the key E is for this one, not for the way out beside it
	if still >= 0.0:      # the tenth beat: he must not stir
		if still < 1.0: was = h      # time to come to a stop
		if h.distance_to(was) > 0.12 or still > 1.0 and world.hero.strike >= 0 and world.hero.move != "pick": _again("Cai nhúc nhích mất rồi, đếm lại nhé")
		else: still += dt; if still >= STILL: still = -1.0; _won(key)
	ask.visible = near >= 0 and world.hint.visible and world.layer[4].visible
	if ask.visible: var m: Dictionary = marks[near]; ask.text = "E · " + all()[m.of].quest.act; ask.position = world.cam.unproject_position(m.node.position + Vector3(0, 1.3, 0)) - Vector2(ask.size.x / 2, ask.size.y)

func _unhandled_input(e: InputEvent) -> void:
	if near >= 0 and e is InputEventKey and e.pressed and not e.echo and e.keycode in [KEY_E, KEY_ENTER]: get_viewport().set_input_as_handled(); touch(marks[near])

# ---------------------------------------------------------------- a test, headless (tuyen/thu-map-an.py): ke map.json. He hears the tale and does what is asked, with the key a player presses
func _press() -> void: var e := InputEventKey.new(); e.keycode = KEY_E; e.physical_keycode = KEY_E; e.pressed = true; Input.parse_input_event(e); await _wait(0.12); var u := e.duplicate(); u.pressed = false; Input.parse_input_event(u); await _wait(0.12)
func _wait(s: float) -> void: await get_tree().create_timer(s).timeout
func _to(p: Vector2, wide: float) -> bool:      # sets him on ground he can walk to, near p
	var way: Way = world.roads; var far := _far()
	for r: float in [wide, wide * 0.7, wide * 1.3]: for i in 24:
		var q := p + Vector2.from_angle(i * TAU / 24.0) * r; if far[way.cell(q)] != Way.FAR and way.room(q) > 0.36 and Hero.dry(q): world.hero.place(Vector3(q.x, 0, q.y)); await _wait(0.3); return true
	return false

func _hear(bad: Array, want: int) -> void:
	if not await _to(Vector2(teller.position.x, teller.position.z), 1.1): bad.append("nobody gets to " + teller.who); return
	var s := at_(bag, key); var n := 0
	while at_(bag, key) == s and n < 30:
		if world.box.typing(): world.box.finish()      # a press while the letters still come only shows the whole line
		await _press(); n += 1
	if at_(bag, key) != s + 1 or n != want + 1: bad.append("%d lines and one more press, but %d presses were needed and he is at %d" % [want, n, at_(bag, key)])
	if not teller.talking or teller.said not in teller.small: bad.append("no small talk after the tale")
	var way_out: Array = world.plan.start if Vector2(world.plan.start[0], world.plan.start[1]).distance_to(Vector2(teller.position.x, teller.position.z)) > 5.0 else world.plan.exit; world.hero.place(Vector3(way_out[0], 0, way_out[1])); await _wait(0.6); if world.partner: bad.append("the talk does not end when he goes away")

func _do(k: String, bad: Array) -> void:
	var q: Dictionary = all()[k].quest
	if q.kind == "ha":
		var chiefs: Array = world.herd.all.filter(func(b): return b.elite); if chiefs.size() < int(q.n): bad.append("%d elites, %d asked for" % [chiefs.size(), int(q.n)]); return
		for b in chiefs.slice(0, int(q.n)): world.herd.fell.emit(b)
	else:
		var mine := marks.filter(func(m): return m.of == k); if mine.size() != int(q.n): bad.append("%s: %d places of %d found room" % [k, mine.size(), int(q.n)]); return
		if q.kind != "cham":      # one that is not lit: from the beginning
			await _to(mine[0].at, 0.5); await _press(); await _to(mine[2].at, 0.5); if near >= 0: await _press(); if turn != 0: bad.append("a wrong one did not begin it again")
			await _wait(1.0); turn = 0; for m in mine: m.done = false
		for go in 2 if q.kind == "lang" else 1:
			for m in mine:
				if not await _to(m.at, 0.5) or near < 0 or marks[near] != m: bad.append("%s: place %d at %s cannot be touched: %s" % [k, m.i, m.at, [near, world.herd.here(), world.near_one, world.story.near, world.hidden.near, marks.map(func(x): return x.at), "talking" if world.partner else "", turn]]); return
				await _press(); if not m.done: bad.append("%s: E at place %d did nothing" % [k, m.i]); return
			if q.kind == "lang" and go == 0: await _wait(1.6); await _to(mine[0].at, 0.5); await _wait(0.2); if turn != 0 or at_(bag, k) != 1: bad.append("he stirred and it did not begin again")
		if q.kind == "lang": await _wait(STILL + 0.4)
	await _wait(0.2); if at_(bag, k) != 2: bad.append("%s is done, but it stands at %d" % [k, at_(bag, k)])

func _check() -> void:
	Spells.peace = true; world.creatures(-1, true); await _wait(0.6); var bad := []; var here := all().keys().filter(func(k): return all()[k].quest.at == key and k != key)
	for k in here: bag.done[mark(k)] = 1; _lay(k); await _do(k, bad)
	if tale:
		var q: Dictionary = tale.quest
		if teller == null: bad.append("nobody is here to tell it")
		else:
			await _hear(bad, tale.lines.size() + q.ask.size()); if not wonder.open: bad.append("the wonder did not open")
			if q.at == key: await _do(key, bad)
			else: bag.done[mark(key)] = 2; _script()
			var lay := get_tree().get_nodes_in_group("loot").size(); await _hear(bad, q.thanks.size()); var gifts := get_tree().get_nodes_in_group("loot").size() - lay; if gifts < 5: bad.append("%d gifts" % gifts)
	elif here.is_empty(): bad.append("no tale has to do with this map")
	if "cho" in OS.get_cmdline_user_args(): print("CHO ", props.map(func(t): return [t.kind, snappedf(t.node.position.x, 0.1), snappedf(t.node.position.z, 0.1)]))
	print("KE %s: %s, %d places, %d points of light" % ["OK" if bad.is_empty() else "BAD %s" % [bad], tale.title if tale else str(here), marks.size(), wonder.n if wonder else 0]); get_tree().quit(int(not bad.is_empty()))
