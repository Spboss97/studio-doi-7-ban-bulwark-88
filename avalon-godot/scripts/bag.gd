class_name Bag
extends RefCounted
## What Cai owns and wears. Everything he finds is kept in user://tui-do.json.

signal changed
const FILE := "user://tui-do.json"
const OWN := "vp-kiem_ngu"      # his own sword, asleep in its sheath: always at his hip, until it wakes and is vk-kiem_muoi
const ONCE := {"vk-thuong_cu": "vk-kiem_linh"}      # what is no longer in the game -> what an old bag gets for it
var things: Array[Dictionary] = []        # {id, forge, new}
var worn := {}                            # place -> index in things
var goods := {}; var level := 1; var xp := 0; var done := {}; var silent := false; var friends := {}; var elixir := ""; var ally := ""; var called := ""; var brood := Brood.fresh(); var merit := Merit.none(); var dream := false      # merit: the points he has put into himself (merit.gd); dream: the bag of the opening night, where nothing is chosen; brood: the eggs he carries and the creatures that hatched (brood.gd); called: the name the player gave him; friends: whom he has met -> how many fell beside them; ally: who goes with him; done: chests already opened

static func fresh() -> Bag: var b := Bag.new(); b.add("vk-kiem_gi"); b.goods = {"vp-thuoc_mau": 2, OWN: 1}; b.things[0].new = false; return b

func add(id: String, wear_ := true) -> int:      # an empty place is filled at once, as in the drawn game
	if Items.GOODS.has(id): goods[id] = int(goods.get(id, 0)) + 1; changed.emit(); return -1
	things.append({"id": id, "forge": 0, "new": true}); var i := things.size() - 1
	if wear_ and not worn.has(Items.place(id)): worn[Items.place(id)] = i
	changed.emit(); return i

func awake() -> bool: return things.any(func(t): return t.id == "vk-kiem_muoi")
func awaken() -> void:      # the last bell: what slept at his hip lies in his hand, as hot from the forge as the best he had
	if awake(): return
	var best := 0; for t in things: if Items.place(t.id) == "vk": best = maxi(best, t.forge)
	goods[OWN] = 0; things.append({"id": "vk-kiem_muoi", "forge": best, "new": true}); wear(things.size() - 1)

func count(id: String) -> int: return int(goods.get(id, 0))
func take(id: String, n := 1) -> bool:
	if count(id) < n: return false
	goods[id] = count(id) - n; changed.emit(); return true

func wear(i: int) -> void: worn[Items.place(things[i].id)] = i; things[i].new = false; changed.emit()
func off(place: String) -> void: worn.erase(place); changed.emit()
func is_worn(i: int) -> bool: return worn.get(Items.place(things[i].id), -1) == i
func at(place: String) -> Dictionary: return things[worn[place]] if worn.has(place) else {}
func weapon() -> String: return at("vk").get("id", "")

func has_all(fee: Dictionary) -> bool: return fee.keys().all(func(k): return count(k) >= fee[k])
func ore_for(i: int) -> String:      # the plainest ore he has enough of; the plainest of all if there is none
	for k in Craft.ORES: if things[i].forge < Craft.TOP and count(k) >= Craft.FEE[things[i].forge][0]: return k
	return Craft.ORES.keys()[0]
func can_forge(i: int, ore := "", help := "") -> bool: var f: int = things[i].forge; return f < Craft.TOP and has_all(Craft.fee(f, ore if ore else ore_for(i))) and (help == "" or count(help) > 0)
## One stroke at the smith's: 1 it holds, 0 it fails (what was paid is gone, the level stays, the next stroke is a little likelier), -1 he cannot pay. x: the throw, 0 to 1.
func forge(i: int, ore := "", help := "", x := randf()) -> int:
	if ore == "": ore = ore_for(i)
	if not can_forge(i, ore, help): return -1
	var t := things[i]; var p := Craft.chance(t, ore, help); var fee := Craft.fee(t.forge, ore); for k in fee: goods[k] = count(k) - fee[k]
	if help: goods[help] -= 1
	if x * 100.0 >= p: t.luck = int(t.get("luck", 0)) + 1; changed.emit(); return 0
	t.forge += 1; t.luck = 0
	if t.forge >= Craft.EXTRA_FROM: var r := RandomNumberGenerator.new(); r.randomize(); t.extra = t.get("extra", []) + [Craft.extra(t, r)]
	changed.emit(); return 1

## The elixir under key 8: the one he chose, or the best he has.
func flask() -> String:
	if elixir and count(elixir): return elixir
	var l := Craft.ELIXIR.keys().filter(func(k): return count(k) > 0); return l[-1] if l else ""
