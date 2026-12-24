class_name Actor
extends Node3D
## A living body: bones, skin, blended moves, cloth and hair that swing, eyes that blink and a head that turns to look.
## Actor.make("cai"), Actor.make("soi", 3). Then: pace (metres a second), play("thrust"), hold("talk"), die(), look_to(node).

signal struck(move: String)      ## the moment a blow lands
signal finished(move: String)

const DIR := "res://nhan-vat/"
const LOD := 0.4                 # below 1 the fine meshes thin out sooner: from the camp's camera nobody sees 190 000 triangles
static var store := {}           # bodies already read
static var lights := {}          # their light meshes
static var frugal := true        # far and unseen bodies move less often
static var sheer_shader: Shader; static var skin_shader: Shader; static var deep_shader: Shader; static var burn_shader: Shader; static var near_shader: Shader
const NEAR := 9.5                # metres from the camera: nearer than this it wears its fine mesh, farther the light one (nan/xa.gd)
var body: Body; var skel := Skeleton3D.new(); var skin := MeshInstance3D.new(); var kit: MeshInstance3D; var mat: ShaderMaterial; var deep: ShaderMaterial; var player := AnimationPlayer.new(); var tree := AnimationTree.new()
var looks := {}; var worn := {}; var hung := {}; var stance := ""; var goers: Array[AnimationNodeAnimation] = []
var stride: Stride; var limber: Limber; var alert := 1.0; var slope := 0.0; var pace := 0.0; var id := ""; var variant := -1; var dead := false; var acting := ""; var act_left := 0.0; var held := ""; var held_k := 0.0; var gait := 0.0; var slot := 0; var marks: Array[float] = []; var act_t := 0.0; var act_rate := 1.0; var heard := false      # heard: its steps are listened to (stir.gd), so also behind the picture it moves every third frame
var look: LookAtModifier3D; var springs: SpringBoneSimulator3D; var mane: SpringBoneSimulator3D; var hems: Array[Hem] = []; var gaze := Vector2.ZERO; var gaze_to := Vector2.ZERO; var blink := 0.0; var next_blink := 1.0; var next_gaze := 0.5; var lids := PackedInt32Array(); var eyes := PackedInt32Array(); var under := []; var flash := 0.0; var rng := RandomNumberGenerator.new(); var tempo := 1.0; var size := 1.0; var orbit := -1; var clock := 0.0; var lamps: Array[OmniLight3D] = []; var face := Marker3D.new(); var seen: VisibleOnScreenNotifier3D; var thrift := 0; var look_in := 0.0; var saved := 0.0; var tick := 0; var light: ArrayMesh; var paced := false; var close := false; var due := 0.0; var since := 0.0

static func read(name_: String) -> Body:
	if not store.has(name_): store[name_] = load(DIR + name_ + ".res")
	return store[name_]

static func make(id_: String, variant_ := -1, looks := {}) -> Actor:
	var a := Actor.new(); a.id = id_; a.variant = variant_; a.looks = looks; a.body = read(id_); a._bones(); a._skin(looks); a._moves(); a._loose(); return a

func _bones() -> void:
	skel.name = "Bones"; add_child(skel); skel.modifier_callback_mode_process = Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_IDLE
	for i in body.bones.size(): skel.add_bone(body.bones[i]); skel.set_bone_parent(i, body.parents[i]); skel.set_bone_rest(i, Transform3D(Basis.IDENTITY, body.offsets[i]))
	skel.reset_bone_poses(); face.position.y = float(body.meta.get("tall", 1.6)) * 0.92; add_child(face)
	for n in ["lidL", "lidR"]: lids.append(skel.find_bone(n))
	for n in ["eyeL", "eyeR"]: eyes.append(skel.find_bone(n))
	for i in 2:   # the lower lid hangs on the upper one, as in Rigify; it must not blink with it. under: bone, way from the middle of the eye, way from its parent
		var b := skel.find_bone(["lid_B_L", "lid_B_R"][i]); var d := Vector3.ZERO; var q := b
		while q >= 0 and q != lids[i]: d += body.offsets[q]; q = skel.get_bone_parent(q)
		under.append([b, d, body.offsets[b]] if b >= 0 and q >= 0 else [])
	orbit = skel.find_bone("orbit")

