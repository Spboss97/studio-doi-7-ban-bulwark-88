class_name StuckTrial
extends RefCounted
## Is there a place on this map where Cai gets stuck? godot --headless --fixed-fps 60 -- ket MAP.json [n=160] [bay] (all maps at once: python tuyen/thu-ket.py)
## 1. How wide is the way to the exit, to the king, to every creature, find and person? 2. He walks it with his own body, there and on to the exit. 3. He runs and dashes into every narrow corner; does he come out again?

const BODY := 0.28; const DT := 1 / 60.0      # the radius of his body (hero.gd)
const WIDE := [0.75, 0.6, 0.5, 0.42, 0.34, 0.30, BODY, 0.22]
var w: Node3D; var h: Hero; var way: Way; var out: PackedInt32Array; var tight: PackedInt32Array; var goal: Vector2; var bad := []; var notes := []

func flat() -> Vector2: return Vector2(h.global_position.x, h.global_position.z)
func put(p: Vector2) -> void: h.place(Vector3(p.x, 0, p.y))
func xy(p: Vector2) -> String: return "%.1f %.1f" % [p.x, p.y]

func run(world: Node3D) -> void:
	w = world; h = w.hero; way = Way.new().build(w.solids); for f in w.folk: way.block(Vector2(f.position.x, f.position.z), 0.3)      # a person who stands there shuts a way as a post does
	h.driven = true; h.set_physics_process(false); Spells.peace = true; w.herd.clear_all(); h.collision_mask |= 1; await w.get_tree().physics_frame; await w.get_tree().physics_frame
	var a := Vector2(w.plan.start[0], w.plan.start[1]); goal = Vector2(w.plan.exit[0], w.plan.exit[1]); out = way.spread(goal, 0.30); tight = way.spread(goal, BODY); var n := 160; var trap := OS.get_cmdline_user_args().has("bay"); for r: float in [0.30, BODY]: seen[r] = way.spread(a, r)
	for q in OS.get_cmdline_user_args(): if q.begins_with("n="): n = int(q.substr(2))
	var to := {"cửa ra": goal}; if w.plan.get("boss"): to["trùm"] = Vector2(w.plan.boss[0], w.plan.boss[1])
	for q in w.story.foes: to[q.name] = q.home if q.home is Vector2 else Vector2(q.home.x, q.home.y)
	for q in w.story.laid: to["%s %s" % [q[0], xy(Vector2(q[1], q[2]))]] = Vector2(q[1], q[2])
	for f in w.folk: to["người " + xy(Vector2(f.position.x, f.position.z))] = Vector2(f.position.x, f.position.z)
	var least := 9.0; var narrow := ""
	for k in to:
		var r := width(a, to[k], 1.25 if k != "cửa ra" else 0.6)
		if r < 0.30: bad.append("không tới được %s (%s), khe rộng nhất %.2f m" % [k, xy(to[k]), 2 * r])
		elif r < least: least = r; narrow = k
	var steps := 0; put(a)
	for k in to: if width(a, to[k], 1.25) >= 0.30: put(a); steps += _walk(to[k], k, 1.25); steps += _walk(goal, "cửa ra, từ " + k, 0.6)
	var tried := 0; var freed := 0; var l := corners(n)
	for i in l.size():
		var p: Vector2 = l[i]; put(p); tried += 1; if trap and i == 0: _shut(p)
		var dir := -way.out(p); if dir == Vector2.ZERO: dir = Vector2.RIGHT.rotated(i)
		for k in 150:      # into it, then about in it: eight ways as from the keys, a dash each second, once a blow that throws him
			if k % 30 == 0 and k > 0: dir = Vector2.from_angle(((i * 7 + k / 30 * 3) % 8) * PI / 4)
			if k % 60 == 0: h.facing = atan2(dir.x, dir.y); h.dash = 0.34
			if k == 100: h.shove = dir * 7.0
			h.step(dir, true, DT)
		h.dash = 0.0; h.shove = Vector2.ZERO; var here := flat(); if not Hero.dry(here): bad.append("rơi vào nước sâu ở %s" % xy(here)); continue
		var o := _escape(); if o == 1: freed += 1
		if o == 2: bad.append("kẹt ở %s (lao vào từ %s)" % [xy(here), xy(p)])
	for q in pockets(): notes.append("ô kín %.1f m2 ở %s" % [q[1], xy(q[0])])
	for q in bad.slice(0, 12): print("FAIL ", q)
	print("KET ", JSON.stringify({"map": w.key, "loi": bad.size(), "hep": snappedf(least * 2, 0.01), "hep_toi": narrow, "noi": to.size(), "buoc": steps, "goc": tried, "go": freed, "o_kin": notes})); w.get_tree().quit(int(not bad.is_empty()))

## The widest body (radius) that comes from a to within `near` of b.
func width(a: Vector2, b: Vector2, near: float) -> float:
	for r: float in WIDE:
		var far: PackedInt32Array = seen.get(r, PackedInt32Array()); if far.is_empty(): far = way.spread(a, r); seen[r] = far
		var n := int(near / Way.CELL)
		for j in range(-n, n + 1): for i in range(-n, n + 1):
			var p := b + Vector2(i, j) * Way.CELL; if p.distance_to(b) <= near and far[way.cell(p)] != Way.FAR: return r
	return 0.0
var seen := {}

func _shut(p: Vector2) -> void:      # the trial of this trial (bay): four walls round him that no way knows of; he must be reported
	for i in 4: var c := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = Vector3(2.6, 3, 0.4); c.shape = b; w.solids.add_child(c); var d := Vector2.from_angle(i * PI / 2) * 1.1; c.position = Vector3(p.x + d.x, 1, p.y + d.y); c.rotation.y = PI / 2 - i * PI / 2

