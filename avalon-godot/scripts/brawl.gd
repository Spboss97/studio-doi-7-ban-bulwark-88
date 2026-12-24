class_name Brawl
extends RefCounted
## Everybody against everybody, to break the game: all kinds, all elites and whoever is throned on the map fight each other round Cai, and new ones come for those who fall.
##   godot --headless --fixed-fps 60 --path . -- loan res://maps/c05-m10.json quai=80 [giay=60]
## Looked at all the while: who stands in a thing, in water, under the ground or in another; who neither moves nor strikes; who is dead and still there, or has no life and still stands; what is left behind.
var w: Node3D; var herd: Herd; var hero: Hero; var foes := {}; var bad := {}; var struck := {}; var idle := {}; var deep := {}; var inside := {}; var falls := 0; var made := 0; var used := {}; var rng := RandomNumberGenerator.new(); var ends := {}; var air := {}

func say(what: String, where: String) -> void: bad[what] = bad.get(what, 0) + 1; if bad[what] <= 3: print("FAIL ", what, ": ", where)
func _alive(f: Variant) -> bool: return is_instance_valid(f) and (f.mood != "dead" if f is Beast else not f.dead if f is Foe else false)
func _spot(f: Node3D) -> Vector2: return f.at if f is Beast else Vector2(f.global_position.x, f.global_position.z)

## Whom it goes for: the nearest of another kind, or the throned one.
func _pick(b: Beast) -> void:
	var best := INF; var f: Node3D = null
	for o in herd.all: if o != b and o.mood != "dead" and o.kind != b.kind: var d := o.at.distance_squared_to(b.at) * (0.8 if foes.get(o) == b else 1.0); if d < best: best = d; f = o
	for o in herd.big: if _alive(o) and o.is_in_group("prey"): var d := _spot(o).distance_squared_to(b.at) * 0.7; if d < best: best = d; f = o
	foes[b] = f

func think(b: Beast, _p: Vector2, dt: float) -> void:      # as Herd._think, but its foe is another creature
	b.wait -= dt; b.rest -= dt; b.stun -= dt; b.slow -= dt; b.want = Vector2.ZERO; b.mood = "hunt"; b.body.alert = 1.4; if b.stun > 0 or b.leapt: return
	if not _alive(foes.get(b)) or rng.randf() < 0.05: _pick(b)
	var f: Variant = foes.get(b); if not _alive(f): return
	var to: Vector2 = _spot(f) - b.at; var d := to.length(); var wide: float = f.r if f is Beast else float(f.wide)
	if b.body.acting != "": b.face_to = atan2(to.x, to.y) if b.body.act_t < 0.25 and not b.gathers() else b.face_to; return
	var sees := herd.way.straight(b.at, _spot(f), 0.12, true); b.face_to = atan2(to.x, to.y)
	if sees and b.rest < 0 and d < maxf(b.reaches(), b.wide + wide + 0.8):
		if absf(angle_difference(b.facing, b.face_to)) > 0.7: return
		var all_ := herd.all.filter(func(o): return o != b and o.mood != "dead" and o.kind != b.kind and o.at.distance_to(b.at) < 9.0) + herd.big.filter(_alive); var s: String = b.skills[b.turn_ % b.skills.size()]
		b.let_go(f, all_); b.rest = rng.randf_range(1.2, 2.6); used[b.kind + " " + s] = used.get(b.kind + " " + s, 0) + 1; struck[b] = Time.get_ticks_msec(); idle[b] = 0.0; return
	if d < b.wide + wide + 0.5: return
	if b.loose > 0: b.loose -= dt; b.want = b.side * b.walk; return
	b.want = to.normalized() * b.run
	if b.stuck > 0.6: b.stuck = 0.0; b.loose = 0.7; b.side = (herd.way.out(b.at, b.fly) + to.normalized().orthogonal() * (1.0 if rng.randf() < 0.5 else -1.0)).normalized(); if rng.randf() < 0.4: _pick(b)

