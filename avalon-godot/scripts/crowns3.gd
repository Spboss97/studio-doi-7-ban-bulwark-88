class_name Crowns3
extends Crowns2
## The eight great spells of the Gatekeeper, before the tower at the end of chapter 10. Each blow falls on a mark of his own move (nan/boss_11.py: attack1, attack2, great3 to great8): the key, the gate, what is behind the gate, the roll of names.
## The seconds of the blows stand in MARKS; trial.gd (thrones-11) compares them with his body.

const GATE := ["bolt_down", "unlock", "knock", "mow", "roll", "open", "shove", "lastbell"]
const MARKS := [[1.05, 1.55], [1.05, 1.60], [1.05, 1.75, 2.45, 3.55], [1.05, 1.65, 2.25, 2.85, 3.95], [1.05, 1.85, 2.65, 3.45, 4.65], [1.05, 3.05, 4.55], [1.05, 1.70, 2.35, 3.00, 3.65], [1.05, 2.10, 3.15, 4.20]]

static func of(spell: String, from: Vector3, to: Vector3) -> Crowns: var s := Crowns3.new(); s._set_up(from, to); s.name = spell; s._gate(spell); return s

func key(q: Vector3, a: float, b: float, size := 7.0) -> void: prop("vp-chia_khoa", down(q) + DIN * 0.3, a - 0.24, 0.95, {el = "lua", fall = 6.0, quick = 0.24, scale = size, melt = 0.4, turn = b, power = 2.4})      # a key as tall as a man drives into the ground
func leaf(q: Vector3, a: float, b: float, d := 0.9, size := 0.95) -> void: prop("hq-cong", q, a - 0.22, d, {el = "lua", fall = 4.0, quick = 0.22, scale = size, turn = b, melt = 0.35, power = 1.8})      # a leaf of the gate comes down
func gust(b: float, half: float, r: float, a: float, wait: float, n := 1.0) -> void:      # what is behind the gate blows out
	slice("lua", b, half, r, a, wait, {n = n}); for i in 5: impact("lua", off(m, 1.6 + 1.25 * i, b + half * 0.45 * sin(i * 2.3)), 0.75, a + 0.05 * i)

func _gate(spell: String) -> void:
	var side := aim + PI / 2; var g := 1.0 if fposmod(seed_, 2.0) < 1.0 else -1.0; var k_: Array = MARKS[GATE.find(spell)]; omen("lua", W, true)
	match spell:
		"bolt_down":      # the key ahead of him, then the gate beside it
			strip("lua", off(m, 3.4, aim), aim, 0.62, 3.6, W, W); key(p, W, turn_of(aim)); var q := off(p, 1.5 * g, side); disc("da", q, 1.75, k_[1], 1.35, {big = true}); leaf(q, k_[1], turn_of(aim)); jolt(k_[1], 0.4)
		"unlock":      # the key goes into the ground and is turned: the ground opens along the wards of the lock
			disc("lua", p, 1.25, W, W, {big = true}); key(p, W, 0.0, 9.0); star("lua", p, aim + g * 0.4, 3, 0.42, 6.0, k_[1], 1.45, {n = 0.9}); ground(5, p, 2.6, k_[1], 1.2, {el = "lua"})
		"knock":      # three knocks where he stands; then it is opened
			for i in 3: var a: float = k_[i]; var wait := W if i == 0 else 0.95; then(a - wait, func(q: Vector3) -> void: disc("da", q, 1.25, a, wait, {n = 0.85}); leaf(q, a, turn_of(aim), 0.75, 0.75); jolt(a, 0.3))
			gust(aim, 0.55, 8.5, k_[3], 1.6, 1.2); shape(1, 2, off(m, 1.2, aim), Vector4(1.2, 1.7, 3.4, 1.0), k_[3], 1.0, {el = "lua", power = 1.0})
		"mow":      # the key mows left and right; then it comes down between
			for i in 4: slice("lua", aim + g * (0.62 if i % 2 else -0.62), 0.58, 6.4, k_[i], W if i == 0 else 1.0, {n = 0.75}); slash("lua", m + DIN, 3.4, aim + g * (0.62 if i % 2 else -0.62), k_[i] - 0.05, {left = (i % 2 == 0) == (g > 0), d = 0.35})
			strip("lua", off(m, 4.2, aim), aim, 0.95, 4.6, k_[4], 1.5, {n = 1.2}); key(p, k_[4], turn_of(aim), 9.0); jolt(k_[4], 0.5)
		"roll":      # four names are read, and a key falls for each; whoever is not on the list stands in the lock
			for i in 4: var a: float = k_[i]; var wait := W if i == 0 else 1.0; then(a - wait, func(q: Vector3) -> void: disc("hon", q, 1.05, a, wait, {n = 0.8, slow = true}); key(q, a, i * 1.7, 6.0); prop_soul(q + DIN * 1.4, a, 1.0, 0.5))
			var q := off(p, 2.0 * g, side); band("lua", q, 1.45, 7.5, k_[4], 1.6, {n = 1.2}); haven(q, 1.35, k_[4], 1.6)
		"open":      # the gate stands open and what is behind it blows out, to the left, ahead, to the right; it falls shut; it is stamped down: only close to him is there room
			for i in 3: gust(aim + g * (i - 1) * 0.95, 0.44, 8.5, W + 0.62 * i, W + 0.2 * i, 0.9)
			disc("da", m, 3.0, k_[1], 1.5, {big = true}); leaf(off(m, 1.8, aim), k_[1], turn_of(aim)); band("lua", m, 2.7, 8.0, k_[2], 1.75, {n = 1.1, slow = true}); leaf(off(m, 1.6, aim), k_[2], turn_of(aim)); jolt(k_[2], 0.6)
		"shove":      # the thrust of the key and the blow of the gate by turns, always at where he is now
			for i in 5:
				var a: float = k_[i]; var wait := W if i == 0 else 0.92
				then(a - wait, func(q: Vector3) -> void:
					var b := atan2(q.z - m.z, q.x - m.x)
					if i % 2 == 0: strip("lua", off(m, 3.8, b), b, 0.55, 4.2, a, wait, {n = 0.85}); thread(1, off(m, 0.8, b) + DIN, off(m, 7.6, b) + DIN, a, 0.3, {el = "lua", wide = 0.35})
					else: slice("da", b, 0.50, 3.9, a, wait, {n = 0.95}); leaf(off(m, 2.4, b), a, turn_of(b), 0.6, 0.8); jolt(a, 0.3))
		"lastbell":      # near, far, near, and then everything but the way through the gate
			disc("lua", m, 3.0, W, W, {bare = true}); key(off(m, 1.8, aim), W, 0.0); band("hon", m, 2.7, 8.0, k_[1], 1.05, {n = 0.9}); disc("da", m, 3.3, k_[2], 1.05, {big = true}); leaf(off(m, 1.8, aim), k_[2], turn_of(aim)); prop("hq-chuong", m + Vector3(0, 5.2, 0), 0.3, k_[3] - 0.1, {el = "lua", rise = 0.4, scale = 1.6, melt = 0.4, power = 2.0})
			var b := aim + 0.55 * g; band("lua", m, 0.0, 9.0, k_[3], 1.9, {gate = Vector2(turn_of(b), 0.40), n = 1.4}); leaf(off(m, 7.0, b), k_[3] - 1.4, turn_of(b), 2.4, 0.9); for i in 6: impact("lua", off(m, 3.4, b + 0.9 + i * 0.9), 0.95, k_[3] + 0.02 * i)
