extends SceneTree
## Reckons the noise all shaders draw with once, instead of anew for every dot of every frame: shaders/nhieu.res (four octaves, 64 units wide) and shaders/hat.res (the plain grains, 256 x 256).
## godot --headless --path . -s tuyen/nhieu.gd

const N := 2048; const UNITS := 64

func _init() -> void:
	var t := Time.get_ticks_msec(); var rng := RandomNumberGenerator.new(); rng.seed = 1979; var sum := PackedFloat32Array(); sum.resize(N * N)
	var amp := 0.5
	for turn: Vector2i in [Vector2i(1, 0), Vector2i(2, 1), Vector2i(4, -1), Vector2i(7, 4)]:   # every octave is finer and turned; whole numbers keep the tile without a seam
		var g := PackedFloat32Array(); for i in UNITS * UNITS: g.append(rng.randf())
		for y in N:
			for x in N:
				var u := float(x) * UNITS / N; var v := float(y) * UNITS / N; var p := turn.x * u + turn.y * v; var q := -turn.y * u + turn.x * v; var a := floori(p); var b := floori(q); var f := p - a; var h := q - b; f = f * f * (3.0 - 2.0 * f); h = h * h * (3.0 - 2.0 * h)
				var a0 := a & 63; var a1 := (a + 1) & 63; var b0 := (b & 63) * 64; var b1 := ((b + 1) & 63) * 64; var top := g[a0 + b0] + (g[a1 + b0] - g[a0 + b0]) * f; var low := g[a0 + b1] + (g[a1 + b1] - g[a0 + b1]) * f; sum[y * N + x] += amp * (top + (low - top) * h)
		amp *= 0.5
	var out := PackedByteArray(); out.resize(N * N); var mean := 0.0
	for i in N * N: var k := sum[i] / 0.9375; mean += k; out[i] = clampi(roundi(k * 255.0), 0, 255)
	var im := Image.create_from_data(N, N, false, Image.FORMAT_R8, out); im.generate_mipmaps(); print("noise ", error_string(ResourceSaver.save(ImageTexture.create_from_image(im), "res://shaders/nhieu.res", ResourceSaver.FLAG_COMPRESS)), " mean ", snappedf(mean / (N * N), 0.001))
	var grain := PackedByteArray(); var r := PackedByteArray(); for i in 65536: r.append(rng.randi() % 256)
	for y in 256: for x in 256: grain.append(r[y * 256 + x]); grain.append(r[((y + 17) & 255) * 256 + ((x + 37) & 255)])   # second colour: the layer above, for noise in space
	print("grains ", error_string(ResourceSaver.save(ImageTexture.create_from_image(Image.create_from_data(256, 256, false, Image.FORMAT_RG8, grain)), "res://shaders/hat.res", ResourceSaver.FLAG_COMPRESS)), " ", (Time.get_ticks_msec() - t) / 1000.0, " s"); quit()
