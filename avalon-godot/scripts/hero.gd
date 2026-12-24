class_name Hero
extends CharacterBody3D
## Cai: a young spearman in worn leather, a crimson scarf, and whatever he has found and put on (Bag).
## This moves him over the land and lets him strike; his bones, cloth and blows are in Actor (nhan-vat/cai.res, sculpted by nan/people.py and nan/fight.py), what the blows look like in Spells.

signal told(text: String, id: String)         # something to read at the side of the screen
signal fallen
signal lacking                                # he wants to do something and has not the strength for it
const COST := {"bell": 35.0, "dash": 15.0}      # what the bell and the dash take from his strength; a blow of the weapon costs nothing and gives a little back
const BACK := 9.0; const PER_HIT := 3.0
var vigor := 100.0; var full := 100.0; var ills := Ills.new(); var gifts := Gifts.new(self); var crit := false; var known := {}
const SNEAK := 1.35      # bent low (key Z or Ctrl): slow, hard to see, hardly to be heard (Herd._notices, Foe)
var low := false; var sits := {}; var home_: Repose; var up_ := 0.0      # sits: the seat he is on; up_: he is just getting up
const WALK := 2.6; const RUN := 4.7; const DASH := 9.5
const REACH := {"thuong": 2.35, "kiem": 1.80, "nang": 2.05, "dao": 1.55, "gay": 2.05, "tay": 1.25}
const FORCE := {"thuong": 1.0, "kiem": 0.95, "nang": 1.65, "dao": 0.62, "cung": 0.95, "gay": 0.95, "tay": 0.55}
const ORB := {"lua": "fire", "bang": "ice", "hon": "soul", "thanh": "star", "doc": "glob", "la": "star"}
const NARROW := ["thrust", "stab", "punch1", "kick"]; const HEAVY := ["smash", "slam"]
var body: Actor; var facing := 0.0; var speed := 0.0; var strike := -1.0; var move := ""; var wading := false; var driven := false; var next := 0; var rest := 0.0; var asked := false; var dash := 0.0; var lean := 0.0; var turned := 0.0
var busy := false                              # he talks, or looks into his bag, and stands still
var bag := Bag.fresh(); var shown := {}; var kind := "thuong"; var el := ""; var give := {}; var link := 0; var streaks: Array[Streak] = []; var land_ := 0
var hp := 120.0; var top := 120.0; var wait := {"bell": 0.0, "dash": 0.0, "drink": 0.0}; var whole := {"bell": 3.8, "dash": 0.9, "drink": 1.2}; var safe := 0.0; var slow := 0.0; var down := false; var rising := 0.0; var trod := 0.0; var swung := false; var rng := RandomNumberGenerator.new(); var sip := 42.0; var last_blow := false; var shove := Vector2.ZERO; var shoved := Vector2.ZERO      # shove: something throws or pulls him, metres a second

func _init() -> void:
	motion_mode = CharacterBody3D.MOTION_MODE_FLOATING; var cs := CollisionShape3D.new(); var sh := CapsuleShape3D.new(); sh.radius = 0.28; sh.height = 1.7; cs.shape = sh; cs.position.y = 0.95; add_child(cs)

func build() -> void:
	body = Actor.make("cai"); body.tempo = 1.0; add_child(body); body.struck.connect(_land); body.finished.connect(_done)
	for i in 2: streaks.append(Streak.new()); add_child(streaks[i])
	carry(bag)

func carry(b: Bag) -> void:
	bag = b; if not b.changed.is_connected(wear): b.changed.connect(wear)
	shown.clear(); wear(); hp = top

