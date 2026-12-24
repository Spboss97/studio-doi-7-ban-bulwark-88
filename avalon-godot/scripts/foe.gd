class_name Foe
extends Node3D
## The king of a chapter: he guards the last bell of the land. Three skills of his kind, two great spells that nobody else knows, and an answer at two thirds and at one third of his life.
## His own body is nhan-vat/trum_01.res to trum_10.res; as long as there is none, a large one of his kin stands in for him.

signal rises(f)
signal fallen(who: Foe)
const NAMES := ["Hươu Gác Mộ", "Lão Lái Đò", "Hiệp Sĩ Đá", "Mãng Xà Hồ Sâu", "Viện Trưởng Đỏ", "Nữ Vương Sương", "Thợ Rèn Sấm", "Kỵ Sĩ Quạ", "Rồng Tro", "Vua Không Tên", "Kẻ Gác Cổng"]
const STAND_IN := [["soi", 3], ["tu_si_suong", 4], ["ky_si", 10], ["coc_dam", 8], ["tu_si_suong", 6], ["hon_lanh", 2], ["linh_khien", 9], ["qua_sat", 4], ["doi_do", 3], ["linh_xuong", 10], ["linh_khien", 9]]
const BY_LAND := [8, 1, 4, 7, 5, 2, 3, 6, 9, 10, 11]      # who guards the last bell of each chapter of the maps, by their number in NAMES; after the tenth the Gatekeeper, who stands before the tower at the end of chapter 10 (c10-m10), while the king waits in the Black Castle
## How much more each chapter's king has than the plain rule gives: life, what a blow costs, the rest between two skills (less is harder). Chapter 11 is the Gatekeeper. Measured with: python tuyen/thu-trum.py --that --ne 90
const HARD := [[0.97, 1.03, 1.05], [1.68, 1.23, 0.83], [1.0, 0.88, 1.0], [1.36, 1.47, 0.85], [1.03, 1.09, 1.0], [1.43, 1.27, 0.8], [1.04, 1.42, 1.0], [1.2, 1.21, 0.9], [1.26, 1.22, 0.85], [1.0, 1.48, 1.0], [1.0, 1.07, 1.0]]      # the tenth is the Nameless King in his castle (his life and his rest stand in king.gd), the eleventh the Gatekeeper of c10-m10
const SEES := 7.5; const T := Spells.T; const W := Spells.W
var body: Actor; var kind := ""; var clan := 0; var king := true; var hero: Hero; var hp := 300.0; var top := 300.0; var home := Vector2.ZERO; var facing := 0.0; var skills := []; var turn_ := 0; var cool := 1.5; var stun := 0.0; var greats := 0; var act := 1; var turning := 0.0; var glow: OmniLight3D; var calm_look := {};      # act: the first or the second bar of his life; turning: he rises again, nothing hurts him
var spell: Spells; var awake := false; var dead := false; var leapt := []; var herd: Herd; var late := 1.0; var tag := Label3D.new(); var push := Vector2.ZERO; var rng := RandomNumberGenerator.new(); var strength := 12.0; var throne := 1; var rage := 0; var tall := 2.4; var slow := 0.0; var wide := 0.75; var own := false; var stuck := 0.0; var id := ""; var breath := 1.0; var linked := false      # breath: how long he rests; linked: this skill came hard upon the last one

