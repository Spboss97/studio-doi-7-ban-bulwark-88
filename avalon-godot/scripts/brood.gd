class_name Brood
extends CanvasLayer
## Eggs and what hatches from them (O). Nests lie beside the packs of the six small kinds; one egg at a time is kept warm at his breast, and warmer by a fire; what hatches follows him (Pet), is fed, grows, and fights beside him as its kin do.
## The book is bag.brood: {eggs: [{kind, clan, warm}], pets: [{kind, clan, lv, xp, full}], out: which pet goes with him or -1, keep: which egg he keeps warm}.

const EGGS := 6; const PETS := 6
const AGAIN := 2100.0      # a nest is laid anew after 35 minutes
const DROP := 0.025; const DROP_TA := 0.20      # how often one of the fallen leaves an egg, and how often an elite
const EMPTY := 0.111      # so much of its fullness goes in a second: a full one lasts fifteen minutes
const FOODS := {"soi": ["vp-thit", "vp-ca"], "qua_sat": ["vp-thit", "vp-cu_rung"], "coc_dam": ["vp-ca", "vp-cu_rung"], "doi_do": ["vp-mat_ong", "vp-thit"], "dom_lua": ["vp-tro_lua", "vp-re_son"], "nhen_dem": ["vp-noc_nhen", "vp-thit"]}      # the first is what it likes best
const AGES := ["", "Mới nở", "Đang lớn", "Trưởng thành"]
const TELLS := {"soi": "Lao vào con mồi, cắn rồi nhảy chồm.", "qua_sat": "Bay vòng rồi bổ xuống, cào bằng vuốt.", "coc_dam": "Phun nọc và bùn làm quái chậm lại.", "doi_do": "Bám sườn, hút máu để tự hồi.", "dom_lua": "Đứng xa bắn cầu lửa ra nhiều phía.", "nhen_dem": "Giăng tơ giữ chân, chích nọc."}
var story: Node3D; var world: Node3D; var pet: Pet; var nests: Array[Nest] = []; var root := PanelContainer.new(); var rows := VBoxContainer.new(); var sel := ["egg", 0]; var sure := false; var view := SubViewport.new(); var stand := Node3D.new(); var shown := ""; var t := 0.0; var since := 0.0; var laid := false; var told := {}; var bond := Bond.new(); var slot := ""; var rng := RandomNumberGenerator.new()

static func fresh() -> Dictionary: return {"eggs": [], "pets": [], "out": -1, "keep": 0}
static func need(clan: int) -> float: return 150.0 if clan >= 6 else 100.0      # the strong clans take longer
static func up_to(lv: int) -> int: return 20 + 15 * (lv - 1)
static func born(kind: String, clan: int) -> Dictionary: return {"kind": kind, "clan": clan, "lv": 1, "xp": 0, "full": 70.0, "worn": {}, "bond": 0.0}
static func _of(q: Variant) -> bool: return q is Dictionary and q.get("kind", "") in Pet.KINDS and (q.get("clan") is float or q.get("clan") is int) and int(q.clan) >= 0 and int(q.clan) < 11
static func _num(q: Variant, or_ := 0.0) -> float: return float(q) if q is float or q is int else or_
static func clean(d: Variant) -> Dictionary:      # as it was saved; whatever is wrong in it is left out
	var b := fresh(); if not d is Dictionary: return b
	var l: Variant = d.get("eggs"); if l is Array: for q in l: if _of(q) and b.eggs.size() < EGGS: b.eggs.append({"kind": String(q.kind), "clan": int(q.clan), "warm": clampf(_num(q.get("warm")), 0.0, need(int(q.clan)))})
	l = d.get("pets"); if l is Array: for q in l: if _of(q) and b.pets.size() < PETS: var lv := clampi(int(_num(q.get("lv"), 1.0)), 1, Pet.TOP); b.pets.append({"kind": String(q.kind), "clan": int(q.clan), "lv": lv, "xp": clampi(int(_num(q.get("xp"))), 0, up_to(lv) - 1), "full": clampf(_num(q.get("full"), 50.0), 0.0, 100.0), "worn": Tack.fit(q.get("worn")), "bond": clampf(_num(q.get("bond")), 0.0, 100.0)})
	b.out = clampi(int(_num(d.get("out"), -1.0)), -1, b.pets.size() - 1); b.keep = clampi(int(_num(d.get("keep"))), 0, maxi(0, b.eggs.size() - 1)); return b

static var sheet: Texture2D
static func picture(id: String) -> Texture2D:      # "thu-soi-03" the creature, "trung-soi-03" its egg: one sheet, made by nan/chup_thu.gd
	if sheet == null and ResourceLoader.exists("res://nhan-vat/thu-hinh.res"): sheet = load("res://nhan-vat/thu-hinh.res")
	var q := id.split("-"); if sheet == null or q.size() < 3: return null
	var n := Pet.KINDS.find(q[1]) * 11 + int(q[2]) + (66 if q[0] == "trung" else 0); var a := AtlasTexture.new(); a.atlas = sheet; a.region = Rect2(n % 12 * 112, n / 12 * 112, 112, 112); return a
