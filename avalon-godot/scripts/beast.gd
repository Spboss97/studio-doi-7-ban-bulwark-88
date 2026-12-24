class_name Beast
extends AnimatableBody3D
## One creature on the map: its body (Actor) and what it is about to do. All of them are moved together by Herd.
## In group "quai" for those who count them, in group "prey" for the hero's blows (suffer). hurt(blows, from) wounds it by so many blows, died tells when it falls.
## It knows the three or four skills of its kind and clan (Spells.skills_of); Herd says whose turn it is.

signal died(who: Beast)
signal stung(who: Beast)
# kind -> radius, half the length of its back (long bodies are two circles), flies, keeps this far from the hero, blows it bears
const KIN := {"soi": [0.36, 0.50, false, 0.0, 3], "linh_khien": [0.46, 0.0, false, 0.0, 5], "cung_gai": [0.42, 0.0, false, 5.0, 3], "hon_lanh": [0.42, 0.0, true, 0.0, 3], "tu_si_suong": [0.46, 0.0, false, 4.4, 4], "qua_sat": [0.62, 0.0, true, 0.0, 2],
	"linh_xuong": [0.44, 0.0, false, 0.0, 4], "coc_dam": [0.58, 0.0, false, 0.0, 5], "doi_do": [0.55, 0.0, true, 0.0, 2], "ky_si": [0.50, 0.95, false, 0.0, 7], "dom_lua": [0.42, 0.0, true, 4.0, 2], "nhen_dem": [0.72, 0.0, false, 0.0, 4]}
# the elite of a kind, sculpted by itself (nhan-vat/ta_KIND): how wide, how long. It lives four times as long, strikes harder and has the skill of its kind's elite first.
const TA := {"soi": [0.60, 0.85], "linh_xuong": [0.60, 0.0], "nhen_dem": [0.60, 0.80], "hon_lanh": [0.60, 0.0], "qua_sat": [0.75, 0.0], "coc_dam": [1.05, 0.0], "doi_do": [0.70, 0.0], "dom_lua": [0.65, 0.0], "linh_khien": [0.75, 0.0], "cung_gai": [0.65, 0.0], "tu_si_suong": [0.75, 0.0], "ky_si": [0.65, 1.20]}
static func has_elite(k: String) -> bool: return TA.has(k) and ResourceLoader.exists("res://nhan-vat/ta_%s.res" % k)
static func measures(k: String, elite_: bool) -> Array: return TA[k] + KIN[k].slice(2) if elite_ else KIN[k]
var sore := 0; var ills := Ills.new(); var marks: Array[Sprite3D] = []; var elite := false; var pack := -1; var sees := 0.0; var hears := 0.0; var seen := 0.0; var taunt := 0.0; var jam := 0.0   # taunt: so long it must go for the friend who called it; jam: how long it has tried to draw back in vain
# how fine its mesh stays (Actor.LOD for the hero and the people): at the camp's distance no triangle need be smaller than a dot or two of the picture; coming nearer brings the fine mesh back
const FINE := {"soi": 0.215, "linh_khien": 0.321, "cung_gai": 0.319, "hon_lanh": 0.212, "tu_si_suong": 0.394, "qua_sat": 0.25, "linh_xuong": 0.354, "coc_dam": 0.394, "doi_do": 0.259, "ky_si": 0.239, "dom_lua": 0.353, "nhen_dem": 0.246}
var body: Actor; var kind := ""; var clan := 0; var r := 0.4; var long := 0.0; var fly := false; var away := 0.0
var at := Vector2.ZERO; var v := Vector2.ZERO; var want := Vector2.ZERO; var home := Vector2.ZERO; var facing := 0.0; var look := Vector2.DOWN; var fix := Vector2.ZERO; var crowd := false; var tries := 0; var loose := 0.0; var gap := INF; var by: Array[Beast] = []; var back := 0.0; var back_to := Vector2.ZERO; var side := Vector2.ZERO; var face_to := 0.0; var mood := "rest"; var wait := 0.0; var rest := 0.0; var goal := Vector2.ZERO; var stuck := 0.0; var push := Vector2.ZERO; var walk := 1.3; var run := 3.0; var wide := 0.4; var lazy := 0.0; var y := 0.0
var shape := CollisionShape3D.new()
var life := 50.0; var top := 50.0; var late := 1.0; var harm := 9.0; var skills := []; var turn_ := 0; var spell: Spells; var leapt := []; var stun := 0.0; var slow := 0.0; var plain := false; var tall := 1.4; var bar: MeshInstance3D; static var sheet: QuadMesh

