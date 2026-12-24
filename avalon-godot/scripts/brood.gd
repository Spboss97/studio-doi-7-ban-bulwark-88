class_name Brood
extends CanvasLayer
## Eggs and what hatches from them (O). Nests lie beside the packs of the six small kinds; one egg at a time is kept warm at his breast, and warmer by a fire; what hatches follows him (Pet), is fed, grows, and fights beside him as its kin do.
## In every village stands a nest house (NestHouse): three basins that keep eggs warm by the clock, also while he is away; the keeper's eggs, of which he chooses the first for nothing; the creatures at home; there he says which three go along with him, and may give out their points anew.
## No creature stands higher than Cai himself. Two points for every level: Pet.STATS.
## The book is bag.brood: {eggs: [{kind, clan, warm}], beds: [egg with at (when it was last looked after) or null, three], pets: [{kind, clan, lv, xp, full, team, st: [four]}], out: which pet goes with him or -1, keep: which egg he keeps warm, gift: he has had his first egg}.

const EGGS := 6; const PETS := 12; const TEAM := 3; const BEDS := 3
const AGAIN := 2100.0      # a nest is laid anew after 35 minutes
const DROP := 0.025; const DROP_TA := 0.20      # how often one of the fallen leaves an egg, and how often an elite
const EMPTY := 0.111      # so much of its fullness goes in a second: a full one lasts fifteen minutes
const BED := 1.0 / 6.0      # how warm a basin keeps an egg: ten minutes for one that needs 100, whether he is there or not
const FOODS := {"soi": ["vp-thit", "vp-ca"], "qua_sat": ["vp-thit", "vp-cu_rung"], "coc_dam": ["vp-ca", "vp-cu_rung"], "doi_do": ["vp-mat_ong", "vp-thit"], "dom_lua": ["vp-tro_lua", "vp-re_son"], "nhen_dem": ["vp-noc_nhen", "vp-thit"]}      # the first is what it likes best
const AGES := ["", "Mới nở", "Đang lớn", "Trưởng thành"]
const TELLS := {"soi": "Lao vào con mồi, cắn rồi nhảy chồm.", "qua_sat": "Bay vòng rồi bổ xuống, cào bằng vuốt.", "coc_dam": "Phun nọc và bùn làm quái chậm lại.", "doi_do": "Bám sườn, hút máu để tự hồi.", "dom_lua": "Đứng xa bắn cầu lửa ra nhiều phía.", "nhen_dem": "Giăng tơ giữ chân, chích nọc."}
var story: Node3D; var world: Node3D; var pet: Pet; var nests: Array[Nest] = []; var root := PanelContainer.new(); var rows := VBoxContainer.new(); var sel := ["egg", 0]; var tab := "egg"; var sure := false; var house: NestHouse; var keeper: Folk; var here := false; var cai := 0; var view := SubViewport.new(); var stand := Node3D.new(); var shown := ""; var t := 0.0; var since := 0.0; var laid := false; var told := {}; var bond := Bond.new(); var slot := ""; var rng := RandomNumberGenerator.new()

static func fresh() -> Dictionary: return {"eggs": [], "beds": [null, null, null], "pets": [], "out": -1, "keep": 0, "gift": false}
static func need(clan: int) -> float: return 150.0 if clan >= 6 else 100.0      # the strong clans take longer
static func up_to(lv: int) -> int: return 18 + 9 * (lv - 1)      # as many of the fallen as Cai himself needs
static func born(kind: String, clan: int) -> Dictionary: return {"kind": kind, "clan": clan, "lv": 1, "xp": 0, "full": 70.0, "team": false, "st": [0, 0, 0, 0], "worn": {}, "bond": 0.0}
static func _of(q: Variant) -> bool: return q is Dictionary and q.get("kind", "") in Pet.KINDS and (q.get("clan") is float or q.get("clan") is int) and int(q.clan) >= 0 and int(q.clan) < 11
static func _num(q: Variant, or_ := 0.0) -> float: return float(q) if q is float or q is int else or_
static func clean(d: Variant, most := Pet.TOP) -> Dictionary:      # as it was saved; whatever is wrong in it is left out. most: how high Cai stands
	var b := fresh(); if not d is Dictionary: return b
	var l: Variant = d.get("eggs"); if l is Array: for q in l: if _of(q) and b.eggs.size() < EGGS: b.eggs.append(_egg(q))
	l = d.get("beds"); if l is Array: for i in mini(BEDS, l.size()): if _of(l[i]): b.beds[i] = _egg(l[i]); b.beds[i].at = _num(l[i].get("at"))
	l = d.get("pets"); if l is Array: for q in l: if _of(q) and b.pets.size() < PETS: b.pets.append(_pet(q, most, b.pets))
	b.out = clampi(int(_num(d.get("out"), -1.0)), -1, b.pets.size() - 1); if b.out >= 0 and not b.pets[b.out].team: b.out = -1
	b.keep = clampi(int(_num(d.get("keep"))), 0, maxi(0, b.eggs.size() - 1)); b.gift = d.get("gift") is bool and d.gift; return b
static func _egg(q: Dictionary) -> Dictionary: return {"kind": String(q.kind), "clan": int(q.clan), "warm": clampf(_num(q.get("warm")), 0.0, need(int(q.clan)))}
static func _pet(q: Dictionary, most: int, others: Array) -> Dictionary:
	var lv := clampi(int(_num(q.get("lv"), 1.0)), 1, clampi(most, 1, Pet.TOP)); var p := {"kind": String(q.kind), "clan": int(q.clan), "lv": lv, "xp": clampi(int(_num(q.get("xp"))), 0, up_to(lv)), "full": clampf(_num(q.get("full"), 50.0), 0.0, 100.0), "team": false, "st": [0, 0, 0, 0], "worn": Tack.fit(q.get("worn")), "bond": clampf(_num(q.get("bond")), 0.0, 100.0)}
	p.team = (not q.has("team") or q.team is bool and q.team) and team(others) < TEAM; var st: Variant = q.get("st"); if st is Array and st.size() == 4: p.st = st.map(func(x): return clampi(int(_num(x)), 0, lv)); if Pet.left(p) < 0: p.st = [0, 0, 0, 0]
	return p
