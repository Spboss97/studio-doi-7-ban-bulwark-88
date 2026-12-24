class_name Shop
extends CanvasLayer
## Buying and selling in the towns and cities. What a shop has goes by its kind, the land it stands in and how far Cai is; what he bought is gone from the shelf until he has grown by three levels.
## Relics are neither sold nor bought, and what the quests need keeps out of the shops.

const KINDS := {"vu_khi": "Vũ khí", "giap": "Giáp trụ", "trang_suc": "Trang sức", "duoc": "Thuốc", "luong": "Lương thực", "quang": "Quặng và đồ rèn", "tap_hoa": "Tạp hoá"}
const GEAR := {"vu_khi": ["vk"], "giap": ["khien", "mu", "giap", "gang", "ung"], "trang_suc": ["phu", "choang"], "tap_hoa": ["mu", "gang", "ung", "choang"]}
const BY_RANK := [90, 200, 450, 1100]
const PRICE := {"vp-thuoc_mau": 18, "vp-thuoc_lon": 45, "vp-thuoc_xanh": 40, "vp-thuoc_giai": 25, "vp-thao_duoc": 6, "vp-nam_dem": 6, "vp-hoa_suong": 7, "vp-mat_ong": 9, "vp-re_son": 7, "vp-tro_lua": 12, "vp-vo_soi": 7, "vp-long_gio": 12, "vp-noc_nhen": 12, "vp-mat_qua": 14, "vp-thit": 8, "vp-ca": 8, "vp-cu_rung": 5,
	"vp-chia_khoa": 60, "vp-ruou_manh": 65, "vp-cao_soi": 65, "vp-thuoc_gio": 65, "vp-thuoc_hoi": 70, "vp-thuoc_qua": 90, "vp-manh_chuong": 40, "vp-quang_sao": 50, "vp-dau_toi": 60, "vp-da_may": 180, "vp-an_tho": 480}
const BACK := 0.25      # so much of the price he gets for what he sells

static func price(id: String) -> int:      # 0: not for sale
	if Items.ALL.has(id): return BY_RANK[Items.rank(id)] if Items.rank(id) < 4 else 0
	if PRICE.has(id): return PRICE[id]
	if Tack.ALL.has(id): return Tack.PRICE[Tack.ALL[id][1]]
	var n := int(id.right(2)) if id.right(2).is_valid_int() else 0
	return 14 + 8 * n if id.begins_with("vp-qu_") else 20 + 6 * n if id.begins_with("vp-co_") else 90 + 25 * n if id.begins_with("vp-tl_") else 0
static func worth(t: Dictionary) -> int: return floori(price(t.id) * BACK * (1.0 + 0.15 * int(t.forge)))
static func worth_of(id: String) -> int: return maxi(1, floori(price(id) * BACK)) if price(id) > 0 else 0

