class_name Herd
extends Node3D
## The creatures of one map: sets them out, lets them stroll, hunt, strike and fall. They go round things, keep out of deep water and camps, and do not tread on each other.
## Which kinds live on which map stands in maps/quai.json.

signal count_changed(n: int)
signal fell(who: Beast)          ## for whoever wants to lay down what it leaves
const RING := 9   # so many may press upon him at once (a horse counts for two); the others stand around and wait for their turn
const SIGHT := 7.0; const LOSE := 13.0; const CALL := 4.5       # how far they see him; when they let him go; how far they call each other
var play := {}; var guard := false; var ring := RING   # play: the numbers of this chapter while somebody plays (quai.json, choi); empty: a crowd set out to try the game's strength
var way := Way.new(); var world: Node3D; var hero: Hero; var folk := []; var all: Array[Beast] = []; var tick := 0; var fallen := 0; var blows := 0; var hits := 0; var made := 0; var live := true; var big := []; var reach: PackedInt32Array
var maps := [PackedInt32Array(), PackedInt32Array(), PackedInt32Array()]; var fresh := [[], [], []]; var job := -1; var turn := 0; var asked := 0.0   # ways to the hero for: small ones, big ones, those who fly
const SMALL := 0.50; var need := [0.42, 0.60, 0.50]   # the room their ways keep: as much as the widest of those who use them, or he would be led into a gap he does not fit

func begin(world_: Node3D, solids: Node, folk_: Array) -> void:
	world = world_; hero = world.hero; folk = folk_; way.build(solids, _homes()); for y in world.smithy.yards: way.bar(y.poly)      # behind the wall of a yard they are not even seen
	hero.collision_mask &= ~2; reach = way.spread(Vector2(world.plan.exit[0], world.plan.exit[1]), 0.36)   # from the way out: the way in may lie inside a camp

## Where people live nothing of this kind comes in: circles [middle, radius]. No creature is set out there or steps in, and whoever hunts him lets him go as soon as he stands inside.
## One round the camp, and a small one round each who lives apart.
var refuge := []; var open := false      # open: no such place (tests that fight beside the camp)
func settle() -> void:
	town = null; refuge.clear(); if open: return
	var left: Array = folk.map(func(f): return Vector2(f.position.x, f.position.z))
	while left:
		var c: Vector2 = left[0]; var near: Array = left.filter(func(p): return p.distance_to(c) < 8.0); var mid := Vector2.ZERO
		for p in near: mid += p / near.size()
		var r := 0.0; for p in near: r = maxf(r, p.distance_to(mid))
		r = clampf(r + 2.4, 3.4 if near.size() == 1 else 5.5, 9.0)
		for o in big: r = minf(r, maxf(mid.distance_to(o.home) - o.wide - 4.0, 2.4))      # a king keeps the ground he fights on
		refuge.append([mid, r]); left = left.filter(func(p): return not p in near)
## The land as it is to those who live here: they do not leave the safe places.
var town: Way
func home_land(all_: Way) -> Way:
	if refuge.is_empty(): return all_
	if town == null: town = all_.within(refuge.map(func(q): return [q[0], q[1] - 0.2]), func(p): return world.smithy.holds(p, 0.2))
	return town
func safe(p: Vector2, more := 0.0) -> bool:
	for q in refuge: if p.distance_squared_to(q[0]) < (q[1] + more) * (q[1] + more): return true
	return world != null and world.smithy.holds(p, -more)
func _into(a: Vector2, b: Vector2, more: float) -> bool:      # from a to b: deeper into such a circle
	for q in refuge: var d := b.distance_to(q[0]); if d < q[1] + more and d < a.distance_to(q[0]): return true
	return false
func outside(p: Vector2, r: float) -> Vector2:      # the free place outside that is nearest to p
	if not safe(p, r): return p
	for k in 600:
		var q := p + Vector2.from_angle(k * 2.39996) * (1.0 + k * 0.03); if not safe(q, r) and way.room(q) > r + 0.1 and reach[way.cell(q)] < Way.FAR and Land.deck(q.x, q.y) < -9: return q
	return p

func _homes() -> Array:   # where the people of the camp stand, and the ways they stroll
	var out := []
	for f: Folk in folk:
		if f.roads: continue      # whoever goes about has no home: they step aside for him (_apart)
		var p := Vector2(f.position.x, f.position.z); var r := 2.6; for q in world.trail: r = minf(r, p.distance_to(q) - 0.75)      # but the way through the map stays open to all
		out.append([p, maxf(r, 0.4)])
	return out

## How much too little room a body has here when it looks that way: the worse of its breast and its back; 0 and below: enough.
func _lack(p: Vector2, turn: float, r: float, long: float, fly: bool) -> float:
	if long == 0.0: return r - way.room(p, fly)
	var d := Vector2(sin(turn), cos(turn)) * long; return r - minf(way.room(p + d, fly), way.room(p - d, fly))