static func team(l: Array) -> int: return l.filter(func(p): return p.team).size()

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
	for i in 3: await get_tree().process_frame
	if not is_inside_tree() or Prologue.wanted() or story.bag.silent: return
	settle(); lay_nests(); bring()

# ---------------------------------------------------------------- the nest house of a village
static func village(w: Node3D) -> bool: return w.key in ["mo-dau-song-ru", "trai-dam-lay"] or w.plan.has("city") or String(w.key).ends_with("-m01")
const LINES := ["Khẽ thôi. Quả ở giữa vừa cựa mình đấy.", "Từ ngày chuông tắt, chim trong vùng không đẻ nữa. Chỉ còn những quả trứng đá nằm trong tro là còn ấm.", "Ai cũng bảo tôi điên, đi ủ trứng của quái. Nhưng con nào nở nhờ hơi người thì không cắn người.", "Cứ gửi trứng ở đây. Than trong lò này chưa tắt đêm nào."]
const SMALL := ["Sói con hay gặm giày. Đừng để giày gần chậu tro.", "Trứng cóc lúc nào cũng ẩm. Cứ mặc nó, đừng lau.", "Con quạ nhà tôi biết đếm đến bốn. Nó đếm bữa ăn.", "Đói thì chúng đánh yếu đi. Người cũng vậy thôi.", "Đừng bắt nó giỏi hơn mình. Nó nhìn mình mà lớn."]
func settle() -> void:
	if house or not village(world): return
	var p := _yard(); if p == Vector2.INF: push_warning("no room for a nest house on " + world.key); return
	house = NestHouse.build(self, p, clampf(Vector2(0, 1).angle_to(Vector2(world.plan.camp[0], world.plan.camp[1]) - p) * -0.25, -0.35, 0.35) if world.plan.has("camp") else 0.0); story.add_child(house); world.solid(house.to, 0.0, Vector2(NestHouse.ROOM, 0.0)); way().block(p, NestHouse.ROOM); if world.herd.way != way(): world.herd.way.block(p, NestHouse.ROOM)
	world.part(p, 1.7)
	var land := int(world.plan.get("land", world.plan.get("chapter", 1)))
	for k in 60:      # who looks after it stands at its side
		var a := house.turn_ + (1.0 if k % 2 else -1.0) * (1.25 + 0.05 * (k / 2)); var q := p + Vector2(sin(a), cos(a)) * (1.95 + 0.02 * k); if not _free(q, 0.42, 1.5): continue
		keeper = Folk.make(_keeper(land), "Người Giữ Tổ", LINES, q, atan2(p.x - q.x, p.y - q.y) * 0.0 + house.turn_, Land.floor_at); keeper.hero = story.hero; keeper.collision_layer = 4; keeper.id = "giu_to"; keeper.small = SMALL.duplicate(); world.layer[5].add_child(keeper); world.folk.append(keeper); break
func _keeper(land: int) -> Actor:      # nobody else of the villages looks like the one who sits by the ash all night
	var w: Array = Cast.WARDROBE[clampi(land, 1, 10) - 1]; return Actor.make("chu_duoc", -1, {"pal": {"1": w[3], "2": w[1], "3": w[2], "4": w[4]}})
func way() -> Way: return world.roads
func _free(p: Vector2, room: float, folk: float) -> bool:
	return way().room(p) > room and world.walked[way().cell(p)] != Way.FAR and Land.deck(p.x, p.y) < -9 and Land.depth(p.x, p.y) < 0.02 and Hero.dry(p) and world.folk.all(func(f): return Vector2(f.position.x, f.position.z).distance_to(p) > folk) and story.trade.bells.all(func(b): return b.wake.distance_to(p) > 1.4) and story.boxes.all(func(b): return not is_instance_valid(b) or Vector2(b.to.x, b.to.z).distance_to(p) > 1.4) and get_tree().get_nodes_in_group("loot").all(func(l): return l == house or Vector2(l.to.x, l.to.z).distance_to(p) > (3.7 if room > 1.0 else 1.2))
func _yard() -> Vector2:      # near the fire of the village, off the way, with room before it, and so that nobody and nothing is shut in by it
	var hub := Vector2(world.plan.camp[0], world.plan.camp[1]) if world.plan.has("camp") else Vector2(world.plan.start[0], world.plan.start[1]); var a := Vector2(world.plan.start[0], world.plan.start[1]); var b := Vector2(world.plan.exit[0], world.plan.exit[1]); var found := []; var r := way()
	for k in r.nx * r.nz:
		if k % 2: continue
		var p := r.spot(k); if p.distance_to(hub) > 17.0 or p.distance_to(a) < 3.4 or p.distance_to(b) < 3.4 or r.room(p) < 1.18 or not _free(p, 1.18, 2.5): continue
		var flat := 0.0; for i in 8: var q := p + Vector2.from_angle(i * TAU / 8) * 1.0; flat = maxf(flat, absf(Land.floor_at(q.x, q.y) - Land.floor_at(p.x, p.y)))
		if flat > 0.22: continue
		var open := 0.0; for i in 7: open += minf(r.room(p + Vector2.from_angle(PI / 2 + (i - 3) * 0.4) * 2.1), 0.9)
		if r.room(p + Vector2(0, 1.7)) < 0.4: continue
		found.append([open * 1.1 + minf(r.room(p), 1.5) * 2.0 + minf(world.off(p), 2.6) * 1.6 - absf(p.distance_to(hub) - 6.0) * (0.32 if p.distance_to(hub) > 6.0 else 0.6) - flat * 5.0, p])
	found.sort_custom(func(x, y): return x[0] > y[0]); var need_: Array = world.folk.map(func(f): return Vector2(f.position.x, f.position.z)) + story.trade.bells.map(func(q): return q.wake) + story.boxes.filter(func(q): return is_instance_valid(q) and not q.breaks()).map(func(q): return Vector2(q.to.x, q.to.z)) + [b]
	var there := func(far: PackedInt32Array, n: Vector2) -> bool: return range(33).any(func(i): return far[r.cell(n if i == 32 else n + Vector2.from_angle(i * TAU / 16) * (0.95 if i < 16 else 1.3))] != Way.FAR)
	var now := r.spread(a, 0.34); need_ = need_.filter(func(n): return there.call(now, n))      # who cannot be reached anyhow is not shut in by it
	for q in found.slice(0, 40):
		var land := r.land.duplicate(); var air := r.air.duplicate(); r.block(q[1], NestHouse.ROOM); var far := r.spread(a, 0.34); r.land = land; r.air = air
		if need_.all(func(n): return there.call(far, n)): return q[1]
	return Vector2.INF
