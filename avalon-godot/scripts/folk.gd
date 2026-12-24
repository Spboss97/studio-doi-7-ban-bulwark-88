class_name Folk
extends AnimatableBody3D
## Someone who lives in a camp: works or strolls, turns to whoever comes near, and talks.

const NEAR := 2.4
var body: Actor; var person := {}; var id := ""; var who := ""; var lines := []; var at := 0; var home := 0.0; var facing := 0.0; var chore := ""; var beat := []; var goal := 0; var wait := 0.0; var talking := false; var hero: Node3D; var floor_: Callable

## chore: "" stands, or the name of a move done over and over. beat: two or more places to stroll between.
static func make(actor: Actor, name_: String, lines_: Array, p: Vector2, turn: float, floor_at: Callable, chore_ := "", beat_ := []) -> Folk:
	var f := Folk.new(); f.body = actor; actor.steady(); f.who = name_; f.lines = lines_; f.home = turn; f.facing = turn; f.chore = chore_; f.beat = beat_; f.floor_ = floor_at; f.sync_to_physics = false; f.position = Vector3(p.x, floor_at.call(p.x, p.y), p.y); f.add_child(actor); actor.rotation.y = turn
	var cs := CollisionShape3D.new(); var sh := CylinderShape3D.new(); sh.radius = 0.30; sh.height = 1.8; cs.shape = sh; cs.position.y = 0.9; f.add_child(cs); f.wait = 2.0
	if chore_: actor.hold(chore_, 0.0)
	return f

func distance() -> float: return Vector2(hero.global_position.x - global_position.x, hero.global_position.z - global_position.z).length() if hero else 99.0

## Every press of E is another line. lines: what belongs to the story, told once and in order (telling is true meanwhile); small: small talk, drawn like cards:
## all of them come before one comes again, and never the same twice running.
var small := []; var deck := []; var said := ""; var telling := false
func talk() -> String:
	if not talking: talking = true; body.hold("talk"); body.look_to(hero.body if hero is Hero else hero, 0.9)
	if at < lines.size(): telling = true; at += 1; said = lines[at - 1]; return said
	if telling and small.is_empty(): telling = false; at = 0; hush(); return ""      # who knows nothing else begins again next time
	telling = false
	if small.is_empty(): hush(); return ""
	if deck.is_empty(): deck = small.duplicate(); deck.shuffle(); if deck.size() > 1 and deck[-1] == said: deck.push_front(deck.pop_back())
	said = deck.pop_back(); return said

func hush() -> void:
	if not talking: return
	talking = false; body.hold(chore); wait = 1.5

## Free to go: whoever has roads goes about the whole map. A place is chosen, the way there is looked for beside the game (Way.spread), and is_open says whether a spot can be stood on.
var roads: Way; var others := []; var shun := []; var herd: Herd; var far := PackedInt32Array(); var fresh := PackedInt32Array(); var job := -1; var aim := Vector2.INF; var lost := 0.0; var gone := 0.0; var trips := 0; var given_up := 0; var aside := Vector2.ZERO; var afraid := false
const ROOM := 0.44
func roam_on(roads_: Way, others_: Array, shun_: Array, herd_: Herd) -> void: roads = roads_; others = others_; shun = shun_; herd = herd_; wait = randf_range(0.5, 4.0)

func _exit_tree() -> void: if job >= 0: WorkerThreadPool.wait_for_task_completion(job); job = -1

## A boss who fights: nobody goes near him. Who is near runs away as far as DREAD, stands there and looks on; nobody chooses a way into the fight before it is over.
const DREAD := 9.0; var dread: Foe; var fled := false
func _dreads(me: Vector2) -> Foe:      # the nearest one who is awake, if he is near enough to be feared
	var best: Foe; var least := DREAD + 4.0
	if herd: for o in herd.big:
		if is_instance_valid(o) and o.awake and not o.dead: var d: float = o.flat().distance_to(me); if d < least: least = d; best = o
	return best
func _safe(p: Vector2, me: Vector2, strict: bool) -> bool:      # strict: and the way there does not lead past him
	for o in herd.big:
		if not is_instance_valid(o) or o.dead or not o.awake: continue
		var c: Vector2 = o.flat(); if c.distance_to(p) < DREAD + 0.8: return false
		if strict and c.distance_to(Geometry2D.get_closest_point_to_segment(c, me, p)) < minf(DREAD, c.distance_to(me)) - 0.6: return false
	return true

