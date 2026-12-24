class_name DuelTrial
extends RefCounted
## Two bosses fight each other, with their own wits, skills, light and sounds: godot --headless --fixed-fps 60 --path . -- quest dau res://maps/c01-m10.json a=8 b=p1 [lot=1] [k=2.5]
## a, b: 1 to 11 a king by the number of his throne (Foe.NAMES), p1 to p10 a side boss. k: how much harder than Cai they are hit, or it would never end. film: with a picture, their names and bars above.
## Neither knows of it: for each a Stand is set out, a Hero in all he is asked for, who is wherever the other one is and hands on to him what hurts.

const DT := 1 / 60.0
var w: Node3D; var h: Hero; var s: Adventure; var way: Way; var rng := RandomNumberGenerator.new(); var t := 0; var bad := {}; var laps := {}; var two: Array[Foe] = []; var stands: Array[Stand] = []; var maps := [PackedInt32Array(), PackedInt32Array()]
var said := {}; var heard := {}; var loud := 0; var lights := 0; var spells := {}; var moves := {}; var idle := [0, 0]; var seen := [null, null]; var over := 0; var slow := 0.0; var each: Array[float] = []; var film := false; var bars := []; var names := []; var apart := true

class Stand extends Hero:
	var of: Foe; var by_: Foe; var k := 2.5; var worth_ := 1.0; var spared := 0.0; var hits := 0; var took := 0.0; var was := Vector3.INF
	func _process(_d: float) -> void: pass
	func _physics_process(_d: float) -> void: pass
	func near_to(p: Vector3) -> Vector3: return of.near_to(p)
	func awaken() -> void: pass
	func suffer(n: float, from: Vector3, b := {}) -> void:
		if of.dead or safe > 0 or spared > 0: return
		spared = 0.25      # as Cai (Hero.suffer): after a blow nothing hurts for a quarter of a second, or skills of many small blows would weigh far too much
		var before := of.hp; of.suffer(n * k * worth_, from, b); hits += 1; took += maxf(0.0, before - of.hp)
	func follow(dt: float) -> void:
		var d := by_.flat() - of.flat(); var o := d.limit_length(minf(of.wide * 0.6, maxf(0.0, d.length() - 0.4))); global_position = Vector3(of.global_position.x + o.x, Land.floor_at(of.global_position.x, of.global_position.z), of.global_position.z + o.y)
		var v := Vector3.ZERO if was == Vector3.INF else (of.global_position - was) / dt; v.y = 0; velocity = v.limit_length(6.0); was = of.global_position; down = false
		safe = 1.0 if of.dead or of.turning > 0 or of is Rival and of.under or of is King and of.gone else 0.0; wait.bell = maxf(0.0, wait.bell - dt); spared = maxf(0.0, spared - dt)
		if shove.length() > 0.2 and of.leapt.is_empty() and safe <= 0: of._shift(shove * dt * 0.4)      # so heavy a body is not thrown as far as Cai
		shove *= exp(-5.0 * dt); slow = maxf(0.0, slow - dt); if slow > 0: of.slow = maxf(of.slow, slow)

func say(what: String, at: String) -> void: bad[what] = bad.get(what, 0) + 1; if bad[what] <= 2: print("FAIL ", what, " | ", at)
func lap(k: String, on: bool, most: int, at: String) -> void: laps[k] = laps.get(k, 0) + 1 if on else 0; if laps[k] == most: say(k.get_slice("#", 0), at)      # so many steps on end
func arg(n: String, d: String) -> String:
	for a in OS.get_cmdline_user_args(): if a.begins_with(n + "="): return a.substr(n.length() + 1)
	return d

func _made(who: String, at: Vector2) -> Foe:
	var f: Foe
	if who.begins_with("p"): f = Rival.of(int(who.substr(1)), at, h, w.herd)
	else: f = Foe.make(Foe.BY_LAND.find(int(who)) + 1, at, h, w.herd)
	w.story.add_child(f); return f

