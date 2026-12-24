class_name TextTrial
extends RefCounted
## Walks through every window of the game and reads all that stands on the screen: while the game is being made nothing may be Vietnamese (quest chu, best on a town: res://maps/tran-1.json).
var left := {}; var n := 0; var viet := RegEx.create_from_string("[ăâđêôơưàảãáạằẳẵắặầẩẫấậèẻẽéẹềểễếệìỉĩíịòỏõóọồổỗốộờởỡớợùủũúụừửữứựỳỷỹýỵĂÂĐÊÔƠƯÀẢÃÁẠẰẲẴẮẶẦẨẪẤẬÈẺẼÉẸỀỂỄẾỆÌỈĨÍỊÒỎÕÓỌỒỔỖỐỘỜỞỠỚỢÙỦŨÚỤỪỬỮỨỰỲỶỸÝỴ]")

func see(t: String, where: String) -> void:
	n += 1; var e := Names.of(t)
	if (viet.search(e) or RegEx.create_from_string("\\b(Mua|vang|trong|cho|mua|ban)\\b|%[sd]").search(e)) and not left.has(e): left[e] = where
func read(o: Node, where: String) -> void:
	if o is Label or o is Button or o is RichTextLabel or o is Label3D: see(o.text, where)
	if o is LineEdit: see(o.placeholder_text, where)
	if o is Control and o.tooltip_text: see(o.tooltip_text, where)
	for q in o.get_children(): read(q, where)

