class_name Pet
extends Beast
## A creature that hatched beside Cai and goes with him: the same body, the same skills and the same way to fight as its kin on the maps, but on his side. Brood keeps its book (level, food); this is its body on the map.
## It wakes nobody: it goes only for those who are after Cai. No blow of his or of the friend can touch it, and none of its own can touch them. When its life is out it lies down, and gets up again after a while.

const KINDS := ["soi", "qua_sat", "coc_dam", "doi_do", "dom_lua", "nhen_dem"]      # the kinds that are smaller than Cai in every clan, measured (QUAI-DONG-MINH.md)
const TOP := 50; const WHOLE := 15; const LEASH := 9.0; const FAR := 14.0; const LIES := 16.0; const COOL := 21.0
var data := {}; var world: Node3D; var hero: Hero; var roads: Way; var herd: Herd; var legs := Herd.new()
var foe: Node3D; var down := false; var lying := 0.0; var safe := 0.0; var look_in := 0.0; var wait_ := 0.0; var coming := false; var lost := 0.0; var leaps := 0; var calm := 30.0; var side_ := 1.0; var round_ := 0.0
var far := PackedInt32Array(); var fresh := PackedInt32Array(); var job := -1; var asked := 0.0; var heard := {}; var dealt := 0.0; var used := {}; var hurts := 0; var full_size := 1.0; var great := false; var held := Vector2.INF; var slack := 0.0
const ORDERS := {"theo": "Đi theo", "cho": "Đứng chờ", "danh": "Tấn công"}; var order := "theo"; var post := Vector2.INF; var visit := Vector2.INF      # what Cai told it (Y, or E beside it); post: where it waits; visit: where it comes to be stroked

static func ripe(lv: int) -> float: return (clampi(lv, 1, WHOLE) - 1) / float(WHOLE - 1)      # 0 just hatched, 1 as big and as strong as it gets by itself; after that only its points make it stronger
static func share(lv: int, k := "") -> float: return lerpf(0.42, 0.85, ripe(lv)) * (0.85 if k == "dom_lua" else 1.0)      # its size, seen from the grown ones on the maps; a wisp hangs in the air, so its flame would else stand higher than Cai's head
static func age(lv: int) -> int: return 1 if lv < 5 else 2 if lv < 10 else 3      # hatchling, young, grown: so many skills it knows
static func force(lv: int) -> float: return lerpf(0.32, 0.78, ripe(lv))
## The points: two for every level, given out by the player (Brood): strength, health, hide, swiftness. None may stand higher than its level, and each point is worth a little less than the one before.
const STATS := ["Sức đánh", "Sinh lực", "Da dày", "Nhanh nhẹn"]
static func points(d: Dictionary) -> Array: return d.get("st", [0, 0, 0, 0])
static func left(d: Dictionary) -> int: return 2 * (int(d.lv) - 1) - int(points(d).reduce(func(a, b): return a + b, 0))
static func worth(d: Dictionary, i: int, more := 0) -> float: var n := float(points(d)[i] + more); return n / (n + 15.0) * [0.9, 1.2, 0.5, 0.35][i]      # how much more it strikes, bears, turns aside, and how much less it rests
const EVEN := {"soi": 0.76, "qua_sat": 0.42, "coc_dam": 0.54, "doi_do": 0.54, "dom_lua": 1.2, "nhen_dem": 0.64}      # the skills of some kinds strike far more often than those of others: with this each, when grown, does about a seventh of what Cai does (quest pets)
static func bears(lv: int) -> float: return lerpf(0.45, 0.85, ripe(lv))

