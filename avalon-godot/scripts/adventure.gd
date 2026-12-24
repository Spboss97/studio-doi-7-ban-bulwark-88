class_name Adventure
extends Node3D
## What makes a walk through the map a game: the king who guards it, chests and lost weapons, what the fallen leave behind, the bag and the bars. The crowd of creatures itself is Herd's.
## A map may say where things lie (maps/*.json): "king": [x, z] or "boss", "loot": [[what, x, z, turn, [what is in it] or luck], ...]. If it says nothing, they are hidden by the same rule on every map: always at the same places.

const REACH := 1.15                            # what is counted (coins, ore) comes to him from here
const XP := 14
var world: Node3D; var hero: Hero; var hud := Hud.new(); var pack := BagUi.new(); var party := Party.new(); var settings := Settings.new(); var trade := Trade.new(); var chart := Chart.new(); var shop := Shop.new(); var brood := Brood.new(); var bag: Bag; var foes: Array[Foe] = []; var boxes: Array[Loot] = []; var near: Loot; var rng := RandomNumberGenerator.new(); var unsaved := -1.0; var met := {}; var gone := 0.0; var chapter := 1; var key := ""; var way: Way; var laid := []

func begin(w: Node3D, h: Hero, plan: Dictionary, playing: bool, real: bool) -> void:      # real: a person plays, so his bag is read and kept
	world = w; hero = h; hero.add_to_group("cai"); rng.randomize(); chapter = int(plan.get("chapter", 1)); key = str(plan.get("name", "")) + ":"; Spells.peace = not playing
	if not playing: rng.seed = 7
	bag = Bag.load_() if real else Bag.fresh(); bag.silent = not real; Called.now = bag.called; hero.carry(bag); bag.changed.connect(func(): unsaved = 1.0)
	if real and not bag.done.has(Memory.key(10)) and Legend.of(world.key).is_empty():      # Elen is not among the people until the Nameless King has fallen: she stands behind his throne
		for f in world.folk.filter(func(q): return q.id == "elen"): world.folk.erase(f); f.queue_free()
	if real: Again.tell(world.key, world.folk, bag.done)      # Mari and Nesta, when he comes back to Lullwave
	Fx.land = Land.picture(); Fx.land_box = Vector4(Land.X0 - Land.STEP / 2, Land.Z0 - Land.STEP / 2, 1.0 / (Land.NX * Land.STEP), 1.0 / (Land.NZ * Land.STEP)); Fx.floor_ = Land.floor_at
	add_child(hud.begin(hero)); add_child(pack.begin(hero)); add_child(party.begin(self)); add_child(settings.begin(self)); add_child(brood.begin(self)); hero.fallen.connect(func(): gone = 3.2; hud.shout("Cai gục xuống. Tiếng chuông gọi anh về trại.", 2.4))
	var land := int(plan.get("land", plan.get("chapter", 1))); chapter = land; var seat: Array = plan.king if plan.get("king") else plan.boss if plan.get("boss") else []; way = world.herd.way; world.herd.fell.connect(_spoils); world.herd.fell.connect(fought)
	var alone := OS.get_environment("TRUMPHU"); if alone: seat = []      # only this rival, near the start: to try him out (Dau-trum-phu.bat)
	if seat: var f := Foe.make(11 if land == 10 and not plan.get("king") else land, Vector2(seat[0], seat[1]), hero, world.herd); f.facing = float(plan.get("boss_face", f.facing)); add_child(f); f.fallen.connect(_spoils); foes.append(f); world.herd.big.append(f); hud.king = f
	var i := 0; laid = plan.loot if plan.has("loot") else _hide(plan)
	for q in laid: _lay(q, key + str(i)); i += 1
	if not plan.has("secret") or plan.secret: _secrets(plan)
	world.herd.reach = way.spread(Vector2(plan.exit[0], plan.exit[1]), 0.36)
	var r := clampi(int(alone), 1, 10) if alone else int(Rival.HOMES.get(world.key, 0)); if r > 0: rival(r, _den(plan, 7.0 if alone else 0.0))
	if alone and not real: _ready_for(r)
	add_child(trade); trade.begin(self); _grow(plan); if not "hai" in world.words(): world.lawn.clear()
	if real and bag.called == "" and world.key != "mo-dau-song-ru" and not Prologue.wanted() and OS.get_environment("CHUP") == "": _unnamed.call_deferred()
	add_child(shop.begin(self)); add_child(chart); chart.begin(self); bag.done["den"] = maxi(chapter, int(bag.done.get("den", 1)))

## Who comes past the fishing village without a name is asked for one here: nobody goes on without.
func _unnamed() -> void: await get_tree().create_timer(0.8).timeout; Called.open(world, bag, "Anh không nhớ tên mình. Mọi người sẽ gọi anh là gì?", [hero.body])

