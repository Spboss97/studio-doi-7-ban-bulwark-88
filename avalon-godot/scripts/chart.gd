class_name Chart
extends CanvasLayer
## The map: a small round one in the corner on every land, and the great one under M, with all hundred lands on its second leaf. Cai stands on it where he stands in the world.

class Sheet_ extends Control:      # what is drawn over the land: houses, trees, people, himself
	var chart: Chart; var great := false
	func _draw() -> void: chart.paint(self, great)

const SMALL := 196.0; const INKS := [[0.62, 0.52, 0.42], [0.55, 0.62, 0.36], [0.46, 0.55, 0.40], [0.58, 0.60, 0.44], [0.50, 0.56, 0.62], [0.60, 0.62, 0.56], [0.58, 0.54, 0.50], [0.82, 0.86, 0.90], [0.50, 0.34, 0.28], [0.46, 0.44, 0.54]]
const CROWNS := ["6a5530", "8a7a30", "45592f", "5a6234", "46583c", "4a5c4a", "566038", "b4c4d0", "3c3230", "6a7490"]      # the crowns of the trees of each land
var story: Node3D; var world: Node3D; var ui; var span := 13.0; var corner := Control.new(); var leaf := Sheet_.new(); var ground := ColorRect.new(); var book := Control.new(); var here := Control.new(); var all := Control.new(); var great := Sheet_.new(); var field := ColorRect.new(); var title: Label; var tabs: Array[Button] = []; var font: Font; var face: Texture2D
var houses := []; var trees := []; var fires := []; var full := Rect2(); var next := 0.0; var bodies := []

func _init() -> void: layer = 3; process_mode = Node.PROCESS_MODE_ALWAYS

func begin(s: Node3D) -> Chart:
	story = s; world = s.world; ui = s.pack; font = ThemeDB.fallback_font; face = load("res://hinh/cai-dau.png") if ResourceLoader.exists("res://hinh/cai-dau.png") else null
	full = Land.EDGE.grow(1.4); mark(); _read()
	var hs := _pic_of(Land.hs, Land.NX, Land.NZ); var road := _pic_of(Land.road, Land.NX, Land.NZ); var w: Way = world.roads; var room := _pic_of(w.land, w.nx, w.nz)
	for g: ColorRect in [ground, field]:
		var m := ShaderMaterial.new(); m.shader = load("res://shaders/chart.gdshader"); g.material = m; g.mouse_filter = Control.MOUSE_FILTER_IGNORE; var c: Array = INKS[clampi(story.chapter, 1, 10) - 1]; var hot: bool = float(world.B.get("lava", 0.0)) > 0
		for q in [["hs", hs], ["road", road], ["room", room], ["land", Vector4(Land.X0 - Land.STEP * 0.5, Land.Z0 - Land.STEP * 0.5, Land.NX * Land.STEP, Land.NZ * Land.STEP)], ["room_at", Vector4(w.x0 - Way.CELL * 0.5, w.z0 - Way.CELL * 0.5, w.nx * Way.CELL, w.nz * Way.CELL)], ["edge", Vector4(Land.EDGE.position.x, Land.EDGE.position.y, Land.EDGE.size.x, Land.EDGE.size.y)], ["tint", Vector3(c[0], c[1], c[2])], ["wet", Vector3(0.80, 0.32, 0.12) if hot else Vector3(0.30, 0.44, 0.50)], ["round_", g == ground]]: m.set_shader_parameter(q[0], q[1])
	corner.set_anchors_preset(Control.PRESET_TOP_RIGHT); corner.offset_left = -SMALL - 22; corner.offset_right = -22; corner.offset_top = 18; corner.offset_bottom = 18 + SMALL; corner.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(corner)
	for q in [ground, leaf]: q.set_anchors_preset(Control.PRESET_FULL_RECT); q.mouse_filter = Control.MOUSE_FILTER_IGNORE; corner.add_child(q)
	leaf.chart = self; world.clock.position.y += SMALL + 4; world.tally.position.y += SMALL + 4; world.tall_ += SMALL + 4; _book(); return self

func mark() -> void: story.bag.done["qua:" + world.key] = 1      # he has been here

func _pic_of(a: PackedFloat32Array, x: int, y: int) -> ImageTexture: var i := Image.create_from_data(x, y, false, Image.FORMAT_RF, a.to_byte_array()); i.convert(Image.FORMAT_RH); return ImageTexture.create_from_image(i)