func at_hand(me: Vector3, best: float) -> Loot:      # the house or one of those at home, when Cai stands before it
	if house == null: return null
	var p := Vector2(me.x, me.z); var to_ := house.flat() - p; var o: Loot = house if to_.length() < best + 0.5 else null; var most := 1.25
	for h in house.stay:      # one of them he must look at; one that runs about his feet does not come before the house
		var d := h.at.distance_to(p); var a := absf(angle_difference(story.hero.facing, atan2(h.at.x - p.x, h.at.y - p.y)))
		if d < most and a < (0.6 if to_.length() < best + 0.5 else 2.0): most = d; o = h
	return o
func near_house() -> bool: return house != null and house.flat().distance_to(world.herd.here()) < 4.5
func use_house(o: Loot) -> void:
	open(); if visible and o is NestHouse.Home_: tab = "pet"; sel = ["pet", book().pets.find(o.data)]; fill()
func cost() -> int: return 200 + 100 * int(world.plan.get("land", world.plan.get("chapter", 1)))
func shelf() -> Array:      # the keeper's eggs: all six kinds, of the clan that rules this land
	var land := str(clampi(int(world.plan.get("land", world.plan.get("chapter", 1))), 1, 10)); if clans.is_empty(): clans = JSON.parse_string(FileAccess.get_file_as_string("res://maps/quai.json")).vung
	return Pet.KINDS.map(func(k): return {"kind": k, "clan": int(clans[land].toc[Pet.KINDS.find(k) % 2]), "warm": 0.0})
static var clans := {}
func buy(i: int) -> String:      # the first is a gift
	var b := book(); if b.eggs.size() >= EGGS: return "Cai đã mang đủ %d quả trứng." % EGGS
	if b.gift and not story.bag.take("vp-dong_vang", cost()): return "Không đủ đồng vàng."
	b.gift = true; b.eggs.append(shelf()[i]); if b.eggs.size() == 1: b.keep = 0
	story.unsaved = 0.5; Sound.flat("nhat"); return ""
func lay_down(i: int) -> String:      # from his coat into a basin
	var b := book(); var k: int = b.beds.find(null); if k < 0: return "Ba chậu tro đều đã có trứng."
	b.beds[k] = _lift(i); b.beds[k].at = Time.get_unix_time_from_system(); story.unsaved = 0.5; house.look(); return ""
func take_up(k: int) -> String:
	var b := book(); if b.eggs.size() >= EGGS: return "Cai đã mang đủ %d quả trứng." % EGGS
	tend(); var e: Dictionary = b.beds[k]; e.erase("at"); b.beds[k] = null; b.eggs.append(e); story.unsaved = 0.5; house.look(); return ""
func _lift(i: int) -> Dictionary: var b := book(); var e: Dictionary = b.eggs[i]; b.eggs.remove_at(i); b.keep = clampi(b.keep - int(i < b.keep), 0, maxi(0, b.eggs.size() - 1)); return e
func tend() -> void:      # the basins, by the clock
	var now := Time.get_unix_time_from_system()
	for e in book().beds:
		if e == null: continue
		var whole := need(int(e.clan)); var was: float = e.warm; e.warm = minf(whole, was + maxf(0.0, now - float(e.at)) * BED); e.at = now
		if was < whole and e.warm >= whole: Sound.flat("bi-mat"); story.hud.tell("%s ở Nhà Ấp sắp nở" % ("Trứng %s" % Cast.KINDS[e.kind][0]), pic_of("trung", e)); story.unsaved = 1.0
func join(i: int) -> String:      # goes along from now on, or stays at home
	var p: Dictionary = book().pets[i]; if not p.team and team(book().pets) >= TEAM: return "Đội đi theo đã đủ %d con." % TEAM
	if p.team and book().out == i: var no := send(-1); if no: return no
	p.team = not p.team; story.unsaved = 1.0; house.look(); return ""

# ---------------------------------------------------------------- its points
func spend(i: int, stat: int, n := 1) -> String:
	var p: Dictionary = book().pets[i]; n = mini(n, mini(Pet.left(p), int(p.lv) - int(p.st[stat]))); if n <= 0: return "Chưa có điểm. Mỗi cấp được 2 điểm." if Pet.left(p) <= 0 else "Mỗi chỉ số không cao hơn cấp của nó."
	p.st[stat] += n; Sound.flat("nut"); _dirty(1.0); _again(p); return ""
