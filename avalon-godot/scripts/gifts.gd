class_name Gifts
extends RefCounted
## What sleeps in the better things: every very rare, legendary and mythic weapon has a gift of its own, and so have the legendary and mythic things he wears. The words in the bag are made from the same numbers that work in the fight, so they are always true.
## id: [name, when, number, what happens...]
## when: hit (every so many blows that land), crit, kill (each so many), bell, dash, drink, hurt and low (number: seconds before it can happen again; low: below a third of his life), more (always: number is what the blow is multiplied with, then against whom: an ill, "king", "full" or "low")
## what: [burst, element, metres, share of his strength], [chain, element, how many, share], [bolts, element, how many, share], [freeze, seconds, metres], [ill, id, metres], [heal, points], [vigor, points], [buff, id, seconds], [cool, bell or dash, seconds]

const ALL := {
	# very rare
	"vk-kich": ["Chân Trụ Cuối", "hit", 6, ["burst", "da", 1.8, 0.7]],
	"vk-giao_gai": ["Gai Mọc Trong Thịt", "hit", 5, ["ill", "doc", 0.5]],
	"vk-lieu_manh": ["Lời Đáp Bình Minh", "crit", 1, ["vigor", 10]],
	"vk-riu_doi": ["Hai Vầng Trăng", "hit", 5, ["burst", "gio", 2.0, 0.6]],
	"vk-dai_da": ["Đá Nứt Dưới Chân", "hit", 4, ["burst", "da", 1.7, 0.8]],
	"vk-dao_suong": ["Hơi Thở Trắng", "hit", 8, ["freeze", 0.7, 0.5]],
	"vk-dao_doc": ["Nọc Nhện Đêm", "hit", 7, ["burst", "doc", 1.4, 0.4]],
	"vk-cung_tro": ["Đốm Lửa Chưa Tắt", "hit", 4, ["ill", "chay", 1.4]],
	"vk-cung_gac": ["Hươu Trắng Dẫn Đường", "kill", 1, ["heal", 6]],
	# legendary
	"vk-giao_xuong": ["Đốt Sống Còn Nóng", "hit", 5, ["burst", "lua", 2.0, 0.9]],
	"vk-kiem_bang": ["Trăm Đông Chưa Tan", "hit", 6, ["burst", "bang", 1.8, 0.5], ["freeze", 1.0, 1.8]],
	"vk-kiem_dot": ["Lò Rèn Trong Sắt", "hit", 4, ["burst", "lua", 1.7, 0.75]],
	"vk-kiem_mau": ["Trăng Khát", "hit", 5, ["ill", "mau", 1.2], ["heal", 5]],
	"vk-dai_lua": ["Lưỡi Lửa Bén", "hit", 3, ["burst", "lua", 2.0, 0.8]],
	"vk-riu_trang": ["Đêm Trăng Mỏng", "crit", 1, ["burst", "bong", 1.6, 0.6]],
	"vk-chuy_chuong": ["Tiếng Ngân Lạc Giọng", "hit", 4, ["burst", "thanh", 2.0, 0.6], ["cool", "bell", 0.5]],
	"vk-luoi_hai": ["Gặt Tên", "kill", 1, ["heal", 7], ["burst", "bong", 1.8, 0.7]],
	"vk-dao_bong": ["Vết Thương Đi Thành Ba", "hit", 6, ["bolts", "bong", 3, 0.6]],
	"vk-dao_vang": ["Con Dao Chưa Rút", "hurt", 6, ["buff", "chuong", 3.0], ["burst", "thanh", 1.8, 0.9]],
	"vk-cung_gio": ["Mắt Bão", "hit", 4, ["burst", "gio", 1.8, 0.7]],
	"vk-cung_trang": ["Trăng Soi", "more", 1.35, ["full"]],
	"vk-gay_chuong": ["Ba Tiếng Chuông", "hit", 4, ["cool", "bell", 1.0], ["vigor", 6]],
	"vk-gay_bang": ["Rễ Bạc", "hit", 4, ["freeze", 0.9, 1.6]],
	"vk-gay_lua": ["Trứng Nở", "hit", 3, ["burst", "lua", 1.9, 0.75]],
	"vk-gay_sao": ["Mặt Trời Ngai Cũ", "bell", 1, ["bolts", "thanh", 8, 0.8]],
	# mythic: the relics
	"vk-gac_ngoc": ["Rừng Trả Ơn", "hit", 4, ["burst", "la", 2.2, 0.9], ["heal", 6]],
	"vk-lao_dua_do": ["Sóng Đưa Đò", "hit", 4, ["burst", "nuoc", 2.4, 1.0], ["ill", "cham", 2.4]],
	"vk-giu_thanh": ["Tường Không Đổ", "hit", 5, ["burst", "da", 2.2, 1.0], ["buff", "chuong", 3.0]],
	"vk-nanh_song": ["Nọc Rắn Hồ", "hit", 5, ["burst", "doc", 2.2, 0.9]],
	"vk-but_kiem": ["Chữ Viết Bằng Máu", "hit", 5, ["burst", "mau", 2.0, 0.9], ["heal", 5]],
	"vk-sao_bang": ["Sao Rơi", "hit", 4, ["burst", "bang", 2.4, 0.9], ["freeze", 1.2, 2.4]],
	"vk-bua_sam": ["Gọi Sấm", "hit", 3, ["chain", "set", 4, 0.9]],
	"vk-long_qua": ["Bầy Quạ Báo Tin", "crit", 1, ["bolts", "bong", 5, 0.6]],
	"vk-riu_rong": ["Hơi Thở Rồng", "hit", 3, ["burst", "lua", 2.6, 1.1]],
	"vk-vo_danh": ["Mười Cái Tên", "hit", 6, ["bolts", "thanh", 10, 0.8]],
	"vk-kiem_muoi": ["Hồi Chuông Của Em", "hit", 4, ["burst", "thanh", 3.0, 1.4], ["heal", 6]],
	# legendary, worn
	"tb-khien_rong": ["Vảy Nóng", "hurt", 4, ["burst", "lua", 1.8, 0.7]],
	"tb-khien_trang": ["Trăng Che", "hurt", 6, ["buff", "chuong", 2.5]],
	"tb-mu_qua": ["Mắt Quạ", "more", 1.2, ["full"]],
	"tb-mu_rong": ["Giận Của Rồng", "low", 20, ["buff", "manh", 8.0]],
	"tb-mu_bang": ["Vương Miện Lạnh", "bell", 1, ["freeze", 0.9, 3.0]],
	"tb-mu_vua": ["Lời Thề Cận Vệ", "more", 1.12, ["king"]],
	"tb-giap_vay": ["Da Rồng", "more", 1.15, ["chay"]],
	"tb-giap_bang": ["Sương Phản Đòn", "hurt", 5, ["freeze", 0.8, 1.8]],
	"tb-giap_vua": ["Mặt Trời Không Lặn", "low", 25, ["heal", 40]],
	"tb-gang_vuot": ["Vuốt Xé", "crit", 1, ["ill", "mau", 0.5]],
	"tb-gang_bang": ["Nắm Tay Lạnh", "more", 1.15, ["cham"]],
	"tb-ung_gio": ["Gót Gió", "dash", 1, ["buff", "nhanh", 2.5]],
	"tb-choang_qua": ["Tan Thành Đàn Quạ", "dash", 1, ["burst", "bong", 1.6, 0.6]],
	"tb-choang_vua": ["Lệnh Vua", "bell", 1, ["buff", "manh", 4.0]],
	"tb-choang_sao": ["Hai Vì Sao Tắt", "bell", 1, ["bolts", "thanh", 5, 0.6]],
	# mythic, worn
	"tb-phu_la": ["Đường Mòn Trong Lá", "kill", 1, ["heal", 5], ["vigor", 5]],
	"tb-phu_den": ["Đèn Gọi Về", "low", 30, ["heal", 45], ["burst", "hon", 2.6, 1.2]],
	"tb-phu_gach": ["Lưng Người Thợ Nề", "hurt", 5, ["buff", "chuong", 3.5]],
	"tb-phu_oc": ["Hơi Thở Để Dành", "drink", 1, ["heal", 20], ["buff", "nhanh", 6.0]],
	"tb-phu_an": ["Sáp Đỏ Chảy", "crit", 1, ["ill", "mau", 1.5], ["heal", 2]],
	"tb-phu_hong": ["Cánh Hoa Thứ Sáu", "bell", 1, ["freeze", 1.4, 3.4]],
	"tb-phu_gang": ["Ba Tiếng Gõ", "bell", 1, ["chain", "set", 5, 0.9]],
	"tb-phu_tram": ["Lệnh Đã Đổi", "dash", 1, ["buff", "manh", 2.5]],
	"tb-phu_trung": ["Tro Tàn Nở Lửa", "low", 30, ["heal", 40], ["burst", "lua", 3.0, 1.5]],
	"tb-phu_vuong": ["Đứa Trẻ Không Tên", "more", 1.18, ["low"]],
}
static func of(id: String) -> Array: return ALL.get(id, [])