## The point of its back that is nearest to p. Wolves and horses are as long as they look: whoever touches their breast or their back touches them.
static func spine(b: Beast, p: Vector2) -> Vector2: return b.at if b.long == 0.0 else b.at + b.look * clampf((p - b.at).dot(b.look), -b.long, b.long)
static func between(b: Beast, o: Beast) -> Vector2:   # from the nearest point of the other's back to the nearest of this one's; seen from the other it is the same way, turned round, so that the two are never pushed to the same side
	var d := b.at - o.at
	if b.long == 0.0 and o.long == 0.0: return d
	if o.long == 0.0: return spine(b, o.at) - o.at
	if b.long == 0.0: return b.at - spine(o, b.at)
	if d.length_squared() > (b.long + o.long + 2.0) * (b.long + o.long + 2.0): return d
	var cr := b.look.cross(o.look)
	if absf(cr) > 0.001 and absf(d.cross(o.look) / cr) <= b.long and absf(d.cross(b.look) / cr) <= o.long: return (d.normalized() if d.length_squared() > 0.0001 else (b.look - o.look).normalized()) * 0.02   # they lie across each other
	var best := Vector2(99, 0)
	for s: float in [1.0, -1.0]:
		var x := b.at + b.look * b.long * s; var q := x - spine(o, x); if q.length_squared() < best.length_squared(): best = q
		x = o.at + o.look * o.long * s; q = spine(b, x) - x; if q.length_squared() < best.length_squared(): best = q
	return best

func _turn_for(p: Vector2, r: float, long: float, fly: bool, first: float, me: Beast = null) -> float:   # a direction in which a long body fits here, if it can be without touching another; INF: none
	var good := INF
	for i in 12:
		var t := first + i * PI / 12.0; if _lack(p, t, r, long, fly) >= (0.0 if long == 0.0 else -0.05): continue
		if me == null or long == 0.0: return t
		me.look = Vector2(sin(t), cos(t)); good = t if good == INF else good
		if all.all(func(o: Beast): return o == me or absf(o.at.x - p.x) > 3.2 or between(me, o).length() > r + o.r + 0.06): return t
	return good

## Whom their blows can reach: Cai, and the friend who goes with him as long as he stands.
func friend() -> Ally: return world.ally if is_instance_valid(world.ally) and world.ally.up() else null
func marks() -> Array: var a := friend(); return [hero, a] if a else [hero]
var bold: Beast; var bold_in := 6.0      # now and then one of them, never more, turns on the friend for a moment
func _picks(dt: float) -> void:
	bold_in -= dt; if bold_in > 0: return
	var a := friend(); if is_instance_valid(bold) or a == null: bold = null; bold_in = randf_range(5.0, 9.0); return
	for b in all: if b.mood == "hunt" and b.at.distance_to(a.flat()) < 2.6 and (bold == null or b.at.distance_to(a.flat()) < bold.at.distance_to(a.flat())): bold = b
	bold_in = 2.0
func _aims(b: Beast, _d: float) -> Node3D:      # they want Cai; the friend draws those he called, and the bold one
	var a := friend(); if a == null or b.taunt <= 0 and b != bold: return hero
	return a if b.at.distance_to(a.flat()) < (9.0 if b.taunt > 0 else 3.5) and way.straight(b.at, a.flat(), 0.12, b.fly) else hero

func here() -> Vector2: return Vector2(hero.global_position.x, hero.global_position.z)

## The families of this map: for each place a kind and its clans. quai.json: {"vung": {"1": {"loai": [five kinds], "toc": [two clans]}, ...}}
static func families(land: int, stage: int, places: int) -> Array:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://maps/quai.json")); var q: Dictionary = d.vung[str(clampi(land, 1, 10))]; var out := []; var kinds := Cast.KINDS.keys(); var first := ((land - 1) * 10 + stage - 1) * 2
	for i in places:
		if i % 5 == 4: var n: int = first + (i / 5) % 2; out.append([kinds[n % 12], [n % 11]])   # strangers passing through: over the hundred maps all 132 are met
		else: out.append([q.loai[(i + stage + i / 5) % q.loai.size()], [q.toc[0], q.toc[0], q.toc[1], (stage + land + i) % 11]])
	return out

## A hidden map may name its own kinds ("loai"): a den of wolves holds wolves.
func _kin(land: int, stage_: int, places: int) -> Array:
	var out := families(land, stage_, places); var own: Array = world.plan.get("loai", [])
	if own: for i in out.size(): out[i] = [own[i % own.size()], out[i][1]]
	return out

## As it is played: packs of one kind each, away from where he comes in, and the elites beside what is worth guarding. n < 0: as many as quai.json says.
func people_it(n: int, places: Array, land: int, stage_: int) -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://maps/quai.json")).choi; play = d.chuong[str(clampi(land, 1, 10))].duplicate(); play.loai = d.loai; guard = not big.is_empty(); ring = maxi(0, int(play.cung_luc) - 1 + int(Grade.creature(Grade.PRESS, guard)))
	if n < 0: n = roundi(lerpf(play.so[0], play.so[1], clampf((stage_ - 1) / 8.0, 0.0, 1.0)) * (1.15 if world.ally else 1.0) * Grade.creature(Grade.MANY, guard))      # two of them: some more creatures
	play.chiefs = 0 if Rival.HOMES.has(world.key) else int(d.tinh_anh.get(str(stage_), 0)); fill(n, places, land, stage_)

