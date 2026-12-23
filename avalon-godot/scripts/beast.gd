class_name Beast
extends AnimatableBody3D
## One creature on the map: its body (Actor) and what it is about to do. All of them are moved together by Herd.
## In group "quai". hurt(blows, from) wounds it, died tells when it falls.

signal died(who: Beast)
# kind -> radius, half the length of its back (long bodies are two circles), flies, keeps this far from the hero, blows it bears
const KIN := {"soi": [0.36, 0.50, false, 0.0, 3], "linh_khien": [0.46, 0.0, false, 0.0, 5], "cung_gai": [0.42, 0.0, false, 5.0, 3], "hon_lanh": [0.42, 0.0, true, 0.0, 3], "tu_si_suong": [0.46, 0.0, false, 4.4, 4], "qua_sat": [0.62, 0.0, true, 0.0, 2],
	"linh_xuong": [0.44, 0.0, false, 0.0, 4], "coc_dam": [0.58, 0.0, false, 0.0, 5], "doi_do": [0.55, 0.0, true, 0.0, 2], "ky_si": [0.50, 0.95, false, 0.0, 7], "dom_lua": [0.42, 0.0, true, 4.0, 2], "nhen_dem": [0.72, 0.0, false, 0.0, 4]}
# how fine its mesh stays (Actor.LOD for the hero and the people): at the camp's distance no triangle need be smaller than a dot or two of the picture; coming nearer brings the fine mesh back
const FINE := {"soi": 0.215, "linh_khien": 0.321, "cung_gai": 0.319, "hon_lanh": 0.212, "tu_si_suong": 0.394, "qua_sat": 0.25, "linh_xuong": 0.354, "coc_dam": 0.394, "doi_do": 0.259, "ky_si": 0.239, "dom_lua": 0.353, "nhen_dem": 0.246}
var body: Actor; var kind := ""; var clan := 0; var r := 0.4; var long := 0.0; var fly := false; var away := 0.0; var hp := 3
var at := Vector2.ZERO; var v := Vector2.ZERO; var want := Vector2.ZERO; var home := Vector2.ZERO; var facing := 0.0; var look := Vector2.DOWN; var fix := Vector2.ZERO; var crowd := false; var tries := 0; var loose := 0.0; var gap := INF; var by: Array[Beast] = []; var back := 0.0; var back_to := Vector2.ZERO; var side := Vector2.ZERO; var face_to := 0.0; var mood := "rest"; var wait := 0.0; var rest := 0.0; var goal := Vector2.ZERO; var stuck := 0.0; var push := Vector2.ZERO; var walk := 1.3; var run := 3.0; var wide := 0.4; var lazy := 0.0; var y := 0.0
var shape := CollisionShape3D.new()

static func make(kind_: String, clan_: int, p: Vector2) -> Beast:
	var b := Beast.new(); var K: Array = KIN[kind_]; b.kind = kind_; b.clan = clan_; b.body = Cast.beast(kind_, clan_); var s := b.body.size; b.r = K[0] * s; b.long = K[1] * s; b.fly = K[2]; b.away = K[3]; b.hp = K[4]; b.wide = b.r + b.long * 0.55; b.walk = b.body.speed_of("walk"); b.run = clampf(b.body.speed_of("run") * 0.75, 1.7, 4.3)
	b.at = p; b.home = p; b.goal = p; b.facing = randf() * TAU; b.face_to = b.facing; b.look = Vector2(sin(b.facing), cos(b.facing)); b.wait = randf_range(0.0, 5.0); b.sync_to_physics = false; b.collision_layer = 2; b.collision_mask = 0; b.name = "%s_%02d" % [kind_, clan_]; b.add_to_group("quai"); b.add_child(b.body); b.body.steady(); b.body.skin.lod_bias = FINE[kind_]
	if b.body.kit: b.body.kit.lod_bias = FINE[kind_]
	if b.long > 0: var bx := BoxShape3D.new(); bx.size = Vector3(b.r * 1.7, 1.8, (b.long + b.r * 0.8) * 2); b.shape.shape = bx; b.shape.rotation.y = b.facing   # as long as it looks: nobody walks through its back
	else: var cy := CylinderShape3D.new(); cy.radius = b.r; cy.height = 1.8; b.shape.shape = cy
	b.shape.position.y = 0.9; b.add_child(b.shape); return b

func called() -> String: return Cast.beast_name(kind, clan)

func hurt(blows := 1, from := Vector2.INF) -> void:
	if mood == "dead": return
	hp -= blows; mood = "hunt"; if from != Vector2.INF: push += (at - from).normalized() * (3.2 if long == 0.0 else 1.4)
	if hp > 0: body.hurt(); return
	mood = "dead"; want = Vector2.ZERO; shape.set_deferred("disabled", true); remove_from_group("quai"); body.die(); died.emit(self)
	await get_tree().create_timer(body.player.get_animation("die").length + 2.1).timeout; queue_free()
