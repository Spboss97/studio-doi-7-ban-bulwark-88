class_name Seated
extends SkeletonModifier3D
## Sits down: bends the bones of anyone built like Cai onto a seat, over whatever move goes on, before cloth and hair are reckoned.
## It asks for no clip of its own, so it fits every body with these bones. k: 0 stands, 1 sits. tall: how high the seat is above the ground he stands on.
var k := 0.0; var tall := 0.44; var clock := 0.0; var ids := {}; var off := {}; var ups := {}; var still: Array[int] = []; var found := Vector2.ZERO      # found: how high his hips and his lower ankle ended, for the trial
const BONES := ["hips", "spine", "chest", "neck", "head", "claviL", "armL", "foreL", "handL", "fingL", "fing2L", "thumbL", "claviR", "armR", "foreR", "handR", "fingR", "fing2R", "thumbR", "thighL", "shinL", "footL", "toeL", "thighR", "shinR", "footR", "toeR"]

static func on(a: Actor) -> Seated:
	var s := Seated.new(); s.active = false; a.skel.add_child(s); a.skel.move_child(s, 0)      # first: what swings follows him down
	for n: String in BONES:      # the skeleton of 159 bones has further ones between these: they go along, straight
		var i := a.skel.find_bone(n); s.ids[n] = i; if i < 0: continue
		s.off[n] = a.skel.get_bone_rest(i).origin; var up := a.skel.get_bone_parent(i)
		while up >= 0 and a.skel.get_bone_name(up) not in BONES and n != "hips":
			s.off[n] += a.skel.get_bone_rest(up).origin
			if up not in s.still: s.still.append(up)
			up = a.skel.get_bone_parent(up)
		s.ups[n] = a.skel.get_bone_name(up) if up >= 0 else ""
	for i in a.skel.get_bone_count(): var n := a.skel.get_bone_name(i); if (n.begins_with("f_") or n.begins_with("palm_") or n.begins_with("thumb_0")) and i not in s.still: s.still.append(i)
	return s if s.ids.values().min() >= 0 else null

static func frame(a: Vector3, b: Vector3) -> Basis: var x := a.normalized(); var z := (b - x * b.dot(x)).normalized(); return Basis(x, z.cross(x), z)      # a lies along x, b in the half plane of z

func _process_modification_with_delta(dt: float) -> void:
	if k <= 0.0: return
	clock += dt; var s := get_skeleton(); var g := {}; var p := {}; var breath := sin(clock * 1.5)
	var want := func(n: String, up: String, b: Basis) -> void: g[n] = b; p[n] = p[up] + (g[up] as Basis) * (off[n] as Vector3)
	g.hips = Basis(Vector3.RIGHT, -0.04); p.hips = Vector3(0, tall + 0.135, -0.03)
	want.call("spine", "hips", Basis(Vector3.RIGHT, 0.10)); want.call("chest", "spine", Basis(Vector3.RIGHT, 0.19 + 0.012 * breath)); want.call("neck", "chest", Basis(Vector3.RIGHT, 0.13)); want.call("head", "neck", Basis.from_euler(Vector3(0.05 + 0.008 * breath, 0.05 * sin(clock * 0.37), 0)))
	for side: String in ["L", "R"]:
		var o := 1.0 if side == "L" else -1.0; want.call("thigh" + side, "hips", Basis.IDENTITY); var hip: Vector3 = p["thigh" + side]; var long: float = off["shin" + side].length(); var drop := clampf((hip.y - 0.498) / long, -0.5, 0.6)      # the soles stand flat, however high the seat is
		var th := Basis(Vector3.UP, o * 0.15) * Basis(Vector3.RIGHT, -PI / 2 + asin(drop)); g["thigh" + side] = th; want.call("shin" + side, "thigh" + side, Basis(Vector3.UP, o * 0.10) * Basis(Vector3.RIGHT, -0.10 if side == "L" else 0.13)); want.call("foot" + side, "shin" + side, Basis(Vector3.UP, o * 0.17)); want.call("toe" + side, "foot" + side, g["foot" + side])
		# the hands lie on the thighs: two bones reach there, the elbow outward and back
		want.call("clavi" + side, "chest", g.chest); want.call("arm" + side, "clavi" + side, g.chest); var a: Vector3 = off["fore" + side]; var b: Vector3 = off["hand" + side]; var from: Vector3 = p["arm" + side]; var to := hip + th * Vector3(o * 0.015, -0.25, 0) + Vector3(0, 0.112, 0); var way := to - from; var la := a.length(); var lb := b.length(); var d := minf(way.length(), la + lb - 0.004); way = way.normalized(); to = from + way * d
		var x := (la * la - lb * lb + d * d) / (2.0 * d); var pole := Vector3(o * 0.8, -0.1, -0.6); pole = (pole - way * pole.dot(way)).normalized(); var elbow := from + way * x + pole * sqrt(maxf(la * la - x * x, 0.0)); var n0 := a.cross(b).normalized(); var n1 := (elbow - from).cross(to - elbow).normalized()
		want.call("arm" + side, "clavi" + side, frame(elbow - from, n1) * frame(a, n0).inverse()); want.call("fore" + side, "arm" + side, frame(to - elbow, n1) * frame(b, n0).inverse())
		want.call("hand" + side, "fore" + side, frame(Vector3(-o * 0.22, -0.16, 1.0), Vector3(-o, -0.35, 0)) * frame(off["fing" + side], off["thumb" + side]).inverse()); want.call("fing" + side, "hand" + side, g["hand" + side]); want.call("fing2" + side, "fing" + side, g["hand" + side]); want.call("thumb" + side, "hand" + side, g["hand" + side])
	for n: String in BONES:
		var i: int = ids[n]; var q: Quaternion = ((g[ups[n]] as Basis).inverse() * (g[n] as Basis)).get_rotation_quaternion() if n != "hips" else (g.hips as Basis).get_rotation_quaternion(); s.set_bone_pose_rotation(i, s.get_bone_pose_rotation(i).slerp(q, k))
	for i in still: s.set_bone_pose_rotation(i, s.get_bone_pose_rotation(i).slerp(Quaternion.IDENTITY, k))
	s.set_bone_pose_position(ids.hips, s.get_bone_pose_position(ids.hips).lerp(p.hips, k))
	for q in [["sk0", -1.30, 1.05, 0.10], ["sk5", -1.30, 1.05, -0.10], ["sk1", -0.95, 0.70, 0.35], ["sk4", -0.95, 0.70, -0.35], ["sk2", 0.45, -0.35, 0.0], ["sk3", 0.45, -0.35, 0.0]]:      # the skirt of the coat lies over his knees and behind him on the seat
		var i := s.find_bone(q[0] + "a"); if i < 0: continue
		s.set_bone_pose_rotation(i, s.get_bone_pose_rotation(i).slerp(Quaternion(Vector3.UP, q[3]) * Quaternion(Vector3.RIGHT, q[1]), k)); var j := s.find_bone(q[0] + "b"); if j >= 0: s.set_bone_pose_rotation(j, s.get_bone_pose_rotation(j).slerp(Quaternion(Vector3.RIGHT, q[2]), k))
	found = Vector2(s.get_bone_global_pose(ids.hips).origin.y, minf(s.get_bone_global_pose(ids.footL).origin.y, s.get_bone_global_pose(ids.footR).origin.y))
