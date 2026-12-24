class_name Pho
extends RefCounted
## The streets of the three towns: shops of two floors with their goods laid out and a painted sign, dwellings, an inn, wells, stalls, lamps, the board for news, the old oak. Doors look to +z.
## Every kind has three looks: 0 oak frame and limewash under shingles, 1 dark brick and boards (the river), 2 grey stone under steep slate, half snow and half ash (the mountain).
## The plain name takes them in turn (i). A name that ends in _go, _gach or _da keeps to one look, so that a whole town is built alike; there i changes the paint only.

const LAMP := Color("ffb45e")
const KINDS := {
	"tiem_vu_khi": ["tall", Vector2(4.2, 3.7), Vector2(0, 0.30), [[Vector3(0.7, 1.35, 2.3), LAMP, 1.5, 4.6, false]], 0],
	"tiem_vu_khi_go": ["tall", Vector2(4.2, 3.7), Vector2(0, 0.30), [[Vector3(0.7, 1.35, 2.3), LAMP, 1.5, 4.6, false]], 0],
	"tiem_vu_khi_gach": ["tall", Vector2(4.2, 3.7), Vector2(0, 0.30), [[Vector3(0.7, 1.35, 2.3), LAMP, 1.5, 4.6, false]], 0],
	"tiem_vu_khi_da": ["tall", Vector2(4.2, 3.7), Vector2(0, 0.30), [[Vector3(0.7, 1.35, 2.3), LAMP, 1.5, 4.6, false]], 0],
	"tiem_giap": ["tall", Vector2(4.2, 3.7), Vector2(0, 0.30), [[Vector3(0.7, 1.35, 2.3), LAMP, 1.5, 4.6, false]], 0],
	"tiem_giap_go": ["tall", Vector2(4.2, 3.7), Vector2(0, 0.30), [[Vector3(0.7, 1.35, 2.3), LAMP, 1.5, 4.6, false]], 0],
	"tiem_giap_gach": ["tall", Vector2(4.2, 3.7), Vector2(0, 0.30), [[Vector3(0.7, 1.35, 2.3), LAMP, 1.5, 4.6, false]], 0],
	"tiem_giap_da": ["tall", Vector2(4.2, 3.7), Vector2(0, 0.30), [[Vector3(0.7, 1.35, 2.3), LAMP, 1.5, 4.6, false]], 0],
	"tiem_duoc": ["tall", Vector2(4.2, 3.7), Vector2(0, 0.30), [[Vector3(0.7, 1.35, 2.3), LAMP, 1.5, 4.6, false]], 0],
	"tiem_duoc_go": ["tall", Vector2(4.2, 3.7), Vector2(0, 0.30), [[Vector3(0.7, 1.35, 2.3), LAMP, 1.5, 4.6, false]], 0],
	"tiem_duoc_gach": ["tall", Vector2(4.2, 3.7), Vector2(0, 0.30), [[Vector3(0.7, 1.35, 2.3), LAMP, 1.5, 4.6, false]], 0],
	"tiem_duoc_da": ["tall", Vector2(4.2, 3.7), Vector2(0, 0.30), [[Vector3(0.7, 1.35, 2.3), LAMP, 1.5, 4.6, false]], 0],
	"tiem_luong": ["tall", Vector2(4.2, 3.7), Vector2(0, 0.30), [[Vector3(0.7, 1.35, 2.3), LAMP, 1.5, 4.6, false]], 0],
	"tiem_luong_go": ["tall", Vector2(4.2, 3.7), Vector2(0, 0.30), [[Vector3(0.7, 1.35, 2.3), LAMP, 1.5, 4.6, false]], 0],
	"tiem_luong_gach": ["tall", Vector2(4.2, 3.7), Vector2(0, 0.30), [[Vector3(0.7, 1.35, 2.3), LAMP, 1.5, 4.6, false]], 0],
	"tiem_luong_da": ["tall", Vector2(4.2, 3.7), Vector2(0, 0.30), [[Vector3(0.7, 1.35, 2.3), LAMP, 1.5, 4.6, false]], 0],
	"tiem_tap_hoa": ["tall", Vector2(4.2, 3.7), Vector2(0, 0.30), [[Vector3(0.7, 1.35, 2.3), LAMP, 1.5, 4.6, false]], 0],
	"tiem_tap_hoa_go": ["tall", Vector2(4.2, 3.7), Vector2(0, 0.30), [[Vector3(0.7, 1.35, 2.3), LAMP, 1.5, 4.6, false]], 0],
	"tiem_tap_hoa_gach": ["tall", Vector2(4.2, 3.7), Vector2(0, 0.30), [[Vector3(0.7, 1.35, 2.3), LAMP, 1.5, 4.6, false]], 0],
	"tiem_tap_hoa_da": ["tall", Vector2(4.2, 3.7), Vector2(0, 0.30), [[Vector3(0.7, 1.35, 2.3), LAMP, 1.5, 4.6, false]], 0],
	"tiem_trang_suc": ["tall", Vector2(4.2, 3.7), Vector2(0, 0.30), [[Vector3(0.7, 1.35, 2.3), LAMP, 1.5, 4.6, false]], 0],
	"tiem_trang_suc_go": ["tall", Vector2(4.2, 3.7), Vector2(0, 0.30), [[Vector3(0.7, 1.35, 2.3), LAMP, 1.5, 4.6, false]], 0],
	"tiem_trang_suc_gach": ["tall", Vector2(4.2, 3.7), Vector2(0, 0.30), [[Vector3(0.7, 1.35, 2.3), LAMP, 1.5, 4.6, false]], 0],
	"tiem_trang_suc_da": ["tall", Vector2(4.2, 3.7), Vector2(0, 0.30), [[Vector3(0.7, 1.35, 2.3), LAMP, 1.5, 4.6, false]], 0],
	"tiem_quang": ["tall", Vector2(4.2, 3.7), Vector2(0, 0.30), [[Vector3(0.7, 1.35, 2.3), LAMP, 1.5, 4.6, false]], 0],
	"tiem_quang_go": ["tall", Vector2(4.2, 3.7), Vector2(0, 0.30), [[Vector3(0.7, 1.35, 2.3), LAMP, 1.5, 4.6, false]], 0],
	"tiem_quang_gach": ["tall", Vector2(4.2, 3.7), Vector2(0, 0.30), [[Vector3(0.7, 1.35, 2.3), LAMP, 1.5, 4.6, false]], 0],
	"tiem_quang_da": ["tall", Vector2(4.2, 3.7), Vector2(0, 0.30), [[Vector3(0.7, 1.35, 2.3), LAMP, 1.5, 4.6, false]], 0],
	"nha_pho": ["tall", Vector2(3.9, 3.3), Vector2(0, 0.10), [[Vector3(0.6, 1.4, 2.1), LAMP, 1.1, 3.8, false]], 0],
	"nha_pho_go": ["tall", Vector2(3.9, 3.3), Vector2(0, 0.10), [[Vector3(0.6, 1.4, 2.1), LAMP, 1.1, 3.8, false]], 0],
	"nha_pho_gach": ["tall", Vector2(3.9, 3.3), Vector2(0, 0.10), [[Vector3(0.6, 1.4, 2.1), LAMP, 1.1, 3.8, false]], 0],
	"nha_pho_da": ["tall", Vector2(3.9, 3.3), Vector2(0, 0.10), [[Vector3(0.6, 1.4, 2.1), LAMP, 1.1, 3.8, false]], 0],
	"quan_tro": ["tall", Vector2(6.0, 4.2), Vector2(0, 0.30), [[Vector3(0, 1.6, 2.5), LAMP, 1.9, 6.0, false]], 0],
	"quan_tro_go": ["tall", Vector2(6.0, 4.2), Vector2(0, 0.30), [[Vector3(0, 1.6, 2.5), LAMP, 1.9, 6.0, false]], 0],
	"quan_tro_gach": ["tall", Vector2(6.0, 4.2), Vector2(0, 0.30), [[Vector3(0, 1.6, 2.5), LAMP, 1.9, 6.0, false]], 0],
	"quan_tro_da": ["tall", Vector2(6.0, 4.2), Vector2(0, 0.30), [[Vector3(0, 1.6, 2.5), LAMP, 1.9, 6.0, false]], 0],
	"gieng_pho": ["old", Vector2(0.95, 0), Vector2.ZERO, [], 0],
	"gieng_pho_go": ["old", Vector2(0.95, 0), Vector2.ZERO, [], 0],
	"gieng_pho_gach": ["old", Vector2(0.95, 0), Vector2.ZERO, [], 0],
	"gieng_pho_da": ["old", Vector2(1.25, 0), Vector2(0, -0.1), [], 0],
	"sap_cho": ["tall", Vector2(2.5, 1.7), Vector2(0, 0.20), [], 0],
	"sap_cho_go": ["tall", Vector2(2.5, 1.7), Vector2(0, 0.20), [], 0],
	"sap_cho_gach": ["tall", Vector2(2.5, 1.7), Vector2(0, 0.20), [], 0],
	"sap_cho_da": ["tall", Vector2(2.5, 1.7), Vector2(0, 0.20), [], 0],
	"cot_den_pho": ["tall", Vector2(0.24, 0), Vector2.ZERO, [[Vector3(0, 2.15, 0.35), LAMP, 1.9, 6.0, true]], 0],
	"cot_den_pho_go": ["tall", Vector2(0.24, 0), Vector2.ZERO, [[Vector3(0, 2.15, 0.35), LAMP, 1.9, 6.0, true]], 0],
	"cot_den_pho_gach": ["tall", Vector2(0.24, 0), Vector2.ZERO, [[Vector3(0, 2.15, 0.35), LAMP, 1.9, 6.0, true]], 0],
	"cot_den_pho_da": ["tall", Vector2(0.24, 0), Vector2.ZERO, [[Vector3(0, 2.15, 0.35), LAMP, 1.9, 6.0, true]], 0],
	"bang_tin": ["old", Vector2(2.1, 0.5), Vector2.ZERO, [], 0],
	"bang_tin_go": ["old", Vector2(2.1, 0.5), Vector2.ZERO, [], 0],
	"bang_tin_gach": ["old", Vector2(2.1, 0.5), Vector2.ZERO, [], 0],
	"bang_tin_da": ["old", Vector2(2.1, 0.5), Vector2.ZERO, [], 0],
	"lo_gom": ["tall", Vector2(1.45, 0), Vector2(0, 0.1), [[Vector3(0, 0.6, 1.6), Color("ff8a3c"), 2.0, 4.6, true]], 0],
	"cay_soi_gia": ["old", Vector2(1.55, 0), Vector2.ZERO, [[Vector3(0.6, 2.4, 2.2), LAMP, 2.2, 7.0, false]], 0]}
## where smoke comes out: place, how much (as Haven.SMOKE)
const SMOKE := {
	"tiem_vu_khi": [Vector3(1.08, 5.99, -0.66), 0.6], "tiem_vu_khi_go": [Vector3(1.08, 6.09, -0.66), 0.6], "tiem_vu_khi_gach": [Vector3(1.08, 5.94, -0.66), 0.6], "tiem_vu_khi_da": [Vector3(1.08, 6.69, -0.66), 0.6], "tiem_giap": [Vector3(1.08, 5.99, -0.66), 0.6], "tiem_giap_go": [Vector3(1.08, 6.09, -0.66), 0.6], "tiem_giap_gach": [Vector3(1.08, 5.94, -0.66), 0.6], "tiem_giap_da": [Vector3(1.08, 6.69, -0.66), 0.6], "tiem_duoc": [Vector3(1.08, 5.99, -0.66), 0.6], "tiem_duoc_go": [Vector3(1.08, 6.09, -0.66), 0.6], "tiem_duoc_gach": [Vector3(1.08, 5.94, -0.66), 0.6], "tiem_duoc_da": [Vector3(1.08, 6.69, -0.66), 0.6], "tiem_luong": [Vector3(1.08, 5.99, -0.66), 0.6], "tiem_luong_go": [Vector3(1.08, 6.09, -0.66), 0.6], "tiem_luong_gach": [Vector3(1.08, 5.94, -0.66), 0.6], "tiem_luong_da": [Vector3(1.08, 6.69, -0.66), 0.6], "tiem_tap_hoa": [Vector3(1.08, 5.99, -0.66), 0.6], "tiem_tap_hoa_go": [Vector3(1.08, 6.09, -0.66), 0.6], "tiem_tap_hoa_gach": [Vector3(1.08, 5.94, -0.66), 0.6], "tiem_tap_hoa_da": [Vector3(1.08, 6.69, -0.66), 0.6], "tiem_trang_suc": [Vector3(1.08, 5.99, -0.66), 0.6], "tiem_trang_suc_go": [Vector3(1.08, 6.09, -0.66), 0.6], "tiem_trang_suc_gach": [Vector3(1.08, 5.94, -0.66), 0.6], "tiem_trang_suc_da": [Vector3(1.08, 6.69, -0.66), 0.6], "tiem_quang": [Vector3(1.08, 5.99, -0.66), 0.6], "tiem_quang_go": [Vector3(1.08, 6.09, -0.66), 0.6], "tiem_quang_gach": [Vector3(1.08, 5.94, -0.66), 0.6], "tiem_quang_da": [Vector3(1.08, 6.69, -0.66), 0.6], "nha_pho": [Vector3(0.95, 5.75, -0.64), 0.5], "nha_pho_go": [Vector3(0.95, 5.85, -0.64), 0.5], "nha_pho_gach": [Vector3(0.95, 5.70, -0.64), 0.5], "nha_pho_da": [Vector3(0.95, 6.45, -0.64), 0.5], "quan_tro": [Vector3(1.57, 6.05, -0.75), 0.6], "quan_tro_go": [Vector3(1.57, 6.15, -0.75), 0.6], "quan_tro_gach": [Vector3(1.57, 6.00, -0.75), 0.6], "quan_tro_da": [Vector3(1.57, 6.75, -0.75), 0.6], "gieng_pho_da": [Vector3(0, 0.55, 0), 0.7], "lo_gom": [Vector3(0, 3.5, 0), 1.3]}
