class_name BossTrial
extends RefCounted
## The king or the side boss of a map in his own place, with the creatures of the map around: godot --headless --fixed-fps 60 --path . -- quest san res://maps/c05-m10.json [lot=2] (all of them: python tuyen/thu-trum.py)
## san: a Cai whom nothing kills walks to him from the start, falls once, comes back, runs about and strikes until he is dead; everything is checked by feeling for it.
## bay (a word behind the map): he is put into a rock, and the trial must say so.
## san-ket (any map): a creature whose leap was cut off comes down again; Cai, pressed into a slope or a bank, gets out in some direction.
## san-ve: Cai lures him out and runs away for good; he must let him go, find the way back to his lair and be whole.
## san-that: a middling Cai with the gear of that chapter, three flasks and one life; he sees every other skill early enough. Who wins, and how long does it take?

const DT := 1 / 60.0
var w: Node3D; var h: Hero; var s: Adventure; var f: Foe; var way: Way; var bad := {}; var rng := RandomNumberGenerator.new(); var t := 0; var real := false; var luring := false
var goal := Vector2.INF; var far := PackedInt32Array(); var asked := 0; var held := 0; var aside := 0; var way_ := Vector2.ZERO; var before := Vector2.INF; var turns := 0; var still := 0; var where := []; var laps := {}; var let_go := 0; var was_awake := false; var skills := {}; var seen := -1; var last := 0; var start := Vector2.ZERO; var seen_at := 0; var dodge := false

func flat() -> Vector2: return Vector2(h.global_position.x, h.global_position.z)
func xy(p: Vector2) -> String: return "%.1f %.1f" % [p.x, p.y]
func say(what: String, at: String) -> void: bad[what] = bad.get(what, 0) + 1; if bad[what] <= 2: print("FAIL ", what, " ", at)
func lap(k: String, on: bool, most: int, at: String) -> void: laps[k] = laps.get(k, 0) + 1 if on else 0; if laps[k] == most: say(k, at)      # so many looks on end; ten looks are a second

