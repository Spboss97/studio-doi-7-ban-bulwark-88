class_name Folk
extends AnimatableBody3D
## Someone who lives in a camp: works or strolls, turns to whoever comes near, and talks.

const NEAR := 2.4
var body: Actor; var person := {}; var id := ""; var who := ""; var lines := []; var at := 0; var home := 0.0; var facing := 0.0; var chore := ""; var beat := []; var goal := 0; var wait := 0.0; var talking := false; var hero: Node3D; var floor_: Callable

## chore: "" stands, or the name of a move done over and over. beat: two or more places to stroll between.
static func make(actor: Actor, name_: String, lines_: Array, p: Vector2, turn: float, floor_at: Callable, chore_ := "", beat_ := []) -> Folk:
	var f := Folk.new(); f.body = actor; actor.treads(); actor.steady(); f.who = name_; f.lines = lines_; f.home = turn; f.facing = turn; f.chore = chore_; f.beat = beat_; f.floor_ = floor_at; f.sync_to_physics = false; f.position = Vector3(p.x, floor_at.call(p.x, p.y), p.y); f.add_child(actor); actor.rotation.y = turn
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
	talking = false; body.hold(chore if not roads or _at_post(Vector2(global_position.x, global_position.z)) else ""); wait = 1.5

## Free to go: whoever has roads goes about the whole map. A place is chosen, the way there is looked for beside the game (Way.spread), and is_open says whether a spot can be stood on.
var roads: Way; var others := []; var shun := []; var herd: Herd; var far := PackedInt32Array(); var fresh := PackedInt32Array(); var job := -1; var aim := Vector2.INF; var lost := 0.0; var gone := 0.0; var trips := 0; var given_up := 0; var aside := Vector2.ZERO; var afraid := false
const ROOM := 0.44; var all_land: Way; var slim := ROOM; var nook := 0.0; var fenced := false
func roam_on(roads_: Way, others_: Array, shun_: Array, herd_: Herd) -> void: roads = roads_; all_land = roads_; others = others_; shun = shun_; herd = herd_; wait = randf_range(0.5, 4.0); if chore: post = Vector2(position.x, position.z); post_turn = facing; wait = randf_range(6.0, 20.0)
func _in(p: Vector2) -> bool: return herd == null or herd.refuge.is_empty() or herd.safe(p, -0.2)      # they stay where it is safe
## Who works and also goes about: the work is done at its place (post) only, and he puts it down before he walks. to_post: he is on his way back to it.
var post := Vector2.INF; var post_turn := 0.0; var to_post := false; var strolls := 0
func _at_post(me: Vector2) -> bool: return chore != "" and me.distance_to(post) < 0.3

func _exit_tree() -> void: if job >= 0: WorkerThreadPool.wait_for_task_completion(job); job = -1

func _choose(me: Vector2) -> void:   # somewhere on the map with room about it, and not on the way of the hero
	if roads.room(me) >= ROOM: slim = ROOM
	var r := slim
	to_post = chore != "" and strolls > 0 and not _at_post(me)
	if to_post: strolls = 0; aim = post; barred = Vector2.INF; job = WorkerThreadPool.add_task(func(): fresh = roads.spread(post, r)); return
	strolls += 1
	if herd: roads = herd.home_land(all_land) if _in(me) else all_land      # whoever was set down outside finds his way in
	for k in 60:
		var p := Vector2(randf_range(roads.x0 + 1.5, roads.x0 + roads.nx * Way.CELL - 2.0), randf_range(roads.z0 + 1.5, roads.z0 + roads.nz * Way.CELL - 2.0))
		if fenced and herd:      # no way led to the other places: he stays round his own
			var own: Array = herd.refuge.filter(func(q): return me.distance_to(q[0]) < q[1]); if own: var q: Array = own[randi() % own.size()]; p = q[0] + Vector2.from_angle(randf() * TAU) * sqrt(randf()) * (q[1] - 0.8)
		if herd and herd.refuge and not herd.safe(p, -0.6): p = herd.refuge[randi() % herd.refuge.size()][0] + Vector2.from_angle(randf() * TAU) * randf() * 8.4; if not herd.safe(p, -0.6): continue
		if roads.room(p) < 0.6 or not Land.open(p.x, p.y) or p.distance_to(me) < (1.5 if fenced else 4.0 if k < 30 else 2.0) or barred != Vector2.INF and k < 40 and (p - me).dot(barred - me) > 0.0 or shun.any(func(q): return q.distance_squared_to(p) < 1.2): continue
		barred = Vector2.INF; aim = p; job = WorkerThreadPool.add_task(func(): fresh = roads.spread(p, r)); return
	wait = 2.0

