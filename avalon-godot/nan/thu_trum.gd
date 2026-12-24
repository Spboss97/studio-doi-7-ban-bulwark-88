extends SceneTree
## Tests the bosses without a screen: godot --headless --path . -s nan/thu_trum.gd -- [trum_01 ...]
## Every move is stepped through 60 times a second. Looked for: jumps of joints, rounds that do not close, soles under the ground or in the air, planted feet that slide,
## marks at the wrong second, cloth and chains that fly off, too many triangles. It says how much it has looked at, so that a test that looks at nothing cannot pass.

const MOVES := ["idle", "walk", "run", "attack1", "attack2", "howl", "hit", "die"]
const MARKS := {"trum_ga": [[1.05, 1.55], [1.05, 1.60]], "trum_01": [[1.05, 1.42], [1.05, 1.59]], "trum_02": [[1.05, 1.36, 1.67], [1.05, 1.35]], "trum_03": [[1.05, 1.47], [1.05, 1.27, 1.51]], "trum_04": [[1.05, 1.15, 1.25, 1.35, 1.45, 1.55, 1.65, 1.75, 1.85, 1.95], [1.05, 1.68]], "trum_05": [[1.05, 1.70], [1.05, 1.34, 1.62, 1.91]], "trum_06": [[1.05, 1.59], [1.05, 1.65]], "trum_07": [[1.05, 1.17, 1.51], [1.05, 1.60]], "trum_08": [[1.05, 1.33, 1.66], [1.05, 1.26, 1.46]], "trum_09": [[1.05, 1.22, 1.38, 1.55, 1.71], [1.05, 1.22, 1.39, 1.56, 1.73, 1.90, 2.07]], "trum_10": [[1.05, 1.43, 1.84], [1.05, 1.30, 1.55, 1.79]]}      # PHOI-HOP.md, the last table
const MORE := ["great3", "great4", "great5", "great6", "great7", "great8", "phase"]      # a boss that has them is tested in them too; one that lacks one is not at fault
const GREATS := {"trum_ga": {"great3": [1.05, 1.75, 2.45, 3.55], "great4": [1.05, 1.65, 2.25, 2.85, 3.95], "great5": [1.05, 1.85, 2.65, 3.45, 4.65], "great6": [1.05, 3.05, 4.55], "great7": [1.05, 1.70, 2.35, 3.00, 3.65], "great8": [1.05, 2.10, 3.15, 4.20]}, "trum_07": {"great3": [1.05, 1.63, 2.21, 2.79, 3.37, 3.95, 5.14], "great4": [1.05, 1.81, 2.57, 3.33, 4.09], "great5": [1.05, 1.85, 2.65, 3.45, 4.55, 5.45], "great6": [1.05, 2.95, 4.95], "great7": [1.05, 1.71, 2.37, 3.03, 3.69, 4.35], "great8": [1.05, 2.10, 3.15, 4.20]}, "trum_01": {"great3": [1.05, 2.20, 3.55], "great4": [1.05, 1.55, 2.05, 2.55, 3.05, 3.55, 4.32]}, "trum_02": {"great3": [1.05, 2.80, 4.05], "great4": [1.05, 2.20, 3.35], "great5": [1.05, 3.65, 5.25], "great6": [1.05, 2.05, 3.05, 4.05], "great7": [1.05, 1.47, 1.89, 2.31, 2.73, 3.15, 3.57], "great8": [1.05, 2.10, 3.15, 4.20, 5.25, 6.30]}, "trum_03": {"great3": [1.05, 2.05, 3.05], "great4": [1.05, 2.40, 3.75, 5.10], "great5": [1.05, 2.80, 4.15, 5.50, 6.85], "great6": [1.05, 1.80, 2.55, 3.65, 4.75, 5.85], "great7": [1.05, 2.05, 3.05, 4.05, 5.05], "great8": [1.05, 1.29, 1.53, 1.77, 2.01, 2.25, 2.49, 2.73, 2.97, 5.25]}, "trum_04": {"great3": [1.05, 3.60], "great4": [1.05, 1.47, 1.89, 2.31, 2.73], "great5": [1.05, 1.73, 2.41, 3.09, 3.77, 4.45], "great6": [1.05, 2.35, 3.55, 4.65], "great7": [1.05, 1.80, 2.55, 3.30], "great8": [1.05, 2.10, 3.15, 4.20, 5.25]}, "trum_05": {"great3": [1.05, 1.90, 2.75, 3.60], "great4": [1.05, 2.50, 3.95, 5.40], "great5": [1.05, 1.41, 1.77, 2.13, 2.49, 2.85, 3.21, 3.57, 5.55], "great6": [1.05, 1.80, 2.55, 3.30, 4.05, 4.80], "great7": [1.05, 2.15, 3.25, 4.75], "great8": [1.05, 2.00, 2.95, 3.90, 4.85]}, "trum_06": {"great3": [1.05, 2.00, 2.95, 3.90], "great4": [1.05, 2.70, 4.35], "great5": [1.05, 1.65, 2.25, 2.85, 3.45, 4.15], "great6": [1.05, 1.95, 2.85, 3.75, 4.65], "great7": [1.05, 2.05, 3.05, 4.05], "great8": [1.05, 2.05, 3.05, 4.05, 5.05]}, "trum_08": {"great3": [1.05, 1.67, 2.29, 2.91, 3.53, 4.15], "great4": [1.05, 3.25, 4.40], "great5": [1.05, 2.00, 2.95, 3.90], "great6": [1.05, 2.15, 3.15, 4.05, 4.90, 5.70], "great7": [1.05, 2.05, 3.05, 4.65], "great8": [1.05, 2.20, 3.35, 4.50, 5.95]}, "trum_09": {"great3": [1.05, 2.25, 3.50], "great4": [1.05, 1.29, 1.53, 1.77, 2.01, 2.25, 2.49, 2.73, 2.97, 4.30], "great5": [1.05], "great6": [1.05, 1.45, 1.85, 2.25, 3.75, 4.95], "great7": [1.05, 1.23, 1.41, 1.59, 1.77, 4.25], "great8": [1.05, 3.75]}}      # the beats of the spells in crowns.gd
const PHASE := 2.4      # so long does the game wait
const JUMP_WING := 0.70      # boss 9, attack2 only: the outer joints of its wing fingers. The beat is fast and the wing is long, so its ends go .58 m (first body) and .65 m (second) in a step; more than this is a fault
const JUMP := 0.45; const TURN := 0.75; const SINK := 0.05; const DT := 1 / 60.0
var bad := 0

