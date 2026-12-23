class_name Ally
extends Node3D
## The one friend who goes with Cai: he keeps near him, fights beside him with a quarter of his strength, sinks to his knees instead of dying, and has one skill Cai can ask for (R).
## Who may come stands in ALL; whom Cai has met, how close they are and who comes along is kept in Bag (friends, ally).

const ALL := {
	"bram": {name = "Bram", land = 1, role = "Đỡ đòn", does = "Cầm khiên đứng chắn, đánh con quái gần Cai nhất.", skill = "Khiên Thề", tells = "4 giây: quái quanh 6 m quay sang đánh Bram, ông chỉ chịu 40% sát thương.", cool = 24.0, life = 1.1, harm = 0.90, every = 2.1, pic = "tb-khien_go"},
	"odo": {name = "Odo", land = 2, role = "Bắn xa", does = "Bắn cung từ xa, lùi lại khi quái áp sát.", skill = "Tiễn Vũ", tells = "Ba mũi tên liền nhau, mỗi mũi xuyên qua cả hàng quái.", cool = 16.0, life = 0.8, harm = 0.78, every = 1.9, pic = "vk-cung_san"}}
const COMING := {"maud": ["Maud", 3], "gunnar": ["Gunnar", 4], "anselm": ["Anselm", 5], "pip": ["Pip", 6], "edric": ["Edric", 7], "elen": ["Elen", 10]}      # drawn up, not made yet
const SAYS := {
	"bram": {come = ["Đi nào, cháu. Khiên này còn chắn được.", "Có ta đi trước, cháu cứ yên tâm."], fall = ["Hự... cho ta thở một chút, cháu."], rise = ["Ta còn đứng được. Đi tiếp thôi.", "Cảm ơn cháu. Xương già mà vẫn cứng lắm."], skill = ["Lại đây! Đánh vào khiên này!", "Lời thề Làng Tro vẫn còn!"], calm = ["Ngày trước cả làng nghe chuông mà dậy. Giờ ta nghe tiếng chân cháu.", "Bước chậm thôi, cháu. Tro che mất nhiều thứ lắm."], low = ["Cháu bị thương rồi, lùi ra sau ta!"]},
	"odo": {come = ["Khẽ thôi. Tôi đi sau, mắt tôi đi trước.", "Cung lên dây rồi. Đi thôi, cậu."], fall = ["Chúng áp sát quá... tôi cần một lúc."], rise = ["Tay còn kéo được dây. Đi tiếp.", "Tôi nợ cậu một mũi tên."], skill = ["Cúi đầu xuống, cậu!", "Đứng yên cho tôi ngắm!"], calm = ["Gió đổi chiều rồi. Có thứ gì đó vừa đi qua đây.", "Dấu chân này còn mới. Cậu nhìn xem."], low = ["Máu cậu thấp rồi, uống thuốc đi!"]}}
const STEPS := [30, 120, 300, 600, 1000]      # so many fallen together make them closer by one
const ROOM := 0.32; const LEASH := 9.0; const FAR := 14.0

var who := ""; var body: Actor; var world: Node3D; var hero: Hero; var roads: Way; var herd: Herd; var bag: Bag
var facing := 0.0; var hp := 90.0; var top := 90.0; var down := false; var lying := 0.0; var help := 0.0; var safe := 0.0; var guard := 0.0; var wait := 0.0; var rest := 0.0; var quiet := 0.0
var foe: Node3D; var look_in := 0.0; var coming := false; var lost := 0.0; var leaps := 0; var hits := 0; var dealt := 0.0; var calm := 25.0; var warned := 0.0
var far := PackedInt32Array(); var fresh := PackedInt32Array(); var job := -1; var asked := 0.0; var sign_ := Label3D.new(); var tight := 0.0      # tight: he squeezes himself out of a nook

static func level(n: int) -> int: return STEPS.filter(func(s): return n >= s).size()
static func can_come(id: String, b: Bag) -> bool: return ALL.has(id) and b.friends.has(id)

