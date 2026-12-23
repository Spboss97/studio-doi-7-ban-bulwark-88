class_name Repose
extends Node3D
## Where Cai can sit down: on the ground by every camp fire, on the benches of a map, and on the chairs that are set out in the safe place (by the people; where nobody lives, by the way in).
## Key E (or V) sits him down and stands him up again; so does walking, a blow, a leap, or being hit. Animations that last: sit_ground (by the fire) and sit_seat (on a chair or bench, SEAT high).
## A seat is offered only when Cai's body has the animation for it.

const REACH := 1.5; const WARM := 2.5; const RING := 1.45      # RING: so far from the middle of the fire he sits
const SEAT := 0.44; const CHAIRS := 3
var world: Node3D; var ask := Label.new(); var seats := []; var fires := []; var near := {}; var always := false      # seats: {at, turn, front, kind}; always: a test, also without the animation

func begin(w: Node3D, ui: CanvasLayer) -> void:
	world = w; world.layer[4].add_child(self); ask.visible = false; ui.add_child(ask); world.hero.home_ = self
	ask.add_theme_font_size_override("font_size", 22); ask.add_theme_color_override("font_color", Color("ffd9a0")); ask.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8)); ask.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	for f in world.fires: if f[0] == "campfire": fires.append(Vector2(f[1].x, f[1].z))
	for q in world.plan.things: if q[0] == "bench": _bench(q)
	for q in world.plan.things:      # what the joiner made to sit on (joinery.gd)
		if q[0] == "bench": continue
		for s in Joinery.SEATS.get(q[0], []): var turn := deg_to_rad(q[3]) if q.size() > 3 and q[3] != null else 0.0; var k: float = q[4] if q.size() > 4 and q[4] is float else 1.0; var o := Vector3(s[0], 0, s[1]).rotated(Vector3.UP, turn) * k; _seat(Vector2(q[1] + o.x, q[2] + o.z), turn + s[2], "chair" if q[0] in ["stool", "wood_chair", "settle"] else "bench")
	if seats.size() < 6 and not world.plan.has("hidden") and world.castle.is_empty(): _chairs()

func _bench(q: Array) -> void:      # two places on it; he looks to the fire, or to the side with more room
	var c := Vector2(q[1], q[2]); var turn := deg_to_rad(q[3]) if q.size() > 3 and q[3] != null else 0.0; var ahead := Vector2(sin(turn), cos(turn)); var side := Vector2(cos(turn), -sin(turn)); var way: Way = world.herd.way
	var one: float = way.room(c + ahead * 0.8); var two: float = way.room(c - ahead * 0.8)
	for f: Vector2 in fires: if f.distance_to(c) < 4.0: one += (f - c).dot(ahead)
	if two > one: ahead = -ahead; turn += PI
	for s in [-0.36, 0.36]: _seat(c + side * s, turn, "bench")

func _seat(p: Vector2, turn: float, kind: String) -> void:
	for d in [0.0, 0.5, -0.5, 1.0, -1.0, 1.57, -1.57, 2.1, -2.1, 2.6, -2.6, PI]:      # where he stands when he gets up: before it if he can, else beside or behind it (a bench at a table)
		var f := p + Vector2(sin(turn + d), cos(turn + d)) * (0.72 if absf(d) < 1.6 else 0.85)
		if absf(d) > 1.6 and world.walked[world.roads.cell(f)] == Way.FAR: continue
		if world.roads.room(f) > 0.30 and Hero.dry(f): seats.append({"at": p, "turn": turn, "front": f, "kind": kind}); return

