class_name Foe
extends Node3D
## A monster that lives on the map: strolls, notices Cai, comes near enough for one of its three skills, strikes, is hurt, falls and leaves something behind.

signal fallen(who: Foe)
const RANGE := {"rend": 1.5, "shield": 1.5, "bash": 1.5, "twice": 1.5, "drain": 1.55, "cleave": 1.9, "scythe": 2.3, "hunger": 2.7, "lance": 2.6, "sonic": 2.4, "howl": 2.3, "bulwark": 1.8, "flare": 4.0, "rush": 5.0, "leap": 5.0, "charge": 5.5, "swoop": 5.5, "feather": 4.5, "trample": 5.0}
static var peace := false                      # nobody attacks: for pictures and tests
const SEES := 5.6; const AT_ONCE := 2; const T := Spells.T
var body: Actor; var kind := ""; var clan := 0; var king := false; var hero: Hero; var hp := 50.0; var top := 50.0; var home := Vector2.ZERO; var facing := 0.0; var skills := []; var turn_ := 0; var cool := 1.5; var stun := 0.0; var spell: Spells; var goal := Vector2.ZERO; var idle := 0.0; var awake := false; var dead := false; var leapt := []; var open_: Callable; var bar := MeshInstance3D.new(); var late := 1.0; var tag := Label3D.new(); var push := Vector2.ZERO; var rng := RandomNumberGenerator.new(); var strength := 9.0; var throne := 0; var rage := 0; var tall := 1.4; var slow := 0.0; var back := 50.0

static func make(kind_: String, clan_: int, at: Vector2, hero_: Hero, open: Callable, king_ := 0) -> Foe:
	var f := Foe.new(); f.kind = kind_; f.clan = clan_; f.hero = hero_; f.open_ = open; f.home = at; f.goal = at; f.throne = king_; f.king = king_ > 0; f.body = Cast.beast(kind_, clan_); f.add_child(f.body); f.position = Vector3(at.x, Land.floor_at(at.x, at.y), at.y); f.rng.seed = hash([kind_, clan_, at]); f.facing = f.rng.randf() * TAU; f.skills = Spells.skills_of(kind_, clan_)
	f.top = (44.0 + 5.0 * clan_) * (6.0 if f.king else 1.0); f.hp = f.top; f.strength = (9.0 + clan_ * 0.6) * (1.35 if f.king else 1.0); if f.king: f.body.scale = Vector3.ONE * 1.4
	f.tall = float(f.body.body.meta.get("tall", 1.4)) * f.body.size * (1.4 if f.king else 1.0); return f

func _ready() -> void:
	add_to_group("prey"); var q := QuadMesh.new(); q.size = Vector2(1.5 if king else 0.85, 0.12 if king else 0.085); bar.mesh = q; var m := ShaderMaterial.new(); m.shader = load("res://shaders/bar.gdshader"); m.render_priority = 40; bar.material_override = m; bar.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; bar.position.y = tall + 0.38; add_child(bar)
	tag.text = Cast.beast_name(kind, clan); tag.font_size = 40; tag.pixel_size = 0.0031; tag.outline_size = 10; tag.modulate = Color(Spells.CLANS[clan]).lightened(0.35); tag.billboard = BaseMaterial3D.BILLBOARD_ENABLED; tag.no_depth_test = true; tag.render_priority = 41; tag.outline_render_priority = 40; tag.position.y = tall + 0.58; add_child(tag); _bar(0.0)

func flat() -> Vector2: return Vector2(global_position.x, global_position.z)
func gap() -> float: return flat().distance_to(Vector2(hero.global_position.x, hero.global_position.z))

func _bar(dt: float) -> void:
	late = move_toward(late, hp / top, dt * 0.5); bar.visible = awake and not dead; tag.visible = bar.visible and (king or gap() < 5.0)
	if bar.visible: bar.material_override.set_shader_parameter("share", hp / top); bar.material_override.set_shader_parameter("late", late)

