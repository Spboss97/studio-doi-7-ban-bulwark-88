class_name PetTrial
extends RefCounted
## Eggs, hatching and the creature that goes with Cai: godot --headless --fixed-fps 30 --path . res://main.tscn -- quest pets res://maps/c01-m03.json
## pets-kho: only what is kept and grown (quick); pets-soi, pets-qua_sat ...: only how this kind follows and fights; pets: everything.
var T: Trial; var w: Node3D; var s: Adventure; var h: Hero; var B: Brood

func ticks(n: int) -> void: for i in n: await w.get_tree().physics_frame
func start() -> Vector3: return Vector3(w.plan.start[0], 0, w.plan.start[1])
func with(kind: String, clan: int, lv: int) -> Pet: s.bag.brood = Brood.fresh(); var d := Brood.born(kind, clan); d.lv = lv; d.full = 100.0; s.bag.brood.pets.append(d); s.bag.brood.out = 0; B.bring(); return B.pet

func run(t: Trial, only := "") -> void:
	T = t; w = t.w; s = t.s; h = t.h; B = s.brood
	if only in ["", "kho"]: await _book()
	if only in ["", "tinh"]: await _bond(); await _settings()
	if only not in ["kho", "tinh"]: for k: String in Pet.KINDS: if only in ["", k]: await _with_him(k)