func wear() -> void:      # only what is new is put on
	Gear.own(body, bag.count(Bag.OWN) > 0)
	for p in Items.PLACES:
		var t := bag.at(p); var k := "%s:%d" % [t.get("id", ""), t.get("forge", 0)]
		if shown.get(p, ":0") == k: continue
		shown[p] = k
		if t.is_empty(): Gear.off(body, p)
		elif p == "vk": Gear.arm(body, t.id, Items.glow(t.forge))
		else: Gear.put(body, t.id, Items.glow(t.forge))
	kind = Gear.kind_of(bag.weapon()); el = Items.element(bag.weapon()); give = bag.stats(); link = bag.resonance(); next = 0; for s in streaks: s.tint(el, 0.8 + 0.15 * Items.glow(int(bag.at("vk").get("forge", 0))))
	var was := top; top = 120.0 + give.mau; hp = clampf(hp + maxf(top - was, 0.0), 1.0, top); whole.bell = 3.8 * (0.88 if link else 1.0) * (0.78 if link == 6 else 1.0); whole.dash = maxf(0.35, 0.9 * (1.0 - give.luot / 100.0) - (0.24 if link == 8 else 0.0))

func place(p: Vector3, turn := 0.0) -> void:
	slide = {}; body.position = Vector3.ZERO
	global_position = Vector3(p.x, Land.floor_at(p.x, p.z), p.z); facing = turn; turned = turn; body.rotation = Vector3(0, turn, 0); velocity = Vector3.ZERO; shove = Vector2.ZERO; shoved = Vector2.ZERO; speed = 0; for s in streaks: s.line.clear()
	reset_physics_interpolation(); body.settle()

## Moves by one step. dir: where to on the ground (length up to 1). Deep water and the edge of the map stop him; a bridge carries him.
func step(dir: Vector2, run: bool, dt: float) -> void:
	if not dry(Vector2(global_position.x, global_position.z)): _back_to_dry()
	var dep := Land.depth(global_position.x, global_position.z); var deck := Land.deck(global_position.x, global_position.z); wading = dep > 0.03 and deck < -9
	var top_ := (SNEAK if low else RUN if run else WALK) * (1.0 + float(give.get("nhanh", 0.0)) / 100.0) * (0.5 if wading else 1.0) * (0.6 if slow > 0 else 1.0) * (1.2 if ills.has("nhanh") else 1.0) * (0.25 if strike >= 0 and move != "dash" else 1.0) * Air.help(dir); var want := dir.limit_length(1.0) * top_; var v := Vector2(velocity.x, velocity.z) - shoved
	if dash > 0: dash -= dt; v = Vector2(sin(facing), cos(facing)) * DASH * (0.5 if wading else 1.0) * smoothstep(0.0, 0.10, dash)
	else: v = v.move_toward(want, 24.0 * dt)
	shoved = shove; v += shoved; shove *= exp(-5.0 * dt); if shove.length() < 0.2: shove = Vector2.ZERO
	for ax in 2:   # look ahead on each axis alone, so he slides along a bank instead of sticking to it
		var q := Vector2(global_position.x, global_position.z); q[ax] += v[ax] * dt + signf(v[ax]) * 0.22
		if not dry(q): v[ax] = 0
	var both := Vector2(global_position.x, global_position.z) + v * dt
	if not dry(both): v = Vector2.ZERO; shove = Vector2.ZERO; shoved = Vector2.ZERO
	velocity = Vector3(v.x, 0, v.y); var was := global_position; move_and_slide()
	if not dry(Vector2(global_position.x, global_position.z)):   # a tree at the bank must not push him out; but along the bank it may, or he would be stuck between the two for good
		var to := global_position; global_position = Vector3(to.x, was.y, was.z) if dry(Vector2(to.x, was.z)) else Vector3(was.x, was.y, to.z) if dry(Vector2(was.x, to.z)) else was; velocity = Vector3.ZERO; shoved = Vector2.ZERO
	var fy := Land.floor_at(global_position.x, global_position.z); global_position.y = lerpf(global_position.y + clampf(fy - Land.floor_at(was.x, was.z), -0.08, 0.08), fy, 1.0 - exp(-22.0 * dt));      # on a slope he goes along with the ground; only a sudden edge is softened
	speed = Vector2(velocity.x, velocity.z).length()
	if dash <= 0 and _holds(): facing = lerp_angle(facing, _to(mark), 1.0 - exp(-16.0 * dt))
	elif dir.length() > 0.1 and dash <= 0: facing = lerp_angle(facing, atan2(dir.x, dir.y), 1.0 - exp(-13.0 * dt))

