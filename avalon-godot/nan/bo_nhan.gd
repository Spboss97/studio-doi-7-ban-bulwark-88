extends SceneTree
## Takes the mark `mem` off packed people: it is for creatures only (their hide and their bending). -- NAMES
func _init() -> void:
	for n in OS.get_cmdline_user_args():
		var b: Resource = load("res://nhan-vat/%s.res" % n); var m: Dictionary = b.meta.duplicate(); m.erase("mem"); b.meta = m
		print("nhan ", n, " ", ResourceSaver.save(b, "res://nhan-vat/%s.res" % n, ResourceSaver.FLAG_COMPRESS))
	quit()
