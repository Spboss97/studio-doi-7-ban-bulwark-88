class_name Spells
extends Fx
## Every skill of the game: Cai's own, the resonance of the ten chapters, the 42 of the monsters, the great spells of the ten kings (the first two of each; the rest in crowns.gd) and their ten follow-ups.
## The places, widths and delays are those of the drawn game (engine.js mobAttack, skills.js special and bossCounter), one pixel = Fx.PX metres.

const MOB := {"rush": "Vồ mồi", "rend": "Cắn xé", "leap": "Nhảy chồm", "shield": "Đập khiên", "charge": "Húc thẳng", "bash": "Phá thế", "double": "Song tiễn", "fan": "Quạt tên", "kite": "Lùi bắn", "pierce": "Tên xuyên giáp", "blink": "Bước ma", "drain": "Hút máu", "chill": "Hơi lạnh", "mend": "Chữa lành", "curse": "Lời nguyền", "thorns": "Gai nhọn", "swoop": "Bổ nhào", "talons": "Vuốt chéo", "twice": "Chém đôi", "cleave": "Chém ngang", "venom": "Dịch độc", "spit": "Phun axít", "mire": "Đầm lầy", "sonic": "Siêu âm", "lance": "Đâm thương", "fire": "Hỏa cầu", "spiral": "Lửa xoáy", "ember": "Than hồng", "web": "Tơ độc", "snare": "Bẫy tơ",
	"howl": "Tiếng hú bầy đàn", "bulwark": "Thành lũy", "rain": "Mưa tên", "shade": "Phân bóng", "wisp": "Đèn dẫn hồn", "feather": "Mưa lông vũ", "scythe": "Lưỡi hái", "geyser": "Suối độc", "hunger": "Cơn khát", "trample": "Giày xéo", "flare": "Bùng cháy", "cocoon": "Kén tơ"}
const KING := {"bolt_down": "Cài Then", "unlock": "Mở Khóa Lòng Đất", "knock": "Ba Tiếng Gõ Cửa", "mow": "Quét Sổ", "roll": "Điểm Danh Người Chết", "open": "Cổng Mở", "shove": "Đẩy Lùi", "lastbell": "Hồi Chuông Đóng Cổng", "thorns": "Rừng Gai Thức Giấc", "bound": "Gạc Xé Trăng", "tide": "Triều Ngược", "souls": "Đò Chở Vong", "siege": "Cổng Thành Đổ", "quake": "Đá Táng Quân", "venom": "Vũ Khúc Nọc Xanh", "coil": "Vòng Siết Đáy Hồ", "cross": "Thập Tự Đỏ", "bells": "Lễ Cầu Hồn", "crystal": "Lồng Pha Lê", "blizzard": "Bão Tuyết Mù", "forge": "Đe Trời Sập", "bolt": "Lưới Lôi Đình", "flight": "Bóng Quạ Bổ Nhào", "talons": "Móng Vuốt Đêm", "breath": "Hỏa Tức Tận Thế", "meteor": "Mưa Tro Sao", "throne": "Phán Quyết Vương Quyền", "eclipse": "Nhật Thực Đen",
	"thicket": "Rừng Khép Vòng", "roots": "Rễ Dò Bước Chân", "eddy": "Xoáy Nước Đen", "lanterns": "Đèn Đưa Tiễn", "pillars": "Bàn Cờ Đá", "watch": "Vòng Canh Đổi Gác", "tail": "Đuôi Quét Đầm", "eggs": "Ổ Trứng Nọc", "choir": "Kinh Nguyện Thiếu Câu", "confess": "Vòng Xưng Tội", "mirrors": "Sáu Mặt Gương Băng", "shelter": "Hơi Thở Cuối Đông", "beats": "Bảy Nhịp Búa", "wheel": "Bánh Xe Sấm", "murder": "Đàn Quạ Vây", "return": "Lông Quạ Quay Về", "wings": "Cánh Quét Biển Lửa", "scales": "Chín Vảy Than",
	"graves": "Nghĩa Địa Trồi Dậy", "antlers": "Rào Gạc", "spring": "Mùa Xuân Cuối Cùng", "hunt": "Cuộc Săn Đêm", "undertow": "Dòng Kéo Đáy", "fares": "Đòi Tiền Đò", "faces": "Ba Khuôn Mặt", "fog": "Ngọn Đèn Trong Sương", "order": "Trận Đồ Đá", "walls": "Tường Thành Ép", "ruin": "Thành Sụp", "candles": "Ngọn Nến Thứ Mười", "flood": "Đầm Độc Dâng", "fangs": "Nanh Khép", "spawn": "Bầy Rắn Con", "hymn": "Thánh Ca Chìm", "pages": "Trang Kinh Cháy", "wax": "Sáp Bịt Chuông", "tithe": "Thuế Máu", "doom": "Ngày Phán Xét", "skates": "Vũ Điệu Băng", "hailstorm": "Mưa Đá Bốn Phương", "lattice": "Khung Cửa Sương", "plates": "Mười Hai Tấm Băng", "chain": "Lồng Xích Sét", "bellows": "Bễ Lò Sấm", "sword": "Thanh Kiếm Gãy", "skyfall": "Lưới Thiên Lôi", "shades": "Ba Cái Bóng", "blades": "Hai Lưỡi Cánh", "nest": "Quạ Về Tổ", "wake": "Đám Tang Quạ", "vents": "Mạch Lửa Ngầm", "square": "Lượn Vòng Thả Lửa", "cinder": "Đất Đã Cháy", "last": "Hơi Thở Cuối"}
const COMBO := ["Rễ truy đuổi", "Dòng hồi lưu", "Kẹp cửa thành", "Nọc vờn chân", "Thánh ấn đôi", "Băng vỡ", "Búa dội", "Ảnh quạ", "Hố dung nham", "Kiếm phán xét"]
const CLANS := ["72de88", "9cb5ce", "67e0f9", "ff8144", "a29cff", "ffcc63", "ff5068", "7af1ce", "c4ee48", "d791ff", "fff3af"]
const CHAPTER := ["la", "hon", "da", "doc", "mau", "bang", "set", "bong", "lua", "thanh", "lua"]      # the element of each throne: the Gatekeeper is the eleventh. For each chapter: its king, its relic, its resonance
const NATURE := {"rend": "mau", "rush": "gio", "leap": "da", "shield": "da", "charge": "da", "bash": "da", "blink": "bong", "drain": "mau", "chill": "bang", "mend": "la", "curse": "bong", "thorns": "la", "swoop": "gio", "talons": "bong", "twice": "", "cleave": "", "venom": "doc", "spit": "doc", "mire": "bun", "sonic": "am", "lance": "thanh", "fire": "lua", "spiral": "lua", "ember": "lua", "web": "to", "snare": "to", "howl": "am", "bulwark": "da", "rain": "", "shade": "bong", "wisp": "hon", "feather": "bong", "scythe": "bong", "geyser": "doc", "hunger": "mau", "trample": "da", "flare": "lua", "cocoon": "to"}
const SKILLS := {"soi": ["rush", "rend", "leap"], "linh_khien": ["shield", "charge", "bash"], "cung_gai": ["double", "kite", "pierce"], "hon_lanh": ["blink", "drain", "chill"], "tu_si_suong": ["mend", "curse", "thorns"], "qua_sat": ["swoop", "rush", "talons"], "linh_xuong": ["twice", "bash", "cleave"], "coc_dam": ["venom", "spit", "mire"], "doi_do": ["drain", "leap", "sonic"], "ky_si": ["charge", "lance", "cleave"], "dom_lua": ["fire", "spiral", "ember"], "nhen_dem": ["web", "venom", "snare"]}
const ELITE := {"soi": "howl", "linh_khien": "bulwark", "cung_gai": "rain", "hon_lanh": "shade", "tu_si_suong": "wisp", "qua_sat": "feather", "linh_xuong": "scythe", "coc_dam": "geyser", "doi_do": "hunger", "ky_si": "trample", "dom_lua": "flare", "nhen_dem": "cocoon"}
const THRONES := [["thorns", "bound", "thicket", "roots", "graves", "antlers", "spring", "hunt"], ["tide", "souls", "eddy", "lanterns", "undertow", "fares", "faces", "fog"], ["siege", "quake", "pillars", "watch", "order", "walls", "ruin", "candles"], ["venom", "coil", "tail", "eggs", "flood", "fangs", "spawn", "hymn"], ["cross", "bells", "choir", "confess", "pages", "wax", "tithe", "doom"], ["crystal", "blizzard", "mirrors", "shelter", "skates", "hailstorm", "lattice", "plates"], ["forge", "bolt", "beats", "wheel", "chain", "bellows", "sword", "skyfall"], ["flight", "talons", "murder", "return", "shades", "blades", "nest", "wake"], ["breath", "meteor", "wings", "scales", "vents", "square", "cinder", "last"], ["throne", "eclipse"], ["bolt_down", "unlock", "knock", "mow", "roll", "open", "shove", "lastbell"]]
const DIN := Vector3(0, 0.95, 0)
var m := Vector3.ZERO; var p := Vector3.ZERO; var aim := 0.0; var who: Node3D; var great := false; var later := []      # later: [second, what is done then with the place where he stands]

func then(a: float, f: Callable) -> void: later.append([a, f]); span = maxf(span, a + 0.1)
func scrub(x: float) -> void:
	while later and x >= float(later[0][0]): var e: Array = later.pop_front(); e[1].call(down(prey[0].global_position) if prey and is_instance_valid(prey[0]) else p)
	super.scrub(x)
func ends() -> float: return maxf(blows.reduce(func(t, b): return maxf(t, b.a), 0.0), float(later[-1][0]) + 0.8 if later else 0.0)      # the second of the last blow

static func skills_of(kind: String, clan_: int) -> Array:      # the three a monster of this clan knows, first the one it likes best
	var l: Array = SKILLS[kind].duplicate(); if clan_ >= 6: l[1] = ELITE[kind]
	if kind == "cung_gai" and clan_ in [2, 5]: l[0] = "fan"      # their archers let four arrows go at once
	if clan_ % 2: l.reverse()
	for i in (clan_ / 2) % 3: l.append(l.pop_front())
	return l

func _set_up(from: Vector3, to: Vector3) -> Spells: m = down(from); p = down(to); aim = atan2(p.z - m.z, p.x - m.x); seed_ = fposmod(from.x * 13.7 + to.z * 7.1, 40.0); return self
func pt(q: Vector3, r: float, b := INF) -> Vector3: var w := aim if b == INF else b; return down(q + Vector3(cos(w), 0, sin(w)) * r * PX)
func way(b: float) -> Vector3: return Vector3(cos(b), 0, sin(b))
func turn_of(b: float) -> float: return PI / 2 - b

func quell(at: Vector3, r: float) -> void:      # the wave of the second chapter: shots near him go out
	for s in shots: if not s.done and age >= s.a and age < s.a + s.d and _shot_at(s, age - s.a).distance_to(at) < r: s.done = true; _burst(s, _shot_at(s, age - s.a))

