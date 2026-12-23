class_name Feats
extends Spells
## The thirty skills of the ten rivals (rival.gd), three each. Nobody else in the game knows them. What each does and how to get out of it: TRUM-PHU.md.
## Times are when it strikes, places are in metres. w: how long the warning lasts; t: when the strikes of the body's own move fall.

const NAMES := [["Gặt Đêm", "Rơm Bén Lửa", "Gọi Quạ"], ["Đếm Đến Chín", "Rễ Đan", "Cành Quật"], ["Kẹp Chéo", "Mưa Bùn", "Lăn Mộ"], ["Độn Thổ", "Sập Hầm", "Bụng Đèn"], ["Ba Tiếng Rơi", "Lưỡi Chuông", "Im Lặng"], ["Quăng Neo", "Ba Đợt Sóng", "Xoáy Đáy"], ["Bốn Tay Bốn Nhịp", "Mưa Kiếm Kho", "Phi Giáo"], ["Trống Thúc Quân", "Cày Tuyết", "Vòi Quật"], ["Vòng Than", "Đốt Nổ", "Phun Nham"], ["Đòn Của Anh", "Mười Mảnh", "Chuông Ngược"]]
const M_ := 1.0 / PX
var w := 1.0; var t: Array = [1.0]; var o_ := {}; var hit_once := false

## which: 0 to 2 the skills themselves; a name: a piece of one that is laid down later, where Cai stands then.
static func make(chapter: int, which: Variant, from: Vector3, to: Vector3, warn: float, beats := [], more := {}) -> Feats:
	var s := Feats.new(); s._set_up(from, to); s.w = warn; s.t = beats if beats else [warn]; s.o_ = more; s.name = "phu-%d-%s" % [chapter, which]
	if which is String: s._piece(which)
	else: s._feat(chapter * 10 + int(which))
	return s

## The whole skill with the pieces that follow, for showing: [[after so many seconds, what], ...]. In a fight Rival lays the pieces down where Cai is by then.
static func whole(c: int, k: int, from: Vector3, to: Vector3, warn: float, beats := []) -> Array:
	var b: Array = beats if beats else [warn]; var more := {gate = 2.2, arms = [0, 1, 2, 3], long = 6.5, run = 0.8}; var side := (to - from).normalized().cross(Vector3.UP); var out := [[0.0, make(c, k, from, to, warn, b, more)]]
	match c * 10 + k:
		20: for i in 9: out.append([warn - 0.55 + 0.46 * i + (0.25 if i == 8 else 0.0), make(c, "hat", from, to + side * (1.5 * sin(i * 0.8)) + (to - from).normalized() * (0.9 * cos(i * 1.1)), 0.85 if i == 8 else 0.62, [], {n = i + 1})])
		40: for i in 3: out.append([warn + 0.35 + 2.05 * i, make(c, "troi", from if i == 0 else to + side * (1.6 * (i - 2)), to + side * (1.6 * (i - 1)), 1.15)])
		72: for i in 5: out.append([warn - 0.45 + 0.44 * i, make(c, "giao", from, to + side * (0.9 * (i - 2)), 0.45)])
		92: for i in 3: out.append([maxf(0.0, (float(b[i]) if i < b.size() else warn + 0.6 * i) - 0.75), make(c, "nham", from, to + side * (2.2 * (i - 1)), 0.75)])
		100: for i in 3: out.append([0.0 if i == 0 else warn + 0.62 * i - 0.55, make(c, "don", from, to, warn if i == 0 else 0.55, [], {i = i, kind = "kiem", el = "thanh"})])
	return out

# ---------------------------------------------------------------- the shapes of danger, in metres
func beat(i: int) -> float: return t[i] if i < t.size() else float(t[-1]) + 0.45 * (i - t.size() + 1)
func circle(el: String, q: Vector3, r: float, a: float, o := {}) -> void: var d := minf(float(o.get("wait", w)), a); ring(el, q, r * M_, a - d, d, o)
func strip(el: String, q: Vector3, b: float, half: float, long: float, a: float, o := {}) -> void:
	var d := minf(float(o.get("wait", w)), a); gather(a - d, d, el, q); ground(1, q, Vector2(half, long), a - d, d, {el = el, turn = turn_of(b), env = Vector2(0.10, 0.05)}); var e := {turn = turn_of(b), long = long}; e.snd = el; e.merge(o); blow("lane", down(q), half, a, e)
	if not o.get("bare", false): ground(14, q, Vector2(half * 1.5, long), a, 0.7, {el = el, turn = turn_of(b)}); jolt(a, 0.25)
