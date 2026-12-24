class_name Rival
extends Foe
## The side boss of a chapter: he guards no bell, only his own sorrow. Ten of them, each with a body of his own (nhan-vat/phu_01 to phu_10), three skills nobody else knows (feats.gd) and one rule.
## Who learns the rule wins easily; who does not finds him merely tough. The tales, the skills and how to get out of them: TRUM-PHU.md.

## name, life, what a skill costs Cai, seconds of warning, seconds of rest between two skills, from how far he uses each of the three, what Cai notices about him
const WHO := [
	["Bù Nhìn Không Ngủ", 480, 13, 1.25, 1.7, [3.4, 6.5, 7.0], "Rơm khô bén lửa rất nhanh. Cháy rồi thì nó hung hơn, nhưng cũng dễ gãy hơn."],
	["Sồi Rỗng Đếm Chín", 600, 15, 1.20, 1.6, [7.5, 7.0, 4.8], "Đừng để nó đứng yên quá lâu. Rễ cắm xuống là vết thương liền lại."],
	["Cua Cõng Mộ", 560, 14, 1.15, 1.7, [4.5, 7.5, 6.0], "Càng và mai trước cứng như đá mộ. Vòng ra sau lưng nó."],
	["Chũi Nuốt Đèn", 760, 17, 1.05, 1.4, [9.0, 7.5, 5.5], "Nó trồi lên ba lần. Tránh được lần thứ ba thì nó chóng mặt, bụng hở ra."],
	["Người Đánh Chuông Câm", 860, 18, 1.05, 1.35, [5.5, 5.2, 7.5], "Lúc nó lấy đà, một tiếng chuông rung sát bên sẽ làm nó lạc nhịp."],
	["Nàng Mũi Tàu", 900, 19, 1.00, 1.35, [8.0, 6.5, 7.0], "Còn thủy thủ nào đứng quanh thì nàng còn được che chở."],
	["Giáp Trăm Chủ", 1000, 20, 0.95, 1.25, [3.8, 7.0, 8.0], "Cứ mất một phần tư sức, nó rơi một cánh tay, và những tay còn lại nhanh hơn."],
	["Ma Mút Cõng Trống", 1300, 23, 0.95, 1.15, [5.0, 9.0, 4.4], "Gần, xa, gần, xa. Bước đúng cả bốn nhịp trống thì chính nó lạc nhịp."],
	["Rết Than", 1250, 23, 0.90, 1.15, [7.0, 7.5, 7.5], "Lưng nó là giáp. Khi nó dựng mình lấy đà, cái bụng than lộ ra."],
	["Cai Trong Gương", 900, 22, 0.75, 1.0, [6.0, 7.5, 6.0], "Khi vòng gương khép lại, đòn của mình sẽ quay về mình. Chờ nó mở."]]
const HOMES := {"c01-m07": 1, "c02-m06": 2, "c03-m07": 3, "c04-m09": 4, "c05-m06": 5, "c06-m08": 6, "c07-m05": 7, "c08-m08": 8, "c09-m08": 9, "c10-m03": 10}      # the map each of them haunts
const SPOILS := ["vk-luoi_hai", "vk-cung_gio", "vk-riu_trang", "tb-gang_vuot", "vk-chuy_chuong", "tb-choang_sao", "tb-mu_vua", "tb-gang_bang", "tb-giap_vay", "tb-khien_trang"]      # left behind the first time
const ARMS := ["vk-kich", "vk-chuy_gai", "vk-riu_doi"]      # what the armour of the hundred drops with each arm

var who := 1; var busy := 0.0; var later := []; var quiet := 0.0; var haste := 1.0; var got := 0; var under := false; var burning := false; var rooted := false; var lost := 0; var given := 0; var crew: Array[Beast] = []; var guard := 0.0; var guarded := false; var weak := 1.0; var toward := 0.0; var windup := 0.0; var glow_ := 0.0; var dazed := false; var arm := ""; var calls := 0
var planted := 0.0; var tight := 0.0; var away := 0.0; var back := PackedInt32Array()      # tight: he squeezes through where the wide ways end; away: how long Cai has been too far off, soon added up, slowly forgotten; back: the ways to his lair
const NARROW := 0.42; var paths := PackedInt32Array(); var found := PackedInt32Array(); var job := -1; var asked := 0.0      # paths: the narrow ways to Cai over the whole map, looked for beside the game as in herd.gd
func _seek(dt: float) -> void:
	asked -= dt; if job >= 0 and WorkerThreadPool.is_task_completed(job): WorkerThreadPool.wait_for_task_completion(job); job = -1; paths = found
	if tight > 0 and job < 0 and asked <= 0: asked = 0.25; var p := here(); job = WorkerThreadPool.add_task(func(): found = herd.way.spread(p, NARROW))
