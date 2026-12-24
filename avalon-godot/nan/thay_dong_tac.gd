extends SceneTree
## Puts some moves of a freshly baked .bin into a packed body and leaves all else as it was. -- FILE.bin NAME:MOVE,MOVE...
## One word for name and moves on purpose: pack.gd packs anew, over the file, every body whose bare name it finds among the words.
func _init() -> void:
	var w := OS.get_cmdline_user_args(); var a := PackedStringArray([w[0], w[1].get_slice(":", 0)]) + w[1].get_slice(":", 1).split(","); var pack: Object = load("res://nan/pack.gd"); var tmp := "user://moi.res"
	var p: Object = pack.new(); p.one(a[0], tmp); var from: Resource = ResourceLoader.load(tmp, "", ResourceLoader.CACHE_MODE_IGNORE); var to: Resource = load("res://nhan-vat/%s.res" % a[1])
	if from.bones != to.bones or from.parents != to.parents: print("thay ", a[1], " KHAC XUONG"); quit(1); return
	var off := 0.0; for i in from.offsets.size(): off = maxf(off, from.offsets[i].distance_to(to.offsets[i]))
	var l := AnimationLibrary.new(); var many: int = to.moves.get_animation_list().size()      # a library made anew: moves of two files may bear the same inner name, and one would swallow the other
	var all: Array = Array(to.moves.get_animation_list()); for c in a.slice(2): if not c in all and from.moves.has_animation(c): all.append(c)      # a move he did not have yet
	many = all.size()
	for c: String in all:
		var q: Animation = (from if c in a.slice(2) else to).moves.get_animation(c); var n := Animation.new(); n.length = q.length; n.loop_mode = q.loop_mode; n.step = q.step
		for i in q.get_track_count(): q.copy_track(i, n)
		for k in q.get_marker_names(): n.add_marker(k, q.get_marker_time(k))
		l.add_animation(c, n)
	to.moves = l; if from.meta.has("sit"): var sit: Dictionary = to.meta.get("sit", {}).duplicate(); sit.merge(from.meta.sit, true); to.meta.sit = sit
	print("thay ", a[1], " ", a.slice(2), " xuong lech ", off, " ", ResourceSaver.save(to, "res://nhan-vat/%s.res" % a[1], ResourceSaver.FLAG_COMPRESS)); var again: Resource = ResourceLoader.load("res://nhan-vat/%s.res" % a[1], "", ResourceLoader.CACHE_MODE_IGNORE); var now: int = again.moves.get_animation_list().size()
	print("   dong tac ", many, " -> ", now, "" if now == many else " MAT DONG TAC"); quit(int(now != many))
