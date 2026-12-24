class_name Errand
extends Node3D
## The side quests: maps/nhiem-vu/cNN.json, sixty-two over the ten chapters (COT-TRUYEN-PHU.md). Whoever asks stands on his map by rule, or is one of the people of a town (who: his code there).
## Steps: cham (n places to touch), ha (fell n of a kind), nhat (they drop what is looked for), dua (bring him n of a thing), gap (find somebody and hear him), giu (hold a place until n of them have fallen).
## How far he is stays in Bag.done: "nv:ID" 0 not begun, 1 ... the step he is at, one more than there are steps: go back, DONE: thanked. "nv:ID:c" how many of this step, "nv:ID:b" which places are touched (bits).

const DONE := 99; const REACH := 1.5; const HOLD := 3.0; const GOLD := Color("ffd36a"); const READY := Color("8fe07a")
static var book := {}
static func all() -> Dictionary:
	if book.is_empty(): for n in 10: book.merge(JSON.parse_string(FileAccess.get_file_as_string("res://maps/nhiem-vu/c%02d.json" % (n + 1))))
	return book
static func at_(b: Bag, id: String) -> int: return int(b.done.get("nv:" + id, 0))
static func can(b: Bag, id: String) -> bool: var after: String = all()[id].get("after", ""); return at_(b, id) == 0 and (after == "" or at_(b, after) == DONE)
static func runs(b: Bag, id: String) -> bool: var a := at_(b, id); return a > 0 and a != DONE
static func ended(b: Bag, id: String) -> bool: return runs(b, id) and at_(b, id) > all()[id].steps.size()
static func step(b: Bag, id: String) -> Dictionary: return all()[id].steps[at_(b, id) - 1] if runs(b, id) and not ended(b, id) else {}
static func town(map: String) -> bool: return map.begins_with("tran-") or map.begins_with("thanh-")
static func voice(npc: String) -> String: return "nv-" + npc.md5_text().left(8)      # one voice for one person, in however many quests he comes; tuyen/giong.py has the same
static func asker(id: String) -> String: var q: Dictionary = all()[id]; return MenuTalk.person(q.map, q.who).get("name", "") if town(q.map) else q.npc
static var names := {}
static func map_name(key: String) -> String:
	if names.is_empty():
		for l in JSON.parse_string(FileAccess.get_file_as_string("res://maps/danh-sach.json")): for m in l.maps: names[m.key] = m.name
		for k in Land.ENDS: names[k] = Land.ENDS[k][0]
	return names.get(key, key)

var world: Node3D; var story: Adventure; var bag: Bag:
	get: return story.bag
var key := ""; var marks := []; var near := -1; var held := 0.0; var folk := {}; var guard := {}; var miss := {}; var stocked := false; var far: PackedInt32Array; var used := []      # marks: {of, i, at, node, light, k, done}; folk: who stands here only for a quest -> [Folk, its sign]
var ask := Label.new(); var track := PanelContainer.new(); var lines := VBoxContainer.new(); var leaf: Control; var ui: BagUi

func begin(w: Node3D) -> void:
	world = w; story = w.story; key = OS.get_environment("NV_NHU") if OS.get_environment("NV_NHU") else str(w.key); ui = story.pack; world.layer[4].add_child(self); var c := CanvasLayer.new(); c.layer = 2; add_child(c); c.add_child(ask); ask.visible = false
	ask.add_theme_font_size_override("font_size", 22); ask.add_theme_color_override("font_color", Color("ffe9a8")); ask.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8))
	track.add_theme_stylebox_override("panel", ui._box(Color(0.05, 0.055, 0.065, 0.62), Color(0, 0, 0, 0), 0, 12)); track.position = Vector2(22, 20); track.mouse_filter = Control.MOUSE_FILTER_IGNORE; lines.add_theme_constant_override("separation", 1); track.add_child(lines); c.add_child(track)
	if world.words().is_empty() or world.words()[0] in ["play", "quest", "hud", "nv"]: people(); refresh(); _greet()
	world.herd.fell.connect(_fell); bag.changed.connect(refresh)
	if world.words() and world.words()[0] == "nv": _check.call_deferred()

func _greet() -> void:      # coming to a map: what is to be done here
	for id in all():
		if bag.silent or not runs(bag, id): continue
		var s := step(bag, id); if s.get("map", "") == key or ended(bag, id) and all()[id].map == key: story.hud.tell("%s: %s" % [all()[id].name, told(id)], "vp-cuon_giay")

