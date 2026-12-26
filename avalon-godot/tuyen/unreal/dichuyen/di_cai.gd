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
const BLOWS := ["slash1", "slash2", "stab"]; const LUNGE := 1.05
## What he fights with. tip: how far the end is from the fist; reach: where he wants the foe when he strikes; guard: where the weapon is held against a blow
## (at: the middle of the main fist, from the breastbone; to: where the shaft looks; r, l: where along the shaft the two hands are; turn: -1 when the left thumb looks the other way)
const KITS := {
	"kiem": {"main": "kiem", "hand": "r", "tip": 0.715, "reach": 1.62, "guard": {"at": Vector3(-0.12, -0.05, 0.37), "to": Vector3(0.50, 0.86, 0.02), "r": 0.0, "l": -0.088, "turn": 1}},
	"dao": {"main": "dao_r", "second": "dao_l", "hand": "r", "tip": 0.40, "reach": 1.35, "guard": {"at": Vector3(-0.115, 0.06, 0.35), "to": Vector3(0.62, 0.78, 0.04), "at2": Vector3(0.115, 0.06, 0.39), "to2": Vector3(-0.62, 0.78, 0.04)}},
	"riu": {"main": "riu", "hand": "r", "both": [-0.26, 0.26], "tip": 0.36, "reach": 1.55, "guard": {"at": Vector3(-0.19, 0.06, 0.36), "to": Vector3(0.93, 0.36, 0.0), "r": -0.20, "l": 0.16, "turn": -1}},
	"thuong": {"main": "thuong", "hand": "r", "both": [-0.42, 0.30], "tip": 0.55, "reach": 1.85, "guard": {"at": Vector3(-0.23, 0.05, 0.36), "to": Vector3(0.94, 0.34, 0.0), "r": -0.20, "l": 0.24, "turn": -1}},
	"gay": {"main": "gay", "hand": "r", "both": [-0.90, 0.50], "tip": 0.29, "reach": 1.65, "always": true, "guard": {"at": Vector3(-0.22, 0.12, 0.36), "to": Vector3(-0.72, 0.69, 0.0), "r": 0.0, "l": -0.42, "turn": 1}},
	"cung": {"main": "cung", "hand": "l", "tip": 0.58, "reach": 7.0, "far": true, "guard": {"at": Vector3(0.05, 0.02, 0.40), "to": Vector3(-0.42, 0.90, 0.0), "l": 0.0}}}

var ask := {"go": Vector3.ZERO, "walk": false, "sprint": false, "roll": false, "side": false, "hit": false, "draw": false, "stow": false, "block": false}
var foe: Node3D                  # whom he has in his eye
var at := Vector3.ZERO; var yaw := 0.0; var vel := Vector3.ZERO; var state := "free"; var t := 0.0; var armed := 0.0; var safe := false; var combo := 0
signal strikes(blow: String)
var skel: Skeleton3D; var B := {}; var clips := {}; var bones: PackedInt32Array; var rest_foot := {}; var L1 := 0.0; var L2 := 0.0; var ball := {}; var held: Transform3D; var sword: Node3D; var sword_rest: Transform3D; var strike := {}
var early := {"roll": -9.0, "side": -9.0, "hit": -9.0}; var clock := 0.0
var feet: Array[Dictionary] = []; var phase := 0.0; var going := false; var rate := 1.0; var duty := 0.64; var act := {}; var hipy := 0.0; var hip_yaw := 0.0; var lean := Vector3.ZERO; var last_vel := Vector3.ZERO; var guard := 0.0; var up_from: Array = []; var up_k := 1.0; var drawn_t := -1.0; var stow_t := -1.0; var in_hand := false; var head_yaw := 0.0; var sword_now: Transform3D; var glide := 1.0; var steps: Array = []; var moving := 0.0; var idle_t := 0.0
var cape: Cape; var skirt: Skirt

func setup(sk: Skeleton3D, mau: Dictionary, parts: Dictionary) -> void:
	skel = sk; add_child(skel)
	for i in skel.get_bone_count(): B[skel.get_bone_name(i)] = i
	var g := skel.get_bone_global_rest(B.abdomen_012); skel.set_bone_parent(B.abdomen_012, B.pelvis_01); var pr := skel.get_bone_global_rest(B.pelvis_01)      # the trunk goes with the hips
	skel.set_bone_rest(B.abdomen_012, pr.affine_inverse() * g); skel.reset_bone_poses()
	for n in mau.bones: bones.append(B[n])
	for k in mau.clips:
		var c: Dictionary = mau.clips[k]; var n: int = c.n; var hips := PackedVector3Array(); var rot: Array[Quaternion] = []
		for i in n: hips.append(Vector3(c.hip[i * 3], c.hip[i * 3 + 1], c.hip[i * 3 + 2]))
		for i in n * bones.size(): rot.append(Quaternion(c.rot[i * 4], c.rot[i * 4 + 1], c.rot[i * 4 + 2], c.rot[i * 4 + 3]).normalized())
		var ff: Array = c.feet.map(func(f): return [Vector3(f[0][0], 0, f[0][1]), Vector3(f[1][0], 0, f[1][1])]); var top := 0
		for i in n: if ff[i][0].z > ff[top][0].z: top = i
		clips[k] = {"n": n, "hip": hips, "rot": rot, "feet": ff, "lead": float(top) / (n - 1)}
	strike = mau.strike; kit = mau.get("kit", "kiem"); K = KITS[kit]; nock = mau.get("nock", {}); take_t = mau.take; draw_t = mau.draws; var fist := func(h: Dictionary) -> Transform3D: return Transform3D(Basis(Quaternion(h.quat[0], h.quat[1], h.quat[2], h.quat[3])), Vector3(h.at[0], h.at[1], h.at[2]))
	hold_in = {"r": fist.call(mau.held)}; var h: Dictionary = mau.held; hold_in["l"] = fist.call(mau.held_l) if mau.get("held_l") else fist.call({"quat": [h.quat[0], -h.quat[1], -h.quat[2], h.quat[3]], "at": [-h.at[0], h.at[1], h.at[2]]}); held = hold_in[K.hand]
	var G := func(n): return skel.get_bone_global_rest(B[n])
	L1 = G.call("lThigh").origin.distance_to(G.call("lShin").origin); L2 = G.call("lShin").origin.distance_to(G.call("lFoot").origin)
	for s in "lr":
		var a: Transform3D = G.call(s + "Foot"); var b: Vector3 = G.call(s + "Toe").origin; var str_ := Basis(Vector3.UP, -0.19 if s == "l" else 0.16)      # as he was made his boots look 17 degrees outwards: 7 are enough
		ball[s] = {"up": Vector3(0, a.origin.y - 0.0, 0), "back": str_ * (a.origin - Vector3(b.x, 0, b.z)), "basis": str_ * a.basis, "toe": str_ * G.call(s + "Toe").basis, "h": b.y}
	for n in parts: _hang(n, parts[n], mau.rest.get(n, {}))
	if kit != "kiem": both_hands = true      # the shield goes with the sword only, else it hangs on his back
	if K.has("always"): in_hand = true; armed = 1.0
	hipy = clips.idle_tay.hip[0].y; for i in 2: var f := _home(i, at, yaw); feet.append({"p": f, "yaw": yaw, "air": false, "u": 0.0, "p0": f, "y0": yaw, "to": f, "ty": yaw, "T": 0.3, "own": false, "h": 0.08, "wait": 0.0, "pitch0": 0.0, "age": 0.0})
	cape = Cape.new(); cape.about(skel, B); cape.hands = [[B.lHand, _finger("l")], [B.rHand, _finger("r")]]

func _hang(n: String, thing: Node3D, r: Dictionary) -> void:      # Blender (x left, y back, z up) -> here (x left, y up, z ahead)
	if r.is_empty(): skel.add_child(thing); if n == K.main: sword = thing; rest_bone = B.chest
	if r.is_empty(): return
	var m := Basis(Vector3(r.turn[0][0], r.turn[1][0], r.turn[2][0]), Vector3(r.turn[0][1], r.turn[1][1], r.turn[2][1]), Vector3(r.turn[0][2], r.turn[1][2], r.turn[2][2])); var c := Basis(Vector3(1, 0, 0), Vector3(0, 0, -1), Vector3(0, 1, 0))
	var w := Transform3D(c * m * c.inverse(), Vector3(r.at[0], r.at[2], -r.at[1])); var loc: Transform3D = skel.get_bone_global_rest(B[r.bone]).affine_inverse() * w
	if n == K.main: sword = thing; sword_rest = loc; rest_bone = B[r.bone]; skel.add_child(thing); sword_now = loc; return
	if n == K.get("second", ""): sword2 = thing; sword2_rest = loc; skel.add_child(thing); return
	if n in ["bao_dao_l", "bao_dao_r"]: tubes[0 if n.ends_with("l") else 1] = [B[r.bone], loc * Vector3(0, 0, 0), loc * Vector3(0, 0.43, 0), 0.0]
	if n == "ong_ten": tubes[1] = [B[r.bone], loc * Vector3(0, 0.12, 0), loc * Vector3(0, 0.80, 0), 0.030]
	if n == "bao_kiem": case_ = thing; case_rest = loc; skel.add_child(thing); thing.transform = loc; return
	var ba := BoneAttachment3D.new(); skel.add_child(ba); ba.bone_name = r.bone; ba.add_child(thing); thing.transform = loc

var kit := "kiem"; var K := {}; var nock := {}; var take_t := 0.30; var draw_t := 0.77; var hold_in := {}; var rest_bone := 0; var sword2: Node3D; var sword2_rest: Transform3D; var sword2_now: Transform3D; var tubes := [[], []]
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
	if (ask.draw or ((ask.hit or ask.block) and not in_hand)) and drawn_t < 0 and not in_hand: drawn_t = 0.0
	if ask.stow and in_hand and not K.has("always") and stow_t < 0 and state == "free": stow_t = 0.0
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
		"parry":      # the blow fell on his guard: it drives him back half a step, the guard stays up
			vel = vel.move_toward(Vector3.ZERO, 7 * dt); at += vel * dt; if is_instance_valid(foe): yaw = turn_(yaw, toward(to_foe()), TURN * 0.5 * dt)
			if t > 0.34: begin("free")
		"hurt":
			vel = vel.move_toward(Vector3.ZERO, 12 * dt); at += vel * dt
			if t > 0.45: begin("free")
	if state == "free" and t > 0.5: combo = 0
	block_k = move_toward(block_k, 1.0 if ask.block and in_hand and drawn_t < 0 and stow_t < 0 and state in ["free", "parry"] else 0.0, dt / 0.18); jolt = maxf(jolt - dt / 0.34, 0.0)
	_legs(dt); _pose(dt)

func _free(dt: float) -> void:
	var go: Vector3 = ask.go; var much := minf(go.length(), 1.0) * (1.0 - 0.45 * block_k)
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

var block_k := 0.0; var jolt := 0.0
func guards(from: Vector3) -> bool: var d := from - at; return block_k > 0.6 and absf(wrapf(toward(d) - yaw, -PI, PI)) < 1.15      # only what comes from ahead
func parry(from: Vector3, heavy := false) -> void:
	_snap(); begin("parry"); jolt = 1.0; var d := at - from; d.y = 0; d = d.normalized(); vel = d * (2.3 if heavy else 1.5); going = false; var end := at + d * (0.34 if heavy else 0.15); var i := 0 if (feet[0].p - feet[1].p).dot(d) > 0 else 1
	if feet[1 - i].air: i = 1 - i
	_lift(i, _home(i, end, yaw) + d * 0.08, yaw, 0.17, 0.0, 0.05); if heavy: _lift(1 - i, _home(1 - i, end, yaw), yaw, 0.18, 0.17, 0.05)
func hurt(from: Vector3) -> void:
	_snap(); begin("hurt"); var d := at - from; d.y = 0; vel = d.normalized() * 2.6; going = false; var end := at + d.normalized() * 0.28; var i := 0 if (feet[0].p - feet[1].p).dot(d) > 0 else 1
	if feet[1 - i].air: i = 1 - i
	_lift(i, _home(i, end, yaw) + d.normalized() * 0.12, yaw, 0.18); _lift(1 - i, _home(1 - i, end, yaw), yaw, 0.2, 0.18)

func _dodge(dt: float) -> void:
	var k: Dictionary = ROLL if state == "roll" else SIDE; safe = t > k.safe[0] and t < k.safe[1]; var x: float = clampf(t / act.long, 0, 1); var gone: float = act.far * lerpf(ease_(x), 1.0 - pow(1.0 - x, 1.9), 0.55) if state == "side" else act.far * (0.5 * x + 0.5 * ease_(x * 1.1)); var d: float = gone - act.gone; act.gone = gone; vel = act.dir * d / dt; at += act.dir * d
	if state == "roll": yaw = turn_(yaw, act.yaw, 16 * dt)
	elif is_instance_valid(foe): yaw = turn_(yaw, toward(to_foe()), TURN * 0.6 * dt)
	if t >= act.long: vel = act.dir * minf(vel.length(), JOG * 0.6) if ask.go.length() > 0.2 else Vector3.ZERO; _snap(); begin("free")

