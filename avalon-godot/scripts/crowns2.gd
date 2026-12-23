class_name Crowns2
extends Crowns
## The fifth to the eighth great spell of each king: those of his second act. Harder than the first four, never blinder: what is to come is always shown.
## New here: what pulls and pushes (pull), fire that stays (pool), an order that is shown first and struck afterwards, ground that is safe because it has burnt already.

const LATE := ["graves", "antlers", "spring", "hunt", "undertow", "fares", "faces", "fog", "order", "walls", "ruin", "candles", "flood", "fangs", "spawn", "hymn", "pages", "wax", "tithe", "doom", "skates", "hailstorm", "lattice", "plates", "chain", "bellows", "sword", "skyfall", "shades", "blades", "nest", "wake", "vents", "square", "cinder", "last"]
var pulls := []      # [from second, to second, where to, metres a second; below 0: away from there]

static func of(spell: String, from: Vector3, to: Vector3) -> Crowns: var s := Crowns2.new(); s._set_up(from, to); s.name = spell; s._late(spell); return s

func scrub(x: float) -> void:
	var dt := clampf(x - age, 0.0, 0.1); super.scrub(x)
	for q in pulls: if age > float(q[0]) and age < float(q[1]) and dt > 0: for w in prey: if is_instance_valid(w) and w is Hero and w.safe <= 0:
		var d: Vector3 = (q[2] - w.global_position) * Vector3(1, 0, 1); if d.length() > 0.5: w.shove = Vector2(d.x, d.z).normalized() * float(q[3])
func pull(a: float, b: float, to: Vector3, v: float, el: String) -> void:
	pulls.append([a, b, to, v]); span = maxf(span, b); ground(15 if v > 0 else 12, to, 6.5, a, b - a, {el = el}); sparks(1, 2 if v > 0 else 0, to + DIN, 128, a, b - a, {el = el, radius = 6.0, whirl = 1.5, late = (b - a) * 0.6, speed = 6.0, grav = 0.0, cone = 1.5, grow = Vector2(0.07, 0.03), stretch = 1.6})
func stain(el: String, q: Vector3, r: float, a: float, d: float, n := 0.3) -> void:      # it stays and bites twice a second
	ground(6 if el != "lua" else 9, q, r * 1.15, a, d, {el = el}); ground(17, q, r * 1.1, a, d, {el = el, env = Vector2(0.05, 0.15)}); sparks(8 if el == "lua" else 7, 6, down(q) + Vector3(0, 0.1, 0), 20, a, d, {el = el, radius = r * 0.7, rise = 0.8, grav = 0.0, late = d * 0.7, grow = Vector2(0.10, 0.06)}); for i in int(d / 0.5): blow("ring", down(q), r * 0.92, a + 0.45 + 0.5 * i, {el = el, n = n, slow = el == "doc"})
func star(el: String, q: Vector3, b: float, arms: int, half: float, long: float, a: float, wait: float, o := {}) -> void: for i in arms: strip(el, q, b + i * PI / arms, half, long, a, wait, o)      # lanes through one point