func run(world: Node3D, part: String) -> void:
	w = world; h = w.hero; s = w.story; way = w.herd.way; real = part == "san-that"; var lot := 1; for a in OS.get_cmdline_user_args(): if a.begins_with("lot="): lot = int(a.substr(4))
	for a in OS.get_cmdline_user_args(): if a.begins_with("ne="): skill = float(a.substr(3))
	var flasks := 3; for a in OS.get_cmdline_user_args(): if a.begins_with("binh="): flasks = int(a.substr(5))
	if part == "san-ket": await _presses(lot); return
	seed(lot); rng.seed = lot; s.rng.seed = lot; start = Vector2(w.plan.start[0], w.plan.start[1]); var out := Vector2(w.plan.exit[0], w.plan.exit[1])
	if s.foes.is_empty(): print("FAIL no boss on this map"); w.get_tree().quit(1); return
	f = s.foes[0]; s._ready_for(clampi(int(w.plan.get("land", 1)), 1, 10)); h.bag.goods["vp-thuoc_mau"] = flasks; h.bag.merit = _points(); h.wear(); h.hp = h.top; h.set_physics_process(false); Spells.peace = false; h.place(Vector3(start.x, 0, start.y)); await w.get_tree().physics_frame
	for a in OS.get_cmdline_user_args(): if a.begins_with("trum="): var more := float(a.substr(5)); f.top = roundf(f.top * more); f.hp = f.top; f.strength *= more; f.set("more", more)      # what if he were so much stronger?
	w.creatures(-1, true); var made: int = w.herd.made; for b in w.herd.all: if b.at.distance_to(f.home) < b.r + f.wide: say("a creature is set out inside him", "%s at %s" % [b.name, xy(b.at)])
	if "bay" in OS.get_cmdline_user_args():      # the trial of this trial: he stands in the middle of a thing, and that must be found out
		for c in w.solids.get_children(): if c is CollisionShape3D and way.room(Vector2(c.position.x, c.position.z)) < -0.5: f.home = Vector2(c.position.x, c.position.z); f.global_position = Vector3(f.home.x, 0, f.home.y); break
	var room := way.room(f.home); if not Hero.dry(f.home) or room < f.girth() - 0.05: say("no room where he stands", "%s: %.2f m, he needs %.2f" % [xy(f.home), room, f.girth()])
	if f.home.distance_to(start) < Foe.SEES + 1.0: say("he sees who comes in", "%.1f m from the start" % f.home.distance_to(start))
	var met := false; while t < 60 * 60 and not met: await _step(_to(f.flat())); met = f.awake or flat().distance_to(f.flat()) < 3.0
	if not met: say("nobody gets to him", "at %s, he is at %s" % [xy(flat()), xy(f.flat())])
	elif not f.awake: for i in 60: await _step(Vector2.ZERO)
	if not f.awake: say("he does not wake", "Cai is %.1f m off" % f.gap())
	if part == "san-ve": await _lured(); return
	var came := t; var drunk := 0; var kq := "HETGIO"; var foes_left := 0
	if not real: await _fight(14.0); await _falls()
	was_awake = false; var began := t; var limit := 60 * (150 if real else 200)
	while t - began < limit and not f.dead and not (real and h.down):
		thirsty = real and h.hp < h.top * 0.45 and h.bag.count("vp-thuoc_mau") > 0 and h.wait.drink <= 0; if thirsty and h.strike < 0 and not h.down: h.drink(); drunk += 1; thirsty = false
		await _bout()
	var took := (t - began) * DT; if f.dead: kq = "THANG"
	elif real and h.down: kq = "THUA"
	elif not real:      # too slow a hand: the rest falls without him, one bar after the other
		for i in 4: if not f.dead: f.turning = 0.0; f.suffer(99999, h.global_position); await _wait(3.5)
	foes_left = w.herd.all.size()
	if not real:
		if not f.dead: say("he does not die", "act %d, %.0f of %.0f" % [f.act, f.hp, f.top])
		await _wait(2.0); var away: PackedInt32Array = w.roads.spread(start, 0.30); var left := w.get_tree().get_nodes_in_group("loot")
		var his := left.filter(func(l): return l is Loot and l.gear() and Vector2(l.to.x, l.to.z).distance_to(f.flat()) < 7.0)
		if his.is_empty() and not (f.throne == 8 and not f is Rival): say("he leaves nothing", xy(f.flat()))
		for l in left: if l is Loot and not _reaches(away, Vector2(l.to.x, l.to.z)): say("a find nobody gets to", "%s at %s" % [l.id, xy(Vector2(l.to.x, l.to.z))])
		var n := 0; while flat().distance_to(out) > 0.9 and n < 60 * 60: n += 1; await _step(_to(out))
		if n >= 60 * 60: say("no way on after the fight", "at %s" % xy(flat()))
		if skills.size() < (2 if f is Rival else 3): say("he shows too little", str(skills))
	print("TRAN ", JSON.stringify({"map": w.key, "ai": f.id, "ten": f.tag.text, "that": real, "kq": kq, "con": made, "con_lai": foes_left, "den": snappedf(came * DT, 0.1), "giay": snappedf(took, 0.1), "mau": roundi(maxf(f.hp, 0)), "tren": roundi(f.top), "thanh": f.act, "chieu": skills.size(), "binh": drunk, "diem": h.bag.merit, "cai": [roundi(h.hp), roundi(h.top)], "buong": let_go, "loi": bad})); w.get_tree().quit(int(not bad.is_empty()))

## diem=manh: all his points into strength and life; diem=deu: a like share in all five; without it he has not spent any.
func _points() -> Array:
	var l := Merit.none(); var n := Merit.left(h.bag); var how := ""; for a in OS.get_cmdline_user_args(): if a.begins_with("diem="): how = a.substr(5)
	if how: for i in n: l[i % (2 if how == "manh" else 5)] += 1
	return l