func unlearn(i: int) -> void: var p: Dictionary = book().pets[i]; p.st = [0, 0, 0, 0]; _dirty(1.0); _again(p)
func _again(p: Dictionary) -> void: if is_instance_valid(pet) and is_same(pet.data, p): pet.grow()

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
		if story.boxes.any(func(q): return is_instance_valid(q) and Vector2(q.to.x, q.to.z).distance_to(p) < 1.9) or story.beds.any(func(q): return q.distance_to(p) < 1.8) or story.foes.any(func(f): return f.home.distance_to(p) < 4.0) or nests.any(func(q): return Vector2(q.to.x, q.to.z).distance_to(p) < 5.0) or house and house.flat().distance_to(p) < 6.0: continue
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
	var d := since; since = 0.0; var b := book(); tend()
	if cai != story.bag.level: cai = story.bag.level; for p in b.pets: grow(p, 0)      # who waited for him goes on growing
	if b.eggs: heat(warmth() * d)
	if is_instance_valid(pet): var was: float = pet.data.full; pet.data.full = maxf(0.0, was - EMPTY * d * (1.0 - Tack.sum(pet.gear(), "no"))); if was >= 20.0 and pet.data.full < 20.0: story.hud.tell("%s đói rồi. Nhấn O để cho ăn." % Cast.KINDS[pet.kind][0], pic_of("thu", pet.data))
func heat(n: float) -> void:      # the egg he keeps warm
	var b := book(); if b.eggs.is_empty(): return
	var e: Dictionary = b.eggs[clampi(b.keep, 0, b.eggs.size() - 1)]; var whole := need(int(e.clan)); if e.warm >= whole: return
	e.warm = minf(whole, e.warm + n); _dirty(20.0); if e.warm >= whole: Sound.flat("bi-mat"); story.hud.tell("%s sắp nở. Nhấn O." % ("Trứng %s" % Cast.KINDS[e.kind][0]), pic_of("trung", e)); story.unsaved = 1.0

func _fell(f: Beast) -> void:
	heat(3.0); feed_growth(20 if f.elite else 5)
	if f.kind in Pet.KINDS and rng.randf() < (DROP_TA if f.elite else DROP) and Hero.dry(f.at) and world.free_at(f.at, 0.22): lay(f.kind, f.clan, f.at, rng.randf() * TAU, "", true)
	if f.elite and (is_instance_valid(pet) or book().pets) and rng.randf() < 0.12 and Hero.dry(f.at): story.scatter([Tack.roll(rng, story.chapter)], Vector3(f.at.x, Land.floor_at(f.at.x, f.at.y), f.at.y))      # what the great ones wore, for his own
func boss_fell(_f: Node3D) -> void: heat(30.0); feed_growth(60)
func feed_growth(n: int) -> void:      # the one beside him learns by it, the others of the three a little
	if is_instance_valid(pet) and not pet.hungry(): grow(pet.data, n)
	for p in book().pets: if p.team and p.full >= 20.0 and not (is_instance_valid(pet) and is_same(p, pet.data)): grow(p, ceili(n * 0.4))
func cap() -> int: return mini(story.bag.level, Pet.TOP)      # none of them stands higher than Cai
func grow(p: Dictionary, n: int) -> void:
	var was: int = p.lv; p.xp += n; while p.lv < cap() and p.xp >= up_to(p.lv): p.xp -= up_to(p.lv); p.lv += 1
	if p.lv >= cap(): p.xp = 0 if p.lv >= Pet.TOP else mini(p.xp, up_to(p.lv))      # what it learned is not lost: it waits for him
	if n: _dirty()
	if p.lv == was: return
	story.unsaved = 1.0; Sound.flat("cap"); story.hud.tell("%s lên cấp %d" % [Cast.KINDS[p.kind][0], p.lv], pic_of("thu", p)); if Pet.left(p) > 0: story.hud.tell("Có %d điểm chỉ số. Nhấn O để cộng." % Pet.left(p), pic_of("thu", p))
	if Pet.age(p.lv) > Pet.age(was): story.hud.shout("%s đã lớn hơn" % Cast.KINDS[p.kind][0] if p.lv < 10 else "%s đã trưởng thành" % Cast.KINDS[p.kind][0], 1.8); if p.lv >= 10: story.hud.tell("Nhấn U để nó dùng %s" % Spells.MOB[Spells.ELITE[p.kind]], pic_of("thu", p))
	if is_instance_valid(pet) and is_same(pet.data, p): pet.grow(); pet.life = pet.top; story.hero.cast(Spells.shine(pet.global_position, Color(Spells.CLANS[pet.clan]), 0.9))

# ---------------------------------------------------------------- hatching, and who goes with him
func bring(new := false, at := Vector2.INF, turn := 0.0) -> void:
	if is_instance_valid(pet):
		if new: story.hero.cast(Spells.shine(pet.global_position, Color(Spells.CLANS[pet.clan]), 0.5))
		pet.remove_from_group("thu"); pet.queue_free()
	pet = null; if house: house.look()
	var b := book(); if b.out < 0 or b.out >= b.pets.size(): return
	var p := at if at != Vector2.INF else Pet.beside(world); pet = Pet.raise(b.pets[b.out], world, p, turn if at != Vector2.INF else story.hero.facing); world.layer[5].add_child(pet); world._glide(pet)
	if new and at == Vector2.INF: story.hero.cast(Spells.shine(pet.global_position, Color(Spells.CLANS[pet.clan]), 0.6))
func hunted() -> bool: return world.herd.all.any(func(b): return b.mood == "hunt" and b.at.distance_to(world.herd.here()) < 12.0) or story.foes.any(func(f): return is_instance_valid(f) and f.awake and not f.dead)
func send(i: int) -> String:      # this one goes with him, or none (-1)
	if hunted(): return "Đang có quái đuổi theo, chưa đổi được."
	if i >= 0 and not book().pets[i].team: return "Nó đang ở Nhà Ấp. Hãy về làng để đón nó vào đội."
	book().out = i; story.unsaved = 1.0; bring(true); return ""