static func make(id: String, w: Node3D, at: Vector2, turn := 0.0) -> Ally:
	var a := Ally.new(); a.who = id; a.world = w; a.hero = w.hero; a.roads = w.roads; a.herd = w.herd; a.bag = w.story.bag; a.name = "dong_doi_" + id; a.add_to_group("ban"); a.body = Actor.make(id); a.add_child(a.body); a.body.steady(); a.body.struck.connect(a._strikes); a.facing = turn; a.body.rotation.y = turn; a.position = Vector3(at.x, Land.floor_at(at.x, at.y), at.y); a._grow(); a.hp = a.top
	var l := a.sign_; l.font_size = 40; l.pixel_size = 0.0036; l.outline_size = 12; l.modulate = Color("f6e8c8"); l.outline_modulate = Color(0.05, 0.03, 0.0, 0.95); l.billboard = BaseMaterial3D.BILLBOARD_ENABLED; l.no_depth_test = true; l.render_priority = 60; l.outline_render_priority = 59; l.position.y = float(a.body.body.meta.get("tall", 1.7)) + 0.35; l.visible = false; l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.width = 900.0; a.add_child(l); return a

func called() -> String: return ALL[who].name
func flat() -> Vector2: return Vector2(global_position.x, global_position.z)
func bond() -> int: return level(int(bag.friends.get(who, 0)))
func whole() -> float: return ALL[who].cool * (1.0 - 0.05 * bond())
func up() -> bool: return not down
func _grow() -> void: var t: float = hero.top * ALL[who].life; if absf(t - top) > 0.5: hp = hp / top * t; top = t
func say(what: String) -> void: var l: Array = SAYS[who][what]; sign_.text = l[randi() % l.size()]; sign_.visible = true; quiet = 3.2
func _exit_tree() -> void: if job >= 0: WorkerThreadPool.wait_for_task_completion(job); job = -1

# ---------------------------------------------------------------- where he can stand, and how he gets there
func _goes(q: Vector2, me: Vector2) -> bool: return Land.open(q.x, q.y) and roads.room(q) >= minf(0.16 if tight > 0 or lost > 0.4 else 0.26, roads.room(me) + 0.0005)
func _put(q: Vector2) -> void: global_position = Vector3(q.x, lerpf(global_position.y, Land.floor_at(q.x, q.y), 0.35), q.y)

## A free spot beside Cai, behind him if there is one.
static func beside(w: Node3D, r := 1.5) -> Vector2:
	var h := Vector2(w.hero.global_position.x, w.hero.global_position.z); var back: float = w.hero.facing + PI
	for k in 40:
		var a := back + (k % 8) * 0.785 * (1 if k % 2 else -1); var q := h + Vector2(sin(a), cos(a)) * (r + (k / 8) * 0.35 * (1 if k / 8 % 2 else -1))
		if w.roads.room(q) >= 0.40 and Land.open(q.x, q.y) and w.roads.straight(h, q, 0.24) and w.herd.all.all(func(b): return b.at.distance_to(q) > b.wide + 0.45): return q
	return h

func leap_to_him() -> void:      # he was left behind: he stands beside Cai again
	var q := beside(world); global_position = Vector3(q.x, Land.floor_at(q.x, q.y), q.y); facing = hero.facing; lost = 0.0; leaps += 1; far.clear(); foe = null; body.settle(); reset_physics_interpolation(); hero.cast(Spells.shine(global_position, Color("cfe0b0"), 0.6))

func _seek(to: Vector2, dt: float) -> void:      # the way there is looked for beside the game
	asked -= dt
	if job >= 0:
		if not WorkerThreadPool.is_task_completed(job): return
		WorkerThreadPool.wait_for_task_completion(job); job = -1; far = fresh
	if asked <= 0: asked = 0.25; job = WorkerThreadPool.add_task(func(): fresh = roads.spread(to, ROOM, false, 90))