func _more(elite: bool) -> void:      # one more, somewhere there is room
	var k: String = Cast.KINDS.keys()[made % Cast.KINDS.size()]; var K := Beast.measures(k, elite); var start := herd.here()
	for t in 300:
		var q := start + Vector2.from_angle(rng.randf() * TAU) * (2.5 + 9.0 * sqrt(rng.randf())); if herd.way.room(q) < K[0] * 1.15 + K[1] * 0.6 + 0.12 or Land.deck(q.x, q.y) > -9 or herd.reach[herd.way.cell(q)] == Way.FAR: continue
		if herd._turn_for(q, K[0] * 1.12, K[1] * 1.12, K[2], 0.0) == INF or not herd.all.all(func(o): return o.at.distance_to(q) > o.r + o.long + K[0] * 1.12 + K[1] * 1.12 + 0.1): continue
		var b := Beast.make(k, made % 11, q, elite); herd.all.append(b); b.name = "%s%s_%02d_%d" % ["ta_" if elite else "", k, b.clan, made]; herd.add_child(b); b.y = herd._floor(b, q); b.position = Vector3(q.x, b.y, q.y); var a := herd._turn_for(q, b.r, b.long, b.fly, b.facing, b); if a < INF: b.facing = a; b.face_to = a; b.look = Vector2(sin(a), cos(a))
		b.body.rotation.y = b.facing; herd._own(b); b.top *= 1.6; b.life = b.top; b.died.connect(func(q_): falls += 1; ends[q_.get_instance_id()] = Time.get_ticks_msec()); made += 1; return

func _look(dt: float, probe: PhysicsShapeQueryParameters3D, cy: CylinderShape3D) -> void:
	var space := w.get_world_3d().direct_space_state
	for i in herd.all.size():
		var b := herd.all[i]; var nm := "%s at %.1f %.1f, %s" % [b.name, b.at.x, b.at.y, b.body.acting]
		if not b.global_position.is_finite() or not b.body.skel.global_transform.is_finite(): say("nowhere", nm); continue
		if b.life <= 0 and b.mood != "dead": say("without life and still up", nm)
		cy.radius = b.r * 0.86; var touch := false
		for s: float in ([1.0, -1.0] if b.long > 0 else [0.0]): probe.transform = Transform3D(Basis.IDENTITY, b.global_position + Vector3(sin(b.facing) * b.long * s, 1.0, cos(b.facing) * b.long * s)); touch = touch or space.intersect_shape(probe, 1).size() > 0
		inside[b] = inside.get(b, 0) + 1 if touch and b.leapt.is_empty() else 0; if inside[b] == 6: say("inside a thing", nm)
		if not b.fly and b.leapt.is_empty() and not Land.open(b.at.x, b.at.y): say("in deep water or on rock", nm)
		if not Land.EDGE.grow(0.1).has_point(b.at): say("outside the map", nm)
		var over := b.global_position.y - herd._floor(b, b.at); air[b] = air.get(b, 0) + 1 if over < -0.35 or b.leapt.is_empty() and not b.fly and over > 0.6 else 0; if air[b] == 4: say("not on the ground", nm + " by %.2f" % over)
		for j in range(i + 1, herd.all.size()):
			var o := herd.all[j]; if absf(o.at.x - b.at.x) > 3.2 or absf(o.at.y - b.at.y) > 3.2: continue
			var k := "%d %d" % [b.get_instance_id(), o.get_instance_id()]; deep[k] = deep.get(k, 0) + 1 if Herd.between(b, o).length() < (b.r + o.r) * 0.55 and b.leapt.is_empty() and o.leapt.is_empty() else 0; if deep[k] == 12: say("one inside another", nm + " and " + o.name)
		idle[b] = idle.get(b, 0.0) + dt if b.lazy < 0.1 and b.stun <= 0 and b.body.acting == "" else maxf(0.0, idle.get(b, 0.0) - dt * 2); if idle[b] > 12.0: idle[b] = -30.0; say("stands about", nm + ", foe %s, rest %.1f stuck %.1f" % [foes.get(b).name if _alive(foes.get(b)) else "none", b.rest, b.stuck])
		if not b.body.visible and b.leapt.is_empty(): say("not to be seen", nm)
	if hero.global_position.is_finite() == false: say("Cai nowhere", "")

