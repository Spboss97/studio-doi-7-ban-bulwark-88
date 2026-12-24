extends SceneTree
## Every smith strikes an anvil: MAN="maps/a.json maps/b.json" godot --headless --path . -s nan/thu_ren.gd
## For each map: where the smith is, how far the blow is from the middle of the nearest anvil, whether Cai can come up to him. Ends with REN OK or the number of faults.
func _init() -> void: go()
func go() -> void:
	await process_frame
	var bad := 0; var L: Script = load("res://scripts/land.gd")
	for f in OS.get_environment("MAN").split(" ", false):
		L.set("file", "res://" + f); var w: Node = load("res://main.tscn").instantiate(); root.add_child(w); await process_frame; await process_frame
		var anvils: Array = (w.plan.things + w.smithy.things).filter(func(q): return q[0] == "anvil").map(func(q): return Vector2(q[1], q[2]))
		for k in w.folk:
			if not k.id in ["tho_ren", "nguoi:ren"] and not (k.person and k.person.get("like", "") == "tho_ren" and k.chore == "work"): continue
			var p := Vector2(k.position.x, k.position.z); var blow: Vector2 = p + Vector2(sin(k.home), cos(k.home)) * 0.70; var d: float = anvils.map(func(a: Vector2) -> float: return blow.distance_to(a)).min() if anvils else 99.0
			var way: PackedInt32Array = w.roads.spread(Vector2(w.plan.start[0], w.plan.start[1]), 0.34); var near: bool = range(96).any(func(i: int) -> bool: return way[w.roads.cell(p + Vector2.from_angle(i * TAU / 24) * [1.0, 1.3, 1.8, 2.2][i / 24])] < (1 << 20)); var out: bool = way[w.roads.cell(Vector2(w.plan.exit[0], w.plan.exit[1]))] < (1 << 20)
			var ok := d < 0.12 and near and out; bad += int(not ok); print("REN %s %s %s at %.1f,%.1f blow %.2f corner %s come %s out %s" % ["ok " if ok else "SAI", f, k.id, p.x, p.y, d, "-" if w.smithy.spots.is_empty() else "full" if w.smithy.spots[0][3] else "small", near, out])
		w.queue_free(); await process_frame
	print("REN OK" if bad == 0 else "REN %d SAI" % bad); quit(bad)
