extends SceneTree
## Which bodies and things does the game itself put on its maps? Loads every map as a player finds it, waits a little, writes down all that stands there.
## RA=OUT.txt MAN="c01-m01 c01-m02 ..." godot --headless --path . --fixed-fps 30 -s nan/kiem_ke.gd      (names after -- would make the game believe it is being tested: no creatures then)
var out := {}
func _init() -> void: go()
func go() -> void:
	await process_frame
	var a := [OS.get_environment("RA")] + Array(OS.get_environment("MAN").split(" ", false)); var land: Script = load("res://scripts/land.gd")
	for m in a.slice(1):
		land.set("file", "res://maps/%s.json" % m); change_scene_to_file("res://main.tscn"); var who := {}
		for i in 60:
			await process_frame
			if i % 20 == 19: _look(root, who, 0)
		out[m] = who
	var f := FileAccess.open(a[0], FileAccess.WRITE); f.store_string(JSON.stringify(out)); f.close(); print("KE XONG ", out.size()); quit()
func _look(n: Node, who: Dictionary, deep: int) -> void:
	var s: Script = n.get_script()
	if s:
		var k := s.resource_path.get_file().get_basename()
		if k == "actor": var id := String(n.id) + ("-%02d" % n.variant if n.variant >= 0 else ""); who[id] = 1
		elif k in ["thing", "find", "relic", "chest", "wonder"]: who["@" + k + ":" + n.name.rstrip("0123456789")] = 1
	for c in n.get_children(): _look(c, who, deep + 1)
