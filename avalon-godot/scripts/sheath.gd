class_name Sheath
extends SkeletonModifier3D
## His weapon is in his hand only while he fights. Else he walks with empty hands: a sword sleeps in its scabbard at his hip, knives at both hips, a great sword, an axe or a bow lies across his back. A spear or a staff he walks with: it stays in his hand.
## Also: his right hand goes to the grip when he puts it away, and the change from one way of carrying himself to the other is eased.

const QUIET := 4.0      # so long after the last blow, given or taken, he puts it away
const EASED := ["spine", "spine_002", "chest", "neck", "claviL", "armL", "foreL", "handL", "fingL", "fing2L", "thumbL", "claviR", "armR", "foreR", "handR", "fingR", "fing2R", "thumbR"]
const STAYS := ["thuong", "gay", "tay"]
var who: Actor; var away := false; var kind := "tay"; var turns: Array[Tween] = []; var spot := {}
var was: Array[Quaternion] = []; var from: Array[Quaternion] = []; var ids: Array[int] = []; var ease_ := 0.0; var long := 0.3; var goes := -1.0; var arm := [-1, -1, -1]

func of(a: Actor) -> Sheath:
	who = a; name = "Sheath"; a.skel.add_child(self); a.skel.move_child(self, 0)
	for n in EASED: var i := a.skel.find_bone(n); if i >= 0: ids.append(i); was.append(Quaternion.IDENTITY)
	arm = ["armR", "foreR", "itemR"].map(func(n): return a.skel.find_bone(n)); return self

## Where a thing of this kind rests: [bone, how it lies]. Its shaft is +y, its flat side looks along x.
func place(p: String, t: Thing) -> Array:
	var back := who.hung.has("khien"); var y: Vector3; var o: Vector3
	if kind in ["kiem", "dao"]:
		var s := 1.0 if p == "vk2" else -1.0
		if kind == "kiem": y = Vector3(-0.15, -0.95, -0.27).normalized(); o = Vector3(-0.222, 0.06, 0.09)
		else: y = Vector3(0.10 * s, -0.90, -0.42).normalized(); o = Vector3(0.232 * s, 0.03, 0.02 if s < 0 else -0.05)
		var x := (Vector3(s, 0, 0) - y * y.dot(Vector3(s, 0, 0))).normalized(); return ["hips", Transform3D(Basis(x, y, x.cross(y)), o)]
	var down := _sheathed(t); y = Vector3(0.52, -0.85, 0) if down else Vector3(-0.36, 0.93, 0) if kind in ["thuong", "gay"] else Vector3(-0.60, 0.80, 0); y = y.normalized()
	var x := Vector3(0, 0, -1); var b := Basis(x, y, x.cross(y)); var box := t.look.mesh.get_aabb(); o = Vector3(0, -0.02 if down or kind in ["cung", "gay"] else 0.05 if kind == "thuong" else -0.19, -0.31 if back else -0.275 if kind == "cung" else -0.235) - b * Vector3(0, box.get_center().y, 0)
	return ["chest", Transform3D(b, o)]
func _sheathed(t: Thing) -> bool: return kind in ["kiem", "dao"] or t.id.begins_with("vk-dai_")

## A new weapon has been put into his hands (or none): off: it goes to its place at once.
func new_one(off := true) -> void:
	_still(); kind = Gear.kind_of(who.get_meta("weapon", "")); away = false; goes = -1.0; spot = {}
	who.set_meta("away", false)
	for p in ["bao", "bao2"]: who.hang(p, "", null)
	if kind in STAYS: return
	for p in ["vk", "vk2"]:
		if not who.hung.has(p): continue
		var t: Thing = who.hung[p].get_child(0); var q := place(p, t); spot[p] = [q, [String(who.hung[p].bone_name), t.transform]]
		if _sheathed(t): who.hang("bao" if p == "vk" else "bao2", q[0], scabbard(t), q[1])
	if off: _lay(true, 0.0)

func draw() -> void:
	goes = -1.0
	if away: _lay(false, 0.08)
func put_away(now := false) -> void:
	if away or goes >= 0 or kind in STAYS: return
	if now or who.hung.get("vk") == null: _lay(true, 0.0)
	else: goes = 0.0
func busy() -> bool: return goes >= 0

func _still() -> void:
	for t in turns: if t and t.is_valid(): t.kill()
	turns.clear()

func _lay(on: bool, secs: float) -> void:
	_still(); away = on; who.set_meta("away", on)
	for p: String in spot:
		if not who.hung.has(p): continue
		var to: Array = spot[p][0 if on else 1]; var t: Thing = who.hung[p].get_child(0); var x := t.global_transform; var b := BoneAttachment3D.new(); b.bone_name = to[0]; who.skel.add_child(b); b.transform = who.skel.get_bone_global_pose(who.skel.find_bone(to[0]))
		t.reparent(b); who.hung[p].queue_free(); who.hung[p] = b; t.visible = true; b.visible = true; var og := t.get_node_or_null("OffGround"); if og: og.process_mode = Node.PROCESS_MODE_DISABLED if on or secs > 0 else Node.PROCESS_MODE_INHERIT; og.off = false
		if secs <= 0: t.transform = to[1]; continue
		t.global_transform = x; var w := create_tween(); w.tween_property(t, "transform", to[1], secs); turns.append(w)
		if og and not on: w.tween_callback(func(): og.process_mode = Node.PROCESS_MODE_INHERIT)
	if who.hung.has("khien"): Gear.put(who, who.get_meta("khien"), int(who.get_meta("khien_forge", 1)))
	from = was.duplicate(); long = 0.34 if on else 0.12; ease_ = long if secs > 0 else 0.0; who.take_stance("tay" if on else Gear.STANCES.get(kind, ""))

