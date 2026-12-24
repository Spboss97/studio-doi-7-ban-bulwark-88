extends SceneTree
## Pictures of the creature in its gear, the menu beside it, his hand on it, the window of its gear and the settings. CHUP="DIR" xvfb-run -a godot --fixed-fps 10 --path . -s nan/chup_thu.gd
func _initialize() -> void: _go.call_deferred()
func _w(s: float) -> void: root.disable_3d = true; await create_timer(s, true).timeout
func _shot(f: String) -> void:
	root.disable_3d = false; for i in 3: await process_frame
	await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png(OS.get_environment("CHUP") + "/" + f); print("shot ", f)
func _go() -> void:
	root.size = Vector2i(1600, 900); Land.file = "res://maps/c01-m03.json"; var w: Node3D = load("res://main.tscn").instantiate(); root.add_child(w); current_scene = w; await _w(3.0)
	var s: Adventure = w.story; var B: Brood = s.brood; Spells.peace = true; w.herd.clear_all(); s.bag.done = {"thu-dau": 1}; s.bag.brood = Brood.fresh(); var d := Brood.born("soi", 0); d.lv = 9; d.full = 60.0; d.bond = 58.0; d.worn = {"co": "yp-co_rong", "lung": "yp-lung_vua", "bua": "yp-bua_trang"}; s.bag.brood.pets.append(d); s.bag.brood.out = 0
	for k in ["yp-co_da", "yp-co_gai", "yp-co_chuong", "vp-thit"]: s.bag.add(k)
	B.bring(); await _w(0.6); var me: Vector2 = w.herd.here(); B.pet.at = me + Vector2(1.5, 0.5); await _w(0.8)
	await _shot("a-map.png"); B.bond.open(); await _w(1.5); await _shot("b-menu.png"); B.bond.close(); await _w(0.4); w.far = 5.5; B.bond.stroke(); for n in 40: await process_frame; if w.hero.move == "pick": break
	await _w(0.5); await _shot("c-vuot.png"); await _w(3.0)
	B.open(); B.slot = "co"; B.fill(); await _w(0.6); await _shot("d-do.png"); B.close(); await _w(0.3); s.settings.open(); await _w(0.3); await _shot("e-setting.png"); quit()