# ---------------------------------------------------------------- who asks, who is to be met, what is to be touched
func people() -> void:
	for id in all():
		var q: Dictionary = all()[id]; var s := step(bag, id)
		if q.map == key and not town(key) and (can(bag, id) or at_(bag, id) > 0): _stand("cho:" + id, {"name": q.npc, "title": "Nhiệm vụ phụ", "body": q.who, "like": q.who, "pal": q.get("pal", {}), "sex": q.get("sex", ""), "age": q.get("age", 40), "voice": voice(q.npc), "quest": id})
		if s.get("kind", "") == "gap" and s.map == key: _stand("gap:" + id, {"name": s.npc, "title": "Người cần gặp", "body": s.who, "like": s.who, "pal": s.get("pal", {}), "sex": s.get("sex", ""), "age": s.get("age", 40), "voice": voice(s.npc), "quest": id, "met": true})
	world.herd.settle()      # whoever has just come to stand here is safe at once
	for id in all(): var s := step(bag, id); if s.get("map", "") == key and s.kind in ["cham", "giu"]: _lay(id, s)

func _stand(name_: String, p: Dictionary) -> void:
	if folk.has(name_): return
	p.id = name_; if not ResourceLoader.exists("res://nhan-vat/%s.res" % p.like): p.body = "dan_1" if p.sex == "nam" else "dan_0"; p.like = p.body
	var at := _place(name_, 1, true); if at.is_empty(): push_warning("no room for " + name_); return
	var to := Vector2(world.plan.start[0], world.plan.start[1]) - (at[0] as Vector2); var f: Folk = world.add_folk(p, at[0], atan2(to.x, to.y)); used.append(at[0])
	var l := Label3D.new(); l.font_size = 120; l.pixel_size = 0.0042; l.outline_size = 26; l.outline_modulate = Color(0.12, 0.07, 0.02, 0.95); l.billboard = BaseMaterial3D.BILLBOARD_ENABLED; l.no_depth_test = false; l.position.y = 2.5; f.add_child(l); folk[name_] = [f, l]
	for b in world.herd.all: if b.at.distance_to(at[0]) < 1.4: b.at += (b.at - at[0]).normalized() * 0.6

func _lay(id: String, s: Dictionary) -> void:
	if marks.any(func(m): return m.of == id and not m.done): return
	var bits := int(bag.done.get("nv:%s:b" % id, 0)); var n: int = int(s.n) if s.kind == "cham" else 1; var spots := _place("%s:%d" % [id, at_(bag, id)], n, false, 0.0 if s.kind == "cham" else HOLD)
	for i in spots.size():
		var p: Vector2 = spots[i]; used.append(p); var g := Legend.Spot.new(GOLD if s.kind == "cham" else Color("ff8a5a"), 0.55 if s.kind == "cham" else 1.1); g.position = Vector3(p.x, Land.floor_at(p.x, p.y), p.y); add_child(g)
		var l := OmniLight3D.new(); l.position = Vector3(0, 0.9, 0.2); l.light_color = Color("ffcf7a"); l.omni_range = 3.2; l.light_energy = 0.0; l.shadow_enabled = false; g.add_child(l)
		marks.append({"of": id, "i": i, "at": p, "node": g, "light": l, "k": 0.0, "done": s.kind == "cham" and bits >> i & 1 == 1})