# ---------------------------------------------------------------- what an element does to a place, r metres wide
func impact(el: String, at: Vector3, r: float, a: float, big := false) -> void:
	at = down(at); var up := at + Vector3(0, 0.12, 0); cue(a, "no-" + (el if el else "phep"), at, clampf(r * 3.0 - 5.0, -6.0, 0.0) + (3.0 if big else 0.0)); jolt(a, 0.10 + r * 0.06); lamp(at, a, 0.55, el, 3.5 + 1.5 * r, 3.0 + 2.0 * r); var n := clampi(int(14 * r), 8, 60)
	match el:
		"lua":
			ground(9, at, r * 1.1, a, 2.4, {el = el}); ground(5, at, r * 1.05, a, 1.5, {el = el}); ground(3, at, r * 1.25, a, 0.45, {el = el}); sparks(8, 6, up, n, a, 1.0, {el = el, radius = r * 0.75, rise = 1.5, grav = 0.0, grow = Vector2(0.34, 0.12) * (0.7 + r * 0.3), late = 0.35}); sparks(1, 0, up, n, a, 0.8, {el = el, cone = 1.2, speed = 5.5, grav = 8.0, grow = Vector2(0.07, 0.02), stretch = 1.4}); _smoke(at, r, a + 0.08, Color("3a2c28"), Color("141012"))
		"bang":
			ground(7, at, r * 1.15, a, 2.6, {el = el}); ground(3, at, r * 1.2, a, 0.4, {el = el}); var c := 1 if r < 0.9 else 3 if r < 1.6 else 5
			for i in c: var q := down(at + (Vector3.ZERO if i == 0 else Vector3(sin(i * 2.4), 0, cos(i * 2.4)) * r * 0.58)); prop("hq-bang", q, a + 0.04 * i, 1.5, {el = el, rise = 1.0, scale = (0.62 + 0.42 * r) * (1.0 if i == 0 else 0.62), turn = i * 1.9, power = 0.8})
			sparks(5, 0, up, n, a, 0.9, {el = el, cone = 1.35, speed = 4.6, grav = 8.0, grow = Vector2(0.10, 0.05)}); sparks(9, 6, up, n, a, 1.5, {el = el, radius = r, rise = 0.6, grav = 0.0, whirl = 1.0, grow = Vector2(0.06, 0.04)}); _smoke(at, r * 0.8, a, Color("cfe8f8"), Color("7fa8c8"), 0.5)
		"la":
			ground(5, at, r * 0.95, a, 1.5, {el = el, power = 0.5}); var c := 1 if r < 0.7 else 3 if r < 1.4 else 6
			for i in c: var q := down(at + (Vector3.ZERO if i == 0 else Vector3(sin(i * 2.4 + 0.5), 0, cos(i * 2.4 + 0.5)) * r * 0.60)); prop("hq-gai", q, a + 0.035 * i, 1.5, {el = el, rise = 1.15, scale = (0.75 + 0.30 * r) * (1.0 if i == 0 else 0.7), turn = i * 2.1})
			sparks(3, 0, up, n, a, 1.3, {el = el, cone = 1.1, speed = 3.6, grav = 3.0, drag = 1.8, grow = Vector2(0.10, 0.08)}); _clods(at, r, a)
		"doc":
			ground(6, at, r * 1.15, a, 2.8, {el = el}); ground(3, at, r * 1.15, a, 0.4, {el = el}); sparks(7, 6, up, n, a, 2.2, {el = el, radius = r * 0.8, rise = 0.55, grav = 0.0, late = 1.2, whirl = 0.7, grow = Vector2(0.05, 0.11)}); sparks(10, 0, up, n, a, 0.9, {el = el, cone = 1.0, speed = 4.4, grav = 9.0, grow = Vector2(0.08, 0.05), stretch = 0.8}); _smoke(at, r, a + 0.1, Color("6f9a2c"), Color("263a10"), 0.8)
		"bong":
			ground(10, at, r * 1.25, a, 1.6, {}); ground(3, at, r * 1.25, a, 0.5, {el = el}); shape(1, 3, at, Vector4(r * 0.5, r * 1.0, 1.7, 0.7), a, 0.9, {el = el, env = Vector2(0.1, 0.6)}); _smoke(at, r, a, Color("4a3a78"), Color("0c0a18")); sparks(0, 1, up, n, a, 1.1, {el = el, radius = r * 0.8, whirl = 6.0, rise = 1.4, grav = 0.0, grow = Vector2(0.09, 0.02)})
		"thanh":
			ground(4, at, r * 1.1, a - 0.1, 1.3, {el = el, arg = 8.0}); shape(1, 2, at, Vector4(r * 0.50, r * 0.62, 4.0, 1.0), a, 0.65, {el = el, power = 0.62, env = Vector2(0.05, 0.85)}); shape(1, 2, at, Vector4(r * 0.16, r * 0.18, 5.5, 1.0), a, 0.5, {el = el, power = 1.1, env = Vector2(0.03, 0.9)}); sparks(6, 6, up, n, a, 1.4, {el = el, radius = r * 0.8, rise = 1.9, grav = 0.0, late = 0.3, grow = Vector2(0.16, 0.04)}); ground(3, at, r * 1.3, a, 0.45, {el = el}); shape(3, 7, at + Vector3(0, 0.5, 0), Vector4(r * 1.1, 0, 0, 0), a, 0.25, {el = el})
		"mau":
			ground(3, at, r * 1.15, a, 0.42, {el = el}); ground(13, at, r * 0.95, a, 1.1, {el = el, turn = turn_of(aim)}); sparks(10, 0, up + Vector3(0, 0.4, 0), n, a, 0.8, {el = el, cone = 1.3, speed = 4.4, grav = 9.0, grow = Vector2(0.075, 0.04), stretch = 1.0}); shape(3, 7, up + Vector3(0, 0.5, 0), Vector4(0.7 * r, 0, 0, 0), a, 0.22, {el = el})
		"da":
			ground(5, at, r * 1.2, a, 1.9, {el = el, power = 0.7}); ground(3, at, r * 1.35, a, 0.45, {el = el, power = 0.7}); _clods(at, r * 1.2, a); _smoke(at, r * 1.1, a, Color("9a8a72"), Color("4a4034"), 0.8)
			for i in (3 if r < 1.1 else 5): var d := Vector3(sin(i * 2.2 + r * 9.0), 0, cos(i * 2.2 + r * 9.0)); prop("hq-da", at + d * r * 0.3, a, 0.85, {scale = 0.20 + 0.07 * (i % 3) + 0.05 * r, to = down(at + d * r * (1.0 + 0.25 * (i % 2))), lob = 0.7 + 0.25 * (i % 3), spin = 7.0, axis = Vector3(d.z, 0.2, -d.x).normalized(), melt = 0.25})
		"gio":
			shape(1, 3, at, Vector4(r * 0.30, r * 0.95, 1.9, 0.8), a, 0.9, {el = el, env = Vector2(0.1, 0.5)}); ground(3, at, r * 1.4, a, 0.5, {el = el}); sparks(1, 1, up, n, a, 0.8, {el = el, radius = r * 0.8, whirl = 9.0, rise = 1.5, grav = 0.0, grow = Vector2(0.09, 0.03), stretch = 1.6}); _smoke(at, r, a, Color("b8c4bc"), Color("6a746c"), 0.4)
		"set":
			strike_down(at, a, el, 1.0 + 0.3 * r); ground(5, at, r * 1.05, a, 1.1, {el = el}); ground(3, at, r * 1.3, a, 0.36, {el = el}); sparks(1, 0, up, n + 8, a, 0.6, {el = el, cone = 1.4, speed = 7.0, grav = 9.0, grow = Vector2(0.08, 0.02), stretch = 1.8})
			for i in 4: var b := i * 1.57 + r * 5.0; thread(0, up, up + Vector3(sin(b), 0.10, cos(b)) * r * 1.1, a + 0.03, 0.32, {el = el, wide = 0.055, jag = 0.22, env = Vector2(0.02, 0.5)})
		"hon", "nuoc":
			ground(3, at, r * 1.25, a, 0.5, {el = el}); shape(1, 10, at, Vector4(r * 0.75, r * 0.98, 0.75 + 0.35 * r, 1.0), a, 0.75, {el = el, swell = Vector2(0.35, 1.05), env = Vector2(0.05, 0.6)}); sparks(10, 0, up, n + 6, a, 0.95, {el = el, cone = 0.8, speed = 5.0, grav = 9.0, grow = Vector2(0.08, 0.05), stretch = 1.0}); ground(6, at, r, a, 1.8, {el = el, power = 0.6})
			if el == "hon": for i in 3: var d := Vector3(sin(i * 2.1), 0, cos(i * 2.1)) * r * 0.45; prop_soul(at + d + Vector3(0, 0.4, 0), a + 0.08 * i, 1.2, 0.34)
		"to":
			ground(8, at, r * 1.15, a, 2.8, {el = el}); sparks(0, 6, up, n, a, 1.2, {el = el, radius = r, rise = 0.7, grav = 0.0, grow = Vector2(0.05, 0.02)})
			for i in 5: var d := Vector3(sin(i * 1.257), 0, cos(i * 1.257)); thread(3, down(at + d * r) + Vector3(0, 0.03, 0), at + Vector3(0, 0.75, 0), a + 0.02 * i, 1.7, {el = el, wide = 0.020, jag = 0.14})
		"bun": ground(15, at, r * 1.15, a, 2.8, {el = el}); sparks(7, 6, up, n, a, 2.2, {el = el, radius = r * 0.8, rise = 0.25, grav = 0.0, late = 1.3, grow = Vector2(0.04, 0.15)}); sparks(12, 0, up, n, a, 0.9, {c = [Color("6a6432"), Color("2c2a14")], cone = 0.9, speed = 4.0, grav = 9.0, grow = Vector2(0.09, 0.07)})
		"am": ground(12, at, r * 1.2, a, 0.9, {el = el}); ground(3, at, r * 1.25, a, 0.5, {el = el}); _smoke(at, r, a, Color("c8b48c"), Color("6a5c44"), 0.35)
		_: ground(3, at, r * 1.2, a, 0.4, {el = el}); ground(5, at, r * 0.9, a, 1.0, {el = el, power = 0.8}); sparks(1, 0, up, n, a, 0.6, {el = el, cone = 1.3, speed = 6.0, grav = 8.0, grow = Vector2(0.07, 0.02), stretch = 1.4}); _smoke(at, r * 0.7, a, Color("a8a090"), Color("5a5448"), 0.4)
	if big: jolt(a, 0.5); ground(3, at, r * 1.9, a + 0.05, 0.6, {el = el, power = 0.6})

func _smoke(at: Vector3, r: float, a: float, light: Color, dark: Color, thick := 1.0) -> void: sparks(2, 5, at + Vector3(0, 0.12, 0), clampi(int(10 * r), 8, 24), a, 1.4, {c = [light, dark], radius = r * 0.25, speed = 1.5 * r, rise = 1.7, grav = 0.0, drag = 2.2, grow = Vector2(0.22, 0.60) * (0.6 + 0.35 * r), power = thick, env = Vector2(0.0, 0.3)})
func _clods(at: Vector3, r: float, a: float) -> void: sparks(12, 0, at + Vector3(0, 0.05, 0), clampi(int(16 * r), 8, 32), a, 0.95, {c = [Color("7a6448"), Color("30261a")], cone = 0.95, speed = 4.6, grav = 10.0, radius = r * 0.5, grow = Vector2(0.075, 0.055)})
func prop_soul(at: Vector3, a: float, d: float, size: float, o := {}) -> Dictionary: var q := {el = "hon", env = Vector2(0.15, 0.5)}; q.merge(o, true); var s := shape(3, 8, at, Vector4(size, 0, 0, 0), a, d, q); s.at0 = at; return s
func strike_down(at: Vector3, a: float, el := "set", w := 1.0) -> void:      # lightning out of the sky
	thread(0, at + Vector3(0.9, 9.0, -0.6), at + Vector3(0, 0.03, 0), a, 0.34, {el = el, wide = 0.26 * w, jag = 0.85, env = Vector2(0.01, 0.55)}); thread(0, at + Vector3(-0.5, 9.0, 0.4), at + Vector3(0.1, 0.03, 0), a + 0.06, 0.24, {el = el, wide = 0.12 * w, jag = 1.1, env = Vector2(0.01, 0.6)}); shape(3, 7, at + Vector3(0, 0.25, 0), Vector4(1.5 * w, 0, 0, 0), a, 0.24, {el = el}); lamp(at + Vector3(0, 1.4, 0), a, 0.3, el, 9.0, 9.0)