func _blow(b: String) -> void:
	_snap(); var st: float = strike[b]; var long: float = (clips[b].n - 1) / 30.0; var far := 0.35; var dir: Vector3 = ask.go.normalized() if ask.go.length() > 0.2 else ahead(yaw)
	if is_instance_valid(foe): var d := to_foe().length(); far = clampf(d - K.reach + 0.25, 0.0, 0.0 if K.has("far") else LUNGE) if d < K.reach + LUNGE + 0.6 else 0.5; dir = to_foe().normalized()
	begin("blow", {"name": b, "strike": st, "long": long, "far": far, "dir": dir, "gone": 0.0, "done": false})
	var y := toward(dir); var end: Vector3 = at + dir * far; var f: Array = clips[b].feet[mini(roundi(st * 30), clips[b].n - 1)]; var want := [end + Basis(Vector3.UP, y) * f[0], end + Basis(Vector3.UP, y) * f[1]]; var need := [feet[0].p.distance_to(want[0]), feet[1].p.distance_to(want[1])]; var first := 0 if need[0] > need[1] else 1
	if feet[1 - first].air: first = 1 - first
	going = false; _lift(first, want[first], y + (0.12 if first == 0 else -0.25), st - 0.03, 0.0, 0.09); act.second = [1 - first, want[1 - first], y + (0.12 if first == 1 else -0.35)]

func _blow_go(dt: float) -> void:
	if is_instance_valid(foe) and t < act.strike - 0.08: yaw = turn_(yaw, toward(to_foe()), TURN * dt)      # he turns only before it falls
	var gone: float = act.far * ease_(t / act.strike); at += act.dir * (gone - act.gone); vel = act.dir * (gone - act.gone) / dt; act.gone = gone
	if not act.done and t >= act.strike: act.done = true; strikes.emit(act.name); var q: Array = act.second; if not feet[q[0]].air and feet[q[0]].p.distance_to(q[1]) > 0.10: _lift(q[0], q[1], q[2], 0.24, 0.0, 0.07)
	if t >= act.long: _snap(); begin("free")

# ---- the feet -----------------------------------------------------------------------------------------------------------------
func _lift(i: int, to: Vector3, y: float, T: float, wait := 0.0, h := 0.09) -> void: var f := feet[i]; f.to = to; f.ty = y; f.T = maxf(T, 0.12); f.wait = wait; f.h = h; f.own = true; f.air = f.air and wait <= 0; if wait <= 0: _off(f)
func _off(f: Dictionary) -> void: f.air = true; f.u = 0.0; f.p0 = f.p; f.y0 = f.yaw; f.pitch0 = f.get("pitch", 0.0); f.lift0 = f.get("lift", 0.0)
func _dodge_feet() -> void:
	going = false; var y: float = act.yaw
	if state == "roll": return
	var lead := 0 if act.dir.dot(feet[0].p - feet[1].p) > 0 else 1; if feet[1 - lead].air: lead = 1 - lead
	_lift(lead, _home(lead, act.to, y) + act.dir * 0.05, y, 0.34, 0.0, 0.07); _lift(1 - lead, _home(1 - lead, act.to, y), y, 0.31, 0.04, 0.10)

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
		rate = lerpf(rate, (1.35 + 0.38 * sp) * 0.5, 1 - exp(-20 * dt)); duty = lerpf(duty, lerpf(lerpf(0.64, 0.37, ease_((sp - 1.9) / 2.4)), 0.33, ease_((sp - 4.0) / 1.6)), 1 - exp(-10 * dt)); phase = fposmod(phase + rate * dt, 1.0)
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
				var left := (1 - ph) / rate if f.u < 1 else 0.0; var side := Basis(Vector3.UP, hy) * Vector3(0.085 if i == 0 else -0.085, 0, 0); var go := ahead(hy); f.h = lerpf(0.07, 0.17, ease_((sp - 1.5) / 3.0)); _swing(i, f, at + vel * (left + duty / rate * lerpf(0.5, 0.36, ease_((sp - 1.8) / 2.5))) + side + go * 0.02, hy)
		elif not f.air and f.wait <= 0 and state == "free" and not feet[1 - i].air:      # standing: a foot that lies wrong is set right
			var h := _home(i, at, yaw); if f.age > 0.12 and (f.p.distance_to(h) > 0.09 or absf(wrapf(f.yaw - yaw, -PI, PI)) > 0.5): _lift(i, h, yaw, 0.26, 0.0, 0.05)
	for i in 2:      # nobody leaves a foot behind
		var f := feet[i]; if state == "roll" or f.air or f.p.distance_to(at + Basis(Vector3.UP, hy) * Vector3(0.09 if i == 0 else -0.09, 0, 0)) < (0.74 if state == "free" else 0.66) or (state == "free" and feet[1 - i].air and feet[1 - i].u < 0.55 and f.p.distance_to(at) < 0.77): continue
		if going:
			_off(f); f.ph0 = minf(fposmod(phase + 0.5 * i, 1.0), 0.6)
			if fposmod(phase + 0.5 * i, 1.0) < 0.12: _lift(i, _home(i, at + vel * 0.2, yaw), yaw, 0.2)
		elif state == "blow" and i == act.second[0]: _lift(i, act.second[1], act.second[2], maxf(0.2, act.strike - t + 0.06), 0.0, 0.07)
		else: _lift(i, _home(i, at + vel * 0.1, yaw), yaw, 0.2)
	for i in 2:
		if not feet[i].air: _stand(feet[i], sp)
		if state != "roll": var sg := 1.0 if i == 0 else -1.0; var off := wrapf(feet[i].yaw - hy, -PI, PI) * sg; feet[i].yaw += (clampf(off, -0.45, 0.80) - off) * sg      # when he turns further than the hip allows, the foot turns on its ball

func _swing(i: int, f: Dictionary, to: Vector3, ty: float) -> void:
	var u := clampf(f.u, 0, 1); var e := ease_(u); f.p = f.p0.lerp(to, e); f.yaw = f.y0 + wrapf(ty - f.y0, -PI, PI) * e; var fwd: float = clampf((to - f.p0).dot(ahead(f.yaw)) * 2.5, -1, 1); var run := ease_((vel.length() - 2.0) / 2.5) if going else 0.0
	f.lift = f.h * pow(sin(PI * minf(u * 1.02, 1)), 0.9) * (1 + 0.9 * run * bump(u, 0.0, 0.3, 0.35, 0.8)) + f.get("lift0", 0.0) * (1 - ease_(u * 3)); var land := lerpf(-0.24, -0.08, run) if fwd > 0 else 0.30; f.pitch = lerpf(f.pitch0, land * absf(fwd), ease_(u * 1.15 - 0.1)) + 0.45 * run * bump(u, 0, 0.25, 0.3, 0.7)
	if f.u >= 1: f.air = false; f.own = false; f.p = to; f.yaw = ty; f.lift = 0.0; f.age = 0.0; f.land = true; f.pl = f.pitch; steps.append([clock, i, f.p])
func _stand(f: Dictionary, sp: float) -> void:
	f.lift = 0.0; var land: float = f.get("pl", 0.0) * (1 - ease_(f.age / 0.09)); var off := 0.0
	if going and f.has("ph"): var x := clampf(f.ph / duty, 0, 1); var fwd := vel.normalized().dot(ahead(f.yaw)); off = ease_((x - 0.55) / 0.45) * lerpf(0.42, 0.75, ease_((sp - 1.5) / 3)) * maxf(fwd, 0)
	f.pitch = land + off

# ---- the body -----------------------------------------------------------------------------------------------------------------
var raw := {}
func _snap() -> void:      # what the next motion starts from. The arms: as the motion had them, before they gave way to his clothes (that is done anew every time)
	up_from = []; up_k = 0.0; for b in bones: up_from.append(raw[b] if raw.has(b) and state != "roll" else skel.get_bone_pose_rotation(b))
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

var legrest := {}
func leg(s: String, to: Vector3, hint: Vector3) -> void:      # a leg is a hinge: thigh and shin turn together with the knee, so nothing is wrung at the ankle
	limb(s + "Thigh", s + "Shin", s + "Foot", to, hint); var A := skel.get_bone_global_pose(B[s + "Thigh"]).origin; var K := skel.get_bone_global_pose(B[s + "Shin"]).origin; var F := skel.get_bone_global_pose(B[s + "Foot"]).origin
	if legrest.is_empty():
		for q in "lr":
			var a := skel.get_bone_global_rest(B[q + "Thigh"]); var k := skel.get_bone_global_rest(B[q + "Shin"]); var o := skel.get_bone_global_rest(B[q + "Foot"]); var h := Vector3(0.14 if q == "l" else -0.14, 0, 1)
			var x0 := h.cross(o.origin - a.origin).normalized(); legrest[q] = [hinge(k.origin - a.origin, x0).inverse() * a.basis, hinge(o.origin - k.origin, x0).inverse() * k.basis]
	var x := hint.cross(F - A).normalized(); set_world(s + "Thigh", hinge(K - A, x) * legrest[s][0]); set_world(s + "Shin", hinge(F - K, x) * legrest[s][1])
static func hinge(d: Vector3, x: Vector3) -> Basis: var y := -d.normalized(); x = (x - y * x.dot(y)).normalized(); return Basis(x, y, x.cross(y))

func _ankle(i: int, lift := 0.0) -> Transform3D:      # where the ankle is when the ball of the foot stands at p, the foot turned and tipped
	var s: String = "lr"[i]; var f := feet[i]; var r: Basis = Basis(Vector3.UP, f.yaw) * Basis(Vector3.RIGHT, f.get("pitch", 0.0)); var o: Vector3 = r * ball[s].back; var heel := (r * Vector3(0, 0, -0.17)).y; return Transform3D(r * ball[s].basis, f.p + o + Vector3.UP * (f.get("lift", 0.0) + maxf(0, -heel) + lift))