func _late(spell: String) -> void:
	var side := aim + PI / 2; var g := 1.0 if fposmod(seed_, 2.0) < 1.0 else -1.0
	match spell:
		# ---- 1 the stag
		"graves":      # stones come up, and each breaks open crosswise in its turn
			omen("la", W, true)
			for i in 6: var q := off(p, [0.0, 2.6, 2.6, 2.6, 2.6, 2.6][i], aim + 0.4 + i * TAU / 5); var a := W + 0.42 * i; prop("hq-da", q, 0.08 * i, a, {el = "la", rise = 1.0, scale = 2.0, turn = i * 1.7, melt = 0.08}); disc("la", q, 1.0, a, minf(a, 1.2), {n = 0.9}); for j in 2: strip("la", q, aim + j * PI / 2 + 0.4 * i, 0.32, 3.4, a + 0.12, minf(a, 1.1), {n = 0.7, slow = true})
		"antlers":      # a hedge of horns comes across, and back: step into where it has been
			omen("la", W, true)
			for k in 2: for i in 7: var a := W + 0.26 * i + 2.45 * k; var q := off(p, (i - 3) * 1.15 * g * (1 if k == 0 else -1), side); strip("la", q, aim, 0.54, 5.6, a, minf(W + 0.12 * i, 1.3) if k == 0 else 1.05, {n = 0.9, bare = true}); for j in 4: prop("hq-gai", off(q, -4.2 + 2.8 * j, aim), a + 0.02 * j, 0.75, {el = "la", rise = 1.2, scale = 1.5, turn = i + j * 1.3})
		"spring":      # it flowers outward from under you, and closes again
			omen("la", W, true); var rs := [[0.0, 1], [2.0, 6], [3.8, 10], [2.0, 6], [0.0, 1]]
			for k in 5: var a: float = W + [0.0, 0.8, 1.6, 2.7, 3.6][k]; var n: int = rs[k][1]; for i in n: var q := off(p, rs[k][0], i * TAU / n + 0.3 * k); ground(16, q, 1.25, a - 0.1, 1.0, {el = "la", arg = 6.0}); disc("la", q, 1.12 if n > 1 else 1.45, a, W if k == 0 else 0.95, {bare = true, n = 0.85}); if i % 2 == 0: impact("la", q, 0.8, a)
		"hunt":      # hooves behind you, horns before you
			omen("la", W, true)
			for i in 8: var at := W - 0.82 + 0.52 * i; var b: float = aim + g * i * 1.1; then(at, func(q: Vector3) -> void: if i % 2: strip("la", q, b, 0.50, 5.0, at + 0.82, 0.82, {n = 0.8}) else: disc("la", q, 1.05, at + 0.82, 0.82, {n = 0.8, slow = true}))
		# ---- 2 the ferryman
		"undertow":      # the river draws you to him; when it lets go, be far; when it throws you, be near
			omen("nuoc", W, true); strip("nuoc", p, side, 0.9, 5.5, W, W, {slow = true}); pull(W + 0.2, W + 2.4, m, 1.35, "nuoc"); disc("nuoc", m, 3.0, W + 2.6, 1.7, {big = true}); band("hon", m, 2.6, 7.5, W + 4.2, 1.5, {slow = true}); for i in 8: impact("hon", off(m, 4.5, i * TAU / 8), 0.85, W + 4.2 + 0.02 * i)
		"fares":      # boats go by in their lanes, there and back
			omen("hon", W, true)
			for k in 4: for i in range(-3, 4): if posmod(i, 2) == k % 2: var q := off(p, i * 1.15, aim); var a := W + 1.0 * k; var b := side if (i + k) % 4 < 2 else side + PI; strip("hon", q, b, 0.60, 6.0, a, W if k == 0 else 0.95, {bare = true, n = 0.85}); prop("hq-thuyen", off(q, -5.4, b), a - 0.15, 0.95, {el = "hon", to = off(q, 5.4, b), quick = 0.7, turn = turn_of(b), scale = 0.9, melt = 0.2, power = 2.4})
		"faces":      # three faces turn and pour out souls
			omen("hon", W, true)
			for k in 3: var q := off(p, 3.4, aim + 0.5 + k * TAU / 3); prop_soul(q + DIN, 0.1, W + 3.6, 1.1); for i in 7: hail("soul", q, aim + 0.5 + k * TAU / 3 + PI + g * (i - 3) * 0.33, W + 0.42 * i, {el = "hon", speed = 0.62, life = 2.2, n = 0.7})
			disc("hon", p, 1.3, W, W)
		"fog":      # one lantern goes through the fog, and only its light is safe
			omen("hon", W, true); var q := off(p, 1.5, side * 1.0 if g > 0 else side + PI); var b := aim + PI / 2 * g
			for k in 6: var a := W + 1.05 * k; var wait := W if k == 0 else 1.05; band("hon", q, 1.45, 8.5, a, wait, {n = 0.8, slow = true}); haven(q, 1.35, a, wait); prop("hq-thuyen", q - Vector3(0, 0.1, 0), a - wait, wait + 0.3, {el = "hon", to = q, turn = turn_of(b), scale = 0.55, bob = 0.05, melt = 0.2, power = 2.4}); b += g * [0.9, 0.9, -1.2, -1.2, 0.8, 0.0][k]; q = off(q, 1.85, b)
		# ---- 3 the knight of stone
		"order":      # four stones light up one after another; then the ground breaks everywhere but there, in the same order
			omen("da", W, true); var way_: Array = [0, 1, 3, 2] if g > 0 else [2, 1, 3, 0]; var c := []; for i in 4: c.append(off(p, 2.0, aim + PI / 4 + i * PI / 2))
			for k in 4: var q: Vector3 = c[way_[k]]; ground(4, q, 1.3, 0.05 + 0.42 * k, 0.55, {el = "thanh", arg = 4.0, power = 2.0}); prop("hq-da", q + Vector3(0, 1.4, 0), 0.05 + 0.42 * k, 0.6, {el = "thanh", scale = 0.8, spin = 4.0, power = 2.6, melt = 0.3})
			disc("da", p, 0.9, W, W, {n = 0.7})
			for k in 4: var a := W + 1.75 + 1.35 * k; var q: Vector3 = c[way_[k]]; band("da", q, 1.45, 7.5, a, 0.95, {n = 1.0}); for i in 6: impact("da", off(q, 3.0, i * TAU / 6 + k), 0.9, a + 0.02 * i)
		"walls":      # two walls come in from the sides; and the way that is left is struck half by half
			omen("da", W, true)
			for k in 3: for s: float in [-1.0, 1.0]: var q := off(p, s * (4.6 - 1.25 * k), side); var a := W + 0.75 * k; strip("da", q, aim, 0.66, 6.0, a, W if k == 0 else 0.75, {n = 0.9}); for j in 3: prop("hq-cong", off(q, -3.4 + 3.4 * j, aim), a - 0.12, 0.7, {el = "lua", rise = 1.0, quick = 0.15, turn = turn_of(aim) + PI / 2, scale = 0.85, melt = 0.25})
			for k in 3: var a := W + 2.6 + 1.1 * k; var q := off(p, (2.4 if k % 2 == 0 else -2.4) * g - (0.25 if k == 0 else 0.0) * g, aim); strip("da", q, side, 2.45, 5.2, a, 1.05, {n = 1.0, bare = true}); for i in 5: impact("da", off(q, (i - 2) * 1.7, side), 1.0, a + 0.03 * i)
		"ruin":      # the castle comes down stone by stone
			omen("da", W, true)
			for i in 16: var a := W + 0.20 * i; var r := 0.0 if i % 5 == 0 else 1.4 + fposmod(i * 1.73 + seed_, 3.4); var q := off(p, r, i * 2.4 + seed_); disc("da", q, 0.95, a, minf(a, 1.1), {n = 0.8}); prop("hq-da", q, a - 0.34, 0.9, {el = "da", fall = 8.0, quick = 0.34, scale = 1.5 + 0.3 * (i % 3), melt = 0.4, turn = i * 1.3})
			disc("da", p, 2.1, W + 4.0, 1.4, {big = true})
		"candles":      # nine candles go out one after another round him; the tenth stands at his feet
			omen("da", W, true)
			for i in 9: var b := aim + g * (0.35 + i * TAU / 9); var a := W + 0.24 * i; prop("hq-da", off(m, 4.4, b), 0.05 * i, a, {el = "lua", rise = 1.0, scale = 0.7, power = 2.6, melt = 0.1}); shape(2, 4, off(m, 4.4, b) + Vector3(0, 0.9, 0), Vector4(0.15, 0, 0, 0), 0.05 * i, a - 0.05 * i, {el = "lua", power = 1.6}); slice("da", b, 0.35, 6.4, a, minf(a, 1.05), {n = 0.85})
			var home := off(m, 2.1, aim + g * 1.2); band("lua", home, 1.45, 9.0, W + 4.2, 1.9, {n = 1.2}); haven(home, 1.35, W + 4.2, 1.9)
		# ---- 4 the serpent
		"flood":      # every step you stood on stays poisoned
			omen("doc", W, true)
			for i in 6: var at := W - 0.8 + 0.68 * i; then(at, func(q: Vector3) -> void: disc("doc", q, 1.15, at + 0.8, 0.8, {n = 0.7}); stain("doc", q, 1.15, at + 0.85, 3.0))
		"fangs":      # the jaw before him, then to both sides, then the throat
			omen("doc", W, true); slice("doc", aim, 1.05, 6.2, W, W, {n = 1.1}); jaws(off(m, 3.0, aim) + DIN, 2.6, W, "doc")
			for s: float in [-1.0, 1.0]: slice("doc", aim + s * 1.95, 0.95, 6.2, W + 1.3, 1.25, {n = 1.0}); jaws(off(m, 3.0, aim + s * 1.95) + DIN, 2.0, W + 1.3, "doc")
			slice("doc", aim, 0.62, 7.0, W + 2.5, 1.15); disc("doc", m, 2.4, W + 3.6, 1.1, {big = true}); for i in 6: impact("doc", off(m, 1.6 + 0.9 * i, aim), 0.7, W + 2.5 + 0.03 * i)
		"spawn":      # her young swim in curves
			omen("doc", W, true); disc("doc", p, 1.0, W, W)
			for k in 4: for i in 6: hail("glob", m, aim + (i - 2.5) * 0.42 - (0.55 if k % 2 == 0 else -0.55) * g, W + 0.75 * k, {el = "doc", speed = 0.62, life = 2.6, bend = (0.42 if k % 2 == 0 else -0.42) * g, n = 0.65})
		"hymn":      # the drowned bell: near, far, between; listen where it does not sound
			omen("doc", W, true); prop("hq-chuong", m + Vector3(0, 3.2, 0), 0.1, W + 4.4, {el = "doc", swing = 0.5, scale = 1.5, melt = 0.15, power = 2.4}); var z := [[0.0, 2.1], [2.1, 4.2], [4.2, 7.0]]
			for k in 5:
				var a := W + 1.05 * k; for j in 3: if j != ([0, 1, 2, 1, 0] if g > 0 else [2, 1, 0, 1, 2])[k]: band("doc", m, z[j][0], z[j][1], a, W if k == 0 else 1.0, {n = 0.8, slow = true})
				ground(12, m, 7.0, a, 0.7, {el = "doc"})
		# ---- 5 the red abbot
		"pages":      # lines are written over the ground; at the end every line burns once more
			omen("mau", W, true); var all := []
			for i in 8: var q := off(p, 0.0 if i == 0 else fposmod(i * 1.37 + seed_, 2.6), i * 2.4 + seed_); var b := aim + i * 1.13 + 0.3; var a := W + 0.36 * i; all.append([q, b]); strip("mau", q, b, 0.27, 6.5, a, minf(a, 1.0), {n = 0.7}); ground(1, q, Vector2(0.27, 6.5), a + 0.1, W + 4.4 - a, {el = "mau", turn = turn_of(b), power = 0.35, env = Vector2(0.05, 0.05)})
			for e in all: blow("lane", down(e[0]), 0.27, W + 4.5, {el = "mau", turn = turn_of(e[1]), long = 6.5, n = 1.1}); ground(14, e[0], Vector2(0.45, 6.5), W + 4.5, 0.8, {el = "mau", turn = turn_of(e[1])})
			jolt(W + 4.5, 0.6)
		"wax":      # hot wax closes round you: find the door while it is open
			omen("mau", W, true); var b := aim + g * 1.9
			for k in 3:
				var a := W + 1.5 * k; var q := off(p, 3.6, b) if k == 1 else p
				band("mau", q, 1.3, 3.0, a, W if k == 0 else 1.4, {gate = Vector2(turn_of(b + PI * (k % 2)), 0.55), n = 0.7, slow = true}); disc("mau", q, 1.35, a + 0.75, 1.45 if k else 1.7, {big = k == 2})
				for i in 10: var y := turn_of(b + PI * (k % 2)) + 0.75 + i * (TAU - 1.5) / 9.0; prop("hq-so", down(q + Vector3(sin(y), 0, cos(y)) * 2.1), a + 0.01 * i, 1.2, {el = "mau", rise = 0.8, scale = 1.1, turn = y})
		"tithe":      # the light gives less each time, and at last it takes
			omen("mau", W, true); var q := off(p, 1.7, side if g > 0 else side + PI)
			for k in 3: var r: float = [1.9, 1.4, 0.95][k]; var a := W + 1.1 * k; band("mau", q, r, 8.0, a, W if k == 0 else 1.05, {n = 0.8}); haven(q, r * 0.95, a, W if k == 0 else 1.05); for i in 7: impact("mau", off(q, 3.2, i * TAU / 7 + k), 0.8, a + 0.02 * i)
			disc("mau", q, 2.3, W + 3.7, 1.4, {big = true, n = 1.3}); prop("hq-thap_tu", q, W + 3.5, 1.3, {el = "mau", fall = 6.0, quick = 0.2, scale = 2.2, turn = turn_of(aim) + PI, melt = 0.35, power = 2.6})
		"doom":      # the great cross turns: stand between its arms
			omen("mau", W, true)
			for k in 5: var a := W + 0.95 * k; star("mau", p, aim + g * k * PI / 8, 4, 0.36, 6.5, a, W if k == 0 else 0.92, {n = 0.8, bare = true}); ground(5, p, 1.8, a, 0.9, {el = "mau"}); for j in 8: shape(1, 2, off(p, 2.6, aim + g * k * PI / 8 + j * PI / 4), Vector4(0.25, 0.30, 2.6, 1.0), a, 0.5, {el = "mau", power = 1.1})
			prop("hq-thap_tu", p, 0.2, W + 4.4, {el = "mau", fall = 6.0, quick = 0.5, scale = 1.8, spin = 1.2 * g, melt = 0.1, power = 2.4})
		# ---- 6 the queen of mist
		"skates":      # she dances round you, each turn nearer; leave through the open side
			omen("bang", W, true)
			for i in 18: var a := W + 0.15 * i; var q := off(p, 4.3 - 0.235 * i, aim + g * (0.6 + i * 0.62)); disc("bang", q, 0.95, a, minf(a, 1.05), {n = 0.8, slow = true}); slash("bang", q + DIN * 0.5, 1.4, aim + i * 0.62, a, {d = 0.35})
			disc("bang", p, 1.5, W + 3.1, 1.2, {big = true})
		"hailstorm":      # rows of ice from all four winds, each with its opening
			omen("bang", W, true); disc("bang", p, 0.8, W, W, {n = 0.6})
			for k in 5: var b: float = aim + [0.0, 1.0, 2.0, 3.0, 0.5][k] * PI / 2 * g; var start := off(p, -5.6, b); var gap: int = [3, 6, 3, 5, 4][k]; for i in 10: if absi(i - gap) > 1: hail("ice", off(start, (i - 4.5) * 0.72, b + PI / 2), b, W + 0.9 * k, {el = "bang", speed = 0.68, life = 2.9, n = 0.75, slow = true})
		"lattice":      # bars of frost lengthwise and across; then between them
			omen("bang", W, true)
			for k in 4:
				var a := W + 1.0 * k; for i in range(-3, 4): var o := (i + (0.5 if k % 2 else 0.0)) * 1.75; for j in 2: strip("bang", off(p, o, aim + PI / 2 + j * PI / 2), aim + j * PI / 2, 0.42, 5.6, a, W if k == 0 else 0.95, {bare = true, n = 0.75, slow = true})
				for i in [0, 2, 4, 6, 8]: impact("bang", off(off(p, (i % 3 - 1 + (0.5 if k % 2 else 0.0)) * 1.75, aim), (i / 3 - 1 + (0.5 if k % 2 else 0.0)) * 1.75, side), 0.55, a + 0.01 * i)
		"plates":      # the twelve plates of her bell: every other one strikes
			omen("bang", W, true)
			for k in 5: var a := W + 1.0 * k; for i in 6: var b := aim + (i * 2 + k % 2) * TAU / 12; slice("bang", b, TAU / 24, 7.0, a, W if k == 0 else 0.96, {n = 0.85, slow = true}); prop("hq-bang", off(m, 3.4, b), a, 0.8, {el = "bang", rise = 1.0, scale = 2.0, turn = b * 3.0})
		# ---- 7 the smith
		"chain":      # a cage of lightning draws together, and strikes where it meets
			omen("set", W, true)
			for k in 4: var a := W + 0.8 * k; var r: float = [4.6, 3.4, 2.3, 1.3][k]; for i in 5: var x := off(p, r, aim + g * 0.3 * k + i * TAU / 5); var y := off(p, r, aim + g * 0.3 * k + (i + 1) * TAU / 5); strip("set", (x + y) / 2, atan2(y.z - x.z, y.x - x.x), 0.30, x.distance_to(y) / 2, a, W if k == 0 else 0.85, {bare = true, n = 0.75}); thread(0, x + DIN * 0.6, y + DIN * 0.6, a, 0.5, {el = "set", wide = 0.18, jag = 0.35}); if i % 2 == 0: strike_down(x, a, "set", 0.6)
			disc("set", p, 1.7, W + 3.5, 1.2, {big = true}); star("set", p, aim + 0.4, 3, 0.35, 6.0, W + 4.4, 1.0, {n = 0.9})
		"bellows":      # the bellows blow you out to the fire, and draw you back to the anvil
			omen("lua", W, true); strip("lua", p, aim, 0.8, 5.0, W, W, {n = 0.8}); pull(W + 0.1, W + 1.7, m, -1.4, "gio"); band("lua", m, 5.4, 9.0, W + 1.9, 1.7, {n = 1.1}); pull(W + 2.1, W + 3.7, m, 1.5, "set"); disc("set", m, 3.1, W + 3.9, 1.7, {big = true, n = 1.2}); for i in 9: impact("lua", off(m, 6.2, i * TAU / 9), 0.9, W + 1.9 + 0.02 * i)
			prop("vk-bua_sam", m + Vector3(0, 1.4, 0), W + 3.5, 1.2, {el = "set", fall = 6.0, quick = 0.4, scale = 3.6, basis = Basis(Vector3.UP, turn_of(aim)) * Basis(Vector3.RIGHT, PI * 0.80), melt = 0.35, power = 3.0})
		"sword":      # the broken sword points at you, again and again
			omen("set", W, true)
			for i in 6: var at := W - 0.8 + 0.66 * i; then(at, func(q: Vector3) -> void: var b := atan2(q.z - m.z, q.x - m.x); strip("set", off(m, 4.2, b), b, 0.62, 4.4, at + 0.8, 0.8, {n = 0.85}); thread(1, off(m, 0.6, b) + DIN, off(m, 8.4, b) + DIN, at + 0.8, 0.35, {el = "set", wide = 0.42}); prop("vk-kiem_linh", off(m, 0.8, b) + DIN * 1.4, at, 1.0, {el = "set", basis = Basis(Vector3.UP, turn_of(b)) * Basis(Vector3.RIGHT, PI / 2), scale = 2.4, melt = 0.2, power = 3.0}))
		"skyfall":      # a net of three colours: two are struck, one is not, and then the next
			omen("set", W, true)
			for k in 4: for i in range(-3, 4): for j in range(-3, 4):
				var x := (i + j * 0.5) * 1.75; var z := j * 1.516; if x * x + z * z > 25.0 or posmod(i - j, 3) == (k * (1 if g > 0 else 2) + 1) % 3: continue
				var q := off(off(p, x, aim), z, side); var a := W + 1.05 * k; disc("set", q, 0.84, a, W if k == 0 else 1.0, {bare = true, n = 0.8}); if posmod(i * 2 + j + k, 4) == 0: strike_down(q, a, "set", 0.6)
			for k in 4: jolt(W + 1.05 * k, 0.4); lamp(p, W + 1.05 * k, 0.3, "set", 8.0, 9.0)
		# ---- 8 the crow knight
		"shades":      # three shadows of him, and then three where they were not
			omen("bong", W, true)
			for k in 4: var a := W + 0.95 * k; star("bong", p, aim + g * k * PI / 6, 3, 0.48, 6.0, a, W if k == 0 else 0.92, {n = 0.8}); for i in 3: var b := aim + g * k * PI / 6 + i * TAU / 3; _crows(off(p, -5.8, b), off(p, 5.8, b), a - 0.18, 4, 0.8)
		"blades":      # his left wing, his right, and quicker
			omen("bong", W, true); var a := W
			for k in 6: var s := g * (1.0 if k % 2 == 0 else -1.0); slice("bong", aim + s * 1.38, 1.5, 6.6, a, W if k == 0 else [0, 1.1, 1.0, 0.9, 0.85, 0.8][k], {n = 0.85}); slash("bong", m + DIN * 1.2, 6.2, aim + s * 1.3, a - 0.05, {sweep = 2.6, left = s > 0, thin = 0.45, d = 0.4, power = 1.4}); a += [1.1, 1.0, 0.9, 0.85, 0.8, 0.0][k]
		"nest":      # they come home to where you stand
			omen("bong", W, true); disc("bong", p, 0.9, W, W, {n = 0.7})
			for k in 3: var n := 14; var gap: int = [2, 9, 5][k]; for i in n: if posmod(i - gap, n) > 1: var b := aim + i * TAU / n; hail("feather", off(p, 6.2, b), b + PI, W + 1.0 * k, {el = "bong", speed = 0.72, life = 2.5, n = 0.7})
			for k in 3: ground(3, p, 6.2, W + 1.0 * k, 0.6, {el = "bong"})
			disc("bong", p, 1.9, W + 3.6, 1.2, {big = true})
		"wake":      # ring within ring, each with a door, and the doors do not agree
			omen("bong", W, true); var b := aim + g * 0.9
			for k in 4: var a := W + 1.15 * k; band("bong", p, 1.25 * k + (0.0 if k == 0 else 0.15), 1.25 * k + 1.4, a, W if k == 0 else 1.1, {n = 0.85, gate = Vector2(turn_of(b + g * 1.3 * k), 0.75 - 0.10 * k)} if k else {n = 0.85}); shape(1, 3, p, Vector4(1.25 * k + 0.4, 1.25 * k + 1.3, 1.2, 0.8), a, 0.7, {el = "bong", power = 0.6})
			band("bong", p, 1.5, 6.5, W + 4.9, 1.6, {n = 1.1}); haven(p, 1.4, W + 4.9, 1.6)
		# ---- 9 the dragon
		"vents":      # the fire under the ground runs out from him along three cracks, and the cracks stay hot
			omen("lua", W, true)
			for k: int in [-1, 0, 1]: for i in 5: var q := off(m, 1.9 + 1.35 * i, aim + k * (0.30 + 0.07 * i) + 0.10 * sin(i * 2.0)); var a := W + 0.20 * i + 0.12 * absi(k); disc("lua", q, 0.78, a, minf(a, 1.1), {n = 0.8}); if i % 2 == 0: stain("lua", q, 0.75, a + 0.1, 3.0, 0.35)
		"square":      # he flies round the field, then across it
			omen("lua", W, true)
			for i in 4: var b := aim + g * i * PI / 2; var a := W + 0.40 * i; strip("lua", off(p, 3.4, b + PI / 2), b, 1.35, 5.6, a, minf(a, 1.2), {n = 0.9}); for j in 4: impact("lua", off(off(p, 3.4, b + PI / 2), -4.0 + 2.6 * j, b), 0.9, a + 0.05 * j)
			star("lua", p, aim, 2, 0.95, 5.6, W + 2.7, 1.3); star("lua", p, aim + PI / 4, 2, 0.70, 6.5, W + 3.9, 1.15)
		"cinder":      # first he burns five places; then all the rest. What is burnt cannot burn again
			omen("lua", W, true); var c := [p]; for i in 4: c.append(off(p, 3.3, aim + 0.5 + i * PI / 2))
			for i in 5: var a := W + 0.18 * i; disc("lua", c[i], 1.35, a, minf(a, 1.1)); ground(9, c[i], 1.8, a, 5.0 - 0.18 * i, {el = "lua", power = 0.4}); haven(c[i], 1.25, W + 3.2, 1.9)
			ground(0, p, 8.0, W + 1.3, 1.9, {el = "lua", env = Vector2(0.12, 0.05), power = 0.8}); blow("ring", down(p), 8.0, W + 3.2, {el = "lua", n = 1.3, spots = c, spot = 1.4}); jolt(W + 3.2, 0.7); ground(3, p, 9.0, W + 3.2, 0.7, {el = "lua"}); for i in 12: impact("lua", off(p, 1.9 + 2.6 * (i % 2), i * TAU / 12 + 0.25), 0.9, W + 3.2 + 0.015 * i)
		"last":      # one long breath from side to side; it catches once, and that is the way through
			omen("lua", W, true); var n := 17; var hole := 8 + int(2 * g)
			for k in 2: for i in n: if absi(i - hole) > 1: var b := aim + g * (1.0 if k == 0 else -1.0) * (i - (n - 1) * 0.5) * 0.20; var a := W + 0.085 * i + 2.7 * k; slice("lua", b, 0.105, 7.4, a, minf(a, 1.05 + 0.02 * i), {n = 0.9}); shape(4, 2, m + DIN * 1.4, Vector4(0.12, 0.75, 7.0, 0.9), a, 0.30, {el = "lua", basis = Basis(Vector3.UP, turn_of(b)) * Basis(Vector3.RIGHT, 0.10), power = 0.5}); if i % 3 == 0: impact("lua", off(m, 5.0, b), 0.9, a)