# ---------------------------------------------------------------- warnings with their blows
func ring(el: String, q: Vector3, r: float, a: float, wait: float, o := {}) -> void:      # r in pixels; the ground fills up for wait seconds, then it strikes
	var R := r * PX; gather(a, wait, el, q); ground(0, q, R, a, wait, {el = o.get("mark", el), env = Vector2(0.12, 0.05)}); blow("ring", down(q), R, a + wait, o.merged({el = el}))
	if not o.get("bare", false): impact(el, q, R, a + wait, o.get("big", false))
func lane(el: String, q: Vector3, b: float, half: float, long: float, a: float, wait: float, o := {}) -> void:      # q: its middle; long: half its length
	var s := Vector2(half, long) * PX; gather(a, wait, el, q); ground(1, q, s, a, wait, {el = el, turn = turn_of(b), env = Vector2(0.10, 0.05)}); blow("lane", down(q), s.x, a + wait, {el = el, turn = turn_of(b), long = s.y, n = o.get("n", 1.0), slow = o.get("slow", false)})
	if o.get("bare", false): return
	ground(14, q, s * Vector2(1.5, 1.0), a + wait, 0.7, {el = el, turn = turn_of(b)}); jolt(a + wait, 0.25)
func wedge(el: String, r: float, half: float, a: float, wait: float, o := {}) -> void: gather(a, wait, el, m); ground(2, m, r * PX, a, wait, {el = el, turn = turn_of(aim), arg = half, env = Vector2(0.12, 0.05)}); blow("cone", m, r * PX, a + wait, {el = el, turn = turn_of(aim), arg = half, n = o.get("n", 1.0), slow = o.get("slow", false), push = o.get("push", 0.0)})

func volley(kind: String, n: int, fan: float, a: float, o := {}) -> void:      # fan TAU: all round
	var from: Vector3 = o.get("from", m + DIN); var el: String = o.get("el", ""); cue(a, "vung-cung" if kind in ["arrow", "feather"] or kind.begins_with("vk-") else "vung-gay", from)
	for i in n:
		var b: float = o.get("aim", aim) + float(o.get("spin", 0.0)) + (i * TAU / n if fan > 6.0 else (0.0 if n == 1 else (float(i) / (n - 1) - 0.5) * fan)); var s := {kind = "shot", from = from + way(b) * 0.35, dir = way(b), speed = 5.4 * float(o.get("speed", 1.0)), a = a, d = float(o.get("life", 1.5)), r = 0.24, bend = float(o.get("bend", 0.0)), lob = float(o.get("lob", 0.0)), el = el, n = o.get("n", 0.7), slow = o.get("slow", false), push = 0.0, at = from, done = false, parts = []}; s.parts = _dart(kind, s, o); shots.append(s); span = maxf(span, a + s.d)
	shape(3, 7, from, Vector4(0.7, 0, 0, 0), a, 0.2, {el = el}); lamp(from - Vector3(0, 0.6, 0), a, 0.25, el, 3.0, 4.0)

func _dart(kind: String, s: Dictionary, o: Dictionary) -> Array:      # what a shot looks like
	var a: float = s.a; var d: float = s.d; var el: String = s.el; var out := []; var trail := {el = el, late = d * 0.85, life = 0.45, grav = 0.0, speed = 0.4, radius = 0.05, env = Vector2(0, 0.1)}
	var go := func(e: Dictionary) -> Dictionary: e.shot = s; e.el = el; return e
	if s.bend == 0.0: trail.to = s.dir * s.speed * d * 0.85
	match kind:
		"arrow": out.append(prop("vp-mui_ten", s.from, a, d, go.call({aim = true, scale = 1.15 * float(o.get("size", 1.0)), env = Vector2(0, 0.05)}))); trail.merge({grow = Vector2(0.055, 0.02), stretch = 1.6, life = 0.28, speed = 0.15}, true); out.append(sparks(1, 4, s.from, 40, a, d + 0.1, trail))
		"feather": out.append(prop("hq-long", s.from, a, d, go.call({aim = true, spin = 9.0, scale = 1.0}))); trail.merge({grow = Vector2(0.11, 0.07), grav = 1.0}, true); out.append(sparks(4, 4, s.from, 20, a, d + 0.3, trail))
		"soul": out.append(shape(3, 8, s.from, Vector4(0.42, 0, 0, 0), a, d, go.call({env = Vector2(0.05, 0.15)}))); trail.merge({grow = Vector2(0.20, 0.04)}, true); out.append(sparks(0, 4, s.from, 48, a, d + 0.2, trail))
		"skull": out.append(prop("hq-so", s.from, a, d, go.call({aim = true, scale = 1.2}))); trail.merge({grow = Vector2(0.24, 0.08), rise = 0.8}, true); out.append(sparks(8, 4, s.from, 40, a, d + 0.2, trail))
		"glob": out.append(shape(2, 4, s.from, Vector4(0.17, 0, 0, 0), a, d, go.call({env = Vector2(0.04, 0.05)}))); trail.merge({grow = Vector2(0.09, 0.03), grav = 5.0}, true); out.append(sparks(10, 4, s.from, 32, a, d + 0.25, trail)); if s.lob > 0: _landing(s, 0.45)
		"ice": out.append(prop("hq-bang", s.from, a, d, go.call({aim = true, scale = 0.42, spin = 6.0}))); trail.merge({grow = Vector2(0.07, 0.03)}, true); out.append(sparks(9, 4, s.from, 32, a, d + 0.2, trail))
		"star": out.append(shape(3, 7, s.from, Vector4(0.55, 0, 0, 0), a, d * 1.6, go.call({power = 1.4}))); trail.merge({grow = Vector2(0.15, 0.03)}, true); out.append(sparks(6, 4, s.from, 36, a, d + 0.2, trail))
		"silk": out.append(shape(2, 9, s.from, Vector4(0.15, 0, 0, 0), a, d, go.call({}))); out.append(thread(3, s.from, func() -> Vector3: return _shot_at(s, clampf(age - s.a, 0, s.d)), a, d, {el = el, wide = 0.022, jag = 0.18}))
		_: out.append(shape(2, 4, s.from, Vector4(0.21 * float(o.get("size", 1.0)), 0, 0, 0), a, d, go.call({env = Vector2(0.04, 0.05)}))); trail.merge({grow = Vector2(0.28, 0.06), rise = 0.7}, true); if s.bend == 0.0: out.append(sparks(8, 4, s.from, 56, a, d + 0.25, trail))
	if s.bend != 0.0: for i in 9: out.append(shape(2, 4, s.from, Vector4(0.19 - 0.018 * i, 0, 0, 0), a + 0.035 * (i + 1), d - 0.035 * (i + 1), go.call({env = Vector2(0.04, 0.2), power = 0.8 - 0.07 * i})))
	return out
func _landing(s: Dictionary, r: float) -> void: impact(s.el, _shot_at(s, s.d), r, s.a + s.d)

func slash(el: String, at: Vector3, r: float, b: float, a: float, o := {}) -> void:      # a crescent of light: sweep from one side to the other
	var w := float(o.get("sweep", 2.3)); var g := 1.0 if o.get("left", false) else -1.0; var tilt := float(o.get("tilt", 0.0)); shape(0, 0, at, Vector4(r * float(o.get("thin", 0.42)), r, -w / 2 * g, w / 2 * g), a, o.get("d", 0.34), {el = el, basis = Basis(Vector3.UP, turn_of(b)) * Basis(Vector3.BACK, tilt) * Basis(Vector3.RIGHT, float(o.get("lean", 0.0))), env = Vector2(0.0, 0.3), power = o.get("power", 1.0)})

func omen(el: String, d: float, big := false) -> void:      # he gathers himself: light runs to the caster
	gather(0.0, d, el, m, 3.0 if big else 0.0); var r := 1.5 if big else 0.75; ground(4, m, r, 0, d + 0.25, {el = el, arg = 5.0, env = Vector2(0.15, 0.3)}); sparks(0, 2, m + DIN, 48 if big else 24, 0, d, {el = el, radius = r * 1.5, whirl = 4.0, late = d * 0.55, grow = Vector2(0.05, 0.12)}); lamp(m, 0, d, el, 2.0, 3.5)

func jaws(at: Vector3, size: float, a: float, el := "mau") -> void:      # two rows of fangs shut
	for s: float in [1.0, -1.0]: prop("hq-ham_tren" if s > 0 else "hq-ham_duoi", at + Vector3(0, s * 0.62 * size, 0), a - 0.16, 0.55, {el = el, turn = turn_of(aim), scale = size, to = at + Vector3(0, s * 0.10 * size, 0), quick = 0.16, melt = 0.45, ghost = true, power = 2.0})

# ---------------------------------------------------------------- the 42 of the monsters
static func mob(skill: String, from: Vector3, to: Vector3, tint_ := Color.WHITE, caster: Node3D = null) -> Spells:
	var s := Spells.new(); s.tint = tint_; s.who = caster; s._set_up(from, to); s.name = skill; s._mob(skill); return s

static var peace := false      # nobody attacks: for pictures and tests
const RANGE := {"rend": 1.5, "shield": 1.5, "bash": 1.5, "twice": 1.5, "drain": 1.55, "cleave": 1.9, "scythe": 2.3, "hunger": 2.7, "lance": 2.6, "sonic": 2.4, "howl": 2.3, "bulwark": 1.8, "flare": 4.0, "rush": 5.0, "leap": 5.0, "charge": 5.5, "swoop": 5.5, "feather": 4.5, "trample": 5.0}      # from how far a monster uses it; the others from 6.2 metres
## Whether the skill carries the monster itself: [from, to, when, how long, how high], or nothing.
static func leap_of(s: String, from: Vector3, to: Vector3, spell: Spells, off := 0.8) -> Array:
	match s:
		"rush", "leap", "charge", "swoop", "feather", "trample": return [from, to.lerp(from, clampf(off / maxf(from.distance_to(to), off), 0, 1)), T, {"charge": 0.395, "trample": 0.43}.get(s, 0.32), {"leap": 1.5, "swoop": 0.9}.get(s, 0.0)]
		"blink": return [from, spell.pt(to, 49), T + 0.12, 0.02, 0.0]
		"shade": return [from, to + Vector3(sin(spell.aim), 0, -cos(spell.aim)) * 81 * PX, T + 0.12, 0.02, 0.0]
		"kite": return [from, from + (from - to).normalized() * 0.9, T, 0.25, 0.0]
	return []