func _goes(q: Vector2, me: Vector2) -> bool: return (_in(q) or not _in(me)) and Land.open(q.x, q.y) and roads.room(q) >= minf(0.36, roads.room(me) + 0.0005)

func _roam(dt: float, me: Vector2) -> Vector2:   # where he wants to go now, with what speed
	wait -= dt
	if job >= 0:
		if not WorkerThreadPool.is_task_completed(job): return Vector2.ZERO
		WorkerThreadPool.wait_for_task_completion(job); job = -1; far = fresh
		if far[roads.cell(me)] == Way.FAR and roads.lead(me, far, slim) == me: fenced = true; aim = Vector2.INF; wait = 0.2; return Vector2.ZERO      # no way there: somewhere else
	if aim == Vector2.INF:
		if wait < 0: _choose(me)
		if roads.room(me) >= slim or _at_post(me): nook = 0.0; return Vector2.ZERO
		nook += get_physics_process_delta_time(); if nook > 1.2: nook = 0.0; slim = 0.36 if roads.room(me) > 0.35 else slim      # a nook with no more room than this: he makes himself slim and squeezes out, instead of turning this way and that
		return roads.out(me)      # so close to a wall that no way begins here: first away from it
	afraid = herd != null and herd.all.any(func(b): return b.mood == "hunt" and b.at.distance_squared_to(me) < 16.0)
	if afraid: return Vector2.ZERO      # he keeps still until they are gone
	if me.distance_to(aim) < (0.12 if to_post else 0.4): aim = Vector2.INF; wait = randf_range(14.0, 30.0) if to_post else randf_range(3.0, 9.0); home = post_turn if to_post else facing; to_post = false; fenced = false; trips += 1; lost = 0.0; return Vector2.ZERO
	var q := roads.lead(me, far, slim)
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
		var d := _roam(dt, me); var top := body.speed_of("walk"); var close := distance(); var haste := false
		if close < 1.5 and hero is Hero and Vector2(hero.velocity.x, hero.velocity.z).length() > 0.5:   # he wants to pass: out of his way, turning and walking, never gliding
			var h := Vector2(hero.velocity.x, hero.velocity.z).normalized(); var off := me - Vector2(hero.global_position.x, hero.global_position.z)
			if off.dot(h) > -0.2:
				if aside == Vector2.ZERO:
					aside = h.orthogonal() * (1.0 if h.orthogonal().dot(off) >= 0 else -1.0)
					if not _goes(me + aside * 0.5, me): aside = -aside if _goes(me - aside * 0.5, me) else h
				d = aside; haste = true
			elif close < 1.3: d = Vector2.ZERO
		elif close < 1.3 and hero.visible and patient > 0.0: d = Vector2.ZERO; patient -= dt      # he waits a while to be spoken to, then he goes on
		if close > 2.2: patient = 5.0
		if not haste: aside = Vector2.ZERO
		var full := top
		if d != Vector2.ZERO and not _goes(me + d * 0.14, me):      # something is in the way: he turns and goes along it
			var n := roads.out(me); var t := d - n * d.dot(n); if d.dot(n) < 0.0 and t.length() > 0.15: d = (t.normalized() + n * 0.10).normalized()
		if d == Vector2.ZERO:
			want = post_turn if _at_post(me) and aim == Vector2.INF else facing; full = 0.0
			if crowd != Vector2.ZERO: d = crowd; want = atan2(d.x, d.y); full = top * 0.6      # somebody stands too near: he walks off a little
		else:
			var o := _before(me, 0.62 + run * run / (2.0 * BRAKE) + (0.2 if kept > 0.0 else 0.0), d)      # somebody stands in his way: round him, on the side that is nearer and has room
			if o != Vector2.INF:
				var to := (o - me).normalized(); var r := to.orthogonal()
				if kept <= 0.0: hand = 1.0 if r.dot(d) > 0.05 else -1.0; if not _goes(me + r * hand * 0.5, me): hand = -hand
				kept = 0.8; barred = o; var side := r * hand      # he keeps to the side he has chosen
				if _goes(me + side * 0.45, me): d = (side - to * clampf(1.0 - me.distance_to(o), 0.0, 0.4)).normalized(); full = top * 0.75
				else:      # no way past: he waits, whoever idles there goes on, and in the end he turns back
					full = 0.0; d = to; stood += dt
					for f in others: if f != self and f.roads and f.aim == Vector2.INF and me.distance_to(Vector2(f.global_position.x, f.global_position.z)) < 1.2: f.wait = minf(f.wait, 0.0)
					if stood > 1.6: stood = 0.0; aim = Vector2.INF; wait = 0.0; given_up += 1; d = Vector2.ZERO
			else: stood = maxf(0.0, stood - dt)
			if d != Vector2.ZERO: course = (course.lerp(d, 1.0 - exp(-7.0 * dt))) if course.dot(d) > -0.7 else d; if course.length() > 0.2: d = course.normalized()      # he does not change his mind sixty times a second
			want = atan2(d.x, d.y) if d != Vector2.ZERO else facing
			kept -= dt
		eager = 10.0 if haste else 4.5
		if d != Vector2.ZERO: var e := absf(angle_difference(facing, want)); full *= clampf(cos(e) * 1.25 - 0.25, 0.0, 1.0) if run > 0.3 else clampf((0.75 - e) / 0.45, 0.0, 1.0)      # first he turns, then he goes
		if aim != Vector2.INF and not haste: full = minf(full, maxf(0.35, sqrt(2.0 * BRAKE * me.distance_to(aim))))
		run = move_toward(run, full, (START if full > run else BRAKE) * dt)
		if run > 0.01:
			var step := Vector2(sin(facing), cos(facing)) * run * dt; var q := me + step
			if not _goes(q, me): var n := roads.out(me); q = me + step - n * minf(step.dot(n), 0.0) + n * 0.004      # along the wall
			if not _goes(q, me) or _blocked(q, me): q = me; run = move_toward(run, 0.0, BRAKE * 2.0 * dt)
			else: global_position = Vector3(q.x, floor_.call(q.x, q.y), q.y)
			var went := q.distance_to(me); gone += went; pace = went / dt
			if d != Vector2.ZERO: lost = lost + dt if went < top * dt * 0.2 else maxf(0.0, lost - dt * 2.0)
		elif aim != Vector2.INF and d != Vector2.ZERO: lost += dt
		tried += dt      # to and fro on one spot and no nearer: he lets it be, stands a while, and goes another way
		if aim == Vector2.INF or me.distance_to(mark) > 0.7: mark = me; tried = 0.0
		if tried > 3.0 and close > 1.3: tried = 0.0; barred = me + Vector2(sin(facing), cos(facing)) if barred == Vector2.INF else barred; aim = Vector2.INF; wait = randf_range(1.5, 4.0); home = facing; given_up += 1
		if lost > 2.5: lost = 0.0; aim = Vector2.INF; wait = 0.0; given_up += 1      # it does not go on here: somewhere else
	elif beat and not (distance() < 1.3):
		wait -= dt
		if wait < 0:
			var to: Vector2 = beat[goal]; var d := to - me
			if d.length() < 0.15: goal = (goal + 1) % beat.size(); wait = 3.0 + 3.0 * absf(sin(global_position.x * 7.0 + goal)); home = facing
			else:
				want = atan2(d.x, d.y); pace = body.speed_of("walk") * clampf(d.length() * 2.0, 0.35, 1.0) * maxf(0.0, cos(angle_difference(facing, want))); var q := me + Vector2(sin(facing), cos(facing)) * pace * dt; global_position = Vector3(q.x, floor_.call(q.x, q.y), q.y)
	if talking or not roads: run = 0.0 if not roads else _stop(dt, me)
	if talking and roads: pace = run
	if chore and roads and not talking:      # who goes about and has a work: he does it where he stops, never while he walks
		var works := aim == Vector2.INF and run < 0.02 and _at_post(me) and crowd == Vector2.ZERO and not afraid
		if works != (body.held == chore): body.hold(chore if works else "", 0.35)
	crowd = Vector2.ZERO
	if roads and not talking: var by := _make_room() / dt; if by > pace: pace = minf(by, body.speed_of("walk") * 1.6)      # pushed: his legs go along
	var swift := (5.5 if eager > 5.0 else 3.0) * dt; facing += clampf(angle_difference(facing, want) * (1.0 - exp(-eager * dt)), -swift, swift); body.rotation.y = facing; body.pace = pace; eager = 4.5

