class_name PetTrial
extends RefCounted
## Eggs, hatching and the creature that goes with Cai: godot --headless --fixed-fps 30 --path . res://main.tscn -- quest pets res://maps/c01-m03.json
## pets-kho: only what is kept and grown (quick); pets-nha: the nest house of a village and the points (on a map of a village); pets-soi, pets-qua_sat ...: only how this kind follows and fights; pets: everything.
var T: Trial; var w: Node3D; var s: Adventure; var h: Hero; var B: Brood

func ticks(n: int) -> void: for i in n: await w.get_tree().physics_frame
func start() -> Vector3: return Vector3(w.plan.start[0], 0, w.plan.start[1])
func with(kind: String, clan: int, lv: int) -> Pet: s.bag.brood = Brood.fresh(); var d := Brood.born(kind, clan); d.lv = lv; d.full = 100.0; d.team = true; s.bag.level = 50; s.bag.changed.emit(); s.bag.brood.pets.append(d); s.bag.brood.out = 0; B.bring(); return B.pet

func run(t: Trial, only := "") -> void:
	T = t; w = t.w; s = t.s; h = t.h; B = s.brood
	if only in ["", "kho"]: await _book()
	if only in ["", "nha"] and Brood.village(w): await _house()
	if only in ["", "tinh"]: await _bond(); await _settings()
	if only not in ["kho", "nha", "tinh"]: for k: String in Pet.KINDS: if only in ["", k]: await _with_him(k)

func _book() -> void:
	# --- every one of them, grown, is smaller than Cai
	var most := 0.0; var worst := ""; var him := float(h.body.body.meta.get("tall", 1.75)) * h.body.size
	for k: String in Pet.KINDS:
		for c in 11: var a := Cast.beast(k, c); var high: float = a.body.mesh.get_aabb().end.y * a.size * Pet.share(Pet.TOP, k); a.free(); if high > most: most = high; worst = "%s %d" % [k, c]
	T.say(most < him - 0.05, "the tallest that can go with him, %s, is %.2f m high with all its spikes; Cai %.2f" % [worst, most, him])
	# --- the nests of this map
	Spells.peace = true; w.creatures(-1, true); await T.wait(0.1); s.bag.done = {}; B.lay_nests(); var kinds := {}; for b in w.herd.all: kinds[b.kind] = 1
	var small := kinds.keys().any(func(k): return k in Pet.KINDS); T.say(B.nests.size() == (0 if not small else 1 if int(w.plan.get("stage", 1)) < 6 else mini(2, B.nests.size())) , "%d nests lie among %s" % [B.nests.size(), kinds.keys()])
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
	var p: Pet = B.pet; var d: Dictionary = p.data; var tall0 := p.tall; d.full = 10.0; var weak := p.strength(); d.full = 60.0; T.say(weak < p.strength() * 0.7, "a hungry one strikes weaker"); s.bag.goods["vp-thit"] = 2; T.say(B.feed(0, "vp-thit") == "" and d.full == 100.0 and d.xp == 12 and B.feed(0, "vp-thit") != "" and s.bag.count("vp-thit") == 1, "it eats until it is full, and grows by it")
	var seen := [p.skills.size()]; s.bag.level = 50; for q in Pet.WHOLE - 1: B.grow(d, Brood.up_to(d.lv)); seen.append(p.skills.size())
	T.say(d.lv == Pet.WHOLE and seen == [1, 1, 1, 1, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3, 3] and p.tall > tall0 * 1.9, "fifteen levels, skills %s, from %.2f to %.2f m" % [seen, tall0, p.tall]); var big := p.tall; B.grow(d, 99999); T.say(d.lv == Pet.TOP and d.xp == 0 and is_equal_approx(p.tall, big), "it stops at level %d, no bigger than before" % d.lv)
	d.full = 100.0; var was: float = d.full; await T.wait(5.0); T.say(d.full < was - 0.3 and d.full > was - 1.0, "it grows hungry slowly: %.2f in 5 seconds" % (was - d.full)); d.lv = 1; d.xp = 0; p.grow(true); var f: Beast = w.herd.add("linh_xuong", 0, w.herd.here() + Vector2(2, 0)); f.suffer(9999, h.global_position); await T.wait(0.1); T.say(d.xp == 5, "what falls beside it makes it grow")
	# --- the window
	B.open(); await w.get_tree().process_frame; T.say(B.visible and h.busy and w.get_tree().paused, "the window opens"); for q in [["egg", 0], ["pet", 0]]: B.sel = q; B.fill(); await w.get_tree().process_frame
	B.close(); T.say(not h.busy and not w.get_tree().paused, "and shuts"); T.say(B.send(-1) == "" and B.pet == null, "it stays in the nest when he says so"); T.say(B.send(0) == "" and is_instance_valid(B.pet), "and comes again")
	# --- kept and read again
	b.eggs[0].warm = 33.0; d.lv = 6; d.xp = 5; var file := "user://thu-to.json"; s.bag.silent = false; s.bag.save(file); s.bag.silent = true; var c := Bag.load_(file); T.say(c.brood.eggs.size() == 1 and c.brood.eggs[0].warm == 33.0 and c.brood.pets.size() == 1 and c.brood.pets[0].lv == 6 and c.brood.pets[0].xp == 5 and c.brood.out == 0, "kept and read again"); DirAccess.remove_absolute(ProjectSettings.globalize_path(file))
	var odd := Brood.clean({"eggs": [{"kind": "ky_si", "clan": 1}, {"kind": "soi", "clan": 99}, "x", {"kind": "soi", "clan": 2, "warm": 9999}], "pets": [{"kind": "soi", "clan": 1, "lv": 77, "xp": -4, "full": "no"}, 5], "out": 9, "keep": -3}); T.say(odd.eggs.size() == 1 and odd.eggs[0].warm == 100.0 and odd.pets.size() == 1 and odd.pets[0].lv == Pet.TOP and odd.out == 0 and odd.keep == 0 and Brood.clean(null) == Brood.fresh(), "what is wrong in the file is left out")
	B.let_free(0); T.say(b.pets.is_empty() and b.out == -1 and B.pet == null, "it can be let go for good")