const T := 0.62      # how long a monster gathers itself before it lets go
func _mob(skill: String) -> void:
	var el: String = NATURE.get(skill, ""); var far := m.distance_to(p); var near := pt(m, 62) + DIN; omen(el, T)
	match skill:
		"rush", "swoop", "charge", "leap", "feather", "trample":
			var long := (m.distance_to(p) / PX + 40.0) / 2; var mid := pt(m, long)
			match skill:
				"rush": lane(el, mid, aim, 26, long, 0, T); _dust_run(long, el); jaws(p + DIN, 0.75, T + 0.24); sparks(1, 4, m + DIN, 40, T, 0.55, {el = el, to = p - m, late = 0.2, speed = 0.5, grav = 0.0, grow = Vector2(0.16, 0.03), stretch = 2.0}); ground(13, p, 0.8, T + 0.24, 1.2, {el = "mau", turn = turn_of(aim)})
				"swoop": lane(el, mid, aim, 28, long, 0, T); ground(10, mid, Vector2(0.7, long * PX), 0, T + 0.3, {turn = turn_of(aim)}); slash(el, p + DIN, 1.5, aim, T + 0.20, {tilt = 1.0}); slash(el, p + DIN, 1.5, aim, T + 0.26, {tilt = -1.0, left = true}); sparks(4, 4, m + DIN * 1.5, 28, T, 1.3, {c = [Color("5a5f74"), Color("1c1e28")], to = p - m - DIN * 0.5, late = 0.3, speed = 1.4, grav = 1.6, grow = Vector2(0.15, 0.12)}); shape(4, 6, m + DIN, Vector4(0.1, 0.9, far, 1.0), T, 0.4, {el = el, turn = turn_of(aim)})
				"charge": lane(el, mid, aim, 34, long, 0, T); _dust_run(long, el); prop("hq-sung", m + DIN, T, 0.42, {el = "thanh", basis = Basis(Vector3.UP, turn_of(aim)) * Basis(Vector3.RIGHT, PI / 2), to = p + DIN, quick = 0.36, scale = 1.25, melt = 0.3, power = 2.4}); shape(4, 6, m + DIN, Vector4(0.9, 0.15, 1.2, 1.0), T, 0.4, {el = "thanh", turn = turn_of(aim)}); impact("da", p, 1.15, T + 0.36)
				"leap": ground(10, p, 1.1, 0, T + 0.30, {}); ring("da", p, 66, 0, T + 0.30, {big = true}); sparks(12, 0, m, 20, T, 0.7, {c = [Color("7a6448"), Color("30261a")], cone = 0.9, speed = 3.5, grav = 9.0, grow = Vector2(0.08, 0.05)}); ground(13, p, 1.0, T + 0.32, 1.3, {el = "mau", turn = turn_of(aim)})
				"feather": lane(el, mid, aim, 24, long, 0, T, {bare = true}); volley("feather", 4, 1.45, T, {el = el}); shape(1, 3, m, Vector4(0.3, 1.0, 2.0, 0.8), T, 0.8, {el = el}); sparks(4, 1, m + DIN, 40, T, 1.6, {c = [Color("4a5078"), Color("14151e")], radius = 0.9, whirl = 5.0, rise = 0.9, speed = 1.6, grav = 0.8, grow = Vector2(0.17, 0.14)})
				"trample": lane(el, mid, aim, 30, long, 0, T, {bare = true}); _dust_run(long, el); for i in 3: ring("da", pt(m, 85.0 * i), 48, T, 0.46 + 0.13 * i, {n = 0.62, slow = true})
		"rend": wedge(el, 85, 1.45, 0, T, {n = 1.32}); jaws(near, 1.0, T); ground(13, pt(m, 55), 0.95, T, 1.4, {el = el, turn = turn_of(aim)}); sparks(10, 0, near, 36, T, 0.8, {el = el, cone = 1.2, speed = 4.8, grav = 9.0, grow = Vector2(0.08, 0.04), stretch = 1.0}); lamp(near, T, 0.3, el)
		"shield": wedge(el, 85, 1.45, 0, T); shape(2, 1, m + DIN, Vector4(1.15, 0, 0, 0), T - 0.1, 1.7, {el = "nuoc", env = Vector2(0.08, 0.35)}); shape(4, 6, near, Vector4(0.2, 1.1, 1.0, 1.0), T, 0.35, {el = el, turn = turn_of(aim)}); shape(3, 7, near, Vector4(1.1, 0, 0, 0), T, 0.28, {el = "thanh"}); sparks(1, 0, near, 32, T, 0.5, {el = "thanh", speed = 6.0, grow = Vector2(0.08, 0.02), stretch = 1.6}); jolt(T, 0.3)
		"bash": wedge(el, 89, 1.45, 0, T, {n = 1.07, push = 0.8}); impact("da", pt(m, 60), 0.8, T); shape(1, 10, pt(m, 60), Vector4(0.6, 0.8, 0.5, 1.0), T, 0.45, {c = [Color("d8c8a8"), Color("7a6a50")], swell = Vector2(0.3, 1.6)}); shape(3, 7, near, Vector4(1.2, 0, 0, 0), T, 0.26, {el = el})
		"twice": wedge(el, 85, 1.45, 0, T); slash(el, m + DIN, 85 * PX * 1.25, aim, T, {tilt = 0.5}); ring(el, m, 84, T, 0.508, {bare = true}); slash(el, m + DIN * 0.9, 84 * PX * 1.2, aim, T + 0.44, {sweep = 6.0, left = true, d = 0.5}); impact("", m, 84 * PX, T + 0.508)
		"cleave": wedge(el, 100, 1.45, 0, T, {n = 1.48}); slash(el, m + DIN, 100 * PX * 1.35, aim, T, {sweep = 3.0, thin = 0.30, d = 0.42, power = 1.3}); ring("da", pt(m, 66), 61, T, 0.54)
		"lance":
			lane(el, pt(m, 80), aim, 20, 80, 0, T, {n = 1.42}); thread(1, m + DIN, pt(m, 185) + DIN, T, 0.42, {el = el, wide = 0.30}); shape(3, 7, pt(m, 161) + DIN, Vector4(1.0, 0, 0, 0), T + 0.05, 0.26, {el = el}); sparks(1, 4, m + DIN, 32, T, 0.45, {el = el, to = way(aim) * 2.8, late = 0.10, speed = 0.8, radius = 0.15, grav = 0.0, grow = Vector2(0.12, 0.02), stretch = 2.0})
			prop("hq-sung", m + DIN, T, 0.5, {el = el, basis = Basis(Vector3.UP, turn_of(aim)) * Basis(Vector3.RIGHT, PI / 2), to = pt(m, 100) + DIN, quick = 0.10, scale = 1.05, melt = 0.5, ghost = true, power = 2.4})
		"scythe":
			wedge(el, 131, 1.45, 0, T, {n = 1.12}); prop("vk-luoi_hai", m + DIN * 1.1, T - 0.12, 0.62, {el = el, basis = Basis(Vector3.UP, turn_of(aim) - 1.9) * Basis(Vector3.RIGHT, PI / 2), spin = 9.0, axis = Vector3.FORWARD, scale = 1.9, melt = 0.35, ghost = true}); slash(el, m + DIN, 131 * PX * 1.2, aim, T, {sweep = 3.6, thin = 0.35, d = 0.5, power = 1.4})
			for g: float in [-1.0, 1.0]: ring(el, pt(m, 90, aim + g * 0.66), 57, T, 0.48)
		"double": volley("arrow", 2, 0.18, T); _bowshot()
		"fan": volley("arrow", 4, 0.63, T); _bowshot()
		"kite": volley("arrow", 1, 0.1, T); _bowshot(); impact("gio", m, 0.7, T); sparks(1, 4, m + DIN, 24, T, 0.5, {el = "gio", to = way(aim) * -36.0 * PX * 2.0, late = 0.15, speed = 0.4, grav = 0.0, grow = Vector2(0.14, 0.03), stretch = 2.0})
		"pierce": lane("thanh", pt(m, 260), aim, 11, 260, 0, T, {bare = true, n = 0.0}); volley("arrow", 1, 0.1, T, {speed = 1.9, el = "thanh", n = 1.0, size = 1.7}); thread(1, m + DIN, m + DIN + way(aim) * 9.0, T, 0.45, {el = "thanh", wide = 0.20}); shape(4, 6, near, Vector4(0.08, 0.6, 1.8, 1.0), T, 0.4, {el = "thanh", turn = turn_of(aim)}); _bowshot()
		"blink": var q := pt(p, 49); impact(el, m, 0.55, T); sparks(0, 4, m + DIN, 48, T, 0.7, {el = el, to = q - m, late = 0.25, speed = 0.5, grav = 0.0, grow = Vector2(0.20, 0.03)}); prop_soul(m + DIN, T, 0.5, 0.6, {el = el}); ring(el, q, 80, T, 0.465)
		"drain": wedge(el, 89, 1.45, 0, T, {n = 1.08}); _leech(p, m, T); ground(13, pt(m, 60), 0.8, T, 1.0, {el = el, turn = turn_of(aim)})
		"hunger": wedge(el, 166, 1.45, 0, T, {n = 0.93}); jaws(pt(m, 100) + DIN, 1.9, T); _leech(p, m, T); ring(el, p, 62, T, 0.535)
		"chill": ring(el, p, 101, T - 0.33, 0.33, {slow = true, big = true}); shape(4, 6, m + DIN, Vector4(0.1, 1.2, far, 0.8), T - 0.3, 0.6, {el = el, turn = turn_of(aim)}); sparks(9, 4, m + DIN, 64, T - 0.35, 1.0, {el = el, to = p - m, late = 0.3, speed = 1.6, grav = 0.5, grow = Vector2(0.07, 0.05)})
		"mend": _bless(m, T); volley("star", 1, 0.12, T, {el = el}); for i in 3: var q := pt(m, 95, aim + 1.4 + i * 1.75); thread(2, q + DIN, m + DIN, T, 0.9, {el = el, wide = 0.10, jag = 0.5}); _bless(q, T + 0.15, 0.6)
		"curse": for i in 2: var q := p if i == 0 else pt(p, 70); var d := 0.54 if i == 0 else 0.84; ground(4, q, (87 if i == 0 else 54) * PX * 1.1, T, d + 0.5, {el = el, arg = 3.0}); ring(el, q, 87 if i == 0 else 54, T, d); prop("hq-so", q - Vector3(0, 0.2, 0), T + d - 0.05, 1.1, {el = el, rise = 1.0, scale = 2.4 if i == 0 else 1.6, turn = turn_of(aim) + PI, melt = 0.5, bob = 0.03, power = 2.4, sink = 0.0, quick = 0.3}); sparks(8, 6, q, 32, T + d, 1.0, {el = el, radius = 0.8, rise = 1.7, grav = 0.0, late = 0.4, grow = Vector2(0.34, 0.10)})
		"thorns": for i: int in [-1, 0, 1]: ring(el, pt(p, i * 74.0, aim + PI / 2), 42, T, 0.5 + i * 0.13)
		"talons": for g: float in [-1.0, 1.0]: var q := pt(p, g * 35, aim + PI / 2); var d := 0.26 if g < 0 else 0.475; ring(el, q, 48, T, d, {bare = true}); ground(13, q, 48 * PX * 1.25, T + d, 1.4, {el = el, turn = turn_of(aim) + g * 0.6}); slash(el, q + DIN * 0.8, 1.15, aim, T + d - 0.05, {tilt = g * 1.05, left = g > 0, power = 1.4}); slash(el, q + DIN, 1.0, aim, T + d, {tilt = g * 0.8, left = g > 0}); sparks(4, 0, q + DIN, 14, T + d, 1.1, {c = [Color("4a5078"), Color("14151e")], speed = 2.4, grav = 2.0, grow = Vector2(0.14, 0.11)}); lamp(q, T + d, 0.3, el)
		"venom": ring(el, p, 75, T, 0.59, {slow = true}); volley("glob", 1, 0.0, T - 0.02, {el = el, lob = 1.6, life = 0.6, speed = far / 0.6 / 5.4, n = 0.0}); ring(el, p, 57, T + 0.67, 0.59, {slow = true, n = 0.72})
		"spit": volley("glob", 3, 0.46, T, {el = el, lob = 0.5, life = clampf(far / 5.4, 0.5, 1.3)}); shape(4, 6, near, Vector4(0.1, 0.7, 1.2, 1.0), T, 0.35, {el = el, turn = turn_of(aim)})
		"mire": ring(el, p, 108, T, 0.775, {slow = true, n = 0.8}); sparks(12, 2, p + Vector3(0, 0.1, 0), 32, T, 0.8, {c = [Color("6a6432"), Color("2c2a14")], radius = 108 * PX, whirl = 3.0, late = 0.3, grow = Vector2(0.09, 0.05)})
		"sonic": wedge(el, 165, PI, 0, T, {n = 0.83, slow = true}); ground(12, m, 165 * PX * 1.1, T, 0.9, {el = el}); _roar(el); ring(el, m, 118, T, 0.52, {slow = true})
		"howl": _roar(el); ring(el, m, 142, T, 0.43, {n = 0.52, slow = true}); for i in 3: var q := pt(m, 110, aim + 1.3 + i * 1.8); sparks(8, 6, q, 24, T + 0.1, 1.3, {el = "mau", radius = 0.35, rise = 1.8, grav = 0.0, late = 0.7, grow = Vector2(0.30, 0.10)}); ground(4, q, 0.7, T + 0.1, 1.3, {el = "mau", arg = 3.0})
		"bulwark": wedge(el, 88, 1.45, 0, T); shape(2, 1, m + DIN, Vector4(1.9, 0, 0, 0), T, 2.0, {el = "thanh"}); _clods(m, 1.6, T); jolt(T, 0.35); for i in 5: var b := aim + (i - 2) * 0.62; var q := pt(m, 92, b); prop("hq-tuong", q, T + 0.05 * absi(i - 2), 1.9, {el = "thanh", rise = 1.3, turn = turn_of(b), scale = 0.78, power = 1.6}); _smoke(q, 0.6, T + 0.05 * absi(i - 2), Color("9a8a72"), Color("4a4034"), 0.7)
		"rain": for i: int in [-1, 0, 1]: var q := pt(p, 76.0 * i, aim + 1.17); var d := 0.71 + i * 0.16; ring("", q, 51, T, d); _arrows(q, 51 * PX, T + d)
		"shade":
			ring(el, m, 69, T, 0.6, {slow = true}); var q := down(p + Vector3(sin(aim), 0, -cos(aim)) * 81.0 * PX); ring(el, q, 93, T, 0.51, {slow = true}); sparks(0, 4, m + DIN, 40, T, 0.6, {el = el, to = q - m, late = 0.2, speed = 0.5, grav = 0.0, grow = Vector2(0.22, 0.03)})
			for i in 5: prop_soul(q + Vector3(sin(i * 1.257), 0.75, cos(i * 1.257)) * Vector3(1.1, 1, 1.1), T + 0.03 * i, 0.9, 0.55, {el = el})
		"wisp": volley("soul", 3, 0.35, T, {el = el, speed = 0.83, slow = true, life = 1.8}); prop("tb-phu_den", m + Vector3(0, 2.3, 0) + way(aim) * 0.4, 0.1, T + 0.9, {el = el, scale = 4.2, bob = 0.05, melt = 0.3, power = 3.0, swell = Vector2(0.1, 1.0)}); lamp(m + DIN * 1.4, 0.1, T + 0.9, el, 5.0, 6.0)
		"geyser": for i in 3: var q := pt(p, 53.0 * i); var r := 47.0 + 13 * i; var d := 0.45 + 0.316 * i; ring(el, q, r, T, d, {slow = true, n = 0.76}); shape(1, 2, q, Vector4(r * PX * 0.42, r * PX * 0.75, 3.0, 1.6), T + d, 0.8, {el = el, power = 1.2, env = Vector2(0.06, 0.6)}); sparks(10, 0, q, 40, T + d, 1.1, {el = el, cone = 0.35, speed = 8.0, grav = 10.0, drag = 0.4, late = 0.25, grow = Vector2(0.12, 0.07), stretch = 1.0})
		"fire": volley("fire", 7, TAU, T, {el = el}); impact(el, m, 0.7, T)
		"spiral": volley("fire", 4, TAU, T, {el = el, bend = 1.5, life = 1.7}); volley("fire", 4, TAU, T, {el = el, spin = 0.62, speed = 0.63, bend = -1.7, life = 1.9}); shape(1, 3, m, Vector4(0.35, 1.0, 2.4, 0.8), T - 0.2, 1.3, {el = el, power = 1.6}); lamp(m, T, 0.9, el, 4.0)
		"ember": ring(el, p, 58, T, 0.47); volley("fire", 2, 0.37, T, {el = el}); sparks(0, 3, p, 48, T, 1.2, {el = el, radius = 1.2, rise = 3.2, drag = 0.3, late = 0.6, life = 0.6, grow = Vector2(0.06, 0.04)})
		"flare": volley("fire", 8, TAU, T, {el = el, speed = 1.17}); ring(el, m, 110, T, 0.485, {big = true}); shape(2, 4, m + DIN, Vector4(1.3, 0, 0, 0), T, 0.45, {el = el, swell = Vector2(0.2, 1.3), env = Vector2(0.02, 0.9)})
		"web": ring(el, p, 70, T, 0.59, {slow = true}); volley("silk", 3, 0.3, T - 0.05, {el = el, life = 0.6, speed = far / 0.6 / 5.4, n = 0.0})
		"snare":
			ring(el, pt(p, 70), 76, T, 0.425, {slow = true}); ring(el, p, 61, T, 0.78, {slow = true})
			for i in 8: var d := Vector3(sin(i * 0.785), 0, cos(i * 0.785)) * 61 * PX; thread(3, down(p + d) + Vector3(0, 0.02, 0), p + Vector3(0, 2.1, 0) + d * 0.12, T + 0.78, 1.1, {el = el, wide = 0.028, jag = -0.25})
		"cocoon":
			for i in 4: ring(el, pt(p, 94, aim + i * TAU / 4), 54, T, 0.595, {slow = true, n = 0.71}); thread(3, pt(p, 94, aim + i * TAU / 4) + Vector3(0, 0.05, 0), p + Vector3(0, 0.9, 0), T + 0.4, 1.8, {el = el, wide = 0.05, jag = 0.2})
			ring(el, p, 64, T, 0.91, {slow = true}); prop("hq-ken", p, T + 0.88, 1.7, {el = el, swell = Vector2(0.1, 1.45), quick = 0.3, swing = 0.12, melt = 0.35, power = 1.6})