static func make(kind_: String, clan_: int, p: Vector2, elite_ := false) -> Beast:
	var b := Beast.new(); var K := measures(kind_, elite_); b.kind = kind_; b.clan = clan_; b.elite = elite_; b.body = Actor.make("ta_" + kind_, clan_) if elite_ else Cast.beast(kind_, clan_); var s := b.body.size; b.r = K[0] * s; b.long = K[1] * s; b.fly = K[2]; b.away = K[3]; b.wide = b.r + b.long * 0.55; b.walk = b.body.speed_of("walk"); b.run = clampf(b.body.speed_of("run") * 0.75, 1.7, 4.3)
	b.at = p; b.home = p; b.goal = p; b.facing = randf() * TAU; b.face_to = b.facing; b.look = Vector2(sin(b.facing), cos(b.facing)); b.wait = randf_range(0.0, 5.0); b.sync_to_physics = false; b.collision_layer = 2; b.collision_mask = 0; b.name = "%s_%02d" % [kind_, clan_]; b.add_to_group("quai"); b.add_to_group("prey"); b.skills = Spells.skills_of(kind_, clan_); b.top = (26.0 + 3.0 * clan_) * (0.4 + 0.15 * float(K[4])); b.life = b.top; b.harm = 7.0 + clan_ * 0.5; b.tall = float(b.body.body.meta.get("tall", 1.4)) * s; b.add_child(b.body); b.body.steady(); b.body.skin.lod_bias = FINE[kind_]
	if b.body.kit: b.body.kit.lod_bias = FINE[kind_]
	if b.long > 0: var bx := BoxShape3D.new(); bx.size = Vector3(b.r * 1.7, 1.8, (b.long + b.r * 0.8) * 2); b.shape.shape = bx; b.shape.rotation.y = b.facing   # as long as it looks: nobody walks through its back
	else: var cy := CylinderShape3D.new(); cy.radius = b.r; cy.height = 1.8; b.shape.shape = cy
	if elite_: b.top *= 4.0; b.life = b.top; b.harm *= 1.6; b.skills.erase(Spells.ELITE[kind_]); b.skills.push_front(Spells.ELITE[kind_])
	Stir.of(b)
	b.shape.position.y = 0.9; b.add_child(b.shape); return b

func called() -> String: return ("Tinh anh · " if elite else "") + Cast.beast_name(kind, clan)

func hurt(blows := 1, from := Vector2.INF) -> void: suffer(top * blows / float(KIN[kind][4]), Vector3(from.x, 0, from.y) if from != Vector2.INF else Vector3.INF)

## A blow, a shot or the bell has reached it: n is what it loses, b tells how hard it is thrown back, whether it is slowed, whether it forgets what it was about to do.
func suffer(n: float, from: Vector3, b := {}) -> void:
	if mood == "dead": return
	var p := Vector2(from.x, from.z); var bell: bool = b.get("n", 1.0) > 1.4
	if from.is_finite():
		if kind == "linh_khien" and absf(angle_difference(facing, atan2(p.x - at.x, p.y - at.y))) < 0.9: n *= 0.65
		push += (at - p).normalized() * minf(12.0 * float(b.get("push", 0.25)), 7.0) * (1.0 if long == 0.0 else 0.45) * (0.4 if elite else 1.0)
	if ills.has("giap"): n *= 1.15
	ills.after(b, n, 0.3)
	life -= n; stung.emit(self); if life > 0 and Time.get_ticks_msec() > sore: sore = Time.get_ticks_msec() + 500; Sound.at("dau-" + Sound.voice(self), global_position)      # not at every cut
	if from.is_finite(): body.jolt(from, clampf(n / maxf(top, 1.0) * 4.0, 0.35, 1.3) * (0.5 if elite else 1.0))
	body.flash = 1.0; Number.show_(get_parent(), global_position + Vector3(0, tall + 0.1, 0), n, bell or n > 28)
	if b.get("slow", false): slow = 1.5; ills.put("cham", 1.5)
	if bell: stun = 0.5; ills.put("choang", 0.5); leapt = []; body.visible = true; forget()
	if life <= 0: _fall(); return
	if not Spells.peace: mood = "hunt"
	if not gathers(): body.play("hit")
	_bar_now()

func _bar_now() -> void: if bar == null: _bar()
func gathers() -> bool: return is_instance_valid(spell) and spell.age < Spells.T
func forget() -> void: if gathers(): spell.queue_free()

func _bar() -> void:   # how much life it has left: shown from its first wound on
	if sheet == null: sheet = QuadMesh.new(); sheet.size = Vector2(0.85, 0.085)
	bar = MeshInstance3D.new(); bar.mesh = sheet; var m := ShaderMaterial.new(); m.shader = load("res://shaders/bar.gdshader"); m.render_priority = 40; bar.material_override = m; bar.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; bar.position.y = tall + 0.38; bar.visibility_range_end = 22.0; add_child(bar)

func _process(dt: float) -> void:
	if bar == null: return
	if mood != "dead":
		life -= ills.step(dt)
		if life <= 0: _fall(); return
	_mark()
	late = move_toward(late, life / top, dt * 0.5); bar.material_override.set_shader_parameter("share", life / top); bar.material_override.set_shader_parameter("late", late)

