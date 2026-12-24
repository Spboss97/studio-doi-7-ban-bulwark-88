class_name Trial
extends RefCounted
## Plays the adventure by itself and looks whether it holds: godot --headless --fixed-fps 30 -- quest [finds | blows | foes | king]
##   quest rivals-3: the third side boss; rivals: all ten one after another
## Every kind of weapon must hurt, every monster must fall and leave something, chests open, finds are worn, forged, saved and read again.

var w: Node3D; var bad := 0; var s: Adventure; var h: Hero

func say(good: bool, text: String) -> void: print(("ok   " if good else "FAIL ") + text); bad += int(not good)
func wait(t: float) -> void:
	for i in frames(t): await w.get_tree().process_frame
func frames(t: float) -> int: return ceili(t / w.get_process_delta_time() - 0.001)      # so many pictures are t seconds, whatever --fixed-fps says
func press(a: String) -> void: Input.action_press(a); await wait(0.07); Input.action_release(a)
## Mari asks his name (only on mo-dau-song-ru.json): he does not remember, the world stands still till one is given, she goes on, and it is kept and shown.
func _named() -> void:
	var l: Array = w.folk.filter(func(q): return q.id == "mari"); if l.is_empty(): say(false, "nobody asks his name here"); return
	Called.now = ""; s.bag.called = ""; var f: Folk = l[0]; h.place(f.global_position + Vector3(0, 0, 1.2), PI); await wait(0.3); w.near_one = f; w.talk(); var n := 0
	while not Called.me and n < 9: n += 1; w.near_one = f; w.talk()
	var c := Called.me; say(c != null and w.get_tree().paused and c.ok.disabled, "at line %d she has asked and he must be named; the world waits" % (n + 1)); if c == null: return
	await _seen("ten-1")
	c.field.text = "   "; c.accept(); say(Called.me == c, "blanks are no name"); c.field.text = "  Lê {Minh}  An  "; c.field.text_changed.emit(c.field.text); say(not c.ok.disabled, "now it can be taken")
	await _seen("ten-2")
	c.accept(); await wait(0.2); say(not w.get_tree().paused and s.bag.called == "Lê Minh An" and Called.shown() == "Lê Minh An", "he is called " + Called.shown())
	say("Lê Minh An" in w.says.text and not "{" in w.says.text and w.speaker.text == f.who, "she answers: " + w.says.text)
	await _seen("ten-3")
	s.bag.silent = false; s.bag.save("user://thu-ten.json"); s.bag.silent = true; say(Bag.load_("user://thu-ten.json").called == "Lê Minh An", "saved and read again")
	say(Called.fit("Cai gục xuống, Caius thì không.") == "Lê Minh An gục xuống, Caius thì không." and Called.tale("Cháu là Cai.") == "Cháu là Cai.", "signs say the given name, the tale the true one"); Called.now = ""
## He comes back to Lullwave (only on mo-dau-song-ru.json): nobody asks his name again, and each return has words of its own, in order, every one of them in English too.
func _back_home() -> void:
	var en: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://maps/anh/ve-song-ru.json")); Called.now = "Minh"; s.bag.called = "Minh"
	for n in [5, 9, 10]:
		var won := {}; for i in n: won[Memory.key(i + 1)] = 1
		Again.tell(w.key, w.folk, won)
		for id in ["mari", "nesta", "carys"]:
			var f: Folk = w.folk.filter(func(q): return q.id == id)[0]; var told := f.lines.size(); var heard := []; var seen_ := {}; f.at = 0; f.talking = false
			for i in told + f.small.size(): h.place(f.global_position + Vector3(0, 0, 1.2), PI); w.near_one = f; w.partner = f; w.talk(); heard.append(f.said); seen_[f.said] = 1; if Called.me or "{" in w.says.text: say(false, "%s after %d: %s" % [id, n, w.says.text])
			say((told > 5) == (id != "carys" and n < 10) and heard.slice(0, told) == f.lines and seen_.size() == told + f.small.size() and (id == "carys" or heard.all(func(x): return en.get(x, "") != "")), "after chapter %d %s tells %d lines, then %d of small talk" % [n, id, told, f.small.size()]); await wait(0.1)

## The four measures of hardness: each is harder than the one before, for creatures and bosses, and the choice is kept.
func _grades() -> void:
	var was := Grade.at(); var got := []; var herd: Herd = w.herd; var kings: Array = herd.big; herd.big = []      # as on a map without a boss
	for n in 4:
		Grade.choose(n, false); herd.clear_all(); herd.people_it(12, [], 4, 5); var b: Beast = herd.all.filter(func(q): return not q.elite)[0]; var plain_ := Beast.make(b.kind, b.clan, Vector2.ZERO, false); var one := []
		one += [b.top / plain_.top, b.harm / plain_.harm, herd.ring]; plain_.free()
		for f: Foe in [Foe.make(4, Vector2.ZERO, h, herd), Rival.of(4, Vector2.ZERO, h, herd), Foe.make(10, Vector2.ZERO, h, herd)]: w.add_child(f); one += [f.top, f.strength, -f.breath]; f.free()
		got.append(one)
	say(range(3).all(func(n): return range(got[0].size()).all(func(i): return got[n + 1][i] > got[n][i])), "each measure is harder than the last: %s" % [got.map(func(l): return l.map(func(x): return snappedf(x, 0.01)))])
	Grade.file = "user://thu-do-kho.cfg"; Grade.choose(1); Grade.now = -1; var c := ConfigFile.new(); say(c.load(Grade.file) == OK and int(c.get_value("do_kho", "muc")) == 1 and Grade.at() == Grade.TRIAL, "the choice is kept; a trial does not heed it"); DirAccess.remove_absolute(ProjectSettings.globalize_path(Grade.file)); Grade.file = Grade.FILE; say(Grade.crowd(true) == Grade.crowd(false) - 1, "on the map of a boss the creatures are one measure lower"); herd.big = kings; Grade.now = was; herd.clear_all()

func part_(_x: String) -> bool: return OS.get_environment("CHUP") != ""
func _seen(n: String) -> void:
	if not part_(""): return
	RenderingServer.render_loop_enabled = true; for i in 4: await w.get_tree().process_frame
	w.get_viewport().get_texture().get_image().save_png(OS.get_environment("CHUP") + "/%s.png" % n); RenderingServer.render_loop_enabled = false

## Every label that stands on the screen or in the world: no name of a place, a person or a creature is left in the old tongue.
func _english() -> void:
	for q in [["Nhiệm vụ: Làng Tro", "Quest: Ash Village"], ["E · Làng Tro", "E · Ash Village"], ["Tinh anh · Lang xám · Tro Đỏ", "Elite · Grey Wolf · Red Ash"], ["Chương 1 · màn 1\nSân Giếng Làng Tro", "Chapter 1 · part 1\nAsh Village Well"], ["Lính xương", "Bone Soldier"], ["Anh hùng", "Anh hùng"], ["Thợ rèn", "Blacksmith"], ["Hỏi thợ rèn.", "Hỏi thợ rèn."], ["Hỏi về Kỵ Sĩ Quạ", "Ask about the Crow Knight"], ["Kỵ Sĩ Quạ", "The Crow Knight"], ["Ừ. Kỵ Sĩ Quạ đấy.", "Ừ. The Crow Knight đấy."]]:
		var l := Label.new(); l.text = q[0]; w.add_child(l); say(l.atr(l.text) == q[1], "%s -> %s" % [l.text, l.atr(l.text)]); l.free()
	var left := {}; var n := 0
	for f in w.folk + s.foes: n += 1; var t: String = Names.of(f.who if f is Folk else f.tag.text); if viet(t): left[t] = 1
	for k in Cast.KINDS: for c in Cast.CLANS.size(): n += 1; var t := Names.of("Tinh anh · " + Cast.beast_name(k, c)); if viet(t): left[t] = 1
	var t0 := Time.get_ticks_usec(); for i in 2000: Names.of("Tìm răng sói, %d lang xám đánh rơi ở Hang Sói Mẹ" % i)
	say(left.is_empty() and n > 130, "%d people and creatures, still Vietnamese: %s; %.0f µs for a new line" % [n, left.keys(), (Time.get_ticks_usec() - t0) / 2000.0]); await wait(0.1)
func viet(t: String) -> bool: return RegEx.create_from_string("[À-ÖØ-öø-ýĂăĐđĨĩŨũƠơƯưẠ-ỹ]").search(t) != null

func own(id: String) -> void: h.bag.add(id, false); h.bag.wear(h.bag.things.size() - 1)
func facing(f: Node3D, off: float) -> void:      # he stands before it and looks at it
	for k in 16:
		var a := k * TAU / 16; var p := f.global_position + Vector3(sin(a), 0, cos(a)) * off
		if s.fits(Vector2(p.x, p.z)): h.place(p, atan2(-sin(a), -cos(a))); return

## His weapon is in his hand only while he fights: at the first blow it is there, some seconds after the last one it is back at his hip, and he walks with empty hands.
func _sheathed() -> void:
	var bone := func() -> String: return String(h.body.hung.vk.bone_name); await wait(Sheath.QUIET + 1.2)
	say(bone.call() == "hips" and h.body.stance == "tay" and h.sheath.away, "at peace his sword is in its scabbard at his hip, his hands are empty")
	h.hit(); await wait(0.15); say(bone.call() == "itemR" and h.body.stance == "kiem" and h.body.clip(h.move).begins_with("slash"), "as he strikes it is in his hand"); await wait(0.12)
	var held: Vector3 = h.body.hung.vk.get_child(0).position; say(held.length() < 0.06, "and lies in his fist: %.0f cm off" % (held.length() * 100)); await wait(2.0); say(bone.call() == "itemR", "two seconds later he still holds it")
	await wait(Sheath.QUIET + 0.6); say(bone.call() == "hips" and h.sheath.away and not h.sheath.busy(), "then he puts it away"); h.suffer(1.0, h.global_position + Vector3(1, 0, 0)); await wait(0.3); say(h.sheath.away, "a blow he takes does not draw it")
	h.bell(); await wait(0.15); say(bone.call() == "itemR", "for the bell he draws it"); h.strike = -1.0; h.move = ""; h.peace_ = 99.0; await wait(1.2); say(h.sheath.away, "and it goes back")

func run(world: Node3D, part := "") -> void:
	RenderingServer.render_loop_enabled = not part.begins_with("photo") and not (part == "ten" and part_(""))      # nothing is drawn before the moment of the picture
	w = world; s = w.story; h = w.hero; w.herd.open = true; w.herd.refuge = []; if part.begins_with("mo"): await wait(0.3); await _opening(); print("RESULT ", part, " ", "OK" if bad == 0 else "%d FAULTS" % bad); w.get_tree().quit(int(bad > 0)); return
	h.bag = Bag.fresh(); h.bag.silent = true; s.bag = h.bag; h.carry(h.bag); s.bag.changed.connect(func(): s.unsaved = 1.0); s.bag.done = {}; seed(3); s.rng.seed = 3; await wait(0.3); Spells.peace = true
	say(h.kind == "kiem" and h.body.hung.has("vk") and h.body.hung.has("ngu"), "he begins with a rusty sword in his hand and his own, that nobody can draw, at his hip")
	if part.begins_with("san"): await BossTrial.new().run(w, part); return      # the boss of this map in his own place (scripts/boss_trial.gd)
	var f := lone("linh_xuong", 0)
	if part in ["", "trade"]: await _trade()
	if part in ["", "cho"]: _cho()
	if part == "ten": await _named()
	if part == "ve": await _back_home()
	if part in ["", "bao"]: await _sheathed()
	if part in ["", "do-kho"]: _grades()
	if part in ["", "names"]: await _english()
	if part == "chu": await TextTrial.new().run(self, w)
	if part in ["", "map"]: await _map()
	if part in ["", "air"]: await _air()
	if part.begins_with("noi"): _noi()
	if part in ["", "finds"]: await _finds()
	if part in ["", "rests"]: await _rests()
	if part in ["", "duo"]: await _duo()
	if part in ["", "ills"]: await _ills()
	if part == "seats" or (part in ["", "ally"] and not w.repose.fires.is_empty()): await _ally_sits()
	if part in ["", "ally"]: await _ally()
	if part == "suc": await _might()
	if part == "tui": _yields()
	if part.begins_with("pets"): await PetTrial.new().run(self, part.trim_prefix("pets").trim_prefix("-"))
	if part in ["", "gear"]: await _gear()
	if part in ["", "blows"]: await _blows(f)
	if part in ["", "foes"]: await _foes()
	if part in ["", "king"]: await _king()
	if part.begins_with("vua"): await _vua(part.get_slice("-", 1) if "-" in part else "")
	if part == "" or part.begins_with("thrones"): _thrones(part.trim_prefix("thrones").trim_prefix("-"))
	if part.begins_with("photo"): await _photo(part.get_slice("-", 1)); return
	if part.begins_with("rivals"): await _rivals(part.get_slice("-", 1) if "-" in part else "")
	print("RESULT ", part, " ", "OK" if bad == 0 else "%d FAULTS" % bad); w.get_tree().quit(int(bad > 0))

