extends SceneTree
## The trial ground for di_cai.gd: a player who plays by himself, foes, a camera; measures, or takes pictures.
## godot --path GAME -s res://tuyen/unreal/dichuyen/san.gd -- WORK=dir GLB=cai.glb CANH=di|soi|trum|the|mau [DO=kiem|dao|riu|thuong|cung|gay: WORK/mau_DO.json] [CHAN=1: he takes the blows on his guard] [CHUP=from,to,every OUT=dir] [KHONG=1: he never dodges]
const FPS := 60.0
var cfg := {}; var cai: Node3D; var foes: Array[Con] = []; var scene := "di"; var n := 0; var clock := 0.0; var cam: Camera3D; var cam_at := Vector3(0, 2, -5); var cam_to := Vector3(0, 1.2, 0); var title: Label; var note: Label; var lost := false
var dice := RandomNumberGenerator.new(); var hits := 0; var given := 0; var dodged := 0; var blocked := 0; var post: Node3D; var early := 0; var log_ := {"slide": 0.0, "slide_n": 0, "reach": 0.0, "under": 0.0, "near": 9.0, "blade": 9.0, "vmax": 0.0, "jerk": 0.0, "crossed": 0.0}; var was := [Vector3.INF, Vector3.INF]; var hipwas := Vector3.INF; var hv := Vector3.ZERO; var kinds := {}; var bad := []

class Con:
	var a: Node3D; var id := ""; var p := Vector3.ZERO; var yaw := 0.0; var mood := "come"; var t := 0.0; var blow := ""; var strike := 0.0; var long := 0.0; var done := true; var wait := 1.0; var size := 0.6; var reach := 1.9; var hp := 5; var dir := Vector3.ZERO; var pace := 0.0; var spin := 1.0; var turn := 0
	func set_up(root: Node, i: String, at: Vector3) -> void: id = i; a = load("res://scripts/actor.gd").make(i); root.add_child(a); p = at; a.position = p; size = 1.25 if i.begins_with("phu") else 0.45; reach = 4.0 if i.begins_with("phu") else 1.7; hp = 10 if i.begins_with("phu") else 4; wait = 1.2
	func eta() -> float: return strike - t if mood == "blow" and not done else 9.0

func _initialize() -> void: go.call_deferred()
func go() -> void:
	for q in OS.get_cmdline_user_args(): var s := q.split("=", true, 1); cfg[s[0]] = s[1] if s.size() > 1 else "1"
	scene = cfg.get("CANH", "di"); seed(7); dice.seed = int(cfg.get("GIONG", "7")); Engine.max_fps = 0; _ground(); _cai()
	match scene:
		"soi": for q in [Vector3(-3, 0, 9), Vector3(1, 0, 10.5), Vector3(5, 0, 9.5)]: _foe("soi", q)
		"trum": _foe("phu_03", Vector3(0, 0, 11))
		"the": post = Node3D.new(); root.add_child(post); post.position = Vector3(0, 0, 3.4)
	for f in foes: f.a.rng.seed = 5 + dice.seed
	var pic: bool = cfg.has("CHUP"); var w := PackedInt32Array(Array(String(cfg.get("CHUP", "0,0,2")).split(",")).map(func(v): return int(v))); var last: int = w[1] if pic else int(cfg.get("DAI", {"di": "1560", "soi": "1500", "trum": "2100", "mau": "2700", "the": "1080"}[scene])); if not pic: RenderingServer.render_loop_enabled = false
	while n <= last:
		_step(1.0 / FPS); var shoot := pic and n >= w[0] and (n - w[0]) % w[2] == 0
		if pic: RenderingServer.render_loop_enabled = shoot
		await process_frame
		if not shoot and scene != "mau": _measure()
		if shoot: root.get_texture().get_image().save_jpg("%s/%05d.jpg" % [cfg.OUT, n], 0.93)
		if cfg.has("XUONG"): _bones()
		n += 1
		if calm > 5.5: break
	if scene != "mau": _tell()
	quit()

var bone_file: FileAccess
func _bones() -> void:      # every bone, the scabbard and the blade, picture by picture, for cham.py
	if bone_file == null:
		bone_file = FileAccess.open(cfg.XUONG, FileAccess.WRITE); var nm := []; for i in cai.skel.get_bone_count(): nm.append(cai.skel.get_bone_name(i))
		var j := FileAccess.open(String(cfg.XUONG) + ".json", FileAccess.WRITE); j.store_string(JSON.stringify(nm)); j.close()
	var W: Transform3D = cai.skel.global_transform; var a := PackedFloat32Array(); var L := []
	for i in cai.skel.get_bone_count(): L.append(W * cai.skel.get_bone_global_pose(i))
	L.append(W * (cai.sword2.transform if cai.sword2 else cai.hung_)); L.append(W * cai.sword.transform)
	for m: Transform3D in L: a.append_array(PackedFloat32Array([m.basis.x.x, m.basis.y.x, m.basis.z.x, m.origin.x, m.basis.x.y, m.basis.y.y, m.basis.z.y, m.origin.y, m.basis.x.z, m.basis.y.z, m.basis.z.z, m.origin.z]))
	bone_file.store_buffer(a.to_byte_array())

