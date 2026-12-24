class_name Duo extends Node3D
## Mari tries to lift the wounded Cai alone, slips, and calls; Carys, her aunt, comes running; they count to three, lift him together, lead him to a chair and seat him (nan/diu.py).
## All three bodies are placed by this node, so their hands stay on each other.
## var d := Duo.new(); parent.add_child(d); d.says.connect(...); d.lead(cai, mari, Vector2(x, z), facing, {"at": seat, "turn": its front}, ground, carys, from); await d.done
## cai, mari and carys are Actors that nobody else moves. He starts sitting on the ground: at is where his feet are, facing as he looks. He may hold his spear, or nothing.
## carys: may be left out, then she is made here (d.carys). from: where she comes running from; left out: 7 m behind them.
signal done
signal began(part: String)      # "diu_thu", "diu_cho", "diu_den", "diu_day", "diu_di", "diu_ngoi"
signal says(who: String, words: String)
const LINES := {      # part -> [second, who, words]. The lips of both women move at these moments
	"diu_thu": [[0.2, "mari", "Đứng lên nào, anh. Em đỡ."], [3.9, "mari", "Nặng quá... Anh ơi, đừng ngủ lại!"], [5.5, "mari", "Dì ơi! Dì Carys! Giúp con với!"]],
	"diu_den": [[0.5, "carys", "Buông tay ra kẻo gãy lưng đấy, con bé này. Sang bên kia đi."], [4.2, "carys", "Đếm đi Mari. Con đếm giỏi mà."]],
	"diu_day": [[0.35, "mari", "Một... hai... ba!"]],
	"diu_di": [[1.4, "carys", "Giỏi lắm. Giờ thì đi, từng bước một. Bà đang chờ."]]}
const BENDS := [0.42, 0.6, 0.9, 1.3, 2.0, 3.0]      # metres: how sharply they may turn
const ROOM := 0.52      # so far from the middle of the chair they keep
const SWINGS := {"cai": {"R": [0.06, 0.28]}, "mari": {"R": [0.40, 0.66], "L": [0.90, 1.16]}, "carys": {"R": [0.40, 0.66], "L": [0.90, 1.16]}}      # parts of diu_di in which a foot is in the air (nan/diu.py). His left foot is dragged
const LAST := 0.16      # a gesture fades out over this
const HEARS := 6.2      # second of diu_thu at which Carys starts to run
const SLOW := 1.1      # metres before the end she stops running and walks
var cai: Actor; var mari: Actor; var carys: Actor; var first := "diu_thu"      # "diu_day": without the first try, Carys is there already
var part := ""; var t := 0.0; var road := []; var long := 0.0; var turns := 1; var seat := {}; var ground := Callable()      # ground: (x, z) -> height; flat if not given
var way := []; var way_long := 0.0; var gone := 0.0; var pace_ := 0.0; var runs := false; var said := 0; var plants := {}

static func forward(a: float) -> Vector2: return Vector2(sin(a), cos(a))

## Carys as soon as her body can do it, till then a village woman in her place.
static func aunt() -> Actor:
	for n in ["carys", "carys_tam"]:
		if ResourceLoader.exists("res://nhan-vat/%s.res" % n): var a := Actor.make(n); if a.player.has_animation("diu_day"): return a; a.free()
	return null

func lead(cai_: Actor, mari_: Actor, at: Vector2, facing: float, chair: Dictionary, ground_ := Callable(), carys_: Actor = null, from := Vector2.INF) -> void:
	cai = cai_; mari = mari_; carys = carys_; seat = chair; ground = ground_
	if carys == null: carys = aunt(); add_child(carys)
	var before: float = cai.body.meta.sit.diu_ngoi; road = round_(at, facing, chair.at + forward(chair.turn) * before, chair.turn, chair.at); long = 0.0
	for q in road: long += q[0]
	for q in [[cai, "cai"], [mari, "mari"], [carys, "carys"]]:
		var p: Plant = q[0].skel.get_node_or_null("Plant")
		if p == null: p = Plant.new(); p.name = "Plant"; q[0].skel.add_child(p); q[0].skel.move_child(p, 0)      # before the cloth, so that skirts see the legs
		plants[q[1]] = p
	turns = maxi(1, roundi(long / stride())); runs = false; gone = 0.0; way = []; _put(at, facing)
	if first in ["diu_thu", "diu_cho"]:
		if from == Vector2.INF: from = at - forward(facing) * 7.0 - forward(facing + PI / 2) * 1.5
		way = _way_of_hers(from, at, facing); way_long = 0.0
		for q in way: way_long += q[0]
		_place(carys, from, way[0][2]); carys.hold("")
	_all(first); for a: Actor in [cai, mari, carys]: a.settle()

func stride() -> float: return float(cai.body.meta.speed.diu_di) * cai.player.get_animation("diu_di").length