func _skin(looks: Dictionary) -> void:
	if skin_shader == null: skin_shader = load("res://shaders/actor.gdshader"); sheer_shader = load("res://shaders/actor_sheer.gdshader"); deep_shader = load("res://shaders/actor_deep.gdshader"); burn_shader = load("res://shaders/actor_burns.gdshader"); near_shader = load("res://shaders/actor_near.gdshader")
	var all: Dictionary = body.meta.get("looks", {}).duplicate(); var clan: Body = null
	if variant >= 0: clan = read("%s-%02d" % [id, variant]); all.merge(clan.meta.looks, true); size = clan.meta.size; skel.scale = Vector3.ONE * size
	all.merge(looks, true)
	mat = ShaderMaterial.new(); mat.shader = sheer_shader if body.meta.get("sheer", false) else skin_shader; var pal := PackedColorArray(); pal.resize(16); pal.fill(Color.WHITE); var p: Dictionary = body.meta.get("pal", {}); var q: Dictionary = p.duplicate(); q.merge(all.get("pal", {}), true)
	for k in q: pal[int(k)] = Color(q[k])
	var v := PackedVector3Array(); for c in pal: v.append(Vector3(c.r, c.g, c.b))
	mat.set_shader_parameter("pal", v); if body.meta.has("mem") or id == "phu_09": mat.set_shader_parameter("wild", 1.0)
	for k in all: if k != "pal": mat.set_shader_parameter(k, Vector3(Color(all[k]).r, Color(all[k]).g, Color(all[k]).b) if all[k] is String else all[k])
	if body.meta.has("face_map"): mat.set_shader_parameter("face_map", load(DIR + String(body.meta.face_map))); mat.set_shader_parameter("face_on", 1.0)
	if body.meta.has("face_bump"): mat.set_shader_parameter("face_bump", load(DIR + String(body.meta.face_bump)))
	light = _light_mesh(); close = light == null; if close and mat.shader == skin_shader: mat.shader = near_shader
	_wear(skin, light if light else body.mesh)
	if clan: kit = MeshInstance3D.new(); _wear(kit, clan.mesh)
	for l in body.meta.get("lights", []):   # a lantern, a burning skull: light that falls on the ground around
		var at := BoneAttachment3D.new(); at.bone_name = l.bone; skel.add_child(at); var o := OmniLight3D.new(); at.add_child(o); o.position = Vector3(l.off[0], l.off[1], l.off[2]); o.light_color = pal[int(String(l.col).trim_prefix("slot"))] if String(l.col).begins_with("slot") else Color(l.col); o.omni_range = l.range; o.light_energy = l.power; o.set_meta("power", float(l.power)); o.distance_fade_enabled = true; o.distance_fade_begin = 14; o.distance_fade_length = 6; lamps.append(o)

func _hide() -> Skin:
	if hide_ == null: hide_ = skel.create_skin_from_rest_transforms()
	return hide_
var hide_: Skin      # one for all that is drawn on this skeleton: each of its own would have every bone told to the renderer once more
func _wear(m: MeshInstance3D, mesh: Mesh) -> void: m.mesh = mesh; m.material_override = cover(); skel.add_child(m); m.skeleton = NodePath(".."); m.skin = _hide(); m.extra_cull_margin = 0.6; m.lod_bias = float(body.meta.get("bias", LOD))      # one who is filmed from near keeps his fine lines

## Clothes: a mesh on the same bones, and what they replace is no longer drawn. "" takes them off.
func dress(place: String, id_: String, forge := 1) -> void:
	if worn.has(place): worn[place].queue_free(); worn.erase(place)
	if id_ != "":
		var b := Thing.read(id_); var m := MeshInstance3D.new(); _wear(m, b.mesh); m.material_override = Thing.paint(b, Thing.POWER[clampi(forge, 0, 3)]); m.set_meta("hide", int(b.meta.get("hide", 0))); worn[place] = m; m.set_instance_shader_parameter("weather", sent_)
	var h := 0
	for q in worn: h |= int(worn[q].get_meta("hide", 0))
	mat.set_shader_parameter("hide", h)

## Something stiff at a bone: a weapon in the fist, a shield on the arm, a charm at the belt.
func hang(place: String, bone: String, t: Node3D, at := Transform3D.IDENTITY) -> void:
	if hung.has(place): hung[place].queue_free(); hung.erase(place)
	if t == null: return
	var b := BoneAttachment3D.new(); b.bone_name = bone; skel.add_child(b); b.add_child(t); t.transform = at; hung[place] = b

func _light_mesh() -> ArrayMesh:   # the light mesh, if there is one made from just this body
	if not lights.has(id): var f := DIR + "xa/%s.res" % id; var m: ArrayMesh = load(f) if ResourceLoader.exists(f) else null; lights[id] = m if m and body.mesh and m.get_meta("of", 0) == body.mesh.surface_get_array_len(0) else null
	return lights[id]