func _dust_run(long: float, el: String) -> void:
	for i in 5: _smoke(pt(m, long * 2 * i / 4.6), 0.55, T + 0.06 * i, Color("a89878"), Color("5a5040"), 0.6)
	sparks(12, 4, m + Vector3(0, 0.06, 0), 32, T, 1.0, {c = [Color("7a6448"), Color("30261a")], to = p - m, late = 0.3, speed = 2.6, grav = 9.0, cone = 1.2, grow = Vector2(0.07, 0.05)}); lamp(p, T + 0.25, 0.25, el, 2.0)
func _bowshot() -> void: sparks(1, 0, pt(m, 40) + DIN, 14, T, 0.3, {speed = 3.0, grav = 0.0, grow = Vector2(0.06, 0.02), stretch = 1.6})
func _leech(from: Vector3, to: Vector3, a: float) -> void:
	for i in 3: thread(2, from + DIN + Vector3(0, 0.2 * (i - 1), 0), to + DIN, a, 0.9, {el = "mau", wide = 0.15 - 0.03 * i, jag = 0.35 + 0.2 * i, seed = i * 2.1})
	sparks(10, 4, from + DIN, 40, a, 1.0, {el = "mau", to = to - from, late = 0.5, life = 0.4, speed = 0.8, grav = 0.0, grow = Vector2(0.09, 0.04)}); _bless(to, a + 0.35, 0.7, "mau")
func _bless(at: Vector3, a: float, r := 1.0, el := "la") -> void: ground(16, at, r * 1.2, a, 1.3, {el = el, arg = 7.0}); sparks(6 if el != "la" else 11, 6, at, 26, a, 1.5, {el = el, radius = r * 0.7, rise = 1.4, grav = 0.0, whirl = 1.5, late = 0.5, grow = Vector2(0.10, 0.04)}); shape(1, 2, at, Vector4(r * 0.55, r * 0.6, 2.2, 1.0), a, 0.9, {el = el, power = 0.6}); lamp(at, a, 0.8, el, 2.2)
func _roar(el: String) -> void:
	jolt(T, 0.3)
	for i in 3: shape(4, 6, m + DIN * 1.3, Vector4(0.12, 1.3 + 0.3 * i, 1.9 + 0.6 * i, 0.8), T + 0.10 * i, 0.55, {el = el, basis = Basis(Vector3.UP, turn_of(aim)) * Basis(Vector3.RIGHT, -0.35), power = 1.3 - 0.3 * i})
func _arrows(q: Vector3, r: float, a: float, id := "vp-mui_ten", n := 7, size := 1.2) -> void:      # they fall and stay stuck in the ground
	for i in n: var d := Vector3(sin(i * 2.4), 0, cos(i * 2.4)) * r * 0.85 * sqrt(float(i) / n); prop(id, down(q + d) + Vector3(0, 0.62 * size, 0), a - 0.26 + 0.022 * i, 1.4, {fall = 6.5, quick = 0.26, scale = size, basis = Basis(Vector3(1, 0, 0.4).normalized(), PI + 0.22), melt = 0.3})

# ---------------------------------------------------------------- what some clans add: 3 burns when it dies, 8 leaves poison, 9 calls lightning, 10 wears a crown
static func clan(variant: int, from: Vector3, to: Vector3) -> Spells:
	var s := Spells.new(); s._set_up(from, to)
	match variant:
		3: s.ring("lua", s.m, 78, 0, 0.35)
		8: s.ring("doc", s.p, 47, 0, 0.89, {slow = true, n = 0.61})
		9: s.ring("set", s.p, 68, 0, 0.62, {n = 1.27})
		10: s._bless(s.m, 0, 0.9, "thanh"); s.prop("tb-mu_vua", s.m + Vector3(0, 0.6, 0), 0.0, 1.4, {el = "thanh", bob = 0.05, spin = 1.4, melt = 0.4, power = 2.4})
	return s

