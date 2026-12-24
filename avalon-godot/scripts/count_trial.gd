extends RefCounted
## What a player really finds on a map: creatures, elites, bosses, whether they can be reached and whether they live and hunt. quest dem
func run(T, w: Node3D) -> void:
	var tree := w.get_tree(); var h: Hero = w.hero; w.creatures(-1, true); for n in 5: await tree.physics_frame
	var made: int = w.herd.made; var far := 0; var near := 99.0; var elite := 0; var hidden_ := 0; var at_people := 0
	for b: Beast in w.herd.all: near = minf(near, b.at.distance_to(w.herd.here())); far += int(w.herd.reach[w.herd.way.cell(b.at)] == Way.FAR); elite += int(b.elite); hidden_ += int(not b.is_visible_in_tree()); at_people += int(w.folk.any(func(f): return Vector2(f.global_position.x, f.global_position.z).distance_to(b.at) < 3.0))
	var hunts := 0; var tried := 0
	if made > 0:
		Spells.peace = false; h.top = 99999.0; h.hp = h.top; h.driven = true
		for b: Beast in w.herd.all.slice(0, 6):      # he walks up to them in turn: do they come at him?
			if not is_instance_valid(b) or b.mood == "dead": continue
			tried += 1; T.facing(b, 3.0); for n in 150: await tree.physics_frame; hunts = w.herd.all.filter(func(q): return q.mood == "hunt").size(); if hunts: break
			if hunts: break
	if Land.safe(w.key) != (made == 0 and w.story.foes.is_empty()): print("FAIL the map and the lists do not agree whether it is safe")
	print("DEM ", JSON.stringify({"map": w.key, "quai": made, "dau": elite, "trum": w.story.foes.size(), "xa": far, "khuat": hidden_, "gan": snappedf(near, 0.1), "nguoi": w.folk.size(), "canh_nguoi": at_people, "san": hunts, "thu": tried})); tree.quit()