func _pose(dt: float) -> void:
	transform = Transform3D(Basis(Vector3.UP, yaw), at); idle_t += dt; var sp := vel.length(); var inv := transform.affine_inverse()
	if drawn_t >= 0: drawn_t += dt; if not in_hand and drawn_t >= take_t: in_hand = true; glide = 0.0
	if drawn_t > draw_t: drawn_t = -1.0; _snap()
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
	down += 0.045 * ease_(block_k) + 0.03 * bump(1 - jolt, 0, 0.12, 0.2, 1.0) * float(jolt > 0)
	if drawn_t >= 0:      # drawing goes on over walking: the trunk and arms only
		var R := sample("rut", drawn_t * 30); var w := bump(drawn_t, 0, 0.08, draw_t - 0.24, draw_t); var hipq: Quaternion = P[0][0]; P = mix(P, R, w); P[0][0] = hipq
	if stow_t >= 0: var R := sample("rut", (draw_t - stow_t) * 30); var w := bump(stow_t, 0, 0.1, 0.68, 0.8); var hipq: Quaternion = P[0][0]; P = mix(P, R, w); P[0][0] = hipq
	up_k = minf(up_k + dt / 0.13, 1.0)
	for i in bones.size(): skel.set_bone_pose_rotation(bones[i], up_from[i].slerp(P[0][i], ease_(up_k)) if up_k < 1 else P[0][i])
	for n in ["Shldr", "ForeArm", "Hand"]: for s in "lr": raw[B[s + n]] = skel.get_bone_pose_rotation(B[s + n])
	# he leans into his speeding up and slowing down, and into a turn
	var acc := (vel - last_vel) / dt; last_vel = vel; if state != "free": acc = Vector3.ZERO
	var goal := acc.limit_length(14) * 0.012 + vel * 0.012; if state == "side": goal = act.dir * 0.30 * bump(t, 0, 0.1, 0.2, 0.42)
	lean = lean.lerp(goal, 1 - exp(-8 * dt)); var ll := inv.basis * lean; var tip := Basis(Vector3(ll.z, 0, -ll.x).normalized(), ll.length()) if ll.length() > 1e-4 else Basis.IDENTITY
	var bob := 0.0; var sway := 0.0
	if moving > 0: var q := cos(TAU * 2 * (phase - duty * 0.5)); bob = moving * lerpf(0.012 * q, -0.030 * q, run); sway = moving * lerpf(0.022, 0.012, run) * cos(TAU * (phase - duty * 0.5))
	var hip: Vector3 = P[1]; hip.y += bob - down - 0.03 * guard - 0.025 * run * moving; if state == "blow": hip.z = clampf(hip.z, -0.05, 0.22)
	else: hip.z *= 0.3
	hip.x = hip.x * (1 - moving) + sway; var pb := Basis(Vector3.UP, hip_yaw) * tip * Basis(P[0][0] if up_k >= 1 else up_from[0].slerp(P[0][0], ease_(up_k)))
	var up_ := pb * skel.get_bone_global_rest(B.pelvis_01).basis.inverse() * Vector3.UP; var bow := maxf(atan2(up_.z, up_.y) - 0.10, 0.0) * 0.8 if state != "roll" else 0.0; pb = Basis(Vector3.RIGHT, -bow) * pb      # he leans from the waist, not with the whole pelvis: the thigh then has room to come up
	# not lower and not higher than the feet on the ground allow
	var hips0 := [skel.get_bone_global_rest(B.lThigh).origin - skel.get_bone_global_rest(B.pelvis_01).origin, skel.get_bone_global_rest(B.rThigh).origin - skel.get_bone_global_rest(B.pelvis_01).origin]; var rot := pb * skel.get_bone_global_rest(B.pelvis_01).basis.inverse(); var y := hip.y; var L := (L1 + L2) * 0.994
	if state != "roll":
		for i in 2:
			var f := feet[i]
			for turn in 24:
				var A := inv * _ankle(i).origin; var o: Vector3 = Vector3(hip.x, 0, hip.z) + rot * hips0[i]; var h := Vector2(A.x - o.x, A.z - o.z).length(); var top: float = A.y + sqrt(maxf(L * L - h * h, 0.04)) - o.y
				if f.air: y = lerpf(y, minf(y, top), ease_((f.u - 0.35) / 0.5) if f.u < 1 else 1.0); break      # and they go down in time for the foot that is about to land
				if top >= y - 0.035 or f.get("pitch", 0.0) > 0.85 or (inv.basis * ahead(f.yaw)).dot(Vector3(A.x - o.x, 0, A.z - o.z)) > -0.02: y = minf(y, top); break
				f.pitch = f.get("pitch", 0.0) + 0.07      # the heel comes up before the hips go down
	if state != "roll": y = maxf(y, 0.72)
	hipy = minf(lerpf(hipy, y, 1 - exp(-28 * dt)), y); if state == "roll": hipy = lerpf(hipy, y, 1 - exp(-14 * dt))
	hip.y = hipy; skel.set_bone_pose_position(B.pelvis_01, _in_root(hip)); skel.set_bone_pose_rotation(B.pelvis_01, (skel.get_bone_global_pose(B.root).basis.inverse() * pb0(pb)).get_rotation_quaternion())
	if bow > 0.0: turn_world("abdomen", Basis(Vector3.RIGHT, bow))
	if absf(hip_yaw) > 0.01: for n in ["abdomen", "abdomen2", "chest"]: turn_world(n, Basis(Vector3.UP, -hip_yaw / 3))
	var look := 0.0
	if is_instance_valid(foe) and state != "roll": look = clampf(wrapf(toward(to_foe()) - yaw, -PI, PI), -1.1, 1.1)
	elif ask.go.length() > 0.2: look = clampf(wrapf(toward(ask.go) - yaw, -PI, PI), -0.9, 0.9)
	head_yaw = lerpf(head_yaw, look, 1 - exp(-10 * dt)); turn_world("neck", Basis(Vector3.UP, head_yaw * 0.4)); turn_world("head", Basis(Vector3.UP, head_yaw * 0.5))
	if state == "roll": _tumble(hip)
	else:
		for i in 2: _foot(i, inv * _ankle(i), dt)
	hung_ = _case(dt); _arms_out(dt); _clear_of_him(dt); _both(dt); _guard_up(dt); _elbows(dt); _blade(dt); _shield(dt)
	if skirt: skirt.bar = cape.sheath; skirt.step(dt)
	cape.skirt = skirt
	cape.step(dt)

## Mixamo's motion as it is, legs and all: only the cloth and the sword are ours
var mx := {}; var mx_bones: PackedInt32Array
func learn(d: Dictionary) -> void:
	for n in d.bones: mx_bones.append(B[n])
	for k in d.clips:
		var c: Dictionary = d.clips[k]; var hips := PackedVector3Array(); var rot: Array[Quaternion] = []
		for i in int(c.n): hips.append(Vector3(c.hip[i * 3], c.hip[i * 3 + 1], c.hip[i * 3 + 2]))
		for i in int(c.n) * mx_bones.size(): rot.append(Quaternion(c.rot[i * 4], c.rot[i * 4 + 1], c.rot[i * 4 + 2], c.rot[i * 4 + 3]).normalized())
		mx[k] = {"n": int(c.n), "hip": hips, "rot": rot, "speed": Vector3(c.speed[0], 0, c.speed[1]), "feet": c.feet}
var mx_raw := []; var mx_was := ""; var mx_from := []; var mx_k := 1.0
func act_out(c: String, x: float, dt: float, loop: bool, hold: bool) -> void:
	if c != mx_was:
		if mx_was != "": mx_from = [skel.global_transform * skel.get_bone_global_pose(B.pelvis_01).origin]; mx_from.append_array(mx_raw); mx_k = 0.0
		mx_was = c
	mx_k = minf(mx_k + dt / 0.22, 1.0); var e := ease_(mx_k)
	var k: Dictionary = mx[c]; var n: int = k.n; x = fposmod(x, n - 1) if loop else clampf(x, 0, n - 1.001); var a := int(x); var f := x - a; var m := mx_bones.size(); transform = Transform3D(Basis(Vector3.UP, yaw), at)
	if mx_raw.size() != m: mx_raw.resize(m)      # the pose as given, before arms and elbows were put right: the next motion starts from this
	for i in m: 
		var q: Quaternion = k.rot[a * m + i].slerp(k.rot[(a + 1) * m + i], f); q = mx_from[i + 1].slerp(q, e) if e < 1 else q; mx_raw[i] = q; skel.set_bone_pose_rotation(mx_bones[i], q)
	var hp: Vector3 = k.hip[a].lerp(k.hip[a + 1], f); if e < 1: hp.y = lerpf(mx_from[0].y, hp.y, e)
	skel.set_bone_pose_position(B.pelvis_01, _in_root(hp)); _above(hp, dt); hung_ = _case(dt); _arms_out(dt); _elbows(dt); in_hand = hold; both_hands = c.begins_with("Great Sword"); _blade(dt); _shield(dt)
	if skirt: skirt.bar = cape.sheath; skirt.step(dt)
	cape.skirt = skirt; cape.step(dt)

## The shield has a bone of its own ("khien", vay.py): on his forearm, or on his back over the cloak while both hands hold a weapon
var shield := -1; var back_rest: Transform3D; var both_hands := false; var back_k := 0.0; var plate := []
func shield_up(d: Dictionary) -> void:
	shield = skel.find_bone("khien"); if shield < 0: return
	var m: Array = d.back; back_rest = skel.get_bone_global_rest(B.chest).affine_inverse() * Transform3D(Basis(Vector3(m[0][0], m[1][0], m[2][0]), Vector3(m[0][1], m[1][1], m[2][1]), Vector3(m[0][2], m[1][2], m[2][2])), Vector3(m[0][3], m[1][3], m[2][3])); plate = [Vector3(d.mid[0], d.mid[1], d.mid[2]), d.wide, d.high]
func _shield(dt: float) -> void:
	if shield < 0: return
	if kit in ["riu", "thuong", "cung"]: skel.set_bone_pose_scale(shield, Vector3.ONE * 0.0001); return      # his back already carries the weapon: no shield with these
	back_k = move_toward(back_k, 1.0 if both_hands else 0.0, dt / 0.35); if clock_s == 0.0 and both_hands: back_k = 1.0
	clock_s += dt; var fa := skel.get_bone_global_pose(B.lForeArm); var arm := Transform3D(fore0[0], fa.origin) if fore0[0] != Basis.IDENTITY else fa; var on := skel.get_bone_global_pose(B.chest) * back_rest; var e := ease_(back_k); cape.plate = []
	if shield_k > 0 and block_k > 0: var gg := arm.orthonormalized().interpolate_with(shield_at.orthonormalized(), shield_k); var ll := fa.orthonormalized().affine_inverse() * gg; skel.set_bone_pose_position(shield, ll.origin); skel.set_bone_pose_rotation(shield, ll.basis.get_rotation_quaternion()); return
	if rim_s.is_empty(): var back := (skel.get_bone_global_rest(B.chest) * back_rest).affine_inverse(); for x in [-1.0, -0.7, 0.0, 0.7, 1.0]: for y in [-1.0, -0.7, 0.0, 0.7, 1.0]: if absf(x) + absf(y) >= 1.0 and absf(x * y) < 0.6: rim_s.append(back * (plate[0] + Vector3(x * plate[1], y * plate[2], 0) / 0.92)); rim_s.append(back * (plate[0] + Vector3(x * plate[1], y * plate[2], -0.05) / 0.92))
	if e <= 0:      # when he rolls, its rim turns up from the ground
		var g0 := arm.orthonormalized(); var piv := fa.origin.lerp(skel.get_bone_global_pose(B.lHand).origin, 0.5); var R := Basis.IDENTITY
		for n in 6:
			var low := 0.015; var at_ := Vector3.ZERO; for q in rim_s: var w: Vector3 = piv + R * (g0 * q - piv); if w.y < low: low = w.y; at_ = w - piv
			if at_ == Vector3.ZERO: break
			var ax := at_.cross(Vector3.UP); if ax.length() < 1e-3: break
			R = Basis(ax.normalized(), clampf((0.018 - low) / ax.length(), 0, 0.4)) * R
		rim_q = rim_q.slerp(R.get_rotation_quaternion(), 1 - exp(-40 * dt))
		if rim_q.get_angle() > 0.002:
			var g1 := Transform3D(Basis(rim_q) * g0.basis, piv + Basis(rim_q) * (g0.origin - piv)); var deep := 0.0
			for q in rim_s: deep = maxf(deep, 0.012 - (g1 * (q as Vector3)).y)
			g1.origin.y += minf(deep, 0.12); var l1 := fa.orthonormalized().affine_inverse() * g1; skel.set_bone_pose_position(shield, l1.origin); skel.set_bone_pose_rotation(shield, l1.basis.get_rotation_quaternion()); return
	if e <= 0: skel.set_bone_pose_position(shield, Vector3.ZERO); skel.set_bone_pose_rotation(shield, (fa.basis.orthonormalized().inverse() * arm.basis.orthonormalized()).get_rotation_quaternion()); return
	var g := arm.orthonormalized().interpolate_with(on.orthonormalized(), e); g.origin += (skel.get_bone_global_pose(B.chest).basis * skel.get_bone_global_rest(B.chest).basis.inverse() * Vector3(0.34, 0.20, -0.10)) * sin(e * PI)      # round the left shoulder, not through it
	var l := fa.orthonormalized().affine_inverse() * g; skel.set_bone_pose_position(shield, l.origin); skel.set_bone_pose_rotation(shield, l.basis.get_rotation_quaternion())
	if e > 0.8: var c := skel.get_bone_global_pose(B.chest); var up := (c.basis * skel.get_bone_global_rest(B.chest).basis.inverse()).orthonormalized(); cape.plate = [c * (skel.get_bone_global_rest(B.chest).affine_inverse() * plate[0]), up * Vector3.BACK * -1.0, up * Vector3.UP, plate[1], plate[2]]
var clock_s := 0.0; var rim_s := []; var rim_q := Quaternion.IDENTITY

var hull := []; var raised := 0.0; var arm_out := [Vector3.ZERO, Vector3.ZERO]
func _above(hp: Vector3, dt: float) -> void:      # neither his back nor his head nor his knees in the ground
	if skirt == null or not skirt.data.has("hull"): return
	if hull.is_empty():
		for n in skirt.data.hull:
			var inv := skel.get_bone_global_rest(B[n]).affine_inverse(); var L := PackedVector3Array()
			for q in skirt.data.hull[n]: L.append(inv * Vector3(q[0], q[1], q[2]))
			hull.append([B[n], L])
	var low := 0.0
	for h in hull:
		var g := skel.get_bone_global_pose(h[0]); if g.origin.y > 0.45: continue
		for q in h[1]: low = minf(low, (g * q).y - 0.004)
	raised = maxf(-low, raised * exp(-9 * dt)); if raised > 0.0005: skel.set_bone_pose_position(B.pelvis_01, _in_root(hp + Vector3(0, raised, 0)))