## The nest house, the choosing, the three who go along, the points, and that none stands higher than Cai.
func _house() -> void:
	Spells.peace = true; w.herd.clear_all(); h.driven = true; s.bag.brood = Brood.fresh(); s.bag.level = 5; s.bag.goods["vp-dong_vang"] = 0; B.settle(); await T.wait(0.3); T.say(B.house != null, "there is a nest house in " + w.key); if B.house == null: return
	var p := B.house.flat(); var ways: PackedInt32Array = w.roads.spread(Vector2(start().x, start().z), 0.34); var before := p + Vector2(sin(B.house.turn_), cos(B.house.turn_)) * 1.75
	T.say(ways[w.roads.cell(before)] != Way.FAR and ways[w.roads.cell(Vector2(w.plan.exit[0], w.plan.exit[1]))] != Way.FAR, "he can walk to it, and still out of the village: %.1f, %.1f" % [p.x, p.y]); T.say(is_instance_valid(B.keeper), "its keeper stands there")
	if B.keeper: var q := Vector2(B.keeper.position.x, B.keeper.position.z); T.say(range(16).any(func(i): return ways[w.roads.cell(q + Vector2.from_angle(i * TAU / 16) * 1.1)] != Way.FAR) and w.folk.has(B.keeper), "he can talk to them: " + B.keeper.who)
	h.place(Vector3(before.x, 0, before.y)); await T.wait(0.3); T.say(s.near == B.house, "he stands before it: " + (s.label() if s.near else "-")); s.act(); await w.get_tree().process_frame; T.say(B.visible and B.here and B.sel == ["shelf", 0], "it opens"); var b: Dictionary = s.bag.brood
	# --- choosing an egg
	T.say(B.shelf().map(func(e): return e.kind) == Pet.KINDS and B.buy(3) == "" and b.eggs.size() == 1 and b.eggs[0].kind == Pet.KINDS[3], "he chooses one of six, the first for nothing"); T.say(B.buy(0) != "" and b.eggs.size() == 1, "the next one is not"); s.bag.goods["vp-dong_vang"] = B.cost() + 7; T.say(B.buy(0) == "" and b.eggs.size() == 2 and s.bag.count("vp-dong_vang") == 7, "it costs %d" % B.cost())
	# --- the basins keep them warm by the clock
	T.say(B.lay_down(0) == "" and b.eggs.size() == 1 and b.beds[0].kind == Pet.KINDS[3] and B.house.eggs[0] != null, "an egg lies in a basin"); b.beds[0].at -= 300.0; B.tend(); T.say(absf(b.beds[0].warm - 50.0) < 1.0, "five minutes away warm it by %.0f" % b.beds[0].warm); T.say(B.hatch(0, true) != "", "not before its time")
	b.beds[0].at -= 9000.0; B.tend(); T.say(b.beds[0].warm == Brood.need(int(b.beds[0].clan)), "and then it is ripe"); T.say(B.take_up(0) == "" and b.eggs.size() == 2 and not b.eggs[1].has("at") and B.house.eggs[0] == null and B.lay_down(1) == "", "he can take it up and lay it down again")
	# --- three go along, the others stay
	for i in 3: var d := Brood.born("soi", i); d.team = true; b.pets.append(d)
	T.say(B.hatch(0, true) == "" and b.pets.size() == 4 and not b.pets[3].team and b.beds[0] == null, "a fourth hatches and stays"); B.close(); await T.wait(Brood.SHAKES + 0.6); T.say(B.house.stay.any(func(o): return is_same(o.data, b.pets[3])), "it is seen at the house")
	T.say(B.join(3) != "" and B.send(3) != "", "there is no room for it among the three"); T.say(B.send(0) == "" and is_instance_valid(B.pet) and B.join(0) == "" and B.pet == null and b.out == -1 and B.join(3) == "" and B.send(3) == "" and B.pet.kind == Pet.KINDS[3], "he changes one for another"); await T.wait(0.2); T.say(B.house.stay.size() == 3 and not B.house.stay.any(func(o): return is_same(o.data, b.pets[3])), "who goes with him is not at the house too")
	var clash := 0; h.place(start()); for n in 900: await w.get_tree().physics_frame; for o in B.house.stay: clash += int(w.roads.room(o.at) < o.r - 0.12)
	T.say(clash == 0, "those at home walk into nothing"); var o0: Loot = B.house.stay[0]; o0.idle = 99.0; o0.aim = Vector2.INF; o0.at = before; o0._stand(); var side: Vector2 = (o0.at - p).normalized().orthogonal(); h.place(Vector3(o0.at.x + side.x * 0.75, 0, o0.at.y + side.y * 0.75), atan2(-side.x, -side.y)); await T.wait(0.1); T.say(s.near is NestHouse.Home_, "he can speak to one: " + (s.label() if s.near else "-")); var to_: Loot = s.near; s.act(); T.say(B.visible and B.tab == "pet" and is_same(b.pets[B.sel[1]], to_.data), "and its page opens"); B.close()
	# --- none higher than Cai
	var d3: Dictionary = b.pets[3]; for k in 60: d3.full = 100.0; B.grow(d3, 200)
	T.say(d3.lv == 5 and d3.xp == Brood.up_to(5), "Cai is of level 5, so it stops at %d" % d3.lv); s.bag.level = 6; await T.wait(1.2); T.say(d3.lv == 6 and d3.xp == 0, "and goes on when he does: %d" % d3.lv)
	for o in b.pets: o.full = 100.0
	var x1: int = b.pets[1].xp; B.feed_growth(10); T.say(d3.xp == 10 and b.pets[1].xp == x1 + 4 and b.pets[0].xp == 0, "the others of the three learn a little, those at home nothing")
	# --- the points
	B.unlearn(3); var hits := B.pet.strength(); var top := B.pet.top; T.say(Pet.left(d3) == 10 and B.spend(3, 0, 5) == "" and Pet.left(d3) == 5 and B.pet.strength() > hits * 1.2, "ten points at level 6; five in strength: %.2f to %.2f" % [hits, B.pet.strength()]); T.say(B.spend(3, 0, 5) == "" and d3.st[0] == 6 and B.spend(3, 0) != "", "no point goes higher than its level"); T.say(B.spend(3, 1, 9) == "" and B.pet.top > top * 1.2 and Pet.left(d3) == 0 and B.spend(3, 2) != "", "the rest in health: %.0f to %.0f" % [top, B.pet.top])
	B.pet.safe = 0.0; B.pet.life = B.pet.top; B.pet.suffer(10.0, h.global_position); var one := B.pet.top - B.pet.life; B.unlearn(3); T.say(d3.st == [0, 0, 0, 0] and Pet.left(d3) == 10 and is_equal_approx(B.pet.strength(), hits), "and all taken back"); B.spend(3, 2, 6); B.spend(3, 3, 4); B.pet.safe = 0.0; B.pet.life = B.pet.top; B.pet.suffer(10.0, h.global_position); T.say(B.pet.top - B.pet.life < one * 0.9 and B.pet.cool() < Pet.COOL - 0.5, "a thicker hide: %.2f instead of %.2f; quicker: %.1f s" % [B.pet.top - B.pet.life, one, B.pet.cool()])
	# --- kept
	B.lay_down(0); var file := "user://thu-nha.json"; s.bag.silent = false; s.bag.save(file); s.bag.silent = true; var c := Bag.load_(file); DirAccess.remove_absolute(ProjectSettings.globalize_path(file)); T.say(c.brood.beds[0] != null and c.brood.beds[0].at > 1e9 and c.brood.gift and c.brood.pets.size() == 4 and c.brood.pets.map(func(q): return q.team) == [false, true, true, true] and c.brood.pets[3].st == [0, 0, 6, 4], "kept and read again")
	var cheat := Brood.clean({"pets": [{"kind": "soi", "clan": 1, "lv": 40, "st": [9, 9, 9, 9]}, {"kind": "soi", "clan": 1, "lv": 3, "st": [3, 3, 3, 3]}]}, 12); T.say(cheat.pets[0].lv == 12 and cheat.pets[0].st == [0, 0, 0, 0] and cheat.pets[1].st == [0, 0, 0, 0], "a file that says more than there can be is put right")
	s.bag.brood = Brood.fresh(); s.bag.level = 50; B.house.look(); B.bring(); h.driven = false