func _process_modification_with_delta(dt: float) -> void:
	var s := get_skeleton(); if s == null or who == null: return
	if ease_ > 0:
		ease_ = maxf(0.0, ease_ - dt); var k := smoothstep(0.0, 1.0, 1.0 - ease_ / long); for i in ids.size(): s.set_bone_pose_rotation(ids[i], from[i].slerp(s.get_bone_pose_rotation(ids[i]), k))
	if goes >= 0:      # the hand to the grip's place, and back
		var before := goes; goes += dt; if before < 0.30 and goes >= 0.30: _lay.call_deferred(true, 0.24)
		var k := smoothstep(0.0, 0.30, goes) * (1.0 - smoothstep(0.52, 0.86, goes))
		if goes > 0.86: goes = -1.0
		elif spot.has("vk") and String(spot.vk[1][0]) == "itemR": _reach(s, s.get_bone_global_pose(s.find_bone(spot.vk[0][0])) * (spot.vk[0][1] as Transform3D).origin, k)
	for i in ids.size(): was[i] = s.get_bone_pose_rotation(ids[i])

func _reach(s: Skeleton3D, to: Vector3, k: float) -> void:
	if arm.min() < 0: return
	var up := s.get_bone_global_pose(arm[0]); var e := s.get_bone_global_pose(arm[1]).origin; var h := s.get_bone_global_pose(arm[2]).origin; to = h.lerp(to, k); var a := up.origin.distance_to(e); var b := e.distance_to(h); var line := to - up.origin; var d := clampf(line.length(), absf(a - b) + 0.01, a + b - 0.004); line = line.normalized(); to = up.origin + line * d
	var side := (e - up.origin) + Vector3(-0.06, 0, -0.10) * k; side = (side - line * side.dot(line)).normalized(); var x := (a * a - b * b + d * d) / (2.0 * d); var bend := up.origin + line * x + side * sqrt(maxf(a * a - x * x, 0.0))
	up.basis = Basis(Quaternion((e - up.origin).normalized(), (bend - up.origin).normalized())) * up.basis; s.set_bone_global_pose(arm[0], up)
	var f := s.get_bone_global_pose(arm[1]); h = s.get_bone_global_pose(arm[2]).origin; f.basis = Basis(Quaternion((h - f.origin).normalized(), (to - f.origin).normalized())) * f.basis; s.set_bone_global_pose(arm[1], f)

## Leather over wood, just as wide as this blade, with a mouth and a tip of metal. Made once for every blade.
static var made := {}; static var hide_: StandardMaterial3D
static func scabbard(t: Thing) -> MeshInstance3D:
	if not made.has(t.id): made[t.id] = _loft(t)
	if hide_ == null: hide_ = StandardMaterial3D.new(); hide_.vertex_color_use_as_albedo = true; hide_.roughness = 0.72; hide_.vertex_color_is_srgb = true
	var m := MeshInstance3D.new(); m.mesh = made[t.id]; m.material_override = hide_; return m
static func _loft(t: Thing) -> ArrayMesh:
	const N := 14; const M := 12; var y0 := t.root() + (0.035 if t.root() < 0.2 else -0.07); var y1 := t.look.mesh.get_aabb().end.y + 0.02; var low := PackedVector2Array(); var high := PackedVector2Array(); low.resize(N); high.resize(N); low.fill(Vector2(INF, INF)); high.fill(Vector2(-INF, -INF))
	for i in t.look.mesh.get_surface_count():
		var a := t.look.mesh.surface_get_arrays(i); var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var f: PackedInt32Array = a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX] else PackedInt32Array(range(v.size()))
		for j in range(0, f.size(), 3):      # along every edge, for a blade has few points between its ends
			for e in 3:
				var p := v[f[j + e]]; var q := v[f[j + (e + 1) % 3]]
				for k in 9:
					var r := p.lerp(q, k / 8.0); if r.y < y0: continue
					var n := clampi(int((r.y - y0) / (y1 - y0) * N), 0, N - 1); low[n] = low[n].min(Vector2(r.x, r.z)); high[n] = high[n].max(Vector2(r.x, r.z))
	for n in range(1, N): if low[n].x == INF: low[n] = low[n - 1]; high[n] = high[n - 1]
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var rings := []
	for n in N + 1:
		var i := mini(n, N - 1); var j := maxi(n - 1, 0); var c := ((low[i] + high[i] + low[j] + high[j]) / 4.0); var h := ((high[i] - low[i]).max(high[j] - low[j]) / 2.0 + Vector2(0.007, 0.007)).max(Vector2(0.012, 0.016)); h.x = minf(h.x, 0.024); if n == N: h *= 0.45
		var y := lerpf(y0, y1, float(n) / N); var ring := []; for k in M: var w := k * TAU / M; ring.append(Vector3(c.x + cos(w) * h.x, y, c.y + sin(w) * h.y))
		rings.append(ring)
	for n in N:
		st.set_color(Color("8c7748") if n == 0 or n >= N - 2 else Color("3f2a1c") if n % 4 else Color("5a3d27")); st.set_smooth_group(0)
		for k in M: var a: Vector3 = rings[n][k]; var b: Vector3 = rings[n][(k + 1) % M]; var c: Vector3 = rings[n + 1][(k + 1) % M]; var d: Vector3 = rings[n + 1][k]; for p in [a, b, c, a, c, d]: st.add_vertex(p)
	for q in [[0, true], [N, false]]:
		var r: Array = rings[q[0]]; st.set_smooth_group(-1); for k in range(1, M - 1): for p in ([r[0], r[k + 1], r[k]] if q[1] else [r[0], r[k], r[k + 1]]): st.add_vertex(p)
	st.generate_normals(); return st.commit()