const SHAKES := 3.4      # seconds from the first stir to the burst
func hatch(i: int, bed := false) -> String:
	var b := book(); var l: Array = b.beds if bed else b.eggs; if i < 0 or i >= l.size() or l[i] == null or l[i].warm < need(int(l[i].clan)): return "Trứng chưa đủ ấm."
	if b.pets.size() >= PETS: return "Nhà Ấp đã đủ %d con. Hãy thả bớt một con." % PETS
	var room := team(b.pets) < TEAM; if not room and not near_house(): return "Đội đi theo đã đủ %d con. Hãy cho nở ở Nhà Ấp." % TEAM
	if hunted(): return "Đang có quái đuổi theo, chưa ấp nở được."
	var e: Dictionary = l[i]; if bed: l[i] = null; house.look()
	else: _lift(i)
	var p := born(e.kind, int(e.clan)); p.team = room; b.pets.append(p); story.unsaved = 0.2      # written down at once: nothing is lost if he walks away now
	if room: b.out = b.pets.size() - 1; if is_instance_valid(pet): bring_away()
	_open_shell(e, p); return ""
func bring_away() -> void: story.hero.cast(Spells.shine(pet.global_position, Color(Spells.CLANS[pet.clan]), 0.5)); pet.remove_from_group("thu"); pet.queue_free(); pet = null
func _open_shell(e: Dictionary, p: Dictionary) -> void:
	var h: Hero = story.hero; var q := world.herd.here() as Vector2; var a := h.facing
	for k in 12: var w := a + (k + 1) / 2 * 0.5 * (1 if k % 2 else -1); var x: Vector2 = world.herd.here() + Vector2(sin(w), cos(w)) * 1.35; if world.roads.room(x) > 0.35 and Hero.dry(x) and world.roads.straight(world.herd.here(), x, 0.2): q = x; break
	var egg := Egg.make(e.kind, int(e.clan), 1.0); story.add_child(egg); egg.position = Vector3(q.x, Land.floor_at(q.x, q.y), q.y); var face_ := atan2(h.global_position.x - q.x, h.global_position.z - q.y); egg.rotation.y = face_; var c := Color(Spells.CLANS[int(e.clan)]); h.cast(Spells.shine(egg.position, c, 0.5))
	var w := egg.create_tween(); w.tween_method(func(x: float): egg.rocks = 0.25 + 0.75 * x; egg.crack(x), 0.0, 1.0, SHAKES).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD); for k in 3: get_tree().create_timer(0.9 + k * 0.9, false).timeout.connect(func(): if is_instance_valid(egg): Sound.at("trung-xuong", egg.global_position, -6.0 + 2.0 * k))
	await w.finished
	if not is_inside_tree() or not is_instance_valid(egg): return
	egg.burst(); Sound.at("vo", egg.global_position, -5.0); h.cast(Spells.shine(egg.position, c.lightened(0.2), 1.2)); var b := book()
	if not p.team:      # there is no room among the three: it stays with the keeper
		if house: house.look(); for o in house.stay: if is_same(o.data, p): o.at = q; o.facing = face_
		Sound.at("keu-" + p.kind, egg.global_position, -4.0); story.hud.shout("%s đã nở" % Cast.KINDS[p.kind][0], 1.8); story.hud.tell("Nó ở lại Nhà Ấp cho đến khi được gọi đi.", pic_of("thu", p)); return
	if b.out < 0 or b.out >= b.pets.size() or not is_same(b.pets[b.out], p): return
	bring(false, q, face_); pet.grow(true); pet.rest = 2.0; pet.safe = 2.0; var full: Vector3 = pet.body.skel.scale; pet.body.skel.scale = full * 0.3; var g := pet.create_tween(); g.tween_property(pet.body.skel, "scale", full, 0.8).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	Sound.at("keu-" + pet.kind, pet.global_position, -4.0); pet.body.play("howl" if pet.body.player.has_animation("howl") else "attack2", 0.9); story.hud.shout("%s đã nở" % Cast.KINDS[p.kind][0], 1.8); story.hud.tell("Nó nhận ra hơi ấm của Cai và sẽ đi theo.", pic_of("thu", p))
	if not story.bag.done.has("thu-dau"): story.bag.done["thu-dau"] = 1; story.bag.add("yp-co_da"); story.hud.tell("Có một chiếc vòng cổ trong tổ. Nhấn O để đeo cho nó.", "yp-co_da")

func feed(i: int, food: String) -> String:
	var p: Dictionary = book().pets[i]; if p.full > 92.0: return "Nó no rồi."
	if not story.bag.take(food): return ""
	var likes: bool = FOODS[p.kind][0] == food; p.full = minf(100.0, p.full + (40.0 if likes else 25.0)); Sound.flat("cai-uong"); grow(p, 12 if likes else 6); if is_instance_valid(pet) and is_same(pet.data, p): pet.life = minf(pet.top, pet.life + pet.top * 0.4); if pet.down: pet.lying = minf(pet.lying, 0.1)
	return ""
func embers(i: int, bed := false) -> String:      # a pinch of live embers in the nest
	var e: Dictionary = (book().beds if bed else book().eggs)[i]; if e.warm >= need(int(e.clan)): return "Trứng đã đủ ấm."
	if not story.bag.take("vp-tro_lua"): return "Cần tro còn lửa."
	e.warm = minf(need(int(e.clan)), e.warm + 25.0); return ""
func let_free(i: int) -> void:
	var b := book(); for k in b.pets[i].get("worn", {}).values(): story.bag.add(k)      # it goes, what it wore stays
	b.pets.remove_at(i); if b.out == i: b.out = -1; bring(true)
	elif b.out > i: b.out -= 1
	if house: house.look()
	story.unsaved = 1.0