func _arms_out(dt: float) -> void:      # hands and wrists stay outside the skirt and the pouches: the whole arm gives way
	if skirt == null or not skirt.ready_: return
	var T := cape._round(Transform3D.IDENTITY); if T.is_empty(): return
	var tb := skel.get_bone_global_pose(B.abdomen2); var tr_ := skel.get_bone_global_rest(B.abdomen2); var trunk := Transform3D(tb.basis * tr_.basis.inverse(), tb.origin)
	tube_k = move_toward(tube_k, 0.0 if state == "blow" or block_k > 0.3 else 1.0, dt / 0.15)
	for i in 2:
		var s: String = "lr"[i]; var e := skel.get_bone_global_pose(B[s + "ForeArm"]); var h := skel.get_bone_global_pose(B[s + "Hand"]); var hd := (h.origin - e.origin).normalized(); var need := Vector3.ZERO
		for q in [[e.origin.lerp(h.origin, 0.55), 0.060], [e.origin.lerp(h.origin, 0.78), 0.058], [h.origin - hd * 0.01, 0.050], [h * hand_mid(s), 0.050], [h * hand_tip(s), 0.034]]:
			var p: Vector3 = cape._off(q[0], T, q[1] + 0.024)
			var bl: Vector3 = trunk.affine_inverse() * p; if absf(bl.y - 0.06) < 0.27:      # nor into his belly and chest: he is wider than deep
				var rx: float = 0.165 + q[1]; var rz: float = 0.140 + q[1]; var fl := Vector2(bl.x / rx, bl.z / rz); var fa := fl.length(); if fa < 1.12 and fa > 0.05 and bl.z > -0.02: var g := 1.12 - fa; g = 1.0 - fa if fa < 0.88 else g * g / 0.48; bl.z += g * rz * clampf(1.4 - absf(fl.x), 0.0, 1.0); p = trunk * bl
			var hangs: bool = not tubes[i].is_empty() and tube_k > 0.0; if (i == 0 and case_ != null) or hangs: var c0: Vector3 = skel.get_bone_global_pose(tubes[i][0]) * tubes[i][1] if hangs else hung_ * Vector3(0, -0.02, 0); var ab: Vector3 = (skel.get_bone_global_pose(tubes[i][0]) * tubes[i][2] if hangs else hung_ * Vector3(0, CASE, 0)) - c0; var m: Vector3 = c0 + ab * clampf((p - c0).dot(ab) / ab.length_squared(), 0, 1); var v: Vector3 = p - m; var r: float = (q[1] + 0.030 + (float(tubes[i][3]) if hangs else 0.0)) * (ease_(tube_k) if hangs else 1.0); var far := v.length(); if far < r + NEAR: var sd := pel_side() * (1.0 if i == 0 else -1.0); v += sd * maxf(0.0, 0.03 - v.dot(sd)); p = p.lerp(m + v.normalized() * maxf(r, far), smoothstep(0.0, 1.0, clampf((r + NEAR - far) / NEAR, 0, 1)))
			var d: Vector3 = p - q[0]; if d.length() > need.length(): need = d
		var w := 26.0; arm_v[i] = (arm_v[i] + (need - arm_out[i]) * w * w * dt) / (1 + 2 * w * dt + w * w * dt * dt); arm_out[i] += arm_v[i] * dt; if arm_out[i].length() < 0.001: continue
		var sh := skel.get_bone_global_pose(B[s + "Shldr"]).origin; limb(s + "Shldr", s + "ForeArm", s + "Hand", h.origin + arm_out[i].limit_length(0.16), e.origin - (sh + h.origin) * 0.5 + arm_out[i] * 0.5); set_world(s + "Hand", h.basis)
const NEAR := 0.05; var tube_k := 1.0
var arm_v := [Vector3.ZERO, Vector3.ZERO]; var fore0 := [Basis.IDENTITY, Basis.IDENTITY]; var hinge_ := {}; var roll_ := [0.0, 0.0]; var roll_up := [0.0, 0.0]; var wrung := [0.0, 0.0]
static func about(a: Vector3, b: Vector3, n: Vector3) -> float: a -= n * a.dot(n); b -= n * b.dot(n); return 0.0 if a.length() < 1e-5 or b.length() < 1e-5 else atan2(n.dot(a.cross(b)), a.dot(b))
func _elbows(dt: float) -> void:      # the elbow is a hinge and bends one way only; the hand's turn is spread along the forearm
	for i in 2:
		var s: String = "lr"[i]; var a := skel.get_bone_global_pose(B[s + "Shldr"]); var e := skel.get_bone_global_pose(B[s + "ForeArm"]); var h := skel.get_bone_global_pose(B[s + "Hand"]); var U := (e.origin - a.origin).normalized(); var W := (h.origin - e.origin).normalized(); fore0[i] = e.basis
		if not hinge_.has(s):
			var a0 := skel.get_bone_global_rest(B[s + "Shldr"]); var e0 := skel.get_bone_global_rest(B[s + "ForeArm"]); var h0 := skel.get_bone_global_rest(B[s + "Hand"]); var x0 := (e0.origin - a0.origin).cross(h0.origin - e0.origin).normalized()
			hinge_[s] = [a0.basis.inverse() * x0, e0.basis.inverse() * x0, (e0.basis.inverse() * (h0.origin - e0.origin)).normalized(), (e0.basis.inverse() * h0.basis).get_rotation_quaternion()]
		var q: Array = hinge_[s]; var x := U.cross(W); var k := smoothstep(0.17, 0.55, x.length()) if U.dot(W) > 0 else 1.0; var soft := 1 - exp(-22 * dt)
		roll_[i] = lerpf(roll_[i], about(e.basis * q[1], x, W) * k, soft); roll_up[i] = lerpf(roll_up[i], about(a.basis * q[0], x, U) * k * 0.5, soft)
		set_world(s + "Shldr", Basis(U, roll_up[i]) * a.basis); set_world(s + "ForeArm", Basis(W, roll_[i]) * e.basis); set_world(s + "Hand", h.basis)
		if not B.has(s + "Xoan1"): continue
		var d: Quaternion = (skel.get_bone_global_pose(B[s + "ForeArm"]).basis.inverse() * h.basis).get_rotation_quaternion() * q[3].inverse(); var t := 2 * atan2(Vector3(d.x, d.y, d.z).dot(q[2]), d.w); t += TAU * roundf((wrung[i] - t) / TAU); if absf(t) > 3.6: t = wrapf(t, -PI, PI)
		wrung[i] = t; skel.set_bone_pose_rotation(B[s + "Xoan1"], Quaternion(q[2], t * 0.5)); skel.set_bone_pose_rotation(B[s + "Xoan2"], Quaternion(q[2], t))
func pel_side() -> Vector3: return (skel.get_bone_global_pose(B.pelvis).basis * skel.get_bone_global_rest(B.pelvis).basis.inverse() * Vector3.RIGHT).normalized()
func hand_mid(s: String) -> Vector3: return _finger(s) * 0.5
func hand_tip(s: String) -> Vector3: return _finger(s)
var fingers := {}
func _finger(s: String) -> Vector3:      # from the wrist to the finger tips, in the hand's own room
	if not fingers.has(s): var h := skel.get_bone_global_rest(B[s + "Hand"]); fingers[s] = h.affine_inverse() * (h.origin + (h.origin - skel.get_bone_global_rest(B[s + "ForeArm"]).origin).normalized() * 0.165)
	return fingers[s]

func pb0(pb: Basis) -> Basis: return pb      # the clips give the hips' turn in the skeleton's room
func _in_root(p: Vector3) -> Vector3: return skel.get_bone_global_pose(B.root).affine_inverse() * p
func _foot(i: int, g: Transform3D, dt: float) -> void:
	var s: String = "lr"[i]; var f := feet[i]; var pf: Vector3 = skel.get_bone_global_pose(B.pelvis).basis * skel.get_bone_global_rest(B.pelvis).basis.inverse() * Vector3.BACK; var sg := 1.0 if i == 0 else -1.0; var off := wrapf(f.yaw - yaw - atan2(pf.x, pf.z), -PI, PI) * sg; var fix := (clampf(off, -0.50, 0.85) - off) * sg
	if absf(fix) > 0.001: f.yaw += fix; g = transform.affine_inverse() * _ankle(i)      # no further from where the hips look than a hip turns: the foot swivels on its ball
	var kn := transform.basis.inverse() * ahead(f.yaw); leg(s, g.origin, kn); var p: float = f.get("pitch", 0.0); var fb: Basis = g.basis * ball[s].basis.inverse()      # how the foot is turned from standing
	var e: Vector3 = _bend(s, fb)
	if f.air:      # a foot in the air goes with its shin: the ankle bends up 20 degrees and down 45, no more
		var w := ease_(f.u / 0.12) * (1.0 - ease_((f.u - 0.75) / 0.25)); fb = _bent(s, Vector3(lerpf(e.x, clampf(e.x, -0.35, 0.80), w), clampf(e.y, -lerpf(0.5, 0.25, w), lerpf(0.5, 0.25, w)), clampf(e.z, -lerpf(0.5, 0.2, w), lerpf(0.5, 0.2, w)))); var low: float = (g.origin - fb * ball[s].back).y
		if low < 0.0: g.origin.y -= low; leg(s, g.origin, kn)
	else:
		for k in 4:      # on the ground the heel comes up when the shin leans further over it than an ankle bends
			if e.x > -0.62 or p > 0.85: break
			p = minf(p + (-0.60 - e.x) * 0.8, 0.86); f.pitch = p; g = transform.affine_inverse() * _ankle(i); leg(s, g.origin, kn); fb = g.basis * ball[s].basis.inverse(); e = _bend(s, fb)
		if absf(e.z) > 0.42: var z := clampf(e.z - signf(e.z) * 0.42, -0.30, 0.30); fb = _bent(s, Vector3(e.x, e.y, e.z - z))      # and it stands on its edge when he straddles
	var bend: float = f.get("bend", 0.0); bend = lerpf(bend, 0.12, 1 - exp(-14 * dt)) if f.air else clampf(p, 0.0, 1.0); f.bend = bend      # the toes stay on the ground while the heel rises, and come back softly when they leave it
	set_world(s + "Foot", fb * ball[s].basis); set_world(s + "Toe", fb * Basis(Vector3.RIGHT, -bend) * ball[s].toe)

func _shin(s: String) -> Basis: return skel.get_bone_global_pose(B[s + "Shin"]).basis * skel.get_bone_global_rest(B[s + "Shin"]).basis.inverse()
func _bend(s: String, fb: Basis) -> Vector3: return (_shin(s).inverse() * fb).orthonormalized().get_euler(EULER_ORDER_YXZ)
func _bent(s: String, e: Vector3) -> Basis: return _shin(s) * Basis.from_euler(e, EULER_ORDER_YXZ)

func _tumble(hip: Vector3) -> void:      # the roll: he folds up, goes over once on the ground, and comes out on his feet
	var w := bump(t, 0.0, 0.17, 0.46, 0.70); var th := TAU * ease_((t - 0.05) / 0.56) * 0.5 + TAU * 0.5 * clampf((t - 0.05) / 0.56, 0, 1); var pel: int = B.pelvis_01; var spin := Basis(Vector3.RIGHT, th)
	if not act.has("feet") and t > 0.44:
		act.feet = true; for i in 2: feet[i].p = _home(i, act.to, act.yaw) + act.dir * (0.05 if i == 0 else -0.02); feet[i].yaw = act.yaw; feet[i].air = false; feet[i].lift = 0.0; feet[i].pitch = 0.0; feet[i].age = 1.0; feet[i].wait = 0.0; feet[i].own = false
	for q in [["abdomen", 0.45], ["abdomen2", 0.45], ["chest", 0.35], ["neck", 0.45], ["head", 0.25]]: turn_world(q[0], Basis(Vector3.RIGHT, q[1] * w))
	var pg := skel.get_bone_global_pose(pel); var ch := skel.get_bone_global_pose(B.chest).origin
	for i in 2:      # thighs to the belly, heels to the seat; the arms round the knees, the blade out to the side
		var s: String = "lr"[i]; var sg := 1.0 if i == 0 else -1.0; var tuck: Vector3 = hip + Vector3(sg * 0.12, -0.30, 0.20); leg(s, tuck, Vector3(sg * 0.15, 0.5, 1)); set_world(s + "Foot", Basis(Vector3.RIGHT, 0.7) * ball[s].basis)
		var hand := ch + Vector3(sg * (0.16 if i == 0 else 0.24), -0.22, 0.36); limb(s + "Shldr", s + "ForeArm", s + "Hand", skel.get_bone_global_pose(B[s + "Hand"]).origin.lerp(hand, w), Vector3(sg, -0.4, -0.2))
	if in_hand: var hb := skel.get_bone_global_pose(B.rHand).basis; var blade := (hb * held.basis).y.normalized(); set_world("rHand", Basis.IDENTITY.slerp(between(blade, Vector3(-0.93, 0.05, -0.36)), w) * hb)
	# over he goes, about the middle of the ball; it lies on the ground
	var c := hip + Vector3(0, 0.12, 0.10) * w; var nb := spin * pg.basis; var np := c + spin * (hip - c); skel.set_bone_pose_position(pel, _in_root(np)); skel.set_bone_pose_rotation(pel, (skel.get_bone_global_pose(B.root).basis.inverse() * nb).get_rotation_quaternion()); var low := 9.0
	for q in [["head", 0.11], ["neck", 0.07], ["chest", 0.13], ["abdomen2", 0.12], ["abdomen", 0.13], ["pelvis", 0.13], ["lShldr", 0.07], ["rShldr", 0.07], ["lForeArm", 0.05], ["rForeArm", 0.05], ["lHand", 0.05], ["rHand", 0.06], ["lShin", 0.07], ["rShin", 0.07], ["lFoot", 0.07], ["rFoot", 0.07], ["lToe", 0.03], ["rToe", 0.03]]: low = minf(low, skel.get_bone_global_pose(B[q[0]]).origin.y - q[1])
	np.y -= low * ease_(w * 1.6) if low > 0 else low; skel.set_bone_pose_position(pel, _in_root(np)); hipy = np.y if t < 0.6 else lerpf(hipy, np.y, 0.5)
	if t > 0.44 or t < 0.12:      # the feet leave the ground, and come to it again
		var inv := transform.affine_inverse(); var k := ease_(t / 0.12) if t < 0.12 else 1.0 - ease_((t - 0.46) / 0.13)
		for i in 2: var s: String = "lr"[i]; var g := inv * _ankle(i); var now := skel.get_bone_global_pose(B[s + "Foot"]); leg(s, g.origin.lerp(now.origin, k), Vector3(0.1 - 0.2 * i, 0.2, 1) if t > 0.44 else spin * Vector3(0, 0.3, 1)); set_world(s + "Foot", Basis(g.basis.get_rotation_quaternion().slerp(now.basis.get_rotation_quaternion(), k)))