## Whoever only tries out a side boss comes as strong as he would be by that chapter.
func _ready_for(n: int) -> void:
	bag.level = 1 + 2 * (n - 1); var fine := clampi(n / 2, 0, 4)
	var hand := "kiem"; for a in OS.get_cmdline_user_args(): if a.begins_with("tay="): hand = a.substr(4)      # tay=thuong, nang, dao, cung: a trial with another kind of weapon
	for place in Items.PLACES:
		var of := Items.of_rank(mini(fine, 3), [place]) if place != "vk" else Items.of_rank(fine, ["vk"]).filter(func(k): return Gear.kind_of(k) == hand)
		for r in range(fine - 1, -1, -1): if place == "vk" and of.is_empty(): of = Items.of_rank(r, ["vk"]).filter(func(k): return Gear.kind_of(k) == hand)
		if of: bag.add(of[n % of.size()], false); bag.wear(bag.things.size() - 1)
	bag.goods["vp-thuoc_mau"] = 5; hero.carry(bag); hero.hp = hero.top

## Everything a chapter can give him: its relic and its charm, which ring together, the best of the other six places, and all of it heated as often as one can by then.
func full_gear(n: int) -> void:
	_ready_for(n); var fine := 2 if n < 4 else 3
	for place in Items.PLACES:
		var id := "vk-" + String(Items.RES[n - 1][1]) if place == "vk" else "tb-" + String(Items.RES[n - 1][0]) if place == "phu" else ""
		var r := fine
		while id == "" and r >= 0: var of := Items.of_rank(r, [place]); r -= 1; id = of[n % of.size()] if of else ""
		if id == "": continue
		bag.add(id, false); bag.things[-1].forge = clampi((n + 1) / 3, 0, 3); bag.wear(bag.things.size() - 1)
	hero.carry(bag); hero.hp = hero.top

func rival(n: int, at: Vector2) -> Rival: var f := Rival.of(n, at, hero, world.herd); add_child(f); f.fallen.connect(_spoils); foes.append(f); world.herd.big.append(f); return f

## Where the side boss waits: where the map says it ("rival": [x, z]), or the widest place off the way that is far from where Cai comes in and from where he goes out. close: about so far from the start instead.
func _den(plan: Dictionary, close := 0.0) -> Vector2:
	if plan.get("rival") and close == 0.0: return Vector2(plan.rival[0], plan.rival[1])
	var r := RandomNumberGenerator.new(); r.seed = hash(key + "phu"); var a := Vector2(plan.start[0], plan.start[1]); var b := Vector2(plan.exit[0], plan.exit[1]); var best := a.lerp(b, 0.5); var most := -INF
	for k in 1500:
		var p := Vector2(way.x0 + r.randf() * way.nx * Way.CELL, way.z0 + r.randf() * way.nz * Way.CELL); var room := way.room(p); if room < 0.9 or world.herd.reach[way.cell(p)] == Way.FAR or Land.deck(p.x, p.y) > -9 or not Hero.dry(p): continue
		var worth := minf(room, 3.0) * 3.0 + (minf(p.distance_to(a), 14.0) + minf(p.distance_to(b), 7.0) * 0.6 + minf(world.off(p), 7.0) * 1.6 if close == 0.0 else -2.0 * absf(p.distance_to(a) - close)); if foes.any(func(f): return f.home.distance_to(p) < 9.0): worth -= 20.0
		if worth > most: most = worth; best = p
	return best