const LOOKS := {"_go": 0, "_gach": 1, "_da": 2}
const PAINT := [Color("7b3f31"), Color("41635c"), Color("8a6a2e"), Color("4a5378")]
const BRICK := [Color("7a4a3c"), Color("6a3f36"), Color("8a5a46"), Color("5c3d38")]; const GREYS := [Color("8b8c8a"), Color("a19d92"), Color("75787b"), Color("948a7c")]
const GOLD := Color("c99a3c"); const STEEL := Color("9aa0a6"); const IRON := Color("4b4d52"); const PAPER := Color("e2d6b4"); const SNOW := Color("e8eef4"); const ASH := Color("77746f")
static func V(x: float, y: float, z: float) -> Vector3: return Vector3(x, y, z)
static func T(p: Vector3, e := Vector3.ZERO) -> Transform3D: return Transform3D(Basis.from_euler(e), p)
static func plain(kind: String) -> String:
	for s in LOOKS: if kind.ends_with(s): return kind.trim_suffix(s)
	return kind
static func look_of(kind: String, i: int) -> int:
	for s in LOOKS: if kind.ends_with(s): return LOOKS[s]
	return i % 3

static func make(kind: String, i: int) -> Array:
	var k := plain(kind); var look := look_of(kind, i); var m := MB.new(700 + i * 31 + look * 7 + k.length() * 13); var out := [m]
	match k:
		"nha_pho": _home(m, look, i)
		"quan_tro": _inn(m, look, i)
		"gieng_pho": _well(m, look)
		"sap_cho": _stall(m, look, i)
		"cot_den_pho": _lamp(m, look)
		"bang_tin": _board(m, look)
		"lo_gom": _kiln(m)
		"cay_soi_gia": out = _oak(m, i)
		_: _shop(m, k.trim_prefix("tiem_"), look, i)
	for j in m.c.size(): if m.c[j].a < 0.02: m.c[j].a = 1.0      # leaves and blades leave alpha at nought, and that would shine
	return out

# ---------------------------------------------------------------- walls, all seen from +z of m.at. holes: [x, y of the sill, width, height]
static func _cut(q0: float, q1: float, x: float, w: float, holes: Array) -> Array:      # what is left of a strip from q0 to q1 at x
	var spans := [[q0, q1]]
	for q in holes:
		if absf(x - q[0]) > q[2] / 2 + w: continue
		var nx := []; for s in spans: nx.append([s[0], minf(s[1], q[1])]); nx.append([maxf(s[0], q[1] + q[3]), s[1]])
		spans = nx.filter(func(s): return s[1] - s[0] > 0.02)
	return spans
## Bricks or squared stones, course by course, with mortar behind them. big: 0 bricks, 1 stones.
static func _courses(m: MB, x0: float, x1: float, y0: float, top: Callable, z: float, big: bool, holes := []) -> void:
	var n := int((x1 - x0) / 0.12); var mortar := Color("8a8376") if big else Color("9a8c7c"); var y := y0; var row := 0
	for i in n:
		var a := lerpf(x0, x1, float(i) / n); var b := lerpf(x0, x1, (i + 1.0) / n)
		for s in _cut(y0, top.call((a + b) / 2), (a + b) / 2, 0.0, holes): m.face([V(a, s[0], z), V(b, s[0], z), V(b, s[1], z), V(a, s[1], z)], V(0, 0, 1), mortar.darkened(0.25), MB.STONE, [Vector2(a, s[0]), Vector2(b, s[0]), Vector2(b, s[1]), Vector2(a, s[1])])
	var most := maxf(top.call(0.0), maxf(top.call(x0), top.call(x1)))
	while y < most - 0.03:
		var hh := m.r(0.20, 0.30) if big else 0.118; var x := x0 - (m.r(0.0, 0.25) if big else 0.13 * (row % 2)); row += 1
		while x < x1 - 0.02:
			var w := m.r(0.28, 0.62) if big else 0.262; var parts := [[maxf(x, x0), minf(x + w, x1)]]; x += w
			for q in holes:
				if y + hh * 0.5 < q[1] or y + hh * 0.5 > q[1] + q[3]: continue
				var nx := []; for p in parts: nx.append([p[0], minf(p[1], q[0] - q[2] / 2)]); nx.append([maxf(p[0], q[0] + q[2] / 2), p[1]])
				parts = nx
			for p in parts:
				var mid: float = (p[0] + p[1]) / 2; var hi := minf(y + hh, top.call(mid))
				if p[1] - p[0] < 0.05 or hi - y < 0.05: continue
				var c: Color = (GREYS if big else BRICK)[m.rng.randi() % 4]; c = c.darkened(m.r(0.0, 0.18) + (0.18 if y < 0.12 else 0.0)).lerp(Haven.MOSS, 0.35 * smoothstep(0.62, 0.9, Haven.waves(mid * 1.4, y * 1.3)) * smoothstep(1.4, 0.0, y - y0))
				Mason.hewn(m, T(V(mid, (y + hi) / 2, z + m.r(0.004, 0.022 if big else 0.012))), V(p[1] - p[0] - (0.020 if big else 0.016), hi - y - (0.020 if big else 0.014), 0.05), c, 0.018 if big else 0.007, Mason.HEWN, 0.2 if big else 0.08, 16)
		y += hh
## Oak: sill, posts, a rail, a plate, a brace in every field that has no opening.
static func _frame(m: MB, x0: float, x1: float, y0: float, y1: float, z: float, wood: Color, holes := [], braces := true) -> void:
	var up := V(0, 0, 1); var xs := [x0 + 0.06, x1 - 0.06]
	for q in holes: xs.append(q[0] - q[2] / 2 - 0.13); xs.append(q[0] + q[2] / 2 + 0.13)
	xs.sort(); var all := [xs[0]]
	for x: float in xs.slice(1):
		var gap: float = x - all[-1]
		if gap < 0.16: continue
		var open: bool = holes.any(func(q): return q[0] > all[-1] and q[0] < x)
		if gap > 1.25 and not open: all.append(all[-1] + gap / 2)
		all.append(x)
	for y: float in [y0 + 0.06, y1 - 0.07]:
		if y < y0 + 0.2 and holes.any(func(q): return q[1] < y0 + 0.1): continue
		Mason.beam(m, V(x0 - 0.05, y, z), V(x1 + 0.05, y, z), 0.14, 0.14, wood, up)
	for x: float in all: Mason.beam(m, V(x, y0 + 0.02, z), V(x, y1 - 0.10, z), 0.13, 0.13, wood, up, true)
	for k in all.size() - 1:
		var a: float = all[k]; var b: float = all[k + 1]
		if holes.any(func(q): return q[0] > a and q[0] < b) or b - a < 0.3 or not braces: continue
		if k % 2: Mason.beam(m, V(a + 0.05, y0 + 0.14, z - 0.015), V(b - 0.05, y1 - 0.18, z - 0.015), 0.10, 0.11, wood, up)
		else: Mason.beam(m, V(b - 0.05, y0 + 0.14, z - 0.015), V(a + 0.05, y1 - 0.18, z - 0.015), 0.10, 0.11, wood, up)
## A house of two floors, the upper one standing out over the street. gf: its gable looks to the street. low, high: openings of the front, below and above.
static func _house(m: MB, look: int, W: float, D: float, H1: float, H2: float, R: float, gf: bool, low: Array, high: Array, paint: Color) -> void:
	var wood := Props.DARKW.lerp(Haven.GREYWOOD, [0.10, 0.30, 0.22][look]).darkened([0.0, 0.12, 0.18][look]); var W2 := W + 0.18; var D2 := D + 0.30; var HH := H1 + H2; var up := V(0, 0, 1)
	m.box(T(V(0, H1 + H2 / 2, 0.10)), V(W2 - 0.24, H2, D2 - 0.24), Color("251d17")); m.box(T(V(0, H1 / 2, -0.35)), V(W - 0.24, H1, D - 0.94), Color("251d17"))
	for turn in 4:
		var rot := T(Vector3.ZERO, V(0, PI / 2 * turn, 0)); var w := W if turn % 2 == 0 else D; var d := (D if turn % 2 == 0 else W) / 2; var hs: Array = low if turn == 0 else [[0.0, 0.95, 0.46, 0.56]] if turn == 2 else [[-0.35 if turn == 1 else 0.35, 0.95, 0.46, 0.56]]; m.at = rot
		var flat := func(_x: float) -> float: return H1
		if look == 0:
			_courses(m, -w / 2, w / 2, -0.12, func(_x: float) -> float: return 0.42, d + 0.05, true, hs); Haven._wash(m, -w / 2, w / 2, 0.40, flat, d, turn * 2.0, hs); _frame(m, -w / 2, w / 2, 0.40, H1, d + 0.035, wood, hs, turn != 0)
		else: _courses(m, -w / 2, w / 2, -0.12, flat, d, look == 2, hs)
		if look and turn % 2 == 0: for e: float in [-1.0, 1.0]: Mason.pier(m, e * (w / 2 - 0.10), d - 0.06, -0.08, H1 - 0.02, 0.32, 0.30, Color("9c9488") if look == 1 else Color("a8a397"))      # dressed corners
		if turn: Haven._window(m, hs[0][0], 1.23, d + 0.05, 0.42, 0.52, paint, false, turn != 2, 0.30)
		# the upper floor
		m.at = T(V(0, 0, 0.10)) * rot; w = W2 if turn % 2 == 0 else D2; d = (D2 if turn % 2 == 0 else W2) / 2; hs = high if turn == 0 else [[0.0, H1 + 0.62, 0.46, 0.60]]; var peak := (turn % 2 == 0) == gf; var half := w / 2
		var top := func(x: float) -> float: return HH + (R * maxf(0.0, 1.0 - absf(x) / half) * 0.97 if peak else 0.0)
		if look == 1: Haven._planks(m, -half, half, H1 + 0.02, top, d + 0.02, Color("6f6455").lerp(paint, 0.10), hs); _frame(m, -half, half, H1, HH, d + 0.045, wood, hs, false)
		else: Haven._wash(m, -half, half, H1 + 0.02, top, d, turn * 2.0 + 1.0, hs); _frame(m, -half, half, H1, HH, d + 0.035, wood, hs)
		if peak: Mason.beam(m, V(0, HH, d + 0.03), V(0, HH + R * 0.92, d + 0.03), 0.12, 0.12, wood, up, true); Mason.beam(m, V(-half * 0.54, HH + R * 0.44, d + 0.03), V(half * 0.54, HH + R * 0.44, d + 0.03), 0.12, 0.12, wood, up, true); for e: float in [-1.0, 1.0]: Mason.beam(m, V(e * half * 0.50, HH + 0.05, d + 0.02), V(e * 0.05, HH + R * 0.42, d + 0.02), 0.10, 0.10, wood, up)
		for q in hs: Haven._window(m, q[0], q[1] + q[3] / 2, d + 0.05, q[2] - 0.04, q[3] - 0.06, paint, turn == 0, true, 0.45 if turn == 0 else 0.28)
	m.at = Transform3D.IDENTITY
	for k in maxi(4, roundi(W / 0.55)) + 1: var x := lerpf(-W / 2 + 0.05, W / 2 - 0.05, float(k) / maxi(4, roundi(W / 0.55))); Mason.beam(m, V(x, H1 - 0.07, D / 2 - 0.1), V(x, H1 - 0.05, D / 2 + 0.30), 0.10, 0.12, wood)      # the joists that carry it
	var tile: Color = [Color("7a5a3e"), Color("5a5550"), Color("59636e")][look]; m.at = T(V(0, 0, 0.10), V(0, PI / 2 if gf else 0.0, 0)); var L := D2 if gf else W2; var B := W2 if gf else D2
	Mason.roof(m, L, B, HH + 0.05, R, tile)
	if look == 2: _snow(m, L, B, HH + 0.05, R)
	m.at = Transform3D.IDENTITY; Haven._chimney(m, W * 0.27, -D * 0.22, HH + R * 0.2, HH + R + 0.50, 0.48)