func run(world: Node3D) -> void:
	w = world; h = w.hero; s = w.story; way = w.herd.way; film = "film" in OS.get_cmdline_user_args(); var lot := int(arg("lot", "1")); seed(lot); rng.seed = lot; apart = arg("cach", "1") == "1"
	s.hud.king = null; for f in s.foes.duplicate(): w.herd.big.erase(f); f.queue_free()
	s.foes.clear(); w.herd.clear_all(); await w.get_tree().physics_frame
	Sound.enter(w); Sound.note = true; Sound.asked = {}; await w.get_tree().process_frame
	var mid := Vector2(w.plan.boss[0], w.plan.boss[1]); var ids := [arg("a", "8"), arg("b", "p1")]
	for i in 2: var f := _made(ids[i], mid); two.append(f); s.foes.append(f); w.herd.big.append(f)
	var free := "khac" in OS.get_cmdline_user_args(); var far_ := rng.randf_range(2.6, 5.4) if free else 3.8; var lean := rng.randf_range(-1.8, 1.8) if free else 0.0      # khac: no two seeds begin alike, or every fight between the same two would go the same way
	for i in 2: two[i].global_position = _place(two[i], mid + Vector2(-far_ if i == 0 else far_, lean if i == 0 else -lean)); two[i].facing = PI / 2 if i == 0 else -PI / 2
	for i in 2:
		var p := Stand.new(); p.of = two[1 - i]; p.by_ = two[i]; p.worth_ = Foe.over(two[i], two[1 - i]) if arg("uy", "1") == "1" else 1.0; p.k = float(arg("k", "0.8")) * float(arg("ka" if i == 0 else "kb", "1")); p.collision_layer = 0; p.collision_mask = 0; w.add_child(p); stands.append(p); two[i].hero = p; two[i].rng.seed = lot * 10 + i; two[i].set_physics_process(false)
		two[i].body.name = "hinh1"
	h.safe = 1e9; h.visible = false; h.set_physics_process(false); h.set_process(false); h.busy = true; s.hud.hide_ = true; w.hint.visible = false; Spells.peace = false; if film: _bars(); _light_(); w.far = float(arg("xa", "17"))
	var nodes := int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)); var limit := int(float(arg("giay", "150")) * 60); var kq := "HETGIO"
	for p in stands: p.follow(DT)
	_middle(1.0); for i in 45: await _tick(false)
	var full := two.map(func(f): return roundi(f.top)); var force := two.map(func(f): return snappedf(f.strength, 0.1))      # life of the first act and what a blow costs, before anything has happened
	for f in two: f._wake(); f.cool = rng.randf_range(0.5, 2.6) if free else 1.0 + 0.7 * two.find(f); if free: f.turn_ = rng.randi_range(0, 5)
	while t < limit and not two.any(func(f): return f.dead): await _tick(true)
	var won := -1; for i in 2: if two[i].dead: won = 1 - i
	if won >= 0: kq = two[won].id; two[won]._drop() if two[won] is Rival or two[won] is King else null; two[won].body.play("howl" if two[won].body.player.has_animation("howl") else "idle"); two[won].leapt = []; two[won].body.visible = true
	else: say("nobody wins", "%.0f and %.0f of life left after %.0f s" % [two[0].hp, two[1].hp, t * DT])
	var end := t; for i in 60 * 6: await _tick(false)
	var left := w.get_tree().get_nodes_in_group("evil").filter(func(q): return not q.is_queued_for_deletion() and q.has_meta("whose")); if left.size(): say("skills that do not go out", "%d: %s" % [left.size(), left.slice(0, 4).map(func(q): return String(q.name))])
	var more := int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)) - nodes; if more > 60 and w.herd.all.is_empty(): say("nodes stay behind", str(more))
	for i in 2: if won == 1 - i and not (two[i].throne == 8 and not two[i] is Rival): _lies(two[i])
	var lack := []; var dumb := []; for n: String in Sound.asked: if Sound.takes(n).is_empty(): (dumb if n.begins_with("loi/") or n.begins_with("nhac-") else lack).append(n)      # what is spoken and the music are made on the PC
	print("DUMB ", " ".join(dumb))
	if lack.size(): say("sounds without a file", " ".join(lack))
	for i in 2: if moves.get(i, {}).size() < 3: say("he shows too little", "%s: %s" % [two[i].id, moves.get(i, {}).keys()])
	each.sort(); print("DAU ", JSON.stringify({"map": w.key, "a": two[0].id, "b": two[1].id, "thang": kq, "giay": snappedf(end * DT, 0.1), "man": two.map(func(f): return f.act), "mau": two.map(func(f): return roundi(maxf(0, f.hp))), "trung": stands.map(func(p): return p.hits), "nhan": stands.map(func(p): return roundi(p.took)), "tran": full, "suc": force, "vai": arg("a", "") + " " + arg("b", ""), "lot": lot, "dan": [snappedf(crowd.get("gan", 99.0), 0.1), crowd.get("buoc", 0)], "dong_tac": [moves.get(0, {}).size(), moves.get(1, {}).size()], "chieu": spells.size(), "tieng": Sound.asked.size(), "tieng_cung_luc": loud, "hieu_ung_cung_luc": lights, "ms_giua": snappedf(each[each.size() / 2], 0.01), "ms_99": snappedf(each[int(each.size() * 0.99)], 0.01), "loi": bad}))
	print("MOVES ", moves); print("SPELLS ", spells); w.get_tree().quit(int(not bad.is_empty()))