func _presses(lot: int) -> void:
	seed(lot); rng.seed = lot; w.creatures(30, false); await w.get_tree().physics_frame; h.set_physics_process(false); Spells.peace = true; var up := 0; var hangs := 0
	for b in w.herd.all: if not b.fly: up += 1; b.wait = 99.0; b.mood = "rest"; b.v = Vector2.ZERO; b.push = Vector2.ZERO; b.stun = 0.5; b.leapt = []; b.global_position.y += 1.4
	for i in 60: await w.get_tree().physics_frame
	for b in w.herd.all: if not b.fly and b.global_position.y - w.herd._floor(b, b.at) > 0.1: hangs += 1
	if hangs: say("left in the air when the leap was cut off", "%d of %d" % [hangs, up])
	w.herd.clear_all(); var n := 0; var held_ := 0; var e := Land.EDGE.grow(-0.3)
	for i in 60000:
		if n >= 150: break
		var p := Vector2(rng.randf_range(e.position.x, e.end.x), rng.randf_range(e.position.y, e.end.y)); if Hero.dry(p) or not range(8).any(func(a): var u := Vector2.from_angle(a * PI / 4); return Hero.dry(p + u * 0.25) and way.room(p + u * 0.5) > 0.3): continue
		n += 1; var got := 0.0
		for a in 8:
			h.place(Vector3(p.x, 0, p.y)); for j in 25: h.step(Vector2.from_angle(a * PI / 4), true, DT)
			if Hero.dry(flat()): got = maxf(got, flat().distance_to(p)); if got > 0.3: break
		if got <= 0.3: held_ += 1; if held_ == 1: say("Cai cannot get out of the slope", xy(p))
	print("KET ", w.key, " treo ", hangs, "/", up, " ket ", held_, "/", n); w.get_tree().quit(1 if bad else 0)

func _reaches(away: PackedInt32Array, p: Vector2) -> bool:
	for j in range(-4, 5): for i in range(-4, 5): var q := p + Vector2(i, j) * Way.CELL; if q.distance_to(p) < 1.25 and away[way.cell(q)] != Way.FAR: return true
	return false

func _lured() -> void:
	luring = true; f.set_physics_process(true); var most := 0.0; var a := t; f.awake = true
	while t - a < 60 * 25 and most < 9.0: h.hp = h.top; most = maxf(most, f.flat().distance_to(f.home)); await _step(_to(start) if f.gap() < 7.0 else Vector2.ZERO)
	f.hp = f.top * 0.5; var gone := Vector2(w.plan.exit[0], w.plan.exit[1]); if f.flat().distance_to(start) > f.flat().distance_to(gone): gone = start
	h.place(Vector3(gone.x, 0, gone.y)); var b := t; var off := -1.0; var home_ := -1.0
	while t - b < 60 * 60 and home_ < 0:
		h.hp = h.top; h.safe = 1.0; await _step(Vector2.ZERO); if f.gap() < 12.0: gone = start if gone != start else Vector2(w.plan.exit[0], w.plan.exit[1]); h.place(Vector3(gone.x, 0, gone.y))
		if off < 0 and not f.awake: off = (t - b) * DT
		if off >= 0 and f.flat().distance_to(f.home) < 0.6: home_ = (t - b) * DT
	if off < 0: say("he never lets go", xy(f.flat()))
	elif home_ < 0: say("he does not find his way home", "%s, home %s" % [xy(f.flat()), xy(f.home)])
	if f.hp < f.top: say("he is not whole again", "%.0f of %.0f" % [f.hp, f.top])
	print("VE ", w.key, " %s lured %.1f m, lets go after %.1f s, home after %.1f s" % [f.id, most, off, home_]); w.get_tree().quit(1 if bad else 0)

func _wait(n: float) -> void: for i in int(n * 60): await _step(Vector2.ZERO)

