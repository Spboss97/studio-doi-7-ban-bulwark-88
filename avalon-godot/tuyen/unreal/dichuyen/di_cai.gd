extends Node3D
## Cai's way of moving (trial). What was learnt: free walking turns the whole man; with a foe in his eye he faces it and steps round it;
## a step aside or a roll with a moment in which nothing hits him; a blow carries him to the foe, he may turn only before it falls,
## and he may break off only after it. Every step is planned: a foot on the ground stays where it is until it is lifted.
## Tell him each frame what the player wants (ask), then call step(dt). All numbers that make the feeling are here:
const WALK := 1.6; const JOG := 3.7; const SPRINT := 5.8                 # free, metres a second
const L_FWD := 2.7; const L_SIDE := 2.1; const L_BACK := 1.75            # with a foe in his eye
const ACC := 13.0; const STOP := 15.0; const TURN := 9.5; const TURN_FAST := 5.2      # radians a second; slower when he sprints
const ROLL := {"long": 0.74, "far": 3.7, "safe": [0.02, 0.45]}; const SIDE := {"long": 0.46, "far": 2.2, "safe": [0.03, 0.27]}
const KEEP_ASK := 0.24           # a key pressed too early is remembered this long
const BLOWS := ["slash1", "slash2", "stab"]; const REACH := 1.75; const LUNGE := 1.05

var ask := {"go": Vector3.ZERO, "walk": false, "sprint": false, "roll": false, "side": false, "hit": false, "draw": false, "stow": false}
var foe: Node3D                  # whom he has in his eye
var at := Vector3.ZERO; var yaw := 0.0; var vel := Vector3.ZERO; var state := "free"; var t := 0.0; var armed := 0.0; var safe := false; var combo := 0
signal strikes(blow: String)
var skel: Skeleton3D; var B := {}; var clips := {}; var bones: PackedInt32Array; var rest_foot := {}; var L1 := 0.0; var L2 := 0.0; var ball := {}; var held: Transform3D; var sword: Node3D; var sword_rest: Transform3D; var strike := {}
var early := {"roll": -9.0, "side": -9.0, "hit": -9.0}; var clock := 0.0
var feet: Array[Dictionary] = []; var phase := 0.0; var going := false; var rate := 1.0; var duty := 0.64; var act := {}; var hipy := 0.0; var hip_yaw := 0.0; var lean := Vector3.ZERO; var last_vel := Vector3.ZERO; var guard := 0.0; var up_from: Array = []; var up_k := 1.0; var drawn_t := -1.0; var stow_t := -1.0; var in_hand := false; var head_yaw := 0.0; var sword_now: Transform3D; var glide := 1.0; var steps: Array = []; var moving := 0.0; var idle_t := 0.0
var cape: Cape

func setup(sk: Skeleton3D, mau: Dictionary, parts: Dictionary) -> void:
	skel = sk; add_child(skel)
	for i in skel.get_bone_count(): B[skel.get_bone_name(i)] = i
	skel.set_bone_parent(B.abdomen_012, B.pelvis_01); var pr := skel.get_bone_global_rest(B.pelvis_01)      # the trunk goes with the hips
	var g := skel.get_bone_global_rest(B.root) * skel.get_bone_rest(B.abdomen_012); skel.set_bone_rest(B.abdomen_012, pr.affine_inverse() * g); skel.reset_bone_poses()
	for n in mau.bones: bones.append(B[n])
	for k in mau.clips:
		var c: Dictionary = mau.clips[k]; var n: int = c.n; var hips := PackedVector3Array(); var rot: Array[Quaternion] = []
		for i in n: hips.append(Vector3(c.hip[i * 3], c.hip[i * 3 + 1], c.hip[i * 3 + 2]))
		for i in n * bones.size(): rot.append(Quaternion(c.rot[i * 4], c.rot[i * 4 + 1], c.rot[i * 4 + 2], c.rot[i * 4 + 3]).normalized())
		var ff: Array = c.feet.map(func(f): return [Vector3(f[0][0], 0, f[0][1]), Vector3(f[1][0], 0, f[1][1])]); var top := 0
		for i in n: if ff[i][0].z > ff[top][0].z: top = i
		clips[k] = {"n": n, "hip": hips, "rot": rot, "feet": ff, "lead": float(top) / (n - 1)}
	strike = mau.strike; held = Transform3D(Basis(Quaternion(mau.held.quat[0], mau.held.quat[1], mau.held.quat[2], mau.held.quat[3])), Vector3(mau.held.at[0], mau.held.at[1], mau.held.at[2]))
	var G := func(n): return skel.get_bone_global_rest(B[n])
	L1 = G.call("lThigh").origin.distance_to(G.call("lShin").origin); L2 = G.call("lShin").origin.distance_to(G.call("lFoot").origin)
	for s in "lr":
		var a: Transform3D = G.call(s + "Foot"); var b: Vector3 = G.call(s + "Toe").origin; ball[s] = {"up": Vector3(0, a.origin.y - 0.0, 0), "back": a.origin - Vector3(b.x, 0, b.z), "basis": a.basis, "toe": G.call(s + "Toe").basis, "h": b.y}
	for n in parts: _hang(n, parts[n], mau.rest[n])
	hipy = clips.idle_tay.hip[0].y; for i in 2: var f := _home(i, at, yaw); feet.append({"p": f, "yaw": yaw, "air": false, "u": 0.0, "p0": f, "y0": yaw, "to": f, "ty": yaw, "T": 0.3, "own": false, "h": 0.08, "wait": 0.0, "pitch0": 0.0, "age": 0.0})
	cape = Cape.new(); cape.about(skel, B)