## Where an elite stands: off the way through the map, with room for it, best beside a chest. It may be left alone by whoever does not want it.
func _throne(used: Array, wide: float, rng: RandomNumberGenerator) -> Vector2:
	var best := Vector2.INF; var most := -INF; var start := here(); var chests: Array = world.story.boxes.filter(func(b): return is_instance_valid(b) and not b.breaks()).map(func(b): return Vector2(b.to.x, b.to.z))
	for k in 900:
		var q := Vector2(way.x0 + rng.randf() * way.nx * Way.CELL, way.z0 + rng.randf() * way.nz * Way.CELL); if k < 450 and chests: q = chests[k % chests.size()] + Vector2.from_angle(rng.randf() * TAU) * rng.randf_range(1.4, 3.0)
		var room := way.room(q); if safe(q, wide + 0.5) or room < wide + 0.25 or reach[way.cell(q)] == Way.FAR or q.distance_to(start) < 10.0 or Land.deck(q.x, q.y) > -9 or used.any(func(u): return u.distance_to(q) < 8.0): continue
		var off := 9.0; for t in world.trail: off = minf(off, q.distance_to(t))
		var worth := minf(off, 6.0) * 2.0 + minf(room, 2.0) * 2.0 + (4.0 if chests.any(func(c): return c.distance_to(q) < 3.2) else 0.0); if worth > most: most = worth; best = q
	return best

## Sets out n creatures around the places the map keeps for them.
func fill(n: int, places: Array, land: int, stage_: int) -> void:
	settle(); clear_all(); stage = stage_; var rng := RandomNumberGenerator.new(); rng.seed = land * 100 + stage; var start := here(); var c := []
	for p in places: if not safe(Vector2(p[0], p[1]), 1.0): c.append(Vector2(p[0], p[1]))
	for k in 400:   # a boss map keeps four places only: more are looked for, far from each other
		if c.size() >= 10: break
		var p := Vector2(rng.randf_range(way.x0 + 1, way.x0 + way.nx * Way.CELL - 1), rng.randf_range(way.z0 + 1, way.z0 + way.nz * Way.CELL - 1)); if way.room(p) > 0.8 and not safe(p, 1.0) and reach[way.cell(p)] < Way.FAR and p.distance_to(start) > 7 and c.all(func(q): return q.distance_to(p) > 4.2 - k * 0.007): c.append(p)
	var fam := _kin(land, stage, c.size()); var bad := 0
	for a in OS.get_cmdline_user_args():   # for tests: only=ky_si,soi and another lot=7
		if a.begins_with("only="): var ks := a.substr(5).split(","); fam = range(c.size()).map(func(k): return [ks[k % ks.size()], fam[k][1]])
		if a.begins_with("lot="): rng.seed = int(a.substr(4))
	var seats := []; var guards := []
	if play:   # few places, a whole pack at each; no two packs close together, none where he comes in, none in the lair of a king or a side boss
		var lairs := big.map(func(o): return o.home); var chief_of: Array = fam.map(func(f): return f).filter(func(f): return Beast.has_elite(f[0])); if chief_of.is_empty(): chief_of = [["linh_xuong", fam[0][1]]]
		for k in int(play.chiefs): var q := _throne(lairs + seats, 0.95, rng); if q != Vector2.INF: seats.append(q); guards.append(chief_of[(k + stage) % chief_of.size()])
		var want := maxi(1, ceili(float(n) / float(play.bay))); var free: Array = c.filter(func(p): return p.distance_to(start) > 9.0); var chosen := []; var bar := lairs + seats
		for k in want:
			var best := Vector2.INF; var most := 3.0
			for t in 160 + free.size():
				var q: Vector2 = free[t] if t < free.size() else Vector2(way.x0 + rng.randf() * way.nx * Way.CELL, way.z0 + rng.randf() * way.nz * Way.CELL)
				if t >= free.size() and (way.room(q) < 0.9 or Land.deck(q.x, q.y) > -9) or reach[way.cell(q)] == Way.FAR or q.distance_to(start) < 9.0 or safe(q, 1.5): continue
				var off := 12.0; for o in chosen + bar: off = minf(off, q.distance_to(o))
				off += rng.randf() + (1.5 if t < free.size() else 0.0); if off > most: most = off; best = q
			if best != Vector2.INF: chosen.append(best)
		var ten := _kin(land, stage, 10)
		if chosen: c = chosen; fam = range(c.size()).map(func(k): return ten[k % 10])
		if chosen and c.size() in range(4, 10): fam[-2] = ten[4]; fam[-1] = ten[9]      # there are never ten packs: without this the second strangers never came, and 17 of the 132 were met nowhere
		n += guards.size()
	var chiefs := [] if play else range(c.size()).filter(func(k): return Beast.has_elite(fam[k][0])).slice(0, 1 if stage < 6 else 2)   # one elite on a map, two on the later ones, each at the head of its family
	var in_king := func(q: Vector2, r: float) -> bool: return big.any(func(o): return o.home.distance_to(q) < o.wide + r + 0.2)      # nobody is set out inside a king
	for i in n:
		var lord := i - (n - guards.size()); var g := i % c.size(); var middle: Vector2 = seats[lord] if lord >= 0 else c[g]; var kind: String = guards[lord][0] if lord >= 0 else fam[g][0]; var clans: Array = guards[lord][1] if lord >= 0 else fam[g][1]; var elite := i in chiefs or lord >= 0; var K := Beast.measures(kind, elite); var wide: float = K[0] + K[1] * 0.55; var p := Vector2.INF
		for t in 160:   # near its family first, then farther and farther
			var q: Vector2 = middle + Vector2.RIGHT.rotated(rng.randf() * TAU) * sqrt(rng.randf()) * (1.2 + t * 0.09); var here_ := reach[way.cell(q)]
			if safe(q, wide + 0.3) or way.room(q) < wide + 0.12 or here_ == Way.FAR or q.distance_to(start) < 6.0 - t * 0.02 or Land.deck(q.x, q.y) > -9 or in_king.call(q, wide): continue
			if all.all(func(b: Beast): return b.at.distance_to(q) > (b.wide + wide + 0.25 if b.long * K[1] == 0.0 else b.r + b.long + (K[0] + K[1]) * 1.12)) and _turn_for(q, K[0] * 1.12, K[1] * 1.12, K[2], 0.0) < INF: p = q; break
		if p == Vector2.INF:   # full around there: the first free place anywhere, and if the map holds no more of this size, one of the small ones comes instead
			for small in ["", "hon_lanh"]:
				if small and p == Vector2.INF: kind = small; elite = false; K = Beast.KIN[kind]; wide = K[0] + K[1] * 0.55
				for t in 900:
					if p != Vector2.INF: break
					var q := Vector2(way.x0 + rng.randf() * way.nx * Way.CELL, way.z0 + rng.randf() * way.nz * Way.CELL)
					if not safe(q, wide + 0.3) and way.room(q) >= wide + 0.10 and reach[way.cell(q)] < Way.FAR and q.distance_to(start) > 5.0 and Land.deck(q.x, q.y) < -9 and not in_king.call(q, wide) and all.all(func(b: Beast): return b.at.distance_to(q) > (b.wide + wide + 0.12 if b.long * K[1] == 0.0 else b.r + b.long + (K[0] + K[1]) * 1.12)) and _turn_for(q, K[0] * 1.12, K[1] * 1.12, K[2], 0.0) < INF: p = q
		if p == Vector2.INF: bad += 1; continue
		var b := Beast.make(kind, clans[(i / c.size()) % clans.size()], p, elite); all.append(b); b.name = "%s%s_%02d_%d" % ["ta_" if elite else "", b.kind, b.clan, i]; add_child(b); b.y = _floor(b, p); var t := _turn_for(p, b.r, b.long, b.fly, b.facing, b); if t < INF: b.facing = t; b.face_to = t; b.look = Vector2(sin(t), cos(t))
		b.position = Vector3(p.x, b.y, p.y); b.body.rotation.y = b.facing; _own(b); b.pack = g if lord < 0 else 100 + lord; _school(b)
	need = [0.42, 0.60, 0.50]; for b in all: var k := _sort(b); need[k] = maxf(need[k], b.r + 0.03)
	made = all.size(); fallen = 0; count_changed.emit(all.size()); if bad: print("creatures without room: ", bad)

