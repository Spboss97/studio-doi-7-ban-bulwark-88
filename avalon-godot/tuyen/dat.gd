extends SceneTree
## Bakes the small things that lie on every ground into one picture that repeats every 8 metres, so that the shader looks them up instead of reckoning them: shaders/dat.res
## red: 1 - how high a pebble stands here, green: the pebble's own number, blue: 1 on whole ground, 0 in the middle of a crack of dried mud.
## godot --headless --path . -s tuyen/dat.gd

const N := 1024; const M := 8.0; const CELLS := 30

func _init() -> void:
	var t := Time.get_ticks_msec(); var rng := RandomNumberGenerator.new(); rng.seed = 2412; var px := N / M
	var high := PackedFloat32Array(); high.resize(N * N); var own := PackedFloat32Array(); own.resize(N * N); own.fill(0.5); var lie := []; var grid := {}
	for turn in 5200:   # stones of all sizes, many small ones; none lies on another
		var big := pow(rng.randf(), 3.2) if turn > 150 else rng.randf_range(0.65, 1.0); var rad := lerpf(0.016, 0.085, big); var p := Vector2(rng.randf(), rng.randf()) * M; var ok := true
		for a in range(-1, 2): for b in range(-1, 2):
			for q: Vector3 in grid.get(Vector2i(posmod(int(p.x * 4) + a, 32), posmod(int(p.y * 4) + b, 32)), []):
				var d := Vector2(fposmod(p.x - q.x + M / 2, M) - M / 2, fposmod(p.y - q.y + M / 2, M) - M / 2)
				if d.length() < (rad + q.z) * 1.05: ok = false
		if not ok: continue
		var k := Vector2i(int(p.x * 4) % 32, int(p.y * 4) % 32); if not grid.has(k): grid[k] = []
		grid[k].append(Vector3(p.x, p.y, rad)); lie.append(rad); var dir := Vector2.from_angle(rng.randf() * TAU); var flat := rng.randf_range(0.62, 0.95); var id := rng.randf(); var bumps := [rng.randf() * TAU, rng.randf() * TAU, rng.randf_range(0.03, 0.11), rng.randf_range(0.02, 0.07)]
		var tilt := Vector2.from_angle(rng.randf() * TAU) * 0.35; var w := ceili(rad * px * 1.2) + 1; var c := Vector2i((p * px).round())
		for y in range(-w, w + 1):
			for x in range(-w, w + 1):
				var v := Vector2(x, y) / px / rad; v = Vector2(v.dot(dir), v.dot(dir.orthogonal()) / flat); var g := v.angle(); var e: float = v.length() * (1.0 + bumps[2] * sin(3.0 * g + bumps[0]) + bumps[3] * sin(5.0 * g + bumps[1]))
				if e >= 1.0: continue
				var h := minf(sqrt(1.0 - e * e), 0.80 + 0.2 * v.dot(tilt)) * lerpf(0.25, 1.0, rad / 0.085); var i := posmod(c.y + y, N) * N + posmod(c.x + x, N); high[i] = maxf(high[i], h); own[i] = id
	var site := PackedVector2Array(); for i in CELLS * CELLS: site.append(Vector2(rng.randf_range(0.1, 0.9), rng.randf_range(0.1, 0.9)))
	var out := PackedByteArray(); out.resize(N * N * 3)
	for y in N:
		for x in N:
			var u := float(x) / N; var v := float(y) / N; var q := Vector2(u, v) * CELLS   # the edges of the clods: how much nearer the nearest centre is than the next one
			q += Vector2(sin(TAU * (v * 11.0 + 0.6 * sin(TAU * u * 5.0))), sin(TAU * (u * 13.0 + 0.6 * sin(TAU * v * 7.0)))) * 0.10; var c := q.floor(); var a := 99.0; var b := 99.0
			for j in range(-1, 2):
				for i in range(-1, 2):
					var s := c + Vector2(i, j); var d := q.distance_squared_to(s + site[posmod(int(s.y), CELLS) * CELLS + posmod(int(s.x), CELLS)])
					if d < a: b = a; a = d
					elif d < b: b = d
			var k := y * N + x; out[k * 3] = 255 - roundi(high[k] * 255.0); out[k * 3 + 1] = roundi(own[k] * 255.0); out[k * 3 + 2] = roundi(clampf((sqrt(b) - sqrt(a)) / 0.22, 0.0, 1.0) * 255.0)
	var im := Image.create_from_data(N, N, false, Image.FORMAT_RGB8, out); if OS.get_cmdline_user_args(): im.save_png(OS.get_cmdline_user_args()[0])
	im.generate_mipmaps(); print("pebbles ", lie.size(), " ", error_string(ResourceSaver.save(ImageTexture.create_from_image(im), "res://shaders/dat.res", ResourceSaver.FLAG_COMPRESS)), " ", (Time.get_ticks_msec() - t) / 1000.0, " s"); quit()