static func pic_of(what: String, q: Dictionary) -> String: return "%s-%s-%02d" % [what, q.kind, int(q.clan)]

func book() -> Dictionary: return story.bag.brood
func _dirty(s := 4.0) -> void: if story.unsaved < 0 or story.unsaved > s: story.unsaved = s

func _init() -> void: layer = 5; visible = false; process_mode = Node.PROCESS_MODE_ALWAYS
func begin(s: Node3D) -> Brood:
	story = s; world = s.world; name = "to_ap"; rng.randomize(); var dim := ColorRect.new(); dim.color = Color(0, 0, 0, 0.5); dim.set_anchors_preset(Control.PRESET_FULL_RECT); add_child(dim)
	root.add_theme_stylebox_override("panel", Frame.of("khung", 215.0, Vector2(46, 40))); add_child(root); root.add_child(rows); rows.add_theme_constant_override("separation", 10)
	view.size = Vector2i(560, 712); view.own_world_3d = true; view.transparent_bg = true; view.msaa_3d = Viewport.MSAA_4X; view.render_target_update_mode = SubViewport.UPDATE_DISABLED; add_child(view); _studio()
	world.herd.fell.connect(_fell); add_child(bond.begin(self)); _start.call_deferred(); return self

func _studio() -> void:      # the small place in which the chosen one stands
	var e := WorldEnvironment.new(); var v := Environment.new(); v.background_mode = Environment.BG_CLEAR_COLOR; v.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; v.ambient_light_color = Color("9fb0c8"); v.ambient_light_energy = 0.8; v.tonemap_mode = Environment.TONE_MAPPER_AGX; v.tonemap_exposure = 1.35; e.environment = v; view.add_child(e)
	for q in [[Vector3(-38, 32, 0), Color("ffe2bc"), 2.1], [Vector3(-20, -145, 0), Color("8fbcff"), 1.8]]: var l := DirectionalLight3D.new(); l.rotation_degrees = q[0]; l.light_color = q[1]; l.light_energy = q[2]; view.add_child(l)
	var c := Camera3D.new(); c.fov = 28; c.name = "mat"; view.add_child(c); c.current = true; view.add_child(stand)

func _start() -> void:      # when the creatures of the map are there
	for i in 3:
		await get_tree().process_frame
		if not is_inside_tree(): return      # he has gone on to another map already
	if not is_inside_tree() or Prologue.wanted() or story.bag.silent: return
	lay_nests(); bring()

# ---------------------------------------------------------------- the nests
func lay_nests() -> void:
	for n in nests: if is_instance_valid(n): n.queue_free()
	nests.clear(); laid = true; var packs := {}
	for b in world.herd.all: if b.kind in Pet.KINDS and not b.elite: packs[b.pack] = packs.get(b.pack, []) + [b]
	var l := packs.values(); l.sort_custom(func(x, y): return x.size() > y.size()); var r := RandomNumberGenerator.new(); r.seed = hash(story.key + "trung"); var n := 1 if int(world.plan.get("stage", 1)) < 6 else 2
	for i in mini(n, l.size()):
		var k: String = story.key + "trung%d" % i; if Time.get_unix_time_from_system() - float(story.bag.done.get(k, 0)) < AGAIN: continue
		var of: Beast = l[i][0]; var p := place_by(l[i], r); if p != Vector2.INF: lay(of.kind, of.clan, p, r.randf() * TAU, k)
func place_by(pack: Array, r: RandomNumberGenerator) -> Vector2:      # beside the pack, off the way, where there is room
	var way: Way = world.herd.way; var best := Vector2.INF; var most := -INF; var mid := Vector2.ZERO; for b in pack: mid += b.home / pack.size()
	for t in 260:
		var p := mid + Vector2.from_angle(r.randf() * TAU) * r.randf_range(0.8, 5.0 + t * 0.02)
		if way.room(p) < 0.75 or world.herd.reach[way.cell(p)] == Way.FAR or Land.deck(p.x, p.y) > -9 or Land.depth(p.x, p.y) > 0.01 or not Hero.dry(p): continue
		if story.boxes.any(func(q): return is_instance_valid(q) and Vector2(q.to.x, q.to.z).distance_to(p) < 1.9) or story.beds.any(func(q): return q.distance_to(p) < 1.8) or story.foes.any(func(f): return f.home.distance_to(p) < 4.0) or nests.any(func(q): return Vector2(q.to.x, q.to.z).distance_to(p) < 5.0): continue
		var flat := 0.0; for a in 6: var q := p + Vector2.from_angle(a * TAU / 6) * 0.5; flat = maxf(flat, absf(Land.floor_at(q.x, q.y) - Land.floor_at(p.x, p.y)))
		if flat > 0.16: continue
		var worth := minf(world.off(p), 3.0) * 1.5 - p.distance_to(mid) * 0.7 - flat * 8.0; if worth > most: most = worth; best = p
	return best