func _cai() -> void:
	var d := GLTFDocument.new(); var s := GLTFState.new(); d.append_from_file(cfg.GLB, s); var got := d.generate_scene(s); var sk: Skeleton3D = got.find_children("*", "Skeleton3D", true, false)[0]; var mesh: MeshInstance3D = got.find_children("*", "MeshInstance3D", true, false)[0]; var W: String = cfg.WORK; var G: String = String(cfg.GLB).get_base_dir()
	sk.get_parent().remove_child(sk); sk.owner = null; sk.transform = Transform3D.IDENTITY
	for c in sk.get_children(): c.owner = null
	var chat = load("res://tuyen/unreal/dichuyen/chat.gd").new(); chat.G = G
	if FileAccess.file_exists(G + "/bo.json"): chat.light = Color(String(JSON.parse_string(FileAccess.get_file_as_string(G + "/bo.json")).light))
	chat.dress(mesh)
	mesh.extra_cull_margin = 3; var parts := {}
	var kit: String = cfg.get("DO", "kiem"); var mau: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(W + ("/mau.json" if kit == "kiem" else "/mau_%s.json" % kit))); var want: Array = mau.rest.keys(); if kit == "gay": want.append("gay")
	if kit == "cung": want.append("mui_ten")
	for k: String in want:
		var d2 := GLTFDocument.new(); var s2 := GLTFState.new(); d2.append_from_file(ProjectSettings.globalize_path("res://tuyen/unreal/di/%s.glb" % (k.trim_suffix("_l").trim_suffix("_r"))), s2); var o := d2.generate_scene(s2)
		for m: MeshInstance3D in o.find_children("*", "MeshInstance3D", true, false):
			for i in m.mesh.get_surface_count():
				var mt := StandardMaterial3D.new(); var was_: Material = m.mesh.surface_get_material(i); var nm := was_.resource_name if was_ else ""; mt.vertex_color_use_as_albedo = true; mt.vertex_color_is_srgb = true; var iron := k == "kiem" or (nm == "steel" and not k.begins_with("bao")); mt.metallic = 0.7 if iron else 0.0; mt.roughness = 0.35 if iron else 0.8; if nm == "string": mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR; mt.alpha_scissor_threshold = 0.5; mt.vertex_color_use_as_albedo = false; mt.albedo_color.a = 0.0
				m.set_surface_override_material(i, mt)
		parts[k] = o
	cai = load("res://tuyen/unreal/dichuyen/di_cai.gd").new(); root.add_child(cai); cai.setup(sk, mau, parts); cai.strikes.connect(_he_hits); if kit == "cung": cai.arrow = parts.mui_ten
	var vj: String = String(cfg.GLB).get_base_dir() + "/vay.json"
	if FileAccess.file_exists(vj): var vd: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(vj)); cai.skirt = cai.Skirt.new(); cai.skirt.about(sk, cai.B, vd); if vd.has("cape_on"): cai.cape.lies_on(vd.cape_on, cai.B)
	if cai.skel.find_bone("khien") >= 0: cai.shield_up(JSON.parse_string(FileAccess.get_file_as_string(vj)).shield)
	# the hair: thin ribbons that go with the head
	var raw := FileAccess.get_file_as_bytes((G if FileAccess.file_exists(G + "/toc.raw") else W) + "/toc.raw").to_float32_array(); var K := 9; var N := raw.size() / 3 / K; var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var r := RandomNumberGenerator.new(); r.seed = 3; var id := 0
	for i in N:
		var sh := r.randf_range(0.7, 1.25)
		for k in K:
			var at := (i * K + k) * 3; var q := Vector3(raw[at], raw[at + 1], raw[at + 2]); var b := (i * K + mini(k + 1, K - 1)) * 3; var a := (i * K + maxi(k - 1, 0)) * 3; var tn := (Vector3(raw[b], raw[b + 1], raw[b + 2]) - Vector3(raw[a], raw[a + 1], raw[a + 2])).normalized(); var out := (q - Vector3(0, 1.70, 0)).normalized(); var sd := tn.cross(out).normalized() * lerpf(0.0011, 0.0004, float(k) / (K - 1))
			for e in [-1.0, 1.0]: st.set_normal((out - tn * out.dot(tn)).normalized()); st.set_color(Color(0.20, 0.105, 0.055) * sh); st.add_vertex(q + sd * e)
			if k: for x in [-2, -1, 0, 0, -1, 1]: st.add_index(id + x)
			id += 2
	var h := MeshInstance3D.new(); h.mesh = st.commit(); var hm := StandardMaterial3D.new(); hm.vertex_color_use_as_albedo = true; hm.vertex_color_is_srgb = true; hm.cull_mode = BaseMaterial3D.CULL_DISABLED; hm.roughness = 0.75; hm.metallic_specular = 0.25; h.material_override = hm; var ba := BoneAttachment3D.new(); sk.add_child(ba); ba.bone_name = "head"; ba.add_child(h); h.transform = sk.get_bone_global_rest(sk.find_bone("head")).affine_inverse()