func _choose(me: Vector2) -> void:   # somewhere on the map with room about it, and not on the way of the hero
	for k in 60:
		var p := Vector2(randf_range(roads.x0 + 1.5, roads.x0 + roads.nx * Way.CELL - 2.0), randf_range(roads.z0 + 1.5, roads.z0 + roads.nz * Way.CELL - 2.0))
		if roads.room(p) < 0.6 or not Land.open(p.x, p.y) or p.distance_to(me) < 4.0 or shun.any(func(q): return q.distance_squared_to(p) < 1.2): continue
		if herd and not _safe(p, me, k < 45): continue
		aim = p; job = WorkerThreadPool.add_task(func(): fresh = roads.spread(p, ROOM)); return
	wait = 2.0

func _goes(q: Vector2, me: Vector2) -> bool: return Land.open(q.x, q.y) and roads.room(q) >= minf(0.36, roads.room(me) + 0.0005)

func _roam(dt: float, me: Vector2) -> Vector2:   # where he wants to go now, with what speed
	wait -= dt; dread = _dreads(me); var c := dread.flat() if dread else Vector2.ZERO; var near_ := me.distance_to(c) if dread else 99.0; var off := (me - c).normalized()
	fled = near_ < DREAD - (0.0 if fled else 0.8)      # he runs until he is well out of it
	if fled and aim != Vector2.INF and aim.distance_to(c) < DREAD + 0.4: aim = Vector2.INF
	if fled: wait = -1.0
	var gives := _way_on(dt, me)
	if dread and gives != Vector2.ZERO and gives.dot(off) < (-0.5 if fled else -0.15) and near_ < DREAD + 0.8: aim = Vector2.INF; wait = maxf(wait, 0.0 if fled else 1.5); gives = Vector2.ZERO      # that way leads into the fight
	if fled and gives == Vector2.ZERO:      # while he still looks for a way: straight away from him, along whatever stands there
		for a in [0.0, 0.7, -0.7, 1.4, -1.4]: var d := off.rotated(a); if _goes(me + d * 0.3, me): return d
	return gives

func _way_on(dt: float, me: Vector2) -> Vector2:
	if job >= 0:
		if not WorkerThreadPool.is_task_completed(job): return Vector2.ZERO
		WorkerThreadPool.wait_for_task_completion(job); job = -1; far = fresh
		if far[roads.cell(me)] == Way.FAR and roads.lead(me, far, ROOM) == me: aim = Vector2.INF; wait = 0.2; return Vector2.ZERO      # no way there: somewhere else
	if aim == Vector2.INF:
		if wait < 0: _choose(me)
		return roads.out(me) if roads.room(me) < ROOM else Vector2.ZERO      # so close to a wall that no way begins here: first away from it
	afraid = herd != null and herd.all.any(func(b): return b.mood == "hunt" and b.at.distance_squared_to(me) < 16.0)
	if afraid and not fled: return Vector2.ZERO      # he keeps still until they are gone
	if me.distance_to(aim) < 0.4: aim = Vector2.INF; wait = randf_range(3.0, 9.0); home = facing; trips += 1; lost = 0.0; return Vector2.ZERO
	var q := roads.lead(me, far, ROOM)
	if q == me:
		if roads.straight(me, aim, 0.3): q = aim
		else:      # the way does not begin here: a step away from the wall; and if that does not help he goes somewhere else instead of standing there for ever
			q = me + roads.out(me) * 0.3; lost += dt * 3.0
			if lost > 4.0: lost = 0.0; aim = Vector2.INF; wait = 0.0; given_up += 1; return Vector2.ZERO
	var d := (q - me).normalized(); var side := Vector2.ZERO
	for o in others + (herd.all if herd else []):   # round whoever is in front, always to the right; so two who meet do not dance
		if o == self: continue
		var at_: Vector2 = o.at if o is Beast else Vector2(o.global_position.x, o.global_position.z); var to := at_ - me; var full: float = (o.wide if o is Beast else 0.3) + 0.75
		if absf(to.x) < full + 0.3 and absf(to.y) < full + 0.3 and to.length() < full and to.dot(d) > -0.1: side += d.orthogonal() * -1.0 - to.normalized() * 0.6 * (full - to.length()) / full
	if side != Vector2.ZERO: d = (d + side * 1.2).normalized()
	return d