## Where things are hidden when the map does not say it: chests with their back to something, a weapon where fighters lie, gear and herbs beside the ways, barrels near the camp.
func _hide(plan: Dictionary) -> Array:
	var out := []; var r := RandomNumberGenerator.new(); r.seed = hash(key); var stage := int(plan.get("stage", 1)); var land := int(plan.get("land", 1)); var reach: PackedInt32Array = world.herd.reach; var start := Vector2(plan.start[0], plan.start[1]); var used := [start, Vector2(plan.exit[0], plan.exit[1])]; for f in world.folk: used.append(Vector2(f.position.x, f.position.z))
	var find := func(low: float, high: float, apart: float, from_: float, near_: Array) -> Vector2:      # a spot with that much room, that far from the start and from what is hidden already
		for k in 900:
			var p := Vector2(way.x0 + r.randf() * way.nx * Way.CELL, way.z0 + r.randf() * way.nz * Way.CELL); if near_ and k < 500: p = near_[k % near_.size()] + Vector2.from_angle(r.randf() * TAU) * r.randf_range(0.8, 1.7)
			var room := way.room(p); if room < low or room > high or reach[way.cell(p)] == Way.FAR or p.distance_to(start) < from_ or Land.deck(p.x, p.y) > -9 or Land.depth(p.x, p.y) > 0.02: continue
			var d := apart * (1.0 - k / 1400.0); if used.all(func(q): return q.distance_to(p) > d): used.append(p); return p
		return Vector2.INF
	var turn := func(p: Vector2) -> float: var o := way.out(p); return rad_to_deg(atan2(o.x, o.y)) + r.randf_range(-12, 12)
	var where := func(kinds: Array) -> Array: return plan.things.filter(func(q): return q[0] in kinds).map(func(q): return Vector2(q[1], q[2]))
	var better := 1 + int(land > 3) + int(land > 6)
	for q in plan.things: if q[0] == "chest": out.append(["vp-ruong_go", q[1], q[2], q[3] if q.size() > 3 and q[3] != null else 0.0, better]); used.append(Vector2(q[1], q[2]))      # the maps have some of their own
	var boxes_ := ["vp-ruong_go", "vp-ruong_go", "vp-ruong_sat"] if stage < 7 else ["vp-ruong_go", "vp-ruong_sat", "vp-ruong_vang"]
	if stage == 10: boxes_ = ["vp-ruong_sat", "vp-ruong_vang"]
	for id in boxes_: var p: Vector2 = find.call(0.62, 0.95, 7.0, 6.0, []); if p != Vector2.INF: out.append([id, p.x, p.y, turn.call(p), better + ["vp-ruong_go", "vp-ruong_sat", "vp-ruong_vang"].find(id)])
	var graves: Array = where.call(["sword_grave", "weapon_rack", "horse_bones", "skull_pile", "grave", "dummy", "banner"])
	for k in 1 + int(r.randf() < 0.5): var p: Vector2 = find.call(0.4, 1.5, 4.0, 3.0, graves); if p != Vector2.INF: out.append([Items.roll(r, better, "vk", land), p.x, p.y])
	for k in 1 + int(r.randf() < 0.4): var p: Vector2 = find.call(0.4, 1.5, 4.0, 3.0, []); if p != Vector2.INF: out.append([Items.roll(r, better, "", land), p.x, p.y])
	for id in ["vp-chia_khoa", "vp-thao_duoc", "vp-nam_dem", "vp-thao_duoc", "vp-thuoc_mau", "vp-manh_chuong"]: var p: Vector2 = find.call(0.35, 0.8, 3.0, 4.0, []); if p != Vector2.INF: out.append([id, p.x, p.y])
	var camp: Array = where.call(["crates", "barrels", "tent", "stall", "house", "cart", "well", "stilt_hut", "mine_cart", "haystack"])
	for k in 6: var p: Vector2 = find.call(0.34, 0.8, 1.6, 2.0, camp); if p != Vector2.INF: out.append([["vp-thung", "vp-chum"][k % 2], p.x, p.y, r.randf() * 360.0])
	return out

## The chests nobody sees from the way: three to five on a map. Every spot that can be reached is judged by how far it is from the way, from where he comes in and goes out, and by how much stands round it; the harder to find, the better what is in it.
var secrets: Array[Loot] = []
## A chest stops feet: may it stand here? Not where it shuts the way out, or the way to another chest. If it may, both grids know of it from now on.
func _stands(p: Vector2) -> bool:
	var r: Way = world.roads; var land := r.land.duplicate(); var air := r.air.duplicate(); r.block(p, 0.5); var far := r.spread(Vector2(world.plan.start[0], world.plan.start[1]), 0.34); var ok := far[r.cell(Vector2(world.plan.exit[0], world.plan.exit[1]))] != Way.FAR
	for q in [p] + boxes.filter(func(b): return not b.breaks()).map(func(b): return Vector2(b.to.x, b.to.z)):
		if not ok: break
		ok = range(32).any(func(i): return far[r.cell(q + Vector2.from_angle(i * TAU / 16) * (0.95 if i < 16 else 1.25))] != Way.FAR)
	if ok: way.block(p, 0.5)
	else: r.land = land; r.air = air
	return ok
