class_name King
extends Foe
## The Nameless King, last of the ten thrones. He does not fight as the others do: his own decrees, a move of the body for each (nan/boss_10.py), its light and its harm in decree.gd.
## Every blow of a row takes aim anew and warns anew. He has two lives, one bar each. When the first is spent he kneels, the wheel behind his crown lights again, and he fights on with all he knows:
## more decrees, one hard upon the other, and below half of the second life his cuts leave an echo that strikes once more. The whole plan: TRUM-CUOI.md.

## from how far he uses it (least, most), how gladly, from which life on
const DECREES := {"attack3": [0.0, 3.8, 0.9, 1], "tram": [0.0, 4.6, 2.0, 1], "quy": [0.0, 7.5, 1.3, 1], "dam": [1.4, 8.0, 1.8, 1], "tuoc": [2.6, 8.8, 1.3, 1], "vanh": [1.8, 7.0, 1.4, 1], "buoc": [2.4, 12.0, 1.8, 1], "throne": [0.0, 9.0, 0.7, 1],
	"xoay": [0.0, 4.4, 1.6, 2], "goi": [1.6, 12.0, 1.5, 2], "bao": [0.0, 5.2, 2.0, 2], "roi": [0.0, 11.0, 1.7, 2], "khoa": [1.8, 9.0, 1.4, 2], "eclipse": [0.0, 9.0, 0.8, 2], "chuong": [0.0, 7.0, 0.8, 2]}
const MOVE := {"throne": "attack1", "eclipse": "attack2"}      # the decrees that go by another name in his body
const CHAIN := {"buoc": ["tram", "xoay"], "tuoc": ["quy", "tram"], "dam": ["xoay", "buoc"], "vanh": ["dam", "buoc"], "quy": ["dam", "roi"], "khoa": ["dam", "vanh"], "goi": ["roi", "buoc"], "attack3": ["dam", "tram"]}      # in his second life one may follow the other without a breath
const REST := [1.55, 1.2, 1.15, 0.85]; const HASTE := [1.0, 1.06, 1.08, 1.17]; const BLADE := 1.95; const RISING := 4.6
const LIVES := ["Vua Không Tên", "Vua Không Tên, Mặt Trời Đã Tắt"]; const LIFE := [1050.0, 1600.0]
var sky := -1.0; var land_at := Vector2.INF; var fast := 1.0; var next := ""; var used := {}
var busy := 0.0; var later := []; var toward := 0.0; var before := []; var gone := false; var walk_ := {}; var doing := ""; var said := 0.0; var trail := Streak.new(); var item := -1; var graves := []; var owed := false; var other: Actor      # other: the body he does not wear now

func _ready() -> void:
	super._ready(); top = roundf(LIFE[0] * Grade.boss(Grade.B_LIFE)); hp = top; toward = facing; skills = DECREES.keys(); add_child(trail); trail.tint("lua", 1.3); _hand()
	if shape_for(2) == "trum_10_2": other = Actor.make("trum_10_2"); other.name = "hinh2"; _away(other); add_child(other)      # made beforehand, so that nothing halts when he rises in it
	if Prologue.wanted(): Prologue.dawn.call_deferred(self)      # the night the game begins with
func _hand() -> void: var sk := _bones(); item = sk.find_bone("itemR") if sk else -1
func _away(a: Actor) -> void: a.visible = false; a.process_mode = Node.PROCESS_MODE_DISABLED
func _bones() -> Skeleton3D: var l := body.find_children("*", "Skeleton3D", true, false); return l[0] if l else null

## How fierce he is: 0 and 1 in his first life, 2 and 3 in his second; the greater of each below half.
func wild() -> int: return (act - 1) * 2 + int(hp < top * 0.5)

func gathers() -> bool: return busy > 0 or turning > 0
func faces() -> float: return toward
func far(s: String) -> float: return DECREES[s][1] if DECREES.has(s) else 6.0
func here() -> Vector3: return hero.global_position
func to_him() -> float: return atan2(here().x - global_position.x, here().z - global_position.z)
func ahead(b := INF) -> Vector3: var a := toward if b == INF else b; return Vector3(sin(a), 0, cos(a))
func after(t: float, what: Callable) -> void: later.append([t, what])