## chapter: that of the maps. It says who he is (BY_LAND) and how strong.
static func make(chapter: int, at: Vector2, hero_: Hero, herd_: Herd) -> Foe:
	var seat: int = BY_LAND[clampi(chapter, 1, 11) - 1]; var f: Foe = King.new() if seat == 10 and ResourceLoader.exists(Actor.DIR + "trum_10.res") else Foe.new(); f.throne = seat; f.kind = STAND_IN[f.throne - 1][0]; f.clan = STAND_IN[f.throne - 1][1]; f.hero = hero_; f.herd = herd_; f.home = at; var its := "trum_gac" if seat == 11 else "trum_%02d" % f.throne; f.id = its; f.own = ResourceLoader.exists(Actor.DIR + its + ".res")
	f.body = Actor.make(its) if f.own else Cast.beast(f.kind, f.clan); if not f.own: f.body.scale = Vector3.ONE * clampf(2.8 / (float(f.body.body.meta.get("tall", 1.4)) * f.body.size), 1.15, 1.9)
	f.add_child(f.body); f.name = its; f.position = Vector3(at.x, Land.floor_at(at.x, at.y), at.y); f.rng.seed = chapter; f.facing = -PI / 2; f.skills = Spells.skills_of(f.kind, f.clan); var hard: Array = HARD[clampi(chapter, 1, 11) - 1]; f.top = roundf((260.0 + 40.0 * chapter) * hard[0] * Grade.boss(Grade.B_LIFE)); f.hp = f.top; f.strength = (11.0 + 0.9 * chapter) * hard[1] * Grade.boss(Grade.B_HARM); f.breath = hard[2] * Grade.boss(Grade.B_REST)
	f.tall = float(f.body.body.meta.get("tall", 1.4)) * f.body.size * f.body.scale.y; f.wide = maxf(0.6, float(f.body.body.meta.get("foot", Beast.KIN[f.kind][0] * f.body.scale.x if not f.own else 1.1))); return f

func _ready() -> void:
	add_to_group("prey"); tag.text = NAMES[throne - 1]; tag.font_size = 46; tag.pixel_size = 0.0034; tag.outline_size = 12; tag.modulate = Color(Spells.CLANS[clan]).lightened(0.35); tag.billboard = BaseMaterial3D.BILLBOARD_ENABLED; tag.no_depth_test = true; tag.position.y = tall + 0.45; add_child(tag); Stir.of(self)

func flat() -> Vector2: return Vector2(global_position.x, global_position.z)
func gap() -> float: return flat().distance_to(Vector2(hero.global_position.x, hero.global_position.z))
func near_to(p: Vector3) -> Vector3: var q := Vector2(p.x, p.z) - flat(); q = q.limit_length(wide * 0.6); return global_position + Vector3(q.x, 0, q.y)
var tight := INF      # how narrow a gap he takes to get out of a nook
func fits(p: Vector2) -> bool: return not herd._into(flat(), p, wide) and Hero.dry(p) and herd.way.room(p) >= minf(tight, minf(wide, herd.way.room(flat()) - 0.001)) and _spreads(p)
## The Gatekeeper's gate reaches 3.3 m from him, its open leaves 4.0 m: he keeps so far from all that is tall that they never go through it.
const TALL := ["throne", "column", "statue", "banner", "silver_tree", "oak", "willow"]; const LEAVES := 4.1; var tall_ones = null
func _spreads(p: Vector2) -> bool:
	if throne != 11: return true
	if tall_ones == null: tall_ones = herd.world.plan.things.filter(func(t): return t[0] in TALL).map(func(t): return Vector2(t[1], t[2]))
	for q: Vector2 in tall_ones: if p.distance_to(q) < minf(LEAVES, flat().distance_to(q) - 0.001): return false
	return true

func _physics_process(dt: float) -> void: think(dt)
func think(dt: float) -> void:
	late = move_toward(late, hp / top, dt * 0.5); tag.visible = not awake and not dead and gap() < 11.0      # once he fights, his name stands above his bar
	if dead: return
	cool -= dt; stun -= dt; slow -= dt; var d := gap(); var pace := 0.0
	if push.length() > 0.05: _shift(push * dt * 6.0); push = push.lerp(Vector2.ZERO, 1.0 - exp(-9.0 * dt))
	turning -= dt
	if leapt: _leaping()
	elif turning > 0: pass
	elif stun > 0: pass
	elif gathers(): facing = lerp_angle(facing, faces(), 1.0 - exp(-9.0 * dt))
	else:
		if awake and (hero.down or herd.safe(herd.here()) or d > leash() or flat().distance_to(home) > leash()): calm()
		elif not awake and not Spells.peace and not herd.safe(herd.here()) and d < SEES * (0.6 if hero.low else 1.0) and not hero.down and flat().distance_to(home) < 10.0: _wake(); cool = maxf(cool, 0.8)
		if awake: pace = _hunt(d, dt)
		elif flat().distance_to(home) > 0.4: pace = _go(home, body.speed_of("walk"), dt)
	body.pace = pace; body.turn_to(facing, dt)
	if leapt.is_empty(): global_position.y = lerpf(global_position.y, Land.floor_at(global_position.x, global_position.z), 1.0 - exp(-14.0 * dt))