# ---------------------------------------------------------------- the 20 great spells of the kings
const W := 1.05      # the warning before each
static func king(spell: String, from: Vector3, to: Vector3) -> Spells:
	if spell in Crowns.MORE: return Crowns.of(spell, from, to)
	if spell in Crowns2.LATE: return Crowns2.of(spell, from, to)
	if spell in Crowns3.GATE: return Crowns3.of(spell, from, to)
	var s := Spells.new(); s._set_up(from, to); s.name = spell; s._king(spell); return s

func crown(el: String, q: Vector3, n: int, r: float, b: float, d: float, spin := 0.0, slow := false) -> void: for i in n: ring(el, pt(q, r, spin + i * TAU / n), b, d, W, {slow = slow})
func hop(to: Vector3, a: float, d: float) -> void: ground(10, to, 1.2, a - d, d, {}); sparks(0, 4, m + DIN, 32, a - d, d, {el = "", to = to - m, late = d * 0.6, speed = 0.4, grav = 0.0, grow = Vector2(0.16, 0.03)})

func _king(spell: String) -> void:
	match spell:
		"thorns": omen("la", W, true); for i: int in [-1, 0, 1]: var b := aim + i * 0.3; var q := pt(p, 95.0 * i, aim + PI / 2); var d := absi(i) * 0.37; lane("la", q, b, 23, 155, d, W, {slow = true}); for j in 7: impact("la", pt(q, -140.0 + 46 * j, b), 0.52, d + W + 0.05 * j)
		"bound": omen("la", W, true); hop(p, W, 0.5); ring("la", p, 102, 0, W, {big = true}); crown("la", p, 7, 161, 56, 0.54, 0.2); shape(3, 5, p + Vector3(0, 4.6, 0) - way(aim) * 1.5, Vector4(1.4, 0, 0, 0), 0.1, W + 0.5, {c = [Color("cfe4ff"), Color("5a78c0")], env = Vector2(0.2, 0.3)}); for g: float in [-1.0, 1.0]: slash("thanh", p + DIN, 3.0, aim, W - 0.05, {tilt = g * 1.1, left = g > 0, thin = 0.55, d = 0.5, power = 1.4})
		"tide": omen("nuoc", W, true); for i: int in [-1, 0, 1]: var q := pt(p, 160.0 * i, 0); var d := (i + 1) * 0.31; lane("nuoc", q, PI / 2, 50, 340, d, W, {slow = true}); for j in 6: impact("nuoc", pt(q, -300.0 + 120 * j, PI / 2), 0.95, d + W + 0.07 * j)
		"souls": omen("hon", W, true); for g: float in [-1.0, 1.0]: var q := pt(p, 275 * g, 0); var d := 0.3 if g > 0 else 0.0; ring("hon", q, 45, 0, W); prop("hq-thuyen", down(q) - Vector3(0, 0.1, 0), W - 0.2, 2.4, {el = "hon", rise = 1.0, turn = -g * PI / 2, to = q - Vector3(g * 1.6, 0.1, 0), quick = 2.4, bob = 0.05, melt = 0.25, scale = 1.35, power = 2.6}); volley("soul", 7, 1.82, W + d, {el = "hon", from = q + DIN, aim = PI if g > 0 else 0.0, speed = 0.85, life = 1.9}); lamp(q, W, 2.0, "hon", 5.0, 6.0)
		"siege": omen("da", W, true); var q := pt(p, 95); var half := m.distance_to(q) / PX / 2; lane("da", pt(m, half), aim, 51, half, 0, W); ring("da", q, 128, 0.42, W, {big = true}); prop("hq-cong", q, W + 0.16, 1.9, {el = "lua", fall = 6.5, quick = 0.26, turn = turn_of(aim), scale = 1.15, melt = 0.3, power = 2.0}); for i in 5: _smoke(pt(m, half * 2 * i / 4.5), 0.8, W + 0.05 * i, Color("a89878"), Color("5a5040"))
		"quake":
			omen("da", W, true); ring("da", p, 105, 0, W, {big = true})
			for g: float in [-1.0, 1.0]: ring("da", pt(p, 162 * g, 0), 95, 0.46, W)
			volley("rock", 9, TAU, W + 0.22, {el = "da", speed = 0.9, size = 0.9})
			for i in 3: prop("hq-da", pt(p, 162.0 * (i - 1), 0), W + 0.46 * absi(i - 1) - 0.3, 1.5, {el = "da", fall = 7.0, quick = 0.3, scale = 3.0 - 0.5 * absi(i - 1), melt = 0.35, turn = i * 1.3})
		"venom": omen("doc", W, true); shape(1, 3, p, Vector4(0.8, 3.6, 2.2, 0.8), W, 1.6, {el = "doc", power = 0.8}); for i in 10: ring("doc", pt(p, 22.0 * i, aim + i * 0.83), 64, 0.1 * i, W, {slow = true})
		"coil": omen("doc", W, true); crown("doc", p, 8, 175, 61, 0, aim, true); crown("doc", p, 5, 68, 70, 0.63, aim, true); prop("hq-ran", p - Vector3(0, 0.05, 0), W - 0.35, 2.3, {el = "doc", rise = 0.9, quick = 0.35, swell = Vector2(2.9, 1.25), spin = -1.6, scale = 1.0, melt = 0.25, power = 2.4})
		"cross": omen("mau", W, true); prop("hq-thap_tu", p, 0.2, W + 1.9, {el = "mau", fall = 5.0, quick = 0.4, scale = 2.2, turn = turn_of(aim) + PI, melt = 0.25, power = 2.6}); impact("mau", p, 1.2, W); impact("mau", p, 1.6, W + 0.65); for i in 4: var b := (i % 2) * PI / 2 + (0.785 if i > 1 else 0.0); var d := 0.65 if i > 1 else 0.0; lane("mau", p, b, 30, 370, d, W); for j in 6: shape(1, 2, pt(p, -300.0 + 120 * j, b), Vector4(0.30, 0.36, 3.2, 1.0), d + W + 0.03 * absi(j - 3), 0.6, {el = "mau", power = 1.1})
		"bells": omen("thanh", W, true); volley("skull", 10, TAU, W + 0.315, {el = "hon", speed = 0.8}); for i in 4: var q := pt(p, i * 92.0 - 80); var d := i * 0.285; ring("hon", q, 78, d, W); prop("hq-chuong", q + Vector3(0, 1.7, 0), d + W - 0.5, 1.5, {el = "thanh", swell = Vector2(0.2, 1.0), quick = 0.35, swing = 0.5, scale = 1.05, melt = 0.35, power = 2.6}); ground(12, q, 1.7, d + W, 0.9, {el = "thanh"})
		"crystal": omen("bang", W, true); crown("bang", p, 6, 159, 53, 0, 0, true); ring("bang", p, 113, 0.54, W, {slow = true, big = true}); volley("ice", 12, TAU, W + 0.55, {el = "bang", from = p + DIN}); shape(2, 1, p + DIN, Vector4(2.7, 0, 0, 0), W, 1.0, {el = "bang", power = 1.2}); for i in 12: prop("hq-bang", pt(p, 159, i * TAU / 12), W + 0.02 * i, 1.8, {el = "bang", rise = 1.0, scale = 1.5 if i % 2 else 1.9, turn = i * 1.7})
		"blizzard":
			omen("bang", W, true); for i: int in [-1, 0, 1]: lane("bang", pt(p, 173.0 * i, 0), PI / 2, 24, 350, 0, W, {slow = true}); lane("bang", pt(p, 155.0 * i, PI / 2), 0, 28, 555, 0.6, W, {slow = true}); for j in 4: impact("bang", pt(pt(p, 173.0 * i, 0), -240.0 + 160 * j, PI / 2), 0.6, W + 0.05 * j)
			sparks(9, 3, p, 256, 0, 3.0, {el = "bang", radius = 6.5, rise = 5.0, drag = 2.2, late = 1.8, life = 1.2, grow = Vector2(0.09, 0.07)}); shape(1, 3, p, Vector4(2.0, 5.0, 3.4, 0.7), W - 0.3, 2.0, {el = "bang", power = 0.5}); sparks(1, 3, p, 128, 0, 2.6, {el = "bang", radius = 6.5, rise = 5.0, drag = 5.0, late = 1.6, life = 0.7, grow = Vector2(0.06, 0.04), stretch = 1.4})
		"forge": omen("set", W, true); ring("set", p, 135, 0, W, {big = true}); prop("vk-bua_sam", p + Vector3(0, 1.2, 0), W - 0.55, 1.5, {el = "set", fall = 7.0, quick = 0.55, scale = 3.6, basis = Basis(Vector3.UP, turn_of(aim)) * Basis(Vector3.RIGHT, PI * 0.80), melt = 0.35, power = 3.0}); volley("star", 12, TAU, W + 0.12, {el = "set", from = p + DIN}); volley("star", 10, TAU, W + 0.46, {el = "set", spin = 0.23, from = p + DIN}); for i in 6: strike_down(pt(p, 150, i * TAU / 6), W + 0.05 + 0.06 * i, "set", 0.8)
		"bolt": omen("set", W, true); for i in 5: var q := pt(p, (i - 2) * 109.0, aim + PI / 2); var d := 0.55 if i % 2 else 0.0; lane("set", q, aim, 26, 370, d, W); thread(0, pt(q, -360, aim) + Vector3(0, 0.3, 0), pt(q, 360, aim) + Vector3(0, 0.3, 0), d + W, 0.4, {el = "set", wide = 0.22, jag = 0.5}); for j in 2: strike_down(pt(q, -180.0 + 260 * j + 50 * (i % 3), aim), d + W + 0.05 * j, "set", 0.8)
		"flight": omen("bong", W, true); lane("bong", p, aim, 53, 370, 0, W); lane("bong", p, aim - 0.15, 54, 370, 0.61, W); ring("bong", pt(p, 170), 80, 0.28, W); _crows(pt(p, -420), pt(p, 420), W - 0.3, 12, 1.5); _crows(pt(p, 420, aim - 0.15), pt(p, -420, aim - 0.15), W + 0.35, 12, 1.5)
		"talons": omen("bong", W, true); volley("feather", 7, 1.73, W + 0.4, {el = "bong"}); _crows(m + Vector3(0, 1, 0), pt(p, 300) + Vector3(0, 1, 0), W, 8, 1.0); for i: int in [-1, 0, 1]: var q := pt(p, i * 119.0, aim + PI / 2); var d := (i + 1) * 0.205; lane("bong", q, aim - 0.52, 31, 172, d, W, {bare = true}); ground(13, q, Vector2(0.9, 172 * PX), d + W, 1.6, {el = "bong", turn = turn_of(aim - 0.52)}); slash("bong", q + DIN, 2.6, aim - 0.52, d + W - 0.04, {tilt = 1.2, d = 0.45, power = 1.5}); slash("bong", q + DIN * 1.2, 2.3, aim - 0.52, d + W, {tilt = 1.0, d = 0.45}); jolt(d + W, 0.3); lamp(q, d + W, 0.35, "bong", 5.0)
		"breath":
			omen("lua", W, true); for i: int in [-2, -1, 0, 1, 2]: var b := aim + i * 0.28; var d := (i + 2) * 0.165; lane("lua", pt(m, 275, b), b, 32, 137, d, W); lane("lua", pt(m, 100, b), b, 22, 60, d, W, {bare = true}); shape(4, 2, m + DIN * 1.4, Vector4(0.12, 0.85, 7.0, 0.9), d + W, 0.6, {el = "lua", basis = Basis(Vector3.UP, turn_of(b)) * Basis(Vector3.RIGHT, 0.10), power = 0.7}); sparks(8, 4, m + DIN * 1.4, 56, d + W, 1.2, {el = "lua", to = way(b) * 7.2 - DIN * 1.1, late = 0.45, life = 0.7, speed = 1.7, grav = -0.8, grow = Vector2(0.30, 0.50), power = 0.7}); impact("lua", pt(m, 330, b), 0.9, d + W + 0.15); volley("fire", 4, 0.36, d + W, {el = "lua", aim = b, speed = 1.15})
		"meteor": omen("lua", W, true); volley("fire", 12, TAU, W + 0.3, {el = "lua"}); for i in 7: var q := pt(p, 84.0 * sqrt(float(i)), 2.4 * i); var d := 0.174 * i; ring("lua", q, 79, d, W, {big = i == 0}); prop("hq-thien_thach", q + Vector3(0, 0.2, 0), d + W - 0.42, 0.75, {el = "lua", fall = 9.0, quick = 0.42, scale = 1.5, spin = 5.0, axis = Vector3(0.6, 0.2, 0.7).normalized(), melt = 0.35, power = 2.6}); sparks(8, 4, q + Vector3(0, 9.0, 0), 56, d + W - 0.42, 0.8, {el = "lua", to = Vector3(0, -8.8, 0), late = 0.40, life = 0.40, speed = 0.5, grav = 0.0, grow = Vector2(0.55, 0.15)})
		"throne": omen("thanh", W, true); ring("thanh", p, 100, 0, W, {big = true}); crown("thanh", p, 6, 150, 58, 0.38); crown("thanh", p, 12, 244, 60, 0.79); volley("star", 8, TAU, W + 0.35, {el = "thanh", from = p + DIN}); for j in 3: var n: int = [1, 6, 12][j]; for i in n: var q := pt(p, [0.0, 150.0, 244.0][j], i * TAU / n); var d: float = [0.0, 0.38, 0.79][j]; prop("vk-vo_danh" if j else "vk-kiem_linh", q + Vector3(0, 1.45 if j else 2.0, 0), d + W - 0.28, 1.5, {el = "thanh", fall = 7.0, quick = 0.26, scale = 1.6 if j else 2.4, basis = Basis(Vector3.UP, i * TAU / n) * Basis(Vector3.RIGHT, PI), melt = 0.35, power = 3.0})
		"eclipse":
			omen("bong", W, true); shape(3, 5, p + Vector3(0, 5.2, 0), Vector4(2.6, 0, 0, 0), 0.0, W + 1.7, {c = [Color("ffcf8a"), Color("7a2c08")], env = Vector2(0.2, 0.25), power = 1.3}); ground(10, p, 7.0, 0, W + 1.7, {env = Vector2(0.2, 0.25)})
			for i in 4: var b := aim + PI / 4 * i; var d := 0.248 * i; lane("bong", p, b, 28, 370, d, W); thread(1, p + Vector3(0, 5.2, 0), pt(p, 340, b) + Vector3(0, 0.1, 0), d + W, 0.5, {el = "thanh", wide = 0.35}); thread(1, p + Vector3(0, 5.2, 0), pt(p, -340, b) + Vector3(0, 0.1, 0), d + W, 0.5, {el = "thanh", wide = 0.35}); volley("skull", 6, TAU, d + W, {el = "bong", aim = aim + 0.27 * i, speed = 0.84 + 0.09 * i, from = p + DIN})