## Free ground he can walk to, by rule: the same on every visit. people: near where others live or where he comes in, beside the way; else spread over the whole map.
func _place(seed_: String, n: int, people_ := false, off := 0.0) -> Array:      # off: so far outside the places where people are safe (Herd.refuge); where creatures are to come
	var way: Way = world.roads; var plan: Dictionary = world.plan; var start := Vector2(plan.start[0], plan.start[1]); var goal := Vector2(plan.exit[0], plan.exit[1]); if far.is_empty(): far = way.spread(start, 0.36)
	var r := RandomNumberGenerator.new(); r.seed = hash("nv" + seed_); var e := Land.EDGE; var flat := func(f: Node3D) -> Vector2: return Vector2(f.position.x, f.position.z)
	var homes: Array = world.folk.filter(func(f): return not f.person.has("quest")).map(flat); var hubs := homes + [start]
	var shun: Array = world.hidden.doors.map(func(d): return [d.front, 2.6]) + story.laid.map(func(q): return [Vector2(q[1], q[2]), 1.9]) + story.secrets.map(func(c): return [Vector2(c.to.x, c.to.z), 2.1]) + homes.map(func(p): return [p, 3.0]) + used.map(func(p): return [p, 3.0]) + story.trade.bells.map(func(b): return [b.wake, 2.6]) + world.legend.marks.map(func(m): return [m.at, 2.2]) + [[start, 3.0], [goal, 3.0]] + story.beds.map(func(p): return [p, 2.4 if people_ else 0.9]) + story.foes.map(func(f): return [f.home, 5.0])
	for ease in [1.0, 0.75, 0.5]:
		var some := []
		for i in 1800:
			var p := e.position + Vector2(r.randf(), r.randf()) * e.size; if people_ and i < 1200: p = hubs[i % hubs.size()] + Vector2.from_angle(r.randf() * TAU) * r.randf_range(3.0, 8.0)
			var c := way.cell(p); if not e.has_point(p) or way.room(p) < (0.75 * ease if people_ else 0.42) or far[c] == Way.FAR or Land.deck(p.x, p.y) > -9 or Land.depth(p.x, p.y) > 0.02 or not Hero.dry(p) or shun.any(func(q): return p.distance_to(q[0]) < q[1] * ease): continue
			if off > 0 and world.herd.safe(p, off): continue
			if people_ and world.off(p) < 0.9: continue      # beside the way, not on it
			some.append(p); if people_ and some.size() > 60: break
		if people_ and some: some.sort_custom(func(a, b): return world.off(a) < world.off(b)); return [some[0]]
		var out := []
		while some and out.size() < n:      # always the one that is farthest from those there are
			var best := Vector2.INF; var most := -1.0
			for p: Vector2 in some:
				var d := 99.0; for o: Vector2 in out: d = minf(d, p.distance_to(o))
				if d > most: most = d; best = p
			if most < 1.3 * ease: break
			out.append(best)
		if out.size() == n: return out
	return []

# ---------------------------------------------------------------- the talk (scripts/menu_talk.gd)
func speak(id: String, back: Callable) -> void:
	var q: Dictionary = all()[id]; var m: MenuTalk = world.menu
	if m.who.person.get("met", false):
		var s := step(bag, id); if s.get("kind", "") == "gap": m.say(s.lines, func(): _next(id); back.call())
		else: m.say([_last(id, m.who.person.name)], back)
		return
	if can(bag, id): m.say(q.ask, func(): m.ask(q.goal + ".", [["Nhận việc", func(): take(id); back.call(), GOLD], ["Để lúc khác", back]]))
	elif ended(bag, id): m.say(q.thanks, func(): _thank(id); back.call())
	elif at_(bag, id) == DONE: m.say([q.thanks[-1]], back)
	else:
		var s := step(bag, id)
		if s.kind == "dua" and bag.count(s.thing) >= int(s.n): m.ask(q.remind, [["Trao %d %s" % [int(s.n), s.what], func(): _give(id, back), GOLD], ["Để lúc khác", back]])
		else: m.say([q.remind], back)
func _last(id: String, npc: String) -> String:
	for s in all()[id].steps: if s.get("npc", "") == npc: return s.lines[-1]
	return "..."
func _give(id: String, back: Callable) -> void:
	var s := step(bag, id); if not bag.take(s.thing, int(s.n)): back.call(); return
	Sound.flat("nhat"); _next(id)
	if ended(bag, id): speak(id, back)
	else: back.call()

func offers(code: String, back: Callable) -> Array:      # what this person of the town has to ask
	var out := []
	for id in all():
		var q: Dictionary = all()[id]; if q.map != key or q.who != code or not (can(bag, id) or runs(bag, id)): continue
		out.append([("Trả nhiệm vụ: " if ended(bag, id) else "Nhiệm vụ: ") + q.name, speak.bind(id, back), READY if ended(bag, id) or _brings(id) else GOLD])
	return out
func _brings(id: String) -> bool: var s := step(bag, id); return s.get("kind", "") == "dua" and bag.count(s.thing) >= int(s.n)

func take(id: String) -> void:
	bag.done["nv:" + id] = 1; _keep(); Sound.flat("bi-mat"); story.hud.shout("Nhiệm vụ phụ: " + all()[id].name, 2.2); people(); refresh()
