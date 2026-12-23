class_name Trial
extends RefCounted
## Plays the adventure by itself and looks whether it holds: godot --headless --fixed-fps 30 -- quest [finds | blows | foes | king]
## Every kind of weapon must hurt, every monster must fall and leave something, chests open, finds are worn, forged, saved and read again.

var w: Node3D; var bad := 0; var s: Adventure; var h: Hero

func say(good: bool, text: String) -> void: print(("ok   " if good else "FAIL ") + text); bad += int(not good)
func wait(t: float) -> void:
	for i in ceili(t * 30.0): await w.get_tree().process_frame
func press(a: String) -> void: Input.action_press(a); await wait(0.07); Input.action_release(a)
func own(id: String) -> void: h.bag.add(id, false); h.bag.wear(h.bag.things.size() - 1)
func facing(f: Node3D, off: float) -> void:      # he stands before it and looks at it
	for k in 16:
		var a := k * TAU / 16; var p := f.global_position + Vector3(sin(a), 0, cos(a)) * off
		if s.fits(Vector2(p.x, p.z)): h.place(p, atan2(-sin(a), -cos(a))); return

func run(world: Node3D, part := "") -> void:
	w = world; s = w.story; h = w.hero; h.bag = Bag.fresh(); h.bag.silent = true; s.bag = h.bag; h.carry(h.bag); s.bag.changed.connect(func(): s.unsaved = 1.0); s.bag.done = {}; seed(3); s.rng.seed = 3; await wait(0.3); Foe.peace = true
	say(h.kind == "thuong" and h.body.hung.has("vk"), "he begins with the old spear in his hand")
	var f: Foe = s.foes[1]
	if part in ["", "finds"]: await _finds()
	if part in ["", "blows"]: await _blows(f)
	if part in ["", "foes"]: await _foes()
	if part in ["", "king"]: await _king()
	print("RESULT ", part, " ", "OK" if bad == 0 else "%d FAULTS" % bad); w.get_tree().quit(int(bad > 0))

func _finds() -> void:
	# --- the first chest
	var box: Loot = s.boxes[0]; var n := h.bag.things.size(); var a := box.rotation.y; h.place(box.to + Vector3(sin(a), 0, cos(a)) * 1.0, a + PI); await wait(0.2); say(s.near == box, "the chest is within reach: " + s.label()); await press("talk"); await wait(1.2); say(box.opened and box.lid.rotation.x < -1.0, "its lid opens"); var lying := w.get_tree().get_nodes_in_group("loot").filter(func(l): return l.key == "" and not l.taken); say(lying.size() >= 3, "%d things jump out" % lying.size())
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
	own("vk-kiem_linh"); var i: int = h.bag.worn.vk; for g in ["vp-manh_chuong", "vp-quang_sao", "vp-dong_vang"]: h.bag.goods[g] = 200
	var p0 := h.power(); for k in 3: h.bag.forge(i)
	say(h.bag.things[i].forge == 3 and h.power() > p0 and not h.bag.can_forge(i), "forged three times: %.1f becomes %.1f" % [p0, h.power()])
	# --- saved and read again
	h.bag.silent = false; h.bag.save("user://thu.json"); var b := Bag.load_("user://thu.json"); say(b.things.size() == h.bag.things.size() and b.weapon() == h.bag.weapon() and h.bag.goods.keys().all(func(q): return b.count(q) == h.bag.count(q)) and b.worn.size() == h.bag.worn.size(), "%d things saved and read again" % b.things.size()); h.bag.silent = true
	var file := FileAccess.open("user://thu.json", FileAccess.WRITE); file.store_string("{\"things\":[{\"id\":\"vk-khong_co\"},5],\"worn\":{\"vk\":9},\"level\":\"x\"}"); file.close(); b = Bag.load_("user://thu.json"); say(b.weapon() == "vk-thuong_cu", "a spoilt file gives a new bag"); DirAccess.remove_absolute(ProjectSettings.globalize_path("user://thu.json"))
	# --- the bag opens and closes, and everything in it can be put on and taken off
	s.pack.open(); await wait(0.1); say(w.get_tree().paused and s.pack.visible, "the bag opens and the world waits"); for t in h.bag.things.size(): s.pack.choose(t); s.pack._wear(t); await w.get_tree().process_frame
	for p in Items.PLACES: h.bag.off(p)
	say(h.body.hung.is_empty() and h.body.worn.is_empty() and h.kind == "tay", "he can take off everything"); s.pack.close(); await wait(0.1); say(not w.get_tree().paused, "the bag closes")
	# --- he falls and wakes in the camp
	h.safe = 0; h.suffer(9999, Vector3.ZERO); say(h.down, "he can fall"); await wait(4.0); say(not h.down and h.hp > 100 and Vector2(h.global_position.x - w.plan.start[0], h.global_position.z - w.plan.start[1]).length() < 0.6, "and wakes in the camp")