static func _snow(m: MB, W: float, D: float, y0: float, rise: float) -> void:      # what lies on the roof: snow on one side, ash from the mountain on the other
	var a := atan2(rise, D / 2); var long := Vector2(D / 2 + 0.3, rise * (D / 2 + 0.3) / (D / 2)).length(); var L := W / 2 + 0.20
	for sg: float in [-1.0, 1.0]:
		var ph := m.r(0, 9); var col := SNOW if sg < 0 else ASH.lerp(SNOW, 0.30)
		m.sheet(func(u: float, v: float) -> Vector3: var x := lerpf(-L, L, u); var far := long * clampf(0.40 + 0.42 * Haven.waves(x * 1.5 + ph, 1.0) + 0.07 * sin(x * 7.0 + ph), 0.2, 0.93); var d := far * v; var lift := 0.085 + 0.055 * sin(PI * minf(v * 1.05, 1.0)) + 0.02 * sin(x * 4.0 + v * 6.0) - 0.075 * smoothstep(0.90, 1.0, v) - 0.05 * smoothstep(0.97, 1.0, absf(u * 2.0 - 1.0)); return V(x, y0 + rise - sin(a) * d + cos(a) * lift + 0.03 * (1.0 - v), sg * (cos(a) * d + sin(a) * lift)), 44, 9, func(u: float, v: float) -> Color: return col.lerp(ASH, 0.35 * smoothstep(0.55, 0.85, Haven.waves(u * 9.0 + ph, v * 4.0))), MB.CLOTH, Vector2(W, long * 0.6), V(0, 1, sg * 0.6))

# ---------------------------------------------------------------- shops
static func _shop(m: MB, trade: String, look: int, i: int) -> void:
	var W := 4.0; var D := 3.0; var H1 := 2.12; var H2 := 1.62; var z := D / 2; var n: int = ["vu_khi", "giap", "duoc", "luong", "tap_hoa", "trang_suc", "quang"].find(trade); var paint: Color = PAINT[(n + i) % 4]; var gf := n % 2 == 0 or look == 2
	_house(m, look, W, D, H1, H2, [1.75, 1.60, 2.35][look], gf, [[-1.05, -0.2, 0.86, 1.90], [0.72, 0.90, 1.66, 0.98]], [[0.80, H1 + 0.50, 0.62, 0.72]] if n % 3 else [[0.35, H1 + 0.50, 0.50, 0.72], [1.25, H1 + 0.50, 0.50, 0.72]], paint)
	Haven._door(m, -1.05, z + 0.02, 0.76, 1.56, paint)
	# the open window: a small room with shelves and a warm light in it
	var x0 := -0.11; var x1 := 1.55; var y0 := 0.90; var y1 := 1.88; var back := z - 0.62; var inside := Color("7a5a38"); var wood := Props.DARKW.lerp(Haven.GREYWOOD, 0.2)
	m.face([V(x0, y0, back), V(x1, y0, back), V(x1, y1, back), V(x0, y1, back)], V(0, 0, 1), Props.glow(Color("c98a48"), 0.22), MB.WOOD, [Vector2(0, 0), Vector2(1.6, 0), Vector2(1.6, 1), Vector2(0, 1)])
	m.face([V(x0, y0, back), V(x1, y0, back), V(x1, y0, z), V(x0, y0, z)], V(0, 1, 0), inside, MB.WOOD); m.face([V(x0, y1, back), V(x1, y1, back), V(x1, y1, z), V(x0, y1, z)], V(0, -1, 0), inside.darkened(0.4), MB.WOOD)
	for e in [[x0, 1.0], [x1, -1.0]]: m.face([V(e[0], y0, back), V(e[0], y0, z), V(e[0], y1, z), V(e[0], y1, back)], V(e[1], 0, 0), inside.darkened(0.2), MB.WOOD)
	for y: float in [1.18, 1.52]: m.board(V(x0, y, back + 0.13), V(x1, y, back + 0.13), 0.22, 0.03, Props.OAK)
	for x: float in [x0 - 0.05, x1 + 0.05]: Mason.beam(m, V(x, y0 - 0.06, z + 0.05), V(x, y1 + 0.08, z + 0.05), 0.12, 0.14, wood, V(0, 0, 1))
	Mason.beam(m, V(x0 - 0.16, y1 + 0.08, z + 0.06), V(x1 + 0.16, y1 + 0.08, z + 0.06), 0.14, 0.14, wood, V(0, 0, 1))
	# the counter let down in front of it, on two brackets
	for k in 4: Mason.hewn(m, T(V(0.72, 0.885, z + 0.10 + 0.145 * k), V(0, 0, m.r(-0.003, 0.003))), V(1.90, 0.05, 0.138), Props.OAK.darkened(m.r(0.0, 0.14)), 0.010, Mason.BEAM)
	for x: float in [-0.10, 1.54]: Mason.beam(m, V(x, 0.42, z + 0.05), V(x, 0.84, z + 0.56), 0.07, 0.07, wood); m.board(V(x, 0.85, z + 0.02), V(x, 0.85, z + 0.62), 0.07, 0.05, wood)
	m.box(T(V(0.72, 0.80, z + 0.63)), V(1.90, 0.16, 0.030), paint, MB.WOOD, 0.008); for k in 7: m.ball(V(-0.09 + 0.27 * k, 0.80, z + 0.648), V(0.030, 0.030, 0.010), GOLD, MB.METAL, 8, 4)
	_awning(m, x0 - 0.18, x1 + 0.18, 2.06, z + 0.06, 0.56, paint, look)
	_shelves(m, trade, x0, x1, back + 0.13); m.at = T(V(0.72, 0.912, z + 0.32)); _wares(m, trade); m.at = Transform3D.IDENTITY; _beside(m, trade, z)
	_sign(m, V(-1.08, 2.62, z + 0.62), trade, paint, look)
	m.tube([V(-1.72, 1.98, z + 0.05), V(-1.74, 2.02, z + 0.24), V(-1.72, 1.96, z + 0.34)], [0.014, 0.012, 0.010], IRON, MB.METAL, 5); Haven._lantern(m, V(-1.72, 1.97, z + 0.34))
	Mason._feet(m, W, D, Haven.STONE, 0.7)

static func _awning(m: MB, x0: float, x1: float, y: float, z: float, deep: float, dye: Color, look: int) -> void:
	var n := int((x1 - x0) / 0.19)
	if look == 1:      # boards on the river, where cloth rots
		for k in n: var x := lerpf(x0, x1, (k + 0.5) / n); m.board(V(x, y + 0.02, z - 0.02), V(x, y - 0.20, z + deep), (x1 - x0) / n * 0.96, 0.028, dye.lerp(Haven.GREYWOOD, m.r(0.15, 0.5)), V(0, 1, 0.3))
		m.board(V(x0, y - 0.23, z + deep - 0.05), V(x1, y - 0.23, z + deep - 0.05), 0.07, 0.05, Props.DARKW)
	else:
		var f := func(u: float, w: float) -> Vector3: var ww := minf(w / 0.84, 1.0); var dn := maxf(w - 0.84, 0.0) / 0.16; return V(lerpf(x0, x1, u), y - 0.26 * ww - 0.05 * sin(ww * PI) - dn * (0.10 + 0.07 * sqrt(absf(sin(u * PI * n)))), z + deep * ww + 0.010 * sin(u * 40.0) * dn)
		m.sheet(f, n * 6, 12, func(u: float, w: float) -> Color: return (dye if int(u * n + 0.01) % 2 else Color("dccdA6")).lerp(Color("6f5d42"), 0.25 * smoothstep(0.55, 0.9, Haven.waves(u * 6.0, w * 3.0))).darkened(0.10 * float(w > 0.84)), MB.CLOTH, Vector2(2.2, 1.0), V(0, 1, 0.4))
		m.tube([V(x0, y - 0.27, z + deep - 0.01), V(x1, y - 0.27, z + deep - 0.01)], [0.018, 0.018], Props.OAK, MB.WOOD, 6)
	for x: float in [x0 + 0.06, x1 - 0.06]: m.tube([V(x, y - 0.42, z - 0.02), V(x, y - 0.29, z + deep - 0.02)], [0.016, 0.014], IRON, MB.METAL, 5)

static func _hoop(m: MB, t: Transform3D, r: float, th: float, col: Color, stuff := MB.METAL, n := 16) -> void: m.tube(range(n + 1).map(func(i): var a: float = TAU * i / n; return t * V(cos(a) * r, sin(a) * r, 0)), range(n + 1).map(func(_i): return th), col, stuff, 6, 0.0, t.basis.z, false)
static func _bar(m: MB, t: Transform3D, a: Vector3, b: Vector3, r: float, col: Color, stuff := MB.METAL, r2 := -1.0) -> void: m.tube([t * a, t * b], [r, r if r2 < 0 else r2], col, stuff, 7)
## A painted board that hangs from an iron arm over the door, leaning back a little so that it is read from above.
static func _sign(m: MB, p: Vector3, trade: String, paint: Color, look: int) -> void:
	var t := T(p, V(-0.30, 0, 0)); var w := 0.52; var h := 0.42
	for e: float in [-0.36, 0.36]: m.tube([V(p.x + e, p.y + 0.62, p.z - 0.62), V(p.x + e, p.y + 0.66, p.z - 0.30), t * V(e, h + 0.10, 0)], [0.020, 0.018, 0.014], IRON, MB.METAL, 6); m.tube([V(p.x + e, p.y + 0.34, p.z - 0.60), V(p.x + e, p.y + 0.44, p.z - 0.36), V(p.x + e, p.y + 0.62, p.z - 0.26)], [0.013, 0.013, 0.010], IRON, MB.METAL, 5); _hoop(m, T(t * V(e, h + 0.05, 0), V(0, PI / 2, 0)), 0.045, 0.009, IRON)
	m.tube([t * V(-0.42, h + 0.10, 0), t * V(0.42, h + 0.10, 0)], [0.016, 0.016], IRON, MB.METAL, 6)
	var poly: Array = [[Vector2(-w, h), Vector2(-w, -h * 0.55), Vector2(-w * 0.62, -h * 0.95), Vector2(0, -h * 1.12), Vector2(w * 0.62, -h * 0.95), Vector2(w, -h * 0.55), Vector2(w, h)], [Vector2(-w, h), Vector2(-w, -h), Vector2(w, -h), Vector2(w, h)], [Vector2(-w * 0.8, h), Vector2(-w, h * 0.6), Vector2(-w, -h * 0.6), Vector2(-w * 0.8, -h), Vector2(w * 0.8, -h), Vector2(w, -h * 0.6), Vector2(w, h * 0.6), Vector2(w * 0.8, h)]][look]
	Wares.plate(m, t, poly, 0.050, paint.darkened(0.15)); Wares.plate(m, t * T(V(0, 0, 0.022)), poly.map(func(q): return q * 0.86), 0.022, Color("e6d8b2"))
	var ring := poly.map(func(q): return t * V(q.x, q.y, 0.028)); ring.append(ring[0]); m.tube(ring, ring.map(func(_q): return 0.017), GOLD, MB.METAL, 6, 0.0, t.basis.z, false)
	_emblem(m, t * T(V(0, 0, 0.050)), trade)
