class_name Ally
extends Node3D
## The one friend who goes with Cai: he keeps near him, fights beside him with a quarter of his strength, sinks to his knees instead of dying, and has one skill Cai can ask for (R).
## Who may come stands in ALL; whom Cai has met, how close they are and who comes along is kept in Bag (friends, ally).

const ALL := {
	"bram": {name = "Bram", land = 1, role = "Đỡ đòn", does = "Cầm khiên đứng chắn, đánh con quái gần Cai nhất.", skill = "Khiên Thề", tells = "4 giây: quái quanh 6 m quay sang đánh Bram, ông chỉ chịu 40% sát thương.", cool = 24.0, life = 1.1, harm = 0.90, every = 2.1, pic = "tb-khien_go"},
	"odo": {name = "Odo", land = 2, role = "Bắn xa", does = "Bắn cung từ xa, lùi lại khi quái áp sát.", skill = "Tiễn Vũ", tells = "Ba mũi tên liền nhau, mỗi mũi xuyên qua cả hàng quái.", cool = 16.0, life = 0.8, harm = 0.78, every = 1.9, pic = "vk-cung_san"},
	"maud": {name = "Maud", land = 3, role = "Hồi máu", does = "Ném lọ độc từ xa. Cai còn dưới nửa máu thì ném cho anh một lọ thuốc, 20 giây một lần.", skill = "Sương Lành", tells = "Hồi 35 máu và xóa mọi hiệu ứng xấu.", cool = 35.0, life = 0.75, harm = 0.62, every = 2.2, pic = "vp-thuoc_mau"},
	"gunnar": {name = "Gunnar", land = 4, role = "Phá giáp", does = "Bổ cuốc chậm mà nặng, làm quái vỡ giáp nên trúng đòn đau hơn.", skill = "Nện Đất", tells = "Quái trong 3 m trúng đòn và choáng 1 giây.", cool = 22.0, life = 1.0, harm = 0.95, every = 2.5, pic = "vk-bua_mo"},
	"anselm": {name = "Anselm", land = 5, role = "Giữ nhịp", does = "Đánh bằng chuông tay. Có ông bên cạnh, năng lượng của Cai hồi nhanh thêm 25%.", skill = "Chuông Câm", tells = "Xóa đạn trong 5 m, quái quanh đó chậm đi 3 giây.", cool = 28.0, life = 0.85, harm = 0.75, every = 2.1, pic = "vp-chuong_tay"},
	"pip": {name = "Pip", land = 6, role = "Tìm đồ", does = "Nhặt đồ rơi ném về cho Cai, chỉ tay về phía rương ẩn khi tới gần.", skill = "Huýt Sáo", tells = "Quái thường ngừng đuổi trong 3 giây.", cool = 30.0, life = 0.65, harm = 0.60, every = 1.7, pic = "vp-ruong_go"},
	"edric": {name = "Edric", land = 7, role = "Chỉ huy", does = "Chém gươm cạnh Cai, hô báo trước khi trùm sắp ra đại chiêu.", skill = "Hiệu Lệnh", tells = "Cai đánh mạnh thêm 15% trong 6 giây.", cool = 30.0, life = 0.95, harm = 0.90, every = 2.3, pic = "vk-kiem_linh"},
	"elen": {name = "Elen", land = 10, role = "Cộng hưởng", does = "Đẩy sóng âm từ xa, chặn đạn bay sát Cai, 3 giây một lần.", skill = "Sóng Chuông", tells = "Hai vòng sóng quanh Cai và Elen, đẩy lùi và làm choáng quái trong 4,5 m.", cool = 30.0, life = 0.7, harm = 0.72, every = 1.8, pic = "vp-manh_chuong", where = "ở cuối chương 10"}}