var thick_leg := 0.0
func _clear(o: Vector3, d: Vector3, J: Array, side_: Vector3, T: Array) -> Vector3:      # which way it can point without lying in his legs or in the skirt
	for it in 8:
		var worst := 0.0; var to := d
		for n in 9:
			var s: float = 0.16 + n * (CASE + 0.02 - 0.16) / 8.0; var p: Vector3 = o + d * s; var p0 := p
			for c in J:
				var ab: Vector3 = c[1] - c[0]; var m: Vector3 = c[0] + ab * clampf((p - c[0]).dot(ab) / ab.length_squared(), 0, 1); var v: Vector3 = p - m; if v.length() >= c[2]: continue
				if v.dot(side_) < 0.01: v += side_ * (0.02 - v.dot(side_))
				p = m + v.normalized() * c[2]
			if not T.is_empty(): p = cape._off(p, T, maxf(0.040, thick_leg) if skirt else 0.040)
			var turn := (p - o).normalized().distance_to(d); if p != p0 and turn > worst: worst = turn; to = (p - o).normalized()
		if worst < 0.002: break
		d = to
	return d
const CASE := 0.755      # from the fist to the tip of the scabbard
var hung_ := Transform3D(); var case_: Node3D; var case_rest: Transform3D; var case_turn := Quaternion.IDENTITY
func _case(dt: float) -> Transform3D:      # the scabbard hangs on a strap: when he goes over, it lies along his thigh and does not stand up in the air. -> its place
	if case_ == null: return skel.get_bone_global_pose(rest_bone) * sword_rest
	var pg := skel.get_bone_global_pose(B.pelvis); var a := pg * sword_rest; var up := pg.basis * skel.get_bone_global_rest(B.pelvis).basis.inverse() * Vector3.UP; var w := 1.0 - ease_((up.y - 0.45) / 0.45); var d0 := a.basis.y.normalized(); var d := d0
	if w > 0: var th := (skel.get_bone_global_pose(B.lShin).origin - skel.get_bone_global_pose(B.lThigh).origin).normalized(); var sh := (skel.get_bone_global_pose(B.lFoot).origin - skel.get_bone_global_pose(B.lShin).origin).normalized(); d = d0.slerp((th + sh * 0.55).normalized(), w * 0.95).normalized()
	if skirt and thick_leg == 0.0: for q in skirt.thick_out: thick_leg = maxf(thick_leg, q + 0.004)
	var T := cape._round(Transform3D.IDENTITY); var J := []; for s in "lr": for q in [["Thigh", "Shin", 0.125], ["Shin", "Foot", 0.112], ["Foot", "Toe", 0.075]]: J.append([skel.get_bone_global_pose(B[s + q[0]]).origin, skel.get_bone_global_pose(B[s + q[1]]).origin, q[2]])
	var side_ := pg.basis * skel.get_bone_global_rest(B.pelvis).basis.inverse() * Vector3.RIGHT      # his left: Mixamo's and ours look along +z
	d = _clear(a.origin, d, J, side_, T)
	var low := 0.04 - (a.origin.y + d.y * CASE)
	if low > 0 and a.origin.y > 0.05: d.y = clampf((0.04 - a.origin.y) / CASE, -1, 1); var k := sqrt(maxf(1 - d.y * d.y, 0)) / maxf(Vector2(d.x, d.z).length(), 1e-4); d.x *= k; d.z *= k      # nor does it go into the ground
	case_turn = case_turn.slerp(Quaternion(between(d0, d)), 1 - exp(-32 * dt)); var dn := _clear(a.origin, Basis(case_turn) * d0, J, side_, T); case_turn = Quaternion(between(d0, dn))      # it may swing late, but not through him
	var q := Basis(case_turn); var t_ := Transform3D(q, a.origin - q * a.origin)
	if case_: case_.transform = t_ * pg * case_rest
	return t_ * a
func _blade(dt: float) -> void:      # the sword glides from its place into the hand and back
	if sword == null: return
	var hung := hung_; cape.sheath = [hung * Vector3(0, 0.05, 0), hung * Vector3(0, CASE, 0)] if case_ != null else []
	for q in tubes: if not q.is_empty(): cape.sheath.append(skel.get_bone_global_pose(q[0]) * q[1]); cape.sheath.append(skel.get_bone_global_pose(q[0]) * q[2])
	glide = minf(glide + dt / (0.09 if case_ != null or sword2 else 0.20), 1.0); var a := hung; var h: Transform3D = skel.get_bone_global_pose(B[K.hand + "Hand"]) * held * Transform3D(Basis.IDENTITY, Vector3(0, -slide, 0)); var over := case_ == null and sword2 == null and not K.has("always")
	if not over: sword.transform = (h.interpolate_with(a, glide) if not in_hand else a.interpolate_with(h, glide)).orthonormalized()
	else:      # from the back: his fist takes the shaft where it is, it comes over the shoulder with the hand and slides down to its right place in the air; back again the same way
		var w := ease_(glide) if in_hand else 0.0; if in_hand and stow_t >= 0: w *= 1.0 - ease_((stow_t - 0.22) / 0.28)
		var ay := a.basis.y.normalized(); var s0 := clampf((h.origin - a.origin).dot(ay), LOW.get(kit, -0.45) + 0.08, K.tip - 0.12); var T := Transform3D(Basis(a.basis.orthonormalized().get_rotation_quaternion().slerp(h.basis.orthonormalized().get_rotation_quaternion(), w)), h.origin)
		if in_hand and stow_t < 0:
			if not was_held: grab_s = s0; grab = a.origin + ay * s0 - h.origin
			T.origin = h.origin - T.basis.y * grab_s * (1 - w) + grab * (1 - ease_(glide * 2.0))
		elif in_hand: T.origin = h.origin - T.basis.y * s0 * (1 - w)
		else:
			if was_held: grab = a.basis.orthonormalized().inverse() * (sword.transform.origin - a.origin)
			T.origin = a.origin + a.basis.orthonormalized() * grab * (1 - ease_(glide))
		if w > 0.0 and w < 1.0 and LOW.has(kit): var J := _him("r"); J.resize(2); var n := _off_him(T, h.origin, J, 0.0); var an: float = n[0].length(); if an > 1e-3: var R := Basis(n[0] / an, an); T = Transform3D(R * T.basis, h.origin + R * (T.origin - h.origin))
		was_held = in_hand
		sword.transform = T
	if sword2: var a2 := skel.get_bone_global_pose(rest_bone) * sword2_rest; var h2: Transform3D = skel.get_bone_global_pose(B.lHand) * hold_in.l; sword2.transform = (h2.interpolate_with(a2, glide) if not in_hand else a2.interpolate_with(h2, glide)).orthonormalized()
	if kit == "cung": _string()
func tip() -> Vector3: return skel.global_transform * sword.transform * Vector3(0, K.tip, 0)

## Both hands on one shaft: the left one closes on it wherever his motion brings it near.
var both_w := 0.0; var slide := 0.0; var side_y := -1.0
func _reach(s: String, hand: Transform3D, hint: Vector3) -> void: limb(s + "Shldr", s + "ForeArm", s + "Hand", hand.origin, hint); set_world(s + "Hand", hand.basis)
func _both(dt: float) -> void:
	slide = 0.0; if not K.has("both") or not in_hand or glide < 1.0: both_w = 0.0; return
	var W := skel.get_bone_global_pose(B.rHand) * held; var l := skel.get_bone_global_pose(B.lHand); var c: Vector3 = l * hold_in.l.origin; var z := W.basis.y.normalized(); var y := clampf((c - W.origin).dot(z), K.both[0], K.both[1]); if both_w <= 0: side_y = -1.0 if y < 0.0 else 1.0
	y = side_y * maxf(side_y * y, 0.10)
	var on := W.origin + z * y; var want := 1.0 - smoothstep(0.09, 0.24, c.distance_to(on)); if drawn_t >= 0 or stow_t >= 0: want = minf(want, 0.0)
	both_w = move_toward(both_w, want, dt / 0.12); if both_w <= 0: return
	var a: Vector3 = (l.basis * hold_in.l.basis.y).normalized(); var turn := Basis.IDENTITY.slerp(between(a, z * (1.0 if a.dot(z) >= 0 else -1.0)), both_w); var b := (turn * l.basis).orthonormalized(); var e := skel.get_bone_global_pose(B.lForeArm).origin; var sh := skel.get_bone_global_pose(B.lShldr).origin
	_reach("l", Transform3D(b, l.origin.lerp(on - b * hold_in.l.origin, both_w)), e - (sh + l.origin) * 0.5)

## What he holds goes round him, not through him: the wrist gives way.
const LOW := {"kiem": -0.12, "dao": -0.09, "riu": -0.30, "thuong": -0.59, "gay": -1.07}
var was_held := false; var grab := Vector3.ZERO; var grab_s := 0.0; var veer := [Vector3.ZERO, Vector3.ZERO]; var veer_v := [Vector3.ZERO, Vector3.ZERO]; var shove := [Vector3.ZERO, Vector3.ZERO]; var shove_v := [Vector3.ZERO, Vector3.ZERO]
func _him(s: String) -> Array:
	var g := func(n: String) -> Vector3: return skel.get_bone_global_pose(B[n]).origin
	var hd := skel.get_bone_global_pose(B.head); var up := (hd.basis * skel.get_bone_global_rest(B.head).basis.inverse() * Vector3.UP).normalized(); var J := [[hd.origin + up * 0.06, hd.origin + up * 0.13, 0.125], [g.call("abdomen"), g.call("neck"), 0.175], [g.call("lThigh"), g.call("lShin"), 0.125], [g.call("rThigh"), g.call("rShin"), 0.125]]
	for q in ["l", "r"]: J.append([g.call(q + "Shldr"), g.call(q + "ForeArm"), 0.075]); J.append([g.call(q + "ForeArm"), g.call(q + "ForeArm").lerp(g.call(q + "Hand"), 0.45), 0.065])
	return J
func _off_him(T: Transform3D, piv: Vector3, J: Array, soft: float) -> Array:      # -> [turn as a vector, shift] that frees the shaft
	var R := Basis.IDENTITY; var mv := Vector3.ZERO; var lo: float = LOW[kit]; var hi: float = K.tip
	for n in 5:
		var any := false
		for j in J:
			var o := piv + mv; var ab := Geometry3D.get_closest_points_between_segments(o + R * (T * Vector3(0, lo, 0) - piv), o + R * (T * Vector3(0, hi, 0) - piv), j[0], j[1]); var v: Vector3 = ab[0] - ab[1]; var d := v.length(); var rad: float = j[2] + 0.02
			if d >= rad + soft or d < 1e-4: continue
			var gap := (rad + soft - d); gap = gap if d < rad else gap * gap / maxf(soft, 1e-4); any = true
			var u := v / d; var a: Vector3 = ab[0] - o; var ax := a.cross(u); var l := a.length(); var k := smoothstep(0.08, 0.25, l) * ax.length() / maxf(l, 1e-4)
			if ax.length() > 1e-4: R = Basis(ax.normalized(), clampf(gap / maxf(l, 0.12) * k, 0, 0.5)) * R
			mv += u * gap * (1 - k) * 0.6
		if not any: break
	var q := R.get_rotation_quaternion(); if q.w < 0: q = -q
	return [q.get_axis() * q.get_angle() if q.get_angle() > 1e-4 else Vector3.ZERO, mv.limit_length(0.14)]