static func _emblem(m: MB, t: Transform3D, trade: String) -> void:
	match trade:
		"vu_khi": for e: float in [-1.0, 1.0]: Relics.blade_(m, t * Transform3D(Basis(V(0, 0, 1), PI + e * 0.72) * 0.80, V(-e * 0.27, 0.27, 0.015 + 0.02 * e)), 0.50, 0.050, STEEL, Color("6a2f28"), GOLD)
		"giap": Relics.shield(m, t * T(V(0, 0, 0.01), V(PI / 2, 0, 0)), 0.29, Color("9c3a2c"), false); for k in 4: m.box(t * T(V(0, 0, 0.040), V(0, 0, PI / 2 * k)) * T(V(0, 0.18, 0)), V(0.05, 0.17, 0.012), GOLD, MB.METAL, 0.004)
		"duoc":
			m.tube([t * V(0, -0.27, 0.02), t * V(0, -0.24, 0.02), t * V(0, -0.20, 0.02), t * V(0, 0.02, 0.02), t * V(0, 0.05, 0.02)], [Vector2(0.13, 0.05), Vector2(0.13, 0.05), Vector2(0.09, 0.04), Vector2(0.21, 0.06), Vector2(0.22, 0.06)], Color("4f7a4a"), MB.STONE, 14, 0.0, t.basis.x); _bar(m, t, V(0.05, 0.04, 0.02), V(0.24, 0.32, 0.03), 0.020, Color("8a6844"), MB.WOOD, 0.036)
			for e in [[-0.10, 0.9], [-0.18, 1.3], [0.0, 0.35]]: m.leaf(t * V(-0.04, 0.05, 0.03), t.basis * V(-sin(e[1]), cos(e[1]), 0.05) * 0.30, t.basis * V(cos(e[1]), sin(e[1]), 0) * 0.062, Color("6f9a3c"), 0.0, t.basis.z)
		"luong":
			m.ball(t * V(-0.13, -0.10, 0.02), V(0.24, 0.13, 0.07), Color("c08a48"), MB.LEATHER, 14, 8, t.basis); for k in 3: _bar(m, t, V(-0.24 + 0.10 * k, -0.16, 0.075), V(-0.20 + 0.10 * k, -0.03, 0.080), 0.012, Color("e6c48a"), MB.CLOTH)
			m.tube([t * V(0.20, -0.18, 0.03), t * V(0.20, 0.16, 0.03)], [0.115, 0.105], Color("8a6844"), MB.WOOD, 12); for y: float in [-0.10, 0.09]: m.tube([t * V(0.20, y - 0.014, 0.03), t * V(0.20, y + 0.014, 0.03)], [0.118, 0.116], IRON, MB.METAL, 12)
			for k in 7: m.ball(t * V(0.20 + 0.075 * sin(k * 2.4), 0.19 + 0.02 * (k % 2), 0.03 + 0.04 * cos(k * 2.4)), Vector3.ONE * 0.055, Color("f4ecd8"), MB.CLOTH, 7, 5)
			_hoop(m, t * T(V(0.34, -0.02, 0.03)), 0.075, 0.017, Color("8a6844"), MB.WOOD, 12)
		"tap_hoa":
			_hoop(m, t * T(V(-0.22, 0.10, 0.01)), 0.115, 0.027, GOLD); _bar(m, t, V(-0.13, 0.03, 0.01), V(0.32, -0.20, 0.01), 0.026, GOLD); for q in [[0.30, -0.19], [0.21, -0.145]]: _bar(m, t, V(q[0], q[1], 0.01), V(q[0] - 0.06, q[1] - 0.12, 0.01), 0.022, GOLD)
			m.box(t * T(V(0.20, 0.16, 0.01)), V(0.19, 0.17, 0.05), Color("8a6844"), MB.WOOD, 0.010); _hoop(m, t * T(V(0.20, 0.25, 0.01)), 0.055, 0.012, Color("b09a6c"), MB.STRAW, 10)
		"trang_suc":
			_hoop(m, t * T(V(0, -0.10, 0.015)), 0.185, 0.030, GOLD, MB.METAL, 22); m.tube([t * V(0, 0.07, 0.02), t * V(0, 0.13, 0.02), t * V(0, 0.21, 0.02), t * V(0, 0.30, 0.02)], [0.030, 0.095, 0.125, 0.070], Props.glow(Color("4fa8d8"), 0.25), MB.METAL, 8); for e in [[-0.30, 0.14], [0.29, 0.20], [0.24, -0.24], [-0.28, -0.22]]: for k in 2: m.box(t * T(V(e[0], e[1], 0.0), V(0, 0, PI / 4 + PI / 2 * k)), V(0.10, 0.014, 0.008), GOLD, MB.METAL, 0.003)
		"quang":
			for e: float in [-1.0, 1.0]: _bar(m, t, V(-e * 0.24, -0.27, 0.01), V(e * 0.20, 0.20, 0.01), 0.021, Color("8a6844"), MB.WOOD); m.tube([t * V(e * 0.03, 0.31, 0.03), t * V(e * 0.20, 0.23, 0.03), t * V(e * 0.33, 0.04, 0.03)], [0.006, 0.030, 0.006], STEEL, MB.METAL, 6)
			for k in 3: Relics.crystal(m, t * V(-0.08 + 0.08 * k, -0.26, 0.02), t * V(-0.13 + 0.13 * k, -0.04 + 0.05 * (k % 2), 0.05), 0.055, Props.glow([Color("d08a3a"), Color("5fc0b0"), Color("d8a848")][k], 0.15))
		"quan_tro":
			m.sheet(func(u: float, v: float) -> Vector3: var a := lerpf(-2.2, 2.2, u); var o := V(-0.10, 0.03, 0.02); return t * (o + V(-cos(a) * 0.25, sin(a) * 0.25, 0).lerp(V(-cos(a) * 0.20 + 0.09, sin(a) * 0.235, 0.0), v) + V(0, 0, 0.03 * sin(PI * v))), 22, 4, GOLD, MB.METAL, Vector2(0.4, 0.1), t.basis.z)
			for q in [[0.18, 0.17, 0.10], [0.28, -0.02, 0.06], [0.12, -0.10, 0.05]]: for k in 3: m.box(t * T(V(q[0], q[1], 0.01), V(0, 0, PI / 3 * k)), V(q[2] * 2.0, q[2] * 0.26, 0.012), GOLD, MB.METAL, 0.003)
			m.box(t * T(V(0.12, -0.25, 0.01)), V(0.46, 0.05, 0.03), Color("6a2f28"), MB.WOOD, 0.008); m.ball(t * V(-0.04, -0.205, 0.02), V(0.08, 0.035, 0.03), Color("f0e8d4"), MB.CLOTH, 8, 5, t.basis)

# ---------------------------------------------------------------- what they sell
static func _flask(m: MB, p: Vector3, s: float, col: Color, tall := 1.0) -> void:
	m.tube([p, p + V(0, 0.01, 0) * s, p + V(0, 0.09 * tall, 0) * s, p + V(0, 0.13 * tall, 0) * s, p + V(0, 0.19 * tall, 0) * s, p + V(0, 0.20 * tall, 0) * s], [0.045 * s, 0.055 * s, 0.058 * s, 0.020 * s, 0.018 * s, 0.025 * s], Props.glow(col, 0.16), MB.METAL, 10); m.tube([p + V(0, 0.195 * tall, 0) * s, p + V(0, 0.235 * tall, 0) * s], [0.019 * s, 0.015 * s], Color("a98a5c"), MB.WOOD, 7)
static func _bunch(m: MB, p: Vector3, tall: float, col: Color, flower := Color.TRANSPARENT) -> void:      # herbs tied and hung head down
	m.tube([p, p - V(0, 0.05, 0)], [0.006, 0.014], Props.ROPE, MB.STRAW, 5)
	for k in 9: var a := k * 2.4; var e := p + V(cos(a) * 0.075, -tall * m.r(0.8, 1.05), sin(a) * 0.06); m.tube([p - V(0, 0.03, 0), e], [0.004, 0.003], col.darkened(0.2), MB.STRAW, 3); for j in 3: m.leaf(p.lerp(e, 0.4 + 0.2 * j), V(cos(a + j) * 0.05, -0.05, sin(a + j) * 0.05), V(-sin(a), 0, cos(a)) * 0.018, m.shade(col), 0.0, V(cos(a), 0.2, sin(a))); if flower.a > 0 and j == 2: m.ball(e, V(0.020, 0.026, 0.020), flower, MB.SKIN, 5, 4)
static func _loaf(m: MB, p: Vector3, s: float, turn: float) -> void: var b := Basis(Vector3.UP, turn); var c := m.shade(Color("b9803e"), 0.12); m.ball(p + V(0, 0.045 * s, 0), V(0.13, 0.060, 0.070) * s, c, MB.LEATHER, 12, 7, b); for k in 3: m.tube([p + b * (V(-0.06 + 0.06 * k, 0.092, -0.035) * s), p + b * (V(-0.04 + 0.06 * k, 0.100, 0.0) * s), p + b * (V(-0.02 + 0.06 * k, 0.090, 0.035) * s)], [0.004, 0.010, 0.004], Color("e8cc94"), MB.CLOTH, 5)
static func _cheese(m: MB, p: Vector3, r: float, col := Color("d8a848")) -> void: m.tube([p, p + V(0, 0.012, 0), p + V(0, r * 0.62, 0), p + V(0, r * 0.70, 0)], [r * 0.95, r, r, r * 0.92], col, MB.LEATHER, 16, 0.01)
static func _ham(m: MB, p: Vector3) -> void: Wares.cord(m, [p, p - V(0, 0.10, 0)], 0.007); m.tube([p - V(0, 0.09, 0), p - V(0, 0.16, 0), p - V(0, 0.27, 0), p - V(0, 0.36, 0), p - V(0, 0.40, 0)], [0.018, 0.026, 0.075, 0.080, 0.02], Color("8a4030"), MB.LEATHER, 10, 0.03)
static func _ingots(m: MB, p: Vector3, col: Color) -> void: for q in [[-0.075, 0.0, 0.0], [0.0, 0.0, 0.0], [0.075, 0.0, 0.0], [-0.037, 0.048, 0.0], [0.037, 0.048, 0.0], [0.0, 0.096, 0.0]]: m.box(T(p + V(q[0], q[1] + 0.022, q[2]), V(0, m.r(-0.05, 0.05), 0)), V(0.066, 0.042, 0.17), m.shade(col, 0.10), MB.METAL, 0.012)
static func _ore(m: MB, p: Vector3, s: float, col: Color, vein: Color) -> void: m.rock(p + V(0, s * 0.5, 0), V(s * 1.1, s * 0.8, s), col, 7, 2); for k in 5: var a := k * 2.4; Relics.crystal(m, p + V(cos(a) * s * 0.45, s * 0.7, sin(a) * s * 0.4), p + V(cos(a) * s * 0.95, s * m.r(1.1, 1.5), sin(a) * s * 0.85), s * 0.17, Props.glow(vein, 0.14), 5)
static func _axe(m: MB, t: Transform3D, L: float) -> void:
	m.tube([t * V(0, 0, 0), t * V(0, L, 0)], [0.020, 0.018], Color("7a5a3c"), MB.WOOD, 7); m.tube([t * V(0, L - 0.20, 0), t * V(0, L - 0.04, 0)], [0.030, 0.030], IRON, MB.METAL, 7)
	for g: float in [-1.0, 1.0]: m.face([t * V(0.02, L - 0.17, 0.018 * g), t * V(0.17, L - 0.24, 0.003 * g), t * V(0.205, L - 0.11, 0.002 * g), t * V(0.17, L + 0.03, 0.003 * g), t * V(0.02, L - 0.06, 0.018 * g)], t.basis * V(0, 0, g), STEEL, MB.METAL)
static func _spear(m: MB, a: Vector3, b: Vector3) -> void: var d := (b - a).normalized(); m.tube([a, b], [0.017, 0.015], Color("7a5a3c"), MB.WOOD, 7); m.tube([b - d * 0.03, b + d * 0.02, b + d * 0.10, b + d * 0.30], [Vector2(0.022, 0.020), Vector2(0.018, 0.016), Vector2(0.046, 0.011), Vector2(0.002, 0.002)], STEEL, MB.METAL, 8, 0.0, V(1, 0, 0))
static func _gem(m: MB, p: Vector3, r: float, col: Color) -> void: m.tube([p, p + V(0, r * 0.9, 0), p + V(0, r * 1.5, 0)], [0.002, r, r * 0.55], Props.glow(col, 0.30), MB.METAL, 6)
static func _torso(m: MB, p: Vector3, col: Color, trim: Color) -> void:      # a breastplate on a stand of wood
	m.tube([p, p + V(0, 1.05, 0)], [0.030, 0.026], Props.OAK, MB.WOOD, 8); for k in 3: var a := TAU * k / 3.0 + 0.5; m.tube([p + V(0, 0.16, 0), p + V(cos(a) * 0.24, 0.0, sin(a) * 0.24)], [0.026, 0.022], Props.OAK, MB.WOOD, 6)
	m.tube([p + V(0, 0.52, 0), p + V(0, 0.60, 0), p + V(0, 0.72, 0.01), p + V(0, 0.92, 0.02), p + V(0, 1.04, 0.01), p + V(0, 1.12, 0), p + V(0, 1.14, 0)], [Vector2(0.185, 0.135), Vector2(0.165, 0.120), Vector2(0.160, 0.115), Vector2(0.205, 0.150), Vector2(0.200, 0.130), Vector2(0.11, 0.09), Vector2(0.09, 0.075)], col, MB.METAL, 18, 0.0, V(1, 0, 0))
	m.tube([p + V(0, 0.60, 0.122), p + V(0, 0.74, 0.130), p + V(0, 0.92, 0.172), p + V(0, 1.08, 0.12)], [0.008, 0.012, 0.012, 0.007], trim, MB.METAL, 6)
	for g: float in [-1.0, 1.0]: for j in 3: m.ball(p + V(g * (0.215 + 0.022 * j), 1.04 - 0.055 * j, 0.0), V(0.085, 0.050, 0.095), col.darkened(0.06 * j), MB.METAL, 10, 5, Basis(V(0, 0, 1), -g * 0.45))
	for k in 7: var a := lerpf(-1.3, 1.3, k / 6.0); m.box(T(p + V(sin(a) * 0.195, 0.44, cos(a) * 0.145), V(0.10, a, 0)), V(0.070, 0.17, 0.012), Color("6a4630"), MB.LEATHER, 0.006); m.ball(p + V(sin(a) * 0.200, 0.38, cos(a) * 0.152), Vector3.ONE * 0.010, trim, MB.METAL, 5, 3)
	Relics.helm(m, T(p + V(0, 1.27, 0.01)), 1.0, col)

static func _shelves(m: MB, trade: String, x0: float, x1: float, z: float) -> void:      # on the two boards behind the keeper
	for row in 2:
		var y: float = [1.196, 1.536][row]
		for k in 8:
			var p := V(lerpf(x0 + 0.12, x1 - 0.12, k / 7.0), y, z); var c := (k + row * 3) % 5
			match trade:
				"vu_khi": if row == 0: _axe(m, T(p + V(0, -0.02, 0.05), V(-0.08, 0.3, 0)), 0.36) if k % 2 else Wares.barrel(m, p, 0.24)
				"giap": Relics.helm(m, T(p + V(0, 0.10, 0)), 0.95, [STEEL, Color("8a6844"), Color("6f7a82")][c % 3]) if k % 2 == row else null
				"duoc", "quang", "trang_suc": _flask(m, p, m.r(0.9, 1.2), [Color("b8402e"), Color("4f8fc0"), Color("6aa84a"), Color("b07ad0"), Color("d8a848")][c], m.r(0.8, 1.25)) if trade == "duoc" else _ingots(m, p, [Color("b87333"), Color("c0c4c8"), Color("8a8d90")][c % 3]) if trade == "quang" and k % 2 else _gem(m, p, 0.045, [Color("d04a4a"), Color("4fa8d8"), Color("6ac08a"), Color("e0b84a"), Color("b07ad0")][c])
				"luong": Joinery.jug(m, p, 0.62, [Color("a5633f"), Color("6f7f78"), Color("8d7a55")][c % 3]) if k % 2 == row else _cheese(m, p, 0.085)
				_: Wares.jar(m, p, m.r(0.55, 0.75), [Color("a5603c"), Color("566b6b"), Color("8d7a55")][c % 3]) if k % 2 else m.box(T(p + V(0, 0.07, 0), V(0, m.r(-0.3, 0.3), 0)), V(0.13, 0.14, 0.12), m.shade(Props.OAK, 0.2), MB.WOOD, 0.008)