func _hang(n: String, thing: Node3D, r: Dictionary) -> void:      # Blender (x left, y back, z up) -> here (x left, y up, z ahead)
	var m := Basis(Vector3(r.turn[0][0], r.turn[1][0], r.turn[2][0]), Vector3(r.turn[0][1], r.turn[1][1], r.turn[2][1]), Vector3(r.turn[0][2], r.turn[1][2], r.turn[2][2])); var c := Basis(Vector3(1, 0, 0), Vector3(0, 0, -1), Vector3(0, 1, 0))
	var w := Transform3D(c * m * c.inverse(), Vector3(r.at[0], r.at[2], -r.at[1])); var loc: Transform3D = skel.get_bone_global_rest(B[r.bone]).affine_inverse() * w
	if n == "kiem": sword = thing; sword_rest = loc; skel.add_child(thing); sword_now = loc; return
	var ba := BoneAttachment3D.new(); skel.add_child(ba); ba.bone_name = r.bone; ba.add_child(thing); thing.transform = loc

static func ease_(x: float) -> float: x = clampf(x, 0, 1); return x * x * (3 - 2 * x)
static func bump(x: float, a: float, b: float, c: float, d: float) -> float: return ease_((x - a) / (b - a)) * (1.0 - ease_((x - c) / (d - c)))
static func ahead(y: float) -> Vector3: return Vector3(sin(y), 0, cos(y))
static func toward(v: Vector3) -> float: return atan2(v.x, v.z)
static func turn_(a: float, b: float, most: float) -> float: return a + clampf(wrapf(b - a, -PI, PI), -most, most)

func to_foe() -> Vector3: var v := foe.global_position - at; v.y = 0; return v
func locked() -> bool: return is_instance_valid(foe) and not ask.sprint
func _home(i: int, p: Vector3, y: float) -> Vector3:
	var c: Vector3 = clips.idle_tay.feet[0][i].lerp(clips.idle_kiem.feet[0][i], guard); return p + Basis(Vector3.UP, y) * c

# ---- what he does -------------------------------------------------------------------------------------------------------------
func begin(s: String, d := {}) -> void: state = s; t = 0.0; act = d
func step(dt: float) -> void:
	clock += dt; t += dt; for k in early: if ask[k]: early[k] = clock
	var hot := func(k): return clock - early[k] < KEEP_ASK
	if (ask.draw or (ask.hit and not in_hand)) and drawn_t < 0 and not in_hand: drawn_t = 0.0
	if ask.stow and in_hand and stow_t < 0 and state == "free": stow_t = 0.0
	safe = false; var can_dodge: bool = state == "free" or (state == "blow" and (t > act.strike + 0.12 or t < 0.08)); var can_hit: bool = in_hand and drawn_t < 0 and (state == "free" or (state == "blow" and t > act.strike + 0.15) or (state in ["roll", "side"] and t > act.long - 0.14))
	if can_dodge and (hot.call("roll") or hot.call("side")):
		var kind := "roll" if hot.call("roll") else "side"; early.roll = -9.0; early.side = -9.0; var dir: Vector3 = ask.go.normalized() if ask.go.length() > 0.2 else -ahead(yaw); var k: Dictionary = ROLL if kind == "roll" else SIDE
		_snap(); begin(kind, {"dir": dir, "long": k.long, "far": k.far, "gone": 0.0, "yaw": toward(dir) if kind == "roll" else yaw, "to": at + dir * k.far}); _dodge_feet(); combo = 0
	elif can_hit and hot.call("hit"):
		early.hit = -9.0; if state != "blow" or combo > 2: combo = 0
		_blow(BLOWS[combo]); combo += 1
	match state:
		"free": _free(dt)
		"roll", "side": _dodge(dt)
		"blow": _blow_go(dt)
		"hurt":
			vel = vel.move_toward(Vector3.ZERO, 12 * dt); at += vel * dt
			if t > 0.45: begin("free")
	if state == "free" and t > 0.5: combo = 0
	_legs(dt); _pose(dt)

func _free(dt: float) -> void:
	var go: Vector3 = ask.go; var much := minf(go.length(), 1.0)
	if locked():
		yaw = turn_(yaw, toward(to_foe()), TURN * 0.8 * dt); var want := Vector3.ZERO
		if much > 0.1: var d := go.normalized(); var c := d.dot(ahead(yaw)); var top := lerpf(L_SIDE, L_FWD, c) if c > 0 else lerpf(L_SIDE, L_BACK, -c); want = d * top * much
		vel = vel.move_toward(want, (ACC if want != Vector3.ZERO else STOP) * 0.75 * dt)
	else:
		var sp := vel.length()
		if much > 0.1:
			var off := absf(wrapf(toward(go) - yaw, -PI, PI)); yaw = turn_(yaw, toward(go), lerpf(TURN, TURN_FAST, clampf((sp - JOG) / 2.0, 0, 1)) * dt); var top := (SPRINT if ask.sprint else WALK if ask.walk else JOG) * much * (1.0 - 0.75 * ease_((off - 0.5) / 1.8))      # a sharp turn costs speed
			sp = move_toward(sp, top, (ACC * 0.55 if top > sp else STOP) * dt)
		else: sp = move_toward(sp, 0, STOP * 0.7 * dt)
		vel = vel.move_toward(ahead(yaw) * sp, 26 * dt)
	at += vel * dt

