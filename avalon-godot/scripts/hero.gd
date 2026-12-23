class_name Hero
extends CharacterBody3D
## Cai: a young spearman in worn leather, a crimson scarf, and a shard of the melted sword in the tip of his spear.
## This moves him over the land; his bones, cloth and blows are in Actor (nhan-vat/cai.res, sculpted by nan/people.py).

const WALK := 2.6; const RUN := 4.7; const DASH := 9.5
const BLOWS := ["thrust", "sweep"]            # one after the other while he keeps striking
var body: Actor; var facing := 0.0; var speed := 0.0; var strike := -1.0; var move := ""; var wading := false; var driven := false; var next := 0; var rest := 0.0; var asked := false; var dash := 0.0; var lean := 0.0; var turned := 0.0
var trail := MeshInstance3D.new(); var path := []; var hand := -1; var busy := false      # busy: he talks, and stands still

func _init() -> void:
	motion_mode = CharacterBody3D.MOTION_MODE_FLOATING; var cs := CollisionShape3D.new(); var sh := CapsuleShape3D.new(); sh.radius = 0.28; sh.height = 1.7; cs.shape = sh; cs.position.y = 0.95; add_child(cs)

func build() -> void:
	body = Actor.make("cai"); body.tempo = 1.0; add_child(body); hand = body.skel.find_bone("itemR"); body.finished.connect(func(m: String): if m == move: move = ""; strike = -1.0)
	trail.top_level = true; add_child(trail); trail.mesh = ImmediateMesh.new(); trail.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var tm := StandardMaterial3D.new(); tm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; tm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; tm.vertex_color_use_as_albedo = true; tm.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; tm.cull_mode = BaseMaterial3D.CULL_DISABLED; trail.material_override = tm

func place(p: Vector3, turn := 0.0) -> void:
	global_position = Vector3(p.x, Land.floor_at(p.x, p.z), p.z); facing = turn; turned = turn; body.rotation = Vector3(0, turn, 0); velocity = Vector3.ZERO; speed = 0; path.clear(); reset_physics_interpolation(); body.settle()

## Moves by one step. dir: where to on the ground (length up to 1). Deep water and the edge of the map stop him; a bridge carries him.
func step(dir: Vector2, run: bool, dt: float) -> void:
	var dep := Land.depth(global_position.x, global_position.z); var deck := Land.deck(global_position.x, global_position.z); wading = dep > 0.03 and deck < -9
	var top := (RUN if run else WALK) * (0.5 if wading else 1.0) * (0.25 if strike >= 0 and move != "dash" else 1.0); var want := dir.limit_length(1.0) * top; var v := Vector2(velocity.x, velocity.z)
	if dash > 0: dash -= dt; v = Vector2(sin(facing), cos(facing)) * DASH * (0.5 if wading else 1.0) * smoothstep(0.0, 0.10, dash)
	else: v = v.move_toward(want, 24.0 * dt)
	for ax in 2:   # look ahead on each axis alone, so he slides along a bank instead of sticking to it
		var q := Vector2(global_position.x, global_position.z); q[ax] += v[ax] * dt + signf(v[ax]) * 0.22
		if not dry(q): v[ax] = 0
	var both := Vector2(global_position.x, global_position.z) + v * dt
	if not dry(both): v = Vector2.ZERO
	velocity = Vector3(v.x, 0, v.y); var was := global_position; move_and_slide()
	if not dry(Vector2(global_position.x, global_position.z)): global_position = was; velocity = Vector3.ZERO   # a tree at the bank must not push him out
	var fy := Land.floor_at(global_position.x, global_position.z); global_position.y = lerpf(global_position.y, fy, 1.0 - exp(-22.0 * dt)); speed = Vector2(velocity.x, velocity.z).length()
	if dir.length() > 0.1 and dash <= 0: facing = lerp_angle(facing, atan2(dir.x, dir.y), 1.0 - exp(-13.0 * dt))

static func dry(q: Vector2) -> bool: return Land.EDGE.has_point(q) and (Land.depth(q.x, q.y) < Land.DEEP or Land.deck(q.x, q.y) > -9)

func hit() -> void:   # asked for in the middle of a blow, the next one follows it
	if strike < 0: _do(BLOWS[next]); next = (next + 1) % BLOWS.size()
	elif strike > 0.35 and move in BLOWS: asked = true

func bell() -> void: if strike < 0: _do("bell")
func leap() -> void: if strike < 0 or strike > 0.55: _do("dash"); dash = 0.34

func _do(m: String) -> void: move = m; strike = 0.0; rest = 0.0; asked = false; path.clear(); body.play(m)

func _physics_process(dt: float) -> void:
	if driven: return
	var d := Vector2.ZERO if busy else Input.get_vector("left", "right", "up", "down"); step(d, Input.is_action_pressed("run"), dt)
	if busy: return
	if Input.is_action_just_pressed("hit"): hit()
	if Input.is_action_just_pressed("bell"): bell()
	if Input.is_action_just_pressed("dash"): leap()

func _process(dt: float) -> void: animate(minf(dt, 0.05))

func animate(dt: float) -> void:
	if strike >= 0:
		strike += dt / body.player.get_animation(move).length
		if asked and strike > 0.72: _do(BLOWS[next]); next = (next + 1) % BLOWS.size()
	else:
		rest += dt
		if rest > 0.8: next = 0
	var turn := angle_difference(turned, facing) / maxf(dt, 0.001); turned = facing; lean = lerpf(lean, clampf(-turn * speed * 0.010, -0.16, 0.16), 1.0 - exp(-8.0 * dt)); body.rotation = Vector3(0, facing, lean); body.pace = 0.0 if dash > 0 else speed; _trail()

func _trail() -> void:   # the pale streak the shard draws through the air behind it
	var im: ImmediateMesh = trail.mesh; im.clear_surfaces()
	if move not in BLOWS and path.is_empty(): return
	var now := Time.get_ticks_msec() / 1000.0; var h := body.skel.global_transform * body.skel.get_bone_global_pose(hand); var z := h.basis.z.normalized(); var on := move in BLOWS and strike > 0.18 and strike < 0.72
	if on: path.append([now, h.origin + z * 1.46, h.origin + z * 0.95])
	while path and now - path[0][0] > 0.13: path.pop_front()
	if path.size() < 2: return
	var c := get_viewport().get_camera_3d(); im.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for i in path.size():
		var k := 1.0 - clampf((now - path[i][0]) / 0.13, 0, 1); var a: Vector3 = path[i][1]; var b: Vector3 = path[i][2]; var side := (path[mini(i + 1, path.size() - 1)][1] - path[maxi(i - 1, 0)][1] as Vector3).cross(c.global_position - a).normalized() * 0.03 * k
		im.surface_set_color(Color(0.55, 0.85, 1.0, 0.55 * k * k)); im.surface_add_vertex(a + side); im.surface_set_color(Color(0.35, 0.65, 1.0, 0.0)); im.surface_add_vertex(b - side)
	im.surface_end()