func gathers() -> bool: return is_instance_valid(spell) and spell.age < (W if spell.great else T) + 0.35
func faces() -> float: return atan2(spell.p.x - global_position.x, spell.p.z - global_position.z)      # where he looks while he does it
func far(s: String) -> float: return Spells.RANGE.get(s, 6.2)      # from how far he uses it

func _wake() -> void:
	if Entrance.due(self): Entrance.begin(self); return      # the first time he shows himself (scripts/entrance.gd)
	awake = true; roared = Time.get_ticks_msec(); called_ = roared + 1500.0; ached = called_; Sound.at("gam-" + Sound.voice(self), global_position); _cry("thay")
func _cry(when: String) -> void: Voice.cry(self, id, when, 3.4, when != "danh")
func calm() -> void: awake = false; hp = top; late = 1.0; rage = 0; greats = 0; if act > 1: act = 1; top /= 1.2; hp = top; strength /= 1.2; glow.light_energy = 0.0; _shape(1)      # he lets him go, and his wounds close

func _hunt(d: float, dt: float) -> float:
	tight = INF
	var h := Vector2(hero.global_position.x, hero.global_position.z); var s: String = skills[turn_ % skills.size()]; var reach := maxf(far(s), wide + 1.0)
	if d < reach and cool <= 0: _let_go(s); return 0.0
	var near := minf(reach * 0.8, 5.0) if cool < 0.8 else (wide + 0.9 if far(s) < 3.0 else 3.6)
	if d > near:
		var to := h; if not herd.way.straight(flat(), h, girth()) and herd.maps[1].size(): to = herd.way.lead(flat(), herd.maps[1], girth()); if to == flat(): to = _loose(h)
		return _go(to, body.speed_of("run" if d > 3.5 and body.player.has_animation("run") else "walk") * (0.7 if slow > 0 else 1.0), dt)
	if d < near * 0.5 and near > 3.0: return _go(flat() + (flat() - h).normalized() * 2.0, body.speed_of("walk"), dt)
	facing = lerp_angle(facing, atan2(h.x - global_position.x, h.y - global_position.z), 1.0 - exp(-6.0 * dt)); return 0.0

## A dash or a blow has left him in a nook from where no way leads: first back, by the shortest way round, to where one begins. If need be he squeezes through (tight).
func _loose(h: Vector2) -> Vector2:
	var w: Way = herd.way; var from := w.cell(flat()); var goal: PackedInt32Array = herd.maps[1]
	for give: float in [0.03, 0.12, 0.3]:
		var r := maxf(0.2, minf(girth(), w.room(flat())) - give); var came := {from: from}; var q := [from]; var n := 0
		while n < q.size() and n < 700:
			var k: int = q[n]; n += 1
			if goal[k] != Way.FAR:
				tight = r - 0.03; while came[k] != from and came[came[k]] != from: k = came[k]
				return w.spot(k)
			for i: int in [1, -1, w.nx, -w.nx, w.nx + 1, w.nx - 1, -w.nx + 1, -w.nx - 1]:
				var m := k + i; if m >= 0 and m < goal.size() and not came.has(m) and w.room(w.spot(m)) >= r: came[m] = k; q.append(m)
	return h