func _next(id: String) -> void:
	bag.done["nv:" + id] = at_(bag, id) + 1; for k in [":c", ":b"]: bag.done.erase("nv:" + id + k)
	_keep(); Sound.flat("cap"); people(); refresh(); if not bag.silent: story.hud.tell("%s: %s" % [all()[id].name, told(id)], "vp-cuon_giay")
func _thank(id: String) -> void:
	var q: Dictionary = all()[id]; bag.done["nv:" + id] = DONE; bag.goods["vp-dong_vang"] = bag.count("vp-dong_vang") + int(q.gold); _keep(); Sound.flat("ky-uc"); story.hud.shout("Hoàn thành: " + q.name, 2.4); story.hud.tell("%d đồng vàng, %d kinh nghiệm" % [int(q.gold), int(q.xp)], "vp-dong_vang")
	for g in q.get("give", []): story._have(g)
	story._xp(int(q.xp)); bag.changed.emit(); people(); refresh()
func _keep() -> void: story.unsaved = 0.5

# ---------------------------------------------------------------- what he does
func count(id: String) -> int: return int(bag.done.get("nv:%s:c" % id, 0))
func _add(id: String, n := 1) -> void:
	var s := step(bag, id); bag.done["nv:%s:c" % id] = count(id) + n; _keep(); story.hud.tell("%s %d / %d" % [s.what, mini(count(id), int(s.n)), int(s.n)], s.get("thing", "vp-cuon_giay"))
	if count(id) >= int(s.n): _next(id)
	else: refresh()

func touch(m: Dictionary) -> void:
	var s := step(bag, m.of); held = 0.35; m.done = true; story.hero.pick_up()
	if s.kind == "giu": guard = {"of": m.of, "mark": m, "alive": [], "come": 0, "wait": 1.2}; world.aside(s.say[0]); story.hud.shout("Giữ vững nơi này", 1.6); Sound.at("cai-chuong", m.node.position, -4.0); return
	story.hero.cast(Spells.shine(m.node.position, GOLD, 0.7)); Sound.at("cap", m.node.position, -6.0); bag.done["nv:%s:b" % m.of] = int(bag.done.get("nv:%s:b" % m.of, 0)) | 1 << int(m.i)
	if s.get("say"): world.aside(s.say[mini(count(m.of), s.say.size() - 1)])
	_add(m.of)

func got(id: String) -> void: if step(bag, id).get("kind", "") == "nhat": Sound.flat("nhat"); _add(id)      # he has picked up what one of them dropped

func _fell(b: Beast) -> void:
	for id in all():
		var s := step(bag, id); if s.is_empty(): continue
		if s.kind == "ha" and s.foe == b.kind and s.get("map", key) == key: _add(id)
		elif s.kind == "nhat" and s.foe == b.kind:
			var lying := get_tree().get_nodes_in_group("loot").filter(func(l): return not l.taken and l.get_meta("nv", "") == id).size(); if count(id) + lying >= int(s.n): continue
			miss[id] = int(miss.get(id, 0)) + 1; if miss[id] < 3 and story.rng.randf() > 0.55: continue
			miss[id] = 0; var l := Loot.drop(s.thing, b.global_position + Vector3(0, 0.6, 0), b.global_position + Vector3(0.4, 0, 0.3)); l.set_meta("nv", id); story.add_child(l)
	if guard and b in guard.alive:
		guard.alive.erase(b); _add_guard()
func _add_guard() -> void:
	var id: String = guard.of; var left := int(step(bag, id).n) - count(id) - 1; if left <= 0: guard = {}
	_add(id)

func _watch(dt: float) -> void:      # they come, four at a time, until enough have fallen; if he falls it begins again
	var id: String = guard.of; var s := step(bag, id); var g: Dictionary = guard
	if s.get("kind", "") != "giu": guard = {}; return
	if story.hero.down or world.herd.here().distance_to(g.mark.at) > 22.0:
		for b in g.alive: world.herd.all.erase(b); b.queue_free()
		g.mark.done = false; bag.done.erase("nv:%s:c" % id); guard = {}; refresh(); story.hud.tell("Nơi này chưa giữ được. Thử lại lần nữa.", "vp-cuon_giay"); return
	g.wait -= dt; if g.wait > 0 or g.alive.size() >= 4 or g.come >= int(s.n): return
	g.wait = 0.7; var fam: Array = Herd.families(int(world.plan.get("land", 1)), int(world.plan.get("stage", 1)), 5)[g.come % 4]; var kind: String = s.get("foe", fam[0]); var way: Way = world.roads
	for k in 60:
		var p: Vector2 = g.mark.at + Vector2.from_angle(story.rng.randf() * TAU) * story.rng.randf_range(6.0, 9.5)
		if k < 40 and p.distance_to(world.herd.here()) < 4.0 or not Land.EDGE.has_point(p) or way.room(p) < 0.8 or far[way.cell(p)] == Way.FAR or world.herd.safe(p, 0.8) or not world.free_at(p, 0.7): continue
		var b := _bring(kind, fam[1][0], p); b.home = g.mark.at; b.mood = "hunt"; g.alive.append(b); g.come += 1; story.hero.cast(Spells.shine(b.global_position, Color("ff8a5a"), 0.5)); return
	g.wait = 0.3
