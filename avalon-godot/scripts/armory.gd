extends "res://scripts/gallery.gd"
## The armory: every weapon in Cai's hands, everything he can wear or find, and every skill of the game shown again and again.
## Mouse: drag turns, wheel nears. Up/down: the next one. Left/right: the next chapter of the list. Space: once more. G: people and monsters. Esc: back to the camp.
## After "--": test [part/of] | shots DIR [names]

const HEADS := {"vk": "VŨ KHÍ", "tb": "TRANG BỊ", "vp": "ĐỒ NHẶT ĐƯỢC", "end": "ĐÒN KẾT CỦA CAI", "bell": "CHUÔNG VÀ CỘNG HƯỞNG", "mob": "CHIÊU CỦA QUÁI", "king": "TUYỆT CHIÊU CỦA TRÙM", "combo": "ĐÒN NỐI CỦA TRÙM", "phu": "CHIÊU CỦA TRÙM PHỤ", "vua": "SẮC LỆNH CỦA VUA KHÔNG TÊN"}
const ENDS := [["thuong", "set", "Lôi Thương Giáng"], ["kiem", "thanh", "Trảm Quang"], ["nang", "lua", "Địa Hỏa"], ["dao", "doc", "Song Nha Độc"], ["cung", "gio", "Tam Tiễn"], ["gay", "bang", "Băng Trụ"]]
var all := []; var at := 0; var hero := Hero.new(); var foe: Actor; var shown: Thing; var spell: Spells; var again := 0.0; var info := VBoxContainer.new(); var arena: MeshInstance3D; var side := Node3D.new(); var still := false

func _ready() -> void:
	Names.begin()
	for id in Items.ALL: all.append([("vk" if Items.place(id) == "vk" else "tb"), id, Items.name_of(id)])
	for id in Items.GOODS: all.append(["vp", id, Items.name_of(id)])
	for e in ENDS: all.append(["end", e, "%s: %s" % [Items.KINDS[e[0]], e[2]]])
	for c in 11: all.append(["bell", c, "Sóng chuông" if c == 0 else "Hồi %d: %s" % [c, Items.name_of("vk-" + String(Items.RES[c - 1][1]))]])
	for s in Spells.MOB: all.append(["mob", s, Spells.MOB[s]])
	for c in 11: for s in Spells.THRONES[c]: all.append(["king", s, Spells.KING[s], c + 1])
	for c in 10: all.append(["combo", c + 1, Spells.COMBO[c]])
	for c in 10: for k in 3: all.append(["phu", "%d-%d" % [c + 1, k + 1], Feats.NAMES[c][k], c + 1, k])
	for n: String in King.DECREES: all.append(["vua", n, Decree.CALLED[n], King.DECREES[n][3]])
	var order := HEADS.keys(); var n := 0; for e in all: e.append(n); n += 1
	all.sort_custom(func(a, b): var x := order.find(a[0]); var y := order.find(b[0]); return x < y if x != y else a[-1] < b[-1])
	_room(); _panel(); add_child(cam); cam.fov = 28; cam.make_current(); hero.driven = true; hero.build(); stage.add_child(hero); add_child(side); far = 5.2
	arena = MeshInstance3D.new(); var pl := PlaneMesh.new(); pl.size = Vector2(80, 80); arena.mesh = pl; var fm := StandardMaterial3D.new(); fm.albedo_color = Color("2a2d2e"); fm.roughness = 0.9; arena.material_override = fm; add_child(arena)
	var a := OS.get_cmdline_user_args()
	if a and has_method("_do_" + a[0]): still = a[0] == "shots"; await get_tree().process_frame; call("_do_" + a[0], a[1] if a.size() > 1 else ""); return
	show_(0)