func _ground() -> void:
	root.size = Vector2i(int(cfg.get("RONG", "1280")), int(cfg.get("RONG", "1280")) * 9 / 16); var e := WorldEnvironment.new(); var v := Environment.new(); e.environment = v; var sky := Sky.new(); var pm := ProceduralSkyMaterial.new(); pm.sky_top_color = Color(0.30, 0.45, 0.68); pm.sky_horizon_color = Color(0.72, 0.76, 0.78); pm.ground_horizon_color = Color(0.6, 0.62, 0.6); pm.ground_bottom_color = Color(0.3, 0.32, 0.28); sky.sky_material = pm; v.background_mode = Environment.BG_SKY; v.sky = sky; v.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; v.ambient_light_energy = 0.55; v.tonemap_mode = Environment.TONE_MAPPER_FILMIC; v.fog_enabled = true; v.fog_density = 0.0025; v.fog_light_color = Color(0.7, 0.75, 0.78); root.add_child(e)
	var l := DirectionalLight3D.new(); l.rotation = Vector3(-0.85, 0.7, 0); l.light_energy = 1.5; l.light_color = Color(1, 0.94, 0.85); l.shadow_enabled = true; l.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL; l.directional_shadow_max_distance = 16; root.add_child(l); cam = Camera3D.new(); cam.fov = 55; root.add_child(cam); cam.make_current()
	var g := MeshInstance3D.new(); var pl := PlaneMesh.new(); pl.size = Vector2(140, 140); g.mesh = pl; var im := Image.create(512, 512, true, Image.FORMAT_RGB8); var no := FastNoiseLite.new(); no.frequency = 0.02; var n2 := FastNoiseLite.new(); n2.frequency = 0.15; n2.seed = 4
	for y in 512:
		for x in 512:
			var a := no.get_noise_2d(x, y) * 0.5 + n2.get_noise_2d(x, y) * 0.35; var c := Color(0.27, 0.31, 0.15).lerp(Color(0.38, 0.32, 0.21), clampf(a + 0.45, 0, 1))
			if x % 128 < 1 or y % 128 < 1: c = c.darkened(0.25)      # lines a metre apart: one sees whether the feet stay
			im.set_pixel(x, y, c)
	im.generate_mipmaps(); var gm := StandardMaterial3D.new(); gm.albedo_texture = ImageTexture.create_from_image(im); gm.uv1_scale = Vector3(35, 35, 1); gm.roughness = 1; gm.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC; g.material_override = gm; root.add_child(g)
	var r := RandomNumberGenerator.new(); r.seed = 11; var stone := StandardMaterial3D.new(); stone.albedo_color = Color(0.42, 0.41, 0.38); stone.roughness = 0.95
	if scene not in ["mau", "the"]: for i in 40: var m := MeshInstance3D.new(); var sm := SphereMesh.new(); sm.radial_segments = 9; sm.rings = 5; m.mesh = sm; m.material_override = stone; var an := r.randf() * TAU; var d := r.randf_range(21, 45); m.position = Vector3(sin(an) * d, 0.1, cos(an) * d + (4 if scene == "di" else 0)); m.scale = Vector3(r.randf_range(0.8, 3), r.randf_range(0.7, 2.6), r.randf_range(0.8, 3)); m.rotation.y = r.randf() * TAU; root.add_child(m)
	if scene == "di": for z in POSTS: var m := MeshInstance3D.new(); var c := CylinderMesh.new(); c.top_radius = 0.16; c.bottom_radius = 0.2; c.height = 1.5; m.mesh = c; m.position = z + Vector3(0, 0.75, 0); var wm := StandardMaterial3D.new(); wm.albedo_color = Color(0.35, 0.24, 0.15); m.material_override = wm; root.add_child(m)
	var cl := CanvasLayer.new(); root.add_child(cl); title = Label.new(); note = Label.new()
	for q in [[title, 46, 20], [note, 34, 78]]: q[0].position = Vector2(30, q[2]); q[0].add_theme_font_size_override("font_size", q[1]); q[0].add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.8)); q[0].add_theme_constant_override("outline_size", 6); cl.add_child(q[0])

func _foe(id: String, at: Vector3) -> void: var f := Con.new(); f.set_up(root, id, at); f.yaw = PI; foes.append(f)

