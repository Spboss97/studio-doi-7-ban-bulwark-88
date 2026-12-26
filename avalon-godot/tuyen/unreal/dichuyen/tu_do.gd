extends SceneTree
## The wardrobe: Cai stands still and puts on one thing after the other; each is photographed from the front, the side and the back.
## godot --path GAME -s res://tuyen/unreal/dichuyen/tu_do.gd -- G=ra5_dir DO=dir_of_things OUT=dir TOC=toc.raw LIST=mu_sat,giap_tam [CAO=420]
const Chat := preload("res://tuyen/unreal/dichuyen/chat.gd")
const HIDES := {"gear_chest": ["gear_chest", "gear_shoulders"], "gear_boots": ["gear_boots"], "gear_bracers": ["gear_bracers"], "gear_cloak": ["gear_cloak"]}
const NOSCARF := ["mu_tru", "mu_gac", "giap_tam", "giap_bang", "giap_vua", "giap_vay"]
const LOOKS := {"mu": [1.74, 0.62, [0.5, 1.57, 2.7]], "giap": [1.22, 1.15, [0.45, 1.75, 2.75]], "gang": [1.03, 0.62, [0.8, 1.9]], "ung": [0.28, 0.72, [0.6, 1.7]], "choang": [1.05, 1.55, [0.4, 2.3, 3.14]], "khien": [1.1, 1.2, [0.5, 1.4]], "phu": [1.02, 0.5, [0.35, 1.0]]}
var cfg := {}; var base := {}
func _initialize() -> void: go.call_deferred()
func get_glb(f: String, c) -> Node3D:
	var d := GLTFDocument.new(); var s := GLTFState.new(); d.append_from_file(f, s); var o := d.generate_scene(s)
	for m in o.find_children("*", "MeshInstance3D", true, false): c.dress(m)
	root.add_child(o); return o
func light(piv: Node3D, x: float, y: float, e: float, c: Color) -> void: var l := DirectionalLight3D.new(); l.rotation = Vector3(x, y, 0); l.light_energy = e; l.light_color = c; l.shadow_enabled = x < -0.5; l.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL; l.directional_shadow_max_distance = 6; piv.add_child(l)
func go() -> void:
	for q in OS.get_cmdline_user_args(): var s := q.split("=", true, 1); cfg[s[0]] = s[1] if s.size() > 1 else "1"
	RenderingServer.render_loop_enabled = false; var H := int(cfg.get("CAO", "420")); root.size = Vector2i(H, H); root.msaa_3d = Viewport.MSAA_4X
	var e := WorldEnvironment.new(); var v := Environment.new(); v.background_mode = Environment.BG_COLOR; v.background_color = Color(0.30, 0.32, 0.35); var sky := Sky.new(); var pm := ProceduralSkyMaterial.new(); pm.sky_top_color = Color(0.5, 0.6, 0.75); pm.sky_horizon_color = Color(0.85, 0.85, 0.85); pm.ground_bottom_color = Color(0.2, 0.18, 0.15); sky.sky_material = pm; v.sky = sky
	v.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; v.ambient_light_energy = 0.4; v.reflected_light_source = Environment.REFLECTION_SOURCE_SKY; v.tonemap_mode = Environment.TONE_MAPPER_FILMIC; e.environment = v; root.add_child(e)
	var piv := Node3D.new(); root.add_child(piv); light(piv, -0.7, 0.6, 1.25, Color(1, 0.95, 0.88)); light(piv, -0.35, -2.4, 0.45, Color(0.95, 0.95, 1))
	var c := Chat.new(); c.G = cfg.G
	for k in ["body", "gear_chest", "gear_shoulders", "gear_boots", "gear_bracers", "gear_cloak", "gear_scarf"]: base[k] = get_glb("%s/%s.glb" % [cfg.G, k], c)
	var hair := MeshInstance3D.new(); root.add_child(hair); var raw := FileAccess.get_file_as_bytes(cfg.TOC).to_float32_array(); var cam := Camera3D.new(); cam.fov = 24; root.add_child(cam); cam.make_current()
	for id: String in String(cfg.LIST).split(","):
		var kind := id.split("_")[0]; var cc := Chat.new(); cc.G = cfg.G; cc.have = c.have; var f: String = "%s/%s.glb" % [cfg.DO, id]; var o: Node3D = null; var slot := ""
		if id != "goc": var j := head_of(f); slot = j.extras.slot; cc.light = Color(String(j.extras.light)); o = get_glb(f, cc)
		for k in base: base[k].visible = not (k in HIDES.get(slot, [])) and not (k == "gear_scarf" and id in NOSCARF) and not (k == "gear_cloak" and kind in ["giap", "khien"])
		var own: String = "%s/%s.toc" % [cfg.DO, id]; hair.mesh = strands(FileAccess.get_file_as_bytes(own).to_float32_array() if FileAccess.file_exists(own) else raw)
		var q: Array = LOOKS.get(kind, [0.95, 2.1, [0.5, 3.0]]); var n := 0
		for a in q[2]:
			var d: float = q[1] / 2 / tan(deg_to_rad(12)) * 1.05; var at := Vector3(0, q[0], 0)
			if kind == "gang": at.x = 0.42
			piv.rotation.y = a - 0.5; cam.look_at_from_position(at + Vector3(sin(a) * d, d * 0.10, cos(a) * d), at); RenderingServer.render_loop_enabled = true; await process_frame; await process_frame; RenderingServer.render_loop_enabled = false; root.get_texture().get_image().save_jpg("%s/%s-%d.jpg" % [cfg.OUT, id, n], 0.93); n += 1
		if o: o.queue_free()
	quit()