func hurt(from: Vector3) -> void:
	_snap(); begin("hurt"); var d := at - from; d.y = 0; vel = d.normalized() * 2.6; going = false; var end := at + d.normalized() * 0.28; var i := 0 if (feet[0].p - feet[1].p).dot(d) > 0 else 1
	if feet[1 - i].air: i = 1 - i
	_lift(i, _home(i, end, yaw) + d.normalized() * 0.12, yaw, 0.18); _lift(1 - i, _home(1 - i, end, yaw), yaw, 0.2, 0.18)

func _dodge(dt: float) -> void:
	var k: Dictionary = ROLL if state == "roll" else SIDE; safe = t > k.safe[0] and t < k.safe[1]; var x: float = clampf(t / act.long, 0, 1); var gone: float = act.far * lerpf(ease_(x), 1.0 - pow(1.0 - x, 1.9), 0.55) if state == "side" else act.far * (0.5 * x + 0.5 * ease_(x * 1.1)); var d: float = gone - act.gone; act.gone = gone; vel = act.dir * d / dt; at += act.dir * d
	if state == "roll": yaw = turn_(yaw, act.yaw, 16 * dt)
	elif is_instance_valid(foe): yaw = turn_(yaw, toward(to_foe()), TURN * 0.6 * dt)
	if t >= act.long: vel = act.dir * minf(vel.length(), JOG * 0.6) if ask.go.length() > 0.2 else Vector3.ZERO; begin("free")

func _blow(b: String) -> void:
	_snap(); var st: float = strike[b]; var long: float = (clips[b].n - 1) / 30.0; var far := 0.35; var dir: Vector3 = ask.go.normalized() if ask.go.length() > 0.2 else ahead(yaw)
	if is_instance_valid(foe): var d := to_foe().length(); far = clampf(d - REACH + 0.25, 0.0, LUNGE) if d < REACH + LUNGE + 0.6 else 0.5; dir = to_foe().normalized()
	begin("blow", {"name": b, "strike": st, "long": long, "far": far, "dir": dir, "gone": 0.0, "done": false})
	var y := toward(dir); var end: Vector3 = at + dir * far; var f: Array = clips[b].feet[mini(roundi(st * 30), clips[b].n - 1)]; var want := [end + Basis(Vector3.UP, y) * f[0], end + Basis(Vector3.UP, y) * f[1]]; var need := [feet[0].p.distance_to(want[0]), feet[1].p.distance_to(want[1])]; var first := 0 if need[0] > need[1] else 1
	if feet[1 - first].air: first = 1 - first
	going = false; _lift(first, want[first], y + (0.12 if first == 0 else -0.25), st - 0.03, 0.0, 0.09); act.second = [1 - first, want[1 - first], y + (0.12 if first == 1 else -0.35)]

func _blow_go(dt: float) -> void:
	if is_instance_valid(foe) and t < act.strike - 0.08: yaw = turn_(yaw, toward(to_foe()), TURN * dt)      # he turns only before it falls
	var gone: float = act.far * ease_(t / act.strike); at += act.dir * (gone - act.gone); vel = act.dir * (gone - act.gone) / dt; act.gone = gone
	if not act.done and t >= act.strike: act.done = true; strikes.emit(act.name); var q: Array = act.second; if not feet[q[0]].air and feet[q[0]].p.distance_to(q[1]) > 0.10: _lift(q[0], q[1], q[2], 0.24, 0.0, 0.07)
	if t >= act.long: begin("free")

# ---- the feet -----------------------------------------------------------------------------------------------------------------
func _lift(i: int, to: Vector3, y: float, T: float, wait := 0.0, h := 0.09) -> void: var f := feet[i]; f.to = to; f.ty = y; f.T = maxf(T, 0.12); f.wait = wait; f.h = h; f.own = true; f.air = f.air and wait <= 0; if wait <= 0: _off(f)
func _off(f: Dictionary) -> void: f.air = true; f.u = 0.0; f.p0 = f.p; f.y0 = f.yaw; f.pitch0 = f.get("pitch", 0.0); f.lift0 = f.get("lift", 0.0)
func _dodge_feet() -> void:
	going = false; var y: float = act.yaw
	if state == "roll": return
	var lead := 0 if act.dir.dot(feet[0].p - feet[1].p) > 0 else 1; if feet[1 - lead].air: lead = 1 - lead
	_lift(lead, _home(lead, act.to, y) + act.dir * 0.05, y, 0.34, 0.0, 0.07); _lift(1 - lead, _home(1 - lead, act.to, y), y, 0.34, 0.06, 0.10)