func _secrets(plan: Dictionary) -> void:
	var r := RandomNumberGenerator.new(); r.seed = hash(key + "an"); var stage := int(plan.get("stage", 1)); var a := Vector2(plan.start[0], plan.start[1]); var b := Vector2(plan.exit[0], plan.exit[1]); var spots := []; var walk: PackedInt32Array = world.walked
	for k in 2500:
		var p := Vector2(way.x0 + r.randf() * way.nx * Way.CELL, way.z0 + r.randf() * way.nz * Way.CELL); var room := way.room(p); if room < 0.66 or room > 1.5 or walk[way.cell(p)] == Way.FAR or p.distance_to(a) < 5.0 or p.distance_to(b) < 2.5 or world.off(p) < 1.6 or Land.deck(p.x, p.y) > -9 or Land.depth(p.x, p.y) > 0.02 or not Hero.dry(p): continue
		var shut := 0; for i in 12: if way.room(p + Vector2.from_angle(i * TAU / 12) * 1.7) < 0.15: shut += 1
		spots.append([minf(world.off(p), 9.0) / 9.0 * 0.45 + shut / 12.0 * 0.25 + minf(p.distance_to(a), 22.0) / 22.0 * 0.18 + minf(p.distance_to(b), 14.0) / 14.0 * 0.12, p])
	spots.sort_custom(func(x, y): return x[0] > y[0]); var used := boxes.filter(func(q): return not q.breaks()).map(func(q): return Vector2(q.to.x, q.to.z)); for f in foes: used.append(f.home)
	if plan.has("hidden"): _corner(plan, r); return
	var small := []
	for q in laid: if not String(q[0]).contains("ruong"): small.append(Vector2(q[1], q[2]))      # a chest must not stand before something that lies there
	var n := 0
	for hard in [3, 2, 1] + ([2] if stage >= 4 else []) + ([1] if stage >= 8 else []):
		for k in range(int(spots.size() * [0.0, 0.45, 0.18, 0.0][hard]), spots.size()):      # the best spot for the best chest, then the next that is far enough from the others
			var p: Vector2 = spots[k][1]; if used.any(func(q): return q.distance_to(p) < 5.0) or small.any(func(q): return q.distance_to(p) < 1.7) or not world.free_at(p, 0.5) or not _stands(p): continue
			used.append(p); var o := way.out(p); var name_ := key + "an%d" % n; n += 1; var c := Loot.chest(["vp-ruong_go", "vp-ruong_sat", "vp-ruong_vang"][hard - 1], Vector3(p.x, 0, p.y), atan2(o.x, o.y), _treasure(hard), name_); c.secret = hard; c.set_meta("hidden", spots[k][0]); add_child(c); boxes.append(c); secrets.append(c)
			world.solid(c.to, c.turn_, Vector2(0.86, 0.56)); if bag.done.has(name_): c.holds = []; c.open()
			break
	if n and not bag.silent: get_tree().create_timer(2.0).timeout.connect(func(): hud.tell("Nơi này giấu %d rương ẩn, đã tìm được %d" % [n, _found()], "vp-chia_khoa"))
## A hidden map has one, and a rich one: in the corner where most stands round it, far from the other chests and from both mouths (whose key E it must not take), best of all where something tall hides it from the viewer.
func _corner(plan: Dictionary, r: RandomNumberGenerator) -> void:
	var walk: PackedInt32Array = world.walked; var doors := [Vector2(plan.start[0], plan.start[1]), Vector2(plan.exit[0], plan.exit[1])]; var others: Array = laid.map(func(q): return [Vector2(q[1], q[2]), 2.6 if String(q[0]).contains("ruong") else 1.7]) + world.folk.map(func(f): return [Vector2(f.position.x, f.position.z), 2.6]); var spots := []; var e := Land.EDGE; var chests: Array = [Vector2(99, 99)] + laid.filter(func(q): return String(q[0]).contains("ruong")).map(func(q): return Vector2(q[1], q[2]))
	for k in 4000:
		var p := e.position + Vector2(r.randf(), r.randf()) * e.size; var room := way.room(p); var gate: float = doors.map(func(q): return p.distance_to(q)).min()
		if room < 0.55 or room > 1.5 or walk[way.cell(p)] == Way.FAR or gate < 3.0 or Land.deck(p.x, p.y) > -9 or Land.depth(p.x, p.y) > 0.02 or not Hero.dry(p) or others.any(func(q): return p.distance_to(q[0]) < q[1]): continue
		var shut := 0; for i in 12: if way.room(p + Vector2.from_angle(i * TAU / 12) * 1.6) < 0.15: shut += 1
		var veil := int(way.room(p + Vector2(0, 1.5)) < 0.15) + int(way.room(p + Vector2(0, 2.2)) < 0.15); spots.append([minf(shut, 8) / 8.0 * 0.4 + minf(world.off(p), 5.0) / 5.0 * 0.25 + minf(gate, 9.0) / 9.0 * 0.2 + veil * 0.075 + minf(chests.map(func(q): return p.distance_to(q)).min(), 7.0) / 7.0 * 0.3, p])
	spots.sort_custom(func(x, y): return x[0] > y[0])
	for s in spots:
		var p: Vector2 = s[1]; if not world.free_at(p, 0.5) or not _stands(p): continue
		var o := way.out(p); var c := Loot.chest("vp-ruong_vang", Vector3(p.x, 0, p.y), atan2(o.x, o.y), _riches(4, 2), key + "an0"); c.secret = 3; c.set_meta("hidden", s[0]); add_child(c); boxes.append(c); secrets.append(c); world.solid(c.to, c.turn_, Vector2(0.86, 0.56))
		if bag.done.has(c.key): c.holds = []; c.open()
		break
	if secrets and not bag.silent: get_tree().create_timer(2.0).timeout.connect(func(): hud.tell("Trong góc khuất nào đó có một rương quý" if _found() == 0 else "Rương quý ở đây đã mở rồi", "vp-chia_khoa"))