## What stands on the shelf: gear seeded by the place, the trade and his level; goods always the same.
static func stock(kind: String, map: String, land: int, level: int) -> Array:
	var n := clampi(land, 1, 10); var city := map.begins_with("thanh"); var out := []; var r := RandomNumberGenerator.new(); r.seed = hash("%s:%s:%d" % [map, kind, level / 3]); var best := 1 if n < 4 else 2 if n < 7 else 3
	if GEAR.has(kind):
		var many: int = {"vu_khi": 6, "giap": 7, "trang_suc": 6, "tap_hoa": 2}[kind] + (2 if city and kind != "tap_hoa" else 0); var high := 1 if kind == "tap_hoa" else maxi(best, 2) if kind == "trang_suc" else best      # there are few plain charms
		for place in GEAR[kind] if kind == "giap" else []: var a := Items.of_rank(maxi(0, high - r.randi() % 2), [place]); if a: out.append(a[r.randi() % a.size()])      # one for every part of the body first
		for k in 60:
			if out.size() >= many: break
			var x := r.randf(); var rank := high if x < 0.34 else maxi(0, high - 1) if x < 0.78 else maxi(0, high - 2); var a := Items.of_rank(rank, GEAR[kind]).filter(func(q): return q not in out); if a: out.append(a[r.randi() % a.size()])
		out.sort_custom(func(a, b): return Items.rank(a) > Items.rank(b) if Items.rank(a) != Items.rank(b) else a < b)
	var two := func(p: String) -> Array: return [p + "%02d" % maxi(1, n - 1), p + "%02d" % n]
	match kind:
		"duoc": out += ["vp-thuoc_mau", "vp-thuoc_lon", "vp-thuoc_xanh", "vp-thuoc_giai", "vp-thuoc_hoi", "vp-thuoc_gio", "vp-thao_duoc", "vp-nam_dem", "vp-hoa_suong", "vp-re_son", "vp-noc_nhen"] + two.call("vp-co_") + ["vp-tl_%02d" % maxi(1, n - 1)]
		"luong": out += ["vp-thit", "vp-ca", "vp-cu_rung", "vp-mat_ong", "vp-nam_dem", "vp-ruou_manh", "vp-thuoc_mau"]
		"quang": out += ["vp-manh_chuong", "vp-quang_sao", "vp-qu_%02d" % maxi(1, n - 2)] + two.call("vp-qu_") + ["vp-dau_toi", "vp-da_may"] + (["vp-an_tho"] if n >= 7 else [])
		"tap_hoa": out += ["vp-chia_khoa", "vp-thuoc_mau", "vp-thuoc_giai", "vp-cao_soi", "vp-vo_soi", "vp-long_gio", "vp-mat_qua", "vp-tro_lua", "vp-dau_toi"]
		"vu_khi", "giap": out += ["vp-dau_toi"]
	var fit := {"giap": ["co", "lung"], "trang_suc": ["bua"], "tap_hoa": ["co", "bua"]}      # for the creature that goes with him: what this far a smith or a jeweller has
	if fit.has(kind): out += Tack.ALL.keys().filter(func(k): return Tack.place(k) in fit[kind] and Tack.ALL[k][1] <= (0 if kind == "tap_hoa" else best))
	var once := []; for k in out: if k not in once: once.append(k)
	return once

# ---------------------------------------------------------------- the window
var story: Adventure; var ui: BagUi; var bag: Bag; var root := Panel.new(); var title: Label; var left := GridContainer.new(); var right := VBoxContainer.new(); var gold: Label; var tabs := []; var keeper := {}; var map := ""; var selling := false; var pick := ""; var at := -1; var word := ""      # pick: the goods or gear chosen; at: which of his things, when he sells one

func _init() -> void: layer = 5; visible = false; process_mode = Node.PROCESS_MODE_ALWAYS
func begin(s: Adventure) -> Shop:
	story = s; ui = s.pack; var dim := ColorRect.new(); dim.color = Color(0, 0, 0, 0.55); dim.set_anchors_preset(Control.PRESET_FULL_RECT); add_child(dim)
	root.set_anchors_preset(Control.PRESET_CENTER); root.offset_left = -640; root.offset_right = 640; root.offset_top = -380; root.offset_bottom = 380; add_child(root); Frame.window(root, "tui", 1280)
	title = Frame.title(ui._label(""), 25); title.position = Vector2(340, -18); title.size = Vector2(600, 44); title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; title.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; root.add_child(title)
	for q in [[Vector2(38, 96), Vector2(620, 556)], [Vector2(668, 96), Vector2(574, 556)]]: root.add_child(Frame.field(q[0], q[1]))
	for i in 2: var b := ui._button(["Mua", "Bán"][i], turn.bind(i == 1)); b.position = Vector2(40 + i * 110, 50); b.custom_minimum_size.x = 100; root.add_child(b); tabs.append(b)
	var coin := ui._framed("vp-dong_vang", 38); coin.position = Vector2(690, 50); root.add_child(coin); gold = ui._label("", 22, Color("ffe0a0")); gold.position = Vector2(738, 54); root.add_child(gold)
	var x := ui._button("Đóng  (Esc)", close); x.position = Vector2(1112, 50); root.add_child(x)
	var sc := ScrollContainer.new(); sc.position = Vector2(50, 108); sc.size = Vector2(598, 532); sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; root.add_child(sc); left.add_theme_constant_override("h_separation", 8); left.add_theme_constant_override("v_separation", 8); sc.add_child(left)
	right.position = Vector2(690, 114); right.size = Vector2(530, 522); right.add_theme_constant_override("separation", 12); root.add_child(right); return self

