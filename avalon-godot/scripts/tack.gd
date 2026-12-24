class_name Tack
extends RefCounted
## What a creature that goes with Cai can wear: a collar, a cover for its back, a charm. Made by nan/do_thu.gd for each of the six bodies; one thing fits all kinds. They are goods in his bag (yp-...); what it wears stands in its book: worn {place: id}.
## cong its blows, mau its life, thu less harm taken, hoi its great skill comes back sooner, no it stays full longer: all in percent.

const PLACES := ["co", "lung", "bua"]; const PLACE_NAMES := {"co": "Vòng cổ", "lung": "Giáp lưng", "bua": "Bùa đeo"}
const GIVES := {"cong": "Sức đánh", "mau": "Máu", "thu": "Giảm sát thương", "hoi": "Hồi đại chiêu", "no": "No lâu"}
const ALL := {
	"yp-co_da": ["Vòng cổ da đinh đồng", 0, {"cong": 4}, "Da bò, mười bốn chiếc đinh. Đeo nó vào là có nhà để về."], "yp-co_gai": ["Vòng cổ gai sắt", 1, {"cong": 8}, "Chó chăn cừu ngày trước đeo nó để sói không cắn được cổ."],
	"yp-co_chuong": ["Vòng cổ chuông nhỏ", 2, {"cong": 8, "hoi": 12}, "Chín quả chuông nhỏ. Nghe tiếng là biết nó còn ở bên."], "yp-co_rong": ["Vòng cổ nanh rồng", 3, {"cong": 15, "hoi": 8}, "Mười chiếc răng sữa của một con rồng con, nạm vàng."],
	"yp-lung_vai": ["Áo lưng vải chần", 0, {"mau": 10}, "Người mẹ ở Làng Tro khâu cho con ngựa đã mất."], "yp-lung_da": ["Giáp lưng da", 1, {"mau": 10, "thu": 6}, "Ba tấm da chồng lên nhau, đinh đồng giữ mép."],
	"yp-lung_vay": ["Giáp lưng vảy sắt", 2, {"mau": 15, "thu": 12}, "Từng vảy sắt khâu tay lên da. Chạy nghe như mưa."], "yp-lung_vua": ["Giáp lưng ngựa vua", 3, {"mau": 25, "thu": 18}, "Bộ giáp của con ngựa đi sau cùng trong đoàn Vua Mất."],
	"yp-bua_go": ["Thẻ gỗ khắc tên", 0, {"no": 15}, "Một cái tên khắc bằng mũi dao. Nó chưa biết đọc, nhưng nó biết đó là tên mình."], "yp-bua_lua": ["Đèn hạt lửa", 1, {"no": 15, "hoi": 8}, "Một đốm lửa nhỏ trong lồng sắt, ấm như lúc còn trong trứng."],
	"yp-bua_trang": ["Bùa trăng non", 2, {"mau": 8, "hoi": 15}, "Vầng trăng bạc ôm một giọt sáng."], "yp-bua_sao": ["Bùa sao rơi", 3, {"cong": 6, "no": 25, "hoi": 20}, "Nhặt được ở Camlann, vẫn còn sáng."]}
const PAL := {"5": "ffb45a"}      # the colour of its stones
const PRICE := [70, 170, 380, 900]
static var store := {}; static var sheet: Texture2D

static func place(id: String) -> String: return id.trim_prefix("yp-").get_slice("_", 0)
static func fit(worn: Variant) -> Dictionary:      # as it was saved; whatever is wrong is left out
	var d := {}; if worn is Dictionary: for k in PLACES: var id: Variant = worn.get(k); if id is String and ALL.has(id) and place(id) == k: d[k] = id
	return d
static func sum(worn: Dictionary, k: String) -> float:
	var n := 0.0; for p in worn: n += float(ALL[worn[p]][2].get(k, 0))
	return n / 100.0
static func tell(id: String) -> String: return ", ".join(ALL[id][2].keys().map(func(k): return "+%d%% %s" % [ALL[id][2][k], Names.of(GIVES[k])]))
static func of_rank(r: int) -> Array: return ALL.keys().filter(func(k): return ALL[k][1] == r)
static func roll(rng: RandomNumberGenerator, land: int) -> String:      # what a fallen elite leaves: better ones farther on
	var top := 1 if land < 4 else 2 if land < 7 else 3; var r := top if rng.randf() < 0.25 else rng.randi_range(0, top - 1); var l := of_rank(r); return l[rng.randi() % l.size()]

## Puts it on a body, or takes off what is not in worn any more.
static func dress(a: Actor, worn: Dictionary) -> void:
	for p: String in PLACES:
		var id: String = worn.get(p, ""); var old: Node3D = a.worn.get("yp_" + p); if old and old.get_meta("id") == id: continue
		if old: a.worn.erase("yp_" + p); old.queue_free()
		if id == "": continue
		if not store.has(a.id): store[a.id] = load("res://nhan-vat/thu-do-%s.res" % a.id).meta.things
		var m := MeshInstance3D.new(); m.name = p; a._wear(m, store[a.id][id]); var b := Body.new(); b.meta = {"pal": {"5": Color(PAL["5"]).to_html(false)}}; m.material_override = Thing.paint(b, 1.7 if ALL[id][1] >= 2 else 1.0); m.set_meta("id", id); m.set_meta("hide", 0); a.worn["yp_" + p] = m

static func picture(id: String) -> Texture2D:      # one sheet, made by nan/chup_do_thu.gd
	if sheet == null and ResourceLoader.exists("res://nhan-vat/thu-do-hinh.res"): sheet = load("res://nhan-vat/thu-do-hinh.res")
	var i := ALL.keys().find(id); if sheet == null or i < 0: return null
	var a := AtlasTexture.new(); a.atlas = sheet; a.region = Rect2(i % 4 * 112, i / 4 * 112, 112, 112); return a
