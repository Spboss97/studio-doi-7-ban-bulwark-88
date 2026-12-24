class_name Bond
extends Node
## Between Cai and the creature that goes with him: E beside it opens what he can do (stroke it, feed it from his hand, tell it to follow, to wait or to attack, look at what it wears); Y goes from one order to the next.
## Fondness stands in its book (bond, 0 to 100): strokes and food from the hand make it grow; a fond one strikes up to a tenth harder (Pet.strength), one of one heart with him gets up sooner.

const LEVELS := [[0.0, "Còn lạ"], [25.0, "Quen hơi"], [60.0, "Thân thiết"], [99.0, "Một lòng"]]
const STROKE := 6.0; const HAND := 8.0; const AGAIN := 40.0      # so much for a stroke, for a meal from the hand; and how long until a stroke counts again
const SAYS := {"soi": "Con sói ngước nhìn, đuôi đưa nhẹ.", "qua_sat": "Con quạ nghiêng đầu, một mắt nhìn vào tay anh.", "coc_dam": "Con cóc phồng cổ, kêu một tiếng trầm.", "doi_do": "Con dơi khép cánh lại, tai xoay về phía anh.", "dom_lua": "Đốm lửa cháy dịu xuống, chỉ còn ấm.", "nhen_dem": "Con nhện gõ nhẹ hai chân trước xuống đất."}
var brood: Brood; var story: Node3D; var speech := Speech.new(); var choices := []; var shut := 0.0; var wait := 0.0; var at_it := false; var strokes := 0; var layer := CanvasLayer.new()

func begin(b: Brood) -> Bond: brood = b; story = b.story; name = "tinh_than"; layer.layer = 3; add_child(layer); layer.visible = false; speech.bag = story.bag; layer.add_child(speech); return self
static func called(p: Dictionary) -> String:
	var n: String = LEVELS[0][1]; for q in LEVELS: if float(p.get("bond", 0.0)) >= q[0]: n = q[1]
	return n
func pet() -> Pet: return brood.pet if is_instance_valid(brood.pet) else null
func keeps() -> bool: return layer.visible or at_it or shut > 0      # E is his now
func near() -> bool:
	var p := pet(); var h: Hero = story.hero; return p != null and not p.down and p.foe == null and not at_it and not h.busy and not h.down and h.speed < 0.3 and h.sits.is_empty() and p.at.distance_to(story.world.herd.here()) < 3.0 + p.r and not brood.hunted()

func open() -> void:
	if keeps() or not near(): return
	var p := pet(); var h: Hero = story.hero; layer.visible = true; h.busy = true; h.facing = atan2(p.at.x - h.global_position.x, p.at.y - h.global_position.z); h.body.look_to(p.body); p.body.look_to(h.body, 0.9); Sound.at("keu-" + p.kind, p.global_position, -10.0)
	speech.show_(Cast.KINDS[p.kind][0], called(p.data), SAYS[p.kind], p.body); var l := [["Vuốt ve", stroke, Color("ffd0c0")]]
	for f: String in Brood.FOODS[p.kind]: if story.bag.count(f) > 0: l.append([Names.of("Cho ăn tận tay: %s") % Items.name_of(f).to_lower(), feed.bind(f), Color("d8f0b0")])
	for o: String in Pet.ORDERS: if o != p.order: l.append([Pet.ORDERS[o], func(): close(); order(o), Color("bfe0ff")])
	l.append(["Đồ nó mang", func(): close(); shut = 0.0; brood.open(); brood.slot = "co"; brood.fill(), Color("ffd98a")]); l.append(["Thôi", close]); choices = l; speech.offer(l, choose)
func choose(i: int) -> void: if layer.visible and i < choices.size(): var f: Callable = choices[i][1]; f.call()
func close() -> void:
	if not layer.visible: return
	layer.visible = false; speech.visible = false; speech.offer([]); Speech.on = false; shut = 0.25; choices = []; story.hero.busy = false; story.hero.body.look_to(null); if pet(): pet().body.look_to(null)
func _exit_tree() -> void: Speech.on = false

func _process(dt: float) -> void:
	shut = maxf(0.0, shut - dt); wait = maxf(0.0, wait - dt)
	if layer.visible and (pet() == null or pet().down or story.hero.down or brood.hunted()): close()      # somebody comes: hands free
func _input(e: InputEvent) -> void:
	if not layer.visible or not (e is InputEventKey and e.pressed and not e.echo): return
	var k: int = e.physical_keycode if e.physical_keycode else e.keycode
	if k == KEY_ESCAPE: close()
	elif k >= KEY_1 and k <= KEY_9: choose(k - KEY_1)
	elif k in [KEY_E, KEY_SPACE, KEY_ENTER]: speech.finish()
	elif k == KEY_F10: return
	get_viewport().set_input_as_handled()

