class_name SoundTrial
extends RefCounted
## Does everything that happens ask for its sound, and by a name that is on the list? godot --headless --fixed-fps 30 -- am [cai | quai | vua | bay | than0..3] res://maps/c03-m01.json ten=FILE (python tuyen/thu-am-thanh.py)
## FILE: all names of tuyen/am-thanh.py, one on a line. No sound file is needed: each name stands for a fifth of a second of nothing.

var w: Node3D; var h: Hero; var s: Adventure; var bad := 0; var names := {}; var all := {}

func say(good: bool, text: String) -> void: print(("ok   " if good else "FAIL ") + text); bad += int(not good)
func wait(t: float) -> void:
	for i in ceili(t * 30.0): await w.get_tree().process_frame
func own(id: String) -> void: h.bag.add(id, false); h.bag.wear(h.bag.things.size() - 1)
func free_() -> void: h.strike = -1.0; h.move = ""; h.vigor = h.full; h.safe = 0.0; h.hp = h.top; for k in h.wait: h.wait[k] = 0.0

## Does it, waits, and looks what was asked for. wanted: names; "vung-*" is any that begins so.
func hears(text: String, wanted: Array, act: Callable, t := 0.3) -> void:
	keep(); Sound.asked = {}; await act.call(); if t > 0: await wait(t)
	var lack := wanted.filter(func(n): return not Sound.asked.keys().any(func(k): return k == n or n.ends_with("*") and k.begins_with(n.trim_suffix("*")))); say(lack.is_empty(), "%s: %s" % [text, wanted if lack.is_empty() else "not heard %s, only %s" % [lack, Sound.asked.keys()]])
func keep() -> void: for k in Sound.asked: all[k] = all.get(k, 0) + Sound.asked[k]
func on_list(n: String) -> bool: return names.has(n) or names.has(n + "-1")

func run(world: Node3D) -> void:
	w = world; h = w.hero; s = w.story; h.bag = Bag.fresh(); h.bag.silent = true; s.bag = h.bag; h.carry(h.bag); s.bag.done = {}; seed(3); Spells.peace = true; w.herd.clear_all(); var file := ""
	for a in OS.get_cmdline_user_args(): if a.begins_with("ten="): file = a.trim_prefix("ten=")
	say(not is_instance_valid(Sound.me) and Sound.at("nhat", Vector3.ZERO) == 0, "without a loudspeaker there is no node and no fault")
	for n in FileAccess.get_file_as_string(file).split("\n", false): names[n] = 1
	say(names.size() > 250, "%d names on the list" % names.size())
	Sound.fake = {"nothing": 1}; Sound.enter(w); await wait(0.6); say(is_instance_valid(Sound.me) and Sound.me.world == w, "the very first call is not lost"); var no := Sound.flat("nhat"); say(is_instance_valid(Sound.me) and no == 0 and Sound.me.tune == "" and Sound.me.loops.all(func(v): return not v.p.playing), "with no file at all nothing plays and nothing breaks")
	Sound.fake = names; Sound.book = {}; Sound.streams = {}; Sound.note = true; await wait(0.6)
	var part := "" if w.words().size() < 2 or w.words()[1].contains("=") else String(w.words()[1])
	if part in ["", "cai"]: await _cai(); await _finds()
	if part in ["", "quai"]: await _creatures(); _spells(); await _land(); await _limits(); await _ballads(); await _menu(); _speech()
	if part in ["", "vua"]: await _kings()
	if part in ["", "bay"]: await _pack()
	if part.begins_with("than"): var k := int(part.trim_prefix("than")); await _bodies(k * 9, k * 9 + 9)      # than0 to than3: nine bodies each
	keep(); var off := all.keys().filter(func(k): return not on_list(k)); say(off.is_empty(), "every name asked for is on the list (%d)" % all.size() if off.is_empty() else "names that nobody makes: %s" % [off])
	print("ASKED ", " ".join(all.keys()))
	print("AM ", "OK" if bad == 0 else "%d FAULTS" % bad); w.get_tree().quit(int(bad > 0))

