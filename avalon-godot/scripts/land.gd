class_name Land
extends RefCounted
## The shape of the land: where it is dry, where water lies, where people have trodden. Everything else asks here.

const X0 := -36.0
const Z0 := -34.0
const STEP := 0.3
const NX := 241
const NZ := 195
const WATER := -0.35
static var DEEP := 0.34                  # deeper than this nobody walks in; into lava nobody goes at all
const STEEP := 0.75                      # higher than this is rock: nobody climbs it
# the plan of the map being shown (maps/*.json), in metres: x to the right, z towards the viewer
static var EDGE := Rect2(-19.2, -12.0, 38.6, 26.0)   # the part of the map the hero may use
static var STREAMS := []; static var ROADS := []; static var PONDS := []; static var BRIDGES := []; static var MOUNDS := []; static var cliff := NAN; static var stone_bridges := false; static var north := NAN; static var south := NAN; static var camp := Vector3(0, 0, 0)

# a hidden map: the ground one can walk on is this line of changing width (like a road, but it is the whole map); beyond it the land rises to rock (da) or to a wooded bank (rung), or sinks into deep water (nuoc)
static var VALE := []; static var rim := "da"
const SIDE := 25.0; static var RIM := false      # RIM: an open map: he may walk all of it, as far as the bank or the rock that stands round it

static func _l3(a: Array) -> Array: return a.map(func(q): return Vector3(q[0], q[1], q[2]))

static var ISLE := PackedVector2Array(); static var FLATS := []; static var sea := NAN; static var beach := 0.0   # a map on a cliff: its outline, outside of which the land falls to the sea; [x, z, width, depth, height]: ground made level by people
static func read(p: Dictionary) -> void:
	FIELDS = p.get("things", []).filter(func(q): return str(q[0]).begins_with("field")).map(func(q): return Vector2(q[1], q[2]))
	STREAMS = p.get("streams", []).map(_l3); ROADS = p.get("roads", []).map(_l3); PONDS = p.get("ponds", []).map(func(q): return [q[0], q[1], q[2], q[3], q[4] if q.size() > 4 and not q[4] is String else (-0.49 if q.size() > 4 and q[4] == "shallow" and int(p.get("land", 3)) != 9 else -1.1)])   # lava pools are never shallow
	BRIDGES = p.get("bridges", []).map(func(b): return [Vector2(b[0], b[1]), Vector2(b[2], b[3]), b[4] if b.size() > 4 else 1.1])
	shift = int(p.seed) if p.has("land") else 0; DEEP = -0.02 if int(p.get("land", 3)) == 9 else 0.34; stone_bridges = int(p.get("land", 3)) in [5, 7, 8, 9, 10]
	MOUNDS = p.get("mounds", []); cliff = p.cliff if p.get("cliff") != null else NAN
	north = p.water_north if p.get("water_north") != null else NAN; south = p.water_south if p.get("water_south") != null else NAN; var c: Array = p.get("camp", [0, 0, 0]); camp = Vector3(c[0], c[1], c[2])
	var top := (-18.5 if is_nan(cliff) else cliff + 0.6) if is_nan(north) else north + 0.3; var low := 17.0 if is_nan(south) else south - 0.4; EDGE = Rect2(-SIDE, top, SIDE * 2.0, low - top); RIM = not (p.has("edge") or p.has("vale") or p.has("isle") or p.get("castle", false))
	if RIM: for l in ROADS: for i in [0, l.size() - 1]: if absf(l[i].x) > 21.0: l[i] = Vector3(signf(l[i].x) * 31.0, l[i].y, l[i].z)      # a road that leaves the map goes on through the gap in its rim
	ISLE = PackedVector2Array(p.get("isle", []).map(func(q): return Vector2(q[0], q[1]))); FLATS = p.get("flat", []); sea = p.sea if p.has("sea") else NAN; beach = p.get("beach", 0.0)      # beach: so many metres of bare sand above the northern water
	if p.has("edge"): EDGE = Rect2(p.edge[0], p.edge[1], p.edge[2], p.edge[3])
	VALE = p.get("vale", []).map(_l3); rim = p.get("rim", "rung" if RIM and int(p.get("land", 3)) in [1, 2, 3, 4, 6] else "da"); if VALE.is_empty(): return
	var a := Vector2(99, 99); var b := -a
	for l in VALE: for q: Vector3 in l: a = a.min(Vector2(q.x - q.z, q.y - q.z)); b = b.max(Vector2(q.x + q.z, q.y + q.z))
	EDGE = Rect2(a, b - a).grow(0.5)