func _all(n: String) -> void:
	part = n; t = 0.0; said = 0; began.emit(n)
	for a: Actor in [cai, mari, carys]:
		if a == carys and n in ["diu_thu", "diu_cho"]: continue      # she is not here yet
		if n in ["diu_di", "diu_cho"]: a.hold(n, 0.05)
		else: a.play(n)

func _process(dt: float) -> void:
	if part == "": return
	t += dt; var whole := cai.player.get_animation("diu_di").length * turns; var lines: Array = LINES.get(part, [])
	while said < lines.size() and t >= lines[said][0]: said += 1; says.emit(lines[said - 1][1], lines[said - 1][2])
	match part:
		"diu_thu":
			if t >= HEARS: _run(dt)
			if t >= cai.length_of(part) - LAST: _all("diu_cho")
		"diu_cho":
			if _run(dt): carys.hold("", 0.12); _all("diu_den")
		"diu_den":
			if t >= 1.6 and carys.held != "diu_cho": carys.hold("diu_cho", 0.0)      # under the gestures lies the same kneeling, so that nobody rises between two of them
			if t >= cai.length_of(part) - LAST: _all("diu_day")
		"diu_day":
			if t >= cai.length_of(part) - LAST: _all("diu_di")
		"diu_di":
			var q := along(road, minf(t / whole, 1.0) * long); _put(q[0], q[1]); _feet(whole)
			if t >= whole:
				for n in plants: plants[n].push = {}
				_all("diu_ngoi"); cai.rests(float(cai.body.meta.sit.diu_ngoi) + 0.21, 0.98)
		"diu_ngoi":
			if t >= 0.4 and cai.held == "diu_di": cai.hold("dau_ngoi", 0.0); mari.hold("", 0.3); carys.hold("", 0.3)
			if t >= cai.length_of(part): part = ""; done.emit()

## On a bend whoever walks on the outside goes further than the steps of the move: each planted foot is kept where it was set down.
func _feet(whole: float) -> void:
	for n: String in plants:
		var side := {"cai": Vector2.ZERO, "mari": _mari(), "carys": _carys()}[n] as Vector2; var out := {}
		for S: String in SWINGS[n]:
			var one := whole / turns; var a: float = SWINGS[n][S][0] * one; var b: float = SWINGS[n][S][1] * one; var i := floorf((t - a) / one); var up := a + i * one; var land := b + i * one      # the last swing that has begun
			var q := _kept(side, S, land, up + one, whole, t)
			if t < land: var x := _kept(side, S, land - one, up, whole, up); var y := _kept(side, S, land, up + one, whole, land); var k := smoothstep(0.0, 1.0, (t - up) / (land - up)); q = [x[0].lerp(y[0], k), lerpf(x[1], y[1], k)]
			out[S] = q if t < whole else [Vector3.ZERO, 0.0]
		plants[n].push = out

## How far a foot planted from one moment to another must be moved at the moment u, seen from its body.
func _kept(side: Vector2, S: String, from: float, to: float, whole: float, u: float) -> Array:
	var mid := (from + to) / 2; var fix := 0.0 if from <= 0.0 else whole if to >= whole else mid; var speed := stride() * turns / whole; u = clampf(u, 0.0, whole)
	var foot := func(x: float) -> Vector2: return Vector2(0.14 if S == "L" else -0.13, (0.105 if side == Vector2.ZERO else 0.055) - speed * (x - mid))      # the ball of the foot, in the middle of its stand
	var now := along(road, u / whole * long); var then := along(road, fix / whole * long); var turn: float = then[1] - now[1]
	var p: Vector2 = then[0] + (side + foot.call(fix)).rotated(-then[1]); var e: Vector2 = (p - now[0]).rotated(now[1]) - side - foot.call(u); return [Vector3(e.x, 0, e.y), wrapf(turn, -PI, PI)]

## Carys on her way to them; true when she is there.
func _run(dt: float) -> bool:
	var left := way_long - gone
	if left <= 0.0: return true
	var fast := left > SLOW
	if not runs: runs = true; pace_ = 0.0; carys.hold("diu_chay" if fast else "walk", 0.25)
	elif not fast and carys.held == "diu_chay": carys.hold("walk", 0.25)
	pace_ = move_toward(pace_, carys.speed_of("diu_chay" if fast else "walk"), dt * 7.0); gone = minf(gone + pace_ * dt, way_long); var q := along(way, gone); _place(carys, q[0], q[1]); return gone >= way_long

func _place(a: Actor, p: Vector2, turn: float) -> void: a.position = Vector3(p.x, ground.call(p.x, p.y) if ground.is_valid() else 0.0, p.y); a.rotation = Vector3(0, turn, 0)

## Where the two women stand, seen from him: Mari on his left, Carys on his right.
func _mari() -> Vector2: var d: Array = cai.body.meta.duo; return Vector2(d[0], d[2])
func _carys() -> Vector2: var d: Array = carys.body.meta.duo; return -Vector2(d[0], d[2])

