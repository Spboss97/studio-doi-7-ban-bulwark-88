class_name Workplace
extends RefCounted
## Where people work: before whoever has a trade stand the things of that trade, each exactly where the hand that holds the tool comes down
## (measured on the bodies: nan/tay_lam.gd). World asks for it as it sets the people down. A place is one mesh for each person.

## who -> pieces: [what, x, z, turn in degrees], as he sees it: +z before him, +x at his left. The first is what he works at. "=NAME" is a thing of the maps.
const KIT := {
	"tho_ren": [["anvil", 0.0, 0.70, 0], ["hearth", 1.42, 0.42, -100], ["pail", -0.82, 0.72, 0], ["blades", -1.35, -0.10, 80]],
	"lai_buon": [["t_flasks", 0.0, 0.78, 0], ["sacks", -1.12, 0.45, 20], ["box", 1.10, 0.40, 25]],
	"npc_01": [["ash", 0.02, 0.62, 0], ["t_keys", 1.15, 0.25, -80], ["sacks", -1.0, 0.35, 0]],
	"npc_02": [["skeps", 0.0, 1.05, 0], ["jars", -1.05, 0.35, 0]],
	"npc_03": [["=pots", 0.55, 1.15, 20], ["=net_heap", -1.35, 0.35, 0]],
	"npc_04": [["=ore", 0.0, 1.15, 0], ["=mine_cart", 1.65, 0.10, 80]],
	"npc_05": [["t_candles", 0.0, 0.72, 0], ["lectern", 1.10, 0.35, -70]],
	"npc_06": [["=net_rack", 0.0, 1.15, 0], ["=casks", -1.75, 0.10, 60]],
	"npc_07": [["rug", 0.0, 0.10, 0], ["seat", 0.0, 1.75, 0], ["seat", 0.95, 1.55, 0], ["seat", -0.95, 1.55, 0]],
	"npc_08": [["=sword_grave", 0.0, 1.25, 0], ["=sword_grave", -1.15, 0.55, 40], ["box", 1.05, 0.10, 0]],
	"npc_09": [["marver", 0.10, 1.17, 0], ["kiln", 1.55, 0.55, -95], ["pail", -0.85, 0.65, 0]],
	"npc_10": [["lectern", 0.0, 0.95, 0], ["=candles", -1.05, 0.40, 0], ["flowers", 0.95, 0.35, 0]],
	"lunet": [["moths", 0.15, 0.85, 0], ["jars", -0.95, 0.40, 0]],
	"nesta": [["t_herbs", 0.0, 0.66, 0], ["pail", 0.95, 0.25, 0]],
	"carys": [["t_cloth", 0.0, 0.72, 0]],
	"gunnar": [["vein", 0.04, 1.02, 0], ["=ore", -1.35, 0.35, 0], ["pail", 0.95, 0.45, 0]],
	"bram": [["seat", 0.95, 0.0, 0], ["wood", -1.05, 0.15, 90]],
	"odo": [["hide", 1.25, 0.10, -60], ["wood", -1.05, 0.25, 90]],
	"maud": [["=wash_tub", 0.95, 0.35, 0], ["t_cloth", -1.15, 0.20, 80]],
	"anselm": [["lectern", 0.0, 0.80, 0], ["=candles", 0.95, 0.35, 0]],
	"pip": [["=net_heap", 1.05, 0.25, 0], ["box", -1.0, 0.15, 10]],
	"edric": [["blades", 1.25, 0.0, -80], ["seat", -0.95, 0.10, 0]],
	"linh_ma": [["=sword_grave", 1.05, 0.10, 0], ["=sword_grave", -1.05, 0.0, 0]],
	"hien_gia": [["rug", 0.0, 0.10, 0], ["=candles", 1.05, 0.40, 0]],
	"elen": [["flowers", 0.85, 0.35, 0], ["flowers", -0.85, 0.30, 0]],
	"ke_dan_0": [["t_cloth", 0.0, 0.72, 0]], "ke_dan_2": [["t_herbs", 0.0, 0.72, 0]],      # those who tell a hidden tale
	"quang": [["=ore", 1.05, 0.55, 0], ["t_tools", -1.0, 0.45, 80]],
	"chu_giap": [["armour", 0.95, 0.60, 0], ["t_tools", -0.95, 0.45, 80]],
	"chu_vu_khi": [["wheel", 0.90, 0.60, 0], ["blades", -1.20, 0.25, 80]],
	"chu_duoc": [["t_flasks", 0.0, 0.78, 0]],
	"chu_tro": [["t_mugs", 0.0, 0.78, 0]],
	"chu_trang_suc": [["t_jewels", 0.0, 0.74, 0]],
	"chu_tap_hoa": [["box", 1.0, 0.45, 15], ["sacks", -1.05, 0.40, 0]],
	"thuoc": [["t_herbs", 0.0, 0.74, 0], ["=cauldron", 1.35, 0.35, 0]]}
## how much ground each piece takes (a round foot), and whether it stops feet
const FOOT := {"anvil": 0.33, "hearth": 0.52, "pail": 0.20, "blades": 0.48, "sacks": 0.36, "box": 0.36, "ash": 0.0, "skeps": 0.50, "jars": 0.30, "lectern": 0.26, "rug": 0.0, "seat": 0.20, "marver": 0.28, "kiln": 0.58, "flowers": 0.22, "moths": 0.14, "vein": 0.40, "wood": 0.42, "hide": 0.50, "armour": 0.26, "wheel": 0.34,
	"=pots": 0.60, "=net_heap": 0.50, "=ore": 0.55, "=mine_cart": 0.68, "=net_rack": 0.60, "=casks": 0.68, "=sword_grave": 0.42, "=candles": 0.40, "=wash_tub": 0.46, "=cauldron": 0.55}
