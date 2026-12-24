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
	for k in left: print("FAIL ", left[k], ": ", k.replace("\n", "\\n").left(200))
	t.say(left.is_empty() and n > 3000, "%d texts read, %d of them not English" % [n, left.size()])
