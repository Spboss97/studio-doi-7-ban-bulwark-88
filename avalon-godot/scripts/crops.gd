class_name Crops
extends RefCounted
## What grows on a farm: standing corn, turned earth with young rows, sheaves. A name that begins with "field" is a field: there the farmer hoes (World._on_field).
## Each field is 6.4 m wide and 4.4 m deep; nothing in it stops feet, so fields may be set side by side. They lie on level ground.

# kind -> material, what stops feet (size.y = 0: round), its offset, lights, 0: stands on the ground
const KINDS := {"field_wheat": ["low", Vector2.ZERO, Vector2.ZERO, [], 0], "field_plough": ["low", Vector2.ZERO, Vector2.ZERO, [], 0], "field_burnt": ["low", Vector2.ZERO, Vector2.ZERO, [], 0], "sheaves": ["low", Vector2(0.62, 0), Vector2.ZERO, [], 0]}
const W := 6.4; const D := 4.4; const SOIL := Color("5a4230"); const GOLD := Color("d3a94a"); const STEM := Color("8f7a34"); const GREEN := Color("6f8f3c"); const COAL := Color("2a2523")
static func V(x: float, y: float, z: float) -> Vector3: return Vector3(x, y, z)

static func make(kind: String, i: int) -> Array:
	var m := MB.new(2600 + i * 37 + kind.length() * 5); var l := MB.new(2900 + i * 41 + kind.length() * 5)
	match kind:
		"field_wheat": _rows(m, SOIL, 0.05); _corn(l, 11, 1.0)
		"field_plough": _rows(m, SOIL.darkened(0.12), 0.13); _young(l)
		"field_burnt": _rows(m, COAL.lightened(0.05), 0.06); _burnt(l)
		"sheaves": _sheaves(m)
	return [m, l] if l.v.size() else [m]

## the edge of a field is not cut with a knife
static func _in(m: MB, x: float, z: float) -> bool: return absf(x) < W / 2 - 0.12 - m.r(0.0, 0.22) and absf(z) < D / 2 - 0.10 - m.r(0.0, 0.2)

static func _rows(m: MB, col: Color, high: float) -> void:      # ridges along x, sinking into the grass at their ends
	var n := 8; var f := func(u: float, w: float) -> Vector3:
		var x := (u - 0.5) * W; var z := (w - 0.5) * D; var e := minf(smoothstep(0.0, 0.07, u) * smoothstep(1.0, 0.93, u), smoothstep(0.0, 0.05, w) * smoothstep(1.0, 0.95, w))
		return V(x, -0.09 + e * (0.105 + high * (0.5 - 0.5 * cos(w * n * TAU)) + 0.018 * sin(x * 7.1 + z * 3.0) + 0.012 * sin(x * 17.0 - z * 9.0)), z)
	m.sheet(f, 40, n * 8, col, MB.STONE, Vector2(1, 1), Vector3.UP)
	for i in 70: var x := m.r(-W / 2 + 0.4, W / 2 - 0.4); var z := m.r(-D / 2 + 0.3, D / 2 - 0.3); m.stone(V(x, high * 0.6, z), V(1, 0.7, 1) * m.r(0.025, 0.06), m.shade(col, 0.18), 5)

static func _corn(l: MB, thick: int, tall: float) -> void:
	for r in 16:
		var z0 := (r + 0.5) / 16.0 * D - D / 2
		for c in 36:
			var x := (c + 0.5) / 36.0 * W - W / 2 + l.r(-0.07, 0.07); var z := z0 + l.r(-0.06, 0.06); if not _in(l, x, z): continue
			var patch := 0.5 + 0.5 * sin(x * 1.3 + z * 0.9); var col := GOLD.lerp(Color("e6c873"), l.r(0.0, 0.6)).lerp(Color("b98f3a"), patch * 0.4)
			for k in maxi(2, thick / 4):
				var h := l.r(0.72, 0.98) * tall; var lean := V(l.r(-0.16, 0.22), 0, l.r(-0.12, 0.12)); var p := V(x + l.r(-0.05, 0.05), 0.02, z + l.r(-0.05, 0.05))
				l.blade(p, h, lean, 0.011, STEM.darkened(0.25), col.darkened(0.1), 2, 0.85)
				var top := p + V(0, h - 0.18 * lean.length(), 0) + lean; var out := (lean * 0.9 + V(l.r(-0.05, 0.05), 0.10, l.r(-0.05, 0.05))).normalized()      # the ear: two crossed leaves
				for s: Vector3 in [Vector3.RIGHT, Vector3.BACK]: l.leaf(top - out * 0.05, out * 0.20, (s - out * s.dot(out)).normalized() * 0.026, col, 0.85, V(s.z * 0.4, 1, s.x * 0.4).normalized())
			if l.r(0, 1) < 0.5: l.blade(V(x, 0.02, z), l.r(0.3, 0.5), V(l.r(-0.3, 0.3), 0, l.r(-0.3, 0.3)), 0.016, STEM.darkened(0.2), GREEN.lerp(GOLD, 0.6), 2, 0.6)

static func _young(l: MB) -> void:
	for r in 8:
		var z := (r + 0.5) / 8.0 * D - D / 2
		for c in 22:
			var x := (c + 0.5) / 22.0 * W - W / 2 + l.r(-0.05, 0.05); if not _in(l, x, z) or l.r(0, 1) < 0.12: continue
			for k in 7: var a := k * TAU / 7 + l.r(-0.3, 0.3); l.blade(V(x, 0.12, z), l.r(0.10, 0.20), V(cos(a), 0, sin(a)) * l.r(0.09, 0.17), 0.022, GREEN.darkened(0.35), GREEN.lightened(l.r(0.0, 0.18)), 2, 0.35)

static func _burnt(l: MB) -> void:
	for i in 700:
		var x := l.r(-W / 2, W / 2); var z := l.r(-D / 2, D / 2); if not _in(l, x, z): continue
		l.blade(V(x, 0.02, z), l.r(0.10, 0.42), V(l.r(-0.14, 0.14), 0, l.r(-0.14, 0.14)), 0.012, COAL, COAL.lerp(Color("6b5a40"), l.r(0.0, 0.8)), 2, 0.4)

static func _sheaves(m: MB) -> void:      # five sheaves leaning together
	for i in 5:
		var a := i * TAU / 5 + 0.3; var o := V(cos(a), 0, sin(a)); var foot := o * 0.46; var top := o * 0.10 + V(0, 0.98, 0)
		m.tube([foot, foot.lerp(top, 0.45), foot.lerp(top, 0.62), top], [0.17, 0.13, 0.115, 0.20], Color("b8944a"), MB.STRAW, 11, 0.06); m.tube([foot.lerp(top, 0.58), foot.lerp(top, 0.64)], [0.125, 0.125], Color("7a5f30"), MB.STRAW, 11)
		for k in 26: var b := m.r(0, TAU); m.blade(top + V(cos(b), 0, sin(b)) * m.r(0.02, 0.17), 0.12, V(cos(b), 0.2, sin(b)) * m.r(0.08, 0.2), 0.014, Color("6f5828"), Color("9c8040"), 2, 0.0)