## Something pressed him a hand's breadth into the rock or over the bank, where no step goes any more: back to the nearest spot where he can stand.
func _back_to_dry() -> void:
	var o := global_position; var second := Vector3.INF
	for i in 20: for j in 12:
		var q := o + Vector3(sin(j * TAU / 12), 0, cos(j * TAU / 12)) * 0.06 * (i + 1); if not dry(Vector2(q.x, q.z)): continue
		if second == Vector3.INF: second = q
		if not test_move(Transform3D(global_basis, q), Vector3.ZERO): global_position = q; return
	if second != Vector3.INF: global_position = second

static func dry(q: Vector2) -> bool: return Land.open(q.x, q.y)

# ---------------------------------------------------------------- what he does
func blows() -> Array: return Gear.BLOWS[kind]
## Bends down and walks so, or stands up again. The animations: crouch (still) and sneak (walking).
func bend(on: bool) -> void:
	if on and (down or busy or rising > 0 or sits or wading): return
	if on != low: low = on; body.bend(on)

## He steps before the seat and sits down. The root of his body stays where his feet stand, meta "sit" metres before the seat, while he himself counts as being on it.
var slide := {}      # his body on its way to a place beside himself: {a, b (none: to himself), wait, t, secs, then}
func sit(s: Dictionary) -> void:
	if down or busy or rising > 0 or strike >= 0 or sits or up_ > 0: return
	var m := "sit_ground" if s.kind == "fire" else "sit_seat"; var was := body.global_position; var from := facing; var ahead: float = body.body.meta.get("sit", {}).get(m, 0.0) * body.size
	bend(false); place(Vector3(s.at.x, 0, s.at.y), s.turn); sits = s
	if not body.player.has_animation(m + "_down"): body.hold(m, 0.45); return
	var chair: bool = s.kind == "chair"; facing = from; turned = from
	slide = {"a": was, "b": Vector3(s.at.x + sin(s.turn) * ahead, global_position.y, s.at.y + cos(s.turn) * ahead), "wait": 0.0, "t": 0.0, "secs": 0.28, "turn": [from, from + angle_difference(from, s.turn)], "then": func(): body.play(m + "_down"); body.hold(m, 0.6); body.rests(ahead + 0.21 if chair else 0.0, 0.98 if chair else 0.0)}; body.global_position = was

## He gets up before the seat and takes the last step away from it. at_once: something throws him off.
func stand(at_once := false) -> void:
	if at_once and slide and not slide.has("b"): slide.wait = 0.0
	if sits.is_empty(): return
	var m := "sit_ground" if sits.kind == "fire" else "sit_seat"; var at := body.global_position; var f: Vector2 = sits.front; var turn := facing
	if m == "sit_ground" and at.distance_to(global_position) > 0.1 and dry(Vector2(at.x, at.z)): f = Vector2(at.x, at.z)
	var slow_ := not at_once and body.held == m and body.acting == "" and body.player.has_animation(m + "_up"); sits = {}; body.hold("", 0.35); body.off(); place(Vector3(f.x, 0, f.y), turn); up_ = 0.35
	if slow_: up_ = body.length_of(m + "_up") / 1.25; body.play(m + "_up", 1.25)
	elif body.acting.begins_with("sit_"): body.stop()
	slide = {"a": at, "wait": up_ - 0.25 if slow_ else 0.0, "t": 0.0, "secs": 0.25}; body.global_position = at

func _slide(dt: float) -> void:
	if slide.is_empty(): return
	if slide.wait > 0: slide.wait -= dt; body.global_position = slide.a; return
	slide.t = minf(1.0, slide.t + dt / slide.secs); var k := smoothstep(0.0, 1.0, slide.t); body.global_position = (slide.a as Vector3).lerp(slide.get("b", global_position), k)
	if slide.has("turn"): facing = lerpf(slide.turn[0], slide.turn[1], k); turned = facing
	if slide.t >= 1.0:
		var s := slide; slide = {}
		if s.has("then"): s.then.call()
		else: body.position = Vector3.ZERO

func hit() -> void:   # asked for in the middle of a blow, the next one follows it
	if down: return
	if strike < 0 or move == "pick": _blow()
	elif strike > 0.35 and move in blows(): asked = true