func _panel() -> void:
	add_child(ui); list.focus_mode = Control.FOCUS_NONE; list.add_theme_font_size_override("font_size", 17); list.add_theme_stylebox_override("panel", _style(Color(0.075, 0.085, 0.095, 0.88), Color(1, 1, 1, 0.08))); list.fixed_icon_size = Vector2i(34, 34); list.set_anchors_and_offsets_preset(Control.PRESET_LEFT_WIDE); list.offset_left = 20; list.offset_top = 20; list.offset_bottom = -20; list.offset_right = 340; ui.add_child(list)
	var head := ""
	for i in all.size():
		if all[i][0] != head: head = all[i][0]; var h := list.add_item("%s (%d)" % [HEADS[head], all.filter(func(e): return e[0] == head).size()], null, false); list.set_item_custom_fg_color(h, Color("e8b860"))
		var thing: bool = head in ["vk", "tb", "vp"]; var k := list.add_item(all[i][2], Items.picture(all[i][1]) if thing else null); list.set_item_metadata(k, i); if thing: list.set_item_custom_fg_color(k, Items.col(all[i][1]).lightened(0.2))
	list.item_selected.connect(func(k: int): if list.get_item_metadata(k) != null: show_(list.get_item_metadata(k)))
	info.position = Vector2(372, 24); info.custom_minimum_size.x = 430; info.add_theme_constant_override("separation", 6); ui.add_child(info)
	acts.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE); acts.offset_left = 372; acts.offset_top = -62; acts.offset_bottom = -22; acts.offset_right = -20; acts.add_theme_constant_override("separation", 8); ui.add_child(acts)
	acts.add_child(_button("Xem lại (Space)", false, func(): again = 0.0)); acts.add_child(_button("Xoay", false, func(): spin = not spin)); acts.add_child(_button("Nhân vật và quái (G)", false, func(): get_tree().change_scene_to_file("res://bo-suu-tap.tscn"))); acts.add_child(_button("Về trại (Esc)", false, func(): get_tree().change_scene_to_file("res://main.tscn")))

func _say(t: String, size := 18, col := Color("e8e0d0")) -> void:
	var l := Label.new(); l.text = Called.fit(t); l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.custom_minimum_size.x = 430; l.add_theme_font_size_override("font_size", size); l.add_theme_color_override("font_color", col); l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.9)); info.add_child(l)

func _clean() -> void:
	for q in [foe, shown]: if is_instance_valid(q): q.queue_free()
	foe = null; shown = null; for q in side.get_children(): q.queue_free()
	for q in stage.get_children(): if q is Spells: q.queue_free()
	for p in hero.bag.worn.keys(): hero.bag.off(p)

