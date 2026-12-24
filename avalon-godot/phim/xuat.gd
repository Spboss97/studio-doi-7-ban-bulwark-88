extends SceneTree
## Lays the castle and the people of the opening films down as plain numbers for Blender: godot --headless --path . -s phim/xuat.gd -- OUT-FOLDER
## Each NAME.json says what stands where in NAME.bin. Parts keep the UV2 of the game (stuff, colour slot, group), the bones move 30 times a second.
var buf := PackedByteArray(); var to := ""

func _init() -> void:
	to = OS.get_cmdline_user_args()[0]; DirAccess.make_dir_recursive_absolute(to)
	var kings := Array(OS.get_cmdline_user_args()).filter(func(q): return q.begins_with("trum_"))      # OUT-FOLDER trum_08: both bodies of that boss with all their moves, for phim/ra_mat.py
	if kings:
		for q in kings: for n in [q, q + "_2"]: var k := Actor.make(n); _actor(n, k, Array(k.body.moves.get_animation_list()))
		quit(); return
	if not OS.get_cmdline_user_args().has("cai"): _castle()
	if OS.get_cmdline_user_args().has("lau_dai"): quit(); return      # the castle alone
	var cai := Actor.make("cai"); Gear.arm(cai, "vk-thuong_cu", 3)
	for id in ["tb-giap_vua", "tb-gang_sat", "tb-ung_gio", "tb-choang_vua", "tb-mu_vua"]: Gear.put(cai, id, 2)
	_actor("cai_giap", cai, ["idle", "raise", "rise", "thrust", "stab", "run", "walk", "hit", "die", "bell", "cast", "sweep", "talk", "phim_dung_len", "phim_ghi", "phim_vang", "slam", "smash", "swing", "dash"])
	if OS.get_cmdline_user_args().has("cai"): quit(); return      # Cai in armour alone, for the bosses' falls
	var bare := Actor.make("cai"); Gear.arm(bare, "vk-thuong_cu", 0); _actor("cai", bare, ["idle", "die", "hit", "rise", "talk", "phim_nam", "phim_mo_mat", "phim_tinh", "phim_ngoi_day", "phim_ngoi", "phim_vang"])
	_actor("vua", Actor.make("trum_10"), ["idle", "talk", "catch", "day", "howl", "run", "walk", "attack1", "attack2", "attack3", "tram", "dam", "blast", "roi", "phim_ngoi", "phim_dung", "phim_bat", "phim_nghieng", "phim_cui", "phim_vo"])
	_actor("mari", Actor.make("mari"), ["idle", "goi", "talk", "phim_quy", "phim_goi", "phim_che_mieng", "phim_goi_ba", "phim_do_day", "phim_do"]); _actor("nesta", Actor.make("nesta"), ["idle", "walk", "cham"]); _actor("elen", Actor.make("elen"), ["idle", "attack1", "skill", "talk"])
	quit()

func put_(a: PackedByteArray) -> Array: var k := buf.size(); buf.append_array(a); return [k, a.size()]
func save(name_: String, h: Dictionary) -> void:
	var f := FileAccess.open(to + "/" + name_ + ".bin", FileAccess.WRITE); f.store_buffer(buf); f.close(); f = FileAccess.open(to + "/" + name_ + ".json", FileAccess.WRITE); f.store_string(JSON.stringify(h)); f.close(); print(name_, " ", buf.size() / 1000000, " MB, parts ", h.parts.size()); buf = PackedByteArray()

func part(name_: String, a: Array) -> Dictionary:
	var h := {"name": name_, "v": put_(a[Mesh.ARRAY_VERTEX].to_byte_array()), "n": put_(a[Mesh.ARRAY_NORMAL].to_byte_array()), "ix": put_(a[Mesh.ARRAY_INDEX].to_byte_array())}
	for q in [["c", Mesh.ARRAY_COLOR], ["uv", Mesh.ARRAY_TEX_UV], ["uv2", Mesh.ARRAY_TEX_UV2], ["b", Mesh.ARRAY_BONES], ["w", Mesh.ARRAY_WEIGHTS]]:
		if a[q[1]] != null and a[q[1]].size() > 0:
			var x: Variant = a[q[1]]
			if x is PackedFloat64Array: x = PackedFloat32Array(x)
			h[q[0]] = put_(x.to_byte_array())
	h.bn = a[Mesh.ARRAY_BONES].size() / a[Mesh.ARRAY_VERTEX].size() if a[Mesh.ARRAY_BONES] != null else 0; return h