## He is roused: in his second act, or when half the life of his only bar is gone.
func roused() -> bool: var r := Grade.boss(Grade.B_ROUSED); return r > 1.0 or r > 0.0 and (act > 1 or lives() == 1 and hp < top * r)
## Where he strikes: at Cai; and once he is roused, at where Cai is running to. The warning lies there too, so whoever turns back is safe.
func aims() -> Vector3:
	var p := hero.global_position; if not roused(): return p
	var v := (Vector2(hero.velocity.x, hero.velocity.z) * 0.45).limit_length(1.8); var a := Vector2(p.x, p.z); var q := a + v
	return Vector3(q.x, Land.floor_at(q.x, q.y), q.y) if v.length() > 0.4 and Hero.dry(q) and herd.way.straight(a, q, 0.1) else p
## Roused, he lets one skill follow hard upon another, but never three in a row.
func follows() -> bool: linked = roused() and not linked and rng.randf() < Grade.boss(Grade.B_LINK); return linked

func leash() -> float: return SEES * 2.0      # farther than this he lets him go
func girth() -> float: return wide * 0.8      # how much room he looks for on his way

func _go(to: Vector2, v: float, dt: float) -> float:      # round what stands in the way
	var d := (to - flat()).normalized()
	for k: float in [0.0, 0.6, -0.6, 1.2, -1.2, 1.9, -1.9]:
		var e := d.rotated(k); if fits(flat() + e * 0.3): facing = lerp_angle(facing, atan2(e.x, e.y), 1.0 - exp(-8.0 * dt)); _shift(Vector2(sin(facing), cos(facing)) * v * dt * maxf(0.2, cos(angle_difference(facing, atan2(e.x, e.y))))); return v
	return 0.0
func _shift(by: Vector2) -> void:      # what he brushes against he slides along, he does not stand still before it
	var q := flat() + by
	for f in herd.folk:      # who stands at his place cannot step aside: he goes round them
		if f.roads: continue
		var o := Vector2(f.global_position.x, f.global_position.z); var l := q.distance_to(o); var full := wide * 0.6 + 0.35
		if l < full and l > 0.01: q += (q - o) / l * minf(full - l, 0.06) + (q - o).orthogonal() / l * by.length() * 0.7
	if not fits(q): q += herd.way.out(flat()) * by.length() * 1.2
	if fits(q): global_position.x = q.x; global_position.z = q.y

func _let_go(s: String) -> void:      # he gathers himself and strikes at where Cai stands now
	turn_ += 1; var great := turn_ % (2 if act > 1 else 3) == 0; var all: Array = Spells.THRONES[throne - 1]; var known := knows(); var which := posmod(greats, known); if great: greats += 1      # the more he is hurt, the more he shows
	cool = (rng.randf_range(2.2, 3.4) + (1.2 if great else 0.0)) * (0.78 if act > 1 else 1.0) * breath; var at := aims(); if follows(): cool = T + 0.45
	spell = Spells.king(all[which], global_position, at) if great else Spells.mob(s, global_position, at, Color(Spells.CLANS[clan]), self); _send(spell, great)
	if great: cool = maxf(cool, spell.ends() + 0.5); _roar(-4.0); _cry("danh")
	else: _shout()
	var a: String = ("great%d" % (which + 1) if which > 1 and body.player.has_animation("great%d" % (which + 1)) else ["attack1", "attack2"][which % 2]) if great and own else "howl" if body.player.has_animation("howl") and (great or s == "howl") else "attack3" if own and body.player.has_animation("attack3") else "attack1" if turn_ % 2 else "attack2"; if not body.player.has_animation(a): a = "attack1"
	body.play(a, clampf(body.mark_of(a) / (W if great else T), 0.35, 1.8)); facing = atan2(at.x - global_position.x, at.z - global_position.z); leapt = [] if great else Spells.leap_of(s, global_position, at, spell, wide + 0.5)

func _leaping() -> void:
	if not is_instance_valid(spell): leapt = []; body.visible = true; return
	var t: float = spell.age - leapt[2]; body.visible = not (leapt[3] < 0.05 and absf(t) < 0.10)
	if t < 0: return
	var x := clampf(t / float(leapt[3]), 0, 1); var q: Vector3 = (leapt[0] as Vector3).lerp(leapt[1], x); var f := Vector2(q.x, q.z)
	if fits(f): global_position = Vector3(q.x, 0, q.z)
	global_position.y = Land.floor_at(global_position.x, global_position.z) + float(leapt[4]) * sin(PI * x)
	if x >= 1.0 and t > 0.1: leapt = []; body.visible = true