func sector(el: String, q: Vector3, b: float, r: float, half: float, a: float, o := {}) -> void:
	var d := minf(float(o.get("wait", w)), a); gather(a - d, d, el, q); ground(2, q, r, a - d, d, {el = el, turn = turn_of(b), arg = half, env = Vector2(0.12, 0.05)}); var e := {turn = turn_of(b), arg = half}; e.snd = el; e.merge(o); blow("cone", q, r, a, e)
func band(el: String, q: Vector3, r0: float, r1: float, a: float, o := {}) -> void:      # a ring one can stand inside of; gate: Vector2(yaw, half its width)
	var d := minf(float(o.get("wait", w)), a); var g := {el = el, hole = r0 / r1, env = Vector2(0.12, 0.05)}; if o.has("gate"): g.gate = o.gate
	gather(a - d, d, el, q); ground(18, q, r1, a - d, d, g); var e := {hole = r0}; e.snd = el; e.merge(o); blow("ring", down(q), r1, a, e)
func linger(q: Vector3, r: float, a: float, d: float, o: Dictionary, every := 0.45) -> void: for i in int(d / every): blow("ring", down(q), r, a + i * every, o)      # who stands in it feels it again and again
func flames(q: Vector3, r: float, a: float, d: float, n := 20) -> void: sparks(8, 6, down(q) + Vector3(0, 0.1, 0), n, a, d, {el = "lua", radius = r * 0.8, rise = 1.3, grav = 0.0, late = maxf(0.1, d - 0.7), life = 0.7, grow = Vector2(0.30, 0.10), env = Vector2(0.05, 0.2)})

func _hurt(b: Dictionary, who: Node3D) -> void:
	var to := Vector2(who.global_position.x - b.at.x, who.global_position.z - b.at.z); var hero := who as Hero
	if hero:
		if b.has("mute"): hero.wait.bell = maxf(hero.wait.bell, 0.6)
		if b.has("mire") and hero.safe <= 0: hero.slow = maxf(hero.slow, 0.6)
		if b.has("draw") and hero.dash <= 0 and not hero.down and to.length() > 0.3: hero.shove = -to.normalized() * float(b.draw)
		if b.n <= 0 or (b.has("once") and hit_once): return
		if b.has("once"): hit_once = true      # what runs over him does so but once
		if hero.safe <= 0 and not hero.down and not hero.busy:
			var off := Vector2(hero.global_position.x - m.x, hero.global_position.z - m.z)
			if b.has("pull"): hero.shove = -off.normalized() * maxf(0.0, off.length() - float(b.pull)) * 5.0      # it slides that far before it stops
			if b.has("fling"): hero.shove = off.normalized() * float(b.fling) * 5.0
	super._hurt(b, who)

func _dart(kind: String, s: Dictionary, o: Dictionary) -> Array:
	var a: float = s.a; var d: float = s.d; var trail := {el = s.el, late = d * 0.85, life = 0.30, grav = 0.0, speed = 0.3, radius = 0.05, env = Vector2(0, 0.1), to = s.dir * s.speed * d * 0.85, grow = Vector2(0.08, 0.02), stretch = 1.4}
	if kind == "crow":
		trail.merge({c = [Color("6a5a40"), Color("1c1610")], grow = Vector2(0.12, 0.07), life = 0.5}, true); return [prop("hq-qua", s.from, a, d, {el = "lua", shot = s, scale = 1.35, basis = Basis(Vector3.UP, yaw(s.dir)), power = 2.6, melt = 0.12, env = Vector2(0, 0.05)}), sparks(4, 4, s.from, 24, a, d + 0.3, trail)]
	if kind.begins_with("vk-"): return [prop(kind, s.from, a, d, {el = s.el, shot = s, aim = true, scale = float(o.get("size", 1.6)), power = 1.6, env = Vector2(0, 0.05)}), sparks(1, 4, s.from, 40, a, d + 0.1, trail)]
	return super._dart(kind, s, o)