## The next step to a place, round what stands between; whoever holds him up he goes round, or leaps past.
func _to(p: Vector2) -> Vector2:
	var me := flat(); if me.distance_to(before) < 0.012: held += 1
	else: held = maxi(0, held - 2)
	before = me
	if aside > 0: aside -= 1; return way_
	var d := (p - me).normalized()
	if not way.straight(me, p, 0.3):
		if asked <= 0 or p.distance_to(goal) > 1.0: far = way.spread(p, 0.34); goal = p; asked = 60
		asked -= 1; var l := way.lead(me, far, 0.34); d = (l - me).normalized() if l != me else way.out(me) if t % 80 < 40 else d
	if held > 25: held = 0; turns += 1; aside = 24; way_ = d.rotated(1.3 if turns % 2 else -1.3); if turns % 3 == 0: h.facing = atan2(d.x, d.y); h.leap()
	return d

func _step(d: Vector2) -> void:
	h.step(d, true, DT); await w.get_tree().physics_frame; t += 1
	if not real: h.hp = h.top; h.ills.clear()
	if t % 6 == 0 and not f.dead: _look()

var spot := Vector2.INF; var skill := 0.5; var evade := false; var thirsty := false; var turn_side := 1.0      # skill: how many of his blows he sees early enough (ne=0.9: a good hand)
func _bout() -> void:      # seven seconds he goes at him, four seconds he runs about
	var me := flat(); var q := f.flat(); var d := me.distance_to(q); var run_ := t % 660 >= 420 and not real
	if f.turn_ != seen: seen = f.turn_; seen_at = t; dodge = rng.randf() < skill; evade = dodge and skill > 0.6
	if real and dodge and f.gathers() and t - seen_at == 24 and h.wait.dash <= 0:
		dodge = false; var side := (me - q).orthogonal().normalized() * (1.0 if rng.randf() < 0.5 else -1.0); if not Hero.dry(me + side * 2.0) or not way.straight(me, me + side * 2.0, 0.3): side = -side
		h.facing = atan2(side.x, side.y); h.leap()
	if real and evade and f.gathers() and h.strike < 0:      # a good hand does not strike on into a blow that is coming: he goes on out of its way
		var out := (me - q).orthogonal().normalized() * turn_side + (me - q).normalized() * 0.7; if not Hero.dry(me + out * 0.6) or way.room(me + out * 0.6) < 0.3: turn_side = -turn_side; out = (me - q).orthogonal().normalized() * turn_side
		await _step(out.limit_length(1.0)); return
	if thirsty: await _step((me - q).normalized() if Hero.dry(me + (me - q).normalized() * 0.6) else Vector2.ZERO); return      # no more blows, back, and drink
	if run_:
		if spot == Vector2.INF or me.distance_to(spot) < 0.8:
			for i in 60: var p := f.home + Vector2.from_angle(rng.randf() * TAU) * rng.randf_range(2.0, 9.0); if way.room(p) > 0.4 and w.herd.reach[way.cell(p)] != Way.FAR: spot = p; break
		await _step(_to(spot) if spot != Vector2.INF else Vector2.ZERO); return
	spot = Vector2.INF; var reach := f.wide + 1.0 + (3.0 if h.kind in ["cung", "gay"] else 0.0)
	if real:      # whoever stands in the way is struck first
		for b in w.herd.all: if b.mood == "hunt" and b.at.distance_to(me) < b.wide + 1.0 and d > reach: q = b.at; d = 0.0
	if d < reach and way.straight(me, q, 0.2):
		h.facing = lerp_angle(h.facing, atan2(q.x - me.x, q.y - me.y), 0.3)
		if h.wait.bell <= 0 and t % 300 < 5: h.bell()
		elif t % 9 == 0: h.hit()
		await _step(Vector2.ZERO)
	else: await _step(_to(q))
func _fight(n: float) -> void: var end := t + int(n * 60); while t < end and not f.dead: await _bout()

