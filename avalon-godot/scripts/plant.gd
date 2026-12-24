class_name Plant extends SkeletonModifier3D
## Moves the feet of a body a little from where its move puts them, knees follow. push: side -> [offset, turn round the upright axis], as the body stands.
var push := {}
var balls := {}      # side -> where the ball of the foot really is, for the tests: outside of here a skeleton shows only what the move asks for

func _process_modification_with_delta(_dt: float) -> void:
	var s := get_skeleton()
	if s == null: return
	for side: String in push: _one(s, side); balls[side] = s.global_transform * s.get_bone_global_pose(s.find_bone("toe" + side)).origin

func _one(s: Skeleton3D, side: String) -> void:
	var off: Vector3 = push[side][0]; var turn: float = push[side][1]
	if off.length_squared() < 1e-7 and absf(turn) < 1e-3: return
	var i := s.find_bone("thigh" + side); var j := s.find_bone("shin" + side); var k := s.find_bone("foot" + side)
	var a := s.get_bone_global_pose(i); var b := s.get_bone_global_pose(j); var c := s.get_bone_global_pose(k); var ball := s.get_bone_global_pose(s.find_bone("toe" + side)).origin
	var spin := Basis(Vector3.UP, turn); var to := ball + off + spin * (c.origin - ball)      # it turns on its ball
	var l1 := a.origin.distance_to(b.origin); var l2 := b.origin.distance_to(c.origin); var d := to - a.origin; var l := clampf(d.length(), absf(l1 - l2) + 0.001, (l1 + l2) * 0.9995); d = d.normalized(); to = a.origin + d * l
	var pole := b.origin - a.origin; pole -= d * pole.dot(d); pole = pole.normalized() if pole.length() > 0.004 else a.basis.z.slide(d).normalized()
	var x := (l1 * l1 + l * l - l2 * l2) / (2.0 * l); var knee := a.origin + d * x + pole * sqrt(maxf(l1 * l1 - x * x, 0.0))
	s.set_bone_global_pose(i, Transform3D(_least(b.origin - a.origin, knee - a.origin) * a.basis, a.origin))
	s.set_bone_global_pose(j, Transform3D(_least(c.origin - b.origin, to - knee) * b.basis, knee))
	s.set_bone_global_pose(k, Transform3D(spin * c.basis, to))

static func _least(a: Vector3, b: Vector3) -> Basis: return Basis(Quaternion(a.normalized(), b.normalized()))