func _school(b: Beast) -> void:   # how far it sees and hears, how much it bears and how hard it strikes in this chapter
	if play.is_empty(): return
	var q: Array = play.loai[b.kind]; var k: float = play.tam * (1.2 if b.elite else 1.0) * Grade.creature(Grade.SEES, guard); b.sees = q[0] * k; b.hears = q[1] * k; b.top *= float(play.mau) * Grade.of(b, Grade.LIFE, guard); b.life = b.top; b.harm *= float(play.don) * Grade.of(b, Grade.HARM, guard)

## When he goes bent low it hears him only close by, sees him half as far, and needs longer to be sure: he can creep past behind its back.
## Has it noticed him? It sees far before itself, and hears a little all around, half as far when he walks; and it needs a moment to be sure.
func _notices(b: Beast, p: Vector2, d: float, dt: float) -> bool:
	if hero.down or Spells.peace or safe(p): b.seen = 0.0; return false
	if play.is_empty(): return d < SIGHT * (0.5 if hero.low else 1.0) and way.room(p, true) > -0.5 and (d < 3.0 or way.straight(b.at, p, 0.1, true))
	var aware := d < b.hears * (1.0 if hero.speed > 3.2 or hero.strike >= 0 else 0.15 if hero.low else 0.5) or d < b.sees * (0.5 if hero.low else 1.0) and absf(angle_difference(b.facing, atan2(p.x - b.at.x, p.y - b.at.y))) < 1.15
	aware = aware and (d < 2.0 or way.straight(b.at, p, 0.1, true)); b.seen = b.seen + dt if aware else maxf(0.0, b.seen - dt * 0.5); return b.seen > (0.4 if not hero.low or d < 1.6 else 1.0)

func _own(b: Beast) -> void: b.died.connect(_fell); b.stung.connect(_stung); b.body.struck.connect(_strikes.bind(b))

