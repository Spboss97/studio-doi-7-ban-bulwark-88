class_name Smithy
extends RefCounted
## Where a smith works. Where the map has an anvil he is put before it, so that the hammer comes down on it; where it has none he gets a corner of his own:
## a field hearth with its bellows, an anvil, a tub to quench in, coal, and a rack of tools and half-made blades. The spot is looked for so that no way is shut;
## the hearth may stand on either side, and where the map is narrow coal and rack are left out.
## His own place is the middle of the corner and he looks to +z. The clip "work" lands its blow 0.70 m before him, 0.81 m high: just the face of the anvil.

const REACH := 0.70
const V := Vector3.ZERO; const IRON := Wares.IRON; const COAL := Wares.COAL; const BRIGHT := Wares.BRIGHT
const HEARTH := Vector2(1.34, 0.02); const TUB := Vector2(0.80, 0.98); const RACK := Vector2(-0.10, -1.12); const HEAP := Vector2(1.42, -1.02)
# what stops feet: [middle, radius]; side: 1 the hearth is at his left hand, -1 at his right
static func feet(side: float, full: bool) -> Array:
	var o := [[Vector2(0, REACH), 0.33], [HEARTH, 0.60], [TUB, 0.29]]; if full: o += [[RACK - Vector2(0.38, 0), 0.26], [RACK, 0.26], [RACK + Vector2(0.38, 0), 0.26], [HEAP, 0.36]]
	return o.map(func(f): return [Vector2(f[0].x * side, f[0].y), f[1]])

var world: Node3D; var things := []      # things: [kind, x, z] of what was set down here, for the sounds of the place
var yards: Array[Yard] = []      # the walled places where no creature comes (scripts/yard.gd)
var spots := []      # [place, turn, side, full] of every corner that was made

static func turned(p: Vector2, turn: float) -> Vector2: return p.rotated(-turn)

## Smith and merchant move together into a yard of their own, if neither has his place on this map yet.
func yard(w: Node3D, hub: Vector2, out: Array) -> void:
	world = w; if _of(out, "tho_ren") >= 0 or _of(out, "lai_buon") >= 0 or world.plan.things.any(func(q): return q[0] == "anvil" and Vector2(q[1], q[2]).distance_to(hub) < 14.0): return
	var y := Yard.new(world, self); if not y.fresh(hub, _fixed(out)): return
	for k in [["tho_ren", y.smith, "work"], ["lai_buon", y.seller, ""]]: var q := y.out_of(k[1]); out.append([k[0], q.x, q.y, rad_to_deg(y.turn), k[2]])
	var s := y.out_of(y.smith); world.works.done["tho_ren %.2f %.2f" % [s.x, s.y]] = [y.turn, [["anvil", 0.0, REACH, 0.0], ["hearth", -HEARTH.x, HEARTH.y, 0.0]]]; _aside(out)
func _of(out: Array, who: String) -> int: return range(out.size()).filter(func(i): return out[i][0] == who).reduce(func(a, b): return a if a >= 0 else b, -1)
## Whoever of the two is still outside gets a wall round the place he has: one for both if they stand near each other.
func wall(out: Array) -> void:
	if world == null: return
	var who := []; for id in ["tho_ren", "lai_buon"]: var i := _of(out, id); if i >= 0: who.append([Vector2(out[i][1], out[i][2]), out[i]])
	who = who.filter(func(q): return not holds(q[0])); if who.is_empty(): return
	if who.size() == 2 and who[0][0].distance_to(who[1][0]) < 8.0 and Yard.new(world, self).round_([who[0][0], who[1][0]], _fixed(out).filter(func(o): return not is_same(o, who[0][1]) and not is_same(o, who[1][1]))): return
	for q in who: if not holds(q[0]) and not [0.42, 0.6, 0.75].any(func(most): return Yard.new(world, self).round_([q[0]], _fixed(out).filter(func(o): return not is_same(o, q[1])), most)): push_warning("no wall round %s on %s" % [q[1][0], world.key])
