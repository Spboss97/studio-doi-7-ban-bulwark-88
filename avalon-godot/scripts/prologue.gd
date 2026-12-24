class_name Prologue
extends Entrance
## The game begins here: Cai before the black castle, in the best there is, against the Nameless King (COT-TRUYEN-MO-DAU.md, 5). The first two tolls ring while they speak. In the fight a toll rings for every tenth of his life
## and wakes one piece of the armour; with the ninth, or when Cai falls, the king takes the blade of his sword between two fingers, puts it out, pushes it into its sheath for good, breaks what he wears, and throws him into the sea. He wakes in Sóng Ru.
## What he wears here never touches his own bag. King._ready() begins it when `on` is set (the button in the menu) or "mo-dau" is said after "--". Space skips what is only shown.

const PIECES := ["giap", "mu", "khien", "gang", "choang", "ung", "phu"]      # one for each toll of the fight
const TOLL := ["thứ ba", "thứ tư", "thứ năm", "thứ sáu", "thứ bảy", "thứ tám", "thứ chín"]
const OPEN := [[3.9, "Vua Không Tên", "Mười năm. Ngươi đến muộn quá, Người Giữ Cổng.", 4.0], [8.2, "Người Giữ Cổng", "Thả Elen ra.", 2.2], [10.8, "Vua Không Tên", "Ta chưa từng khóa con bé.", 2.8]]; const BEGINS := 14.4
## the last scene: the ninth toll; two fingers (P1); he looks at the sword (P2); he bends down (P3); he breaks him (P4); the blow; black; away
const P1 := 2.2; const P2 := 4.1; const P3 := 10.4; const P4 := 14.7; const BLOW := P4 + 3.82; const BLACK := BLOW + 5.2; const AWAY := BLACK + 6.4
const CLOSE_ := [[0.5, "Một giọng rất xa", "...chín...", 1.6], [P2 + 0.3, "Vua Không Tên", "Haha, thanh kiếm của ngươi tốt thật đấy. Nhưng tiếc thay, nó là do ta tạo ra.", 5.8], [P3 + 0.2, "Người Giữ Cổng", "Đây là kiếm của cha ta.", 1.7], [P3 + 2.1, "Vua Không Tên", "Cái vỏ thì phải.", 2.0],
	[BLOW + 1.0, "Vua Không Tên", "Ghế thứ mười vẫn trống. Khi nào nhớ ra mình là ai, hãy quay lại.", 4.6], [BLACK + 0.8, "", "Ba ngày sau", 2.2], [BLACK + 3.4, "Mari", "Mười. Này, anh gì ơi! Dậy đi!", 2.8]]
const EDGE := Vector3(0, 0, 7.2)      # where he stands for the end: behind Cai the wall has fallen into the sea
const LOW := 0.98      # he stands so much lower while only his breast and head are seen, that the point reaches his fingers

const LIFE := 7.0 * 700.0 / King.LIFE[0]; const FORCE := 2.4 / Foe.HARD[9][1]      # tonight he is so much stronger than when Cai comes back for him

static var on := false
var part := "mo"; var tolls := 2; var told := 0; var step_ := 0; var fell := false; var black := ColorRect.new(); var who := Label.new(); var line := Label.new(); var hush_ := 0.0; var spear: Thing; var held := false; var pieces := []; var flung := Vector3.ZERO; var drained := false; var tints := PackedVector3Array()

static func wanted() -> bool: return on or "mo-dau" in OS.get_cmdline_user_args()
static func start(tree: SceneTree) -> void: on = true; Land.file = "res://maps/mo-dau-hac-thanh.json"; tree.change_scene_to_file("res://main.tscn")
static func dawn(k: King) -> void: on = false; var p := Prologue.new(); p.foe = k; p.world = k.herd.world; p.story = p.world.story; p.world.add_child(p)