func head_of(f: String) -> Dictionary: var a := FileAccess.open(f, FileAccess.READ); a.seek(12); var n := a.get_32(); a.get_32(); return JSON.parse_string(a.get_buffer(n).get_string_from_utf8())
func strands(raw: PackedFloat32Array) -> ArrayMesh:
	var K := 9; var N := raw.size() / 3 / K; var V := PackedVector3Array(); var Nn := PackedVector3Array(); var C := PackedColorArray(); var I := PackedInt32Array(); var r := RandomNumberGenerator.new(); r.seed = 3; var id := 0
	for i in N:
		var sh := r.randf_range(0.7, 1.25)
		if raw[i * K * 3 + 1] < 0.5: continue
		var P := PackedVector3Array(); for k in K: var b := (i * K + k) * 3; P.append(Vector3(raw[b], raw[b + 1], raw[b + 2]))
		for k in K:
			var tn := (P[mini(k + 1, K - 1)] - P[maxi(k - 1, 0)]).normalized(); var out := (P[k] - Vector3(0, 1.70, 0)).normalized(); var sd := tn.cross(out).normalized() * 0.0016 * (1.0 - 0.75 * k / (K - 1))
			for s in [-1.0, 1.0]: Nn.append((out - tn * out.dot(tn)).normalized()); C.append(Color(0.20, 0.105, 0.055) * sh); V.append(P[k] + sd * s)
			if k: for z in [-2, -1, 0, 0, -1, 1]: I.append(id + z)
			id += 2
	var m := ArrayMesh.new(); if V.is_empty(): return m
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = V; a[Mesh.ARRAY_NORMAL] = Nn; a[Mesh.ARRAY_COLOR] = C; a[Mesh.ARRAY_INDEX] = I
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); var hm := StandardMaterial3D.new(); hm.vertex_color_use_as_albedo = true; hm.vertex_color_is_srgb = true; hm.cull_mode = BaseMaterial3D.CULL_DISABLED; hm.roughness = 0.75; hm.metallic_specular = 0.25; m.surface_set_material(0, hm); return m