# ---------------------------------------------------------------- orders
func order(o: String) -> void:
	var p := pet(); if p == null or p.down: return
	p.tell_(o); Sound.at("keu-" + p.kind, p.global_position, -8.0); story.hud.tell({"theo": "Nó sẽ đi theo và đỡ đòn cho anh.", "cho": "Nó đứng chờ ở đây. Nhấn Y để gọi về.", "danh": "Nó sẽ lao vào mọi con quái ở gần."}[o], Brood.pic_of("thu", p.data))
func next_order() -> void: var p := pet(); if p and not keeps(): var l := Pet.ORDERS.keys(); order(l[(l.find(p.order) + 1) % l.size()])

# ---------------------------------------------------------------- hand and head
func fonder(n: float) -> void:
	var p := pet(); var was := called(p.data); p.data.bond = minf(100.0, float(p.data.get("bond", 0.0)) + n); story.unsaved = 1.0
	if called(p.data) != was: story.hud.shout("%s: %s" % [Names.of(Cast.KINDS[p.kind][0]), Names.of(called(p.data))], 1.8); Sound.flat("bi-mat")
func stroke() -> void:
	close(); if not await _together(): return
	var p := pet(); strokes += 1; p.body.jolt(story.hero.global_position, 0.35); Sound.at("keu-" + p.kind, p.global_position, -6.0); _glow(p, Color("ff9ab0"))
	if wait <= 0: wait = AGAIN; fonder(STROKE)
	else: story.hud.tell("Nó thích được vuốt, nhưng vừa được vuốt rồi.", Brood.pic_of("thu", p.data))
	await _part()
func feed(food: String) -> void:
	close(); var p := pet(); if p.data.full > 92.0: story.hud.tell("Nó no rồi.", Brood.pic_of("thu", p.data)); return
	if not await _together(): return
	p = pet(); var i: int = brood.book().out; var t := Thing.make(food); story.add_child(t); var box := t.look.mesh.get_aabb(); t.scale = Vector3.ONE * (0.16 / maxf(0.01, box.get_longest_axis_size())); var h: Hero = story.hero; var from := h.global_position + Vector3(sin(h.facing), 0, cos(h.facing)) * 0.35 + Vector3(0, 0.85, 0); var b := p.body.skel.find_bone("jaw"); if b < 0: b = p.body.skel.find_bone("jawL")
	t.global_position = from; p.body.play("attack1", 0.6); var w := t.create_tween(); w.tween_method(func(x: float): if is_instance_valid(p): t.global_position = from.lerp(p.body.skel.global_transform * p.body.skel.get_bone_global_pose(b).origin, x), 0.0, 1.0, 0.55); w.tween_callback(t.queue_free)
	await get_tree().create_timer(0.55, false).timeout
	if pet(): brood.feed(i, food); _glow(pet(), Color("b8f090")); fonder(HAND)
	await _part()
func _glow(p: Pet, c: Color) -> void: story.hero.cast(Spells.shine(p.global_position, c, 0.55))
func _together() -> bool:      # it comes before him, he bends down to it
	var p := pet(); var h: Hero = story.hero; if p == null or p.down: return false
	at_it = true; h.busy = true; var me: Vector2 = story.world.herd.here(); var d := (p.at - me).normalized() if p.at.distance_to(me) > 0.05 else Vector2(sin(h.facing), cos(h.facing)); var spot := me + d * (0.62 + p.r + p.long * 0.75)
	for k in 12: var q := me + d.rotated((k + 1) / 2 * 0.5 * (1 if k % 2 else -1)) * (0.62 + p.r + p.long * 0.75); if story.world.roads.room(q) > 0.25 and story.world.roads.straight(me, q, 0.15): spot = q; break
	p.visit = spot; var t := 0.0; h.body.look_to(p.body)
	while t < 2.6 and pet() and p.at.distance_to(spot) > 0.14:
		h.facing = lerp_angle(h.facing, atan2(p.at.x - me.x, p.at.y - me.y), 0.15); await get_tree().physics_frame; t += get_physics_process_delta_time(); if brood.hunted() or h.down: _let(); return false
	if pet() == null: _let(); return false
	h.facing = atan2(p.at.x - me.x, p.at.y - me.y); p.body.look_to(h.body, 1.0); h.pick_up(); await get_tree().create_timer(0.45, false).timeout
	if not is_inside_tree() or pet() == null or p.down or h.down: _let(); return false
	return true
func _part() -> void:
	await get_tree().create_timer(0.9, false).timeout
	if is_inside_tree(): _let()
func _let() -> void:
	at_it = false; shut = 0.25; story.hero.busy = false; story.hero.body.look_to(null); if pet(): pet().visit = Vector2.INF; pet().body.look_to(null)