# ---- the player ---------------------------------------------------------------------------------------------------------------
const POSTS := [Vector3(-2, 0, 17), Vector3(1.5, 0, 14), Vector3(-2, 0, 11), Vector3(1.5, 0, 8)]
const ROUTE := [[1.0, null, "", "Đứng yên"], [0, Vector3(0, 0, 5), "walk", "Đi bộ"], [0, Vector3(2, 0, 11), "", "Chạy vừa"], [0, Vector3(9, 0, 17), "sprint", "Chạy nhanh"], [0, Vector3(1, 0, 21), "sprint", "Chạy nhanh, vòng rộng"], [0, Vector3(-4, 0, 20), "", "Chạy vừa"], [0, Vector3(-0.8, 0, 15.6), "", "Lượn qua cọc"], [0, Vector3(0.2, 0, 12.5), "", "Lượn qua cọc"], [0, Vector3(-0.3, 0, 9.5), "", "Lượn qua cọc"], [0, Vector3(0.5, 0, 5.5), "", "Lượn qua cọc"], [0, Vector3(4, 0, 4), "sprint", "Tăng tốc"], [0.7, null, "", "Dừng lại"], [0, Vector3(-3, 0, 4), "", "Quay ngoắt lại rồi chạy"], [0, Vector3(-4, 0, 1), "walk", "Chậm lại, đi bộ"], [1.2, null, "", "Dừng lại"], [0, Vector3(1, 0, 1), "roll", "Lăn lấy đà"], [0, Vector3(3, 0, 6), "walk", "Đi bộ"], [1.5, null, "", "Đứng yên"]]
var leg := 0; var leg_t := 0.0; var ring := 1.0; var ring_t := 0.0; var mood := ""; var calm := 0.0; var off_ := Vector3.FORWARD; var plan := 0.0; var foes_seen := false
func _play(dt: float) -> void:
	var k: Dictionary = cai.ask; for q in k: k[q] = false
	k.go = Vector3.ZERO; title.text = {"di": "Đi lại", "soi": "Đánh quái: ba con sói", "trum": "Đánh trùm", "the": "Thế đỡ: " + {"kiem": "kiếm", "dao": "song đao", "riu": "rìu", "thuong": "thương", "cung": "cung", "gay": "quyền trượng"}[cfg.get("DO", "kiem")]}[scene]
	if scene == "the": _poses(); return
	if scene == "di": _walk(dt); return
	var alive := foes.filter(func(f): return f.hp > 0); if alive.is_empty():
		calm += dt; cai.foe = null; k.stow = calm > 1.2 and calm < 1.3; mood = "Hết địch" if calm < 1.2 else "Tra kiếm vào bao" if calm < 2.3 else "Đi tiếp"; k.walk = true; if calm < 2.3: off_ = cai.ahead(cai.yaw + 2.4)
		else: k.go = off_
		return
	alive.sort_custom(func(a, b): return a.p.distance_to(cai.at) + (0 if a.mood == "blow" else 1.5) < b.p.distance_to(cai.at) + (0 if b.mood == "blow" else 1.5)); var f: Con = alive[0]; var big := f.id.begins_with("phu"); var v: Vector3 = f.p - cai.at; v.y = 0; var d := v.length(); var u := v.normalized(); var s := Vector3(u.z, 0, -u.x)
	if d > 8.5 and clock < 2.5: k.go = u; k.walk = clock < 1.2; mood = "Tiến lại gần"; return
	cai.foe = f.a; if not cai.in_hand: k.draw = true
	if cfg.has("CHAN") and ((f.mood == "blow" and f.eta() < 0.55 and (f.eta() > 0.16 or cai.block_k > 0.3) and d < f.reach + 1.0 and cai.in_hand and cai.state == "free") or cai.state == "parry"): k.block = true; mood = "Đỡ đòn"; return
	ring_t -= dt; if ring_t <= 0: ring_t = dice.randf_range(1.6, 3.0); ring = -ring
	if f.eta() < 9 and d < f.reach + 1.3:      # a blow is coming
		if f.eta() < (0.23 if big else 0.20) and f.eta() > 0 and not cfg.has("KHONG"):
			if cai.state in ["free", "blow"]:
				if big: plan = 1.0 if f.turn % 3 != 2 else 0.0
				if big and plan > 0: k.roll = true; k.go = (s * ring + u * 0.35).normalized(); mood = "Lăn sang sườn trùm"
				elif big: k.roll = true; k.go = (-u + s * ring * 0.4).normalized(); mood = "Lăn lùi ra xa"
				else: k.side = true; k.go = (s * ring - u * 0.25).normalized(); mood = "Lách sang bên"
		elif cai.state == "free": k.go = (s * ring * 0.8 - u * (0.6 if d < 3.6 else 0.0)).limit_length(1) * 0.9; mood = "Chờ đòn, đi vòng"
		return
	if f.mood == "rest" and f.t < (1.15 if big else 0.9) and d < (9.0 if cai.K.has("far") else 4.6) + f.size:      # it has struck: now
		if d - f.size > (7.0 if cai.K.has("far") else 2.3): k.go = u; k.sprint = d - f.size > 3.4; mood = "Áp sát"
		else: k.go = u * 0.3; k.hit = cai.state == "free" or (cai.state == "blow" and cai.combo < (3 if not big else 2) and cai.t > cai.act.strike); mood = "Đánh trả lúc trùm hở" if big else "Đánh trả"
		return
	var want := (5.0 if big else 3.1) + (1.8 if cai.K.has("far") else 0.0); var pull := clampf((d - want) * 0.9, -1, 1); k.go = (s * ring * 0.85 + u * pull).limit_length(1); mood = "Giữ khoảng cách, đi vòng" if absf(pull) < 0.6 else ("Lùi, mặt vẫn hướng địch" if pull < 0 else "Tiến vào")