func lay(kind: String, clan: int, p: Vector2, turn: float, key: String, bare := false) -> Nest:
	var n := Nest.lay(kind, clan, p, turn, key, bare); story.add_child(n); nests.append(n)
	if not bare: world.part(p, 0.62)
	return n

func pick(n: Nest) -> void:      # E beside a nest
	var b := book(); if b.eggs.size() >= EGGS: story.hud.tell("Tổ ấp đã đầy %d quả trứng" % EGGS, n.id); return
	story.hero.pick_up(); n.take(story.hero); if n.key: story.bag.done[n.key] = int(Time.get_unix_time_from_system())
	b.eggs.append({"kind": n.kind, "clan": n.clan, "warm": 0.0}); if b.eggs.size() == 1: b.keep = 0
	story.unsaved = 1.0; Sound.flat("nhat"); story.hud.tell("Nhặt được: %s" % n.title(), n.id); if not told.has("trung") and b.pets.is_empty(): told.trung = 1; story.hud.tell("Nhấn O để xem tổ ấp. Ngồi bên lửa trại thì trứng ấm nhanh hơn.", n.id)

# ---------------------------------------------------------------- as time goes by
func near_fire() -> bool: var h: Vector3 = story.hero.global_position; return world.fires.any(func(f): return Vector2(f[1].x - h.x, f[1].z - h.z).length() < 4.0)
func warmth() -> float: return (3.0 if story.hero.sits else 1.5) if near_fire() else 0.25      # so much a second
func _process(dt: float) -> void:
	if visible: t += dt; stand.rotation.y = 0.5 + 0.35 * sin(t * 0.5) if sel[0] == "pet" else t * 0.5
	if get_tree().paused or story.hero.down: return
	since += dt; if since < 0.5: return
	var d := since; since = 0.0; var b := book()
	if b.eggs: heat(warmth() * d)
	if is_instance_valid(pet): var was: float = pet.data.full; pet.data.full = maxf(0.0, was - EMPTY * d * (1.0 - Tack.sum(pet.gear(), "no"))); if was >= 20.0 and pet.data.full < 20.0: story.hud.tell("%s đói rồi. Nhấn O để cho ăn." % Cast.KINDS[pet.kind][0], pic_of("thu", pet.data))
func heat(n: float) -> void:      # the egg he keeps warm
	var b := book(); if b.eggs.is_empty(): return
	var e: Dictionary = b.eggs[clampi(b.keep, 0, b.eggs.size() - 1)]; var whole := need(int(e.clan)); if e.warm >= whole: return
	e.warm = minf(whole, e.warm + n); _dirty(20.0); if e.warm >= whole: Sound.flat("bi-mat"); story.hud.tell("%s sắp nở. Nhấn O." % ("Trứng %s" % Cast.KINDS[e.kind][0]), pic_of("trung", e)); story.unsaved = 1.0

func _fell(f: Beast) -> void:
	heat(3.0); feed_growth(12 if f.elite else 3)
	if f.kind in Pet.KINDS and rng.randf() < (DROP_TA if f.elite else DROP) and Hero.dry(f.at) and world.free_at(f.at, 0.22): lay(f.kind, f.clan, f.at, rng.randf() * TAU, "", true)
	if f.elite and (is_instance_valid(pet) or book().pets) and rng.randf() < 0.12 and Hero.dry(f.at): story.scatter([Tack.roll(rng, story.chapter)], Vector3(f.at.x, Land.floor_at(f.at.x, f.at.y), f.at.y))      # what the great ones wore, for his own
func boss_fell(_f: Node3D) -> void: heat(30.0); feed_growth(30)
func feed_growth(n: int) -> void: if is_instance_valid(pet) and not pet.hungry(): grow(pet.data, n)
func grow(p: Dictionary, n: int) -> void:
	if p.lv >= Pet.TOP: return
	var was: int = p.lv; p.xp += n; while p.lv < Pet.TOP and p.xp >= up_to(p.lv): p.xp -= up_to(p.lv); p.lv += 1
	if p.lv >= Pet.TOP: p.xp = 0
	_dirty(); if p.lv == was: return
	story.unsaved = 1.0; Sound.flat("cap"); story.hud.tell("%s lên cấp %d" % [Cast.KINDS[p.kind][0], p.lv], pic_of("thu", p))
	if Pet.age(p.lv) > Pet.age(was): story.hud.shout("%s đã lớn hơn" % Cast.KINDS[p.kind][0] if p.lv < 7 else "%s đã trưởng thành" % Cast.KINDS[p.kind][0], 1.8); if p.lv >= 7: story.hud.tell("Nhấn U để nó dùng %s" % Spells.MOB[Spells.ELITE[p.kind]], pic_of("thu", p))
	if is_instance_valid(pet) and pet.data == p: pet.grow(); pet.life = pet.top; story.hero.cast(Spells.shine(pet.global_position, Color(Spells.CLANS[pet.clan]), 0.9))