func _physics_process(dt: float) -> void: think(dt)
func think(dt: float) -> void:
	_bar(dt)
	if dead:
		back -= dt; if back < 0 and gap() > 9.0: _return()
		return
	cool -= dt; stun -= dt; slow -= dt; var d := gap(); var pace := 0.0
	if push.length() > 0.05: _shift(push * dt * 6.0); push = push.lerp(Vector2.ZERO, 1.0 - exp(-9.0 * dt))
	if leapt: _leaping()
	elif stun > 0: pass
	elif is_instance_valid(spell) and spell.age < T + (Spells.W - T if spell.name.begins_with("king") else 0.0) + 0.35: facing = lerp_angle(facing, atan2(spell.p.x - global_position.x, spell.p.z - global_position.z), 1.0 - exp(-9.0 * dt))
	else:
		if awake and (hero.down or d > SEES * 1.7 or flat().distance_to(home) > 13.0): awake = false; goal = home; hp = top
		elif not awake and not peace and d < SEES and not hero.down and flat().distance_to(home) < 9.0: awake = true; cool = maxf(cool, 0.5)
		if awake: pace = _hunt(d, dt)
		else:
			idle -= dt; var to := goal - flat()
			if idle < 0 and to.length() < 0.3:
				goal = home + Vector2.from_angle(rng.randf() * TAU) * rng.randf_range(0.5, 2.2); idle = rng.randf_range(2.0, 5.0)
				if not open_.call(goal): goal = home
			elif to.length() >= 0.3 and idle < 1.0: pace = _go(goal, body.speed_of("walk"), dt)
	body.pace = pace; body.rotation.y = facing; global_position.y = lerpf(global_position.y, Land.floor_at(global_position.x, global_position.z), 1.0 - exp(-14.0 * dt)) if leapt.is_empty() else global_position.y

func _hunt(d: float, dt: float) -> float:
	var h := Vector2(hero.global_position.x, hero.global_position.z); var s: String = skills[turn_ % skills.size()]; var reach: float = RANGE.get(s, 6.2)
	if d < reach and cool <= 0:
		if king or _busy() < AT_ONCE: _let_go(s); return 0.0
		cool = 0.4      # the others wait their turn
	var near := minf(reach * 0.8, 5.0) if cool < 0.8 else (1.7 if RANGE.has(s) and RANGE[s] < 3.0 else 3.6)
	if d > near: return _go(h, body.speed_of("run" if d > 3.0 and body.player.has_animation("run") else "walk") * (0.55 if slow > 0 else 1.0), dt)
	if d < near * 0.55 and near > 3.0: return _go(flat() + (flat() - h).normalized() * 2.0, body.speed_of("walk"), dt)
	facing = lerp_angle(facing, atan2(h.x - global_position.x, h.y - global_position.z), 1.0 - exp(-6.0 * dt)); return 0.0

func _busy() -> int: return get_tree().get_nodes_in_group("prey").filter(func(f): return f is Foe and f != self and is_instance_valid(f.spell) and f.spell.age < T + 0.4).size()

func _go(to: Vector2, v: float, dt: float) -> float:      # round what stands in the way
	var d := (to - flat()).normalized()
	for f in get_tree().get_nodes_in_group("prey"):      # they keep a little room between them
		if f == self or f.get("dead"): continue
		var o: Vector2 = flat() - Vector2(f.global_position.x, f.global_position.z); if o.length() < 1.1: d = (d + o.normalized() * (1.1 - o.length()) * 2.0).normalized()
	for k: float in [0.0, 0.6, -0.6, 1.2, -1.2, 1.9, -1.9]:
		var e := d.rotated(k); if open_.call(flat() + e * 0.45): facing = lerp_angle(facing, atan2(e.x, e.y), 1.0 - exp(-8.0 * dt)); var go := Vector2(sin(facing), cos(facing)) * v * dt * maxf(0.2, cos(angle_difference(facing, atan2(e.x, e.y)))); _shift(go); return v
	return 0.0
func _shift(by: Vector2) -> void: var q := flat() + by; if open_.call(q): global_position.x = q.x; global_position.z = q.y

