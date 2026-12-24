extends SceneTree
## Pictures of the bosses for checking, with everything that swings swinging. Needs a screen (xvfb-run). Bodies come from nhan-vat, so pack first.
## As in the game, whoever stands near the camera wears his fine mesh and whoever stands far his light one.
## godot --path . --resolution 960x720 -s nan/chup_trum.gd -- OUTFOLDER JOB [JOB ...]
## JOB: ID,VIEW,MOVE,SECONDS   VIEW: truoc (front), nghieng (side), sau (back), cheo (from the front corner), game (the camera of the game, Cai beside), ganN (near, N degrees round), dauN (the head, N degrees round), gocN (the game's camera, N degrees round)
##      SECONDS: one or several with + between them; several make one sheet, OUTFOLDER/ID-VIEW-MOVE.png
const EYES := {"truoc": 0.0, "nghieng": 90.0, "sau": 180.0, "cheo": 38.0}
var cam := Camera3D.new(); var cai: Actor; var act: Actor

func _init() -> void: _all.call_deferred()

func _all() -> void:
	var a := OS.get_cmdline_user_args(); _light(); root.add_child(cam); cam.make_current(); Actor.frugal = false
	for i in range(1, a.size()): await _one(a[0], a[i].split(","))
	quit()

func _one(folder: String, q: PackedStringArray) -> void:
	var view := q[1]; var move := q[2]; var game := view == "game" or view.begins_with("goc"); var shots: Array[Image] = []; act = Actor.make(q[0]); root.add_child(act); act.tempo = 1.0; act.rng.seed = 5; act.next_blink = 99; act.next_gaze = 99; var tall := float(act.body.meta.get("tall", 2.6))
	if game: cai = Actor.make("cai"); root.add_child(cai); cai.position = Vector3(2.3, 0, 1.6); cai.rotation.y = -PI * 0.75
	if game:
		var g := deg_to_rad(28.0 if view == "game" else float(view.substr(3))); var e := deg_to_rad(43.0); cam.fov = 32; var at := Vector3(0.5, 0.9, 0.5); cam.look_at_from_position(at + Vector3(sin(g) * cos(e), sin(e), cos(g) * cos(e)) * 15.5, at)
	else:
		var g := deg_to_rad(EYES.get(view, float(view.substr(3)) if view.begins_with("gan") else 0.0)); var far := (1.45 if view.begins_with("gan") else 2.75) * tall; cam.fov = 26; cam.look_at_from_position(Vector3(sin(g) * far, tall * (0.62 if view.begins_with("gan") else 0.75), cos(g) * far), Vector3(0, tall * (0.62 if view.begins_with("gan") else 0.50), 0))
	RenderingServer.render_loop_enabled = false; await _pass(0.5)
	if move in ["walk", "run"]: act.pace = act.speed_of(move)
	elif move == "die": act.die(false)
	elif move != "idle": act.play(move)
	var now := 0.0
	for s in q[3].split("+"):
		await _pass(float(s) - now); now = float(s)
		if view.begins_with("dau"):
			act.skel.force_update_all_bone_transforms(); var o: Vector3 = act.skel.global_transform * act.skel.get_bone_global_pose(act.skel.find_bone("head")).origin + Vector3(0, 0.055, 0) * tall; var g := deg_to_rad(float(view.substr(3))); var d := 0.62 * tall; cam.fov = 26.0; cam.look_at_from_position(o + Vector3(sin(g) * d, d * 0.12, cos(g) * d), o)
		act.look_in = -1.0; act._judge(0.0); RenderingServer.render_loop_enabled = true; for k in 2: await process_frame
		await RenderingServer.frame_post_draw; shots.append(root.get_texture().get_image()); RenderingServer.render_loop_enabled = false
	RenderingServer.render_loop_enabled = true; act.queue_free(); if cai: cai.queue_free(); cai = null
	var w := shots[0].get_width(); var h := shots[0].get_height(); var cols := mini(shots.size(), 3); var out := shots[0]
	if shots.size() > 1:
		out = Image.create(w * cols, h * ceili(shots.size() / float(cols)), false, shots[0].get_format()); for i in shots.size(): out.blit_rect(shots[i], Rect2i(0, 0, w, h), Vector2i(i % cols * w, i / cols * h))
	var f := "%s/%s-%s-%s.png" % [folder, q[0], view, move]; out.save_png(f); print("picture ", f); await process_frame

func _pass(secs: float) -> void:      # time goes by in small steps of its own, however slow the drawing is
	for a_ in [act, cai]:
		if a_: a_.steady(); a_.set_process(false)
	for i in maxi(roundi(secs * 60.0), 0):
		for a_ in [act, cai]: if a_: a_.live(1 / 60.0); a_.tree.advance(1 / 60.0); a_.skel.advance(1 / 60.0)
		if i % 30 == 0: await process_frame

func _light() -> void:
	var e := WorldEnvironment.new(); var v := Environment.new(); v.background_mode = Environment.BG_COLOR; v.background_color = Color("2b3138"); v.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; var sky := Sky.new(); var sm := ProceduralSkyMaterial.new(); sm.sky_top_color = Color("5b7590"); sm.sky_horizon_color = Color("c4b8a4"); sm.ground_bottom_color = Color("2a2724"); sm.ground_horizon_color = Color("8b7f70"); sky.sky_material = sm; v.sky = sky; v.ambient_light_energy = 0.75; v.reflected_light_source = Environment.REFLECTION_SOURCE_SKY; v.tonemap_mode = Environment.TONE_MAPPER_AGX; v.tonemap_exposure = 1.25; v.glow_enabled = true; v.glow_intensity = 0.5; v.ssao_enabled = true; v.ssao_radius = 0.35; v.ssao_intensity = 1.6; e.environment = v; root.add_child(e)
	for q in [[Vector3(-38, 38, 0), Color("ffe3bd"), 1.8, true], [Vector3(-20, -145, 0), Color("9cc4ff"), 1.6, false], [Vector3(-10, -60, 0), Color("a8b8d0"), 0.35, false]]: var l := DirectionalLight3D.new(); l.rotation_degrees = q[0]; l.light_color = q[1]; l.light_energy = q[2]; l.shadow_enabled = q[3]; l.directional_shadow_max_distance = 30; l.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL; root.add_child(l)
	for q in [[2.5, -0.04, "4e504c"], [14.0, -0.06, "3a3c3a"]]: var g := MeshInstance3D.new(); var c := CylinderMesh.new(); c.top_radius = q[0]; c.bottom_radius = q[0]; c.height = 0.08; c.radial_segments = 96; g.mesh = c; g.position.y = q[1]; var m := StandardMaterial3D.new(); m.albedo_color = Color(q[2]); m.roughness = 0.9; g.material_override = m; root.add_child(g)
