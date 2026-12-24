class_name Trade
extends Node3D
## What F does in a camp: the smith strikes, the healer brews, the one of the chapter asks for what was lost, and a bell is bound: whoever falls wakes beside the last bell he bound on this map.
## A bell hangs in the village, and by every campfire that is far enough from another (nothing in the map says so; it is found by rule).

const NEAR := 1.8; const APART := 9.0
class Bell_ extends Node3D:
	var spot: Legend.Spot; var bell: Thing; var bound := false; var fire := false; var wake := Vector2.ZERO; var clock := 0.0; var swing := 0.0
	func _init(at: Vector2, on: bool) -> void:
		position = Vector3(at.x, Land.floor_at(at.x, at.y), at.y); wake = at; bell = Thing.make("vp-chuong_tay", 1); bell.scale = Vector3.ONE * 2.3; bell.position.y = 1.35; add_child(bell); bind(on)
	func bind(on: bool) -> void:
		bound = on; if spot: spot.queue_free()
		spot = Legend.Spot.new(Color("ffc65a") if on else Color("7fb8e8"), 0.7); add_child(spot); bell.heat(3 if on else 0)
	func _process(dt: float) -> void:
		clock += dt; swing = maxf(0.0, swing - dt * 0.6); bell.position.y = 1.35 + 0.05 * sin(clock * 1.6); bell.rotation = Vector3(sin(clock * 7.0) * 0.55 * swing, clock * 0.25, 0); for g in spot.glows: g.set_shader_parameter("t", clock)

var story: Adventure; var world: Node3D; var ui := TradeUi.new(); var bells: Array[Bell_] = []; var tip := Label.new(); var who := ""; var npc: Folk; var bell: Bell_; var last := -1

func begin(s: Adventure) -> Trade:
	story = s; world = s.world; add_child(ui.begin(s)); var l := CanvasLayer.new(); l.layer = 2; add_child(l); l.add_child(tip); tip.add_theme_font_size_override("font_size", 20); tip.add_theme_color_override("font_color", Color("bfe4ff")); tip.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8)); tip.visible = false
	_hang(); return self

func _key() -> String: return "song:" + story.key
func _hang() -> void:
	var fires: Array = world.plan.things.filter(func(q): return q[0] == "campfire").map(func(q): return Vector2(q[1], q[2])); var home: Array = world.folk.filter(func(f): return f.id in ["tho_ren", "lai_buon", "nesta"]).map(func(f): return Vector2(f.position.x, f.position.z)); var seats := []
	if home:      # a village: by its fire if it has one, else between its people
		var mid: Vector2 = home.reduce(func(a, b): return a + b) / home.size(); var near := fires.filter(func(f): return f.distance_to(mid) < 7.0); near.sort_custom(func(a, b): return a.distance_to(mid) < b.distance_to(mid)); seats.append(near[0] if near else mid)
	for f in fires: if seats.all(func(q): return q.distance_to(f) > APART): seats.append(f)
	for s in seats:
		var p := _room(s); if p == Vector2.INF: continue
		var b := Bell_.new(p, false); b.fire = fires.any(func(f): return f.distance_to(p) < 4.5); bells.append(b); add_child(b)
	last = int(story.bag.done.get(_key(), -1)); if last >= bells.size(): last = -1
	if last >= 0: bells[last].bind(true)
func _room(at: Vector2) -> Vector2:      # the nearest spot where one can stand and from where one gets on
	var r: Way = world.roads
	for apart in [2.6, 1.6, 0.9]: for ring in 14: for k in 16:      # away from people, whose key it would take
		var p := at + Vector2.from_angle(k * TAU / 16 + ring * 0.2) * (1.1 + ring * 0.3)
		if story.fits(p) and r.room(p) > 0.5 and world.walked[r.cell(p)] != Way.FAR and Land.deck(p.x, p.y) < -9 and Land.depth(p.x, p.y) < 0.02 and world.folk.all(func(f): return Vector2(f.position.x, f.position.z).distance_to(p) > apart) and story.boxes.all(func(b): return Vector2(b.to.x, b.to.z).distance_to(p) > 1.3): return p
	return Vector2.INF