const WAY := 0.90      # room for a man to walk through
const LAMP := {"hearth": [Vector3(0, 0.95, 0.35), Color("ff7a2c"), 1.7, 4.4], "kiln": [Vector3(0, 0.95, 0.75), Color("ff8a35"), 1.7, 4.4], "t_candles": [Vector3(0, 1.15, 0), Color("ffc060"), 1.0, 3.2], "moths": [Vector3(0, 1.62, 0.1), Color("a8d8ff"), 1.4, 4.2], "=candles": [Vector3(0, 0.8, 0), Color("ffc060"), 1.2, 3.6]}
const V := Vector3.ZERO; const OAK := Color("7d5c3a"); const PALE := Color("a98d66"); const IRON := Color("4b4d52"); const CLAY := Color("a5633f"); const STRAW := Color("c2a05a"); const LINEN := Color("cfc4a8")
var w: Node3D; var last := []; var done := {}      # who and where -> how many pieces stand there
static func T(p: Vector3, e := Vector3.ZERO) -> Transform3D: return Transform3D(Basis.from_euler(e), p)
static func of(who: String) -> String: return "chu_vu_khi" if who.begins_with("chu_vu_khi") else who
static func foot(k: String) -> float: return 0.40 if k.begins_with("t_") else FOOT[k]
static func out(p: Vector2, turn: float, x: float, z: float) -> Vector2: return p + Vector2(x * cos(turn) + z * sin(turn), -x * sin(turn) + z * cos(turn))

## Which of his things have room here: nothing solid under them, off the way through the map, level with his feet.
func fits(who: String, p: Vector2, turn: float, other := false, sure := false) -> Array:      # other: what stands at his sides changes places. sure: look closely whether the ways stay open where it is narrow
	var l := []; var y := Land.floor_at(p.x, p.y)
	for q in KIT.get(of(who), []):
		if other and absf(q[1]) > 0.5: q = [q[0], -q[1], q[2], -q[3]]
		var a := out(p, turn, q[1], q[2]); var r: float = foot(q[0]); var h: float = Land.floor_at(a.x, a.y) - y
		if not Hero.dry(a) or not Land.open(a.x, a.y) or Land.deck(a.x, a.y) > -9.0 or absf(h) > (0.07 if l.is_empty() and q == KIT[of(who)][0] else 0.22) or w.roads.room(a) < r + 0.02: continue
		var gap: float = w.roads.room(a) - r; if gap > 0.12 and gap < WAY and w.roads.room(a) < Way.CAP - 0.02 and not (sure and still_open(a, r)): continue      # between it and what stands there: either a way for him or none at all
		if w.plan.get("things", []).any(func(t): return (t[0] == "campfire" and a.distance_to(Vector2(t[1], t[2])) < r + 2.7) or ((t[0] in ["chest", "bench"] or t[0] in Joinery.SEATS) and a.distance_to(Vector2(t[1], t[2])) < r + 1.35)): continue      # people sit there, and open it
		if w.trail.any(func(t): return a.distance_to(t) < r + 0.42): continue
		if w.taken.any(func(t): return t[1] == 0.45 and a.distance_to(t[0]) < r + 0.30 + (0.10 if sure else WAY) and t[0].distance_to(p) > 0.1): continue
		l.append(q)
	return l

static func longer(a: Array, b: Array) -> Array: return b if b.size() > a.size() else a
## With this in place, does one still get wherever one got before? Looked at only where it is narrow.
var base := PackedInt32Array(); const MAN := 0.36
func still_open(a: Vector2, r: float) -> bool:
	var g: Way = w.roads; var from := Vector2(w.plan.start[0], w.plan.start[1]); if base.is_empty(): base = g.spread(from, MAN)
	var l := g.land.duplicate(); var v := g.air.duplicate(); g.block(a, r); var now := g.spread(from, MAN); var ok := true
	for k in now.size(): if now[k] == Way.FAR and base[k] < Way.FAR and g.land[k] >= MAN: ok = false; break
	g.land = l; g.air = v; return ok

## The turn in which most of it has room: as he was to stand, else a little to either side. [turn, pieces]
func best(who: String, p: Vector2, turn: float, sure := false) -> Array:
	var b := [turn, []]; var all: int = KIT.get(of(who), []).size()
	for k in 16:
		var t := turn + (k / 2 + 1) / 2 * (1 if (k / 2) % 2 else -1) * TAU / 8; var l := fits(who, p, t, k % 2 == 1, sure); if l.size() > b[1].size() and (l[0] == KIT[of(who)][0] or b[1].is_empty()): b = [t, l]
		if b[1].size() == all: break
	return b

## All he needs is there: used while a spot for him is looked for.
func good(who: String, p: Vector2, turn: float, part := 1.0) -> bool:
	if not KIT.has(of(who)): return true
	var b := best(who, p, turn); var most: Array = KIT[of(who)]; return b[1].size() >= ceili(most.size() * part) and (part == 0.0 or b[1][0] == most[0] and (who != "tho_ren" or b[1].any(func(q): return q[0] == "hearth")))      # no smith without a fire

## A smith goes to the anvil that stands near: [where, turn], or [] when there is none he can reach.
func at_anvil(p: Vector2) -> Array:
	var near := []; for q in w.plan.get("things", []): if q[0] == "anvil" and Vector2(q[1], q[2]).distance_to(p) < 5.0: near.append(q)
	near.sort_custom(func(a, b): return Vector2(a[1], a[2]).distance_to(p) < Vector2(b[1], b[2]).distance_to(p))
	for q in near:
		var a := Vector2(q[1], q[2]); var l := []
		for back in [0.0, PI]: var t: float = deg_to_rad(q[3]) + back; var s := out(a, t, 0.0, -0.70); if w.roads.room(s) > 0.31 and Hero.dry(s) and w.trail.all(func(e): return s.distance_to(e) > 0.75): l.append([s, t])
		l.sort_custom(func(x, y): return x[0].distance_to(p) < y[0].distance_to(p)); if l: return l[0]
	return []

