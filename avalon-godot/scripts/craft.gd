class_name Craft
extends RefCounted
## The two trades of every camp. The smith strikes a thing up to +10: the chance of each stroke is told beforehand, a stroke that fails costs what was laid on the anvil but never a level, and makes the next one likelier.
## The healer brews: herbs, roots and stranger stuff become potions, and draughts that make him stronger for a while.

const TOP := 10
const CHANCE := [100, 90, 80, 60, 30, 10, 5, 5, 4, 2]      # percent, to reach +1 ... +10, as the owner of the game wants it
const PITY := 0.1                                             # after every stroke that failed so much of that chance is added, until one succeeds
const FEE := [[1, 15], [1, 30], [2, 50], [2, 80], [2, 120], [3, 160], [3, 200], [4, 250], [4, 300], [5, 400]]      # for +1 ... +10: so many shards, star ores and ores of a land, and so much gold
const ORES := {"vp-qu_01": 0.0, "vp-qu_02": 0.5, "vp-qu_03": 1.0, "vp-qu_04": 1.5, "vp-qu_05": 2.0, "vp-qu_06": 3.0, "vp-qu_07": 4.0, "vp-qu_08": 5.0, "vp-qu_09": 6.0, "vp-qu_10": 8.0}      # any ore will do for any stroke; what each adds to the chance
const HELPS := {"vp-dau_toi": 2.0, "vp-da_may": 5.0, "vp-an_tho": 10.0}      # one of these may be laid beside it: it is used up, whether the stroke holds or not
static func fee(f: int, ore_: String) -> Dictionary: return {"vp-manh_chuong": FEE[f][0], "vp-quang_sao": FEE[f][0], ore_: FEE[f][0], "vp-dong_vang": FEE[f][1]}
const EXTRA_FROM := 7                                             # +7, +8, +9 and +10 each wake one more gift of their own in the thing
const EXTRA := {"cong": [3, 5], "thu": [1, 2], "mau": [10, 18], "nhanh": [2, 3], "chi": [3, 6], "chuong": [4, 8], "luot": [4, 8], "dan": [3, 6], "hut": [1, 2]}      # least and most

## What a thing gains with each stroke, beside what it is.
static func adds(id: String, forge: int) -> Dictionary:
	var d := {}; var low := mini(forge, 3); var high := maxi(forge - 3, 0)
	if Items.place(id) == "vk": d["cong"] = 3.0 * forge
	else: d["thu"] = (1.0 if Items.chapter(id) == 0 else 2.0) * low + 0.4 * high; if high: d["mau"] = 3.0 * high
	return d

static func pity(t: Dictionary) -> float: return 0.0 if t.forge >= TOP else CHANCE[t.forge] * PITY * int(t.get("luck", 0))
static func chance(t: Dictionary, ore_ := "vp-qu_01", help := "") -> float: return 0.0 if t.forge >= TOP else minf(100.0, CHANCE[t.forge] + pity(t) + ORES.get(ore_, 0.0) + HELPS.get(help, 0.0))
static func pct(x: float) -> String: return ("%d%%" % roundi(x)) if absf(x - roundf(x)) < 0.04 else ("%.1f%%" % x).replace(".", ",")

static func extra(t: Dictionary, rng: RandomNumberGenerator) -> Array:      # one more gift, of a kind the thing does not have among its extra ones
	var have: Array = t.get("extra", []).map(func(q): return q[0]); var pool := EXTRA.keys().filter(func(k): return not k in have and (k != "hut" or Items.place(t.id) == "vk")); var k: String = pool[rng.randi() % pool.size()]
	return [k, roundi(rng.randf_range(EXTRA[k][0], EXTRA[k][1]) * (1.0 + 0.15 * maxi(0, t.forge - EXTRA_FROM)))]

static func num(x: float) -> String: return ("%+d" % roundi(x)) if absf(x - roundf(x)) < 0.05 else ("%+.1f" % x).replace(".", ",")
static func tell(k: String, x: float) -> String: return "%s%s %s" % [num(x), "" if k == "mau" else "%", Items.GIVES[k]]

