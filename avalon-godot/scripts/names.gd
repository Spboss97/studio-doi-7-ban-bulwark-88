class_name Names extends Translation
## All that is shown, in English, everywhere at once: the names of places, people and creatures, and every text that has its English in maps/anh. Godot asks this for every label, button, sign and tooltip before it is drawn; nothing in the game has to call it, but for what is
## drawn by hand (Names.of). The texts and the saved game keep the old names, by which things are found again. The book is maps/ten.json, written by tuyen/ten_rieng.py.
static var inside := {}; static var alone := {}; static var find: RegEx; static var seen := {}

static func begin() -> void:      # once, at the first world or menu
	if find: return
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://maps/ten.json")); inside = d.trong_cau; alone = d.mot_minh; var l := inside.keys(); l.sort_custom(func(a, b): return a.length() > b.length())
	find = RegEx.create_from_string("(?<!\\p{L})(" + "|".join(l) + ")(?!\\p{L})"); var t := Names.new(); t.locale = "en"; TranslationServer.add_translation(t); TranslationServer.set_locale("en")

## The Vietnamese a text is written in, or English. The game is made and played in English until it is finished; "vi" gives every text back as it is written.
static var tongue := "en"; static var book := {}; static var moulds := []; static var marks: RegEx; static var count := RegEx.create_from_string("(?s)^([-+]?[\\d.]*%? *)(.*?)((?: [-+]?[\\d.]+%?)?)$"); const BOOKS := ["boss-phu", "carys", "cu", "mo-dau", "nhiem-vu", "thanh", "tran", "giao-dien"]

static func of(t: String) -> String:
	if t == "" or t.length() < 2 or tongue == "vi": return t
	if seen.has(t): return seen[t]
	begin(); var o := Keys.tell(_whole(t))
	if seen.size() > 6000: seen.clear()
	seen[t] = o; return o

static func _read() -> void:      # maps/anh/*.json: whole lines as they stand in the scripts and the maps; those with %s and %d, and beginnings and ends, become moulds
	marks = RegEx.create_from_string("[ăâđêôơưàảãáạằẳẵắặầẩẫấậèẻẽéẹềểễếệìỉĩíịòỏõóọồổỗốộờởỡớợùủũúụừửữứựỳỷỹýỵĂÂĐÊÔƠƯÀẢÃÁẠẰẲẴẮẶẦẨẪẤẬÈẺẼÉẸỀỂỄẾỆÌỈĨÍỊÒỎÕÓỌỒỔỖỐỘỜỞỠỚỢÙỦŨÚỤỪỬỮỨỰỲỶỸÝỴ]")
	for f in BOOKS: var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://maps/anh/%s.json" % f)); for k in d: if d[k] is String: book[k] = d[k]
	var hole := RegEx.create_from_string("%[.\\d]*[dfs]"); var plain := RegEx.create_from_string("([\\\\^$.|?*+()\\[\\]{}])")
	for k: String in book:
		var e: String = book[k]; var open_ := k.begins_with(" ") or k.begins_with(",") or k.begins_with("."); var on := k.ends_with(" ")
		if hole.search(k) == null and not open_ and not on and not "{ten}" in k: continue
		if (open_ or on) and k.strip_edges().length() < 4: continue
		for run in ["%s %s", "%s%s"]: if run in k and run in e: k = k.replace(run, "%s"); e = e.replace(run, "%s")      # two that stand together stay together
		var r := ""; var last := 0; var holes := hole.search_all(k)
		for m in holes: r += plain.sub(k.substr(last, m.get_start() - last), "\\$1", true).replace("%%", "%") + ("([-+]?[\\d.,]+)" if not m.get_string().ends_with("s") else "(.+?)"); last = m.get_end()
		r += plain.sub(k.substr(last), "\\$1", true).replace("%%", "%"); r = r.replace("\\{ten\\}", "(.+?)")
		moulds.append([RegEx.create_from_string("(?s)^" + ("(.*?)" if open_ else "") + r + ("(.*)" if on else "") + "$"), ("%s" if open_ else "") + hole.sub(e, "%s", true).replace("{ten}", "%s") + ("%s" if on else ""), k.length() - 4 * holes.size() - (40 if open_ or on else 0)])
	moulds.sort_custom(func(a, b): return a[2] > b[2])

static func _whole(t: String) -> String:
	if marks == null: _read()
	if marks.search(t) == null and not book.has(t): return _named(t)
	for k in [t, t.trim_prefix("Cai: "), "Cai: " + t]: if book.has(k): return String(book[k]).trim_prefix("Cai: ")
	var s := t.strip_edges(); if s != t and s: var at := t.find(s); return t.left(at) + of(s) + t.substr(at + s.length())
	if alone.has(t): return alone[t]
	var up := t.left(1).to_upper() + t.substr(1); if up != t and book.has(up): return String(book[up]).left(1).to_lower() + String(book[up]).substr(1)
	if inside.has(t): return inside[t]
	if t.ends_with(".") and book.has(t.left(-1)): return book[t.left(-1)] + "."
	if t[0] == "“" and t.ends_with("”"): return "“" + of(t.substr(1, t.length() - 2)) + "”"
	var stop := t.find(". "); if stop > 0 and book.has(t.substr(stop + 2)): return of(t.left(stop)) + ". " + book[t.substr(stop + 2)]
	for m in moulds:
		var x: RegExMatch = m[0].search(t); if x == null: continue
		var l := []; for i in range(1, x.get_group_count() + 1): l.append(of(x.get_string(i)))
		if l.size() == m[1].count("%s"): return m[1] % l
	for cut: String in ["\n", " · ", ". ", ": ", "  "]:
		if cut in t: return cut.join(Array(t.split(cut)).map(func(q): return of(q)))
	var x := count.search(t); if x and x.get_string(2) and x.get_string(1) + x.get_string(3): return x.get_string(1) + of(x.get_string(2)) + x.get_string(3)      # +3% before it, 0 / 3 behind it
	if ", " in t: var o := ", ".join(Array(t.split(", ")).map(func(q): return of(q))); if marks.search(o) == null: return o
	if t.ends_with(" /"): return of(t.left(-2)) + " /"
	if t.ends_with("."): return of(t.left(-1)) + "."
	return _named(t)

static func _named(t: String) -> String:      # only the names in it
	var o := ""
	for row in t.split("\n"):
		var parts := PackedStringArray(); for p in row.split(" · "): parts.append(_part(p))
		o += ("\n" if o else "") + " · ".join(parts)
	return o

static func _part(p: String) -> String:
	if alone.has(p.strip_edges()): return p.replace(p.strip_edges(), alone[p.strip_edges()])
	var o := ""; var at := 0
	for m in find.search_all(p): var e: String = inside[m.get_string()]; o += p.substr(at, m.get_start() - at); o += "t" + e.substr(1) if e.begins_with("The ") and o and not o[-2] in ".!?:\"“" else e; at = m.get_end()
	return o + p.substr(at) if at else p

func _get_message(src: StringName, _context: StringName) -> StringName: return of(src)