func _ready() -> void:
	name = "mo-dau"; process_priority = 50; process_physics_priority = 20; sheet.layer = 6; add_child(sheet)
	for i in 2: var b := ColorRect.new(); b.color = Color.BLACK; b.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.set_anchors_preset(Control.PRESET_TOP_WIDE if i == 0 else Control.PRESET_BOTTOM_WIDE); sheet.add_child(b); bars.append(b)
	black.color = Color(0, 0, 0, 1); black.set_anchors_preset(Control.PRESET_FULL_RECT); black.mouse_filter = Control.MOUSE_FILTER_IGNORE; sheet.add_child(black)
	card.set_anchors_preset(Control.PRESET_BOTTOM_WIDE); card.offset_top = -260; card.offset_bottom = -116; card.alignment = BoxContainer.ALIGNMENT_END; card.modulate.a = 0.0; sheet.add_child(card)
	for q in [[who, 20, Color("d8b45a")], [line, 31, Color("fff0cf")]]: var l: Label = q[0]; l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.add_theme_font_size_override("font_size", q[1]); l.add_theme_color_override("font_color", q[2]); l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.9)); l.add_theme_constant_override("shadow_offset_y", 2); card.add_child(l)
	for l in story.garden: l.queue_free()      # no herbs between these stones tonight
	story.garden.clear(); _armour(); Spells.peace = true; _film(true); var h: Hero = story.hero; h.place(Vector3(world.plan.start[0], 0, world.plan.start[1]), PI); h.body.play("phim_dung_len"); _still(foe.home, 0.0)

## A bag for this one night: all that shines, and his own sword while its blade still burns.
func _armour() -> void:
	var b := Bag.new(); b.silent = true; b.dream = true; b.done = {"vao:%02d" % foe.throne: 1}; story.bag = b; story.hero.carry(b); story.full_gear(10); b.level = 30; b.add("vk-kiem_muoi", false); b.things[-1].forge = Craft.TOP; b.wear(b.things.size() - 1); b.goods["vp-thuoc_mau"] = 6
	for t in b.things: t.new = false
	story.hero.carry(b); story.hero.vigor = 99.0; world.bring_ally()
	for p in PIECES: if b.worn.has(p): pieces.append([p, b.at(p).id]); Gear.put(story.hero.body, b.at(p).id, 1)
	Gear.arm(story.hero.body, "vk-kiem_muoi", 3); spear = story.hero.body.hung.vk.get_child(0); tints = spear.mat.get_shader_parameter("pal")

func _film(yes: bool) -> void:      # the game holds its breath, or goes on
	var h: Hero = story.hero; world.film = self if yes else null; h.busy = yes; h.safe = 99.0 if yes else 1.0; h.driven = yes; story.hud.hide_ = yes; world.hint.visible = not yes; (world.hint.get_parent() as CanvasLayer).visible = not yes; foe.set_physics_process(not yes); foe.tag.visible = not yes
	if not yes: world.cam.fov = 32

func _still(at: Vector2, down: float) -> void: foe.global_position = Vector3(at.x, Land.floor_at(at.x, at.y) - down, at.y); foe.facing = 0.0; foe.body.rotation = Vector3.ZERO; foe.body.position = Vector3.ZERO; foe.body.pace = 0.0; foe.reset_physics_interpolation(); foe.body.settle()
func _stand(z: float, y := 0.0) -> void: story.hero.place(Vector3(EDGE.x, 0, EDGE.z + z), PI); story.hero.global_position.y += y

func _physics_process(dt: float) -> void:
	if over or not is_instance_valid(foe): return
	if part == "danh": _fight(); return
	t += dt; var from := 0.0 if part == "mo" else 0.25 if part == "ket" else 99.0
	var k := smoothstep(0.0, 0.6, t) if part == "mo" else 1.0; if part == "mo": k *= 1.0 - smoothstep(BEGINS - 0.9, BEGINS, t)
	var tall_ := get_viewport().get_visible_rect().size.y * 0.095 * k; bars[0].offset_bottom = tall_; bars[1].offset_top = -tall_
	_say(OPEN if part == "mo" else CLOSE_ if part == "ket" else []); hush_ -= dt; card.modulate.a = move_toward(card.modulate.a, 1.0 if hush_ > 0 else 0.0, dt * 4.0)
	match part:
		"mo": black.color.a = 1.0 - smoothstep(0.1, 1.1, t); _open()
		"guc": black.color.a = smoothstep(1.1, 1.6, t); if t > 1.7: _end()
		"ket": black.color.a = maxf(1.0 - smoothstep(0.0, from, t), smoothstep(BLACK - 0.7, BLACK, t)); _close(dt)

func _say(l: Array) -> void:
	if told < l.size() and t >= float(l[told][0]):
		var q: Array = l[told]; told += 1; who.text = q[1]; line.text = q[2]; line.add_theme_font_size_override("font_size", 31 if q[1] else 46); hush_ = maxf(float(q[3]) - 0.25, Voice.say({"Người Giữ Cổng": "cai", "Mari": "mari", "Một giọng rất xa": "elen"}.get(q[1], "quai-trum_10"), q[2]) if q[1] else 0.0)
func _once(l: Array) -> void: while step_ < l.size() and t >= float(l[step_][0]): step_ += 1; (l[step_ - 1][1] as Callable).call()      # what happens when, each once

