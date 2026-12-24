class_name NestHouse
extends Loot
## The nest house of a village: a clay oven that never goes out, three basins of warm ash before it in which eggs lie and hatch, a low wattle round it, and the creatures that are at home walking about. E before it opens Brood's window with all that can be done only here.
## It is a Loot only so that Cai can stand before it as before anything else (Adventure.near); it is never taken.
const ROOM := 1.12      # what stops feet
var brood: Brood; var lying := [null, null, null]; var eggs := [null, null, null]; var stay: Array[Home_] = []; var lamp := OmniLight3D.new()
const BED := [Vector3(-0.74, 0.20, 0.34), Vector3(0.0, 0.20, 0.62), Vector3(0.74, 0.20, 0.34)]

static func build(b: Brood, at: Vector2, turn: float) -> NestHouse: var h := NestHouse.new(); h.brood = b; h.wild = true; h.id = "to-ap"; h.turn_ = turn; h.to = Vector3(at.x, Land.floor_at(at.x, at.y), at.y); h.from = h.to; return h
func title() -> String: return "Nhà Ấp"
func is_box() -> bool: return false
func gear() -> bool: return false
func flat() -> Vector2: return Vector2(to.x, to.z)
func _ready() -> void:
	position = to; rotation.y = turn_; var m := MeshInstance3D.new(); m.mesh = _built().mesh(brood.world.sm("thing", {"mossy": 0.25, "grounded": 0.5})); add_child(m)
	lamp.light_color = Color("ff9a4a"); lamp.omni_range = 4.2; lamp.light_energy = 1.3; lamp.shadow_enabled = false; lamp.position = Vector3(0, 0.85, 0.55); add_child(lamp); look()
func _process(dt: float) -> void:
	clock += dt; lamp.light_energy = 1.25 + 0.16 * sin(clock * 7.3) + 0.10 * sin(clock * 12.7 + 1.0)
	for i in 3: if eggs[i] and brood.book().beds[i]: var q: Dictionary = brood.book().beds[i]; var w: float = q.warm / Brood.need(int(q.clan)); eggs[i].heat(w); eggs[i].rocks = 0.35 if w >= 1.0 else 0.0

## What lies in the basins and who is at home, as the book has it.
func look() -> void:
	var b: Dictionary = brood.book()
	for i in 3:
		if is_same(lying[i], b.beds[i]): continue
		lying[i] = b.beds[i]; if is_instance_valid(eggs[i]): eggs[i].queue_free()
		eggs[i] = null; if b.beds[i]: var e := Egg.make(b.beds[i].kind, int(b.beds[i].clan), b.beds[i].warm / Brood.need(int(b.beds[i].clan))); add_child(e); e.position = BED[i]; e.rotation = Vector3(0.14, i * 2.0, 0.10); eggs[i] = e
	var here: Array = b.pets.filter(func(p): return b.out < 0 or not is_same(p, b.pets[b.out])).slice(0, MOST)
	for h in stay.duplicate(): if not here.any(func(p): return is_same(p, h.data)): stay.erase(h); h.queue_free()
	for p in here: if not stay.any(func(h): return is_same(h.data, p)): var h := Home_.new(); h.data = p; h.house = self; stay.append(h); brood.story.add_child(h)
const MOST := 6      # no more of them walk about at once