const PLAN := [[0.0, 0.7, "Đứng yên"], [0.7, 1.7, "Rút vũ khí"], [1.7, 2.7, "Thủ thế"], [2.7, 5.2, "Ba đòn đánh"], [5.2, 6.3, "Giơ đỡ"], [6.3, 7.2, "Bị đánh: đỡ được"], [7.2, 8.1, "Đòn nặng: bị đẩy lùi"], [8.1, 9.1, "Vừa đỡ vừa tiến"], [9.1, 10.1, "Vừa đỡ vừa đi ngang"], [10.1, 11.0, "Vừa đỡ vừa lùi"], [11.0, 11.7, "Hạ vũ khí"], [11.7, 12.8, "Cất vũ khí"], [12.8, 14.2, "Đi bộ"], [14.2, 15.6, "Chạy"], [15.6, 16.5, "Lộn"], [16.5, 99.0, ""]]
func _poses() -> void:      # one thing after the other, the same for every weapon
	var k: Dictionary = cai.ask; var i := 0; while clock >= PLAN[i][1]: i += 1
	var first: bool = clock - PLAN[i][0] < 1.5 / FPS; mood = PLAN[i][2]; cai.foe = post if i >= 2 and i <= 10 else null
	if i == 1: k.draw = first
	if i == 3: k.hit = clock < 4.3
	if i >= 4 and i <= 9: k.block = true
	if i in [5, 6] and first: cai.parry(cai.at + cai.ahead(cai.yaw) * 1.5, i == 6)
	if i == 7: k.go = Vector3(0, 0, 1)
	if i == 8: k.go = Vector3(1, 0, 0)
	if i == 9: k.go = Vector3(0, 0, -1)
	if i == 11: k.stow = first
	if i >= 12: k.go = Vector3(0, 0, 1); k.walk = i == 12; k.roll = i == 14 and first
func _walk(dt: float) -> void:
	leg_t += dt; if leg >= ROUTE.size(): mood = ""; return
	var q: Array = ROUTE[leg]; mood = q[3]; var k: Dictionary = cai.ask
	if q[1] == null:
		if leg_t > q[0]: leg += 1; leg_t = 0.0
	else:
		var v: Vector3 = q[1] - cai.at; v.y = 0; k.go = v.normalized(); k.walk = q[2] == "walk"; k.sprint = q[2] == "sprint"; k.roll = q[2] == "roll" and leg_t > 0.5 and leg_t < 0.52
		if v.length() < (0.35 if q[2] == "walk" else 0.8): leg += 1; leg_t = 0.0

func _he_hits(b: String) -> void:
	for f in foes:
		var v: Vector3 = f.p - cai.at
		if f.hp <= 0 or v.length() > cai.K.reach + 0.25 + f.size or absf(wrapf(atan2(v.x, v.z) - cai.yaw, -PI, PI)) > 0.9: continue
		given += 1; f.hp -= 1
		if f.hp <= 0: f.a.die(false); f.mood = "dead"
		elif f.mood != "blow" and not f.id.begins_with("phu"): f.a.hurt()