func home() -> Vector2: return bells[last].wake if last >= 0 else Vector2(world.plan.start[0], world.plan.start[1])      # where he wakes when he has fallen
func bind(i: int) -> void:
	if last >= 0 and last != i: bells[last].bind(false)
	last = i; bells[i].bind(true); bells[i].swing = 1.0; story.bag.done[_key()] = i; story.bag.save(); Sound.at("cai-chuong", bells[i].global_position); story.hero.cast(Spells.shine(bells[i].global_position, Color("ffcf70"), 1.0)); story.hud.shout("Đã lưu điểm hồi sinh", 1.8); story.hud.tell("Nếu gục xuống, Cai sẽ tỉnh lại ở đây", "vp-chuong_tay")

# ---------------------------------------------------------------- the errand of a chapter: done["viec:N"] 1 asked, 2 paid
func _viec() -> String: return "viec:%d" % story.chapter
func stage() -> int: return int(story.bag.done.get(_viec(), 0))
func wanted() -> Array: return Craft.WANTS.get(Craft.want(story.chapter), [])
func carries() -> String:      # what a fallen creature may have on it while the errand lasts
	var q := wanted(); return q[0] if q and stage() == 1 and story.bag.count(q[0]) < q[1] else ""
func _errand() -> void:
	var q := wanted(); var bag := story.bag; var said := ""
	match stage():
		0: bag.done[_viec()] = 1; story.unsaved = 1.0; said = q[2]; story.hud.shout("Nhận việc: tìm %d %s" % [q[1], Items.name_of(q[0]).to_lower()], 2.2)
		1:
			if not bag.take(q[0], q[1]): story.hud.tell("%s: %d / %d" % [Items.name_of(q[0]), bag.count(q[0]), q[1]], q[0]); return
			bag.done[_viec()] = 2; said = q[3]; var n: int = story.chapter; var gold := 120 + 40 * n; bag.goods["vp-dong_vang"] = bag.count("vp-dong_vang") + gold; for id in ["vp-da_may", "vp-da_may", "vp-manh_chuong", "vp-manh_chuong", "vp-quang_sao", "vp-quang_sao", Craft.ore(n, story.rng)]: bag.add(id)
			story._have(story._roll(4)); story._xp(60 + 30 * n); Sound.flat("bao"); story.hud.shout("Xong việc của " + npc.who, 2.2); story.hud.tell("%d đồng vàng, 2 đá may mắn và nguyên liệu rèn" % gold, "vp-da_may"); story.unsaved = 1.0
	if said and world.partner == null: npc.lines = [said]; npc.at = 0; world.near_one = npc; world.talk()

func _process(_dt: float) -> void:
	who = ""; npc = null; bell = null; var best := Folk.NEAR; var h := story.hero
	if not h.down and not h.busy and world.hint.visible:
		for f in world.folk:
			if f.distance() >= best: continue
			if f.id in ["tho_ren", "lai_buon", "nesta"] or f.id == Craft.want(story.chapter) and stage() < 2: best = f.distance(); npc = f; who = f.id
		for b in bells: var d := Vector2(b.global_position.x - h.global_position.x, b.global_position.z - h.global_position.z).length(); if d < minf(best, NEAR): best = d; bell = b; npc = null; who = "bell"
	tip.visible = who != ""
	if who: tip.text = label(); var at: Vector2 = world.cam.unproject_position(npc.global_position + Vector3(0, 2.45, 0) if npc else bell.global_position + Vector3(0, 1.9, 0)); tip.position = at - Vector2(tip.size.x / 2, tip.size.y)
func label() -> String:
	match who:
		"tho_ren": return "F · Nâng cấp trang bị"
		"lai_buon", "nesta": return "F · Bào chế thuốc"
		"bell": return ("F · Lửa trại: nấu ăn, chế thuốc" if bell.bound else "F · Lửa trại: lưu điểm hồi sinh, nấu ăn") if bell.fire else "Điểm hồi sinh đã lưu" if bell.bound else "F · Lưu điểm hồi sinh"
		"": return ""
	var q := wanted(); return "F · Nhận việc" if stage() == 0 else "F · Trao %d %s" % [q[1], Items.name_of(q[0]).to_lower()] if story.bag.count(q[0]) >= q[1] else "%s: %d / %d" % [Items.name_of(q[0]), story.bag.count(q[0]), q[1]]
func use() -> void:
	match who:
		"tho_ren": ui.open("ren")
		"lai_buon", "nesta": ui.open("thuoc")
		"bell":
			if bell.fire: ui.open("trai", bells.find(bell))
			elif not bell.bound: bind(bells.find(bell))
		"": pass
		_: _errand()