const FROM := {"odo": 6.0, "maud": 4.6, "elen": 4.6}      # these fight from so far
const AFTER := {"elen": 10}      # she comes only when the king of this chapter has fallen
const SAYS := {
	"bram": {come = ["Đi nào, cháu. Khiên này còn chắn được.", "Có ta đi trước, cháu cứ yên tâm."], fall = ["Hự... cho ta thở một chút, cháu."], rise = ["Ta còn đứng được. Đi tiếp thôi.", "Cảm ơn cháu. Xương già mà vẫn cứng lắm."], skill = ["Lại đây! Đánh vào khiên này!", "Lời thề Làng Tro vẫn còn!"], calm = ["Ngày trước cả làng nghe chuông mà dậy. Giờ ta nghe tiếng chân cháu.", "Bước chậm thôi, cháu. Tro che mất nhiều thứ lắm."], low = ["Cháu bị thương rồi, lùi ra sau ta!"]},
	"odo": {come = ["Khẽ thôi. Tôi đi sau, mắt tôi đi trước.", "Cung lên dây rồi. Đi thôi, cậu."], fall = ["Chúng áp sát quá... tôi cần một lúc."], rise = ["Tay còn kéo được dây. Đi tiếp.", "Tôi nợ cậu một mũi tên."], skill = ["Cúi đầu xuống, cậu!", "Đứng yên cho tôi ngắm!"], calm = ["Gió đổi chiều rồi. Có thứ gì đó vừa đi qua đây.", "Dấu chân này còn mới. Cậu nhìn xem."], low = ["Máu cậu thấp rồi, uống thuốc đi!"]},
	"maud": {come = ["Chờ ta gom mấy lọ thuốc đã, con. Rồi, đi thôi.", "Con đi trước, ta giữ thuốc cho."], fall = ["Chân ta lún mất rồi... con đừng quay lại."], rise = ["Đầm Sương còn chưa giữ nổi ta.", "Tay con ấm thật. Đi tiếp nào."], skill = ["Hít sâu vào, con. Sương này lành lắm.", "Đứng yên cho ta, chỉ một nhịp thôi!"], calm = ["Nước ở đây trong hơn đầm nhà ta.", "Ông nhà ta từng nói, sương dày thì nghe bằng tai."], low = ["Con chảy máu nhiều quá, lùi lại!"], aid = ["Bắt lấy này, con!", "Uống đi, đắng mà khỏi."]},
	"gunnar": {come = ["Được, để tôi vác cuốc theo.", "Hầm tối tôi còn đi được, đường này nhằm nhò gì."], fall = ["Sập rồi... kéo tôi ra với."], rise = ["Đá đè tôi còn dậy được mà.", "Còn thở là còn đào. Đi."], skill = ["Coi chừng chân, tôi nện đây!", "Đất ơi, rung lên!"], calm = ["Gõ vào vách kia nghe rỗng. Chắc có gì phía sau.", "Lâu lắm tôi mới thấy trời rộng thế này."], low = ["Cậu sắp gục rồi, ra sau lưng tôi!"]},
	"anselm": {come = ["(Ông gật đầu, buộc lại dây chuông)", "(Ông viết: Ta đi cùng.)"], fall = ["(Chiếc chuông rơi khỏi tay ông)"], rise = ["(Ông đặt tay lên vai Cai, rồi đứng dậy)", "(Ông viết: Cảm ơn con.)"], skill = ["(Ông giơ chuông. Mọi tiếng động tắt lịm)", "(Ba tiếng chuông không ai nghe thấy)"], calm = ["(Ông viết: Im lặng cũng là một lời cầu.)", "(Ông nghiêng đầu nghe gió, rồi mỉm cười)"], low = ["(Ông kéo áo Cai, chỉ ra phía sau)"]},
	"pip": {come = ["Cho em đi với! Em tinh mắt lắm.", "Em cầm chèo rồi, đi thôi anh!"], fall = ["Đau quá... anh ơi!"], rise = ["Em không sao! Thật đấy.", "Anh đừng kể với ai là em khóc nhé."], skill = ["Bịt tai lại, em huýt đây!", "Ê, lũ kia, nhìn đây này!"], calm = ["Ở bến đò em nhặt được cả một chiếc giày vàng cơ. Có một chiếc thôi.", "Anh đi nhanh thế, chân em ngắn mà."], low = ["Anh chảy máu kìa! Chạy đi anh!"], find = ["Anh ơi, phía này có gì đó!", "Em thấy cái gì lấp ló đằng kia kìa!"]},
	"edric": {come = ["Tuân lệnh. Gươm này lại có người để theo.", "Đi thôi. Ta giữ bên trái cho cậu."], fall = ["Tường... đổ rồi..."], rise = ["Người lính cuối cùng chưa được phép ngã.", "Đa tạ. Về lại hàng ngũ thôi."], skill = ["Tiến lên! Không lùi một bước!", "Theo hiệu lệnh của ta, đánh!"], calm = ["Ngày trước ta gác đêm cùng ba mươi người. Giờ thì có cậu.", "Nhìn thế đất này, ta sẽ đặt lính gác ở kia."], low = ["Lui về, cậu bị thương rồi!"], ahead = ["Nó gom sức đấy, tránh ra!", "Đại chiêu! Rời khỏi chỗ đó!"]},
	"elen": {come = ["Lần này em đi cùng anh.", "Em không phải đếm nữa rồi. Mình đi thôi."], fall = ["Em mệt một chút thôi... anh đừng lo."], rise = ["Em đây. Em vẫn ở đây.", "Tay anh vẫn ấm như hồi đó."], skill = ["Anh nghe nhé, tiếng này là của hai anh em mình!", "Ngân lên đi!"], calm = ["Im lặng thế này nghe cũng hay, anh nhỉ.", "Táo ở đây ngọt hơn em tưởng."], low = ["Anh lùi lại đi, để em!"]}}
const STEPS := [30, 120, 300, 600, 1000]      # so many fallen together make them closer by one
const ROOM := 0.32; const LEASH := 9.0; const FAR := 14.0

var who := ""; var body: Actor; var world: Node3D; var hero: Hero; var roads: Way; var herd: Herd; var bag: Bag
var facing := 0.0; var hp := 90.0; var top := 90.0; var down := false; var lying := 0.0; var help := 0.0; var safe := 0.0; var guard := 0.0; var wait := 0.0; var rest := 0.0; var quiet := 0.0
var foe: Node3D; var look_in := 0.0; var coming := false; var post := Vector2.INF; var still := 0.0; var stays := Vector2.INF; var held := Vector2.INF; var stuck := 0.0; var round_ := 0.0; var side_ := 1.0; var lost := 0.0; var leaps := 0; var hits := 0; var dealt := 0.0; var calm := 25.0; var warned := 0.0
var far := PackedInt32Array(); var fresh := PackedInt32Array(); var job := -1; var asked := 0.0; var sign_ := Label3D.new(); var tight := 0.0; var mind := Vector2.INF; var aid := 0.0; var told := {}; var prize: Loot; var hunt_ := 0.0; var hushed := []      # mind: a place he turns to for something that is no blow; aid: so long till the next help; told: what he has spoken of; prize: what Pip runs for; hushed: whom the whistle has turned away; tight: he squeezes himself out of a nook