static func raise(d: Dictionary, w: Node3D, p: Vector2, turn := 0.0) -> Pet:
	var b := Pet.new(); b.data = d; b.kind = d.kind; b.clan = int(d.clan); b.world = w; b.hero = w.hero; b.roads = w.roads; b.herd = w.herd; b.name = "thu_%s_%02d" % [b.kind, b.clan]; b.add_to_group("thu")
	b.sync_to_physics = false; b.collision_layer = 0; b.collision_mask = 0; b.legs.live = false; b.legs.way = w.roads; b.legs.hero = w.hero; b.legs.world = w
	b.body = Cast.beast(b.kind, b.clan); b.full_size = b.body.size; b.fly = KIN[b.kind][2]; b.away = KIN[b.kind][3]; b.body.skin.lod_bias = FINE[b.kind]; if b.body.kit: b.body.kit.lod_bias = FINE[b.kind]
	b.add_child(b.body); Tack.dress(b.body, b.gear()); b.body.steady(); b.body.struck.connect(b._plain); b.grow(true); b.life = b.top; b.put(p, turn); return b

## Its size, its strength and what it knows, by its level.
func grow(at_once := false) -> void:
	var lv := int(data.lv); var s := full_size * share(lv, kind); body.size = s
	if at_once: body.skel.scale = Vector3.ONE * s
	else: create_tween().tween_property(body.skel, "scale", Vector3.ONE * s, 0.7).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	r = KIN[kind][0] * s; long = KIN[kind][1] * s; wide = r + long * 0.55; tall = float(body.body.meta.get("tall", 1.4)) * s; walk = body.speed_of("walk"); run = clampf(body.speed_of("run") * 0.75, 1.9, 4.3) * (1.0 + 0.4 * worth(data, 3)); skills = Spells.skills_of(kind, clan).slice(0, age(lv)); _bears()
	if bar: bar.position.y = tall + 0.3
func _bears() -> void: var t: float = maxf(20.0, hero.top * bears(int(data.lv)) * (1.0 + worth(data, 1)) * (1.0 + Tack.sum(gear(), "mau"))); life = life / top * t; top = t
func called() -> String: return Cast.beast_name(kind, clan)
func gear() -> Dictionary: return data.get("worn", {})
func strength() -> float: return hero.power() * force(int(data.lv)) * EVEN[kind] * (1.0 + worth(data, 0)) * (0.6 if hungry() else 1.0) * (1.0 + Tack.sum(gear(), "cong")) * (1.0 + 0.10 * float(data.get("bond", 0.0)) / 100.0)      # one that is fond of him strikes up to a tenth harder
func tell_(o: String) -> void: order = o; post = at if o == "cho" else Vector2.INF; foe = null; look_in = 0.0; lost = 0.0
func hungry() -> bool: return float(data.full) < 20.0
func flat() -> Vector2: return at
func up() -> bool: return not down
func put(p: Vector2, turn: float) -> void: at = p; y = legs._floor(self, p); position = Vector3(p.x, y, p.y); facing = turn; face_to = turn; look = Vector2(sin(turn), cos(turn)); body.rotation.y = turn; v = Vector2.ZERO; push = Vector2.ZERO; fix = Vector2.ZERO; leapt = []; body.visible = true
func _exit_tree() -> void: if job >= 0: WorkerThreadPool.wait_for_task_completion(job); job = -1
func _notification(n: int) -> void: if n == NOTIFICATION_PREDELETE and is_instance_valid(legs): legs.free()

# ---------------------------------------------------------------- where it stands, and how it gets there
static func beside(w: Node3D, off := 1.5) -> Vector2:      # behind Cai, on the side where the friend is not
	var h := Vector2(w.hero.global_position.x, w.hero.global_position.z); var back: float = w.hero.facing + PI + 0.6
	for k in 48:
		var a := back + (k % 8) * 0.785 * (1 if k % 2 else -1); var q := h + Vector2(sin(a), cos(a)) * (off + (k / 8) * 0.35 * (1 if k / 8 % 2 else -1))
		if w.roads.room(q) >= 0.42 and Land.open(q.x, q.y) and w.roads.straight(h, q, 0.24) and w.herd.all.all(func(b): return b.at.distance_to(q) > b.wide + 0.45) and not (is_instance_valid(w.ally) and w.ally.flat().distance_to(q) < 0.8): return q
	return h