func think(dt: float) -> void:
	if dead: trail.visible = false; super.think(dt); return
	busy -= dt; said -= dt; if turning > 0: hp = minf(top, hp + top * dt / (RISING * 0.55)) if turning < RISING * 0.6 else hp; late = maxf(late, hp / top); stun = minf(stun, 0.0)
	if busy > 0: stun = minf(stun, 0.0)      # what he has begun nobody rings away
	for q in later.duplicate():
		q[0] -= dt
		if q[0] <= 0 and q in later: later.erase(q); (q[1] as Callable).call()
	if walk_: walk_.t += dt; var x := clampf(walk_.t / walk_.d, 0.0, 1.0); var y := x * x * (3.0 - 2.0 * x); var p: Vector3 = (walk_.a as Vector3).lerp(walk_.b, y); global_position.x = p.x; global_position.z = p.z; if x >= 1.0: walk_ = {}
	if owed and turning <= 0 and busy <= 0 and stun <= 0 and awake: owed = false; _let_go("chuong" if act == 2 else "throne" if rage == 1 else "quy")
	super.think(dt); if sky >= 0: _fly(dt)
	_edge(dt)

func _edge(dt: float) -> void:      # what his sword leaves in the air
	var sk := _bones(); if sk == null or item < 0: return
	var cuts := false; for a: float in body.marks: cuts = cuts or absf(body.act_t * body.act_rate - a) < 0.22
	var g := sk.global_transform * sk.get_bone_global_pose(item); trail.feed(dt, busy > 0 and cuts and not gone and doing in ["tram", "dam", "buoc", "quy", "xoay", "attack3", "tuoc", "bao", "roi", "khoa"], g.origin + g.basis.z.normalized() * BLADE, g.origin + g.basis.z.normalized() * 0.45)

func _hunt(d: float, dt: float) -> float:
	if cool <= 0: var n: String = next if next != "" and d <= DECREES[next][1] and d >= float(DECREES[next][0]) - 1.0 else pick(d); next = ""; if n != "": _let_go(n); return 0.0
	if d > 3.4:
		var h := Vector2(here().x, here().z); var to := h; if not herd.way.straight(flat(), h, girth()) and herd.maps[1].size(): to = herd.way.lead(flat(), herd.maps[1], girth()); if to == flat(): to = h
		return _go(to, body.speed_of("run" if d > 7.0 else "walk") * (0.7 if slow > 0 else 1.0), dt)
	facing = lerp_angle(facing, to_him(), 1.0 - exp(-5.0 * dt)); return 0.0

func leash() -> float: return 30.0      # he does not give up a fight for a few steps
static func shape_for(life: int) -> String: return "trum_10_2" if life == 2 and ResourceLoader.exists(Actor.DIR + "trum_10_2.res") else "trum_10"      # which body does it
func girth() -> float: return minf(wide * 0.8, herd.need[1])

## What he does next: something that reaches Cai, and not one of the last three.
func pick(d: float) -> String:
	var l := []; var sum := 0.0
	for n: String in DECREES: var w: Array = DECREES[n]; if act >= int(w[3]) and d >= w[0] and d <= w[1] and not n in before: l.append(n); sum += _wish(n)
	var x := rng.randf() * sum
	for n: String in l: x -= _wish(n); if x <= 0: return n
	return ""

func _wish(n: String) -> float: return DECREES[n][2] / (1.0 + 1.5 * used.get(n, 0))      # what he has shown often he shows less: every fight sees all he can do

func _put(what: String, warn: float, more := {}, from := Vector3.INF, to := Vector3.INF) -> Decree:
	var s := Decree.lay(what, global_position if from == Vector3.INF else from, here() if to == Vector3.INF else to, maxf(warn, 0.2), more); _send(s, true); s.hurt = strength; return s
## He goes so far while he strikes. Gives the place where he will stand.
func _step(most: float, a: float, d: float) -> Vector3:
	var l := 0.0; var f := ahead(); while l + 0.25 <= most and fits(flat() + Vector2(f.x, f.z) * (l + 0.25)): l += 0.25
	var end := global_position + f * l; if l > 0: after(a, func(): walk_ = {a = global_position, b = end, t = 0.0, d = d})
	return end
func _aim(free := 1.6) -> void: toward = to_him(); facing = lerp_angle(facing, toward, 0.35); if false: toward += free