func cover() -> Material:   # a see-through body is laid down twice: first its depth, then its light
	if mat.shader != sheer_shader: return mat
	if deep == null: deep = ShaderMaterial.new(); deep.shader = deep_shader; deep.next_pass = mat; mat.render_priority = 1
	return deep

func _anim(n: String) -> AnimationNodeAnimation: var a := AnimationNodeAnimation.new(); a.animation = n; return a

## Standing and going bent low lie beside the upright ones, so that he sinks into it and rises out of it (bow_ 0..1).
var bow_ := 0.0; var bends_: Array[AnimationNodeAnimation] = []
func _bent(b: AnimationNodeBlendTree) -> String:
	if not player.has_animation("sneak"): return "go"
	bends_ = [_anim("crouch" if player.has_animation("crouch") else "sneak"), _anim("sneak")]; var line := AnimationNodeBlendSpace1D.new(); line.min_space = 0; line.max_space = 2; line.sync = true
	for i in 2: line.add_blend_point(bends_[i], i, -1, "ab"[i])
	b.add_node("go_low", line); b.add_node("bow", AnimationNodeBlend2.new()); b.connect_node("bow", 0, "go"); b.connect_node("bow", 1, "go_low"); return "bow"

func _moves() -> void:
	add_child(player); player.root_node = NodePath(".."); player.add_animation_library("", body.moves); rng.randomize(); next_blink = rng.randf_range(0.4, 4)
	var b := AnimationNodeBlendTree.new(); var line := AnimationNodeBlendSpace1D.new(); line.min_space = 0; line.max_space = 2; line.sync = true; goers = [_anim("idle"), _anim("walk" if player.has_animation("walk") else "idle"), _anim("run" if player.has_animation("run") else ("walk" if player.has_animation("walk") else "idle"))]
	for i in 3: line.add_blend_point(goers[i], i, -1, "abc"[i])
	b.add_node("go", line); b.add_node("tempo", AnimationNodeTimeScale.new()); b.connect_node("tempo", 0, _bent(b)); b.add_node("still", _anim("idle")); b.add_node("still_seek", AnimationNodeTimeSeek.new()); b.connect_node("still_seek", 0, "still"); b.add_node("hold", AnimationNodeBlend2.new()); b.connect_node("hold", 0, "tempo"); b.connect_node("hold", 1, "still_seek"); var last := "hold"
	for i in 2:   # two places for blows, so that one flows into the next
		var o := AnimationNodeOneShot.new(); o.fadein_time = 0.12 if body.meta.has("mem") else 0.09; o.fadeout_time = 0.24 if body.meta.has("mem") else 0.16; b.add_node("a%d" % i, _anim("idle")); b.add_node("s%d" % i, AnimationNodeTimeScale.new()); b.connect_node("s%d" % i, 0, "a%d" % i); b.add_node("o%d" % i, o); b.connect_node("o%d" % i, 0, last); b.connect_node("o%d" % i, 1, "s%d" % i); last = "o%d" % i
	b.connect_node("output", 0, last); tree.tree_root = b; tree.anim_player = NodePath("../" + String(player.name)); add_child(tree); tree.anim_player = tree.get_path_to(player) if is_inside_tree() else NodePath("../" + String(player.name)); tree.active = true; tree.set("parameters/tempo/scale", 1.0); tempo = rng.randf_range(0.92, 1.08)

func _loose() -> void:   # what looks and what swings
	if skel.find_bone("head") >= 0 and body.meta.get("looks_at", true):
		look = LookAtModifier3D.new(); look.bone = skel.find_bone("head"); look.bone_name = "head"; look.forward_axis = SkeletonModifier3D.BONE_AXIS_PLUS_Z; look.primary_rotation_axis = Vector3.AXIS_Y; look.use_secondary_rotation = true; look.use_angle_limitation = true; look.symmetry_limitation = true; look.primary_limit_angle = deg_to_rad(130); look.secondary_limit_angle = deg_to_rad(60); look.relative = true; look.duration = 0.45; look.transition_type = Tween.TRANS_SINE; look.ease_type = Tween.EASE_IN_OUT; look.influence = 0.0; skel.add_child(look)
	if body.meta.has("mem") or id.begins_with("phu_"): limber = Limber.new().about(self); skel.add_child(limber)
	if body.springs.is_empty(): return
	var skirt := body.springs.filter(func(q): return q.get("kind", "") == "skirt")
	if skirt: hems.append(Hem.new().about(skel, skirt)); skel.add_child(hems[0])
	springs = SpringBoneSimulator3D.new(); skel.add_child(springs); _guard(springs)
	_swing(springs, body.springs.filter(func(q): return q.get("kind", "") != "hair"))
	if skirt: hems.append(Hem.new().about(skel, skirt)); hems[1].before = hems[0]; skel.add_child(hems[1])
	var locks := body.springs.filter(func(q): return q.get("kind", "") == "hair")      # hair has a swing of its own: the wind blows into it
	if locks: mane = SpringBoneSimulator3D.new(); skel.add_child(mane); _guard(mane); _swing(mane, locks)