func _put(p: Vector2, turn: float) -> void:
	_place(cai, p, turn); _place(mari, p + _mari().rotated(-turn), turn)
	if part not in ["diu_thu", "diu_cho"]: _place(carys, p + _carys().rotated(-turn), turn)

## Her way: she comes up behind his right side and does not step on anybody.
func _way_of_hers(from: Vector2, at: Vector2, facing: float) -> Array:
	var to := at + _carys().rotated(-facing); var best := []; var least := INF; var them := [at - forward(facing) * 0.5, at + Vector2(0.47, -0.4).rotated(-facing)]
	for r: float in [0.5, 0.8, 1.2]:
		for i in 8:
			for w: Array in ways(from, i * TAU / 8, to, facing, r):
				var cost := 0.0; var near := INF
				for q: Array in w:
					cost += q[0]
					for k in ceili(q[0] / 0.1) + 1: var o: Vector2 = _on(q, minf(k * 0.1, q[0]))[0]; if o.distance_to(to) > 0.25: for m: Vector2 in them: near = minf(near, o.distance_to(m))
				if near < 0.55: cost += 100.0 + (0.55 - near) * 100.0
				if cost < least: least = cost; best = w
	return best

## The place and the facing after so many metres.
static func along(way_: Array, s: float) -> Array:
	for q in way_:
		if s <= q[0] or q == way_[-1]: return _on(q, minf(s, q[0]))
		s -= q[0]
	return [Vector2.ZERO, 0.0]
static func _on(q: Array, s: float) -> Array:      # q: [length, from, facing, bend: 1 / radius, more than nothing to the left]
	if absf(q[3]) < 1e-6: return [q[1] + forward(q[2]) * s, q[2]]
	var a: float = q[2] + s * q[3]; return [q[1] + Vector2(-cos(a) + cos(q[2]), sin(a) - sin(q[2])) / q[3], a]

## The shortest way on which none of the three walks into the chair.
func round_(a: Vector2, fa: float, b: Vector2, fb: float, chair: Vector2) -> Array:
	var best := []; var least := INF
	for r: float in BENDS:
		for w: Array in ways(a, fa, b, fb, r):
			var cost := _cost(w, chair)
			if cost < least: least = cost; best = w
	if least < 100.0: return best
	for i in 12:      # the chair stands between: they go round it
		for g: float in [1.0, -1.0]:
			var side := i * TAU / 12; var v := chair + forward(side) * 1.6; var turn := side + g * PI / 2
			for r: float in [0.42, 0.9]:
				var one := []; var c1 := INF; var two := []; var c2 := INF
				for w: Array in ways(a, fa, v, turn, r):
					var c := _cost(w, chair)
					if c < c1: c1 = c; one = w
				if c1 >= least: continue
				for w: Array in ways(v, turn, b, fb, r):
					var c := _cost(w, chair)
					if c < c2: c2 = c; two = w
				if c1 + c2 < least: least = c1 + c2; best = one + two
	return best

## Its length, more for sharp bends, and a hundred metres more if it goes too near the chair.
func _cost(w: Array, chair: Vector2) -> float:
	var sum := 0.0; var near := INF; var beside := [Vector2.ZERO, _mari(), _carys()]
	for q: Array in w:
		sum += q[0] * (1.0 + 0.4 * absf(q[3]))      # a wide bend is easier for three abreast
		for i in ceili(q[0] / 0.08) + 1: var o := _on(q, minf(i * 0.08, q[0])); for b: Vector2 in beside: near = minf(near, (o[0] + b.rotated(-o[1])).distance_to(chair))
	return sum + (100.0 + (ROOM - near) * 100.0 if near < ROOM else 0.0)

## The four ways of an arc, a straight line and an arc that start and end with the right facing.
static func ways(a: Vector2, fa: float, b: Vector2, fb: float, r: float) -> Array:
	var all := []
	for g: float in [1.0, -1.0]:
		for h: float in [1.0, -1.0]:
			var ca := a + Vector2(cos(fa), -sin(fa)) * r * g; var cb := b + Vector2(cos(fb), -sin(fb)) * r * h; var d := cb - ca; var l := d.length(); var f := atan2(d.x, d.y)
			if g != h:
				if l < 2 * r: continue
				f += g * asin(2 * r / l); l = sqrt(l * l - 4 * r * r)
			var one := fposmod(g * (f - fa), TAU); var two := fposmod(h * (fb - f), TAU)
			if one > TAU - 1e-4: one = 0.0
			if two > TAU - 1e-4: two = 0.0
			var w := [[one * r, a, fa, g / r]]; var m := _on(w[0], one * r); w.append([l, m[0], f, 0.0]); w.append([two * r, m[0] + forward(f) * l, f, h / r]); all.append(w)
	return all