## Mari fails to lift the wounded Cai alone, Carys runs up, they lift him together, lead him to a chair and seat him (scripts/duo.gd): all hands stay where they hold, nobody jumps, no planted foot slides, he sits on the chair.
func _duo() -> void:
	for spear in [true, false]: await _trio(spear)

func _trio(spear: bool) -> void:
	var c := Actor.make("cai"); var m := Actor.make("mari"); var a := Duo.aunt(); var d := Duo.new(); for q in [c, m, a, d]: w.add_child(q)
	if spear: Gear.fit(c, ["vk-giao_dan"])
	var o := Vector2(h.position.x, h.position.z); var ch := {"at": o + Vector2(1.5, 0.9), "turn": -0.5} if spear else {"at": o + Vector2(-1.6, -1.5), "turn": 0.9}; var state := {"done": false, "said": 0, "parts": []}
	for q in [c, m, a]: q.frugal = false
	var at := func(x: Actor, b: String) -> Vector3: return x.skel.global_transform * x.skel.get_bone_global_pose(x.skel.find_bone(b)).origin
	d.done.connect(func(): state.done = true); d.says.connect(func(_who, _words): state.said += 1); d.began.connect(func(p): state.parts.append(p)); d.lead(c, m, o - Vector2(0.7, 0), 0.75, ch, Callable(), a, o + Vector2(-5.5, -4.0)); await wait(0.3)
	var last := {}; var leap := {c: 0.0, m: 0.0, a: 0.0}; var far := [0.0, 0.0, 0.0, 0.0]; var slip := 0.0; var near := INF; var tail := 0.0; var t := 0.0; var down := {}
	while not state.done and t < 80:
		await w.get_tree().process_frame; var dt := w.get_process_delta_time(); t += dt
		for x: Actor in [c, m, a]:
			var p: Vector3 = at.call(x, "head")
			if last.has(x) and not (x == a and d.part in ["diu_thu", "diu_cho"]): leap[x] = maxf(leap[x], p.distance_to(last[x]) / dt)
			last[x] = p
			if d.part == "diu_di" and d.t > 0.6:      # the ball of a planted foot stays where it is; his wounded left foot is dragged
				for S in "LR" if x != c else "R":
					var f: Vector3 = x.skel.get_node("Plant").balls.get(S, Vector3.ZERO); var k := "%s%s" % [x.body.meta.tall, S]
					if down.has(k) and f.y < down[k][1] + 0.004: slip = maxf(slip, Vector2(f.x, f.z).distance_to(down[k][0]))
					if not down.has(k) or f.y > down[k][1] + 0.004 or f.y < down[k][1] - 0.001: down[k] = [Vector2(f.x, f.z), minf(f.y, down[k][1]) if down.has(k) else f.y]
		if d.part in ["diu_day", "diu_di"]:
			far[0] = maxf(far[0], at.call(c, "handL").distance_to(at.call(m, "handL"))); far[1] = maxf(far[1], at.call(c, "spine").distance_to(at.call(m, "handR"))); far[2] = maxf(far[2], at.call(c, "chest").distance_to(at.call(a, "handL")))
			var hold := Geometry3D.get_closest_point_to_segment(at.call(a, "handR"), at.call(c, "armR"), at.call(c, "foreR")); far[3] = maxf(far[3], hold.distance_to(at.call(a, "handR")))
		if d.part in ["diu_thu", "diu_cho"]: near = minf(near, Vector2(a.position.x, a.position.z).distance_to(Vector2(m.position.x, m.position.z)))
		if d.part in ["diu_cho", "diu_di"]: var i := c.skel.find_bone("itemR"); var g := c.skel.global_transform * c.skel.get_bone_global_pose(i); tail = maxf(tail, absf((g * Vector3(0, 0, -1.14)).y - c.position.y))
	await wait(0.5); var hip: Vector3 = at.call(c, "hips"); var off := Vector2(hip.x, hip.z).distance_to(ch.at)
	say(state.done and state.parts == ["diu_thu", "diu_cho", "diu_den", "diu_day", "diu_di", "diu_ngoi"] and state.said == 7 and off < 0.05 and c.held == "dau_ngoi", "%s: led to the chair in %.1f s, %s, %d lines said, he sits %.2f m from its middle" % ["with his spear" if spear else "empty-handed, the chair behind them", t, " ".join(state.parts), state.said, off])
	say(far[0] < 0.16 and far[1] < 0.25 and far[2] < 0.28 and far[3] < 0.16, "hands at most: Mari from his wrist %.2f m, from his spine %.2f; Carys from his chest %.2f, from his arm %.2f" % far)
	say(leap[c] < 2.5 and leap[m] < 2.5 and leap[a] < 2.5 and near > 0.6 and tail < 0.06 and slip < 0.04, "heads at most %.1f %.1f %.1f m/s, Carys passes Mari at %.2f m, the end of the spear at most %.2f m off the ground, slip %.2f m" % [leap[c], leap[m], leap[a], near, tail, slip])
	for q in [d, c, m, a]: q.queue_free()

## He goes bent low past a creature, and sits by the fire, on a bench and on a chair (scripts/repose.gd).
func _rests() -> void:
	var r: Repose = w.repose; r.always = true; var hd: Herd = w.herd; for b in hd.all.duplicate(): hd.all.erase(b); b.queue_free()
	var kinds := {}; for q in r.seats: kinds[q.kind] = kinds.get(q.kind, 0) + 1
	say(r.fires.size() == w.plan.things.filter(func(q): return q[0] == "campfire").size() and kinds.get("chair", 0) >= 1, "%d fires, seats %s" % [r.fires.size(), kinds])
	var all := r.seats.duplicate(); for f: Vector2 in r.fires:
		for i in 32:
			var p := f + Vector2.from_angle(i * TAU / 32) * 1.9; var n := r._nearest(p); if w.roads.room(p) > 0.36 and n and n.kind == "fire": all.append({"front": p, "kind": "fire", "at": f}); break
	for q in all:
		h.place(Vector3(q.front.x, 0, q.front.y)); await wait(0.15); if r.near.is_empty(): say(false, "nothing is offered at the %s %s" % [q.kind, q.front]); continue
		r.use(); await wait(0.6); var there: Vector2 = hd.here(); if h.sits.is_empty() or h.sits.kind != q.kind or q.kind != "fire" and there.distance_to(h.sits.at) > 0.05: say(false, "he does not sit on the %s: %s" % [q.kind, h.sits])
		var before := there; Input.action_press("down"); await wait(0.9); Input.action_release("down"); var now: Vector2 = hd.here(); await wait(0.1)
		if h.sits or now.distance_to(before) < 0.3 or not Hero.dry(now): say(false, "walking does not take him off the %s at %s" % [q.kind, q.at])
	say(all.size() == r.seats.size() + r.fires.size(), "he has sat on all %d places, a fire among them" % all.size()); h.place(Vector3(all[0].front.x, 0, all[0].front.y)); await wait(0.15); r.use(); await wait(0.3); h.safe = 0; h.suffer(5.0, h.global_position + Vector3(1, 0, 0)); say(h.sits.is_empty(), "a blow takes him off his seat")
	h.bend(true); var a := hd.here(); Input.action_press("down"); await wait(0.7); say(h.low and h.speed > 0.3 and h.speed < Hero.SNEAK * 1.6 or h.speed < 0.3, "bent low he goes %.2f m/s" % h.speed); Input.action_press("run"); await wait(0.2); Input.action_release("run"); Input.action_release("down"); say(not h.low, "running, he stands up")
	var b := Beast.new(); b.sees = 8.0; b.hears = 4.0; hd.play = hd.play if hd.play else {"x": 1}; var spot := hd.here(); var out := []; for k in 4000:      # with nothing between for six metres
		var p := Vector2(randf_range(-15, 15), randf_range(-10, 4)); if hd.way.room(p) > 0.5 and hd.way.straight(p + Vector2(0, 6), p, 0.2, true) and hd.way.straight(p - Vector2(0, 2), p, 0.2, true): spot = p; break
	var calm_ := Spells.peace; Spells.peace = false
	for low in [false, true]:
		h.low = low; h.speed = 2.0; var l := []
		for q in [[0.0, 3.0], [0.0, 6.0], [PI, 1.7], [PI, 1.0]]:      # before its eyes and behind its back
			b.at = spot + Vector2(sin(q[0]), cos(q[0])) * float(q[1]); b.facing = PI; b.seen = 0.0; var t := 0.0
			while t < 3.0 and not hd._notices(b, spot, q[1], 0.05): t += 0.05
			l.append(snappedf(t, 0.01))
		out.append(l)
	b.free(); h.low = false; Spells.peace = calm_; say(out[0][2] < 1.0 and out[1][2] >= 3.0 and out[1][1] >= 3.0 and out[1][0] > out[0][0] and out[1][0] < 3.0, "seconds until a creature is sure of him, 3 and 6 m before it, 1.7 and 1 m behind it: upright %s, bent low %s" % out)

func _finds() -> void:      # written for the map that the trial opens by itself; other maps hide other things
	# --- the first chest
	var box: Loot = s.boxes[0]; box.holds = ["vp-tui_vang", "vp-manh_chuong", "vp-quang_sao", "vk-kiem_bang", "tb-gang_da", "tb-choang_san", "tb-gang_sat"]; var n := h.bag.things.size(); var a := box.rotation.y; h.place(box.to + Vector3(sin(a), 0, cos(a)) * 1.0, a + PI); await wait(0.2); say(s.near == box, "the chest is within reach: " + s.label()); await press("talk"); await wait(1.2); say(box.opened and box.lid.rotation.x < -1.0, "its lid opens"); var lying := w.get_tree().get_nodes_in_group("loot").filter(func(l): return l.key == "" and not l.taken); say(lying.size() >= 3, "%d things jump out" % lying.size())
	for k in 14:
		var l := w.get_tree().get_nodes_in_group("loot").filter(func(q): return q.key == "" and not q.taken)
		if l.is_empty(): break
		h.place(l[0].to + Vector3(0.5, 0, 0)); await wait(0.15); if l[0].gear() and not l[0].taken: await press("talk")
		await wait(0.9)
	say(h.bag.things.size() >= n + 4, "all four are in the bag: " + ", ".join(h.bag.things.map(func(t): return Items.name_of(t.id)))); say(h.bag.count("vp-manh_chuong") >= 1 and h.bag.count("vp-quang_sao") >= 1, "ore and shard are counted"); say(h.body.worn.has("giap") and h.body.hung.has("khien") == false or h.body.hung.size() > 1 or h.bag.worn.has("khien"), "bare places are filled at once: " + ", ".join(h.bag.worn.keys()))
	# --- a locked one
	var iron: Loot = s.boxes.filter(func(b): return b.id == "vp-ruong_sat")[0]; h.bag.goods.erase("vp-chia_khoa"); facing(iron, 1.1); await wait(0.2); await press("talk"); await wait(0.3); say(not iron.opened, "an iron chest stays shut without a key"); h.bag.add("vp-chia_khoa"); await wait(0.2); await press("talk"); await wait(0.6); say(iron.opened and h.bag.count("vp-chia_khoa") == 0, "with a key it opens, and the key is gone")
	# --- barrels
	var jar: Loot = s.boxes.filter(func(b): return is_instance_valid(b) and b.breaks())[0]; facing(jar, 1.3); await wait(0.1); await press("hit"); await wait(1.4); say(not is_instance_valid(jar), "a barrel breaks under a blow")
	# --- forging
	own("vk-kiem_linh"); var i: int = h.bag.worn.vk; for g in ["vp-manh_chuong", "vp-quang_sao", "vp-dong_vang", "vp-qu_01", "vp-qu_02", "vp-qu_03"]: h.bag.goods[g] = 200
	var p0 := h.power(); for k in 3: h.bag.forge(i, "", "", 0.0)
	say(h.bag.things[i].forge == 3 and h.power() > p0 and h.bag.things[i].get("extra", []).is_empty(), "forged three times: %.1f becomes %.1f" % [p0, h.power()])
	# --- saved and read again
	h.bag.silent = false; h.bag.save("user://thu.json"); var b := Bag.load_("user://thu.json"); say(b.things.size() == h.bag.things.size() and b.weapon() == h.bag.weapon() and h.bag.goods.keys().all(func(q): return b.count(q) == h.bag.count(q)) and b.worn.size() == h.bag.worn.size(), "%d things saved and read again" % b.things.size()); h.bag.silent = true
	var file := FileAccess.open("user://thu.json", FileAccess.WRITE); file.store_string("{\"things\":[{\"id\":\"vk-khong_co\"},5],\"worn\":{\"vk\":9},\"level\":\"x\"}"); file.close(); b = Bag.load_("user://thu.json"); say(b.weapon() == "vk-kiem_gi", "a spoilt file gives a new bag"); file = FileAccess.open("user://thu.json", FileAccess.WRITE); file.store_string("{\"things\":[{\"id\":\"vk-thuong_cu\",\"forge\":5}],\"worn\":{\"vk\":0}}"); file.close(); b = Bag.load_("user://thu.json"); say(b.weapon() == "vk-kiem_linh" and b.at("vk").forge == 5 and b.count(Bag.OWN) == 1, "an old bag: the old spear is a sword as hot, and his own hangs at his hip"); DirAccess.remove_absolute(ProjectSettings.globalize_path("user://thu.json"))
	# --- the bag opens and closes, and everything in it can be put on and taken off
	s.pack.open(); await wait(0.1); say(w.get_tree().paused and s.pack.visible, "the bag opens and the world waits"); for t in h.bag.things.size(): s.pack.choose(t); s.pack._wear(t); await w.get_tree().process_frame
	for p in Items.PLACES: h.bag.off(p)
	say(h.body.hung.keys() == ["ngu"] and h.body.worn.is_empty() and h.kind == "tay", "he can take off everything"); s.pack.close(); await wait(0.1); say(not w.get_tree().paused, "the bag closes")
	# --- he falls and wakes in the camp
	h.safe = 0; h.suffer(9999, Vector3.ZERO); say(h.down, "he can fall"); await wait(2.9); var lies := h.body.skel.global_transform * h.body.skel.get_bone_global_pose(h.body.skel.find_bone("hips")).origin; say(lies.y - h.global_position.y < 0.30, "he lies on the ground, his hips %.2f m above it" % (lies.y - h.global_position.y)); await wait(1.1); say(h.rising > 0 and h.body.acting.begins_with("dung_day"), "he gets to his feet at the camp"); await wait(1.6); say(not h.down and h.rising == 0 and h.hp > 100 and Vector2(h.global_position.x - w.plan.start[0], h.global_position.z - w.plan.start[1]).length() < 0.6, "and wakes in the camp")

