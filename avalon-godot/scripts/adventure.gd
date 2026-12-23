class_name Adventure
extends Node3D
## What makes a walk through the map a game: monsters that guard it, chests and lost weapons, what the fallen leave behind, the bag and the bars.
## The map tells where (maps/*.json): "foes": [[kind, clan, x, z, chapter of a king], ...], "loot": [[what, x, z, turn, [what is in it] or luck], ...]

const REACH := 1.15                            # what is counted (coins, ore) comes to him from here
const XP := 14
var world: Node3D; var hero: Hero; var hud := Hud.new(); var pack := BagUi.new(); var bag: Bag; var foes: Array[Foe] = []; var boxes: Array[Loot] = []; var near: Loot; var rng := RandomNumberGenerator.new(); var unsaved := -1.0; var met := {}; var gone := 0.0; var chapter := 1; var key := ""

func begin(w: Node3D, h: Hero, plan: Dictionary, playing: bool) -> void:
	world = w; hero = h; rng.randomize(); chapter = int(plan.get("chapter", 1)); key = str(plan.get("name", "")) + ":"; Foe.peace = not playing
	if not playing: rng.seed = 7
	bag = Bag.load_() if playing else Bag.fresh(); bag.silent = not playing; hero.carry(bag); bag.changed.connect(func(): unsaved = 1.0)
	Fx.land = Land.picture(); Fx.land_box = Vector4(Land.X0 - Land.STEP / 2, Land.Z0 - Land.STEP / 2, 1.0 / (Land.NX * Land.STEP), 1.0 / (Land.NZ * Land.STEP)); Fx.floor_ = Land.floor_at
	add_child(hud.begin(hero)); add_child(pack.begin(hero)); hero.fallen.connect(func(): gone = 3.2; hud.shout("Cai gục xuống. Tiếng chuông gọi anh về trại.", 2.4))
	for q in plan.get("foes", []):
		var f := Foe.make(q[0], int(q[1]), Vector2(q[2], q[3]), hero, fits, int(q[4]) if q.size() > 4 else 0); add_child(f); f.fallen.connect(_spoils); foes.append(f)
		if f.king: hud.king = f
	var i := 0
	for q in plan.get("loot", []): _lay(q, key + str(i)); i += 1

func fits(p: Vector2) -> bool: return Hero.dry(p) and world.free_at(p, 0.22)

func _lay(q: Array, name_: String) -> void:
	var at := Vector3(q[1], 0, q[2]); var turn := deg_to_rad(float(q[3])) if q.size() > 3 else 0.0
	if Items.ALL.has(q[0]) or Items.GOODS.has(q[0]):      # it lies there until he takes it
		if not bag.done.has(name_): var l := Loot.drop(q[0], at, at); l.key = name_; l.from = l.to; add_child(l)
		return
	var holds: Array = q[4] if q.size() > 4 and q[4] is Array else _fill(q[0], int(q[4]) if q.size() > 4 else 0); var b := Loot.chest(q[0], at, turn, holds, name_); add_child(b); boxes.append(b)
	if b.breaks(): b.broken.connect(_open)
	else:
		world.solid(b.to, turn, Vector2(0.86, 0.56)); if bag.done.has(name_): b.holds = []; b.open()

func _fill(box: String, luck: int) -> Array:      # what is in it when the map does not say
	if box in ["vp-thung", "vp-chum"]: return [["vp-dong_vang", "vp-thao_duoc", "vp-nam_dem", "vp-dong_vang", "vp-thuoc_mau", "vp-manh_chuong", Items.roll(rng, 0)][rng.randi() % 7]]
	var out := ["vp-tui_vang", "vp-manh_chuong", "vp-quang_sao"]; for k in 1 + int(luck > 1) + int(luck > 2): out.append(Items.roll(rng, luck))
	return out

func _spoils(f: Foe) -> void:      # what the fallen leave
	var out := ["vp-dong_vang"]; var luck := 3 if f.king else 2 if f.clan >= 6 else 1; var n := XP + 2 * f.clan
	if f.king: out = ["vp-tui_vang", "vp-tui_vang", "vp-manh_chuong", "vp-manh_chuong", "vp-quang_sao", "vp-quang_sao", "vp-thuoc_lon", "vp-chia_khoa", _relic(), Items.roll(rng, 3)]; n *= 6
	else:
		if rng.randf() < 0.32: out.append(["vp-manh_chuong", "vp-quang_sao"][rng.randi() % 2])
		if rng.randf() < 0.30: out.append(["vp-thao_duoc", "vp-nam_dem", "vp-thuoc_mau", "vp-thuoc_giai", "vp-thuoc_xanh", "vp-da_kinh", "vp-cuon_giay"][rng.randi() % 7])
		if rng.randf() < 0.10: out.append("vp-chia_khoa")
		if rng.randf() < (0.55 if f.clan >= 6 else 0.34): out.append(Items.roll(rng, luck))
	scatter(out, f.global_position); _xp(n)

func _relic() -> String:      # one of the chapter he does not have yet, as long as there is one
	var two := ["vk-" + String(Items.RES[chapter - 1][1]), "tb-" + String(Items.RES[chapter - 1][0])]
	for r in two: if not bag.things.any(func(t): return t.id == r): return r
	return Items.roll(rng, 3)