func _place(f: Foe, p: Vector2) -> Vector3:      # the nearest spot with room for him
	for r in 12: for a in 12: var q := p + Vector2.from_angle(a * TAU / 12) * 0.5 * r; if Hero.dry(q) and way.room(q) >= f.girth(): return Vector3(q.x, Land.floor_at(q.x, q.y), q.y)
	say("no room where he is to stand", f.id); return Vector3(p.x, Land.floor_at(p.x, p.y), p.y)

func _middle(much: float) -> void:      # Cai is not to be seen; he only stands where the picture looks and the ear is
	var m := (two[0].flat() + two[1].flat()) / 2.0; if two[0].dead or two[1].dead: m = m
	var q := h.global_position.lerp(Vector3(m.x, Land.floor_at(m.x, m.y) + 0.8, m.y), much); h.global_position = q

func _tick(fight: bool) -> void:
	if film and int(arg("thua", "1")) > 1: RenderingServer.render_loop_enabled = over % int(arg("thua", "1")) == 0      # thua: only every so many pictures are drawn, all is heard
	await w.get_tree().physics_frame; t += int(fight); over += 1; var t0 := Time.get_ticks_usec()
	for p in stands: p.follow(DT)
	for i in 2:
		var f := two[i]
		if (over + i * 12) % 24 == 0: maps[i] = way.spread(two[1 - i].flat(), w.herd.need[1])
		f.home = f.flat(); w.herd.maps[1] = maps[i]
		if fight or f.dead: f.think(DT)
		else: f.body.pace = 0.0; f.global_position.y = lerpf(f.global_position.y, Land.floor_at(f.global_position.x, f.global_position.z), 0.2)
	if apart and fight: _apart()
	each.append((Time.get_ticks_usec() - t0) / 1000.0); _middle(0.06)
	if film: _paint()
	_look(fight)

func _apart() -> void:      # two bodies do not stand in one another; the lighter gives way
	var a := two[0]; var b := two[1]; if not a.leapt.is_empty() or not b.leapt.is_empty() or stands.any(func(p): return p.safe > 0): return
	var d := b.flat() - a.flat(); var need := (a.wide + b.wide) * 0.62; if d.length() < need and d.length() > 0.01: var x := d.normalized() * minf(need - d.length(), 0.04); a._shift(-x * 0.5); b._shift(x * 0.5)

## Who lives here must not stroll through the fight: [nearest metres, steps within five metres of a boss]. Also for scripts/boss_trial.gd.
static func onlookers(w_: Node3D, bosses: Array, sum: Dictionary, second: float) -> String:
	var out := ""; for g: Folk in w_.folk:
		if not g.roads: continue      # who has his place there cannot step aside
		var me := Vector2(g.global_position.x, g.global_position.z); var d := 99.0; for b in bosses: if is_instance_valid(b) and b.awake and not b.dead: d = minf(d, b.flat().distance_to(me))
		var k := g.get_instance_id(); var n: int = sum.get(k, 0) + 1 if d < 5.0 and second > 5.0 else 0; sum[k] = n
		if d < 5.0 and second > 5.0: sum["buoc"] = sum.get("buoc", 0) + 1
		if second > 5.0: sum["gan"] = minf(sum.get("gan", 99.0), d)
		if n == 90: out = "%s (%s) %.1f m from the boss at second %.1f" % [g.who, "free to go" if g.roads else "stays", d, second]
	return out
var crowd := {}

