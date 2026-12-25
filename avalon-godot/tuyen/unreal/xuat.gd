extends SceneTree
## Takes one map out of the game for Unreal: every different mesh once, where its copies stand, and the ground with the colours of its grass as pictures from above.
## godot --path . -s tuyen/unreal/xuat.gd -- choi res://maps/X.json out=DIR      (needs a real renderer, not --headless); then goi_glb.py DIR
const SIZE := 4096; const W := 64.0      # the pictures: dots across, metres across
var dir := ""
func _init() -> void: go.call_deferred()
func go() -> void:
	root.disable_3d = true      # nobody looks: without a graphics card the pictures of the world itself take minutes
	for a in OS.get_cmdline_user_args(): if a.begins_with("out="): dir = a.substr(4)
	var m = (load("res://main.tscn") as PackedScene).instantiate(); root.add_child(m)
	for i in 12: await process_frame
	print("STANDS ", Time.get_ticks_msec())
	var meshes := {}; var list := []; var places := []; var ground: MeshInstance3D; var water := []
	for n in root.find_children("*", "GeometryInstance3D", true, false):
		var multi: bool = n is MultiMeshInstance3D and n.multimesh != null; var mesh: Mesh = n.multimesh.mesh if multi else (n.mesh if n is MeshInstance3D else null)
		if mesh == null or not n.is_visible_in_tree(): continue
		var mt: Material = n.material_override
		if mt == null and n is MeshInstance3D: mt = n.get_surface_override_material(0)
		if mt == null: mt = mesh.surface_get_material(0)
		if not mt is ShaderMaterial: continue
		var what: String = mt.shader.resource_path.get_file().get_basename().trim_suffix("_window")
		if what == "water": water.append([n.global_position.x, n.global_position.y, n.global_position.z, mesh.get_aabb().size.x, mesh.get_aabb().size.z]); continue
		if not what in ["thing", "plant", "ground"]: continue
		if what == "ground": ground = n
		var key := str(mesh.get_instance_id()) + what + str(mt.get_shader_parameter("grassy"))
		if not meshes.has(key): meshes[key] = list.size(); list.append({kind = what, grassy = mt.get_shader_parameter("grassy") if mt.get_shader_parameter("grassy") != null else 0.0, parts = _write(mesh, list.size())})
		var at := []
		if multi:
			var many: int = n.multimesh.visible_instance_count if n.multimesh.visible_instance_count >= 0 else n.multimesh.instance_count
			for i in many: at.append(_flat(n.global_transform * n.multimesh.get_instance_transform(i)))
		else: at.append(_flat(n.global_transform))
		places.append({mesh = meshes[key], at = at})
	var sun := []; for l in root.find_children("*", "Light3D", true, false): if l.is_visible_in_tree(): sun.append({kind = l.get_class(), at = _flat(l.global_transform), colour = [l.light_color.r, l.light_color.g, l.light_color.b], energy = l.light_energy, wide = l.omni_range if l is OmniLight3D else 0.0})
	var folk: Array = m.plan.get("folk", []); var floors := folk.map(func(q): return [q[1], q[2], load("res://scripts/land.gd").floor_at(q[1], q[2])])
	FileAccess.open(dir + "/map.json", FileAccess.WRITE).store_string(JSON.stringify({folk = folk, floors = floors, meshes = list, places = places, water = water, lights = sun, wide = W}))
	print("OUT ", list.size(), " meshes, ", places.reduce(func(a, p): return a + p.at.size(), 0), " copies, water ", water, " lights ", sun.size())
	await _picture(ground.mesh, ground.global_transform, ground.material_override if ground.material_override else ground.mesh.surface_get_material(0), "ground")
	var s := Shader.new(); s.code = "shader_type spatial; render_mode unshaded;\n#include \"res://shaders/common.gdshaderinc\"\nvarying vec3 w; void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; } void fragment() { ALBEDO = grass_top(w.xz); }"
	var sm := ShaderMaterial.new(); sm.shader = s; var pl := PlaneMesh.new(); pl.size = Vector2(W, W); await _picture(pl, Transform3D(), sm, "grass")
	quit()
func _flat(t: Transform3D) -> Array: return [t.basis.x.x, t.basis.x.y, t.basis.x.z, t.basis.y.x, t.basis.y.y, t.basis.y.z, t.basis.z.x, t.basis.z.y, t.basis.z.z, t.origin.x, t.origin.y, t.origin.z]
func _write(mesh: Mesh, no: int) -> Array:
	var out := []
	for s in mesh.get_surface_count():
		var a := mesh.surface_get_arrays(s); var f := FileAccess.open("%s/%d_%d.raw" % [dir, no, s], FileAccess.WRITE); var n: int = a[Mesh.ARRAY_VERTEX].size(); var d := {n = n}
		for q in [[Mesh.ARRAY_VERTEX, "v"], [Mesh.ARRAY_NORMAL, "nn"], [Mesh.ARRAY_COLOR, "c"], [Mesh.ARRAY_TEX_UV, "u"], [Mesh.ARRAY_TEX_UV2, "u2"], [Mesh.ARRAY_INDEX, "i"]]:
			if a[q[0]] == null or a[q[0]].size() == 0: continue
			var b: PackedByteArray = a[q[0]].to_byte_array(); d[q[1]] = [f.get_position(), b.size()]; f.store_buffer(b)
		out.append(d)
	return out
## Only the colour of a thing, without light, seen straight from above.
func _picture(mesh: Mesh, t: Transform3D, mt: Material, called: String) -> void:
	var v := SubViewport.new(); v.own_world_3d = true; v.size = Vector2i(SIZE, SIZE); v.debug_draw = Viewport.DEBUG_DRAW_UNSHADED; v.render_target_update_mode = SubViewport.UPDATE_ALWAYS; root.add_child(v)
	var i := MeshInstance3D.new(); i.mesh = mesh; i.material_override = mt; v.add_child(i); i.global_transform = t
	var c := Camera3D.new(); c.projection = Camera3D.PROJECTION_ORTHOGONAL; c.size = W; c.near = 0.1; c.far = 200.0; v.add_child(c); c.global_transform = Transform3D(Basis(Vector3.RIGHT, -PI / 2), Vector3(0, 100, 0)); c.current = true
	var e := Environment.new(); e.background_mode = Environment.BG_COLOR; e.background_color = Color(0.1, 0.08, 0.06); c.environment = e
	for k in 4: await process_frame
	v.get_texture().get_image().save_png("%s/%s.png" % [dir, called]); print("PICTURE ", called); v.queue_free()