## Every chest of a hidden map holds more and better than one of its kind on a main map (3 pieces at most there, 2 in the best of its hidden ones). many: pieces of gear, no two alike; fine: how many of them are at least of the fourth rank.
func _riches(many: int, fine: int) -> Array:
	var got := []
	for k in 400:
		if got.size() >= many: break
		var id := _roll(6); if not id in got and (got.size() >= fine or Items.rank(id) >= 3): got.append(id)
	return ["vp-tui_vang", "vp-tui_vang", "vp-manh_chuong", "vp-quang_sao"] + got
func _found() -> int: return secrets.filter(func(q): return bag.done.has(q.key)).size()
func _treasure(hard: int) -> Array:
	var out := ["vp-tui_vang", "vp-manh_chuong"]; if hard > 1: out.append("vp-quang_sao")
	for k in 2 if hard == 3 else 1: out.append(_roll(3 + hard))
	return out
func _roll(luck: int) -> String: return Items.roll(rng, luck, "", chapter, bag.things.map(func(t): return t.id))

func fits(p: Vector2) -> bool: return Hero.dry(p) and world.free_at(p, 0.22)

func _lay(q: Array, name_: String) -> void:
	var at := Vector3(q[1], 0, q[2]); var turn := deg_to_rad(float(q[3])) if q.size() > 3 else 0.0
	if Items.ALL.has(q[0]) or Items.GOODS.has(q[0]):      # it lies there until he takes it
		if not bag.done.has(name_): var l := Loot.drop(q[0], at, at); l.key = name_; l.from = l.to; add_child(l)
		return
	if not q[0] in ["vp-thung", "vp-chum"] and not _stands(Vector2(at.x, at.z)): return
	var holds: Array = q[4] if q.size() > 4 and q[4] is Array else _fill(q[0], int(q[4]) if q.size() > 4 else 0); var b := Loot.chest(q[0], at, turn, holds, name_); add_child(b); boxes.append(b)
	if b.breaks(): b.broken.connect(_open)
	else:
		world.solid(b.to, turn, Vector2(0.86, 0.56)); if bag.done.has(name_): b.holds = []; b.open()

func _fill(box: String, luck: int) -> Array:      # what is in it when the map does not say
	if box in ["vp-thung", "vp-chum"]: return [["vp-dong_vang", "vp-thao_duoc", "vp-nam_dem", "vp-dong_vang", "vp-thuoc_mau", "vp-manh_chuong", _roll(0), Craft.herb(chapter, rng), Craft.herb(chapter, rng), Craft.herb(chapter, rng)][rng.randi() % 10]]
	if world.plan.has("hidden"): return _riches(4 if box == "vp-ruong_vang" else 3, 0 if box == "vp-ruong_go" else 1)
	var out := ["vp-tui_vang"]; var good: bool = rng.randf() < [0.35, 0.50, 1.0, 1.0][clampi(luck, 0, 3)]      # a plain chest has a piece of gear every other time, an iron one always one, a golden one often two
	if good: out.append(_roll(luck))
	else: out.append("vp-thuoc_mau")
	if luck > 2 and rng.randf() < 0.55: out.append(_roll(luck))
	if rng.randf() < 0.6 + 0.13 * luck: out.append("vp-manh_chuong")
	if rng.randf() < 0.25 + 0.2 * luck: out.append("vp-quang_sao")
	out.append(Craft.herb(chapter, rng)); if luck > 1: out.append(Craft.ore(chapter, rng))
	if luck > 2 and rng.randf() < 0.35: out.append("vp-da_may")
	if luck > 2 and rng.randf() < 0.10: out.append("vp-an_tho")
	return out

func _spoils(f: Node3D) -> void:      # what the fallen leave: a king much, one of the crowd little and not always
	if f is Foe: brood.boss_fell(f)
	if f is Rival: _prize(f); return
	var king: bool = f is Foe; var n: int = 200 if king else 4 + f.clan / 2; var out := []
	var own_ore := "vp-qu_%02d" % clampi(chapter, 1, 10)
	if king: out = ["vp-tui_vang", "vp-tui_vang", "vp-manh_chuong", "vp-manh_chuong", "vp-quang_sao", "vp-quang_sao", "vp-thuoc_lon", "vp-chia_khoa", own_ore, own_ore, own_ore, "vp-da_may", "vp-an_tho", _relic(f.throne) if f.throne < 11 else _relic(1 + rng.randi() % 9), _roll(3)]
	else:
		if rng.randf() < 0.45: out.append("vp-dong_vang")
		if rng.randf() < 0.12: out.append(["vp-manh_chuong", "vp-quang_sao"][rng.randi() % 2])
		if rng.randf() < 0.12: out.append(["vp-thao_duoc", "vp-nam_dem", "vp-thuoc_mau", "vp-thuoc_giai", "vp-thuoc_xanh", "vp-da_kinh", "vp-cuon_giay"][rng.randi() % 7])
		if rng.randf() < 0.03: out.append("vp-chia_khoa")
		if rng.randf() < 0.22: out.append(Craft.herb(chapter, rng))
		if rng.randf() < (0.16 if f.clan >= 6 else 0.05): out.append(Craft.ore(chapter, rng))
		if rng.randf() < 0.14: out.append(Craft.food(f, chapter, rng))
		if rng.randf() < (0.03 if f.clan >= 6 else 0.012): out.append("vp-da_may" if rng.randf() < 0.4 else "vp-dau_toi")
		if trade.carries() and rng.randf() < 0.35: out.append(trade.carries())
		if rng.randf() < (0.14 if f.clan >= 6 else 0.08): out.append(_roll(2 if f.clan >= 6 else 1))
	scatter(out, f.global_position, not king); _xp(n); if not king: hero.gifts.on("kill", f)
	if king and f.throne != 11: _recall(chapter)      # the Gatekeeper keeps no shard: the last bell rings in the Black Castle
	if not king and f.clan == 3 and f.global_position.distance_to(hero.global_position) < 6.0: var s := Spells.clan(3, f.global_position, f.global_position); s.prey = [hero]; s.hurt = f.harm; s.add_to_group("evil"); add_child(s)      # the ash clan burns once more when it falls