func lone(kind: String, clan: int) -> Beast:      # one monster alone on the map
	w.herd.clear_all(); var b: Beast = w.herd.add(kind, clan, open_()); b.wait = 999.0; return b

var _open := Vector2.INF
func open_() -> Vector2:      # the open ground nearest to (7.4, 0.9) with room all round for two who fight; every map has its own
	if _open.is_finite(): return _open
	var best := Vector2(7.4, 0.9); var most := -1.0
	for ring in 12: for i in (1 if ring == 0 else 12):
		var p := Vector2(7.4, 0.9) + Vector2.from_angle(i * TAU / 12) * ring * 1.2; if not s.fits(p): continue
		var free := 0; for r in [1.3, 2.4]: for j in 12: if s.fits(p + Vector2.from_angle(j * TAU / 12) * r): free += 1
		if free - ring * 0.6 > most: most = free - ring * 0.6; best = p
	_open = best; return best

func _ally_sits() -> void:      # Cai sits down by the fire, and the friend beside him; both get up again
	Spells.peace = true; w.herd.clear_all(); var r: Repose = w.repose; r.always = true; if r.fires.is_empty(): say(false, "no fire here"); return
	for id: String in Ally.ALL:
		if Ally.AFTER.has(id): s.bag.done[Memory.key(Ally.AFTER[id])] = 1
		s.meet(id); s.invite(id); var a: Ally = w.ally; var f: Vector2 = r.fires[0]; h.driven = false
		for i in 32:
			var p := f + Vector2.from_angle(i * TAU / 32) * 1.9; if w.roads.room(p) > 0.36 and r._nearest(p).get("kind", "") == "fire": h.place(Vector3(p.x, 0, p.y)); break
		a.home(); await wait(0.4); r.use(); await wait(0.5); if h.sits.is_empty(): say(false, "he himself does not sit"); continue
		var t := 0.0; while a.part != "sit" and t < 14.0: await w.get_tree().physics_frame; t += 1 / 60.0
		await wait(1.0); var gap: float = a.flat().distance_to(w.herd.here()); var to := f - a.flat(); var looks := absf(angle_difference(a.facing, atan2(to.x, to.y))); say(a.part == "sit" and a.body.held == "sit_ground" and gap > 0.8 and gap < 4.0 and looks < 0.2, "%s sits by the fire after %.1f s, %.1f m from Cai, %.2f m from its middle" % [id, t, gap, to.length()])
		h.stand(); t = 0.0; while a.part != "" and t < 5.0: await w.get_tree().physics_frame; t += 1 / 60.0
		await wait(0.3); say(a.part == "" and a.body.held == "" and w.roads.room(a.flat()) > 0.15, "and gets up with him, in %.1f s" % t)
		await wait(1.5); a.home(); r.use(); t = 0.0; while a.part != "sit" and t < 14.0: await w.get_tree().physics_frame; t += 1 / 60.0
		a.safe = 0.0; a.suffer(4.0, h.global_position); await wait(0.1); say(a.part == "" and a.body.held == "", "a blow throws them off that place"); h.stand(); await wait(1.5)
		if Ally.AFTER.has(id): s.bag.done.erase(Memory.key(Ally.AFTER[id]))
	s.bag.friends.clear(); s.bag.ally = ""; w.bring_ally(); Spells.peace = false

func _ally() -> void:
	Spells.peace = true; w.herd.clear_all(); s.bag.friends.clear(); s.bag.ally = ""; w.bring_ally(); say(w.ally == null and s.invite("bram") != "", "whom he has not met does not come")
	for id: String in Ally.ALL:
		if Ally.AFTER.has(id): s.meet(id); say(not s.bag.friends.has(id), id + " does not come before the king has fallen"); s.bag.done[Memory.key(Ally.AFTER[id])] = 1
		s.meet(id); say(s.invite(id) == "" and w.ally != null and w.ally.who == id and w.get_tree().get_nodes_in_group("ban").filter(func(q): return not q.is_queued_for_deletion()).size() == 1, id + " comes, and he alone"); var a: Ally = w.ally
		# he follows, and does not stand in Cai
		var most := 0.0; var least := 9.0; h.driven = true; var from := Vector2(w.plan.start[0], w.plan.start[1]); var to := Vector2(w.plan.exit[0], w.plan.exit[1]); h.place(Vector3(from.x, 0, from.y)); a.home(); var leaps := a.leaps; var ways: PackedInt32Array = w.roads.spread(to, 0.36)
		for k in 1800:
			var me: Vector2 = w.herd.here(); var q: Vector2 = w.roads.lead(me, ways, 0.36); if me.distance_to(to) < 1.0 or q == me: break
			h.step((q - me).normalized(), k % 600 < 400, 1 / 60.0); await w.get_tree().physics_frame; var gap: float = a.flat().distance_to(w.herd.here()); most = maxf(most, gap); least = minf(least, gap)
		for k in 120: h.step(Vector2.ZERO, false, 1 / 60.0); await w.get_tree().physics_frame
		var runs := 0; await wait(1.5); var stood := a.flat()      # his feet are still when he gets no nearer
		for k in 60: await w.get_tree().physics_frame; runs += int(a.body.pace > 0.3)
		if a.flat().distance_to(stood) > 0.3: runs = 0
		var end: float = a.flat().distance_to(w.herd.here()); say(most < 9.0 and least > 0.35 and end < 3.3 and runs < 30 and a.leaps == leaps and w.herd.here().distance_to(to) < 2.5, "%s keeps near him across the map: %.1f to %.1f m, %.1f at the end, left behind %d times" % [id, least, most, end, a.leaps - leaps])
		# he fights, and never strikes Cai
		h.place(Vector3(from.x, 0, from.y)); h.driven = false; a.home(); await wait(0.3); var b := lone("linh_xuong", 2); facing(b, 3.5); b.top = 9999.0; b.life = b.top; b.skills = [b.skills[0]]; b.mood = "hunt"; b.stun = 999.0; Spells.peace = false; h.hp = h.top; var was := h.hp; var t := 0.0; a.dealt = 0.0
		while t < 12.0: await w.get_tree().physics_frame; t += 1 / 60.0; b.stun = 999.0; b.mood = "hunt"; h.vigor = h.full; h.ills.clear()
		var each := a.dealt / t; var full := h.power() * 1.7; say(b.life < b.top and h.hp >= was - 0.01 and each > full * 0.12 and each < full * 0.35, "%s strikes: %.1f a second, %.0f%% of what Cai does" % [id, each, 100.0 * each / full])
		var had := b.life; a.wait = 0.0; if id == "maud": h.hp = h.top * 0.55; h.ills.put("doc", 20.0)
		if id == "pip": b.stun = 0.0
		var hp_ := h.hp; var no := a.use(); var did := false
		for k in 192: await w.get_tree().physics_frame; did = did or {"bram": b.taunt > 0.5, "maud": h.hp > hp_ + 30.0 and not h.ills.has("doc"), "anselm": b.slow > 1.5 and b.ills.has("cham"), "pip": b.mood == "home", "edric": h.ills.has("manh")}.get(id, b.life < had - 1.0)
		say(no == "" and a.wait > 5.0 and did, id + " does his skill" + (": " + no if no else "")); b.mood = "hunt"; say(a.use() == "" and a.wait > 3.0, "and not again at once")
		# he sinks down, is helped up; gets up alone
		b.stun = 999.0; Spells.peace = true; await wait(1.0); a.safe = 0.0; a.suffer(9999.0, h.global_position); await wait(1.2); say(a.down and w.herd.marks() == [h] and w.herd.friend() == null, id + " sinks down, and nobody strikes at him"); h.place(Vector3(a.global_position.x + 0.9, 0, a.global_position.z)); Input.action_press("talk"); await wait(2.6); Input.action_release("talk"); say(not a.down and a.hp > a.top * 0.4, "Cai helps him up")
		a.safe = 0.0; await wait(1.7); a.safe = 0.0; a.suffer(9999.0, h.global_position); a.lying = 24.5; h.place(Vector3(from.x, 0, from.y)); await wait(1.0); say(not a.down, "he gets up alone after a while")
		w.herd.clear_all()
	await _habits()
	# --- creatures go for him when he calls them, and hurt him
	s.invite("bram"); var a: Ally = w.ally; h.place(Vector3(w.plan.start[0], 0, w.plan.start[1])); a.home(); Spells.peace = false; var b := lone("linh_xuong", 2); facing(b, 3.0); b.top = 9999.0; b.life = b.top; b.mood = "hunt"; var hurt := 0; for k in 900: b.taunt = 4.0; h.hp = h.top; h.ills.clear(); a.safe = minf(a.safe, 0.2); var hp := a.hp; await w.get_tree().physics_frame; hurt += int(a.hp < hp - 0.5); a.hp = maxf(a.hp, a.top * 0.5)
	say(hurt > 0, "whom he calls strikes him: %d times" % hurt); Spells.peace = true; w.herd.clear_all()
	# --- a pack that nobody called goes for Cai
	w.herd.clear_all(); Spells.peace = false; h.place(Vector3(w.plan.start[0], 0, w.plan.start[1])); a.home(); a.guard = 0.0; var him_ := 0; var pal := 0; for k in 6: var q: Beast = w.herd.add(["linh_xuong", "soi", "coc_dam"][k % 3], 2, Vector2(w.plan.start[0], w.plan.start[1]) + Vector2(3.0, 0).rotated(k)); q.top = 9999.0; q.life = q.top; q.mood = "hunt"
	var aimed := 0; var all_ := 0
	for k in 1500: h.hp = h.top; h.ills.clear(); var x := h.hp; var y := a.hp; await w.get_tree().physics_frame; him_ += int(h.hp < x - 0.5); pal += int(a.hp < y - 0.5); a.hp = maxf(a.hp, a.top * 0.5); for q in w.herd.all: all_ += 1; aimed += int(w.herd._aims(q, 1.0) == a)
	say(him_ > 0 and pal * 2 <= him_ and aimed < all_ * 0.12, "a pack goes for Cai: %d blows on him, %d on the friend, %.0f%% of the time one aims at the friend" % [him_, pal, 100.0 * aimed / maxi(all_, 1)]); Spells.peace = true; w.herd.clear_all()
	# --- kept and read again
	s.bag.friends.bram = 130; var file := "user://thu-ban.json"; var quiet_ := s.bag.silent; s.bag.silent = false; s.bag.save(file); s.bag.silent = quiet_; var c := Bag.load_(file); say(c.ally == "bram" and int(c.friends.bram) == 130 and a.bond() == 2 and a.whole() < 22.0, "who goes with him is kept"); DirAccess.remove_absolute(ProjectSettings.globalize_path(file))
	s.party.open(); await w.get_tree().process_frame; say(s.party.visible and h.busy, "the window opens"); s.party.close(); s.invite(""); say(w.ally == null and s.bag.ally == "", "and he can go alone")