## One that is at home: it strolls about the oven, lies down for a while, comes to look when Cai is near.
class Home_ extends Loot:
	var data := {}; var house: NestHouse; var body: Actor; var at := Vector2.ZERO; var aim := Vector2.INF; var idle := 0.0; var pace := 0.0; var lv := 0; var facing := 0.0; var walk := 0.5; var r := 0.4
	func title() -> String: return Cast.KINDS[data.kind][0]
	func is_box() -> bool: return false
	func gear() -> bool: return false
	func _ready() -> void:
		wild = true; id = Brood.pic_of("thu", data); body = Cast.beast(data.kind, int(data.clan)); add_child(body); Tack.dress(body, data.get("worn", {})); body.steady(); body.skin.lod_bias = Beast.FINE[data.kind]; _size(); facing = randf() * TAU; body.rotation.y = facing; idle = randf_range(0.5, 5.0)
		at = _spot(); if at == Vector2.INF: at = house.flat() + Vector2(0, 1.5)
		_stand()
	func _size() -> void: lv = data.lv; var s := body.size / (body.get_meta("s", 1.0) as float) * Pet.share(lv, data.kind); body.set_meta("s", Pet.share(lv, data.kind)); body.size = s; body.skel.scale = Vector3.ONE * s; r = Beast.KIN[data.kind][0] * s; walk = body.speed_of("walk") * 0.8
	func _stand() -> void: position = Vector3(at.x, Land.floor_at(at.x, at.y), at.y); to = position
	func _spot() -> Vector2:
		var w: Way = house.brood.world.roads
		for k in 40:
			var p := house.flat() + Vector2.from_angle(randf() * TAU) * randf_range(1.45, 3.4)
			if w.room(p) > r + 0.08 and Hero.dry(p) and house.brood.world.off(p) > 0.7 and house.stay.all(func(h): return h == self or (h.at.distance_to(p) > r + h.r + 0.15 and (h.aim == Vector2.INF or h.aim.distance_to(p) > r + h.r + 0.15))) and house.brood.world.folk.all(func(f): return Vector2(f.position.x, f.position.z).distance_to(p) > r + 0.6) and (at == Vector2.ZERO or w.straight(at, p, r)): return p
		return Vector2.INF
	func _process(dt: float) -> void:
		clock += dt; if lv != data.lv: _size()
		var h: Hero = house.brood.story.hero; var him := Vector2(h.global_position.x, h.global_position.z); var gap := him.distance_to(at); idle -= dt; var v := 0.0
		if aim != Vector2.INF:
			var d := aim - at; var way_ := (at + d.normalized() * (r + 0.35)); if d.length() < 0.08 or way_.distance_to(him) < r + 0.3 and gap < r + 0.75 or house.stay.any(func(o): return o != self and o.at.distance_to(way_) < o.r + 0.1): aim = Vector2.INF; idle = randf_range(3.0, 10.0)
			else: facing = atan2(d.x, d.y); v = walk * clampf(1.0 - absf(angle_difference(body.rotation.y, facing)) / 1.2, 0.0, 1.0); at += d.normalized() * minf(v * dt, d.length())
		elif idle < 0: idle = randf_range(3.0, 10.0); aim = _spot() if gap > 1.6 else Vector2.INF
		elif gap < 2.2: facing = atan2(him.x - at.x, him.y - at.y)
		pace = move_toward(pace, v, dt * 2.0); body.pace = pace; body.turn_to(rotate_toward(body.rotation.y, facing, dt * 3.0) if body.limber == null else facing, dt); _stand()