func show_(i: int) -> void:
	_clean(); at = i; var e: Array = all[i]; var t: String = e[0]; var skill: bool = not t in ["vk", "tb", "vp"]; stage.get_child(0).visible = not skill; arena.visible = skill; again = 0.35; wide = 1.9; hero.visible = t != "vp"; hero.position = Vector3.ZERO; hero.facing = 0.0; hero.turned = 0.0; hero.bag.worn.clear()
	for q in info.get_children(): q.queue_free()
	if not skill:
		var id: String = e[1]; var c := Items.col(id); _say(e[2], 32, c); hero.bag.things = [{"id": "vk-kiem_linh", "forge": 0, "new": false}]
		if t == "vp": var g: Array = Items.GOODS[id]; _say("Đồ dùng", 17, Color(1, 1, 1, 0.65)); _say(g[2])
		else:
			var w := t == "vk"; _say("%s · %s" % [Items.RANKS[Items.rank(id)], Items.PLACE_NAMES[Items.place(id)]] if not w else "%s · %s · %s" % [Items.RANKS[Items.rank(id)], Items.KINDS[Gear.kind_of(id)], Items.NATURES[Items.element(id)]], 17, Color(1, 1, 1, 0.65)); var g := Items.gives(id, 0)
			for k in g: if g[k] != 0: _say("%+d%s %s" % [g[k], "" if k == "mau" else "%", Items.GIVES[k]], 18, Color("a8e89a") if g[k] > 0 else Color("f09080"))
			_say("“%s”" % Items.ALL[id][3], 17, Color("d8ccb0"))
			if Items.chapter(id): var p: Array = Items.RES[Items.chapter(id) - 1]; _say("Di vật hồi %d. Đi cùng %s thì cộng hưởng: %s." % [Items.chapter(id), Items.name_of("vk-" + p[1] if not w else "tb-" + p[0]), Spells.RESONANCE[Items.chapter(id) - 1].to_lower()], 17, Color("ffc864"))
			hero.bag.things.append({"id": id, "forge": 1, "new": false}); if w: hero.bag.worn = {"vk": 1}
			else: hero.bag.worn = {"vk": 0, Items.place(id): 1}
		shown = Thing.make(id, 1); side.add_child(shown); var box := shown.look.mesh.get_aabb(); var s := (1.5 if t == "vk" else 0.72 if t == "tb" else 1.1) / maxf(box.size.y, maxf(box.size.x, box.size.z)); shown.scale = Vector3.ONE * s; shown.position = -(box.get_center() * s); side.visible = true
	else:
		side.visible = false; hero.bag.things = [{"id": "vk-kiem_linh", "forge": 0, "new": false}]; hero.bag.worn = {"vk": 0}; wide = 3.9
		if t == "end": hero.bag.things.append({"id": _best(e[1][0], e[1][1]), "forge": 3, "new": false}); hero.bag.worn = {"vk": 1}
		if t == "bell" and e[1] > 0: var p: Array = Items.RES[e[1] - 1]; hero.bag.things = [{"id": "vk-" + p[1], "forge": 1, "new": false}, {"id": "tb-" + p[0], "forge": 0, "new": false}]; hero.bag.worn = {"vk": 0, "phu": 1}
		var who := ""; var clan := 0
		if t == "mob":
			for k in Cast.KINDS:
				for c in 11: if who == "" and e[1] in Spells.skills_of(k, (c + e[-1]) % 11): who = k; clan = (c + e[-1]) % 11
			if who == "": who = "cung_gai"
		elif t in ["king", "combo"]: var c: int = e[3] if t == "king" else e[1]; who = Foe.STAND_IN[c - 1][0]; clan = Foe.STAND_IN[c - 1][1]
		if t == "phu": foe = Actor.make("phu_%02d" % e[3]); wide = 5.6; if e[3] == 10: Gear.arm(foe, "vk-kiem_linh", 2); foe.hung["vk"].get_child(0).scale *= 1.72
		if who: foe = Cast.beast(who, clan); wide = 3.9 if t == "mob" else 4.9; if t != "mob": foe.scale = Vector3.ONE * clampf(2.6 / (float(foe.body.meta.get("tall", 1.4)) * foe.size), 1.1, 1.8)
		if t == "vua": foe = Actor.make(King.shape_for(int(e[3]))); wide = 8.5
		if foe: stage.add_child(foe); foe.position = Vector3(-2.3 if t == "mob" else -3.6 if t in ["phu", "vua"] else -3.0, 0, 0.3); hero.position = Vector3(1.5, 0, -0.2); hero.facing = -PI / 2; hero.turned = -PI / 2; foe.rotation.y = Fx.yaw(hero.position - foe.position)
		_say(e[2], 32, Color("f2d8a0")); _say({"end": "Đòn thứ ba của mỗi loại vũ khí. Màu và nguyên tố theo vũ khí đang cầm; rèn càng cao thì đòn càng rộng.", "bell": "Phím Q. Đẩy lùi và làm choáng mọi quái quanh Cai." + (" Cộng hưởng: %s." % Spells.RESONANCE[e[1] - 1].to_lower() if t == "bell" and e[1] > 0 else ""), "mob": "%s dùng chiêu này. Vòng sáng dưới đất báo trước %.1f giây." % [Cast.KINDS[who][0] if t == "mob" else "", Spells.T], "king": "%s, trùm hồi %d. Báo trước %.1f giây." % [Foe.NAMES[e[3] - 1] if t == "king" else "", e[3] if t == "king" else 0, Spells.W], "phu": "%s, trùm phụ chương %d. Báo trước %.2f giây. %s" % ([Rival.WHO[e[3] - 1][0], e[3], Rival.WHO[e[3] - 1][3], Rival.WHO[e[3] - 1][6]] if t == "phu" else ["", 0, 0.0, ""]), "vua": "%s. %s" % ([["Có từ thanh máu thứ nhất", "Chỉ có ở thanh máu thứ hai"][e[3] - 1], Decree.HOW[e[1]]] if t == "vua" else ["", ""]), "combo": "%s tung đòn này khi máu còn hai phần ba và một phần ba." % (Foe.NAMES[e[1] - 1] if t == "combo" else "")}[t], 17, Color(1, 1, 1, 0.75))
	hero.shown.clear(); hero.wear(); hero.body.settle(); hero.next = 0; hero.strike = -1.0; hero.move = ""; hero.asked = false
	for k in list.item_count: if list.get_item_metadata(k) == i: list.select(k); list.ensure_current_is_visible()

