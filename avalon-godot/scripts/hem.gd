class_name Hem
extends SkeletonModifier3D
## Cloth round the legs may swing out as it likes, but never lags back into the leg that pushes it.
## Two of them stand round the springs: the first notes where the legs want the cloth, the second mends what the springs left inside.
var before: Hem; var roots: PackedInt32Array = []; var ends: PackedInt32Array = []; var outs: PackedVector3Array = []; var a_: Array[Quaternion] = []; var b_: Array[Quaternion] = []

func about(s: Skeleton3D, cloth: Array) -> Hem:
	for q: Dictionary in cloth:
		var a := s.find_bone(q.root); var o := s.get_bone_rest(a).origin; o.y = 0; roots.append(a); ends.append(s.find_bone(q.end)); outs.append(o.normalized()); a_.append(Quaternion.IDENTITY); b_.append(Quaternion.IDENTITY)
	return self

func _process_modification_with_delta(_dt: float) -> void:
	var s := get_skeleton()
	for i in roots.size():
		var a := s.get_bone_pose_rotation(roots[i]); var b := s.get_bone_pose_rotation(ends[i])
		if before == null: a_[i] = a; b_[i] = a * b; continue
		var a2 := _out(a, before.a_[i], outs[i]); s.set_bone_pose_rotation(roots[i], a2); s.set_bone_pose_rotation(ends[i], a2.inverse() * _out(a2 * b, before.b_[i], outs[i]))

func _out(now: Quaternion, want: Quaternion, out: Vector3) -> Quaternion:   # turned outward by as much as it hangs too far in
	var d := now * Vector3.DOWN; var lack := asin(clampf((want * Vector3.DOWN).dot(out), -1, 1)) - asin(clampf(d.dot(out), -1, 1))
	if lack <= 0.0: return now
	var x := d.cross(out); return Quaternion(x.normalized(), lack) * now if x.length() > 0.05 else now