func open(p: Dictionary, map_: String) -> void:
	keeper = p; map = map_; bag = story.hero.bag; visible = true; story.hero.busy = true; get_tree().paused = true; Sound.flat("nut"); turn(false)
func close() -> void: Sound.flat("nut"); visible = false; story.hero.busy = false; get_tree().paused = false
func _input(e: InputEvent) -> void: if visible and e is InputEventKey and e.pressed and not e.echo and e.physical_keycode in [KEY_F, KEY_ESCAPE]: close(); get_viewport().set_input_as_handled()
func turn(sell: bool) -> void: selling = sell; pick = ""; at = -1; word = ""; fill()

func _mark(id: String) -> String: return "cho:%s:%s:%d:%s" % [map, keeper.shop, bag.level / 3, id]
func shelf() -> Array: return stock(keeper.shop, map, story.chapter, bag.level).filter(func(k): return not Items.ALL.has(k) or not bag.done.has(_mark(k)))
func mine() -> Array:      # what he could sell: [id, which of his things or -1]
	var out := []; for i in bag.things.size(): if not bag.is_worn(i) and worth(bag.things[i]) > 0: out.append([bag.things[i].id, i])
	out.sort_custom(func(a, b): return Items.rank(a[0]) > Items.rank(b[0]) if Items.rank(a[0]) != Items.rank(b[0]) else a[1] < b[1])
	for k in bag.goods: if bag.count(k) > 0 and worth_of(k) > 0: out.append([k, -1])
	return out

func fill() -> void:
	title.text = "%s · %s" % [KINDS[keeper.shop], keeper.name]; gold.text = "%d đồng vàng" % bag.count("vp-dong_vang"); for i in 2: tabs[i].modulate = Color("ffd890") if (i == 1) == selling else Color(1, 1, 1, 0.7)
	for n in [left, right]: ui._clear(n)
	left.columns = 6; var l: Array = mine() if selling else shelf().map(func(k): return [k, -1])
	if not l.any(func(q): return q[0] == pick and q[1] == at): pick = l[0][0] if l else ""; at = l[0][1] if l else -1
	for q in l:
		var id: String = q[0]; var i: int = q[1]; var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 1); var cost: int = (worth(bag.things[i]) if i >= 0 else worth_of(id)) if selling else price(id); var on: bool = id == pick and i == at
		var b := ui._tile(func(): pick = id; at = i; word = ""; fill(), on); b.custom_minimum_size = Vector2(90, 90); b.tooltip_text = Items.name_of(id); var pic := ui._framed(id, 82, "o_chon" if on else ""); pic.position = Vector2(4, 4); b.add_child(pic); v.add_child(b)
		if i >= 0 and bag.things[i].forge > 0: ui._count(pic, "+%d" % bag.things[i].forge, 82, 17)
		elif not Items.ALL.has(id): var have := bag.count(id); if have: ui._count(pic, str(have), 82, 16)
		var c := ui._label("%d" % cost, 16, Color("ffe0a0") if selling or bag.count("vp-dong_vang") >= cost else Color("f09080")); c.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(c); left.add_child(v)
	if l.is_empty(): left.columns = 1; left.add_child(ui._label("Không có gì để bán. Đồ đang mặc và thánh tích không bán được." if selling else "Kệ đã hết hàng.", 19, Color(1, 1, 1, 0.6), 560))
	if pick: _detail()