func _book() -> void:
	# --- every one of them, grown, is smaller than Cai
	var most := 0.0; var worst := ""; var him := float(h.body.body.meta.get("tall", 1.75)) * h.body.size
	for k: String in Pet.KINDS:
		for c in 11: var a := Cast.beast(k, c); var high: float = a.body.mesh.get_aabb().end.y * a.size * Pet.share(Pet.TOP, k); a.free(); if high > most: most = high; worst = "%s %d" % [k, c]
	T.say(most < him - 0.05, "the tallest that can go with him, %s, is %.2f m high with all its spikes; Cai %.2f" % [worst, most, him])
	# --- the nests of this map
	Spells.peace = true; w.creatures(-1, true); await T.wait(0.1); s.bag.done = {}; B.lay_nests(); var kinds := {}; for b in w.herd.all: kinds[b.kind] = 1
	var small := kinds.keys().any(func(k): return k in Pet.KINDS); T.say(B.nests.size() == (0 if not small else 1 if int(w.plan.stage) < 6 else mini(2, B.nests.size())) , "%d nests lie among %s" % [B.nests.size(), kinds.keys()])
	if B.nests:
		var n: Nest = B.nests[0]; var ways: PackedInt32Array = w.roads.spread(Vector2(n.to.x, n.to.z), 0.36); T.say(ways[w.roads.cell(Vector2(start().x, start().z))] != Way.FAR and w.herd.all.any(func(b): return b.kind == n.kind and b.home.distance_to(Vector2(n.to.x, n.to.z)) < 9.0), "%s: he can walk there, and its kin live beside it" % n.title())
		w.herd.clear_all(); s.bag.brood = Brood.fresh(); h.place(n.to + Vector3(0.6, 0, 0.4)); await T.wait(0.4); T.say(s.near == n, "he stands before it: " + s.label()); s.act(); await T.wait(0.8); T.say(s.bag.brood.eggs.size() == 1 and s.bag.brood.eggs[0].kind == n.kind and s.bag.done.has(n.key), "the egg is his"); B.lay_nests(); T.say(B.nests.is_empty(), "and is not there again at once")
	w.herd.clear_all(); s.bag.brood = Brood.fresh(); for i in Brood.EGGS: s.bag.brood.eggs.append({"kind": "soi", "clan": i, "warm": 0.0})
	var one := B.lay("coc_dam", 2, w.herd.here() + Vector2(0.5, 0), 0.0, ""); B.pick(one); T.say(s.bag.brood.eggs.size() == Brood.EGGS and not one.taken, "a seventh egg stays where it lies"); one.queue_free()
	# --- it is kept warm
	var b: Dictionary = s.bag.brood; b.eggs = b.eggs.slice(0, 2); b.keep = 0; h.place(start()); await T.wait(4.0); var cold: float = b.eggs[0].warm; var fire := Vector3.INF
	for f in w.fires: fire = f[1]
	if fire == Vector3.INF: w.fires.append(["campfire", h.global_position + Vector3(1, 0, 1), 0.0]); fire = h.global_position
	h.place(fire + Vector3(1.6, 0, 0)); await T.wait(4.0); var hot: float = b.eggs[0].warm - cold; T.say(cold > 0.7 and cold < 1.4 and hot > cold * 4.0 and b.eggs[1].warm == 0.0, "4 seconds warm it by %.1f, beside a fire by %.1f, the other egg not at all" % [cold, hot])
	s.bag.goods["vp-tro_lua"] = 1; var had: float = b.eggs[1].warm; T.say(B.embers(1) == "" and b.eggs[1].warm == had + 25.0 and s.bag.count("vp-tro_lua") == 0 and B.embers(1) != "", "embers warm it, as long as he has some")
	# --- it hatches
	T.say(B.hatch(0) != "" and b.eggs.size() == 2, "it does not hatch before its time"); b.eggs[0].warm = 100.0; h.place(start()); await T.wait(0.2); T.say(B.hatch(0) == "" and b.eggs.size() == 1 and b.pets.size() == 1 and b.out == 0, "it hatches, and is written down at once"); await T.wait(Brood.SHAKES + 0.6); T.say(is_instance_valid(B.pet) and B.pet.kind == "soi" and B.pet.data == b.pets[0] and B.pet.at.distance_to(w.herd.here()) < 3.0, "there it stands beside him"); if not is_instance_valid(B.pet): return
	# --- it eats and grows
	var p: Pet = B.pet; var d: Dictionary = p.data; var tall0 := p.tall; d.full = 10.0; var weak := p.strength(); d.full = 60.0; T.say(weak < p.strength() * 0.7, "a hungry one strikes weaker"); s.bag.goods["vp-thit"] = 2; T.say(B.feed(0, "vp-thit") == "" and d.full == 100.0 and d.xp == 8 and B.feed(0, "vp-thit") != "" and s.bag.count("vp-thit") == 1, "it eats until it is full, and grows by it")
	var seen := [p.skills.size()]; for q in 9: B.grow(d, Brood.up_to(d.lv)); seen.append(p.skills.size())
	T.say(d.lv == 10 and seen == [1, 1, 1, 2, 2, 2, 3, 3, 3, 3] and p.tall > tall0 * 1.9, "ten levels, skills %s, from %.2f to %.2f m" % [seen, tall0, p.tall]); B.grow(d, 500); T.say(d.lv == 10 and d.xp == 0, "and no farther")
	d.full = 100.0; var was: float = d.full; await T.wait(5.0); T.say(d.full < was - 0.3 and d.full > was - 1.0, "it grows hungry slowly: %.2f in 5 seconds" % (was - d.full)); d.lv = 1; d.xp = 0; p.grow(true); var f: Beast = w.herd.add("linh_xuong", 0, w.herd.here() + Vector2(2, 0)); f.suffer(9999, h.global_position); await T.wait(0.1); T.say(d.xp == 3, "what falls beside it makes it grow")
	# --- the window
	B.open(); await w.get_tree().process_frame; T.say(B.visible and h.busy and w.get_tree().paused, "the window opens"); for q in [["egg", 0], ["pet", 0]]: B.sel = q; B.fill(); await w.get_tree().process_frame
	B.close(); T.say(not h.busy and not w.get_tree().paused, "and shuts"); T.say(B.send(-1) == "" and B.pet == null, "it stays in the nest when he says so"); T.say(B.send(0) == "" and is_instance_valid(B.pet), "and comes again")
	# --- kept and read again
	b.eggs[0].warm = 33.0; d.lv = 6; d.xp = 5; var file := "user://thu-to.json"; s.bag.silent = false; s.bag.save(file); s.bag.silent = true; var c := Bag.load_(file); T.say(c.brood.eggs.size() == 1 and c.brood.eggs[0].warm == 33.0 and c.brood.pets.size() == 1 and c.brood.pets[0].lv == 6 and c.brood.pets[0].xp == 5 and c.brood.out == 0, "kept and read again"); DirAccess.remove_absolute(ProjectSettings.globalize_path(file))
	var odd := Brood.clean({"eggs": [{"kind": "ky_si", "clan": 1}, {"kind": "soi", "clan": 99}, "x", {"kind": "soi", "clan": 2, "warm": 9999}], "pets": [{"kind": "soi", "clan": 1, "lv": 77, "xp": -4, "full": "no"}, 5], "out": 9, "keep": -3}); T.say(odd.eggs.size() == 1 and odd.eggs[0].warm == 100.0 and odd.pets.size() == 1 and odd.pets[0].lv == 10 and odd.out == 0 and odd.keep == 0 and Brood.clean(null) == Brood.fresh(), "what is wrong in the file is left out")
	B.let_free(0); T.say(b.pets.is_empty() and b.out == -1 and B.pet == null, "it can be let go for good")