func _blow() -> void:
	var l := blows(); last_blow = next == l.size() - 1; _aim(); _do(l[next]); next = (next + 1) % l.size()

## He chooses whom he strikes, on every side of him: the nearest one, but rather one that is after him than one that knows nothing of him, rather the one he struck last, and with a way key held the one that stands there. A barrel only when he looks at it and no creature is there.
var mark: Node3D
func _far() -> float: return 7.5 if kind in ["cung", "gay"] else REACH.get(kind, 2.0) + 1.0
func _aim() -> void:
	var d := Vector2.ZERO if driven or busy else Input.get_vector("left", "right", "up", "down"); var led := d.length() > 0.3; var wish := atan2(d.x, d.y) if led else facing
	var old := mark if is_instance_valid(mark) else null; mark = null; var best := INF
	for f: Node3D in get_tree().get_nodes_in_group("prey"):
		var q := Fx.spot(f, global_position) - global_position; var l := Vector2(q.x, q.z).length(); if l > _far(): continue
		var off := absf(angle_difference(wish, _to(f))); var hunts: bool = f.get("mood") == "hunt" or f.get("awake") == true
		var ahead := absf(angle_difference(facing, _to(f))) < 1.25 or led and off < 1.25
		if not ahead and (f is Loot or not hunts and l > 3.5): continue      # what sleeps far behind him he lets sleep
		var n := l + off * (1.1 if led else 0.5) - (2.5 if hunts else 0.0) - (0.8 if f == old else 0.0) + (50.0 if f is Loot else 0.0)
		if n < best: best = n; mark = f
	if mark: facing = _to(mark)
func _to(f: Node3D) -> float: return atan2(f.global_position.x - global_position.x, f.global_position.z - global_position.z)
func _holds() -> bool:      # until the blow has landed he keeps his face to the one he strikes, wherever his feet go
	return strike >= 0 and land_ < _marks(move) and is_instance_valid(mark) and mark.is_in_group("prey") and move in blows() and Fx.spot(mark, global_position).distance_to(global_position) < _far() + 1.5

func bell() -> void:
	if down or (strike >= 0 and move != "pick") or wait.bell > 0: return
	if not _pay("bell"): return
	wait.bell = whole.bell; ills.put("chuong"); _do("bell"); gifts.on("bell"); if not kind in ["thuong", "gay"]: Gear.lend(body, "vp-chuong_tay")

func _pay(what: String) -> bool:
	if vigor < COST[what]: lacking.emit(); Sound.flat("cai-het"); return false
	vigor -= COST[what]; return true

func leap() -> void:
	if down or wait.dash > 0 or (strike >= 0 and strike <= 0.55 and move != "pick"): return
	if not _pay("dash"): return
	wait.dash = whole.dash; safe = 0.36 + (0.10 if link == 1 else 0.0); _do("dash"); dash = 0.34; gifts.on("dash"); Sound.at("cai-luot", global_position); cast(Spells.dash(global_position, facing, "gio"))

func drink() -> void:
	var id := "vp-thuoc_lon" if top - hp > 60 and bag.count("vp-thuoc_lon") > 0 else "vp-thuoc_mau" if bag.count("vp-thuoc_mau") > 0 else "vp-thuoc_lon" if bag.count("vp-thuoc_lon") > 0 else ""
	if down or strike >= 0 or wait.drink > 0 or hp >= top - 0.5: return
	if id == "": told.emit("Hết bình máu", "vp-thuoc_mau"); return
	bag.take(id); sip = (80.0 if id == "vp-thuoc_lon" else 42.0) + (25.0 if link == 5 else 0.0); wait.drink = whole.drink; _do("drink"); Sound.at("cai-uong", global_position); Gear.lend(body, id); cast(Spells.drink(global_position)); get_tree().create_timer(0.55).timeout.connect(func(): if not down: heal(sip); ills.put("hoi"); gifts.on("drink"))