func _legs(dt: float) -> void:
	var sp := vel.length(); var walks: bool = state == "free" and (sp > 0.25 or ask.go.length() > 0.2 and sp > 0.05); moving = move_toward(moving, 1.0 if walks else 0.0, dt * 5)
	# the hips turn towards where he goes, the chest stays on the foe
	var want := 0.0
	if state == "free" and sp > 0.4: var a := wrapf(toward(vel) - yaw, -PI, PI); want = clampf(a if absf(a) < 1.9 else a - signf(a) * PI, -0.85, 0.85); if absf(a) > 1.75 and absf(a) < 2.05 and hip_yaw != 0: want = absf(want) * signf(hip_yaw)
	hip_yaw = lerpf(hip_yaw, want, 1 - exp(-9 * dt)); var hy := yaw + hip_yaw
	if walks:
		if not going:      # he starts with the foot that lies behind
			going = true; var d := vel.normalized(); var back := 0 if (feet[0].p - feet[1].p).dot(d) < 0 else 1; if feet[1 - back].air: back = 1 - back
			if feet[0].air and feet[1].air: back = 0 if feet[0].u < feet[1].u else 1; var o := feet[1 - back]; o.own = true; o.to = o.p + vel * 0.08; o.to.y = 0; o.ty = yaw; o.T = 0.08 / maxf(1 - o.u, 0.2)      # both in the air: the one is set down, the other goes on
			duty = 0.64; phase = fposmod(duty - 0.5 * back + 0.001, 1.0); var b := feet[back]; b.own = false; b.wait = 0.0; feet[1 - back].wait = 0.0; _off(b); b.ph0 = duty + 0.001; b.ph = duty + 0.001
		rate = lerpf(rate, (1.35 + 0.38 * sp) * 0.5, 1 - exp(-20 * dt)); duty = lerpf(duty, lerpf(0.64, 0.37, ease_((sp - 1.9) / 2.4)), 1 - exp(-10 * dt)); phase = fposmod(phase + rate * dt, 1.0)
	elif going:
		going = false
		for i in 2: if feet[i].air: var f := feet[i]; var left: float = maxf(0.10, (1 - f.u) * 0.30); f.own = true; f.k0 = f.u; f.T = left / maxf(1 - f.u, 0.2); f.to = _home(i, at + vel * 0.12, yaw); f.ty = yaw
	for i in 2:
		var f := feet[i]; f.age += dt; f.land = false
		if state == "roll": continue
		if f.wait > 0: f.wait -= dt; if f.wait <= 0: _off(f)
		if f.own and f.air:      # a step with a goal of its own
			f.u += dt / f.T; _swing(i, f, f.to, f.ty)
		elif going:
			var ph := fposmod(phase + 0.5 * i, 1.0); f.ph = ph
			if not f.air and ph >= duty and ph < 0.97: _off(f); f.ph0 = ph
			elif f.air and ph < f.ph0 - 0.02: f.u = 1.0
			if f.air:
				if f.u < 1.0: f.u = clampf((ph - f.ph0) / (1 - f.ph0), 0, 0.999)
				var left := (1 - ph) / rate if f.u < 1 else 0.0; var side := Basis(Vector3.UP, hy) * Vector3(0.085 if i == 0 else -0.085, 0, 0); var go := ahead(hy); f.h = lerpf(0.07, 0.17, ease_((sp - 1.5) / 3.0)); _swing(i, f, at + vel * (left + duty / rate * 0.5) + side + go * 0.02, hy + (0.10 if i == 0 else -0.10))
		elif not f.air and f.wait <= 0 and state == "free" and not feet[1 - i].air:      # standing: a foot that lies wrong is set right
			var h := _home(i, at, yaw); if f.age > 0.12 and (f.p.distance_to(h) > 0.09 or absf(wrapf(f.yaw - yaw, -PI, PI)) > 0.5): _lift(i, h, yaw, 0.26, 0.0, 0.05)
	for i in 2:      # nobody leaves a foot behind
		var f := feet[i]; if state == "roll" or f.air or f.p.distance_to(at + Basis(Vector3.UP, hy) * Vector3(0.09 if i == 0 else -0.09, 0, 0)) < (0.74 if state == "free" else 0.66) or (state == "free" and feet[1 - i].air and feet[1 - i].u < 0.55 and f.p.distance_to(at) < 0.77): continue
		if going:
			_off(f); f.ph0 = minf(fposmod(phase + 0.5 * i, 1.0), 0.6)
			if fposmod(phase + 0.5 * i, 1.0) < 0.12: _lift(i, _home(i, at + vel * 0.2, yaw), yaw, 0.2)
		elif state == "blow" and i == act.second[0]: _lift(i, act.second[1], act.second[2], maxf(0.2, act.strike - t + 0.06), 0.0, 0.07)
		else: _lift(i, _home(i, at + vel * 0.1, yaw), yaw, 0.2)
	for i in 2: if not feet[i].air: _stand(feet[i], sp)

func _swing(i: int, f: Dictionary, to: Vector3, ty: float) -> void:
	var u := clampf(f.u, 0, 1); var e := ease_(u); f.p = f.p0.lerp(to, e); f.yaw = f.y0 + wrapf(ty - f.y0, -PI, PI) * e; var fwd: float = clampf((to - f.p0).dot(ahead(f.yaw)) * 2.5, -1, 1); var run := ease_((vel.length() - 2.0) / 2.5) if going else 0.0
	f.lift = f.h * pow(sin(PI * minf(u * 1.02, 1)), 0.9) * (1 + 0.9 * run * bump(u, 0.0, 0.3, 0.35, 0.8)) + f.get("lift0", 0.0) * (1 - ease_(u * 3)); var land := -0.24 if fwd > 0 else 0.30; f.pitch = lerpf(f.pitch0, land * absf(fwd), ease_(u * 1.15 - 0.1)) + 0.45 * run * bump(u, 0, 0.25, 0.3, 0.7)
	if f.u >= 1: f.air = false; f.own = false; f.p = to; f.yaw = ty; f.lift = 0.0; f.age = 0.0; f.land = true; f.pl = f.pitch; steps.append([clock, i, f.p])
func _stand(f: Dictionary, sp: float) -> void:
	f.lift = 0.0; var land: float = f.get("pl", 0.0) * (1 - ease_(f.age / 0.09)); var off := 0.0
	if going and f.has("ph"): var x := clampf(f.ph / duty, 0, 1); var fwd := vel.normalized().dot(ahead(f.yaw)); off = ease_((x - 0.55) / 0.45) * lerpf(0.42, 0.75, ease_((sp - 1.5) / 3)) * maxf(fwd, 0)
	f.pitch = land + off

