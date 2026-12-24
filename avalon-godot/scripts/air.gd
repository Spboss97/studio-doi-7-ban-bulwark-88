class_name Air
extends RefCounted
## What the weather does to bodies. The heaven sets it, every actor feels it: wind in hair, cloth and fur, rain and wading that wet, snow that comes to lie.
const WAY := Vector2(0.92, 0.38)      # whither the wind blows: the same as in shaders/common.gdshaderinc
static var wind := 0.0; static var rain := 0.0; static var snow := 0.0; static var heat := 0.0; static var lying := 0.0; static var damp := 0.0

static func _dot(i: Vector2) -> float: var s := sin(i.dot(Vector2(127.1, 311.7))) * 43758.5; return s - floorf(s)
static func _wave(p: Vector2) -> float:
	var i := p.floor(); var f := p - i; f = f * f * (Vector2(3, 3) - 2.0 * f)
	return lerpf(lerpf(_dot(i), _dot(i + Vector2(1, 0)), f.x), lerpf(_dot(i + Vector2(0, 1)), _dot(i + Vector2(1, 1)), f.x), f.y)

## The push on something light at this place: gusts that travel over the land, a tremble, a little lift.
static func at(p: Vector3, own := 0.0) -> Vector3:
	if wind <= 0.0: return Vector3.ZERO
	var t := Time.get_ticks_msec() / 1000.0; var q := Vector2(p.x, p.z); var g := _wave(q * 0.16 - Vector2(t * 0.55, t * 0.12)); var small := sin(t * 5.2 + own + q.x * 1.7) * 0.6 + sin(t * 8.7 + own * 2.0 + q.y * 2.3) * 0.4
	var f := 0.6 * pow(wind, 1.4) * (0.16 + 0.62 * g * g + small * 0.12 * (0.4 + g)); var side := sin(t * 1.9 + own) * 0.16 * wind * (0.3 + g)
	return Vector3(WAY.x * f - WAY.y * side, 0.10 * wind * g * (1.0 + small), WAY.y * f + WAY.x * side)

## How fast one gets on this way: against a storm slower, with it a little faster. In common weather it changes nothing.
static func help(dir: Vector2) -> float:
	var k := clampf(wind - 1.5, 0.0, 1.2); if k == 0.0 or dir == Vector2.ZERO: return 1.0
	var d := dir.normalized().dot(WAY.normalized()); return 1.0 + k * (0.05 * d if d > 0 else 0.15 * d)