func _castle() -> void:
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://maps/mo-dau-hac-thanh.json")); var h := {"parts": [], "sea": plan.sea, "sun": [Castle.SUN.x, Castle.SUN.y, Castle.SUN.z], "isle": plan.isle}
	var cloth := MB.new(12); var F := Castle.FRONT
	for sg in [-1.0, 1.0]:
		for q in [[11.6, 21.6, F + 4.02, 2.2, 11.0], [29.0, 16.0, F + 5.62, 2.2, 9.5]]: Castle.banner(cloth, Vector3(sg * q[0], q[1], q[2]), q[3], q[4], Color("4e0d17"))
	for q in [["cong", Castle.gatehouse(5)], ["thap", Castle.keep(6)], ["trai", Castle.walls(7, -1.0)], ["phai", Castle.walls(8, 1.0)], ["san", Castle.court(9)], ["vach", Castle.cliff(10, plan.isle, plan.sea)], ["co", cloth]]:
		var m: MB = q[1]; var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = m.v; a[Mesh.ARRAY_NORMAL] = m.n; a[Mesh.ARRAY_COLOR] = m.c; a[Mesh.ARRAY_TEX_UV] = m.uv; a[Mesh.ARRAY_TEX_UV2] = _plain(m.uv2) if m != cloth else m.uv2; a[Mesh.ARRAY_INDEX] = m.ix; h.parts.append(part(q[0], a))
	save("lau_dai", h)

func _plain(u: PackedVector2Array) -> PackedVector2Array:      # the newer stuffs of the castle told as the nearest of the eight that phim/kho.py knows
	var o := u.duplicate(); for i in o.size(): var k := roundi(o[i].x); if k > 7: o[i].x = 2.0 if k < 10 else 4.0
	return o

func pal(m: ShaderMaterial) -> Array: return Array(m.get_shader_parameter("pal")).map(func(v): return [v.x, v.y, v.z])
func xf(t: Transform3D) -> Array: return [t.basis.x, t.basis.y, t.basis.z, t.origin].map(func(v): return [v.x, v.y, v.z])

func _actor(name_: String, a: Actor, wanted: Array) -> void:
	var b := a.body; var h := {"parts": [], "bones": Array(b.bones), "parents": Array(b.parents), "offsets": Array(b.offsets).map(func(v): return [v.x, v.y, v.z]), "moves": {}, "meta": b.meta, "springs": b.springs}; var hide := 0
	var p := part("than", b.mesh.surface_get_arrays(0)); p.pal = pal(a.mat); p.looks = {}
	for k in ["rim_col", "vein_col", "vein", "power", "ghost"]: var v: Variant = a.mat.get_shader_parameter(k); if v != null: p.looks[k] = [v.x, v.y, v.z] if v is Vector3 else v
	h.parts.append(p)
	for q in a.worn: var w: MeshInstance3D = a.worn[q]; hide |= int(w.get_meta("hide", 0)); p = part("mac_" + q, w.mesh.surface_get_arrays(0)); p.pal = pal(w.material_override); h.parts.append(p)
	for q in a.hung: var t: Thing = a.hung[q].get_child(0); p = part("treo_" + q, t.look.mesh.surface_get_arrays(0)); p.pal = pal(t.mat); p.bone = a.hung[q].bone_name; p.at = xf(t.transform); p.tip = t.tip(); h.parts.append(p)
	h.hide = hide
	for n in wanted:
		if not b.moves.has_animation(n): print("  no move ", n); continue
		var an := b.moves.get_animation(n); var k := int(round(an.length * 30.0)) + 1; var nb := b.bones.size(); var d := PackedFloat32Array(); d.resize(k * nb * 7)
		for f in k: for i in nb: var o := (f * nb + i) * 7; d[o] = b.offsets[i].x; d[o + 1] = b.offsets[i].y; d[o + 2] = b.offsets[i].z; d[o + 6] = 1.0
		for t in an.get_track_count():
			var i := b.bones.find(String(an.track_get_path(t).get_concatenated_subnames())); var ty := an.track_get_type(t); if i < 0: continue
			for f in k:
				var o := (f * nb + i) * 7; var s := minf(f / 30.0, an.length)
				if ty == Animation.TYPE_POSITION_3D: var v := an.position_track_interpolate(t, s); d[o] = v.x; d[o + 1] = v.y; d[o + 2] = v.z
				elif ty == Animation.TYPE_ROTATION_3D: var r := an.rotation_track_interpolate(t, s); d[o + 3] = r.x; d[o + 4] = r.y; d[o + 5] = r.z; d[o + 6] = r.w
		h.moves[n] = {"frames": k, "at": put_(d.to_byte_array()), "marks": Array(an.get_marker_names()).map(func(m): return an.get_marker_time(m))}
	save(name_, h)