## What each friend does unasked.
func _habits() -> void:
	var from := Vector3(w.plan.start[0], 0, w.plan.start[1]); var set_ := func(id: String) -> Ally: w.herd.clear_all(); Spells.peace = true; s.invite(id); h.driven = false; h.ills.clear(); h.hp = h.top; h.place(from); w.ally.home(); return w.ally
	var a: Ally = set_.call("maud"); await wait(0.3); h.hp = h.top * 0.4; var was := h.hp; await wait(2.0); say(h.hp > was + 8.0, "maud throws him a flask when he is low: +%.0f" % (h.hp - was)); h.hp = h.top * 0.4; was = h.hp; await wait(4.0); say(h.hp < was + 2.0 and a.aid > 5.0, "and not again at once")
	a = set_.call("gunnar"); var b := lone("linh_xuong", 2); facing(b, 3.0); b.top = 9999.0; b.life = b.top; Spells.peace = false; var saw := false
	for k in 360: b.stun = 9.0; b.mood = "hunt"; await w.get_tree().physics_frame; saw = saw or b.ills.has("giap")
	say(saw, "gunnar's pick cracks what it strikes"); var got := []
	for id: String in ["odo", "anselm"]: a = set_.call(id); await wait(0.2); h.vigor = 0.0; await wait(3.0); got.append(h.vigor)
	say(got[1] > got[0] * 1.15 and got[1] < got[0] * 1.35, "with anselm his vigour comes back faster: %.1f instead of %.1f" % [got[1], got[0]])
	a = set_.call("pip"); await wait(0.5); var n: int = s.bag.count("vp-quang_sao"); var l := Loot.drop("vp-quang_sao", from, a.global_position + (a.global_position - from) * 1.2); s.add_child(l); await wait(5.0); say(s.bag.count("vp-quang_sao") > n, "pip brings what lies about")
	if s.secrets.size():
		var c: Loot = s.secrets[0]; var there := Vector2(c.to.x, c.to.z); var spot_ := there
		for k in 24: var q := there + Vector2(5.0, 0).rotated(k * TAU / 24); if w.herd.way.room(q) > 0.6: spot_ = q; break
		h.place(Vector3(spot_.x, 0, spot_.y)); a.home(); var points := false
		for k in 360: await w.get_tree().physics_frame; points = points or a.told.has(c) and a.body.acting == "skill" and absf(angle_difference(a.facing, atan2(there.x - a.flat().x, there.y - a.flat().y))) < 0.4
		say(points, "pip points at the hidden chest")
	a = set_.call("elen"); await wait(0.5); Spells.peace = false; a.aid = 0.0; h.hp = h.top; var far_ := h.global_position + Vector3(0, 0.9, 0) - Vector3(sin(h.facing), 0, cos(h.facing)) * 4.0; var e := Spells.bolt("skull", "bong", far_, h.facing); e.prey = [h]; e.hurt = 20.0; e.add_to_group("evil"); s.add_child(e); was = h.hp; await wait(1.5); say(h.hp >= was and a.aid > 0, "elen keeps a shot off him")
	a = set_.call("edric"); await wait(0.3); var foe: Foe
	for q in w.herd.big: if not q is Rival and not q is King and not q.dead: foe = q
	if foe:
		var warned := -1.0; var great := -1.0; var t := 0.0; Spells.peace = false; foe.turn_ = 1; foe.awake = true; foe.cool = 2.0; h.place(foe.global_position + Vector3(4.0, 0, 0)); a.home(); a.aid = 0.0
		while t < 14.0 and great < 0:
			await w.get_tree().physics_frame; t += 1 / 60.0; h.hp = h.top
			if warned < 0 and a.told.has(foe): warned = t
			if is_instance_valid(foe.spell) and foe.spell.great: great = t
		say(warned > 0 and great > warned + 0.2, "edric warns before the great spell: %.1f s" % (great - warned)); foe.calm()
	w.herd.clear_all(); Spells.peace = true; h.place(from)

func _again(f: Beast) -> void: f.at = f.home; f.push = Vector2.ZERO; f.mood = "rest"; f.wait = 999.0; f.life = f.top; f.stun = 0.0

func _blows(f: Beast) -> void:
	f.top = 400.0; var fps := 1.0 / w.get_process_delta_time()      # --- every weapon hurts; all waiting is in seconds, so that it passes at 30, 60 and 120 pictures
	for id in Items.ALL:
		if Items.place(id) != "vk": continue
		own(id); _again(f); await wait(0.1); facing(f, 1.5 if Gear.kind_of(id) in ["cung", "gay"] else 1.15); h.facing = atan2(f.global_position.x - h.global_position.x, f.global_position.z - h.global_position.z); await wait(0.1)
		var hp := f.life; h.hit(); var k := 0
		while f.life >= hp and k < 2.0 * fps: await w.get_tree().process_frame; k += 1
		if f.life >= hp: say(false, "%s does not hurt: %s, %.2f m, %s, prey %s" % [id, h.move, h.global_position.distance_to(f.global_position), f.mood, f.is_in_group("prey")])
		f.life = f.top; for j in int(2.0 * fps): if h.strike >= 0: await w.get_tree().process_frame; f.life = f.top
		if h.body.hung["vk"].get_child(0).body.meta.get("kind", "") != Gear.kind_of(id): say(false, id + " is not in his hand")
	say(true, "50 weapons tried on a monster")
	# --- three blows, one after another, for every kind
	f.top = 9999.0
	for id in ["vk-giao_dan", "vk-kiem_linh", "vk-dai_kiem", "vk-dao_san", "vk-cung_san", "vk-gay_den", ""]:      # "": bare hands
		if id: own(id)
		else: h.bag.worn.erase("vk"); h.bag.changed.emit()
		_again(f); facing(f, 1.3); await wait(0.9); var got := []; var c := func(m): got.append(m)
		h.body.struck.connect(c)
		for k in int(3.0 * fps): h.hit(); await w.get_tree().process_frame; if got.size() >= Gear.BLOWS[h.kind].size() + 1: break
		h.body.struck.disconnect(c); await wait(1.0); var want: Array = Gear.BLOWS[h.kind]; say(want.all(func(m): return m in got), "%s: %s" % [Items.KINDS.get(h.kind, "tay không"), ", ".join(got)])
	f.top = 240.0; while h.strike >= 0: await w.get_tree().process_frame      # no bell in the middle of a blow
	# --- the bell throws back and stuns; with every resonance
	for c in 11:
		h.bag.worn.erase("phu"); if c > 0: own("vk-" + String(Items.RES[c - 1][1])); own("tb-" + String(Items.RES[c - 1][0]))
		h.wait.bell = 0; h.vigor = h.full; _again(f); await wait(0.1); facing(f, 2.0); await wait(0.1); await press("bell"); var stun := -1.0; var least := f.life; for k in int(1.67 * fps): await w.get_tree().process_frame; stun = maxf(stun, f.stun); least = minf(least, f.life); f.life = maxf(f.life, 120.0)
		if h.link != c or least >= 240.0 or stun < 0.2: say(false, "bell with resonance %d: link %d, monster %.0f, stun %.2f" % [c, h.link, least, stun])
	say(true, "the bell and ten resonances")

func _foes() -> void:
	# --- one of every kind attacks him while he stands still: it uses all its skills, and some of them reach him
	own("vk-giao_dan"); h.bag.changed.emit(); var clan := 0
	for kind in Cast.KINDS:
		clan = (clan + 5) % 11; Spells.peace = false; var b := lone(kind, clan); facing(b, 2.4); var hits := 0; var used := {}; var sum := 0.0; var last: Node = null
		for k in 1500:
			h.hp = h.top; h.safe = 0.0; h.slow = 0.0; var was := h.hp; await w.get_tree().process_frame; if h.hp < was: hits += 1; sum += was - h.hp
			if h.down: h.rise(h.global_position)
			if is_instance_valid(b.spell) and b.spell != last: last = b.spell; used[String(b.skills[(b.turn_ - 1) % b.skills.size()])] = 1
			if used.size() == b.skills.size() and hits > 0 and not b.gathers() and k % 30 == 0: break
		say(used.size() == b.skills.size() and hits > 0 and b.at.is_finite(), "%s: %s; %d hits, %.0f lost" % [b.called(), ", ".join(used.keys().map(func(q): return Spells.MOB.get(q, q))), hits, sum])
	Spells.peace = true

func _thrones(which := "") -> void:      # quest thrones-2+7: only those kings
	# --- every great spell reaches a Cai who stands still, and leaves a way out to one who only walks
	var at := h.global_position; var n := 0; var step := 0.5; var far := 12
	for c: int in (range(11) if which == "" else Array(which.split("+")).map(func(q): return int(q) - 1)): for id in Spells.THRONES[c]:
		var from := at + Vector3(-4.6, 0, 1.2); var q := Spells.king(id, from, at); q.prey = [h]; q.hurt = 0.0; var met := [0]; q.struck.connect(func(_w, _b): met[0] += 1); w.add_child(q); q.set_process(false); var t := 0.0
		while t < q.span + 0.1: q.scrub(t); t += 1 / 20.0
		if c == 10: _marks(id, q); 
		var parts := q.parts.size(); var marks: Array = q.blows.filter(func(b): return b.n > 0); marks.sort_custom(func(x, y): return x.a < y.a); q.free()
		var free := {Vector2i.ZERO: true}; var now := 0.0; var i := 0; var out := -1.0
		while i < marks.size():      # where can he be when each blow falls? he walks from cell to cell; what a blow covers is lost
			var a: float = marks[i].a; var reach := Hero.WALK * (a - now) / step; var k := int(reach)
			if k > 0:
				now = a; var near := []; for x in range(-k, k + 1): for y in range(-k, k + 1): if x * x + y * y <= reach * reach: near.append(Vector2i(x, y))
				near.sort_custom(func(x, y): return x.length_squared() < y.length_squared()); var next := {}
				for x in range(-far, far + 1): for y in range(-far, far + 1):      # the nearest free place first: most are found at once
					for e: Vector2i in near: if free.has(Vector2i(x, y) + e): next[Vector2i(x, y)] = true; break
				free = next
			while i < marks.size() and marks[i].a <= a + 0.001:
				for e: Vector2i in free.keys(): if Fx.inside(marks[i], at + Vector3(e.x, 0, e.y) * step): free.erase(e)
				i += 1
			if free.is_empty(): out = a; break
		n += 1; say(met[0] > 0 and out < 0 and parts < 330, "%s (%d): %d blows reach him, %d places left%s, %d parts, %.1f s" % [Spells.KING[id], c + 1, met[0], free.size(), "" if out < 0 else ", NO WAY OUT at %.2f" % out, parts, t])
	say(n >= (82 if which == "" else 2), "%d great spells" % n)

func _marks(id: String, q: Spells) -> void:      # the blows of the Gatekeeper fall with his key and his gate
	var k := Crowns3.GATE.find(id); var a := Actor.make("trum_gac"); var an := a.player.get_animation(["attack1", "attack2"][k] if k < 2 else "great%d" % (k + 1)); var off := []
	for i in Crowns3.MARKS[k].size():
		var t: float = Crowns3.MARKS[k][i]; var mk := "strike" + (str(i + 1) if i else ""); if not an.has_marker(mk) or absf(an.get_marker_time(mk) - t) > 0.03 or not q.blows.any(func(b): return absf(b.a - t) < 0.03): off.append(t)
	say(off.is_empty(), "%s: his body strikes with every blow%s" % [id, "" if off.is_empty() else ", not at " + str(off)]); a.free()