## Sets his things down. Gives back how he is to stand: [where, turn].
func dress(who: String, p: Vector2, turn: float, may_turn := true) -> Array:
	var key := "%s %.2f %.2f" % [who, p.x, p.y]; if done.has(key): return [p, done[key][0]]
	var had: Array = at_anvil(p) if who == "tho_ren" else []; var l: Array
	if had: p = had[0]; turn = had[1]; l = longer(fits(who, p, turn, false, true), fits(who, p, turn, true, true)).filter(func(q): return q[0] == "pail"); l.push_front(["bar", 0.0, 0.70, 0])
	elif may_turn:
		var b := best(who, p, turn); if b[1].size() < KIT.get(of(who), []).size(): b = best(who, p, turn, true)
		turn = b[0]; l = b[1]
	else: l = longer(fits(who, p, turn, false, true), fits(who, p, turn, true, true))
	key = "%s %.2f %.2f" % [who, p.x, p.y]; done[key] = [turn, l]; last = l; if l.is_empty(): return [p, turn]
	var y := Land.floor_at(p.x, p.y); var m := MB.new(abs(hash(key)) % 9973 + 1); var first := true
	for q in l:
		var a := out(p, turn, q[1], q[2]); var h := 0.0 if first else Land.floor_at(a.x, a.y) - y; first = false; var t := T(Vector3(q[1], h, q[2]), Vector3(0, deg_to_rad(q[3]), 0)); var r: float = 0.0 if q[0] == "bar" else foot(q[0])
		if q[0].begins_with("="): add(m, w._make(q[0].substr(1), abs(hash(key)) % 2)[0], t)
		else: m.at = t; piece(m, q[0]); m.at = Transform3D.IDENTITY
		if r > 0.0: w.solid(Vector3(a.x, 0, a.y), 0.0, Vector2(r, 0)); w.roads.block(a, r); base = PackedInt32Array()
		var g := Transform3D(Basis(Vector3.UP, turn), Vector3(p.x, y, p.y))
		if LAMP.has(q[0]): var o: Array = LAMP[q[0]]; w.lamp(g * t * (o[0] as Vector3), o[1], o[2], o[3], false)
		if q[0] == "hearth": w.fires.append(["hearth", g * t * V, turn + deg_to_rad(q[3])])
	var n: Node3D = w.put([m.mesh(w.sm("thing", {"mossy": 0.0, "window": 1.0}))], p.x, p.y, turn, Vector2.ZERO, 1.0, y); n.name = "Workplace"; return [p, turn]

static func add(m: MB, b: MB, t: Transform3D) -> void:      # what is made elsewhere, taken in whole
	var k := m.v.size(); for i in b.v.size(): m.v.append(t * b.v[i]); m.n.append((t.basis * b.n[i]).normalized())
	m.c.append_array(b.c); m.uv.append_array(b.uv); m.uv2.append_array(b.uv2); for i in b.ix: m.ix.append(k + i)

# ---------------------------------------------------------------- the pieces
static func table(m: MB, wide: float, deep: float, high: float, col := OAK) -> void:
	for i in 3: m.box(T(Vector3(0, high - 0.02, (i - 1) * deep / 3)), Vector3(wide, 0.04, deep / 3 - 0.006), col, MB.WOOD, 0.008)
	for x: float in [-1.0, 1.0]:
		for z: float in [-1.0, 1.0]: m.board(Vector3(x * (wide / 2 - 0.05), -0.05, z * (deep / 2 - 0.02)), Vector3(x * (wide / 2 - 0.09), high - 0.04, z * (deep / 2 - 0.06)), 0.055, 0.055, col.darkened(0.12), Vector3.RIGHT)
		m.box(T(Vector3(x * (wide / 2 - 0.08), high - 0.08, 0)), Vector3(0.04, 0.07, deep - 0.10), col.darkened(0.1)); m.box(T(Vector3(x * (wide / 2 - 0.065), 0.20, 0)), Vector3(0.035, 0.045, deep - 0.08), col.darkened(0.18))
	m.box(T(Vector3(0, 0.20, 0)), Vector3(wide - 0.14, 0.045, 0.045), col.darkened(0.18))

static func cup(m: MB, p: Vector3, r: float, h: float, col: Color, stuff := MB.WOOD) -> void: Wares.turned(m, p, [Vector2(r * 0.8, 0.0), Vector2(r, h * 0.5), Vector2(r * 0.96, h), Vector2(r * 0.80, h * 0.98), Vector2(r * 0.78, h * 0.35), Vector2(0.002, h * 0.30)], col, stuff, 12)
static func stones(m: MB, wide: float, deep: float, high: float, col: Color) -> void:      # a block laid of rough stones
	m.box(T(Vector3(0, high / 2 - 0.04, 0)), Vector3(wide - 0.06, high + 0.06, deep - 0.06), col.darkened(0.45), MB.STONE, 0.02); var rows := maxi(2, roundi(high / 0.17)); var h := high / rows
	for j in rows:
		for s in 4:
			var L := wide if s % 2 == 0 else deep; var n := maxi(2, roundi(L / 0.24)); var o := 0.5 * (j % 2)
			for i in n: var x := (i + 0.5 + (o - 0.25) * 0.5) / n * L - L / 2; var e := Basis(Vector3.UP, s * PI / 2); m.box(Transform3D(e, e * Vector3(x, (j + 0.5) * h, (deep if s % 2 == 0 else wide) / 2 - 0.05)), Vector3(L / n - 0.012, h - 0.012, 0.13), col.lerp(Color("6f6a62"), m.r(0, 0.6)), MB.STONE, 0.022)