func knows(id: String) -> bool: return Craft.learnt(id) <= int(done.get("den", 1))
func can_brew(id: String) -> bool: return has_all(Craft.needs(id))
func brew(id: String) -> bool:
	if not can_brew(id): return false
	var q := Craft.needs(id); for k in q: goods[k] = count(k) - q[k]
	if not Craft.MEALS.has(id): goods[id] = count(id) + 1      # a meal is eaten at once
	changed.emit(); return true

## What he does not need goes back into the fire: shards and ore, more for a better thing. What he wears stays.
func melt(i: int) -> int:
	if is_worn(i): return 0
	var n: int = [1, 2, 3, 5, 8][Items.rank(things[i].id)] + 2 * int(things[i].forge); lose(i)
	goods["vp-manh_chuong"] = count("vp-manh_chuong") + n; goods["vp-quang_sao"] = count("vp-quang_sao") + n; changed.emit(); return n

func lose(i: int) -> void:      # it is his no more
	things.remove_at(i)
	for p in worn: if worn[p] > i: worn[p] -= 1

func resonance() -> int:      # the relic weapon and the charm of one chapter ring together
	var a := Items.chapter(at("vk").id) if worn.has("vk") else 0; var b := Items.chapter(at("phu").id) if worn.has("phu") else 0; return a if a == b else 0

func stats(swap := -1) -> Dictionary:      # swap: as if this thing were worn
	var s := {}; for k in Items.GIVES: s[k] = 0.0
	var w := worn.duplicate(); if swap >= 0: w[Items.place(things[swap].id)] = swap
	for p in w: var t: Dictionary = things[w[p]]; var g := Items.gives(t.id, t.forge, t.get("extra", [])); for k in g: s[k] += g[k]
	s.mau += 4.0 * (level - 1); s.cong += 1.5 * (level - 1); s.nang = 0.0; var m := Merit.gives(merit); for k in m: s[k] += m[k]
	return s

func gain(n: int) -> bool:      # true: a level more
	xp += n; if xp < need() or level >= 50: return false
	while xp >= need() and level < 50: xp -= need(); level += 1
	changed.emit(); return true
func need() -> int: return 60 + 25 * (level - 1)

func save(file := FILE) -> void:
	if silent: return
	var f := FileAccess.open(file, FileAccess.WRITE); if f: f.store_string(JSON.stringify({"things": things, "worn": worn, "goods": goods, "level": level, "xp": xp, "done": done, "friends": friends, "ally": ally, "called": called, "elixir": elixir, "brood": brood, "merit": merit}))

static func load_(file := FILE) -> Bag:      # whatever is wrong in the file is left out
	if not FileAccess.file_exists(file): return fresh()
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(file)); if not d is Dictionary: return fresh()
	var b := Bag.new(); var map := {}; var list: Variant = d.get("things", [])
	if list is Array:
		for i in list.size():
			var t: Variant = list[i]; if t is Dictionary and ONCE.has(t.get("id", "")): t.id = ONCE[t.id]
			if t is Dictionary and Items.ALL.has(t.get("id", "")): map[i] = b.things.size(); b.things.append({"id": String(t.id), "forge": clampi(int(t.get("forge", 0)), 0, Craft.TOP), "new": bool(t.get("new", false)), "luck": clampi(int(t.get("luck", 0)), 0, 999), "extra": _extra(t.get("extra"))})
	var w: Variant = d.get("worn", {})
	if w is Dictionary: for p in w: if map.has(int(w[p])) and Items.place(b.things[map[int(w[p])]].id) == p: b.worn[p] = map[int(w[p])]
	var g: Variant = d.get("goods", {})
	if g is Dictionary: for k in g: if Items.GOODS.has(k): b.goods[k] = maxi(0, int(g[k]))
	b.goods[OWN] = 0 if b.awake() else 1
	if d.get("done") is Dictionary: b.done = d.done
	if d.get("friends") is Dictionary: for k in d.friends: if Ally.ALL.has(k): b.friends[k] = maxi(0, int(d.friends[k]))
	if b.friends.has(d.get("ally", "")): b.ally = d.ally
	if Craft.ELIXIR.has(d.get("elixir", "")): b.elixir = d.elixir
	b.brood = Brood.clean(d.get("brood"), int(d.get("level", 1)))
	if d.get("called") is String: b.called = Called.clean(d.called)
	b.level = clampi(int(d.get("level", 1)), 1, 50); b.xp = maxi(0, int(d.get("xp", 0))); b.merit = Merit.clean(d.get("merit"), b.level); return fresh() if b.things.is_empty() else b

static func _extra(l: Variant) -> Array:
	var out := []; if l is Array: for q in l: if q is Array and q.size() == 2 and Craft.EXTRA.has(q[0]) and (q[1] is float or q[1] is int) and out.size() < 4: out.append([String(q[0]), clampi(int(q[1]), 0, 30)])
	return out