func _king() -> void:
	# --- the crowd falls and leaves something
	var before := w.get_tree().get_nodes_in_group("loot").size(); var xp: int = h.bag.xp + h.bag.level * 1000; w.herd.fill(50, [], 3, 1); var made: int = w.herd.made; say(made == 50, "%d monsters set out" % made); h.place(Vector3(-10.4, 0, 1.0))
	for b in w.herd.all.duplicate(): b.suffer(999, b.global_position + Vector3(1, 0, 0))
	await wait(0.2); var left := w.get_tree().get_nodes_in_group("loot").size() - before; say(left >= 20 and left <= 95 and w.herd.all.is_empty() and h.bag.xp + h.bag.level * 1000 > xp, "50 fall and leave %d finds, level %d" % [left, h.bag.level])
	# --- the king
	if s.foes.is_empty(): say(true, "no king lives on this map"); return
	var k0: Foe = s.foes[0]; h.hp = h.top; facing(k0, 3.0); k0.awake = true; var great := 0; var last: Node = null; Spells.peace = false; var hurt := 0
	for k in 900:
		h.hp = h.top; h.safe = 0; h.down = false; await w.get_tree().process_frame; hurt += int(h.hp < h.top)
		if is_instance_valid(k0.spell) and k0.spell != last: last = k0.spell; great += int(k0.spell.great)
		if k % 200 == 100: k0.suffer(k0.top * 0.2, h.global_position)
	say(great >= 1 and k0.rage >= 1 and hurt >= 1, "%s used %d great spells, answered %d times and hit him %d times" % [k0.tag.text, great, k0.rage, hurt])
	if k0 is King: k0._drop(); if k0.act == 1: k0.suffer(9999, h.global_position)
	if k0 is King: await wait(0.2); say(not k0.dead and k0.act == 2, "his first life is spent and he rises again"); await wait(King.RISING + 0.3); say(h.bag.weapon() == "vk-kiem_muoi" and not h.body.hung.has("ngu") and h.bag.count(Bag.OWN) == 0, "the sword nobody could draw is in his hand"); k0._drop(); k0.suffer(9999, h.global_position)
	else:
		k0.calm(); k0.awake = true; var one := k0.top; k0.suffer(9999, h.global_position); say(not k0.dead and k0.act == 2 and k0.hp > one, "his second bar: %.0f after %.0f" % [k0.hp, one]); k0.suffer(9999, h.global_position); say(k0.hp == k0.top, "nothing hurts him while he rises"); await wait(2.6)
		for k in 500:
			h.hp = h.top; h.safe = 0; h.down = false; await w.get_tree().process_frame
			if k == 200: k0.suffer(k0.top * 0.55, h.global_position)
		say(k0.act == 2 and k0.greats > 4, "%d great spells in the second act, he knows %d" % [k0.greats - 4, k0.knows()]); k0.suffer(9999, h.global_position)
	var shards := s.get_children().filter(func(q): return q is Memory).size(); s._recall(s.chapter); say(shards == int(s.chapter < 10 and k0.throne < 11) and s.get_children().filter(func(q): return q is Memory).size() == shards and h.bag.done.has(Memory.key(s.chapter)), "%d shard of memory comes back, and only once" % shards)
	await wait(1.0); var relics := w.get_tree().get_nodes_in_group("loot").filter(func(l): return l.gear() and Items.rank(l.id) == 4); say(k0.dead and relics.size() >= 1, "he falls and leaves a relic: " + ", ".join(relics.map(func(l): return Items.name_of(l.id))))

func _rivals(which: String) -> void:
	# --- each of the ten: all three skills, every one reaches a Cai who stands still, his own rule holds, he forgets when Cai falls, and he leaves his spoils
	for n in (range(1, 11) if which == "" else Array(which.split("+")).map(func(q): return int(q))):
		w.herd.clear_all(); own("vk-giao_dan"); h.hp = h.top; h.down = false; var at := s._den(w.plan); var r := s.rival(n, at); await wait(0.1); _before(r, r.wide + 2.0); say(s.fits(at) and at.distance_to(Vector2(w.plan.start[0], w.plan.start[1])) > 7.0, "%d %s waits at %s, %.1f m from the start" % [n, r.tag.text, at, at.distance_to(Vector2(w.plan.start[0], w.plan.start[1]))])
		Spells.peace = false; r.awake = true; var cost := {}; var first := {}; var used := {}; var k0 := -1; var last := 0
		for f in frames(120.0):      # two minutes at the most
			if r.turn_ != last: last = r.turn_; k0 = int(String(r.spell.name).get_slice("-", 2)); used[k0] = int(used.get(k0, 0)) + 1; first[k0] = f if not first.has(k0) else first[k0]
			h.hp = h.top; h.safe = 0.0; h.slow = 0.0; h.down = false; r.hp = r.top; r.quiet = 0.0; await w.get_tree().process_frame
			if h.hp < h.top and k0 >= 0: cost[k0] = float(cost.get(k0, 0.0)) + h.top - h.hp
			if h.global_position.distance_to(r.global_position) > 6.5 and r.busy <= 0: _before(r, r.wide + 2.0)
			if used.size() == 3 and cost.size() == 3 and used.values().min() >= 2 and r.busy <= 0: break
		var l := []; for k in used: l.append("%s x%d %.0f" % [Feats.NAMES[n - 1][k], used[k], float(cost.get(k, 0.0)) / used[k]])
		say(used.size() == 3 and cost.size() == 3, "%s: life lost by a Cai who only stands: %s" % [r.tag.text, ", ".join(l)])
		h.safe = 99.0; r._drop(); r.stun = 0.0; r.cool = 99.0; await wait(0.2); var far_ := 0.0; var p := Vector2.ZERO      # he comes after a Cai who stands farther off
		for k in 16: var q: Vector2 = r.flat() + Vector2.from_angle(k * TAU / 16) * 7.0; if s.fits(q) and w.herd.way.room(q) > far_ and w.herd.way.straight(r.flat(), q, 0.9): far_ = w.herd.way.room(q); p = q
		if far_ > 0: h.place(Vector3(p.x, 0, p.y)); r.awake = true; r.cool = 99.0; var d0 := r.gap(); await wait(2.5); h.safe = 99.0; say(r.gap() < d0 - 2.0, "he comes nearer: %.1f m, then %.1f m%s" % [d0, r.gap(), "" if r.gap() < d0 - 2.0 else "; at %s, busy %.1f, dazed %.1f, awake %s, home %.1f m off, room %.2f of %.2f" % [r.flat(), r.busy, r.stun, r.awake, r.flat().distance_to(r.home), w.herd.way.room(r.flat()), r.wide]]); h.safe = 0.0
		await _rule_of(n, r)
		Spells.peace = true; r.calm(); await wait(0.2); say(r.hp == r.top and not r.awake and r.later.is_empty() and r.haste == 1.0 and r.crew.is_empty() and r.body.visible, "he lets go and is whole again"); s.bag.done.erase("phu_%02d" % n)
		for q in w.get_tree().get_nodes_in_group("loot"): q.queue_free()
		Spells.peace = true; await wait(0.1); r.guard = 0.0; r.suffer(99999, h.global_position); await wait(1.2); var left := w.get_tree().get_nodes_in_group("loot").map(func(q): return q.id); say(r.dead and Rival.SPOILS[n - 1] in left and s.bag.done.has("phu_%02d" % n) and not r.is_in_group("prey"), "he falls and leaves " + ", ".join(left))
		s.foes.erase(r); w.herd.big.erase(r); r.queue_free(); await wait(0.1)

func _before(r: Rival, off: float) -> void:      # as facing, but with nothing between them
	for k in 32: var q := r.flat() + Vector2.from_angle(k * TAU / 32) * off; if s.fits(q) and w.herd.way.straight(r.flat(), q, 0.95): h.place(Vector3(q.x, 0, q.y), atan2(r.flat().x - q.x, r.flat().y - q.y)); return
	facing(r, off)

func _still(r: Rival) -> void: r._drop(); r.dazed = false; r.weak = 1.0; r.body.hold(""); r.cool = 99.0; r.stun = 0.0; r.hp = r.top; r.awake = true; r.quiet = 0.0; h.hp = h.top; await wait(0.3)
func _cut(r: Rival) -> float: var a := r.hp; r.suffer(10.0, h.global_position); return a - r.hp      # what a blow of ten takes from him
func _await(r: Rival, k: int) -> void:      # he begins this skill now
	h.hp = h.top; h.safe = 99.0; r.leapt = []; r.cool = 99.0; r.toward = r.to_him(); r._let_go(str(k)); r.cool = 99.0; await w.get_tree().process_frame

func _rule_of(n: int, r: Rival) -> void:
	await _still(r); _before(r, r.wide + 1.4); r.facing = r.to_him(); await wait(0.3)
	match n:
		1: var a := _cut(r); r.suffer(r.hp - r.top * 0.49, h.global_position); await wait(0.1); var b := _cut(r); say(is_equal_approx(a, 10.0) and is_equal_approx(b, 12.5) and r.burning and r.haste > 1.2, "straw: %.1f, burning %.1f and quicker" % [a, b])
		2: r.hp = r.top * 0.5; r.quiet = 5.0; r.cool = 99.0; await wait(1.5); var up := r.hp / r.top; _cut(r); say(up > 0.52 and not r.rooted, "roots: healed to %.0f %%, a blow cuts them" % (up * 100))
		3:
			var a := _cut(r); r.facing = r.to_him() + PI; r.body.rotation.y = r.facing; var b := _cut(r); say(is_equal_approx(a, 4.0) and is_equal_approx(b, 10.0), "shell: %.1f from before, %.1f from behind" % [a, b])
			await _still(r)
			for k in 32: var q: Vector2 = r.flat() + Vector2.from_angle(k * TAU / 32) * 3.4; h.place(Vector3(q.x, 0, q.y)); if s.fits(q) and r._room_to_run(6.0) >= 5.5: break      # somewhere it has room to run
			await _await(r, 2); var p0 := r.flat(); for i in 40: await wait(0.1); if r.dazed: break      # looked at when it happens: how long the move goes on after the run is the maker's business
			say(r.stun > 0.3 and p0.distance_to(r.flat()) > 2.0, "it runs %.1f m sideways and stands dazed" % p0.distance_to(r.flat()))
		4:
			await _await(r, 0); var hid := false; var hurt := 0.0
			for f in frames(8.67): await w.get_tree().process_frame; if r.under: hid = true; hurt += _cut(r); h.safe = 99.0
			say(hid and hurt == 0.0 and not r.under and r.stun > 0 and is_equal_approx(_cut(r), 15.0), "below ground nothing touches it; missed three times it is dazed and bare")
		5: await _await(r, 0); await wait(0.3); h.place(r.global_position + Vector3(sin(r.facing), 0, cos(r.facing)) * 2.4); h.strike = -1.0; h.wait.bell = 0.0; h.vigor = h.full; h.bell(); await wait(0.8); say(r.stun > 1.0 and r.later.is_empty(), "the bell breaks his skill: dazed %.1f s more" % r.stun)
		6: r.suffer(r.hp - r.top * 0.59, h.global_position); await wait(0.1); var c := r.crew.size(); var a := _cut(r); for b in r.crew.duplicate(): b.suffer(9999, h.global_position)
		7: r.suffer(r.hp - r.top * 0.24, h.global_position); await wait(0.8); var left := w.get_tree().get_nodes_in_group("loot").filter(func(q): return q.id in Rival.ARMS).size(); say(r.lost == 3 and r.haste > 1.35 and left == 3, "three arms lie there, he is %.2f times as quick" % r.haste)
		8: await _await(r, 0); await wait(r.busy); say(r.stun > 0.2, "all four beats missed: dazed"); await _still(r); await _await(r, 0); for f in frames(3.67): h.safe = 0.0; h.hp = h.top; await w.get_tree().process_frame
		9: var a := _cut(r); await _await(r, 1); var b := _cut(r); say(is_equal_approx(a, 7.0) and is_equal_approx(b, 15.0), "armour %.1f, belly %.1f" % [a, b])
		10: h.safe = 0.0; r._guard(); await wait(0.2); h.hp = h.top; h.safe = 0.0; var a := _cut(r); var lost_ := h.top - h.hp; await wait(1.4); say(a == 0.0 and lost_ > 1.0 and r.stun > 0.5 and is_equal_approx(_cut(r), 10.0), "the mirror gives back %.1f, then stands open" % lost_)
	if n == 6: await wait(0.3); say(r.crew.is_empty() and is_equal_approx(_cut(r), 10.0), "her crew is gone and she is bare again")
	h.safe = 0.0; await _still(r)