# ---------------------------------------------------------------- the healer: what comes out -> what goes in
const BREW := {
	"vp-thuoc_mau": {"vp-thao_duoc": 3, "vp-dong_vang": 5}, "vp-thuoc_lon": {"vp-thao_duoc": 4, "vp-mat_ong": 1, "vp-dong_vang": 15},
	"vp-thuoc_xanh": {"vp-nam_dem": 2, "vp-hoa_suong": 1, "vp-dong_vang": 10}, "vp-thuoc_giai": {"vp-thao_duoc": 1, "vp-noc_nhen": 1, "vp-dong_vang": 8},
	"vp-ruou_manh": {"vp-re_son": 2, "vp-tro_lua": 1, "vp-dong_vang": 25}, "vp-cao_soi": {"vp-vo_soi": 2, "vp-mat_ong": 1, "vp-dong_vang": 25},
	"vp-thuoc_gio": {"vp-long_gio": 2, "vp-hoa_suong": 1, "vp-dong_vang": 25}, "vp-thuoc_hoi": {"vp-thao_duoc": 2, "vp-mat_ong": 1, "vp-hoa_suong": 1, "vp-dong_vang": 25},
	"vp-thuoc_qua": {"vp-mat_qua": 1, "vp-nam_dem": 2, "vp-dong_vang": 30},
	"vp-dau_toi": {"vp-tro_lua": 1, "vp-vo_soi": 1, "vp-dong_vang": 20},
	"vp-tl_01": {"vp-co_01": 2, "vp-re_son": 1, "vp-tro_lua": 1, "vp-dong_vang": 30},
	"vp-tl_02": {"vp-co_02": 2, "vp-mat_ong": 1, "vp-vo_soi": 1, "vp-dong_vang": 45},
	"vp-tl_03": {"vp-co_03": 2, "vp-hoa_suong": 1, "vp-noc_nhen": 1, "vp-dong_vang": 60},
	"vp-tl_04": {"vp-co_04": 2, "vp-noc_nhen": 1, "vp-re_son": 1, "vp-dong_vang": 75},
	"vp-tl_05": {"vp-co_05": 2, "vp-mat_qua": 1, "vp-mat_ong": 1, "vp-dong_vang": 90},
	"vp-tl_06": {"vp-co_06": 2, "vp-hoa_suong": 1, "vp-long_gio": 1, "vp-dong_vang": 105},
	"vp-tl_07": {"vp-co_07": 2, "vp-mat_qua": 1, "vp-tro_lua": 1, "vp-dong_vang": 120},
	"vp-tl_08": {"vp-co_08": 2, "vp-long_gio": 1, "vp-hoa_suong": 1, "vp-dong_vang": 135},
	"vp-tl_09": {"vp-co_09": 2, "vp-tro_lua": 1, "vp-re_son": 1, "vp-dong_vang": 150},
	"vp-tl_10": {"vp-co_10": 2, "vp-vo_soi": 1, "vp-long_gio": 1, "vp-dong_vang": 165}}
## The elixir of each chapter: what stays with him and how long, life at once, 1 strength comes back, 2 what is bad goes. The healers know it only from that chapter on.
const ELIXIR := {
	"vp-tl_01": [{"hoi": 40.0}, 60.0, 0],
	"vp-tl_02": [{"nhanh": 120.0, "hoi": 25.0}, 0.0, 0],
	"vp-tl_03": [{"tinh": 120.0}, 0.0, 1],
	"vp-tl_04": [{"thep": 150.0}, 0.0, 2],
	"vp-tl_05": [{"hoi": 60.0, "thep": 60.0}, 0.0, 2],
	"vp-tl_06": [{"nhanh": 150.0, "thep": 150.0}, 0.0, 0],
	"vp-tl_07": [{"manh": 150.0, "hoi": 40.0}, 0.0, 0],
	"vp-tl_08": [{"manh": 150.0, "tinh": 150.0}, 0.0, 0],
	"vp-tl_09": [{"manh": 180.0, "nhanh": 180.0}, 0.0, 0],
	"vp-tl_10": [{"manh": 180.0, "nhanh": 180.0, "tinh": 180.0, "thep": 180.0}, 999.0, 1]}