## He takes a stride or two to come up to his pace and to stand still again: legs cannot do it sooner, and feet would slide over the ground.
const START := 1.7; const BRAKE := 3.2
var kept := 0.0; var hand := 1.0; var stood := 0.0; var patient := 5.0; var mark := Vector2.INF; var tried := 0.0; var course := Vector2.ZERO; var barred := Vector2.INF      # round somebody: how long yet on this side, which side, how long he has waited, and who it was
var run := 0.0; var eager := 4.5; var crowd := Vector2.ZERO
func _stop(dt: float, me: Vector2) -> float:      # spoken to while he walks: he comes to a stand
	var v := move_toward(run, 0.0, BRAKE * 1.6 * dt); var q := me + Vector2(sin(facing), cos(facing)) * v * dt
	if v < 0.01 or not _goes(q, me) or _blocked(q, me): return 0.0
	global_position = Vector3(q.x, floor_.call(q.x, q.y), q.y); return v
func _blocked(q: Vector2, me: Vector2) -> bool:      # he does not walk into whoever stands there, nor into Cai
	for o in others: if o != self and _near(o, q, me, 0.52): return true
	return hero is Hero and hero.visible and _near(hero, q, me, 0.52)
func _before(me: Vector2, l: float, d: Vector2) -> Vector2:      # who stands before him, not farther than l
	var best := Vector2.INF
	for o: Node3D in others + ([hero] if hero is Hero and hero.visible else []):
		if o == self: continue
		var a := Vector2(o.global_position.x, o.global_position.z) - me
		if a.length_squared() < l * l and a.dot(d) > 0.0 and absf(a.cross(d)) < (0.80 if kept > 0.0 else 0.52) and (best == Vector2.INF or a.length_squared() < (best - me).length_squared()): best = a + me
	return best
