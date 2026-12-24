extends SceneTree
## Pictures of the nest, the window of eggs and the creature that goes with Cai. CHUP="DIR" xvfb-run -a godot --fixed-fps 10 --path . -s nan/chup_o.gd
func _initialize() -> void: _go.call_deferred()
func _w(s: float) -> void: root.disable_3d = true; await create_timer(s, true).timeout
func _shot(f: String) -> void:
	root.disable_3d = false; for i in 3: await process_frame
	await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png(OS.get_environment("CHUP") + "/" + f); print("shot ", f)
func _go() -> void:
	root.size = Vector2i(1600, 900); Land.file = "res://maps/c01-m03.json"; var w: Node3D = load("res://main.tscn").instantiate(); root.add_child(w); current_scene = w; await _w(3.0)
	var s: Adventure = w.story; var B: Brood = s.brood; Spells.peace = true; s.bag.done = {}; w.creatures(-1, true); B.lay_nests()
	if B.nests and OS.get_environment("CHI") == "": var n: Nest = B.nests[0]; w.hero.place(n.to + Vector3(0.9, 0, 0.5)); await _w(1.0); await _shot("o.png")
	w.herd.clear_all(); s.bag.brood = Brood.fresh(); var d := Brood.born("soi", 0); d.lv = 8; d.full = 80.0; var c := Brood.born("coc_dam", 2); c.lv = 2; c.full = 50.0; s.bag.brood.pets.append(d); s.bag.brood.pets.append(c); s.bag.brood.out = 0
	s.bag.brood.eggs.append({"kind": "qua_sat", "clan": 1, "warm": 70.0}); s.bag.brood.eggs.append({"kind": "nhen_dem", "clan": 3, "warm": 0.0}); B.bring(); await _w(1.0)
	var n2: Vector3 = w.hero.position; B.pet.position = n2 + Vector3(1.3, 0, 0.7); await _w(0.5); print("pet ", B.pet.position, " Cai ", w.hero.position, " seen ", B.pet.is_visible_in_tree()); await _shot("di-cung.png")
	if OS.get_environment("CHI") != "": quit(); return
	B.open(); await _w(0.6); await _shot("to.png"); quit()