func _cai() -> void:
	var a := Vector2(w.plan.start[0], w.plan.start[1]); h.place(Vector3(a.x, 0, a.y)); var n := 0; var was := h.global_position; var far := 0.0; Sound.asked = {}
	for d in ["right", "left"]:
		Input.action_press(d); Input.action_press("run")
		for i in 60: await w.get_tree().process_frame; far += h.global_position.distance_to(was); was = h.global_position
		Input.action_release(d); Input.action_release("run")
	for k in Sound.asked: if k.begins_with("chan-"): n += Sound.asked[k]
	say(n > 3 and far / n > 0.5 and far / n < 2.2, "%d footfalls on %.1f m, one every %.2f m" % [n, far, far / maxf(n, 1)]); await wait(0.5)
	var grounds := {}; for x in range(-19, 19): for z in range(-11, 13): if Land.open(x, z): grounds[Sound.steps(w, Vector3(x, 0, z))] = 1
	say(grounds.size() >= 3, "what is underfoot on this map: %s" % [grounds.keys()]); for k in grounds: all[k] = 1
	var arms := {}; for id: String in Items.ALL: if id.begins_with("vk-"): arms[Gear.kind_of(id)] = id
	for k in Hero.FORCE:
		if k == "tay": h.bag.off("vk")
		else: own(arms[k])
		free_(); await hears("a blow with " + k, ["vung-" + ("gay" if k == "gay" else k)], func(): h.hit(), 0.9); h.next = 0
	own("vk-kiem_linh"); free_(); await hears("the bell", ["cai-chuong"], func(): h.bell(), 1.2)
	free_(); await hears("a dash", ["cai-luot"], func(): h.leap(), 0.6); free_(); h.vigor = 0.0; await hears("no strength left", ["cai-het"], func(): h.leap(), 0.0)
	free_(); h.hp = 20.0; await hears("a draught", ["cai-uong"], func(): h.drink(), 0.9); free_(); await hears("he is hurt", ["cai-dau"], func(): h.suffer(5.0, Vector3.ZERO), 0.1)
	free_(); await hears("he falls", ["cai-guc"], func(): h.suffer(9999.0, Vector3.ZERO), 0.1); await hears("he wakes in the camp", ["cai-day"], func(): await wait(3.4), 0.2); free_(); h.busy = false

func _finds() -> void:
	var p := h.global_position; await hears("gold", ["vang"], func(): s._have("vp-dong_vang"), 0.0); await hears("a herb", ["nhat"], func(): s._have("vp-thao_duoc"), 0.0); var red: String = Items.of_rank(3)[0]; await hears("something rare", ["bao"], func(): s._have(red), 0.0)
	await hears("a chest", ["ruong"], func(): var b := Loot.chest("vp-ruong_go", p, 0.0, []); s.add_child(b); s._open(b)); await hears("a hidden chest", ["ruong", "bi-mat"], func(): var b := Loot.chest("vp-ruong_vang", p, 0.0, []); b.secret = true; b.key = "x"; s.add_child(b); s._open(b))
	await hears("a barrel", ["vo"], func(): var b := Loot.chest("vp-thung", p, 0.0, []); s.add_child(b); s._open(b)); free_(); h.bag.goods.erase("vp-chia_khoa")
	await hears("a locked chest", ["khoa"], func(): var b := Loot.chest("vp-ruong_sat", p, 0.0, []); s.add_child(b); s.near = b; s.act()); await hears("a level", ["cap"], func(): s._xp(500), 0.0)
	h.busy = false; await hears("the bag opens", ["tui"], func(): s.bag_(), 0.1); for k in ["vp-manh_chuong", "vp-quang_sao", "vp-dong_vang"]: h.bag.goods[k] = 999
	await hears("a thing is chosen, put on, forged", ["nut", "mac", "ren"], func(): s.pack.choose(0); s.pack._wear(0); _strike(), 0.0); await hears("the bag closes", ["tui-dong"], func(): s.pack.close(), 0.0)
	if w.folk: var f: Folk = w.folk[0]; h.place(f.global_position + Vector3(0, 0, 1.3)); await wait(0.2); await hears("somebody talks", ["noi"], func(): w.talk(), 0.0); w.talk(); h.place(p); await wait(0.3); h.busy = false
	await hears("a shard of memory", ["ky-uc", "nhac-ky-uc"], func(): var m := Memory.new(); s.add_child(m); m.tell(1), 2.0); await hears("thunder", ["sam"], func(): Sound.later("sam", 0.3), 0.6)