func _photo(which: String) -> void:      # quest photo-3:1@1.2 DIR: a picture of the third side boss on this map, 1.2 s after his second skill begins
	var n := int(which.get_slice(":", 0)); var k := int(which.get_slice(":", 1).get_slice("@", 0)); var t := float(which.get_slice("@", 1)); w.herd.clear_all(); w.hint.visible = false; var r := s.rival(n, s._den(w.plan)); own(["vk-giao_dan", "vk-dinh_ba", "vk-kich", "vk-gac_ngoc", "vk-sao_bang"][(n - 1) / 2]); await wait(0.2); _before(r, 3.4)
	Spells.peace = false; r.awake = true; r.facing = r.to_him(); r.body.rotation.y = r.facing; h.safe = 99.0; await _await(r, k); var age := 0.0
	while age < t: await w.get_tree().process_frame; age += w.get_process_delta_time()
	w.get_tree().paused = true; RenderingServer.render_loop_enabled = true; for i in 3: await RenderingServer.frame_post_draw
	w.get_viewport().get_texture().get_image().save_png("%s/tran-%02d.png" % [Array(OS.get_cmdline_user_args()).back(), n]); w.get_tree().quit()

func _ills() -> void:      # his strength, and what clings to him and to the creatures
	w.herd.clear_all(); Spells.peace = true; h.hp = h.top; h.vigor = h.full; h.ills.clear(); h.wait.bell = 0.0; h.wait.dash = 0.0; await wait(0.2)
	var a := h.vigor; h.bell(); say(h.vigor < a - 30.0 and h.ills.has("chuong"), "the bell takes %.0f of his strength and shelters him" % (a - h.vigor)); await wait(1.5)
	h.vigor = 10.0; h.wait.bell = 0.0; h.wait.dash = 0.0; h.strike = -1.0; h.move = ""; h.bell(); h.leap(); say(h.strike < 0 and h.dash <= 0, "without strength neither bell nor dash")
	h.vigor = 20.0; await wait(1.0); var back := h.vigor - 20.0; h.vigor = 20.0; h.ills.put("te"); await wait(1.0); say(back > 6.0 and h.vigor - 20.0 < 0.5, "it comes back %.1f a second, not at all while numbed" % back)
	for q in [["lua", "chay"], ["doc", "doc"], ["mau", "mau"], ["set", "te"], ["bong", "yeu"], ["da", "giap"]]:
		h.ills.clear(); for k in 40: h.safe = 0.0; h.hp = h.top; h.suffer(5.0, h.global_position, {el = q[0]})
		var hp0 := h.hp; await wait(0.8); say(h.ills.has(q[1]) and (h.hp < hp0 - 0.3) == Ills.COSTS.has(q[1]), "%s leaves %s, life %.1f less after a while" % [q[0], q[1], hp0 - h.hp])
	h.ills.clear(); h.hp = 1.5; h.ills.put("chay", 3.0, 20.0); await wait(1.0); say(h.hp > 0.0 and not h.down, "burning alone does not kill him"); h.ills.clear(); h.hp = h.top; var p0 := h.power(); h.ills.put("yeu"); var p1 := h.power(); h.ills.clear(); h.ills.put("manh"); say(p1 < p0 and h.power() > p0, "weak %.1f, usual %.1f, eager %.1f" % [p1, p0, h.power()])
	h.ills.clear(); var b: Beast = w.herd.add("linh_khien", 1, Vector2(h.global_position.x, h.global_position.z) + Vector2(2, 0)); for k in 30: b.life = b.top; b.suffer(1.0, h.global_position, {el = "lua"})
	b.life = 0.5; b.ills.put("chay", 3.0, 5.0); await wait(0.6); say(not is_instance_valid(b) or b.mood == "dead", "a creature may burn to death"); await wait(0.3); w.herd.clear_all(); Spells.peace = false
	for id in Ills.ALL: say(Ills.icon(id).get_width() > 60, "picture of " + id)

## What every weapon really does, without a word of luck: fifteen seconds of blows on one that stands still where a man with this weapon stands, and on three side by side. bare: as if the thing itself gave no attack, so that the kinds can be weighed against each other.
## What a map gives, by the game's own hand: every box on it, what lies about, and what its creatures and its boss leave. One line of JSON; tuyen/thu-cua-cai.py plays the ten chapters with it.
func _yields() -> void:
	var lot := 1; for a in OS.get_cmdline_user_args(): if a.begins_with("lot="): lot = int(a.substr(4))
	s.rng.seed = lot; s.bag.silent = true; for n in range(1, 11): s.bag.done[Memory.key(n)] = 1
	var out := {"map": w.key, "land": int(w.plan.get("land", 1)), "stage": int(w.plan.get("stage", 1)), "nam": s.laid.filter(func(q): return Items.ALL.has(q[0]) or Items.GOODS.has(q[0])).map(func(q): return q[0]), "ruong": [], "an": [], "vo": [], "quai": [], "trum": []}
	for b in s.boxes: out["vo" if b.breaks() else "an" if b.secret else "ruong"].append([b.id, b.holds])
	w.creatures(-1, true); out.con = w.herd.all.size(); s.brood.set_process(false)
	var take := func(k: String, who: Node3D) -> void:
		var before := w.get_tree().get_nodes_in_group("loot"); s._spoils(who); for l in w.get_tree().get_nodes_in_group("loot"): if not l in before and l is Loot: out[k].append(l.id)
	s.bag.level = 1; s.bag.xp = 0; var all_ := func() -> int: return s.bag.xp + range(1, s.bag.level).reduce(func(n, k): return n + 60 + 25 * (k - 1), 0)      # Bag.need
	for b in w.herd.all: take.call("quai", b)
	out.xp = all_.call(); s.bag.level = 1; s.bag.xp = 0
	for f in s.foes: take.call("trum", f)
	out.xp_trum = all_.call()
	print("CUA ", JSON.stringify(out))

func _might() -> void:
	Spells.peace = true; var only := ""; for a in OS.get_cmdline_user_args(): if a.begins_with("loai="): only = a.substr(5)
	for id: String in Items.ALL.keys().filter(func(k): return Items.place(k) == "vk" and (only == "" or Gear.kind_of(k) == only)):
		var out := []
		for many in [1, 3]:
			w.herd.clear_all(); h.bag = Bag.fresh(); h.bag.silent = true; h.bag.add(id, false); h.bag.wear(h.bag.things.size() - 1); h.carry(h.bag); h.gifts = Gifts.new(h); h.ills.clear(); h.move = ""; h.strike = -1.0; h.next = 0; h.vigor = 0.0; h.rng.seed = 7
			var p := Vector2(h.global_position.x, h.global_position.z); var on := Vector2(sin(h.facing), cos(h.facing)); var l: Array[Beast] = []; var away: float = Hero.stands(h.kind); var blows := 0; var was := ""
			for i in many: var b: Beast = w.herd.add("soi", 1, p + on.rotated((i - (many - 1) / 2.0) * 0.55) * (away + 0.35)); b.top = 1e6; b.life = 1e6; l.append(b)
			for t in 60 * 15:
				for i in many: l[i].at = p + on.rotated((i - (many - 1) / 2.0) * 0.55) * (away + l[i].r); l[i].ills.clear()
				h.global_position = Vector3(p.x, h.global_position.y, p.y); h.facing = atan2(on.x, on.y); if t % 9 == 0: h.hit()
				await w.get_tree().physics_frame
				if h.move != was: was = h.move; blows += int(was != "")
			var sum := 0.0; for b in l: sum += 1e6 - b.life
			out.append(sum / 15.0)
		print("SUC ", JSON.stringify({"id": id, "loai": h.kind, "bac": Items.rank(id), "mot": snappedf(out[0], 0.1), "ba": snappedf(out[1], 0.1), "tran": snappedf(out[0] / (1.0 + h.give.cong / 100.0), 0.1), "tran3": snappedf(out[1] / (1.0 + h.give.cong / 100.0), 0.1)}))
	w.herd.clear_all(); Spells.peace = false

func _gear() -> void:      # every thing is worth what its rank may be, every gift wakes up, melting keeps what he wears
	for id in Items.ALL:
		var r := Items.rank(id); var top: float = Items.BUDGET.get(Items.place(id), Items.BUDGET[""])[r]; var n := Items.worth(id); if absf(n - top) > 0.9 and not id in ["vk-kiem_muoi", "vk-kiem_gi"]: say(false, "%s is worth %.1f, its rank %.1f" % [id, n, top])
		var must := (r >= 2) if Items.place(id) == "vk" else (r >= 3); if must != Gifts.ALL.has(id): say(false, id + ": gift missing or too many")
	say(true, "%d things weighed, %d gifts" % [Items.ALL.size(), Gifts.ALL.size()]); print("GIFT ", Gifts.say("vk-sao_bang"), " | ", Gifts.say("tb-gang_bang"), " | ", Gifts.say("tb-giap_vua"))
	var rng := RandomNumberGenerator.new(); rng.seed = 5
	for luck in 7:
		var c := [0, 0, 0, 0, 0]; for k in 2000: c[Items.rank(Items.roll(rng, luck, "", 1))] += 1
		var good := true; for i in 5: good = good and absf(c[i] / 20.0 - Items.ODDS[luck][i]) < 3.5
		say(good, "luck %d: %s of 2000" % [luck, c])
	Spells.peace = true
	for id in Gifts.ALL:
		w.herd.clear_all(); h.bag = Bag.fresh(); h.bag.silent = true; h.bag.add(id, false); h.bag.wear(1); h.carry(h.bag); h.gifts = Gifts.new(h); h.ills.clear(); h.vigor = 50.0; h.move = ""; h.strike = -1.0; for k in h.wait: h.wait[k] = 0.0
		var p := Vector2(h.global_position.x, h.global_position.z); var l: Array[Beast] = []
		for i in 3: var b: Beast = w.herd.add("linh_khien", 1, p + Vector2(sin(h.facing), cos(h.facing)).rotated((i - 1) * 0.5) * 1.3); b.top = 9000.0; b.life = 9000.0; l.append(b)
		var g: Array = Gifts.ALL[id]; var sum := 27000.0
		match g[1]:
			"hit":
				for t in 60 * 14:
					if t % 40 == 0: for i in 3: l[i].at = p + Vector2(sin(h.facing), cos(h.facing)).rotated((i - 1) * 0.5) * 1.3
					h.hit(); await w.get_tree().physics_frame
					if h.gifts.fired.has(id): break
			"crit":
				h.give.chi = 100.0
				for t in 60 * 5:
					h.hit(); await w.get_tree().physics_frame
					if h.gifts.fired.has(id): break
			"kill": s._spoils(l[0])
			"bell": h.bell()
			"dash": h.leap()
			"drink": h.hp = 30.0; h.bag.goods["vp-thuoc_mau"] = 1; h.drink(); await wait(0.9)
			"hurt": h.safe = 0.0; h.suffer(5.0, l[0].global_position)
			"low": h.safe = 0.0; h.hp = h.top * 0.3; h.suffer(1.0, l[0].global_position)
			"more": l[0].ills.put("chay", 9.0); l[0].ills.put("cham", 9.0); h.hp = 20.0; h.give.chi = 0.0; var k := h.worth(s.foes[0] if g[3][0] == "king" else l[0]) if g[3][0] != "king" or s.foes else float(g[2]); say(is_equal_approx(k, g[2]), "%s: %.2f" % [id, k]); continue
		await wait(0.35); var left := 0.0; for b in l: left += b.life
		var acts := g.slice(3).map(func(q): return q[0]); var ok: bool = h.gifts.fired.has(id)
		if "burst" in acts or "chain" in acts: ok = ok and left < sum
		if "freeze" in acts: ok = ok and l.any(func(b): return b.ills.has("bang") or b.stun > 0)
		say(ok, "%s (%s) %s: fired %s, gathered %s, lost %.0f, frozen %s, at %s" % [id, g[0], g[1], h.gifts.fired.get(id, 0), h.gifts.count.get(id, 0), sum - left, l.map(func(b): return b.ills.on.keys()), l.map(func(b): return snappedf(b.at.distance_to(p), 0.1))])
	w.herd.clear_all(); var bag := Bag.fresh(); bag.silent = true; bag.add("tb-mu_da"); bag.add("vk-kich"); bag.add("tb-giap_da"); var got := bag.melt(2); say(got == 3 and bag.at("giap").id == "tb-giap_da" and bag.at("mu").id == "tb-mu_da" and bag.count("vp-quang_sao") == 3 and bag.melt(0) == 0, "melting gives %d and he keeps what he wears" % got); Spells.peace = false