func scatter(ids: Array, at: Vector3) -> void:
	var n := ids.size(); var a0 := rng.randf() * TAU
	for i in n:
		var a := a0 + TAU * i / n; var r := 0.55 + 0.09 * n; var p := at
		for k in 5:
			p = at + Vector3(sin(a), 0, cos(a)) * r; r *= 0.6
			if Hero.dry(Vector2(p.x, p.z)): break
		add_child(Loot.drop(ids[i], at + Vector3(0, 0.6, 0), p))

func _xp(n: int) -> void: if bag.gain(n): hud.shout("Cấp %d" % bag.level, 1.6); hero.heal(hero.top); hero.cast(Spells.shine(hero.global_position, Color("ffd070"), 1.2))

func _open(b: Loot) -> void:
	for l in b.open(): add_child(l)
	if not b.breaks(): bag.done[b.key] = 1; unsaved = 1.0; hero.cast(Spells.shine(b.to, Color("ffcf70"), 0.8))

func act() -> bool:      # what E does here when nobody is there to talk to
	if near == null or hero.down or hero.strike >= 0: return false
	var l := near; near = null
	if l.is_box():
		if l.id in ["vp-ruong_sat", "vp-ruong_vang"] and not bag.take("vp-chia_khoa"): hud.tell("Rương khóa. Cần một chìa khóa.", "vp-chia_khoa"); return true
		hero.pick_up(); _open(l); return true
	hero.pick_up(); _take(l); return true

func _take(l: Loot) -> void:
	l.take(hero); if l.key: bag.done[l.key] = 1; unsaved = 1.0
	get_tree().create_timer(0.24).timeout.connect(func(): _have(l.id))

func _have(id: String) -> void:
	if Items.ALL.has(id):
		var bare := not bag.worn.has(Items.place(id)); bag.add(id); hud.tell(("Đã trang bị: " if bare else "Nhặt được: ") + Items.name_of(id), id)
		if Items.rank(id) >= 3: hero.cast(Spells.shine(hero.global_position, Items.col(id), 0.7))
		if bag.resonance() and not met.has("r%d" % bag.resonance()): met["r%d" % bag.resonance()] = 1; hud.shout("Hộ phù và vũ khí cộng hưởng")
		return
	match id:      # some of it works at once
		"vp-dong_vang": var n := rng.randi_range(3, 8); bag.goods[id] = bag.count(id) + n; hud.tell("%d đồng vàng" % n, id); bag.changed.emit()
		"vp-tui_vang": var n := rng.randi_range(25, 45); bag.goods["vp-dong_vang"] = bag.count("vp-dong_vang") + n; hud.tell("Túi vàng: %d đồng" % n, id); bag.changed.emit()
		"vp-nam_dem": hero.heal(10); hud.tell("Nấm đêm: hồi 10 máu", id)
		"vp-thuoc_giai": hero.slow = 0; hero.heal(20); hud.tell("Thuốc giải: hết chậm, hồi 20 máu", id)
		"vp-thuoc_xanh": hero.wait.bell = 0.0; hero.wait.dash = 0.0; hud.tell("Bình sương: chuông và lướt đã sẵn sàng", id)
		"vp-da_kinh": hud.tell("Đá kinh nghiệm: +60", id); _xp(60)
		"vp-cuon_giay": hud.tell(Items.LETTERS[rng.randi() % Items.LETTERS.size()], id)
		_: bag.add(id); hud.tell("Nhặt được: %s (%d)" % [Items.name_of(id), bag.count(id)] if bag.count(id) else "Đủ ba bó thảo dược: sắc được một bình máu", id)

func _process(dt: float) -> void:
	Fx.shake = maxf(0.0, Fx.shake - dt * 1.9); near = null; var best := Loot.NEAR; var me := hero.global_position
	if unsaved > 0: unsaved -= dt; if unsaved <= 0: bag.save()
	if gone > 0: gone -= dt; if gone <= 0: _home()
	if hero.down: return
	for l: Loot in get_tree().get_nodes_in_group("loot"):
		if l.taken or l.clock < l.flying + 0.1: continue
		var d := Vector2(l.global_position.x - me.x, l.global_position.z - me.z).length()
		if l.gear() and d < best: best = d; near = l
		elif not l.gear() and d < REACH: _take(l)
	for b in boxes: if is_instance_valid(b) and not b.breaks() and not b.opened: var d := b.global_position.distance_to(me); if d < best: best = d; near = b
	for f in foes: if f.awake and f.king and not f.dead and not met.has(f): met[f] = 1; hud.shout(f.tag.text)

func label() -> String:
	if near == null: return ""
	return ("E · Mở " + near.title().to_lower() + (" (cần chìa khóa)" if near.id in ["vp-ruong_sat", "vp-ruong_vang"] and bag.count("vp-chia_khoa") == 0 else "")) if near.is_box() else "E · Nhặt " + near.title()

func _home() -> void:
	var s: Array = world.plan.start; hero.rise(Vector3(s[0], 0, s[1])); hero.cast(Spells.shine(hero.global_position, Color("bfe8ff"), 1.0))
	for f in foes: if not f.dead: f.awake = false; f.hp = f.top; f.rage = 0; f.global_position = Vector3(f.home.x, Land.floor_at(f.home.x, f.home.y), f.home.y)

func bag_() -> void: if not hero.down and not hero.busy: pack.open()
func _exit_tree() -> void: Fx.land = null; Fx.land_box = Vector4.ZERO; Fx.floor_ = Callable(); Fx.shake = 0.0; if bag: bag.save()