func _init() -> void: _all.call_deferred()

func _all() -> void:
	var want := OS.get_cmdline_user_args()
	for f in DirAccess.get_files_at("res://nhan-vat"): if f.begins_with("trum_") and f.ends_with(".res") and (want.is_empty() or f.get_basename() in want): await _one(f.get_basename())
	print("RESULT ", "OK" if bad == 0 else "%d FAULTS" % bad); quit(mini(bad, 1))

func _no(id: String, what: String) -> void: bad += 1; print("  FAULT ", id, ": ", what)

func _one(id: String) -> void:
	var a := Actor.make(id); root.add_child(a); a.steady(); a.set_process(false); a.tree.active = false; var sk := a.skel; var n := sk.get_bone_count(); var tris: int = a.body.mesh.surface_get_array_index_len(0) / 3; var box := a.body.mesh.get_aabb(); print("%s: %d triangles, %d bones, height %.2f m, wide %.2f m, long %.2f m, foot radius %.2f m" % [id, tris, n, box.end.y, box.size.x, box.size.z, a.body.meta.get("foot", 0.0)])
	if tris > 3000000: _no(id, "too many triangles")
	if not ResourceLoader.exists("res://nhan-vat/xa/%s.res" % id): _no(id, "no light mesh in nhan-vat/xa")
	elif a.light == null: _no(id, "the light mesh was made from another body")
	else: print("  light mesh: %d triangles" % (a.light.surface_get_array_index_len(0) / 3))
	var loose := {}      # bones that swing by themselves
	for q in a.body.springs:
		var i := sk.find_bone(q.end); var r := sk.find_bone(q.root)
		while true:
			loose[i] = true
			if i == r: break
			i = sk.get_bone_parent(i)
	var soles := _soles(a); var rest: Array = []; for i in n: rest.append(sk.get_bone_global_rest(i).affine_inverse())
	var floor_ := {}; for b: int in soles: floor_[b] = soles[b][0].y      # where each sole is at rest
	for m: String in MOVES + MORE:      # lua..: fire at the ends of horns, as quick as the end of a horn is; the horn itself is measured at its root
		if not a.player.has_animation(m):
			if m in MOVES: _no(id, "cannot " + m)
			continue
		var an := a.player.get_animation(m); var steps := roundi(an.length * 60); var far := 0.0; var far_b := ""; var turn := 0.0; var turn_b := ""; var low := 9.0; var low_t := 0.0; var high := -9.0; var slide := 0.0; var planted := 0; var was: Array[Transform3D] = []; var first: Array[Transform3D] = []; var old := {}
		var wing_beat := m == "attack2" and id.left(7) == "trum_09"; var far_w := 0.0; var far_wb := ""
		a.player.play(m); a.player.speed_scale = 0
		for k in steps + 1:
			a.player.seek(minf(k * DT, an.length - (0.0 if an.loop_mode == Animation.LOOP_NONE else 1e-4)), true); var now: Array[Transform3D] = []; for i in n: now.append(sk.get_bone_global_pose(i))
			if k == 0: first = now
			else:
				for i in n:
					if loose.has(i): continue
					var d := now[i].origin.distance_to(was[i].origin); var w := now[i].basis.get_rotation_quaternion().angle_to(was[i].basis.get_rotation_quaternion())
					if d > far and not sk.get_bone_name(i).begins_with("lua") and not (wing_beat and (sk.get_bone_name(i).match("gio?b?") or sk.get_bone_name(i).match("gio?c?"))): far = d; far_b = "%s at %.2f s" % [sk.get_bone_name(i), k * DT]
					if wing_beat and d > far_w and sk.get_bone_name(i).begins_with("gio"): far_w = d; far_wb = "%s at %.2f s" % [sk.get_bone_name(i), k * DT]
					if w > turn: turn = w; turn_b = "%s at %.2f s" % [sk.get_bone_name(i), k * DT]
			var least := 9.0
			for b: int in soles:
				var t: Transform3D = now[b] * rest[b]; var y := 9.0; var p := Vector3.ZERO
				for v: Vector3 in soles[b]: var q := t * v; if q.y < y: y = q.y; p = q
				least = minf(least, y); var c := t * (soles[b][0] as Vector3)
				if m in ["walk", "run"]:
					if old.has(b) and y < floor_[b] + 0.008 and float(old[b][0]) < floor_[b] + 0.008: slide += absf((c.z - (old[b][1] as Vector3).z) / DT + a.speed_of(m)); planted += 1
					old[b] = [y, c]
			if least < low: low = least; low_t = k * DT
			high = maxf(high, least); was = now
		var gap := 0.0
		if an.loop_mode != Animation.LOOP_NONE: for i in n: gap = maxf(gap, was[i].origin.distance_to(first[i].origin))
		print("  %-8s %.2f s, %4d steps, joints move at most %.2f m (%s), turn %.2f (%s), lowest sole %+.3f m (%.2f s)%s%s" % [m, an.length, steps, far, far_b, turn, turn_b, low, low_t, ", round closes within %.3f m" % gap if an.loop_mode != Animation.LOOP_NONE else "", ", planted soles slide %.2f m/s (%d looks), never higher than %.3f m" % [slide / maxi(planted, 1), planted, high] if m == "walk" else ", planted soles slide %.2f m/s (%d looks)" % [slide / maxi(planted, 1), planted] if m == "run" else ""])
		if far_w > JUMP_WING: _no(id, "%s: the wing jumps %.2f m: %s" % [m, far_w, far_wb])
		if far > JUMP: _no(id, "%s jumps %.2f m: %s" % [m, far, far_b])
		if turn > TURN: _no(id, "%s turns %.2f in one step: %s" % [m, turn, turn_b])
		if low < -SINK: _no(id, "%s: a sole %.3f m under the ground at %.2f s" % [m, low, low_t])
		if gap > 0.03: _no(id, "%s does not close: %.3f m" % [m, gap])
		if m == "walk" and high > SINK: _no(id, "walks on air: %.3f m" % high)
		if m in ["walk", "run"] and planted < 10: _no(id, "%s: hardly a foot on the ground (%d)" % [m, planted])
		if m in ["walk", "run"] and slide / maxi(planted, 1) > 0.35: _no(id, "%s: planted feet slide %.2f m/s" % [m, slide / planted])
		if m == "phase" and absf(an.length - PHASE) > 0.02: _no(id, "phase lasts %.2f s, not %.2f" % [an.length, PHASE])
		if m.begins_with("great") and (not an.has_marker("strike") or absf(an.get_marker_time("strike") - 1.05) > 0.02): _no(id, m + ": the first blow is not at 1.05 s")
		var due: Array = MARKS[id.left(7)][int(m.right(1)) - 1] if m.begins_with("attack") and MARKS.has(id.left(7)) else GREATS.get(id.left(7), {}).get(m, [])
		if not due.is_empty():
			var got := []
			for i in due.size():
				var mk := "strike" + (str(i + 1) if i else ""); if an.has_marker(mk): got.append(snappedf(an.get_marker_time(mk), 0.001))
				if not an.has_marker(mk) or absf(an.get_marker_time(mk) - due[i]) > 0.02: _no(id, "%s: %s is not at %.2f s" % [m, mk, due[i]])
			print("           marks ", got, ", %.2f s to come back after the last" % (an.length - float(due[-1])))
			if an.has_marker("strike%d" % (due.size() + 1)): _no(id, m + " has a mark too many")
	await _live(id, loose); a.queue_free(); await process_frame