func _toward(to: Vector2, me: Vector2, dt: float) -> Vector2:
	if roads.straight(me, to, 0.31): return (to - me).normalized()
	_seek(to, dt)
	if far.is_empty(): return Vector2.ZERO
	var q := roads.lead(me, far, ROOM); if q != me: return (q - me).normalized()
	var k := roads.cell(me); var i := k % roads.nx; var j := k / roads.nx; var best := INF      # he stands closer to a thing than any way leads: to the nearest place that has one
	for z in range(maxi(j - 5, 0), mini(j + 6, roads.nz)): for x in range(maxi(i - 5, 0), mini(i + 6, roads.nx)):
		var c := z * roads.nx + x; var at_ := roads.spot(c); var l := at_.distance_to(me); if far[c] != Way.FAR and l > 0.05 and l < best and roads.straight(me, at_, 0.15): best = l; q = at_
	tight = 0.3; return (q - me).normalized() if q != me else roads.out(me)

func _walk(d: Vector2, pace: float, me: Vector2, dt: float) -> float:      # one step, round those who stand there and along what is in the way; how far he came
	var side := Vector2.ZERO
	for o in world.folk + herd.all + [hero]:
		var at_: Vector2 = o.at if o is Beast else Vector2(o.global_position.x, o.global_position.z); var to := at_ - me; var full: float = (o.wide if o is Beast else 0.3) + 0.7
		if absf(to.x) < full and absf(to.y) < full and to.length() < full and to.dot(d) > 0 and o != foe: side += d.orthogonal() * -1.0 - to.normalized() * 0.6 * (full - to.length()) / full
	if side != Vector2.ZERO: d = (d + side * 1.2).normalized()
	var step := d * pace * dt; var q := me + step
	if not _goes(q, me): var n := roads.out(me); q = me + step - n * minf(step.dot(n), 0.0) + n * 0.004
	if not _goes(q, me): return 0.0
	_put(q); return q.distance_to(me)

func _make_room() -> void:      # nobody stands in another: he gives way to Cai, to people and to creatures
	var me := flat(); var s := Vector2.ZERO; var h := Vector2(hero.global_position.x, hero.global_position.z); var d := me - h; var l := d.length()
	if l < 0.64: s += (d / l if l > 0.01 else Vector2.RIGHT) * (0.64 - l)
	for f in world.folk:
		d = me - Vector2(f.global_position.x, f.global_position.z); l = d.length(); if l < 0.62: s += d / maxf(l, 0.01) * (0.62 - l)
	for b in herd.all:
		if absf(b.at.x - me.x) > 2.6 or absf(b.at.y - me.y) > 2.6: continue
		d = me - Herd.spine(b, me); l = d.length(); var full: float = b.r + 0.32; if l < full: s += d / maxf(l, 0.01) * (full - l) * 0.7
	for o in herd.big:
		if o.dead: continue
		d = me - o.flat(); l = d.length(); if l < o.wide + 0.32: s += d / maxf(l, 0.01) * (o.wide + 0.32 - l)
	if s == Vector2.ZERO: return
	s = s.limit_length(0.10)
	for a: float in [0.0, 1.2, -1.2, 2.2, -2.2]:
		var q := me + s.rotated(a); if _goes(q, me): _put(q); return

# ---------------------------------------------------------------- whom he fights
static func spot(f: Node3D) -> Vector2: return f.at if f is Beast else Vector2(f.global_position.x, f.global_position.z)
func _foes() -> Array:      # those who are after them; he wakes nobody
	if Spells.peace or hero.down: return []
	var h := Vector2(hero.global_position.x, hero.global_position.z)
	return herd.all.filter(func(b): return b.mood == "hunt" and b.at.distance_to(h) < LEASH) + herd.big.filter(func(o): return o.awake and not o.dead and o.is_in_group("prey") and o.flat().distance_to(h) < LEASH + 2.0)

func _choose() -> void:
	var l := _foes(); var me := flat(); var h := Vector2(hero.global_position.x, hero.global_position.z); foe = null; var best := INF
	for f in l:
		var p := spot(f); var worth: float = p.distance_to(h) + 0.35 * p.distance_to(me)
		if who == "odo": worth = absf(p.distance_to(me) - 6.0) + (6.0 if not roads.straight(me, p, 0.05, true) else 0.0)
		if worth < best: best = worth; foe = f

