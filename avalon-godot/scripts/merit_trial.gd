class_name MeritTrial
extends RefCounted
## The points of Cai: godot --headless --fixed-fps 30 --path . res://main.tscn -- quest diem res://maps/c01-m03.json
var T: Trial

func key(w: Node3D, k: int) -> void:
	await w.get_tree().process_frame; var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = true; Input.parse_input_event(e); for n in 4: await w.get_tree().process_frame
	var u := e.duplicate(); u.pressed = false; Input.parse_input_event(u); await w.get_tree().process_frame

func run(t: Trial) -> void:
	T = t; var w := t.w; var s: Adventure = t.s; var h: Hero = t.h; var M := s.merit; var b := s.bag; var kept := [b.level, b.xp, b.merit]; Spells.peace = true; w.herd.clear_all(); h.busy = false; h.ills.clear()
	b.level = 1; b.xp = 0; b.merit = Merit.none(); b.changed.emit(); T.say(Merit.left(b) == 0 and M.spend(0) != "", "nothing to spend at level 1: " + M.spend(0)); var bare := b.stats()
	s._xp(b.need()); T.say(b.level == 2 and Merit.left(b) == 2, "a level more, two points"); T.say(M.spend(0) == "" and M.spend(0) == "" and Merit.left(b) == 0 and M.spend(1) != "" and b.merit == [2, 0, 0, 0, 0], "they are spent and no more")
	b.level = 10; b.merit = Merit.none(); b.changed.emit(); T.say(Merit.left(b) == 18, "eighteen at level 10"); h.ills.clear()
	# --- each does what it says
	var was := {"power": h.power(), "top": h.top, "dash": h.whole.dash, "full": 0.0}; await T.wait(0.2); was.full = h.full; h.driven = false
	var before := b.stats(); for i in 5: M.spend(i, 3)
	await T.wait(0.2); var after := b.stats(); T.say(h.power() > was.power * 1.03 and h.top > was.top + 15 and h.whole.dash < was.dash and h.full > was.full + 5, "blow %.1f from %.1f, blood %.0f from %.0f, dash %.2f from %.2f, breath %.0f from %.0f" % [h.power(), was.power, h.top, was.top, h.whole.dash, was.dash, h.full, was.full])
	T.say(["cong", "mau", "thu", "chi", "nhanh", "luot", "chuong", "nang"].all(func(k): return after[k] > before[k]), "all eight grow")
	h.safe = 0.0; h.hp = h.top; var g := {"n": 20.0}; b.merit = Merit.none(); b.changed.emit(); h.hp = h.top; h.safe = 0.0; h.suffer(g.n, h.global_position + Vector3(1, 0, 0)); var bare_ := h.top - h.hp; b.merit = [0, 0, 10, 0, 0]; b.changed.emit(); h.hp = h.top; h.safe = 0.0; h.suffer(g.n, h.global_position + Vector3(1, 0, 0)); T.say(h.top - h.hp < bare_ - 0.5, "a blow of 20 takes %.1f instead of %.1f" % [h.top - h.hp, bare_]); h.hp = h.top; h.ills.clear()
	# --- none higher than his level, less for each
	b.merit = Merit.none(); M.spend(0, 50); T.say(b.merit[0] == 10 and Merit.left(b) == 8 and M.spend(0) != "", "none stands higher than he: %d" % b.merit[0]); var a1: float = Merit.gives([5, 0, 0, 0, 0]).cong; var a2: float = Merit.gives([10, 0, 0, 0, 0]).cong; T.say(a2 > a1 and a2 < a1 * 2, "the first five give %.0f, the next five %.0f" % [a1, a2 - a1])
	# --- kept, and nonsense put right
	var file := "user://thu-diem.json"; b.merit = [4, 3, 2, 1, 5]; var quiet := b.silent; b.silent = false; b.save(file); b.silent = quiet; var l := Bag.load_(file); T.say(l.merit == [4, 3, 2, 1, 5] and l.level == 10, "kept and read again"); DirAccess.remove_absolute(ProjectSettings.globalize_path(file))
	T.say(Merit.clean(null, 9) == Merit.none() and Merit.clean([9, 9, 9, 0, 0], 9) == Merit.none() and Merit.clean(["x", -4, 3.0, 99, 0], 9) == [0, 0, 3, 9, 0] and Merit.clean([1, 2], 9) == Merit.none(), "nonsense in the bag is put right")
	# --- the window and its key
	h.busy = false; await key(w, KEY_TAB); T.say(M.visible and w.get_tree().paused and h.busy, "Tab opens it, the game stands still"); M.foresee(0, 1); T.say("→" in M.sums["Tấn công"][0].text and b.merit == [4, 3, 2, 1, 5], "it shows what would be: " + M.sums["Tấn công"][0].text); M.foresee(0, 0); T.say(not "→" in M.sums["Tấn công"][0].text, "and takes it back"); await key(w, KEY_TAB); T.say(not M.visible and not w.get_tree().paused and not h.busy, "Tab shuts it")
	await key(w, KEY_TAB); await key(w, KEY_ESCAPE); T.say(not M.visible and w.is_inside_tree(), "so does Esc, and he stays on the map"); s.pack.open(); await key(w, KEY_TAB); T.say(s.pack.visible and not M.visible, "not over the bag"); (s.pack.root.get_node("diem") as Button).pressed.emit(); T.say(M.visible and not s.pack.visible and w.get_tree().paused, "the button in the bag leads there"); M.close()
	# --- back again, only at a fire
	var at := h.global_position; var fires: Array = w.fires; h.place(Vector3(w.plan.start[0], 0, w.plan.start[1])); w.fires = []; T.say(M.unlearn() != "" and Merit.spent(b.merit) == 15, "not away from the fire"); w.fires = [[null, h.global_position]]; T.say(M.unlearn() == "" and Merit.left(b) == 18, "at the fire all come back"); w.fires = fires; h.place(at)
	b.dream = true; T.say(Merit.left(b) == 0, "none in the opening night"); b.dream = false
	b.level = 50; b.merit = [50, 48, 0, 0, 0]; b.changed.emit(); T.say(Merit.left(b) == 0 and b.stats().cong - bare.cong > 73, "level 50: %+.0f%% attack, %+.0f blood" % [b.stats().cong, b.stats().mau])
	b.level = kept[0]; b.xp = kept[1]; b.merit = kept[2]; b.changed.emit(); h.hp = h.top