## One more of them, here and now: for tests and for what calls helpers.
func add(kind: String, clan: int, p: Vector2) -> Beast:
	p = outside(p, Beast.KIN[kind][0] + 0.3) if Beast.KIN.has(kind) else p
	var b := Beast.make(kind, clan, p); all.append(b); add_child(b); b.y = _floor(b, p); b.position = Vector3(p.x, b.y, p.y); b.body.rotation.y = b.facing; _own(b); need[_sort(b)] = maxf(need[_sort(b)], b.r + 0.03); return b

func _sort(b: Beast) -> int: return 2 if b.fly else 1 if b.r > SMALL else 0

func clear_all() -> void:
	for b in all: b.queue_free()
	all.clear(); count_changed.emit(0)

func _floor(b: Beast, p: Vector2) -> float: return maxf(Land.floor_at(p.x, p.y), Land.WATER + 0.04) if b.fly else Land.floor_at(p.x, p.y)
func _fell(b: Beast) -> void: all.erase(b); fallen += 1; count_changed.emit(all.size()); fell.emit(b)
func _stung(b: Beast) -> void:
	hits += 1; if not Spells.peace: _cry(b, "")

func _cry(b: Beast, kind: String) -> void:   # it calls those who stand near: all, or only its own kind
	for o in all:
		if o.mood in ["rest", "stroll"] and not safe(here()) and (kind == "" or o.kind == kind) and o.at.distance_to(b.at) < CALL: o.mood = "hunt"

func _strikes(_move: String, b: Beast) -> void:   # the blow of claws or blade lands; what a skill does is told by the skill itself (Spells)
	if not b.plain: return
	b.plain = false; blows += 1; if not b.elite: Sound.at("vung-" + Sound.CLAWS.get(b.kind, "tay"), b.global_position)      # an elite has its own (stir.gd)
	var to := here() - b.at; var a := _aims(b, to.length())
	if a is Ally:
		if b.at.distance_to(a.flat()) < b.wide + 1.35 + b.away * 1.4: a.suffer(b.harm * 0.5, b.global_position)
		return
	if to.length() < b.wide + 1.35 + b.away * 1.4 and hero.dash <= 0: hero.suffer(b.harm * 0.5, b.global_position)

## Not all at once: how long nobody else may begin, and how many skills may be in the air. More and quicker towards the tenth map of a chapter.
const AT_ONCE := 2; var calm := 0.0; var stage := 1
func _may(b: Beast) -> bool: return calm <= 0 and b.stun <= 0 and not hero.down and not Spells.peace
func _attack(b: Beast, d: float, who: Node3D = hero) -> bool:
	if not _may(b): return false
	var busy := 0
	for o in all: busy += int(o.gathers())
	if busy < AT_ONCE and d < b.reaches(): b.let_go(who, marks() if who is Ally else [hero]); b.rest = randf_range(2.6, 4.4) * (1.0 if play.is_empty() else Grade.of(b, Grade.REST, guard)); blows += 1
	elif d < b.wide + 1.1 + b.away * 1.4: b.plain = true; b.body.play("attack1" if randf() < 0.6 else "attack2", randf_range(0.9, 1.1)); b.rest = randf_range(1.8, 3.4) * (1.0 if play.is_empty() else Grade.of(b, Grade.REST, guard))
	else: return false
	calm = lerpf(0.75, 0.45, (stage - 1) / 9.0); return true

# ---------------------------------------------------------------- the ways to the hero are looked for beside the game, one after the other
func _seek() -> void:
	if job >= 0:
		if not WorkerThreadPool.is_task_completed(job): return
		WorkerThreadPool.wait_for_task_completion(job); job = -1; maps[turn] = fresh[turn]; turn = (turn + 1) % 3
	if asked > 0: return
	asked = 0.12; var k := turn; var p := here(); var wide_: float = need[k]; job = WorkerThreadPool.add_task(func(): fresh[k] = way.spread(p, wide_, k == 2, 60))

func _exit_tree() -> void: if job >= 0: WorkerThreadPool.wait_for_task_completion(job)

func _physics_process(dt: float) -> void:
	if not live or all.is_empty() and big.is_empty(): return
	tick += 1; asked -= dt; calm -= dt; _picks(dt); _seek(); var p := here(); var near := {}
	for b in all:
		var k := Vector2i(floori(b.at.x / 2.2), floori(b.at.y / 2.2))
		if near.has(k): near[k].append(b)
		else: near[k] = [b]
	stand.clear()
	for f: Folk in folk: var w := f.global_position; stand.append(Vector2(w.x, w.z))
	for i in all.size():
		var b := all[i]
		if (tick + i) % 6 == 0: _think(b, p, 6 * dt)
		if b.crowd or (tick + i) % 3 == 0: _apart(b, near, p)
		_move(b, dt, p)
	if hero.dash <= 0 and not hero.sits: _hold_him(p)

