extends SceneTree
## What the game asks for and has not, and what lies there and nobody asks for: godot --headless --path . -s nan/ra_soat.gd
## Goes by the game's own tables: things, creatures, bosses, people, maps, sounds. Voices are only counted where am/loi is (on the user's machine).
func _init() -> void: _go.call_deferred()
func row(what: String, l: Array, of := -1) -> void: var s := l.map(func(x): return str(x)); print("RA %s: %d%s %s" % [what, l.size(), " of %d" % of if of >= 0 else "", ", ".join(s.slice(0, 60))])
func body(id: String) -> bool: return ResourceLoader.exists("res://nhan-vat/%s.res" % id)
func _go() -> void:
	var asked := {}; var maps := {}
	for f in DirAccess.get_files_at("res://maps"): if f.ends_with(".json"): var d = JSON.parse_string(FileAccess.get_file_as_string("res://maps/" + f)); if d is Dictionary and d.has("start"): maps[f.get_basename()] = d
	# things
	var all := Items.ALL.keys() + Items.GOODS.keys(); row("things that borrow the body of another", all.filter(func(k): return Items.shape(k) != k), all.size()); row("things without any body", all.filter(func(k): return not k.begins_with("yp-") and not ResourceLoader.exists("res://vat-pham/%s.res" % Items.shape(k))))
	# creatures: body, eleven clans, elite, far body, moves, sounds
	var no := []; var mute := []
	for k in Cast.KINDS:
		for a in [k, "ta_" + k]:
			if not body(a): no.append(a); continue
			if not body("xa/" + a): no.append("xa/" + a)
			for i in 11: if not ResourceLoader.exists("res://nhan-vat/%s-%02d.res" % [a, i]): no.append("%s-%02d" % [a, i])
			for s in ["keu-", "dau-", "chet-", "buoc-", "vung-"]: if Sound.takes(s + a).is_empty(): mute.append(s + a)
	for i in range(1, 11): for a in ["trum_%02d" % i, "phu_%02d" % i]: if not body(a): no.append(a)
	for i in range(1, 12): for s in ["gam-", "dau-", "chet-", "buoc-", "vung-"]: if Sound.takes("%s%02d" % [s, i]).is_empty(): mute.append("%s%02d" % [s, i])
	for i in range(1, 11): for s in ["gam-", "dau-", "chet-", "buoc-", "vung-"]: if Sound.takes("%sp%02d" % [s, i]).is_empty(): mute.append("%sp%02d" % [s, i])
	for i in range(1, 11): for n in ["nhac-trum-%02d" % i, "nhac-trum-%02d-2" % i, "nhac-nen-%02d" % i]: if not Sound.there(n): mute.append(n)
	row("creatures and bosses without a body", no); row("creatures and bosses without a sound", mute)
	# people
	var ids := {}; for k in Cast.PEOPLE: ids[k] = 1
	for f in ["tran", "thanh"]: for m in (JSON.parse_string(FileAccess.get_file_as_string("res://maps/pho/%s.json" % f)) as Dictionary).values(): for p in m.values(): if p is Dictionary and (p.has("body") or p.has("like")): ids[p.get("body", p.get("like"))] = 1
	for m in maps.values(): for q in m.get("folk", []): if not q[0].begins_with("nguoi:"): ids[q[0]] = 1
	row("people without a body", ids.keys().filter(func(k): return not body(k)), ids.size()); var stiff := []
	for k in ids: if body(k): var b = load("res://nhan-vat/%s.res" % k); var m: Dictionary = b.meta if "meta" in b else {}; var l: Array = m.get("moves", {}).keys() if m.get("moves") is Dictionary else []; for w in ["idle", "walk", "talk", "work"]: if l and not w in l: stiff.append(k + ":" + w)
	row("people who lack a move", stiff)
	# maps
	var strange := {}; var things := {}
	for k in maps: for q in maps[k].get("things", []): things[q[0]] = things.get(q[0], 0) + 1
	row("maps without a small picture", maps.keys().filter(func(k): return not FileAccess.file_exists("res://maps/nho/%s.thumb" % k)), maps.size())
	var made: Array = load("res://scripts/world.gd").KINDS.keys() + Haven.KINDS.keys() + Joinery.KINDS.keys() + Pho.KINDS.keys() + Thanh.KINDS.keys() + Shore.KINDS.keys()
	for i in range(0, 11): var s := "res://scripts/vat_c%02d.gd" % i; if ResourceLoader.exists(s): made += (load(s).KINDS as Dictionary).keys()
	row("things on maps that nobody makes", things.keys().filter(func(k): return not k in made), things.size()); row("things made and set down on no map", made.filter(func(k): return not things.has(k)), made.size())
	# voices
	if DirAccess.dir_exists_absolute("res://am/loi"): var have := 0; for d in DirAccess.get_directories_at("res://am/loi"): have += Array(DirAccess.get_files_at("res://am/loi/" + d)).filter(func(f): return f.ends_with(".ogg")).size(); print("RA voices: %d lines" % have)
	quit()