# ---------------------------------------------------------------- the window (O) and its great skill (U)
func open() -> void:
	if story.hero.down or story.hero.busy or world.film != null: return
	Sound.flat("nut"); visible = true; story.hero.busy = true; get_tree().paused = true; sure = false; slot = ""; here = near_house(); tend(); var b := book()
	if b.out >= 0: tab = "pet"; sel = ["pet", b.out]
	elif b.eggs: tab = "egg"; sel = ["egg", b.keep]
	elif here: tab = "egg"; sel = ["shelf", 0]
	else: tab = "pet" if b.pets else "egg"; sel = [tab, 0]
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
	var r := TextureRect.new(); r.texture = picture(pic_of("thu" if what == "pet" else "trung", q)); r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; r.position = Vector2(10, 8); r.size = Vector2(68, 68); r.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(r); b.tooltip_text = Cast.beast_name(q.kind, int(q.clan)); b.pressed.connect(func(): Sound.flat("nut"); sel = [what, i]; sure = false; slot = ""; fill())
	if what != "shelf":
		var share_: float = q.full / 100.0 if what == "pet" else q.warm / need(int(q.clan)); for k in 2: var c := ColorRect.new(); c.color = Color(0, 0, 0, 0.7) if k == 0 else Color("ff9a3c") if what != "pet" else Color("8fc04a") if share_ >= 0.2 else Color("d8502e"); c.position = Vector2(12, 75); c.size = Vector2(64.0 * (1.0 if k == 0 else share_), 5); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(c)
	if what == "pet":
		P._count(b, str(q.lv), 86, 16); if Pet.left(q) > 0: var u := P._label("+", 24, Color("8fe0a0")); u.position = Vector2(64, 2); u.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(u)
	if what == "egg" and i == book().keep or what == "pet" and i == book().out: var w := ColorRect.new(); w.color = Color("e8b860"); w.position = Vector2(14, 13); w.size = Vector2(10, 10); w.rotation = PI / 4; w.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(w)
	return b
func _shelf(v: VBoxContainer, title: String, tip: String, cells: Array) -> void:
	var P: BagUi = story.pack; v.add_child(P._label(title, 21, Color("f0dcb4"))); if tip: v.add_child(P._label(tip, 14, Color(1, 1, 1, 0.5)))
	var g := GridContainer.new(); g.columns = 4; g.add_theme_constant_override("h_separation", 8); g.add_theme_constant_override("v_separation", 8); v.add_child(g); for c in cells: g.add_child(c)

func fill(why := "") -> void:
	for q in rows.get_children(): rows.remove_child(q); q.queue_free()
	var P: BagUi = story.pack; var b := book(); var top := HBoxContainer.new(); top.add_theme_constant_override("separation", 12); rows.add_child(top); var ti := Frame.title(P._label("Nhà Ấp" if here else "Tổ ấp và quái đồng minh"), 30); ti.size_flags_horizontal = Control.SIZE_EXPAND_FILL; top.add_child(ti)
	for q in [["egg", "Trứng"], ["pet", "Quái đồng minh"]]: top.add_child(P._button(q[1], func(): tab = q[0]; sel = [tab, 0]; sure = false; slot = ""; fill(), tab == q[0]))
	top.add_child(P._button("Đóng  (O)", close)); _right()
	var two := HBoxContainer.new(); two.add_theme_constant_override("separation", 26); rows.add_child(two); var left := VBoxContainer.new(); left.custom_minimum_size.x = 376; left.add_theme_constant_override("separation", 7); two.add_child(left)
	if tab == "egg":
		_shelf(left, "%s  %d/%d" % [Names.of("Trứng mang theo"), b.eggs.size(), EGGS], "◆ quả Cai đang ủ trong ngực áo", range(EGGS).map(func(i): return _cell("egg", i, b.eggs[i] if i < b.eggs.size() else null)))
		_shelf(left, "%s  %d/%d" % [Names.of("Chậu tro ấm ở Nhà Ấp"), b.beds.filter(func(e): return e != null).size(), BEDS], "Ấm dần cả khi Cai đi xa", range(BEDS).map(func(i): return _cell("bed", i, b.beds[i])))
		if here: _shelf(left, "Chọn trứng của người giữ tổ", "Quả đầu tiên được tặng" if not b.gift else "%d đồng vàng một quả" % cost(), range(6).map(func(i): return _cell("shelf", i, shelf()[i])))
	else:
		var go := range(b.pets.size()).filter(func(i): return b.pets[i].team); var home := range(b.pets.size()).filter(func(i): return not b.pets[i].team)
		_shelf(left, "%s  %d/%d" % [Names.of("Đội đi theo"), go.size(), TEAM], "◆ con đang đi cùng Cai", range(TEAM).map(func(i): return _cell("pet", go[i] if i < go.size() else 99, b.pets[go[i]] if i < go.size() else null)))
		_shelf(left, "%s  %d/%d" % [Names.of("Ở Nhà Ấp"), home.size(), PETS - go.size()], "Đổi đội ở Nhà Ấp trong làng" if not here else "Chọn một con để đổi đội", range(maxi(8, home.size())).map(func(i): return _cell("pet", home[i] if i < home.size() else 99, b.pets[home[i]] if i < home.size() else null)))
	var box := PanelContainer.new(); box.add_theme_stylebox_override("panel", Frame.of("o_lom", 32.0, Vector2(12, 10))); var mid_ := VBoxContainer.new(); mid_.add_theme_constant_override("separation", 10); two.add_child(mid_); mid_.add_child(box); if sel[0] == "pet" and b.pets: mid_.add_child(_places(b.pets[sel[1]]))
	var pic := TextureRect.new(); pic.texture = view.get_texture(); pic.custom_minimum_size = Vector2(330, 420); pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED; box.add_child(pic)
	var info := VBoxContainer.new(); info.custom_minimum_size = Vector2(430, 560); info.add_theme_constant_override("separation", 7); two.add_child(info); var i := int(sel[1])
	match sel[0]:
		"egg" when i < b.eggs.size(): _tell_egg(info, i, b.eggs[i], false)
		"bed" when b.beds[i] != null: _tell_egg(info, i, b.beds[i], true)
		"shelf": _tell_shelf(info, i, shelf()[i])
		"pet" when i < b.pets.size(): _tell_pet(info, i, b.pets[i])
		_: _show_nobody(); info.add_child(P._label("Chưa có quả trứng nào." if tab == "egg" else "Chưa có con nào.", 22, Color("f0dcb4"))); info.add_child(P._label("Tìm ổ trứng cạnh những bầy quái nhỏ: sói, quạ, cóc, dơi, đốm lửa, nhện. Quái ngã xuống đôi khi cũng để lại trứng.", 17, Color("e8e0d0"), 420)); info.add_child(P._label("Người giữ tổ trong mỗi làng tặng quả trứng đầu tiên.", 17, Color("e8e0d0"), 420)) if not b.gift else null; info.add_child(P._label("Từ ngày chuông tắt, sinh vật câm nở ra từ trứng đá trong tro. Con nào nở nhờ hơi ấm của một người thì đi theo người đó.", 16, Color("b8c8b0"), 420))
	rows.add_child(P._label(why if why else " ", 18, Color("ff9a78"))); root.reset_size(); root.position = (root.get_viewport_rect().size - root.get_combined_minimum_size()) * 0.5