func _clear_of_him(dt: float) -> void:
	if not LOW.has(kit) or skel == null: return
	for i in 2:
		var s: String = "lr"[i]; if s != K.hand and not (i == 0 and sword2): continue
		var h := skel.get_bone_global_pose(B[s + "Hand"]); var W: Transform3D = h * hold_in[s]; var need := [Vector3.ZERO, Vector3.ZERO]; if in_hand and glide >= 1.0 and state != "roll" and block_k < 0.9: need = _off_him(W, W.origin, _him(s), 0.03)
		var w := 44.0; var q := 1 + 2 * w * dt + w * w * dt * dt; var tv: Vector3 = (need[0] as Vector3).limit_length(1.0) * (1 - block_k); var ts: Vector3 = need[1] * (1 - block_k)
		veer_v[i] = (veer_v[i] + (tv - veer[i]) * w * w * dt) / q; veer[i] += veer_v[i] * dt; shove_v[i] = (shove_v[i] + (ts - shove[i]) * w * w * dt) / q; shove[i] += shove_v[i] * dt
		var an: float = veer[i].length(); if an < 1e-3 and shove[i].length() < 1e-3: continue
		var R := Basis(veer[i] / an, an) if an > 1e-3 else Basis.IDENTITY; var e := skel.get_bone_global_pose(B[s + "ForeArm"]).origin; var sh := skel.get_bone_global_pose(B[s + "Shldr"]).origin; _reach(s, Transform3D((R * h.basis).orthonormalized(), W.origin + R * (h.origin - W.origin) + shove[i]), e - (sh + h.origin) * 0.5)

## On guard against a blow: the weapon stands across him, the hands follow it.
var rolls := {}
const ELBOW := {"l": Vector3(0.55, -0.80, -0.20), "r": Vector3(-0.55, -0.80, -0.20)}
func _wrist(s: String, hand: Transform3D) -> float:      # how far this place would bend his wrist
	var sh := skel.get_bone_global_pose(B[s + "Shldr"]).origin; var la := sh.distance_to(skel.get_bone_global_pose(B[s + "ForeArm"]).origin); var lb := skel.get_bone_global_pose(B[s + "ForeArm"]).origin.distance_to(skel.get_bone_global_pose(B[s + "Hand"]).origin); var v := hand.origin - sh; var d := clampf(v.length(), absf(la - lb) * 1.05, (la + lb) * 0.9985); v = v.normalized(); var x := (la * la - lb * lb + d * d) / (2 * d); var h: Vector3 = ELBOW[s]; h = (h - v * h.dot(v)).normalized(); var E := sh + v * x + h * sqrt(maxf(la * la - x * x, 0)); var f := (hand.origin - E).normalized()
	var e0 := skel.get_bone_global_rest(B[s + "ForeArm"]); var h0 := skel.get_bone_global_rest(B[s + "Hand"]); var ax := (h0.basis.inverse() * (h0.origin - e0.origin)).normalized(); var bend := f.angle_to((hand.basis * ax).normalized())
	var x0 := (e0.origin - skel.get_bone_global_rest(B[s + "Shldr"]).origin).cross(h0.origin - e0.origin).normalized(); var U := (E - sh).normalized(); var hinge0 := (h0.basis.inverse() * x0).normalized(); var tw := about((hand.basis * hinge0).normalized(), U.cross(f), f); return bend + 0.45 * absf(tw) + 3.0 * maxf(v.length() * 0.0 + (hand.origin - sh).length() - (la + lb), 0.0)
func _shaft(to: Vector3, roll: float) -> Basis: var y := to.normalized(); var z := Vector3.BACK; z = (z - y * z.dot(y)).normalized(); return Basis(y, roll) * Basis(y.cross(z), y, z)
func _best(s: String, grip: Vector3, to: Vector3) -> Basis:      # a round shaft may lie in the fist turned any way: the way that is easiest for the wrist
	var key := s + str(to); if not rolls.has(key):
		var least := 9e9; for i in 72: var b: Basis = _shaft(to, i * TAU / 72) * hold_in[s].basis.orthonormalized().inverse(); var w := _wrist(s, Transform3D(b, grip - b * hold_in[s].origin)); if w < least: least = w; rolls[key] = i * TAU / 72
	return _shaft(to, rolls[key])
func _guard_up(dt: float) -> void:
	var k := ease_(block_k); if k <= 0 or sword == null: return
	var g: Dictionary = K.guard; var c := skel.get_bone_global_pose(B.chest).origin + Vector3.UP * 0.10; var hit := jolt * jolt * ease_((1 - jolt) / 0.2); var push := Vector3(0, -0.035, -0.085) * hit; var tilt := Basis(Vector3.RIGHT, -0.20 * hit)
	var both: bool = K.has("both") or kit == "kiem"
	if shield >= 0 and kit == "kiem": _shield_guard(c + push, k)
	else:
		var m: String = K.hand; var P: Vector3 = c + g.at + push; var to: Vector3 = tilt * (g.to as Vector3).normalized(); var R := _best(m, c + g.at, g.to); R = tilt * R; _place(m, P, R, k); slide = float(g.get(m, 0.0)) * k
		if g.has("at2"): _place("l", c + g.at2 + push, tilt * _best("l", c + g.at2, g.to2), k)
		elif both:
			var on: Vector3 = P + to * (g.l - g.r); var d: Vector3 = g.to * float(g.turn); _place("l", on, tilt * _best("l", c + g.at + (g.to as Vector3).normalized() * (g.l - g.r), d), k)
			for f in FINGERS: var q := skel.get_bone_pose_rotation(B["r" + f]); skel.set_bone_pose_rotation(B["l" + f], skel.get_bone_pose_rotation(B["l" + f]).slerp(Quaternion(q.x, -q.y, -q.z, q.w), k))
const FINGERS := ["Thumb1", "Thumb2", "Thumb3", "Index1", "Index2", "Index3", "Mid1", "Mid2", "Mid3", "Ring1", "Ring2", "Ring3", "Pinky1", "Pinky2", "Pinky3"]
func _place(s: String, grip: Vector3, R: Basis, k: float) -> void:      # the fist closes round the shaft at grip
	var now := skel.get_bone_global_pose(B[s + "Hand"]); var b: Basis = R * hold_in[s].basis.orthonormalized().inverse(); var want := Transform3D(b, grip - b * hold_in[s].origin); var e := skel.get_bone_global_pose(B[s + "ForeArm"]).origin; var sh := skel.get_bone_global_pose(B[s + "Shldr"]).origin; var old := (e - (sh + now.origin) * 0.5).normalized()
	_reach(s, Transform3D(now.basis.orthonormalized().slerp(b, k), now.origin.lerp(want.origin, k)), old.lerp(ELBOW[s], k))
var shield_k := 0.0; var shield_at: Transform3D
func _shield_guard(c: Vector3, k: float) -> void:      # the forearm lies across him, the shield upright before it
	var now := skel.get_bone_global_pose(B.lHand); var to := c + Vector3(-0.02, 0.02, 0.33); var e0 := skel.get_bone_global_pose(B.lForeArm).origin; var sh := skel.get_bone_global_pose(B.lShldr).origin; var old := (e0 - (sh + now.origin) * 0.5).normalized(); var rel := skel.get_bone_global_pose(B.lForeArm).basis.inverse() * now.basis
	limb("lShldr", "lForeArm", "lHand", now.origin.lerp(to, k), old.lerp(Vector3(0.9, -0.42, 0.10), k)); set_world("lHand", skel.get_bone_global_pose(B.lForeArm).basis * rel)
	var E := skel.get_bone_global_pose(B.lForeArm).origin; var H := skel.get_bone_global_pose(B.lHand).origin; shield_k = k; var mid := E.lerp(H, 0.62) + Vector3(0, 0, 0.062); shield_at = Transform3D(Basis(Vector3.UP, PI) * Basis(Vector3.BACK, 0.0), mid) * Transform3D(Basis.IDENTITY, -plate[0]) * skel.get_bone_global_rest(B.chest) * back_rest

## The bow: its string goes with his fingers, an arrow lies on it until he lets go.
var line := []; var arrow: Node3D; var flying := []
func _string() -> void:
	var w := 0.0; var z := -0.076; var name_: String = act.get("name", "") if state == "blow" else ""
	if name_ != "" and nock.get(name_) != null: var n: float = nock[name_]; var let_go: float = act.strike; w = smoothstep(n - 0.05, n + 0.06, t) * float(t < let_go)
	var mid := Vector3(0, 0, z); if w > 0: mid = mid.lerp(sword.transform.affine_inverse() * (skel.get_bone_global_pose(B.rHand) * hold_in.r.origin), w)
	if line.is_empty():
		for i in 2: var m := MeshInstance3D.new(); var c := CylinderMesh.new(); c.top_radius = 0.0014; c.bottom_radius = 0.0014; c.height = 1.0; c.radial_segments = 5; c.rings = 1; var k := StandardMaterial3D.new(); k.albedo_color = Color("d8cfb8"); m.mesh = c; m.material_override = k; sword.add_child(m); line.append(m)
	for i in 2: var e := Vector3(0, 0.60 * (i * 2 - 1), z); var d := e - mid; var y := d.normalized(); line[i].transform = Transform3D(Basis(Vector3.RIGHT, d, Vector3.RIGHT.cross(y)), (e + mid) * 0.5)
	if arrow: arrow.visible = w > 0.5; if arrow.visible: var y := -mid.normalized(); arrow.transform = sword.transform * Transform3D(Basis(Vector3.RIGHT, y, Vector3.RIGHT.cross(y)), mid)