# ---- the body -----------------------------------------------------------------------------------------------------------------
func _snap() -> void: up_from = []; for b in bones: up_from.append(skel.get_bone_pose_rotation(b)); up_k = 0.0
func sample(c: String, x: float, loop := false) -> Array:      # -> turns of all bones, place of the hips. x in frames
	var k: Dictionary = clips[c]; var n: int = k.n; if loop: x = fposmod(x, n - 1)
	x = clampf(x, 0, n - 1.001); var a := int(x); var f := x - a; var m := bones.size(); var out := []; out.resize(m)
	for i in m: out[i] = k.rot[a * m + i].slerp(k.rot[(a + 1) * m + i], f)
	return [out, k.hip[a].lerp(k.hip[a + 1], f)]
func mix(a: Array, b: Array, w: float) -> Array:
	if w <= 0: return a
	if w >= 1: return b
	var o := []; o.resize(a[0].size()); for i in o.size(): o[i] = a[0][i].slerp(b[0][i], w)
	return [o, a[1].lerp(b[1], w)]
func turn_world(n: String, q: Basis) -> void: var b: int = B[n]; var p := skel.get_bone_global_pose(skel.get_bone_parent(b)).basis; skel.set_bone_pose_rotation(b, (p.inverse() * q * skel.get_bone_global_pose(b).basis).get_rotation_quaternion())
func set_world(n: String, g: Basis) -> void: var b: int = B[n]; skel.set_bone_pose_rotation(b, (skel.get_bone_global_pose(skel.get_bone_parent(b)).basis.inverse() * g).get_rotation_quaternion())
static func between(a: Vector3, b: Vector3) -> Basis:
	a = a.normalized(); b = b.normalized(); var c := a.cross(b); var s := c.length(); return Basis.IDENTITY if s < 1e-6 else Basis(c / s, atan2(s, a.dot(b)))
func limb(a: String, b: String, c: String, to: Vector3, hint: Vector3) -> float:      # two bones reach for a place (all in the skeleton's room)
	var A := skel.get_bone_global_pose(B[a]).origin; var E0 := skel.get_bone_global_pose(B[b]).origin; var W0 := skel.get_bone_global_pose(B[c]).origin; var la := A.distance_to(E0); var lb := E0.distance_to(W0); var v := to - A; var far := v.length(); var d := clampf(far, absf(la - lb) * 1.05, (la + lb) * 0.9985); v = v.normalized(); var x := (la * la - lb * lb + d * d) / (2 * d); var h := (hint - v * hint.dot(v)).normalized(); var E := A + v * x + h * sqrt(maxf(la * la - x * x, 0))
	turn_world(a, between(E0 - A, E - A)); var E1 := skel.get_bone_global_pose(B[b]).origin; W0 = skel.get_bone_global_pose(B[c]).origin; turn_world(b, between(W0 - E1, A + v * d - E1)); return far - d

func _ankle(i: int, lift := 0.0) -> Transform3D:      # where the ankle is when the ball of the foot stands at p, the foot turned and tipped
	var s: String = "lr"[i]; var f := feet[i]; var r: Basis = Basis(Vector3.UP, f.yaw) * Basis(Vector3.RIGHT, f.get("pitch", 0.0)); var o: Vector3 = r * ball[s].back; var heel := (r * Vector3(0, 0, -0.17)).y; return Transform3D(r * ball[s].basis, f.p + o + Vector3.UP * (f.get("lift", 0.0) + maxf(0, -heel) + lift))