## Where the merchant stands in the yard of the smith, if there is room for him and his table: [place, turn] or [].
func beside(out: Array) -> Array:
	wall(out); if yards.is_empty(): return []
	var y: Yard = yards[0]; var best := 0.0; var at := []; var f := turned(Vector2(0, 1), y.turn); var t := atan2(f.x, f.y)
	for k in 500:
		var p := y.c + Vector2.from_angle(k * 2.4) * sqrt(k) * 0.2; if not y.holds(p, 0.75) or world.roads.room(p) < 0.55 or world.walked[world.roads.cell(p)] == Way.FAR or world.off(p) < 0.9: continue
		var near: float = out.map(func(o): return p.distance_to(Vector2(o[1], o[2]))).min(); if near < 1.5: continue
		var d: float = minf(near, 2.4) + minf(world.roads.room(p), 1.0) + (1.5 if world.works.good("lai_buon", p, t, 0.3) else 0.0); if d > best: best = d; at = [p, t]
	return at
func _fixed(out: Array) -> Array: return out.filter(func(o): return not o[0].begins_with("dan_"))
func _aside(out: Array) -> void:      # a villager whose place the wall took finds another close by
	for i in out.size():
		var q: Array = out[i]; if not q[0].begins_with("dan_"): continue
		var p := Vector2(q[1], q[2]); if world.roads.room(p) > 0.5: continue
		for k in 400: var a := p + Vector2.from_angle(k * 2.4) * (0.5 + k * 0.02); if world.roads.room(a) > 0.6 and world.walked[world.roads.cell(a)] < Way.FAR and out.all(func(o): return a.distance_to(Vector2(o[1], o[2])) > 1.0): var n := q.duplicate(); n[1] = a.x; n[2] = a.y; out[i] = n; break
func holds(p: Vector2, by := 0.0) -> bool: return yards.any(func(y): return y.holds(p, by))

func _off(p: Vector2) -> float: return world.off(p)

func _hides(p: Vector2) -> float:      # what is tall and stands before him takes him from the eye, which looks from the south; boughs close by do so on every side
	var bad := 0.0
	for q in world.plan.things:
		var d := Vector2(q[1], q[2]) - p; if absf(d.x) > 5.0 or d.y > 7.0 or d.y < -3.0: continue
		if q[0] in world.TREES: bad += 2.4 * (1.0 - smoothstep(2.8, 4.2, d.length())); if d.y > 0.0: bad += 1.2 * (1.0 - smoothstep(2.0, 3.6, absf(d.x)))
		elif world.known(q[0])[0] == "tall" and d.y > 0.0: bad += 1.2 * (1.0 - smoothstep(2.4, 4.0, absf(d.x)))
	return bad
func _stands(c: Vector2, room: float, h: float, apart: float, keep: Array) -> bool:
	return Hero.dry(c) and Land.deck(c.x, c.y) < -9 and absf(Land.h(c.x, c.y) - h) < 0.18 and world.roads.room(c) > room + 0.08 and world.free_at(c, room + 0.06) and _off(c) > room + apart and keep.all(func(q): return c.distance_to(q[0]) > room + q[1])