static func learnt(id: String) -> int: return int(id.right(2)) if ELIXIR.has(id) else 1      # from which chapter on
static func rare(land: int) -> String: return "vp-co_%02d" % clampi(land, 1, 10)
## What grows on a map: the common herbs, more of what belongs to the land, and the rare plant of the chapter, the more of it the deeper the map lies in the chapter; late maps also bear the rare ones of the lands before.
static func garden(land: int, stage: int, r: RandomNumberGenerator) -> Array:
	var own: Array = HERBS[clampi(land, 1, 10) - 1]; var out := [rare(land)]; for k in int(stage >= 4) + int(stage >= 7) + int(stage >= 10): out.append(rare(land))
	if land > 1 and stage >= 5: out.append(rare(1 + r.randi() % (land - 1)))
	out += ["vp-thao_duoc", "vp-thao_duoc", "vp-nam_dem", "vp-cu_rung", own[0], own[0], own[0], own[1], own[1]]
	for k in 2 + int(stage >= 5) + int(stage >= 9): out.append("vp-qu_%02d" % land)      # and the ore of the land, more of it on the later maps
	if land < 5: out += ["vp-thao_duoc", "vp-nam_dem"]
	return out
## By a campfire he can do the simple things himself: two potions, and a meal that is eaten there and lasts longer than any draught.
const SIMPLE := ["vp-thuoc_mau", "vp-thuoc_giai"]
# what it is called, rank, what it does (told), life at once, what stays with him and how long, what goes into the pot
const MEALS := {
	"vp-mon_thit": ["Thịt rừng nướng", 0, "Hồi 60 máu. Đánh mạnh hơn 15% trong 4 phút.", 60.0, {"manh": 240.0}, {"vp-thit": 2}],
	"vp-mon_ca": ["Cá nướng lá", 0, "Hồi 60 máu. Chạy nhanh, năng lượng hồi nhanh trong 4 phút.", 60.0, {"nhanh": 240.0}, {"vp-ca": 2, "vp-thao_duoc": 1}],
	"vp-mon_canh": ["Canh nấm củ rừng", 0, "Hồi 40 máu, rồi 2 máu mỗi giây trong 90 giây.", 40.0, {"hoi": 90.0}, {"vp-nam_dem": 2, "vp-cu_rung": 1}],
	"vp-mon_banh": ["Bánh củ mật ong", 0, "Hồi 40 máu. Giảm 20% sát thương nhận vào trong 4 phút.", 40.0, {"thep": 240.0}, {"vp-cu_rung": 2, "vp-mat_ong": 1}],
	"vp-mon_ham": ["Nồi hầm lữ khách", 1, "Hồi đầy máu. Đánh mạnh hơn và chí mạng nhiều hơn trong 5 phút.", 999.0, {"manh": 300.0, "tinh": 300.0}, {"vp-thit": 2, "vp-cu_rung": 2, "vp-thao_duoc": 1}]}
static func needs(id: String) -> Dictionary: return MEALS[id][5] if MEALS.has(id) else BREW[id]
static func does(id: String) -> String: return MEALS[id][2] if MEALS.has(id) else Items.GOODS[id][2]
static func food(b: Node3D, land: int, rng: RandomNumberGenerator) -> String: return "vp-ca" if land in [3, 6] and rng.randf() < 0.5 else "vp-cu_rung" if rng.randf() < 0.35 else "vp-thit"

const BELT := ["vp-thuoc_xanh", "vp-ruou_manh", "vp-cao_soi", "vp-thuoc_gio", "vp-thuoc_hoi", "vp-thuoc_qua", "vp-thuoc_giai"]      # keys 1 to 7
const LASTS := {"vp-ruou_manh": ["manh", 90.0], "vp-cao_soi": ["thep", 90.0], "vp-thuoc_gio": ["nhanh", 90.0], "vp-thuoc_hoi": ["hoi", 40.0], "vp-thuoc_qua": ["tinh", 90.0]}
const HERBS := [["vp-re_son", "vp-tro_lua"], ["vp-mat_ong", "vp-vo_soi"], ["vp-hoa_suong", "vp-noc_nhen"], ["vp-noc_nhen", "vp-re_son"], ["vp-mat_qua", "vp-mat_ong"], ["vp-hoa_suong", "vp-long_gio"], ["vp-mat_qua", "vp-tro_lua"], ["vp-long_gio", "vp-hoa_suong"], ["vp-tro_lua", "vp-re_son"], ["vp-vo_soi", "vp-long_gio"]]      # what grows in each of the ten lands
const GREEN := ["bush", "fern", "tree", "oak", "willow", "pine", "yew", "log", "stump", "mushroom", "flower", "reed", "rock", "ore"]      # wild herbs like to stand near these
static func herb(land: int, rng: RandomNumberGenerator) -> String: var own: Array = HERBS[clampi(land, 1, 10) - 1]; return ["vp-thao_duoc", "vp-nam_dem", own[0], own[0], own[1], own[1]][rng.randi() % 6]
static func ore(land: int, rng: RandomNumberGenerator) -> String: return "vp-qu_%02d" % (land if land == 1 or rng.randf() < 0.65 else 1 + rng.randi() % (land - 1))      # the ore of this land, at times one of a land before