func _bring(kind: String, clan: int, p: Vector2) -> Beast: var b: Beast = world.herd.add(kind, clan, p); world.herd._school(b); world._glide(b); return b

func _stock() -> void:      # he is sent here for creatures that are too few on this map: some more of them live here now
	stocked = true
	for id in all():
		var s := step(bag, id); if s.get("kind", "") != "ha" or s.get("map", "") != key: continue
		var lack: int = int(s.n) - count(id) - world.herd.all.filter(func(b): return b.kind == s.foe).size(); var fam: Array = Herd.families(int(world.plan.get("land", 1)), int(world.plan.get("stage", 1)), 1)[0]
		for i in lack: for p in _place("ha:%s:%d" % [id, i], 1, false, 1.0): _bring(s.foe, fam[1][0], p)

func on_it() -> bool:
	if held > 0: return true
	var h: Vector2 = world.herd.here() if world else Vector2.INF; return marks.any(func(m): return not m.done and h.distance_to(m.at) < 0.8)

func _process(dt: float) -> void:
	if world == null: return
	held = maxf(0.0, held - dt); var h: Vector2 = world.herd.here(); near = -1; var best := REACH; var t := Time.get_ticks_msec() / 1000.0
	if not stocked and world.herd.made > 0: _stock()
	if guard: _watch(dt)
	for i in marks.size():
		var m: Dictionary = marks[i]; m.k = move_toward(m.k, 0.0 if m.done and (guard.is_empty() or guard.mark != m) else 1.0, dt * 2.0); m.light.light_energy = m.k * 1.5
		for g in m.node.glows: g.set_shader_parameter("fade", m.k); g.set_shader_parameter("t", t)
		if not m.done and h.distance_to(m.at) < best: best = h.distance_to(m.at); near = i
	if world.near_one or world.partner or story.near or story.hero.down or story.hero.busy or world.legend.near >= 0: near = -1
	elif near >= 0: world.hidden.near = -1; world.hidden.ask.visible = false
	ask.visible = near >= 0 and world.hint.visible and world.layer[4].visible; track.visible = lines.get_child_count() > 0 and not Speech.on and world.hint.visible and not story.hud.hide_
	if ask.visible: var m: Dictionary = marks[near]; var s := step(bag, m.of); ask.text = "E · " + str(s.get("act", "Đứng lại canh giữ")); ask.position = world.cam.unproject_position(m.node.position + Vector3(0, 1.3, 0)) - Vector2(ask.size.x / 2, ask.size.y)
	for k in folk: var f: Array = folk[k]; if is_instance_valid(f[0]): f[1].position.y = 2.5 + 0.06 * sin(t * 2.4); f[1].visible = f[1].text != "" and world.partner != f[0] and world.near_one != f[0]

func _unhandled_input(e: InputEvent) -> void:
	if not (e is InputEventKey and e.pressed and not e.echo): return
	if near >= 0 and e.keycode in [KEY_E, KEY_ENTER]: get_viewport().set_input_as_handled(); touch(marks[near])
	elif e.keycode == KEY_N: journal()