func _let_go(s: String) -> void:
	turn_ += 1; used[s] = used.get(s, 0) + 1; before.append(s); if before.size() > 3: before.pop_front()
	var a: String = MOVE.get(s, s); var rate: float = HASTE[wild()]; var an := body.player.get_animation(body.clip(a)); var b := []; later.clear(); walk_ = {}; doing = s; said = 2.6
	if s in MOVE: rate = body.mark_of(a) / W
	for q in ["strike", "strike2", "strike3", "strike4"]: if an.has_marker(q): b.append(an.get_marker_time(q) / rate)
	busy = an.length / rate - 0.25; cool = busy + REST[wild()] * Grade.boss(Grade.B_REST) * rng.randf_range(0.8, 1.2); toward = to_him(); body.play(a, rate); var d := gap()
	if s in ["throne", "eclipse", "chuong", "goi", "quy"]: _roar(-3.0)
	else: _shout()
	if CHAIN.has(s) and next == "" and rng.randf() < (0.55 if act == 2 else 0.25 if hp < top * 0.5 or Grade.at() == Grade.CRUEL else 0.0) * Grade.boss(Grade.B_LINK) / 0.45: next = CHAIN[s].filter(func(n): return int(DECREES[n][3]) <= act).pick_random() if act == 1 else CHAIN[s][rng.randi() % CHAIN[s].size()]; cool = busy + 0.12
	match s:
		"throne", "eclipse": spell = Spells.king(s, global_position, here()); _send(spell, true)
		"attack3": var e := _step(clampf(d - 2.4, 0.0, 1.5), b[0] - 0.30, 0.30); _put("attack3", b[0], {}, e)
		"tram": _cut(0, b, 0.0)
		"dam":
			var e := _step(clampf(d - 1.4, 0.0, 2.6), b[0] - 0.14, 0.16); _put("dam", b[0], {}, e); _echo(b[0], "dam", e, here())
		"buoc":
			_put("tan", 0.52 / rate); after(0.50 / rate, func(): gone = true; body.visible = false); after(0.60 / rate, _appear.bind(b[0] - 0.60 / rate)); after(0.95 / rate, func(): gone = false; body.visible = true; body.settle())
		"goi":
			graves = []; _put("goi", b[0]); for i in 4: after(maxf(0.0, b[i] - 0.75), func(): graves.append(here()); _aim(); _put("mo", 0.75, {stay = b[3] + 0.75 - b[i]}))
			after(b[3] + 0.05, func(): _put("ve", 0.8, {graves = graves.duplicate()}))
		"tuoc": _put("tuoc", b[0]); after(b[0] + 0.02, func(): _aim(); _put("doat", b[1] - b[0]))
		"vanh": _put("vanh", 0.9 / rate, {pace = rate}); after(1.50 / rate, func(): _put("vanh", 0.3, {pace = rate, back = true}, global_position, global_position + ahead() * 4.0))
		"quy": _put("quy", b[0]); after(b[0], func(): _aim(); _put("luong", b[1] - b[0], {fan = 1 if act == 1 else 3}))
		"bao": _storm(0, b, 0.0)
		"roi": sky = 0.0; fast = rate; land_at = Vector2.INF; _put("nhay", 0.46 / rate); for i in 5: after((0.55 + 0.14 * i) / rate, func(): _put("rinh", 0.3, {}, here()))
		"khoa": _put("khoa", b[0], {beats = b})
		"xoay": _put("xoay", b[0], {beats = b})
		"chuong": _put("chuong", b[0], {beats = b, gate = rng.randf_range(-1.3, 1.3)})

func _cut(i: int, b: Array, now: float) -> void:      # three cuts, each with a step after him
	_aim(); var warn: float = b[i] - now; var e := _step(clampf(gap() - 2.2, 0.0, 1.8), warn - 0.28, 0.28); var to := here(); _put("tram", warn, {i = i}, e, to); _echo(warn, "tram", e, to, {i = i})
	if i < 2: after(warn + 0.02, _cut.bind(i + 1, b, b[i] + 0.02))

func _storm(i: int, b: Array, now: float) -> void:      # three cuts and a thrust, each with its own aim
	_aim(); var warn: float = b[i] - now; var e := _step(clampf(gap() - 2.3, 0.0, 2.0 if i == 3 else 1.2), warn - 0.20, 0.20); _put("bao", warn, {i = i}, e)
	if i < 3: after(warn + 0.02, _storm.bind(i + 1, b, b[i] + 0.02))

func height() -> float:      # how high he is above the hall while the sun falls
	if sky < 0.44 or sky > 1.72: return 0.0
	return 5.0 * (1.0 - pow(1.0 - clampf((sky - 0.44) / 0.42, 0.0, 1.0), 2.0)) * (1.0 - pow(clampf((sky - 1.48) / 0.24, 0.0, 1.0), 2.0))