func _physics_process(dt: float) -> void:
	var near := distance() < NEAR; var want := home; var pace := 0.0; var me := Vector2(global_position.x, global_position.z)
	if near != near_was: near_was = near; if not talking: body.look_to((hero.body if hero is Hero else hero) if near else null, 0.8)
	if talking: want = atan2(hero.global_position.x - me.x, hero.global_position.z - me.y)
	elif roads:
		var d := _roam(dt, me); var top := body.speed_of("run") if fled and body.player.has_animation("run") else body.speed_of("walk") * (1.5 if fled else 1.0); var close := distance()
		if close < 0.95 and hero is Hero and Vector2(hero.velocity.x, hero.velocity.z).length() > 0.5:   # he wants to pass: a step to the side
			var h := Vector2(hero.velocity.x, hero.velocity.z).normalized(); var off := me - Vector2(hero.global_position.x, hero.global_position.z); aside = h.orthogonal() * (1.0 if h.orthogonal().dot(off) >= 0 else -1.0)
			if not _goes(me + aside * 0.3, me): aside = -aside if _goes(me - aside * 0.3, me) else h
			d = aside
		elif close < 1.3 and hero.visible and not fled: d = Vector2.ZERO
		if d != Vector2.ZERO:
			want = atan2(d.x, d.y); pace = top * maxf(0.0, cos(angle_difference(facing, want))) if close > 0.95 or not hero.visible else top; var step := (Vector2(sin(facing), cos(facing)) if close > 0.95 or not hero.visible else d) * pace * dt; var q := me + step
			if not _goes(q, me): var n := roads.out(me); q = me + step - n * minf(step.dot(n), 0.0) + n * 0.004      # along the wall
			if _goes(q, me): global_position = Vector3(q.x, floor_.call(q.x, q.y), q.y)
			else: q = me
			var went := q.distance_to(me); gone += went; lost = lost + dt if went < top * dt * 0.2 else maxf(0.0, lost - dt * 2.0)
			if lost > 4.0: lost = 0.0; aim = Vector2.INF; wait = 0.0; given_up += 1      # it does not go on here: somewhere else
		else: want = facing if dread == null else atan2(dread.global_position.x - me.x, dread.global_position.z - me.y)
	elif beat and not (distance() < 1.3):
		wait -= dt
		if wait < 0:
			var to: Vector2 = beat[goal]; var d := to - me
			if d.length() < 0.15: goal = (goal + 1) % beat.size(); wait = 3.0 + 3.0 * absf(sin(global_position.x * 7.0 + goal)); home = facing
			else:
				want = atan2(d.x, d.y); pace = body.speed_of("walk") * clampf(d.length() * 2.0, 0.35, 1.0) * maxf(0.0, cos(angle_difference(facing, want))); var q := me + Vector2(sin(facing), cos(facing)) * pace * dt; global_position = Vector3(q.x, floor_.call(q.x, q.y), q.y)
	if roads and not talking: _make_room()
	facing = lerp_angle(facing, want, 1.0 - exp(-4.5 * dt)); body.rotation.y = facing; body.pace = pace

func _make_room() -> void:   # nobody stands in another: whoever is free to go gives way
	var me := Vector2(global_position.x, global_position.z); var s := Vector2.ZERO
	for o: Folk in others:
		if o == self or absf(o.global_position.x - me.x) > 0.7 or absf(o.global_position.z - me.y) > 0.7: continue
		var d := me - Vector2(o.global_position.x, o.global_position.z); var l := d.length(); if l < 0.62: s += (d / l if l > 0.01 else Vector2.RIGHT.rotated(get_index())) * (0.62 - l) * 0.5
	if herd: for b in herd.all:
		if absf(b.at.x - me.x) > 2.6 or absf(b.at.y - me.y) > 2.6: continue
		var d := me - Herd.spine(b, me); var l := d.length(); var full := b.r + 0.36; if l < full: s += (d / l if l > 0.01 else Vector2.RIGHT) * (full - l) * 0.6
	if herd: for o in herd.big:
		if o.dead: continue
		var d: Vector2 = me - o.flat(); var l := d.length(); var full: float = o.wide + 0.36; if l < full: s += (d / l if l > 0.01 else Vector2.RIGHT) * (full - l) * 0.6
	if s == Vector2.ZERO: return
	s = s.limit_length(0.05)
	for q: Vector2 in [me + s, me + s.rotated(1.2), me + s.rotated(-1.2)]: if _goes(q, me): global_position = Vector3(q.x, floor_.call(q.x, q.y), q.y); return
var near_was := false