func _best(kind: String, el: String) -> String:      # the finest weapon of this kind with this nature
	var out := ""; for id in Items.ALL: if Items.place(id) == "vk" and Gear.kind_of(id) == kind and (out == "" or [int(Items.element(id) == el), Items.rank(id)] > [int(Items.element(out) == el), Items.rank(out)]): out = id
	return out

func once() -> void:      # the skill, or the next blow of the weapon
	var e: Array = all[at]
	match e[0]:
		"vk", "end": hero.hit(); again = 0.12
		"tb", "vp": again = 9.0
		"bell": hero.wait.bell = 0.0; hero.vigor = maxf(hero.vigor, Hero.COST.bell); hero.bell(); again = 2.8      # the showroom never leaves him too tired to ring
		_:
			var from := foe.position; var to := hero.position; var s: Spells
			if e[0] == "vua":
				var a: String = King.MOVE.get(e[1], e[1]); var an := foe.player.get_animation(a); var beats := []
				for q in ["strike", "strike2", "strike3", "strike4"]: if an.has_marker(q): beats.append(an.get_marker_time(q))
				foe.play(a); again = an.length + 0.6; spell = null; var l := [[0.0, Spells.king(e[1], from, to)]] if King.MOVE.has(e[1]) else Decree.all_of(e[1], from, to, beats, 1 if e[3] == 2 else 0)
				for q in l: s = q[1]; stage.add_child(s); s.scrub(-float(q[0])); again = maxf(again, q[0] + minf(s.span, 5.0) + 0.7); spell = s if spell == null else spell
				return
			if e[0] == "phu":
				var c: int = e[3]; var a := "attack%d" % (e[4] + 1); var w: float = Rival.WHO[c - 1][3]; var rate := clampf(foe.mark_of(a) / w, 0.45, 2.2); w = foe.mark_of(a) / rate; var an := foe.player.get_animation(a); var beats := []
				for q in ["strike", "strike2", "strike3", "strike4"]: if an.has_marker(q): beats.append(an.get_marker_time(q) / rate)
				foe.play(a, rate); again = 0.0
				for q in Feats.whole(c, e[4], from, to, w, beats): s = q[1]; stage.add_child(s); s.scrub(-float(q[0])); again = maxf(again, q[0] + minf(s.span, 5.0) + 0.7); if q[0] == 0.0: spell = s
				return
			match e[0]:
				"mob": s = Spells.mob(e[1], from, to, Color(Spells.CLANS[foe.variant]), foe)
				"king": s = Spells.king(e[1], from, to)
				"combo": s = Spells.counter(e[1], from, to)
			var w := Spells.T if e[0] == "mob" else Spells.W; var a := "howl" if e[0] != "mob" and foe.player.has_animation("howl") else "attack1"; foe.play(a, clampf(foe.mark_of(a) / w, 0.35, 1.8)); stage.add_child(s); spell = s; again = minf(s.span, 4.2) + 0.7

func _process(dt: float) -> void:
	if still: return
	again -= dt
	if again <= 0 and hero.strike < 0 or again <= 0 and all[at][0] == "vk" and hero.strike > 0.4: once()
	if spin: turn += dt * 0.22
	side.rotation.y += dt * 0.8; _look(1.0 - exp(-6.0 * dt))