func _crows(from: Vector3, to: Vector3, a: float, n: int, d: float) -> void:
	var side := (to - from).normalized().cross(Vector3.UP)
	for i in n: var o := side * (0.55 * sin(i * 2.4) * sqrt(i * 1.0) * 0.55) + Vector3(0, 0.9 + 0.30 * cos(i * 1.7), 0); prop("hq-qua", from + o, a + 0.035 * i, d * 0.7, {el = "bong", to = to + o, basis = Basis(Vector3.UP, yaw(to - from)) * Basis(Vector3.BACK, 0.35 * sin(i * 1.9)), scale = 1.0 + 0.35 * sin(i * 3.1), bob = 0.14, power = 2.4, melt = 0.15})
	sparks(4, 4, from + DIN, 64, a, d + 0.9, {c = [Color("4a5078"), Color("14151e")], to = to - from, late = d * 0.7, life = 1.0, speed = 1.3, grav = 1.4, grow = Vector2(0.15, 0.12)}); sparks(2, 4, from + DIN, 48, a, d + 0.8, {c = [Color("3a3060"), Color("08070e")], to = to - from, late = d * 0.7, life = 0.8, speed = 0.9, grav = 0.0, grow = Vector2(0.30, 0.70)})

# ---------------------------------------------------------------- when a king is hurt he answers where you fled
static func counter(chapter: int, from: Vector3, to: Vector3) -> Spells: var s := Spells.new(); s._set_up(from, to); s.name = "combo"; s._counter(chapter); return s
func _counter(c: int) -> void:
	var el: String = CHAPTER[c - 1]; var d := 0.70; omen(el, d); var at := func(r: float, b: float) -> Vector3: return pt(p, r, b)
	match c:
		1: ring("la", p, 82, 0, d, {slow = true}); ring("la", at.call(114, aim), 52, 0.175, d, {slow = true}); for i in 4: impact("la", pt(m, m.distance_to(p) / PX * (i + 1) / 5.0), 0.45, d * (i + 1) / 5.0)
		2: lane("nuoc", p, aim + PI / 2, 44, 290, 0, d); volley("soul", 4, 1.55, d, {el = "hon", speed = 0.83}); for j in 5: impact("nuoc", pt(p, -240.0 + 120 * j, aim + PI / 2), 0.85, d + 0.06 * j)
		3: for g: float in [-1.0, 1.0]: var q: Vector3 = at.call(98 * g, aim + PI / 2); lane("da", q, aim, 46, 290, 0, d); prop("hq-cong", q, d - 0.25, 1.5, {el = "lua", to = pt(p, 40 * g, aim + PI / 2), quick = 0.3, turn = turn_of(aim) + PI / 2, scale = 0.95, melt = 0.35, swell = Vector2(0.6, 1.0)}); impact("da", q, 0.9, d)
		4: for j in 3: ring("doc", at.call(66, aim + TAU * j / 3), 54, j * 0.09, d, {slow = true})
		5: ring("mau", p, 85, 0.135, d); ring("mau", pt(p, 190), 88, 0, d); for q: Vector3 in [p, pt(p, 190)]: ground(4, q, 1.7, 0, d + 0.6, {el = "mau", arg = 4.0}); prop("hq-thap_tu", q, d - 0.2, 1.4, {el = "mau", fall = 5.0, quick = 0.25, scale = 1.5, turn = turn_of(aim) + PI, melt = 0.35, power = 2.6})
		6: ring("bang", p, 109, 0, d, {slow = true, big = true}); volley("ice", 9, TAU, d, {el = "bang", spin = 0.3, speed = 1.19, from = p + DIN})
		7: lane("set", p, aim, 42, 290, 0, d); lane("set", p, aim + PI / 2, 28, 290, 0.22, d); prop("vk-bua_sam", p + Vector3(0, 1.0, 0), d - 0.35, 1.2, {el = "set", fall = 5.0, quick = 0.35, scale = 2.5, basis = Basis(Vector3.UP, turn_of(aim)) * Basis(Vector3.RIGHT, PI * 0.80), melt = 0.35, power = 3.0}); impact("set", p, 1.1, d); for j in 4: strike_down(pt(p, 170, aim + j * PI / 2), d + 0.10 + 0.05 * j)
		8: lane("bong", p, aim - 0.35, 36, 290, 0, d); _crows(pt(p, -330, aim - 0.35), pt(p, 330, aim - 0.35), d - 0.2, 9, 1.0); volley("feather", 5, 1.4, d, {el = "bong", spin = -0.2, speed = 1.3})
		9: ring("lua", p, 112, 0, d, {big = true}); shape(1, 2, p, Vector4(1.1, 1.5, 4.0, 1.3), d, 0.9, {el = "lua", power = 1.5}); for g: float in [-1.0, 1.0]: ring("lua", at.call(158, aim + g * 1.45), 82, 0.164, d)
		11: lane("lua", p, aim, 44, 290, 0, d); for g: float in [-1.0, 1.0]: ring("da", at.call(112 * g, aim + PI / 2), 66, 0.22, d); prop("hq-cong", at.call(112 * g, aim + PI / 2), d, 0.9, {el = "lua", fall = 4.0, quick = 0.22, scale = 0.8, turn = turn_of(aim), melt = 0.35, power = 1.8})
		10: volley("star", 7, TAU, d, {el = "thanh", spin = -0.19, speed = 1.13}); for g: float in [1.0, -1.0]: var b := aim + 0.67 * g; var w := 0.0 if g > 0 else 0.16; lane("thanh", p, b, 34, 290, w, d); prop("vk-vo_danh", pt(p, -200, b) + DIN, w + d - 0.05, 0.6, {el = "thanh", to = pt(p, 200, b) + DIN, quick = 0.35, basis = Basis(Vector3.UP, turn_of(b)) * Basis(Vector3.RIGHT, PI / 2), scale = 2.4, melt = 0.4, power = 3.2})

# ---------------------------------------------------------------- Cai's own
## Where a weapon meets a body.
static func spark(at: Vector3, el: String, strong := false) -> Spells:
	var s := Spells.new(); var k := 1.35 if strong else 1.0; s.shape(3, 7, at, Vector4(0.75 * k, 0, 0, 0), 0, 0.2, {el = el}); s.sparks(1, 0, at, 22, 0, 0.42, {el = el, speed = 5.5 * k, grav = 7.0, grow = Vector2(0.075, 0.02), stretch = 1.6}); s.lamp(at - Vector3(0, 0.6, 0), 0, 0.2, el, 2.5 * k, 3.0); s.jolt(0, 0.10 * k)
	match el:
		"lua": s.sparks(8, 0, at, 12, 0, 0.6, {el = el, speed = 1.4, grav = -2.0, grow = Vector2(0.24, 0.08)})
		"bang": s.sparks(5, 0, at, 12, 0, 0.7, {el = el, speed = 3.2, grav = 7.0, grow = Vector2(0.09, 0.04)}); s.sparks(9, 0, at, 12, 0, 0.8, {el = el, speed = 1.2, grav = 0.4, grow = Vector2(0.07, 0.05)})
		"doc": s.sparks(7, 0, at, 12, 0, 0.8, {el = el, speed = 1.2, grav = -0.6, grow = Vector2(0.05, 0.10)})
		"mau": s.sparks(10, 0, at, 16, 0, 0.6, {el = el, speed = 3.6, grav = 9.0, grow = Vector2(0.07, 0.04), stretch = 1.0})
		"la": s.sparks(3, 0, at, 12, 0, 0.9, {el = el, speed = 2.2, grav = 2.0, grow = Vector2(0.09, 0.07)})
		"thanh": s.sparks(6, 0, at, 10, 0, 0.7, {el = el, speed = 1.8, grav = -0.8, grow = Vector2(0.16, 0.05)})
		"bong", "hon": s.sparks(2, 0, at, 8, 0, 0.7, {c = [Color("4a3a78") if el == "bong" else Color("3a8a80"), Color("0c0a18")], speed = 0.9, grav = -0.5, grow = Vector2(0.14, 0.34)})
		"set": for i in 3: s.thread(0, at, at + Vector3(sin(i * 2.1), 0.3, cos(i * 2.1)) * 0.9, 0, 0.22, {el = el, wide = 0.05, jag = 0.2})
	return s

