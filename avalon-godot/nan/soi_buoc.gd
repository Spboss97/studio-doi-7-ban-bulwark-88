extends SceneTree
## How everybody of a map goes, measured in the game itself, sixty times a second: do the feet stand still on the ground while the body goes over them, does he go where he looks,
## does whoever works stay where he is, does anybody run into something or into somebody.
## DONG="maud bram": Cai walks and runs about the map, stops, and these come with him one after the other.
## MAN="c05-m03 tran-1" [GIAY=40] [CAI=1] [NOI=1] godot --headless --path . --fixed-fps 60 -s nan/soi_buoc.gd      CAI=1: Cai runs up to one after the other. NOI=1: prints everybody. Ends with BUOC OK or the number of faults.
const SOLES := ["footL", "footR", "toeL", "toeR"]
var rows := {}; var bad := 0
func _init() -> void: go()

class Row:
	var f: Node3D; var name := ""; var what := ""; var bones := []; var low := []; var pts := []; var p := Vector3.ZERO; var yaw := 0.0; var go := 0.0; var slip := 0.0; var glide := 0.0; var side := 0.0; var idle_slip := 0.0; var most := 0.0; var leap := 0.0; var spin := 0.0; var turned := 0.0; var bent := 0.0; var wall := 0.0; var crowd := 0.0; var wall_at := ""; var off := 0.0; var up := 0.0; var from := Vector3.ZERO; var n := 0; var world := []; var floor_ := 0.0; var wrong := []; var still := 0.0; var toil := 0.0; var lately := 0.0; var worst := 0.0; var where := ""

func go() -> void:
	await process_frame
	var A: Script = load("res://scripts/actor.gd"); A.set("frugal", false); A.set("beside", false); var L: Script = load("res://scripts/land.gd"); load("res://scripts/spells.gd").set("peace", true); var C: Script = load("res://scripts/called.gd")
	for mm in OS.get_environment("MAN").split(" ", false): for pal: String in (OS.get_environment("DONG").split(" ", false) if OS.get_environment("DONG") else PackedStringArray([""])):
		var m: String = mm
		seed(hash(m)); L.set("file", "res://maps/%s.json" % m); change_scene_to_file("res://main.tscn"); for i in 20: await process_frame
		var w: Node = current_scene; var cai := OS.get_environment("CAI") == "1"; w.hero.safe = 9999.0; var all := []; rows = {}
		for b in w.herd.all.duplicate(): b.at = Vector2(900, 900); b.set_physics_process(false); b.set_process(false)
		if not pal: w.story.bag.ally = ""; w.bring_ally(false)
		else: w.story.bag.friends[pal] = 0; w.story.bag.ally = pal; w.bring_ally(false)
		for f in ([w.ally] if pal else w.folk + ([w.ally] if w.ally else [])):
			var r := Row.new(); r.f = f; var sk: Skeleton3D = f.body.skel; r.name = (str(f.id) if f.get("id") else str(f.who)) + "/" + f.body.id; r.what = str(f.get("chore")) if f.get("chore") else "roam" if f.get("roads") and f.get("beat") != null else "beat" if f.get("beat") else ""
			for n in SOLES: var b := sk.find_bone(n); if b >= 0: r.bones.append(b); r.low.append(sk.get_bone_global_rest(b).origin.y); r.pts.append(Vector3.ZERO)
			r.world = r.pts.duplicate(); sk.skeleton_updated.connect(func(): r.floor_ = f.global_position.y; for i in r.bones.size(): r.world[i] = sk.global_transform * sk.get_bone_global_pose(r.bones[i]).origin)      # with all that is added to the move
			all.append(r); r.from = f.global_position; r.p = f.global_position; r.yaw = f.body.global_rotation.y; r.spin = 0.0
		var secs := float(OS.get_environment("GIAY")) if OS.get_environment("GIAY") else 40.0; var who := 0; var dt := 1.0 / 60.0
		for k in int(secs * 60):
			if is_instance_valid(C.me): C.me.queue_free(); C.me = null
			paused = false
			if cai and k % 240 == 0 and w.folk: who += 1      # he comes from one side and runs through where somebody is
			if pal: _tour(w, k, dt)
			elif cai and w.folk: _run(w, w.folk[who % w.folk.size()], k % 240)
			await physics_frame; await process_frame
			if OS.get_environment("HONG"): for r: Row in all: r.f.body.pace *= 0.5      # a fault made on purpose: is it seen?
			for r: Row in all: _look(r, w, dt, k)
		for r: Row in all: _tell(r, m, secs)
	print("BUOC OK" if bad == 0 else "BUOC %d SAI" % bad); quit(mini(bad, 100))