func _let_go(s: String) -> void:      # it gathers itself and strikes at where he stands now
	turn_ += 1; var great := king and turn_ % 3 == 0; cool = rng.randf_range(2.4, 3.6) + (1.2 if great else 0.0); var at := hero.global_position
	spell = Spells.king(Spells.THRONES[throne - 1][(turn_ / 3) % 2], global_position, at) if great else Spells.mob(s, global_position, at, Color(Spells.CLANS[clan]), self); if great: spell.name = "king"
	_send(spell, great); var w := Spells.W if great else T; var a := "howl" if body.player.has_animation("howl") and (great or s == "howl") else "attack1" if turn_ % 2 else "attack2"; if not body.player.has_animation(a): a = "attack1"
	body.play(a, clampf(body.mark_of(a) / w, 0.35, 1.8)); facing = atan2(at.x - global_position.x, at.z - global_position.z)
	if great: return
	var m := global_position; var to := at.lerp(m, clampf(0.8 / maxf(m.distance_to(at), 0.8), 0, 1))
	match s:
		"rush", "leap", "charge", "swoop", "feather", "trample": leapt = [m, to, T, {"charge": 0.395, "trample": 0.43}.get(s, 0.32), {"leap": 1.5, "swoop": 0.9}.get(s, 0.0)]
		"blink": leapt = [m, spell.pt(at, 49), T + 0.12, 0.02, 0.0]
		"shade": leapt = [m, at + Vector3(sin(spell.aim), 0, -cos(spell.aim)) * 81 * Fx.PX, T + 0.12, 0.02, 0.0]
		"kite": leapt = [m, m + (m - at).normalized() * 0.9, T, 0.25, 0.0]

func _leaping() -> void:
	if not is_instance_valid(spell): leapt = []; return
	var t: float = spell.age - leapt[2]; body.visible = not (leapt[3] < 0.05 and absf(t) < 0.10)
	if t < 0: return
	var x := clampf(t / float(leapt[3]), 0, 1); var q: Vector3 = (leapt[0] as Vector3).lerp(leapt[1], x); var f := Vector2(q.x, q.z)
	if open_.call(f) or x >= 1.0 and Hero.dry(f): global_position = Vector3(q.x, Land.floor_at(q.x, q.z) + float(leapt[4]) * sin(PI * x), q.z)
	if x >= 1.0 and t > 0.1: leapt = []; body.visible = true

func _send(s: Spells, great := false) -> void: s.prey = [hero]; s.hurt = strength * (1.3 if great else 1.0); s.great = great; s.add_to_group("evil"); get_parent().add_child(s)

func suffer(n: float, from: Vector3, b := {}) -> void:
	if dead: return
	awake = not peace; var front := absf(angle_difference(facing, atan2(from.x - global_position.x, from.z - global_position.z))) < 0.9; if kind == "linh_khien" and front: n *= 0.65
	hp -= n; body.flash = 1.0; Number.show_(get_parent(), global_position + Vector3(0, tall + 0.1, 0), n, b.get("n", 1.0) > 1.4 or n > 28); push = (flat() - Vector2(from.x, from.z)).normalized() * float(b.get("push", 0.2)) * (0.25 if king else 1.0)
	if b.get("slow", false): slow = 1.5
	if b.get("n", 1.0) > 1.4 and not king:      # the bell: it forgets what it was about to do
		stun = 0.44; leapt = []; body.visible = true
		if is_instance_valid(spell) and spell.age < T: spell.queue_free()
	if not (is_instance_valid(spell) and spell.age < T) and not king: body.play("hit")
	if hp <= 0: _fall()
	elif king and hp / top < [0.66, 0.33, -1.0][rage]: rage += 1; cool = maxf(cool, 1.6); var s := Spells.counter(throne, global_position, hero.global_position); _send(s, true)

func _fall() -> void:
	hp = 0; dead = true; back = 50.0; leapt = []; body.visible = true; remove_from_group("prey"); if is_instance_valid(spell) and spell.age < T: spell.queue_free()
	body.die(true); if clan == 3: _send(Spells.clan(3, global_position, global_position))
	fallen.emit(self)

func _return() -> void: dead = false; hp = top; late = 1.0; rage = 0; awake = false; body.rise(); global_position = Vector3(home.x, Land.floor_at(home.x, home.y), home.y); add_to_group("prey")