## Chairs stand round the fire if there is one, else near the people: on free ground beside the way, never where they would shut it, or hide a chest or a door.
func _chairs() -> void:
	var way: Way = world.herd.way; var r := RandomNumberGenerator.new(); r.seed = hash(world.key + "ghe"); var start := Vector2(world.plan.start[0], world.plan.start[1])
	var hub: Vector2 = fires[0] if fires else Vector2(world.folk[0].position.x, world.folk[0].position.z) if world.folk else start
	var shun: Array = world.hidden.doors.map(func(d): return [d.front, 1.6]) + world.story.boxes.map(func(b): return [Vector2(b.to.x, b.to.z), 1.4]) + world.story.laid.map(func(q): return [Vector2(q[1], q[2]), 1.4]) + world.folk.map(func(f): return [Vector2(f.position.x, f.position.z), 1.0]) + [[start, 1.5], [Vector2(world.plan.exit[0], world.plan.exit[1]), 2.0]] + fires.map(func(f): return [f, 1.5])
	var mat: ShaderMaterial = world.sm("thing", {"mossy": 0.15}); var made := []
	for k in 900:
		if made.size() >= CHAIRS: break
		var p := hub + Vector2.from_angle(r.randf() * TAU) * r.randf_range(1.6, 2.6 + k * 0.006)
		if way.room(p) < 0.55 or world.walked[way.cell(p)] == Way.FAR or Land.deck(p.x, p.y) > -9 or Land.depth(p.x, p.y) > -0.05 or not Hero.dry(p) or absf(Land.h(p.x + 0.3, p.y) - Land.h(p.x - 0.3, p.y)) > 0.10 or absf(Land.h(p.x, p.y + 0.3) - Land.h(p.x, p.y - 0.3)) > 0.10 or world.off(p) < 0.9 or made.any(func(o): return p.distance_to(o) < 1.1) or shun.any(func(q): return p.distance_to(q[0]) < q[1]): continue
		if world.folk.any(func(f): return f.beat.any(func(b): return p.distance_to(b) < 0.8)): continue
		var to := hub - p; var turn := atan2(to.x, to.y) if fires else clampf(angle_difference(0.0, atan2(to.x, to.y)), -1.2, 1.2); var front := p + Vector2(sin(turn), cos(turn)) * 0.72
		if way.room(front) < 0.4 or not _leaves_open(p): continue
		made.append(p); var q := MeshInstance3D.new(); q.mesh = Props.chair(hash(world.key) % 97 + made.size()).mesh(mat); q.position = Vector3(p.x, Land.h(p.x, p.y), p.y); q.rotation.y = turn; add_child(q)
		world.solid(Vector3(p.x, 0, p.y), turn, Vector2(0.44, 0.44)); _seat(p, turn, "chair")

func _leaves_open(p: Vector2) -> bool:      # everything he could walk to before he still can; then both grids know of the chair
	var r: Way = world.roads; var land := r.land.duplicate(); var air := r.air.duplicate(); var a := Vector2(world.plan.start[0], world.plan.start[1]); var goals: Array = [Vector2(world.plan.exit[0], world.plan.exit[1])] + world.hidden.doors.map(func(d): return d.front) + seats.map(func(s): return s.front)
	r.block(p, 0.24); var far := r.spread(a, 0.34)
	for g: Vector2 in goals: if far[r.cell(g)] == Way.FAR and world.walked[r.cell(g)] != Way.FAR: r.land = land; r.air = air; return false
	world.herd.way.block(p, 0.24); return true

func _process(_dt: float) -> void:
	if world == null: return
	var hero: Hero = world.hero; near = {}
	if not hero.sits and not hero.down and not hero.busy and hero.strike < 0 and not world.herd.all.any(func(b): return b.mood == "hunt"): near = _nearest(world.herd.here())
	ask.visible = near.size() > 0 and world.hint.visible and world.layer[4].visible and world.near_one == null and world.partner == null and world.story.near == null
	if ask.visible: ask.text = "E · " + {"fire": "Ngồi bên lửa", "chair": "Ngồi xuống ghế", "bench": "Ngồi xuống ghế gỗ"}[near.kind]; ask.position = world.cam.unproject_position(Vector3(near.at.x, Land.h(near.at.x, near.at.y) + 1.0, near.at.y)) - Vector2(ask.size.x / 2, ask.size.y)

func _nearest(h: Vector2) -> Dictionary:
	var body: Actor = world.hero.body; var best := REACH; var got := {}
	if always or world.hero.seated or body.player.has_animation("sit_seat"):
		for s in seats: if minf(h.distance_to(s.at), h.distance_to(s.front)) < best: best = minf(h.distance_to(s.at), h.distance_to(s.front)); got = s
	if got or not (always or body.player.has_animation("sit_ground")): return got
	for f: Vector2 in fires:
		if h.distance_to(f) > WARM: continue
		for i in 13:      # as near as can be to where he stands
			var a := (h - f).angle() + ceilf(i / 2.0) * 0.4 * (1 if i % 2 else -1); var p := f + Vector2.from_angle(a) * RING
			if world.roads.room(p) > 0.30 and Hero.dry(p) and seats.all(func(s): return s.at.distance_to(p) > 0.6): return {"at": p, "turn": atan2(f.x - p.x, f.y - p.y), "front": p, "kind": "fire"}
	return {}

func use() -> void:      # key V
	var hero: Hero = world.hero
	if hero.sits: hero.stand()
	elif near: hero.sit(near)