func leap_to_him() -> void: put(beside(world), hero.facing); lost = 0.0; leaps += 1; far.clear(); foe = null; rest = maxf(rest, 0.6); body.settle(); reset_physics_interpolation(); hero.cast(Spells.shine(global_position, Color(Spells.CLANS[clan]), 0.5))
func come() -> void: leap_to_him()

func _seek(to: Vector2, dt: float) -> void:
	asked -= dt
	if job >= 0:
		if not WorkerThreadPool.is_task_completed(job): return
		WorkerThreadPool.wait_for_task_completion(job); job = -1; far = fresh
	if asked <= 0: asked = 0.25; var room_ := r + 0.03; job = WorkerThreadPool.add_task(func(): fresh = roads.spread(to, room_, fly, 90))
func _toward(to: Vector2, dt: float) -> Vector2:
	if roads.straight(at, to, r, fly): return (to - at).normalized()
	_seek(to, dt); if far.is_empty(): return Vector2.ZERO
	var q := roads.lead(at, far, r + 0.02, fly); return (q - at).normalized() if q.distance_to(at) > 0.02 else roads.out(at, fly)

func _round(d: Vector2) -> Vector2:      # round those who stand in its way
	var s := Vector2.ZERO
	for o in herd.all + world.folk + ([world.ally] if is_instance_valid(world.ally) else []) + [hero]:
		if o == foe: continue
		var to: Vector2 = (o.at if o is Beast else Vector2(o.global_position.x, o.global_position.z)) - at; var full: float = (o.wide if o is Beast else 0.3) + wide + 0.4
		if absf(to.x) < full and absf(to.y) < full and to.length() < full and to.dot(d) > 0: s += d.orthogonal() * (-side_ if to.dot(d.orthogonal()) * side_ >= 0 else side_) - to.normalized() * 0.6 * (full - to.length()) / full
	return (d + s * 1.1).normalized() if s != Vector2.ZERO else d

func _make_room() -> void:      # it gives way to everybody
	var s := Vector2.ZERO; var give := func(p: Vector2, full: float, k := 1.0) -> Vector2: var q := Herd.spine(self, p) - p; var l := q.length(); return (q / l if l > 0.01 else Vector2.from_angle(clan)) * (full - l) * k if l < full else Vector2.ZERO
	s += give.call(Vector2(hero.global_position.x, hero.global_position.z), r + 0.36)
	if is_instance_valid(world.ally): s += give.call(world.ally.flat(), r + 0.36)
	for f in world.folk: if absf(f.global_position.x - at.x) < 2.5 and absf(f.global_position.z - at.y) < 2.5: s += give.call(Vector2(f.global_position.x, f.global_position.z), r + 0.38)
	for b in herd.all:
		if absf(b.at.x - at.x) > 3.0 or absf(b.at.y - at.y) > 3.0: continue
		var q := Herd.between(self, b); var l := q.length(); if l < r + b.r: s += q / maxf(l, 0.01) * (r + b.r - l) * 0.7
	for o in herd.big: if not o.dead: s += give.call(o.flat(), r + o.wide)
	fix = s.limit_length(0.10)

# ---------------------------------------------------------------- whom it fights: only those who are after them
static func broad(f: Node3D) -> float: return f.r if f is Beast else float(f.wide)
static func spot(f: Node3D) -> Vector2: return f.at if f is Beast else Vector2(f.global_position.x, f.global_position.z)
func _foes() -> Array:
	if Spells.peace or hero.down: return []
	var h := herd.here(); if order == "cho" and at.distance_to(h) > LEASH: return herd.all.filter(func(b): return b.mood == "hunt" and b.at.distance_to(at) < 3.0)
	return herd.all.filter(func(b): return (b.mood == "hunt" or order == "danh" and b.mood in ["rest", "stroll"] and b.at.distance_to(h) < 7.5) and b.at.distance_to(h) < LEASH) + herd.big.filter(func(o): return o.awake and not o.dead and o.is_in_group("prey") and o.flat().distance_to(h) < LEASH + 2.0)