## The cloak: 15 rows of 14 points on threads, the top row on his shoulders.
class Cape:
	static func turned(a: Vector3, b: Vector3) -> Basis: a = a.normalized(); b = b.normalized(); var c := a.cross(b); var s := c.length(); return Basis.IDENTITY if s < 1e-6 else Basis(c / s, atan2(s, a.dot(b)))
	const R := 15; const N := 16; const HOLD := [1.0, 1.0, 0.40, 0.30, 0.22, 0.16, 0.12, 0.09, 0.065, 0.045, 0.03, 0.02, 0.014, 0.01, 0.01]
	static var K_S := float(OS.get_environment("K_S") if OS.has_environment("K_S") else "0.65"); static var K_Y := float(OS.get_environment("K_Y") if OS.has_environment("K_Y") else "0.7"); static var K_D := float(OS.get_environment("K_D") if OS.has_environment("K_D") else "0.955"); static var K_C := float(OS.get_environment("K_C") if OS.has_environment("K_C") else "0.2")
	var sk: Skeleton3D; var ids := PackedInt32Array(); var off: Array[Transform3D] = []; var p := PackedVector3Array(); var o := PackedVector3Array(); var chest := 0; var down := PackedFloat32Array(); var side := PackedFloat32Array(); var two := PackedFloat32Array(); var wide := PackedFloat32Array(); var ready_ := false; var caps := []; var pel := 0; var off2: Array[Transform3D] = []; var skirt: Skirt; var plate := []; var sheath := []; var hands := []; var test := {"deep": 0.0, "n": 0, "frames": 0}; var wind := Vector3(0.35, 0, 0.2); var last := Vector3.INF; var yaw0 := 0.0; var clock := 0.0
	var lie := []
	func lies_on(d: Array, B: Dictionary) -> void:      # the upper rows go with the shoulders under them (vay.py)
		for i in d.size():
			var L := []; var w0 := 0.0
			var nv := Vector3(d[i][2][0], d[i][2][1], d[i][2][2])
			for q in d[i][0]: w0 += q[1]; L.append([B[q[0]], q[1], sk.get_bone_global_rest(B[q[0]]).affine_inverse() * (sk.get_bone_global_rest(ids[i]).origin + Vector3(d[i][1][0], d[i][1][1], d[i][1][2])), sk.get_bone_global_rest(B[q[0]]).basis.inverse() * nv])      # and a little above it
			lie.append([L, w0])
	func _up(W: Transform3D, i: int) -> Vector3:      # which way is out of his back there
		var a := Vector3.ZERO
		for q in lie[i][0]: a += sk.get_bone_global_pose(q[0]).basis * q[3] * q[1]
		return (W.basis * a).normalized()
	func _lie(W: Transform3D, i: int) -> Vector3:
		var a := Vector3.ZERO
		for q in lie[i][0]: a += sk.get_bone_global_pose(q[0]) * q[2] * q[1]
		return W * (a / lie[i][1])
	func about(s: Skeleton3D, B: Dictionary) -> void:
		sk = s; chest = B.chest; pel = B.pelvis; var gp := s.get_bone_global_rest(pel).affine_inverse(); var g := s.get_bone_global_rest(chest).affine_inverse()
		for r in R: for c in N: var b: int = B["cape_%02d_%02d" % [r, c]]; ids.append(b); off.append(g * s.get_bone_global_rest(b)); off2.append(gp * s.get_bone_global_rest(b))
		for i in R * N: var c := i % N; down.append(off[i].origin.distance_to(off[i - N].origin) if i >= N else 0.0); side.append(off[i].origin.distance_to(off[i - 1].origin) if c > 0 else 0.0); wide.append(off[i].origin.distance_to(off[i - 3].origin) if c > 2 else 0.0); two.append(off[i].origin.distance_to(off[i - 2 * N].origin) if i >= 2 * N else 0.0)
		p.resize(R * N); o.resize(R * N)
		for q in [["neck", "head", 0.125], ["chest", "neck", 0.198], ["abdomen2", "chest", 0.198], ["pelvis", "abdomen2", 0.195], ["lThigh", "lShin", 0.098], ["rThigh", "rShin", 0.098], ["lShin", "lFoot", 0.085], ["rShin", "rFoot", 0.085], ["lShldr", "lForeArm", 0.082], ["rShldr", "rForeArm", 0.082], ["lForeArm", "lHand", 0.066], ["rForeArm", "rHand", 0.066]]: caps.append([B[q[0]], B[q[1]], q[2], q[0] in ["neck", "chest", "abdomen2", "pelvis"], sk.get_bone_global_rest(chest if q[0].substr(1) in ["Shldr", "ForeArm"] else B[q[0]]).basis.inverse() * Vector3.FORWARD])
	func step(dt: float) -> void:
		var W := sk.global_transform; var G := W * sk.get_bone_global_pose(chest)
		if not ready_: ready_ = true; for i in R * N: p[i] = G * off[i].origin; o[i] = p[i]
		var cur := atan2(W.basis.z.x, W.basis.z.z); var C := []; for q in caps: C.append([W * sk.get_bone_global_pose(q[0]).origin, W * sk.get_bone_global_pose(q[1]).origin, q[2], q[3], (W.basis * sk.get_bone_global_pose(chest if String(sk.get_bone_name(q[0])).substr(1) in ["Shldr", "ForeArm"] else q[0]).basis * q[4]).normalized() if q[3] or String(sk.get_bone_name(q[0])).substr(1) in ["Shldr", "ForeArm"] else Vector3.ZERO])
		for i in 2: var h := W * sk.get_bone_global_pose(hands[i][0]); C.append([h.origin, h * hands[i][1], 0.05, false, Vector3.ZERO])
		for z in range(0, sheath.size(), 2): C.append([W * sheath[z], W * sheath[z + 1], 0.070, false, Vector3.ZERO])
		var T := _round(W)      # the skirt as it hangs now
		var H := PackedVector3Array(); for i in R * N: H.append(_lie(W, i) if i < lie.size() else G * off[i].origin)
		var U := PackedVector3Array(); for i in lie.size(): U.append(_up(W, i))
		if not lie.is_empty(): for i in range(lie.size(), R * N): H[i] += (H[lie.size() - N + i % N] - G * off[lie.size() - N + i % N].origin) * maxf(0.0, 1.0 - (i / N - 5) / 5.0)
		var upw := (G.basis * sk.get_bone_global_rest(chest).basis.inverse() * Vector3.UP).normalized(); var tipped := 1.0 - smoothstep(0.35, 0.85, upw.y); var GP := W * sk.get_bone_global_pose(pel); var fall := Vector3(0, -9.8, 0).lerp(-upw * 9.8, tipped * 0.85)      # bent low or head over heels: it stays on his back
		clock += dt; var h := dt * 0.5; var gust := wind * (0.7 + 0.5 * sin(clock * 1.3)) * 2.0
		if last != Vector3.INF:      # most of his own movement and turning goes to the cloak at once: only the rest throws it about
			var turn := Basis(Vector3.UP, wrapf(cur - yaw0, -PI, PI) * K_Y); var go := (G.origin - last) * K_S
			for i in range(2 * N, R * N): p[i] = last + turn * (p[i] - last) + go; o[i] = last + turn * (o[i] - last) + go
		last = G.origin; yaw0 = cur
		for sub in 2:
			for i in R * N:
				if i < 2 * N: var w := H[i]; o[i] = w; p[i] = p[i].lerp(w, 1.0 if sub else 0.5); continue
				var v := (p[i] - o[i]) * K_D; o[i] = p[i]; p[i] += v.limit_length(0.12) + (fall + gust * (1.0 - tipped)) * h * h; var ro := i / N; var home := H[i]; if tipped > 0: home = home.lerp(GP * off2[i].origin, tipped * smoothstep(3.0, 9.0, ro))
				p[i] = p[i].lerp(home, maxf(HOLD[ro], tipped * 0.30))      # it lies on his back above, and hangs free below
			for it in 4:
				for i in range(2 * N, R * N):
					var d := p[i] - p[i - N]; var l := maxf(d.length(), 1e-5); var e := d * (1.0 - down[i] / l)
					if i < 3 * N: p[i] -= e
					else: p[i] -= e * 0.55; p[i - N] += e * 0.45
					if i % N > 0: var d2 := p[i] - p[i - 1]; var l2 := d2.length(); if l2 > 1e-5: var e2 := d2 * (0.5 * (1.0 - side[i] / l2)); p[i] -= e2; p[i - 1] += e2
					if i % N > 2: var d4 := p[i] - p[i - 3]; var l4 := maxf(d4.length(), 1e-5); if l4 < wide[i] * 0.80: var e4 := d4 * (0.40 * (wide[i] * 0.80 / l4 - 1.0)); p[i] += e4; p[i - 3] -= e4
					if i % N > 7: var d8 := p[i] - p[i - 8]; var l8 := maxf(d8.length(), 1e-5); var w8 := off[i].origin.distance_to(off[i - 8].origin) * 0.74; if l8 < w8: var e8 := d8 * (0.35 * (w8 / l8 - 1.0)); p[i] += e8; p[i - 8] -= e8      # it stays spread: it does not run together into a strip
					var d3 := p[i] - p[i - 2 * N]; var l3 := d3.length(); if l3 < two[i] * 0.93 and l3 > 1e-5: p[i] += d3 * (0.35 * (two[i] * 0.93 / l3 - 1.0))
				if it & 1:
					for i in range(2 * N, R * N):
						var q := p[i]
						for c in C:
							var ab: Vector3 = c[1] - c[0]; var k := clampf((q - c[0]).dot(ab) / maxf(ab.length_squared(), 1e-6), 0, 1); var m: Vector3 = c[0] + ab * k; var d := q - m; var l := d.length()
							if l < c[2] and l > 1e-5:
								if c[4] != Vector3.ZERO:      # he has it on his back, never in front; and an arm pushes it back, never forwards over itself
									var hh := d.dot(c[4]); var least := 0.02 if c[3] else 0.01
									if hh < least: d -= c[4] * (hh - least); l = maxf(d.length(), 1e-4)
								q = m + d * (c[2] / l)
						if not T.is_empty(): q = _off(q, T, 0.045)
						if i < U.size(): var dn := (q - H[i]).dot(U[i]); if dn < 0.0: q -= U[i] * dn      # never deeper than the back and the shoulder blades under it
						if not plate.is_empty():      # a shield on his back presses the cloak against him
							var w0: Vector3 = q - W * plate[0]; var out_: Vector3 = W.basis * plate[1]; var hy := w0.dot(W.basis * plate[2]); var ho := w0.dot(out_); var wu: Vector3 = W.basis * plate[2]; var hx: float = (w0 - out_ * ho - wu * hy).length()
							if ho > 0 and ho < 0.45 and hx < plate[3] and absf(hy) < plate[4]: q -= out_ * ho
						q.y = maxf(minf(q.y, p[N + i % N].y - K_C * 0.07 * (i / N - 1) + tipped * 2.0), 0.015); p[i] = q      # never over his shoulders
		test.frames += 1
		if not T.is_empty(): for i in range(2 * N, R * N): var dp := p[i].distance_to(_off(p[i], T, 0.004)); if dp > 0.004: test.n += 1; test.deep = maxf(test.deep, dp)
		var inv := G.affine_inverse()
		for i in R * N:
			var a := inv * p[i]; var up := i - N if i >= N else i; var dn := i + N if i + N < R * N else i; var d0 := off[dn].origin - off[up].origin; var d1 := inv * p[dn] - inv * p[up]; var rot := Quaternion(turned(d0, d1)) * off[i].basis.get_rotation_quaternion(); sk.set_bone_pose_position(ids[i], a); sk.set_bone_pose_rotation(ids[i], rot)

	func _round(W: Transform3D) -> Array:      # how far out the skirt stands, by height and by side, seen from the hips
		if skirt == null or skirt.p.is_empty(): return []
		var F: Transform3D = W * sk.get_bone_global_pose(skirt.pel) * Transform3D(sk.get_bone_global_rest(skirt.pel).basis.inverse(), Vector3.ZERO); F.basis = F.basis.orthonormalized(); var inv: Transform3D = F.affine_inverse() * W; var NR := skirt.NR; var NC := skirt.NC; var far := PackedFloat32Array(); far.resize(NR * 24); far.fill(0.0); var hi := -9.0; var lo := 9.0; var pts := PackedVector3Array()
		var S0: Transform3D = skirt.seen if skirt.seen != Transform3D.IDENTITY else sk.get_bone_global_pose(skirt.pel); S0 = S0 * Transform3D(sk.get_bone_global_rest(skirt.pel).basis.inverse(), Vector3.ZERO); S0.basis = S0.basis.orthonormalized(); var was := S0.affine_inverse()      # by the hips as they were when the skirt last moved
		for i in NR * NC: var q: Vector3 = was * skirt.p[i]; pts.append(q); if i < NC: hi = maxf(hi, q.y)
		for q in pts: lo = minf(lo, q.y)
		for k in 3 * pts.size():      # the points, and halfway to the next one down and round
			var i := k / 3; var q := pts[i]
			if k % 3 == 1: if i + NC < pts.size(): q = (q + pts[i + NC]) * 0.5
			if k % 3 == 2: q = (q + pts[i - i % NC + (i % NC + 1) % NC]) * 0.5
			var r := clampi(roundi((hi - q.y) / (hi - lo) * (NR - 1)), 0, NR - 1); var c := posmod(roundi(atan2(q.x, q.z) / TAU * 24), 24); far[r * 24 + c] = maxf(far[r * 24 + c], Vector2(q.x, q.z).length())
		return [F, F.affine_inverse(), hi, lo, NR, far]
	func _off(w: Vector3, T: Array, gap: float) -> Vector3:
		var q: Vector3 = T[1] * w; if q.y > T[2] + 0.03 or q.y < T[3] - 0.04: return w
		var NR: int = T[4]; var y := clampf((T[2] - q.y) / (T[2] - T[3]) * (NR - 1), 0, NR - 1.001); var a := fposmod(atan2(q.x, q.z) / TAU * 24, 24); var r0 := int(y); var a0 := int(a) % 24; var a1 := (a0 + 1) % 24; var fy := y - r0; var fa := a - floorf(a); var far: PackedFloat32Array = T[5]
		var need := lerpf(lerpf(far[r0 * 24 + a0], far[r0 * 24 + a1], fa), lerpf(far[(r0 + 1) * 24 + a0], far[(r0 + 1) * 24 + a1], fa), fy) + gap; var l := Vector2(q.x, q.z).length()
		if l >= need or l < 1e-4: return w
		q.x *= need / l; q.z *= need / l; return T[0] * q

