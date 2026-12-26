extends RefCounted
## The stuffs of Cai's body and things: one place for all viewers. G: the folder with the pictures (goi.py, chat_lieu.py)
var G := ""; var have := {}; var light := Color.WHITE
const PLAIN := ["leather", "linen", "wool", "brass"]
const MORE := {"steel": [0.85, 0.38, 0.6], "mail": [0.75, 0.42, 1.0], "scale": [0.15, 0.42, 1.0], "wood": [0.0, 0.85, 1.0], "bone": [0.0, 0.55, 0.7], "stone": [0.0, 0.18, 0.4], "fur": [0.0, 0.95, 0.5], "feather": [0.1, 0.55, 0.5], "glow": [0.0, 0.5, 0.0]}      # metallic, roughness, how deep the bumps
const SKIN := {"eyewhite": "than_2.png", "iris": "than_3.png", "mouth": "than_4.jpg", "teeth": "than_4.jpg", "gums": "than_5.png", "skin_torso": "than_6.jpg", "skin_limb": "than_0.jpg", "skin_face": "than_7.jpg", "lip": "than_7.jpg"}
func pic(f: String) -> Texture2D:
	if not have.has(f): var im := Image.load_from_file(G + "/" + f); im.generate_mipmaps(); have[f] = ImageTexture.create_from_image(im)
	return have[f]
func of(nm: String) -> StandardMaterial3D:
	var m := StandardMaterial3D.new(); m.resource_name = nm; m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	if nm == "under": nm = "linen"
	if nm in PLAIN or MORE.has(nm):
		var q: Array = MORE.get(nm, [0.8 if nm == "brass" else 0.0, 0.4 if nm == "brass" else 0.85, 1.0]); m.vertex_color_use_as_albedo = true; m.vertex_color_is_srgb = true; m.metallic = q[0]; m.roughness = q[1]; m.cull_mode = BaseMaterial3D.CULL_DISABLED
		if q[2] > 0: m.normal_enabled = true; m.normal_scale = q[2]; m.normal_texture = pic(nm + "_n.png")
		if MORE.has(nm): m.albedo_texture = pic(nm + "_a.png")
		if nm == "glow": m.emission_enabled = true; m.emission = light; m.emission_energy_multiplier = 1.6
	elif nm == "cornea": m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.albedo_color = Color(1, 1, 1, 0.04); m.roughness = 0.05
	elif nm == "lash": m.albedo_texture = pic("than_1.png"); m.albedo_color = Color(0.1, 0.07, 0.05); m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR; m.cull_mode = BaseMaterial3D.CULL_DISABLED
	else: m.albedo_texture = pic(SKIN[nm]); m.roughness = 0.55
	return m
func dress(mesh: MeshInstance3D) -> void:
	for i in mesh.mesh.get_surface_count(): mesh.set_surface_override_material(i, of(mesh.mesh.surface_get_material(i).resource_name))