func _exit_tree() -> void: if job >= 0: WorkerThreadPool.wait_for_task_completion(job); job = -1

static func of(chapter: int, at: Vector2, hero_: Hero, herd_: Herd) -> Rival:
	var f := Rival.new(); f.who = clampi(chapter, 1, 10); f.throne = f.who; var w: Array = WHO[f.who - 1]; var its := "phu_%02d" % f.who; f.kind = "soi"; f.clan = 0; f.hero = hero_; f.herd = herd_; f.home = at; f.own = true
	f.body = Actor.make(its); f.add_child(f.body); f.name = its; f.id = its; f.position = Vector3(at.x, Land.floor_at(at.x, at.y), at.y); f.rng.seed = 100 + chapter; f.facing = -PI / 2; f.skills = ["0", "1", "2"]; f.top = w[1]; f.hp = f.top; f.strength = w[2]
	f.tall = float(f.body.body.meta.tall) * f.body.size; f.wide = float(f.body.body.meta.get("foot", 1.1)); return f

func _ready() -> void: super._ready(); tag.text = Called.fit(WHO[who - 1][0]); tag.modulate = Color("ffd9a0"); toward = facing

func girth() -> float: return minf(wide * 0.55, NARROW if tight > 0 else herd.need[1])      # no more than the ways to the hero are made for, or he would be led where he does not fit
func fits(p: Vector2) -> bool: return Hero.dry(p) and herd.way.room(p) >= minf(girth() - 0.05, herd.way.room(flat()) - 0.001)      # so large a body brushes past things, or it could not follow him between the trees
func far(s: String) -> float: return WHO[who - 1][5][int(s)]
func gathers() -> bool: return busy > 0
func leash() -> float: return super.leash() if away > 3.0 else 40.0      # Cai may well run that far out of the way of a long skill: he comes after him first, and lets him go only when he stays away
func faces() -> float: return toward
func here() -> Vector2: return Vector2(hero.global_position.x, hero.global_position.z)
func to_him() -> float: var d := here() - flat(); return atan2(d.x, d.y)
func warning() -> float: return maxf(0.6, float(WHO[who - 1][3]) / haste)

func think(dt: float) -> void:
	if dead: super.think(dt); return
	tight -= dt; var off := gap() > super.leash() or flat().distance_to(home) > super.leash()
	if not awake: away = 0.0
	elif busy <= 0: away = away + dt if off else maxf(away - dt * 0.3, 0.0)
	busy -= dt; windup -= dt; quiet += dt; guard -= dt
	if dazed and stun <= 0: dazed = false; weak = 1.0; body.hold("")
	for q in later.duplicate():
		q[0] -= dt
		if q[0] <= 0 and q in later: later.erase(q); (q[1] as Callable).call()      # what he does may wipe out the rest
	_seek(dt); _rule(dt); super.think(dt)

func _rule(dt: float) -> void:
	glow_ -= dt
	match who:
		1: if burning and glow_ <= 0: glow_ = 1.0; _show_("chay", {on = self})
		2:
			if awake and quiet > 4.0 and stun <= 0 and hp < top:
				if not rooted: rooted = true; glow_ = 0.0; planted = 0.0
				hp = minf(top, hp + top * 0.03 * dt); if glow_ <= 0: glow_ = 1.2; _show_("re")
		6: crew = crew.filter(func(b): return is_instance_valid(b) and b.life > 0)
		10: if not hero.kind == arm or not body.hung.has("vk"): _mirror()

func _show_(piece: String, more := {}, at := Vector3.INF) -> Feats:      # something to look at that hurts nobody
	var s := Feats.make(who, piece, global_position, global_position if at == Vector3.INF else at, 1.3, [], more); get_parent().add_child(s); return s