## The skirt: rings of points round his hips (vay.py). Each wants to hang where it hangs when he stands, keeps its length, and gives way to the thighs and the scabbard.
class Skirt:
	static var SOFT := int(OS.get_environment("SOFT") if OS.has_environment("SOFT") else "3")
	var sk: Skeleton3D; var NR := 0; var NC := 0; var ids := PackedInt32Array(); var off: Array[Transform3D] = []; var p := PackedVector3Array(); var o := PackedVector3Array(); var pel := 0; var legs := []; var room := []; var down := PackedFloat32Array(); var side := PackedFloat32Array(); var out := PackedVector3Array(); var ready_ := false; var last := Transform3D(); var was_at := Vector3.ZERO; var bar := []; var seat := Basis.IDENTITY; var thick_out := PackedFloat32Array(); var rim := PackedFloat32Array()
	var data := {}; var test := {"new": 0.0, "old": 0.0, "new_n": 0, "old_n": 0, "frames": 0}; var tw := []; var thick := []
	func about(s: Skeleton3D, B: Dictionary, d: Dictionary) -> void:
		sk = s; data = d; NR = d.rows; NC = d.cols; pel = B.pelvis; var g := s.get_bone_global_rest(pel).affine_inverse(); var mid := Vector3.ZERO
		for r in NR: for c in NC: var b: int = B["vay_%02d_%02d" % [r, c]]; ids.append(b); off.append(g * s.get_bone_global_rest(b)); mid += s.get_bone_global_rest(b).origin / (NR * NC)
		for l in "lr":
			var a: Vector3 = s.get_bone_global_rest(B[l + "Thigh"]).origin; var k: Vector3 = s.get_bone_global_rest(B[l + "Shin"]).origin; var th: Array = d.thick[l]; var full := []; for x in th: full.append(float(x) if x != null else 0.118)
			thick.append(full); legs.append([B[l + "Thigh"], B[l + "Shin"], s.get_bone_global_rest(B[l + "Thigh"]).basis.inverse(), a]); var rm := PackedFloat32Array()
			for i in NR * NC:      # as thick as the leg and the cloth inward of this point; never more than there is room for when he stands
				var q := s.get_bone_global_rest(ids[i]).origin; var u := clampf((q - a).dot(k - a) / (k - a).length_squared(), 0, 1); rm.append(minf(full[int(u * 5)] * lerpf(0.78, 1.0, clampf(u / 0.35, 0, 1)) + float(d.inner[i / NC][i % NC]) + 0.004, q.distance_to(a + (k - a) * u)))
			room.append(rm)
		for i in NR * NC:
			var q := s.get_bone_global_rest(ids[i]).origin; var n := q - mid; n.y = 0; out.append(n.normalized()); down.append(off[i].origin.distance_to(off[i - NC].origin) if i >= NC else 0.0); side.append(off[i].origin.distance_to(off[i - i % NC + (i % NC + 1) % NC].origin))
		var ha := s.get_bone_global_rest(B.lThigh).origin; var hb := s.get_bone_global_rest(B.rThigh).origin
		for i in NR * NC: var q := s.get_bone_global_rest(ids[i]).origin; rim.append(minf(0.155, q.distance_to(ha + (hb - ha) * clampf((q - ha).dot(hb - ha) / (hb - ha).length_squared(), 0, 1))))
		for i in NR * NC: thick_out.append(0.034 + (maxf(0.0, float(d.outer[i / NC][i % NC]) - 0.026) if d.has("outer") else 0.0))      # plates on the skirt stand out: more room under the scabbard
		for l in 2: legs[l].append(B["lr"[l] + "Foot"])
		p.resize(NR * NC); o.resize(NR * NC)
	func _push(q: Vector3, i: int, C: Array) -> Vector3:
		for l in 2:
			var c: Array = C[l]; var ab: Vector3 = c[1] - c[0]; var k := clampf((q - c[0]).dot(ab) / ab.length_squared(), 0, 1); var m: Vector3 = c[0] + ab * k; var d := q - m; var r: float = room[l][i]; if d.length() >= r: continue
			var n: Vector3 = c[2] * out[i]; n = (n - ab * n.dot(ab) / ab.length_squared()).normalized(); var ax := d - ab * d.dot(ab) / ab.length_squared(); var h := ax.dot(n)
			if h < 0.0: ax -= n * (h - 0.02)      # it came through: back out by the side it belongs to
			q = m + ax.normalized() * r
		for l in 2:      # the calves, when he kneels or sits on them
			var c: Array = C[l]; var ab: Vector3 = c[3] - c[1]; var k := clampf((q - c[1]).dot(ab) / ab.length_squared(), 0, 1); var d: Vector3 = q - (c[1] + ab * k); var dl := d.length(); if dl < 0.092 and dl > 1e-5: q += d * (0.092 / dl - 1.0)
		var sa: Vector3 = C[1][0] - C[0][0]; var sm: Vector3 = C[0][0] + sa * clampf((q - C[0][0]).dot(sa) / sa.length_squared(), 0, 1); var sd := q - sm; var so: Vector3 = seat * out[i]; var sh := sd.dot(so)      # and the seat
		if sd.length() < rim[i]:
			if sh < 0.0: sd -= so * (sh - 0.02)
			q = sm + sd.normalized() * rim[i]
		for z in range(0, bar.size(), 2):      # it lies under the scabbard, not over it
			var bb: Vector3 = bar[z + 1] - bar[z]; var bm: Vector3 = bar[z] + bb * clampf((q - bar[z]).dot(bb) / bb.length_squared(), 0, 1); var bd := q - bm; var bo: Vector3 = seat * out[i]; var bh := bd.dot(bo); var flat := bd - bo * bh
			if flat.length() < 0.05 and bh > -thick_out[i] and bh < 0.09: q -= bo * (bh + thick_out[i])
		if q.y < 0.014: q.y = 0.014
		return q
	var seen := Transform3D.IDENTITY
	func step(dt: float) -> void:
		seen = sk.get_bone_global_pose(pel)
		var G := sk.get_bone_global_pose(pel); var W := sk.global_transform      # all in the skeleton's room, so that running does not leave it behind; a part of the way back is given to it as wind
		if not ready_: ready_ = true; last = W; was_at = G.origin; for i in NR * NC: p[i] = G * off[i].origin; o[i] = p[i]
		var back := (W.affine_inverse().basis * (W.origin - last.origin)); last = W; var hop := G.origin - was_at; was_at = G.origin
		if hop.length() > 0.12: back = Vector3.ZERO; for i in NR * NC: p[i] += hop; o[i] += hop      # one motion ends elsewhere than the next begins: the skirt goes along
		var C := []; for l in legs: C.append([sk.get_bone_global_pose(l[0]).origin, sk.get_bone_global_pose(l[1]).origin, sk.get_bone_global_pose(l[0]).basis * l[2], sk.get_bone_global_pose(l[4]).origin])
		seat = G.basis * sk.get_bone_global_rest(pel).basis.inverse()
		var g := W.basis.inverse() * Vector3(0, -9.8, 0); var h := dt * 0.5; var T := PackedVector3Array()      # where each point would like to be: hanging from the hips, or, on the side to which a thigh is lifted, lying along that thigh
		var pr := sk.get_bone_global_rest(pel); var P0 := G.basis * pr.basis.inverse()
		for i in NR * NC:
			var w := G * off[i].origin; var q := pr * off[i].origin; var gl := smoothstep(-0.07, 0.07, q.x); var add := Vector3.ZERO
			for l in 2:
				var c: Array = C[l]; var dir: Vector3 = P0.inverse() * (c[1] - c[0]).normalized(); var hd := Vector3(dir.x, 0, dir.z); var k: float = [0.0, 0.40, 0.80, 0.97, 1.0, 1.0][mini(i / NC, 5)] * (gl if l == 0 else 1.0 - gl) * clampf(0.12 + 1.3 * out[i].dot(hd.normalized()) * minf(hd.length() * 4.0, 1.0), 0.0, 1.0)
				add += (c[0] + c[2] * (q - legs[l][3]) - w) * k
			T.append(w + add)
		for sub in 2:
			for i in NR * NC:
				var w := T[i]; var r := i / NC
				if r == 0: p[i] = w; o[i] = w; continue
				var v := (p[i] - o[i]) * 0.90; o[i] = p[i]; p[i] += v.limit_length(0.05) + g * h * h * 0.5 - back.limit_length(0.12) * 0.012 * r; p[i] = p[i].lerp(w, [1.0, 0.50, 0.30, 0.24, 0.20, 0.18][mini(r, 5)])
			for it in 5:
				for i in range(NC, NR * NC):
					var d := p[i] - p[i - NC]; var l := maxf(d.length(), 1e-5); var e := d * (1.0 - down[i] / l); if i < 2 * NC: p[i] -= e
					else: p[i] -= e * 0.6; p[i - NC] += e * 0.4
					var j := i - i % NC + (i % NC + 1) % NC; var d2 := p[j] - p[i]; var l2 := maxf(d2.length(), 1e-5); var want := clampf(l2, side[i] * 0.75, side[i] * 1.18); var e2 := d2 * (0.5 * (1.0 - want / l2)); p[i] += e2; p[j] -= e2      # pleats: it may widen
				for i in range(NC, NR * NC):
					p[i] = _push(p[i], i, C); var up := (p[i] - p[i % NC]).dot(G.basis.y.normalized()) ; if up > 0.0: p[i] -= G.basis.y.normalized() * up      # it never folds up over the belt
		var D := PackedVector3Array()      # what pushes at one place pushes round it too: no crumpled bits
		for i in NR * NC: D.append(p[i] - T[i])
		for it in SOFT:
			var E := D.duplicate()
			for i in range(NC, NR * NC):
				var j := i - i % NC; var a := D[j + (i + 1) % NC]; var b := D[j + (i + NC - 1) % NC]; var c := D[i - NC]; var e := D[i + NC] if i + NC < NR * NC else D[i]
				E[i] = D[i] * 0.4 + (a + b) * 0.2 + (c + e) * 0.1
			for i in range(NC, NR * NC): E[i] = _push(T[i] + E[i], i, C) - T[i]      # and it stays out of the legs
			D = E
		var S := PackedVector3Array(); for i in NR * NC: S.append(T[i] + D[i])
		var inv := G.affine_inverse(); var P := PackedVector3Array(); for i in NR * NC: P.append(inv * S[i])
		for i in NR * NC:      # each bone lies along the cloth: down it and round it
			var up := i - NC if i >= NC else i; var dn := i + NC if i + NC < NR * NC else i; var a := i - i % NC + (i % NC + 1) % NC; var b := i - i % NC + (i % NC + NC - 1) % NC
			var f0 := _face(off[dn].origin - off[up].origin, off[a].origin - off[b].origin); var f1 := _face(P[dn] - P[up], P[a] - P[b]); sk.set_bone_pose_position(ids[i], P[i]); sk.set_bone_pose_rotation(ids[i], (f1 * f0.inverse() * off[i].basis).get_rotation_quaternion())
	func _face(y: Vector3, x: Vector3) -> Basis: y = y.normalized(); x = (x - y * x.dot(y)).normalized(); return Basis(x, y, x.cross(y))
	func measure() -> void:      # points of the cloth: how deep in the thighs, now and as it was bound before
		if tw.is_empty():
			var pr := sk.get_bone_global_rest(pel); var y0: float = data.ring[0][0][1]; var y1: float = data.ring[NR - 1][0][1]; var c0 := Vector3.ZERO; for c in NC: c0 += Vector3(data.ring[0][c][0], 0, data.ring[0][c][2]) / NC
			for k in data.test.size():
				var q := Vector3(data.test[k][0], data.test[k][1], data.test[k][2]); var r := clampf((y0 - q.y) / (y0 - y1) * (NR - 1), 0, NR - 1.001); var a := fposmod(atan2(q.x - c0.x, q.z - c0.z), TAU) / TAU * NC; var r0 := int(r); var a0 := int(a) % NC; var a1 := (a0 + 1) % NC; var fr := r - r0; var fa := a - floorf(a); var L := []
				for z in [[r0 * NC + a0, (1 - fr) * (1 - fa)], [r0 * NC + a1, (1 - fr) * fa], [(r0 + 1) * NC + a0, fr * (1 - fa)], [(r0 + 1) * NC + a1, fr * fa]]: L.append([ids[z[0]], z[1], sk.get_bone_global_rest(ids[z[0]]).affine_inverse() * q])
				var O := [[legs[0][0], data.test_l[k]], [legs[1][0], data.test_r[k]], [pel, 1.0 - data.test_l[k] - data.test_r[k]]].map(func(z): return [z[0], z[1], sk.get_bone_global_rest(z[0]).affine_inverse() * q])
				var free_ := []; for l in 2: var A := sk.get_bone_global_rest(legs[l][0]).origin; var K := sk.get_bone_global_rest(legs[l][1]).origin; var u := clampf((q - A).dot(K - A) / (K - A).length_squared(), 0, 1); free_.append(minf(thick[l][int(u * 5)] - 0.004, q.distance_to(A + (K - A) * u)))
				tw.append([L, O, free_])
		test.frames += 1; var X := {}
		for q in tw:
			for w in 2:
				var at := Vector3.ZERO
				for z in q[w]:
					if not X.has(z[0]): X[z[0]] = sk.get_bone_global_pose(z[0])
					at += X[z[0]] * z[2] * z[1]
				for l in 2:
					var A := sk.get_bone_global_pose(legs[l][0]).origin; var K := sk.get_bone_global_pose(legs[l][1]).origin; var u := (at - A).dot(K - A) / (K - A).length_squared(); if u < 0.1 or u > 1: continue
					var dep: float = q[2][l] - at.distance_to(A + (K - A) * u); var nm: String = ["new", "old"][w]; if dep > 0.008: if dep > test[nm]: test[nm + "_at"] = "leg %d along %.2f height %.2f" % [l, u, at.y]
					if dep > 0.008: test[nm] = maxf(test[nm], dep); test[nm + "_n"] += 1