# ---------------------------------------------------------------- before the fight
func _open() -> void:
	var h: Hero = story.hero
	_once([[0.6, func(): Sound.flat("cai-chuong", 2.0); h.cast(Spells.shine(h.global_position, Color("cfe4ff"), 1.4))], [3.8, func(): foe.body.play("talk", 1.1)], [8.0, func(): h.body.play("raise", 0.6); h.cast(Spells.shine(h.global_position, Color("9fd0ff"), 1.0))], [10.7, func(): foe.body.play("talk", 1.2)],
		[13.0, func(): foe.body.play("howl"); Fx.shake = 1.0; Sound.at("gam-10", foe.global_position, 3.0); Sound.flat("cai-chuong", 2.0)], [BEGINS, _go]])

func _go() -> void:      # it is his turn now
	part = "danh"; black.color.a = 0.0; card.modulate.a = 0.0; hush_ = 0.0; Voice.hush(); for b in bars: b.offset_bottom = 0.0; b.offset_top = 0.0
	_film(false); Spells.peace = false; foe.awake = true; foe.top *= LIFE; foe.hp = foe.top; foe.strength *= FORCE; foe.cool = 1.4; foe.body.stop(); story.hero.body.stop(); story.hero.fallen.connect(_falls, CONNECT_ONE_SHOT)

# ---------------------------------------------------------------- the fight
func _fight() -> void:
	var lost := (1.0 - foe.hp / foe.top) * 1.5 * 7.0      # seven tolls in two thirds of his life
	while tolls < 9 and lost >= float(tolls - 1): _toll()
	if tolls == 9: _end()
func _toll() -> void:
	tolls += 1; var h: Hero = story.hero; Sound.flat("cai-chuong", 2.0); story.hud.tell("Hồi chuông %s" % TOLL[tolls - 3], "vp-manh_chuong"); h.cast(Spells.shine(h.global_position, Color("ffe2a0"), 1.2))
	var i := tolls - 3; if i < pieces.size(): Gear.put(h.body, pieces[i][1], 3)
func _falls() -> void: if part == "danh": fell = true; story.gone = 0.0; story.hud.big.text = ""; part = "guc"; t = 0.0; (foe as King)._drop(); _film(true); Spells.peace = true

# ---------------------------------------------------------------- the end
func _end() -> void:
	part = "ket"; t = 0.0; told = 0; step_ = 0; (foe as King)._drop(); Spells.peace = true; _film(true); var h: Hero = story.hero
	for q in get_tree().get_nodes_in_group("evil"): q.queue_free()
	if h.down: h.down = false; h.body.rise()
	h.hp = maxf(h.hp, 1.0); h.stand(true); h.strike = -1.0; h.move = ""; h.dash = 0.0; h.body.stop(); foe.body.stop(); Sound.flat("cai-chuong", 4.0); _still(Vector2(EDGE.x, EDGE.z), LOW); _stand(1.5)

func _close(dt: float) -> void:
	var h: Hero = story.hero; var k := foe.body
	_once([[P1, func(): k.play("phim_bat"); held = true; h.body.play_from("slam", 0.70, 0.008); _dim(0.3); Fx.shake = 0.7; Sound.at("dau-thep", foe.global_position) if Sound.there("dau-thep") else Sound.flat("vo")], [P2, func(): k.play("phim_nghieng")], [P2 + 4.3, func(): drained = true],
		[P3, func(): _still(Vector2(EDGE.x, EDGE.z), 0.0); _sheathe(); _stand(3.05); k.play("phim_cui"); h.body.stop()],
		[P4, func(): held = false; _loose(); _stand(4.3); h.body.stop(); k.play("phim_vo"); var s := Spells.new(); s._set_up(foe.global_position, h.global_position); s.gather(1.0, 2.8, "bong", foe.global_position + Vector3(0.4, 2.5, 1.2), 3.0); foe.get_parent().add_child(s)],
		[P4 + 1.70, _break.bind(["mu"])], [P4 + 2.15, _break.bind(["gang", "choang"])], [P4 + 2.60, _break.bind(["giap"])], [P4 + 3.05, _break.bind(["khien", "ung", "phu"])], [BLOW, _blow], [BLACK + 0.1, func(): Sound.hush(1.5)], [BLACK + 3.3, func(): Sound.flat("cai-chuong", -14.0)], [AWAY, finish]])
	if drained and is_instance_valid(spear): var x := clampf((t - P2 - 4.3) / 1.6, 0.0, 1.0); spear.mat.set_shader_parameter("power", lerpf(Thing.POWER[3], 0.12, x)); _dim(0.0); _grey(x)
	if t > BLOW and t < BLACK: var x := t - BLOW; x = x * 0.55 if x < 0.9 else 0.495 + (x - 0.9) * 0.62; flung = Vector3(0, 0.1 + 3.0 * x - 4.9 * x * x, 4.3 + 9.0 * x); h.global_position = EDGE + flung; h.reset_physics_interpolation()