func _send(s: Spells, great := false) -> void: s.prey = [hero]; s.hurt = strength * (1.3 if great else 1.0); s.great = great; s.add_to_group("evil"); _sign(s); get_parent().add_child(s)

func _sign(s: Spells) -> void:      # every skill has a sound of its own when it strikes
	var n := String(s.name); if n != "": s.sign("dap_%02d" % throne if n == "combo" else n if s.great or n.begins_with("phu-") else "t_" + n)
var roared := -9e9
func _roar(db: float) -> void:      # his great roar only now and then, else it wears out; between two of them a short cry
	var now := Time.get_ticks_msec(); if now - roared < 9000.0: _shout(1.0); return
	roared = now; called_ = now + 2000.0; Sound.at("gam-" + Sound.voice(self), global_position, db)
var called_ := 0.0; var ached := 0.0
func _ache() -> void: if hp > 0 and Time.get_ticks_msec() > ached: ached = Time.get_ticks_msec() + 1200.0; Sound.at("dau-" + Sound.voice(self), global_position, 3.0)
func _shout(how := 0.65) -> void: if rng_v.randf() < how and Time.get_ticks_msec() > called_: called_ = Time.get_ticks_msec() + 1500.0; Sound.at("keu-" + Sound.voice(self), global_position, 5.0)      # a short cry when he strikes
static var rng_v := RandomNumberGenerator.new()      # not his own dice: what is heard changes nothing of what he does

func lives() -> int: return 2      # how many bars
func knows() -> int:      # two great spells, four below half; as many again in the second act. What is new comes first
	return mini((2 if act == 1 else 6) + (2 if hp < top * 0.5 else 0), Spells.THRONES[throne - 1].size())
func _second() -> void:      # his first bar is empty: he rises again, whole and stronger
	act = 2; top *= 1.2; hp = top; late = 0.0; rage = 0; greats = 4; Sound.at("doi-" + Sound.voice(self), global_position); _cry("no"); turning = 2.4; cool = 2.9; stun = 0.0; slow = 0.0; leapt = []; body.visible = true; strength *= 1.2; if is_instance_valid(spell) and spell.age < W: spell.queue_free()
	body.play("phase" if body.player.has_animation("phase") else "howl" if body.player.has_animation("howl") else "idle"); var el: String = Spells.CHAPTER[throne - 1]; var s := Spells.new(); s._set_up(global_position, global_position + Vector3.BACK); s.omen(el, 1.3, true); s.impact(el, global_position, 2.2, 1.3, true); s.ground(3, global_position, 5.5, 1.3, 0.9, {el = el}); s.shape(1, 2, global_position, Vector4(1.3, 1.7, 6.0, 1.0), 1.3, 1.1, {el = el, power = 0.9}); s.blow("ring", global_position, wide + 1.6, 1.3, {n = 0.0, push = 3.0}); _send(s)
	_rage(1.3); if glow == null: glow = OmniLight3D.new(); glow.omni_range = 6.0; glow.position.y = tall * 0.55; add_child(glow)
	glow.light_color = Fx.pair(el)[0]; glow.light_energy = 1.6; rises.emit(self)

## What he looks like in his second act. nhan-vat/<id>_2.res is his other body, when there is one; without it his own body cracks open, burns brighter and grows.
func _rage(after: float) -> void:
	var w := create_tween(); w.tween_interval(after); w.tween_callback(func(): if act == 2 and not dead: _shape(2))
static func enraged(a: Actor, throne_: int) -> void:      # at once, for pictures
	var c: Color = Fx.pair(Spells.CHAPTER[throne_ - 1])[0]; var v := Vector3(c.r, c.g, c.b); for q in [["vein_col", v], ["rim_col", v], ["vein", 0.85], ["rim", 1.1], ["power", 2.2]]: a.mat.set_shader_parameter(q[0], q[1])
	a.scale *= 1.12