static func level(n: int) -> int: return STEPS.filter(func(s): return n >= s).size()
static func can_come(id: String, b: Bag) -> bool: return ALL.has(id) and b.friends.has(id)

static func make(id: String, w: Node3D, at: Vector2, turn := 0.0) -> Ally:
	var a := Ally.new(); a.who = id; a.world = w; a.hero = w.hero; a.roads = w.roads; a.herd = w.herd; a.bag = w.story.bag; a.name = "dong_doi_" + id; a.add_to_group("ban"); a.body = Actor.make(id); a.add_child(a.body); a.body.treads(); a.body.steady(); a.body.struck.connect(a._strikes); a.facing = turn; a.body.rotation.y = turn; a.position = Vector3(at.x, Land.floor_at(at.x, at.y), at.y); a._grow(); a.hp = a.top
	var l := a.sign_; l.font_size = 40; l.pixel_size = 0.0036; l.outline_size = 12; l.modulate = Color("f6e8c8"); l.outline_modulate = Color(0.05, 0.03, 0.0, 0.95); l.billboard = BaseMaterial3D.BILLBOARD_ENABLED; l.no_depth_test = true; l.render_priority = 60; l.outline_render_priority = 59; l.position.y = float(a.body.body.meta.get("tall", 1.7)) + 0.35; l.visible = false; l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.width = 900.0; a.add_child(l); return a

func called() -> String: return ALL[who].name
func _face(want: float, dt: float) -> void: var swift := (14.0 if foe else 6.0) * dt; facing += clampf(angle_difference(facing, want) * (1.0 - exp(-9.0 * dt)), -swift, swift)      # nobody spins round like a top
func flat() -> Vector2: return Vector2(global_position.x, global_position.z)
func bond() -> int: return level(int(bag.friends.get(who, 0)))
func whole() -> float: return ALL[who].cool * (1.0 - 0.05 * bond())
func up() -> bool: return not down
func _grow() -> void: var t: float = hero.top * ALL[who].life; if absf(t - top) > 0.5: hp = hp / top * t; top = t
func say(what: String) -> void: var l: Array = SAYS[who][what]; sign_.text = Called.fit(l[randi() % l.size()]); sign_.visible = true; quiet = 3.2
func _exit_tree() -> void: if job >= 0: WorkerThreadPool.wait_for_task_completion(job); job = -1

# ---------------------------------------------------------------- where he can stand, and how he gets there
func _goes(q: Vector2, me: Vector2) -> bool: return Land.open(q.x, q.y) and roads.room(q) >= minf(0.16 if tight > 0 or lost > 0.4 else 0.26, roads.room(me) + 0.0005)
func _put(q: Vector2) -> void: var was := global_position; var fy := Land.floor_at(q.x, q.y); global_position = Vector3(q.x, lerpf(was.y + clampf(fy - Land.floor_at(was.x, was.z), -0.08, 0.08), fy, 0.35), q.y)

## A free spot beside Cai, behind him if there is one.
static func beside(w: Node3D, r := 1.5) -> Vector2:
	var h := Vector2(w.hero.global_position.x, w.hero.global_position.z); var back: float = w.hero.facing + PI
	for n in 80:      # first where he can walk to Cai straight away; a gap too narrow for him would send him all the way round
		var k := n % 40; var gap := ROOM + 0.02 if n < 40 else 0.24
		var a := back + (k % 8) * 0.785 * (1 if k % 2 else -1); var q := h + Vector2(sin(a), cos(a)) * (r + (k / 8) * 0.35 * (1 if k / 8 % 2 else -1))
		if w.roads.room(q) >= 0.40 and Land.open(q.x, q.y) and w.roads.straight(h, q, gap) and w.herd.all.all(func(b): return b.at.distance_to(q) > b.wide + 0.45): return q
	return h

func leap_to_him() -> void:      # he was left behind: he stands beside Cai again
	_leave(); var q := beside(world); global_position = Vector3(q.x, Land.floor_at(q.x, q.y), q.y); facing = hero.facing; lost = 0.0; leaps += 1; far.clear(); foe = null; body.settle(); reset_physics_interpolation(); hero.cast(Spells.shine(global_position, Color("cfe0b0"), 0.6))

func _seek(to: Vector2, dt: float) -> void:      # the way there is looked for beside the game
	asked -= dt
	if job >= 0:
		if not WorkerThreadPool.is_task_completed(job): return
		WorkerThreadPool.wait_for_task_completion(job); job = -1; far = fresh
	if asked <= 0: asked = 0.25; job = WorkerThreadPool.add_task(func(): fresh = roads.spread(to, ROOM, false, 90))

func _toward(to: Vector2, me: Vector2, dt: float) -> Vector2:
	if roads.straight(me, to, 0.31): return (to - me).normalized()
	_seek(to, dt)
	if far.is_empty(): return Vector2.ZERO
	var q := roads.lead(me, far, ROOM); if q != me: return (q - me).normalized()
	var k := roads.cell(me); var i := k % roads.nx; var j := k / roads.nx; var best := INF      # he stands closer to a thing than any way leads: to the nearest place that has one
	for z in range(maxi(j - 5, 0), mini(j + 6, roads.nz)): for x in range(maxi(i - 5, 0), mini(i + 6, roads.nx)):
		var c := z * roads.nx + x; var at_ := roads.spot(c); var l := at_.distance_to(me); if far[c] != Way.FAR and l > 0.05 and l < best and roads.straight(me, at_, 0.15): best = l; q = at_
	tight = 0.3; return (q - me).normalized() if q != me else roads.out(me)

