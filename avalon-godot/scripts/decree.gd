class_name Decree
extends Feats
## The nine decrees of the Nameless King (king.gd): what is seen and what hurts while his body does the move of the same name (nan/boss_10.py). Nobody else knows them.
## Times are when it strikes, places are in metres. A piece is laid down where Cai stands by then, so that each blow of a row has its own warning.

const CALLED := {"tram": "Tam Trảm Vô Danh", "dam": "Xuyên Nhật", "buoc": "Bước Vào Hư Không", "goi": "Gọi Kiếm Người Chết", "tuoc": "Tước Tên", "vanh": "Vành Nhật Bay", "quy": "Quỳ Trước Ta", "xoay": "Vòng Xoáy Hoàng Hôn", "chuong": "Hồi Chuông Thứ Mười", "roi": "Mặt Trời Rơi", "bao": "Bão Kiếm", "khoa": "Khóa Hai Lối", "attack3": "Nhát Kiếm Hờ Hững", "throne": "Phán Quyết Vương Quyền", "eclipse": "Nhật Thực Đen"}
## How to get out of it, for the collection and the notes.
const HOW := {"attack3": "Một nhát ngang từ phải sang trái. Lùi hai bước.", "tram": "Ba nhát, mỗi nhát ông ngắm lại một lần. Hai nhát đầu lùi, nhát bổ thì bước sang bên.", "dam": "Lao tới và đâm một đường thẳng 8 mét. Bước sang bên khi tia sáng nối với mũi kiếm.", "buoc": "Ông chìm vào bóng của mình và bước ra sau lưng Cai. Thấy bóng tối dưới chân thì chạy thẳng, đừng quay lại.", "tuoc": "Bàn tay hút Cai lại và làm chuông câm, rồi mũi kiếm đợi sẵn. Tránh khỏi luồng tím, hoặc lướt ngang ngay sau khi bị kéo.", "vanh": "Vành nhật bay đi 6 mét rồi quay về. Bước ra khỏi luống, và đừng bước vào lại quá sớm.", "quy": "Giậm chân: đứng gần thì ngã và chậm. Rồi lửa rạch đất, một luống ở mạng đầu, ba luống ở mạng sau. Đứng giữa hai luống.", "throne": "Kiếm cắm xuống đất ba lần, ba vòng kiếm rơi. Đi ngược từ ngoài vào khi vòng trong đã nổ.", "xoay": "Hai vòng kiếm hút người vào, rồi lửa bung ra ngoài. Sau vòng thứ hai hãy áp sát ông: chỗ ấy yên.", "goi": "Bốn nấm mồ mở dưới chân Cai, rồi mọi thanh kiếm quay về phía anh. Đi liên tục theo vòng rộng, đừng đứng giữa.", "bao": "Ba nhát liền tay rồi một mũi đâm. Giữ khoảng cách, nhát cuối bước sang bên.", "roi": "Ông nhảy lên, bóng ông theo Cai, rồi mặt trời rơi. Lướt đi khi bóng dừng lại, rồi lướt ngược vào qua vòng lửa.", "khoa": "Hai tường lửa khóa hai bên. Nửa trái đường đi sập trước, nửa phải sập sau: đổi bên một lần.", "eclipse": "Vương miện che mặt trời, bốn luồng tối quay. Đi theo chiều quay.", "chuong": "Ba tiếng chuông: gần, xa, rồi khắp nơi trừ một cửa. Lùi ra, bước vào, rồi tìm cửa."}
const GOLD := [Color("ffd98a"), Color("b85a10")]; const DUSK := [Color("ff7a3a"), Color("2a0614")]; const VOID_ := [Color("b48aff"), Color("12041e")]; const ASH := Color("3a2c30"); const SOOT := Color("0e0a10")
const HIGH := Vector3(0, 1.75, 0)
## where the wheel of his crown is on its flight: [second, metres before him]
const WHEEL := [[0.90, 1.9], [1.02, 3.4], [1.20, 4.9], [1.35, 5.8], [1.50, 6.2], [1.65, 5.7], [1.80, 4.7], [1.95, 3.4], [2.08, 1.6]]