func _creatures() -> void:
	for k: String in Sound.HIDE:
		await hears("creature " + k, ["keu-" + k, "dau-" + k, "chet-" + k, "trung-" + Sound.HIDE[k]], func():
			var b: Beast = w.herd.add(k, 0, Vector2(7.4, 0.9)); b.sees = 1.0; b.wait = 999.0; await wait(0.05); b.alarm(); b.suffer(1.0, h.global_position); h.landed(b, 1.0); b.suffer(9999.0, h.global_position), 0.1)
	await hears("a hard blow", ["trung-nang"], func(): var b: Beast = w.herd.add("soi", 0, Vector2(7.4, 0.9)); h.landed(b, 99.0), 0.0); w.herd.clear_all(); await wait(0.2)
	var b2: Beast = w.herd.add("soi", 0, Vector2(7.4, 0.9)); b2.wait = 999.0; h.place(Vector3(7.4, 0, 2.6), PI); free_(); await hears("a real blow", ["vung-" + h.kind, "trung-thit"], func(): h.hit(), 0.8)
	b2.life = 9999.0; b2.top = 9999.0; Spells.peace = false; h.safe = 99.0; await hears("a fight begins", ["nhac-danh-*"], func(): b2.mood = "hunt", 1.0); Spells.peace = true; w.herd.clear_all(); await wait(6.5); say(Sound.quiet_song(Sound.me.tune), "after the fight the song of the land comes back: " + Sound.me.tune); h.safe = 0.0

func _pack() -> void:      # the plain creatures walk: each kind has its step, but of a crowd only a few are listened to
	var fr := Actor.frugal; Actor.frugal = false; h.place(Vector3(7.4, 0, 5.0)); h.safe = 999.0
	for k: String in Sound.HIDE:
		var b := Beast.make(k, 0, Vector2(7.4, 0.9)); s.add_child(b); b.set_physics_process(false); b.set_process(false); b.sees = 0.0; b.global_position = Vector3(7.4, Land.floor_at(7.4, 0.9), 0.9); b.body.look_in = 0.0; await wait(0.3); var got := func() -> int: return Stir.heard.get(k + " buoc", 0)
		var l := []; var wrong := false
		for g in ["walk", "run"]:
			b.body.pace = b.body.speed_of(g); await wait(1.0); var n: int = got.call(); await wait(3.0); var m: int = got.call() - n; l.append("%s %.1f/s" % [g, m / 3.0]); wrong = wrong or (m > 0 if k in Stir.GLIDES else m < 2 or m > 24)
		b.body.pace = 0.0; await wait(1.0); var n0: int = got.call(); await wait(2.0); wrong = wrong or got.call() > n0
		say(not wrong, "steps of %s: %s, stands: %d" % [k, ", ".join(l), got.call() - n0]); b.plain = true; w.herd.all.append(b); await hears("its blow", ["vung-" + Sound.CLAWS.get(k, "tay")], func(): w.herd._strikes("", b), 0.0); w.herd.all.erase(b); b.queue_free(); await wait(0.1)
	var crowd := []; for i in 9: var b := Beast.make("soi", 0, Vector2(6.0 + i * 0.4, 1.0)); s.add_child(b); b.set_physics_process(false); b.global_position = Vector3(6.0 + i * 0.4, 0, 1.0); b.body.pace = 1.2; crowd.append(b)
	var most := 0; for i in 60: await w.get_tree().process_frame; most = maxi(most, Stir.near_.size())
	for b in crowd: b.queue_free()
	await wait(0.2); say(most == Stir.FEW and Stir.near_.is_empty(), "of nine wolves %d are listened to, afterwards %d" % [most, Stir.near_.size()]); Actor.frugal = fr
	for q in Stir.heard: all[q.get_slice(" ", 1) + "-" + q.get_slice(" ", 0)] = 1