func _pose(dt: float) -> void:
	transform = Transform3D(Basis(Vector3.UP, yaw), at); idle_t += dt; var sp := vel.length(); var inv := transform.affine_inverse()
	if drawn_t >= 0: drawn_t += dt; if not in_hand and drawn_t >= 0.30: in_hand = true; glide = 0.0
	if drawn_t > 0.77: drawn_t = -1.0; _snap()
	if stow_t >= 0:
		stow_t += dt
		if in_hand and stow_t >= 0.50: in_hand = false; glide = 0.0
		if stow_t > 0.80 or state != "free": stow_t = -1.0; _snap()
	guard = move_toward(guard, 1.0 if in_hand and (foe != null or state != "free") else 0.0, dt * 3.5); armed = move_toward(armed, 1.0 if in_hand else 0.0, dt * 5)
	var run := ease_((sp - 1.9) / 1.8); var stand := mix(sample("idle_tay", idle_t * 30, true), sample("idle_kiem", idle_t * 30, true), maxf(guard, armed * 0.0)); var gait := func(c: String) -> Array: return sample(c, (phase + clips[c].lead) * (clips[c].n - 1), true)
	var P := stand
	if moving > 0:
		var g: Array = mix(gait.call("walk_tay"), gait.call("run_tay"), run) if armed <= 0 else mix(gait.call("walk_kiem"), gait.call("run_kiem"), run); if guard > 0 and not ask.sprint: g = mix(g, mix(stand, g, 0.35), guard)
		P = mix(stand, g, ease_(moving))
	var down := 0.0
	match state:
		"blow": P = sample(act.name, t * 30)
		"hurt": P = sample("hit_kiem", t * 30)
		"side": P = mix(P, sample("dash_kiem", 4 + t * 12), 0.55 * bump(t, 0, 0.10, 0.26, 0.46)); down = 0.13 * bump(t, 0, 0.12, 0.22, 0.46)
	if drawn_t >= 0:      # drawing goes on over walking: the trunk and arms only
		var R := sample("rut", drawn_t * 30); var w := bump(drawn_t, 0, 0.08, 0.68, 0.77); var hipq: Quaternion = P[0][0]; P = mix(P, R, w); P[0][0] = hipq
	if stow_t >= 0: var R := sample("rut", (0.77 - stow_t) * 30); var w := bump(stow_t, 0, 0.1, 0.68, 0.8); var hipq: Quaternion = P[0][0]; P = mix(P, R, w); P[0][0] = hipq
	up_k = minf(up_k + dt / 0.13, 1.0)
	for i in bones.size(): skel.set_bone_pose_rotation(bones[i], up_from[i].slerp(P[0][i], ease_(up_k)) if up_k < 1 else P[0][i])
	# he leans into his speeding up and slowing down, and into a turn
	var acc := (vel - last_vel) / dt; last_vel = vel; if state != "free": acc = Vector3.ZERO
	var goal := acc.limit_length(14) * 0.012 + vel * 0.012; if state == "side": goal = act.dir * 0.30 * bump(t, 0, 0.1, 0.2, 0.42)
	lean = lean.lerp(goal, 1 - exp(-8 * dt)); var ll := inv.basis * lean; var tip := Basis(Vector3(ll.z, 0, -ll.x).normalized(), ll.length()) if ll.length() > 1e-4 else Basis.IDENTITY
	var bob := 0.0; var sway := 0.0
	if moving > 0: var q := cos(TAU * 2 * (phase - duty * 0.5)); bob = moving * lerpf(0.012 * q, -0.030 * q, run); sway = moving * lerpf(0.022, 0.012, run) * cos(TAU * (phase - duty * 0.5))
	var hip: Vector3 = P[1]; hip.y += bob - down - 0.03 * guard - 0.025 * run * moving; if state == "blow": hip.z = clampf(hip.z, -0.05, 0.22)
	else: hip.z *= 0.3
	hip.x = hip.x * (1 - moving) + sway; var pb := Basis(Vector3.UP, hip_yaw) * tip * Basis(P[0][0] if up_k >= 1 else up_from[0].slerp(P[0][0], ease_(up_k)))
	# not lower and not higher than the feet on the ground allow
	var hips0 := [skel.get_bone_global_rest(B.lThigh).origin - skel.get_bone_global_rest(B.pelvis_01).origin, skel.get_bone_global_rest(B.rThigh).origin - skel.get_bone_global_rest(B.pelvis_01).origin]; var rot := pb * skel.get_bone_global_rest(B.pelvis_01).basis.inverse(); var y := hip.y; var L := (L1 + L2) * 0.994
	if state != "roll":
		for i in 2:
			var f := feet[i]
			for turn in 24:
				var A := inv * _ankle(i).origin; var o: Vector3 = Vector3(hip.x, 0, hip.z) + rot * hips0[i]; var h := Vector2(A.x - o.x, A.z - o.z).length(); var top: float = A.y + sqrt(maxf(L * L - h * h, 0.04)) - o.y
				if f.air: y = lerpf(y, minf(y, top), ease_((f.u - 0.35) / 0.5) if f.u < 1 else 1.0); break      # and they go down in time for the foot that is about to land
				if top >= y - 0.035 or f.get("pitch", 0.0) > 0.90: y = minf(y, top); break
				f.pitch = f.get("pitch", 0.0) + 0.07      # the heel comes up before the hips go down
	if state != "roll": y = maxf(y, 0.72)
	hipy = minf(lerpf(hipy, y, 1 - exp(-28 * dt)), y); if state == "roll": hipy = lerpf(hipy, y, 1 - exp(-14 * dt))
	hip.y = hipy; skel.set_bone_pose_position(B.pelvis_01, _in_root(hip)); skel.set_bone_pose_rotation(B.pelvis_01, (skel.get_bone_global_pose(B.root).basis.inverse() * pb0(pb)).get_rotation_quaternion())
	if absf(hip_yaw) > 0.01: for n in ["abdomen", "abdomen2", "chest"]: turn_world(n, Basis(Vector3.UP, -hip_yaw / 3))
	var look := 0.0
	if is_instance_valid(foe) and state != "roll": look = clampf(wrapf(toward(to_foe()) - yaw, -PI, PI), -1.1, 1.1)
	elif ask.go.length() > 0.2: look = clampf(wrapf(toward(ask.go) - yaw, -PI, PI), -0.9, 0.9)
	head_yaw = lerpf(head_yaw, look, 1 - exp(-10 * dt)); turn_world("neck", Basis(Vector3.UP, head_yaw * 0.4)); turn_world("head", Basis(Vector3.UP, head_yaw * 0.5))
	if state == "roll": _tumble(hip)
	else:
		for i in 2: _foot(i, inv * _ankle(i), 1.0)
	_blade(dt); cape.step(dt)

func pb0(pb: Basis) -> Basis: return pb      # the clips give the hips' turn in the skeleton's room
func _in_root(p: Vector3) -> Vector3: return skel.get_bone_global_pose(B.root).affine_inverse() * p
func _foot(i: int, g: Transform3D, _w: float) -> void:
	var s: String = "lr"[i]; var kn := transform.basis.inverse() * ahead(feet[i].yaw); kn += Vector3(0.10 if i == 0 else -0.10, 0, 0); limb(s + "Thigh", s + "Shin", s + "Foot", g.origin, kn); set_world(s + "Foot", g.basis); var p: float = feet[i].get("pitch", 0.0)
	set_world(s + "Toe", (transform.basis.inverse() * Basis(Vector3.UP, feet[i].yaw) * Basis(Vector3.RIGHT, minf(p, 0.0) if not feet[i].air else p * 0.5)) * ball[s].toe)