func _vua(which: String) -> void:
	# --- the Nameless King: every decree reaches a Cai who stands still, leaves alone one who gets out in time, ends when it should; then both his lives
	if s.foes.is_empty() or not s.foes[0] is King: say(false, "this trial belongs on the Nameless King's map: res://maps/mo-dau-hac-thanh.json"); return
	var k: King = s.foes[0]; var all_: Array = King.DECREES.keys(); if which.begins_with("ne"): await _dodge(k, which); return
	if which != "" and which != "tran": all_ = Array(which.split("+"))
	if which != "tran":
		w.herd.clear_all(); Spells.peace = false; k.awake = true
		for n: String in all_:
			var span: Array = King.DECREES[n]; var d := clampf(3.0, float(span[0]) + 0.3, float(span[1]) - 0.4); k._drop(); k.act = 2; k.hp = k.top; k.cool = 99.0; k.stun = 0.0; k.owed = false; k.global_position = Vector3(k.home.x, k.global_position.y, k.home.y); h.place(k.global_position + Vector3(0.3, 0, d)); h.hp = h.top; await wait(0.2); k.facing = k.to_him()
			var cost := 0.0; var hits := 0; var beats := []; k._let_go(n); k.next = ""; k.cool = 99.0; var long := k.busy; var t := 0.0
			while t < long + 1.2: h.hp = h.top; h.safe = 0.0; h.down = false; h.slow = 0.0; await w.get_tree().physics_frame; t += 1 / 60.0; if h.hp < h.top: cost += h.top - h.hp; hits += 1; beats.append(snappedf(t, 0.01))
			say(hits > 0 and k.busy <= 0 and k.body.visible, "%s from %.1f m: %d hits, %.0f of %d life, at %s, %.1f s; he stands %.1f m from where he began" % [Decree.CALLED[n], d, hits, cost, h.top, beats.slice(0, 9), long, k.flat().distance_to(k.home)])
			for q in w.get_tree().get_nodes_in_group("evil"): q.queue_free()
	if which == "" or which == "tran":
		k._drop(); k.act = 1; k.rage = 0; k.top = King.LIFE[0]; k.hp = k.top; k.cool = 0.5; k.before = []; h.place(k.global_position + Vector3(0, 0, 5)); k.awake = true; Spells.peace = false; var used := [{}, {}]; var last := 0; var took := 0.0; var t := 0.0; var turned := -1.0; var bars := []; var moved := -1
		while t < 200.0 and not k.dead:
			if h.hp < h.top: took += h.top - h.hp
			h.hp = h.top; h.down = false; await w.get_tree().physics_frame; t += 1 / 60.0
			if k.turn_ != last: last = k.turn_; used[k.act - 1][k.doing] = int(used[k.act - 1].get(k.doing, 0)) + 1
			if k.turning <= 0 and not k.gone: k.suffer(k.top / 60.0 / 60.0, h.global_position)      # each life lasts a minute and more
			if k.act == 2 and turned < 0: turned = t; bars.append(k.tag.text)
			if k.busy <= 0 and k.turn_ != moved: moved = k.turn_; var q := k.flat() + Vector2.from_angle(k.rng.randf() * TAU) * k.rng.randf_range(2.0, 9.0); if s.fits(q): h.place(Vector3(q.x, 0, q.y))      # he runs about
		say(h.bag.weapon() == "vk-kiem_muoi" and not h.body.hung.has("ngu") and h.bag.count(Bag.OWN) == 0, "the sword nobody could draw is in his hand")
		say(turned > 0 and k.dead, "first life spent after %.0f s, he rises as %s and falls after %.0f s" % [turned, bars, t]); say(used[0].size() >= 7 and used[1].size() >= 10, "first life: %s; second life: %s" % [used[0], used[1]]); print("  he cost a Cai who never dodged %.0f life, %.0f a second" % [took, took / t])

## Can one live through it? A Cai who only runs, and never leaps, looks half a second ahead: how often does each decree still catch him?
func _dodge(k: King, which: String) -> void:
	w.herd.clear_all(); Spells.peace = false; k.awake = true; var second := which == "ne2"; var tries := 4; var rows := []
	for n: String in King.DECREES:
		if (int(King.DECREES[n][3]) == 2) != second: continue
		var hits := 0; var cost := 0.0
		for i in tries:
			var span: Array = King.DECREES[n]; k._drop(); k.act = 2 if second else 1; k.hp = k.top; k.cool = 99.0; k.stun = 0.0; k.owed = false; k.global_position = Vector3(k.home.x, k.global_position.y, k.home.y + 3.0); var d := lerpf(maxf(2.2, span[0]), minf(8.0, span[1]) - 0.3, i / (tries - 1.0)); var p := k.flat() + Vector2(0.2 - 0.1 * i, 1.0).normalized() * d; if not s.fits(p): p = k.flat() + Vector2(1, 0.2) * d
			h.place(Vector3(p.x, 0, p.y)); h.hp = h.top; h.safe = 0.0; h.ills.clear(); h.slow = 0.0; await wait(0.15); k._let_go(n); k.next = ""; k.cool = 99.0; var t := 0.0; var long := k.busy
			while t < long + 1.0:
				h.hp = h.top; h.safe = 0.0; h.down = false; h.ills.clear(); await w.get_tree().physics_frame; t += 1 / 60.0; if h.hp < h.top: hits += 1; cost += h.top - h.hp
				var me := h.global_position; var best := me; var least := _risk(me, 0.0)
				if least > 0.0:
					for r: float in [0.6, 1.2, 1.9, 2.7, 3.6]: for j in 16: var q := me + Vector3(cos(j * TAU / 16), 0, sin(j * TAU / 16)) * r; var x := _risk(q, r) if s.fits(Vector2(q.x, q.z)) else INF; if x < least: least = x; best = q
					var go := (best - me).limit_length((2.6 if h.slow > 0 else 4.3) / 60.0); if s.fits(Vector2(me.x + go.x, me.z + go.z)): h.global_position += go
			for q in w.get_tree().get_nodes_in_group("evil"): q.free()
		rows.append([n, hits, cost]); say(cost / tries < h.top * 0.25, "%s: %.1f hits a time, %.0f life of %d" % [Decree.CALLED[n], hits / float(tries), cost / tries, h.top])

func _risk(q: Vector3, way: float) -> float:
	var x := way * 0.02
	for f in w.get_tree().get_nodes_in_group("evil"):
		var e := f as Fx; if e == null: continue
		for b in e.blows: var left: float = b.a - e.age; if not b.done and b.n > 0 and left > -0.02 and left < 1.0 and Fx.inside(b, q): x += b.n * (1.3 - left) * (1.0 if left > way / 4.3 - 0.05 else 0.6)
		for z in e.shots: if not z.done and e.age < z.a + z.d: for m in 5: var u: float = e.age - z.a + 0.12 * m; if u >= 0 and u < z.d and e._shot_at(z, u).distance_to(Vector3(q.x, e._shot_at(z, u).y, q.z)) < 0.7: x += 0.5
	return x

func beside(f: Folk) -> void:      # where F means this one, not somebody who stands nearer
	for k in 32:
		var p := f.global_position + Vector3(sin(k * TAU / 16), 0, cos(k * TAU / 16)) * (1.0 if k < 16 else 1.5); if not s.fits(Vector2(p.x, p.z)): continue
		h.place(p); await wait(0.1); if s.trade.npc == f: return

## The smith, the healer, the errand of the chapter and the bell where he wakes.
func _air() -> void:      # what the weather does to bodies
	Actor.frugal = false; await wait(0.5); var b := h.body; w.heaven.set_now(12.0, "quang" if Heaven.KINDS.has("quang") else Heaven.KINDS.keys()[0]); await wait(0.5); var calm := 0.0; var gale := 0.0
	for i in 20: await wait(0.05); calm += b.springs.external_force.length()
	w.heaven.set_now(12.0, "dong"); await wait(0.3)
	for i in 20: await wait(0.05); gale += b.springs.external_force.length()
	say(gale > calm * 1.5 and gale > 2.0, "a storm pulls at his cloak: %.2f, fair weather %.2f" % [gale / 20, calm / 20]); say(b.soak > 0.05, "rain wets him: %.2f" % b.soak)
	var x := Vector2(Air.WAY.x, Air.WAY.y).normalized(); say(Air.help(-x) < 0.95 and Air.help(x) > 1.0, "against the storm %.2f of his pace, with it %.2f" % [Air.help(-x), Air.help(x)])
	w.heaven.set_now(12.0, "tuyet"); await wait(2.0); say(b.white > 0.03, "snow lies on him: %.2f" % b.white); w.heaven.lying = 1.0; Air.lying = 1.0; h.hp = h.top; w.herd.clear_all(); var was: int = Traces.me.made.print + Traces.me.made.ring
	for d in ["right", "down", "left", "up"]: Input.action_press(d); await wait(0.8); Input.action_release(d)
	say(Traces.me.made.print + Traces.me.made.ring > was + 2, "his steps leave %d marks" % (Traces.me.made.print + Traces.me.made.ring - was))
	say(w.folk.is_empty() or w.folk.any(func(f): return f.body.springs == null or f.body.springs.external_force.length() > 0.0 or f.body.thrift > 0), "the wind reaches the people too")

func _map() -> void:      # M opens and closes the map, and he stands on it where he stands
	var c: Chart = s.chart; say(c.corner.visible, "the small map is there"); var bad := 0; var r := RandomNumberGenerator.new(); r.seed = 4
	for i in 12:
		var p := Vector2(r.randf_range(Land.EDGE.position.x, Land.EDGE.end.x), r.randf_range(Land.EDGE.position.y, Land.EDGE.end.y)); if not s.fits(p): continue
		h.place(Vector3(p.x, 0, p.y)); await wait(0.05); var me := c._me(); var at := c.put(c.great, me, true) / c.great.size * c.full.size + c.full.position; var mid := c.put(c.leaf, me, false)
		if at.distance_to(me) > 0.01 or mid.distance_to(c.leaf.size / 2) > 0.5 or not Rect2(Vector2.ZERO, c.great.size).has_point(c.put(c.great, me, true)): bad += 1
	say(bad == 0, "wherever he goes both maps show him there")
	var k := InputEventKey.new(); k.keycode = KEY_M; k.physical_keycode = KEY_M; k.pressed = true; Input.parse_input_event(k); await w.get_tree().create_timer(0.2, true).timeout; say(c.book.visible and w.get_tree().paused, "M opens the great map and the world waits")
	c.turn(1); await w.get_tree().create_timer(0.1, true).timeout; say(c.all.get_child_count() == 138, "%d fields for all lands" % c.all.get_child_count())
	Input.parse_input_event(k.duplicate()); await w.get_tree().create_timer(0.2, true).timeout; say(not c.book.visible and not w.get_tree().paused and not h.busy, "M closes it again"); c.mark(); say(s.bag.done.has("qua:" + w.key), "this land counts as visited")

## The shops: every kind on every one of the six places has something to sell, prices hold, buying and selling move gold and things, nothing can be made to grow money.
func _cho() -> void:
	var shop: Shop = s.shop; var b := s.bag; var odd := []; var few := 99
	for id in Items.ALL.keys() + Items.GOODS.keys():
		if Shop.price(id) > 0 and Shop.worth_of(id) * 2 > Shop.price(id): odd.append(id)
		if Items.rank(id) == 4 and Items.ALL.has(id) and Shop.price(id) > 0 or id.begins_with("vp-nv_") and Shop.price(id) > 0: odd.append(id)
	for id in Craft.BREW.keys() + Craft.ELIXIR.keys():      # what is brewed from bought herbs must not sell for more than they cost
		var cost := 0; var needs := Craft.needs(id); for k in needs: cost += Shop.price(k) * needs[k] if k != "vp-dong_vang" else int(needs[k])
		if Shop.worth_of(id) > cost: odd.append([id, Shop.worth_of(id), cost])
	say(odd.is_empty(), "prices hold %s" % [odd])
	odd = []
	for m in {"tran-1": 2, "thanh-1": 4, "tran-2": 6, "thanh-2": 7, "tran-3": 9, "thanh-3": 10}:
		for k in Shop.KINDS:
			for lv in [1, 9, 20, 40]:
				var l := Shop.stock(k, m, {"tran-1": 2, "thanh-1": 4, "tran-2": 6, "thanh-2": 7, "tran-3": 9, "thanh-3": 10}[m], lv); few = mini(few, l.size())
				for id in l: if Shop.price(id) <= 0 or l.count(id) > 1 or not (Items.ALL.has(id) or Items.GOODS.has(id)): odd.append([m, k, id])
	say(odd.is_empty() and few >= 6, "every shelf is full, at least %d things on it %s" % [few, odd])
	shop.open({"shop": "giap", "name": "thử"}, "thanh-1"); var g: String = shop.shelf().filter(func(k): return Items.ALL.has(k))[0]; shop.pick = g; b.goods["vp-dong_vang"] = Shop.price(g) - 1; say(not shop.buy(), "too little gold buys nothing"); b.goods["vp-dong_vang"] = 2000
	var n := b.things.size(); shop.pick = g; say(shop.buy() and b.things.size() == n + 1 and b.count("vp-dong_vang") == 2000 - Shop.price(g) and g not in shop.shelf(), "bought %s for %d; it is gone from the shelf" % [Items.name_of(g), Shop.price(g)])
	shop.turn(true); shop.pick = g; shop.at = b.things.size() - 1; var gold := b.count("vp-dong_vang"); say(shop.sell() and b.things.size() == n and b.count("vp-dong_vang") == gold + int(Shop.price(g) * Shop.BACK), "sold it again")
	say(shop.mine().all(func(q): return q[1] < 0 or not b.is_worn(q[1])), "what he wears is not for sale"); b.goods["vp-thit"] = 5; shop.pick = "vp-thit"; shop.at = -1; say(shop.sell(5) and b.count("vp-thit") == 0, "five at a time"); shop.close(); say(not h.busy and not w.get_tree().paused, "he goes out again")