func _kings() -> void:
	var at_ := Vector2(7.4, 0.9)
	for c in range(1, 11):
		var f := Foe.make(c, at_, h, w.herd); s.add_child(f); s.foes = [f] as Array[Foe]; h.place(Vector3(at_.x, 0, at_.y + 5.0)); h.safe = 999.0; await wait(0.1); var v := Sound.voice(f); var t := "nhac-trum-" + v
		await hears("king %s wakes" % v, ["gam-" + v, t, "trung-" + Sound.THRONES[f.throne - 1]], func(): Spells.peace = false; f.suffer(1.0, h.global_position); h.landed(f, 1.0); f.cool = 99.0, 0.6)
		await hears("his second life", ["doi-" + v, t + "-2"], func(): f.suffer(9999.0, h.global_position); f.cool = 99.0, 0.6)
		await hears("he falls", ["chet-" + v, "nhac-thang"], func(): f.turning = 0.0; f.act = f.lives(); f.hp = 1.0; f.suffer(9999.0, h.global_position), 0.6)
		Spells.peace = true; s.foes.clear(); f.queue_free(); for q in w.get_tree().get_nodes_in_group("evil"): q.queue_free()
		Sound.me.won = 0.0; await wait(0.1)
	for c in range(1, 11): var r := Rival.of(c, at_, h, w.herd); s.add_child(r); await hears("rival %d" % c, ["gam-" + Sound.voice(r), "dau-" + Sound.voice(r)], func(): Spells.peace = false; r.suffer(1.0, h.global_position); r.ached = 0.0; r.suffer(1.0, h.global_position); Spells.peace = true, 0.0); r.queue_free(); await wait(0.05)

## Every large body walks, runs and does all its moves by itself: do its feet, its limbs and what it wears make themselves heard, and is a limb heard near the moment the blow lands?
func _bodies(from: int, to: int) -> void:
	var l := []; for i in range(1, 12): l.append("trum_%02d" % i if i < 11 else "trum_gac"); if i < 11: l.append("phu_%02d" % i)
	for k in Beast.TA: l.append("ta_" + k)
	Spells.peace = true
	for i in range(from, mini(to, l.size())):
		var id: String = l[i]; var f: Node3D
		if id.begins_with("ta_"): f = Beast.make(id.substr(3), 0, Vector2(7.4, 0.9), true); f.sees = 0.0
		elif id.begins_with("phu"): f = Rival.of(int(id.right(2)), Vector2(7.4, 0.9), h, w.herd)
		else: f = Foe.make(Foe.BY_LAND.find(11 if id == "trum_gac" else int(id.right(2))) + 1, Vector2(7.4, 0.9), h, w.herd)
		s.add_child(f); f.set_physics_process(false); f.set_process(false); if f is Beast: f.global_position = Vector3(7.4, Land.floor_at(7.4, 0.9), 0.9)
		h.place(Vector3(7.4, 0, 5.0)); await wait(0.3); var st: Stir = f.get_node("Stir"); var v := Sound.voice(f); var b: Actor = f.body; Actor.frugal = false; b.look_in = 0.0; var out := []; var few := []; var got := func(q: String) -> int: return Stir.heard.get(v + " " + q, 0)
		for g in ["walk", "run"]:
			b.pace = b.speed_of(g); await wait(0.6); var n: int = got.call("buoc"); await wait(3.0); var m: int = got.call("buoc") - n; out.append("%s %.1f/s of %.2f s" % [g, m / 3.0, b.length_of(g) if b.player.has_animation(g) else 0.0]); if m < 2 or m > 36: few.append(g)
		if st.feet.is_empty() != (v in Stir.GLIDES): few.append("no feet found")
		b.pace = 0.0; await wait(0.5); var n0: int = got.call("buoc"); await wait(2.0); if got.call("buoc") - n0 > 1 and not v in Stir.FLAPS: few.append("stands and is heard to step %d times" % (got.call("buoc") - n0))
		for a in b.player.get_animation_list():
			if a in ["idle", "walk", "run", "die", "hit", "sneak", "RESET", "stun"] or a.begins_with("die_") or not b.player.get_animation(a).has_marker("strike") and not a in ["howl", "phase"]: continue
			if a.contains("_") : continue
			var c0: int = got.call("vung"); var d0: int = got.call("dong"); var at_ := []; var t0: float = st.clock; b.play(a); var many := c0; var much := b.length_of(a) + 0.1; var top_ := 0.0
			while st.clock - t0 < much: await w.get_tree().process_frame; top_ = maxf(top_, st.over); if got.call("vung") > many: many = got.call("vung"); at_.append(snappedf(st.clock - t0, 0.01))
			var hit := b.mark_of(a); var near_ := INF; for q in at_: near_ = minf(near_, absf(q - hit))
			out.append("%s@%.2f top %.1f %s" % [a, hit, top_, at_]); if a != "howl" and a != "phase" and near_ > 0.45: few.append(a)
			if got.call("dong") == d0: few.append(a + " without what he wears")
			b.stop(); await wait(0.25)
		say(few.is_empty(), "%s: %s%s" % [id, "; ".join(out), "" if few.is_empty() else "  WRONG " + ", ".join(few)]); f.queue_free(); await wait(0.05)
	for q in Stir.heard: all[q.get_slice(" ", 1) + "-" + q.get_slice(" ", 0)] = 1