func _with_him(k: String) -> void:
	var i := Pet.KINDS.find(k); var clan: int = [0, 7, 2, 6, 3, 9][i]; Spells.peace = true; w.herd.clear_all(); s.bag.ally = ""; w.bring_ally(); h.driven = true; h.ills.clear(); h.hp = h.top; h.place(start()); var p := with(k, clan, Pet.WHOLE); await T.wait(0.3)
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
	await T.wait(2.2); T.say(no == "" and p.wait_ > 8.0 and p.used.has(Spells.ELITE[k]) and b.life < had, "its great skill %s%s" % [Spells.ELITE[k], "" if no == "" and b.life < had else ": '%s' wait %.1f gap %.1f lost %.1f" % [no, p.wait_, p.at.distance_to(b.at), had - b.life]]); T.say(p.use() == "" and p.wait_ > 5.0, "not again at once")
	# --- what strikes there strikes it too; it lies down and gets up again
	Spells.peace = true; w.herd.clear_all(); await T.wait(0.3); p.safe = 0.0; p.life = p.top; var e := Spells.mob("howl", p.global_position, p.global_position + Vector3(1, 0, 0)); e.prey = []; e.hurt = 10.0; e.add_to_group("evil"); s.add_child(e); var low := p.top; for n in 96: await w.get_tree().physics_frame; low = minf(low, p.life)
	T.say(p.top - low > 1.0 and not p.down, "a blow of the others reaches it: %.1f of %.0f" % [p.top - low, p.top])
	p.safe = 0.0; p.suffer(99999.0, h.global_position); await T.wait(1.0); T.say(p.down and p.use() != "", "it lies down"); h.place(Vector3(p.at.x + 1.0, 0, p.at.y)); await T.wait(Pet.LIES * 0.5 + 1.0); T.say(not p.down and p.life >= p.top * 0.49, "and gets up again, sooner with him beside it")
	# --- the strongest there can be: level 50, every point in strength and swiftness
	p = with(k, clan, Pet.TOP); p.data.st = [50, 0, 0, 48]; p.grow(true); h.place(start()); p.come(); b = T.lone("linh_xuong", 2); b.top = 99999.0; b.life = b.top; T.facing(b, 3.5); Spells.peace = false; t = 0.0; p.dealt = 0.0
	while t < 30.0: await w.get_tree().physics_frame; t += 1 / 60.0; b.stun = 999.0; b.mood = "hunt"; h.hp = h.top; p.data.full = 100.0
	T.say(p.dealt / t < full * 0.36 and p.dealt / t > each, "level 50, all in strength and swiftness: %.0f%% of what Cai does" % (100.0 * p.dealt / t / full)); Spells.peace = true; w.herd.clear_all()
	# --- the smallest of them can do it too
	p = with(k, clan, 1); h.place(start()); p.come(); b = T.lone("linh_xuong", 2); b.top = 99999.0; b.life = b.top; T.facing(b, 3.5); Spells.peace = false; t = 0.0
	while t < 14.0: await w.get_tree().physics_frame; t += 1 / 60.0; b.stun = 999.0; b.mood = "hunt"; h.hp = h.top
	T.say(p.dealt > 0 and p.dealt / t < full * 0.09, "just hatched, %.2f m high, it already helps: %.1f a second" % [p.tall, p.dealt / t]); Spells.peace = true; w.herd.clear_all(); s.bag.brood = Brood.fresh(); B.bring()