func _walk(d: Vector2, pace: float, me: Vector2, dt: float) -> float:      # one step, round those who stand there and along what is in the way; how far he came
	return _step(_round_all(d, me), pace, me, dt)

## Not in a fight: first he turns, then he goes, the way he looks; he takes a moment to come up to his pace and to stand still. The feet follow no other way of going. drive: his pace now.
var drive := 0.0
func _stroll(d: Vector2, v: float, me: Vector2, dt: float) -> float:
	if d != Vector2.ZERO:
		d = _round_all(d, me)
		if not _goes(me + d * 0.16, me): var n := roads.out(me); var t := d - n * d.dot(n); if d.dot(n) < 0.0 and t.length() > 0.15: d = (t.normalized() + n * 0.10).normalized()
		_face(atan2(d.x, d.y), dt); var e := absf(angle_difference(facing, atan2(d.x, d.y))); v *= clampf(cos(e) * 1.25 - 0.25, 0.0, 1.0) if drive > 0.4 else clampf((0.9 - e) / 0.5, 0.0, 1.0)
	else: v = 0.0
	drive = move_toward(drive, v, (5.0 if v > drive else 8.0) * dt)
	if drive < 0.02: return 0.0
	var went := _step(Vector2(sin(facing), cos(facing)), drive, me, dt); if went < drive * dt * 0.3: drive = move_toward(drive, 0.0, 12.0 * dt)
	return went

func _round_all(d: Vector2, me: Vector2) -> Vector2:
	var side := Vector2.ZERO
	for o in world.folk + herd.all + [hero]:
		var at_: Vector2 = o.at if o is Beast else Vector2(o.global_position.x, o.global_position.z); var to := at_ - me; var full: float = (o.wide if o is Beast else 0.3) + 0.7
		if absf(to.x) < full and absf(to.y) < full and to.length() < full and to.dot(d) > 0 and o != foe: side += d.orthogonal() * -side_ - to.normalized() * 0.6 * (full - to.length()) / full
	return (d + side * 1.2).normalized() if side != Vector2.ZERO else d

func _step(d: Vector2, pace: float, me: Vector2, dt: float) -> float:
	var step := d * pace * dt; var q := me + step
	if not _goes(q, me): var n := roads.out(me); q = me + step - n * minf(step.dot(n), 0.0) + n * 0.004
	if not _goes(q, me): return 0.0
	_put(q); return q.distance_to(me)

func _make_room() -> float:      # nobody stands in another: he gives way to Cai, to people and to creatures
	var me := flat(); var s := Vector2.ZERO; var h := Vector2(hero.global_position.x, hero.global_position.z); var d := me - h; var l := d.length()
	if l < 0.64: s += (d / l if l > 0.01 else Vector2.RIGHT) * (0.64 - l)
	for f in world.folk:
		d = me - Vector2(f.global_position.x, f.global_position.z); l = d.length(); if l < 0.62: s += d / maxf(l, 0.01) * (0.62 - l)
	for b in herd.all:
		if absf(b.at.x - me.x) > 2.6 or absf(b.at.y - me.y) > 2.6: continue
		d = me - Herd.spine(b, me); l = d.length(); var full: float = b.r + 0.32; if l < full: s += d / maxf(l, 0.01) * (full - l) * 0.7
	for o in herd.big:
		if o.dead: continue
		d = me - o.flat(); l = d.length(); if l < o.wide + 0.32: s += d / maxf(l, 0.01) * (o.wide + 0.32 - l)
	if s == Vector2.ZERO: return 0.0
	s = s.limit_length(0.10)
	for a: float in [0.0, 1.2, -1.2, 2.2, -2.2]:
		var q := me + s.rotated(a); if _goes(q, me): _put(q); return q.distance_to(me)
	return 0.0

# ---------------------------------------------------------------- whom he fights
static func spot(f: Node3D) -> Vector2: return f.at if f is Beast else Vector2(f.global_position.x, f.global_position.z)
func _foes() -> Array:      # those who are after them; he wakes nobody
	if Spells.peace or hero.down: return []
	var h := Vector2(hero.global_position.x, hero.global_position.z)
	return herd.all.filter(func(b): return b.mood == "hunt" and b.at.distance_to(h) < LEASH) + herd.big.filter(func(o): return o.awake and not o.dead and o.is_in_group("prey") and o.flat().distance_to(h) < LEASH + 2.0)

func _choose() -> void:
	var l := _foes(); var me := flat(); var h := Vector2(hero.global_position.x, hero.global_position.z); foe = null; var best := INF
	for f in l:
		var p := spot(f); var worth: float = p.distance_to(h) + 0.35 * p.distance_to(me)
		if FROM.has(who): worth = absf(p.distance_to(me) - FROM[who]) + (6.0 if not roads.straight(me, p, 0.05, true) else 0.0)
		if worth < best: best = worth; foe = f

