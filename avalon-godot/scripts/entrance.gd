class_name Entrance
extends Node
## How a boss comes in: when Cai first steps before him the game holds its breath for nine seconds, the lens goes to him, he appears in a way that is his alone, roars, and his name is written. Space, Enter or Esc skips it. Shown once for each boss; who falls and comes back fights at once.
## No film file: his own body, the spells of the game and the light of the hour. Foe._wake() begins it, World._camera() asks look() where the lens is.

const HOW := {      # by the number of his throne: how he comes, and what is written under his name. di: he walks up; troi: he rises out of the ground; roi: he falls from the sky; hien: he is there when the burst clears; tuong: he was the stone that stood there all along
	1: ["di", "Kẻ cõng nghĩa địa của ngày mai"], 2: ["troi", "Kẻ thu khuôn mặt làm tiền đò"], 3: ["tuong", "Người cuối cùng còn đứng gác"], 4: ["troi", "Thứ nằm dưới đáy hồ"], 5: ["ha", "Người đếm những đứa trẻ"],
	6: ["hien", "Mùa đông không chịu tan"], 7: ["hien", "Nhịp búa của trời giông"], 8: ["roi", "Kẻ săn những cái tên"], 9: ["roi", "Ngọn lửa cuối cùng của phương Bắc"], 10: ["hien", "Người đã dập tắt mặt trời"], 11: ["di", "Không ai đi qua mà còn đứng thẳng"]}
const COMES := 2.2; const ROARS := 4.1; const NAMED := 5.7; const LEAVES := 8.3; const ENDS := 9.2

var foe: Foe; var world: Node3D; var story: Adventure; var t := 0.0; var how := ""; var el := ""; var said := 0; var was := Transform3D(); var peace := false; var front := Vector3.BACK; var tall := 4.0; var over := false; var hint_ := true; var calm_look := {}
var sheet := CanvasLayer.new(); var bars := []; var card := VBoxContainer.new()

static func due(f: Foe) -> bool:
	var w: Node3D = f.herd.world if f.herd else null; if w == null or f is Rival or w.film != null or not HOW.has(f.throne): return false
	var s: Adventure = w.story; return not s.bag.done.has("vao:%02d" % f.throne) and (w.words().is_empty() or w.words()[0] == "vao")
static func begin(f: Foe) -> Entrance:
	var e := Entrance.new(); e.foe = f; e.world = f.herd.world; e.story = e.world.story; e.world.film = e; e.world.add_child(e); return e

func _ready() -> void:
	process_physics_priority = 20; how = HOW[foe.throne][0]; el = Spells.CHAPTER[foe.throne - 1]; tall = maxf(foe.tall, foe.wide * 1.7); peace = Spells.peace; Spells.peace = true; story.bag.done["vao:%02d" % foe.throne] = 1; story.unsaved = 0.5
	var h: Hero = story.hero; h.busy = true; h.safe = 99.0; front = h.global_position - foe.global_position; front.y = 0; front = front.normalized() if front.length() > 0.1 else Vector3.BACK; foe.facing = atan2(front.x, front.z); foe.tag.modulate.a = 0.0
	hint_ = world.hint.visible; world.hint.visible = false; story.hud.hide_ = true
	sheet.layer = 6; add_child(sheet)
	for i in 2:
		var b := ColorRect.new(); b.color = Color.BLACK; b.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.set_anchors_preset(Control.PRESET_TOP_WIDE if i == 0 else Control.PRESET_BOTTOM_WIDE); sheet.add_child(b); bars.append(b)
	card.set_anchors_preset(Control.PRESET_BOTTOM_WIDE); card.offset_top = -300; card.offset_bottom = -120; card.alignment = BoxContainer.ALIGNMENT_END; card.modulate.a = 0; card.add_theme_constant_override("separation", 2); sheet.add_child(card)
	var tint: Color = Fx.pair(el)[0]
	for q in [[Foe.NAMES[foe.throne - 1], 76, Color("fff0cf")], [HOW[foe.throne][1], 27, tint.lerp(Color("fff0cf"), 0.45)]]:
		var l := Label.new(); l.text = q[0]; l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.add_theme_font_size_override("font_size", q[1]); l.add_theme_color_override("font_color", q[2]); l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.9)); l.add_theme_constant_override("shadow_offset_y", 3); l.add_theme_constant_override("shadow_outline_size", 10); card.add_child(l)
	var skip := Label.new(); skip.text = "Space: bỏ qua"; skip.add_theme_font_size_override("font_size", 17); skip.modulate.a = 0.55; skip.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT, Control.PRESET_MODE_MINSIZE, 24); sheet.add_child(skip)
	if how == "tuong": _stone(1.0)
	_pose(); _omen()

