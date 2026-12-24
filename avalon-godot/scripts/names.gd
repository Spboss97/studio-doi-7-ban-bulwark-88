class_name Names extends Translation
## English names of places, people and creatures, everywhere at once. Godot asks this for every label, button, sign and tooltip before it is drawn; nothing in the game has to call it, but for what is
## drawn by hand (Names.of). The texts and the saved game keep the old names, by which things are found again. The book is maps/ten.json, written by tuyen/ten_rieng.py.
static var inside := {}; static var alone := {}; static var find: RegEx; static var seen := {}

static func begin() -> void:      # once, at the first world or menu
	if find: return
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://maps/ten.json")); inside = d.trong_cau; alone = d.mot_minh; var l := inside.keys(); l.sort_custom(func(a, b): return a.length() > b.length())
	find = RegEx.create_from_string("(?<!\\p{L})(" + "|".join(l) + ")(?!\\p{L})"); var t := Names.new(); t.locale = "en"; TranslationServer.add_translation(t); TranslationServer.set_locale("en")

static func of(t: String) -> String:
	if t == "" or t.length() < 3: return t
	if seen.has(t): return seen[t]
	begin(); var o := ""
	for row in t.split("\n"):
		var parts := PackedStringArray(); for p in row.split(" · "): parts.append(_part(p))
		o += ("\n" if o else "") + " · ".join(parts)
	if seen.size() > 4000: seen.clear()
	seen[t] = o; return o

static func _part(p: String) -> String:
	if alone.has(p.strip_edges()): return p.replace(p.strip_edges(), alone[p.strip_edges()])
	var o := ""; var at := 0
	for m in find.search_all(p): var e: String = inside[m.get_string()]; o += p.substr(at, m.get_start() - at); o += "t" + e.substr(1) if e.begins_with("The ") and o and not o[-2] in ".!?:\"“" else e; at = m.get_end()
	return o + p.substr(at) if at else p

func _get_message(src: StringName, _context: StringName) -> StringName: return of(src)