# ---------------------------------------------------------------- hatching, and who goes with him
func bring(new := false, at := Vector2.INF, turn := 0.0) -> void:
	if is_instance_valid(pet):
		if new: story.hero.cast(Spells.shine(pet.global_position, Color(Spells.CLANS[pet.clan]), 0.5))
		pet.remove_from_group("thu"); pet.queue_free()
	pet = null; var b := book(); if b.out < 0 or b.out >= b.pets.size(): return
	var p := at if at != Vector2.INF else Pet.beside(world); pet = Pet.raise(b.pets[b.out], world, p, turn if at != Vector2.INF else story.hero.facing); world.layer[5].add_child(pet); world._glide(pet)
	if new and at == Vector2.INF: story.hero.cast(Spells.shine(pet.global_position, Color(Spells.CLANS[pet.clan]), 0.6))
func hunted() -> bool: return world.herd.all.any(func(b): return b.mood == "hunt" and b.at.distance_to(world.herd.here()) < 12.0) or story.foes.any(func(f): return is_instance_valid(f) and f.awake and not f.dead)
func send(i: int) -> String:      # this one goes with him, or none (-1)
	if hunted(): return "Đang có quái đuổi theo, chưa đổi được."
	book().out = i; story.unsaved = 1.0; bring(true); return ""

const SHAKES := 3.4      # seconds from the first stir to the burst
func hatch(i: int) -> String:
	var b := book(); if i < 0 or i >= b.eggs.size() or b.eggs[i].warm < need(int(b.eggs[i].clan)): return "Trứng chưa đủ ấm."
	if b.pets.size() >= PETS: return "Tổ đã đủ %d con. Hãy thả bớt một con." % PETS
	if hunted(): return "Đang có quái đuổi theo, chưa ấp nở được."
	var e: Dictionary = b.eggs[i]; b.eggs.remove_at(i); b.keep = clampi(b.keep - int(i < b.keep), 0, maxi(0, b.eggs.size() - 1)); b.pets.append(born(e.kind, int(e.clan))); b.out = b.pets.size() - 1; story.unsaved = 0.2      # written down at once: nothing is lost if he walks away now
	if is_instance_valid(pet): bring_away()
	_open_shell(e, b.pets[-1]); return ""
func bring_away() -> void: story.hero.cast(Spells.shine(pet.global_position, Color(Spells.CLANS[pet.clan]), 0.5)); pet.remove_from_group("thu"); pet.queue_free(); pet = null
func _open_shell(e: Dictionary, p: Dictionary) -> void:
	var h: Hero = story.hero; var q := world.herd.here() as Vector2; var a := h.facing
	for k in 12: var w := a + (k + 1) / 2 * 0.5 * (1 if k % 2 else -1); var x: Vector2 = world.herd.here() + Vector2(sin(w), cos(w)) * 1.35; if world.roads.room(x) > 0.35 and Hero.dry(x) and world.roads.straight(world.herd.here(), x, 0.2): q = x; break
	var egg := Egg.make(e.kind, int(e.clan), 1.0); story.add_child(egg); egg.position = Vector3(q.x, Land.floor_at(q.x, q.y), q.y); var face_ := atan2(h.global_position.x - q.x, h.global_position.z - q.y); egg.rotation.y = face_; var c := Color(Spells.CLANS[int(e.clan)]); h.cast(Spells.shine(egg.position, c, 0.5))
	var w := egg.create_tween(); w.tween_method(func(x: float): egg.rocks = 0.25 + 0.75 * x; egg.crack(x), 0.0, 1.0, SHAKES).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD); for k in 3: get_tree().create_timer(0.9 + k * 0.9, false).timeout.connect(func(): if is_instance_valid(egg): Sound.at("trung-xuong", egg.global_position, -6.0 + 2.0 * k))
	await w.finished
	if not is_inside_tree() or not is_instance_valid(egg): return
	egg.burst(); Sound.at("vo", egg.global_position, -5.0); h.cast(Spells.shine(egg.position, c.lightened(0.2), 1.2)); var b := book(); if b.out < 0 or b.out >= b.pets.size() or not is_same(b.pets[b.out], p): return
	bring(false, q, face_); pet.grow(true); pet.rest = 2.0; pet.safe = 2.0; var full: Vector3 = pet.body.skel.scale; pet.body.skel.scale = full * 0.3; var g := pet.create_tween(); g.tween_property(pet.body.skel, "scale", full, 0.8).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	Sound.at("keu-" + pet.kind, pet.global_position, -4.0); pet.body.play("howl" if pet.body.player.has_animation("howl") else "attack2", 0.9); story.hud.shout("%s đã nở" % Cast.KINDS[p.kind][0], 1.8); story.hud.tell("Nó nhận ra hơi ấm của Cai và sẽ đi theo.", pic_of("thu", p))
	if not story.bag.done.has("thu-dau"): story.bag.done["thu-dau"] = 1; story.bag.add("yp-co_da"); story.hud.tell("Có một chiếc vòng cổ trong tổ. Nhấn O để đeo cho nó.", "yp-co_da")