## His feet stay where he sets them (tread.gd). For people: it goes before the cloth, which the legs push.
var tread: Tread; var runs := false
func treads() -> void:
	if tread: return
	var t := Tread.new().about(self); if t.legs.is_empty(): t.free(); return
	tread = t; skel.add_child(t); if hems: skel.move_child(t, hems[0].get_index())
	elif springs: skel.move_child(t, springs.get_index())

func _guard(to: SpringBoneSimulator3D) -> void:
	for q in body.shields:
		var c := SpringBoneCollisionCapsule3D.new(); to.add_child(c); var a := Vector3(q.a[0], q.a[1], q.a[2]); var e := Vector3(q.b[0], q.b[1], q.b[2]); c.radius = q.r; c.height = a.distance_to(e) + 2 * q.r; c.bone_name = q.bone; c.bone = skel.find_bone(q.bone); var y := (e - a).normalized() if a.distance_to(e) > 0.001 else Vector3.UP; c.position_offset = (a + e) / 2; c.rotation_offset = Quaternion(Vector3.UP, y) if absf(y.y) < 0.999 else Quaternion.IDENTITY

func _swing(on: SpringBoneSimulator3D, all: Array) -> void:
	on.setting_count = all.size()
	for i in all.size():
		var q: Dictionary = all[i]; if String(q.root).begins_with("flow"): q = q.duplicate(); q.stiff = 0.18; q.grav = 1.7; q.drag = 0.5      # the clans' cloaks hang down, however far the creature bends; stiffer ones stood out behind it like a board
		on.set_root_bone_name(i, q.root); on.set_end_bone_name(i, q.end); on.set_extend_end_bone(i, true); var t := Vector3(q.tip[0], q.tip[1], q.tip[2]); on.set_end_bone_length(i, maxf(t.length(), 0.02)); on.set_end_bone_direction(i, _axis(t)); on.set_stiffness(i, q.stiff); on.set_drag(i, q.drag); on.set_gravity(i, q.grav); on.set_radius(i, q.r); on.set_enable_all_child_collisions(i, q.get("kind", "") in ["cape", "scarf", "hair"])

## His loose cloth lies on the ground, and hangs over the back of a chair instead of passing through it. back: how far behind his feet the back of the chair is (0: none), high: its height. off() takes both away.
var props_: Array[Node3D] = []
func rests(back := 0.0, high := 0.0) -> void:
	off()
	if springs == null: return
	var g := SpringBoneCollisionPlane3D.new(); g.position_offset = Vector3(0, 0.012, 0); props_.append(g)
	if back > 0:
		for i in 5: var c := SpringBoneCollisionCapsule3D.new(); c.radius = 0.075; c.height = high; c.position_offset = Vector3((i - 2) * 0.115, high * 0.5, -back - 0.035); props_.append(c)
		for y in [high, high - 0.12]: var c := SpringBoneCollisionCapsule3D.new(); c.radius = 0.07; c.height = 0.56; c.position_offset = Vector3(0, y - 0.03, -back - 0.045); c.rotation_offset = Quaternion(Vector3.BACK, PI / 2); props_.append(c)
	for q in props_.duplicate():
		springs.add_child(q)
		if mane: var o: Node3D = q.duplicate(); mane.add_child(o); props_.append(o)
	var loose := body.springs.filter(func(q): return q.get("kind", "") != "hair")
	for i in loose.size(): if not loose[i].get("kind", "") in ["cape", "scarf"]: springs.set_collision_count(i, 1); springs.set_collision_path(i, 0, springs.get_path_to(g))      # chains, strings and rags lie on the ground too
func off() -> void:
	if springs and props_:
		var loose := body.springs.filter(func(q): return q.get("kind", "") != "hair")
		for i in loose.size(): if not loose[i].get("kind", "") in ["cape", "scarf"]: springs.set_collision_count(i, 0)
	for q in props_: q.queue_free()
	props_.clear()