static func _wares(m: MB, trade: String) -> void:      # on the counter: x -0.85 to 0.85, z -0.2 to 0.25, y 0 is its top
	match trade:
		"vu_khi":
			m.sheet(func(u: float, v: float) -> Vector3: return V(lerpf(-0.80, 0.80, u), 0.006 + 0.004 * sin(u * 30.0), lerpf(-0.22, 0.24, v)), 20, 6, Color("5a2a28"), MB.CLOTH, Vector2(1.6, 0.5))
			for k in 4: Relics.blade_(m, Transform3D(Basis(V(0, 0, 1), V(1, 0, 0), V(0, 1, 0)) * 0.86, V(-0.62 + 0.03 * k, 0.030, -0.15 + 0.115 * k)), 0.72 if k % 2 else 0.52, 0.042, STEEL, [Color("3f2a20"), Color("6a2f28"), Color("2f4050"), Color("4a4a2a")][k], GOLD)
			for k in 3: _axe(m, T(V(0.52 + 0.12 * k, 0.035, 0.22), V(-PI / 2, 0, 0)), 0.42)
		"giap":
			for k in 3: Relics.helm(m, T(V(-0.66 + 0.30 * k, 0.12, 0.02), V(0, 0.2 - 0.2 * k, 0)), 1.15, [STEEL, Color("b08a4a"), Color("6f7a82")][k])
			for e: float in [-1.0, 1.0]: m.tube([V(0.36 + e * 0.07, 0.03, -0.05), V(0.36 + e * 0.07, 0.035, 0.05), V(0.36 + e * 0.08, 0.03, 0.16), V(0.36 + e * 0.08, 0.02, 0.22)], [0.050, 0.040, 0.048, 0.022], Color("6a4630"), MB.LEATHER, 9)
			for e: float in [-1.0, 1.0]: m.tube([V(0.66 + e * 0.07, 0.24, -0.04), V(0.66 + e * 0.07, 0.08, -0.04), V(0.66 + e * 0.07, 0.045, 0.02), V(0.66 + e * 0.07, 0.035, 0.12)], [0.055, 0.045, 0.046, 0.030], Color("4a3426"), MB.LEATHER, 10)
		"duoc":
			for k in 6: _flask(m, V(-0.74 + 0.15 * k, 0, 0.10 + 0.05 * (k % 2)), m.r(0.9, 1.25), [Color("b8402e"), Color("4f8fc0"), Color("6aa84a"), Color("d8a848"), Color("b07ad0"), Color("50b0a0")][k])
			Wares.turned(m, V(0.30, 0, 0.04), [Vector2(0.07, 0), Vector2(0.075, 0.015), Vector2(0.05, 0.03), Vector2(0.095, 0.10), Vector2(0.10, 0.12), Vector2(0.085, 0.12), Vector2(0.06, 0.06), Vector2(0.004, 0.055)], Color("8f928e"), MB.STONE, 14); m.tube([V(0.30, 0.07, 0.04), V(0.42, 0.22, 0.02)], [0.024, 0.014], Color("a8aaa4"), MB.STONE, 8)
			for k in 3: _bunch(m, V(0.62 + 0.10 * k, 0.17, 0.08), 0.15, [Color("6f8a3c"), Color("8a9a50"), Color("5a7a4a")][k], Color("c08ad0"))
			for k in 4: var p := V(-0.62 + 0.24 * k, 0, -0.14); m.tube([p, p + V(0, 0.05, 0)], [0.075, 0.085], Props.ROPE.darkened(0.2), MB.STRAW, 12); m.ball(p + V(0, 0.05, 0), V(0.072, 0.03, 0.072), [Color("8a5a3a"), Color("c9a24a"), Color("6f7a3a"), Color("9a4a4a")][k], MB.STRAW, 10, 4)
		"luong":
			for k in 5: _loaf(m, V(-0.70 + 0.17 * k, 0.05 * float(k % 2 == 1), 0.02 + 0.14 * (k % 2)), 0.95, 0.5 - 0.3 * k)
			_cheese(m, V(0.24, 0, 0.0), 0.14); _cheese(m, V(0.24, 0.10, 0.0), 0.11, Color("e4c878")); m.face([V(0.40, 0.001, 0.20), V(0.40, 0.08, 0.20), V(0.55, 0.08, 0.13), V(0.55, 0.001, 0.13)], V(0.4, 0, 1), Color("ecd488"), MB.LEATHER)
			for k in 12: var a := k * 2.4; var q := 0.13 * sqrt(k / 12.0); m.ball(V(0.66 + cos(a) * q, 0.06 + 0.02 * (k % 3), 0.05 + sin(a) * q), Vector3.ONE * 0.044, [Color("b5402e"), Color("c97a3a"), Color("8a9a3c")][k % 3], MB.LEATHER, 8, 6)
			m.tube([V(0.66, 0, 0.05), V(0.66, 0.06, 0.05)], [0.15, 0.18], Props.ROPE.darkened(0.25), MB.STRAW, 14)
		"tap_hoa":
			for k in 3: Haven._lantern(m, V(-0.70 + 0.24 * k, 0.40, -0.10)); m.box(T(V(-0.70 + 0.24 * k, 0.005, -0.10)), V(0.16, 0.012, 0.16), IRON, MB.METAL, 0.004)
			for k in 5: var p := V(-0.74 + 0.10 * k, 0.012, 0.14); _hoop(m, T(p, V(PI / 2, 0, 0)), 0.030, 0.008, [GOLD, STEEL, Color("8a5a3a")][k % 3], MB.METAL, 10); m.tube([p + V(0, 0, 0.03), p + V(0.01, 0, 0.13)], [0.008, 0.007], [GOLD, STEEL, Color("8a5a3a")][k % 3], MB.METAL, 5); m.box(T(p + V(0.025, 0, 0.115)), V(0.035, 0.008, 0.020), [GOLD, STEEL, Color("8a5a3a")][k % 3], MB.METAL, 0.002)
			Wares.coil(m, V(0.05, 0, 0.05), 0.12, 3); Joinery.jug(m, V(0.34, 0, -0.06), 0.85); for k in 3: Wares.bale(m, T(V(0.62, 0.065 + 0.12 * float(k == 2), 0.08 - 0.15 * k + 0.22 * float(k == 2))), 0.38, 0.065, [Color("50708a"), Color("8a3f4a"), Color("b39a4a")][k])
		"trang_suc":
			for k in 3:
				var x := -0.56 + 0.56 * k; m.ball(V(x, 0.03, 0.02), V(0.23, 0.05, 0.19), [Color("4a2038"), Color("1f3350"), Color("4a2038")][k], MB.CLOTH, 16, 7)
				var c: Color = [Color("d04a4a"), Color("4fa8d8"), Color("6ac08a")][k]; m.tube(range(15).map(func(i): var a: float = lerpf(-2.5, 2.5, i / 14.0) ; return V(x + sin(a) * 0.11, 0.085 - 0.02 * absf(sin(a)), 0.00 + cos(a) * 0.10)), range(15).map(func(i): return 0.008 if i % 2 else 0.011), GOLD, MB.METAL, 6); _gem(m, V(x, 0.075, 0.115), 0.034, c)
				for e: float in [-1.0, 1.0]: _hoop(m, T(V(x + e * 0.06, 0.095, -0.05), V(-0.5, 0, 0)), 0.024, 0.006, GOLD, MB.METAL, 10); _gem(m, V(x + e * 0.06, 0.115, -0.055), 0.014, c)
		"quang":
			for k in 4: _ore(m, V(-0.68 + 0.27 * k, 0, 0.06 - 0.06 * (k % 2)), 0.105, [Color("6a5a50"), Color("5a5f62"), Color("5c4a42"), Color("4a4e58")][k], [Color("e08a3a"), Color("c8d4dc"), Color("e0b84a"), Color("5fb0d8")][k])
			_ingots(m, V(0.46, 0, 0.05), Color("b87333")); _ingots(m, V(0.72, 0, 0.05), Color("b4b9be"))

static func _beside(m: MB, trade: String, z: float) -> void:      # what stands or hangs right of the window, and under the counter
	match trade:
		"vu_khi":
			for k in 3: _spear(m, V(1.70 + 0.10 * k, 0.0, z + 0.42), V(1.72 + 0.08 * k, 1.75 + 0.08 * k, z + 0.09))
			Wares.barrel(m, V(0.30, 0, z + 0.36), 0.62); for k in 6: Relics.blade_(m, Transform3D(Basis.from_euler(V(m.r(-0.15, 0.15), k, m.r(-0.15, 0.15))) * 0.6, V(0.30 + 0.08 * cos(k * 1.05), 0.25, z + 0.36 + 0.08 * sin(k * 1.05))), 0.62, 0.05, STEEL, Color("3f2a20"), GOLD)
			Relics.shield(m, T(V(-0.36, 1.62, z + 0.09), V(PI / 2, 0, 0)), 0.17, Color("41635c"), false)
		"giap":
			_torso(m, V(1.83, 0, z + 0.42), STEEL, GOLD); Relics.shield(m, T(V(0.40, 0.42, z + 0.50), V(PI / 2 - 0.25, 0, 0)), 0.33, Color("41556a"), false); Relics.shield(m, T(V(1.06, 0.40, z + 0.50), V(PI / 2 - 0.25, 0, 0)), 0.31, Color("8a3a2c"), false)
		"duoc":
			for k in 5: _bunch(m, V(-0.05 + 0.39 * k, 1.80, z + 0.52), m.r(0.20, 0.30), [Color("6f8a3c"), Color("8a9a50"), Color("5a7a4a")][k % 3], [Color("c08ad0"), Color("e0c050"), Color("d86a6a")][k % 3])
			for q in [[1.82, 0.32, 1.0], [0.30, 0.42, 0.85], [1.10, 0.42, 0.9]]:
				Wares.turned(m, V(q[0], 0, z + q[1]), [Vector2(0.10, 0), Vector2(0.15, 0.02) * q[2], Vector2(0.19, 0.24) * q[2], Vector2(0.20, 0.26) * q[2], Vector2(0.17, 0.25) * q[2], Vector2(0.004, 0.24)], Color("a5633f"), MB.STONE, 14)
				for k in 11: var a := k * 2.4; var p := V(q[0] + cos(a) * 0.08, 0.22, z + q[1] + sin(a) * 0.08); m.leaf(p, V(cos(a) * 0.16, m.r(0.18, 0.36), sin(a) * 0.14), V(-sin(a), 0, cos(a)) * 0.045, Color("4f7a3c").lerp(Color("8aa850"), m.r(0, 1)), 0.0, V(cos(a) * 0.5, 0.7, sin(a) * 0.5 + 0.3)); if k % 3 == 0: m.ball(p + V(cos(a) * 0.10, 0.28, sin(a) * 0.10), Vector3.ONE * 0.030, [Color("c08ad0"), Color("e0c050"), Color("e8e2d2")][k / 3 % 3], MB.SKIN, 6, 4)
		"luong":
			for k in 4: _ham(m, V(0.10 + 0.42 * k, 1.82, z + 0.50))
			Wares.barrel(m, V(1.80, 0, z + 0.38), 0.85); Joinery.mug(m, V(1.72, 0.75, z + 0.42)); Joinery.mug(m, V(1.90, 0.75, z + 0.34)); Wares.sack(m, V(0.30, 0, z + 0.40), 0.78, true); Wares.crate(m, V(1.05, 0, z + 0.40), 0.8, 0.1, true)
		"tap_hoa":
			for k in 3: m.tube([V(1.70 + 0.09 * k, 0.0, z + 0.32), V(1.74 + 0.07 * k, 1.05, z + 0.10)], [0.016, 0.014], Props.OAK, MB.WOOD, 6); for j in 9: m.tube([V(1.74 + 0.07 * k, 1.02, z + 0.10), V(1.74 + 0.07 * k + m.r(-0.07, 0.07), 1.40, z + 0.10 + m.r(-0.03, 0.05))], [0.006, 0.004], Color("b39a5a"), MB.STRAW, 3)
			Wares.crate(m, V(0.28, 0, z + 0.40), 0.9, 0.05, false); Haven._bucket(m, V(0.80, 0, z + 0.45), 0.95); Wares.jar(m, V(1.18, 0, z + 0.42), 1.25, Color("566b6b"))
			for k in 3: m.tube([V(-0.02 + 0.62 * k, 1.80, z + 0.52), V(-0.02 + 0.62 * k, 1.66, z + 0.52)], [0.007, 0.007], Props.ROPE, MB.STRAW, 4); m.tube([V(-0.02 + 0.62 * k, 1.68, z + 0.52), V(-0.02 + 0.62 * k, 1.62, z + 0.52), V(-0.02 + 0.62 * k, 1.52, z + 0.52)], [0.02, 0.10, 0.085], Color("b0803c"), MB.METAL, 12)
		"trang_suc":
			for q in [[0.30, 0.44], [1.14, 0.44]]: m.box(T(V(q[0], 0.20, z + q[1])), V(0.46, 0.34, 0.30), Color("4a3426"), MB.WOOD, 0.02); for y: float in [0.08, 0.33]: m.box(T(V(q[0], y, z + q[1])), V(0.48, 0.045, 0.32), GOLD, MB.METAL, 0.006); m.box(T(V(q[0], 0.22, z + q[1] + 0.155)), V(0.08, 0.10, 0.02), GOLD, MB.METAL, 0.006)
			for k in 7: _gem(m, V(-0.02 + 0.25 * k, 1.60 - 0.05 * (k % 2), z + 0.53), 0.030, [Color("d04a4a"), Color("4fa8d8"), Color("e0b84a")][k % 3]); Wares.cord(m, [V(-0.02 + 0.25 * k, 1.80, z + 0.53), V(-0.02 + 0.25 * k, 1.63 - 0.05 * (k % 2), z + 0.53)], 0.004)
			m.box(T(V(1.80, 0.40, z + 0.30)), V(0.30, 0.80, 0.30), Color("d8d2c4"), MB.STONE, 0.03); m.ball(V(1.80, 1.02, z + 0.30), V(0.15, 0.20, 0.13), Color("d8d2c4"), MB.STONE, 14, 9); _hoop(m, T(V(1.80, 1.19, z + 0.30), V(PI / 2, 0, 0)), 0.115, 0.016, GOLD); for k in 5: _gem(m, V(1.80 + sin(k * 0.5 - 1.0) * 0.115, 1.20, z + 0.30 + cos(k * 0.5 - 1.0) * 0.115), 0.022, Color("4fa8d8"))
		"quang":
			for q in [[0.26, 0.42, 0.19, 0], [0.70, 0.46, 0.16, 1], [1.14, 0.42, 0.20, 2]]: _ore(m, V(q[0], 0, z + q[1]), q[2], [Color("6a5a50"), Color("5a5f62"), Color("4a4e58")][q[3]], [Color("e08a3a"), Color("c8d4dc"), Color("5fb0d8")][q[3]])
			for k in 2: m.tube([V(1.68 + 0.24 * k, 0.0, z + 0.36), V(1.72 + 0.20 * k, 1.10, z + 0.10)], [0.020, 0.018], Props.OAK, MB.WOOD, 6); m.tube([V(1.46 + 0.20 * k, 0.98, z + 0.16), V(1.62 + 0.20 * k, 1.10, z + 0.12), V(1.82 + 0.20 * k, 1.10, z + 0.12), V(1.98 + 0.20 * k, 0.98, z + 0.16)], [0.005, 0.028, 0.028, 0.005], STEEL, MB.METAL, 6)