func feed(i: int, food: String) -> String:
	var p: Dictionary = book().pets[i]; if p.full > 92.0: return "Nó no rồi."
	if not story.bag.take(food): return ""
	var likes: bool = FOODS[p.kind][0] == food; p.full = minf(100.0, p.full + (40.0 if likes else 25.0)); Sound.flat("cai-uong"); grow(p, 8 if likes else 4); if is_instance_valid(pet) and is_same(pet.data, p): pet.life = minf(pet.top, pet.life + pet.top * 0.4); if pet.down: pet.lying = minf(pet.lying, 0.1)
	return ""
func embers(i: int) -> String:      # a pinch of live embers in the nest
	var e: Dictionary = book().eggs[i]; if e.warm >= need(int(e.clan)): return "Trứng đã đủ ấm."
	if not story.bag.take("vp-tro_lua"): return "Cần tro còn lửa."
	e.warm = minf(need(int(e.clan)), e.warm + 25.0); return ""
func let_free(i: int) -> void:
	var b := book(); for k in b.pets[i].get("worn", {}).values(): story.bag.add(k)      # it goes, what it wore stays
	b.pets.remove_at(i); if b.out == i: b.out = -1; bring(true)
	elif b.out > i: b.out -= 1
	story.unsaved = 1.0

# ---------------------------------------------------------------- the window (O) and its great skill (U)
func open() -> void:
	if story.hero.down or story.hero.busy or world.film != null: return
	Sound.flat("nut"); visible = true; story.hero.busy = true; get_tree().paused = true; sure = false; slot = ""; var b := book(); if b.out >= 0: sel = ["pet", b.out]
	elif b.eggs: sel = ["egg", b.keep]
	shown = ""; fill()
func close() -> void: Sound.flat("nut"); visible = false; story.hero.busy = false; get_tree().paused = false; view.render_target_update_mode = SubViewport.UPDATE_DISABLED; _show_nobody()
func _input(e: InputEvent) -> void: if visible and e is InputEventKey and e.pressed and not e.echo and e.physical_keycode in [KEY_O, KEY_ESCAPE]: close(); get_viewport().set_input_as_handled()
func _unhandled_input(e: InputEvent) -> void:
	if visible or get_tree().paused or not (e is InputEventKey and e.pressed and not e.echo): return
	if e.keycode == KEY_Y: bond.next_order()
	if e.keycode == KEY_O: open(); if visible: get_viewport().set_input_as_handled()
	elif e.keycode == KEY_U and is_instance_valid(pet): var why := pet.use(); if why: story.hud.tell(why, pic_of("thu", pet.data))

func _show_nobody() -> void: shown = ""; for q in stand.get_children(): stand.remove_child(q); q.queue_free()
func _show(what: String, q: Dictionary) -> void:
	var k := pic_of(what, q) + str(q.get("lv", 0)) + str(q.get("worn", {})); if k == shown: return
	_show_nobody(); shown = k; var c: Camera3D = view.get_node("mat"); view.render_target_update_mode = SubViewport.UPDATE_ALWAYS if DisplayServer.get_name() != "headless" else SubViewport.UPDATE_DISABLED
	if what == "trung": var e := Egg.make(q.kind, int(q.clan), q.warm / need(int(q.clan))); stand.add_child(Egg.nest(q.kind, int(q.clan))); stand.add_child(e); e.position.y = 0.05; c.look_at_from_position(Vector3(0, 1.25, 2.95), Vector3(0, 0.12, 0)); return
	var a := Cast.beast(q.kind, int(q.clan)); var s := a.size; stand.add_child(a); Tack.dress(a, q.get("worn", {})); a.process_mode = Node.PROCESS_MODE_ALWAYS; var tall := float(a.body.meta.get("tall", 1.4)) * s; var up: float = {"qua_sat": 0.5, "doi_do": 0.55, "dom_lua": 0.25}.get(q.kind, 0.0); var off := maxf(tall * 2.5, float({"soi": 2.0, "qua_sat": 2.3, "coc_dam": 1.6, "doi_do": 1.9, "dom_lua": 1.2, "nhen_dem": 2.0}[q.kind]) * 2.75); c.look_at_from_position(Vector3(0, tall * 0.5 + up + off * 0.16, off), Vector3(0, tall * 0.47 + up, 0))