func _with_him(k: String) -> void:
	var i := Pet.KINDS.find(k); var clan: int = [0, 7, 2, 6, 3, 9][i]; Spells.peace = true; w.herd.clear_all(); s.bag.ally = ""; w.bring_ally(); h.driven = true; h.ills.clear(); h.hp = h.top; h.place(start()); var p := with(k, clan, 10); await T.wait(0.3)
	# --- it follows him all across the map, and does not stand in him
	var most := 0.0; var least := 9.0; var to := Vector2(w.plan.exit[0], w.plan.exit[1]); var ways: PackedInt32Array = w.roads.spread(to, 0.36); var leaps := p.leaps
	for n in 1800:
		var me: Vector2 = w.herd.here(); var q: Vector2 = w.roads.lead(me, ways, 0.36); if me.distance_to(to) < 1.0 or q == me: break
		h.step((q - me).normalized(), n % 600 < 400, 1 / 60.0); await w.get_tree().physics_frame; var gap: float = p.at.distance_to(w.herd.here()); most = maxf(most, gap); least = minf(least, gap)
	for n in 150: h.step(Vector2.ZERO, false, 1 / 60.0); await w.get_tree().physics_frame
	var end := p.at.distance_to(w.herd.here()); T.say(most < 9.0 and least > 0.25 and end < 4.0 and p.leaps - leaps <= 1 and w.herd.here().distance_to(to) < 2.5, "%s keeps near him across the map: %.1f to %.1f m, %.1f at the end, left behind %d times" % [k, least, most, end, p.leaps - leaps])
	# --- it lets those be who have not seen him
	h.driven = false; h.place(start()); p.come(); await T.wait(0.3); var calm := T.lone("linh_xuong", 2); T.facing(calm, 5.0); calm.sees = 0.0; calm.hears = 0.0; w.herd.play = {"loai": {}}; Spells.peace = false; calm.stun = 999.0; for n in 300: calm.stun = 999.0; h.hp = h.top; await w.get_tree().physics_frame
	T.say(calm.life == calm.top and p.foe == null, "it wakes nobody"); w.herd.play = {}
	# --- it fights as its kin do, and never strikes him
	var b := calm; b.top = 99999.0; b.life = b.top; b.mood = "hunt"; T.facing(b, 3.5); p.used = {}; p.dealt = 0.0; h.hp = h.top; var hurt := 0; var t := 0.0
	while t < 40.0: var x := h.hp; await w.get_tree().physics_frame; t += 1 / 60.0; b.stun = 999.0; b.mood = "hunt"; hurt += int(h.hp < x - 0.01); h.vigor = h.full; h.ills.clear(); p.data.full = 100.0
	var each := p.dealt / t; var full := h.power() * 1.7; var keys: Array = p.skills.filter(func(q): return p.used.has(q)); T.say(each > full * 0.05 and each < full * 0.19, "%s strikes: %.1f a second, %.0f%% of what Cai does, by %s" % [k, each, 100.0 * each / full, p.used.keys().filter(func(q): return q != "plain")]); T.say(hurt == 0 and keys.size() >= 2, "with %d of its 3 skills, and Cai is never struck by it" % keys.size())
	var had := b.life; p.wait_ = 0.0; p.rest = 5.0; var no := "-"; for n in 240: if no != "" or p.wait_ <= 0: no = p.use(); await w.get_tree().physics_frame
	await T.wait(2.2); T.say(no == "" and p.wait_ > 8.0 and p.used.has(Spells.ELITE[k]) and b.life < had, "its great skill %s" % Spells.ELITE[k]); T.say(p.use() == "" and p.wait_ > 5.0, "not again at once")
	# --- what strikes there strikes it too; it lies down and gets up again
	Spells.peace = true; w.herd.clear_all(); await T.wait(0.3); p.safe = 0.0; p.life = p.top; var e := Spells.mob("howl", p.global_position, p.global_position + Vector3(1, 0, 0)); e.prey = []; e.hurt = 10.0; e.add_to_group("evil"); s.add_child(e); var low := p.top; for n in 96: await w.get_tree().physics_frame; low = minf(low, p.life)
	T.say(p.top - low > 1.0 and not p.down, "a blow of the others reaches it: %.1f of %.0f" % [p.top - low, p.top])
	p.safe = 0.0; p.suffer(99999.0, h.global_position); await T.wait(1.0); T.say(p.down and p.use() != "", "it lies down"); h.place(Vector3(p.at.x + 1.0, 0, p.at.y)); await T.wait(Pet.LIES * 0.5 + 1.0); T.say(not p.down and p.life >= p.top * 0.49, "and gets up again, sooner with him beside it")
	# --- the smallest of them can do it too
	p = with(k, clan, 1); h.place(start()); p.come(); b = T.lone("linh_xuong", 2); b.top = 99999.0; b.life = b.top; T.facing(b, 3.5); Spells.peace = false; t = 0.0
	while t < 14.0: await w.get_tree().physics_frame; t += 1 / 60.0; b.stun = 999.0; b.mood = "hunt"; h.hp = h.top
	T.say(p.dealt > 0 and p.dealt / t < full * 0.09, "just hatched, %.2f m high, it already helps: %.1f a second" % [p.tall, p.dealt / t]); Spells.peace = true; w.herd.clear_all(); s.bag.brood = Brood.fresh(); B.bring()

