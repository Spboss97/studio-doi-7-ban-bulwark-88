class_name Crowns
extends Spells
## The third and the fourth great spell of each king: he shows them only when he is hurt (Foe._let_go). Where the first two ask Cai to leave a place, these ask him to read a pattern:
## in and out again, follow the opening, find the one safe spot, keep walking, wait for what comes back.
## Each can be walked out of without a dash; "quest thrones" looks whether that is so. a: the second of the blow. Lengths are in metres here.

const MORE := ["thicket", "roots", "eddy", "lanterns", "pillars", "watch", "tail", "eggs", "choir", "confess", "mirrors", "shelter", "beats", "wheel", "murder", "return", "wings", "scales"]
const M_ := 1.0 / PX

func off(q: Vector3, r: float, b: float) -> Vector3: return pt(q, r * M_, b)
func disc(el: String, q: Vector3, r: float, a: float, wait: float, o := {}) -> void: ring(el, q, r * M_, a - wait, wait, o)
func strip(el: String, q: Vector3, b: float, half: float, long: float, a: float, wait: float, o := {}) -> void: lane(el, q, b, half * M_, long * M_, a - wait, wait, o)
func band(el: String, q: Vector3, r0: float, r1: float, a: float, wait: float, o := {}) -> void:      # all but its middle; gate: Vector2(yaw, half its width), all but that too
	var g := {el = el, hole = r0 / r1, env = Vector2(0.12, 0.05)}; var e := {hole = r0, el = el}; e.merge(o)
	if o.has("gate"): g.gate = o.gate
	ground(18, q, r1, a - wait, wait, g); blow("ring", down(q), r1, a, e); ground(3, q, r1 * 1.1, a, 0.5, {el = el}); jolt(a, 0.35)
func slice(el: String, b: float, half: float, r: float, a: float, wait: float, o := {}) -> void:      # a piece of the circle about him
	ground(2, m, r, a - wait, wait, {el = el, turn = turn_of(b), arg = half, env = Vector2(0.12, 0.05)}); var e := {el = el, turn = turn_of(b), arg = half}; e.merge(o); blow("cone", m, r, a, e)
func haven(q: Vector3, r: float, a: float, wait: float) -> void:      # here it is safe: gold, whatever the element
	ground(4, q, r, a - wait, wait + 0.35, {el = "thanh", arg = 5.0, power = 1.5, env = Vector2(0.08, 0.2)}); shape(1, 2, q, Vector4(r * 0.92, r * 0.96, 2.4, 1.0), a - wait, wait + 0.3, {el = "thanh", power = 0.55, env = Vector2(0.1, 0.25)})
func hail(kind: String, from: Vector3, b: float, a: float, o := {}) -> void:      # one shot, without a lamp of its own
	var was := Fx.quiet; Fx.quiet = true; var e := {from = from + DIN, aim = b}; e.merge(o); volley(kind, 1, 0.0, a, e); Fx.quiet = was

static func of(spell: String, from: Vector3, to: Vector3) -> Crowns: var s := Crowns.new(); s._set_up(from, to); s.name = spell; s._more(spell); return s