func _run(w: Node, f: Node3D, t: int) -> void:
	var q: Vector3 = f.global_position; var a := float(w.folk.find(f)) * 1.7; var d := Vector3(cos(a), 0, sin(a)); var s := (t - 60) / 60.0 * 3.0
	if t > 120: return
	if t == 0: w.set_meta("mid", q)
	q = w.get_meta("mid"); var to := q + d * s + d.cross(Vector3.UP) * 0.35; w.hero.place(to, atan2(d.x, d.z)); w.hero.velocity = d * 3.0

var far_: PackedInt32Array; var goal_ := Vector2.INF
func _tour(w: Node, k: int, dt: float) -> void:      # Cai goes from place to place: eight seconds, then he stands three
	var h: Node3D = w.hero; var me := Vector2(h.global_position.x, h.global_position.z); h.driven = true; h.safe = 9999.0
	if k == 0: goal_ = Vector2.INF
	if goal_ == Vector2.INF or me.distance_to(goal_) < 0.6:
		for t in 200:
			var p := Vector2(randf_range(-20, 20), randf_range(-20, 20)); if w.roads.room(p) < 0.7 or p.distance_to(me) < 6.0 or w.walked[w.roads.cell(p)] >= Way.FAR: continue
			goal_ = p; far_ = w.roads.spread(p, 0.44); break
	var t := k % 660; var v := [1.6, 3.6][(k / 660) % 2] as float if t < 480 else 0.0; var q: Vector2 = w.roads.lead(me, far_, 0.44); if q == me: v = 0.0; goal_ = Vector2.INF
	var d := (q - me).normalized(); var n := me + d * v * dt; h.velocity = Vector3(d.x, 0, d.y) * v; h.speed = v
	if v > 0: h.facing = lerp_angle(h.facing, atan2(d.x, d.y), 0.15); h.global_position = Vector3(n.x, h.global_position.y, n.y)