var mind := Callable()      # for tests: somebody else thinks for them (brawl.gd)
func _think(b: Beast, p: Vector2, dt: float) -> void:
	if mind.is_valid(): mind.call(b, p, dt); return
	b.body.alert = 1.4 if b.mood == "hunt" else 1.0; var to := p - b.at; var d := to.length(); b.wait -= dt; b.rest -= dt; b.stun -= dt; b.slow -= dt; b.taunt -= dt; b.want = Vector2.ZERO; b.gap = d if b.mood == "hunt" else INF; if b.stun > 0 or b.leapt: return
	if (hero.down or safe(p)) and b.mood == "hunt": b.mood = "home"; b.wait = 5.0
	if b.mood == "rest" or b.mood == "stroll":
		if _notices(b, p, d, dt): b.mood = "hunt"; b.seen = 0.0; _cry(b, b.kind); b.alarm()
		elif b.mood == "rest":
			if b.wait < 0:
				var q := b.home + Vector2.RIGHT.rotated(randf() * TAU) * randf_range(1.0, 3.2); b.wait = randf_range(0.6, 1.4)
				if way.straight(b.at, q, b.r + 0.1, b.fly) and way.room(q, b.fly) > b.wide + 0.1: b.goal = q; b.mood = "stroll"; b.wait = 9.0
		else:
			var g := b.goal - b.at; if g.length() < 0.3 or b.wait < 0 or b.stuck > 0.8: b.mood = "rest"; b.wait = randf_range(1.5, 6.0); b.stuck = 0.0
			else: b.want = g.normalized() * b.walk * 0.9; b.face_to = atan2(g.x, g.y)
		return
	if b.mood == "home":
		var g := b.home - b.at; if g.length() < 1.6 or b.wait < 0 or b.stuck > 0.8: b.stuck = 0.0; b.mood = "rest"; b.wait = randf_range(1, 4); b.life = b.top if play else b.life; b.home = b.at if g.length() > 5 else b.home; return
		b.want = g.normalized() * b.run * 0.7; b.face_to = atan2(g.x, g.y); return
	if d > (LOSE if play.is_empty() else b.sees * 1.7) or play and b.at.distance_to(b.home) > 15.0: b.mood = "home"; b.wait = 5.0 if play.is_empty() else 12.0; return
	var who := _aims(b, d); if who is Ally: p = who.flat(); to = p - b.at; d = to.length(); b.gap = d
	if b.body.acting != "": b.face_to = atan2(to.x, to.y) if b.body.act_t < 0.25 and not b.gathers() else b.face_to; return   # in the middle of a blow it stands
	var sees := way.straight(b.at, p, 0.12, true); var close := b.wide + 0.95 if b.away == 0 else b.away + 1.0
	if sees and b.rest < 0 and d < 5.5 and d >= close and _attack(b, d, who): return   # some skills reach far
	if d < close and sees:
		b.face_to = atan2(to.x, to.y); b.stuck = 0.0
		if b.away > 0 and d < b.away - 1.6 and b.rest > 0.5: b.want = -to / maxf(d, 0.01) * b.run * 0.6   # archers and priests step back
		elif b.rest < 0 and absf(angle_difference(b.facing, b.face_to)) < 0.7: _attack(b, d, who)
		return
	var goal := p; var k := _sort(b)
	if not way.straight(b.at, p, b.r, b.fly): goal = way.lead(b.at, maps[k], b.r + 0.02, b.fly) if maps[k].size() else b.at
	var g := goal - b.at
	if g.length() < 0.15:   # no way to him: out of the corner first, then waits, then goes home
		if way.room(b.at, b.fly) < need[k] + 0.05: b.want = way.out(b.at, b.fly) * b.walk
		b.face_to = atan2(to.x, to.y); b.stuck += dt; if b.stuck > 3.0: b.mood = "home"; b.wait = 4.0; b.stuck = 0.0
		return
	g = g.normalized(); b.want = g * b.run; b.face_to = atan2(g.x, g.y)
	if b.stuck > 0.7:   # it does not get on: back to where there is more room, to one side; and after the third time it lets him be for a while
		b.tries += 1; b.stuck = 0.0; b.loose = 0.6; b.side = (way.out(b.at, b.fly) + g.orthogonal() * (1.0 if randf() < 0.5 else -1.0) - g * 0.3).normalized()
		if b.tries > 3: b.tries = 0; b.mood = "home"; b.wait = 4.0
	if b.loose > 0: b.loose -= dt; b.want = b.side * b.walk
	elif went_on(b): b.tries = 0
	if d > 5.0: return
	var before := 0
	for o in all:   # someone is already in front: it stands behind, or steps round, instead of pushing
		if o == b or o.gap > d: continue
		before += 1 if o.long == 0 else 2
		if before > ring and d < 4.4: b.want = -to / maxf(d, 0.01) * b.walk * 0.7 if d < 3.4 else Vector2.ZERO; b.face_to = atan2(to.x, to.y); b.stuck = 0.0; break
		if absf(o.at.x - b.at.x) > 3.0 or absf(o.at.y - b.at.y) > 3.0: continue
		var q := between(o, b); var l := q.length()
		if l < o.r + b.r + 0.25 and q.dot(g) > 0.6 * l: b.want = g.orthogonal() * (1.0 if b.get_index() % 2 else -1.0) * b.walk * 0.7 if randf() < 0.3 else Vector2.ZERO; b.face_to = atan2(to.x, to.y); break