static func coals(m: MB, p: Vector3, rx: float, rz: float, n := 42) -> void: for i in n: var a := m.r(0, TAU); var q := sqrt(m.r(0, 1)); Wares.rock(m, p + Vector3(cos(a) * q * rx, m.r(0, 0.05) * (1.4 - q), sin(a) * q * rz), Vector3.ONE * m.r(0.025, 0.05), Wares.COAL if i % 4 == 0 else Wares.glow(Color("ff5212").lerp(Color("ffa030"), m.r(0, 0.7)), m.r(0.4, 0.95)), 0)
static func blade(m: MB, t: Transform3D, L: float) -> void:
	Wares.plate(m, t, [Vector2(-0.024, 0.0), Vector2(0.024, 0.0), Vector2(0.019, L * 0.82), Vector2(0.0, L), Vector2(-0.019, L * 0.82)], 0.012, Color("a9b0b8"), MB.METAL); m.box(t * T(Vector3(0, -0.012, 0)), Vector3(0.17, 0.024, 0.03), IRON, MB.METAL, 0.006); m.tube([t * Vector3(0, -0.02, 0), t * Vector3(0, -0.15, 0)], [0.013, 0.012], Color("5a3f2b"), MB.LEATHER, 7); m.ball(t * Vector3(0, -0.165, 0), Vector3.ONE * 0.022, IRON, MB.METAL)