func _dim(k: float) -> void: if spear.lamp: spear.lamp.light_energy *= k
func _grey(x: float) -> void:      # the light leaves the point, and its colour too
	var l := PackedVector3Array(); for q in tints: var g := q.dot(Vector3(0.3, 0.59, 0.11)) * 0.55; l.append(q.lerp(Vector3(g, g, g * 1.06), x))
	spear.mat.set_shader_parameter("pal", l)
func _process(_dt: float) -> void:      # after all bodies have moved: the point lies between his two fingers
	if not held or not is_instance_valid(spear): return
	var g := _fingers(); var b := spear.get_parent() as Node3D; var from := b.global_position; var d := (g - from).normalized(); var fist := b.global_basis.orthonormalized() * Gear.FIST
	spear.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; spear.top_level = true; spear.global_transform = Transform3D(Basis(Quaternion(fist.y.normalized(), d)) * fist, g - d * (spear.tip() - 0.10))
func _fingers() -> Vector3: return _bone("tro2L").lerp(_bone("giua2L"), 0.5)
func _bone(n: String) -> Vector3: var sk := foe.body.skel; return (sk.global_transform * sk.get_bone_global_pose(sk.find_bone(n))).origin
func _sheathe() -> void:      # it goes into the sheath with a click, and there it stays: nobody draws it any more
	held = false; _loose(); Gear.off(story.hero.body, "vk"); Gear.own(story.hero.body, true); Sound.flat("khoa"); Fx.shake = 0.35
func _loose() -> void:
	if not is_instance_valid(spear): return
	spear.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_INHERIT; spear.top_level = false; spear.transform = Transform3D(Gear.FIST, Vector3.ZERO)

## A piece of the armour bursts from him and flies off over the sea.
func _break(l: Array) -> void:
	var h: Hero = story.hero; h.body.play("hit", 0.8); h.body.flash = 0.8; Fx.shake = 0.6; Sound.flat("vo"); var s := Spells.new(); s._set_up(foe.global_position, h.global_position)
	for p: String in l:
		var of := pieces.filter(func(q): return q[0] == p); if of.is_empty(): continue
		Gear.off(h.body, p); var a := Thing.make(of[0][1], 3); var hub := Node3D.new(); h.get_parent().add_child(hub); var up: float = {"mu": 1.7, "khien": 1.2, "giap": 1.2, "choang": 1.1, "gang": 1.0, "ung": 0.25, "phu": 0.95}[p]; var m := a.middle(); hub.global_position = h.global_position + Vector3(0, up, 0); hub.rotation.y = PI; a.position = -m; hub.add_child(a)
		var to := hub.global_position + Vector3(story.rng.randf_range(-6.0, 6.0), story.rng.randf_range(2.0, 5.0), 14.0); var w := hub.create_tween().set_parallel(); w.tween_property(hub, "global_position", to, 2.4).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD); w.tween_property(hub, "rotation", Vector3(story.rng.randf_range(-7, 7), PI + story.rng.randf_range(-7, 7), story.rng.randf_range(-7, 7)), 2.4)
		w.tween_method(func(x: float): Thing.fade(a.mat, x), 0.0, 1.0, 1.5).set_delay(0.9); w.chain().tween_callback(hub.queue_free)
		s.sparks(5, 0, hub.global_position, 34, 0.0, 1.3, {el = "bang", radius = 0.25, speed = 4.6, grav = 7.0, grow = Vector2(0.11, 0.05)}); s.sparks(1, 0, hub.global_position, 40, 0.0, 0.7, {el = "bang", radius = 0.2, speed = 6.0, grav = 5.0, grow = Vector2(0.07, 0.02), stretch = 1.4})
	h.get_parent().add_child(s)

func _blow() -> void:
	var h: Hero = story.hero; h.body.play("phim_vang", 0.75); Fx.shake = 2.2; Sound.at("no-bong", h.global_position, 5.0); var s := Spells.new(); s._set_up(foe.global_position, h.global_position); s.impact("bong", h.global_position + Vector3(0, 1.0, 0), 3.0, 0.0, true); s.shape(1, 2, h.global_position, Vector4(0.0, 0.8, 8.0, 1.0), 0.0, 1.0, {el = "bong", power = 0.9}); foe.get_parent().add_child(s)