## What is seen before he comes.
func _spell() -> Spells: var s := Spells.new(); s._set_up(foe.global_position, foe.global_position + front); return s
func _cast(s: Spells) -> void: s.prey = []; foe.get_parent().add_child(s)
func _omen() -> void:
	var s := _spell(); var p := foe.global_position; var lead := COMES
	match foe.throne:
		1: for i in 9: s._smoke(p - front * (6.0 - i * 0.6) + front.cross(Vector3.UP) * sin(i * 2.1) * 1.6, 1.6, i * 0.26, Color("e8efe6"), Color("8fa197"), 1.5)
		2: s.ground(3, p, 4.6, 0.3, 3.2, {el = el}); for i in 7: s.prop_soul(p + Vector3(cos(i * 0.9), 0.4, sin(i * 0.9)) * 2.4, 0.3 + i * 0.2, 1.6, 0.5)
		3: for i in 5: s._clods(p + Vector3(cos(i * 1.3), 0.8 + i * 0.5, sin(i * 1.3)) * 0.8, 0.8, 0.9 + i * 0.3)
		4: s.ground(3, p, 4.2, 0.2, 2.6, {el = el}); for i in 6: s._clods(p + Vector3(cos(i * 1.1), 0, sin(i * 1.1)) * (2.8 - i * 0.4), 1.1, 0.3 + i * 0.3)
		5: s.ground(3, p, 4.4, 0.2, 4.0, {el = el}); s.omen(el, lead, true)
		6: for i in 6: s._smoke(p + Vector3(cos(i * 1.05), 0.3, sin(i * 1.05)) * 2.2, 1.5, 0.3 + i * 0.28, Color("eaf6ff"), Color("8fb4cc"), 1.3)
		7: for i in 3: s.strike_down(p + front.rotated(Vector3.UP, i * 2.1) * (3.4 - i * 0.7), 0.5 + i * 0.55, "set", 1.2)
		8: for i in 6: s._crows(p + Vector3(cos(i * 1.05) * 9.0, 4.0 + i % 3, sin(i * 1.05) * 9.0), p + Vector3(0, 1.6, 0), 0.2 + i * 0.22, 9, 1.6)
		9: s.ground(3, p, 5.0, 0.6, 1.7, {el = el}); s.sparks(8, 6, p + Vector3(0, 5.0, 0), 60, 0.4, 2.0, {el = "lua", radius = 5.0, speed = 1.0, grav = 2.0})
		10: s.ground(3, p, 6.0, 0.2, 2.2, {el = el}); s.omen(el, lead, true)
	_cast(s); Sound.at("vung-lon", p, 2.0) if Sound.there("vung-lon") else Sound.at("no", p, -8.0)

func _arrive() -> void:      # the moment he is there
	var p := foe.global_position; var s := _spell(); s.impact(el, p, minf(tall * 0.62, 3.4), 0.0, true); s.shape(1, 2, p, Vector4(0.0, 0.5, minf(tall * 1.4, 7.0), 1.0), 0.0, 1.1, {el = el, power = 0.8})
	if how in ["roi", "troi"]: for i in 6: s._clods(p + Vector3(cos(i * 1.05), 0, sin(i * 1.05)) * foe.wide, 1.4, 0.02)
	if foe.throne == 7: s.strike_down(p, 0.0, "set", 2.2)
	if foe.throne == 3: _stone(0.0)
	_cast(s); Fx.shake = 1.6 if how in ["roi", "troi"] else 0.9; Sound.at("no", p, 2.0)
func _roar() -> void:
	foe.body.play("howl"); Fx.shake = 1.1; Sound.at("gam-" + Sound.voice(foe), foe.global_position, 3.0); foe._cry("thay")
	var s := _spell(); s.shape(1, 2, foe.global_position, Vector4(0.0, 0.8, 7.0, 1.0), 0.45, 1.2, {el = el, power = 0.6}); _cast(s)

func _stone(k: float) -> void:      # the third stands as a statue until he is woken
	if k > 0: foe.body.process_mode = Node.PROCESS_MODE_DISABLED
	else: foe.body.process_mode = Node.PROCESS_MODE_INHERIT; foe.body.flash = 1.0
