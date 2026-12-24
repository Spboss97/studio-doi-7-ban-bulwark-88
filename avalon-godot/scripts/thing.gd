class_name Thing
extends Node3D
## Anything one can hold, wear or pick up: Thing.make("vk-bua_sam", 2). Sculpted by nan/arms.py and nan/gear.py, kept in vat-pham/.
## The forge (0 to 3) makes its light burn brighter.

const DIR := "res://vat-pham/"
const POWER := [0.55, 1.0, 1.7, 2.7]
static var store := {}; static var shader: Shader; static var burns: Shader
var body: Body; var id := ""; var look := MeshInstance3D.new(); var mat: ShaderMaterial; var lamp: OmniLight3D; var forge := 0; var light := Color.WHITE

static func read(name_: String) -> Body:
	if not store.has(name_): store[name_] = load(DIR + Items.shape(name_) + ".res")
	return store[name_]

static func paint(b: Body, power := 1.0, pal_ := {}) -> ShaderMaterial:
	if shader == null: shader = load("res://shaders/actor.gdshader")
	var m := ShaderMaterial.new(); m.shader = shader; var p := PackedVector3Array(); p.resize(16); p.fill(Vector3.ONE); var q: Dictionary = b.meta.get("pal", {}).duplicate(); q.merge(pal_, true)
	for k in q: var c := Color(q[k]); p[int(k)] = Vector3(c.r, c.g, c.b)
	m.set_shader_parameter("pal", p); m.set_shader_parameter("power", power); m.set_shader_parameter("rim", 0.22)
	for k in b.meta.get("looks", {}): var v: Variant = b.meta.looks[k]; m.set_shader_parameter(k, Vector3(Color(v).r, Color(v).g, Color(v).b) if v is String else v)
	return m

static func make(id_: String, forge_ := 0) -> Thing:
	var t := Thing.new(); t.id = id_; t.body = read(id_); t.look.mesh = t.body.mesh; t.add_child(t.look); t.mat = paint(t.body); t.look.material_override = t.mat; t.light = Color(t.body.meta.get("pal", {}).get("5", "cfe4ff"))
	if t.body.meta.has("light"): var l: Array = t.body.meta.light; t.lamp = OmniLight3D.new(); t.lamp.position = Vector3(l[0][0], l[0][1], l[0][2]); t.lamp.light_color = Color(l[1]); t.lamp.omni_range = l[3]; t.lamp.light_energy = l[2]; t.lamp.distance_fade_enabled = true; t.lamp.distance_fade_begin = 16; t.lamp.distance_fade_length = 6; t.add_child(t.lamp)
	t.heat(forge_); return t

func heat(n: int) -> void:
	forge = clampi(n, 0, 3); mat.set_shader_parameter("power", POWER[forge])
	if lamp: lamp.light_energy = float(body.meta.light[2]) * POWER[forge]

static func fade(m: ShaderMaterial, x: float) -> void:      # burns away, 0 whole to 1 gone; only then it wears the shader that can throw dots away
	if burns == null: burns = load("res://shaders/actor_burns.gdshader")
	if x > 0 and m.shader == shader: m.shader = burns
	elif x <= 0 and m.shader == burns: m.shader = shader
	m.set_shader_parameter("gone", x)

func tip() -> float: return float(body.meta.get("tip", 1.0))
func root() -> float: return float(body.meta.get("root", 0.4))
func middle() -> Vector3: return look.mesh.get_aabb().get_center()
