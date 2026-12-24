class_name Duo extends Node3D
## Mari helps the wounded Cai up, leads him to a chair and seats him (nan/diu.py). Both bodies are placed by this node, so their hands stay on each other.
## var d := Duo.new(); parent.add_child(d); d.lead(cai, mari, Vector2(x, z), facing, {"at": seat, "turn": its front}); await d.done
## cai and mari are Actors that nobody else moves. He starts sitting on the ground: at is where his feet are, facing as he looks. His hands must be empty.
signal done
signal began(part: String)      # "diu_day", "diu_di", "diu_ngoi"
const BENDS := [0.3, 0.42, 0.6, 0.9, 1.3]      # metres: how sharply they may turn
const ROOM := 0.52      # so far from the middle of the chair they keep
const LAST := 0.16      # a gesture fades out over this
var cai: Actor; var mari: Actor; var part := ""; var t := 0.0; var road := []; var long := 0.0; var turns := 1; var seat := {}; var ground := Callable()      # ground: (x, z) -> height; flat if not given

static func forward(a: float) -> Vector2: return Vector2(sin(a), cos(a))

func lead(cai_: Actor, mari_: Actor, at: Vector2, facing: float, chair: Dictionary, ground_ := Callable()) -> void:
	cai = cai_; mari = mari_; seat = chair; ground = ground_
	var before: float = cai.body.meta.sit.diu_ngoi; road = round_(at, facing, chair.at + forward(chair.turn) * before, chair.turn, chair.at); long = 0.0
	for q in road: long += q[0]
	turns = maxi(1, roundi(long / stride())); _put(at, facing); _both("diu_day"); cai.settle(); mari.settle()

func stride() -> float: return float(cai.body.meta.speed.diu_di) * cai.player.get_animation("diu_di").length

func _both(n: String) -> void:
	part = n; t = 0.0; began.emit(n)
	for a: Actor in [cai, mari]:
		if n == "diu_di": a.hold(n, 0.05)
		else: a.play(n)

func _process(dt: float) -> void:
	if part == "": return
	t += dt; var whole := cai.player.get_animation("diu_di").length * turns
	match part:
		"diu_day":
			if t >= cai.length_of(part) - LAST: _both("diu_di")
		"diu_di":
			var q := along(minf(t / whole, 1.0) * long); _put(q[0], q[1])
			if t >= whole: _both("diu_ngoi"); cai.rests(float(cai.body.meta.sit.diu_ngoi) + 0.21, 0.98)
		"diu_ngoi":
			if t >= 0.4 and cai.held == "diu_di": cai.hold("dau_ngoi", 0.0); mari.hold("", 0.3)
			if t >= cai.length_of(part): part = ""; done.emit()

func _put(p: Vector2, turn: float) -> void:
	var d: Array = cai.body.meta.duo; var q := p + Vector2(d[0], d[2]).rotated(-turn)
	for a in [[cai, p], [mari, q]]: a[0].position = Vector3(a[1].x, ground.call(a[1].x, a[1].y) if ground.is_valid() else 0.0, a[1].y); a[0].rotation = Vector3(0, turn, 0)

## The place and the facing after so many metres.
func along(s: float) -> Array:
	for q in road:
		if s <= q[0] or q == road[-1]: return _on(q, minf(s, q[0]))
		s -= q[0]
	return [Vector2.ZERO, 0.0]
static func _on(q: Array, s: float) -> Array:      # q: [length, from, facing, bend: 1 / radius, more than nothing to the left]
	if absf(q[3]) < 1e-6: return [q[1] + forward(q[2]) * s, q[2]]
	var a: float = q[2] + s * q[3]; return [q[1] + Vector2(-cos(a) + cos(q[2]), sin(a) - sin(q[2])) / q[3], a]

## The shortest way on which neither of them walks into the chair.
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

## Its length, and a hundred metres more if it goes too near the chair.
func _cost(w: Array, chair: Vector2) -> float:
	var d: Array = cai.body.meta.duo; var sum := 0.0; var near := INF
	for q: Array in w:
		sum += q[0]
		for i in ceili(q[0] / 0.08) + 1: var o := _on(q, minf(i * 0.08, q[0])); near = minf(near, minf(o[0].distance_to(chair), (o[0] + Vector2(d[0], d[2]).rotated(-o[1])).distance_to(chair)))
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