func _on(a: Actor) -> int: return a.worn.keys().filter(func(q): return str(q).begins_with("yp_")).size()
func key(k: int) -> void:      # pressed as a frame begins, as a real one is
	await w.get_tree().process_frame; var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = true; Input.parse_input_event(e); for n in 5: await w.get_tree().process_frame
	var u := e.duplicate(); u.pressed = false; Input.parse_input_event(u); await w.get_tree().process_frame

## Until he is done with it, so many seconds of the game at most: the same however fast the pictures come.
func let_go(most: float) -> void:
	while B.bond.keeps() and most > 0.0: await w.get_tree().process_frame; most -= w.get_process_delta_time()

## What it wears, what he tells it, and his hand.
func _bond() -> void:
	Spells.peace = true; w.herd.clear_all(); s.bag.ally = ""; w.bring_ally(); h.ills.clear(); h.hp = h.top; h.driven = false; h.place(start()); var p := with("soi", 0, 5); await T.wait(0.6); var d := p.data; var bag := s.bag
	# --- gear
	for id: String in Tack.ALL: bag.goods.erase(id)
	var hits := p.strength(); var bears := p.top; bag.add("yp-co_gai"); bag.add("yp-co_da"); bag.add("yp-lung_vua"); B.wear(0, "co", "yp-co_da"); T.say(d.worn == {"co": "yp-co_da"} and bag.count("yp-co_da") == 0, "a collar is put on it")
	B.wear(0, "co", "yp-co_gai"); T.say(d.worn.co == "yp-co_gai" and bag.count("yp-co_da") == 1 and absf(p.strength() / hits - 1.0 - Tack.sum(d.worn, "cong")) < 0.001 and p.strength() > hits, "another in its place: strikes %.1f instead of %.1f" % [p.strength(), hits])
	B.wear(0, "lung", "yp-lung_vua"); T.say(p.top > bears and _on(p.body) == 2, "a cover: bears %.0f instead of %.0f; both are seen on it" % [p.top, bears]); p.safe = 0.0; p.life = p.top; p.suffer(20.0, h.global_position); T.say(p.top - p.life < 7.0 - 0.1, "it wards off: %.2f of a blow of 20" % (p.top - p.life))
	B.wear(0, "bua", "yp-bua_go"); T.say(not d.worn.has("bua"), "what he has not it cannot wear"); B.open(); for q in ["co", "lung", "bua", ""]: B.slot = q; B.fill(); await w.get_tree().process_frame
	B.close(); B.wear(0, "co", ""); T.say(not d.worn.has("co") and bag.count("yp-co_gai") == 1, "and taken off again"); B.grow(d, Brood.up_to(d.lv)); T.say(_on(p.body) == 1, "it keeps it on when it grows")
	var c := Brood.clean({"pets": [{"kind": "soi", "clan": 1, "worn": {"co": "yp-lung_vai", "lung": "yp-lung_da", "x": 3}, "bond": 700}], "eggs": []}); T.say(c.pets[0].worn == {"lung": "yp-lung_da"} and c.pets[0].bond == 100.0, "nonsense in the book is put right")
	var file := "user://thu-tack.json"; d.bond = 31.0; bag.silent = false; bag.save(file); bag.silent = true; var l := Bag.load_(file); T.say(l.brood.pets[0].worn == d.worn and l.brood.pets[0].bond == 31.0, "kept and read again")
	for k: String in Pet.KINDS:
		var a := Cast.beast(k, 3); w.add_child(a); var seen := 0
		for id: String in Tack.ALL: Tack.dress(a, {Tack.place(id): id}); seen += int(_on(a) == 1 and Items.picture(id) != null and Items.GOODS.has(id))
		T.say(seen == 12, "%s wears %d of 12" % [k, seen]); a.free()
	T.say(Shop.price("yp-co_da") == Tack.PRICE[0] and Shop.stock("giap", "tran-2", 6, 12).has("yp-lung_vai") and Shop.stock("trang_suc", "tran-2", 6, 12).has("yp-bua_go"), "the smith and the jeweller have some")
	# --- orders
	p.tell_("theo"); await key(KEY_Y); T.say(p.order == "cho", "Y: it waits"); var where := p.at; h.place(start() + Vector3(0, 0, 0)); h.driven = true
	var to := Vector2(w.plan.exit[0], w.plan.exit[1]); var ways: PackedInt32Array = w.roads.spread(to, 0.36)
	for n in 420: var me: Vector2 = w.herd.here(); h.step((w.roads.lead(me, ways, 0.36) - me).normalized(), true, 1 / 60.0); await w.get_tree().physics_frame; if me.distance_to(where) > 15.0: break
	T.say(p.at.distance_to(where) < 1.0 and w.herd.here().distance_to(where) > 12.0, "he goes %.0f m, it stays (%.1f)" % [w.herd.here().distance_to(where), p.at.distance_to(where)]); await key(KEY_Y); T.say(p.order == "danh", "Y: it attacks"); await key(KEY_Y); T.say(p.order == "theo", "Y: it follows"); for n in 500: h.step(Vector2.ZERO, false, 1 / 60.0); await w.get_tree().physics_frame; if p.at.distance_to(w.herd.here()) < 4.0: break
	T.say(p.at.distance_to(w.herd.here()) < 4.0, "and comes"); h.driven = false; h.place(start()); p.come(); await T.wait(0.3); var b := T.lone("linh_xuong", 2); T.facing(b, 4.5); b.sees = 0.0; b.hears = 0.0; b.top = 9999.0; b.life = b.top; b.mood = "rest"; for n in 120: b.stun = 99.0; await w.get_tree().physics_frame
	var was := b.life; p.tell_("danh"); Spells.peace = false; for n in 300: b.stun = 99.0; await w.get_tree().physics_frame
	T.say(was == b.top and b.life < b.top, "told to attack it goes for one that is at rest: %.0f" % (b.top - b.life)); Spells.peace = true; w.herd.clear_all(); p.tell_("theo"); p.foe = null
	# --- his hand
	var free := start(); for n in 40:      # a place where nobody else is
		if w.folk.all(func(f): return Vector2(f.global_position.x - free.x, f.global_position.z - free.z).length() > 5.0): break
		var q: Vector2 = w.roads.lead(Vector2(free.x, free.z), ways, 0.36); free = Vector3(q.x, 0, q.y)
	h.place(free); p.come(); await T.wait(1.2); d.bond = 0.0; h.speed = 0.0; for n in 6:      # what fell in the fight is picked up first, E is for that then
		if s.near: s.act(); await T.wait(0.7)
	T.say(B.bond.near(), "it stands beside him"); await key(KEY_E); await T.wait(0.2); T.say(B.bond.layer.visible and h.busy and B.bond.choices.size() >= 5, "E: he turns to it, %d things to do (beside him %s, %s)" % [B.bond.choices.size(), w.near_one.who if w.near_one else "nobody", s.near]); if not B.bond.layer.visible: return
	await key(KEY_ESCAPE); await let_go(0.6); T.say(not h.busy and not B.bond.keeps() and w.is_inside_tree(), "Esc lets it be")
	B.bond.open(); T.say(B.bond.layer.visible, "and he can turn to it again"); await key(KEY_1); await let_go(5.0); T.say(B.bond.strokes == 1 and d.bond == Bond.STROKE and not h.busy and p.visit == Vector2.INF, "he strokes it: fondness %.0f" % d.bond); await B.bond.stroke(); T.say(d.bond == Bond.STROKE, "twice at once counts once")
	d.full = 20.0; bag.goods["vp-thit"] = 1; await B.bond.feed("vp-thit"); T.say(d.full > 40.0 and bag.count("vp-thit") == 0 and d.bond == Bond.STROKE + Bond.HAND and not h.busy, "it eats from his hand: %.0f, fondness %.0f" % [d.full, d.bond]); var s0 := p.strength(); d.bond = 100.0; T.say(absf(p.strength() / s0 - 1.1 / (1.0 + 0.001 * 14.0)) < 0.01 and Bond.called(d) == "Một lòng", "of one heart it strikes harder")
	B.let_free(0); T.say(bag.count("yp-lung_vua") == 1, "it goes, its cover stays"); s.bag.brood = Brood.fresh(); B.bring()