# ---------------------------------------------------------------- what he sees of it
func told(id: String) -> String:      # what is to be done now, in a few words
	var s := step(bag, id); var q: Dictionary = all()[id]; if ended(bag, id): return "Trở lại gặp %s%s" % [asker(id), _where(q.map)]
	if s.is_empty(): return q.goal
	var n := "%d / %d" % [mini(count(id), int(s.get("n", 1))), int(s.get("n", 1))]
	match s.kind:
		"cham": return "%s %s%s" % [s.what, n, _where(s.map)]
		"ha": return "Hạ %s %s%s" % [s.what, n, _where(s.map) if s.has("map") else ""]
		"nhat": return "Tìm %s %s, %s đánh rơi%s" % [s.what, n, String(Cast.KINDS[s.foe][0]).to_lower(), _where(haunt(s.foe, q.map))]
		"dua": return "Mang %d %s cho %s%s (có %d)" % [int(s.n), s.what, asker(id), _where(q.map), bag.count(s.thing)]
		"gap": return "Gặp %s%s" % [s.npc, _where(s.map)]
	return "%s %s%s" % [s.what, n, _where(s.map)]
## Where creatures of this kind live: here, when some stand here; else the map nearest to who asked, first in his chapter, then in the ones beside it.
func haunt(foe: String, map: String) -> String:
	if world and world.herd and world.herd.all.any(func(b): return b.kind == foe): return key
	var at: String = Land.ENDS[map][3] if Land.ENDS.has(map) and Land.ENDS[map][3] else map; var land := int(at.substr(1, 2)); var stage := int(at.substr(5)) if "-m" in at else 1; var best := map; var least := 999
	for c in range(1, 11): for m in range(1, 11):
		var d := absi(c - land) * 20 + absi(m - stage) + (5 if c < land else 0)
		if d < least and Herd.families(c, m, 4).any(func(f): return f[0] == foe): least = d; best = "c%02d-m%02d" % [c, m]
	return best
func _where(map: String) -> String: return " (ở đây)" if map == key else " · " + map_name(map)

func refresh() -> void:
	if world == null: return
	for k in folk:
		var f: Array = folk[k]; if not is_instance_valid(f[0]): continue
		var id: String = f[0].person.quest; var met: bool = f[0].person.get("met", false); var s := step(bag, id); var t := ""
		if met: t = "?" if s.get("kind", "") == "gap" and s.npc == f[0].person.name else ""
		else: t = "!" if can(bag, id) else "?" if ended(bag, id) or _brings(id) else ""
		f[1].text = t; f[1].modulate = GOLD if t == "!" else READY
	ui._clear(lines); var l := all().keys().filter(func(id): return runs(bag, id)); l.sort_custom(func(a, b): return int(_here(a)) > int(_here(b)))
	for id in l.slice(0, 4):
		var on := _here(id); lines.add_child(ui._label(all()[id].name, 17, GOLD if on else Color("c9b482"))); lines.add_child(ui._label(told(id), 15, Color("f0e6d2") if on else Color(1, 1, 1, 0.55), 320 if told(id).length() > 42 else 0))
	if l.size() > 4: lines.add_child(ui._label("còn %d việc nữa, nhấn N để xem" % (l.size() - 4), 14, Color(1, 1, 1, 0.5)))
	track.reset_size(); track.visible = l.size() > 0
func _here(id: String) -> bool: var s := step(bag, id); return s.get("map", all()[id].map if ended(bag, id) or s.get("kind", "") == "dua" else "") == key

func signs() -> Array:      # for the map (scripts/chart.gd): [where, sign, colour, name]
	var out := []
	for k in folk: var f: Array = folk[k]; if is_instance_valid(f[0]) and f[1].text: out.append([Vector2(f[0].position.x, f[0].position.z), f[1].text, Color("c89020") if f[1].text == "!" else Color("3f8a34"), all()[f[0].person.quest].name])
	for f in world.folk:
		if not f.person.has("code"): continue
		for id in all(): if all()[id].map == key and all()[id].who == f.person.code and (can(bag, id) or ended(bag, id) or _brings(id)): out.append([Vector2(f.position.x, f.position.z), "!" if can(bag, id) else "?", Color("c89020") if can(bag, id) else Color("3f8a34"), all()[id].name])
	for m in marks: if not m.done: out.append([m.at, "•", Color("d8a020"), ""])
	return out