func _spells() -> void:      # nothing is waited for: a spell knows from the start what will be heard
	var a := Vector3(0, 0, 0); var b := Vector3(3, 0, 0); var l := []; var mute := []; var most := 0
	for k in Spells.MOB: l.append(Spells.mob(k, a, b))
	for t in Spells.THRONES: for k in t: l.append(Spells.king(k, a, b))
	for c in range(1, 11): l.append(Spells.counter(c, a, b)); for k in 3: l.append(Feats.make(c, k, a, b, 1.0))
	for k in Decree.CALLED: if not King.MOVE.has(k): for q in Decree.all_of(k, a, b, [1.0, 1.8, 2.6, 3.4]): l.append(q[1])      # throne and eclipse are among the spells above
	var own_ := {}
	for x: Spells in l:      # each great one and each of a side boss or an elite has a sound of its own
		var n := String(x.name); var mob := x in l.slice(0, Spells.MOB.size()); n = ("dap_01" if n == "combo" else "t_" + n if mob else n); if n == "": continue
		x.sign(n); own_[n] = own_.get(n, 0) + int(x.cues.any(func(q): return q.name == "chieu-" + n))
	var bare := own_.keys().filter(func(n): return own_[n] == 0 or not on_list("chieu-" + n)); say(bare.is_empty(), "%d skills have a sound of their own" % own_.size() if bare.is_empty() else "skills without a sound of their own: %s" % [bare])
	for x: Spells in l:
		if x.cues.is_empty(): mute.append(x.name)
		most = maxi(most, x.cues.size()); for q in x.cues: all[q.name] = 1; if q.name.begins_with("gom-") and q.from > 1.05: say(false, "%s gathers without a sound" % x.name)
	for x in l: x.free()
	say(mute.is_empty(), "%d spells, all are heard; the richest has %d sounds" % [l.size(), most] if mute.is_empty() else "spells without a sound: %s" % [mute])

func _land() -> void:
	var was: Dictionary = w.plan.duplicate(); var b: Dictionary = w.B; var o := {}; var sad := []; var most := 0
	for n in range(1, 13):
		w.plan.land = n; w.plan.biome = n; w.B = Biome.of(w.plan)
		for sky in [[12.0, "quang"], [1.0, "quang"], [12.0, "mua"], [12.0, "dong"], [12.0, "gio"], [1.0, "bao_tuyet"]]: w.heaven.set_now(sky[0], sky[1]); var q := Sound.me._airs(); most = maxi(most, q.size()); for k in q: o[k] = 1
		if Sound.me._airs().is_empty(): sad.append(n)
		for day in [true, false]:
			var l := Songs.here(w.plan, day); if l.size() < 2: say(false, "too few pieces for land %d" % n)
			for s_ in l: all[s_] = 1; if not on_list(s_): say(false, "nobody makes " + s_)
	for k in o: all[k] = 1
	w.B = Biome.of({"land": 8}); var white := Sound.steps(w, h.global_position); w.B = b; var hall: Variant = w.castle; w.castle = {"x": 1}; var stone := Sound.steps(w, h.global_position); w.castle = hall; all[white] = 1; all[stone] = 1; say(white == "chan-tuyet" and stone == "chan-da", "in the snow and in a hall: %s, %s" % [white, stone])
	w.plan = was; w.B = b; say(sad.is_empty() and o.size() > 15, "the twelve lands have %d sounds of their own, at most %d at once" % [o.size(), most])
	w.heaven.set_now(12.0, "dong"); await wait(1.0); say(Sound.me.airs.size() <= Sound.LOOPS and Sound.me.loops.any(func(v): return v.name == "canh-mua-to" and v.p.playing), "in a storm: %s" % [Sound.me.airs.keys()]); w.heaven.set_now(12.0, "quang"); await wait(4.0)
	say(not Sound.me.loops.any(func(v): return v.name == "canh-mua-to"), "the rain has faded"); await hears("nothing at all for a while", [], func(): Sound.hush(1.0), 0.8); say(Sound.at("nhat", h.global_position) == 0 and Sound.me.quiet < 0.1, "hushed"); await wait(1.0); say(Sound.me.quiet > 0.9, "and back")