func _look(r: Row, w: Node, dt: float, k: int) -> void:
	var f := r.f; var p := f.global_position; var v := Vector2(p.x - r.p.x, p.z - r.p.z); var sp := v.length() / dt; var yaw: float = f.body.global_rotation.y; var sk: Skeleton3D = f.body.skel; var least := 99.0; var high := 99.0
	for i in r.bones.size():
		var q: Vector3 = r.world[i]; var h: float = q.y - r.floor_ - r.low[i] * sk.scale.y; high = minf(high, h)
		if h < 0.03: least = minf(least, Vector2(q.x - r.pts[i].x, q.z - r.pts[i].z).length() / dt)
		r.pts[i] = q
	r.n += 1; r.lately = r.lately * 0.94 + (minf(least, 3.0) * dt if least < 90 and least > 0.12 else 0.0); if r.n > 60 and r.lately > r.worst: r.worst = r.lately; r.where = "%.1f s, %.1f %.1f, đi %.2f m/s, pace %.2f" % [k * dt, p.x, p.z, sp, f.body.pace]      # how far the feet slid within about a quarter of a second
	if r.n > 30:
		r.turned = r.turned * 0.995 + absf(angle_difference(r.yaw, yaw)); r.bent = r.bent * 0.995 + v.length(); if r.turned > 7.0 and r.bent < 0.6: r.spin += dt
		if v.length() > 0.12: r.leap = maxf(r.leap, v.length()); r.wrong.append("nhảy %.2f m" % v.length())
		else:
			if sp > 0.06:
				r.go += v.length(); if f.body.held in ["work", "talk"] and f.body.held_k > 0.5: r.toil += v.length()
				if least < 90: r.slip += minf(least, sp * 2.0) * dt
				var a := absf(angle_difference(atan2(v.x, v.y), yaw)); if f.body.pace < 0.05: r.glide += v.length()
				elif a > 0.8: r.side += v.length()
			else: r.still += dt; if least < 90 and least > 0.10: r.idle_slip += least * dt
		var room: float = w.roads.room(Vector2(p.x, p.z)); if room < 0.18 and sp > 0.06: r.wall += dt
		if sp > 0.06: for o in w.folk: if o != f and Vector2(o.global_position.x - p.x, o.global_position.z - p.z).length() < 0.5: r.crowd += dt
		if high < 90 and high > r.off: r.off = high; r.wall_at = "%.1f s, %s, pace %.2f, sàn %.2f" % [k * dt, f.body.held + f.body.acting, f.body.pace, p.y]
		if high < 90: r.off = maxf(r.off, high); r.up = minf(r.up, high)
	if OS.get_environment("KE") and f.body.id == OS.get_environment("KE").get_slice(",", 0) and absf(k * dt - float(OS.get_environment("KE").get_slice(",", 1))) < (float(OS.get_environment("KE").get_slice(",", 2)) if OS.get_environment("KE").count(",") > 1 else 0.4):
		var g := []; if f.body.tread: for l in f.body.tread.legs: g.append("%s off %.2f t %.2f turn %.2f h %.3f ahead %.2f" % ["D" if l.down else "-", l.off.length(), l.t, l.turn, r.world[f.body.tread.legs.find(l)].y - p.y - r.low[f.body.tread.legs.find(l)], l.ahead])
		print("K %.2f at %.2f %.2f pace %.2f yaw %.2f least %.2f  %s %s" % [k * dt, p.x, p.z, f.body.pace, yaw, least, [f.aim, f.lost, f.crowd, f.job, w.roads.room(Vector2(p.x, p.z))] if f.get("aim") else "", g])
	r.p = p; r.yaw = yaw

func _tell(r: Row, m: String, secs: float) -> void:
	var o := []; var gone := Vector2(r.p.x - r.from.x, r.p.z - r.from.z).length()
	if r.toil > 0.10 or r.what in ["work", "talk"] and not r.f.roads and gone > 0.02: o.append("đang làm mà xê dịch %.2f m" % maxf(r.toil, gone if not r.f.roads else 0.0))
	if r.go > 0.5 and r.slip / r.go > 0.22: o.append("chân trượt %d%%" % roundi(r.slip / r.go * 100))
	if r.worst > (0.20 if r.f.get("bag") else 0.12): o.append("lê chân %.2f m lúc %s" % [r.worst, r.where])
	if r.glide > 0.10: o.append("trôi khi đứng %.2f m" % r.glide)
	if r.side > maxf(0.5, r.go * 0.04): o.append("đi ngang %.2f m" % r.side)
	if r.idle_slip > 0.05 * secs: o.append("đứng mà chân lê %.2f m" % r.idle_slip)
	if r.spin > 0.5: o.append("xoay vòng %.1f s" % r.spin)
	if r.wall > 0.3: o.append("chạm vật %.1f s" % r.wall)
	if r.crowd > 0.3: o.append("chạm người %.1f s" % r.crowd)
	if r.off > 0.06: o.append("chân hở đất %.2f lúc %s" % [r.off, r.wall_at])
	if r.up < -0.06: o.append("chân lún %.2f" % r.up)
	if r.wrong: o.append("%d lần %s" % [r.wrong.size(), r.wrong[0]])
	bad += int(not o.is_empty())
	if o or OS.get_environment("NOI"): print("B %s %s [%s] đi %.1f m trượt %.0f%% xoay %.1f nhất %.2f: %s" % [m, r.name, r.what, r.go, 100.0 * r.slip / maxf(r.go, 0.01), r.spin, r.worst, "; ".join(o)])