func _mirror() -> void:      # he carries what Cai carries
	arm = hero.kind; Gear.arm(body, hero.bag.weapon(), 2)
	for p in ["vk", "vk2"]: if body.hung.has(p): body.hung[p].get_child(0).scale *= 1.72

func _hunt(d: float, dt: float) -> float:
	if who == 10 and cool <= 0 and not guarded and turn_ > 0:
		guarded = true
		if rng.randf() < 0.5: _guard(); return 0.0
	if rooted and d > far(skills[turn_ % 3]):      # nobody near: he stands and heals a while, then he pulls up his roots and comes
		planted += dt; if planted > 3.0: rooted = false; quiet = 0.0
		facing = lerp_angle(facing, to_him(), 1.0 - exp(-4.0 * dt)); return 0.0
	if tight <= 0.3 and d > 3.6 and herd.maps[1].size() and not herd.way.straight(flat(), here(), girth()):      # his lair may open only on ways too narrow for him, and Cai may stand behind such a one
		tight = minf(tight, 0.0); if herd.way.lead(flat(), herd.maps[1], girth()) == flat(): tight = 1.5
	if tight > 0 and d > 3.6 and paths.size() and not herd.way.straight(flat(), here(), girth()):
		var to := herd.way.lead(flat(), paths, girth())
		if to != flat() and (cool > 0 or d >= maxf(far(skills[turn_ % 3]), wide + 1.0)): return _go(to, body.speed_of("run" if body.player.has_animation("run") else "walk") * (0.7 if slow > 0 else 1.0), dt)
	return super._hunt(d, dt)
func _go(to: Vector2, v: float, dt: float) -> float:
	if not awake and to == home:      # the way back to his lair, round what stands between
		if back.is_empty(): back = herd.way.spread(home, NARROW)
		tight = 0.5; if not herd.way.straight(flat(), home, girth()): var l := herd.way.lead(flat(), back, girth()); to = l if l != flat() else home
	return super._go(to, v * minf(haste, 1.4), dt)

func _guard() -> void:      # the ring of glass closes: whoever strikes him now strikes himself
	guard = 1.3; busy = 1.3; toward = to_him(); body.hold("guard", 0.12); _show_("guong"); after(1.3, func(): body.hold(""); _daze(1.5))

func after(t: float, what: Callable) -> void: later.append([t, what])
func _give(which: Variant, from: Vector3, to: Vector3, warn: float, beats := [], more := {}) -> Feats:
	var s := Feats.make(who, which, from, to, warn, beats, more); s.struck.connect(_touched); _send(s, false); return s
func _touched(whom: Node3D, b: Dictionary) -> void: if whom == hero and b.n > 0 and hero.safe <= 0 and not hero.down: got += 1