## Would b, standing at q, come deeper into anybody than it is now?
func clear_of_others(b: Beast, q: Vector2) -> bool:
	var was := b.at
	for o in all:
		if o == b or absf(o.at.x - q.x) > 3.0 or absf(o.at.y - q.y) > 3.0: continue
		var full := (b.r + o.r) * 0.85; b.at = was; var before: float = between(b, o).length(); b.at = q; var then: float = between(b, o).length(); b.at = was
		if then < full and then < before: return false
	if hero and hero.dash <= 0:   # nor through him
		var h := Vector2(hero.global_position.x, hero.global_position.z); b.at = was; var before := spine(b, h).distance_to(h); b.at = q; var then := spine(b, h).distance_to(h); b.at = was
		if then < (b.r + 0.34) * 0.85 and then < before: return false
	return true

## Whoever stands too close is moved aside at once, half each, and goes no farther into the other. b.fix: this step's way out; b.crowd: it touches someone, so it is looked at in every step.
var stand := PackedVector2Array()      # where the people are in this step
func _apart(b: Beast, near: Dictionary, p: Vector2) -> void:
	var c := Vector2i(floori(b.at.x / 2.2), floori(b.at.y / 2.2)); var s := Vector2.ZERO; b.crowd = false; b.by.clear()
	var far := 2 if b.long > 0 else 1      # a long body touches from farther than one field away
	for j in range(-far, far + 1): for i in range(-far, far + 1):
		var there: Variant = near.get(c + Vector2i(i, j)); if there == null: continue
		for o: Beast in there:
			var span := b.r + o.r + b.long + o.long + 0.65; if o == b or b.at.distance_squared_to(o.at) > span * span: continue      # most are too far off for their backs to matter
			var q := between(b, o); var l := q.length(); var full := b.r + o.r + 0.04
			if b.long > 0 and l < full + 0.6: b.by.append(o)
			if l > full + 0.12: continue
			var off := q / l if l > 0.001 else (b.at - o.at).normalized() if b.at.distance_squared_to(o.at) > 0.0001 else Vector2.RIGHT.rotated(b.get_index()); b.crowd = true
			if l < full: s += off * (full - l) * 0.5
			if l < full * 0.7 and b.long > 0 and (o.long == 0 or b.at.distance_squared_to(p) >= o.at.distance_squared_to(p) or o.jam > 0.3): b.back = 0.35; b.back_to = b.look * (1.0 if (b.at - o.at).dot(b.look) >= 0 else -1.0) * (-1.0 if fmod(b.jam, 0.5) > 0.25 else 1.0)   # something behind it: it tries the other way, and then the other one draws back too
			var into := -b.want.dot(off); if into > 0: b.want += off * into
			into = -b.v.dot(off); if into > 0: b.v += off * into
	if hero.dash <= 0:
		var q := spine(b, p) - p; var l := q.length(); var full := b.r + 0.34
		if l < full + 0.10:
			var off := q / maxf(l, 0.01); s += off * maxf(full - l, 0.0) * 0.6; b.crowd = true; b.push += off * maxf(0.0, Vector2(hero.velocity.x, hero.velocity.z).dot(off)) * 0.08   # he can press his way through
	for v in stand:   # nobody is trodden on: a creature makes room for the people, whether they go about or stand
		if absf(v.x - b.at.x) > 2.5 or absf(v.y - b.at.y) > 2.5: continue
		var q := spine(b, v) - v; var l := q.length(); var full := b.r + 0.42
		if l < full: var off := q / maxf(l, 0.01); s += off * (full - l); b.crowd = true; b.want += off * maxf(0.0, -b.want.dot(off)); b.v += off * maxf(0.0, -b.v.dot(off)); b.push += off * maxf(0.0, -b.push.dot(off))
	var pal := friend()
	if pal and absf(pal.global_position.x - b.at.x) < 2.5 and absf(pal.global_position.z - b.at.y) < 2.5:
		var v := pal.flat(); var q := spine(b, v) - v; var l := q.length(); var full := b.r + 0.34; if l < full: var off := q / maxf(l, 0.01); s += off * (full - l) * 0.6; b.crowd = true
	for o in big:   # a king makes room for himself
		if o.dead: continue
		var q: Vector2 = spine(b, o.flat()) - o.flat(); var l: float = q.length(); var full: float = b.r + o.wide; if l < full: s += q / maxf(l, 0.01) * (full - l) * 0.6; b.crowd = true
	b.fix = s.limit_length(0.10)

func went_on(b: Beast) -> bool: return b.lazy > b.run * 0.5

func _hold_him(p: Vector2) -> void:   # he does not walk through them; and as no body of theirs pushes him, they cannot press him into a rock
	var s := Vector2.ZERO; var pressed := false
	for b in all:
		if absf(b.at.x - p.x) > 2.6 or absf(b.at.y - p.y) > 2.6: continue
		var q := p - spine(b, p); var l := q.length(); var full := b.r + 0.27; if l < full: s += q / maxf(l, 0.01) * (full - l)
	for o in big:
		var q: Vector2 = p - o.flat(); var l: float = q.length(); if not o.dead and l < o.wide + 0.27: s += q / maxf(l, 0.01) * (o.wide + 0.27 - l); pressed = true
	if s == Vector2.ZERO: return
	s = s.limit_length(0.09); var room_ := minf(0.30, way.room(p) - 0.001)
	for a: float in ([0.0, 1.1, -1.1, 1.9, -1.9] if pressed else [0.0]):   # a boss drives him into a corner: then out along the wall
		var q := p + s.rotated(a); if way.room(q) > room_ and Hero.dry(q): hero.move_and_collide(Vector3(q.x - p.x, 0, q.y - p.y)); return