## The height beyond the walkable part of a hidden map. far: how far outside; front: 1 where the rock stands between the viewer and those behind it, so that it must stay low.
static func _beyond(h: float, far: float, front: float, n: float, n2: float) -> float:
	var out := far + n * 0.5 + n2 * 0.25
	if rim == "nuoc": return lerpf(h, -1.9, smoothstep(-0.1, 2.0, out))
	if rim == "rung": return lerpf(h, lerpf(1.45, 1.0, front) + n * 0.3 + n2 * 0.1, smoothstep(-0.05, 1.7, out))
	return lerpf(h, lerpf(3.3 + n * 2.2 + n2 * 0.9 + clampf(far - 2.0, 0.0, 6.0) * 0.25, 1.15 + n * 0.25 + n2 * 0.2, front), smoothstep(-0.05, 1.5, out))

static var hs := PackedFloat32Array()
static var road := PackedFloat32Array()
static var _n: FastNoiseLite

static func _line(p: Vector2, pts: Array) -> float:  # signed distance to the side of a line with changing width: below 0 is inside
	var best := 99.0
	for i in pts.size() - 1:
		var a: Vector3 = pts[i]; var b: Vector3 = pts[i + 1]; var ab := Vector2(b.x - a.x, b.y - a.y)
		var t := clampf((p - Vector2(a.x, a.y)).dot(ab) / ab.length_squared(), 0, 1)
		best = minf(best, p.distance_to(Vector2(a.x, a.y) + ab * t) - lerpf(a.z, b.z, t))
	return best

static func _shape(x: float, z: float, far := -9.0, front := 0.0) -> Vector2:
	var p := Vector2(x, z); var n := _n.get_noise_2d(x, z); var n2 := _n.get_noise_2d(x * 3.1 + 50, z * 3.1)
	var wob := n * 1.5 + n2 * 0.35
	var r := 99.0
	for l in ROADS: r = minf(r, _line(p, l))
	var on := smoothstep(0.75, -0.45, r + n2 * 0.5)
	var h := 0.10 + n * 0.16 + n2 * 0.045 - on * 0.07
	if RIM:
		var o := absf(x) - EDGE.end.x; if is_nan(north) and is_nan(cliff): o = maxf(o, EDGE.position.y - z)
		if is_nan(south): o = maxf(o, z - EDGE.end.y)
		h = _beyond(h, o + 0.7 - 5.0 * smoothstep(1.9, 0.5, r), smoothstep(EDGE.end.y - 7.0, EDGE.end.y - 1.0, z) if is_nan(south) else 0.0, n, n2)
	elif VALE.is_empty(): h += smoothstep(19.5, 27.0, absf(x)) * (0.5 + n * 0.5)
	else: h = _beyond(h, far, front, n, n2)
	if not is_nan(cliff):   # a wall of rock behind the map and at its sides, open where the roads go out
		var c := smoothstep(0.2, -1.9, z - cliff + wob * 0.7); if not RIM: c = maxf(c, smoothstep(19.9, 22.4, absf(x) + wob * 0.6) * smoothstep(1.2, 3.4, r) * smoothstep(9.0, 3.0, z)); h = lerpf(h, 3.9 + n * 2.4 + n2 * 0.9, c)
	var st := 99.0
	for l in STREAMS: st = minf(st, _line(p, l))
	h = lerpf(h, -1.35, smoothstep(0.62, -0.95, st + wob * 0.22))
	if not is_nan(north): h = lerpf(h, -1.9, smoothstep(0.8, -3.2, z - north + wob * 0.8 - 0.012 * x * x * 0.3))
	if not is_nan(south): h = lerpf(h, -1.7, smoothstep(0.8, -2.6, south + wob * 0.7 - z))
	for q in PONDS:
		var d := Vector2((x - q[0]) / q[2], (z - q[1]) / q[3]).length() + n2 * 0.18
		h = lerpf(h, q[4], smoothstep(1.22, 0.62, d))
	for q in MOUNDS:
		var d := Vector2((x - q[0]) / q[2], (z - q[1]) / q[3]).length() + n2 * 0.22
		h = lerpf(h, q[4] + n2 * 0.7, smoothstep(1.14, 0.80, d))
	for q in FLATS: h = lerpf(h, q[4], smoothstep(1.2, 0.0, maxf(absf(x - q[0]) - q[2] / 2, absf(z - q[1]) - q[3] / 2)))
	if ISLE.size() and not Geometry2D.is_point_in_polygon(p, ISLE): h = -24.0
	return Vector2(h, on)