func run(world: Node3D) -> void:
	w = world; herd = w.herd; hero = w.hero; rng.seed = 7; var secs := 60.0; for a in OS.get_cmdline_user_args(): if a.begins_with("giay="): secs = float(a.substr(5))
	var n: int = w.many if w.many > 0 else 60; var tree := w.get_tree(); var cy := CylinderShape3D.new(); cy.height = 1.2; var probe := PhysicsShapeQueryParameters3D.new(); probe.shape = cy; probe.collision_mask = 1
	herd.clear_all(); herd.mind = think; Spells.peace = false; hero.driven = true; var foe: Foe = null; for f in w.story.foes: if is_instance_valid(f) and foe == null: foe = f
	var mid := Vector2(w.plan.start[0], w.plan.start[1])
	if foe: var o: Vector2 = w.beside(foe.flat(), foe.wide + 2.5); mid = o
	else:
		var most := -1.0; for t in 400: var q := Vector2(rng.randf_range(-17, 17), rng.randf_range(-10, 10)); if herd.way.room(q) > most and herd.reach[herd.way.cell(q)] < Way.FAR: most = herd.way.room(q); mid = q
	hero.place(Vector3(mid.x, 0, mid.y)); await tree.physics_frame; if foe: foe.awake = true
	for k in 12: _more(true)
	while herd.all.size() < n: var m := made; _more(false); if made == m: break
	print("round Cai at %.1f %.1f: %d creatures, 12 of them elites, %s" % [mid.x, mid.y, herd.all.size(), foe.name if foe else "nobody throned"]); var t := 0.0; var f_ := 0; var least := 99999.0; var hp0 := foe.hp if foe else 0.0; var nodes0 := 0; var worst := 0; var orphans := 0; var spells := 0
	while t < secs:
		var u := Time.get_ticks_usec(); await tree.physics_frame; worst = maxi(worst, Time.get_ticks_usec() - u) if t > 2.0 else 0; t += 1 / 60.0; f_ += 1; hero.hp = hero.top; hero.vigor = hero.full
		for s in tree.get_nodes_in_group("evil"): if s is Fx and s.prey == [hero]: s.prey = [hero] + herd.all.filter(func(o): return o.mood != "dead")      # what the throned one does strikes the others too
		if f_ % 5 == 0: _look(5 / 60.0, probe, cy)
		if f_ % 30 == 0 and herd.all.size() < n: for k in mini(4, n - herd.all.size()): _more(made % 17 == 0)
		spells = maxi(spells, tree.get_nodes_in_group("evil").size()); if foe: least = minf(least, foe.hp); if foe.dead and foe.hp > 0: say("dead with life", foe.name)
		if f_ % 300 == 0: print("  %.0f s, clock %.1f, %d up, %d fell, worst step %d ms%s" % [t, Time.get_ticks_msec() / 1000.0, herd.all.size(), falls, worst / 1000, ", %s %.0f%s" % [foe.name, foe.hp, " dead" if foe.dead else ""] if foe else ""]); worst = 0
		if absf(t - 20.0) < 0.01: nodes0 = int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))
	var nodes1 := int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)); herd.mind = Callable(); Spells.peace = true; herd.clear_all(); if foe and not foe.dead: foe.awake = false
	for k in 540:
		await tree.physics_frame
	for id in ends: var o: Object = instance_from_id(id); if o: say("a dead one is still there", str(o.name))      # by number: to walk a dictionary whose keys are freed bodies may never end
	var left := tree.get_nodes_in_group("evil").size(); if left > 0: say("skills left behind", str(left))
	orphans = int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)); var kinds := {}; for k in used: kinds[k.get_slice(" ", 0)] = 1
	if kinds.size() < 12: say("kinds that never struck", str(Cast.KINDS.keys().filter(func(k): return not kinds.has(k)))); if falls == 0: say("nobody fell", "")
	print("BRAWL %s: %.0f seconds, %d came, %d fell, %d different skills used %d times, at most %d in the air; things in the tree %d at 20 s, %d at the end, %d without a parent; %s; faults %s" % ["OK" if bad.is_empty() else "BAD", secs, made, falls, used.size(), used.values().reduce(func(a, b): return a + b, 0), spells, nodes0, nodes1, orphans, "%s lost %.0f of %.0f" % [foe.name, hp0 - least, hp0] if foe else "no throne", bad]); tree.quit()