func _tumble(hip: Vector3) -> void:      # the roll: he folds up, goes over once on the ground, and comes out on his feet
	var w := bump(t, 0.0, 0.17, 0.46, 0.70); var th := TAU * ease_((t - 0.05) / 0.56) * 0.5 + TAU * 0.5 * clampf((t - 0.05) / 0.56, 0, 1); var pel: int = B.pelvis_01; var spin := Basis(Vector3.RIGHT, th)
	if not act.has("feet") and t > 0.44:
		act.feet = true; for i in 2: feet[i].p = _home(i, act.to, act.yaw) + act.dir * (0.05 if i == 0 else -0.02); feet[i].yaw = act.yaw; feet[i].air = false; feet[i].lift = 0.0; feet[i].pitch = 0.0; feet[i].age = 1.0; feet[i].wait = 0.0; feet[i].own = false
	for q in [["abdomen", 0.45], ["abdomen2", 0.45], ["chest", 0.35], ["neck", 0.45], ["head", 0.25]]: turn_world(q[0], Basis(Vector3.RIGHT, q[1] * w))
	var pg := skel.get_bone_global_pose(pel); var ch := skel.get_bone_global_pose(B.chest).origin
	for i in 2:      # thighs to the belly, heels to the seat; the arms round the knees, the blade out to the side
		var s: String = "lr"[i]; var sg := 1.0 if i == 0 else -1.0; var tuck: Vector3 = hip + Vector3(sg * 0.12, -0.30, 0.20); limb(s + "Thigh", s + "Shin", s + "Foot", skel.get_bone_global_pose(B[s + "Foot"]).origin.lerp(tuck, 1.0), Vector3(sg * 0.15, 0.5, 1)); set_world(s + "Foot", Basis(Vector3.RIGHT, 0.7) * ball[s].basis)
		var hand := ch + Vector3(sg * (0.16 if i == 0 else 0.24), -0.22, 0.36); limb(s + "Shldr", s + "ForeArm", s + "Hand", skel.get_bone_global_pose(B[s + "Hand"]).origin.lerp(hand, w), Vector3(sg, -0.4, -0.2))
	if in_hand: var hb := skel.get_bone_global_pose(B.rHand).basis; var blade := (hb * held.basis).y.normalized(); set_world("rHand", Basis.IDENTITY.slerp(between(blade, Vector3(-0.93, 0.05, -0.36)), w) * hb)
	# over he goes, about the middle of the ball; it lies on the ground
	var c := hip + Vector3(0, 0.12, 0.10) * w; var nb := spin * pg.basis; var np := c + spin * (hip - c); skel.set_bone_pose_position(pel, _in_root(np)); skel.set_bone_pose_rotation(pel, (skel.get_bone_global_pose(B.root).basis.inverse() * nb).get_rotation_quaternion()); var low := 9.0
	for q in [["head", 0.11], ["neck", 0.07], ["chest", 0.13], ["abdomen2", 0.12], ["abdomen", 0.13], ["pelvis", 0.13], ["lShldr", 0.07], ["rShldr", 0.07], ["lForeArm", 0.05], ["rForeArm", 0.05], ["lHand", 0.05], ["rHand", 0.06], ["lShin", 0.07], ["rShin", 0.07], ["lFoot", 0.07], ["rFoot", 0.07], ["lToe", 0.03], ["rToe", 0.03]]: low = minf(low, skel.get_bone_global_pose(B[q[0]]).origin.y - q[1])
	np.y -= low * ease_(w * 1.6) if low > 0 else low; skel.set_bone_pose_position(pel, _in_root(np)); hipy = np.y if t < 0.6 else lerpf(hipy, np.y, 0.5)
	if t > 0.44 or t < 0.12:      # the feet leave the ground, and come to it again
		var inv := transform.affine_inverse(); var k := ease_(t / 0.12) if t < 0.12 else 1.0 - ease_((t - 0.46) / 0.13)
		for i in 2: var s: String = "lr"[i]; var g := inv * _ankle(i); var now := skel.get_bone_global_pose(B[s + "Foot"]); limb(s + "Thigh", s + "Shin", s + "Foot", g.origin.lerp(now.origin, k), Vector3(0.1 - 0.2 * i, 0.2, 1) if t > 0.44 else spin * Vector3(0, 0.3, 1)); set_world(s + "Foot", Basis(g.basis.get_rotation_quaternion().slerp(now.basis.get_rotation_quaternion(), k)))

func _blade(dt: float) -> void:      # the sword glides from its place into the hand and back
	if sword == null: return
	glide = minf(glide + dt / 0.09, 1.0); var a := skel.get_bone_global_pose(B.pelvis) * sword_rest; var h := skel.get_bone_global_pose(B.rHand) * held; sword.transform = (h.interpolate_with(a, glide) if not in_hand else a.interpolate_with(h, glide)).orthonormalized()
func tip() -> Vector3: return skel.global_transform * sword.transform * Vector3(0, 0.86, 0)