static var shift := 0
## The hundred maps keep their numbers. The fishing village comes before the first, the castle after the last, three towns and three cities before a chapter: [name, what it is, the chapter whose list shows it, the map it leads to].
const ENDS := {"mo-dau-song-ru": ["Làng Chài Sóng Ru", "Mở đầu", 1, "c01-m01"],
	"tran-1": ["Thị Trấn Ngã Ba Sồi", "Thị trấn", 2, "c02-m01"], "thanh-1": ["Thành Đồng Hoen", "Thành", 4, "c04-m01"], "tran-2": ["Thị Trấn Bến Đèn", "Thị trấn", 6, "c06-m01"],
	"thanh-2": ["Thành Cờ Trắng", "Thành", 7, "c07-m01"], "tran-3": ["Thị Trấn Chân Núi Khói", "Thị trấn", 9, "c09-m01"], "thanh-3": ["Thành Bạc Cuối Đường", "Thành", 10, "c10-m01"],
	"mo-dau-hac-thanh": ["Hắc Thành Trên Vách Biển", "Hồi kết", 10, ""]}
static func end_of(chapter: int, last := false) -> String:      # what comes before the first map of this chapter, or after its last
	for k in ENDS: if ENDS[k][2] == chapter and (ENDS[k][3] == "") == last: return k
	return ""
static func next_of(key: String, n: int, s: int) -> String:      # the map this one leads to; n, s: its chapter and its place there
	if ENDS.has(key): return ENDS[key][3]
	if s < 10: return "c%02d-m%02d" % [n, s + 1]
	var k := end_of(n + 1) if n < 10 else end_of(10, true); return k if k or n >= 10 else "c%02d-m01" % (n + 1)
## The maps of a chapter as the lists show them: the ten, with what comes before and after.
static func row_of(chapter: int, maps: Array) -> Array:
	var row := maps.duplicate()
	for last in [false, true]: var k := end_of(chapter, last); if k: row.insert(row.size() if last else 0, {"key": k, "name": ENDS[k][0], "what": ENDS[k][1]})
	return row
static var file := ""   # the map that was chosen in the menu
static func make() -> void:
	_n = FastNoiseLite.new(); _n.seed = 21 + shift; _n.frequency = 0.11; _n.fractal_octaves = 2
	hs.resize(NX * NZ); road.resize(NX * NZ)
	if VALE:
		var out := PackedFloat32Array(); out.resize(NX * NZ); out.fill(99.0)
		for j in NZ: for i in NX: for l in VALE: out[j * NX + i] = minf(out[j * NX + i], _line(Vector2(X0 + i * STEP, Z0 + j * STEP), l))
		for i in NX:
			var last := 99.0      # going towards the viewer: how far behind us the walkable part ended
			for j in NZ:
				var k := j * NX + i; last = 0.0 if out[k] < 0.6 else last + STEP; var s := _shape(X0 + i * STEP, Z0 + j * STEP, out[k], smoothstep(11.0, 7.0, last)); hs[k] = s.x; road[k] = s.y
		return
	for j in NZ:
		for i in NX:
			var s := _shape(X0 + i * STEP, Z0 + j * STEP); hs[j * NX + i] = s.x; road[j * NX + i] = s.y

static func _at(a: PackedFloat32Array, x: float, z: float) -> float:
	var u := clampf((x - X0) / STEP, 0, NX - 1.001); var v := clampf((z - Z0) / STEP, 0, NZ - 1.001); var i := int(u); var j := int(v); u -= i; v -= j
	var k := j * NX + i
	return lerpf(lerpf(a[k], a[k + 1], u), lerpf(a[k + NX], a[k + NX + 1], u), v)

## How far outside the walkable part of a hidden map a place is (less than nothing: inside).
static func outside(p: Vector2) -> float:
	var o := 99.0
	for l in VALE: o = minf(o, _line(p, l))
	return o

static func h(x: float, z: float) -> float: return _at(hs, x, z)
static func trodden(x: float, z: float) -> float: return _at(road, x, z)
static func depth(x: float, z: float) -> float: return WATER - _at(hs, x, z)

## How high the deck of a bridge is here, or -99 where there is no bridge.
static func deck(x: float, z: float) -> float:
	for b in BRIDGES:
		var a: Vector2 = b[0]; var ab: Vector2 = b[1] - a; var l := ab.length(); var d := ab / l; var p := Vector2(x, z) - a; var t := p.dot(d)
		if t > -0.05 and t < l + 0.05 and absf(p.dot(d.orthogonal())) < b[2]: return deck_at(t / l)
	return -99.0

static func deck_at(t: float) -> float: return 0.14 + 0.34 * sin(clampf(t, 0, 1) * PI)

static func floor_at(x: float, z: float) -> float: return maxf(h(x, z), deck(x, z))