## The points of the skin that belong to the feet, taken at rest.
func _soles(a: Actor) -> Dictionary:
	var g := a.body.mesh.surface_get_arrays(0); var V: PackedVector3Array = g[Mesh.ARRAY_VERTEX]; var B: PackedInt32Array = g[Mesh.ARRAY_BONES]; var W: PackedFloat32Array = g[Mesh.ARRAY_WEIGHTS]; var out := {}; var feet := {}; for f in a.body.meta.get("feet", []): feet[a.skel.find_bone(f)] = true
	var per := B.size() / V.size()
	for i in V.size():
		if V[i].y > 0.12: continue
		for j in per:
			var f := B[i * per + j]
			if W[i * per + j] < 0.499 or not feet.has(f): continue
			if not out.has(f): out[f] = []
			out[f].append(V[i])
	for b in out: var l: Array = out[b]; l.sort_custom(func(p, q): return p.y < q.y); out[b] = l.slice(0, 160)
	if out.size() < feet.size() or feet.is_empty(): _no(a.id, "finds only %d of %d feet" % [out.size(), feet.size()])
	return out

## As in the game: moves blended by the tree, cloth, hair and chains swinging; the blow is told.
func _live(id: String, loose: Dictionary) -> void:
	var looks := 0; var worst := 0.0; var worst_b := ""; var told := {}; var a := Actor.make(id); root.add_child(a); a.steady(); a.set_process(false); a.struck.connect(func(m): told[m] = int(told.get(m, 0)) + 1); a.tempo = 1.0
	for m: String in ["idle", "walk", "run", "attack1", "attack2", "howl", "hit"] + MORE + ["die"]:
		if not a.player.has_animation(m): continue
		a.pace = a.speed_of(m) if m in ["walk", "run"] else 0.0
		if m == "die": a.die(false)
		elif not m in ["idle", "walk", "run"]: a.play(m)
		for k in roundi((2.0 if m in ["idle", "walk", "run"] else a.length_of(m) + 0.2) * 60):
			a.live(DT); a.tree.advance(DT); a.skel.advance(DT)
			for i: int in loose:
				var o := a.skel.get_bone_global_pose(i).origin; looks += 1; var par := a.skel.get_bone_parent(i); var ought: float = a.body.offsets[i].length(); var d := absf(o.distance_to(a.skel.get_bone_global_pose(par).origin) - ought)
				if not o.is_finite(): _no(id, "%s: %s is nowhere" % [m, a.skel.get_bone_name(i)]); return
				if d > worst: worst = d; worst_b = "%s in %s" % [a.skel.get_bone_name(i), m]
			if k % 60 == 0: await process_frame
	print("  swinging: %d bones, %d looks, none strays from its place by more than %.3f m %s; blows told %s" % [loose.size(), looks, worst, worst_b, told])
	if worst > 0.05: _no(id, "a chain comes apart: %.2f m %s" % [worst, worst_b])
	for i in 2: var m: String = ["attack1", "attack2"][i]; var due: int = mini(MARKS[id.left(7)][i].size(), 4); if told.get(m, 0) != due: _no(id, "%s tells %d blows, %d are due (Actor knows strike to strike4)" % [m, told.get(m, 0), due])
	a.queue_free()
