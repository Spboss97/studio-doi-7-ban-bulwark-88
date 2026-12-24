class_name BowString
extends Node3D
## The string of a bow and the arrow on it: straight at rest, drawn to the right hand between the marks "nock" and "strike" of a shot.
## Two thin bars that are turned and stretched; no mesh is built anew while it moves.
static var bar: BoxMesh
var bow: Thing; var who: Actor; var arrow: Thing; var item := -1; var quiver := 0.0; var pulled := false; var parts: Array[MeshInstance3D] = []; var ends := [Vector3.ZERO, Vector3.ZERO]

func of(a: Actor, t: Thing) -> BowString:
	who = a; bow = t; item = a.skel.find_bone("itemR"); var e: Array = t.body.meta.get("ends", [-0.08, 0.6]); ends = [Vector3(0, e[1], e[0]), Vector3(0, -float(e[1]), e[0])]
	if bar == null: bar = BoxMesh.new(); bar.size = Vector3(0.0042, 1, 0.0042)
	var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color(0.92, 0.90, 0.80).lerp(t.light, 0.6 if t.body.meta.has("element") else 0.0)
	for i in 2: var p := MeshInstance3D.new(); p.mesh = bar; p.material_override = m; p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(p); parts.append(p)
	arrow = Thing.make("vp-mui_ten"); arrow.visible = false; add_child(arrow); _lay((ends[0] + ends[1]) / 2); return self

static func along(a: Vector3, b: Vector3) -> Transform3D:      # a bar one metre high laid from a to b
	var y := b - a; var n := y.normalized(); var x := n.cross(Vector3.BACK if absf(n.z) < 0.9 else Vector3.UP).normalized(); return Transform3D(Basis(x, y, x.cross(n)), (a + b) / 2)

func _lay(mid: Vector3) -> void:
	for i in 2: parts[i].transform = along(ends[i], mid)

func _process(dt: float) -> void:
	var mid: Vector3 = (ends[0] + ends[1]) / 2; pulled = false
	if who.acting in ["shoot", "shoot2", "volley"] and who.act_t >= who.mark_of(who.acting, "nock") and who.act_t < who.mark_of(who.acting): pulled = true; mid = global_transform.affine_inverse() * (who.skel.global_transform * who.skel.get_bone_global_pose(item).origin); quiver = 0.30
	if pulled and mid.z > ends[0].z - 0.02: pulled = false; mid = (ends[0] + ends[1]) / 2      # the hand is not behind the string yet
	arrow.visible = pulled
	if pulled: var n := (Vector3(0, 0.03, 0) - mid).normalized(); var x := n.cross(Vector3.UP).normalized(); arrow.transform = Transform3D(Basis(x, n, x.cross(n)), mid)
	elif quiver > 0: quiver -= dt; mid.z += sin(quiver * 190.0) * 0.05 * quiver
	elif parts[0].has_meta("still"): return
	if not pulled and quiver <= 0: parts[0].set_meta("still", true)
	elif parts[0].has_meta("still"): parts[0].remove_meta("still")
	_lay(mid)