# ---- the foes -----------------------------------------------------------------------------------------------------------------
func _think(f: Con, dt: float) -> void:
	if f.hp <= 0: f.a.pace = 0; return
	f.t += dt; f.wait -= dt; var v: Vector3 = cai.at - f.p; v.y = 0; var d := v.length(); var big := f.id.begins_with("phu"); var y := atan2(v.x, v.z); var sp := 0.0; var go := Vector3.ZERO; var busy := foes.any(func(q): return q != f and q.mood == "blow")
	match f.mood:
		"come":
			f.yaw = cai.turn_(f.yaw, y, (2.2 if big else 4.5) * dt); var near := f.reach * (0.88 if big else 1.25)
			if d < near + 0.3 and f.wait <= 0 and not busy and absf(wrapf(y - f.yaw, -PI, PI)) < 0.35:      # one at a time
				f.mood = "blow"; f.t = 0; f.done = false; f.blow = ["attack1", "attack2", "attack3"][f.turn % (3 if big else 2)]; f.turn += 1; f.a.play(f.blow); f.strike = f.a.mark_of(f.blow); f.long = f.a.length_of(f.blow); f.dir = v.normalized()
			elif busy or (f.wait > 0 and d < 5): f.spin = f.spin if dice.randf() > 0.004 else -f.spin; var ring_ := 4.2 if not big else 4.6; go = (Vector3(v.z, 0, -v.x).normalized() * f.spin * (0.7 if d > 2.5 else 0.2) - v.normalized() * clampf(ring_ - d, -1, 1)); sp = 1.3
			else: go = v.normalized(); sp = 1.75 if big else (4.5 if d > 5 else 2.2)
		"blow":
			if f.strike - f.t > 0.30: f.yaw = cai.turn_(f.yaw, y, (2.6 if big else 6.0) * dt); f.dir = Vector3(sin(f.yaw), 0, cos(f.yaw))      # it stops turning before it strikes: that is when to go aside
			var x: float = (f.t - f.strike + 0.22) / 0.26; if x > 0 and x < 1: f.p += f.dir * ((0.9 if big else 1.0) / 0.26 * dt) * clampf((d - f.size - 0.5) * 2, 0, 1)
			if not f.done and f.t >= f.strike:
				f.done = true; var w: Vector3 = cai.at - f.p; w.y = 0; var in_ := w.length() < f.reach and absf(wrapf(atan2(w.x, w.z) - f.yaw, -PI, PI)) < (0.75 if big else 0.5)
				if in_ and cai.safe: dodged += 1
				elif in_ and cai.guards(f.p): blocked += 1; cai.parry(f.p, big)
				elif in_: hits += 1; cai.hurt(f.p)
				else: early += 1
			if f.t >= f.long: f.mood = "rest"; f.t = 0
		"rest": if f.t > (1.1 if big else 0.8): f.mood = "come"; f.t = 0; f.wait = dice.randf_range(0.5, 1.3) if big else dice.randf_range(0.8, 2.0)
	if sp > 0: go.y = 0; f.p += go.normalized() * sp * dt; f.pace = lerpf(f.pace, sp, 0.1)
	else: f.pace = lerpf(f.pace, 0, 0.15)
	f.a.pace = f.pace

const SHOW := [["Breathing Idle", 1, 2.0, 0], ["Walking", 1, 3.2, 0], ["Running", 1, 2.6, 0], ["Fast Run", 1, 2.3, 0], ["Walking Backwards", 1, 2.4, 0], ["Left Strafe Walking", 1, 2.1, 0], ["Left Strafe", 1, 1.4, 0], ["Sprinting Forward Roll", 0, 0, 0], ["Stand To Roll", 0, 0, 0], ["Dodging", 0, 0, 0], ["Sword And Shield Idle", 1, 1.6, 1], ["Sword And Shield Slash", 0, 0, 1], ["Sword And Shield Block", 0, 0, 1], ["Great Sword Slash", 0, 0, 1], ["Great Sword Slide Attack", 0, 0, 1], ["Head Hit", 0, 0, 0], ["Knocked Down", 0, 0, 0], ["Dying", 0, 0, 0]]
var turn_ := 0; var turn_t := 0.0
func _show(dt: float) -> void:      # CANH=mau: Mixamo's motions one after the other, as they are (MAU=n: only from the n-th)
	if turn_t == 0.0 and n == 0: turn_ = int(cfg.get("MAU", "0")); cai.learn(JSON.parse_string(FileAccess.get_file_as_string(cfg.WORK + "/mixamo.json")))
	if turn_ >= SHOW.size(): calm = 9.0; return
	var q: Array = SHOW[turn_]; var k: Dictionary = cai.mx[q[0]]; var long: float = q[2] if q[1] else (k.n - 1) / 30.0; title.text = "Mixamo: " + q[0]; note.text = ""
	if q[1]: cai.at += Basis(Vector3.UP, cai.yaw) * k.speed * dt
	cai.act_out(q[0], turn_t * 30, dt, q[1] == 1, q[3] == 1); turn_t += dt
	if turn_t >= long:
		turn_ += 1; turn_t = 0.0
		if not q[1]: var g: Vector3 = k.hip[k.n - 1] - k.hip[0]; g.y = 0; cai.at += Basis(Vector3.UP, cai.yaw) * g
