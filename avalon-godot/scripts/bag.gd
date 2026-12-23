class_name Bag
extends RefCounted
## What Cai owns and wears. Everything he finds is kept in user://tui-do.json.

signal changed
const FILE := "user://tui-do.json"
var things: Array[Dictionary] = []        # {id, forge, new}
var worn := {}                            # place -> index in things
var goods := {}; var level := 1; var xp := 0; var done := {}; var silent := false; var friends := {}; var ally := ""      # friends: whom he has met -> how many fell beside them; ally: who goes with him; done: chests already opened

static func fresh() -> Bag: var b := Bag.new(); b.add("vk-thuong_cu"); b.goods = {"vp-thuoc_mau": 2}; b.things[0].new = false; return b

func add(id: String, wear_ := true) -> int:      # an empty place is filled at once, as in the drawn game
	if Items.GOODS.has(id): goods[id] = int(goods.get(id, 0)) + 1; _brew(); changed.emit(); return -1
	things.append({"id": id, "forge": 0, "new": true}); var i := things.size() - 1
	if wear_ and not worn.has(Items.place(id)): worn[Items.place(id)] = i
	changed.emit(); return i

func _brew() -> void: while int(goods.get("vp-thao_duoc", 0)) >= 3: goods["vp-thao_duoc"] -= 3; goods["vp-thuoc_mau"] = int(goods.get("vp-thuoc_mau", 0)) + 1
func count(id: String) -> int: return int(goods.get(id, 0))
func take(id: String, n := 1) -> bool:
	if count(id) < n: return false
	goods[id] = count(id) - n; changed.emit(); return true

func wear(i: int) -> void: worn[Items.place(things[i].id)] = i; things[i].new = false; changed.emit()
func off(place: String) -> void: worn.erase(place); changed.emit()
func is_worn(i: int) -> bool: return worn.get(Items.place(things[i].id), -1) == i
func at(place: String) -> Dictionary: return things[worn[place]] if worn.has(place) else {}
func weapon() -> String: return at("vk").get("id", "")

func can_forge(i: int) -> bool: var f: int = things[i].forge; return f < 3 and count("vp-manh_chuong") >= Items.COST[f] and count("vp-quang_sao") >= Items.COST[f] and count("vp-dong_vang") >= Items.GOLD[f]
func forge(i: int) -> bool:
	if not can_forge(i): return false
	var c: int = Items.COST[things[i].forge]; goods["vp-manh_chuong"] -= c; goods["vp-quang_sao"] -= c; goods["vp-dong_vang"] -= Items.GOLD[things[i].forge]; things[i].forge += 1; changed.emit(); return true

## What he does not need goes back into the fire: shards and ore, more for a better thing. What he wears stays.
func melt(i: int) -> int:
	if is_worn(i): return 0
	var n: int = [1, 2, 3, 5, 8][Items.rank(things[i].id)] + int(things[i].forge); things.remove_at(i)
	for p in worn: if worn[p] > i: worn[p] -= 1
	goods["vp-manh_chuong"] = count("vp-manh_chuong") + n; goods["vp-quang_sao"] = count("vp-quang_sao") + n; changed.emit(); return n

func resonance() -> int:      # the relic weapon and the charm of one chapter ring together
	var a := Items.chapter(at("vk").id) if worn.has("vk") else 0; var b := Items.chapter(at("phu").id) if worn.has("phu") else 0; return a if a == b else 0

func stats(swap := -1) -> Dictionary:      # swap: as if this thing were worn
	var s := {}; for k in Items.GIVES: s[k] = 0.0
	var w := worn.duplicate(); if swap >= 0: w[Items.place(things[swap].id)] = swap
	for p in w: var t: Dictionary = things[w[p]]; var g := Items.gives(t.id, t.forge); for k in g: s[k] += g[k]
	s.mau += 4.0 * (level - 1); s.cong += 1.5 * (level - 1); return s

func gain(n: int) -> bool:      # true: a level more
	xp += n; if xp < need() or level >= 50: return false
	while xp >= need() and level < 50: xp -= need(); level += 1
	changed.emit(); return true
func need() -> int: return 60 + 25 * (level - 1)

func save(file := FILE) -> void:
	if silent: return
	var f := FileAccess.open(file, FileAccess.WRITE); if f: f.store_string(JSON.stringify({"things": things, "worn": worn, "goods": goods, "level": level, "xp": xp, "done": done, "friends": friends, "ally": ally}))

static func load_(file := FILE) -> Bag:      # whatever is wrong in the file is left out
	if not FileAccess.file_exists(file): return fresh()
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(file)); if not d is Dictionary: return fresh()
	var b := Bag.new(); var map := {}; var list: Variant = d.get("things", [])
	if list is Array:
		for i in list.size():
			var t: Variant = list[i]; if t is Dictionary and Items.ALL.has(t.get("id", "")): map[i] = b.things.size(); b.things.append({"id": String(t.id), "forge": clampi(int(t.get("forge", 0)), 0, 3), "new": bool(t.get("new", false))})
	var w: Variant = d.get("worn", {})
	if w is Dictionary: for p in w: if map.has(int(w[p])) and Items.place(b.things[map[int(w[p])]].id) == p: b.worn[p] = map[int(w[p])]
	var g: Variant = d.get("goods", {})
	if g is Dictionary: for k in g: if Items.GOODS.has(k): b.goods[k] = maxi(0, int(g[k]))
	if d.get("done") is Dictionary: b.done = d.done
	if d.get("friends") is Dictionary: for k in d.friends: if Ally.ALL.has(k): b.friends[k] = maxi(0, int(d.friends[k]))
	if b.friends.has(d.get("ally", "")): b.ally = d.ally
	b.level = clampi(int(d.get("level", 1)), 1, 50); b.xp = maxi(0, int(d.get("xp", 0))); return fresh() if b.things.is_empty() else b