# ---------------------------------------------------------------- how it is built
static func V(x: float, y: float, z: float) -> Vector3: return Vector3(x, y, z)
static func _built() -> MB:
	var m := MB.new(4711); var CLAY := Color("a9795a"); var SOOT := Color("2e2522"); var ash := Color("56504c"); var C := V(0, 0, -0.52)
	# the foot: two courses of fieldstone, open before the mouth
	for row in 3: for i in 15:
		var a := TAU * (i + 0.5 * (row % 2)) / 15.0; if absf(angle_difference(a, PI / 2)) < 0.42: continue
		m.stone(C + V(cos(a) * (0.70 - 0.03 * row), 0.09 + 0.155 * row, sin(a) * (0.70 - 0.03 * row)), V(0.165, 0.095, 0.12) * m.r(0.88, 1.14), m.shade(Haven.STONE, 0.14), 11)
	# the clay dome, smoothed by hands, black above the mouth
	m.sheet(func(u: float, w: float) -> Vector3: var a := u * TAU; var e := w * PI / 2; var r := 0.66 * cos(e) * (1.0 + 0.030 * sin(a * 3.0 + e * 4.0) + 0.015 * sin(a * 7.0)) + 0.09 * w; return C + V(cos(a) * r, 0.42 + 0.86 * sin(e) * (1.0 + 0.02 * sin(a * 2.0)), sin(a) * r), 40, 16,
		func(u: float, w: float) -> Color: var d := absf(angle_difference(u * TAU, PI / 2)); return CLAY.darkened(0.10 * sin(u * 43.0) * sin(w * 17.0)).lerp(SOOT, 0.85 * smoothstep(0.75, 0.15, d) * smoothstep(0.95, 0.25, w) + 0.6 * smoothstep(0.86, 1.0, w)), MB.LEATHER, Vector2(4, 2))
	# coils pressed into the clay by hand, and what the keepers painted on it: a band of teeth, and a dot for every one that hatched
	var on := func(a: float, y: float, out: float) -> Vector3: var e := asin(clampf((y - 0.42) / 0.86, 0.0, 0.99)); var r := 0.66 * cos(e) * (1.0 + 0.030 * sin(a * 3.0 + e * 4.0) + 0.015 * sin(a * 7.0)) + 0.09 * e / (PI / 2) + out; return C + V(cos(a) * r, 0.42 + 0.86 * sin(e) * (1.0 + 0.02 * sin(a * 2.0)), sin(a) * r)
	for q in [[0.80, 0.026], [1.12, 0.022]]:
		var pts := []; var fat := []
		for i in 49: var a := TAU * i / 48.0; pts.append(on.call(a, q[0] + 0.008 * sin(a * 5.0), 0.004)); fat.append(q[1] * (1.0 + 0.18 * sin(i * 2.3)))
		m.tube(pts, fat, CLAY.darkened(0.12), MB.LEATHER, 7)
	var white := Color("e6d8ba"); var zig := []; var thin := []
	for i in 57: zig.append(on.call(TAU * i / 56.0, 0.90 if i % 2 else 1.03, 0.006)); thin.append(0.011)
	m.tube(zig, thin, white, MB.LEATHER, 5)
	for i in 28: m.ball(on.call(TAU * (i + 0.5) / 28.0 , 0.865 if i % 2 else 1.065, 0.004), V(0.016, 0.016, 0.016), Color("a8442c") if i % 3 else white, MB.LEATHER, 7, 5)
	for i in 5:      # it has cracked in the heat, and was mended
		var a: float = PI / 2 + [0.62, -0.7, 1.5, -1.6, 2.7][i]; var pts := []; for k in 5: pts.append(on.call(a + 0.05 * sin(k * 2.6 + i), 0.46 + 0.075 * k, 0.001))
		m.tube(pts, [0.004, 0.008, 0.007, 0.005, 0.002], CLAY.darkened(0.6), MB.LEATHER, 4)
	m.tube([C + V(0, 1.22, 0), C + V(0.01, 1.36, -0.01), C + V(0.0, 1.50, 0)], [0.13, 0.105, 0.12], CLAY.darkened(0.25), MB.LEATHER, 12, 0.05)
	# the mouth: an arch of stones, embers behind it
	m.sheet(func(u: float, w: float) -> Vector3: var a := PI * u; var r := 0.255 * w; return C + V(cos(a) * r, 0.24 + sin(a) * r * 1.35, 0.665 - 0.05 * w), 18, 5, func(u: float, w: float) -> Color: return Props.glow(Color("ff7420").lerp(Color("ffc060"), 1.0 - w), 0.85 - 0.35 * w), MB.STONE, Vector2(1, 1), V(0, 0, 1))
	for i in 9: var a := PI * i / 8.0; m.stone(C + V(cos(a) * 0.335, 0.24 + sin(a) * 0.43, 0.67), V(0.075, 0.085, 0.10) * m.r(0.92, 1.1), m.shade(Color("8d8577"), 0.12), 10)
	# three basins of warm ash
	for q: Vector3 in BED:
		var c := V(q.x, 0, q.z)
		for i in 11: var a := TAU * i / 11.0; m.stone(c + V(cos(a) * 0.29, 0.10, sin(a) * 0.29), V(0.092, 0.115, 0.075) * m.r(0.9, 1.15), m.shade(Haven.STONE.darkened(0.08), 0.13), 10)
		m.sheet(func(u: float, w: float) -> Vector3: var a := u * TAU; var r := 0.25 * w; return c + V(cos(a) * r, 0.175 + 0.045 * w * w + 0.008 * sin(a * 9.0) * w, sin(a) * r), 22, 6, func(u: float, w: float) -> Color: return Props.glow(Color("ff8238"), 0.45 * smoothstep(0.15, 0.6, w) * smoothstep(1.0, 0.6, w) * (0.55 + 0.45 * sin(u * 37.0))).lerp(ash, 0.35 + 0.4 * w), MB.STONE)
		for i in 9: var a := m.r(0, TAU); var r := m.r(0.12, 0.22); m.stone(c + V(cos(a) * r, 0.205, sin(a) * r), Vector3.ONE * m.r(0.014, 0.028), Props.glow(Color("ff8a3a"), m.r(0.2, 0.6)) if i % 3 else Color("26211f"), 5)
		for i in 16: var a := m.r(0, TAU); var p := c + V(cos(a) * 0.27, 0.21, sin(a) * 0.27); m.tube([p, p + V(cos(a + 1.4), 0.12, sin(a + 1.4)) * 0.09, p + V(cos(a + 1.6), 0.02, sin(a + 1.6)) * 0.19], [0.006, 0.006, 0.003], m.shade(Haven.DRY, 0.2), MB.STRAW, 4)
	# a low wattle behind it
	for sg: float in [-1.0, 1.0]:
		for i in 5: var a := -PI / 2 + sg * (0.50 + i * 0.30); var p := V(cos(a) * 1.10, 0, C.z * 0.35 + sin(a) * 1.10); m.tube([p - V(0, 0.1, 0), p + V(0, 0.30, 0), p + V(0.01, 0.62, 0)], [0.030, 0.027, 0.018], Props.OLD, MB.BARK, 7, 0.08)
		for row in 7:
			var pts := []; var fat := []
			for i in 13: var a := -PI / 2 + sg * (0.46 + i * 0.106); var r := 1.10 + 0.028 * (1 if (i / 3 + row) % 2 else -1); pts.append(V(cos(a) * r, 0.07 + row * 0.073 + 0.006 * sin(i * 2.0), C.z * 0.35 + sin(a) * r)); fat.append(0.017)
			m.tube(pts, fat, m.shade(Color("7a6243"), 0.18), MB.BARK, 5)
	# the post with the sign: a carved egg with a crack like a bell; a lantern on the other side
	m.tube([V(1.04, -0.1, 0.02), V(1.05, 0.9, 0.0), V(1.03, 1.98, 0.01)], [0.050, 0.043, 0.036], Props.OLD, MB.BARK, 9, 0.05); m.board(V(1.03, 1.86, 0.02), V(0.52, 1.90, 0.10), 0.055, 0.045, Props.OLD.darkened(0.08))
	for x: float in [0.62, 0.84]: m.tube([V(x, 1.86, 0.075), V(x, 1.74, 0.08)], [0.006, 0.006], Props.IRON, MB.METAL, 5)
	m.ball(V(0.73, 1.55, 0.08), V(0.165, 0.215, 0.035), Color("b98d55"), MB.WOOD, 20, 10); m.ball(V(0.73, 1.53, 0.102), V(0.115, 0.155, 0.028), Color("e2d2ab"), MB.WOOD, 18, 9)
	m.tube([V(0.66, 1.62, 0.135), V(0.70, 1.56, 0.140), V(0.735, 1.60, 0.140), V(0.775, 1.52, 0.138), V(0.81, 1.56, 0.130)], [0.006, 0.008, 0.008, 0.008, 0.005], Color("6b3a24"), MB.WOOD, 5)
	m.tube([V(-1.04, -0.1, 0.02), V(-1.03, 0.8, 0.0), V(-1.05, 1.62, 0.02)], [0.045, 0.040, 0.034], Props.OLD, MB.BARK, 9, 0.05); m.tube([V(-1.05, 1.55, 0.02), V(-0.90, 1.66, 0.06), V(-0.78, 1.60, 0.10)], [0.020, 0.016, 0.012], Props.IRON, MB.METAL, 6); Haven._lantern(m, V(-0.78, 1.59, 0.10))
	# what the keeper needs: a basket, a bucket, herbs drying on the post, straw on the ground
	Haven._basket(m, V(1.12, 0.0, 0.46), 0.17, 0); Haven._bucket(m, V(-1.13, 0.02, 0.44), 0.85)
	for i in 6: var p := V(-1.03 + m.r(-0.03, 0.03), 1.40, 0.06); m.tube([p, p + V(m.r(-0.07, 0.07), -0.17, 0.04), p + V(m.r(-0.10, 0.10), -0.32, 0.05)], [0.005, 0.014, 0.004], m.shade(Color("7d8a55"), 0.2), MB.STRAW, 5)
	for i in 70: var a := m.r(0, TAU); var r := m.r(0.45, 1.25); var b := m.r(0, TAU); var p := V(cos(a) * r, 0.015, 0.25 + sin(a) * r * 0.75); m.tube([p, p + V(cos(b) * 0.09, 0.02, sin(b) * 0.09), p + V(cos(b + 0.2) * 0.17, 0.004, sin(b + 0.2) * 0.17)], [0.005, 0.005, 0.003], m.shade(Haven.DRY, 0.2), MB.STRAW, 3)
	return m