# ---------------------------------------------------------------- where people live
static func _tub(m: MB, p: Vector3, s: float, n := 14) -> void:      # half a cask with flowers
	m.tube([p, p + V(0, 0.28, 0) * s], [0.20 * s, 0.25 * s], Props.OAK, MB.WOOD, 14, 0.01); for y: float in [0.06, 0.21]: m.tube([p + V(0, y, 0) * s, p + V(0, y + 0.03, 0) * s], [(0.206 + 0.18 * y) * s, (0.21 + 0.18 * y) * s], IRON, MB.METAL, 14)
	m.ball(p + V(0, 0.27, 0) * s, V(0.22, 0.03, 0.22) * s, Color("3a2c20"), MB.STONE, 12, 4)
	for k in n: var a := k * 2.4; var q := 0.19 * sqrt(float(k) / n) * s; var o := p + V(cos(a) * q, 0.27 * s, sin(a) * q); var e := o + V(cos(a) * 0.05, m.r(0.10, 0.24), sin(a) * 0.05) * s; m.tube([o, e], [0.005, 0.004], Color("5f7a3c"), MB.STRAW, 3); for j in 2: m.leaf(o.lerp(e, 0.3 + 0.3 * j), V(cos(a + j * 3.0) * 0.08, 0.05, sin(a + j * 3.0) * 0.08), V(-sin(a), 0, cos(a)) * 0.022, Color("5f7a3c").lerp(Color("8a9a50"), m.r(0, 1)), 0.0, V(0, 1, 0.4)); m.ball(e, V(0.036, 0.024, 0.036) * s, [Color("d8607a"), Color("e8c45a"), Color("e9e2d2"), Color("8a6ac0")][k % 4], MB.SKIN, 7, 4)
static func _home(m: MB, look: int, i: int) -> void:
	var v := i % 3; var W: float = [3.5, 3.2, 3.9][v]; var D := 2.9; var z := D / 2; var H1 := 2.0; var paint: Color = PAINT[(i + look + 1) % 4]; var dx: float = [-0.75, 0.70, 0.0][v]; var gf: bool = v != 2
	var low := [[dx, -0.2, 0.86, 1.86]]; for x: float in ([0.75] if v == 0 else [-0.72] if v == 1 else [-1.25, 1.25]): low.append([x, 0.92, 0.62, 0.66])
	var high := []; for x: float in ([-0.65, 0.65] if v < 2 else [-1.1, 0.0, 1.1]): high.append([x, H1 + 0.48, 0.54, 0.68])
	_house(m, look, W, D, H1, 1.50, [1.65, 1.55, 2.25][look], gf, low, high, paint); Haven._door(m, dx, z + 0.02, 0.76, 1.54, paint)
	for q in low.slice(1): Haven._window(m, q[0], 1.25, z + 0.05, 0.56, 0.58, paint, true, true, 0.45)
	var lx := dx + (0.62 if v != 1 else -0.62); m.tube([V(lx, 1.72, z + 0.05), V(lx, 1.78, z + 0.20), V(lx, 1.72, z + 0.30)], [0.014, 0.012, 0.010], IRON, MB.METAL, 5); Haven._lantern(m, V(lx, 1.73, z + 0.30))
	_tub(m, V(dx + (1.35 if v != 1 else -2.0), 0, z + 0.34), 0.9)
	if v == 0: Haven._firewood(m, V(1.05, 0, -z - 0.36), 1.2, 0.8)
	elif v == 1: for q in [[W / 2 + 0.22, 0.5], [W / 2 + 0.24, 0.05]]: Wares.barrel(m, V(q[0], 0, q[1]), 0.72)
	else: Joinery.bench(m, T(V(-1.25, 0, z + 0.36)), 1.0, Props.OAK)
	Mason._feet(m, W, D, Haven.STONE, 0.8)

static func _inn(m: MB, look: int, i: int) -> void:
	var W := 5.8; var D := 3.4; var z := D / 2; var H1 := 2.15; var paint: Color = [Color("7b3f31"), Color("41635c"), Color("4a5378")][look]
	_house(m, look, W, D, H1, 1.65, [1.85, 1.70, 2.40][look], false, [[0.0, -0.2, 1.36, 1.98], [-1.75, 0.92, 0.96, 0.72], [1.75, 0.92, 0.96, 0.72]], [[-2.05, H1 + 0.52, 0.60, 0.74], [-0.70, H1 + 0.52, 0.60, 0.74], [0.70, H1 + 0.52, 0.60, 0.74], [2.05, H1 + 0.52, 0.60, 0.74]], paint)
	Haven._double(m, 0.0, z + 0.02, 1.16, 1.62, paint); m.face([V(-0.62, 0, z - 0.02), V(0.62, 0, z - 0.02), V(0.62, 1.75, z - 0.02), V(-0.62, 1.75, z - 0.02)], V(0, 0, 1), Props.glow(Color("d08a40"), 0.30), MB.WOOD)
	m.stone(V(0, -0.02, z + 0.34), V(0.85, 0.12, 0.34), Haven.STONE, 9)
	for x: float in [-1.75, 1.75]: Haven._window(m, x, 1.28, z + 0.05, 0.90, 0.64, paint, true, true, 0.60)
	# a gable of its own over the door, and the sign beneath
	var wood := Props.DARKW.lerp(Haven.GREYWOOD, 0.2); m.at = T(V(0, 0, z - 0.25), V(0, PI / 2, 0)); Mason.roof(m, 1.7, 2.0, H1 + 1.65, 1.15, [Color("7a5a3e"), Color("5a5550"), Color("59636e")][look]); if look == 2: _snow(m, 1.7, 2.0, H1 + 1.65, 1.15)
	m.at = T(V(0, 0, z + 0.32)); Haven._wash(m, -0.92, 0.92, H1 + 1.55, func(x: float) -> float: return H1 + 1.64 + 1.10 * (1.0 - absf(x) / 0.95), 0.06, 3.0, [[0.0, H1 + 1.80, 0.40, 0.44]]); for e: float in [-1.0, 1.0]: Mason.beam(m, V(e * 0.95, H1 + 1.62, 0.10), V(0, H1 + 2.74, 0.10), 0.10, 0.10, wood, V(0, 0, 1))
	Haven._window(m, 0.0, H1 + 2.02, 0.10, 0.36, 0.40, paint, false, true, 0.6); m.at = Transform3D.IDENTITY
	_sign(m, V(0, 2.72, z + 0.72), "quan_tro", paint, look)
	for e: float in [-0.95, 0.95]: m.tube([V(e, 1.92, z + 0.05), V(e, 1.98, z + 0.24), V(e, 1.92, z + 0.36)], [0.016, 0.014, 0.012], IRON, MB.METAL, 5); Haven._lantern(m, V(e, 1.93, z + 0.36))
	Joinery.bench(m, T(V(-1.80, 0, z + 0.42)), 1.3, Props.OAK); Joinery.bench(m, T(V(1.70, 0, z + 0.42)), 1.1, Props.OAK); Wares.barrel(m, V(2.62, 0, z + 0.40), 0.85); Joinery.mug(m, V(2.55, 0.75, z + 0.44)); Joinery.mug(m, V(2.72, 0.75, z + 0.36)); _tub(m, V(-2.75, 0, z + 0.36), 0.95)
	Haven._chimney(m, -1.9, -0.65, H1 + 2.2, H1 + 1.65 + [1.85, 1.70, 2.40][look] + 0.35, 0.50); Mason._feet(m, W, D, Haven.STONE, 0.8)

# ---------------------------------------------------------------- the square
static func _ringwall(m: MB, R: float, tall: float, thick: float, big: bool) -> void:
	var rows := maxi(1, roundi(tall / 0.17)); var hh := tall / rows
	for j in rows:
		var n := 13
		for k in n: var a := TAU * (k + 0.5 * (j % 2)) / n; Mason.hewn(m, T(V(sin(a) * R, hh * (j + 0.5) - 0.04, cos(a) * R), V(0, a, 0)), V(TAU * (R + thick / 2) / n - 0.02, hh - 0.014, thick), (GREYS if big else [Haven.STONE, Color("b3a68e"), Color("8b8578"), Color("a48f78")])[m.rng.randi() % 4].darkened(m.r(0, 0.15) + (0.14 if j == 0 else 0.0)), 0.022, Mason.HEWN, 0.25)
	for k in 9: var a := TAU * (k + 0.3) / 9; Mason.hewn(m, T(V(sin(a) * R, tall + 0.01, cos(a) * R), V(0, a, 0)), V(TAU * (R + thick / 2 + 0.04) / 9 - 0.012, 0.09, thick + 0.12), Color("b0a994").darkened(m.r(0, 0.12)), 0.022, Mason.HEWN, 0.2)
static func _well(m: MB, look: int) -> void:
	if look == 2: _spring(m); return
	var wood := Props.DARKW.lerp(Haven.GREYWOOD, 0.25); _ringwall(m, 0.62, 0.68, 0.24, look == 1); m.tube([V(0, 0.42, 0), V(0, 0.425, 0)], [0.52, 0.52], Color("1c3236"), MB.METAL, 20); m.tube([V(0, 0.0, 0), V(0, 0.66, 0)], [0.53, 0.53], Color("2c2a26"), MB.STONE, 18, 0.0, Vector3.ZERO, false)
	if look == 0:
		for e: float in [-1.0, 1.0]: Mason.beam(m, V(e * 0.80, -0.1, 0), V(e * 0.80, 2.05, 0), 0.14, 0.14, wood, V(0, 0, 1), true); Mason.beam(m, V(e * 0.80, 1.45, 0), V(e * 0.80, 1.98, 0.50), 0.08, 0.08, wood); Mason.beam(m, V(e * 0.80, 1.45, 0), V(e * 0.80, 1.98, -0.50), 0.08, 0.08, wood)
		Mason.roof(m, 1.75, 1.30, 2.0, 0.62, Color("7a5a3e"))
	else:
		m.tube(range(13).map(func(i): var a: float = PI * i / 12.0; return V(cos(a) * 0.74, 0.70 + sin(a) * 1.45, 0)), range(13).map(func(_i): return 0.032), IRON, MB.METAL, 8); m.tube(range(13).map(func(i): var a: float = PI * i / 12.0; return V(0, 0.70 + sin(a) * 1.45, cos(a) * 0.74)), range(13).map(func(_i): return 0.026), IRON, MB.METAL, 8)
		m.ball(V(0, 2.20, 0), Vector3.ONE * 0.075, GOLD, MB.METAL, 10, 7); m.tube([V(0, 2.24, 0), V(0, 2.48, 0)], [0.022, 0.004], GOLD, MB.METAL, 6); for k in 8: var a := TAU * k / 8.0; _hoop(m, T(V(cos(a) * 0.10, 2.10, sin(a) * 0.10), V(0, -a, 0)), 0.09, 0.010, IRON, MB.METAL, 10); Haven._lantern(m, V(0.0, 2.10, 0.40))
	var y := 1.42 if look == 0 else 1.18; var w := 0.92 if look == 0 else 0.72; m.tube([V(-w, y, 0), V(w, y, 0)], [0.045, 0.045], Props.OAK, MB.WOOD, 10); m.tube([V(-0.32, y, 0), V(0.32, y, 0)], [0.105, 0.105], Props.OAK.darkened(0.1), MB.WOOD, 14); for k in 9: _hoop(m, T(V(-0.20 + 0.05 * k, y, 0), V(0, PI / 2, 0)), 0.115, 0.016, Props.ROPE, MB.STRAW, 12)
	m.tube([V(w, y, 0), V(w + 0.05, y, 0), V(w + 0.05, y - 0.26, 0.10), V(w + 0.22, y - 0.26, 0.10)], [0.018, 0.018, 0.018, 0.022], IRON, MB.METAL, 6); Wares.cord(m, [V(0.05, y - 0.10, 0.09), V(0.05, 0.98, 0.09)], 0.013); Haven._bucket(m, V(0.05, 0.62, 0.09), 0.85); Haven._bucket(m, V(-0.95, 0, 0.55), 1.0); _tub(m, V(1.02, 0, 0.52), 0.75, 9)
	Wares.foot(m, 0.95, 0.95, 12, 10)