func journal() -> void:      # N: all he has taken on, and what came of it
	if leaf: leaf.queue_free(); leaf = null; story.hero.busy = false; return
	if story.hero.down or story.hero.busy: return
	story.hero.busy = true; leaf = Panel.new(); var c := CanvasLayer.new(); c.layer = 4; leaf.set_anchors_preset(Control.PRESET_CENTER); leaf.offset_left = -520; leaf.offset_right = 520; leaf.offset_top = -340; leaf.offset_bottom = 340; leaf.add_theme_stylebox_override("panel", Frame.of("bang", 32.0)); track.get_parent().add_child(leaf); c.free(); Sound.flat("nut")
	var mine := all().keys().filter(func(id): return at_(bag, id) > 0); var ready_ := mine.filter(func(id): return at_(bag, id) == DONE).size(); mine.sort_custom(func(a, b): return int(at_(bag, a) == DONE) < int(at_(bag, b) == DONE))
	var t: Label = Frame.title(ui._label("Sổ nhiệm vụ phụ   ·   xong %d / %d" % [ready_, all().size()]), 25); t.position = Vector2(36, 22); leaf.add_child(t); var x: Button = ui._button("Đóng  (N)", journal); x.position = Vector2(890, 20); leaf.add_child(x)
	var sc := ScrollContainer.new(); sc.position = Vector2(36, 78); sc.size = Vector2(968, 574); sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; leaf.add_child(sc); var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 4); sc.add_child(v)
	if mine.is_empty(): v.add_child(ui._label("Chưa nhận việc nào. Ai có dấu ! vàng trên đầu là đang cần người giúp.", 19, Color(1, 1, 1, 0.65), 940))
	for id in mine:
		var q: Dictionary = all()[id]; var over := at_(bag, id) == DONE; v.add_child(ui._label(("✓ " if over else "") + q.name, 20, Color("8fa08a") if over else GOLD)); v.add_child(ui._label("%s, %s. %s" % [asker(id), map_name(q.map), "Đã xong." if over else q.goal + "."], 16, Color(1, 1, 1, 0.6), 940))
		if not over: v.add_child(ui._label("Bây giờ: " + told(id), 17, Color("f0e6d2"), 940))
		v.add_child(Frame.rule(940))

# ---------------------------------------------------------------- a test, headless: nv ID maps/X.json. Everything of that quest that belongs to this map, with the keys a player presses
func _press(k := KEY_E) -> void: var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = true; Input.parse_input_event(e); await _wait(0.12); var u := e.duplicate(); u.pressed = false; Input.parse_input_event(u); await _wait(0.12)
func _wait(s: float) -> void: await get_tree().create_timer(s).timeout
func _to(p: Vector2, wide: float) -> bool:
	var way: Way = world.roads; if far.is_empty(): far = way.spread(Vector2(world.plan.start[0], world.plan.start[1]), 0.36)
	for r: float in [wide, wide * 0.6, wide * 1.4]: for i in 24:
		var q := p + Vector2.from_angle(i * TAU / 24.0) * r; if far[way.cell(q)] != Way.FAR and way.room(q) > 0.36 and Hero.dry(q): world.hero.place(Vector3(q.x, 0, q.y)); await _wait(0.45); return true
	return false
func _talk(f: Folk, bad: Array, id: String) -> void:      # opens the talk, chooses what has to do with the quest, and goes through to the end
	if not await _to(Vector2(f.position.x, f.position.z), 1.2): bad.append("nobody gets to " + f.who); return
	var m: MenuTalk = world.menu; await _press(); if not m.visible: bad.append("%s: E does not open the talk (%s)" % [f.who, [world.near_one, story.near, on_it()]]); return
	if f.person.has("code"):
		var i := m.choices.map(func(c): return all()[id].name in c[0]).find(true); if i < 0: bad.append("%s does not speak of %s: %s" % [f.who, id, m.choices.map(func(c): return c[0])]); m.close(); return
		if i < 9: await _press(KEY_1 + i)
		else: m.choose(i)
	for k in 30:
		if not m.visible or m.choices.any(func(c): return c[0] == "Tạm biệt"): break
		if m.choices.size() > 1: await _press(KEY_1)
		else: await _press()
	if m.visible: await _press(KEY_ESCAPE)
	if m.visible or story.hero.busy: bad.append("the talk with %s does not end" % f.who); m.close()
	await _wait(0.4)
func _giver(id: String) -> Folk:
	if town(key): var l: Array = world.folk.filter(func(f): return f.person.get("code", "") == all()[id].who); return l[0] if l else null
	return folk["cho:" + id][0] if folk.has("cho:" + id) else null