func _mark() -> void:   # small signs above its life: what clings to it
	var ids: Array = ills.on.keys().slice(0, 4) if mood != "dead" else []
	while marks.size() < ids.size(): var m := Sprite3D.new(); m.pixel_size = 0.0029; m.billboard = BaseMaterial3D.BILLBOARD_ENABLED; m.no_depth_test = true; m.render_priority = 41; m.shaded = false; m.visibility_range_end = 22.0; add_child(m); marks.append(m)
	for i in marks.size():
		marks[i].visible = i < ids.size(); if not marks[i].visible: continue
		marks[i].texture = Ills.icon(ids[i]); marks[i].offset = Vector2((i - (ids.size() - 1) * 0.5) * 104.0, 0); marks[i].position = Vector3(0, tall + 0.62, 0)

func _fall() -> void:
	Sound.at("chet-" + Sound.voice(self), global_position, 2.0 if elite else 0.0); Voice.cry(self, kind, "chet", tall + 0.6)
	mood = "dead"; ills.clear(); _mark(); want = Vector2.ZERO; leapt = []; body.visible = true; forget(); if bar: bar.visible = false
	shape.set_deferred("disabled", true); remove_from_group("quai"); remove_from_group("prey"); body.die(); died.emit(self)
	await get_tree().create_timer(body.player.get_animation("die").length + 2.1).timeout; queue_free()

## The place on its back that is nearest to p, a little towards him: where a blow finds it.
func near_to(p: Vector3) -> Vector3:
	var q := Vector2(p.x, p.z); var s := at if long == 0.0 else at + look * clampf((q - at).dot(look), -long, long); s += (q - s).limit_length(r * 0.5); return Vector3(s.x, global_position.y, s.y)

## It has become aware of him: a mark over its head for a moment.
func alarm() -> void:
	if sees == 0.0: return      # one of a crowd set out for a test
	Sound.at("keu-" + Sound.voice(self), global_position, 2.0 if elite else 0.0); Voice.cry(self, kind, "thay", tall + 1.1)
	var l := Label3D.new(); l.text = "!"; l.font_size = 110; l.pixel_size = 0.0055; l.outline_size = 22; l.modulate = Color("ffc23a"); l.outline_modulate = Color(0.12, 0.03, 0.0, 0.95); l.billboard = BaseMaterial3D.BILLBOARD_ENABLED; l.no_depth_test = true; l.render_priority = 60; l.outline_render_priority = 59; l.position.y = tall + 0.45; add_child(l)
	var t := l.create_tween(); t.tween_property(l, "position:y", tall + 0.75, 0.18).set_trans(Tween.TRANS_BACK); t.tween_interval(0.55); t.tween_property(l, "modulate:a", 0.0, 0.25); t.tween_callback(l.queue_free)

## From how far it can use the skill whose turn it is.
func reaches() -> float: return maxf(Spells.RANGE.get(skills[turn_ % skills.size()], 6.2), wide + 0.95)

## It gathers itself for the skill whose turn it is and strikes at where he stands now.
func let_go(hero: Node3D, all_ := []) -> void:      # hero: whom it aims at; all_: whom it may hit
	var s: String = skills[turn_ % skills.size()]; turn_ += 1; plain = false; if elite or turn_ % 3 == 1: Sound.at("keu-" + Sound.voice(self), global_position); Voice.cry(self, kind, "danh", tall + 1.1)
	var to := hero.global_position; spell = Spells.mob(s, global_position, to, Color(Spells.CLANS[clan]), self); spell.prey = all_ if all_ else [hero]; spell.hurt = harm; spell.add_to_group("evil"); if elite: spell.sign("t_" + s)
	hero.get_parent().add_child(spell)
	var a := "howl" if (s == "howl" or elite and s == Spells.ELITE[kind]) and body.player.has_animation("howl") else "attack1" if turn_ % 2 else "attack2"; body.play(a, clampf(body.mark_of(a) / Spells.T, 0.35, 1.8)); face_to = atan2(to.x - at.x, to.z - at.y); leapt = Spells.leap_of(s, global_position, to, spell, wide + 0.45)

## Some skills carry it to him, away from him, or through the shadow. True: it is on its way, nothing else moves it.
func leaping(herd: Node) -> bool:
	if leapt.is_empty(): return false
	if not is_instance_valid(spell): leapt = []; body.visible = true; return false
	var t: float = spell.age - leapt[2]; body.visible = not (leapt[3] < 0.05 and absf(t) < 0.10)
	if t < 0: return false
	var x := clampf(t / float(leapt[3]), 0, 1); var q3: Vector3 = (leapt[0] as Vector3).lerp(leapt[1], x); var q := Vector2(q3.x, q3.z)
	if herd._stands(self, q, 0.03) and (float(leapt[4]) > 0.5 or float(leapt[3]) < 0.05 or herd.clear_of_others(self, q)): at = q   # through the air over the others, on the ground only as far as nobody stands in the way
	y = herd._floor(self, at); global_position = Vector3(at.x, y + float(leapt[4]) * sin(PI * x), at.y); v = Vector2.ZERO; push = Vector2.ZERO; fix = Vector2.ZERO
	if x >= 1.0 and t > 0.1: leapt = []; body.visible = true
	return true