func _recall(n: int) -> void:      # the bell of this chapter rings again: one shard of the lost night comes back, the first time only
	var k := Memory.key(n); if bag.done.has(k): return
	bag.done[k] = 1; unsaved = 1.0; if n <= Memory.LINES.size(): var m := Memory.new(); add_child(m); m.tell(n)

func _prize(f: Rival) -> void:      # a rival: the first time what he kept, later only gold and ore and something by chance
	var first: bool = not bag.done.has(f.name); var out := ["vp-tui_vang", "vp-quang_sao", "vp-quang_sao", "vp-thuoc_mau", "vp-qu_%02d" % clampi(chapter, 1, 10), Craft.ore(chapter, rng), Craft.herb(chapter, rng)]
	if first: bag.done[String(f.name)] = 1; unsaved = 1.0; out += [Rival.SPOILS[f.who - 1], "vp-manh_chuong", "vp-tui_vang", "vp-chia_khoa", Craft.ore(chapter, rng), "vp-da_may"]
	else: out.append(_roll(1 + int(f.who > 3) + int(f.who > 7)))
	scatter(out, f.global_position); _xp((90 + 12 * f.who) if first else 45 + 6 * f.who); hud.shout("%s đã yên nghỉ" % f.tag.text, 2.4)

func _relic(throne: int) -> String:      # one of the king's own that he does not have yet, as long as there is one
	var two := ["vk-" + String(Items.RES[throne - 1][1]), "tb-" + String(Items.RES[throne - 1][0])]
	for r in two: if not bag.things.any(func(t): return t.id == r): return r
	return _roll(3)

func scatter(ids: Array, at: Vector3, brief := false) -> void:      # brief: what nobody takes is gone after a while
	var n := ids.size(); var a0 := rng.randf() * TAU
	for i in n:
		var a := a0 + TAU * i / n; var r := 0.55 + 0.09 * n; var p := at
		for k in 9:      # nearer and nearer to who left it, then towards Cai: never where nobody can fetch it
			p = at + Vector3(sin(a), 0, cos(a)) * r if k < 5 else at.lerp(hero.global_position, (k - 4) * 0.25); r *= 0.6; var q := Vector2(p.x, p.z)
			if Hero.dry(q) and way.room(q) > 0.3 and world.walked[way.cell(q)] != Way.FAR: break
		var l := Loot.drop(ids[i], at + Vector3(0, 0.6, 0), p); if brief and not l.gear(): l.stays = 75.0
		add_child(l)

func _xp(n: int) -> void: if bag.gain(n): Sound.flat("cap"); hud.shout("Cấp %d" % bag.level, 1.6); hero.heal(hero.top); hero.vigor = hero.full; hero.ills.put("manh"); hero.cast(Spells.shine(hero.global_position, Color("ffd070"), 1.2))

func _open(b: Loot) -> void:
	for l in b.open(): add_child(l)
	Sound.at("vo" if b.breaks() else "ruong", b.to); if b.secret: Sound.flat("bi-mat")
	if b.secret: bag.done[b.key] = 1; hud.shout("Tìm thấy rương ẩn  %d / %d" % [_found(), secrets.size()], 1.8)
	if not b.breaks(): bag.done[b.key] = 1; unsaved = 1.0; hero.cast(Spells.shine(b.to, Color("ffcf70"), 0.8))

func act() -> bool:      # what E does here when nobody is there to talk to
	if brood.bond.keeps(): return true
	if near == null and brood.bond.near(): brood.bond.open(); return true
	if near == null or hero.down or hero.strike >= 0: return false
	var l := near; near = null
	if l.is_box():
		if not l.secret and l.id in ["vp-ruong_sat", "vp-ruong_vang"] and not bag.take("vp-chia_khoa"): hud.tell("Rương khóa. Cần một chìa khóa.", "vp-chia_khoa"); Sound.at("khoa", l.to); return true
		hero.pick_up(); _open(l); return true
	if l is Nest: brood.pick(l); return true
	hero.pick_up(); (_gather(l) if l.wild else _take(l)); return true