func _check() -> void:
	bag.silent = true; await _wait(0.5); var bad := []; var ids := all().keys().filter(func(k): return all()[k].map == key or all()[k].steps.any(func(s): return s.get("map", "") == key)); var w: Array = world.words(); if w.size() > 1: ids = ids.filter(func(k): return k == w[1])
	Spells.peace = true; world.creatures(-1, true); await _wait(0.6)
	for id in ids:
		var q: Dictionary = all()[id]; if q.get("after"): bag.done["nv:" + q.after] = DONE
		if q.map == key:
			people(); refresh(); var g := _giver(id); if g == null: bad.append(id + ": nobody asks"); continue
			await _talk(g, bad, id); if at_(bag, id) != 1: bad.append("%s: not taken, it stands at %d" % [id, at_(bag, id)]); bag.done["nv:" + id] = 1
		else: bag.done["nv:" + id] = 1
		for i in q.steps.size():
			var s: Dictionary = q.steps[i]; if at_(bag, id) != i + 1: bad.append("%s: step %d expected, it is %d" % [id, i + 1, at_(bag, id)]); break
			people(); refresh(); if told(id) == "" or "null" in told(id): bad.append(id + " says nothing of what to do")
			if s.get("map", key) != key or s.kind == "dua" and q.map != key: _next(id); continue
			match s.kind:
				"cham", "giu":
					var mine := marks.filter(func(m): return m.of == id and not m.done); if mine.size() != (int(s.n) if s.kind == "cham" else 1): bad.append("%s: %d places" % [id, mine.size()]); _next(id); continue
					for m in mine:
						if not await _to(m.at, 0.5) or near < 0 or marks[near] != m: bad.append("%s: place %d cannot be touched %s" % [id, m.i, [near, world.near_one, story.near, world.legend.near]]); touch(m); continue
						await _press(); if not m.done: bad.append("%s: E at place %d did nothing" % [id, m.i])
					if s.kind == "giu":
						if world.herd.safe(mine[0].at, HOLD - 0.01): bad.append("%s: the place to hold lies where people are safe" % id)
						for k in 200:
							if at_(bag, id) != i + 1: break
							for b in guard.get("alive", []): if world.herd.safe(b.at, b.r): bad.append("%s: a creature comes out where people are safe" % id)
							for b in guard.get("alive", []).duplicate(): world.herd._fell(b); b.queue_free()
							await _wait(0.2)
				"ha", "nhat":
					stocked = false; await _wait(0.2); var l: Array = world.herd.all.filter(func(b): return b.kind == s.foe); if s.kind == "ha" and s.has("map") and l.size() < int(s.n): bad.append("%s: %d of %s live here" % [id, l.size(), s.foe])
					for b in l: if world.herd.safe(b.at, b.r): bad.append("%s: a creature of it stands where people are safe" % id)
					for k in 40:
						if at_(bag, id) != i + 1: break
						var b: Beast = l.pop_back() if l else _bring(s.foe, 0, world.herd.here() + Vector2(1.5, 0)); await _to(b.at, 1.0); world.herd._fell(b); b.queue_free(); if s.kind == "nhat": await _wait(0.9); for o in get_tree().get_nodes_in_group("loot"): if o.has_meta("nv") and not o.taken: world.hero.place(o.to); await _wait(0.3)
				"dua": for k in int(s.n): bag.add(s.thing)
				"gap": var f: Folk = folk["gap:" + id][0] if folk.has("gap:" + id) else null; if f: await _talk(f, bad, id)
				_: bad.append("%s: what is %s" % [id, s.kind])
			if s.kind == "dua": refresh(); await _talk(_giver(id), bad, id); if i == q.steps.size() - 1 and at_(bag, id) == DONE: break
			if s.kind == "gap" and at_(bag, id) == i + 1: bad.append("%s: %s was not met" % [id, s.npc]); _next(id)
		if q.map == key:
			var gold := bag.count("vp-dong_vang"); if at_(bag, id) != DONE: await _talk(_giver(id), bad, id); if bag.count("vp-dong_vang") < gold + int(q.gold): bad.append(id + ": no reward")
			if at_(bag, id) != DONE: bad.append("%s ends at %d" % [id, at_(bag, id)])
	for k in folk: var f: Folk = folk[k][0]; if not world.herd.safe(Vector2(f.position.x, f.position.z)): bad.append(k + " does not stand where people are safe")
	if world.hero.busy: bad.append("he is still held")
	print("NV %s: %s, %s, %d for quests here" % ["OK" if bad.is_empty() else "BAD %s" % [bad], key, ids, folk.size()]); get_tree().quit(int(not bad.is_empty()))