## The last blow of a row lets the element of the weapon out. b: which way he looks (yaw).
static func finish(kind: String, el: String, at: Vector3, b: float, forge := 1) -> Spells:
	var s := Spells.new(); var d := Vector3(sin(b), 0, cos(b)); s._set_up(at, at + d * 2.0); var k := 1.0 + 0.12 * forge
	match kind:
		"kiem": s.slash(el, at + DIN, 1.7 * k, s.aim, 0, {tilt = 0.25, power = 1.2}); s.shape(4, 6, at + DIN + d * 0.6, Vector4(0.06, 0.5, 2.2 * k, 1.0), 0, 0.3, {el = el, turn = b}); s.sparks(1, 4, at + DIN + d * 0.6, 24, 0, 0.4, {el = el, to = d * 2.2, late = 0.08, speed = 0.7, grav = 0.0, grow = Vector2(0.10, 0.02), stretch = 1.8})
		"dao": for g: float in [-1.0, 1.0]: s.slash(el, at + DIN, 1.25 * k, s.aim, 0.05 * maxf(g, 0), {tilt = g * 0.7, left = g > 0, sweep = 2.8})
		"nang", "thuong": s.impact(el, at + d * (1.5 if kind == "nang" else 1.9), 0.8 * k, 0, kind == "nang")
		"cung": s.sparks(1, 0, at + DIN * 1.4 + d * 0.6, 24, 0, 0.4, {el = el, speed = 3.5, grav = 0.0, grow = Vector2(0.09, 0.02), stretch = 1.8})
		"gay": s.impact(el, at + d * 3.0, 1.0 * k, 0.12); s.shape(1, 2, at + d * 3.0, Vector4(0.34 * k, 0.60 * k, 3.6, 0.9), 0.04, 0.55, {el = el, env = Vector2(0.08, 0.7)})
	return s

## An arrow, or the light of a staff: flies till it finds someone.
static func bolt(kind: String, el: String, from: Vector3, b: float, n := 1, fan := 0.0) -> Spells:
	var s := Spells.new(); var d := Vector3(sin(b), 0, cos(b)); s._set_up(from, from + d * 3.0); s.volley(kind, n, fan, 0, {el = el, from = from, speed = 2.3 if kind == "arrow" else 1.7, life = 0.85, n = 1.0}); return s

## The bell: a ring of sound out to 239 pixels, coloured by the chapter whose relic and charm he wears together. wide: what his gear adds.
static func bell(at: Vector3, chapter := 0, wide := 1.0) -> Spells:
	var s := Spells.new(); var el: String = CHAPTER[chapter - 1] if chapter > 0 else "thanh"; at = down(at); s._set_up(at, at + Vector3.BACK); var R := 239 * PX * wide
	s.prop("hq-chuong", at + Vector3(0, 2.15, 0), 0, 1.15, {el = el, swell = Vector2(0.25, 1.0), quick = 0.12, swing = 0.55, scale = 0.80, melt = 0.65, ghost = true, power = 3.0}); s.ground(3, at, R, 0.05, 0.62, {el = el, power = 1.3}); s.ground(12, at, R * 0.95, 0.05, 0.85, {el = el}); s.ground(4, at, R * 0.42, 0, 1.1, {el = el, arg = 10.0}); s.shape(1, 10, at, Vector4(R * 0.94, R, 0.45, 1.0), 0.05, 0.6, {el = el, swell = Vector2(0.15, 1.0), env = Vector2(0.05, 0.7)}); s.shape(2, 9, at + DIN, Vector4(R * 0.55, 0, 0, 0), 0, 0.45, {el = el, swell = Vector2(0.1, 1.1), env = Vector2(0.02, 0.8)}); s.sparks(6, 5, at, 48, 0.05, 1.1, {el = el, radius = 0.4, speed = R * 1.7, drag = 1.6, rise = 1.8, grav = 0.4, grow = Vector2(0.17, 0.05)}); s.lamp(at + Vector3(0, 1, 0), 0, 0.8, el, 6.0, 8.0); s.jolt(0, 0.4); s.blow("ring", at, R, 0.12, {n = 1.85, push = 1.0, bell = true})
	if chapter > 0: s._resonance(chapter, at, R)
	return s

const RESONANCE := ["Tăng 0,10 giây bất tử khi lướt", "Sóng xóa đạn trong bán kính 360", "Thêm 17% sát thương đánh thường vào trùm", "Bị làm chậm chỉ còn 0,45 giây", "Thuốc hồi thêm 25 máu", "Sóng hồi nhanh hơn 22%", "Sóng tăng 23% sát thương", "Lướt hồi sớm hơn 0,24 giây", "Giảm 25% sát thương từ đạn", "Giảm 18% sát thương từ tuyệt chiêu của vua"]
func _resonance(c: int, at: Vector3, R: float) -> void:      # what each chapter adds to the wave
	var n := 8
	match c:
		1: sparks(3, 1, at, 64, 0, 1.6, {el = "la", radius = R * 0.8, whirl = 2.6, rise = 0.9, grav = 0.3, grow = Vector2(0.12, 0.08)}); for i in n: prop("hq-gai", pt(at, 125, i * TAU / n), 0.08 + 0.02 * i, 1.1, {el = "la", rise = 1.1, scale = 0.75, turn = i * 1.3})
		2: ground(6, at, R * 0.6, 0.05, 1.4, {el = "hon", power = 0.7}); for i in 6: shape(3, 8, pt(at, 130, i * TAU / 6) + Vector3(0, 0.8, 0), Vector4(0.5, 0, 0, 0), 0.08 + 0.03 * i, 1.2, {el = "hon"})
		3: _clods(at, 2.0, 0.06); for i in n: var b := i * TAU / n; prop("hq-tuong", pt(at, 120, b), 0.06, 1.2, {el = "da", rise = 1.3, scale = 0.62, turn = turn_of(b), power = 2.0})
		4: prop("hq-ran", at, 0.0, 1.4, {el = "doc", swell = Vector2(0.4, 2.3), quick = 0.4, spin = 2.4, melt = 0.4, power = 2.6}); sparks(7, 1, at, 48, 0.05, 1.5, {el = "doc", radius = R * 0.7, whirl = 2.0, rise = 0.8, grav = 0.0, grow = Vector2(0.06, 0.14)})
		5: sparks(11, 1, at, 64, 0, 1.6, {el = "mau", radius = R * 0.7, whirl = 2.2, rise = 0.9, grav = 0.3, grow = Vector2(0.11, 0.08)}); for i in 4: prop("hq-thap_tu", pt(at, 135, i * TAU / 4 + 0.4), 0.05, 1.2, {el = "mau", rise = 1.3, scale = 1.1, turn = turn_of(i * TAU / 4 + 0.4), melt = 0.4, power = 2.6})
		6: ground(7, at, R * 0.8, 0.05, 1.5, {el = "bang"}); sparks(9, 1, at, 64, 0, 1.5, {el = "bang", radius = R * 0.8, whirl = 2.0, rise = 0.8, grav = 0.0, grow = Vector2(0.09, 0.05)}); for i in 10: prop("hq-bang", pt(at, 140, i * TAU / 10), 0.05 + 0.015 * i, 1.2, {el = "bang", rise = 1.0, scale = 0.95, turn = i * 1.1})
		7: for i in 6: strike_down(pt(at, 150, i * TAU / 6), 0.08 + 0.035 * i, "set", 0.8)
		8: sparks(4, 5, at + DIN, 48, 0, 1.5, {c = [Color("4a5078"), Color("14151e")], speed = 4.5, rise = 1.0, grav = 0.8, grow = Vector2(0.15, 0.10)}); for i in 10: var b := i * TAU / 10; prop("hq-qua", at + DIN, 0.03, 0.9, {el = "bong", to = pt(at, 240, b) + Vector3(0, 1.7, 0), basis = Basis(Vector3.UP, turn_of(b)), scale = 0.95, bob = 0.1, melt = 0.35, power = 2.4})
		9: ground(5, at, R * 0.9, 0.05, 1.3, {el = "lua"}); shape(1, 2, at, Vector4(R * 0.5, R * 0.62, 2.4, 1.0), 0.05, 0.8, {el = "lua", swell = Vector2(0.3, 1.2), power = 1.3}); sparks(8, 5, at, 64, 0.03, 1.0, {el = "lua", radius = 0.5, speed = 6.5, rise = 2.2, grav = -1.0, grow = Vector2(0.45, 0.12)})
		10: shape(1, 2, at, Vector4(0.5, 0.6, 6.0, 1.0), 0, 0.7, {el = "thanh", power = 1.6}); for i in 10: var b := i * TAU / 10; prop("vk-vo_danh", pt(at, 135, b) + Vector3(0, 1.5, 0), 0.02 * i, 1.2, {el = "thanh", fall = 3.0, quick = 0.18, basis = Basis(Vector3.UP, turn_of(b)) * Basis(Vector3.RIGHT, PI), scale = 1.3, melt = 0.45, power = 3.0})

## He slips away: the air closes behind him.
static func dash(at: Vector3, b: float, el := "gio") -> Spells:
	var s := Spells.new(); var d := Vector3(sin(b), 0, cos(b)); s._set_up(at, at + d); s.sparks(1, 4, at + DIN, 32, 0, 0.55, {el = el, to = d * 2.4, late = 0.22, life = 0.3, speed = 0.6, radius = 0.35, grav = 0.0, grow = Vector2(0.16, 0.03), stretch = 2.4}); s.shape(4, 6, at + DIN, Vector4(0.7, 0.2, 2.0, 1.0), 0, 0.4, {el = el, turn = b, power = 0.8}); s.ground(3, at, 0.9, 0, 0.35, {el = el, power = 0.7}); s._smoke(at, 0.6, 0, Color("b0a48c"), Color("6a6050"), 0.6); return s

static func drink(at: Vector3, el := "mau") -> Spells: var s := Spells.new(); s._set_up(at, at + Vector3.BACK); s._bless(s.m, 0.55, 0.85, "la"); s.sparks(6, 1, s.m, 24, 0.55, 1.3, {el = el, radius = 0.55, whirl = 4.0, rise = 1.5, grav = 0.0, grow = Vector2(0.13, 0.05)}); return s

## He puts something on; a chest opens; something rare lies on the ground.
static func shine(at: Vector3, col: Color, much := 1.0) -> Spells: var s := Spells.new(); at = down(at); var c := [col.lightened(0.35), col.darkened(0.35)]; s.ground(4, at, 0.8 * much, 0, 0.9, {c = c, arg = 6.0}); s.shape(1, 2, at, Vector4(0.35, 0.42, 2.4 * much, 1.0), 0, 0.8, {c = c}); s.sparks(6, 6, at, 26, 0, 1.2, {c = c, radius = 0.5, rise = 1.7, grav = 0.0, late = 0.3, grow = Vector2(0.14, 0.04)}); return s
