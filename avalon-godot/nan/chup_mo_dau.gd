extends SceneTree
## Pictures of the opening fight (scripts/prologue.gd): CHUP="OUT_DIR WAY T,T,T ..." with WAY mo (before the fight), ket (he has lost two thirds of his life) or guc (Cai has fallen); T are seconds of that part.
## CHUP="/tmp/x ket 1,3,6" xvfb-run -a godot --fixed-fps 10 --audio-driver Dummy --path . -s nan/chup_mo_dau.gd -- mo-dau res://maps/mo-dau-hac-thanh.json
func _init() -> void: _go.call_deferred()
func _go() -> void:
	var a := OS.get_environment("CHUP").split(" "); var times := Array(a[2].split(",")).map(func(x): return float(x)); RenderingServer.render_loop_enabled = false
	change_scene_to_file("res://main.tscn"); var p: Node = null
	while p == null: await process_frame; p = current_scene.get_node_or_null("mo-dau") if current_scene else null
	var bells := []
	if a[1] != "mo":
		p._go(); await _wait(0.5); if a[1] == "guc": p.story.hero.safe = 0.0; p.story.hero.suffer(9999.0, p.foe.global_position)
		else:
			while p.part == "danh": p.foe.suffer(p.foe.top / 40.0, p.story.hero.global_position); p.story.hero.hp = p.story.hero.top; bells.append(p.tolls); await process_frame
	while p.part != ("mo" if a[1] == "mo" else "ket"): await process_frame
	for x: float in times:
		while p.t < x - 0.05 and not p.over: await process_frame
		RenderingServer.render_loop_enabled = true; await process_frame; await RenderingServer.frame_post_draw; await process_frame; await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/%s-%05.1f.png" % [a[0], a[1], x]); RenderingServer.render_loop_enabled = false
	print("MODAU ", a[1], " life left ", p.foe.hp, " act ", p.foe.act, " tolls ", p.tolls); quit()
func _wait(s: float) -> void: for i in int(s * 10): await process_frame