func _bar(share: float, col: Color, wide: float, text := "") -> Control:
	var P: BagUi = story.pack; var b := Panel.new(); b.custom_minimum_size = Vector2(wide, 20); var s := StyleBoxFlat.new(); s.bg_color = Color(0, 0, 0, 0.6); s.set_corner_radius_all(3); b.add_theme_stylebox_override("panel", s); var f := ColorRect.new(); f.color = col; f.position = Vector2(2, 2); f.size = Vector2((wide - 4) * clampf(share, 0, 1), 16); b.add_child(f)
	if text: var l := P._label(text, 13); l.position.y = -4; l.size = Vector2(wide, 20); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; b.add_child(l)
	return b
func _cell(what: String, i: int, q: Variant) -> Button:
	var P: BagUi = story.pack; var on: bool = sel[0] == what and sel[1] == i; var b := Button.new(); b.custom_minimum_size = Vector2(88, 88); b.focus_mode = Control.FOCUS_NONE; var rank := -1 if q == null else 3 if int(q.clan) >= 6 else 1; for st in [["normal", "o_chon" if on else ""], ["hover", "o_chon" if on else "o_re"], ["pressed", "o_chon"], ["disabled", ""]]: b.add_theme_stylebox_override(st[0], Frame.cell(rank, st[1], 88))
	if q == null: b.disabled = true; return b
	var r := TextureRect.new(); r.texture = picture(pic_of("trung" if what == "egg" else "thu", q)); r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; r.position = Vector2(10, 8); r.size = Vector2(68, 68); r.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(r); b.tooltip_text = Cast.beast_name(q.kind, int(q.clan)); b.pressed.connect(func(): Sound.flat("nut"); sel = [what, i]; sure = false; slot = ""; fill())
	var share_: float = q.warm / need(int(q.clan)) if what == "egg" else q.full / 100.0; for k in 2: var c := ColorRect.new(); c.color = Color(0, 0, 0, 0.7) if k == 0 else Color("ff9a3c") if what == "egg" else Color("8fc04a") if share_ >= 0.2 else Color("d8502e"); c.position = Vector2(12, 75); c.size = Vector2(64.0 * (1.0 if k == 0 else share_), 5); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(c)
	if what == "pet": P._count(b, str(q.lv), 86, 16)
	if what == "egg" and i == book().keep or what == "pet" and i == book().out: var w := ColorRect.new(); w.color = Color("e8b860"); w.position = Vector2(14, 13); w.size = Vector2(10, 10); w.rotation = PI / 4; w.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(w)
	return b

func fill(why := "") -> void:
	for q in rows.get_children(): rows.remove_child(q); q.queue_free()
	var P: BagUi = story.pack; var b := book(); var top := HBoxContainer.new(); rows.add_child(top); var ti := Frame.title(P._label("Tổ ấp và quái đồng minh"), 30); ti.size_flags_horizontal = Control.SIZE_EXPAND_FILL; top.add_child(ti); top.add_child(P._button("Đóng  (O)", close))
	sel[1] = clampi(sel[1], 0, maxi(0, (b.eggs if sel[0] == "egg" else b.pets).size() - 1)); if sel[0] == "egg" and b.eggs.is_empty() and b.pets: sel = ["pet", 0]
	elif sel[0] == "pet" and b.pets.is_empty(): sel = ["egg", 0]
	var two := HBoxContainer.new(); two.add_theme_constant_override("separation", 26); rows.add_child(two); var left := VBoxContainer.new(); left.add_theme_constant_override("separation", 8); two.add_child(left)
	for q in [["egg", "Trứng của Cai", b.eggs, EGGS, "◆ quả Cai đang ủ trong ngực áo"], ["pet", "Quái đã nở", b.pets, PETS, "◆ con đang đi cùng Cai"]]:
		left.add_child(P._label("%s  %d/%d" % [Names.of(q[1]), q[2].size(), q[3]], 21, Color("f0dcb4"))); left.add_child(P._label(q[4], 14, Color(1, 1, 1, 0.5))); var g := GridContainer.new(); g.columns = 3; g.add_theme_constant_override("h_separation", 8); g.add_theme_constant_override("v_separation", 8); left.add_child(g); for i in int(q[3]): g.add_child(_cell(q[0], i, q[2][i] if i < q[2].size() else null))
	var box := PanelContainer.new(); box.add_theme_stylebox_override("panel", Frame.of("o_lom", 32.0, Vector2(12, 10))); var mid_ := VBoxContainer.new(); mid_.add_theme_constant_override("separation", 10); two.add_child(mid_); mid_.add_child(box); if sel[0] == "pet" and b.pets: mid_.add_child(_places(b.pets[sel[1]]))
	var pic := TextureRect.new(); pic.texture = view.get_texture(); pic.custom_minimum_size = Vector2(330, 420 if sel[0] == "egg" or b.pets.is_empty() else 326); pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED; box.add_child(pic)
	var info := VBoxContainer.new(); info.custom_minimum_size = Vector2(430, 430); info.add_theme_constant_override("separation", 8); two.add_child(info)
	if sel[0] == "egg" and b.eggs: _tell_egg(info, int(sel[1]), b.eggs[sel[1]])
	elif sel[0] == "pet" and b.pets: _tell_pet(info, int(sel[1]), b.pets[sel[1]])
	else: _show_nobody(); info.add_child(P._label("Chưa có quả trứng nào.", 22, Color("f0dcb4"))); info.add_child(P._label("Tìm ổ trứng cạnh những bầy quái nhỏ: sói, quạ, cóc, dơi, đốm lửa, nhện. Quái ngã xuống đôi khi cũng để lại trứng.", 17, Color("e8e0d0"), 420)); info.add_child(P._label("Từ ngày chuông tắt, sinh vật câm nở ra từ trứng đá trong tro. Con nào nở nhờ hơi ấm của một người thì đi theo người đó.", 16, Color("b8c8b0"), 420))
	rows.add_child(P._label(why if why else " ", 18, Color("ff9a78"))); root.reset_size(); root.position = (root.get_viewport_rect().size - root.get_combined_minimum_size()) * 0.5