func _build(p: Vector2, t: float, side: float, full: bool) -> void:
	var s: int = absi(hash(str(world.key))) % 1000; var y := Land.h(p.x, p.y); var on := func(c: Vector2) -> float: var g := p + turned(c, t); return Land.h(g.x, g.y) - y
	var stuff: Material = world.sm("thing", {"mossy": 0.12}); world.put([corner(s, on, side, full).mesh(stuff)], p.x, p.y, t)
	var a := p + turned(Vector2(0, REACH), t); world.put([Wares.anvil(s).mesh(stuff)], a.x, a.y, t, Vector2.ZERO, 1.0, y)      # as high as he stands, or the hammer would miss it
	for f in feet(side, full): var c: Vector2 = p + turned(f[0], t); world.solid(Vector3(c.x, 0, c.y), 0.0, Vector2(f[1], 0))
	var hot := Vector2(HEARTH.x * side, HEARTH.y); var fire := func(v: Vector3) -> Vector3: return Vector3(p.x, y + float(on.call(hot)), p.y) + (Vector3(v.x * side, v.y, v.z) + Vector3(hot.x, 0, hot.y)).rotated(Vector3.UP, t)
	world.lamp(fire.call(Vector3(-0.30, 1.15, 0.12)), Color("ff7a2c"), 1.9, 4.6, false)
	for i in 2: var f := MeshInstance3D.new(); var m := QuadMesh.new(); m.size = Vector2(0.46, 0.40) * (1.0 - 0.2 * i); f.mesh = m; f.material_override = world.sm("flame", {"seed": i * 3.7 + p.x, "power": 1.7}); f.position = fire.call(Vector3(-0.06 + 0.10 * i, 0.93, 0.05 * i)); f.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; world.layer[6].add_child(f)
	world.puffs(fire.call(Vector3(0, 1.30, 0)), 10, 3.6, 0.7, 0.6, Color(0.40, 0.41, 0.42, 0.16)); world.puffs(fire.call(Vector3(0, 0.88, 0)), 8, 1.2, 0.032, 0.9, Color(1.0, 0.6, 0.2), true, Vector3(0.18, 0.05, 0.18), 0.2, 0.8, false)
	things += [["forge", p.x + turned(hot, t).x, p.y + turned(hot, t).y], ["anvil", a.x, a.y]]; spots.append([p, t, side, full])

## Hearth, tub, coal and rack in one body. on: how much higher or lower the ground is there than under his feet.
static func corner(s: int, on := func(_c: Vector2) -> float: return 0.0, side := 1.0, full := true) -> MB:
	var m := MB.new(s); var at := func(c: Vector2, turn := 0.0) -> void: m.at = Transform3D(Basis(Vector3.UP, turn), Vector3(c.x * side, on.call(Vector2(c.x * side, c.y)), c.y))
	at.call(HEARTH, -PI / 2 * side); _hearth(m); at.call(TUB); _tub(m); if full: at.call(HEAP, 0.3); _coal(m); at.call(RACK); _rack(m, s % 3)
	m.at = Transform3D.IDENTITY; return m