func _fly(dt: float) -> void:      # he hangs over Cai, chooses his place, and falls on it
	sky += dt * fast; var h := Vector2(here().x, here().z)
	if sky > 0.5 and sky < 1.06: var q := flat().lerp(h, 1.0 - exp(-6.0 * dt)); global_position.x = q.x; global_position.z = q.y; toward = to_him() if gap() > 0.8 else toward
	elif sky >= 1.06 and land_at == Vector2.INF:
		land_at = h if fits(h) else flat()
		for r: float in [0.0, 0.8, 1.6, 2.4]: for i in 8: if not fits(land_at): var q := h + Vector2.from_angle(i * TAU / 8) * r; land_at = q if fits(q) else land_at
		if not fits(land_at): land_at = Vector2(home.x, home.y)
		_put("roi", (1.72 - sky) / fast, {}, Vector3(land_at.x, 0, land_at.y), Vector3(land_at.x, 0, land_at.y) + ahead())
	elif sky < 1.72 and land_at != Vector2.INF: var q := flat().lerp(land_at, 1.0 - exp(-12.0 * dt)); global_position.x = q.x; global_position.z = q.y
	if sky >= 1.72 and land_at != Vector2.INF: global_position = Vector3(land_at.x, Land.floor_at(land_at.x, land_at.y), land_at.y); land_at = Vector2.INF; sky = -1.0; return
	global_position.y = Land.floor_at(global_position.x, global_position.z) + height()

func _echo(warn: float, what: String, from: Vector3, to: Vector3, more := {}) -> void:      # in the last third what he has done happens once more, by nobody
	if wild() < 3: return
	var o := more.duplicate(); o.ghost = true; _put(what, warn + 0.55, o, from, to)

func _appear(warn: float) -> void:
	var h := here(); var f := Vector2(h.x, h.z); var back := (f - flat()).normalized(); var spot := flat()
	for k: float in [0.0, 0.7, -0.7, 1.4, -1.4, 2.2, -2.2, PI]: var q := f + back.rotated(k) * 2.4; if fits(q): spot = q; break
	global_position = Vector3(spot.x, Land.floor_at(spot.x, spot.y), spot.y); toward = to_him(); facing = toward; _put("hien", warn)

func calm() -> void:      # he lets him go: his wounds close, and his first life is whole again
	_drop(); awake = false; act = 1; top = roundf(LIFE[0] * Grade.boss(Grade.B_LIFE)); hp = top; late = 1.0; rage = 0; greats = 0; turning = 0.0; owed = false; next = ""; before = []; used = {}; tag.text = LIVES[0]; trail.tint("lua", 1.3); _shape(1)

## His second life has a body of its own (nan/vua_2.py). It takes up the move where the first has left it.
func _shape(n: int) -> void:
	if other == null or (body.name == "hinh2") == (n == 2): return
	var old := body; body = other; other = old; body.process_mode = Node.PROCESS_MODE_INHERIT; body.visible = true; body.rotation = old.rotation; body.scale = old.scale; body.position = old.position
	if n == 2 and old.acting != "" and old.act_left > 0: body.play_from(old.acting, old.act_t, old.act_rate)
	_away(old); body.flash = 1.0; tall = float(body.body.meta.get("tall", tall)) * body.size * body.scale.y; _hand()
func _drop() -> void:      # he lets fall what he had begun
	later.clear(); busy = 0.0; sky = -1.0; for q in get_tree().get_nodes_in_group("evil"): if q is Decree and q.prey == [hero] and q.age < q.w: q.queue_free()
	walk_ = {}; gone = false; body.visible = true

func suffer(n: float, from: Vector3, b := {}) -> void: if not gone and turning <= 0 and height() < 1.5: super.suffer(n, from, b); push *= 0.25      # so heavy a man is not pushed about

func _answer() -> void: owed = true; cool = maxf(cool, 0.5); before = ["chuong"]      # the bell tolls as soon as he has ended what he does

func _fall() -> void: _drop(); super._fall()

func _second() -> void:      # his first life is spent: he kneels, and stands up again
	_drop(); act = 2; rage = 0; hp = 1.0; top = roundf(LIFE[1] * Grade.boss(Grade.B_LIFE)); turning = RISING; cool = RISING + 0.4; owed = true; next = ""; before = []; used = {}; walk_ = {}; toward = to_him(); tag.text = LIVES[1]; trail.tint("lua", 2.0)
	Sound.at("doi-" + Sound.voice(self), global_position); _cry("no"); body.play("day" if body.player.has_animation("day") else "howl"); var s := Decree.lay("day", global_position, here(), RISING * 0.62); _send(s, true); s.hurt = strength * 0.5; after(body.mark_of("day") if body.player.has_animation("day") else 1.0, _shape.bind(2)); rises.emit(self)
	after(RISING * 0.62, hero.awaken)      # and what he once put out burns again