static func lay(what: String, from: Vector3, to: Vector3, warn: float, more := {}) -> Decree:
	var s := Decree.new(); s._set_up(from, to); s.w = warn; s.t = [warn]; s.o_ = more; s.name = "vua-" + what; s._decree(what); return s

## A whole decree at rest, for pictures: [[after so many seconds, what], ...]
static func all_of(n: String, from: Vector3, to: Vector3, b: Array, rage := 0) -> Array:
	var d := (to - from).normalized(); var side := d.cross(Vector3.UP)
	match n:
		"tram": return [[0.0, lay("tram", from, to, b[0], {i = 0})], [b[0], lay("tram", from, to, b[1] - b[0], {i = 1})], [b[1], lay("tram", from, to, b[2] - b[1], {i = 2})]]
		"buoc": return [[0.0, lay("tan", from - d * 5.0, to, 0.5)], [0.6, lay("hien", from, to, b[0] - 0.6)]]
		"goi":
			var l := [[0.0, lay("goi", from, to, b[0])]]; var graves := []
			for i in 4: var q: Vector3 = to + side * [0.0, 1.8, -1.6, 0.6][i] + d * [0.0, 0.7, 0.4, -1.4][i]; graves.append(q); l.append([b[i] - 0.75, lay("mo", from, q, 0.75, {stay = b[3] + 0.9 - b[i]})])
			l.append([b[3] + 0.1, lay("ve", from, to, 0.8, {graves = graves})]); return l
		"tuoc": return [[0.0, lay("tuoc", from, to, b[0])], [b[0], lay("doat", from, to, b[1] - b[0])]]
		"vanh": return [[0.0, lay("vanh", from, to, 0.9)]]
		"quy": return [[0.0, lay("quy", from, to, b[0])], [b[0], lay("luong", from, to, b[1] - b[0], {fan = 3 if rage > 0 else 1})]]
		"chuong": return [[0.0, lay("chuong", from, to, b[0], {beats = b, gate = 0.8})]]
		"bao":
			var l := []; for i in 4: l.append([0.0 if i == 0 else b[i - 1], lay("bao", from, to, b[i] - (0.0 if i == 0 else b[i - 1]), {i = i})])
			return l
		"roi": return [[1.14, lay("roi", from, to, 0.58)]]
		"day": return [[0.0, lay("day", from, to, 2.85)]]
		"khoa": return [[0.0, lay("khoa", from, to, b[0], {beats = b})]]
		"xoay": return [[0.0, lay("xoay", from, to, b[0], {beats = b})]]
	return [[0.0, lay(n, from, to, b[0])]]

func embers(q: Vector3, n: int, a: float, d: float, o := {}) -> void: var e := {c = DUSK, cone = 1.3, speed = 5.0, grav = 4.0, grow = Vector2(0.09, 0.02), stretch = 1.2}; e.merge(o, true); sparks(1, 0, q, n, a, d, e)
func dusk(d: float, r := 1.6) -> void:      # he gathers himself: the light of a sunken sun runs to him
	gather(0.0, d, "lua", m, 3.0); ground(4, m, r, 0, d + 0.25, {c = DUSK, arg = 10.0, env = Vector2(0.15, 0.3)}); sparks(0, 2, m + HIGH, 44, 0, d, {c = DUSK, radius = r * 1.7, whirl = 4.0, late = d * 0.5, grow = Vector2(0.05, 0.13)}); lamp(m + HIGH, 0, d, "lua", 3.0, 6.0)
func arc(q: Vector3, r: float, b: float, a: float, o := {}) -> void:      # a cut: black within, burning at the rim
	var e := {thin = 0.55, d = 0.40, power = 1.5}; e.merge(o, true); slash("lua", q, r, b, a, e); e.power = 1.1; e.thin = 0.78; e.d = float(e.d) * 0.8; slash("thanh", q + Vector3(0, 0.06, 0), r * 1.02, b, a + 0.03, e)