static func _hearth(m: MB) -> void:      # its mouth to +z: a square of field stones as high as the hip, a bed of coals, bellows behind
	var grey := Props.GREY
	for row in 5:
		var y := -0.02 + row * 0.155; var half := 0.44 - row * 0.008
		for side in 4:
			var b := Basis(Vector3.UP, PI / 2 * side); var n := 3 + (row + side) % 2
			for i in n: var x := lerpf(-half, half, (i + 0.5) / n); Mason.hewn(m, Transform3D(b, V) * Wares.T(Vector3(x, y + 0.07, half - 0.09), Vector3(m.r(-0.04, 0.04), m.r(-0.06, 0.06), m.r(-0.03, 0.03))), Vector3(half / n * 2.0 - 0.012, 0.146, 0.20 + m.r(-0.03, 0.04)), grey.lerp(Color("7d6a58"), m.r(0, 0.5)).lerp(COAL, 0.25 * row / 4.0 + m.r(0, 0.12)), 0.030)
	m.box(Wares.T(Vector3(0, 0.36, 0)), Vector3(0.70, 0.76, 0.70), Color("4a4038"), MB.STONE)
	for side in 4: var b := Basis(Vector3.UP, PI / 2 * side); for i in 4: var x := lerpf(-0.36, 0.36, i / 3.0); if side != 0 or absf(x) > 0.2: Wares.rock(m, b * Vector3(x, 0.80, 0.37), Vector3(0.13, 0.075, 0.12), grey.lerp(COAL, m.r(0.35, 0.6)))
	for i in 74: var a := m.r(0, TAU); var q := sqrt(m.r(0, 1)) * 0.29; Wares.rock(m, Vector3(cos(a) * q, 0.785 + 0.055 * (1.0 - q / 0.29) + m.r(0, 0.02), sin(a) * q), Vector3.ONE * m.r(0.028, 0.055), COAL if q > 0.22 or i % 5 == 0 else Wares.glow(Color("ff5212").lerp(Color("ffa030"), m.r(0, 0.6)), m.r(0.35, 0.9)), 0)
	m.tube([Vector3(0.05, 0.835, 0.10), Vector3(0.10, 0.845, 0.34)], [0.014, 0.014], Wares.glow(Color("ff7a24"), 0.8), MB.METAL, 6); m.tube([Vector3(0.10, 0.845, 0.34), Vector3(0.17, 0.86, 0.66)], [0.014, 0.013], IRON, MB.METAL, 6)      # a bar being heated
	# bellows: two boards and a skin between them, on a trestle
	for sg: float in [-1.0, 1.0]: m.board(Vector3(sg * 0.17, -0.05, -0.62), Vector3(sg * 0.13, 0.60, -0.60), 0.06, 0.05, Wares.wood(m, 0.5)); m.board(Vector3(sg * 0.17, -0.05, -0.98), Vector3(sg * 0.13, 0.60, -0.94), 0.06, 0.05, Wares.wood(m, 0.5))
	for z: float in [-0.61, -0.95]: m.board(Vector3(-0.20, 0.60, z), Vector3(0.20, 0.60, z), 0.07, 0.05, Wares.wood(m, 0.4))
	var leather := Color("5b3a26"); for i in 5: var k := absf(i - 2.0) / 2.0; m.ball(Vector3(0, 0.655 + 0.045 * i, -0.80 - 0.006 * i), Vector3(0.205 - 0.022 * (1.0 - k), 0.030, 0.255 - 0.02 * (1.0 - k)), leather.darkened(0.10 * (i % 2)), MB.LEATHER, 14, 5)
	for y: float in [0.635, 0.86]: m.ball(Vector3(0, y, -0.80), Vector3(0.225, 0.016, 0.275), Wares.wood(m, 0.3), MB.WOOD, 14, 5)
	m.tube([Vector3(0, 0.87, -1.0), Vector3(0, 0.90, -1.28)], [0.018, 0.022], Props.OAK, MB.WOOD, 7); m.tube([Vector3(0, 0.72, -0.56), Vector3(0, 0.76, -0.42), Vector3(0, 0.80, -0.28)], [0.055, 0.036, 0.026], IRON, MB.METAL, 8)

static func _tub(m: MB) -> void:      # half a cask with water in it, tongs over its rim
	Wares.turned(m, V, [Vector2(0.225, -0.05), Vector2(0.255, 0.22), Vector2(0.272, 0.46), Vector2(0.240, 0.46), Vector2(0.232, 0.38)], Props.OAK.lerp(Wares.GREYWOOD, 0.35), MB.WOOD, 18)
	for y: float in [0.10, 0.36]: Wares.hoop(m, Vector3(0, y, 0), 0.246 + y * 0.045, 0.035)
	m.ball(Vector3(0, 0.385, 0), Vector3(0.236, 0.010, 0.236), Color("2c4650"), MB.METAL, 18, 5)
	for sg: float in [-1.0, 1.0]: m.tube([Vector3(0.02 * sg, 0.34, 0.05), Vector3(0.012 * sg, 0.50, 0.21), Vector3(-0.02 * sg, 0.55, 0.28), Vector3(-0.04 * sg, 0.66, 0.46)], [0.009, 0.011, 0.010, 0.008], IRON, MB.METAL, 5)

static func _coal(m: MB) -> void:
	for i in 60: var a := m.r(0, TAU); var q := sqrt(m.r(0, 1)) * 0.33; Wares.rock(m, Vector3(cos(a) * q, 0.22 * (1.0 - q / 0.36) + 0.01, sin(a) * q), Vector3.ONE * m.r(0.045, 0.085), COAL.lightened(m.r(0, 0.10)), 0)
	m.tube([Vector3(0.05, 0.16, 0.10), Vector3(0.10, 0.52, 0.24), Vector3(0.15, 0.92, 0.38)], [0.017, 0.016, 0.018], Props.OAK, MB.WOOD, 7); m.box(Wares.T(Vector3(0.035, 0.10, 0.07), Vector3(0.35, 0.3, 0)), Vector3(0.20, 0.25, 0.014), IRON, MB.METAL, 0.004)      # a shovel stuck in it