func _let_go(s: String) -> void:
	var k := int(s); turn_ += 1; guarded = false; away = 0.0; var free_way := 0.0
	if who * 10 + k in [32, 81]: free_way = _room_to_run(10.5 if k == 1 else clampf(gap() + 2.8, 5.0, 7.5)); if free_way < minf(gap(), 4.0): k = 0      # something stands between them: he does not run into it
	if turn_ % 3 == 0:      # a new order, but never the same one twice in a row
		for i in range(2, 0, -1): var j := rng.randi() % (i + 1); var x: String = skills[i]; skills[i] = skills[j]; skills[j] = x
		if skills[0] == s: skills.reverse()
	var at := aims(); var w := warning(); var a := "attack%d" % (k + 1); var m1 := body.mark_of(a); var rate := clampf(m1 / w, 0.45, 2.2); w = m1 / rate; var beats := []; var an := body.player.get_animation(body.clip(a))
	for q in ["strike", "strike2", "strike3", "strike4"]: if an.has_marker(q): beats.append(an.get_marker_time(q) / rate)
	toward = atan2(at.x - global_position.x, at.z - global_position.z); busy = an.length / rate; windup = w; got = 0; var more := {}; var j := who * 10 + k
	match j:
		21: more.gate = rng.randf() * TAU
		32, 81:
			var d := (here() - flat()).normalized(); var long := free_way
			var run := clampf(long / 8.5, 0.35, 1.2); more = {long = long, run = run}; if j == 32: toward += PI / 2      # a crab runs sideways
			var end := flat() + d * long; leapt = [global_position, Vector3(end.x, 0, end.y), w, run, 0.0]; busy = maxf(busy, w + run + 0.3); if j == 32: after(w + run + 0.1, func(): _daze(1.6))
		61: var g := rng.randf_range(-2.4, 2.4); more.gaps = [g, clampf(-g + rng.randf_range(-0.8, 0.8), -2.6, 2.6), g * 0.4]
		70: more.arms = [0, 1, 2, 3].slice(0, 4 - lost); beats.resize(4 - lost)
		90: more = {gate = Fx.yaw(at - global_position) + rng.randf_range(-1.2, 1.2), spin = 1.0 if rng.randf() < 0.5 else -1.0}
		91: more.gate = rng.randf() * TAU
	spell = _give(k, global_position, at, w, beats, more); _shout(0.8)
	match j:
		20:
			for i in 9: after(w - 0.55 + 0.46 * i + (0.25 if i == 8 else 0.0), func():
				if gap() > 11.0: later.clear(); busy = 0.3; cool = 1.0; return      # out of his reach: he stops counting and comes
				_give("hat", global_position, hero.global_position, 0.85 if i == 8 else 0.62, [], {n = i + 1}))
			busy = maxf(busy, w + 4.6)
		40: _dig(w)
		72:
			for i in 5: after(w - 0.45 + 0.44 * i, func(): toward = to_him(); body.play("attack3", 1.9) if i > 0 else null; _give("giao", global_position, hero.global_position, 0.45))
			busy = w + 2.3
		80: after(float(beats[-1]) + 0.1, _counted)
		92: for i in 3: after(maxf(0.0, float(beats[i]) - 0.75), func(): toward = to_him(); _give("nham", global_position, hero.global_position, 0.75))
		100: _own_blows(w)
	if j != 100: body.play(a, rate)
	cool = busy + float(WHO[who - 1][4]) / haste * rng.randf_range(0.85, 1.15); if follows(): cool = busy + 0.35
	facing = toward if leapt.is_empty() else facing; quiet = minf(quiet, 3.0)

func _room_to_run(most: float) -> float:
	var d := (here() - flat()).normalized(); var l := 1.0
	while l < most and fits(flat() + d * (l + 0.5)): l += 0.5
	return l

func _dig(w: float) -> void:      # below ground nobody can touch him; three times he comes up where Cai stands
	after(w, func(): _sink())
	for i in 3:
		var t0 := w + 0.35 + 2.05 * i
		after(t0, func():
			var h := here(); var q := h
			for k in 12: if not fits(q): q = h.lerp(flat(), (k + 1) / 12.0)
			got = 0; var s := _give("troi", global_position, Vector3(q.x, 0, q.y), 1.15); spell = s
			after(0.95, func(): global_position = Vector3(q.x, Land.floor_at(q.x, q.y), q.y); _rise(); body.play("rise", 1.0)))
		if i < 2: after(t0 + 1.75, func(): _sink())
	after(w + 0.35 + 4.1 + 1.5, func(): if got == 0: weak = 1.5; _daze(2.0))
	busy = w + 6.2
func _sink() -> void: under = true; body.visible = false; remove_from_group("prey"); tag.visible = false
func _rise() -> void:
	if not under: return
	under = false; body.visible = true; body.settle(); toward = to_him(); facing = toward; reset_physics_interpolation(); if not dead and not is_in_group("prey"): add_to_group("prey")

func _own_blows(w: float) -> void:      # three blows of the kind of weapon Cai holds, in the order he would strike them
	_mirror(); var l: Array = Gear.BLOWS.get(hero.kind, Gear.BLOWS.thuong).filter(func(m): return body.player.has_animation(m)); var each := 0.62      # only what this body can do
	if l.is_empty(): l = Gear.BLOWS.thuong.slice(0, 2)
	for i in 3:
		var a: String = l[i % l.size()]; var m1 := body.mark_of(a); var hit := w + each * i; var warn := w if i == 0 else 0.55; var rate := 0.8
		after(hit - warn, func(): toward = to_him(); _give("don", global_position, hero.global_position, warn, [], {i = i, kind = hero.kind, el = hero.el}))
		after(maxf(0.0, hit - m1 / rate), func(): body.play(a, rate))
	busy = w + each * 2 + 0.45

func _counted() -> void:      # the drum has beaten four times
	if got == 0: _daze(2.0); return
	calls += 1
	for b in herd.all: if b.mood in ["rest", "stroll"] and b.at.distance_to(flat()) < 14.0: b.mood = "hunt"