static func piece(m: MB, k: String) -> void:
	match k:
		"anvil": add(m, Wares.anvil(99), m.at); piece(m, "bar")
		"bar":      # the iron, still white from the fire, and the tongs that lead to his left hand
			var a := Vector3(-0.13, 0.818, 0.035); var b := Vector3(0.05, 0.820, -0.045); m.board(a, b, 0.030, 0.018, Wares.glow(Color("ff7a24"), 0.95), Vector3.UP, MB.METAL, 0.004); m.board(b, b + (b - a) * 0.35, 0.028, 0.017, Wares.glow(Color("b8300e"), 0.55), Vector3.UP, MB.METAL, 0.004)
			for s: float in [-1.0, 1.0]: m.tube([b + Vector3(0.02, 0.012 * s, -0.01), b + Vector3(0.07, 0.016 * s, -0.045), Vector3(0.155, 0.850 - 0.006 * s, -0.135), Vector3(0.200, 0.872 + 0.016 * s, -0.215), Vector3(0.245, 0.895 + 0.030 * s, -0.300)], [0.009, 0.011, 0.012, 0.009, 0.008], IRON, MB.METAL, 6)
			for i in 9: var c := i * 2.4; Wares.rock(m, Vector3(cos(c) * m.r(0.35, 0.6), 0.01, sin(c) * m.r(0.35, 0.6)), Vector3.ONE * m.r(0.010, 0.020), IRON, 0)
		"hearth":      # mouth to +z
			stones(m, 0.92, 0.72, 0.66, Color("7d5746")); m.box(T(Vector3(0, 0.66, 0.02)), Vector3(0.62, 0.05, 0.46), Wares.COAL, MB.STONE); coals(m, Vector3(0, 0.69, 0.04), 0.27, 0.19)
			for x: float in [-1.0, 1.0]: m.box(T(Vector3(x * 0.39, 0.74, 0.0)), Vector3(0.13, 0.17, 0.66), Color("6f5a4c"), MB.STONE, 0.03)
			m.at = m.at * T(Vector3(0, 0.62, -0.28)); stones(m, 0.92, 0.17, 0.62, Color("6b5046")); m.at = m.at * T(Vector3(0, -0.62, 0.28))
			m.board(Vector3(0.62, 0.62, -0.18), Vector3(0.62, 0.70, 0.30), 0.30, 0.03, OAK); m.board(Vector3(0.62, 0.50, -0.18), Vector3(0.62, 0.42, 0.30), 0.30, 0.03, OAK); m.ball(Vector3(0.62, 0.56, 0.10), Vector3(0.13, 0.11, 0.22), Color("5a3a26"), MB.LEATHER)      # the bellows
			m.tube([Vector3(0.62, 0.56, -0.16), Vector3(0.52, 0.60, -0.24), Vector3(0.40, 0.66, -0.20)], [0.04, 0.03, 0.022], IRON, MB.METAL, 8); for z: float in [-0.12, 0.24]: m.board(Vector3(0.62, -0.05, z), Vector3(0.62, 0.45, z), 0.05, 0.05, OAK.darkened(0.2), Vector3.RIGHT)
			m.tube([Vector3(-0.30, 0.74, 0.50), Vector3(-0.10, 0.75, 0.22), Vector3(0.0, 0.735, 0.08)], [0.010, 0.011, 0.012], IRON, MB.METAL, 6)
		"kiln":      # the glass furnace: a dome, its mouth glowing to +z
			Wares.turned(m, V, [Vector2(0.60, -0.05), Vector2(0.60, 0.42), Vector2(0.57, 0.78), Vector2(0.48, 1.10), Vector2(0.33, 1.34), Vector2(0.17, 1.46), Vector2(0.15, 1.72), Vector2(0.11, 1.72), Vector2(0.10, 1.5)], func(u: float, h: float) -> Color: return Color("8d5f49").lerp(Color("5b463c"), 0.5 + 0.5 * sin(u * 31.0 + h * 40.0)), MB.STONE, 26, 0.03)
			for i in 9: var a := PI * i / 8.0; m.box(T(Vector3(cos(a) * 0.23, 0.80 + sin(a) * 0.21, 0.545), Vector3(0, 0, a - PI / 2)), Vector3(0.10, 0.09, 0.12), Color("a08874"), MB.STONE)
			m.ball(Vector3(0, 0.85, 0.50), Vector3(0.19, 0.16, 0.075), Wares.glow(Color("ffa63a"), 1.0), MB.STONE); m.box(T(Vector3(0, 0.76, 0.60)), Vector3(0.52, 0.06, 0.22), Color("8b8074"), MB.STONE); m.tube([Vector3(0.36, 0.0, 0.62), Vector3(0.22, 0.80, 0.60)], [0.011, 0.011], IRON, MB.METAL, 6)
		"marver":      # the slab on which the hot glass is rolled
			stones(m, 0.46, 0.40, 0.50, Color("7f7a72")); m.box(T(Vector3(0, 0.535, 0)), Vector3(0.54, 0.05, 0.46), Color("767c84"), MB.METAL, 0.008); for i in 3: m.ball(Vector3(-0.20 + 0.07 * i, 0.59, 0.17), Vector3.ONE * 0.032, [Color("5fc7c0"), Color("d17fd6"), Color("f0b43c")][i], MB.METAL)
		"pail": Wares.bucket(m, V, 1.15)
		"sacks": Wares.sack(m, Vector3(-0.12, 0, 0), 1.0); Wares.sack(m, Vector3(0.20, 0, 0.10), 0.80, true)
		"box": Wares.crate(m, V, 1.0, 0.0, true)
		"wood":
			for i in 3: m.tube([Vector3(-0.36, 0.09, (i - 1) * 0.19), Vector3(0.36, 0.09, (i - 1) * 0.19)], [0.09, 0.088], Props.BARKC, MB.BARK, 10); for s: float in [-1.0, 1.0]: Wares.ends(m, Vector3(s * 0.361, 0.09, (i - 1) * 0.19), Vector3(s, 0, 0), 0.088)
			for i in 2: m.tube([Vector3(-0.34, 0.25, (i - 0.5) * 0.19), Vector3(0.35, 0.25, (i - 0.5) * 0.19)], [0.086, 0.09], Props.BARKC, MB.BARK, 10); for s: float in [-1.0, 1.0]: Wares.ends(m, Vector3(0.351 if s > 0 else -0.341, 0.25, (i - 0.5) * 0.19), Vector3(s, 0, 0), 0.086)
		"seat": Joinery._stool(m, PALE)
		"blades":      # a rack: two posts, a rail, what waits for its edge
			for x: float in [-0.42, 0.42]: m.board(Vector3(x, -0.05, -0.14), Vector3(x, 0.95, 0.02), 0.06, 0.05, OAK, Vector3.RIGHT); m.board(Vector3(x, -0.05, 0.20), Vector3(x, 0.60, 0.0), 0.05, 0.04, OAK.darkened(0.15), Vector3.RIGHT)
			for y: float in [0.22, 0.86]: m.box(T(Vector3(0, y, -0.02 if y > 0.5 else 0.06)), Vector3(0.94, 0.06, 0.05), OAK)
			for i in 3: blade(m, T(Vector3((i - 1) * 0.24, 1.10 - 0.05 * (i % 2), 0.05), Vector3(PI - 0.13, 0, m.r(-0.05, 0.05))), 0.86)
		"ash":      # what falls through the sieve
			Wares.turned(m, V, [Vector2(0.46, -0.03), Vector2(0.38, 0.025), Vector2(0.24, 0.085), Vector2(0.10, 0.15), Vector2(0.002, 0.165)], func(u: float, h: float) -> Color: return Color("77726c").lerp(Color("a9a49c"), h), MB.STONE, 20, 0.08); for i in 14: var a := i * 2.4; Wares.rock(m, Vector3(cos(a), 0.0, sin(a)) * m.r(0.25, 0.50) + Vector3(0, 0.02, 0), Vector3.ONE * m.r(0.012, 0.035), Wares.COAL, 0)
		"skeps":      # hives of coiled straw on a plank
			for x: float in [-0.52, 0.52]: m.box(T(Vector3(x, 0.17, 0)), Vector3(0.10, 0.42, 0.34), Props.GREY, MB.STONE, 0.03)
			m.box(T(Vector3(0, 0.40, 0)), Vector3(1.34, 0.05, 0.42), OAK)
			for i in 3:
				var s: float = [0.92, 1.08, 0.86][i]; var p := Vector3((i - 1) * 0.42, 0.425, 0.0); var prof := []; for j in 19: var h := j / 18.0; prof.append(Vector2((0.185 * sqrt(maxf(0.0, 1.0 - pow(h, 2.6))) + 0.010 * absf(sin(h * PI * 9))) * s + 0.002, h * 0.37 * s))
				Wares.turned(m, p, prof, STRAW, MB.STRAW, 20); Wares.trunk(m, p + Vector3(0, 0.36 * s, 0), p + Vector3(0, 0.43 * s, 0), 0.03, 0.018, STRAW.darkened(0.2), MB.STRAW, 8); m.ball(p + Vector3(0, 0.05, -0.180 * s), Vector3(0.042, 0.030, 0.022), Color("1d140c"), MB.LEATHER)
				for b in 4: m.ball(p + Vector3(m.r(-0.12, 0.12), m.r(0.03, 0.25), -0.215 * s), Vector3(0.011, 0.008, 0.008), Color("d79a1c") if b % 2 else Color("2a1b0c"), MB.LEATHER)
		"jars": for q in [[-0.13, 0.0, 1.0], [0.14, 0.05, 0.85], [0.0, 0.20, 0.65]]: Wares.jar(m, Vector3(q[0], 0, q[1]), q[2], CLAY.lerp(STRAW, m.r(0, 0.5)))
		"lectern":
			m.box(T(Vector3(0, 0.03, 0)), Vector3(0.46, 0.06, 0.40), OAK.darkened(0.15)); m.tube([Vector3(0, 0.05, 0), Vector3(0, 0.45, 0), Vector3(0, 0.98, 0)], [0.055, 0.040, 0.048], OAK, MB.WOOD, 10); var t := T(Vector3(0, 1.04, 0), Vector3(-0.50, 0, 0)); m.box(t, Vector3(0.52, 0.035, 0.38), OAK); m.box(t * T(Vector3(0, 0.03, -0.18)), Vector3(0.52, 0.045, 0.025), OAK.darkened(0.2))
			for s: float in [-1.0, 1.0]: m.box(t * T(Vector3(s * 0.108, 0.035, 0.0), Vector3(0, 0, s * 0.10)), Vector3(0.21, 0.028, 0.29), Color("d8cba6"), MB.CLOTH, 0.006); for i in 5: m.box(t * T(Vector3(s * 0.108, 0.051 + 0.010 * 1.0, 0.10 - i * 0.045), Vector3(0, 0, s * 0.10)), Vector3(0.15 - 0.02 * (i % 3), 0.002, 0.006), Color("4a3a30"), MB.LEATHER, 0.0005)
		"rug":
			m.box(T(Vector3(0, 0.012, 0)), Vector3(1.50, 0.022, 1.02), Color("7c2f35"), MB.CLOTH, 0.006); m.box(T(Vector3(0, 0.016, 0)), Vector3(1.32, 0.022, 0.84), Color("c99a4a"), MB.CLOTH, 0.004); m.box(T(Vector3(0, 0.020, 0)), Vector3(1.24, 0.022, 0.76), Color("355063"), MB.CLOTH, 0.004)
			for i in 3: m.box(T(Vector3((i - 1) * 0.38, 0.0235, 0), Vector3(0, PI / 4, 0)), Vector3(0.24, 0.022, 0.24), Color("c99a4a"), MB.CLOTH, 0.003)
			for s: float in [-1.0, 1.0]: for i in 15: m.tube([Vector3(s * 0.75, 0.012, (i - 7) * 0.066), Vector3(s * 0.82, 0.006, (i - 7) * 0.066 + m.r(-0.01, 0.01))], [0.007, 0.004], LINEN, MB.STRAW, 4)
		"flowers":
			Wares.turned(m, V, [Vector2(0.13, 0.0), Vector2(0.20, 0.18), Vector2(0.21, 0.24), Vector2(0.18, 0.24), Vector2(0.17, 0.20), Vector2(0.002, 0.20)], CLAY, MB.STONE, 16)
			for i in 16:
				var a := i * 2.4; var q := Vector3(cos(a), 0, sin(a)) * sqrt(i / 16.0) * 0.21; var top := q * 1.25 + Vector3(0, 0.60 - q.length() * 0.7 + m.r(-0.05, 0.05), 0); m.tube([q * 0.6 + Vector3(0, 0.19, 0), top], [0.005, 0.004], Color("4f7a3c"), MB.STRAW, 4); var c: Color = [Color("f3eee0"), Color("d9789a"), Color("9f86d8")][i % 3]; for j in 5: m.ball(top + Vector3(cos(j * TAU / 5) * 0.020, 0, sin(j * TAU / 5) * 0.020), Vector3(0.016, 0.007, 0.016), c, MB.CLOTH)
				m.ball(top + Vector3(0, 0.005, 0), Vector3.ONE * 0.010, Color("e8b93a"), MB.CLOTH)
		"moths":      # a pale lamp on a crooked pole, and those that came to it
			m.tube([Vector3(0, -0.05, 0), Vector3(0.03, 0.7, 0.02), Vector3(-0.02, 1.35, 0), Vector3(0.0, 1.86, 0.02), Vector3(0.0, 1.95, 0.12), Vector3(0, 1.88, 0.20)], [0.034, 0.028, 0.024, 0.019, 0.015, 0.010], OAK.darkened(0.2), MB.WOOD, 8); Wares.cord(m, [Vector3(0, 1.88, 0.20), Vector3(0, 1.76, 0.20)], 0.006)
			m.ball(Vector3(0, 1.62, 0.20), Vector3(0.095, 0.115, 0.095), Wares.glow(Color("bfe4ff"), 1.0), MB.CLOTH); for y: float in [1.51, 1.735]: Wares.hoop(m, Vector3(0, y, 0.20), 0.055, 0.014)
			for i in 7: var a := i * 2.4; var p := Vector3(cos(a) * m.r(0.12, 0.26), 1.62 + m.r(-0.2, 0.25), 0.20 + sin(a) * m.r(0.12, 0.26)); for s: float in [-1.0, 1.0]: Wares.plate(m, Transform3D(Basis.from_euler(Vector3(-0.5, a, 0.5 * s)), p), [Vector2(0, -0.012), Vector2(0.045 * s, 0.022), Vector2(0.036 * s, -0.026)], 0.002, Color("e6dcc6"), MB.CLOTH)
		"vein":      # the rock his pick goes into: its tip comes down half a metre high, at the near side
			m.rock(Vector3(0, 0.24, 0.08), Vector3(0.44, 0.33, 0.34), Color("6a5b52"), 9, 2); m.rock(Vector3(0.30, 0.10, 0.24), Vector3(0.22, 0.18, 0.20), Color("5c504a"), 7, 1); for i in 8: var a := i * 0.8; m.ball(Vector3(cos(a) * 0.24, 0.42 + 0.05 * sin(a * 2), 0.06 + sin(a) * 0.18), Vector3(0.05, 0.035, 0.05), Color("c9713a"), MB.METAL)
			for i in 12: var a := i * 2.4; Wares.rock(m, Vector3(cos(a) * m.r(0.4, 0.62), 0.02, sin(a) * m.r(0.35, 0.5)), Vector3.ONE * m.r(0.02, 0.05), Color("7a5a48"), 0)
		"hide":
			for x: float in [-0.46, 0.46]: m.tube([Vector3(x, -0.08, 0), Vector3(x * 0.94, 1.62, 0)], [0.036, 0.028], Props.BARKC, MB.BARK, 8)
			for y: float in [0.24, 1.48]: m.tube([Vector3(-0.56, y, 0.02), Vector3(0.56, y + 0.02, 0.02)], [0.026, 0.024], Props.BARKC, MB.BARK, 8)
			var o := [Vector2(-0.30, -0.42), Vector2(-0.12, -0.36), Vector2(0.10, -0.37), Vector2(0.31, -0.43), Vector2(0.24, -0.12), Vector2(0.25, 0.14), Vector2(0.33, 0.43), Vector2(0.10, 0.36), Vector2(0.0, 0.46), Vector2(-0.10, 0.36), Vector2(-0.32, 0.42), Vector2(-0.24, 0.12), Vector2(-0.25, -0.12)]; Wares.plate(m, T(Vector3(0, 0.86, 0.02)), o, 0.012, Color("a9805a"), MB.LEATHER)
			for q in [[0, -0.46, 0.27], [3, 0.46, 0.27], [6, 0.45, 1.46], [10, -0.45, 1.46], [8, 0.0, 1.49], [1, -0.14, 0.25], [2, 0.12, 0.25]]: Wares.cord(m, [Vector3(o[q[0]].x, 0.86 + o[q[0]].y, 0.02), Vector3(q[1], q[2], 0.02)], 0.005)
		"armour": Pho._torso(m, V, Color("8f969e"), Color("b88a3c"))
		"wheel":      # a grindstone in its frame, wet below
			var turned_ := m.at; m.at = m.at * T(Vector3(-0.045, 0.62, 0), Vector3(0, 0, -PI / 2)); Wares.turned(m, V, [Vector2(0.03, 0.0), Vector2(0.27, 0.0), Vector2(0.28, 0.02), Vector2(0.28, 0.07), Vector2(0.27, 0.09), Vector2(0.03, 0.09)], Color("a39c8f"), MB.STONE, 28); m.at = turned_
			m.tube([Vector3(-0.20, 0.62, 0), Vector3(0.24, 0.62, 0)], [0.016, 0.016], IRON, MB.METAL, 8); m.tube([Vector3(0.24, 0.62, 0), Vector3(0.24, 0.48, 0), Vector3(0.36, 0.48, 0)], [0.014, 0.014, 0.018], IRON, MB.METAL, 7)
			for x: float in [-0.15, 0.15]: for z: float in [-0.26, 0.26]: m.board(Vector3(x, -0.05, z), Vector3(x, 0.62, z * 0.12), 0.055, 0.045, OAK, Vector3.RIGHT)
			m.box(T(Vector3(0, 0.27, 0)), Vector3(0.24, 0.12, 0.50), OAK.darkened(0.15)); m.box(T(Vector3(0, 0.335, 0)), Vector3(0.18, 0.006, 0.44), Color("37505a"), MB.METAL, 0.001)
		_: _table_of(m, k)