## The cloak: 15 rows of 14 points on threads, the top row on his shoulders.
class Cape:
	static func turned(a: Vector3, b: Vector3) -> Basis: a = a.normalized(); b = b.normalized(); var c := a.cross(b); var s := c.length(); return Basis.IDENTITY if s < 1e-6 else Basis(c / s, atan2(s, a.dot(b)))
	const R := 15; const N := 14
	static var K_S := float(OS.get_environment("K_S") if OS.has_environment("K_S") else "0.65"); static var K_Y := float(OS.get_environment("K_Y") if OS.has_environment("K_Y") else "0.7"); static var K_D := float(OS.get_environment("K_D") if OS.has_environment("K_D") else "0.955"); static var K_C := float(OS.get_environment("K_C") if OS.has_environment("K_C") else "0.2")
	var sk: Skeleton3D; var ids := PackedInt32Array(); var off: Array[Transform3D] = []; var p := PackedVector3Array(); var o := PackedVector3Array(); var chest := 0; var down := PackedFloat32Array(); var side := PackedFloat32Array(); var two := PackedFloat32Array(); var wide := PackedFloat32Array(); var ready_ := false; var caps := []; var wind := Vector3(0.35, 0, 0.2); var last := Vector3.INF; var yaw0 := 0.0; var clock := 0.0
	func about(s: Skeleton3D, B: Dictionary) -> void:
		sk = s; chest = B.chest; var g := s.get_bone_global_rest(chest).affine_inverse()
		for r in R: for c in N: var b: int = B["cape_%02d_%02d" % [r, c]]; ids.append(b); off.append(g * s.get_bone_global_rest(b))
		for i in R * N: var c := i % N; down.append(off[i].origin.distance_to(off[i - N].origin) if i >= N else 0.0); side.append(off[i].origin.distance_to(off[i - 1].origin) if c > 0 else 0.0); wide.append(off[i].origin.distance_to(off[i - 3].origin) if c > 2 else 0.0); two.append(off[i].origin.distance_to(off[i - 2 * N].origin) if i >= 2 * N else 0.0)
		p.resize(R * N); o.resize(R * N)
		for q in [["neck", "head", 0.125], ["chest", "neck", 0.180], ["abdomen2", "chest", 0.180], ["pelvis", "abdomen2", 0.185], ["lThigh", "lShin", 0.098], ["rThigh", "rShin", 0.098], ["lShin", "lFoot", 0.072], ["rShin", "rFoot", 0.072]]: caps.append([B[q[0]], B[q[1]], q[2]])
	func step(dt: float) -> void:
		var W := sk.global_transform; var G := W * sk.get_bone_global_pose(chest)
		if not ready_: ready_ = true; for i in R * N: p[i] = G * off[i].origin; o[i] = p[i]
		var cur := atan2(W.basis.z.x, W.basis.z.z); var C := []; for q in caps: C.append([W * sk.get_bone_global_pose(q[0]).origin, W * sk.get_bone_global_pose(q[1]).origin, q[2]])
		clock += dt; var h := dt * 0.5; var gust := wind * (0.7 + 0.5 * sin(clock * 1.3)) * 2.0
		if last != Vector3.INF:      # most of his own movement and turning goes to the cloak at once: only the rest throws it about
			var turn := Basis(Vector3.UP, wrapf(cur - yaw0, -PI, PI) * K_Y); var go := (G.origin - last) * K_S
			for i in range(2 * N, R * N): p[i] = last + turn * (p[i] - last) + go; o[i] = last + turn * (o[i] - last) + go
		last = G.origin; yaw0 = cur
		for sub in 2:
			for i in R * N:
				if i < 2 * N: var w: Vector3 = G * off[i].origin; o[i] = w; p[i] = p[i].lerp(w, 1.0 if sub else 0.5); continue
				var v := (p[i] - o[i]) * K_D; o[i] = p[i]; p[i] += v.limit_length(0.12) + (Vector3(0, -9.8, 0) + gust) * h * h
			for it in 4:
				for i in range(2 * N, R * N):
					var d := p[i] - p[i - N]; var l := maxf(d.length(), 1e-5); var e := d * (1.0 - down[i] / l)
					if i < 3 * N: p[i] -= e
					else: p[i] -= e * 0.55; p[i - N] += e * 0.45
					if i % N > 0: var d2 := p[i] - p[i - 1]; var l2 := d2.length(); if l2 > 1e-5: var e2 := d2 * (0.5 * (1.0 - side[i] / l2)); p[i] -= e2; p[i - 1] += e2
					if i % N > 2: var d4 := p[i] - p[i - 3]; var l4 := maxf(d4.length(), 1e-5); if l4 < wide[i] * 0.72: var e4 := d4 * (0.22 * (wide[i] * 0.72 / l4 - 1.0)); p[i] += e4; p[i - 3] -= e4
					var d3 := p[i] - p[i - 2 * N]; var l3 := d3.length(); if l3 < two[i] * 0.93 and l3 > 1e-5: p[i] += d3 * (0.35 * (two[i] * 0.93 / l3 - 1.0))
				if it & 1:
					for i in range(2 * N, R * N):
						var q := p[i]
						for c in C:
							var ab: Vector3 = c[1] - c[0]; var k := clampf((q - c[0]).dot(ab) / maxf(ab.length_squared(), 1e-6), 0, 1); var m: Vector3 = c[0] + ab * k; var d := q - m; var l := d.length(); if l < c[2] and l > 1e-5: q = m + d * (c[2] / l)
						q.y = maxf(minf(q.y, p[N + i % N].y - K_C * 0.07 * (i / N - 1)), 0.015); p[i] = q      # never over his shoulders
		var inv := G.affine_inverse()
		for i in R * N:
			var a := inv * p[i]; var up := i - N if i >= N else i; var dn := i + N if i + N < R * N else i; var d0 := off[dn].origin - off[up].origin; var d1 := inv * p[dn] - inv * p[up]; var rot := Quaternion(turned(d0, d1)) * off[i].basis.get_rotation_quaternion(); sk.set_bone_pose_position(ids[i], a); sk.set_bone_pose_rotation(ids[i], rot)