static func _rack(m: MB, kind: int) -> void:      # two posts and two bars; tools hang on the upper, half-made blades lean in the lower
	for sg: float in [-1.0, 1.0]: m.board(Vector3(sg * 0.56, -0.06, 0), Vector3(sg * 0.56, 1.24, 0), 0.075, 0.07, Wares.wood(m, 0.45), Vector3(0, 0, 1)); m.board(Vector3(sg * 0.56, 0.02, -0.20), Vector3(sg * 0.56, 0.02, 0.20), 0.08, 0.06, Wares.wood(m, 0.5)); for e: float in [-1.0, 1.0]: m.board(Vector3(sg * 0.56, 0.05, e * 0.17), Vector3(sg * 0.56, 0.30, e * 0.02), 0.05, 0.04, Wares.wood(m, 0.5), Vector3(1, 0, 0))
	for y: float in [0.44, 1.16]: m.board(Vector3(-0.60, y, 0), Vector3(0.60, y, 0), 0.07, 0.055, Wares.wood(m, 0.35))
	m.board(Vector3(-0.56, 0.09, 0.05), Vector3(0.56, 0.09, 0.05), 0.16, 0.035, Wares.wood(m, 0.4))
	for i in 3:      # hammers and tongs on pegs
		var x := -0.46 + 0.15 * i; m.tube([Vector3(x, 1.15, 0.02), Vector3(x, 1.17, 0.09)], [0.010, 0.010], IRON, MB.METAL, 5)
		if i < 2: m.tube([Vector3(x, 0.80, 0.065), Vector3(x, 1.14, 0.065)], [0.014, 0.012], Props.OAK, MB.WOOD, 7); m.box(Wares.T(Vector3(x, 1.15 + 0.02 * i, 0.065)), Vector3(0.12 + 0.02 * i, 0.050, 0.045), IRON, MB.METAL, 0.008)
		else: for sg: float in [-1.0, 1.0]: m.tube([Vector3(x + 0.035 * sg, 0.72, 0.065), Vector3(x + 0.012 * sg, 1.02, 0.065), Vector3(x - 0.016 * sg, 1.10, 0.065), Vector3(x - 0.02 * sg, 1.20, 0.065)], [0.007, 0.009, 0.010, 0.007], IRON, MB.METAL, 5)
	for i in 3: Wares.shoe(m, Wares.T(Vector3(-0.10 + 0.12 * i, 1.06, 0.065), Vector3(0, 0, PI)), 0.052, IRON.lerp(Wares.RUST, 0.2 * i))
	for i in 3:      # blades: raw, ground, finished
		var x := -0.22 + 0.22 * i + 0.03 * (kind - 1); var t := Wares.T(Vector3(x, 0.12, 0.10), Vector3(-0.13, 0, m.r(-0.03, 0.03))); var long := 0.72 + 0.06 * ((i + kind) % 3); var c: Color = [IRON, BRIGHT.darkened(0.15), BRIGHT][(i + kind) % 3]
		Wares.plate(m, t, [Vector2(0, 0), Vector2(0.032, 0.09), Vector2(0.030, long), Vector2(-0.030, long), Vector2(-0.032, 0.09)], 0.010, c, MB.METAL)
		if c != IRON: m.box(t * Wares.T(Vector3(0, long + 0.012, 0)), Vector3(0.17, 0.026, 0.030), IRON, MB.METAL, 0.006); m.tube([t * Vector3(0, long + 0.02, 0), t * Vector3(0, long + 0.17, 0)], [0.014, 0.013], Color("4a2f1f"), MB.LEATHER, 7); m.ball(t * Vector3(0, long + 0.185, 0), Vector3.ONE * 0.021, IRON, MB.METAL, 8, 5)
		else: m.tube([t * Vector3(0, long, 0), t * Vector3(0, long + 0.14, 0)], [0.012, 0.007], IRON, MB.METAL, 6)
