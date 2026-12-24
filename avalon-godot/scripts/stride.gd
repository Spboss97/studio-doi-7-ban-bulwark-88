class_name Stride extends Plant
## Longer or shorter steps than the move was made for: at every speed the foot that stands stays where it is, instead of gliding while the legs whirl or a walk is mixed with a run.
var k := 1.0; var on := 1.0      # how long the steps are; 0 while a blow or a rest rules the legs
const RUNS := 3.1      # from this speed on he runs (metres in a second, for a grown man)

func of(a: Actor) -> Stride: name = "Stride"; a.skel.add_child(self); a.skel.move_child(self, 0); a.stride = self; push = {"L": [Vector3.ZERO, 0.0], "R": [Vector3.ZERO, 0.0]}; return self

func _process_modification_with_delta(dt: float) -> void:
	var s := get_skeleton(); if s == null: return
	var f := (k - 1.0) * on
	if absf(f) > 0.004:
		var h := s.find_bone("hips"); var at := s.get_bone_global_pose(h); var down := maxf(f, 0.0) * 0.10
		for side: String in push: push[side][0] = Vector3(0, down, (s.get_bone_global_pose(s.find_bone("toe" + side)).origin.z - at.origin.z) * f)
		at.origin.y -= down; s.set_bone_global_pose(h, at)
	else: for side: String in push: push[side][0] = Vector3.ZERO
	super(dt)