func _choose() -> void:
	var h := herd.here(); var best := INF; var his: Node3D = world.ally.foe if is_instance_valid(world.ally) else null; foe = null
	for f in _foes(): var p := spot(f); var worth := 0.6 * p.distance_to(h) + 0.5 * p.distance_to(at) + (1.2 if f == his else 0.0) - (0.8 if f == foe else 0.0); if worth < best: best = worth; foe = f

func _physics_process(dt: float) -> void:
	safe = maxf(0.0, safe - dt); wait_ = maxf(0.0, wait_ - dt); rest -= dt; slow -= dt; _bears(); _feel(); want = Vector2.ZERO
	if down: _lie(dt); return
	var h := herd.here(); var gap := at.distance_to(h); if order == "cho" and gap > 30.0: tell_("theo")      # he is far away: it comes after him
	if gap > FAR and order != "cho" and not hero.down and leapt.is_empty(): leap_to_him(); return
	if visit != Vector2.INF:      # he wants to stroke it
		foe = null; var to := visit - at; want = Vector2.ZERO if to.length() < 0.10 else (to.normalized() * minf(walk * 1.3, to.length() * 5.0) if roads.straight(at, visit, 0.1, true) else _toward(visit, dt) * walk); face_to = atan2(h.x - at.x, h.y - at.y) if to.length() < 0.35 else atan2(to.x, to.y)
		if to.length() > 0.10 or absf(angle_difference(facing, face_to)) > 0.05: legs._move(self, dt, h)
		return
	if leapt.is_empty():
		look_in -= dt; if look_in <= 0 or not is_instance_valid(foe) or foe is Beast and foe.mood != "hunt" and (order != "danh" or foe.mood == "dead") or foe is Foe and foe.dead: look_in = 0.4; _choose()
		body.alert = 1.4 if foe else 1.0
		if foe: _fight(dt)
		else: _follow(gap, h, dt)
	_make_room(); legs._move(self, dt, h)

func _follow(gap: float, h: Vector2, dt: float) -> void:
	life = minf(top, life + top * 0.03 * dt); calm -= dt
	if calm <= 0: calm = randf_range(45.0, 110.0); if not hero.busy: Sound.at("keu-" + kind, global_position, -10.0); if hero.speed < 0.3 and body.player.has_animation("howl") and randf() < 0.4: body.play("howl")
	if order == "cho":
		if at.distance_to(post) > 0.4: var g := _toward(post, dt); want = g * walk; if g != Vector2.ZERO: face_to = atan2(g.x, g.y)
		return
	var goal := h; var aside := hero.facing + PI + 0.75; var post := h + Vector2(sin(aside), cos(aside)) * (1.3 + r)
	if gap < 5.0 and hero.speed > 0.4 and roads.room(post, fly) > r + 0.05 and roads.straight(h, post, r, fly): goal = post
	coming = gap > (1.75 + r if coming else 2.6 + r)
	if coming:
		var d := _toward(goal, dt); d = _round(d) if d != Vector2.ZERO else d; var speed := maxf(run, minf(hero.speed + 0.6, 5.8)) if gap > 3.4 or hero.speed > 3.0 else maxf(walk, minf(hero.speed + 0.25, 2.8)); if gap > 7.0: speed = maxf(speed, 5.6)
		want = d * speed; if d != Vector2.ZERO: face_to = atan2(d.x, d.y)
		lost = lost + dt if v.length() < 0.2 or lazy < speed * 0.2 else maxf(0.0, lost - dt * 2.0); if lost > 0.7 and round_ <= 0: side_ = -side_; round_ = 0.8
		round_ -= dt; if lost > 3.0 and gap > 3.0 and hero.speed > 0.3: leap_to_him()
		elif lost > 3.0: lost = 0.0
	else:
		lost = maxf(0.0, lost - dt)
		if gap < 1.0 + r and hero.speed > 0.5:      # he comes its way: a step aside
			var w := Vector2(hero.velocity.x, hero.velocity.z).normalized().orthogonal(); want = (w if w.dot(at - h) >= 0 else -w) * walk