func _physics_process(dt: float) -> void:
	safe = maxf(0.0, safe - dt); tight = maxf(0.0, tight - dt); guard = maxf(0.0, guard - dt); wait = maxf(0.0, wait - dt); rest = maxf(0.0, rest - dt); warned = maxf(0.0, warned - dt)
	if quiet > 0: quiet -= dt; if quiet <= 0: sign_.visible = false
	_grow(); if down: _kneel(dt); return
	var me := flat(); var h := Vector2(hero.global_position.x, hero.global_position.z); var gap := me.distance_to(h); var want := facing; var pace := 0.0; look_in -= dt
	if look_in <= 0 or not is_instance_valid(foe) or foe is Beast and foe.mood != "hunt": look_in = 0.35; _choose()
	if foe == null:
		calm -= dt; hp = minf(top, hp + top * 0.03 * dt)
		if calm <= 0: calm = randf_range(70.0, 130.0); if not hero.busy: say("calm")
	elif warned <= 0 and hero.hp < hero.top * 0.3 and not hero.down: warned = 40.0; say("low")
	if gap > FAR and not hero.down: leap_to_him(); return
	if body.acting in ["attack1", "skill"]:
		if is_instance_valid(foe): var to := spot(foe) - me; want = atan2(to.x, to.y)
	else:
		var d := Vector2.ZERO; var fast := false
		if foe and gap < LEASH:
			var p := spot(foe); var off := p.distance_to(me); var wide: float = foe.wide; want = atan2(p.x - me.x, p.y - me.y)
			if who == "odo":
				var sees := roads.straight(me, p, 0.05, true); var near := INF
				for b in herd.all: if b.mood == "hunt": near = minf(near, b.at.distance_to(me) - b.r)
				if near < 1.9 and rest > 0.3: d = _away(p, me); fast = true
				elif not sees or off > 7.0: d = _toward(p, me, dt); fast = true
				elif rest <= 0 and absf(angle_difference(facing, want)) < 0.35: _begin("attack1")
			else:
				if off > wide + 1.15: d = _toward(p, me, dt); fast = true
				elif rest <= 0 and absf(angle_difference(facing, want)) < 0.6: _begin("attack1")
		else:
			coming = gap > (1.75 if coming else 2.7); if coming: d = _toward(h, me, dt); fast = gap > 3.6 or hero.speed > 3.0
			elif gap < 1.2 and hero.speed > 0.5:      # Cai comes his way: a step aside
				var v := Vector2(hero.velocity.x, hero.velocity.z).normalized(); var o := v.orthogonal(); d = o if o.dot(me - h) >= 0 else -o; if not _goes(me + d * 0.3, me): d = -d
		if d != Vector2.ZERO and body.acting != "hit":
			var v := maxf(body.speed_of("run"), minf(hero.speed + 0.5, 5.6)) if fast else maxf(body.speed_of("walk"), minf(hero.speed + 0.2, 2.8)); if gap > 7.0: v = maxf(v, 5.4)
			var went := _walk(d, v, me, dt); pace = went / dt; if pace > 0.3: want = atan2(flat().x - me.x, flat().y - me.y)
			lost = lost + dt if went < v * dt * 0.2 else maxf(0.0, lost - dt * 2.0)
		elif coming: lost += dt      # no way to him
		else: lost = maxf(0.0, lost - dt)
		if lost > 3.0: if gap > 3.0: leap_to_him(); return
		if lost > 3.0: lost = 0.0; foe = null; look_in = 1.0
	_make_room(); facing = lerp_angle(facing, want, 1.0 - exp(-9.0 * dt)); body.rotation.y = facing; body.pace = lerpf(body.pace, pace, 1.0 - exp(-12.0 * dt))

func _away(p: Vector2, me: Vector2) -> Vector2:
	var d := (me - p).normalized()
	for a: float in [0.0, 0.7, -0.7, 1.4, -1.4]: if _goes(me + d.rotated(a) * 0.5, me): return d.rotated(a)
	return Vector2.ZERO

# ---------------------------------------------------------------- what he does
func _begin(m: String) -> void: body.play(m); rest = body.length_of(m) + (ALL[who].every - body.length_of("attack1") if m == "attack1" else 0.4)

## R: what he does only when he is asked. Returns why not, "" when he does it.
func use() -> String:
	if down: return called() + " đang quỵ"
	if wait > 0: return ""
	if hero.down or hero.busy: return ""
	if who == "odo":
		_choose(); if foe == null: return "Chưa có quái nào để bắn"
	wait = whole(); say("skill"); _begin("skill"); return ""

