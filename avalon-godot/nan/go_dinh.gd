extends SceneTree
## Lays the turns found by nan/go_dinh.py upon the moves of a packed body. godot --headless --path . -s nan/go_dinh.gd -- DIR NAME ...  (DIR/NAME.json)
func _init() -> void:
	var a := OS.get_cmdline_user_args()
	for n in a.slice(1):
		var o: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("%s/%s.json" % [a[0], n])); var b: Resource = load("res://nhan-vat/%s.res" % n); var many := 0
		for c: String in o:
			var an: Animation = b.moves.get_animation(c); var ts: Array = o[c].t
			for q: String in o[c].xuong:
				var l: Array = o[c].xuong[q]; var way := NodePath("Bones:" + q); var i := an.find_track(way, Animation.TYPE_ROTATION_3D); var at := {}
				if i < 0: i = an.add_track(Animation.TYPE_ROTATION_3D); an.track_set_path(i, way); an.track_set_interpolation_type(i, Animation.INTERPOLATION_LINEAR); an.rotation_track_insert_key(i, 0.0, Quaternion.IDENTITY)
				for k in an.track_get_key_count(i): at[snappedf(an.track_get_key_time(i, k), 0.0001)] = true
				for t: float in ts: at[snappedf(t, 0.0001)] = true
				var times := at.keys(); times.sort(); var new_: Array[Quaternion] = []; var w := 0
				for t: float in times:
					while w < ts.size() - 2 and ts[w + 1] <= t: w += 1
					var f := clampf((t - ts[w]) / maxf(ts[mini(w + 1, ts.size() - 1)] - ts[w], 1e-5), 0, 1); var x: Array = l[w]; var y: Array = l[mini(w + 1, ts.size() - 1)]
					new_.append((an.rotation_track_interpolate(i, t) * Quaternion(x[0], x[1], x[2], x[3]).normalized().slerp(Quaternion(y[0], y[1], y[2], y[3]).normalized(), f)).normalized())
				while an.track_get_key_count(i) > 0: an.track_remove_key(i, 0)
				for k in times.size(): an.rotation_track_insert_key(i, times[k], new_[k])
				many += 1
		print("go ", n, " ", many, " ", ResourceSaver.save(b, "res://nhan-vat/%s.res" % n, ResourceSaver.FLAG_COMPRESS))
	quit()