func crack(q: Vector3, b: float, long: float, a: float, d := 2.4) -> void:      # the ground opens along b
	var n := maxi(2, int(long / 1.1)); for j in n: var e := pt(q, (j + 0.6) * long / n * M_, b); var c := a + 0.035 * j; ground(9, e, 0.85, c, d, {el = "lua"}); flames(e, 0.42, c, d * 0.7, 8); _clods(e, 0.55, c)

func _decree(k: String) -> void:
	var side := aim + PI / 2; var beats: Array = o_.get("beats", [w])
	match k:
		"attack3": dusk(w, 1.0); sector("lua", m, aim, 3.7, 1.25, w, {push = 0.3}); arc(m + HIGH, 3.7, aim, w - 0.10, {sweep = 2.5}); embers(pt(m, 2.4 * M_) + HIGH * 0.5, 26, w, 0.8)
		"tram":
			var i: int = o_.get("i", 0); var n: float = [0.8, 0.9, 1.5][i] * (0.6 if o_.has("ghost") else 1.0); var el := "bong" if o_.has("ghost") else "lua"
			if i == 0 and el == "lua": dusk(w)
			if i < 2: sector(el, m, aim, 3.7 + 0.3 * i, 1.25, w, {n = n, push = 0.3}); arc(m + HIGH, 3.7 + 0.3 * i, aim, w - 0.10, {sweep = 2.7, left = i == 1, tilt = [0.18, -0.22][i]}); embers(pt(m, 2.6 * M_) + HIGH * 0.5, 30, w, 0.9); jolt(w, 0.2)
			else:
				strip(el, pt(m, 3.9 * M_), aim, 0.85, 3.8, w, {n = n, push = 0.7}); arc(m + HIGH, 3.6, aim, w - 0.12, {sweep = 2.6, tilt = PI / 2, d = 0.45}); impact("lua", pt(m, 3.0 * M_), 1.3, w, true); crack(m, aim, 7.4, w); embers(pt(m, 3.0 * M_) + HIGH * 0.2, 50, w, 1.1, {speed = 8.0}); lamp(pt(m, 3.5 * M_), w, 0.7, "lua", 9.0, 9.0)
		"dam":
			var ghost := o_.has("ghost"); var el := "bong" if ghost else "thanh"; if not ghost: dusk(w); thread(2, pt(m, 7.5 * M_) + HIGH, m + HIGH, 0.1, w - 0.1, {c = DUSK, wide = 0.18})
			strip(el, pt(m, 4.4 * M_), aim, 0.62, 4.3, w, {n = 0.7 if ghost else 1.3, push = 0.6}); thread(1, m + HIGH, pt(m, 8.8 * M_) + HIGH * 0.8, w, 0.45, {c = VOID_ if ghost else GOLD, wide = 0.55}); if not ghost: thread(1, m + HIGH, pt(m, 8.8 * M_) + HIGH * 0.8, w, 0.30, {c = [Color.WHITE, Color("ff9a3a")], wide = 0.26})
			for j in 4: var q := pt(m, (2.6 + 1.8 * j) * M_) + HIGH; shape(1, 2, q, Vector4(0.35 + 0.12 * j, 0.75 + 0.18 * j, 0.15, 1.0), w + 0.03 * j, 0.45, {c = GOLD, basis = Basis(Vector3.UP, turn_of(aim)) * Basis(Vector3.RIGHT, PI / 2), swell = Vector2(0.4, 1.4), env = Vector2(0.02, 0.8)}); _smoke(pt(m, (1.8 + 1.9 * j) * M_), 0.8, w + 0.03 * j, ASH, SOOT)
			sparks(6, 0, m + HIGH, 40, w, 0.8, {c = GOLD, basis = Basis(Vector3.UP, turn_of(aim)) * Basis(Vector3.RIGHT, PI / 2), cone = 0.25, speed = 13.0, drag = 1.5, grow = Vector2(0.14, 0.03)}); lamp(pt(m, 4.0 * M_), w, 0.4, "thanh", 9.0, 9.0); jolt(w, 0.45)
		"tan":      # he sinks into his own shadow
			cue(0.1, "gom-bong", m, 0.0, 0.4); ground(10, m, 2.3, 0.05, w + 1.0, {env = Vector2(0.25, 0.35)}); sparks(0, 1, m + DIN * 0.6, 60, w * 0.3, w + 0.5, {c = VOID_, radius = 1.3, whirl = 6.0, rise = 1.4, grav = 0.0, grow = Vector2(0.14, 0.03)}); shape(1, 3, m, Vector4(1.3, 0.5, 3.4, 0.8), w - 0.2, 0.7, {c = VOID_, env = Vector2(0.2, 0.5)}); _smoke(m, 1.6, w, Color("3c2a5a"), SOOT)
		"hien":      # and steps out of Cai's
			ground(10, m, 2.6, 0.0, w + 0.7, {env = Vector2(0.15, 0.35)}); shape(1, 3, m, Vector4(0.5, 1.4, 3.6, 0.8), w * 0.25, 0.7, {c = VOID_, env = Vector2(0.15, 0.6)}); sparks(0, 1, m + DIN * 0.5, 60, 0.05, w + 0.3, {c = VOID_, radius = 1.4, whirl = 7.0, rise = 1.7, grav = 0.0, grow = Vector2(0.14, 0.03)})
			sector("bong", m, aim, 3.8, 1.35, w, {n = 1.25, fling = 1.2}); arc(m + HIGH, 3.7, aim, w - 0.05, {sweep = 2.6, left = true, tilt = -0.95, d = 0.42}); impact("bong", pt(m, 2.4 * M_), 1.1, w); embers(pt(m, 2.2 * M_) + HIGH * 0.3, 36, w, 1.0, {c = VOID_, speed = 7.0}); jolt(w, 0.35)
		"goi": dusk(w, 2.0); ground(12, m, 5.5, w * 0.4, w * 0.6 + 1.2, {c = VOID_}); for j in 5: prop_soul(pt(m, 2.0 * M_, aim + (j - 2) * 0.6) + DIN * 0.4, w * 0.4 + 0.08 * j, 1.6, 0.36)
		"mo":      # the ground gives back a blade, and three more round it
			circle("hon", p, 1.25, w, {n = 0.75, push = 0.3}); ground(5, p, 1.5, w * 0.3, float(o_.stay) + w * 0.7, {c = VOID_, power = 0.6})
			for j in 4: var q := p if j == 0 else pt(p, 0.85 * M_, aim + j * 2.094 + p.x); prop("vk-kiem_linh", q + Vector3(0, 1.05 if j == 0 else 0.7, 0), w + 0.03 * j, float(o_.stay), {el = "hon", rise = 1.3, quick = 0.14, scale = 1.75 if j == 0 else 1.15, basis = Basis(Vector3.UP, j * 1.7) * Basis(Vector3.RIGHT, 0.0 if j == 0 else 0.22), melt = 0.12, ghost = true, power = 1.8, sink = 0.0})
			_clods(p, 1.2, w); prop_soul(p + DIN, w, 1.1, 0.42)
		"ve":      # all of them turn to him and come
			for g: Vector3 in o_.graves:
				var d := Vector3(p.x - g.x, 0, p.z - g.z); if d.length() < 0.8: d = Vector3(p.x - m.x, 0, p.z - m.z)
				d = d.normalized(); var end := down(p + d * 1.6); var from := down(p - d * maxf(1.5, g.distance_to(p))); strip("hon", (from + end) / 2, atan2(d.z, d.x), 0.30, from.distance_to(end) / 2, w, {n = 0.55, bare = true}); prop("vk-kiem_linh", from + DIN, w - 0.55, 0.85, {el = "hon", to = end + DIN, quick = 0.62, scale = 1.75, basis = _up_to(d), melt = 0.25, ghost = true, power = 2.4}); thread(1, from + DIN, end + DIN, w, 0.3, {c = [Color("9af2de"), Color("0e4a4a")], wide = 0.16})
			jolt(w, 0.25)
		"tuoc":      # the hand that takes a name: it draws him in and his bell is mute
			dusk(w); var hand := m + Vector3(0, 2.6, 0) + way(aim) * 1.3; strip("bong", pt(m, 4.9 * M_), aim, 0.95, 4.6, w, {n = 0.25, pull = 2.3, mute = true, bare = true}); shape(2, 1, hand, Vector4(0.42, 0, 0, 0), 0.2, w + 0.5, {c = VOID_, swell = Vector2(0.2, 1.3), power = 1.5}); sparks(0, 2, hand, 50, 0.1, w + 0.3, {c = VOID_, radius = 2.2, whirl = 5.0, late = 0.4, grow = Vector2(0.05, 0.14)})
			for j in 5: thread(2, pt(pt(m, 9.0 * M_), (j - 2) * 0.45 * M_, side) + DIN, hand, w - 0.25, 0.75, {c = VOID_, wide = 0.10})
			lamp(hand, w - 0.2, 0.6, "bong", 7.0, 9.0); jolt(w, 0.3)
		"doat": strip("mau", pt(m, 2.7 * M_), aim, 0.68, 2.6, w, {n = 1.5, push = 0.9}); thread(1, m + HIGH, pt(m, 5.3 * M_) + HIGH * 0.7, w, 0.4, {c = DUSK, wide = 0.6}); impact("mau", pt(m, 3.4 * M_), 1.0, w); embers(pt(m, 3.0 * M_) + HIGH * 0.6, 40, w, 0.9, {basis = Basis(Vector3.UP, turn_of(aim)) * Basis(Vector3.RIGHT, PI / 2), cone = 0.7, speed = 9.0}); jolt(w, 0.45)
		"vanh":      # the wheel of the sunken sun leaves his shoulders, and comes home
			var back: bool = o_.get("back", false); var off := 1.50 if back else 0.0; var pace := float(o_.get("pace", 1.0)); if not back: dusk(w)
			strip("lua", pt(m, 3.9 * M_), aim, 1.15, 3.7, w, {n = 0.0, bare = true}); for j in WHEEL.size():
				if back != (j > 4): continue
				var a: float = (WHEEL[j][0] - off) / pace; var q := pt(m, WHEEL[j][1] * M_); blow("ring", q, 1.2, a, {n = 1.1 if back else 1.0, once = true, push = 0.4}); ground(9, q, 1.0, a, 1.9, {el = "lua"}); flames(q, 0.8, a, 1.5, 12); embers(q + DIN * 2.0, 22, a, 0.6, {speed = 6.0}); lamp(q, a, 0.3, "lua", 6.0, 7.0)
			if not back: shape(1, 3, pt(m, 6.4 * M_), Vector4(1.4, 1.5, 2.2, 0.8), 1.35 / pace, 0.6, {c = DUSK, env = Vector2(0.2, 0.4)})
			jolt(w, 0.3)
		"quy":      # one step, and the hall kneels
			dusk(w); circle("da", m, 3.5, w, {n = 0.8, slow = true, big = true, push = 0.5}); for j in 3: ground(3, m, 3.6 + 1.5 * j, w + 0.08 * j, 0.6, {c = GOLD, power = 1.0 - 0.25 * j})
			shape(1, 10, m, Vector4(3.0, 3.4, 0.9, 1.0), w, 0.6, {c = DUSK, swell = Vector2(0.3, 1.1), env = Vector2(0.03, 0.7)}); for j in 9: prop("hq-da", pt(m, 2.7 * M_, aim + j * 0.698), w + 0.02 * j, 0.9, {el = "lua", scale = 0.45 + 0.12 * (j % 3), rise = 0.9, melt = 0.35, turn = j * 1.9})
			linger(m, 5.5, w, 0.6, {n = 0.0, mire = true}, 0.2)
		"luong":
			var f: int = o_.get("fan", 1); for i in f:
				var b := aim + (i - (f - 1) / 2.0) * 0.55; strip("lua", pt(m, 5.0 * M_, b), b, 0.75, 4.4, w, {n = 1.2, push = 0.4, bare = f > 1}); crack(m, b, 9.2, w, 3.2); for j in 4: impact("lua", pt(m, (1.8 + 2.1 * j) * M_, b), 0.75, w + 0.05 * j)
				for j in 4: blow("lane", pt(m, 5.0 * M_, b), 0.5, w + 0.7 + 0.5 * j, {turn = turn_of(b), long = 4.2, n = 0.3})
			arc(m + HIGH, 3.5, aim, w - 0.05, {sweep = 2.6, tilt = -PI / 2.3, left = true}); lamp(pt(m, 4.0 * M_), w, 1.6, "lua", 7.0, 10.0)
		"xoay":      # two turns that draw him in, then the ring breaks outward: next to the king it is quiet
			dusk(w, 2.4); var b := func(i: int) -> float: return beats[mini(i, beats.size() - 1)]
			for i in 2:
				circle("lua", m, 3.8, b.call(i), {n = 0.85, bare = true, wait = w if i == 0 else 0.4}); ground(3, m, 4.2, b.call(i), 0.45, {c = DUSK}); for j in 2: arc(m + HIGH * (0.8 + 0.3 * j), 3.7, aim + PI * j, float(b.call(i)) - 0.14, {sweep = 3.1, left = true, d = 0.36, tilt = 0.12 * (1 if j else -1)})
				embers(m + HIGH, 34, b.call(i), 0.8, {cone = 1.55, speed = 8.0, grav = 2.0}); jolt(b.call(i), 0.25)
			linger(m, 7.5, b.call(0), float(b.call(2)) - float(b.call(0)) - 0.2, {n = 0.0, draw = 2.4}, 0.12); shape(1, 3, m, Vector4(3.4, 2.4, 3.2, 0.7), b.call(0), float(b.call(2)) - float(b.call(0)) + 0.2, {c = DUSK, power = 0.8, env = Vector2(0.2, 0.25)}); sparks(0, 2, m + DIN, 90, b.call(0), float(b.call(2)) - float(b.call(0)), {c = DUSK, radius = 6.5, whirl = 4.0, late = 0.45, life = 0.5, grow = Vector2(0.06, 0.13)})
			band("lua", m, 2.4, 6.6, b.call(2), {n = 1.3, wait = 0.62, fling = 1.6}); shape(1, 10, m, Vector4(5.6, 6.4, 1.3, 1.0), b.call(2), 0.6, {c = DUSK, swell = Vector2(0.45, 1.05), env = Vector2(0.03, 0.7)}); for j in 14: flames(pt(m, 4.6 * M_, j * TAU / 14), 0.9, float(b.call(2)) + 0.02 * (j % 3), 1.1, 10)
			ground(9, m, 6.6, b.call(2), 1.8, {el = "lua"}); lamp(m, b.call(2), 0.7, "lua", 10.0, 12.0); jolt(b.call(2), 0.6)
		"chuong":      # the bell nobody hung: near, then far, then everywhere but for one door
			var l: float = beats[-1]; dusk(w, 2.6); ground(10, m, 11.0, 0, l + 1.0, {env = Vector2(0.15, 0.25)}); prop("hq-chuong", m + Vector3(0, 6.6, 0) - way(aim) * 1.6, 0.15, l + 0.9, {c = GOLD, swell = Vector2(0.2, 3.0), quick = 0.7, swing = 0.32, melt = 0.2, ghost = true, power = 1.8})
			shape(3, 5, m + Vector3(0, 7.4, 0) - way(aim) * 2.4, Vector4(3.4, 0, 0, 0), 0.0, l + 1.0, {c = [Color("ffb060"), Color("5a1408")], env = Vector2(0.2, 0.25), power = 1.2}); var gate := Vector2(turn_of(aim + float(o_.get("gate", 0.0))), 0.42)
			for i in 3:
				var a: float = beats[mini(i, beats.size() - 1)]; var r0: float = [0.0, 3.6, 0.0][i]; var r1: float = [3.6, 7.2, 9.5][i]; var o := {n = [0.9, 0.9, 1.6][i], push = 0.5, wait = w if i == 0 else 0.68, mute = true}; if i == 2: o.gate = gate; o.wait = 0.80
				band("thanh" if i < 2 else "lua", m, r0, r1, a, o); ground(12, m, r1 * 1.1, a, 1.0, {c = GOLD}); ground(3, m, r1 * 1.15, a, 0.6, {c = GOLD}); shape(1, 10, m, Vector4(r1 * 0.88, r1 * 0.98, 1.0 + 0.3 * i, 1.0), a, 0.65, {c = GOLD if i < 2 else DUSK, swell = Vector2(0.4, 1.05), env = Vector2(0.03, 0.7)}); lamp(m + HIGH * 2.0, a, 0.5, "thanh", 9.0, 13.0); jolt(a, 0.3 + 0.2 * i); embers(m + HIGH * 2.4, 40, a, 1.2, {c = GOLD, cone = 1.5, speed = 9.0})
			for j in 18: var c := aim + j * TAU / 18; if absf(angle_difference(turn_of(c), gate.x)) > gate.y + 0.1: flames(pt(m, 7.6 * M_, c), 1.2, l, 1.3, 10); flames(pt(m, 4.6 * M_, c + 0.17), 1.0, l, 1.1, 8)
		"day":      # the wheel lights again: whoever stands too near is thrown back
			ground(10, m, 10.0, 0, w + 2.2, {env = Vector2(0.2, 0.3)}); sparks(0, 2, m + DIN, 110, 0, w, {c = DUSK, radius = 7.0, whirl = 3.0, late = 0.6, life = 1.0, grow = Vector2(0.06, 0.16)}); circle("lua", m, 4.6, w, {n = 0.5, fling = 4.0, bare = true, wait = 1.4}); shape(1, 2, m, Vector4(2.0, 2.6, 11.0, 1.0), w - 0.1, 1.4, {c = DUSK, power = 0.10, env = Vector2(0.06, 0.7)})
			for j in 4: ground(3, m, 4.0 + 2.4 * j, w + 0.10 * j, 0.8, {c = GOLD if j % 2 else DUSK}); shape(1, 10, m, Vector4(4.4 + 2.0 * j, 5.0 + 2.0 * j, 1.6 - 0.25 * j, 1.0), w + 0.08 * j, 0.8, {c = DUSK, swell = Vector2(0.2, 1.1), env = Vector2(0.03, 0.7)})
			for j in 16: flames(pt(m, (3.0 + 1.6 * (j % 3)) * M_, j * TAU / 16), 1.1, w + 0.03 * j, 2.2, 12)
			embers(m + HIGH, 90, w, 1.8, {cone = 1.5, speed = 10.0, grav = 3.0}); lamp(m + HIGH, w - 0.2, 1.8, "lua", 14.0, 16.0); jolt(w * 0.3, 0.25); jolt(w, 0.9)
		"bao":
			var i: int = o_.get("i", 0)
			if i < 3: sector("lua", m, aim, 3.9, 0.95, w, {n = 0.7, push = 0.2}); arc(m + HIGH, 3.8, aim, w - 0.08, {sweep = 2.2, left = i == 1, tilt = [0.25, -0.35, -1.1][i], d = 0.30, thin = 0.62}); embers(pt(m, 2.6 * M_) + HIGH * 0.6, 24, w, 0.7, {speed = 7.0}); jolt(w, 0.15)
			else: strip("thanh", pt(m, 3.4 * M_), aim, 0.60, 3.3, w, {n = 1.4, push = 0.8}); thread(1, m + HIGH, pt(m, 6.8 * M_) + HIGH * 0.8, w, 0.40, {c = GOLD, wide = 0.50}); for g: float in [-1.0, 0.0, 1.0]: slash("lua", pt(m, (2.4 + g) * M_) + HIGH, 0.9, aim, w, {sweep = 5.6, tilt = 0.0, lean = PI / 2, d = 0.35, thin = 0.7}); embers(pt(m, 3.0 * M_) + HIGH * 0.8, 20, w, 0.9, {speed = 9.0})
		"nhay": dusk(w); circle("da", m, 1.6, w, {n = 0.4, push = 0.8}); _smoke(m, 1.8, w, ASH, SOOT)      # off the ground
		"rinh": ground(10, m, 1.9, 0, w + 0.1, {env = Vector2(0.3, 0.4)})      # his shadow over Cai
		"roi":      # the sun comes down, and the wave runs out from it
			circle("lua", m, 2.8, w, {n = 1.6, big = true, push = 0.6}); ground(10, m, 3.6, 0, w, {env = Vector2(0.1, 0.1)}); thread(1, m + Vector3(0, 9.0, 0), m, w - 0.12, 0.45, {c = DUSK, wide = 1.3}); shape(1, 2, m, Vector4(1.5, 2.1, 8.0, 1.0), w, 0.7, {c = DUSK, env = Vector2(0.03, 0.8), power = 0.12})
			band("lua", m, 2.9, 7.0, w + 0.55, {n = 0.9, wait = 0.62, push = 0.8}); for j in 12: flames(pt(m, 5.2 * M_, j * TAU / 12), 0.9, w + 0.50 + 0.01 * j, 1.2, 10); flames(pt(m, 2.4 * M_, j * TAU / 12 + 0.2), 0.7, w, 1.6, 8)
			shape(1, 10, m, Vector4(6.0, 6.9, 1.4, 1.0), w + 0.50, 0.6, {c = DUSK, swell = Vector2(0.45, 1.05), env = Vector2(0.03, 0.7)}); embers(m + DIN, 80, w, 1.4, {cone = 1.4, speed = 11.0}); lamp(m, w, 0.9, "lua", 13.0, 14.0); jolt(w, 0.9); jolt(w + 0.55, 0.4)
		"khoa":      # two walls with one way between them; then half of the way falls, then the other half
			var b1: float = beats[0]; var b2: float = beats[1]; var b3: float = beats[2]; dusk(w, 2.0)
			for g: float in [-1.0, 1.0]:
				var q := pt(pt(m, 4.8 * M_), 2.45 * g * M_, side); strip("lua", q, aim, 0.42, 5.4, b1, {n = 0.6, bare = true}); for j in 11: var e := pt(pt(m, (j - 0.4) * M_), 2.45 * g * M_, side); flames(e, 0.50, b1 + 0.03 * j, 4.6, 9); ground(9, e, 0.75, b1 + 0.03 * j, 4.8, {el = "lua"})
				for j in 10: blow("lane", q, 0.30, b1 + 0.4 + 0.42 * j, {turn = turn_of(aim), long = 5.4, n = 0.30})
				var a := b2 if g < 0 else b3; var c := pt(pt(m, 4.8 * M_), 1.12 * g * M_, side); strip("bong" if g < 0 else "lua", c, aim, 1.02, 4.8, a, {n = 1.2, push = 0.4, wait = a - (b1 if g < 0 else b2)}); for j in 5: impact("bong" if g < 0 else "lua", pt(pt(m, (1.4 + 1.9 * j) * M_), 1.12 * g * M_, side), 0.9, a + 0.04 * j)
				arc(pt(m, 1.0 * g * M_, side) + HIGH, 3.4, aim, a - 0.06, {sweep = 2.4, tilt = PI / 2})
			lamp(pt(m, 5.0 * M_), b1, 4.5, "lua", 5.0, 10.0); jolt(b1, 0.3); jolt(b2, 0.4); jolt(b3, 0.5)