func _tell_egg(v: VBoxContainer, i: int, e: Dictionary) -> void:
	_show("trung", e); var P: BagUi = story.pack; var whole := need(int(e.clan)); var ripe: bool = e.warm >= whole; var kept: bool = book().keep == i; v.add_child(P._label("Trứng %s" % Cast.KINDS[e.kind][0], 24, Color("f0dcb4"))); v.add_child(P._label(Cast.CLANS[int(e.clan)], 17, Color(Spells.CLANS[int(e.clan)]).lightened(0.2)))
	v.add_child(_bar(e.warm / whole, Color("d8762a"), 420, "Độ ấm %d / %d" % [int(e.warm), int(whole)])); v.add_child(P._label("Trứng cựa mình. Nó sắp nở rồi." if ripe else "Cai ủ một quả trong ngực áo. Đứng cạnh lửa trại ấm nhanh gấp sáu, ngồi bên lửa gấp mười hai. Hạ quái cũng làm trứng ấm thêm." if kept else "Quả này đang nằm trong tổ. Cai chỉ ủ được một quả một lúc.", 17, Color("e8e0d0"), 420))
	v.add_child(P._label("Lối đánh: " + TELLS[e.kind], 16, Color("9fd0ff"), 420)); var h := HFlowContainer.new(); h.add_theme_constant_override("h_separation", 10); h.add_theme_constant_override("v_separation", 8); v.add_child(h)
	if ripe: h.add_child(P._button("Cho nở", func(): var no := hatch(i); if no: fill(no)
	else: close(), true))
	elif not kept: h.add_child(P._button("Ủ quả này", func(): book().keep = i; fill(), true))
	if not ripe: h.add_child(P._button("Vùi tro còn lửa (%d)" % story.bag.count("vp-tro_lua"), func(): fill(embers(i)), false, story.bag.count("vp-tro_lua") == 0))
	h.add_child(P._button("Bỏ hẳn quả trứng?" if sure else "Bỏ quả trứng", func():
		if not sure: sure = true; fill(); return
		sure = false; var b := book(); b.eggs.remove_at(i); b.keep = clampi(b.keep - int(i < b.keep), 0, maxi(0, b.eggs.size() - 1)); story.unsaved = 1.0; fill()))

## What it wears, and what he has for it.
func wear(i: int, place: String, id: String) -> void:      # id "": taken off
	var p: Dictionary = book().pets[i]; if id and not story.bag.take(id): return
	if not p.has("worn"): p.worn = {}
	if p.worn.has(place): story.bag.add(p.worn[place]); p.worn.erase(place)
	if id: p.worn[place] = id
	Sound.flat("mac"); story.unsaved = 1.0; if is_instance_valid(pet) and is_same(pet.data, p): Tack.dress(pet.body, p.worn); pet._bears()
func _places(p: Dictionary) -> Control:
	var P: BagUi = story.pack; var h := HBoxContainer.new(); h.alignment = BoxContainer.ALIGNMENT_CENTER; h.add_theme_constant_override("separation", 14)
	for k: String in Tack.PLACES:
		var id: String = p.get("worn", {}).get(k, ""); var b := Button.new(); b.custom_minimum_size = Vector2(84, 84); b.focus_mode = Control.FOCUS_NONE; b.tooltip_text = Names.of(Tack.PLACE_NAMES[k]) + ("\n%s\n%s" % [Items.name_of(id), Tack.tell(id)] if id else ""); b.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
		for st in [["normal", "o_chon" if slot == k else ""], ["hover", "o_chon" if slot == k else "o_re"], ["pressed", "o_chon"]]: b.add_theme_stylebox_override(st[0], Frame.cell(Items.rank(id) if id else -1, st[1], 84))
		if id: P._icon(b, id, 84)
		else: var l := P._label(Tack.PLACE_NAMES[k], 13, Color(1, 1, 1, 0.45), 66); l.position = Vector2(9, 24); l.size = Vector2(66, 36); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; b.add_child(l)
		b.pressed.connect(func(): Sound.flat("nut"); slot = "" if slot == k else k; fill()); h.add_child(b)
	return h