# ---------------------------------------------------------------- the thirty
func _feat(k: int) -> void:
	var side := aim + PI / 2; var gate := float(o_.get("gate", 0.0))
	match k:
		10:      # the scythe goes out and comes back
			omen("lua", w); for i in 2: sector("lua", m, aim, 3.5 + 0.5 * i, 1.5, beat(i), {push = 0.4}); slash("thanh", m + DIN * 1.2, 3.5 + 0.5 * i, aim, beat(i) - 0.10, {sweep = 3.0, left = i == 1, thin = 0.62, d = 0.40, power = 1.3}); sparks(4, 0, pt(m, 2.2 * M_) + DIN * 0.4, 26, beat(i), 1.0, {c = [Color("e8c878"), Color("7a5a24")], cone = 1.3, speed = 4.0, grav = 5.0, grow = Vector2(0.08, 0.05)})
		11:
			omen("lua", w); for i: int in [-1, 0, 1]: var b := aim + i * 0.46; var q := pt(m, 4.2 * M_, b); strip("lua", q, b, 0.55, 3.6, w); for j in 4: var e := pt(m, (1.4 + 1.8 * j) * M_, b); flames(e, 0.7, w + 0.07 * j, 2.2, 14); ground(9, e, 0.95, w + 0.07 * j, 2.6, {el = "lua"})
			for i: int in [-1, 0, 1]: var b := aim + i * 0.46; for j in 3: blow("lane", pt(m, 4.2 * M_, b), 0.45, w + 0.6 + 0.5 * j, {turn = turn_of(b), long = 3.4, n = 0.35})
			lamp(pt(m, 3.0 * M_), w, 2.0, "lua", 6.0, 8.0)
		12: omen("bong", w); volley("crow", 6, 1.75, w, {el = "lua", speed = 0.95, life = 1.7, from = m + DIN * 1.5, n = 0.8}); sparks(4, 0, m + DIN * 2.4, 40, w, 1.2, {c = [Color("4a4438"), Color("14100c")], cone = 1.4, speed = 3.0, grav = 2.0, grow = Vector2(0.13, 0.10)})
		20: omen("la", w)      # the acorns come one by one: _piece "hat"
		21:
			var g := Vector2(turn_of(gate), 0.42); omen("la", w); band("la", p, 1.35, 2.7, w, {gate = g, slow = true}); for i in 13: var a := g.x + g.y + 0.2 + i * (TAU - 2 * g.y - 0.4) / 12.0; prop("hq-gai", down(p + Vector3(sin(a), 0, cos(a)) * 2.05), w + 0.012 * i, 1.5, {el = "la", rise = 1.2, scale = 1.25 + 0.3 * (i % 2), turn = i * 2.1})
			_clods(p, 2.2, w); jolt(w, 0.3); circle("la", p, 1.55, w + 0.95, {big = true, slow = true, n = 1.3})
		22:
			omen("la", w); for g: float in [-1.0, 1.0]: strip("la", pt(pt(m, 3.0 * M_), 1.75 * g * M_, side), aim, 0.95, 2.7, beat(0), {push = 0.3}); for j in 3: impact("da", pt(pt(m, (1.4 + 1.6 * j) * M_), 1.75 * g * M_, side), 0.7, beat(0) + 0.04 * j)
			strip("la", pt(m, 3.0 * M_), aim, 1.15, 2.9, beat(1), {push = 0.6, n = 1.2, wait = beat(1) - beat(0) + 0.25}); for j in 4: impact("la", pt(m, (1.2 + 1.4 * j) * M_), 0.75, beat(1) + 0.04 * j)
		30:
			omen("bun", w); for g: float in [-1.0, 1.0]: strip("da", p, aim + g * 0.785, 0.52, 3.6, w, {push = 0.3}); slash("thanh", m + DIN * 0.7, 2.6, aim + g * 0.4, w - 0.05, {left = g > 0, sweep = 1.6, thin = 0.5, power = 1.2}); for j: int in [-2, -1, 1, 2]: impact("da", pt(p, j * 1.4 * M_, aim + g * 0.785), 0.55, w + 0.03 * absi(j))
			circle("da", p, 1.15, w + 0.45, {big = true, wait = 0.6})
		31:
			omen("bun", w); for i in 6:
				var q := p if i == 0 else pt(p, (1.9 + 0.9 * (i % 2)) * M_, aim + i * 1.257); var a := w + 0.11 * i; circle("bun", q, 1.0, a, {n = 0.8, slow = true}); ground(15, q, 1.15, a + 0.4, 4.2, {el = "bun"}); linger(q, 0.95, a + 0.45, 3.8, {n = 0.0, mire = true})
				var from := m + DIN * 1.6; sparks(10, 4, from, 28, a - 0.45, 0.6, {el = "bun", to = q - from, late = 0.4, life = 0.4, speed = 0.4, grav = -3.0, grow = Vector2(0.16, 0.10)})
		32, 81:
			var ice := k == 81; var long := float(o_.get("long", 6.0)); var half := 1.05 if ice else 1.2; var el := "bang" if ice else "da"; omen(el, w, true); strip(el, pt(m, long / 2 * M_), aim, half, long / 2, w, {bare = true, n = 0.0}); var n := int(long / 1.3)      # what it runs over is hurt when it gets there
			for j in n: var q := pt(m, (1.3 * j + 0.8) * M_); var a := w + float(o_.get("run", 0.8)) * (1.3 * j + 0.8) / long; blow("ring", q, half, a, {n = 1.25, fling = 1.4, once = true}); _smoke(q, 1.2, a, Color("e8f2fa") if ice else Color("a8987a"), Color("8fb0c8") if ice else Color("4a4030")); _clods(q, 0.9, a); if ice: prop("hq-bang", pt(q, (0.5 if j % 2 else -0.5) * M_, side), a + 0.12, 2.6, {el = "bang", rise = 1.0, scale = 1.0 + 0.35 * (j % 3), turn = j * 1.7}); ground(7, q, 1.3, a, 3.4, {el = "bang"}); linger(q, 0.9, a + 0.5, 2.4, {n = 0.0, mire = true}, 0.6)
			jolt(w, 0.4); jolt(w + float(o_.get("run", 0.8)), 0.6)
		40: omen("da", w); _clods(m, 1.6, w); _clods(m, 1.4, w + 0.12); _smoke(m, 1.6, w, Color("9a8a72"), Color("4a4034")); ground(5, m, 1.9, w, 6.0, {el = "da", power = 0.35}); jolt(w, 0.35)      # the rest is below ground: _piece "troi"
		41:
			omen("da", w); for i in 3:
				var q := pt(p, [0.0, -1.95, 1.95][i] * M_); var a := w + 0.55 * i; strip("da", q, side, 0.90, 4.2, a, {wait = w if i == 0 else 0.75, n = 1.1}); for j in 5: var e := pt(q, (j - 2) * 1.75 * M_, side); prop("hq-da", e, a - 0.32, 1.4, {el = "da", fall = 7.0, quick = 0.32, scale = 1.5 + 0.5 * ((i + j) % 3), melt = 0.35, turn = j * 1.9 + i}); impact("da", e, 0.75, a + 0.015 * j)
		42:
			omen("thanh", w, true); sector("thanh", m, aim, 6.2, 0.62, w, {n = 1.1, slow = true}); shape(4, 2, m + DIN, Vector4(0.5, 3.4, 6.0, 0.9), w, 0.8, {el = "thanh", basis = Basis(Vector3.UP, turn_of(aim)), power = 0.9}); for i in 5: thread(1, m + DIN, pt(m, 6.0 * M_, aim + (i - 2) * 0.27) + Vector3(0, 0.3, 0), w, 0.55, {el = "thanh", wide = 0.42})
			lamp(pt(m, 2.5 * M_), w, 0.8, "thanh", 9.0, 9.0); sparks(6, 0, m + DIN, 40, w, 1.0, {el = "thanh", basis = Basis(Vector3.UP, turn_of(aim)) * Basis(Vector3.RIGHT, PI / 2), cone = 0.6, speed = 8.0, drag = 1.5, grow = Vector2(0.14, 0.04)}); jolt(w, 0.3)
		50: omen("am", w); for i in 3: var a := w + 0.62 * i; var r0: float = [0.0, 2.1, 4.1][i]; var r1: float = [2.1, 4.1, 6.3][i]; band("am", m, r0, r1, a, {push = 0.4}); ground(12, m, r1, a, 0.8, {el = "am"}); ground(3, m, r1 * 1.05, a, 0.5, {el = "am"}); shape(1, 10, m, Vector4(r1 * 0.9, r1 * 0.98, 0.7, 1.0), a, 0.5, {el = "am", env = Vector2(0.05, 0.7)}); prop("hq-chuong", m + Vector3(0, 3.4 + 0.5 * i, 0), a - 0.4, 1.1, {el = "am", swell = Vector2(0.3, 0.8 + 0.25 * i), quick = 0.3, swing = 0.5, melt = 0.5, ghost = true, power = 2.4}); lamp(m, a, 0.4, "am", 6.0, 9.0); jolt(a, 0.3)
		51: omen("am", w); strip("am", pt(m, 2.7 * M_), aim, 0.62, 2.6, w, {n = 1.15}); var q := pt(m, 4.2 * M_); impact("da", q, 1.0, w); circle("am", q, 2.1, w + 0.55, {wait = 0.7, n = 0.8, push = 0.5}); for j in 3: impact("am", pt(m, (1.4 + 1.3 * j) * M_), 0.7, w + 0.03 * j)
		52:
			omen("bong", w); circle("bong", p, 2.6, w, {n = 0.0, bare = true}); ground(10, p, 2.9, w, 3.0, {}); ground(12, p, 2.6, w, 2.6, {el = "bong"}); shape(1, 3, p, Vector4(2.4, 2.6, 2.6, 0.8), w, 2.6, {el = "bong", power = 0.7}); linger(p, 2.6, w, 2.5, {n = 0.0, mute = true}, 0.25); circle("bong", p, 2.3, w + 2.4, {wait = 1.2, big = true, n = 1.4})
			prop("hq-chuong", p + Vector3(0, 3.0, 0), w - 0.2, 2.7, {el = "bong", swell = Vector2(0.3, 1.5), quick = 0.4, melt = 0.2, power = 0.5})
		60:
			omen("nuoc", w); strip("nuoc", pt(m, 4.4 * M_), aim, 0.50, 4.2, w, {n = 0.9, pull = 2.0}); var from := m + DIN * 1.3; var to := pt(m, 8.4 * M_) + DIN * 0.5; prop("hq-neo", from, w - 0.16, 0.7, {el = "nuoc", to = to, quick = 0.22, scale = 1.9, basis = Basis(Vector3.UP, turn_of(aim)) * Basis(Vector3.RIGHT, PI / 2), melt = 0.3, power = 1.6}); thread(3, from, to, w, 0.8, {c = [Color("8a94a0"), Color("2a2e34")], wide = 0.075, jag = 0.05}); for j in 5: impact("nuoc", pt(m, (1.6 + 1.6 * j) * M_), 0.55, w + 0.03 * j)
		61:
			omen("nuoc", w, true); var gaps: Array = o_.get("gaps", [0.0, -2.2, 2.0]); for i in 3:
				var a := beat(i); var q := p; var g := float(gaps[i]); var hw := 0.95      # a wall of water with one hole in it
				for s: float in [-1.0, 1.0]: var from := g + s * hw; var to := s * 7.0; var mid := pt(q, (from + to) / 2 * M_, side); strip("nuoc", mid, side, 1.35, absf(to - from) / 2, a, {slow = true, push = 0.5, wait = w if i == 0 else a - beat(i - 1) + 0.25}); for j in 3: var e := pt(q, lerpf(from + s * 0.8, to - s * 0.8, j / 2.0) * M_, side); shape(1, 10, e - way(aim) * 0.5, Vector4(0.9, 1.25, 1.8, 1.0), a, 0.8, {el = "nuoc", swell = Vector2(0.5, 1.05), env = Vector2(0.05, 0.6)}); sparks(10, 0, e, 26, a, 1.0, {el = "nuoc", cone = 0.8, speed = 5.5, grav = 9.0, grow = Vector2(0.10, 0.06)})
		62:
			omen("nuoc", w); circle("nuoc", p, 2.5, w, {n = 0.0, bare = true}); ground(15, p, 2.7, w * 0.4, 2.2 + w * 0.6, {c = [Color("5fb0e0"), Color("0c2c4c")]}); shape(1, 3, p, Vector4(2.3, 0.4, 1.0, 0.8), w * 0.6, 2.0, {el = "nuoc", power = 0.7}); sparks(10, 1, down(p), 60, w * 0.5, 2.2, {el = "nuoc", radius = 2.0, whirl = 5.0, rise = 0.5, grav = 0.0, grow = Vector2(0.10, 0.05)})
			linger(p, 2.6, w * 0.6, 1.4 + w * 0.4, {n = 0.0, draw = 2.6}, 0.12); circle("nuoc", p, 2.2, w + 1.5, {wait = 0.9, big = true, n = 1.35})
		70: omen("da", w); var arms: Array = o_.get("arms", [0, 1, 2, 3]); for i in arms.size(): var b := aim + (float(i) - 0.0) * PI / 2; var a := beat(i); var el: String = ["thanh", "set", "da", "lua"][arms[i]]; sector(el, m, b, 3.9, PI / 4, a, {push = 0.4}); slash(el, m + DIN * 1.2, 3.8, b, a - 0.05, {sweep = 1.7, left = i % 2 == 0, thin = 0.6, power = 1.3}); for j in 2: impact("", pt(m, 2.6 * M_, b + (j - 0.5) * 0.7), 0.6, a + 0.03 * j)
		71:
			omen("thanh", w); for i in 8:
				var b := aim + i * TAU / 8 + 0.2; var q := pt(p, (1.0 if i % 2 else 2.4) * M_, b); var a := w + 0.07 * i; circle("thanh", q, 0.62, a, {bare = true, wait = w}); impact("", q, 0.6, a); prop("vk-kiem_linh", q + Vector3(0, 1.0, 0), a - 0.25, w + 1.6 - a + 0.25, {el = "thanh", fall = 7.0, quick = 0.25, scale = 1.7, basis = Basis(Vector3.UP, b) * Basis(Vector3.RIGHT, PI), power = 2.0})
				var back := w + 1.6 + 0.05 * i; var d := q.distance_to(m) / 2; strip("thanh", (q + m) / 2, atan2(m.z - q.z, m.x - q.x), 0.24, d, back, {wait = 0.8, bare = true, n = 0.8}); prop("vk-kiem_linh", q + DIN, back - 0.05, 0.32, {el = "thanh", to = m + DIN * 1.4, quick = 0.26, scale = 1.7, basis = _up_to(m - q), melt = 0.3, power = 2.4})
		72: omen("da", w)      # five spears: _piece "giao"
		80:
			omen("bang", w); for i in 4: var a := beat(i); var near_ := i % 2 == 0; var r0 := 0.0 if near_ else 2.6; var r1 := 2.6 if near_ else 5.6; band("bang", m, r0, r1, a, {push = 0.3, wait = minf(w, 0.9)}); ground(12, m, r1, a, 0.5, {el = "am"}); ground(3, m, r1, a, 0.5, {el = "bang"}); jolt(a, 0.5); for j in (3 if near_ else 6): var q := pt(m, (1.5 if near_ else 4.1) * M_, j * TAU / (3 if near_ else 6) + i); _smoke(q, 1.3, a, Color("eaf4fb"), Color("93b4cc")); if not near_: prop("hq-bang", q, a, 0.9, {el = "bang", rise = 1.0, scale = 0.9, turn = j * 1.3})
		82: omen("bang", w); sector("bang", m, aim, 4.8, 1.45, w, {fling = 3.2, n = 1.1}); slash("bang", m + DIN, 4.7, aim, w - 0.12, {sweep = 2.9, thin = 0.62, d = 0.42, power = 1.4}); slash("gio", m + DIN * 1.4, 4.2, aim, w - 0.06, {sweep = 2.7, thin = 0.7, d = 0.45}); sparks(9, 0, pt(m, 2.6 * M_) + DIN * 0.4, 50, w, 1.2, {el = "bang", cone = 1.3, speed = 6.0, grav = 4.0, grow = Vector2(0.10, 0.05)}); jolt(w, 0.4)
		90:
			omen("lua", w, true); for i in 3:
				var a := w + 0.70 * i; var r1: float = [4.6, 3.3, 2.0][i]; var r0: float = [3.3, 2.0, 0.0][i]; var g := Vector2(turn_of(gate + 0.75 * i * float(o_.get("spin", 1.0))), 0.50 if i < 2 else 0.80); band("lua", p, r0, r1, a, {gate = g, wait = w if i == 0 else 0.95, n = 1.0}); var n := [14, 10, 5][i] as int
				for j in n: var c := g.x + g.y + 0.12 + j * (TAU - 2 * g.y - 0.24) / (n - 1); flames(p + Vector3(sin(c), 0, cos(c)) * (r0 + r1) / 2, 0.65, a, 0.9, 10)
				ground(9, p, r1, a, 1.8, {el = "lua"}); lamp(p, a, 0.8, "lua", 6.0, 8.0); jolt(a, 0.3)
		91: omen("lua", w); for i in 8: var q := pt(pt(m, (1.7 + 0.95 * i) * M_), 1.15 * sin(i * 1.25 + gate) * M_, side); var a := w + 0.17 * i; circle("lua", q, 0.98, a, {wait = w, n = 1.0}); shape(2, 4, q + Vector3(0, 0.25, 0), Vector4(0.24, 0, 0, 0), 0.1 * i, a - 0.1 * i, {el = "lua", power = 1.4})
		92: omen("lua", w)      # three pools where he stands: _piece "nham"
		100: omen("thanh", w)      # Cai's own three blows: _piece "don"
		101:
			omen("thanh", w, true); for i in 5: var b := aim + 0.31 + i * PI / 5; strip("thanh", p, b, 0.27, 4.0, w, {bare = true}); thread(1, pt(p, 4.0 * M_, b) + DIN * 0.5, pt(p, -4.0 * M_, b) + DIN * 0.5, w, 0.7, {el = "thanh", wide = 0.42}); for g: float in [-1.0, 1.0]: prop("hq-bang", pt(p, 4.0 * g * M_, b), w * 0.45 + 0.03 * i, w * 0.55 + 1.0, {c = [Color("f4f8ff"), Color("7f98c8")], rise = 1.2, scale = 1.15, turn = b + g, power = 1.8})
			circle("thanh", p, 0.9, w, {bare = true}); impact("thanh", p, 1.0, w); lamp(p, w, 0.7, "thanh", 8.0, 8.0)
		102:
			var a1 := beat(0); var a2 := beat(1); omen("bong", a2, true); ground(12, m, 6.5, a1 * 0.5, a2 - a1 * 0.5, {el = "bong"}); prop("hq-chuong", m + Vector3(0, 4.4, 0), 0.1, a2 + 0.5, {el = "bong", swell = Vector2(0.3, 1.3), quick = 0.4, swing = 0.6, basis = Basis(Vector3.RIGHT, PI), melt = 0.3, ghost = true, power = 2.6}); linger(m, 7.0, a1, a2 - a1 - 0.1, {n = 0.0, draw = 3.6}, 0.1)
			sparks(0, 2, m + DIN * 0.5, 90, a1 * 0.6, a2 - a1 * 0.6, {el = "bong", radius = 6.0, whirl = 3.0, late = a2 - a1 * 0.6 - 0.7, life = 0.7, grow = Vector2(0.06, 0.14)}); circle("bong", m, 2.9, a2, {wait = a2 - 0.15, big = true, n = 1.5, fling = 1.5}); shape(2, 1, m + DIN, Vector4(2.6, 0, 0, 0), a2, 0.6, {el = "thanh", swell = Vector2(0.3, 1.1), power = 1.0})

