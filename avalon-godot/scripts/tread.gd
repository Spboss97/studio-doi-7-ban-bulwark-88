class_name Tread
extends SkeletonModifier3D
## A foot that stands on the ground stays where it stands. The moves are baked for one pace and for going straight on; whoever sets off, slows down, turns round or gives way
## goes otherwise, and his feet would slide. Here the foot that is down is held in its place in the world and the knee gives; when the body has gone too far from it, or has turned too far,
## that foot is lifted and set down where the move wants it, one after the other. So he also takes little steps when he only turns.
## Only people near the camera have it at work (Actor._judge).
const REACH := 0.17; const TWIST := 0.50; const LONG := 0.26; const HIGH := 0.045
var who: Actor; var legs: Array[Leg] = []; var share := 1.0; var pelvis := -1; var sunk := 0.0; var was := Vector3.INF; var on := true; var face := 0.0; var rate := 0.0

class Leg:
	var hip := -1; var knee := -1; var foot := -1; var toe := -1; var halves := []      # helper bones that turn half as far as the bone beside them
	var low := 0.0; var low_toe := 0.0; var down := false; var off := Vector3.ZERO; var turn := 0.0; var at := Vector3.ZERO; var tip := Vector3.ZERO; var yaw := 0.0; var z := 0.0; var ahead := 0.0; var peak := 0.0; var bore := false; var lifts := false; var lift := 0.0
	var t := 1.0; var from := Vector3.ZERO; var from_turn := 0.0      # a step of his own: t runs from 0 to 1

func about(a: Actor) -> Tread:
	who = a; var s := a.skel; pelvis = s.get_bone_parent(s.find_bone("thighL")) if s.find_bone("thighL") >= 0 else -1
	for q in ["L", "R"]:
		var l := Leg.new(); l.hip = s.find_bone("thigh" + q); l.knee = s.find_bone("shin" + q); l.foot = s.find_bone("foot" + q); l.toe = s.find_bone("toe" + q)
		if l.hip < 0 or l.knee < 0 or l.foot < 0 or l.toe < 0: legs.clear(); return self
		l.low = s.get_bone_global_rest(l.foot).origin.y; l.low_toe = s.get_bone_global_rest(l.toe).origin.y
		if l.low > 0.2: legs.clear(); return self      # she goes on something else than feet
		l.halves = [s.find_bone("hang" + q), s.find_bone("goi" + q), s.find_bone("cochan" + q)]; legs.append(l)
	return self

func reset() -> void:
	was = Vector3.INF; rate = 0.0
	for l in legs: l.down = false; l.off = Vector3.ZERO; l.turn = 0.0; l.t = 1.0

static func _yaw(b: Basis) -> float: return atan2(b.z.x, b.z.z)