func _step(dt: float) -> void:
	if scene == "mau": clock += dt; _show(dt); _camera(dt); return
	clock += dt; _play(dt); cai.step(dt); for f in foes: _think(f, dt)
	for f in foes:      # bodies do not go into each other
		if f.hp > 0: var v: Vector3 = cai.at - f.p; v.y = 0; var least: float = f.size + 0.34 + (0.0 if f.size > 1 else 0.75 * absf(v.normalized().dot(Vector3(sin(f.yaw), 0, cos(f.yaw))))); if v.length() < least: var o := v.normalized() * (least - v.length()); cai.at += o * 0.4; f.p -= o * 0.6
		for g in foes: if g != f and g.hp > 0 and f.hp > 0: var v: Vector3 = f.p - g.p; if v.length() < 1.1: f.p += v.normalized() * (1.1 - v.length()) * 0.5
		f.a.position = f.p; f.a.rotation.y = f.yaw
	_camera(dt); note.text = mood; if scene in ["soi", "trum"]: note.text += "\nTrúng đòn: %d    Né được: %d    Đỡ được: %d    Đánh trúng: %d" % [hits, dodged + early, blocked, given]
func _camera(dt: float) -> void:
	var c: Vector3 = cai.at; var want: Vector3; var look: Vector3
	if cai.foe != null and is_instance_valid(cai.foe): var v: Vector3 = cai.foe.global_position - c; v.y = 0; var u := v.normalized(); var s := Vector3(u.z, 0, -u.x); var big := scene == "trum"; want = c - u * (4.6 if big else 4.0) - s * (1.5 if big else 1.0) + Vector3(0, 2.3 if big else 2.1, 0); look = c.lerp(cai.foe.global_position, 0.4) + Vector3(0, 1.25 if big else 0.9, 0)
	else: var u: Vector3 = (c - cam_at); u.y = 0; u = u.normalized().slerp(cai.ahead(cai.yaw), 0.35 * dt * 3).normalized(); want = c - u * 4.3 + Vector3(0, 1.9, 0); look = c + Vector3(0, 1.0, 0)
	if n == 0 and not lost: lost = true; cam_at = c + Vector3(-1.5, 1.9, -4); cam_to = look
	if scene in ["mau", "the"]: c = cai.skel.global_transform * cai.skel.get_bone_global_pose(cai.B.pelvis).origin; c.y = 0; look = c + Vector3(0, 0.95, 0); want = c + Vector3(-2.9, 1.35, 1.9)
	if scene == "di" and not cfg.has("SAU"): want = c + Vector3(-3.6, 1.7, -2.6 if c.z < 12 else -3.2)
	want += cai.vel * 0.27      # so a fast run does not leave the camera behind
	cam_at = cam_at.lerp(want, 1 - exp(-3.2 * dt)); cam_to = cam_to.lerp(look, 1 - exp(-7 * dt)); cam.look_at_from_position(cam_at, cam_to)
	if cfg.has("GAN"): var q := Array(String(cfg.GAN).split(",")).map(func(v): return float(v)); cam.look_at_from_position(c + Vector3(q[0], q[1], q[2]), c + Vector3(0, float(cfg.get("CAO", "0.85")), 0))