func _read() -> void:      # houses and trees of this land
	for q in world.plan.get("things", []) + world.plan.get("border", []):
		var n := String(q[0]); var p := Vector2(q[1], q[2])
		if n in world.TREES or n in world.TURNED: trees.append([p, 0.95 + 0.25 * fposmod(p.x * 7.3 + p.y * 3.1, 1.0)]); continue
		if n == "campfire": fires.append(p); continue
		var k: Array = world.known(n); if k.is_empty() or k[1].y <= 0 or k[1].x * k[1].y < 3.4 or n.contains("bridge") or n.contains("pier"): continue
		houses.append([p, k[1], deg_to_rad(float(q[3]) if q.size() > 3 and (q[3] is float or q[3] is int) else 0.0)])

func _process(dt: float) -> void:
	corner.visible = not story.hud.hide_ and not Speech.on and world.clock.visible and not book.visible
	if book.visible: return
	next -= dt
	if next < 0.0:      # who is near is looked up ten times a second, he himself moves in every picture
		next = 0.1; bodies.clear(); var me := _me()
		for b: Beast in world.herd.all: if b.life > 0 and b.at.distance_squared_to(me) < span * span: bodies.append(b)
	var o := _me() - Vector2(span, span); (ground.material as ShaderMaterial).set_shader_parameter("view", Vector4(o.x, o.y, 2 * span, 2 * span)); leaf.queue_redraw()

func _me() -> Vector2: var p: Vector3 = story.hero.global_position; return Vector2(p.x, p.z)
func _flat(n: Node3D) -> Vector2: return Vector2(n.global_position.x, n.global_position.z)