## What grows wild on the map: the herbs of this land, a few of each, off the way and near what grows already. Whatever he gathers is there again after ten minutes.
const AGAIN := 600.0
var garden: Array[Loot] = []; var beds := []      # beds: where something grows, also while it is gathered
func _grow(plan: Dictionary) -> void:
	var r := RandomNumberGenerator.new(); r.seed = hash(key + "hai"); var a := Vector2(plan.start[0], plan.start[1]); var b := Vector2(plan.exit[0], plan.exit[1]); var used := boxes.map(func(q): return Vector2(q.to.x, q.to.z)); var n := 0; var near_: Array = plan.things.filter(func(q): return Craft.GREEN.any(func(k): return String(q[0]).contains(k))).map(func(q): return Vector2(q[1], q[2]))
	for f in foes: used.append(f.home)
	for t in trade.bells: used.append(t.wake)
	for f in world.folk: used.append(Vector2(f.position.x, f.position.z))
	var grows: Array = Craft.garden(chapter, int(plan.get("stage", 1)), r); if plan.get("city"): grows = grows.slice(0, 3)      # people tread the squares: little grows there
	for id in grows:
		for k in 500:
			var p := Vector2(way.x0 + r.randf() * way.nx * Way.CELL, way.z0 + r.randf() * way.nz * Way.CELL); if near_ and k < 300: p = near_[r.randi() % near_.size()] + Vector2.from_angle(r.randf() * TAU) * r.randf_range(0.7, 1.6)
			if way.room(p) < 0.3 or world.walked[way.cell(p)] == Way.FAR or p.distance_to(a) < 2.5 or p.distance_to(b) < 2.0 or Land.deck(p.x, p.y) > -9 or Land.depth(p.x, p.y) > 0.02 or not Hero.dry(p) or used.any(func(q): return q.distance_to(p) < 1.8) or world.folk.any(func(f): return Vector2(f.position.x, f.position.z).distance_to(p) < 2.9): continue      # not beside who has something to tell: E is for him
			used.append(p); beds.append(p); var name_ := key + "hai%d" % n
			if Time.get_unix_time_from_system() - float(bag.done.get(name_, 0)) > AGAIN: sprout(id, p, r.randf() * TAU, name_)
			break
		n += 1
func sprout(id: String, p: Vector2, turn: float, name_: String) -> void: var l := Loot.growing(id, Vector3(p.x, 0, p.y), turn, name_); add_child(l); garden.append(l); world.part(p, 0.36)
func _gather(l: Loot) -> void:
	garden.erase(l); l.take(hero); bag.done[l.key] = int(Time.get_unix_time_from_system()); unsaved = 1.0; var id := l.id; var n := 1 if id.begins_with("vp-co_") or id.begins_with("vp-qu_") else 1 + rng.randi() % 3
	for i in n - 1: bag.add(id)
	get_tree().create_timer(0.24).timeout.connect(func(): _have(id))

func _take(l: Loot) -> void:
	l.take(hero); if l.has_meta("nv"): world.errand.got(l.get_meta("nv")); return      # what a side quest looks for
	if l.key: bag.done[l.key] = 1; unsaved = 1.0
	var id := l.id; get_tree().create_timer(0.24).timeout.connect(func(): _have(id))      # by then it may be gone itself

func _have(id: String) -> void:
	Sound.flat("vang" if id in ["vp-dong_vang", "vp-tui_vang"] else "bao" if Items.ALL.has(id) and Items.rank(id) >= 3 else "nhat")
	if Items.ALL.has(id):
		var bare := not bag.worn.has(Items.place(id)); bag.add(id); Sound.flat("mac" if bare else "nhat"); hud.tell(("Đã trang bị: " if bare else "Nhặt được: ") + Items.name_of(id), id)
		if Items.rank(id) >= 3: hero.cast(Spells.shine(hero.global_position, Items.col(id), 0.7))
		if bag.resonance() and not met.has("r%d" % bag.resonance()): met["r%d" % bag.resonance()] = 1; hud.shout("Hộ phù và vũ khí cộng hưởng")
		return
	match id:      # some of it works at once
		"vp-dong_vang": var n := rng.randi_range(3, 8); bag.goods[id] = bag.count(id) + n; hud.tell("%d đồng vàng" % n, id); bag.changed.emit()
		"vp-tui_vang": var n := rng.randi_range(25, 45); bag.goods["vp-dong_vang"] = bag.count("vp-dong_vang") + n; hud.tell("Túi vàng: %d đồng" % n, id); bag.changed.emit()
		"vp-da_kinh": hud.tell("Đá kinh nghiệm: +60", id); _xp(60)
		"vp-cuon_giay": hud.tell(Items.LETTERS[rng.randi() % Items.LETTERS.size()], id)
		_: bag.add(id); hud.tell(("%s: %d / %d" % [Items.name_of(id), bag.count(id), trade.wanted()[1]]) if id == (trade.wanted() + [""])[0] else "Nhặt được: %s (%d)" % [Items.name_of(id), bag.count(id)], id)