const PLAIN := {"lua": "lửa", "bang": "băng", "set": "sét", "doc": "độc", "bong": "bóng tối", "thanh": "ánh sáng", "mau": "máu", "gio": "gió", "la": "gai rừng", "da": "đá", "hon": "hồn ma", "nuoc": "nước"}
static func _m(x: float) -> String: return ("%.1f" % x).trim_suffix(".0") + " m"
static func _s(x: float) -> String: return ("%.1f" % x).trim_suffix(".0") + (" second" if x == 1.0 else " seconds")
static func _ill(id: String) -> String: return Names.of(Ills.ALL[id][0]).to_lower()
## What it does, in words.
static func say(id: String) -> String:
	var g := of(id); if g.is_empty(): return ""
	var n: Variant = g[2]; var out := []
	if g[1] == "more": return "Deals %d%% more damage %s." % [roundi((n - 1.0) * 100), {"king": "to bosses", "full": "to foes above 80% health", "low": "while Cai is below half his health"}.get(g[3][0], "to foes that are " + (_ill(g[3][0]) if Ills.ALL.has(g[3][0]) else ""))]
	var head: String = {"hit": "Every %d hits" % n, "crit": "On a critical hit", "kill": "On defeating a foe", "bell": "On ringing the bell", "dash": "On dashing", "drink": "On drinking a health potion", "hurt": "On being hit", "low": "When health falls below one third"}[g[1]]
	for a in g.slice(3):
		match a[0]:
			"burst": out.append("a burst of %s %s wide, %d%% damage" % [Names.of(PLAIN[a[1]]), _m(a[2]), roundi(a[3] * 100)] + (", causing %s" % _ill(Ills.BY[a[1]]) if Ills.BY.has(a[1]) else ""))
			"chain": out.append("%s leaps to %d foes, %d%% damage" % [Names.of(PLAIN[a[1]]), a[2], roundi(a[3] * 100)] + (", causing %s" % _ill(Ills.BY[a[1]]) if Ills.BY.has(a[1]) else ""))
			"bolts": out.append("throws %d bolts of %s, %d%% damage each" % [a[2], Names.of(PLAIN[a[1]]), roundi(a[3] * 100)])
			"freeze": out.append("freezes for %s" % _s(a[1]) + (" within %s" % _m(a[2]) if a[2] > 0.6 else ""))
			"ill": out.append("causes %s" % _ill(a[1]) + (" within %s" % _m(a[2]) if a[2] > 0.6 else ""))
			"heal": out.append("restores %d health" % a[1])
			"vigor": out.append("restores %d energy" % a[1])
			"buff": out.append("%s for %s" % [_ill(a[1]), _s(a[2])])
			"cool": out.append("the %s returns %s sooner" % [a[1], _s(a[2])])
	return head + ": " + ", ".join(out) + "." + (" Ready again after %d seconds." % n if g[1] in ["hurt", "low"] else "")