func _limits() -> void:
	Sound.note = false; _still(); var p := h.global_position; var l := names.keys(); var got := 0; for n in l: got += int(Sound.at(n, p) > 0)
	var busy: int = Sound.me.voices.filter(func(v): return v.p.playing).size(); say(busy <= Sound.SPACE and busy > 12 and Sound.me.voices.size() == Sound.SPACE and Sound.me.ears.size() == Sound.FLAT, "%d asked for at once, %d voices busy of %d" % [l.size(), busy, Sound.SPACE])
	say(Sound.me.voices.all(func(v): return v.much >= 2), "what matters most is what is left"); _still(); await wait(0.1); var one := Sound.at("nhat", p); var two := Sound.at("nhat", p); await wait(0.1); var three := Sound.at("nhat", p); say(one > 0 and two == 0 and three > 0, "the same sound twice in one moment is heard once")
	say(Sound.at("nhat", p + Vector3(60, 0, 0)) == 0, "too far away is not heard"); _still(); var g := Sound.at("gom-lua", p); Sound.stop(g); say(g > 0 and not Sound.me.voices.any(func(v): return v.n == g), "a spell that is broken off falls silent")

func _still() -> void: for v in Sound.me.voices: v.p.stop(); v.n = 0      # the loudspeaker goes by real time, the test runs faster: it would still be playing

func _menu() -> void:
	Sound.note = true
	var was: Dictionary = Sound.level.duplicate(); Sound.put_level("Nhac", 0.0, false); Sound.put_level("Tieng", 0.5, false); var i := AudioServer.get_bus_index("Nhac"); var j := AudioServer.get_bus_index("Tieng"); say(AudioServer.is_bus_mute(i) and absf(AudioServer.get_bus_volume_db(j) + 6.02) < 0.1, "the three levels reach the loudspeaker"); var f := "user://am-thanh-thu.cfg"; Sound.save_levels(f)
	Sound.level = {"Nhac": 1.0, "Tieng": 1.0, "Canh": 1.0}; Sound.read_ = false; Sound.load_levels(f); say(Sound.level.Nhac == 0.0 and Sound.level.Tieng == 0.5 and Sound.level.Canh == was.Canh, "and are remembered: %s" % Sound.level); DirAccess.remove_absolute(ProjectSettings.globalize_path(f)); Sound.level = was; for b in was: Sound._set_level(b)
	was = Sound.level.duplicate(); var o: Settings = s.settings; h.busy = false; var key := InputEventKey.new(); key.keycode = KEY_F10; key.physical_keycode = KEY_F10; key.pressed = true; Input.parse_input_event(key); await w.get_tree().create_timer(0.2, true).timeout; say(o.visible and w.get_tree().paused and h.busy, "F10 opens the settings and the world waits"); var one := []; for n in Settings.TABS: o.tabs.get_node(n).pressed.emit(); await w.get_tree().process_frame; one.append(o.on == n and o.leaves.values().filter(func(v): return v.visible) == [o.leaves[n]])
	say(not false in one and one.size() == 5, "each of %s shows its own leaf" % [Settings.TABS]); o.turn("Audio")
	say(o.bars.keys() == ["Nhac", "Canh", "Tieng"], "Audio: three bars %s" % [Settings.AUDIO.map(func(q): return q[1])]); for b in o.bars: o.bars[b].value = 0.5
	var db := func(b: String) -> float: return AudioServer.get_bus_volume_db(AudioServer.get_bus_index(b))
	say(["Nhac", "Canh", "Tieng", "Loi"].all(func(b): return absf(db.call(b) + 6.02) < 0.1), "each bar reaches the loudspeaker, speech goes with the effects"); var step: Button = o.bars.Canh.get_parent().get_child(1); step.pressed.emit(); say(absf(Sound.level.Canh - 0.45) < 0.001 and o.tells.Canh.text == "45%", "one step less: " + o.tells.Canh.text); o.bars.Nhac.value = 0.0; say(AudioServer.is_bus_mute(AudioServer.get_bus_index("Nhac")), "at nought it is silent")
	Input.parse_input_event(key.duplicate()); await w.get_tree().create_timer(0.2, true).timeout; say(not o.visible and not w.get_tree().paused and not h.busy, "F10 closes them again"); Sound.level = was; for b in was: Sound._set_level(b)
	Sound.save_levels()
	await hears("the menu", ["nhac-menu"], func(): Sound.menu(), 0.4)