func _process(dt: float) -> void:
	Fx.shake = maxf(0.0, Fx.shake - dt * 1.9); near = null; var best := Loot.NEAR; var me := hero.global_position
	if unsaved > 0: unsaved -= dt; if unsaved <= 0: bag.save()
	if gone > 0: gone -= dt; if gone <= 0: _home()
	if hero.down: return
	for l: Loot in get_tree().get_nodes_in_group("loot"):
		if l.taken or l.clock < l.flying + 0.1: continue
		var d := Vector2(l.global_position.x - me.x, l.global_position.z - me.z).length()
		if (l.gear() or l.wild) and d < best: best = d; near = l
		elif not l.gear() and not l.wild and d < REACH: _take(l)
	for b in boxes: if is_instance_valid(b) and not b.breaks() and not b.opened: var d := b.global_position.distance_to(me); if d < best: best = d; near = b
	if world.legend.on_it() or world.errand.on_it(): near = null
	for f in foes:
		if not f.awake or f.dead: continue
		hud.king = f      # his is the bar at the top
		if not met.has(f):
			met[f] = 1; hud.shout(f.tag.text)
			if f is Rival: get_tree().create_timer(2.6).timeout.connect(func(): if is_instance_valid(f) and not f.dead: hud.tell(Rival.WHO[f.who - 1][6], "vp-cuon_giay"))

func label() -> String:
	if near == null: return ""
	if near is Nest: return "E · Lấy trứng %s" % Cast.KINDS[near.kind][0]
	return ("E · Mở " + near.title().to_lower() + (" (cần chìa khóa)" if not near.secret and near.id in ["vp-ruong_sat", "vp-ruong_vang"] and bag.count("vp-chia_khoa") == 0 else "")) if near.is_box() else (("E · Đào " if near.id.begins_with("vp-qu_") else "E · Hái ") + near.title().to_lower() if near.wild else "E · Nhặt " + near.title())

func _home() -> void:
	var s := trade.home(); hero.rise(Vector3(s.x, 0, s.y)); hero.safe = maxf(hero.safe, 3.0); if is_instance_valid(world.ally): world.ally.home()
	hero.cast(Spells.shine(hero.global_position, Color("bfe8ff"), 1.0))
	for f in foes: if not f.dead: f.calm(); f.global_position = Vector3(f.home.x, Land.floor_at(f.home.x, f.home.y), f.home.y)
	for b in world.herd.all: b.mood = "home"; b.wait = 5.0; b.life = b.top

## Cai has talked to somebody who could go with him: from now on he may ask him.
func meet(id: String) -> void:
	if not Ally.ALL.has(id) or bag.friends.has(id) or Ally.AFTER.has(id) and not bag.done.has(Memory.key(Ally.AFTER[id])): return
	bag.friends[id] = 0; unsaved = 1.0; hud.shout("%s có thể đi cùng Cai" % Ally.ALL[id].name, 2.0); hud.tell("Nhấn P để mời %s đi cùng" % Ally.ALL[id].name, Ally.ALL[id].pic)

## One goes with him, or nobody (""). Returns why not.
func invite(id: String) -> String:
	if id == bag.ally: return ""
	if id and not Ally.can_come(id, bag): return "Cai chưa gặp người này."
	if world.herd.all.any(func(b): return b.mood == "hunt" and b.at.distance_to(world.herd.here()) < 12.0) or foes.any(func(f): return f.awake and not f.dead): return "Đang có quái đuổi theo, chưa đổi người được."
	bag.ally = id; unsaved = 1.0; world.bring_ally(true); return ""

func fought(_b: Node3D) -> void:      # what falls beside a friend makes the two closer
	var a: Ally = world.ally; if not is_instance_valid(a) or a.down: return
	var was := a.bond(); bag.friends[a.who] = int(bag.friends.get(a.who, 0)) + 1; if unsaved < 0: unsaved = 4.0
	if a.bond() > was: hud.shout("%s thân thiết bậc %d" % [a.called(), a.bond()], 1.6); hud.tell("%s hồi nhanh hơn %d%%" % [Ally.ALL[a.who].skill, 5 * a.bond()], Ally.ALL[a.who].pic)

func bag_() -> void: if not hero.down and not hero.busy: pack.open()
func _exit_tree() -> void: Fx.land = null; Fx.land_box = Vector4.ZERO; Fx.floor_ = Callable(); Fx.shake = 0.0; if bag: bag.save()