# ---------------------------------------------------------------- at work, for one hero
var hero: Node3D; var count := {}; var until := {}; var clock := 0.0; var fired := {}      # count: blows since the last time; until: when it can happen again; fired: how often, for the tests
func _init(h: Node3D) -> void: hero = h
func worn() -> Array: return hero.bag.worn.values().map(func(i): return hero.bag.things[i].id).filter(func(id): return ALL.has(id))

func more(f: Node3D) -> float:      # what the blow is worth against this one
	var k := 1.0
	for id in worn():
		var g: Array = ALL[id]; if g[1] != "more": continue
		var c: String = g[3][0]; var yes := false
		match c:
			"king": yes = f.get("king") == true
			"full": yes = (f.hp / f.top if f.get("hp") != null else f.life / f.top if f.get("life") != null else 0.0) > 0.8
			"low": yes = hero.hp < hero.top * 0.5
			_: yes = f.get("ills") != null and f.ills.has(c)
		if yes: k *= g[2]
	return k

## Something has happened: whose moment is it? f: whom he struck, or nobody.
func on(what: String, f: Node3D = null) -> void:
	for id in worn():
		var g: Array = ALL[id]; if g[1] != what: continue
		match what:
			"hit", "kill":
				count[id] = int(count.get(id, 0)) + 1; if count[id] < g[2]: continue
				count[id] = 0
			"hurt", "low":
				if clock < until.get(id, 0.0): continue
				until[id] = clock + g[2]
			"crit":
				if clock < until.get(id, 0.0): continue      # one swing through a crowd is one time
				until[id] = clock + 0.35
		fired[id] = int(fired.get(id, 0)) + 1; if fired[id] == 1: hero.told.emit("Nội tại: %s" % g[0], id)
		for a in g.slice(3): _do(a, f)