func _physics_process(dt: float) -> void:
	safe = maxf(0.0, safe - dt); tight = maxf(0.0, tight - dt); guard = maxf(0.0, guard - dt); wait = maxf(0.0, wait - dt); rest = maxf(0.0, rest - dt); warned = maxf(0.0, warned - dt)
	if quiet > 0: quiet -= dt; if quiet <= 0: sign_.visible = false
	_grow(); if down: _kneel(dt); return
	var me := flat(); var h := Vector2(hero.global_position.x, hero.global_position.z); var gap := me.distance_to(h); var want := facing; var pace := 0.0; look_in -= dt
	if look_in <= 0 or not is_instance_valid(foe) or foe is Beast and foe.mood != "hunt": look_in = 0.35; _choose()
	if foe == null:
		calm -= dt; hp = minf(top, hp + top * 0.03 * dt)
		if calm <= 0: calm = randf_range(70.0, 130.0); if not hero.busy: say("calm")
	elif warned <= 0 and hero.hp < hero.top * 0.3 and not hero.down: warned = 40.0; say("low")
	if gap > FAR and not hero.down: prize = null; leap_to_him(); return
	if not hero.down and not seated(): _habit(gap, me, h, dt)
	if _sits(me, dt): return
	if body.acting in ["attack1", "skill"]:
		if mind.is_finite() or is_instance_valid(foe): var to := (mind if mind.is_finite() else spot(foe)) - me; want = atan2(to.x, to.y)
	else:
		var d := Vector2.ZERO; var fast := false
		if foe and gap < LEASH:
			var p := spot(foe); var off := p.distance_to(me); var wide: float = foe.wide; want = atan2(p.x - me.x, p.y - me.y)
			if FROM.has(who):
				var sees := roads.straight(me, p, 0.05, true); var near := INF
				for b in herd.all: if b.mood == "hunt": near = minf(near, b.at.distance_to(me) - b.r)
				if near < 1.9 and rest > 0.3: d = _away(p, me); fast = true
				elif not sees or off > FROM[who] + 1.0: d = _toward(p, me, dt); fast = true
				elif rest <= 0 and absf(angle_difference(facing, want)) < 0.35: _begin("attack1")
			else:
				if off > wide + 1.15: d = _toward(p, me, dt); fast = true
				elif rest <= 0 and absf(angle_difference(facing, want)) < 0.6: _begin("attack1")
			if d == Vector2.ZERO or me.distance_to(held) > 0.25: held = me; stuck = 0.0
			else: stuck += dt
			if stuck > 0.6: stuck = 0.0; round_ = 0.5; side_ = -side_      # he runs and comes no nearer (somebody stands between, and a wall beside): now round on this side, now on that
			if round_ > 0: round_ -= dt; tight = 0.3; if d != Vector2.ZERO: d = d.rotated(1.25 * side_)
		elif is_instance_valid(prize): d = _toward(spot(prize), me, dt); fast = true
		else:
			if me.distance_to(post) > 0.25 or not coming: post = me; still = 0.0
			else: still += dt
			if still > 0.6 and gap < 4.0 and hero.speed < 0.3: stays = h      # no way leads him nearer: he waits there instead of running on the spot
			if stays.is_finite() and (h.distance_to(stays) > 0.4 or gap > 4.0): stays = Vector2.INF
			coming = gap > (1.75 if coming else 2.7) and not stays.is_finite(); if coming: d = _toward(h, me, dt); fast = gap > 3.6 or hero.speed > 3.0
			elif gap < 1.2 and hero.speed > 0.5:      # Cai comes his way: a step aside
				var v := Vector2(hero.velocity.x, hero.velocity.z).normalized(); var o := v.orthogonal(); d = o if o.dot(me - h) >= 0 else -o; if not _goes(me + d * 0.3, me): d = -d
		if d != Vector2.ZERO and body.acting != "hit":
			var v := maxf(body.speed_of("run"), minf(hero.speed + 0.5, 5.6)) if fast else maxf(body.speed_of("walk"), minf(hero.speed + 0.2, 2.8)); if gap > 7.0: v = maxf(v, 6.2)
			var w := body.speed_of("walk"); if foe == null and v > w * 1.95: v = w * 1.95 if v < body.speed_of("run") * 0.62 else maxf(v, body.speed_of("run") * 0.75)      # legs walk or run; between the two they would slide
			v *= Air.help(d)
			var went := 0.0
			if foe:
				went = _walk(d, v, me, dt); drive = v
				if went / dt > 0.3: want = atan2(flat().x - me.x, flat().y - me.y)
			else: went = _stroll(d, v, me, dt); want = facing
			pace = went / dt
			lost = lost + dt if went < v * dt * 0.2 else maxf(0.0, lost - dt * 2.0)
		elif foe == null and drive > 0.02: pace = _stroll(Vector2.ZERO, 0.0, me, dt) / dt
		elif coming: lost += dt      # no way to him
		else: lost = maxf(0.0, lost - dt)
		if lost > 3.0: if gap > 3.0: leap_to_him(); return
		if lost > 3.0: lost = 0.0; foe = null; look_in = 1.0
	pace = maxf(pace, _make_room() / dt); _face(want, dt); body.rotation.y = facing; body.pace = lerpf(body.pace, pace, 1.0 - exp((-12.0 if foe else -30.0) * dt))

# ---------------------------------------------------------------- Cai sits by a fire: he sits down there too
var place_ := {}; var part := ""; var part_t := 0.0; var looked := 0.0      # place_: {at: where he stands before he sits, feet: where his feet stay while he sits, turn}; part: go, down, sit, up
func seated() -> bool: return part in ["down", "sit", "up"]