func run(t: Object, w: Node3D) -> void:
	var s: Adventure = w.story; var b: Bag = s.bag; var root := w.get_tree().root; Called.now = "Robin"; var tour := func(where: String) -> void: await w.get_tree().process_frame; read(root, where)
	b.things.clear(); b.worn.clear()
	for id in Items.ALL: b.add(id, false); see(Items.ALL[id][5] if Items.ALL[id].size() > 5 and Items.ALL[id][5] is String else "", id); see(Gifts.say(id), id)
	for id in Items.GOODS: b.goods[id] = 5
	b.goods["vp-dong_vang"] = 9000; s.hero.carry(b); await tour.call("the map")
	s.pack.open(); for i in b.things.size(): s.pack.pick = i; s.pack.good = ""; s.pack._clear(s.pack.info); s.pack._tell(); read(s.pack.info, "bag " + b.things[i].id)
	for id in b.goods: s.pack.good = id; s.pack._clear(s.pack.info); s.pack._tell_good(); read(s.pack.info, "bag " + id)
	s.pack.fill(); await tour.call("the bag"); s.pack.close()
	for f in ["ren", "thuoc", "trai"]: s.trade.ui.open(f); await tour.call("the trade " + f); s.trade.ui.close()
	for k in Shop.KINDS: s.shop.open({"shop": k, "name": "Bram"}, w.key); await tour.call("the shop " + k); s.shop.turn(true); await tour.call("the shop buys " + k); s.shop.close()
	for id in Errand.all():
		var q: Dictionary = Errand.all()[id]; for i in q.steps.size(): b.done["nv:" + id] = i + 1; see(w.errand.told(id), "quest %s %d" % [id, i]); for k in ["what", "act", "npc", "name"]: see(String(q.steps[i].get(k, "")), "quest " + id)
		b.done["nv:" + id] = q.steps.size() + 1; see(w.errand.told(id), id); see(q.goal, id); see(q.name, id)
	w.errand.refresh(); await tour.call("the quests"); w.errand.journal(); await tour.call("the quest book"); w.errand.journal(); w.get_tree().paused = false
	for i in 2: s.chart.open(i); await tour.call("the chart %d" % i); s.chart.close()
	s.party.open(); await tour.call("the companions"); s.party.close()
	for lv in [1, 6, 50]: b.level = lv; b.merit = Merit.none(); s.merit.open(); await tour.call("the points %d" % lv); for i in 5: see(s.merit.spend(i, 50), "a point"); s.merit.fill(s.merit.spend(i, 50)); await tour.call("the points %d %d" % [lv, i])
	s.merit.sure = true; s.merit.fill(); await tour.call("the points once more"); see("Hãy đến bên lửa trại, lúc không có quái đuổi theo.", "points"); s.merit.close(); s.merit.risen(); b.merit = Merit.none(); s.merit.risen(); await tour.call("points to spend")
	b.brood = Brood.fresh(); for i in 6: b.brood.eggs.append({"kind": Pet.KINDS[i], "clan": i, "warm": 0.0 if i % 2 else 999.0}); b.brood.pets.append({"kind": Pet.KINDS[i], "clan": i + 5, "lv": [1, 6, 7, 50, 12, 5][i], "xp": 0, "full": 90.0 if i % 2 else 5.0, "team": i < 3, "st": [i, 0, 0, 0]})
	for i in 2: b.brood.beds[i] = {"kind": Pet.KINDS[i], "clan": i, "warm": 999.0 * i, "at": Time.get_unix_time_from_system()}
	s.brood.open(); await tour.call("the nest")
	for here in [false, true]:
		s.brood.here = here; b.brood.keep = 3; b.brood.out = 2
		for q in [["egg", 6], ["bed", 2], ["pet", 6]] + ([["shelf", 6]] if here else []):
			for i in q[1]: for sure in ([false, true] if here else [false]): s.brood.tab = "pet" if q[0] == "pet" else "egg"; s.brood.sel = [q[0], i]; s.brood.sure = sure; b.brood.gift = i % 2 == 1; s.brood.fill(); await tour.call("the nest, %s %d" % [q[0], i])
	s.brood.tab = "pet"; s.brood.sel = ["pet", 0]; for k in Tack.PLACES: for some in [false, true]: b.goods["yp-%s_da" % k if k != "bua" else "yp-bua_go"] = int(some); s.brood.slot = k; s.brood.fill(); await tour.call("what it wears, " + k)
	s.brood.slot = ""
	for line in Brood.LINES + Brood.SMALL: see(line, "the keeper")
	b.brood = Brood.fresh(); s.brood.here = false; for side in ["egg", "pet"]: s.brood.tab = side; s.brood.fill(); await tour.call("the empty nest")
	s.brood.close()
	s.settings.open(); for n in Settings.TABS: s.settings.turn(n); await tour.call("the settings, " + n)
	s.settings.close()
	s.hero.busy = false
	for k in Ally.ALL: for x in Ally.ALL[k].values() if Ally.ALL[k] is Dictionary else Ally.ALL[k]: if x is String and " " in x: see(x, "ally " + k)
	for f: Folk in w.folk:
		if not f.person.has("ask") or w.menu.visible: continue
		w.menu.shut = 0.0; s.hero.busy = false; w.menu.open(f); await tour.call("the talk with " + f.who); w.menu.close()
	for i in 3: see(w.says.text, "the talk")
	for d in Heaven.KINDS.values(): see(str(d.get("name", "")), "the weather")
	for f in [["menu", "res://scripts/menu.gd"], ["gallery", ""], ["armory", ""]]:
		var o: Node = load({"menu": "res://menu.tscn", "gallery": "res://bo-suu-tap.tscn", "armory": "res://kho-do.tscn"}[f[0]]).instantiate(); root.add_child(o); await tour.call(f[0])
		if f[0] == "menu": for i in 10: o.show_land(i); await tour.call("menu %d" % i)
		if f[0] == "armory": for i in range(0, o.all.size(), 3): o.show_(i); read(o, "armory %d" % i)
		o.queue_free(); await w.get_tree().process_frame
	# the window for talk: as large as what is said, and the letters come one after another
	var sp := Speech.new(); root.add_child(sp); sp.show_("Bram", "Elder", "I swear."); var small := sp.goal; sp.show_("Bram", "Elder", "You have come back. ".repeat(12)); var big := sp.goal; var jump := 0; var was := 0; var turns := 0
	while sp.typing() and turns < 2000: await w.get_tree().process_frame; turns += 1; var c := sp.words.visible_characters; if c >= 0: jump = maxi(jump, c - was if turns > 1 else 0); was = c      # the first frame still carries the loading of the windows before
	t.say(small.x < big.x * 0.6 and small.y < big.y - 60 and sp.now_ == big and big.y < 420 and sp.words.position.y + sp.words.size.y < big.y - 90, "a word has a small window %s, a tale a large one %s" % [small, big])
	t.say(jump <= 2 and turns < 2000 and sp.words.visible_characters == -1, "letters come one by one, never more than %d in a frame, whole after %d frames" % [jump, turns]); sp.queue_free()
	for k in left: print("FAIL ", left[k], ": ", k.replace("\n", "\\n").left(200))
	t.say(left.is_empty() and n > 3000, "%d texts read, %d of them not English" % [n, left.size()])