func _on(a: Actor) -> int: return a.worn.keys().filter(func(q): return str(q).begins_with("yp_")).size()
func key(k: int) -> void:      # pressed as a frame begins, as a real one is
	await w.get_tree().process_frame; var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = true; Input.parse_input_event(e); for n in 5: await w.get_tree().process_frame
	var u := e.duplicate(); u.pressed = false; Input.parse_input_event(u); await w.get_tree().process_frame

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
	await key(KEY_ESCAPE); await T.wait(0.4); T.say(not h.busy and not B.bond.keeps() and w.is_inside_tree(), "Esc lets it be")
	B.bond.open(); await key(KEY_1); await T.wait(4.5); T.say(B.bond.strokes == 1 and d.bond == Bond.STROKE and not h.busy and p.visit == Vector2.INF, "he strokes it: fondness %.0f" % d.bond); await B.bond.stroke(); T.say(d.bond == Bond.STROKE, "twice at once counts once")
	d.full = 20.0; bag.goods["vp-thit"] = 1; await B.bond.feed("vp-thit"); T.say(d.full > 40.0 and bag.count("vp-thit") == 0 and d.bond == Bond.STROKE + Bond.HAND and not h.busy, "it eats from his hand: %.0f, fondness %.0f" % [d.full, d.bond]); var s0 := p.strength(); d.bond = 100.0; T.say(absf(p.strength() / s0 - 1.1 / (1.0 + 0.001 * 14.0)) < 0.01 and Bond.called(d) == "Một lòng", "of one heart it strikes harder")
	B.let_free(0); T.say(bag.count("yp-lung_vua") == 1, "it goes, its cover stays"); s.bag.brood = Brood.fresh(); B.bring()

## The settings, in the middle of the map.
func _settings() -> void:
	var g: Setting = w.setting; await key(KEY_F10); T.say(g.is_open() and w.get_tree().paused, "F10: the settings, and the game stands still"); var was: float = Sound.level["Nhac"]; var sl: HSlider = g.rows.find_child("Nhac", true, false); sl.value = 0.35; T.say(absf(Sound.level["Nhac"] - 0.35) < 0.001, "the music is turned down"); Sound.put_level("Nhac", was)
	await key(KEY_ESCAPE); T.say(not g.is_open() and not w.get_tree().paused and w.is_inside_tree(), "Esc shuts them and leaves him on the map"); g.cog.pressed.emit(); T.say(g.is_open(), "the cogwheel opens them too"); await key(KEY_F10); T.say(not g.is_open(), "F10 shuts them")
	s.pack.open(); await key(KEY_F10); T.say(g.is_open(), "over the bag too"); await key(KEY_F10); T.say(not g.is_open() and w.get_tree().paused == s.pack.visible, "and the bag is as it was"); s.pack.close(); T.say(not w.get_tree().paused, "the game goes on")
