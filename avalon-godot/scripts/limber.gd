class_name Limber
extends SkeletonModifier3D
## What no baked move can know: that he turns, starts, stops or is struck just now. The back bends into a turn, the head goes first and the hips and tail come after,
## the body leans in when it runs round a corner, dips when it brakes, and gives way under a blow. Every one of these is a spring, so it swings out and comes to rest.
## Only bodies near the camera have it at work (Actor._judge).
var who: Actor; var rows := []      # bone, its parent, half-way bone (or -1), share of the bend, of the lean, of the nod
var yaw := 0.0; var rate := 0.0; var was := Vector3.INF; var speed := 0.0; var push := 0.0; var bend := Vector2.ZERO; var lean := Vector2.ZERO; var nod := Vector2.ZERO; var twist := Vector2.ZERO
const SHARE := {   # bend, lean, nod
	"hips": [-0.30, 0.80, 0.0], "spine": [0.10, 0.0, 0.35], "spine_002": [0.10, 0.0, 0.2], "chest": [0.45, 0.1, 0.55], "neck": [0.45, -0.3, 0.35], "neck2": [0.35, -0.2, 0.25], "spine_005": [0.2, -0.1, 0.1], "head": [0.45, -0.35, -0.35], "abdomen": [-0.75, -0.1, -0.5], "tail1": [-0.9, 0.0, -0.3], "jaw": [0.0, 0.0, 0.0]}

func about(a: Actor) -> Limber:
	who = a; var s := a.skel; var q := "q_" if a.body.bones[0] == "q_root" else ""; var swung := a.body.springs.map(func(k): return String(k.root))
	for n: String in SHARE:
		var b := s.find_bone(q + n if s.find_bone(q + n) >= 0 else n)
		if b < 0 or n in swung or n == "jaw": continue
		rows.append([b, s.get_bone_parent(b), s.find_bone(s.get_bone_name(b) + "_nua"), SHARE[n][0], SHARE[n][1], SHARE[n][2]])
	rows.sort_custom(func(x, y): return x[0] < y[0]); return self

## Struck: from says where the blow came from, as the world sees it.
func jolt(from: Vector3, k: float) -> void:
	var d := who.global_position - from; d.y = 0.0; if d.length_squared() < 0.0001: return
	d = who.global_basis.orthonormalized().inverse() * d.normalized(); nod.y -= d.z * k * -3.4; lean.y -= d.x * k * 3.0; twist.y += d.x * k * 3.4 + (randf() - 0.5) * k

## Where he is and how fast he turns: asked in every step, also while nothing of this is shown.
func feel(dt: float) -> void:
	var y := who.global_rotation.y; var p := who.global_position; if dt <= 0.0: return
	if was == Vector3.INF or p.distance_squared_to(was) > 4.0: was = p; yaw = y; speed = 0.0; push = 0.0; rate = 0.0; return
	rate = lerpf(rate, clampf(angle_difference(yaw, y) / dt, -9.0, 9.0), 1.0 - exp(-16.0 * dt)); yaw = y
	var ahead := (p - was).dot(Vector3(sin(y), 0, cos(y))) / dt; was = p; var old := speed; speed = lerpf(speed, clampf(ahead, -12.0, 12.0), 1.0 - exp(-12.0 * dt)); push = lerpf(push, clampf((speed - old) / dt, -30.0, 30.0), 1.0 - exp(-10.0 * dt))

static func _swing(v: Vector2, to: float, f: float, z: float, dt: float) -> Vector2: var w := TAU * f; var s := v.y + (w * w * (to - v.x) - 2.0 * z * w * v.y) * dt; return Vector2(v.x + s * dt, s)

func _process_modification_with_delta(dt: float) -> void:
	dt = minf(dt, 0.034)
	var n := 1 if dt < 0.018 else 2; var h := dt / n
	for i in n:
		bend = _swing(bend, clampf(rate * 0.13, -0.60, 0.60), 2.6, 0.55, h); lean = _swing(lean, clampf(-rate * speed * 0.022, -0.26, 0.26), 2.2, 0.6, h); nod = _swing(nod, clampf(-push * 0.011, -0.16, 0.20), 2.8, 0.42, h); twist = _swing(twist, 0.0, 3.2, 0.38, h)
	if who.dead or absf(bend.x) + absf(lean.x) + absf(nod.x) + absf(twist.x) < 0.004: return
	var s := get_skeleton(); var k := influence
	var b1 := clampf(bend.x, -0.7, 0.7) * k; var t1 := clampf(twist.x, -0.4, 0.4) * k; var l1 := clampf(lean.x, -0.4, 0.4) * k; var n1 := clampf(nod.x, -0.4, 0.45) * k
	for r in rows:
		var up := s.get_bone_global_pose(r[1]).basis.get_rotation_quaternion() if r[1] >= 0 else Quaternion.IDENTITY
		var d := Quaternion(Vector3.UP, b1 * r[3] + t1 * maxf(r[3], 0.0)) * Quaternion(Vector3.RIGHT, n1 * r[5]) * Quaternion(Vector3.BACK, l1 * r[4])
		var q := up.inverse() * d * up * s.get_bone_pose_rotation(r[0]); s.set_bone_pose_rotation(r[0], q)
		if r[2] >= 0: s.set_bone_pose_rotation(r[2], Quaternion.IDENTITY.slerp(q, 0.5))