func _turn(b: Beast, dt: float) -> void:   # a long body does not swing its back into a rock: it waits until there is room to turn
	var t := lerp_angle(b.facing, b.face_to, 1.0 - exp((-9.0 if b.long == 0 else -5.0) * dt))
	if b.long > 0 and absf(angle_difference(b.facing, t)) > 0.0005:
		var l := _lack(b.at, t, b.r, b.long, b.fly); if l > 0 and l > _lack(b.at, b.facing, b.r, b.long, b.fly): return
		if b.by:
			var look := Vector2(sin(t), cos(t)); var was := b.look
			for o in b.by:
				if not is_instance_valid(o): continue
				var before := between(b, o).length(); b.look = look; var after := between(b, o).length(); b.look = was
				if after < b.r + o.r and after < before: return
	b.facing = t; b.look = Vector2(sin(t), cos(t)); if b.long > 0: b.shape.rotation.y = t

func _move(b: Beast, dt: float, _p: Vector2) -> void:
	if b.leapt and b.leaping(self): _turn(b, dt); b.body.turn_to(b.facing, dt); return
	if b.back > 0: b.back -= dt; b.want = b.back_to * 2.2; b.v = b.want   # two long ones lie across each other: this one draws itself out lengthwise, the way that is always open
	else: b.v = b.v.move_toward(b.want * (0.55 if b.slow > 0 else 1.0) * Air.help(b.want), 14.0 * dt); _turn(b, dt)
	b.body.turn_to(b.facing, dt)
	if b.long > 0 and not b.fly and b.body.thrift < 2 and (tick + b.get_index()) % 6 == 0: var e := b.look * b.long; b.body.slope = clampf(-atan2(Land.floor_at(b.at.x + e.x, b.at.y + e.y) - Land.floor_at(b.at.x - e.x, b.at.y - e.y), 2.0 * b.long), -0.45, 0.45)      # four legs lie along the hill
	if b.v.length_squared() < 0.0004 and b.push.length_squared() < 0.0004 and b.fix == Vector2.ZERO:
		b.body.pace = 0.0; b.push = Vector2.ZERO
		if absf(b.global_position.y - b.y) > 0.01: b.global_position.y = lerpf(b.global_position.y, b.y, 1.0 - exp(-18.0 * dt))   # its leap was cut off: it comes down, even if it goes nowhere
		return
	var old := b.at; var q := _clear(b, old + (b.v + b.push) * dt + b.fix); b.push *= exp(-11.0 * dt); b.fix = Vector2.ZERO
	var had := maxf(_lack(old, b.facing, b.r, b.long, b.fly), 0.03)
	if not _stands(b, q, had):   # along the wall instead of into it; if that does not go either, it stays
		var n := way.out(old, b.fly); var go := b.v + b.push; q = _clear(b, old + (go - n * minf(go.dot(n), 0.0)) * dt)
		if not _stands(b, q, had) and b.long > 0 and b.crowd: q = _clear(b, old + b.look * (0.05 if (go + b.push).dot(b.look) >= 0 else -0.05))   # between a wall and another it can still go forwards or back
		if not _stands(b, q, had): q = old; b.v *= 0.5
	b.at = q; var went := (q - old).length() / dt; b.lazy = lerpf(b.lazy, went if b.want != Vector2.ZERO else minf(went, 0.4), 1.0 - exp(-10.0 * dt)); b.body.pace = b.lazy if b.lazy > 0.12 else 0.0
	if b.back > 0: b.jam = b.jam + dt if went < 0.6 else b.jam
	else: b.jam = maxf(0.0, b.jam - dt)
	if b.want != Vector2.ZERO: b.stuck = b.stuck + dt if went < b.want.length() * 0.15 else maxf(0.0, b.stuck - dt)
	var y := _floor(b, q); if b.fly: y = maxf(y, _floor(b, q + (q - old) * (0.22 / dt)))   # whoever flies rises before the bank comes
	b.y = lerpf(b.y, y, 1.0 - exp((-30.0 if y > b.y else -18.0) * dt)); if b.fly: b.y = maxf(b.y, _floor(b, q) - 0.12)   # thrown against a bank, it goes up with the bank and not into it
	b.global_position = Vector3(q.x, b.y, q.y)

func _clear(b: Beast, q: Vector2) -> Vector2:   # out of whatever it touches, with its breast and its back
	var d := b.look * b.long
	for n in 2:
		for s: float in ([1.0, -1.0] if b.long > 0 else [0.0]):
			var e := q + d * s; var lack := b.r + 0.04 - way.room(e, b.fly)
			if lack > 0: q += way.out(e, b.fly) * minf(lack, 0.12)
	return q

func _stands(b: Beast, q: Vector2, had: float) -> bool: return (refuge.is_empty() or not _into(b.at, q, b.r)) and _lack(q, b.facing, b.r, b.long, b.fly) <= had + 0.00001 and (b.fly or Land.open(q.x, q.y))