static func _spring(m: MB) -> void:      # the mountain has hot water: a round basin that is never cold, with a stone mouth it runs from
	_ringwall(m, 0.98, 0.46, 0.26, true); m.sheet(func(u: float, v: float) -> Vector3: var a := u * TAU; return V(cos(a) * v * 0.90, 0.34 + 0.012 * sin(v * 22.0 + a * 3.0), sin(a) * v * 0.90).lerp(V(0, 0.34, 0), 0.0 if v > 0.02 else 0.5), 28, 10, func(u: float, v: float) -> Color: return Props.glow(Color("5fb0b4").lerp(Color("c8ecec"), smoothstep(0.75, 1.0, v) + 0.4 * smoothstep(0.35, 0.0, v)), 0.10), MB.METAL, Vector2(1, 1))
	Mason.pier(m, 0, -1.10, -0.1, 1.55, 0.62, 0.42, Color("a8a397")); Mason.hewn(m, T(V(0, 1.62, -1.10)), V(0.80, 0.16, 0.56), Color("b8b3a6"), 0.03); m.ball(V(0, 1.02, -0.86), V(0.20, 0.22, 0.12), Color("9a978c"), MB.STONE, 14, 9); for e: float in [-1.0, 1.0]: m.ball(V(e * 0.075, 1.07, -0.755), V(0.028, 0.020, 0.014), Color("2a2a28"), MB.STONE, 7, 5); m.ball(V(e * 0.14, 1.22, -0.88), V(0.05, 0.075, 0.04), Color("9a978c"), MB.STONE, 8, 5)      # a bear's head, worn by hands
	m.tube([V(0, 0.95, -0.74), V(0, 0.90, -0.62), V(0, 0.72, -0.52), V(0, 0.36, -0.47)], [0.040, 0.048, 0.055, 0.080], Props.glow(Color("a8dcdc"), 0.18), MB.METAL, 9); m.ball(V(0, 1.74, -1.10), V(0.42, 0.10, 0.30), SNOW, MB.CLOTH, 14, 6)
	for k in 5: var a := 2.2 + 0.5 * k; m.ball(V(sin(a) * 1.0, 0.52, cos(a) * 1.0), V(0.20, 0.055, 0.15), SNOW.lerp(ASH, 0.3 * (k % 2)), MB.CLOTH, 10, 5, Basis(Vector3.UP, a))
	m.box(T(V(1.18, 0.30, 0.62), V(0, -0.7, 0)), V(0.34, 0.04, 0.24), Color("d8d2c4"), MB.CLOTH, 0.012); m.box(T(V(1.18, 0.14, 0.62), V(0, -0.7, 0)), V(0.40, 0.28, 0.30), Props.OAK, MB.WOOD, 0.02); m.box(T(V(1.18, 0.34, 0.62), V(0, -0.6, 0)), V(0.31, 0.04, 0.22), Color("a8584a"), MB.CLOTH, 0.012); Wares.foot(m, 1.25, 1.15, 8, 12)

static func _stall(m: MB, look: int, i: int) -> void:      # a stand of the market: i says what lies on it
	var W := 1.10; var wood := Props.OLD.lerp(Haven.GREYWOOD, 0.25 + 0.2 * float(look == 1)); var dye: Color = PAINT[(i + look * 2) % 4]; var up := V(0, 0, 1)
	for x: float in [-W, W]: Mason.beam(m, V(x, -0.1, 0.48), V(x, 1.92, 0.50), 0.09, 0.09, wood, up); Mason.beam(m, V(x, -0.1, -0.48), V(x, 2.25, -0.50), 0.09, 0.09, wood, up); Mason.beam(m, V(x, 0.74, -0.5), V(x, 0.74, 0.52), 0.07, 0.07, wood)
	for k in 7: Mason.hewn(m, T(V(0, 0.80 - 0.030 * k + 0.09, -0.42 + 0.150 * k), V(0.20, 0, 0)), V(W * 2 + 0.16, 0.035, 0.145), Props.OAK.darkened(m.r(0, 0.16)), 0.008, Mason.BEAM)
	m.board(V(-W, 0.70, 0.56), V(W, 0.70, 0.56), 0.05, 0.16, wood)
	_awning(m, -W - 0.18, W + 0.18, 2.34, -0.62, 1.30, dye, look); m.tube([V(-W - 0.15, 2.32, -0.60), V(W + 0.15, 2.32, -0.60)], [0.03, 0.03], wood, MB.WOOD, 7)
	var top := func(x: float, z: float) -> Vector3: return V(x, 0.915 - 0.20 * (z + 0.42), z)
	match i % 3:
		0:      # the garden
			for k in 6:
				var p: Vector3 = top.call(-0.80 + 0.32 * (k % 6), 0.22); m.tube([p, p + V(0, 0.10, 0)], [0.13, 0.155], Props.ROPE.darkened(0.25), MB.STRAW, 14, 0.02); var c: Array = [[Color("b5402e"), Color("c97a3a")], [Color("7d9a3c"), Color("a6b04a")], [Color("d88a30"), Color("c87828")], [Color("e8e0c8"), Color("d8c8a0")], [Color("6a3f6a"), Color("7a4a70")], [Color("c9a24a"), Color("a87a34")]][k]
				for j in 12: var a := j * 2.4; var q := 0.115 * sqrt(j / 12.0); m.ball(p + V(cos(a) * q, 0.11 + 0.045 * (1.0 - q / 0.12), sin(a) * q), V(0.042, 0.038, 0.042), m.shade(c[j % 2]), MB.LEATHER, 7, 5)
			for k in 5: var p: Vector3 = top.call(-0.78 + 0.38 * k, -0.18); m.ball(p + V(0, 0.09, 0), V(0.11, 0.10, 0.11), Color("8aa85a"), MB.LEATHER, 12, 7); for j in 8: var a := TAU * j / 8.0; m.leaf(p + V(cos(a) * 0.05, 0.01, sin(a) * 0.05), V(cos(a) * 0.10, 0.12, sin(a) * 0.10), V(-sin(a), 0, cos(a)) * 0.06, Color("5f8a44").lerp(Color("9ab86a"), m.r(0, 0.6)), 0.0, V(cos(a), 0.5, sin(a)))
			Wares.sack(m, V(-0.65, 0, 0.92), 0.7, true); Wares.crate(m, V(0.55, 0, 0.95), 0.8, 0.2, true)
		1:      # cloth and yarn
			for k in 9: var p: Vector3 = top.call(-0.76 + 0.38 * (k % 5) + 0.19 * (k / 5), 0.16 - 0.32 * (k / 5)); Wares.bale(m, T(p + V(0, 0.075, 0), V(0, PI / 2, 0)), 0.34, 0.075, [Color("50708a"), Color("8a3f4a"), Color("b39a4a"), Color("5f7a54"), Color("7a5a8a")][k % 5])
			for k in 6: var x := -0.90 + 0.36 * k; var c: Color = [Color("a8483a"), Color("d8c89a"), Color("41635c"), Color("c08a3c"), Color("5a5f8a"), Color("a8483a")][k]; m.sheet(func(u: float, v: float) -> Vector3: return V(x + lerpf(-0.15, 0.15, u), 2.02 - 0.62 * v, -0.46 + 0.035 * sin(u * 9.0 + k) * v), 10, 6, func(u: float, v: float) -> Color: return c.darkened(0.16 * float(v > 0.86 and v < 0.93) + 0.06 * sin(u * 9.0)), MB.CLOTH, Vector2(0.3, 0.6), V(0, 0, 1))
			for k in 7: m.ball((top.call(-0.72 + 0.24 * k, 0.40) as Vector3) + V(0, 0.05, 0), Vector3.ONE * 0.060, [Color("d8c89a"), Color("a8483a"), Color("5a7a8a")][k % 3], MB.STRAW, 10, 7)
		_:      # the potter
			for k in 7: Wares.jar(m, (top.call(-0.84 + 0.28 * k, 0.24 - 0.10 * (k % 2)) as Vector3), [0.62, 0.85, 0.55][k % 3], [Color("a5603c"), Color("5f7f86"), Color("c8b48a"), Color("7a4a3a")][k % 4])
			for k in 5: Joinery.bowl(m, top.call(-0.76 + 0.38 * k, -0.20), 0.12, [Color("a5603c"), Color("5f7f86"), Color("c8b48a")][k % 3], Color("6a4a30"))
			for k in 4: Joinery.jug(m, V(-0.75 + 0.50 * k, 0.0, 0.92 + 0.06 * (k % 2)), [1.2, 0.95, 1.3, 1.0][k], [Color("a5603c"), Color("5f7f86"), Color("c8b48a"), Color("7a4a3a")][k])
	Haven._lantern(m, V(0.0, 2.02, 0.52)); Wares.foot(m, 1.2, 0.7, 8, 8)

static func _lamp(m: MB, look: int) -> void:
	match look:
		0:
			Mason.beam(m, V(0, -0.15, 0), V(0, 2.75, 0), 0.13, 0.13, Props.DARKW, V(0, 0, 1)); Mason.beam(m, V(-0.12, 2.55, 0), V(0.72, 2.62, 0), 0.09, 0.09, Props.DARKW); Mason.beam(m, V(0.0, 2.10, 0), V(0.46, 2.56, 0), 0.07, 0.07, Props.DARKW, V(0, 0, 1)); m.at = Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * 1.35), V(0.60, 2.58, 0)); Haven._lantern(m, Vector3.ZERO); m.at = Transform3D.IDENTITY
			for k in 4: m.tube([V(0, 1.30 + 0.045 * k, 0), V(0, 1.335 + 0.045 * k, 0)], [0.10, 0.10], Props.ROPE, MB.STRAW, 9); 
			for e: float in [-1.0, 1.0]: m.sheet(func(u: float, v: float) -> Vector3: return V(e * 0.05 + e * 0.10 * v * v, 1.36 - 0.50 * v, 0.10 + 0.03 * sin(v * 5.0) + (u - 0.5) * 0.05), 2, 6, Color("d8a03c"), MB.CLOTH, Vector2(0.1, 0.5), V(0, 0, 1))
			for k in 5: m.stone(V(cos(k * 1.26) * 0.17, 0.03, sin(k * 1.26) * 0.17), V(0.11, 0.10, 0.10), Haven.STONE.darkened(m.r(0, 0.2)), 7)
		1:
			Wares.turned(m, V(0, 0, 0), [Vector2(0.17, -0.05), Vector2(0.17, 0.10), Vector2(0.12, 0.16), Vector2(0.075, 0.30), Vector2(0.060, 0.50), Vector2(0.045, 1.4), Vector2(0.060, 1.46), Vector2(0.045, 1.52), Vector2(0.038, 2.55), Vector2(0.07, 2.62), Vector2(0.004, 2.80)], IRON, MB.METAL, 12)
			for e: float in [-1.0, 1.0]: m.tube(range(9).map(func(i): var t: float = i / 8.0; return V(e * (0.04 + 0.50 * sin(t * PI / 2)), 2.15 + 0.42 * t - 0.10 * t * t * t, 0)), range(9).map(func(_i): return 0.018), IRON, MB.METAL, 7); _hoop(m, T(V(e * 0.22, 2.24, 0)), 0.085, 0.010, IRON, MB.METAL, 12); m.at = Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * 1.25), V(e * 0.54, 2.48, 0)); Haven._lantern(m, Vector3.ZERO); m.at = Transform3D.IDENTITY
		_:
			Mason.hewn(m, T(V(0, 0.08, 0)), V(0.56, 0.24, 0.56), Color("8f8f8a"), 0.03); Mason.pier(m, 0, 0, 0.18, 1.45, 0.30, 0.33, Color("a8a397")); Mason.hewn(m, T(V(0, 1.52, 0)), V(0.52, 0.12, 0.52), Color("b0ab9e"), 0.025); m.box(T(V(0, 1.78, 0)), V(0.24, 0.36, 0.24), Props.glow(LAMP, 0.85), MB.SKIN, 0.01)
			for x: float in [-0.17, 0.17]: for zz: float in [-0.17, 0.17]: Mason.hewn(m, T(V(x, 1.78, zz)), V(0.09, 0.42, 0.09), Color("a8a397"), 0.012)
			Mason.hewn(m, T(V(0, 2.03, 0)), V(0.60, 0.10, 0.60), Color("a19d92"), 0.025); Mason.hewn(m, T(V(0, 2.14, 0)), V(0.40, 0.14, 0.40), Color("a19d92"), 0.04); m.ball(V(0, 2.18, 0), V(0.30, 0.10, 0.30), SNOW, MB.CLOTH, 14, 6); m.ball(V(0.02, 0.18, 0.02), V(0.32, 0.07, 0.31), SNOW.lerp(ASH, 0.3), MB.CLOTH, 12, 4)
	Wares.foot(m, 0.24, 0.24, 6, 5)