func _place() -> Dictionary:      # as near to Cai as there is room, not across the fire if it can be helped
	if hero.home_ == null: return {}
	var c: Vector2 = hero.sits.at; var ahead: float = body.body.meta.get("sit", {}).get("sit_ground", 0.0) * body.size
	for f: Vector2 in hero.home_.fires:
		if c.distance_to(f) > 3.5: continue
		for i in 12:
			var p := f + Vector2.from_angle((c - f).angle() + (0.95 + (i / 2) * 0.25) * (1 if i % 2 else -1)) * Repose.RING; var feet := p.move_toward(f, ahead)
			if p.distance_to(c) < 1.15 or roads.room(p) < 0.32 or not Land.open(p.x, p.y) or not Hero.dry(p): continue
			if world.folk.all(func(o): return o == self or Vector2(o.global_position.x, o.global_position.z).distance_to(p) > 0.9) and hero.home_.seats.all(func(s): return s.at.distance_to(p) > 0.8): return {"at": p, "feet": feet, "turn": atan2(f.x - p.x, f.y - p.y)}
	return {}

func _leave() -> void:      # thrown off his place, or called away
	if seated(): body.hold("", 0.2); if body.acting.begins_with("sit_"): body.stop()
	place_ = {}; part = ""; looked = 1.0

func _sits(me: Vector2, dt: float) -> bool:
	looked = maxf(0.0, looked - dt); var with_him: bool = not hero.sits.is_empty() and foe == null and not hero.down
	if part == "":
		if not with_him or looked > 0 or body.acting != "" or not body.player.has_animation("sit_ground_down"): return false
		looked = 1.0; place_ = _place(); if place_.is_empty(): return false
		part = "go"; part_t = 0.0
	part_t += dt; var want: float = place_.turn
	match part:
		"go":
			if not with_him or part_t > 8.0: _leave(); looked = 5.0 if with_him else 0.0; return false
			var pace := 0.0; var off: float = me.distance_to(place_.at)
			if off > 0.12:
				var d := _toward(place_.at, me, dt); if d != Vector2.ZERO: pace = _stroll(d, minf(body.speed_of("walk"), 0.25 + off * 2.0), me, dt) / dt; want = facing
			elif absf(angle_difference(facing, want)) < 0.12: part = "down"; part_t = 0.0; place_.from = me; body.play("sit_ground_down"); body.hold("sit_ground", 0.6)
			_face(want, dt); body.pace = lerpf(body.pace, pace, 1.0 - exp(-12.0 * dt)); body.rotation.y = facing; return true
		"down":
			_put((place_.from as Vector2).lerp(place_.feet, smoothstep(0.0, 0.35, part_t)))
			if part_t > body.length_of("sit_ground_down"): part = "sit"
		"up":
			_put((place_.feet as Vector2).lerp(place_.at, smoothstep(place_.long - 0.3, place_.long, part_t)))
			if part_t >= place_.long: place_ = {}; part = ""; return false
	if part == "sit" and not with_him: part = "up"; part_t = 0.0; var rate := 1.6 if foe else 1.25; place_.long = body.length_of("sit_ground_up") / rate; body.hold("", 0.35); body.play("sit_ground_up", rate)
	_face(want, dt); body.rotation.y = facing; body.pace = 0.0; lost = 0.0; return true

func _away(p: Vector2, me: Vector2) -> Vector2:
	var d := (me - p).normalized()
	for a: float in [0.0, 0.7, -0.7, 1.4, -1.4]: if _goes(me + d.rotated(a) * 0.5, me): return d.rotated(a)
	return Vector2.ZERO

# ---------------------------------------------------------------- what he does
func _begin(m: String) -> void: body.play(m); rest = body.length_of(m) + (ALL[who].every - body.length_of("attack1") if m == "attack1" else 0.4)

## R: what he does only when he is asked. Returns why not, "" when he does it.
func use() -> String:
	if down: return called() + " đang quỵ"
	if wait > 0: return ""
	if hero.down or hero.busy: return ""
	if body.acting in ["attack1", "skill"] and mind.is_finite(): return ""      # his hands are full for a moment
	_choose()
	match who:
		"odo": if foe == null: return "Chưa có quái nào để bắn"
		"maud": if hero.hp >= hero.top and not hero.ills.on.keys().any(func(q): return not Ills.ALL[q][1]): return "Cai chưa cần chữa"
		"gunnar", "elen": if foe == null or minf(spot(foe).distance_to(flat()), spot(foe).distance_to(Vector2(hero.global_position.x, hero.global_position.z)) if who == "elen" else INF) > 4.0 + foe.wide: return "Quái còn ở xa quá"
		"pip": if not herd.all.any(func(q): return q.mood == "hunt" and q.at.distance_to(flat()) < 10.0): return "Chưa có quái nào đuổi theo"
	if part != "": _leave()
	wait = whole(); say("skill"); _begin("skill"); return ""