func _near(at: Vector3, r: float) -> Array: return hero.get_tree().get_nodes_in_group("prey").filter(func(q): return not q is Loot and Vector2(Fx.spot(q, at).x - at.x, Fx.spot(q, at).z - at.z).length() < r + 0.25)
func _hit(q: Node3D, n: float, at: Vector3, el: String) -> void: q.suffer(n, at, {kind = "ring", el = el, n = 1.0, push = 0.2, slow = el == "bang", sure = true})
func _do(a: Array, f: Node3D) -> void:
	var at: Vector3 = f.global_position if is_instance_valid(f) else hero.global_position
	match a[0]:
		"burst":
			var s := Spells.new(); s._set_up(at, at + Vector3.BACK); s.impact(a[1], at, a[2] * 0.8, 0.0); hero.get_parent().add_child(s)
			for q in _near(at, a[2]): _hit(q, hero.power() * a[3], at, a[1])
		"chain":
			var l := _near(at, 6.5); l.sort_custom(func(x, y): return x.global_position.distance_squared_to(at) < y.global_position.distance_squared_to(at)); var from := hero.global_position + Vector3(0, 1.2, 0); var s := Spells.new(); s._set_up(at, at + Vector3.BACK)
			for q in l.slice(0, a[2]): var to: Vector3 = q.global_position + Vector3(0, 0.8, 0); s.thread(0, from, to, 0.0, 0.34, {el = a[1], wide = 0.10, jag = 0.35, env = Vector2(0.02, 0.5)}); s.impact(a[1], q.global_position, 0.6, 0.05); from = to; _hit(q, hero.power() * a[3], hero.global_position, a[1])
			hero.get_parent().add_child(s)
		"bolts": var s := Spells.bolt("star" if a[1] == "thanh" else "arrow", a[1], hero.global_position + Vector3(0, 1.15, 0), hero.facing, a[2], TAU if a[2] > 5 else 0.7); hero.cast(s, hero.power() * a[3])      # not his own blows: a gift wakes no gift
		"freeze":
			for q in _near(at, a[2]):
				if q is Beast: var t: float = a[1] * (0.5 if q.elite else 1.0); q.stun = maxf(q.stun, t); q.ills.put("bang", t); q.leapt = []; q.body.visible = true; q.forget(); q._bar_now()
				elif q.get("slow") != null: q.slow = maxf(q.slow, a[1] + 0.8)
			if a[2] > 0.6 and not is_instance_valid(f): var s := Spells.new(); s._set_up(at, at + Vector3.BACK); s.impact("bang", at, a[2] * 0.7, 0.0); hero.get_parent().add_child(s)
		"ill":
			for q in _near(at, a[2]) if a[2] > 0.6 else [f] if is_instance_valid(f) else []:
				var each: float = hero.power() * Ills.COSTS.get(a[1], 0.0) * 1.6
				if q is Beast:
					q.ills.put(a[1], -1.0, each / float(Ills.ALL[a[1]][2])); q._bar_now()
					if a[1] == "cham": q.slow = 1.5
				elif each > 0.0: _hit(q, each, at, a[1])      # a king does not burn on, he feels it at once
				elif a[1] == "cham" and q.get("slow") != null: q.slow = 1.5
		"heal": hero.heal(a[1])
		"vigor": hero._gain(a[1])
		"buff": hero.ills.put(a[1], a[2])
		"cool": hero.wait[a[1]] = maxf(0.0, hero.wait[a[1]] - a[2])
