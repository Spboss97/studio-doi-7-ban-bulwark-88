extends SceneTree
## The villagers had no run: when a boss wakes they must get away. All people share one skeleton (the rests are turned the same way),
## so the run of a grown man and of a woman in a skirt is laid on them; hands that hold something and the face keep what they do in the walk.
##   godot --headless --path . -s nan/dan_chay.gd        after people.py built dan_0, dan_1, dan_2 anew: once more
const FROM := {"dan_0": ["maud", 1.0, "L"], "dan_1": ["gunnar", 1.0, ""], "dan_2": ["maud", 0.75, "R"]}      # whose run, how quick against him, the side that carries
const BODY := ["hips", "spine", "chest", "neck", "head", "clavi", "arm", "fore", "hand", "thigh", "shin", "foot", "toe"]

func _init() -> void:
	for n: String in FROM: _give(n, FROM[n][0], FROM[n][1], FROM[n][2])
	quit()

func _part(p: String) -> String: return p.trim_suffix("L").trim_suffix("R")

func _give(n: String, giver: String, quick: float, carries: String) -> void:
	var b: Resource = load("res://nhan-vat/%s.res" % n); var g: Resource = load("res://nhan-vat/%s.res" % giver); var walk: Animation = b.moves.get_animation("walk"); var run: Animation = g.moves.get_animation("run")
	var out := Animation.new(); out.length = run.length / quick; out.loop_mode = Animation.LOOP_LINEAR; var high: float = float(b.meta.hips) / float(g.meta.hips); var laid := 0; var speed: float = snappedf(float(g.meta.speed.run) * high * quick, 0.01)
	for t in walk.get_track_count():
		var path := walk.track_get_path(t); var kind := walk.track_get_type(t); var bone := path.get_concatenated_subnames(); var k := out.add_track(kind); out.track_set_path(k, path); out.track_set_interpolation_type(k, walk.track_get_interpolation_type(t))
		var arm := carries != "" and bone.ends_with(carries) and _part(bone) in ["arm", "fore", "hand", "clavi"]; var from := run.find_track(path, kind) if (_part(bone) in BODY or bone.begins_with("sk")) and not arm else -1
		if from >= 0:
			laid += 1
			for i in run.track_get_key_count(from): var v: Variant = run.track_get_key_value(from, i); out.track_insert_key(k, run.track_get_key_time(from, i) / quick, v * high if kind == Animation.TYPE_POSITION_3D else v)
		else:      # the things carried, the face, and the hem if the other has none: as in the walk, at the pace of the run
			for i in walk.track_get_key_count(t): out.track_insert_key(k, walk.track_get_key_time(t, i) / walk.length * out.length, walk.track_get_key_value(t, i))
	var lib: AnimationLibrary = b.moves
	if lib.has_animation("run"): lib.remove_animation("run")
	lib.add_animation("run", out); b.meta.speed.run = speed; print("chay ", n, " from ", giver, " ", laid, " tracks laid, ", speed, " m/s ", ResourceSaver.save(b, "res://nhan-vat/%s.res" % n, ResourceSaver.FLAG_COMPRESS))