func _detail() -> void:
	var gear := Items.ALL.has(pick); var t: Dictionary = bag.things[at] if at >= 0 else {"id": pick, "forge": 0, "extra": []}; var col := Items.col(pick); var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 16); right.add_child(h); h.add_child(ui._framed(pick, 110)); var v := VBoxContainer.new(); h.add_child(v)
	v.add_child(Frame.title(ui._label(Items.name_of(pick) + ("  +%d" % t.forge if t.forge > 0 else ""), 25, col, 390), 26, col)); v.add_child(ui._label("%s%s" % [Items.RANKS[Items.rank(pick)], " · " + Items.PLACE_NAMES[Items.place(pick)] if gear else ""], 17, col.lightened(0.2)))
	right.add_child(ui._label(Items.ALL[pick][3] if gear else (Items.GOODS[pick][2] + ("\n" + Tack.tell(pick) if Tack.ALL.has(pick) else "")), 18, Color(1, 1, 1, 0.75), 526))
	if gear:
		var place := Items.place(pick); var old := bag.at(place); var a := Items.gives(old.id, old.forge, old.get("extra", [])) if old else {}; var b := Items.gives(pick, t.forge, t.get("extra", [])); var g := GridContainer.new(); g.columns = 2; g.add_theme_constant_override("h_separation", 30); g.add_theme_constant_override("v_separation", 5); right.add_child(g)
		var keys := b.keys(); for k in a: if not k in keys: keys.append(k)
		for k in keys:
			var x := float(b.get(k, 0)); var d := x - float(a.get(k, 0)); if x == 0 and d == 0: continue
			g.add_child(ui._label(Items.GIVES[k], 18, Color(1, 1, 1, 0.6))); g.add_child(ui._label("%s%s   %s" % [Craft.num(x), "" if k == "mau" else "%", "(%s)" % Craft.num(d) if absf(d) > 0.05 else ""], 18, Color("a8e89a") if d > 0.05 else Color("f09080") if d < -0.05 else Color("e8e0d0")))
		right.add_child(ui._label("So với đồ đang mặc: %s" % Items.name_of(old.id) if old else "Chỗ này Cai chưa mặc gì.", 15, Color(1, 1, 1, 0.5), 526))
	else: right.add_child(ui._label("Đang có: %d" % bag.count(pick), 18, Color(1, 1, 1, 0.65)))
	var gap := Control.new(); gap.size_flags_vertical = Control.SIZE_EXPAND_FILL; right.add_child(gap); var row := HBoxContainer.new(); row.add_theme_constant_override("separation", 10); right.add_child(row)
	var one: int = (worth(t) if gear else worth_of(pick)) if selling else price(pick)
	for n: int in [1] if gear else [1, 5, 20]:
		var can: bool = (gear or bag.count(pick) >= n) if selling else bag.count("vp-dong_vang") >= one * n
		row.add_child(ui._button("%s%s  ·  %d vàng" % ["Bán" if selling else Names.of("Mua"), " %d" % n if not gear else "", one * n], (sell if selling else buy).bind(n), n == 1, not can))
	right.add_child(ui._label(word, 18, Color("a8e89a"), 526))

func buy(n := 1) -> bool:
	var id := pick; var gear := Items.ALL.has(id); if price(id) <= 0 or id not in shelf() or not bag.take("vp-dong_vang", price(id) * n): return false
	for i in 1 if gear else n: bag.add(id, false)
	if gear: bag.done[_mark(id)] = 1
	Sound.flat("vang"); word = "Đã mua %s%s" % [Items.name_of(id), "" if gear or n == 1 else " x%d" % n]; bag.changed.emit(); fill(); return true

func sell(n := 1) -> bool:
	var id := pick; var got := 0
	if at >= 0:
		if at >= bag.things.size() or bag.is_worn(at): return false
		got = worth(bag.things[at]); if got <= 0: return false
		bag.lose(at)
	else:
		got = worth_of(id) * n; if got <= 0 or not bag.take(id, n): return false
	bag.goods["vp-dong_vang"] = bag.count("vp-dong_vang") + got; Sound.flat("vang"); word = "Bán %s được %d vàng" % [Items.name_of(id), got]; bag.changed.emit(); fill(); return true