static func _table_of(m: MB, k: String) -> void:      # a small table and what lies on it. Its near edge lies towards him, at -z
	var y := 0.80; table(m, 0.92, 0.46, y, OAK if k in ["t_mugs", "t_tools", "t_flasks"] else PALE)
	match k:
		"t_flasks":
			for i in 5: Pho._flask(m, Vector3(-0.34 + i * 0.155, y, 0.10), 1.0, [Color("c0392f"), Color("3f8f5a"), Color("4a78c8"), Color("d8a02c"), Color("8a4fc0")][i], 1.0 + 0.15 * (i % 2)); cup(m, Vector3(0.05, y, -0.08), 0.062, 0.075, Color("8e8a82"), MB.STONE); m.tube([Vector3(0.05, y + 0.03, -0.08), Vector3(0.10, y + 0.15, -0.11)], [0.018, 0.012], Color("a29d94"), MB.STONE, 8)
			for i in 3: m.ball(Vector3(-0.26 + 0.05 * i, y + 0.012, -0.10), Vector3(0.026, 0.012, 0.018), Color("5d8a45"), MB.CLOTH)
		"t_herbs":
			for i in 4: Pho._bunch(m, Vector3(-0.30 + 0.17 * i, y + 0.17, 0.12), 0.16, [Color("5d8a45"), Color("7f9a55"), Color("48713f"), Color("8b8a4c")][i], [Color("d9c8f0"), Color.TRANSPARENT, Color("f0d070"), Color.TRANSPARENT][i]); m.tube([Vector3(-0.40, y, 0.12), Vector3(-0.40, y + 0.20, 0.12), Vector3(0.40, y + 0.20, 0.12), Vector3(0.40, y, 0.12)], [0.012, 0.012, 0.012, 0.012], OAK, MB.WOOD, 6)
			cup(m, Vector3(0.0, y, -0.07), 0.075, 0.085, Color("8e8a82"), MB.STONE); Wares.jar(m, Vector3(0.30, y, -0.05), 0.30, CLAY); m.box(T(Vector3(-0.28, y + 0.012, -0.08), Vector3(0, 0.3, 0)), Vector3(0.22, 0.02, 0.15), PALE.lightened(0.1))
		"t_candles":
			for q in [[-0.32, 0.08, 0.20], [-0.20, 0.13, 0.13], [0.22, 0.12, 0.17], [0.34, 0.06, 0.24]]: Relics.candle(m, Vector3(q[0], y, q[1]), q[2])
			m.box(T(Vector3(0.02, y + 0.012, 0.06), Vector3(0, 0.15, 0)), Vector3(0.24, 0.018, 0.18), Color("3c4146"), MB.STONE, 0.004); for i in 3: m.box(T(Vector3(0.0, y + 0.0225, 0.10 - i * 0.04), Vector3(0, 0.15, 0)), Vector3(0.16 - 0.03 * i, 0.002, 0.005), Color("dcdcd6"), MB.STONE, 0.0005)
		"t_keys":
			for i in 7: var x := -0.36 + i * 0.12; var z := 0.02 + 0.07 * (i % 2); m.tube(range(9).map(func(j): return Vector3(x + cos(j * TAU / 8) * 0.018, y + 0.006, z + 0.05 + sin(j * TAU / 8) * 0.018)), range(9).map(func(_j): return 0.004), Color("7a6338"), MB.METAL, 5); m.tube([Vector3(x, y + 0.006, z + 0.03), Vector3(x, y + 0.006, z - 0.05)], [0.0045, 0.004], Color("7a6338"), MB.METAL, 5); m.box(T(Vector3(x + 0.010, y + 0.006, z - 0.042)), Vector3(0.018, 0.006, 0.012), Color("7a6338"), MB.METAL, 0.001)
			Wares.jar(m, Vector3(0.36, y, 0.14), 0.26, Color("7f7a72"))
		"t_mugs":
			for i in 5: var p := Vector3(-0.34 + i * 0.13, y, 0.09 - 0.10 * (i % 2)); cup(m, p, 0.045, 0.12, PALE); Wares.hoop(m, p + Vector3(0, 0.03, 0), 0.046, 0.012); m.tube([p + Vector3(0.042, 0.095, 0), p + Vector3(0.080, 0.080, 0), p + Vector3(0.078, 0.04, 0), p + Vector3(0.042, 0.025, 0)], [0.007, 0.007, 0.007, 0.007], OAK, MB.WOOD, 6)
			m.tube([Vector3(0.36, y + 0.11, -0.12), Vector3(0.36, y + 0.11, 0.14)], [0.105, 0.105], OAK, MB.WOOD, 14); for z: float in [-0.10, 0.12]: m.tube([Vector3(0.36, y + 0.11, z - 0.01), Vector3(0.36, y + 0.11, z + 0.01)], [0.110, 0.110], IRON, MB.METAL, 14)
		"t_jewels":
			m.box(T(Vector3(0, y + 0.006, 0.02)), Vector3(0.66, 0.008, 0.32), Color("3a2348"), MB.CLOTH, 0.002)
			for i in 6: var p := Vector3(-0.25 + i * 0.10, y + 0.018, 0.08 - 0.08 * (i % 2)); m.tube(range(9).map(func(j): return p + Vector3(cos(j * TAU / 8) * 0.018, 0, sin(j * TAU / 8) * 0.018)), range(9).map(func(_j): return 0.0035), Color("e0b040"), MB.METAL, 5); m.ball(p + Vector3(0, 0.004, 0.020), Vector3.ONE * 0.009, [Color("d8344a"), Color("3f7fe0"), Color("35b070")][i % 3], MB.METAL)
			m.box(T(Vector3(0.36, y + 0.05, 0.10)), Vector3(0.14, 0.10, 0.11), OAK); m.box(T(Vector3(-0.38, y + 0.03, 0.08)), Vector3(0.07, 0.06, 0.07), IRON, MB.METAL)
		"t_tools":
			Wares.shoe(m, T(Vector3(-0.30, y + 0.012, 0.06), Vector3(-PI / 2, 0, 0.4)), 0.055, IRON); m.tube([Vector3(-0.12, y + 0.02, -0.12), Vector3(0.02, y + 0.02, 0.10)], [0.012, 0.014], PALE, MB.WOOD, 7); m.box(T(Vector3(0.03, y + 0.03, 0.12), Vector3(0, 0.56, 0)), Vector3(0.11, 0.045, 0.045), IRON, MB.METAL)
			for i in 6: m.ball(Vector3(0.18 + 0.03 * (i % 3), y + 0.006, -0.08 + 0.05 * (i / 3)), Vector3(0.010, 0.006, 0.010), Color("b88a3c"), MB.METAL)
			Wares.plate(m, T(Vector3(0.30, y + 0.010, 0.05), Vector3(-PI / 2, 0, 0.2)), [Vector2(-0.09, -0.10), Vector2(0.09, -0.10), Vector2(0.11, 0.05), Vector2(0.0, 0.12), Vector2(-0.11, 0.05)], 0.012, Color("8f969e"), MB.METAL)
		"t_cloth":
			Wares.bale(m, T(Vector3(-0.20, y + 0.065, 0.10)), 0.40, 0.065, Color("4f7f8d")); Wares.bale(m, T(Vector3(0.24, y + 0.055, 0.12), Vector3(0, 0.2, 0)), 0.34, 0.055, Color("a8543f")); m.box(T(Vector3(0.06, y + 0.012, -0.08), Vector3(0, 0.12, 0)), Vector3(0.44, 0.018, 0.22), LINEN, MB.CLOTH, 0.006)
			for i in 3: m.tube([Vector3(0.32 + 0.05 * i, y, -0.10), Vector3(0.32 + 0.05 * i, y + 0.055, -0.10)], [0.016, 0.016], [Color("c0392f"), Color("e0c060"), Color("3f6fa8")][i], MB.STRAW, 8)