func _more(spell: String) -> void:
	var side := aim + PI / 2; var g := 1.0 if fposmod(seed_, 2.0) < 1.0 else -1.0
	match spell:
		# ---- 1 the stag: the wood closes round you, opens under you, and closes round another place
		"thicket":
			omen("la", W, true); band("la", p, 1.5, 4.6, W, W, {slow = true}); disc("la", p, 1.9, W + 1.15, 1.1, {big = true}); var q := off(p, 2.7 * g, side); band("la", q, 1.45, 5.8, W + 2.5, 1.3, {slow = true}); haven(q, 1.35, W + 2.5, 1.3)
			for i in 11: prop("hq-gai", off(p, 2.3 + 1.1 * (i % 2), i * TAU / 11), W + 0.01 * i, 1.1, {el = "la", rise = 1.2, scale = 1.4 + 0.3 * (i % 2), turn = i * 2.1})
			for i in 11: prop("hq-gai", off(q, 2.2 + 1.3 * (i % 2), i * TAU / 11), W + 2.5 + 0.01 * i, 1.4, {el = "la", rise = 1.2, scale = 1.5 + 0.3 * (i % 2), turn = i * 1.7})
		"roots":
			omen("la", W, true)
			for i in 7: var last := i == 6; var wait := 1.05 if last else 0.78; then(W - 0.78 + 0.5 * i, func(q: Vector3) -> void: disc("la", q, 1.75 if last else 0.95, W - 0.78 + 0.5 * i + wait, wait, {slow = true, big = last, n = 1.0 if last else 0.75}))
		# ---- 2 the ferryman: far, near, far; and three rows of lanterns with an opening each
		"eddy":
			omen("nuoc", W, true); disc("nuoc", m, 3.2, W, W, {bare = true}); band("hon", m, 2.3, 7.4, W + 1.75, 1.7, {slow = true}); disc("nuoc", m, 2.9, W + 3.0, 1.2, {big = true}); ground(15, m, 6.6, 0.2, W + 3.2, {el = "nuoc"})
			for i in 7: impact("nuoc", off(m, 2.2, i * TAU / 7), 0.85, W + 0.02 * i); impact("hon", off(m, 4.4, i * TAU / 7 + 0.4), 0.8, W + 1.75 + 0.02 * i)
			shape(1, 3, m, Vector4(2.3, 5.8, 1.8, 0.8), W + 0.8, 1.6, {el = "nuoc", power = 0.7})
		"lanterns":
			omen("hon", W, true)
			for k in 3:
				var b: float = [side, side + PI, aim][k]; var a := W + 1.15 * k; var gap: int = [2, 5, 3][k] if g > 0 else [5, 2, 4][k]; var start := off(p, -5.2, b)
				for i in 9: if i != gap and i != gap - 1 and i != gap + 1: hail("soul", off(start, (i - 4) * 0.8 + 0.4 * g, b + PI / 2), b, a, {el = "hon", speed = 0.60, life = 2.9, n = 0.8})
				strip("hon", off(start, 0.3, b), b, 3.6, 0.35, a, W if k == 0 else 1.0, {bare = true, n = 0.0})
		# ---- 3 the knight of stone: a board of stones, first one colour and then the other; and the only open door goes round
		"pillars":
			omen("da", W, true)
			for k in 3: for i in range(-1, 3): for j in range(-1, 3):
				if (i in [-1, 2] and j in [-1, 2]) or posmod(i + j, 2) != k % 2: continue
				var q := off(off(p, 1.75 * i, aim), 1.75 * j * g, side); var a := W + 1.0 * k; disc("da", q, 0.86, a, W if k == 0 else 0.95, {bare = true, n = 0.85}); prop("hq-da", q, a - 0.22, 0.85, {el = "da", fall = 6.0, quick = 0.22, scale = 1.75, melt = 0.45, turn = i * 1.3 + j}); ground(5, q, 1.0, a, 1.0, {el = "da", power = 0.7})
			for k in 3: jolt(W + 1.0 * k, 0.45)
		"watch":
			omen("da", W, true)
			for k in 4: var a := W + 1.35 * k; var b := aim + g * (0.30 + 0.72 * k); band("da", m, 0.0, 7.0, a, W if k == 0 else 1.3, {gate = Vector2(turn_of(b), 0.42), n = 0.9}); prop("hq-cong", off(m, 2.6, b), a - 0.5, 1.0, {el = "lua", rise = 1.0, turn = turn_of(b), scale = 0.8, melt = 0.3, power = 1.6}); for i in 5: impact("da", off(m, 3.0, b + 0.9 + i * 0.95), 0.9, a + 0.02 * i)
		# ---- 4 the serpent: its tail goes round and comes back; and what it has laid
		"tail":
			omen("doc", W, true)
			for k in 2: for i in 9: var a := W + 0.20 * i + 2.55 * k; var b := aim + g * (1.0 if k == 0 else -1.0) * (-1.35 + 0.70 * i); slice("doc", b, 0.36, 5.6, a, W + 0.1 * i if k == 0 else 1.1, {slow = true, n = 0.9}); impact("doc", off(m, 3.6, b), 0.8, a); slash("doc", m + DIN * 0.6, 5.4, b, a - 0.04, {sweep = 0.9, thin = 0.35, d = 0.35, left = (g > 0) == (k == 0)})
		"eggs":
			omen("doc", W, true)
			for i in 5:
				var b := aim + 0.5 + i * 2.0 * TAU / 5; var q := off(p, 2.35, b); var a := W + 0.42 * i; shape(2, 4, q + Vector3(0, 0.38, 0), Vector4(0.42, 0, 0, 0), 0.08 * i, a - 0.08 * i, {el = "doc", power = 1.3, env = Vector2(0.15, 0.02)}); disc("doc", q, 0.95, a, minf(a, 1.3), {n = 0.9}); for j in 6: hail("glob", q, b + PI + j * TAU / 6, a, {el = "doc", speed = 0.62, life = 1.5, n = 0.6})
		# ---- 5 the red abbot: verses with a line left out; and the one place where the light falls
		"choir":
			omen("mau", W, true)
			for k in 4: var a := W + 0.85 * k; var gap: int = [4, 8, 3, 7][k] if g > 0 else [7, 3, 8, 4][k]; for i in 12: if i != gap and i != gap - 1: hail("skull" if i % 3 == 0 else "fire", m, aim + (i - 5) * 0.21, a, {el = "mau", speed = 0.62, life = 2.6, n = 0.75, size = 0.85})
			for k in 4: ground(12, m, 2.0, W + 0.85 * k, 0.7, {el = "mau"})
		"confess":
			omen("mau", W, true); var q := p
			for k in 4: var a := W + 1.45 * k; q = off(q, 1.75 if k == 0 else 2.7, aim + g * [1.57, 2.9, 4.7, 0.6][k]); band("mau", q, 1.3, 8.5, a, W if k == 0 else 1.4, {n = 0.9}); haven(q, 1.2, a, W if k == 0 else 1.4); prop("hq-thap_tu", q - Vector3(0, 0.1, 0), a - 0.7, 1.2, {el = "thanh", rise = 1.0, scale = 0.9, turn = turn_of(aim) + PI, melt = 0.35, power = 2.0}); for i in 6: impact("mau", off(q, 3.0, i * TAU / 6 + k), 0.8, a + 0.02 * i)
		# ---- 6 the queen of mist: light from mirror to mirror; and the breath one only outlives beside the ice
		"mirrors":
			omen("bang", W, true); var c := []
			for i in 6: c.append(off(p, 3.7, aim + i * TAU / 6)); prop("hq-bang", c[i], 0.1 + 0.05 * i, W + 2.7, {el = "bang", rise = 1.0, scale = 2.3, turn = i * 1.05, melt = 0.2, power = 1.6})
			for k in 4:
				var a := W + 0.95 * k; var ways: Array = [[[0, 3], [1, 4], [2, 5]], [[0, 2], [2, 4], [4, 0]], [[1, 3], [3, 5], [5, 1]], [[0, 3], [1, 4], [2, 5]]][k]
				for e in ways: var x: Vector3 = c[e[0]]; var y: Vector3 = c[e[1]]; strip("bang", (x + y) / 2, atan2(y.z - x.z, y.x - x.x), 0.40, x.distance_to(y) / 2, a, W if k == 0 else 0.92, {slow = true, n = 0.85}); thread(1, x + DIN, y + DIN, a, 0.45, {el = "bang", wide = 0.32})
		"shelter":
			omen("bang", W, true); var c := []; for i in 3: c.append(off(p, 2.3, aim + g * (0.7 + i * TAU / 3)))
			for i in 3: var stands: float = W + [3.3, 1.75, 0.05][i]; prop("hq-bang", c[i] + way(aim) * 0.2, 0.05, stands + 0.25, {el = "bang", rise = 1.0, scale = 2.7, turn = i * 1.9, melt = 0.12, power = 1.5}); if i < 2: impact("bang", c[i], 0.8, stands + 0.2)
			for k in 3:
				var a := W + 1.65 * k; var wait := W if k == 0 else 1.6; var left := c.slice(0, 3 - k); ground(0, p, 7.6, a - wait, wait, {el = "bang", env = Vector2(0.12, 0.05), power = 0.6}); blow("ring", down(p), 7.6, a, {el = "bang", slow = true, spots = left, spot = 1.3, n = 0.95}); jolt(a, 0.4); for q: Vector3 in left: haven(q, 1.2, a, wait)
				ground(3, m, 9.0, a, 0.6, {el = "bang"}); ground(7, p, 7.0, a, 1.4, {el = "bang", power = 0.5}); sparks(9, 4, m + DIN, 96, a - 0.1, 1.0, {el = "bang", to = (p - m) * 1.6, late = 0.35, speed = 2.6, radius = 0.8, grav = 0.4, grow = Vector2(0.10, 0.05)})
		# ---- 7 the smith: seven beats behind your heels; and the wheel
		"beats":
			omen("set", W, true)
			for i in 7:
				var last := i == 6; var hard := i % 3 == 0; var wait := 1.1 if last else 0.74; var at := W - 0.74 + 0.58 * i + (0.25 if last else 0.0)
				then(at, func(q: Vector3) -> void:
					disc("set", q, 1.95 if last else 0.98, at + wait, wait, {big = last, n = 1.1 if last else 0.75}); if hard: prop("vk-bua_sam", q + Vector3(0, 1.0, 0), at + wait - 0.35, 1.0, {el = "set", fall = 5.5, quick = 0.35, scale = 3.4 if last else 2.0, basis = Basis(Vector3.UP, turn_of(aim) + i) * Basis(Vector3.RIGHT, PI * 0.80), melt = 0.35, power = 3.0})
					if last: for j in 8: hail("star", q, j * TAU / 8, at + wait, {el = "set", speed = 0.9, n = 0.6}))
		"wheel":
			omen("set", W, true); prop("vk-bua_sam", p + Vector3(0, 1.1, 0), W - 0.5, 4.2, {el = "set", fall = 6.0, quick = 0.4, scale = 2.2, spin = 3.0 * g, melt = 0.15, power = 2.4})
			for i in 9: var a := W + 0.38 * i; for j in 2: var b := aim + g * 0.30 * i + j * PI / 2; strip("set", p, b, 0.34, 6.0, a, W if i == 0 else 0.95, {bare = true, n = 0.75}); thread(0, off(p, -5.8, b) + Vector3(0, 0.35, 0), off(p, 5.8, b) + Vector3(0, 0.35, 0), a, 0.28, {el = "set", wide = 0.20, jag = 0.4}); if i % 3 == 0: strike_down(off(p, 4.0, b), a, "set", 0.8)
		# ---- 8 the crow knight: from every side at where you are; and feathers that come home
		"murder":
			omen("bong", W, true)
			for i in 6: var at := W - 0.85 + 0.62 * i; var b: float = aim + g * [0.0, 1.25, -0.7, 2.0, 0.5, -1.5][i]; then(at, func(q: Vector3) -> void: strip("bong", q, b, 0.56, 6.0, at + 0.85, 0.85, {n = 0.8}); _crows(off(q, -6.4, b), off(q, 6.4, b), at + 0.68, 5, 0.95))
		"return":
			omen("bong", W, true); var n := 11
			for i in n:
				var b := aim + (i - (n - 1) * 0.5) * 0.27; hail("feather", m, b, W, {el = "bong", speed = 0.95, life = 1.35, n = 0.8}); var q := off(m, 7.2, b + 0.135); ground(17, q, 0.5, W + 1.3, 1.0, {el = "bong"}); hail("feather", q, b + 0.135 + PI, W + 2.2, {el = "bong", speed = 1.15, life = 1.15, n = 0.8})
			disc("bong", m, 2.3, W + 3.35, 1.3, {big = true}); shape(1, 3, m, Vector4(0.4, 1.6, 2.6, 0.8), W + 2.2, 1.3, {el = "bong"})
		# ---- 9 the dragon: one wing, the other, and the breath between; nine scales and an empty tenth place
		"wings":
			omen("lua", W, true)
			for k in 2: var s := g * (1.0 if k == 0 else -1.0); var a := W + 1.2 * k; var q := off(p, 3.1 * s - (0.6 if k == 0 else 0.9) * s, side); strip("lua", q, aim, 3.1, 6.4, a, W if k == 0 else 1.15, {bare = true}); for i in 8: impact("lua", off(off(q, -1.5 + 3.0 * (i % 2), side), -4.5 + 3.0 * (i / 2), aim), 1.0, a + 0.05 * (i / 2)); slash("lua", m + DIN * 1.3, 6.0, aim + 0.9 * s, a - 0.05, {sweep = 1.7, left = s > 0, thin = 0.30, d = 0.45, power = 1.2})
			strip("lua", p, aim, 1.35, 6.4, W + 2.45, 1.2, {n = 1.1}); shape(4, 2, m + DIN * 1.4, Vector4(0.15, 1.3, 8.0, 0.9), W + 2.45, 0.8, {el = "lua", basis = Basis(Vector3.UP, turn_of(aim)) * Basis(Vector3.RIGHT, 0.10), power = 0.8}); sparks(8, 4, m + DIN * 1.4, 96, W + 2.45, 1.3, {el = "lua", to = way(aim) * 8.5 - DIN * 1.1, late = 0.5, life = 0.7, speed = 1.7, grav = -0.8, grow = Vector2(0.35, 0.6), power = 0.7})
		"scales":
			omen("lua", W, true)
			for i in 9: var q := off(p, 2.9, aim + g * i * TAU / 9); var a := W + 0.24 * i; disc("lua", q, 1.12, a, minf(a, 1.25), {n = 0.85}); prop("hq-thien_thach", q + Vector3(0, 0.2, 0), a - 0.35, 0.65, {el = "lua", fall = 8.0, quick = 0.35, scale = 1.2, spin = 5.0, axis = Vector3(0.6, 0.2, 0.7).normalized(), melt = 0.35, power = 2.6})
			disc("lua", p, 2.5, W + 3.25, 1.3, {big = true, n = 1.2}); for j in 10: hail("fire", p, j * TAU / 10 + 0.2, W + 3.25, {el = "lua", speed = 0.85, n = 0.6})