func _look(k: float) -> void:
	near = lerpf(near, far * wide / 1.75, k); var skill := arena.visible; var up := tilt + (0.52 if skill else 0.0); var h := 0.6 if skill else 0.95
	cam.look_at_from_position(Vector3(sin(turn) * cos(up), sin(up), cos(turn) * cos(up)) * near + Vector3(0, h, 0), Vector3(0, h, 0)); cam.h_offset = -0.08 * near if ui.visible else 0.0; side.global_position = cam.global_transform * Vector3(0.21 * near + (0.0 if hero.visible else -0.22 * near), 0.02 * near, -near * 0.92); side.scale = Vector3.ONE * near / 6.0

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and e.button_mask & MOUSE_BUTTON_MASK_LEFT: turn -= e.relative.x * 0.008; tilt = clampf(tilt + e.relative.y * 0.005, -0.08, 0.9); spin = false
	if e is InputEventMouseButton and e.pressed: far = clampf(far * (0.92 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 1.08 if e.button_index == MOUSE_BUTTON_WHEEL_DOWN else 1.0), 1.6, 9.0)
	if not (e is InputEventKey and e.pressed): return
	var step := func(d: int) -> int:
		var i := at; var h: String = all[at][0]
		while i > 0 and i < all.size() - 1 and all[i][0] == h: i += d
		return i
	match e.keycode:
		KEY_DOWN: show_((at + 1) % all.size())
		KEY_UP: show_(posmod(at - 1, all.size()))
		KEY_RIGHT: show_(step.call(1))
		KEY_LEFT: show_(step.call(-1))
		KEY_SPACE: again = 0.0
		KEY_G: get_tree().change_scene_to_file("res://bo-suu-tap.tscn")
		KEY_ESCAPE: get_tree().change_scene_to_file("res://main.tscn")

# ---------------------------------------------------------------- pictures and tests
func _do_shots(dir: String) -> void:      # shots DIR vk-kiem_mau tb-mu_gac mob:rend king:throne ...
	spin = false; var n := 0
	for w in Array(OS.get_cmdline_user_args()).slice(2):
		var q: PackedStringArray = String(w).split("@"); var p := q[0].split(":"); var t := float(q[1]) if q.size() > 1 else 0.3
		for i in all.size():
			var e: Array = all[i]; if not (e[1] is String and e[1] == p[-1] and (p.size() == 1 or e[0] == p[0]) or p.size() > 1 and e[0] == p[0] and (str(e[1]) == p[1] or e[1] is Array and e[1][0] == p[1])): continue
			show_(i); _look(1.0); await get_tree().process_frame; once(); if is_instance_valid(spell): spell.stay = true; spell.scrub(t)
			for k in 8: await get_tree().process_frame; _look(1.0)
			await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/kho-%02d.png" % [dir, n]); print("shot kho-%02d %s" % [n, e[2]]); n += 1; break
	get_tree().quit()

func _do_test(_d: String) -> void:      # everything is shown once: it must stand there, and every skill must leave light behind it
	var bad := 0; var seen := 0; var part := (OS.get_cmdline_user_args() as Array).slice(1); var k := int(part[0].split("/")[0]) - 1 if part else 0; var of := int(part[0].split("/")[1]) if part else 1
	for i in range(k, all.size(), of):
		show_(i); await get_tree().process_frame; var e: Array = all[i]; var good := true; once(); await get_tree().process_frame; seen += 1
		match e[0]:
			"vk", "end": good = hero.strike >= 0 and hero.body.hung.has("vk") and hero.body.hung["vk"].get_child(0).id == hero.bag.weapon()
			"tb": good = hero.body.worn.has(Items.place(e[1])) or hero.body.hung.has(Items.place(e[1]))
			"vp": good = shown.look.mesh.get_faces().size() > 100
			"bell": good = hero.move == "bell" and hero.link == e[1]
			"phu":
				var n_ := 0
				for q in stage.get_children(): if q is Feats: n_ += q.parts.size(); good = good and q.span < 14.0      # the skill and all that follows it
				good = good and n_ > 5
			_:
				var most := 0; var t_ := 0.0
				while t_ < 9.0 and most <= 3 and is_instance_valid(spell): most = maxi(most, spell.parts.size()); spell.scrub(t_); t_ += 0.1      # many blows of a king's spell are laid down only when their time comes
				good = most > (2 if e[0] == "king" else 3) and is_instance_valid(spell) and spell.span > 0.5 and spell.span < 12.0
		for f in 3: await get_tree().process_frame
		if not good or info.get_child_count() < 2: bad += 1; print("FAIL ", e)
	print("armory: %d of %d shown" % [seen, all.size()]); print("RESULT ", "OK" if bad == 0 else "%d FAULTS" % bad); get_tree().quit(int(bad > 0))