func _walk(to: Vector2, what: String, near: float) -> int:      # he goes there by himself, and is not to stand still on the way
	var far := way.spread(to, 0.30); var n := 0; var still := 0; var tries := 0; var last := flat()
	if far[way.cell(to)] != 0 or near > 1.0: far = _near(to, near)
	var line := road(far); while flat().distance_to(to) > near:
		var me := flat(); while line.size() > 1 and (me.distance_to(line[0]) < 0.12 or way.straight(me, line[1], BODY + 0.02)): line.pop_front()
		if line.size() == 1 and me.distance_to(line[0]) < 0.25: line.clear()
		var q: Vector2 = line[0] if line else to
		h.step((q - me).normalized(), n % 300 < 220 and me.distance_to(to) > 2.0, DT); n += 1
		if n % 30 == 0: still = still + 1 if flat().distance_to(last) < 0.10 else 0; last = flat()
		if still > 3:
			tries += 1; still = 0; for k in 25: h.step(Vector2.from_angle(tries * 2.4), true, DT); line = road(far)      # what a player would do: a step to another side
			if tries > 4: bad.append("đi tới %s thì đứng lại ở %s" % [what, xy(flat())]); return n
		if n > 6000: bad.append("đi mãi không tới %s, đang ở %s" % [what, xy(flat())]); return n
	return n

func road(far: PackedInt32Array) -> Array:      # the whole way from here, spot by spot: whoever chooses anew at each step may waver before a pole
	var k := way.cell(flat()); var o := []; if far[k] == Way.FAR: for s: int in [1, -1, way.nx, -way.nx, way.nx + 1, way.nx - 1, -way.nx + 1, -way.nx - 1]: if k + s >= 0 and k + s < far.size() and far[k + s] < far[k]: k += s; o.append(way.spot(k)); break
	while far[k] > 0 and far[k] != Way.FAR:
		var m := k; for s: int in [1, -1, way.nx, -way.nx, way.nx + 1, way.nx - 1, -way.nx + 1, -way.nx - 1]: if k + s >= 0 and k + s < far.size() and far[k + s] < far[m]: m = k + s
		if m == k: break
		k = m; o.append(way.spot(k))
	return o

func _near(to: Vector2, near: float) -> PackedInt32Array:      # the way to the nearest spot beside a thing that he can reach
	var from: PackedInt32Array = seen[0.30]; var best := to; var d := 99.0; var n := int(near / Way.CELL)
	for j in range(-n, n + 1): for i in range(-n, n + 1):
		var p := to + Vector2(i, j) * Way.CELL; if from[way.cell(p)] != Way.FAR and p.distance_to(to) < d: d = p.distance_to(to); best = way.spot(way.cell(p))
	return way.spread(best, 0.30)

## Where he can be and it is narrow, spread over the map; the narrowest first.
func corners(n: int) -> Array:
	var l := []; var from: PackedInt32Array = seen[BODY]
	for k in from.size(): if from[k] != Way.FAR and way.land[k] < 0.5 and way.land[k] >= BODY: l.append([way.land[k] + 0.35 * fposmod(k * 0.618, 1.0), way.spot(k)])
	l.sort_custom(func(x, y): return x[0] < y[0]); var o := []
	for q in l: if o.size() < n and o.all(func(p): return p.distance_to(q[1]) > 0.8): o.append(q[1])
	return o

func _escape() -> int:      # 0: he walks away at once; 1: only after some trying; 2: not at all
	if _free(): return 0
	var from := flat()
	for t in 2: for i in 16:
		var d := Vector2.from_angle(i * PI / 8 * (1 if t == 0 else 3)); for k in 40: h.step(d, true, DT)
		if flat().distance_to(from) > 0.3 and _free(): return 1
	return 2
func _free() -> bool:      # does he come three metres nearer to the exit, or to it?
	var c := _steps(flat()); if c == Way.FAR: return false
	var aim := maxi(0, c - 10); var n := 0
	var line := road(out if out[way.cell(flat())] != Way.FAR else tight); while n < 420:
		var me := flat(); if _steps(me) <= aim or me.distance_to(goal) < 0.8: return true
		while line.size() > 1 and (me.distance_to(line[0]) < 0.12 or way.straight(me, line[1], BODY + 0.02)): line.pop_front()
		if line.is_empty(): return false
		var q: Vector2 = line[0]
		h.step((q - me).normalized(), true, DT); n += 1
	return false
func _steps(p: Vector2) -> int:
	var k := way.cell(p); var b: int = tight[k]
	if b == Way.FAR: for s: int in [1, -1, way.nx, -way.nx]: if k + s >= 0 and k + s < tight.size(): b = mini(b, tight[k + s])
	return b

func pockets() -> Array:      # ground on which he could stand but to which no way leads
	var from: PackedInt32Array = seen[BODY]; var done := {}; var o := []
	for k in from.size():
		if done.has(k) or from[k] != Way.FAR or way.land[k] < 0.30: continue
		var todo := [k]; done[k] = 1; var n := 0; var mid := Vector2.ZERO
		while todo:
			var c: int = todo.pop_back(); n += 1; mid += way.spot(c)
			for s: int in [1, -1, way.nx, -way.nx]: var m := c + s; if m >= 0 and m < from.size() and not done.has(m) and from[m] == Way.FAR and way.land[m] >= 0.30: done[m] = 1; todo.append(m)
		if n * Way.CELL * Way.CELL >= 1.5: o.append([mid / n, n * Way.CELL * Way.CELL])
	return o