func _tell_gear(v: VBoxContainer, i: int, p: Dictionary) -> void:
	var P: BagUi = story.pack; var on: String = p.get("worn", {}).get(slot, ""); v.add_child(P._label(Tack.PLACE_NAMES[slot], 24, Color("f0dcb4")))
	var l := ([on] if on else []) + Tack.ALL.keys().filter(func(k): return Tack.place(k) == slot and k != on and story.bag.count(k) > 0)
	for id: String in l:
		var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 10); v.add_child(h); h.add_child(P._framed(id, 64)); var c := VBoxContainer.new(); c.custom_minimum_size.x = 238; c.add_theme_constant_override("separation", 0); h.add_child(c); c.add_child(P._label(Items.name_of(id), 17, Items.col(id).lightened(0.15), 238)); c.add_child(P._label(Tack.tell(id), 14, Color("bfe0b0"), 238))
		var b := P._button("Tháo ra" if id == on else "Đeo", func(): wear(i, slot, "" if id == on else id); fill(), id != on); b.size_flags_vertical = Control.SIZE_SHRINK_CENTER; h.add_child(b)
	if l.is_empty(): v.add_child(P._label("Chưa có món nào. Thợ giáp bán vòng cổ và giáp lưng, thợ kim hoàn bán bùa. Tinh anh ngã xuống đôi khi cũng để lại.", 17, Color("e8e0d0"), 420))
	v.add_child(P._button("Xong", func(): slot = ""; fill()))

func _tell_pet(v: VBoxContainer, i: int, p: Dictionary) -> void:
	_show("thu", p); if slot: _tell_gear(v, i, p); return
	var P: BagUi = story.pack; var out: bool = book().out == i; var st := Pet.age(p.lv); v.add_child(P._label(Cast.KINDS[p.kind][0], 24, Color("f0dcb4"))); v.add_child(P._label(Cast.CLANS[int(p.clan)], 17, Color(Spells.CLANS[int(p.clan)]).lightened(0.2))); v.add_child(P._label("%s · Cấp %d · %s" % [Names.of(AGES[st]), p.lv, Names.of(Bond.called(p))], 18, Color("d8b45a")))
	v.add_child(_bar(1.0 if p.lv >= Pet.TOP else float(p.xp) / up_to(p.lv), Color("b8903a"), 420, "Đã lớn hết cỡ" if p.lv >= Pet.TOP else "Lớn lên %d / %d" % [p.xp, up_to(p.lv)])); v.add_child(_bar(p.full / 100.0, Color("6f9e3a") if p.full >= 20 else Color("b8402a"), 420, "No bụng %d%%" % roundi(p.full) if p.full >= 20 else "Đói: đánh yếu, không lớn thêm")); v.add_child(P._label(TELLS[p.kind], 16, Color("e8e0d0"), 420))
	var l := Spells.skills_of(p.kind, int(p.clan)); for k in 3: v.add_child(P._label("• " + Names.of(Spells.MOB[l[k]]) if k < st else "• %s (cấp %d)" % [Spells.MOB[l[k]], [1, 4, 7][k]], 16, Color("9fd0ff") if k < st else Color(1, 1, 1, 0.4)))
	v.add_child(P._label("U · %s. Hồi chiêu %d giây." % [Spells.MOB[Spells.ELITE[p.kind]], int(Pet.COOL)] if st == 3 else "U · %s (cấp 7)" % Spells.MOB[Spells.ELITE[p.kind]], 16, Color("ffcf70") if st == 3 else Color(1, 1, 1, 0.4)))
	var f := HBoxContainer.new(); f.add_theme_constant_override("separation", 8); v.add_child(f); f.add_child(P._label("Cho ăn:", 17))
	for id: String in FOODS[p.kind]: var n: int = story.bag.count(id); var b := P._button("%s (%d)" % [Items.name_of(id), n], func(): fill(feed(i, id)), id == FOODS[p.kind][0], n == 0); b.add_theme_font_size_override("font_size", 15); f.add_child(b)
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 10); v.add_child(h); h.add_child(P._button("Ở lại tổ" if out else "Cho đi cùng", func(): var no := send(-1 if out else i); fill(no), not out))
	h.add_child(P._button("Thả hẳn, không về nữa?" if sure else "Thả về rừng", func():
		if not sure: sure = true; fill(); return
		sure = false; if hunted(): fill("Đang có quái đuổi theo, chưa đổi được."); return
		let_free(i); fill()))
