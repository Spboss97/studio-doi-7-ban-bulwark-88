extends SceneTree
## The bones of a body as JSON, for tools that bake new moves without its mesh: godot --headless --path . -s nan/xuong_ra.gd -- NAME OUT.json
func _init() -> void:
	var a := OS.get_cmdline_user_args(); var b: Body = load("res://nhan-vat/%s.res" % a[0]); var out := {"bones": []}
	for i in b.bones.size(): var o: Vector3 = b.offsets[i]; out.bones.append([b.bones[i], b.parents[i], [o.x, o.y, o.z]])
	FileAccess.open(a[1], FileAccess.WRITE).store_string(JSON.stringify(out)); quit()