## The settings, in the middle of the map: F10 and the cogwheel.
func _settings() -> void:
	var g: Setting = w.setting; await key(KEY_F10); T.say(g.is_open() and w.get_tree().paused, "F10: the settings, and the game stands still"); g.turn("Audio"); var was: float = Sound.level["Nhac"]; var sl: HSlider = g.rows.find_child("Nhac", true, false); sl.value = 0.35; T.say(absf(Sound.level["Nhac"] - 0.35) < 0.001, "the music is turned down"); Sound.put_level("Nhac", was)
	await key(KEY_ESCAPE); T.say(not g.is_open() and not w.get_tree().paused and w.is_inside_tree(), "Esc shuts them and leaves him on the map"); g.cog.pressed.emit(); T.say(g.is_open(), "the cogwheel opens them too"); await key(KEY_F10); T.say(not g.is_open(), "F10 shuts them")
	var old := [Setting.shake, Setting.hints, Setting.full, Setting.pace]; var press := func(leaf: String, t: String) -> void: g.turn(leaf); for b in g.page.find_children("*", "Button", true, false): if b.text == t: b.pressed.emit(); return
	g.open(); await press.call("Video", "Off"); await press.call("Video", "120"); await press.call("Controls", "Hidden"); g.close(); await w.get_tree().process_frame; await w.get_tree().process_frame; T.say(not Setting.shake and Setting.pace == 2 and not Setting.hints and w.hint.modulate.a == 0.0, "Video and Controls: no shaking, 120 pictures, no line of keys")
	Setting.shake = true; Setting.hints = true; Setting.pace = 0; Setting.read_ = false; Setting.load_(); T.say(not Setting.shake and Setting.pace == 2 and not Setting.hints, "and it is remembered"); Setting.shake = old[0]; Setting.hints = old[1]; Setting.full = old[2]; Setting.pace = old[3]; Setting.save(); Setting.use(false)
	await _look(g); await _hand(g)
	s.pack.open(); await key(KEY_F10); T.say(g.is_open(), "over the bag too"); await key(KEY_F10); T.say(not g.is_open() and w.get_tree().paused == s.pack.visible, "and the bag is as it was"); s.pack.close(); T.say(not w.get_tree().paused, "the game goes on")

