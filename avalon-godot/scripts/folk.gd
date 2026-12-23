class_name Folk
extends AnimatableBody3D
## Someone who lives in a camp: works or strolls, turns to whoever comes near, and talks.

const NEAR := 2.4
var body: Actor; var who := ""; var lines := []; var at := 0; var home := 0.0; var facing := 0.0; var chore := ""; var beat := []; var goal := 0; var wait := 0.0; var talking := false; var hero: Node3D; var floor_: Callable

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

func _physics_process(dt: float) -> void:
	var near := distance() < NEAR; var want := home; var pace := 0.0; var me := Vector2(global_position.x, global_position.z)
	if near != near_was: near_was = near; if not talking: body.look_to((hero.body if hero is Hero else hero) if near else null, 0.8)
	if talking: want = atan2(hero.global_position.x - me.x, hero.global_position.z - me.y)
	elif beat and not (distance() < 1.3):
		wait -= dt
		if wait < 0:
			var to: Vector2 = beat[goal]; var d := to - me
			if d.length() < 0.15: goal = (goal + 1) % beat.size(); wait = 3.0 + 3.0 * absf(sin(global_position.x * 7.0 + goal)); home = facing
			else:
				want = atan2(d.x, d.y); pace = body.speed_of("walk") * clampf(d.length() * 2.0, 0.35, 1.0) * maxf(0.0, cos(angle_difference(facing, want))); var q := me + Vector2(sin(facing), cos(facing)) * pace * dt; global_position = Vector3(q.x, floor_.call(q.x, q.y), q.y)
	facing = lerp_angle(facing, want, 1.0 - exp(-4.5 * dt)); body.rotation.y = facing; body.pace = pace
var near_was := false