func _piece(what: String) -> void:
	match what:
		"hat":      # one acorn; the ninth is the great one
			var great_ := int(o_.n) == 9; var r := 1.95 if great_ else 0.78; circle("la", p, r, w, {big = great_, n = 1.6 if great_ else 0.7}); prop("hq-soi", p + Vector3(0, 0.35, 0), w - 0.40, 0.75, {c = [Color("c89048"), Color("5a3414")], fall = 9.0, quick = 0.40, scale = 2.9 if great_ else 1.15, spin = 4.0, axis = Vector3(0.6, 0.2, 0.7).normalized(), melt = 0.35, power = 0.6})
		"troi":      # it runs below the ground and comes up
			var n := maxi(3, int(m.distance_to(p) / 0.8)); for i in n: var q := m.lerp(p, (i + 1.0) / n); _clods(q, 0.55, w * 0.55 * i / n); ground(5, q, 0.8, w * 0.55 * i / n, 1.6, {el = "da", power = 0.5})
			circle("da", p, 1.65, w, {big = true, wait = w * 0.55, n = 1.1, fling = 0.8}); _clods(p, 1.7, w + 0.05); _smoke(p, 1.6, w, Color("9a8a72"), Color("4a4034"))
		"giao": strip("da", pt(m, 4.6 * M_), aim, 0.24, 4.4, w, {n = 0.0, bare = true}); volley("vk-giao_dan", 1, 0.0, w, {el = "thanh", speed = 3.0, life = 0.62, from = m + DIN * 1.2, n = 0.75, size = 1.7})
		"nham": circle("lua", p, 1.3, w, {big = true}); ground(6, p, 1.45, w + 0.1, 5.2, {el = "lua"}); flames(p, 1.0, w, 5.0, 16); linger(p, 1.2, w + 0.7, 4.4, {n = 0.22}, 0.55); lamp(p, w, 5.0, "lua", 3.0, 5.0); var from := m + DIN * 2.0; sparks(8, 4, from, 40, w - 0.4, 0.6, {el = "lua", to = p - from, late = 0.35, life = 0.4, speed = 0.4, grav = -4.0, grow = Vector2(0.34, 0.20)})
		"don":      # his own kind of weapon turned against him
			var i: int = o_.i; var end := i == 2; var n := 1.25 if end else 0.85; var el: String = o_.get("el", "")
			match String(o_.kind):
				"nang": circle("da", pt(m, 2.3 * M_), 1.9 if end else 1.5, w, {n = n * 1.2, big = end})
				"dao": sector("bong", m, aim, 2.7, 1.2, w, {n = n * 0.8}); slash("bong", m + DIN, 2.6, aim, w - 0.05, {left = i % 2 == 0, tilt = 0.6 if i % 2 else -0.6, d = 0.3})
				"cung": volley("arrow", 3 if end else 1, 0.34, w, {el = el if el else "thanh", speed = 2.0, life = 0.9, n = n * 0.8, from = m + DIN * 1.7, size = 1.6}); strip("thanh", pt(m, 4.5 * M_), aim, 0.22, 4.3, w, {n = 0.0, bare = true})
				"gay": volley("star", 3 if end else 1, 0.5, w, {el = el if el else "thanh", speed = 1.35, life = 1.5, n = n, from = m + DIN * 1.8}); strip("thanh", pt(m, 4.0 * M_), aim, 0.25, 3.8, w, {n = 0.0, bare = true})
				"kiem": sector("thanh", m, aim, 3.3, 1.3 if not end else 0.4, w, {n = n}); slash("thanh", m + DIN * 1.2, 3.3, aim, w - 0.05, {left = i == 1, thin = 0.55, power = 1.2})
				_:
					if i == 1: sector("thanh", m, aim, 3.8, 1.35, w, {n = n})
					else: strip("thanh", pt(m, 2.2 * M_), aim, 0.8 if end else 0.45, 2.3, w, {n = n})
					slash("thanh", m + DIN * 1.2, 3.8, aim, w - 0.05, {sweep = 0.7 if i != 1 else 2.6, thin = 0.5, power = 1.2})
		"chay": sparks(8, 6, m + Vector3(0, 0.6, 0), 26, 0, 1.7, {el = "lua", radius = 0.7, rise = 2.2, grav = 0.0, late = 1.0, life = 0.7, grow = Vector2(0.36, 0.10), on = o_.on, off = Vector3(0, 0.7, 0)}); lamp(m, 0, 1.7, "lua", 3.0, 5.0)
		"re": _bless(m, 0.0, 1.8); ground(5, m, 1.9, 0, 1.6, {el = "la", power = 0.5})
		"vo": impact("am", p, 1.8, 0.0, true); impact("thanh", p + DIN * 0.0, 1.0, 0.05); sparks(1, 0, p + DIN * 2.0, 60, 0, 0.9, {el = "thanh", cone = 1.5, speed = 7.0, grav = 8.0, grow = Vector2(0.10, 0.03), stretch = 1.4})
		"guong": shape(2, 1, m + DIN * 1.4, Vector4(1.9, 0, 0, 0), 0, w, {c = [Color("eaf2ff"), Color("7f98d0")], power = 1.0, env = Vector2(0.15, 0.2)}); ground(4, m, 2.2, 0, w, {el = "thanh", arg = 10.0})