func _fight(dt: float) -> void:      # as its kin do (Herd._think): gather, leap, strike, wait; and a wisp keeps off
	var p := spot(foe); var to := p - at; var d := to.length(); var fat := broad(foe); var off := d - fat + 0.30; var sees := roads.straight(at, p, 0.10, true)
	if body.acting in ["attack1", "attack2", "howl"]: face_to = atan2(to.x, to.y) if body.act_t < 0.25 and not gathers() else face_to; return
	var close := wide + 0.95 if away == 0 else away + 1.0; var turned := absf(angle_difference(facing, atan2(to.x, to.y))) < 0.8
	if sees and rest < 0 and off < maxf(close, reaches()) and off < 6.2:
		face_to = atan2(to.x, to.y)
		if turned: let_go(foe, _foes()); rest = randf_range(2.6, 4.0) * (1.0 - worth(data, 3)); return
	if off < close and sees:
		face_to = atan2(to.x, to.y)
		if away > 0 and off < away - 1.6 and rest > 0.5: want = -to / maxf(d, 0.01) * run * 0.6
		elif rest > 0.7 and rest < 2.0 and off < wide + 1.0 and turned and not plain and used.get("plain", 0.0) < Time.get_ticks_msec(): used.plain = Time.get_ticks_msec() + 2600.0; plain = true; body.play("attack1" if randf() < 0.6 else "attack2", randf_range(0.95, 1.15))
		return
	var g := _toward(p, dt); if g == Vector2.ZERO: return
	if at.distance_to(held) > 0.3: held = at; slack = 0.0
	else: slack += dt
	if slack > 0.8: slack = 0.0; side_ = -side_; round_ = 0.6
	round_ -= dt; if round_ > 0: g = g.rotated(1.2 * side_)
	want = _round(g) * run * 1.1; face_to = atan2(want.x, want.y)

func _plain(_m: String) -> void:      # claws and teeth between two skills
	if not plain or down: return
	plain = false; if not is_instance_valid(foe): return
	Sound.at("vung-tay", global_position, -4.0); if spot(foe).distance_to(at) < wide + broad(foe) + 1.2: var n := strength() * 0.45; foe.suffer(n, global_position, {"push": 0.10}); _did("plain", n)
func _did(s: String, n: float) -> void: dealt += n; used[s] = used.get(s, 0) + 1

## Its skill flies at one of those who are after them. Its signs on the ground are pale: nobody need run from them.
func let_go(at_: Node3D, all_ := []) -> void:
	var s: String = Spells.ELITE[kind] if great else skills[turn_ % skills.size()]; if not great: turn_ += 1
	plain = false; if great or turn_ % 4 == 1: Sound.at("keu-" + kind, global_position, -4.0)
	var to := at_.global_position; var tint := Color(Spells.CLANS[clan]); spell = Spells.mob(s, global_position, to, tint, self); spell.prey = all_ if all_ else [at_]; spell.hurt = strength() * (1.5 if great else 1.0); spell.name = "thu_" + s
	spell.struck.connect(func(_f: Node3D, b: Dictionary): _did(s, spell_n(b)); if s in ["drain", "hunger"]: life = minf(top, life + top * 0.05))
	for q in spell.parts: if q.get("m") and q.m.shader == Fx.pool.get("fx_ground") and int(q.m.get_shader_parameter("what")) in [0, 1, 2]: q.m.set_shader_parameter("c1", tint.lerp(Color("bfe8d8"), 0.5)); q.m.set_shader_parameter("c2", tint.darkened(0.6)); q.m.set_shader_parameter("power", 0.30)
	hero.get_parent().add_child(spell); var a := "howl" if (s == "howl" or great) and body.player.has_animation("howl") else "attack1" if turn_ % 2 else "attack2"; body.play(a, clampf(body.mark_of(a) / Spells.T, 0.35, 1.8)); face_to = atan2(to.x - at.x, to.z - at.y); leapt = Spells.leap_of(s, global_position, to, spell, wide + broad(at_) + 0.15); great = false