func _strike() -> void:
	s.trade.ui.bag = h.bag; s.trade.ui.pick = 0; h.bag.things[0].forge = 0; for g in Craft.fee(0, "vp-qu_01"): h.bag.goods[g] = 99
	s.trade.ui.strike_()

func _speech() -> void:      # what is said: the file is found by the line, creatures do not talk without end
	Sound.note = true; var p := h.global_position; var q: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://maps/quai-noi.json"))
	say(Voice.file("quai-ky_si", q.ky_si.thay[0][0]) == "loi/quai-ky_si/572bb03e1ea5", "the same name as giong.py gives it")
	Voice.free_at = 0.0; Voice.heard.clear(); for i in 60: Voice.fiend("ky_si", "thay", p)
	say(Voice.heard.size() == 1, "of sixty that see him at once one speaks: %d" % Voice.heard.size()); say(Voice.fiend("ky_si", "chet", p, true) != "", "a boss is not kept waiting"); say(Voice.fiend("soi", "thay", p, true) == "", "a wolf says nothing")
	var o := true; for k in q: for t in ["thay", "danh", "chet"]: o = o and q[k].has(t) and q[k][t].all(func(x): return x.size() == 2 and x[0] != "" and x[1] != "")
	say(o and q.size() == 12, "%d creatures have words, each with its English" % q.size()); say(Voice.say("bram", "Không có tiếng này") == 0.0, "a line without a voice keeps nobody waiting")

func _ballads() -> void:      # one quiet piece, two minutes of the land alone, the next one; the night has others
	var m: Sound = Sound.me; w.heaven.hour = 12.0; Sound.me.song = ""; m.rest = m.clock; m.turn = 0; await wait(1.0); var day := Songs.here(w.plan, true); var night := Songs.here(w.plan, false)
	say(day.size() == 2 and night.size() == 2 and not day.any(func(n): return n in night), "this land has its own by day %s and by night %s" % [day, night]); say(m.tune == day[0], "at noon: " + m.tune)
	for v in m.decks: if v.name == m.song: v.p.stop()      # the test runs faster than its loudspeaker, so the end is brought about
	await wait(0.6); say(m.tune == "" and absf(m.rest - m.clock - Songs.GAP) < 3.0, "it ends, then %.0f s without music" % (m.rest - m.clock)); m.rest = m.clock + 1.0; await wait(1.6); say(m.tune == day[1], "then the next: " + m.tune)
	w.heaven.hour = 23.5; await wait(6.0); say(m.tune == night[0], "at night: " + m.tune); w.heaven.hour = 12.0; await wait(6.0); say(m.tune in day, "in the morning: " + m.tune)
	say(Songs.LIST.size() == 20 and range(1, 21).all(func(i): return names.has("nhac-co-%02d" % i)), "twenty pieces, each on the list")
	var plan := {"city": true, "land": 4}; say(Songs.here(plan, true) != Songs.here(plan, false) and Songs.here(plan, true) != Songs.here({"land": 4}, true), "a city has other music than the land round it, and by night another")