func _blows(f: Foe) -> void:
	# --- every weapon hurts
	for id in Items.ALL:
		if Items.place(id) != "vk": continue
		own(id); f.hp = f.top; f.dead = false; facing(f, 1.5 if Gear.kind_of(id) in ["cung", "gay"] else 1.15); h.facing = atan2(f.global_position.x - h.global_position.x, f.global_position.z - h.global_position.z); await wait(0.15); f.global_position = Vector3(f.home.x, Land.floor_at(f.home.x, f.home.y), f.home.y); f.push = Vector2.ZERO
		var hp := f.hp; h.hit(); var k := 0
		while f.hp >= hp and k < 60: await w.get_tree().process_frame; k += 1
		if f.hp >= hp: say(false, "%s does not hurt: %s, %.2f m, dead %s, prey %s" % [id, h.move, h.global_position.distance_to(f.global_position), f.dead, f.is_in_group("prey")])
		for j in 60: if h.strike >= 0: await w.get_tree().process_frame
		if h.body.hung["vk"].get_child(0).body.meta.get("kind", "") != Gear.kind_of(id): say(false, id + " is not in his hand")
	say(true, "50 weapons tried on a monster")
	# --- three blows, one after another, for every kind
	for id in ["vk-thuong_cu", "vk-kiem_linh", "vk-dai_kiem", "vk-dao_san", "vk-cung_san", "vk-gay_den"]:
		own(id); f.hp = 9999.0; f.top = 9999.0; facing(f, 1.3); await wait(0.9); var got := []; var c := func(m): got.append(m)
		h.body.struck.connect(c)
		for k in 90: h.hit(); await w.get_tree().process_frame; if got.size() >= Gear.BLOWS[h.kind].size() + 1: break
		h.body.struck.disconnect(c); await wait(1.0); var want: Array = Gear.BLOWS[h.kind]; say(want.all(func(m): return m in got), "%s: %s" % [Items.KINDS[h.kind], ", ".join(got)])
	f.top = 54.0; f.hp = 54.0
	# --- the bell throws back and stuns; with every resonance
	for c in 11:
		h.bag.worn.erase("phu"); if c > 0: own("vk-" + String(Items.RES[c - 1][1])); own("tb-" + String(Items.RES[c - 1][0]))
		h.wait.bell = 0; f.hp = 54.0; f.stun = -1; facing(f, 2.0); await wait(0.1); await press("bell"); var stun := -1.0; for k in 50: await w.get_tree().process_frame; stun = maxf(stun, f.stun)
		if h.link != c or f.hp >= 54.0 or stun < 0.2: say(false, "bell with resonance %d: link %d, monster %.0f, stun %.2f" % [c, h.link, f.hp, stun])
	say(true, "the bell and ten resonances"); f.global_position = Vector3(f.home.x, f.global_position.y, f.home.y)

func _foes() -> void:
	# --- the monsters attack; each must land a blow on one who stands still
	Foe.peace = false; own("vk-giao_dan"); h.bag.changed.emit()
	for q in s.foes:
		if q.king: continue
		for o in s.foes: o.set_physics_process(o == q); o.awake = false
		h.hp = 120.0; h.top = 120.0; h.down = false; facing(q, 2.2); q.cool = 0.2; var least := 120.0
		for k in 420: await w.get_tree().process_frame; h.safe = 0.0; least = minf(least, h.hp); h.hp = maxf(h.hp, 60.0) if k % 60 == 0 else h.hp; if least < 119.0 and k > 60: break
		say(least < 119.0, "%s strikes: he has %.0f of 120" % [Cast.beast_name(q.kind, q.clan), least]); if h.down: h.rise(h.global_position)

func _king() -> void:
	# --- they fall and leave something
	var sum := 0
	for q in s.foes:
		for o in s.foes: o.set_physics_process(o == q)
		if q.king: continue
		var before := w.get_tree().get_nodes_in_group("loot").size(); var xp: int = h.bag.xp + h.bag.level * 1000; q.suffer(999, h.global_position); await wait(0.1); sum += w.get_tree().get_nodes_in_group("loot").size() - before
		if not q.dead or w.get_tree().get_nodes_in_group("loot").size() <= before or h.bag.xp + h.bag.level * 1000 <= xp: say(false, q.kind + " leaves nothing")
	say(sum >= 11, "%d finds from eleven monsters, level %d" % [sum, h.bag.level])
	# --- the king
	var k0: Foe = s.foes.filter(func(q): return q.king)[0]; k0.set_physics_process(true); h.hp = h.top; facing(k0, 3.0); k0.awake = true; var great := 0; var last: Node = null; Foe.peace = false
	for k in 900:
		await w.get_tree().process_frame; h.hp = h.top; h.down = false
		if is_instance_valid(k0.spell) and k0.spell != last: last = k0.spell; great += int(k0.spell.great)
		if k % 200 == 100: k0.suffer(k0.top * 0.2, h.global_position)
	say(great >= 1 and k0.rage >= 1, "the king used %d great spells and answered %d times" % [great, k0.rage]); k0.suffer(9999, h.global_position); await wait(1.0); var relics := w.get_tree().get_nodes_in_group("loot").filter(func(l): return l.gear() and Items.rank(l.id) == 4); say(k0.dead and relics.size() >= 1, "he falls and leaves a relic: " + ", ".join(relics.map(func(l): return Items.name_of(l.id))))