## One of the draughts on his belt (keys 1 to 7): what gives back his strength, what makes him better for a while, what cures.
func sip_of(id: String) -> void:
	if down or busy or strike >= 0 or wait.drink > 0: return
	if bag.count(id) == 0: told.emit("Chưa có " + Items.name_of(id).to_lower(), id); return
	if id == "vp-thuoc_xanh" and vigor > full - 1.0 and wait.bell <= 0: told.emit("Năng lượng đang đầy", id); return
	bag.take(id); wait.drink = whole.drink; _do("drink"); Sound.at("cai-uong", global_position); Gear.lend(body, id); cast(Spells.drink(global_position)); get_tree().create_timer(0.55).timeout.connect(_works.bind(id))
func _works(id: String) -> void:
	if down: return
	match id:
		"vp-thuoc_xanh": vigor = full; wait.bell = 0.0; wait.dash = 0.0; ills.put("nhanh")
		"vp-thuoc_giai": slow = 0.0; ills.cure(); heal(20)
		_ when Craft.ELIXIR.has(id):
			var q: Array = Craft.ELIXIR[id]
			if q[2] == 1: vigor = full; wait.bell = 0.0; wait.dash = 0.0
			if q[2] == 2: slow = 0.0; ills.cure()
			heal(q[1]); for k in q[0]: ills.put(k, q[0][k])
		_: ills.put(Craft.LASTS[id][0], Craft.LASTS[id][1])
	told.emit(Items.name_of(id) + ": " + Items.GOODS[id][2], id)

## The tenth bell: the sword nobody could draw leaves its sheath. Once in the game, when the Nameless King stands up again (king.gd).
func awaken() -> void:
	if bag.count(Bag.OWN) < 1 or down: return
	bag.awaken(); Sound.at("cai-chuong", global_position); Sound.flat("than-khi"); cast(Spells.shine(global_position, Color("ffe2a0"), 3.0)); told.emit("Thanh kiếm đã chịu rời vỏ: Kiếm Hồi Thứ Mười", "vk-kiem_muoi")

func eat(id: String) -> void: var q: Array = Craft.MEALS[id]; heal(q[3]); for k in q[4]: ills.put(k, q[4][k])
func pick_up() -> void: if strike < 0: _do("pick")
func heal(n: float) -> void: hp = minf(top, hp + n * (0.6 if ills.has("doc") else 1.0))
func _do(m: String) -> void: stand(true); (bend(false) if m not in ["pick", "drink"] else null); _put_back(); move = m; strike = 0.0; rest = 0.0; asked = false; land_ = 0; body.play(m)
func _put_back() -> void: if body.hung.has("bell"): Gear.lend(body, "")
func _done(m: String) -> void: if m == move: move = ""; strike = -1.0; _put_back()

func power() -> float: return 15.0 * (1.0 + give.cong / 100.0) * (0.8 if ills.has("yeu") else 1.0) * (1.15 if ills.has("manh") else 1.0)
func cast(s: Spells, strength := 0.0, shot := false) -> Spells:      # shot: an arrow or a light of his own; said before it flies, for at arm's length it strikes at once
	if shot: s.by = self
	s.prey = get_tree().get_nodes_in_group("prey"); s.hurt = strength; get_parent().add_child(s); return s