# ---------------------------------------------------------------- errands: the one of each chapter misses something, and the creatures of that land carry it about
# [what, how many, what is asked, what is said when it is brought]
const WANTS := {
	"npc_01": ["vp-nv_01", 6, "Lũ xác tro nhặt mất chìa khoá của làng rồi. Anh gặp thì mang về đây giúp tôi, sáu chiếc nữa là đủ mười hai nhà.", "Đủ rồi. Mười hai chiếc, mười hai cánh cửa. Cửa thì không còn, nhưng ai về cũng có chìa để cầm."],
	"npc_02": ["vp-nv_02", 6, "Có thứ gì phá tổ của tôi, tha cả bánh tổ vào rừng. Anh gom giúp sáu miếng, ong sẽ biết đường mà xây lại.", "Nghe này, chúng hát lại rồi. Mật mùa sau tôi để phần anh một hũ."],
	"npc_03": ["vp-nv_03", 6, "Phao lờ của ta trôi hết. Mỗi cái khắc tên một người từng xuống đầm. Cậu vớt giúp sáu cái.", "Đủ sáu. Ta buộc lại, để họ khỏi trôi thêm lần nữa."],
	"npc_04": ["vp-nv_04", 6, "Thẻ đồng của ca đêm rơi trong hầm. Lũ dưới đó thích đồ sáng. Tìm giúp tôi sáu cái.", "Treo đủ lên bảng rồi. Ca đêm coi như đã về."],
	"npc_05": ["vp-nv_05", 6, "(Bà viết) Những mẩu nến nguyện bị mang đi. Sáu mẩu. Xin anh đem ánh sáng về.", "(Bà thắp cả sáu mẩu, rồi viết) Cảm ơn. Đêm nay hành lang không tối."],
	"npc_06": ["vp-nv_06", 6, "Xích neo của ta đứt, khoen văng khắp bến. Nhặt giúp ta sáu khoen, thuyền không neo thì chỉ là củi trôi.", "Chắc rồi. Có neo thì mới dám nói là mình sẽ đi."],
	"npc_07": ["vp-nv_07", 6, "Gánh hát của ta có sáu chiếc mặt nạ. Quái đội mất cả sáu, mà diễn dở lắm. Lấy về giúp ta.", "Đủ mặt cả đoàn! Đêm nay mười hai cái ghế gãy sẽ được xem trọn vở."],
	"npc_08": ["vp-nv_08", 6, "Có những thẻ tên bị kéo ra khỏi tuyết trước khi ta kịp đọc. Mang về đây sáu cái.", "Ta đọc xong rồi. Sáu người nữa được gọi tên."],
	"npc_09": ["vp-nv_09", 6, "Ta cần thuỷ tinh núi lửa, thứ đen trong như mắt mèo. Quái quanh đây nuốt vào bụng cho ấm. Sáu mảnh.", "Đẹp. Mẻ này nấu xong sẽ nhìn xuyên được sương."],
	"npc_10": ["vp-nv_10", 6, "Đàn của ta đứt dây. Dây bạc ấy bị gió và quái tha khắp đảo. Tìm giúp ta sáu sợi.", "Nghe thử nhé. Các vua sẽ nằm yên thêm một mùa nữa."]}
static func want(chapter: int) -> String: return "npc_%02d" % chapter