func _axis(t: Vector3) -> int: var i := t.abs().max_axis_index(); return i * 2 + (0 if t[i] > 0 else 1)

## The way he carries himself with this weapon: "kiem", "nang", "dao", "cung", or "" for the spear and the staff.
func clip(n: String) -> String: var m := n + "_" + stance; return m if stance != "" and player.has_animation(m) else n
func length_of(n: String) -> float: return player.get_animation(clip(n)).length
func mark_of(n: String, m := "strike") -> float: var an := player.get_animation(clip(n)); return an.get_marker_time(m) if an.has_marker(m) else an.length * 0.4

## Bent low: another way to stand and to walk, if this body has them.
var low := false
func bend(on: bool) -> void: low = on and player.has_animation("sneak"); take_stance(stance)
func walk_() -> String: return "sneak" if low else "walk"
func take_stance(s: String) -> void:
	stance = s
	for i in 3: goers[i].animation = clip(["idle", "walk", "run"][i])
	for i in bends_.size(): bends_[i].animation = clip(["crouch" if player.has_animation("crouch") else "sneak", "sneak"][i])
	if held != "": tree.tree_root.get_node("still").animation = clip(held)

func speed_of(n: String) -> float: return float(body.meta.get("speed", {}).get(n, 1.3)) * size