## The moment a blow lands (Actor calls it at every mark in the move).
func _land(m: String) -> void:
	if m != move or not is_inside_tree(): return
	if m in ["shoot", "shoot2", "volley", "cast"]: _aim()      # the one he aims at may have moved
	land_ += 1; var ahead := Vector3(sin(facing), 0, cos(facing)); var forge := Items.glow(int(bag.at("vk").get("forge", 0))); var end := last_blow and land_ == _marks(m)
	if m == "bell":
		Sound.at("cai-chuong", global_position)
		var s := cast(Spells.bell(global_position, link, 1.0 + give.chuong / 100.0), power() * (1.15 if link else 1.0) * (1.23 if link == 7 else 1.0))
		if link == 2: for q in get_tree().get_nodes_in_group("evil"): q.quell(s.m, 360 * Fx.PX)
		return
	if not m in blows(): return
	var force: float = power() * FORCE[kind] * (1.5 if end else 1.0)
	if m in ["shoot", "shoot2", "volley"]:
		var three := m == "volley"; cast(Spells.bolt("arrow", el, global_position + ahead * 0.5 + Vector3(0, 1.25, 0), facing, 3 if three else 1, 0.35), force * (0.8 if three else 1.0), true); cast(Spells.finish("cung", el, global_position, facing, forge)); return
	if m == "cast": cast(Spells.bolt(ORB.get(el, "star"), el, global_position + ahead * 0.6 + Vector3(0, 1.35, 0), facing), force, true); return
	var heavy: bool = m in HEAVY or m == "raise"; var r: float = 1.25 if heavy else REACH[kind]; var at := global_position + ahead * (3.0 if m == "raise" else 1.6) if heavy else global_position
	var b := {"kind": "ring" if heavy else "cone", "at": at, "r": r, "turn": facing, "arg": 0.42 if m in NARROW else 1.35, "long": 0.0, "n": 1.0, "push": 0.55 if end else 0.25, "slow": el == "bang", "from": global_position, "el": el}
	if end or heavy: cast(Spells.finish(kind, el, global_position, facing, forge))
	var first: Node3D
	for f in get_tree().get_nodes_in_group("prey"):
		if not Fx.inside(b, Fx.spot(f, global_position if not heavy else at)): continue
		var n: float = force * worth(f); f.suffer(n, global_position, b); landed(f, n); cast(Spells.spark(f.global_position + Vector3(0, 0.85, 0) - ahead * 0.2, el, end or crit))
		if first == null and not f is Loot: first = f
	if first: gifts.on("hit", first)      # one swing is one blow, however many it goes through

func worth(f: Node3D) -> float: crit = rng.randf() * 100.0 < give.chi + (15.0 if ills.has("tinh") else 0.0); return (2.0 if crit else 1.0) * (1.17 if link == 3 and f.get("king") else 1.0) * gifts.more(f)
func landed(f: Node3D, n: float) -> void:      # a blow or a shot of his has reached this one
	if f is Loot: return
	_gain(PER_HIT); Sound.at("trung-" + Sound.hide(f), f.global_position); if crit or n > 40.0: Sound.at("trung-nang", f.global_position)
	if give.hut > 0: heal(n * give.hut / 100.0)
	if crit: gifts.on("crit", f)

func _gain(n: float) -> void: vigor = minf(full, vigor + n)
func _marks(m: String) -> int: var an := body.player.get_animation(body.clip(m)); return 2 if an.has_marker("strike2") else 1

## Something has hit him.
var sore := 0
func suffer(n: float, from: Vector3, b := {}) -> void:
	if down or busy or driven or safe > 0: return
	n *= 1.0 - minf(give.thu, 60.0) / 100.0
	if b.get("kind", "") == "shot": n *= (1.0 - minf(give.dan, 50.0) / 100.0) * (0.75 if link == 9 else 1.0)
	if b.get("king", false) and link == 10: n *= 0.82
	n *= (1.15 if ills.has("giap") else 1.0) * (0.85 if ills.has("chuong") else 1.0) * (0.8 if ills.has("thep") else 1.0); ills.after(b, n, 0.6 if b.get("king", false) else 0.35)
	stand(true); bend(false); hp -= n; Fx.shake = maxf(Fx.shake, 0.25); safe = 0.25; body.flash = 1.0; if hp > 0 and Time.get_ticks_msec() > sore: sore = Time.get_ticks_msec() + 900; Sound.at("cai-dau", global_position)      # not at every blow
	if b.get("slow", false): slow = 0.45 if link == 4 else 1.3; ills.put("cham", slow)
	if strike < 0: body.play("hit")
	if hp > 0:
		gifts.on("hurt")
		if hp < top * 0.34: gifts.on("low")
	if hp <= 0: hp = 0; down = true; ills.clear(); strike = -1; move = ""; _put_back(); body.die(false); Sound.at("cai-guc", global_position); fallen.emit()

func rise(at: Vector3) -> void: sits = {}; bend(false); down = false; hp = top; vigor = full; ills.clear(); slow = 0; rising = body.rise(true) * 0.9; safe = maxf(safe, rising); place(at); Sound.at("cai-day", at)