func _right() -> void:      # what is chosen may be gone since
	var b := book()
	if tab == "pet": if b.pets: sel = ["pet", clampi(sel[1], 0, b.pets.size() - 1)]
	elif sel[0] == "shelf" and here: pass
	elif sel[0] == "bed" and b.beds[sel[1]] != null: pass
	elif b.eggs: sel = ["egg", clampi(sel[1] if sel[0] == "egg" else 0, 0, b.eggs.size() - 1)]
	elif b.beds.any(func(e): return e != null): sel = ["bed", range(BEDS).filter(func(i): return b.beds[i] != null)[0]]
	else: sel = ["shelf", 0] if here else ["egg", 0]

func _tell_shelf(v: VBoxContainer, i: int, e: Dictionary) -> void:
	_show("trung", e); var P: BagUi = story.pack; v.add_child(P._label("Trứng %s" % Cast.KINDS[e.kind][0], 24, Color("f0dcb4"))); v.add_child(P._label(Cast.CLANS[int(e.clan)], 17, Color(Spells.CLANS[int(e.clan)]).lightened(0.2))); v.add_child(P._label("Lối đánh: " + TELLS[e.kind], 16, Color("9fd0ff"), 420))
	var l := Spells.skills_of(e.kind, int(e.clan)); for k in 3: v.add_child(P._label("• " + Names.of(Spells.MOB[l[k]]), 16, Color("e8e0d0")))
	v.add_child(P._label("U · %s" % Spells.MOB[Spells.ELITE[e.kind]], 16, Color("ffcf70"))); v.add_child(P._label("Người giữ tổ tặng Cai quả đầu tiên. Hãy chọn một loài." if not book().gift else "Giá %d đồng vàng. Cai có %d." % [cost(), story.bag.count("vp-dong_vang")], 17, Color("e8e0d0"), 420))
	v.add_child(P._button("Nhận quả này" if not book().gift else "Mua quả này", func(): var no := buy(i); if no: fill(no)
	else: sel = ["egg", book().eggs.size() - 1]; fill(), true, book().gift and story.bag.count("vp-dong_vang") < cost()))

func _tell_egg(v: VBoxContainer, i: int, e: Dictionary, bed: bool) -> void:
	_show("trung", e); var P: BagUi = story.pack; var whole := need(int(e.clan)); var ripe: bool = e.warm >= whole; var kept: bool = not bed and book().keep == i; v.add_child(P._label("Trứng %s" % Cast.KINDS[e.kind][0], 24, Color("f0dcb4"))); v.add_child(P._label(Cast.CLANS[int(e.clan)], 17, Color(Spells.CLANS[int(e.clan)]).lightened(0.2)))
	v.add_child(_bar(e.warm / whole, Color("d8762a"), 420, "Độ ấm %d / %d" % [int(e.warm), int(whole)])); v.add_child(P._label("Trứng cựa mình. Nó sắp nở rồi." if ripe else "Quả này nằm trong chậu tro ấm. Còn khoảng %d phút, kể cả khi Cai đi xa hay nghỉ chơi." % ceili((whole - e.warm) / BED / 60.0) if bed else "Cai ủ một quả trong ngực áo. Đứng cạnh lửa trại ấm nhanh gấp sáu, ngồi bên lửa gấp mười hai. Hạ quái cũng làm trứng ấm thêm." if kept else "Quả này đang nằm trong tổ. Cai chỉ ủ được một quả một lúc.", 17, Color("e8e0d0"), 420))
	v.add_child(P._label("Lối đánh: " + TELLS[e.kind], 16, Color("9fd0ff"), 420)); var h := HFlowContainer.new(); h.add_theme_constant_override("h_separation", 10); h.add_theme_constant_override("v_separation", 8); v.add_child(h)
	if bed and not here: v.add_child(P._label("Về Nhà Ấp ở bất cứ làng nào để lấy trứng.", 16, Color("b8c8b0"), 420)); return
	if ripe: h.add_child(P._button("Cho nở", func(): var no := hatch(i, bed); if no: fill(no)
	else: close(), true))
	elif not kept and not bed: h.add_child(P._button("Ủ quả này", func(): book().keep = i; fill(), true))
	if bed: h.add_child(P._button("Cầm theo", func(): fill(take_up(i))))
	elif here: h.add_child(P._button("Đặt vào chậu tro", func(): fill(lay_down(i)), not ripe))
	if not ripe: h.add_child(P._button("Vùi tro còn lửa (%d)" % story.bag.count("vp-tro_lua"), func(): fill(embers(i, bed)), false, story.bag.count("vp-tro_lua") == 0))
	if not bed: h.add_child(P._button("Bỏ hẳn quả trứng?" if sure else "Bỏ quả trứng", func():
		if not sure: sure = true; fill(); return
		sure = false; _lift(i); story.unsaved = 1.0; fill()))