func _trade() -> void:
	var b := h.bag; for g in Items.GOODS: b.goods[g] = 9999
	var r0 := RandomNumberGenerator.new(); r0.seed = 4; own("vk-kiem_linh"); var i: int = b.worn.vk; var last := 0.0; var steps := []
	for n in Craft.TOP:
		b.forge(i, "", "", 0.0); var v := Items.worth(b.things[i].id, b.things[i].forge, b.things[i].get("extra", [])); steps.append(snappedf(v, 0.1)); if v <= last: say(false, "+%d is no better than the one before" % (n + 1))
		last = v
	say(b.things[i].forge == 10 and b.things[i].extra.size() == 4 and b.forge(i, "", "", 0.0) == -1, "forged to +10, four gifts of its own %s, then no further; worth %s" % [b.things[i].extra, steps])
	own("tb-giap_da"); i = b.worn.giap; b.things[i].forge = 9; b.forge(i, "", "", 0.99); b.forge(i, "", "", 0.99); say(b.things[i].forge == 9 and absf(Craft.chance(b.things[i]) - 2.4) < 0.01 and absf(Craft.chance(b.things[i], "vp-qu_10", "vp-an_tho") - 20.4) < 0.01, "two strokes fail: still +9, and the next is at %s; with the best of everything at %s" % [Craft.pct(Craft.chance(b.things[i])), Craft.pct(Craft.chance(b.things[i], "vp-qu_10", "vp-an_tho"))]); for q in Craft.ORES: b.goods[q] = 0
	say(b.forge(i, "", "", 0.0) == -1, "without ore no stroke"); b.goods["vp-qu_01"] = 9; b.things[i].forge = 9; say(b.forge(i, "", "", 0.0) == 1 and b.things[i].forge == 10, "the ore of the first chapter alone brings it to +10")
	var won := [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
	for n in 10:
		for k in 1000:
			b.things[i].forge = n; b.things[i].luck = 0; b.things[i].extra = []; for g in Craft.fee(n, "vp-qu_01"): b.goods[g] = 9999
			won[n] += int(b.forge(i, "", "", r0.randf()) == 1)
	say(range(10).all(func(n): return absf(won[n] / 10.0 - Craft.CHANCE[n]) < 4.0), "of 1000 strokes each held %s" % [won])
	b.things[i].forge = 3; b.silent = false; b.save("user://thu.json"); var c := Bag.load_("user://thu.json"); say(c.things[b.worn.vk].forge == 10 and c.things[b.worn.vk].extra == b.things[b.worn.vk].extra, "+10 and its gifts are saved and read again"); b.silent = true; DirAccess.remove_absolute(ProjectSettings.globalize_path("user://thu.json"))
	b.goods = {}; for id in Craft.BREW: b.goods[id] = 0
	for id in Craft.BREW:
		for g in Craft.BREW[id]: b.goods[g] = Craft.BREW[id][g]
		var one := b.brew(id); if not one or b.count(id) != 1 or b.brew(id): say(false, id + " is not brewed as it should be")
	h.ills.clear(); h.give = b.stats()
	for id in Craft.LASTS: h.strike = -1.0; h.move = ""; h.busy = false; h.wait.drink = 0.0; h.sip_of(id); await wait(1.6); if not h.ills.has(Craft.LASTS[id][0]) or b.count(id) != 0: say(false, id + " does nothing")
	for id in Craft.ELIXIR: h.ills.clear(); h._works(id); if not Craft.ELIXIR[id][0].keys().all(func(q): return h.ills.has(q)): say(false, id + " does nothing")
	b.goods["vp-tl_03"] = 1; b.goods["vp-tl_10"] = 1; say(b.flask() == "vp-tl_10" and not b.knows("vp-tl_10"), "ten elixirs work; the best is under key 8")
	h.ills.clear(); h.ills.put("thep"); h.vigor = 5.0; h.strike = -1.0; h.move = ""; h.wait.drink = 0.0; h.sip_of("vp-thuoc_xanh"); await wait(1.2); say(h.vigor > 90 and h.ills.has("thep") and h.ills.on.thep.left > 60, "nine potions brewed; the draughts last, strength is back: %d" % h.vigor); h.ills.clear()
	var t := s.trade
	for who in ["tho_ren", "lai_buon"]:
		var l: Array = w.folk.filter(func(f): return f.id == who); if l.is_empty(): say(w.plan.has("hidden") or w.plan.has("folk"), "nobody is " + who); continue
		w.hint.visible = true; await beside(l[0]); say(t.who == who, "beside him: " + t.label()); t.use(); say(t.ui.visible and t.ui.what == ("ren" if who == "tho_ren" else "thuoc"), "his window opens"); t.ui.fill(); t.ui.close(); await wait(0.1)
	var me: Array = w.folk.filter(func(f): return f.id == Craft.want(s.chapter))
	if me:
		await beside(me[0]); var q := t.wanted(); t.use(); await wait(0.2); say(t.stage() == 1 and w.says.text == Names.of(q[2]), "the errand is asked: %s | %s" % [w.says.text.left(50), Names.of(q[2]).left(50)]); w.talk(); w.talk(); if w.partner: w.partner.hush(); w.partner = null; h.busy = false; w.box.visible = false
		for k in 200:
			if b.count(q[0]) >= q[1]: break
			s._spoils(lone("linh_xuong", 0))
			for l in w.get_tree().get_nodes_in_group("loot"):
				if l.key == "": l.remove_from_group("loot"); l.queue_free(); if l.id == q[0]: s._have(l.id)
		for l in w.get_tree().get_nodes_in_group("loot"): if l.key == "": l.queue_free()
		w.herd.clear_all(); await beside(me[0]); var gold := b.count("vp-dong_vang"); t.use(); await wait(0.2); say(t.stage() == 2 and b.count("vp-dong_vang") > gold and b.count("vp-da_may") >= 2, "found among the fallen, brought back and paid"); if w.partner: w.partner.hush(); w.partner = null; h.busy = false; w.box.visible = false
	if s.garden:
		var l: Loot = s.garden[0]; var many := s.garden.size(); var had := b.count(l.id); var id := l.id; h.strike = -1.0; h.move = ""; h.busy = false; for o in w.get_tree().get_nodes_in_group("loot"): if o != l: o.remove_from_group("loot")
		h.place(l.to + Vector3(0.5, 0, 0)); await wait(0.3); say(b.count(id) == had and s.near == l, "wild: " + s.label()); s.act(); await wait(0.6); say(b.count(id) > had, "%d things grow here; %d %s gathered" % [many, b.count(id) - had, Items.name_of(id)]); s.garden.map(func(o): o.add_to_group("loot"))
	say(s.garden.size() > 5, "enough grows on this map"); say(t.bells.size() > 0 or w.plan.has("hidden"), "%d bells on this map" % t.bells.size())
	if t.bells:
		var old := Vector2(w.plan.start[0], w.plan.start[1]); say(t.home() == old, "no bell bound: he wakes where he came in"); var bl: Trade.Bell_ = t.bells[-1]; h.place(bl.global_position); await wait(0.2); say(t.who == "bell", t.label()); t.use()
		if bl.fire:
			say(t.ui.visible and t.ui.what == "trai", "the campfire's window opens"); t.bind(t.ui.bell); h.hp = 20.0
			for id in Craft.MEALS: b.goods = Craft.needs(id).duplicate(); h.ills.clear(); t.ui.brew_ = id; t.ui.fill(); t.ui._cook(1); if not Craft.MEALS[id][4].keys().all(func(q): return h.ills.has(q)): say(false, id + " does nothing")
			say(h.hp > 60.0, "five meals cooked and eaten"); t.ui.close(); h.ills.clear()
		h.place(Vector3(old.x, 0, old.y)); Spells.peace = false; h.safe = 0.0; h.busy = false; h.suffer(99999.0, h.global_position); await wait(3.6); var p := Vector2(h.global_position.x, h.global_position.z); say(p.distance_to(bl.wake) < 0.6 and not h.down, "he falls and wakes by the bell, %.1f m from it" % p.distance_to(bl.wake)); Spells.peace = true; await wait(3.0)
	h.bag = Bag.fresh(); h.bag.silent = true; s.bag = h.bag; h.carry(h.bag); s.bag.done = {}

## Where this map leads to, and whether one can walk there: quest noi res://maps/X.json
func _noi() -> void:
	var a := Vector2(w.plan.start[0], w.plan.start[1]); var b := Vector2(w.plan.exit[0], w.plan.exit[1]); var way: Way = w.herd.way; var reach := way.spread(b, 0.36)
	say(w.after != "" or w.key == "mo-dau-hac-thanh" or w.key == "mo-dau-song-ru" and not ResourceLoader.exists("res://maps/c01-m01.json"), "%s leads to %s" % [w.key, w.after.get_file() if w.after else "nowhere"]); say(w.at_exit != null, "the word at the way out is there"); say(reach[way.cell(a)] < Way.FAR, "from the way in one can walk to the way out"); print("creatures ", w.herd.made)

## The night the game begins with (prologue.gd): quest mo res://maps/mo-dau-hac-thanh.json mo-dau. Once by two thirds of his life, once by Cai's own fall ("quest mo-nga").
func _opening() -> void:
	var p: Prologue = w.get_node_or_null("mo-dau"); say(p != null, "the opening has begun"); if p == null: return
	var own := FileAccess.get_file_as_string(Bag.FILE); var k: Foe = p.foe; var b := h.body; say(h.bag.silent and h.bag == s.bag, "what he wears tonight is written nowhere"); say(k is King and p.pieces.size() == 7, "the Nameless King before him, %d pieces of armour" % p.pieces.size())
	while p.part == "mo": await w.get_tree().physics_frame
	say(not h.busy and k.is_physics_processing() and not Spells.peace, "after %.1f s it is his turn" % p.t); var fall: bool = w.words().has("mo-nga"); h.safe = 0.0
	if fall: h.suffer(99999.0, k.global_position)
	else:
		var heard := []
		while p.part == "danh":
			h.hp = h.top; k.suffer(k.top / 90.0, h.global_position); await w.get_tree().physics_frame
			if not p.tolls in heard: heard.append(p.tolls)
		say(p.tolls == 9 and heard.size() >= 7, "the bells of the fight: %s" % [heard]); say(k.hp > k.top * 0.28 and k.act == 1, "it ends with %.0f%% of his life left" % (100.0 * k.hp / k.top))
	while p.part != "ket": await w.get_tree().physics_frame
	say(not h.down and p.fell == fall, "the end comes, he stands"); var worn := -1; var low := 9.0; var seen := []
	var after := Timer.new(); after.wait_time = 0.001; after.process_priority = 90; p.add_child(after); after.start()      # its turn comes when all have moved
	after.timeout.connect(func(): if p.held and p.t > Prologue.P1 + 0.9: seen.append((p.spear.global_transform * Vector3(0, p.spear.tip() - 0.10, 0)).distance_to(p._fingers())))
	while not p.over:
		await w.get_tree().process_frame
		if worn < 0 and p.t > Prologue.BLOW: worn = p.pieces.filter(func(q): return b.hung.has(q[0])).size()
		if p.t < Prologue.BLACK: low = minf(low, h.global_position.y)
	var far: float = seen.max() if seen else 9.0; say(seen.size() > 100 and far < 0.03, "the point stays between his two fingers: at most %.1f cm off" % (far * 100)); say(worn == 0, "of the armour %d pieces are left at the blow" % worn); say(not b.hung.has("vk") and b.hung.has("ngu"), "his sword is shut in its sheath, at his hip"); say(low < -5.0, "he falls to %.1f m" % low); say(FileAccess.get_file_as_string(Bag.FILE) == own, "his own bag is untouched")