func push(g: Setting, row: String, t: String) -> void:      # the button t in the row of this name
	for l in g.list.find_children("*", "HBoxContainer", true, false): if l.get_child(0).text == row: for b in l.get_children(): if b is Button and b.text == t: b.pressed.emit(); return
	T.say(false, "no button %s in the row %s" % [t, row])
## Graphics: every choice is pressed once and reaches the land; the grades; and all is as it was made afterwards.
func _look(g: Setting) -> void:
	var v := w.get_tree().root; var made := [v.msaa_3d, v.anisotropic_filtering_level, w.env.ssao_enabled, w.sun.shadow_enabled, w.lamps.map(func(l): return l[0].shadow_enabled)]
	g.open(); g.turn("Graphics"); T.say(Prefs.grade() == "High" and Prefs.now == Prefs.plain(), "Graphics: the game as it was made is High")
	for k in Prefs.LOOK: if Prefs.LOOK[k][1][0] is String: for i in Prefs.LOOK[k][1].size(): push(g, Prefs.LOOK[k][0], Prefs.LOOK[k][1][i]); if Prefs.now[k] != i: T.say(false, "%s is not %s" % [k, Prefs.LOOK[k][1][i]])
	push(g, "Quality", "Low"); g.bars.bright.value = 120; var grass: Array = w.layer[1].find_children("*", "MultiMeshInstance3D", true, false); var trees: Array = w.leafy.filter(func(t): return not t[1])
	T.say(v.msaa_3d == Viewport.MSAA_DISABLED and absf(v.scaling_3d_scale - 0.7) < 0.001 and not w.env.ssao_enabled and not w.env.glow_enabled and not w.env.volumetric_fog_enabled and w.sun.shadow_enabled and w.lamps.all(func(l): return not l[0].shadow_enabled) and absf(w.env.adjustment_brightness - 1.2) < 0.001, "Low reaches the lights and the screen")
	T.say(grass.size() > 0 and grass.all(func(n): return n.multimesh.visible_instance_count == ceili(n.multimesh.instance_count * 0.35)) and trees.all(func(t): return t[0].visibility_range_end == 9.0) and w.heaven.air.values().all(func(q): return q[0].amount_ratio <= 0.36), "and the plants (%d heaps, %d trees) and the weather" % [grass.size(), trees.size()])
	var c := ConfigFile.new(); Prefs.write(c); var was := Prefs.now.duplicate(); Prefs.now = Prefs.plain(); Prefs.read(c); T.say(Prefs.now == was, "it is kept and read again"); c.set_value("chinh", "aa", 77); c.set_value("chinh", "sun", "x"); Prefs.now = Prefs.plain(); Prefs.read(c); T.say(Prefs.now.aa == 3 and Prefs.now.sun == 3 and Prefs.now.grass == 1, "nonsense in the file is passed over")
	Prefs.now = Prefs.plain(); g._lay(); T.say(made == [v.msaa_3d, v.anisotropic_filtering_level, w.env.ssao_enabled, w.sun.shadow_enabled, w.lamps.map(func(l): return l[0].shadow_enabled)] and grass.all(func(n): return n.visible and n.multimesh.visible_instance_count == -1), "and all is as it was made"); g.close()