## Where a place of the land lies on this leaf. The small one keeps what matters on its rim.
func put(c: Control, p: Vector2, big: bool) -> Vector2: return (p - full.position) / full.size * c.size if big else c.size * 0.5 + (p - _me()) * c.size.x / (2.0 * span)
func paint(c: Control, big: bool) -> void:
	var k := c.size.x / full.size.x if big else c.size.x / (2.0 * span); var mid := c.size * 0.5; var rim := c.size.x * 0.5 - 13.0
	var seen := func(p: Vector2, grow := 0.0) -> bool: return Rect2(Vector2.ZERO, c.size).grow(-2).has_point(p) if big else p.distance_to(mid) < rim + 4.0 - grow
	var crown := Color(CROWNS[clampi(story.chapter, 1, 10) - 1])
	for t in trees:
		var p := put(c, t[0], big); if not seen.call(p, t[1] * k): continue
		c.draw_circle(p + Vector2(1, 2) * k * 0.05, t[1] * k * 0.62, Color(0.12, 0.13, 0.09, 0.55)); c.draw_circle(p, t[1] * k * 0.55, crown); c.draw_circle(p - Vector2(0.16, 0.18) * k, t[1] * k * 0.26, crown.lightened(0.22))
	for b in Land.BRIDGES:
		var a: Vector2 = b[0]; var e_: Vector2 = b[1]; var p := put(c, a, big); var q := put(c, e_, big); var half: float = float(b[2]) * k; var d := (q - p).normalized(); var n := int(p.distance_to(q) / (5.0 if big else 3.0)); if not (seen.call(p, 0.0) and seen.call(q, 0.0)): continue
		c.draw_line(p, q, Color("3a2616"), half * 2 + 3); c.draw_line(p, q, Color("a67c4c"), half * 2)
		for i in n: var x := p + d * (i + 0.5) * p.distance_to(q) / n; c.draw_line(x - d.orthogonal() * half, x + d.orthogonal() * half, Color(0.22, 0.14, 0.08, 0.75), 1.0)
	for h in houses:
		var p := put(c, h[0], big); if not seen.call(p, h[1].length() * 0.5 * k): continue
		c.draw_set_transform(p, -h[2]); var s: Vector2 = h[1] * k; c.draw_rect(Rect2(-s / 2 + Vector2(2, 3), s), Color(0, 0, 0, 0.35)); c.draw_rect(Rect2(-s / 2, s), Color("7c4a34")); c.draw_rect(Rect2(-s / 2, Vector2(s.x, s.y / 2)), Color("965c40")); c.draw_rect(Rect2(-s / 2, s), Color("2e1c14"), false, 1.5); c.draw_line(Vector2(-s.x / 2, 0), Vector2(s.x / 2, 0), Color("2e1c14"), 1.0); c.draw_set_transform(Vector2.ZERO)
	for f in fires:
		var p := put(c, f, big); if seen.call(p): c.draw_circle(p, 4.5, Color("3a1c0c")); c.draw_circle(p, 3.2, Color("ff9a3c"))
	if big:
		for b in world.herd.all: if is_instance_valid(b) and b.life > 0: _dot(c, put(c, b.at, big), 4.0 if b.elite else 2.6, Color("d8402c"))
	if not big:
		for b in bodies:
			if not is_instance_valid(b) or b.life <= 0: continue
			var p := put(c, b.at, big); if seen.call(p): _dot(c, p, 4.6 if b.elite else 3.0, Color("e8452e"))
	for l in story.garden:
		if not is_instance_valid(l) or l.taken: continue
		var p := put(c, Vector2(l.to.x, l.to.z), big); if seen.call(p): _dot(c, p, 2.4, Color("7ee070"))
	for f in story.foes: if is_instance_valid(f) and not f.dead: _sign(c, _keep(put(c, _flat(f), big), mid, rim, big), Color("a01c14"), "!", big, f.tag.text.split("\n")[0])
	var names := []
	for f in world.folk:
		var p := put(c, _flat(f), big); var trade: String = {"tho_ren": "vk-kiem_bang", "lai_buon": "vp-thuoc_mau", "nesta": "vp-thuoc_mau", "nguoi:ren": "vk-kiem_bang", "nguoi:thuoc": "vp-thuoc_mau", "nguoi:vu_khi": "vk-kiem_linh", "nguoi:giap": "tb-giap_tam", "nguoi:duoc": "vp-thuoc_xanh", "nguoi:luong": "vp-thit", "nguoi:quang": "vp-quang_sao", "nguoi:trang_suc": "tb-phu_trang", "nguoi:tap_hoa": "vp-chia_khoa"}.get(f.id, ""); if not seen.call(p): continue
		if f.id == Craft.want(story.chapter) and story.trade.stage() < 2: _sign(c, p, Color("c89020"), "?", big)
		elif trade: _icon(c, p, trade, big)
		else: _dot(c, p, 4.5 if big else 3.6, Color("ffe08a"))
		if big: names.append([p, String(f.who)])
	for q in world.errand.signs():      # who asks for something, and where it is to be done
		var p := _keep(put(c, q[0], big), mid, rim, big); _sign(c, p, q[2], q[1], big, q[3] if big else "")
	for b in story.trade.bells:
		var p := _keep(put(c, _flat(b), big), mid, rim, big or not b.bound); if seen.call(p): _icon(c, p, "vp-chuong_tay", big, Color("ffd070") if b.bound else Color("8fb8c8"))
	if is_instance_valid(world.ally):
		var p := put(c, _flat(world.ally), big); if seen.call(p): _dot(c, p, 4.5, Color("78c8ff"))
	if story.brood.house: var p := _keep(put(c, story.brood.house.flat(), big), mid, rim, big); if seen.call(p): _icon(c, p, "trung-soi-03", big, Color("ffb070")); if big: names.append([p, "Nhà Ấp"])
	if is_instance_valid(story.brood.pet):
		var p := put(c, story.brood.pet.at, big); if seen.call(p): _dot(c, p, 3.6, Color("8fe0c0"))
	var e := _keep(put(c, Vector2(world.plan.exit[0], world.plan.exit[1]), big), mid, rim, big); c.draw_colored_polygon(PackedVector2Array([e + Vector2(0, -9), e + Vector2(8, 6), e + Vector2(-8, 6)]), Color("14301a")); c.draw_colored_polygon(PackedVector2Array([e + Vector2(0, -6), e + Vector2(5.5, 4.5), e + Vector2(-5.5, 4.5)]), Color("8ef0a0"))
	if big:
		names.append([e, "Lối ra"]); var taken: Array[Rect2] = []
		for n in names:      # names give way to each other
			n[1] = Names.of(n[1])
			var w := font.get_string_size(n[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x; var r := Rect2(clampf(n[0].x - w / 2, 4, c.size.x - w - 4), n[0].y + 9, w, 17)
			for i in 8:
				if taken.any(func(q): return q.intersects(r)): r.position.y += 17
			taken.append(r); c.draw_string_outline(font, r.position + Vector2(0, 14), n[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 15, 5, Color(0.10, 0.08, 0.06, 0.9)); c.draw_string(font, r.position + Vector2(0, 14), n[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Color("fff0d0"))
	_self(c, put(c, _me(), big), 21.0 if big else 13.0)

func _keep(p: Vector2, mid: Vector2, rim: float, big: bool) -> Vector2: return p if big else mid + (p - mid).limit_length(rim)
func _dot(c: Control, p: Vector2, r: float, col: Color) -> void: c.draw_circle(p, r + 1.3, Color(0.08, 0.05, 0.03, 0.85)); c.draw_circle(p, r, col)
func _sign(c: Control, p: Vector2, col: Color, t: String, big: bool, name_ := "") -> void:
	var r := 11.0 if big else 8.5; _dot(c, p, r, col); var s := int(r * 1.7); c.draw_string(font, p + Vector2(-r, s * 0.36), t, HORIZONTAL_ALIGNMENT_CENTER, r * 2, s, Color.WHITE)
	name_ = Names.of(name_)
	if big and name_: var w := font.get_string_size(name_, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x; c.draw_string_outline(font, p + Vector2(-w / 2, -16), name_, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, 5, Color(0.10, 0.03, 0.02, 0.9)); c.draw_string(font, p + Vector2(-w / 2, -16), name_, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color("ffb0a0"))
func _icon(c: Control, p: Vector2, id: String, big: bool, ring := Color("e8d8b0")) -> void: var r := 14.0 if big else 8.0; c.draw_circle(p, r + 1.5, ring); c.draw_circle(p, r, Color("1c1814")); var t := Items.picture(id); if t: c.draw_texture_rect(t, Rect2(p - Vector2(r, r) * 0.86, Vector2(r, r) * 1.72), false)
func _self(c: Control, p: Vector2, r: float) -> void:      # his own head, and whither he looks
	var d := Vector2(sin(story.hero.facing), cos(story.hero.facing)); var s := d.orthogonal(); c.draw_colored_polygon(PackedVector2Array([p + d * (r + 11), p + s * r * 0.80 + d * r * 0.62, p - s * r * 0.80 + d * r * 0.62]), Color("ffd070")); c.draw_circle(p, r + 2.5, Color("ffd070")); c.draw_circle(p, r, Color("2a3a48"))
	if face: c.draw_texture_rect(face, Rect2(p - Vector2(r, r), Vector2(r, r) * 2), false)
	if not face: c.draw_circle(p, r * 0.5, Color.WHITE)

# ---------------------------------------------------------------- the great map
func _book() -> void:
	book.set_anchors_preset(Control.PRESET_FULL_RECT); book.visible = false; add_child(book); var dim := ColorRect.new(); dim.color = Color(0, 0, 0, 0.62); dim.set_anchors_preset(Control.PRESET_FULL_RECT); book.add_child(dim)
	var root := Panel.new(); root.set_anchors_preset(Control.PRESET_CENTER); root.offset_left = -760; root.offset_right = 760; root.offset_top = -425; root.offset_bottom = 425; root.add_theme_stylebox_override("panel", ui._box(BagUi.INK, Color("8a6a38"), 2, 20)); book.add_child(root)
	title = ui._label("", 27, Color("f2e2c0")); title.position = Vector2(26, 14); root.add_child(title); var x: Button = ui._button("Đóng  (M)", close); x.position = Vector2(1385, 14); root.add_child(x)
	for i in 2: var b: Button = ui._button(["Nơi này", "Tất cả map"][i], turn.bind(i)); b.position = Vector2(1090 + i * 120, 14); root.add_child(b); tabs.append(b)
	for q in [here, all]: q.position = Vector2(26, 66); q.size = Vector2(1468, 768); root.add_child(q)
	var k := minf(1468.0 / full.size.x, 726.0 / full.size.y); var s := full.size * k
	for q in [field, great]: q.position = Vector2((1468 - s.x) / 2, 0); q.size = s; q.mouse_filter = Control.MOUSE_FILTER_IGNORE; here.add_child(q)
	(field.material as ShaderMaterial).set_shader_parameter("view", Vector4(full.position.x, full.position.y, full.size.x, full.size.y)); great.chart = self; great.great = true; great.clip_contents = true
	var keys: Label = ui._label("Mặt Cai: bạn đang ở đây     ▲ lối ra     chuông: điểm hồi sinh (vàng là đã lưu)     kiếm: thợ rèn     bình: bán thuốc     ? ! có việc nhờ, vàng là chỗ cần tới     N: sổ nhiệm vụ     chấm đỏ: quái     chấm xanh lá: cây hái được", 15, Color(1, 1, 1, 0.65)); keys.position = Vector2(0, 738); keys.size.x = 1468; keys.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; here.add_child(keys)

func open(tab := 0) -> void:
	if story.hero.down or story.hero.busy: return
	Sound.flat("nut"); book.visible = true; corner.visible = false; story.hero.busy = true; get_tree().paused = true; turn(tab)
func close() -> void: Sound.flat("nut"); book.visible = false; story.hero.busy = false; get_tree().paused = false
func _input(e: InputEvent) -> void:
	if not (e is InputEventKey and e.pressed and not e.echo): return
	if book.visible and e.physical_keycode in [KEY_M, KEY_ESCAPE]: close(); get_viewport().set_input_as_handled()
	elif book.visible and e.physical_keycode == KEY_TAB: turn(1 if here.visible else 0); get_viewport().set_input_as_handled()
	elif corner.visible and e.physical_keycode in [KEY_MINUS, KEY_EQUAL]: span = clampf(span * (1.25 if e.physical_keycode == KEY_MINUS else 0.8), 8.0, 26.0); get_viewport().set_input_as_handled()      # farther, nearer

func turn(i: int) -> void:
	here.visible = i == 0; all.visible = i == 1; title.text = "Chương %d · %s" % [story.chapter, str(world.plan.get("name", ""))] if i == 0 else "Avalon · 10 vùng đất, 128 map"
	for k in 2: tabs[k].modulate = Color("ffd890") if k == i else Color(1, 1, 1, 0.75)
	great.queue_redraw(); if i == 1 and all.get_child_count() == 0: _lands()

func _lands() -> void:      # every chapter a row: its ten maps, then the two hidden ones, unknown until he has found them
	var list: Array = JSON.parse_string(FileAccess.get_file_as_string("res://maps/danh-sach.json")); var done: Dictionary = story.bag.done
	for r in list.size():
		var y := r * 76.5; var head: Label = ui._label("%d. %s" % [r + 1, list[r].name], 16, Color("f0d8a0") if r + 1 == story.chapter else Color("d8d0c0"), 150); head.position = Vector2(0, y + 14); all.add_child(head); var row := Land.row_of(r + 1, list[r].maps)
		for key: String in Hidden.of_chapter(r + 1): row.append({"key": key, "name": Hidden.all()[key].name, "an": true})
		var step := minf(101.3, 1314.0 / row.size())
		for i in row.size():
			var m: Dictionary = row[i]; var on: bool = m.key == world.key; var known: bool = on or done.has("qua:" + m.key) or done.has(Hidden.mark(m.key)); var secret: bool = m.has("an") and not known
			var p := Panel.new(); p.position = Vector2(154 + i * step, y); p.size = Vector2(step - 5.0, 71); p.add_theme_stylebox_override("panel", ui._box(Color("1a1c20"), Color("ffd070") if on else Color(0.6, 0.8, 1.0, 0.35) if m.has("an") else Color(1, 1, 1, 0.16), 3 if on else 1, 2)); p.tooltip_text = "Map ẩn, chưa tìm ra" if secret else "%s%s" % [m.name, "" if known else "\nChưa đến"]; all.add_child(p)
			var t := TextureRect.new(); t.texture = null if secret else load("res://scripts/menu.gd").small(m.key); t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.position = Vector2(3, 3); t.size = Vector2(step - 11.0, 48); t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED; t.clip_contents = true; t.mouse_filter = Control.MOUSE_FILTER_IGNORE; t.modulate = Color.WHITE if known else Color(0.42, 0.42, 0.46); p.add_child(t)
			var l: Label = ui._label("?" if secret else String(m.name), 10, Color("ffe6b0") if on else Color(1, 1, 1, 0.85 if known else 0.5)); l.autowrap_mode = TextServer.AUTOWRAP_OFF; l.clip_text = true; l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS; l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; p.add_child(l); l.position = Vector2(3, 52); l.size = Vector2(90, 16)
			if not on or not face: continue
			var c := TextureRect.new(); c.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; c.texture = face; c.position = Vector2(29, 6); c.size = Vector2(38, 38); p.add_child(c)