func _look(fight: bool) -> void:
	if fight: var o := onlookers(w, two, crowd, t * DT); if o: say("people in the middle of the fight", o)
	var evil := w.get_tree().get_nodes_in_group("evil"); lights = maxi(lights, evil.size()); for q in evil: if not q.has_meta("dem"): q.set_meta("dem", 1); var n := String(q.name).get_slice("@", 1) if String(q.name).begins_with("@") else String(q.name); n = n if n.begins_with("phu-") else n.rstrip("0123456789"); spells[n] = spells.get(n, 0) + 1
	if is_instance_valid(Sound.me): loud = maxi(loud, Sound.me.voices.filter(func(v): return v.p.playing).size())
	for i in 2:
		var f := two[i]; var p := f.global_position; var at := "%s at %.1f %.1f, second %.1f, %s" % [f.id, p.x, p.z, t * DT, f.body.acting]
		if not p.is_finite() or not is_finite(f.hp): say("no number any more", at); continue
		if f.body.acting != "": if not moves.has(i): moves[i] = {}
		if f.body.acting != "": moves[i][f.body.acting] = moves[i].get(f.body.acting, 0) + 1
		if f.dead or not fight: continue
		var hid: bool = f is Rival and f.under or f is King and f.gone; var flies: bool = f is King and f.height() > 0.1; var floor_ := Land.floor_at(p.x, p.z)
		lap("not on the ground#%d" % i, f.leapt.is_empty() and not flies and absf(p.y - floor_) > 0.4, 40, at + " by %.2f" % (p.y - floor_))
		lap("not to be seen#%d" % i, not f.body.visible and not hid, 60, at)
		lap("in the water or the rock#%d" % i, f.leapt.is_empty() and (not Hero.dry(f.flat()) or way.room(f.flat()) < 0.0), 60, at)
		lap("one inside the other", i == 0 and not hid and stands.all(func(q): return q.safe <= 0) and two.all(func(q): return q.leapt.is_empty()) and f.flat().distance_to(two[1].flat()) < (f.wide + two[1].wide) * 0.35, 90, at + ", %.2f m apart" % f.flat().distance_to(two[1].flat()))
		if not f.awake: say("he lets go in the middle of the fight", at); f.awake = true
		var acts := f.body.acting != "" or f.stun > 0 or f.gathers(); idle[i] = 0 if acts or f.body.pace > 0.3 else idle[i] + 1; if idle[i] == 60 * 7: say("he stands and does nothing", at + ", %.1f m off, cool %.1f" % [f.gap(), f.cool])
		lap("he runs on the spot#%d" % i, f.body.pace > 0.3 and seen[i] != null and (seen[i] as Vector2).distance_to(f.flat()) < 0.004, 150, at + ", %.1f m off, room %.2f" % [f.gap(), way.room(f.flat())]); seen[i] = f.flat()

func _lies(f: Foe) -> void:      # he who fell is to lie, not stand or hang
	var sk := f.body.skel; var top := -INF; for b in sk.get_bone_count(): top = maxf(top, (sk.global_transform * sk.get_bone_global_pose(b)).origin.y)
	if f.body.visible and top - f.global_position.y > f.tall * 0.92: say("he does not lie down when he falls", "%s: %.1f m of %.1f" % [f.id, top - f.global_position.y, f.tall])

func _bars() -> void:
	var c := CanvasLayer.new(); c.layer = 9; w.add_child(c); var W: float = w.get_viewport().get_visible_rect().size.x
	for i in 2:
		var b := ColorRect.new(); b.color = Color(0.04, 0.03, 0.03, 0.8); b.size = Vector2(W * 0.42, W * 0.012); b.position = Vector2(W * 0.04 if i == 0 else W * 0.54, W * 0.045); c.add_child(b); var g := ColorRect.new(); g.color = Color("a8281e") if i == 0 else Color("b07a24"); g.position = Vector2(2, 2); g.size = b.size - Vector2(4, 4); b.add_child(g); bars.append(g)
		var l := Label.new(); l.text = Called.fit(two[i].tag.text); l.add_theme_font_size_override("font_size", int(W * 0.019)); l.add_theme_color_override("font_color", Color("fff0cf")); l.add_theme_constant_override("outline_size", 6); l.add_theme_color_override("font_outline_color", Color.BLACK); l.position = Vector2(b.position.x, W * 0.012); l.size.x = b.size.x; l.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT if i == 0 else HORIZONTAL_ALIGNMENT_RIGHT; c.add_child(l); names.append(l)
	for n in [w.clock, w.tally]: n.visible = false
func _paint() -> void:
	for i in 2: var g: ColorRect = bars[i]; var full: float = g.get_parent().size.x - 4; var x := clampf(two[i].hp / two[i].top, 0.0, 1.0); g.size.x = full * x; g.position.x = 2.0 if i == 0 else 2.0 + full * (1.0 - x)

func _light_() -> void:
	if arg("gio", ""): w.heaven.set_now(float(arg("gio", "15")), "quang")
	# nhe: for a computer without a graphics card what costs most is left out: grass, shadows, mist
	if not "nhe" in OS.get_cmdline_user_args(): return
	w.layer[1].visible = false; w.env.ssao_enabled = false; w.env.volumetric_fog_enabled = false; w.env.sdfgi_enabled = false; w.env.ssil_enabled = false; w.sun.shadow_enabled = false
	for l in w.find_children("*", "OmniLight3D", true, false) + w.find_children("*", "SpotLight3D", true, false): l.shadow_enabled = false
	w.get_viewport().msaa_3d = Viewport.MSAA_DISABLED; w.get_viewport().screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA; w.get_viewport().scaling_3d_scale = 0.75