static func _board(m: MB, look: int) -> void:      # what the town wants to know: rewards, the lost, prices, and a page about a black knight
	var wood := Props.DARKW.lerp(Haven.GREYWOOD, 0.2 + 0.2 * float(look == 1))
	for e: float in [-1.0, 1.0]: Mason.beam(m, V(e * 0.95, -0.15, 0), V(e * 0.95, 2.0, 0), 0.13, 0.13, wood, V(0, 0, 1), true); m.stone(V(e * 0.95, 0.02, 0.10), V(0.17, 0.11, 0.15), Haven.STONE, 8); Mason.beam(m, V(e * 0.95, 1.55, 0.0), V(e * 0.95, 1.95, 0.32), 0.06, 0.06, wood)
	for k in 6: Mason.hewn(m, T(V(0, 0.75 + 0.185 * k, 0.02), V(0, 0, m.r(-0.004, 0.004))), V(1.86, 0.178, 0.045), Props.OAK.darkened(m.r(0.05, 0.25)), 0.010, Mason.BEAM)
	m.at = T(V(0, 0, 0.12)); Mason.roof(m, 2.0, 0.62, 1.98, 0.34, [Color("7a5a3e"), Color("5a5550"), Color("59636e")][look]); if look == 2: _snow(m, 2.0, 0.62, 1.98, 0.34)
	m.at = Transform3D.IDENTITY; var ink := Color("3a3028")
	for q in [[-0.66, 1.46, 0.36, 0.46, -0.03, 0], [-0.24, 1.50, 0.30, 0.38, 0.05, 1], [0.22, 1.42, 0.42, 0.56, -0.02, 2], [0.68, 1.50, 0.32, 0.36, 0.04, 1], [-0.64, 0.96, 0.34, 0.34, 0.06, 1], [-0.20, 1.02, 0.34, 0.42, -0.05, 3], [0.66, 1.02, 0.34, 0.44, -0.04, 0], [0.24, 0.92, 0.30, 0.26, 0.05, 1]]:
		var t := T(V(q[0], q[1], 0.052), V(0, 0, q[4])); var w: float = q[2]; var h: float = q[3]; m.sheet(func(u: float, v: float) -> Vector3: return t * V((u - 0.5) * w, (0.5 - v) * h, 0.012 * sin(u * 5.0) * v + 0.035 * pow(v, 6.0) * u), 7, 7, PAPER.darkened(m.r(0.0, 0.14)), MB.CLOTH, Vector2(0.3, 0.4), V(0, 0, 1)); m.ball(t * V(0, h * 0.44, 0.012), Vector3.ONE * 0.013, [IRON, Color("a8402e")][q[5] % 2], MB.METAL, 6, 4)
		if q[5] == 2:      # a helmet with wings of a raven
			m.ball(t * V(0, 0.06, 0.016), V(0.075, 0.095, 0.006), ink, MB.CLOTH, 12, 6); for g: float in [-1.0, 1.0]: m.face([t * V(g * 0.05, 0.10, 0.019), t * V(g * 0.19, 0.20, 0.019), t * V(g * 0.17, 0.08, 0.019), t * V(g * 0.06, 0.04, 0.019)], V(0, 0, 1), ink, MB.CLOTH); m.box(t * T(V(g * 0.028, 0.06, 0.024)), V(0.030, 0.010, 0.004), PAPER, MB.CLOTH, 0.001)
			for k in 3: m.box(t * T(V(0, -0.11 - 0.045 * k, 0.018)), V(0.30 - 0.05 * k, 0.012, 0.002), ink, MB.CLOTH, 0.0005)
		else:
			for k in 5: var lw := w * m.r(0.45, 0.78); m.box(t * T(V(-w * 0.40 + lw / 2, h * 0.28 - h * 0.13 * k, 0.016)), V(lw, 0.010, 0.002), ink.lightened(0.15), MB.CLOTH, 0.0005)
			if q[5] == 3: m.ball(t * V(w * 0.25, -h * 0.30, 0.018), V(0.030, 0.030, 0.008), Color("a8302a"), MB.METAL, 8, 4)
	Wares.foot(m, 1.0, 0.3, 8, 6)

## A potter's kiln shaped like a bottle, its fire mouth to the street; what came out of it cools on boards.
static func _kiln(m: MB) -> void:
	var prof := func(y: float) -> float: return 1.28 * (1.0 - 0.10 * y) if y < 1.2 else lerpf(1.126, 0.30, sin(minf((y - 1.2) / 1.7, 1.0) * PI / 2)) if y < 2.9 else 0.30
	Wares.turned(m, Vector3.ZERO, range(16).map(func(i): var y: float = 3.38 * i / 15.0; return Vector2((prof.call(y) as float) - 0.03, y)), Color("5a4a42"), MB.STONE, 22); var y := -0.05
	while y < 3.40:
		var r: float = prof.call(maxf(y, 0.0)); var n := maxi(8, int(TAU * r / 0.27)); var o := m.r(0, 1)
		for k in n:
			var a := TAU * (k + o) / n; a = wrapf(a, -PI, PI)
			if y < 0.86 and absf(a) * r < 0.36 * (1.0 if y < 0.6 else 0.7): continue
			Mason.hewn(m, T(V(sin(a) * r, y + 0.065, cos(a) * r), V(0, a, 0)) * T(Vector3.ZERO, V(-0.0 if y < 1.2 or y > 2.85 else -0.42, 0, 0)), V(TAU * r / n - 0.016, 0.118, 0.10), BRICK[m.rng.randi() % 4].lerp(Mason.SOOT, clampf((y - 2.4) * 0.7, 0.0, 0.65)).darkened(m.r(0, 0.14)), 0.010, Mason.HEWN, 0.12, 20)
		y += 0.130
	for k in 7: var a := PI * k / 6.0; Mason.hewn(m, T(V(-cos(a) * 0.40, 0.52 + sin(a) * 0.36, 1.30), V(-0.05, 0, PI / 2 - a)), V(0.15, 0.17, 0.20), Color("9c9488"), 0.02)
	for e: float in [-1.0, 1.0]: Mason.pier(m, e * 0.40, 1.30, -0.05, 0.52, 0.16, 0.20, Color("9c9488"))
	m.box(T(V(0, 0.36, 1.10)), V(0.66, 0.80, 0.10), Color("140c08"), MB.LEATHER); for k in 16: m.stone(V(m.r(-0.28, 0.28), m.r(0.0, 0.16), 1.20 + m.r(-0.03, 0.08)), Vector3.ONE * m.r(0.05, 0.09), Props.glow(Color("ff5a1a").lerp(Color("ffb040"), m.r(0, 0.7)), m.r(0.6, 0.95)), 5)
	for k in 6: var a := m.r(-0.2, 0.2); m.leaf(V(-0.20 + 0.08 * k, 0.10, 1.19), V(a * 0.3, m.r(0.22, 0.42), 0.02), V(0.055, 0, 0), Props.glow(Color("ffa036"), 0.9), 0.0, V(0, 0, 1))
	for e: float in [-1.0, 1.0]:
		m.board(V(e * 0.85, 0.30, 1.52), V(e * 1.75, 0.30, 1.12), 0.34, 0.04, Props.OAK); for q in [[0.92, 1.49], [1.68, 1.15]]: m.box(T(V(e * q[0], 0.13, q[1])), V(0.10, 0.30, 0.24), Color("7a4a3c"), MB.STONE, 0.015)
		for k in 4: Wares.jar(m, V(e * (0.95 + 0.23 * k), 0.325, 1.475 - 0.102 * k), [0.55, 0.78, 0.62, 0.70][k], [Color("a5603c"), Color("5f7f86"), Color("c8b48a"), Color("7a4a3a")][(k + int(e > 0)) % 4])
	Wares.foot(m, 1.35, 1.35, 10, 10)

## The oak at the fork of the roads, older than the roads. A bench goes round it; from its boughs hang lamps, and ribbons with the names of those who are still on their way.
static func _oak(m: MB, i: int) -> Array:
	var l := MB.new(77 + i); var pal := Props.PAL; Props.PAL = [Color("2c3a1a"), Color("7a8f38"), Color("a89a38"), Color("56743a")]; var bark := Color("6a5842"); Relics.bole(m, 3.3, 0.86, 13, 0.9, bark)
	m.tube([V(0, -0.2, 0), V(0.03, 1.2, 0), V(0, 2.3, 0.04), V(0, 3.2, 0)], [0.86, 0.66, 0.60, 0.42], bark, MB.BARK, 16, 0.08)
	for k in 8:
		var a := TAU * k / 8.0 + m.r(-0.2, 0.2) + i; var d := V(cos(a), 0, sin(a)); var L := m.r(2.2, 3.0) * (0.8 if d.z > 0.4 else 1.0); var y0 := m.r(1.9, 2.7); var q := [d * 0.30 + V(0, y0, 0), d * L * 0.35 + V(0, y0 + 0.55, 0), d * L * 0.70 + V(m.r(-0.25, 0.25), y0 + 0.95, m.r(-0.25, 0.25)), d * L + V(0, y0 + 1.55, 0)]
		m.tube(q, [0.30, 0.22, 0.14, 0.04], bark.darkened(m.r(0, 0.12)), MB.BARK, 9, 0.08)
		for j in 2: var o: Vector3 = q[1 + j]; var e := (d + V(m.r(-0.9, 0.9), m.r(0.3, 0.8), m.r(-0.9, 0.9))).normalized(); m.tube([o, o + e * 0.55, o + e * 1.05 + V(0, 0.1, 0)], [0.10, 0.06, 0.015], bark, MB.BARK, 6, 0.08); Props._clump(l, o + e * 1.05, 0.74, 130)
		Props._clump(l, q[3], 0.95, 210)
		if k % 2 == 0 or d.z > 0.2: var p: Vector3 = (q[2] as Vector3) - V(0, 0.08, 0); var drop := m.r(0.5, 0.9); Wares.cord(m, [p, p - V(0, drop, 0)], 0.008); m.at = Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * 1.15), p - V(0, drop, 0)); Haven._lantern(m, Vector3.ZERO); m.at = Transform3D.IDENTITY
		for j in 4: var p: Vector3 = (q[1] as Vector3).lerp(q[2], 0.2 + 0.25 * j) - V(0, 0.10, 0); var c: Color = [Color("b8402e"), Color("e8dcc0"), Color("d8a03c"), Color("41707c")][(j + k) % 4]; var ph := m.r(0, 6); m.sheet(func(u: float, v: float) -> Vector3: return p + V((u - 0.5) * 0.055 + 0.05 * sin(v * 4.0 + ph) * v, -0.55 * v, 0.04 * cos(v * 5.0 + ph) * v), 2, 7, func(_u: float, v: float) -> Color: return c.darkened(0.12 * float(int(v * 14.0) % 3 == 1)), MB.CLOTH, Vector2(0.1, 0.5), V(0, 0, 1))
	Props._clump(l, V(0, 4.9, 0), 1.25, 300); Props._clump(l, V(0.7, 4.4, 0.5), 0.95, 180); Props._clump(l, V(-0.8, 4.5, -0.4), 0.95, 180); Props.PAL = pal
	for k in 8:      # the bench, in eight pieces
		var a := TAU * (k + 0.5) / 8.0; var t := T(V(sin(a) * 1.55, 0, cos(a) * 1.55), V(0, a, 0)); for j in 3: Mason.hewn(m, t * T(V(0, 0.44, -0.13 + 0.13 * j)), V(1.20 + 0.10 * (j - 1), 0.045, 0.122), Props.OAK.darkened(m.r(0, 0.15)), 0.010, Mason.BEAM)
		m.at = T(V(sin(a - PI / 8) * 1.62, 0, cos(a - PI / 8) * 1.62), V(0, a - PI / 8, 0)); for zz: float in [-0.13, 0.13]: Mason.beam(m, V(0, -0.05, zz), V(0, 0.43, zz * 0.8), 0.07, 0.07, Props.DARKW); m.at = Transform3D.IDENTITY
	for k in 26: var a := m.r(0, TAU); var q := m.r(0.9, 2.6); m.leaf(V(cos(a) * q, 0.03, sin(a) * q), V(m.r(-0.1, 0.1), 0.01, m.r(-0.1, 0.1)), V(m.r(-0.05, 0.05), 0, m.r(-0.05, 0.05)), [Color("a88a38"), Color("8a6a30"), Color("7a8f38")][k % 3], 0.0, Vector3.UP)
	for k in 9: var a := k * 2.4; m.ball(V(cos(a) * m.r(1.0, 2.2), 0.03, sin(a) * m.r(1.0, 2.2)), V(0.028, 0.034, 0.028), Color("8a6a34"), MB.WOOD, 7, 5)
	Wares.foot(m, 1.3, 1.3, 14, 8); return [m, l]