func _near(o: Node3D, q: Vector2, me: Vector2, l: float) -> bool:
	var a := Vector2(o.global_position.x, o.global_position.z); var d := a.distance_squared_to(q); return d < l * l and d < a.distance_squared_to(me)

func _make_room() -> float:   # nobody stands in another: whoever is free to go gives way
	if body.held != "" and body.held_k > 0.3: return 0.0      # who is at work or talking stays where he is; the others go round him
	var me := Vector2(global_position.x, global_position.z); var s := Vector2.ZERO
	for o: Folk in others:
		if o == self or absf(o.global_position.x - me.x) > 0.7 or absf(o.global_position.z - me.y) > 0.7: continue
		var d := me - Vector2(o.global_position.x, o.global_position.z); var l := d.length(); if l < 0.62: var u := d / l if l > 0.01 else Vector2.RIGHT.rotated(get_index()); crowd += u * float(l < 0.56); if l < 0.44: s += u * minf((0.44 - l) * 0.5, 0.012)
	if herd: for b in herd.all:
		if absf(b.at.x - me.x) > 2.6 or absf(b.at.y - me.y) > 2.6: continue
		var d := me - Herd.spine(b, me); var l := d.length(); var full := b.r + 0.36; if l < full: s += (d / l if l > 0.01 else Vector2.RIGHT) * (full - l) * 0.6
	if herd: for o in herd.big:
		if o.dead: continue
		var d: Vector2 = me - o.flat(); var l := d.length(); var full: float = o.wide + 0.36; if l < full: s += (d / l if l > 0.01 else Vector2.RIGHT) * (full - l) * 0.6
	crowd = crowd.normalized(); if s == Vector2.ZERO: return 0.0
	s = s.limit_length(0.05)
	for q: Vector2 in [me + s, me + s.rotated(1.2), me + s.rotated(-1.2)]: if _goes(q, me): global_position = Vector3(q.x, floor_.call(q.x, q.y), q.y); return q.distance_to(me)
	return 0.0
var near_was := false
