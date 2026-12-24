class_name Voice
## What is said is heard, in English, while the box shows it in Vietnamese. One file for each line of each person: am/loi/WHO/HASH.ogg, made by tuyen/giong.py. Where there is none, nothing is heard and nothing else changes.
## People speak one at a time, at the ear. Creatures of a man's shape speak from where they stand, seldom, and never two at once.

const APART := 6.0      # so many seconds at least between two creatures that speak
static var book := {}; static var free_at := 0.0; static var heard := []      # heard: for the tests

static func file(who: String, line: String) -> String: return "loi/%s/%s" % [who, line.md5_text().left(12)]

## Somebody says this line. Gives back how many seconds it lasts, 0 when it is not heard.
static func say(who: String, line: String) -> float:
	hush(); var n := file("cai" if line.begins_with("Cai: ") else who, line)
	if not Sound.there(n) or not Sound._up(): return 0.0
	var p := Sound.me.mouth; p.stream = Sound.stream(n); p.play(); return p.stream.get_length() if p.stream else 0.0

static func hush() -> void: if is_instance_valid(Sound.me): Sound.me.mouth.stop()

## A creature: when is thay (it sees him), danh (it strikes), no (enraged), chet (it falls). sure: a boss, who always speaks and is not kept waiting. Gives back the line it says, "" when it keeps still.
static func fiend(who: String, when: String, at: Vector3, sure := false) -> String:
	if book.is_empty(): book = JSON.parse_string(FileAccess.get_file_as_string("res://maps/quai-noi.json")); _more()
	if not book.has(who) or not book[who].has(when): return ""
	var now := Time.get_ticks_msec() / 1000.0; var chance: float = {"thay": 0.7, "danh": 0.22, "chet": 0.5}.get(when, 1.0)
	if not sure and (now < free_at or randf() > chance): return ""
	var l: String = book[who][when].pick_random()[0]; heard.append([who, when, l]); if heard.size() > 60: heard.pop_front()
	free_at = now + APART; Sound.at(file("quai-" + who, l), at, 3.0 if sure else 0.0); return l

static func _more() -> void:      # the ten rivals and the Gatekeeper: maps/loi/boss-phu.json, in three heaps
	var d = JSON.parse_string(FileAccess.get_file_as_string("res://maps/loi/boss-phu.json")); if not d is Dictionary: return
	for w in d:
		var o := {}; for q in [["mo", "thay"], ["gian", "no"], ["nga", "chet"]]: if d[w].get(q[0]): o[q[1]] = d[w][q[0]].map(func(l): return [l])
		if o: book[w] = o

## The same, with the words over its head for as long as they take to read.
static func cry(f: Node3D, who: String, when: String, high: float, sure := false) -> void:
	var s := fiend(who, when, f.global_position, sure); if s == "" or f.get_parent() == null: return
	var l := Label3D.new(); l.text = s; l.font_size = 64 if sure else 46; l.pixel_size = 0.0055; l.outline_size = 16; l.modulate = Color("f0b8a0"); l.outline_modulate = Color(0.08, 0.02, 0.02, 0.95); l.billboard = BaseMaterial3D.BILLBOARD_ENABLED; l.no_depth_test = true; l.render_priority = 60; l.outline_render_priority = 59; l.position = f.position + Vector3(0, high, 0); f.get_parent().add_child(l)
	var t := l.create_tween(); t.tween_interval(1.4 + 0.05 * s.length()); t.tween_property(l, "modulate:a", 0.0, 0.4); t.parallel().tween_property(l, "outline_modulate:a", 0.0, 0.4); t.tween_callback(l.queue_free)