func _daze(t: float) -> void: _drop(); stun = t; dazed = true; body.hold("stun", 0.15)
func _drop() -> void:      # whatever he had begun comes to nothing
	later.clear(); busy = 0.0; windup = 0.0; guard = 0.0; leapt = []; _rise()
func _broken() -> void:
	for q in get_tree().get_nodes_in_group("evil"): if q is Feats and q.age < q.w: q.queue_free()
	_show_("vo"); _daze(2.5); cool = maxf(cool, 2.5)

func suffer(n: float, from: Vector3, b := {}) -> void:
	if dead or under: return
	var k := weak
	match who:
		1:
			if burning: k = 1.25
			elif hero.el == "lua": _burn()
		2: if rooted: rooted = false; Fx.shake = maxf(Fx.shake, 0.2)
		3: if stun <= 0 and absf(angle_difference(body.rotation.y, to_him())) < 1.15: k = 0.4
		5: if windup > 0 and b.get("bell", false): _broken()
		6: if not crew.is_empty(): k = 0.667
		9: k = 1.5 if busy > 0 else 0.7
		10: if guard > 0: hero.suffer(n * 0.6, global_position, {kind = "ring"}); _show_("guong"); return
	if not Spells.peace and not awake: _wake()
	quiet = 0.0; n *= k; var was := hp / top; awake = not Spells.peace; hp -= n; body.jolt(from, clampf(n / 40.0, 0.12, 0.55)); body.flash = 0.6; _ache(); Number.show_(get_parent(), global_position + Vector3(0, tall * 0.85, 0), n, b.get("n", 1.0) > 1.4 or n > 28)
	if b.get("slow", false): slow = 1.0
	if hp <= 0: _fall(); return
	var now := hp / top
	match who:
		1: if was >= 0.5 and now < 0.5 and not burning: _burn()
		6: for x: float in [0.6, 0.3]: if was >= x and now < x: _crew()
		7: for x: float in [0.75, 0.5, 0.25]: if was >= x and now < x: _lose()

func _burn() -> void: burning = true; haste = 1.3; glow_ = 0.0; body.mat.set_shader_parameter("vein", 0.9); body.mat.set_shader_parameter("vein_col", Vector3(1.0, 0.42, 0.08))
func _crew() -> void:      # three who went down with her climb ashore
	for i in 3:
		var q := flat() + Vector2.from_angle(facing + i * TAU / 3) * (wide + 1.2)
		if herd.way.room(q) < 0.45: q = flat() + (here() - flat()).normalized() * 1.5
		var b := herd.add("linh_xuong", 1, q); b.mood = "hunt"; crew.append(b); var s := Spells.shine(Vector3(q.x, 0, q.y), Color("66c0ff"), 1.0); get_parent().add_child(s)
func _lose() -> void:      # an arm falls off, with what it held
	lost = mini(lost + 1, 3); haste = pow(1.12, lost); _hide_arms(); if body.player.has_animation("hit"): body.play("hit")
	if lost <= given: return      # it lies there already, from an earlier try
	given = lost; var p := global_position + Vector3(sin(facing + 1.6), 0, cos(facing + 1.6)) * (wide + 0.9); if not Hero.dry(Vector2(p.x, p.z)): p = hero.global_position
	get_parent().add_child(Loot.drop(ARMS[lost - 1], global_position + Vector3(0, 2.0, 0), p))
func _hide_arms() -> void: body.mat.set_shader_parameter("hide", (1 << lost) - 1)

func lives() -> int: return 1
func calm() -> void:      # he lets Cai go; everything is as it was
	super.calm(); _drop(); stun = 0.0; dazed = false; weak = 1.0; body.hold(""); burning = false; rooted = false; haste = 1.0; lost = 0; turn_ = 0; quiet = 0.0
	if who == 1: body.mat.set_shader_parameter("vein", body.body.meta.get("looks", {}).get("vein", 0.0))
	if who == 7: _hide_arms()
	for b in crew: if is_instance_valid(b): herd.all.erase(b); b.queue_free()
	crew.clear()

func _fall() -> void:
	_drop(); for q in get_tree().get_nodes_in_group("evil"): if q is Feats: q.queue_free()
	super._fall()