## Controls: a key is laid anew by pressing it, taken from another, refused; the map comes with the new one and no longer with the old; what is written on the screen follows.
func _hand(g: Setting) -> void:
	g.open(); g.turn("Controls"); var ask := func(n: String) -> void: g.list.find_child(n, true, false).pressed.emit()
	ask.call("map0"); await key(KEY_G); T.say(Keys.now.map[0] == KEY_G and g.is_open() and Names.of("Đóng  (M)").ends_with("(G)") and "G map" in w.hint.text, "the map lies on G now: %s" % Names.of("Đóng  (M)")); await key(KEY_F10)
	await key(KEY_M); T.say(not s.chart.book.visible, "M does nothing any more"); await key(KEY_G); T.say(s.chart.book.visible and w.is_inside_tree(), "G opens the map"); await key(KEY_G); T.say(not s.chart.book.visible, "and shuts it")
	g.open(); ask.call("hit0"); await key(KEY_Q); T.say(Keys.now.hit[0] == KEY_Q and Keys.now.bell[0] == KEY_SPACE and Keys.shown("Space") == "Q" and Keys.shown("Q") == "Space", "strike and bell have changed places"); ask.call("talk0"); await key(KEY_F); T.say(Names.of("E · Mở ").begins_with("F · ") and Names.of(Names.of("E · Mở ")).begins_with("F · ") and Names.of("F · Bào chế thuốc").begins_with("E · "), "E and F have changed places in the texts too")
	ask.call("run0"); await key(KEY_1); T.say(Keys.now.run[0] == KEY_SHIFT, "1 is refused: " + g.note.text); ask.call("run0"); await key(KEY_ESCAPE); T.say(g.is_open() and g.waits == [] and Keys.now.run[0] == KEY_SHIFT, "Esc leaves it")
	var c := ConfigFile.new(); Prefs.write(c); var l := Keys.now.duplicate(true); Keys.now = Keys.plain(); Prefs.read(c); T.say(Keys.now == l, "the keys are kept and read again"); c.set_value("phim", "map", [KEY_Q, 0]); Keys.now = Keys.plain(); Prefs.read(c); T.say(Keys.now == Keys.plain(), "one key for two in the file: all stay plain"); Keys.now = l; Keys.put()
	push(g, "Run", "Always"); push(g, "Sneak", "Hold"); push(g, "Right Mouse Button", "Bell"); push(g, "Mouse Wheel", "Reversed"); g.close(); h.wait.bell = 0.0; h.vigor = h.full; h.driven = false; h.strike = -1.0; await T.wait(0.2)
	var far: float = w.far; var m := InputEventMouseButton.new(); m.pressed = true; m.button_index = MOUSE_BUTTON_WHEEL_UP; w._unhandled_input(m); T.say(w.far > far, "the wheel is turned round"); w.far = far; m.button_index = MOUSE_BUTTON_RIGHT; w._unhandled_input(m); T.say(h.wait.bell > 0.0, "the right button rings the bell"); T.say(Prefs.runs(), "he always runs"); await T.wait(2.0)
	var z := InputEventKey.new(); z.keycode = KEY_Z; z.physical_keycode = KEY_Z; z.pressed = true; h.busy = false; w._unhandled_input(z); var low := h.low; z.pressed = false; w._unhandled_input(z); T.say(low and not h.low, "he sneaks as long as Z is held")
	g.open(); g.turn("Controls"); for b in g.list.get_children(): if b is Button and b.text == "Reset Controls": b.pressed.emit()
	T.say(Keys.now == Keys.plain() and Prefs.now == Prefs.plain() and Names.of("Đóng  (M)").ends_with("(M)") and "M map" in w.hint.text, "Reset: all as it was made"); g.close()