func play(n: String, rate := 1.0) -> void:   # a blow, a gesture: once, over what goes on
	if dead or not player.has_animation(clip(n)): return
	slot = 1 - slot; var b: AnimationNodeBlendTree = tree.tree_root; b.get_node("a%d" % slot).animation = clip(n); tree.set("parameters/s%d/scale" % slot, rate); tree.set("parameters/o%d/request" % slot, AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE)
	if slot == 0: tree.set("parameters/o1/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FADE_OUT)
	var an := player.get_animation(clip(n)); acting = n; act_left = an.length / rate; act_t = 0.0; act_rate = rate; marks.clear()
	for q in ["strike", "strike2", "strike3", "strike4"]:
		if an.has_marker(q): marks.append(an.get_marker_time(q))

## Takes up a move in the middle, as another body has left it. Call it once he stands in the world.
func play_from(n: String, t: float, rate := 1.0) -> void: play(n, rate); if acting == n and t > 0.0: tree.advance(t / rate); act_t = t; act_left = maxf(act_left - t / rate, 0.0); marks = marks.filter(func(m): return m > t)
func stop() -> void: acting = ""; marks.clear(); tree.set("parameters/o%d/request" % slot, AnimationNodeOneShot.ONE_SHOT_REQUEST_FADE_OUT)      # the gesture ends here

func hold(n: String, fade := 0.3) -> void:   # a state that lasts: "talk", "work"; "" goes back
	if dead: return
	if n != "" and player.has_animation(n): tree.tree_root.get_node("still").animation = clip(n); tree.set("parameters/still_seek/seek_request", 0.0)
	held = n if player.has_animation(n) else ""; create_tween().tween_property(self, "held_k", 1.0 if held != "" else 0.0, fade)

func hurt() -> void: flash = 1.0; play("hit")

func die(burn := true) -> void:
	if dead: return
	var how := "die_tay" if get_meta("weapon", "-") == "" and player.has_animation("die_tay") else "die"      # with nothing in his hand he falls otherwise
	hold(how, 0.14); dead = true; rests(); pace = 0; acting = ""
	for i in 2: tree.set("parameters/o%d/request" % i, AnimationNodeOneShot.ONE_SHOT_REQUEST_FADE_OUT)
	if look: look.influence = 0
	if burn: var t := create_tween(); t.tween_interval(length_of(how) + 0.7); t.tween_method(func(x: float): _gone(x), 0.0, 1.0, 1.3)

func _gone(x: float) -> void:
	if x > 0 and mat.shader in [skin_shader, near_shader]: mat.shader = burn_shader
	mat.set_shader_parameter("gone", x)
	for q in worn: Thing.fade(worn[q].material_override, x)
	for q in hung: for t in hung[q].get_children(): if t is Thing: Thing.fade(t.mat, x)
	if deep: deep.set_shader_parameter("gone", x)
	for o in lamps: o.light_energy = float(o.get_meta("power")) * (1.0 - x)

## up: he gets to his feet from where he lies (if this body can). Gives how long that takes.
func rise(up := false) -> float:
	dead = false; _gone(0.0); if mat.shader == burn_shader: mat.shader = near_shader if close else skin_shader
	var n := "dung_day_tay" if held == "die_tay" else "dung_day"; up = up and held != "" and player.has_animation(n); hold("", 0.4)
	if not up: off(); return 0.0
	play(n); var long := length_of(n); create_tween().tween_callback(func(): if not dead: off()).set_delay(long); return long

func look_to(who: Node3D, k := 0.8) -> void:
	if look == null: return
	if who: look.target_node = look.get_path_to((who as Actor).face if who is Actor else who)
	create_tween().tween_property(look, "influence", k if who else 0.0, 0.5)

## Moves in which he lies on his own cloak (meta.nam): it is posed in the move itself, between his back and the ground there is no room for it to swing.
func _pinned() -> bool: return not dead and (acting in body.meta.get("nam", []) or held in body.meta.get("nam", []))
func settle() -> void:   # after a leap to another place: cloth and hair start anew from there
	if springs: springs.reset()
	if mane: mane.reset()
	if tread: tread.reset()

## Far away or out of sight a body costs less: 0 all, 1 cloth and hair stand still, 2 it moves every third frame, 3 every tenth.
func _judge(dt: float) -> void:
	look_in -= dt
	if look_in < 0:
		look_in = randf_range(0.25, 0.35); var c := get_viewport().get_camera_3d(); var d := c.global_position.distance_to(global_position) if c else 0.0; var n := 0 if not frugal else (2 if heard and d < 40 else 3) if seen and not seen.is_on_screen() else 2 if d > 34 else 1 if d > 22 else 0
		if light and close != (d < float(body.meta.get("near", NEAR)) + (1.0 if close else 0.0)):
			close = not close; skin.mesh = body.mesh if close else light
			if mat.shader == (skin_shader if close else near_shader): mat.shader = near_shader if close else skin_shader
		if n != thrift:
			thrift = n; if not paced: tree.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL if n > 1 else AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_IDLE
			if limber: limber.active = n < 2
			if tread: tread.active = n < 2
			if springs: springs.active = n == 0 and not _pinned()
			if mane: mane.active = n == 0
			for h in hems: h.active = n == 0

func _spare(dt: float) -> void:
	_judge(dt)
	if thrift > 1:
		saved += dt; tick += 1
		if tick % (3 if thrift == 2 else 10) == 0: tree.advance(saved); saved = 0.0

func _ready() -> void:
	var t := float(body.meta.get("tall", 1.6)) * size; seen = VisibleOnScreenNotifier3D.new(); seen.aabb = AABB(Vector3(-t, -0.3, -t), Vector3(2 * t, 1.6 * t + 0.3, 2 * t)); add_child(seen); tick = randi() % 10; seen.screen_entered.connect(func(): look_in = 0.0)   # whoever comes into sight moves in full at once

## Creatures and people step sixty times a second, however many pictures there are: their feet are moved by the game's own sixty steps, so more would show nothing new.
## Between two steps neither bones nor cloth nor the points of the mesh are reckoned again. The hero, whom everybody watches, moves in every picture.
func steady() -> void: paced = true; tree.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; skel.modifier_callback_mode_process = Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_MANUAL; due = randf(); _beside()

## From here on its bones are moved on whichever core is free (mover.gd). threads=0 on the command line: all on one core, as it was, to compare.
var mover: Mover; var unread := true; static var beside := not "threads=0" in OS.get_cmdline_user_args()
func _beside() -> void:
	if not beside or mover: return
	remove_child(tree); tree.root_node = NodePath("../.."); tree.anim_player = NodePath("../../" + String(player.name)); skel.add_child(tree)
	mover = Mover.new(); mover.tree = tree; mover.skel = skel; skel.add_child(mover); skel.process_thread_group = Node.PROCESS_THREAD_GROUP_SUB_THREAD; skel.process_thread_group_order = 1      # after everybody has said how he moves in this very picture
	tree.caches_cleared.connect(func(): unread = true)      # to look up which track moves which bone it must ask nodes outside: that one step is done here, not beside the game

func _process(dt: float) -> void:
	dt = minf(dt, 0.05)
	if not paced: live(dt); _spare(dt); return
	saved += dt; since += dt; due += dt * 60.0
	if due < 1.0: return
	due = minf(due - 1.0, 1.0); live(since); _judge(since); since = 0.0; tick += 1
	if thrift < 2 or tick % (3 if thrift == 2 else 10) == 0:
		_small(saved)
		if mover and not unread: mover.owed += saved
		else: unread = false; tree.advance(saved); skel.advance(saved)
		saved = 0.0

## Wind takes what hangs loose; rain and wading make him dark and heavy, snow lies on him until he shakes it off by walking or fighting.
var soak := 0.0; var line_ := 0.0; var white := 0.0; var sent_ := Vector3.ZERO; var phase_ := randf() * TAU; var gone_ := 0.0; var foot_ := 1.0; var feel := true
func _weather(dt: float) -> void:
	if not feel or not is_inside_tree() or thrift > 1: return
	var p := global_position
	if springs and springs.active: springs.external_force = Air.at(p, phase_) * (1.0 - 0.45 * soak) if not dead else Vector3.ZERO
	if mane and mane.active: mane.external_force = Air.at(p, phase_ + 1.7) * 0.75 * (1.0 - 0.6 * soak) if not dead else Vector3.ZERO      # his hair: wet hair clings
	var k := clampf(Air.wind - 1.5, 0.0, 1.2) if not dead and held == "" else 0.0; var to := global_basis.orthonormalized().inverse() * Vector3(Air.WAY.x, 0, Air.WAY.y) * k * (0.055 if pace > 0.3 else 0.03)      # he leans into a storm
	skel.rotation.x = lerpf(skel.rotation.x, -to.z + slope, 1.0 - exp(-3.0 * dt)); skel.rotation.z = lerpf(skel.rotation.z, to.x, 1.0 - exp(-3.0 * dt))
	soak = move_toward(soak, 1.0 if Air.rain > 0.05 else 0.0, dt * (Air.rain / 14.0 if Air.rain > 0.05 else (0.05 if Air.heat > 0 else 0.022)))
	var busy := pace > 2.5 or acting != ""; var lie := Air.snow * (0.45 if busy else 1.0) * (1.0 - Air.heat); white = move_toward(white, lie, dt / (30.0 if lie > white else 6.0 if busy else 16.0))
	var deep_ := 0.0
	if not Land.hs.is_empty() and Land.deck(p.x, p.z) < -9: deep_ = clampf(Land.depth(p.x, p.z), 0.0, 2.0)
	if p.y > 0.6: deep_ = 0.0      # it flies over the water
	line_ = deep_ + 0.05 if deep_ > 0.03 and deep_ + 0.05 > line_ else move_toward(line_, 0.0, dt * (0.05 if Air.heat > 0 else 0.022))
	if Traces.me and pace > 0.35 and thrift == 0 and not dead and p.y < 0.6 and acting != "leap":      # every step leaves something
		gone_ += pace * dt; var stride := 0.62 * size * (1.0 + 0.10 * pace)
		if gone_ > stride: gone_ = 0.0; foot_ = -foot_; var f := global_rotation.y; Traces.me.step(p + Vector3(cos(f), 0, -sin(f)) * 0.10 * size * foot_, f, size, pace, skel.find_bone("tail1") < 0)
	var w := Vector3(soak, line_ / maxf(size, 0.1), white)
	if w.distance_squared_to(sent_) > 0.0002 or (w == Vector3.ZERO and sent_ != w):
		sent_ = w; for m in skel.get_children(): if m is MeshInstance3D: m.set_instance_shader_parameter("weather", w)

## Turns him to look that way: a body has weight, so it takes up the turn and lets it run out. For creatures; whoever is near a wall is still held by his own facing.
var spin_ := 0.0
func turn_to(y: float, dt: float) -> void:
	if limber == null or thrift > 1: rotation.y = y; spin_ = 0.0; return
	var e := angle_difference(rotation.y, y); spin_ = clampf(spin_ + (e * 260.0 - spin_ * 30.0) * minf(dt, 0.025), -9.0, 9.0); rotation.y += spin_ * minf(dt, 0.025)
func jolt(from: Vector3, k := 1.0) -> void: if limber and not dead: limber.jolt(from, k)

func live(dt: float) -> void:
	var pace := self.pace; var way := 1.0
	if tread: tread.on = acting == "" and not dead and held in ["", "talk", "work"]
	if limber and is_inside_tree() and not dead:      # he steps round instead of being turned like a statue, and goes backwards when he goes backwards
		limber.feel(dt); var step := minf(absf(limber.rate) * 0.30 * size, speed_of(walk_()) * 0.8)
		if absf(limber.rate) > 0.7 and step > pace: pace = step
		elif limber.speed < -0.35 * maxf(pace, 0.4): way = -1.0
	var w := speed_of(walk_()); var r := speed_of("run") if player.has_animation("run") else w * 1.9; var want := pace / w if pace <= w else 1.0 + minf((pace - w) / maxf(r - w, 0.01), 1.0)
	if tread and want > 1.0:      # half walking and half running is neither, and the feet slide: he walks fast, or he runs
		runs = pace > (w + (r - w) * (0.42 if runs else 0.58)); want = 2.0 if runs else 1.0
	if stride: want = 0.0 if pace < 0.12 else 1.0 if low or pace < Stride.RUNS * size + (0.0 if gait < 1.5 else -0.3) else 2.0      # he walks or he runs, nothing between
	gait = lerpf(gait, want, 1.0 - exp(-9.0 * dt)); tree.set("parameters/go/blend_position", gait)
	if bends_: bow_ = move_toward(bow_, 1.0 if low else 0.0, dt / 0.32); tree.set("parameters/go_low/blend_position", minf(gait, 1.0)); tree.set("parameters/bow/blend_amount", smoothstep(0.0, 1.0, bow_))
	var own := w if low else lerpf(w, r, clampf(gait - 1.0, 0, 1))
	if stride:
		var q := pace / own; var quick := clampf(pow(maxf(q, 0.05), 0.45), 0.55, 1.5); stride.k = clampf(q / quick, 0.35, 1.42) if pace > 0.12 else 1.0; stride.on = move_toward(stride.on, 0.0 if acting != "" and pace < 0.3 or held_k > 0.1 or dead else clampf(gait, 0.0, 1.0), dt * 6.0); tree.set("parameters/tempo/scale", tempo * alert if pace <= 0.12 else way * pace / own / stride.k); tree.set("parameters/hold/blend_amount", held_k)
	else: tree.set("parameters/tempo/scale", tempo * alert if gait < 0.15 else way * clampf(pace / maxf(own * minf(gait, 1.0), 0.05), 0.6, 2.0 if tread else 1.7) if pace > 0.05 else 1.0); tree.set("parameters/hold/blend_amount", held_k)
	if acting != "":
		act_t += dt * act_rate; act_left -= dt
		if not marks.is_empty() and act_t >= marks[0]: marks.pop_front(); struck.emit(acting)
		if act_left <= 0: var a := acting; acting = ""; finished.emit(a)
	if flash > 0: flash = maxf(0, flash - dt * 4.5); mat.set_shader_parameter("hurt", flash * flash); for q in worn: worn[q].material_override.set_shader_parameter("hurt", flash * flash)
	if not paced: _small(dt)

func _small(dt: float) -> void:   # what turns around it, lids and eyes
	_weather(dt)
	if springs and body.meta.has("nam"):
		var on := thrift == 0 and not _pinned()
		if on != springs.active: springs.active = on; springs.reset()
	if orbit >= 0: clock += dt; skel.set_bone_pose_scale(orbit, skel.get_bone_pose_scale(orbit).lerp(Vector3.ONE * (0.02 if dead else 1.0), 1.0 - exp(-3.0 * dt))); skel.set_bone_pose_rotation(orbit, Quaternion(Vector3.UP, clock * 0.55)); skel.set_bone_pose_position(orbit, body.offsets[orbit] + Vector3(0, 0.03 * sin(clock * 1.3), 0))
	next_blink -= dt; next_gaze -= dt
	if next_blink < 0: blink = 1.0; next_blink = rng.randf_range(1.6, 5.5)
	if next_gaze < 0: gaze_to = Vector2(rng.randf_range(-0.20, 0.20), rng.randf_range(-0.07, 0.09)) if rng.randf() < 0.6 else Vector2.ZERO; next_gaze = rng.randf_range(0.5, 2.6)
	blink = maxf(0, blink - dt * 5.5); gaze = gaze.lerp(gaze_to, 1.0 - exp(-22.0 * dt)); var shut := 1.0 if dead else sin(PI * blink)
	for i in (0 if _pinned() else 2):      # his lids are part of the move then
		if lids[i] >= 0:
			var turn := Quaternion(Vector3.RIGHT, shut * 0.62 + gaze.y * 0.5); skel.set_bone_pose_rotation(lids[i], turn)
			if under[i]: var u: Array = under[i]; skel.set_bone_pose_rotation(u[0], turn.inverse()); skel.set_bone_pose_position(u[0], turn.inverse() * u[1] - (u[1] - u[2]))
		if eyes[i] >= 0: skel.set_bone_pose_rotation(eyes[i], Quaternion.from_euler(Vector3(gaze.y, gaze.x, 0)))