## May one stand here?
static func open(x: float, z: float) -> bool: return EDGE.has_point(Vector2(x, z)) and (deck(x, z) > -9 or (depth(x, z) < DEEP and h(x, z) < STEEP))

static var FIELDS := []      # tilled ground (Crops): no wild grass grows there
static func grassiness(x: float, z: float) -> float:
	for q in FIELDS: if absf(x - q.x) < Crops.W / 2 and absf(z - q.y) < Crops.D / 2: return 0.0
	var hh := h(x, z); var g := smoothstep(-0.24, -0.02, hh) * (1.0 - smoothstep(0.15, 0.7, trodden(x, z)))
	g *= smoothstep(1.3, 0.5, absf(h(x + 0.3, z) - h(x - 0.3, z)) + absf(h(x, z + 0.3) - h(x, z - 0.3)))   # none on a rock face
	g *= smoothstep(-0.30, 0.10, _n.get_noise_2d(x * 1.4 + 200, z * 1.4) + 0.12)
	if beach > 0.0: g *= smoothstep(north + beach - 1.6, north + beach + 1.8, z + _n.get_noise_2d(x * 1.1 + 60, z * 1.1) * 3.5)
	return g * (1.0 - 0.75 * smoothstep(1.0, 0.64, Vector2((x - camp.x) * 0.85, z - camp.y).length() / maxf(camp.z, 0.01)))   # the ground of the camp is worn

## Where a place lies on its road: metres to the right of the middle, metres along it, how wide the road is here to one side, and 1 where it is the only road here (0 where two meet).
static func track(p: Vector2) -> Array:
	var best := 99.0; var next := 99.0; var got := [0.0, 0.0, 0.0, 0.0]
	for l in ROADS:
		var near := 99.0; var run := 0.0; var mine := got
		for i in l.size() - 1:
			var a := Vector2(l[i].x, l[i].y); var ab := Vector2(l[i + 1].x, l[i + 1].y) - a; var long := ab.length(); var t := clampf((p - a).dot(ab) / maxf(long * long, 0.0001), 0, 1); var off := p - a - ab * t; var d := off.length()
			if d < near: near = d; mine = [d * signf(ab.cross(off)), run + long * t, lerpf(l[i].z, l[i + 1].z, t), 1.0]
			run += long
		if near < best: next = best; best = near; got = mine
		else: next = minf(next, near)
	got[3] = smoothstep(0.7, 1.7, next - got[2]); return got

static func mesh() -> ArrayMesh:
	var uv := PackedVector2Array(); var uv2 := PackedVector2Array(); uv.resize(NX * NZ); uv2.resize(NX * NZ)   # the ruts and footprints of the roads
	for j in NZ:
		for i in NX:
			if road[j * NX + i] > 0.0: var q := track(Vector2(X0 + i * STEP, Z0 + j * STEP)); uv[j * NX + i] = Vector2(q[0], q[1]); uv2[j * NX + i] = Vector2(q[2], q[3])
	var v := PackedVector3Array(); var n := PackedVector3Array(); var c := PackedColorArray(); var ix := PackedInt32Array(); v.resize(NX * NZ); n.resize(NX * NZ); c.resize(NX * NZ)
	for j in NZ:
		for i in NX:
			var k := j * NX + i; var x := X0 + i * STEP; var z := Z0 + j * STEP; v[k] = Vector3(x, hs[k], z)
			var l := hs[k - 1] if i > 0 else hs[k]; var r := hs[k + 1] if i < NX - 1 else hs[k]; var u := hs[k - NX] if j > 0 else hs[k]; var d := hs[k + NX] if j < NZ - 1 else hs[k]
			n[k] = Vector3(l - r, 2 * STEP, u - d).normalized(); c[k] = Color(grassiness(x, z), road[k], smoothstep(-0.08, -0.36, hs[k]))
			if i < NX - 1 and j < NZ - 1: ix.append_array([k, k + 1, k + NX, k + 1, k + NX + 1, k + NX])
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = n; a[Mesh.ARRAY_COLOR] = c; a[Mesh.ARRAY_INDEX] = ix; a[Mesh.ARRAY_TEX_UV] = uv; a[Mesh.ARRAY_TEX_UV2] = uv2
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); return m

static func picture() -> ImageTexture:
	return ImageTexture.create_from_image(Image.create_from_data(NX, NZ, false, Image.FORMAT_RF, hs.to_byte_array()))
static func roads_picture() -> ImageTexture:   # how trodden the land is, for the paving stones: each asks for its own middle, so that none is cut through
	return ImageTexture.create_from_image(Image.create_from_data(NX, NZ, false, Image.FORMAT_RF, road.to_byte_array()))