func _process_modification_with_delta(dt: float) -> void:
	if legs.is_empty() or dt <= 0.0: return
	dt = minf(dt, 0.1); var s := get_skeleton(); var x := s.global_transform; var size := x.basis.get_scale().y
	var f := _yaw(x.basis)
	if was == Vector3.INF or x.origin.distance_squared_to(was) > 0.36: reset(); face = f
	rate = lerpf(rate, angle_difference(face, f) / dt, 0.3); face = f; var lead := clampf(rate * 0.20, -0.42, 0.42) * (1.0 - smoothstep(0.3, 0.8, who.pace))      # while he turns on the spot a foot is set down where he will look a moment later
	was = x.origin; share = move_toward(share, 1.0 if on else 0.0, dt * 6.0)
	if share <= 0.0: reset(); was = x.origin; return
	var todo := []; var short := 0.0
	for i in 2:
		var l := legs[i]; var other := legs[1 - i]; var p := x * s.get_bone_global_pose(l.foot); var toe := x * s.get_bone_global_pose(l.toe).origin; var yaw := _yaw(p.basis)
		var h := minf((p.origin.y - x.origin.y) / size - l.low, (toe.y - x.origin.y) / size - l.low_toe)
		var z := s.get_bone_global_pose(l.foot).origin.z * size; var went := l.ahead; l.ahead = lerpf(l.ahead, (z - l.z) / dt, 0.5); l.z = z; l.lifts = l.ahead > 0.45 and l.ahead > went + 0.04      # it gains speed forward: the step begins, even if the foot has only just come down (one that lands loses speed)
		if l.ahead < -0.05: l.bore = true      # it has carried him; when it goes forward again it is on its way, however low: old people hardly lift their feet
		var swings := who.pace > 0.3 and ((l.bore or l.lifts or l.ahead > 0.5 and l.off.length() > REACH * size * 0.55) and l.ahead > 0.30 and (other.down or l.off.length() > REACH * size * (1.3 if other.t < 1.0 else 1.0)) if l.down else l.ahead > maxf(0.30, l.peak * 0.75))
		if l.t < 1.0:      # on his own step
			l.t = minf(l.t + dt / (LONG if who.pace < 0.5 else LONG * 0.6) * (3.0 if other.down and other.ahead > 0.3 else 1.0), 1.0); var k := 1.0 - smoothstep(0.0, 1.0, l.t); var r := p.origin - x.origin; r.y = 0.0; l.off = l.from * k + (r.rotated(Vector3.UP, lead) - r) * (1.0 - k); l.turn = l.from_turn * k + lead * (1.0 - k); l.down = false
		elif not swings and h < (0.035 if l.down else 0.022):
			if not l.down: l.down = true; l.bore = false; l.peak = 0.0; l.at = p.origin + l.off; l.yaw = yaw + l.turn; l.tip = l.at + (toe - p.origin).rotated(Vector3.UP, l.turn)
			l.turn = angle_difference(yaw, l.yaw); var fore := (toe - p.origin).rotated(Vector3.UP, l.turn)      # heel up: he rolls over his toes, and these stand still; else the heel does
			if (toe.y - x.origin.y) / size - l.low_toe < (p.origin.y - x.origin.y) / size - l.low - 0.008: l.off = l.tip - p.origin - fore; l.off.y = 0.0; l.at = p.origin + l.off
			else: l.off = l.at - p.origin; l.off.y = 0.0; l.tip = p.origin + l.off + fore
			if (l.off.length() > REACH * size or absf(l.turn) > TWIST) and other.t >= 1.0 and other.down and (other.ahead < 0.2 or who.pace < 0.3) or l.off.length() > REACH * size * 1.8: l.t = 0.0; l.from = l.off.limit_length(REACH * size * 1.8); l.from_turn = clampf(l.turn, -1.0, 1.0); l.off = l.from; l.down = false
		else: l.down = false; l.peak = maxf(l.peak, l.ahead); var k := exp(-11.0 * dt); l.off *= k; l.turn *= k
		l.lift = lerpf(l.lift, clampf(0.034 - h, 0.0, 0.034) if not l.down and l.t >= 1.0 and l.ahead > 0.5 else 0.0, 1.0 - exp(-22.0 * dt))      # a foot on its way does not scrape over the ground
		var up := (sin(PI * l.t) * HIGH if l.t < 1.0 else 0.0) * size + l.lift * size
		if l.off.length_squared() > 0.000004 or absf(l.turn) > 0.004 or up > 0.001: todo.append([l, (l.off + Vector3(0, up, 0)) * share, l.turn * share, s.get_bone_global_pose(l.foot).origin])
		else: todo.append([l, Vector3.ZERO, 0.0, s.get_bone_global_pose(l.foot).origin])
		if l.down:      # a leg too short for where its foot stands: the hips give, not the foot
			var a := s.get_bone_global_pose(l.hip).origin; var b := s.get_bone_global_pose(l.knee).origin; var c := s.get_bone_global_pose(l.foot).origin; var to := c + x.basis.inverse() * (l.off * share); var full := ((b - a).length() + (c - b).length()) * 0.998
			var flat := Vector2(to.x - a.x, to.z - a.z).length(); if flat < full: short = maxf(short, a.y - to.y - sqrt(full * full - flat * flat))
	sunk = lerpf(sunk, minf(short, 0.06), 1.0 - exp(-25.0 * dt)); var sink := sunk > 0.001 and pelvis >= 0
	if sink:
		var up_ := s.get_bone_global_pose(s.get_bone_parent(pelvis)).basis.inverse() if s.get_bone_parent(pelvis) >= 0 else Basis.IDENTITY; s.set_bone_pose_position(pelvis, s.get_bone_pose_position(pelvis) + up_ * Vector3(0, -sunk, 0))
	for q in todo: if sink or q[1].length_squared() > 0.000004 or absf(q[2]) > 0.004: _reach(s, q[0], x, q[1], q[2], q[3])

func _reach(s: Skeleton3D, l: Leg, x: Transform3D, off: Vector3, turn: float, at: Vector3) -> void:
	var a := s.get_bone_global_pose(l.hip); var b := s.get_bone_global_pose(l.knee); var c := s.get_bone_global_pose(l.foot); var to := at + x.basis.inverse() * off      # at: where the move has the foot
	var u := (b.origin - a.origin).length(); var v := (c.origin - b.origin).length(); var way := to - a.origin; var d := clampf(way.length(), absf(u - v) + 0.01, (u + v) * 0.9995); way = way.normalized()
	var pole := b.origin - a.origin; pole -= way * pole.dot(way)
	if pole.length() < 0.004: pole = c.basis.z - way * c.basis.z.dot(way)      # a straight leg bends the way the foot points
	pole = pole.normalized(); var along := (u * u - v * v + d * d) / (2.0 * d); var knee := a.origin + way * along + pole * sqrt(maxf(u * u - along * along, 0.0)); var end := a.origin + way * d
	var r1 := Quaternion((b.origin - a.origin).normalized(), (knee - a.origin).normalized()); var r2 := Quaternion((r1 * (c.origin - b.origin)).normalized(), (end - knee).normalized())
	_turn(s, l.hip, r1, l.halves[0]); _turn(s, l.knee, r2, l.halves[1]); _turn(s, l.foot, Quaternion(Vector3.UP, turn) * (r2 * r1).inverse(), l.halves[2])

func _turn(s: Skeleton3D, b: int, r: Quaternion, half: int) -> void:      # turned by r as the skeleton sees it
	var up := s.get_bone_global_pose(s.get_bone_parent(b)).basis.get_rotation_quaternion() if s.get_bone_parent(b) >= 0 else Quaternion.IDENTITY; var q := up.inverse() * r * up
	s.set_bone_pose_rotation(b, q * s.get_bone_pose_rotation(b))
	if half >= 0: s.set_bone_pose_rotation(half, Quaternion.IDENTITY.slerp(q, 0.5) * s.get_bone_pose_rotation(half))
