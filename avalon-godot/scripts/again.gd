class_name Again
## He comes back to Lullwave: after the fifth chapter Mari and Nesta know where she came from, after the ninth he knows his own name. What they say then stands in maps/loi/ve-song-ru.json: "mari/truyen/5" is told first and in order, "mari/5" is small talk.
const HOME := "mo-dau-song-ru"; const LINES := "res://maps/loi/ve-song-ru.json"

## Which return it is: 0 none, 5 or 9. won: Bag.done.
static func since(won: Dictionary) -> int: return 9 if won.has(Memory.key(9)) else 5 if won.has(Memory.key(5)) else 0
static func tell(key: String, folk: Array, won: Dictionary) -> void:
	var n := since(won); if key != HOME or n == 0: return
	var d = JSON.parse_string(FileAccess.get_file_as_string(LINES)); if not d is Dictionary: return
	for f: Folk in folk:
		if f.id == "carys": f.lines = []; continue      # she has met him: only her small talk is left
		if not d.has("%s/%d" % [f.id, n]): continue
		f.lines = [] if won.has(Memory.key(10)) else d["%s/truyen/%d" % [f.id, n]]; f.small = d["%s/%d" % [f.id, n]]; f.at = 0; f.deck = []      # once the king has fallen nobody sends him to the castle any more