func cool() -> float: return cool_of(data)
static func cool_of(d: Dictionary) -> float: return COOL * (1.0 - 0.85 * worth(d, 3)) * (1.0 - Tack.sum(d.get("worn", {}), "hoi"))
func spell_n(b: Dictionary) -> float: return strength() * float(b.n)

## U: the great skill of its kind, when it is grown. Returns why not, "" when it does it.
func use() -> String:
	if down: return "Nó đang nằm nghỉ"
	if age(int(data.lv)) < 3: return "Nó còn nhỏ, cấp 10 mới biết đại chiêu"
	if wait_ > 0 or hero.down or hero.busy or not leapt.is_empty() or gathers(): return ""
	_choose(); if foe == null or spot(foe).distance_to(at) > 6.5 + broad(foe): return "Chưa có quái nào ở gần"
	great = true; let_go(foe, _foes()); wait_ = cool(); rest = 2.4; return ""

# ---------------------------------------------------------------- what hurts it
## The skills of the others are not aimed at it and are not stopped by it, but where they strike it stands in them too.
func _feel() -> void:
	var now := {}
	for s in get_tree().get_nodes_in_group("evil"):
		if not s is Fx or s.hurt <= 0: continue
		var id: int = s.get_instance_id(); var was: float = heard.get(id, 0.0); now[id] = s.age
		if down or safe > 0: continue
		for b in s.blows: if b.n > 0 and b.a > was and b.a <= s.age and Fx.inside(b, near_to(b.at)): suffer(s.hurt * b.n, b.get("from", b.at), b)
		for b in s.shots: var t: float = s.age - b.a; if b.n > 0 and not b.done and t > 0 and t < b.d and s._shot_at(b, t).distance_to(global_position + Vector3(0, minf(tall * 0.5, 0.95), 0)) < r + 0.28: suffer(s.hurt * b.n, b.from, b)
	heard = now
func suffer(n: float, from: Vector3, b := {}) -> void:
	if down or safe > 0: return
	n *= 0.35 * (1.0 - worth(data, 2)) * (1.0 - Tack.sum(gear(), "thu")); life -= n; hurts += 1; safe = 0.25; body.flash = 0.7; if from.is_finite(): body.jolt(from, 0.7)
	Number.show_(get_parent(), global_position + Vector3(0, tall + 0.1, 0), n, false); if b.get("slow", false): slow = 1.2
	if from.is_finite() and leapt.is_empty(): push += (at - Vector2(from.x, from.z)).normalized() * minf(8.0 * float(b.get("push", 0.2)), 3.0)
	if bar == null: _bar(); bar.position.y = tall + 0.3; bar.material_override.set_shader_parameter("col", Color("6fc24a"))
	if life <= 0: _sink()
	elif not gathers() and body.acting == "": Sound.at("dau-" + kind, global_position, -4.0); body.play("hit")
func _sink() -> void: life = 0.0; down = true; lying = LIES; forget(); leapt = []; body.visible = true; plain = false; foe = null; v = Vector2.ZERO; body.pace = 0.0; Sound.at("chet-" + kind, global_position, -4.0); body.die(false)
func _lie(dt: float) -> void:
	lying -= dt * (1.5 if float(data.get("bond", 0.0)) >= 99.0 else 1.0) * (2.0 if at.distance_to(herd.here()) < 2.0 and _foes().is_empty() else 1.0); life = top * 0.5 * clampf(1.0 - lying / LIES, 0.0, 1.0)      # with Cai beside it, it comes to itself sooner
	if lying <= 0: wake()
func wake() -> void: if down: down = false; life = maxf(life, top * 0.5); safe = 1.5; rest = 1.0; body.rise(); hero.cast(Spells.shine(global_position, Color(Spells.CLANS[clan]), 0.6))

func _process(dt: float) -> void:
	if bar: bar.visible = life < top - 0.5; late = move_toward(late, life / top, dt * 0.5); bar.material_override.set_shader_parameter("share", life / top); bar.material_override.set_shader_parameter("late", late)