func _shape(n: int) -> void:
	var other := "%s_2" % name; var there := own and ResourceLoader.exists(Actor.DIR + other + ".res")
	if there and (n == 2) != (body.name == "hinh2"):
		var old := body; body = Actor.make(other if n == 2 else String(name)); body.name = "hinh2" if n == 2 else "hinh1"; add_child(body); body.rotation.y = facing; body.flash = 1.0; old.queue_free(); tall = float(body.body.meta.get("tall", tall)) * body.size * body.scale.y
		if n == 2 and turning > 0 and body.player.has_animation("phase"): body.play_from("phase", 1.3)      # his new body goes on from where the old one was
		elif n == 2 and body.player.has_animation("howl"): body.play("howl")
	elif not there:
		var c: Array = Fx.pair(Spells.CHAPTER[throne - 1]); var m := body.mat
		if n == 1: for k in calm_look: m.set_shader_parameter(k, calm_look[k])
		else:
			calm_look = {}; for k in ["vein", "vein_col", "rim", "rim_col", "power"]: calm_look[k] = m.get_shader_parameter(k) if m.get_shader_parameter(k) != null else {"vein": 0.0, "vein_col": Vector3(1.0, 0.35, 0.05), "rim": 0.30, "rim_col": Vector3(0.55, 0.68, 0.85), "power": 1.0}[k]
			var v := Vector3(c[0].r, c[0].g, c[0].b); m.set_shader_parameter("vein_col", v); m.set_shader_parameter("rim_col", v); var w := create_tween().set_parallel(); w.tween_method(func(x: float): m.set_shader_parameter("vein", x), 0.0, 0.85, 0.7); w.tween_method(func(x: float): m.set_shader_parameter("rim", x), 0.3, 1.1, 0.7); w.tween_method(func(x: float): m.set_shader_parameter("power", x), 1.0, 2.2, 0.7)
		create_tween().tween_property(body, "scale", body.scale * (1.12 if n == 2 else 1 / 1.12), 0.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

func suffer(n: float, from: Vector3, b := {}) -> void:
	if dead or turning > 0: return
	if not Spells.peace and not awake: _wake()
	awake = not Spells.peace; hp -= n; body.jolt(from, clampf(n / 40.0, 0.12, 0.55)); body.flash = 0.6; _ache()
	Number.show_(get_parent(), global_position + Vector3(0, tall + 0.1, 0), n, b.get("n", 1.0) > 1.4 or n > 28); push = (flat() - Vector2(from.x, from.z)).normalized() * float(b.get("push", 0.2)) * 0.2
	if b.get("slow", false): slow = 1.5
	if hp <= 0 and act < lives(): _second()
	elif hp <= 0: _fall()
	elif hp / top < [0.66, 0.33, -1.0][rage]:
		rage += 1; _answer()

func _answer() -> void: cool = maxf(cool, 1.6); _roar(-1.0); _send(Spells.counter(throne, global_position, hero.global_position), true); if body.player.has_animation("howl"): body.play("howl")

func _fall() -> void:
	hp = 0; dead = true; Sound.at("chet-" + Sound.voice(self), global_position, 4.0); _cry("chet"); Sound.victory(); leapt = []; body.visible = true; remove_from_group("prey"); if is_instance_valid(spell) and spell.age < W: spell.queue_free()
	if throne == 8 and not self is Rival: _fly_off()      # the Crow Knight is not to die yet: he keeps his helmet on and is gone (he comes back in chapter 8)
	else: body.die(true)
	fallen.emit(self)

func _fly_off() -> void:
	tag.visible = false; body.play("howl" if body.player.has_animation("howl") else "idle"); var w := create_tween(); var to := global_position + Vector3(5.0, 13.0, -7.0)
	w.tween_interval(0.9); w.tween_property(self, "global_position", to, 1.9).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN); w.tween_callback(func(): visible = false)