## What it wears, and what he has for it.
func wear(i: int, place: String, id: String) -> void:      # id "": taken off
	var p: Dictionary = book().pets[i]; if id and not story.bag.take(id): return
	if not p.has("worn"): p.worn = {}
	if p.worn.has(place): story.bag.add(p.worn[place]); p.worn.erase(place)
	if id: p.worn[place] = id
	Sound.flat("mac"); story.unsaved = 1.0; if is_instance_valid(pet) and is_same(pet.data, p): Tack.dress(pet.body, p.worn); pet._bears()
	if house: for o in house.stay: if is_same(o.data, p): Tack.dress(o.body, p.worn)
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

const WORTH := ["+%d%% sát thương", "+%d%% máu", "-%d%% sát thương phải chịu", "-%d%% thời gian chờ"]
func _tell_pet(v: VBoxContainer, i: int, p: Dictionary) -> void:
	_show("thu", p); if slot: _tell_gear(v, i, p); return
	var P: BagUi = story.pack; var out: bool = book().out == i; var st := Pet.age(p.lv); var top := HBoxContainer.new(); top.add_theme_constant_override("separation", 14); v.add_child(top); top.add_child(P._label(Cast.KINDS[p.kind][0], 24, Color("f0dcb4"))); var c := P._label(Cast.CLANS[int(p.clan)], 17, Color(Spells.CLANS[int(p.clan)]).lightened(0.2)); c.size_flags_vertical = Control.SIZE_SHRINK_CENTER; top.add_child(c)
	var held: bool = p.lv >= cap() and p.lv < Pet.TOP; v.add_child(P._label("%s · Cấp %d · %s" % [Names.of(AGES[st]), p.lv, Names.of(Bond.called(p))], 18, Color("d8b45a"))); v.add_child(_bar(1.0 if p.lv >= Pet.TOP else float(p.xp) / up_to(p.lv), Color("b8903a"), 420, "Đã lớn hết cỡ" if p.lv >= Pet.TOP else "Lớn lên %d / %d" % [p.xp, up_to(p.lv)]))
	if held: v.add_child(P._label("Nó không lên quá cấp của Cai (cấp %d)." % story.bag.level, 15, Color("ffb070"), 420))
	v.add_child(_bar(p.full / 100.0, Color("6f9e3a") if p.full >= 20 else Color("b8402a"), 420, "No bụng %d%%" % roundi(p.full) if p.full >= 20 else "Đói: đánh yếu, không lớn thêm"))
	var n := Pet.left(p); var head := HBoxContainer.new(); v.add_child(head); var hl := P._label("Điểm chưa cộng: %d" % n, 18, Color("8fe0a0") if n > 0 else Color(1, 1, 1, 0.5)); hl.size_flags_horizontal = Control.SIZE_EXPAND_FILL; head.add_child(hl); if here and n < 2 * (int(p.lv) - 1): var b0 := P._button("Cộng lại từ đầu", func(): unlearn(i); fill()); b0.add_theme_font_size_override("font_size", 14); head.add_child(b0)
	for k in 4:
		var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 8); v.add_child(h); var a := P._label(Pet.STATS[k], 17, Color("f0dcb4")); a.custom_minimum_size.x = 96; h.add_child(a); var b := P._label(str(int(p.st[k])), 18, Color.WHITE); b.custom_minimum_size.x = 30; h.add_child(b); var w := P._label(WORTH[k] % roundi(100.0 * Pet.worth(p, k)), 15, Color("9fd0ff")); w.size_flags_horizontal = Control.SIZE_EXPAND_FILL; h.add_child(w)
		for more in [1, 5]: var u := P._button("+%d" % more, func(): fill(spend(i, k, more)), n > 0 and p.st[k] < p.lv, n <= 0 or p.st[k] >= p.lv); u.add_theme_font_size_override("font_size", 14); h.add_child(u)
	var l := Spells.skills_of(p.kind, int(p.clan)); var sk := []; for k in 3: sk.append(Names.of(Spells.MOB[l[k]]) if k < st else Names.of("%s (cấp %d)" % [Spells.MOB[l[k]], [1, 5, 10][k]]))
	v.add_child(P._label("• " + " • ".join(sk), 15, Color("9fd0ff"), 420)); v.add_child(P._label("U · %s. Hồi chiêu %d giây." % [Spells.MOB[Spells.ELITE[p.kind]], roundi(Pet.cool_of(p))] if st == 3 else "U · %s (cấp 10)" % Spells.MOB[Spells.ELITE[p.kind]], 15, Color("ffcf70") if st == 3 else Color(1, 1, 1, 0.4)))
	var f := HBoxContainer.new(); f.add_theme_constant_override("separation", 8); v.add_child(f); f.add_child(P._label("Cho ăn:", 17))
	for id: String in FOODS[p.kind]: var m: int = story.bag.count(id); var b := P._button("%s (%d)" % [Items.name_of(id), m], func(): fill(feed(i, id)), id == FOODS[p.kind][0], m == 0); b.add_theme_font_size_override("font_size", 15); f.add_child(b)
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 10); v.add_child(h); if p.team: h.add_child(P._button("Nghỉ ngơi" if out else "Cho đi cùng", func(): fill(send(-1 if out else i)), not out))
	if here: h.add_child(P._button("Để ở Nhà Ấp" if p.team else "Đưa vào đội", func(): fill(join(i)), not p.team))
	h.add_child(P._button("Thả hẳn, không về nữa?" if sure else "Thả về rừng", func():
		if not sure: sure = true; fill(); return
		sure = false; if hunted(): fill("Đang có quái đuổi theo, chưa đổi được."); return
		let_free(i); fill()))