# ---- the measures -------------------------------------------------------------------------------------------------------------
func _measure() -> void:
	var sk: Skeleton3D = cai.skel; var W: Transform3D = sk.global_transform; kinds[cai.state] = kinds.get(cai.state, 0) + 1
	for i in 2:
		var f: Dictionary = cai.feet[i]; var s: String = "lr"[i]; var fg: Transform3D = W * sk.get_bone_global_pose(cai.B[s + "Foot"]); var toe: Vector3 = fg.origin - (fg.basis * cai.ball[s].basis.inverse()) * cai.ball[s].back; var ank: Vector3 = W * sk.get_bone_global_pose(cai.B[s + "Foot"]).origin
		if cai.state != "roll":
			if not f.air and was[i] != Vector3.INF: var m := Vector2(toe.x - was[i].x, toe.z - was[i].z).length() * 1000; if m > 6: log_.slide_n += 1; if m > 20: bad.append("%.2fs %s foot %s slides %.0f mm  t %.2f age %.2f far %.2f other %s going %s" % [clock, cai.state, s, m, cai.t, f.age, f.p.distance_to(cai.at), cai.feet[1 - i].air, cai.going])
			if not f.air and was[i] != Vector3.INF: log_.slide = maxf(log_.slide, Vector2(toe.x - was[i].x, toe.z - was[i].z).length() * 1000)
			was[i] = toe if not f.air else Vector3.INF; var gap: float = ank.distance_to(cai._ankle(i).origin); if f.air: gap *= 0.3
			log_.reach = maxf(log_.reach, gap); if gap > 0.05: bad.append("%.2fs %s foot %s short %.0f mm  t %.2f %s far %.2f" % [clock, cai.state, s, gap * 1000, cai.t, "air" if f.air else "down", f.p.distance_to(cai.at)])
		else: was[i] = Vector3.INF
		log_.under = minf(log_.under, minf(toe.y, ank.y - 0.05))
	if cai.state != "roll" and n > 30:      # the cloak: how high does its hem fly, against the shoulders
		var hem := 0.0; for c in 16: hem += sk.get_bone_global_pose(cai.B["cape_14_%02d" % c]).origin.y / 16.0
		var up: float = hem - sk.get_bone_global_pose(cai.B.chest).origin.y; log_.hem = maxf(log_.get("hem", -9.0), up); log_["hem_n"] = log_.get("hem_n", 0) + int(up > -0.15)
	if cai.skirt and n % 6 == 0 and n > 30 and cai.state != "roll": cai.skirt.measure()
	if cai.state != "roll":      # the joints: how far each goes from standing, in degrees
		for i in 2:
			var s: String = "lr"[i]; var g := func(b): return sk.get_bone_global_pose(cai.B[s + b]).basis * sk.get_bone_global_rest(cai.B[s + b]).basis.inverse()
			var pv: Basis = sk.get_bone_global_pose(cai.B.pelvis).basis * sk.get_bone_global_rest(cai.B.pelvis).basis.inverse(); var hip_: Basis = pv.inverse() * g.call("Thigh"); var an: Basis = g.call("Shin").inverse() * g.call("Foot"); var to_: Basis = g.call("Foot").inverse() * g.call("Toe")
			var d_: Vector3 = hip_ * Vector3.DOWN; var fr: Vector3 = an * Vector3.BACK; var ae := an.orthonormalized().get_euler(EULER_ORDER_YXZ); var tw_ := between_(hip_ * Vector3.DOWN) * hip_; var V := {"hip_fwd": atan2(d_.z, -d_.y), "hip_out": asin(clampf(d_.x * (1 if i == 0 else -1), -1, 1)), "hip_twist": atan2(tw_.z.x, tw_.z.z) * (1 if i == 0 else -1), "ankle_down" if cai.feet[i].air else "ankle_stand": ae.x, "ankle_turn": ae.y, "ankle_roll": ae.z, "toe": asin(clampf((to_ * Vector3.BACK).y, -1, 1))}
			for k in V: var j: Array = joints.get_or_add(k, [9e9, -9e9, "", ""]); var x := rad_to_deg(V[k]); if x < j[0]: j[0] = roundf(x); j[2] = "%.2f %s" % [clock, cai.state]
			for k in V: var j: Array = joints[k]; var x := rad_to_deg(V[k]); if x > j[1]: j[1] = roundf(x); j[3] = "%.2f %s" % [clock, cai.state]
	if cai.in_hand: var tp: Vector3 = cai.tip(); if tp.y < log_.blade: log_.blade = tp.y; log_["blade_at"] = "%.2f %s" % [clock, cai.state]
	for f in foes: if f.hp > 0: log_.near = minf(log_.near, Vector2(f.p.x - cai.at.x, f.p.z - cai.at.z).length() - f.size)
	var hh: float = sk.get_bone_global_pose(cai.B.pelvis).origin.y; if cai.state != "roll" and hh < log_.get("hip_low", 9.0): log_.hip_low = hh; log_.hip_low_at = "%.2f %s" % [clock, cai.state]
	var hip: Vector3 = W * sk.get_bone_global_pose(cai.B.pelvis).origin; if hipwas != Vector3.INF: var v := (hip - hipwas) * FPS; if n > 3 and (v - hv).length() > log_.jerk: log_.jerk = (v - hv).length(); log_["jerk_at"] = "%.2f %s" % [clock, cai.state]
	if hipwas != Vector3.INF: hv = (hip - hipwas) * FPS
	hipwas = hip; log_.vmax = maxf(log_.vmax, cai.vel.length())
	if cfg.has("SO") and n % int(cfg.SO) == 0: print("%.2f %-5s %-28s sp %.2f yaw %.2f feet L %s R %s hip %.2f foes %s" % [clock, cai.state, mood, cai.vel.length(), cai.yaw, "air" if cai.feet[0].air else "---", "air" if cai.feet[1].air else "---", hip.y, foes.map(func(f): return "%s %.1fm %s" % [f.mood, f.p.distance_to(cai.at), f.hp])])
var joints := {}
func between_(a: Vector3) -> Basis: return cai.between(a, Vector3.DOWN)
func _tell() -> void:
	for k in joints: print("KQ joint %-10s %4d (%s) .. %4d (%s)" % [k, joints[k][0], joints[k][2], joints[k][1], joints[k][3]])
	if cai.skirt: print("KQ skirt ", cai.skirt.test, " cloak in skirt ", cai.cape.test)
	var gaps := []; var same := 0; var st: Array = cai.steps
	for i in range(1, st.size()): gaps.append(st[i][0] - st[i - 1][0]); same += int(st[i][1] == st[i - 1][1])
	print("KQ ", scene, " ", log_); print("KQ steps %d, same foot twice %d; time between steps ms %s" % [st.size(), same, gaps.map(func(g): return int(g * 1000))]); print("KQ blocked %d" % blocked); print("KQ hit by foes %d, passed through safely %d, foe missed %d, he hit %d; states %s" % [hits, dodged, early, given, kinds]); for b in bad: print("KQ ! ", b)