## Cai falls: he is let go, wakes in the camp, and the boss goes home whole.
func _falls() -> void:
	if f.dead: return
	h.safe = 0.0; h.hp = 1.0; for i in 40: if not h.down: h.safe = 0.0; h.dash = 0.0; h.suffer(99999, f.global_position); await w.get_tree().physics_frame; t += 1
	if not h.down: say("Cai cannot fall", ""); return
	for i in 60 * 6: await w.get_tree().physics_frame; t += 1; if not h.down: break
	if h.down: say("Cai does not rise again", ""); h.rise(Vector3(start.x, 0, start.y))
	if flat().distance_to(f.home) < Foe.SEES + 0.5: say("he wakes up before the boss", "%.1f m off" % flat().distance_to(f.home))
	if f.awake or f.hp < f.top or f.act != 1: say("the boss is not whole again", "awake %s, %.0f of %.0f, act %d" % [f.awake, f.hp, f.top, f.act])
	var n := 0; var back := Vector3(flat().x, 0, flat().y); while f.flat().distance_to(f.home) > 0.6 and n < 60 * 25: n += 1; h.safe = 1.0; await w.get_tree().physics_frame
	if n >= 60 * 25: say("he does not find home", "%s, home %s" % [xy(f.flat()), xy(f.home)])
	h.place(back); w.herd.calm = 0.0; n = 0; was_awake = false
	while n < 60 * 60 and not f.awake: n += 1; await _step(_to(f.flat()))
	if not f.awake: say("he does not wake a second time", "Cai is %.1f m off" % f.gap())

func _look() -> void:
	var p := f.flat(); var at := "%s at %s" % [f.id, xy(p)]; var hid: bool = f is Rival and (f as Rival).under; var flies := f is King and (f as King).height() > 0.3
	if not f.global_position.is_finite(): say("nowhere", at); return
	if f is King and f.busy > 0: skills[f.doing] = 1
	elif f.turn_ != last: last = f.turn_; if is_instance_valid(f.spell): skills[String(f.spell.name).get_slice("@", 0) if f is Rival else "great%d" % (f.greats % 8) if f.spell.great else f.skills[(f.turn_ - 1) % maxi(1, f.skills.size())]] = 1
	if not Land.EDGE.grow(0.1).has_point(p): say("outside the map", at)
	lap("in deep water or on rock", f.leapt.is_empty() and not flies and not Land.open(p.x, p.y), 5, at)
	lap("inside a thing", f.leapt.is_empty() and not flies and not hid and way.room(p) < 0.2, 10, at + ", room %.2f" % way.room(p))
	lap("not on the ground", f.leapt.is_empty() and not flies and absf(f.global_position.y - Land.floor_at(p.x, p.y)) > 0.4, 10, at + " by %.2f" % (f.global_position.y - Land.floor_at(p.x, p.y)))
	lap("not to be seen", not f.body.visible and not hid, 30, at)
	lap("inside Cai", f.leapt.is_empty() and not hid and not flies and p.distance_to(flat()) < f.wide * 0.3, 15, at)
	for b in w.herd.all: if not hid and not flies and not (f is Rival and b in (f as Rival).crew): lap("a creature inside him: " + b.name, b.leapt.is_empty() and f.leapt.is_empty() and b.at.distance_to(p) < (b.r + f.wide) * 0.5, 12, at)
	for q in w.folk: lap("inside a villager: " + q.who, not hid and not flies and Vector2(q.position.x, q.position.z).distance_to(p) < f.wide * 0.6, 10, at)
	where.append(p); if where.size() > 40: where.pop_front()
	var calm_ := f.awake and not f.gathers() and f.stun <= 0 and f.turning <= 0 and f.leapt.is_empty() and f.gap() > 6.5 and not h.down and not hid and not (f is Rival and (f as Rival).rooted); still = still + 1 if calm_ and where.size() > 1 and p.distance_to(where[-2]) < 0.05 else 0
	if still == 25: say("he stands still and does not come", "%s, Cai at %s, room %.2f, straight %s" % [at, xy(flat()), way.room(p), way.straight(p, flat(), f.girth())])
	if was_awake and not f.awake and not h.down: let_go += 1; if not real and not luring: say("he lets go in the middle of the fight", "%s, Cai at %s, home %s" % [at, xy(flat()), xy(f.home)])
	was_awake = f.awake