func _pose() -> void:      # where his body is, against the place he fights from
	var x := clampf(t / COMES, 0.0, 1.0); var b := foe.body; b.visible = true; b.position = Vector3.ZERO; foe.turning = 1.0; foe.cool = maxf(foe.cool, 1.0)
	match how:
		"di": b.position = Vector3(0, 0, -7.0 * (1.0 - clampf(t / ROARS, 0.0, 1.0))).rotated(Vector3.UP, foe.facing); b.pace = 7.0 / ROARS if t < ROARS - 0.15 else 0.0
		"troi": b.position.y = -tall * 1.15 * (1.0 - ease(clampf((t - COMES + 0.5) / 1.1, 0.0, 1.0), 0.35)); b.visible = t > COMES - 0.5
		"roi": b.visible = x > 0.72; b.position.y = 15.0 * (1.0 - pow(clampf((x - 0.72) / 0.28, 0.0, 1.0), 1.7))
		"ha": b.position.y = 5.0 * (1.0 - smoothstep(0.0, 1.0, clampf(t / (ROARS - 0.3), 0.0, 1.0)))
		"hien": b.visible = t > COMES + 0.05

func _physics_process(dt: float) -> void:
	if over: return
	if not is_instance_valid(foe) or foe.dead: finish(); return
	t += dt; _pose(); var steps := [[ROARS - 0.9 if how == "di" else COMES, _arrive], [ROARS, _roar], [ENDS, finish]]
	while said < 3 and t >= steps[said][0]: said += 1; steps[said - 1][1].call(); if over: return
	var k := smoothstep(0.0, 0.6, t) * (1.0 - smoothstep(LEAVES, ENDS, t)); var tall_ := get_viewport().get_visible_rect().size.y * 0.105 * k
	bars[0].offset_bottom = tall_; bars[1].offset_top = -tall_; card.modulate.a = smoothstep(NAMED, NAMED + 0.5, t) * (1.0 - smoothstep(LEAVES - 0.3, LEAVES + 0.2, t))

func look(cam: Camera3D) -> void:      # the lens; cam stands where the game would have it, and there it returns
	if over: return
	var home := cam.global_transform; var p := foe.global_position; var side := front.cross(Vector3.UP); var from: Vector3; var to: Vector3; var fov := 42.0; var up := Vector3.UP
	if t < COMES - 0.25:      # the empty place
		var x := smoothstep(0.0, 1.0, t / (COMES - 0.25)); from = p + front * lerpf(9.5, 7.6, x) + side * lerpf(2.6, 1.2, x) + up * lerpf(3.0, 1.5, x); to = p + up * tall * 0.35
	elif t < ROARS:      # from the ground up: he comes
		var x := (t - COMES + 0.25) / (ROARS - COMES + 0.25); from = p + front * lerpf(tall * 1.75, tall * 1.5, x) - side * lerpf(3.0, 2.2, x) + up * 0.45; to = p + up * tall * lerpf(0.35, 0.58, x); fov = 48.0
	elif t < NAMED:      # round his face while he roars
		var x := smoothstep(0.0, 1.0, (t - ROARS) / (NAMED - ROARS)); from = p + front.rotated(Vector3.UP, lerpf(-0.75, 0.35, x)) * (foe.wide * 0.7 + tall * 0.95) + up * tall * lerpf(0.45, 0.7, x); to = p + up * tall * 0.74; fov = 38.0
	else:      # all of him, and his name
		var x := clampf((t - NAMED) / (LEAVES - NAMED), 0.0, 1.0); from = p + front * (foe.wide * 0.6 + tall * lerpf(1.9, 1.7, x)) + side * lerpf(-0.6, 0.6, x) + up * 0.75; to = p + up * tall * 0.42; fov = 46.0
	from.y = maxf(from.y, Land.floor_at(from.x, from.z) + 0.4); var shot := Transform3D(Basis.looking_at(to - from, Vector3.UP), from); var k := smoothstep(0.0, 1.0, clampf((t - LEAVES) / (ENDS - LEAVES), 0.0, 1.0))
	cam.global_transform = shot.interpolate_with(home, k); cam.fov = lerpf(fov, 32.0, k)

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo and t > 0.3:
		get_viewport().set_input_as_handled(); if e.keycode in [KEY_SPACE, KEY_ENTER, KEY_ESCAPE]: finish()

func finish() -> void:
	if over: return
	over = true; world.film = null; world.cam.fov = 32; Spells.peace = peace; story.hero.busy = false; story.hero.safe = 1.2; world.hint.visible = hint_; story.hud.hide_ = false
	if is_instance_valid(foe):
		foe.body.position = Vector3.ZERO; foe.body.visible = true; foe.body.process_mode = Node.PROCESS_MODE_INHERIT; foe.turning = 0.0; foe.tag.modulate.a = 1.0
		if not foe.dead: foe.awake = true; foe.cool = 1.4
	queue_free()