func _physics_process(dt: float) -> void:
	if driven: return
	var d := Vector2.ZERO if busy or down or rising > 0 else Input.get_vector("left", "right", "up", "down")
	up_ = maxf(0.0, up_ - dt)
	if sits:
		speed = 0.0; velocity = Vector3.ZERO; shove = Vector2.ZERO
		if d.length() > 0.3: stand()
		if sits and not Input.is_action_just_pressed("hit") and not Input.is_action_just_pressed("dash") and not Input.is_action_just_pressed("bell"): return
	if up_ > 0: d = Vector2.ZERO
	if low and (Input.is_action_pressed("run") and d.length() > 0.1 or wading): bend(false)
	step(d, Input.is_action_pressed("run"), dt)
	if busy or down or rising > 0: return
	if Input.is_action_just_pressed("hit"): hit()
	if Input.is_action_just_pressed("bell"): bell()
	if Input.is_action_just_pressed("dash"): leap()
	if Input.is_action_just_pressed("drink"): drink()

func _process(dt: float) -> void: animate(minf(dt, 0.05))

func animate(dt: float) -> void:
	gifts.clock += dt
	for k in wait: wait[k] = maxf(0.0, wait[k] - dt)
	safe = maxf(0.0, safe - dt); rising = maxf(0.0, rising - dt); slow = maxf(0.0, slow - dt)
	if not down:
		var n := ills.step(dt); if n > 0 and not busy: hp = maxf(minf(hp, 1.0), hp - n)      # what burns in him never kills him, only the next blow does
		if ills.has("hoi"): heal(2.0 * dt)
		if slow > 0 and not ills.has("cham"): ills.put("cham", slow)
		full = 99.0 + bag.level; if not ills.has("te"): _gain(BACK * (1.6 if ills.has("nhanh") else 1.0) * dt)
	if strike >= 0:
		strike += dt / body.length_of(move)
		if asked and strike > 0.72: _blow()
	else:
		rest += dt
		if rest > 0.8: next = 0
	_slide(dt)
	var turn := angle_difference(turned, facing) / maxf(dt, 0.001); turned = facing; lean = lerpf(lean, clampf(-turn * speed * 0.010, -0.16, 0.16), 1.0 - exp(-8.0 * dt)); body.rotation = Vector3(0, facing, lean); body.pace = 0.0 if dash > 0 else speed; _trail(dt)

func _trail(dt: float) -> void:   # the streak the edge draws through the air behind it
	var on := move in blows() and not move in ["shoot", "shoot2", "volley", "cast", "raise"] and body.acting == move; var near := false
	if on: for k in ["strike", "strike2"]: var an := body.player.get_animation(body.clip(move)); near = near or (an.has_marker(k) and absf(body.act_t - an.get_marker_time(k) + 0.02) < 0.15)
	if on and near and not swung: Sound.at("vung-" + kind, global_position + Vector3(0, 1, 0), 2.0 if last_blow else 0.0)
	swung = near; _tread(dt)
	for i in 2:
		var h: Node3D = body.hung.get(["vk", "vk2"][i]); if h == null: streaks[i].feed(dt, false, Vector3.ZERO, Vector3.ZERO); continue
		var t: Thing = h.get_child(0); streaks[i].feed(dt, on and near, t.global_transform * Vector3(0, t.tip(), 0), t.global_transform * Vector3(0, lerpf(t.root(), t.tip(), 0.25), 0))

func _tread(dt: float) -> void:      # a footfall every half stride of the walk he does
	if speed < 0.4 or down or dash > 0: trod = 0.3; return
	var how := "sneak" if low else "run" if speed > 3.6 else "walk"; if not body.player.has_animation(how): how = "walk"
	trod += speed * dt; if trod < maxf(0.35, body.speed_of(how) * body.length_of(how) * 0.5): return
	trod = 0.0; var w: Node = get_tree().current_scene; Sound.at(Sound.steps(w if w and "heaven" in w else null, global_position), global_position, -9.0 if low else 0.0 if speed > 3.6 else -4.0)