# ---------------------------------------------------------------- the lens
func look(cam: Camera3D) -> void:
	if over or not is_instance_valid(foe) or part == "guc": return
	var home := cam.global_transform; var p := foe.global_position; var c: Vector3 = story.hero.global_position; var x := 0.0; var a := Vector3.ZERO; var to := Vector3.ZERO; var fov := 40.0; var back := 0.0
	if part == "mo":
		if t < 3.7: x = smoothstep(0.0, 3.7, t); a = c + Vector3(lerpf(-2.3, -1.7, x), lerpf(0.55, 1.25, x), lerpf(-3.1, -2.6, x)); to = c + Vector3(0, lerpf(0.75, 1.35, x), 0); fov = 36.0
		elif t < 8.0: x = (t - 3.7) / 4.3; a = p + Vector3(lerpf(1.7, 1.2, x), 0.7, lerpf(6.4, 5.6, x)); to = p + Vector3(0, foe.tall * 0.62, 0); fov = 38.0
		elif t < 10.6: x = (t - 8.0) / 2.6; a = c + Vector3(lerpf(1.5, 1.2, x), 1.15, -2.5); to = c + Vector3(0, 1.75, 0); fov = 40.0
		else: x = clampf((t - 10.6) / 3.0, 0.0, 1.0); a = c + Vector3(lerpf(-1.1, -0.8, x), 1.75, 2.6); to = p + Vector3(0, foe.tall * 0.55, 0); fov = 40.0; back = smoothstep(BEGINS - 1.0, BEGINS, t)
	else:
		var o := Vector3(p.x, 0.13, p.z)
		if t < P1: x = t / P1; a = o + Vector3(2.2, 2.2, 4.8); to = Vector3(0, lerpf(17.0, 25.0, x), -20.0); fov = 46.0
		elif t < P2: x = (t - P1) / (P2 - P1); a = o + Vector3(-1.35, lerpf(1.65, 1.8, x), 2.35); to = o + Vector3(0.22, 2.15, 0.45); fov = 44.0
		elif t < P3: x = smoothstep(0.0, 1.0, (t - P2) / (P3 - P2)); a = o + Vector3(lerpf(-0.95, -0.7, x), lerpf(1.9, 2.0, x), lerpf(2.3, 2.0, x)); to = o + Vector3(0.17, lerpf(2.36, 2.3, x), 0.45); fov = 36.0
		elif t < P3 + 1.95: x = (t - P3) / 1.95; a = c + Vector3(-0.62, 1.58, lerpf(-1.55, -1.4, x)); to = c + Vector3(0, 1.58, 0); fov = 30.0
		elif t < P4: x = (t - P3 - 1.95) / (P4 - P3 - 1.95); a = o + Vector3(lerpf(4.3, 3.9, x), 1.45, 2.3); to = o + Vector3(0.1, 1.32, 1.9); fov = 38.0
		elif t < BLOW + 0.9: x = clampf((t - P4) / 3.8, 0.0, 1.0); a = o + Vector3(lerpf(5.8, 5.0, x), lerpf(1.7, 1.4, x), 3.4); to = o + Vector3(0, lerpf(1.75, 1.6, x), lerpf(2.2, 2.6, x) + maxf(0.0, t - BLOW) * 1.6); fov = 46.0
		else: a = c + Vector3(1.3, 2.2 - 0.4 * (t - BLOW), 3.6); to = c.lerp(o + Vector3(0, 2.0, 5.0), 0.22) + Vector3(0, 0.4, 0); fov = 50.0
	var shot := Transform3D(Basis.looking_at(to - a, Vector3.UP), a); cam.global_transform = shot.interpolate_with(home, back); cam.fov = lerpf(fov, 32.0, back)

func _unhandled_input(e: InputEvent) -> void:
	if part == "danh" or over or not (e is InputEventKey and e.pressed and not e.echo and t > 0.3): return
	get_viewport().set_input_as_handled(); if not e.keycode in [KEY_SPACE, KEY_ENTER, KEY_ESCAPE]: return
	if part == "mo": _go()
	elif part == "ket" and t < BLACK: t = BLACK; step_ = 10; told = 5; held = false; Voice.hush()

func finish() -> void:      # what follows is his own story, with his own bag
	if over: return
	over = true; Spells.peace = false; black.color.a = 1.0
	if world.words().is_empty(): Land.file = "res://maps/mo-dau-song-ru.json"; get_tree().change_scene_to_file("res://main.tscn")