func strength() -> float: return hero.power() * float(ALL[who].harm)
func _strikes(m: String) -> void:
	if down or not is_inside_tree(): return
	if mind.is_finite():      # no blow: he throws Cai a flask, or points
		mind = Vector2.INF; if who == "maud": hero.heal(maxf(12.0, hero.top * 0.10)); _show(Spells.drink(hero.global_position))
		return
	if m == "skill": _skill(); return
	if FROM.has(who):
		if is_instance_valid(foe): var to := spot(foe) - flat(); facing = atan2(to.x, to.y); body.rotation.y = facing
		var kind_: Array = {"odo": ["arrow", ""], "maud": ["glob", "doc"], "elen": ["star", "thanh"]}[who]; var s := Spells.bolt(kind_[0], kind_[1], global_position + _ahead() * 0.5 + Vector3(0, 1.3, 0), facing)
		s.prey = _prey(); s.hurt = strength(); s.struck.connect(func(_w, _b): hits += 1; dealt += strength()); hero.get_parent().add_child(s); return
	Sound.at("vung-nang", global_position); var c := {"kind": "cone", "at": global_position, "r": 1.75, "turn": facing, "arg": 1.1, "long": 0.0, "n": 1.0, "push": 0.35, "slow": false, "from": global_position, "el": ""}
	if who == "gunnar": c.el = "da"; c.sure = true      # what his pick strikes cracks
	_hit(c, strength(), 3)

func _ahead() -> Vector3: return Vector3(sin(facing), 0, cos(facing))
func _show(s: Spells) -> void: s.prey = []; hero.get_parent().add_child(s)      # something to look at that hurts nobody
func _ring(at: Vector3, r_: float, n: float, el := "") -> Dictionary: return {"kind": "ring", "at": at, "r": r_, "turn": 0.0, "arg": PI, "long": 0.0, "n": n, "push": 0.45, "slow": false, "from": at, "el": el}
func _near(r_: float) -> Array: return herd.all.filter(func(b): return b.mood != "dead" and b.at.distance_to(flat()) < r_)

func _skill() -> void:
	match who:
		"bram":
			guard = 4.0; hero.cast(Spells.shine(global_position, Color("ffcf70"), 0.8)); Fx.shake = maxf(Fx.shake, 0.2)
			for b in herd.all: if b.at.distance_to(flat()) < 6.0 and not Spells.peace: b.taunt = 4.0; b.mood = "hunt"; b.wait = 0.0
		"odo":
			if is_instance_valid(foe): var to := spot(foe) - flat(); facing = atan2(to.x, to.y); body.rotation.y = facing
			_show(Spells.bolt("arrow", "thanh", global_position + _ahead() * 0.5 + Vector3(0, 1.3, 0), facing)); _hit({"kind": "lane", "at": global_position + _ahead() * 4.2, "r": 0.45, "turn": facing, "arg": 0.0, "long": 4.2, "n": 1.0, "push": 0.45, "slow": false, "from": global_position, "el": ""}, strength() * 1.3, 99)
		"maud":
			hero.ills.cure(); hero.slow = 0.0; hero.heal(maxf(35.0, hero.top * 0.29)); _show(Spells.drink(hero.global_position)); _show(Spells.shine(global_position, Color("bfe8a0"), 1.2))
		"gunnar":
			var at := global_position + _ahead() * 0.9; var s := Spells.new(); s._set_up(global_position, at); s.impact("da", at, 1.7, 0, true); _show(s); Fx.shake = maxf(Fx.shake, 0.35); var c := _ring(at, 3.0, 1.5, "da"); c.sure = true; var l := herd.all.filter(func(b): return Fx.inside(c, Fx.spot(b, at))); _hit(c, strength() * 1.2, 99)
			for b in l: if is_instance_valid(b) and b.mood != "dead": b.stun = 1.0; b.ills.put("choang", 1.0)
		"anselm":
			Sound.at("cai-chuong", global_position, -6.0); _show(Spells.bell(global_position, 0, 5.0 / (239 * Fx.PX)))
			for q in get_tree().get_nodes_in_group("evil"): q.quell(global_position + Vector3(0, 0.9, 0), 5.0)
			for b in _near(6.0): b.slow = 3.0; b.ills.put("cham", 3.0)
			for o in herd.big: if not o.dead and o.flat().distance_to(flat()) < 6.0: o.slow = 3.0
		"pip":
			_show(Spells.shine(global_position, Color("8ff0e0"), 0.7)); hushed = [3.0]
			for b in _near(10.0): if b.mood == "hunt": b.mood = "home"; b.wait = 5.0; b.taunt = 0.0; b.forget(); hushed.append(b)
		"edric":
			if not hero.ills.has("manh") or hero.ills.on["manh"].left < 6.0: hero.ills.put("manh", 6.0)
			_show(Spells.shine(hero.global_position, Color("ffb04a"), 1.1)); _show(Spells.shine(global_position, Color("ffcf70"), 0.7))
		"elen":
			Sound.at("cai-chuong", global_position); var a := _ring(global_position, 4.5, 1.5, ""); var b := _ring(hero.global_position, 4.5, 1.5, ""); _show(Spells.bell(global_position, 0, 4.5 / (239 * Fx.PX))); _show(Spells.bell(hero.global_position, 0, 4.5 / (239 * Fx.PX)))
			var one := _prey().filter(func(q): return Fx.inside(a, Fx.spot(q, global_position))); _hit(a, strength() * 1.5, 99); _hit(b, strength() * 1.5, 99, one)      # nobody is struck by both

