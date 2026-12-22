class_name Land
extends RefCounted
## The shape of the land: where it is dry, where water lies, where people have trodden. Everything else asks here.

const X0 := -36.0
const Z0 := -34.0
const STEP := 0.3
const NX := 241
const NZ := 195
const WATER := -0.35
const DEEP := 0.34                       # deeper than this nobody walks in
const EDGE := Rect2(-19.2, -8.2, 38.6, 21.4)   # the part of the map the hero may use
const STREAM := [Vector3(-3.2, -11, 1.9), Vector3(-3.4, -7.5, 1.55), Vector3(-3.9, -4.5, 1.35), Vector3(-5.0, -2.0, 1.25), Vector3(-5.6, 0.5, 1.25), Vector3(-6.7, 3.2, 1.3), Vector3(-9.6, 5.9, 1.3), Vector3(-14.4, 7.2, 1.35), Vector3(-20, 8.0, 1.5), Vector3(-36, 8.6, 2.2)]
const ROADS := [
	[Vector3(-17, -0.4, 1.5), Vector3(-10, 0.2, 1.4), Vector3(-2, 0.0, 1.2), Vector3(5, 0.7, 1.4), Vector3(13, -0.2, 1.3), Vector3(24, 0.1, 1.6)],
	[Vector3(1.4, 0.4, 1.0), Vector3(2.2, 4.2, 0.95), Vector3(-2.4, 8.6, 0.9), Vector3(-10.5, 9.9, 0.8), Vector3(-14.4, 9.9, 0.8)],
	[Vector3(-14.4, -0.4, 1.0), Vector3(-14.4, 5.4, 0.85)]]
const PONDS := [[11.8, 6.7, 3.0, 1.9, -1.1], [8.6, -2.9, 2.4, 0.95, -0.49], [-0.5, 6.4, 1.3, 0.7, -0.47], [15.3, 3.1, 1.3, 0.75, -0.48], [4.6, 9.3, 1.5, 0.7, -0.48]]  # x, z, half width, half depth, bed
const BRIDGES := [[Vector2(-8.3, 0.0), Vector2(-2.6, 0.0), 1.15], [Vector2(-14.4, 4.9), Vector2(-14.4, 9.4), 1.0]]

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

static func _shape(x: float, z: float) -> Vector2:
	var p := Vector2(x, z); var n := _n.get_noise_2d(x, z); var n2 := _n.get_noise_2d(x * 3.1 + 50, z * 3.1)
	var wob := n * 1.5 + n2 * 0.35
	var r := 99.0
	for l in ROADS: r = minf(r, _line(p, l))
	var on := smoothstep(0.75, -0.45, r + n2 * 0.5)
	var h := 0.10 + n * 0.16 + n2 * 0.045 - on * 0.07
	h += smoothstep(19.5, 27.0, absf(x)) * (0.5 + n * 0.5)
	h = lerpf(h, -1.35, smoothstep(0.62, -0.95, _line(p, STREAM) + wob * 0.22))
	h = lerpf(h, -1.9, smoothstep(0.8, -3.2, z + 8.5 + wob * 0.8 - 0.012 * x * x * 0.3))
	h = lerpf(h, -1.7, smoothstep(0.8, -2.6, 13.6 + wob * 0.7 - z))
	for q in PONDS:
		var d := Vector2((x - q[0]) / q[2], (z - q[1]) / q[3]).length() + n2 * 0.18
		h = lerpf(h, q[4], smoothstep(1.22, 0.62, d))
	return Vector2(h, on)

static func make() -> void:
	_n = FastNoiseLite.new(); _n.seed = 21; _n.frequency = 0.11; _n.fractal_octaves = 2
	hs.resize(NX * NZ); road.resize(NX * NZ)
	for j in NZ:
		for i in NX:
			var s := _shape(X0 + i * STEP, Z0 + j * STEP); hs[j * NX + i] = s.x; road[j * NX + i] = s.y

static func _at(a: PackedFloat32Array, x: float, z: float) -> float:
	var u := clampf((x - X0) / STEP, 0, NX - 1.001); var v := clampf((z - Z0) / STEP, 0, NZ - 1.001); var i := int(u); var j := int(v); u -= i; v -= j
	var k := j * NX + i
	return lerpf(lerpf(a[k], a[k + 1], u), lerpf(a[k + NX], a[k + NX + 1], u), v)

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

static func grassiness(x: float, z: float) -> float:
	var hh := h(x, z); var g := smoothstep(-0.24, -0.02, hh) * (1.0 - smoothstep(0.15, 0.7, trodden(x, z)))
	g *= smoothstep(-0.30, 0.10, _n.get_noise_2d(x * 1.4 + 200, z * 1.4) + 0.12)
	return g * (1.0 - 0.75 * smoothstep(5.6, 3.6, Vector2((x + 12.8) * 0.85, z + 1.4).length()))   # the ground of the camp is worn

static func mesh() -> ArrayMesh:
	var v := PackedVector3Array(); var n := PackedVector3Array(); var c := PackedColorArray(); var ix := PackedInt32Array(); v.resize(NX * NZ); n.resize(NX * NZ); c.resize(NX * NZ)
	for j in NZ:
		for i in NX:
			var k := j * NX + i; var x := X0 + i * STEP; var z := Z0 + j * STEP; v[k] = Vector3(x, hs[k], z)
			var l := hs[k - 1] if i > 0 else hs[k]; var r := hs[k + 1] if i < NX - 1 else hs[k]; var u := hs[k - NX] if j > 0 else hs[k]; var d := hs[k + NX] if j < NZ - 1 else hs[k]
			n[k] = Vector3(l - r, 2 * STEP, u - d).normalized(); c[k] = Color(grassiness(x, z), road[k], smoothstep(-0.08, -0.36, hs[k]))
			if i < NX - 1 and j < NZ - 1: ix.append_array([k, k + 1, k + NX, k + 1, k + NX + 1, k + NX])
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = n; a[Mesh.ARRAY_COLOR] = c; a[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); return m

static func picture() -> ImageTexture:
	return ImageTexture.create_from_image(Image.create_from_data(NX, NZ, false, Image.FORMAT_RF, hs.to_byte_array()))
