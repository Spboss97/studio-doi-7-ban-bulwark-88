extends SceneTree
## The safe yards: does every map with creatures have smith and merchant behind a wall, can one walk to them, and do creatures stay out?
##   MAN="c01-m03 c05-m03" [CHI=1] godot --headless --path . --fixed-fps 60 -s nan/thu_thanh.gd      CHI: only looks how they stand, no hunt
func _init() -> void: go()
func go() -> void:
	await process_frame
	var L: Script = load("res://scripts/land.gd"); var bad := 0
	for m in OS.get_environment("MAN").split(" ", false):
		L.set("file", "res://maps/%s.json" % m); var t := Time.get_ticks_msec(); change_scene_to_file("res://main.tscn"); for i in 5: await process_frame
		var w: Node = current_scene; t = Time.get_ticks_msec() - t; var say := []; var Y: Array = w.smithy.yards; var start := Vector2(w.plan.start[0], w.plan.start[1]); var far: PackedInt32Array = w.roads.spread(start, 0.34)
		if far[w.roads.cell(Vector2(w.plan.exit[0], w.plan.exit[1]))] == Way.FAR: say.append("đường ra bị bịt")
		for id in ["tho_ren", "lai_buon"]:
			var f: Array = w.folk.filter(func(q): return q.id == id); if f.is_empty(): say.append("thiếu " + id); continue
			var p := Vector2(f[0].position.x, f[0].position.z); if not w.smithy.holds(p): say.append(id + " đứng ngoài")
			if not range(24).any(func(i): var a: Vector2 = p + Vector2.from_angle(i * TAU / 12) * (0.9 if i < 12 else 1.4); return far[w.roads.cell(a)] != Way.FAR and w.smithy.holds(a) == w.smithy.holds(p)): say.append(id + " không tới được")
		for b in w.herd.all: if w.smithy.holds(b.at): say.append("quái sinh trong sân")
		var got_in := 0; var hurt := 0.0
		if not OS.has_environment("CHI") and Y and w.herd.all:      # Cai stands in the yard, eight creatures wait before the wall and are sent at him
			var y: Yard = Y[0]; w.hero.set_physics_process(false); var life: float = w.hero.hp; var n := 0
			w.hero.place(Vector3(y.c.x, 0, y.c.y), 0.0) if w.hero.has_method("place") else null; w.hero.global_position = Vector3(y.c.x, Land.floor_at(y.c.x, y.c.y), y.c.y)
			for b in w.herd.all.slice(0, 10):
				for k in 60: var q: Vector2 = y.c + Vector2.from_angle(n * 0.7 + k * 0.37) * (y.half.length() + 1.0 + k * 0.05); if w.herd.way.room(q) > b.wide + 0.2: b.at = q; b.home = q; break
				b.mood = "hunt"; n += 1
			for i in 720:
				await physics_frame
				if i % 90 == 0: for b in w.herd.all: b.mood = "hunt"
				for b in w.herd.all: if y.holds(b.at, 0.25): got_in += 1
			hurt = life - w.hero.hp
			if got_in: say.append("quái vào sân %d" % got_in)
			if hurt > 0: say.append("Cai mất %.0f máu trong sân" % hurt)
		bad += int(say.size() > 0); var gone := 0; var wall := 0; for y in Y: for q in y.line: gone += int(q[1] == 2); wall += int(q[1] == 0)
		print("SAN %s %s sân %d cổng %s tường %.1f m hở vì vật khác %.1f m, dựng %d ms %s" % ["ok " if say.is_empty() else "SAI", m, Y.size(), Y.map(func(y): return y.gates.size()), wall * 0.45, gone * 0.45, t, "; ".join(say)])
	print("SAN XONG, sai ", bad); quit()