## What each of them does unasked, beside fighting.
func _habit(gap: float, me: Vector2, h: Vector2, dt: float) -> void:
	aid = maxf(0.0, aid - dt)
	match who:
		"maud":
			if aid <= 0 and hero.hp < hero.top * 0.5 and gap < 8.0 and body.acting == "" and roads.straight(me, h, 0.05, true): aid = 20.0; mind = h; say("aid"); _begin("attack1")
		"anselm": if not hero.ills.has("te"): hero._gain(Hero.BACK * 0.25 * dt)
		"pip": _seeks(gap, me, h, dt)
		"edric":
			if aid > 0: return
			for o in herd.big:
				if o.dead or not o.awake or o is Rival or o is King: continue
				if o.cool < 1.3 and (o.turn_ + 1) % (2 if o.act > 1 else 3) == 0 and told.get(o, -1) != o.turn_: told[o] = o.turn_; aid = 2.0; say("ahead"); return
			for q in get_tree().get_nodes_in_group("evil"): if q.great and q.age < 0.25 and q.prey == [hero]: aid = 5.0; say("ahead"); return
		"elen":
			if aid > 0: return
			var at := hero.global_position + Vector3(0, 0.9, 0)
			for q in get_tree().get_nodes_in_group("evil"):
				if q.shots.any(func(s): return not s.done and q.age >= s.a and q.age < s.a + s.d and q._shot_at(s, q.age - s.a).distance_to(at) < 1.7): q.quell(at, 1.7); aid = 3.0; _show(Spells.shine(hero.global_position, Color("ffe0a0"), 0.6)); return

func _seeks(gap: float, me: Vector2, h: Vector2, dt: float) -> void:      # Pip: what lies about, and what is hidden
	if hushed:
		hushed[0] -= dt
		if hushed[0] <= 0: for b in hushed.slice(1): if is_instance_valid(b) and b.mood in ["home", "rest", "stroll"] and not Spells.peace: b.mood = "hunt"; b.wait = 0.0
		if hushed[0] <= 0: hushed = []
	if foe or not hero.sits.is_empty(): prize = null; return      # while Cai rests he rests too
	if is_instance_valid(prize):
		hunt_ += dt; var off := spot(prize).distance_to(me)
		if prize.taken: prize = null
		elif off < 0.9: world.story._take(prize); prize = null
		elif hunt_ > 5.0 or gap > 6.0 or gap > 2.6 and hero.speed > 3.0: told[prize] = 1; prize = null
		return
	if aid > 0 or body.acting != "": return
	aid = 0.4; var best := 6.0
	for l: Loot in get_tree().get_nodes_in_group("loot"):
		if l.taken or l.wild or l.is_box() or l.clock < l.flying + 0.4 or told.has(l): continue
		var d := spot(l).distance_to(h); if d > 1.2 and d < best: best = d; prize = l; hunt_ = 0.0
	if prize and not roads.straight(me, spot(prize), 0.31):      # it lies behind something: he goes round only when Cai stands and the way is short
		if hero.speed > 1.0: prize = null
		elif roads.spread(spot(prize), ROOM, false, 22)[roads.cell(me)] == Way.FAR: told[prize] = 1; prize = null
	if prize or hero.body.pace > 0.3 or gap > 4.0: return      # he only stands and points while Cai is not on his way
	for c in world.story.secrets:
		if not is_instance_valid(c) or c.opened or told.has(c) or spot(c).distance_to(me) > 9.0: continue
		told[c] = 1; mind = spot(c); say("find"); _begin("skill"); return

func _prey() -> Array: return get_tree().get_nodes_in_group("prey").filter(func(q): return not q is Loot)
func _hit(b: Dictionary, n: float, most: int, but := []) -> void:
	var l := _prey().filter(func(q): return q not in but and Fx.inside(b, Fx.spot(q, global_position))); l.sort_custom(func(x, y): return spot(x).distance_squared_to(flat()) < spot(y).distance_squared_to(flat()))
	for q in l.slice(0, most): Sound.at("trung-" + Sound.hide(q), q.global_position, -3.0); q.suffer(n, global_position, b); hits += 1; dealt += n; hero.cast(Spells.spark(q.global_position + Vector3(0, 0.85, 0), "", false))

func suffer(n: float, _from: Vector3, _b := {}) -> void:
	if down or safe > 0 or hero.down: return
	safe = 0.2; n *= 0.4 if guard > 0 else 0.35; hp -= n; body.flash = 1.0; if part != "": _leave()
	if hp <= 0: hp = 0.0; down = true; lying = 0.0; help = 0.0; guard = 0.0; foe = null; prize = null; mind = Vector2.INF; body.pace = 0.0; body.die(false); say("fall"); world.story.hud.tell("%s quỵ xuống. Đứng cạnh và giữ E để đỡ dậy." % called(), ALL[who].pic); return
	if body.acting == "": body.play("hit")

func _kneel(dt: float) -> void:
	lying += dt; body.pace = 0.0; var near := Vector2(hero.global_position.x, hero.global_position.z).distance_to(flat()) < 1.7 and not hero.down and not hero.busy
	help = help + dt if near and lying > 0.8 and Input.is_action_pressed("talk") else maxf(0.0, help - dt * 2.0)
	if help >= 2.0 or lying > 25.0: stand(0.5)
	elif Vector2(hero.global_position.x, hero.global_position.z).distance_to(flat()) > FAR * 1.5: stand(0.4); leap_to_him()

func stand(share: float) -> void:
	if not down: return
	down = false; hp = top * share; safe = 1.5; help = 0.0; body.rise(); body.play("rise"); rest = 1.6; say("rise"); hero.cast(Spells.shine(global_position, Color("bfe8a0"), 0.9))

func home() -> void:      # Cai wakes in the camp, and he with him
	if down: down = false; body.rise()
	hp = top; guard = 0.0; leap_to_him()