func strength() -> float: return hero.power() * float(ALL[who].harm)
func _strikes(m: String) -> void:
	if down or not is_inside_tree(): return
	if who == "bram":
		if m == "skill":
			guard = 4.0; hero.cast(Spells.shine(global_position, Color("ffcf70"), 0.8)); Fx.shake = maxf(Fx.shake, 0.2)
			for b in herd.all: if b.at.distance_to(flat()) < 6.0 and not Spells.peace: b.taunt = 4.0; b.mood = "hunt"; b.wait = 0.0
			return
		Sound.at("vung-nang", global_position); var c := {"kind": "cone", "at": global_position, "r": 1.75, "turn": facing, "arg": 1.1, "long": 0.0, "n": 1.0, "push": 0.35, "slow": false, "from": global_position, "el": ""}; _hit(c, strength(), 3)
	else:
		if is_instance_valid(foe): var to := spot(foe) - flat(); facing = atan2(to.x, to.y); body.rotation.y = facing
		var ahead := Vector3(sin(facing), 0, cos(facing)); var s := Spells.bolt("arrow", "thanh" if m == "skill" else "", global_position + ahead * 0.5 + Vector3(0, 1.3, 0), facing)
		if m == "skill": hero.get_parent().add_child(s); s.prey = []; _hit({"kind": "lane", "at": global_position + ahead * 4.2, "r": 0.45, "turn": facing, "arg": 0.0, "long": 4.2, "n": 1.0, "push": 0.45, "slow": false, "from": global_position, "el": ""}, strength() * 1.3, 99)
		else: s.prey = _prey(); s.hurt = strength(); s.struck.connect(func(_w, _b): hits += 1; dealt += strength()); hero.get_parent().add_child(s)

func _prey() -> Array: return get_tree().get_nodes_in_group("prey").filter(func(q): return not q is Loot)
func _hit(b: Dictionary, n: float, most: int) -> void:
	var l := _prey().filter(func(q): return Fx.inside(b, Fx.spot(q, global_position))); l.sort_custom(func(x, y): return spot(x).distance_squared_to(flat()) < spot(y).distance_squared_to(flat()))
	for q in l.slice(0, most): Sound.at("trung-" + Sound.hide(q), q.global_position, -3.0); q.suffer(n, global_position, b); hits += 1; dealt += n; hero.cast(Spells.spark(q.global_position + Vector3(0, 0.85, 0), "", false))

func suffer(n: float, _from: Vector3, _b := {}) -> void:
	if down or safe > 0 or hero.down: return
	safe = 0.2; n *= 0.4 if guard > 0 else 0.35; hp -= n; body.flash = 1.0
	if hp <= 0: hp = 0.0; down = true; lying = 0.0; help = 0.0; guard = 0.0; foe = null; body.pace = 0.0; body.die(false); say("fall"); world.story.hud.tell("%s quỵ xuống. Đứng cạnh và giữ E để đỡ dậy." % called(), ALL[who].pic); return
	if body.acting == "": body.play("hit")

func _kneel(dt: float) -> void:
	lying += dt; body.pace = 0.0; var near := Vector2(hero.global_position.x, hero.global_position.z).distance_to(flat()) < 1.7 and not hero.down and not hero.busy
	help = help + dt if near and lying > 0.8 and Input.is_action_pressed("talk") else maxf(0.0, help - dt * 2.0)
	if help >= 2.0 or lying > 25.0: stand(0.5)
	elif Vector2(hero.global_position.x, hero.global_position.z).distance_to(flat()) > FAR * 1.5: stand(0.4); leap_to_him()

func stand(share: float) -> void:
	if not down: return
	down = false; hp = top * share; safe = 1.5; help = 0.0; body.rise(); body.play("rise"); rest = 1.6; say("rise"); hero.cast(Spells.shine(global_position, Color("bfe8a0"), 0.9))

func home() -> void:      # Cai wakes in the camp, and he with him
	if down: down = false; body.rise()
	hp = top; guard = 0.0; leap_to_him()
