class_name Wonder
extends MultiMeshInstance3D
## What is strange about a quiet hidden map: a few hundred points of light that together make a stag, a boat, ten chairs. Half of it is there from the start;
## once the tale of the map is told (Legend) it opens (bloom). One mesh, one draw; the places are reckoned here every frame, only while the map is quiet and small.
## A new one: a function _name(t, i) that calls put for its points, and its number of points in MANY.

const MANY := {"hoa_tao": 190, "huou": 170, "den_troi": 110, "tinh_the": 170, "dau_chan": 110, "thuyen": 130, "muoi_ghe": 190, "muoi_vong": 250, "chin_nhip": 200, "chin_qua": 130}
var world: Node3D; var what := ""; var n := 0; var t := 0.0; var k := 0.0; var b := 0.0; var open := false; var buf := PackedFloat32Array(); var r: Array[Vector4] = []; var lamp := OmniLight3D.new(); var beam: SpotLight3D
var who := Vector3.ZERO; var pond := []; var spots := []; var lines := []; var form_ := PackedVector2Array(); var low := Vector2.ZERO; var high := Vector2.ZERO; var beat := 0      # beat: 1 to 10, for whoever wants to keep time with it

static func make(w: Node3D, what_: String, who_: Vector2) -> Wonder:
	var o := Wonder.new(); o.world = w; o.what = what_; o.who = Vector3(who_.x, Land.floor_at(who_.x, who_.y), who_.y); o.n = MANY[what_]; return o

func _ready() -> void:
	var g := RandomNumberGenerator.new(); g.seed = hash(what)
	for i in n: r.append(Vector4(g.randf(), g.randf(), g.randf(), g.randf()))
	var q := QuadMesh.new(); q.size = Vector2.ONE; var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; m.albedo_texture = world._soft(Color.WHITE); m.vertex_color_use_as_albedo = true; m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED; m.billboard_keep_scale = true; m.disable_fog = true; q.material = m
	multimesh = MultiMesh.new(); multimesh.transform_format = MultiMesh.TRANSFORM_3D; multimesh.use_colors = true; multimesh.mesh = q; multimesh.instance_count = n; buf.resize(n * 16); cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; custom_aabb = AABB(Vector3(-32, -3, -28), Vector3(64, 16, 56))
	var e := Land.EDGE; low = e.position; high = e.end; var p: Dictionary = world.plan; pond = p.ponds[0] if p.get("ponds", []) else [who.x, who.z - 1.0, 1.5, 1.2]
	lamp.shadow_enabled = false; lamp.omni_range = 7.0; lamp.light_energy = 0.0; add_child(lamp)
	match what:
		"hoa_tao": spots = things(["apple_tree"])
		"tinh_the": spots = things(["crystal"]); spots.sort_custom(func(a, c): return atan2(a.x - pond[0], a.z - pond[1]) < atan2(c.x - pond[0], c.z - pond[1]))
		"huou": lines = [[0.55, 0, 0.5, 0.75], [0.36, 0, 0.42, 0.7], [-0.56, 0, -0.5, 0.75], [-0.36, 0, -0.45, 0.72], [-0.45, 0.75, 0.42, 0.7], [-0.6, 1.05, 0.4, 1.12], [-0.6, 1.05, -0.52, 0.72], [0.4, 1.12, 0.7, 1.58], [0.5, 0.78, 0.82, 1.38], [0.7, 1.58, 1.08, 1.42], [1.08, 1.42, 0.8, 1.36], [-0.6, 1.05, -0.72, 0.86], [0.7, 1.6, 0.52, 2.0], [0.52, 2.0, 0.62, 2.4], [0.56, 1.9, 0.3, 2.2], [0.76, 1.6, 0.92, 2.0], [0.92, 2.0, 0.98, 2.4], [0.88, 1.9, 1.2, 2.1]]
		"thuyen":
			lines = [[-1.5, 0.5, -1.1, 0.0], [-1.1, 0.0, 1.1, 0.0], [1.1, 0.0, 1.7, 0.6], [-1.5, 0.5, 1.7, 0.6], [0.1, 0.5, 0.1, 2.7], [0.1, 2.6, 1.15, 1.0], [1.15, 1.0, 0.1, 0.9]]; spots = things(["lighthouse"])
			beam = SpotLight3D.new(); beam.spot_range = 26.0; beam.spot_angle = 11.0; beam.light_energy = 7.0; beam.light_color = Color("ffe2a0"); beam.shadow_enabled = false; add_child(beam)
		"chin_qua": spots = things(["silver_tree"])
	if lines: var m2 := n if what == "huou" else n - 54; for i in m2 + 1: form_.append(on_line((i + 0.5) / m2))

func things(kinds: Array) -> Array: return world.plan.things.filter(func(q): return q[0] in kinds).map(func(q): return Vector3(q[1], Land.h(q[1], q[2]), q[2]))
func bloom(at_once := false) -> void: if not open: open = true; b = 60.0 if at_once else 0.0; k = 1.0 if at_once else 0.0
func put(i: int, p: Vector3, s: float, c: Color, a := 1.0) -> void:
	var j := i * 16; buf[j] = s; buf[j + 3] = p.x; buf[j + 5] = s; buf[j + 7] = p.y; buf[j + 10] = s; buf[j + 11] = p.z; buf[j + 12] = c.r; buf[j + 13] = c.g; buf[j + 14] = c.b; buf[j + 15] = clampf(a, 0.0, 1.0)
func glow(p: Vector3, c: Color, e: float) -> void: lamp.position = p; lamp.light_color = c; lamp.light_energy = e
func ground(x: float, z: float, up := 0.0) -> Vector3: return Vector3(x, maxf(Land.floor_at(x, z), Land.WATER) + up, z)
static func ease_(x: float) -> float: x = clampf(x, 0.0, 1.0); return x * x * (3.0 - 2.0 * x)
func on_line(u: float) -> Vector2:      # a place along all the lines of a drawing, 0 to 1
	var all := 0.0
	for l in lines: all += Vector2(l[0], l[1]).distance_to(Vector2(l[2], l[3]))
	var x := u * all
	for l in lines:
		var a := Vector2(l[0], l[1]); var c := Vector2(l[2], l[3]); var d := a.distance_to(c)
		if x <= d: return a.lerp(c, x / d)
		x -= d
	return Vector2(lines[-1][2], lines[-1][3])

func _process(dt: float) -> void:
	t += dt; if open: b += dt; k = move_toward(k, 1.0, dt / 5.0)
	call("_" + what); multimesh.buffer = buf

# ---------------------------------------------------------------- the ten
func _hoa_tao() -> void:      # sparks of the burning village drift over the fence and turn into petals; then the trees wear crowns of them
	var mid := (low + high) / 2.0; var half := (high - low) / 2.0; var e := ease_(k)
	for i in n:
		var q := r[i]; var u := fposmod(t / (9.0 + q.y * 4.0) + q.x, 1.0); var a := q.z * TAU; var far := lerpf(1.35, 0.15, u); var p := ground(mid.x + cos(a) * half.x * far + sin(t * 0.7 + q.w * 9.0) * 0.4, mid.y + sin(a) * half.y * far, 0.06 + 3.4 * (1.0 - u) * (0.5 + q.w * 0.5))
		var turn := smoothstep(0.22, 0.42, u); var c := Color(2.6, 0.75, 0.15).lerp(Color(1.5, 0.95, 1.05), turn); var s := lerpf(0.10, 0.15, turn); var w := smoothstep(0.0, 0.08, u) * (1.0 - smoothstep(0.92, 1.0, u))
		if i < 110 and spots:
			var tree: Vector3 = spots[i % spots.size()]; var an := q.y * TAU + t * (0.35 + q.x * 0.3); var up := 1.5 + q.z * 2.0; var h := tree + Vector3(cos(an), 0, sin(an)) * (1.0 + 0.55 * sin(up * 1.7)) + Vector3(0, up + 0.15 * sin(t + q.w * 9.0), 0)
			var mine := ease_(e * 2.2 - q.w * 1.2); p = p.lerp(h, mine); c = c.lerp(Color(1.9, 1.25, 1.15), mine); w = lerpf(w, 0.55 + 0.45 * sin(t * 2.0 + q.x * 20.0), mine)
		put(i, p, s, c, w)
	if spots: var last: Vector3 = spots[-1]; glow(last + Vector3(0, 1.8, 0.6), Color("ffc9b8"), 1.6 * e)

func _huou() -> void:      # fireflies that become a stag and walk round the pool where it sleeps by day
	var a := t * 0.2; var c := Vector3(pond[0] + sin(a) * (pond[2] + 1.0), 0, pond[1] + pond[3] * 0.35 + cos(a) * 0.5); var d := Vector3(clampf(cos(a) * 4.0, -1.0, 1.0), 0, -sin(a) * 0.25)      # always seen from the side
	var y := ground(c.x, c.z).y; var e := ease_(k)
	for i in n:
		var q := r[i]; var home := ground(lerpf(low.x + 2.0, high.x - 2.0, q.x) + sin(t * 0.4 + q.z * 20.0) * 0.8, lerpf(low.y + 2.0, high.y - 2.0, q.y) + cos(t * 0.33 + q.w * 20.0) * 0.8, 0.5 + q.z * 1.4 + 0.2 * sin(t + q.x * 30.0))
		var l := form_[i] + Vector2(q.y - 0.5, q.z - 0.5) * 0.05; var leg := maxf(0.0, 0.72 - l.y) / 0.72; l.x += sin(t * 3.2 + (PI if l.x > 0.44 or l.x < -0.48 else 0.0)) * 0.2 * leg
		var p := c + d * l.x * 1.3 + Vector3(0, y + l.y * 1.3 + 0.02 * sin(t * 6.0 + i), 0); var mine := ease_(e * 2.0 - q.w); var blink := 0.35 + 0.65 * maxf(0.0, sin(t * (0.8 + q.y) + q.x * 40.0))
		put(i, home.lerp(p, mine), lerpf(0.13, 0.07 + 0.06 * q.x, mine), Color(1.3, 1.8, 0.6).lerp(Color(0.75, 1.15, 1.5), mine), lerpf(blink, 0.45 + 0.5 * absf(sin(t * (1.0 + q.y) + q.w * 20.0)), mine))
	glow(c + Vector3(0, y + 1.6, 0.3), Color("cfe8ff"), 1.5 * e)

func _den_troi() -> void:      # nine lamps on the water, one for each village; they rise. The tenth stays dark
	var mid := (low + high) / 2.0; var half := (high - low) / 2.0; var i := 0
	for j in 10:
		var a := TAU * j / 10.0 + 1.2; var p := Vector3(mid.x + cos(a) * (half.x + 0.7) + sin(t * 0.3 + j) * 0.25, Land.WATER + 0.22 + 0.03 * sin(t * 1.4 + j * 2.0), mid.y + sin(a) * (half.y + 0.6)); if j == 9: p = Vector3(who.x - 1.2, Land.WATER + 0.2, high.y + 0.3)
		var up := 0.0 if j == 9 else 5.5 * ease_((b - j * 0.8) / 14.0) * float(open); var c := Color(2.4, 1.15, 0.35) if j < 9 else Color(0.25, 0.4, 0.75); var fl := 0.85 + 0.15 * sin(t * 7.0 + j * 3.0); var q := p + Vector3(sin(t * 0.5 + j) * up * 0.12, up + 0.12 * sin(t * 0.8 + j) * minf(up, 1.0), 0)
		put(i, q, 0.5, c, fl); put(i + 1, q, 1.5, c, 0.11 * fl); put(i + 2, Vector3(p.x, Land.WATER + 0.02, p.z + 0.25), 0.8, c, 0.30 * fl / (1.0 + up * 0.5)); i += 3
	while i < n:
		var q := r[i]; var j := i % 9; var a := TAU * j / 10.0 + 1.2; var u := fposmod(t * 0.12 + q.x, 1.0); var up := 5.5 * ease_((b - j * 0.8) / 14.0) * float(open); put(i, Vector3(mid.x + cos(a) * (half.x + 0.7) + (q.y - 0.5) * 0.8, Land.WATER + 0.3 + u * maxf(up, 0.8), mid.y + sin(a) * (half.y + 0.6) + (q.z - 0.5) * 0.6), 0.07, Color(2.2, 1.1, 0.4), (1.0 - u) * smoothstep(0.0, 0.1, u)); i += 1
	glow(who + Vector3(0, 3.0, 1.0), Color("ffb868"), 0.6 + 0.8 * ease_(k))

func _tinh_the() -> void:      # the crystals ring one after the other and pass the light on; of seven splinters over the pool the seventh goes with Cai
	var m := spots.size(); var step := t / 0.9; var now := int(step) % m; var u := fposmod(step, 1.0); var i := 0; var e := ease_(k); var hue := [Color(0.5, 1.7, 1.8), Color(1.9, 1.1, 0.5)]
	for j in m:
		var c: Color = hue[j % 2]; var on := maxf(0.0, 1.0 - fposmod(step - j, m) / 2.2); put(i, spots[j] + Vector3(0, 0.9, 0.2), 1.1 + on * 1.3, c, 0.10 + 0.55 * on); i += 1
	for j in 44:      # the spark on its way to the next one, with its tail
		var v := u - j * 0.02; var f := now if v >= 0.0 else (now + m - 1) % m; v = fposmod(v, 1.0); var p: Vector3 = spots[f].lerp(spots[(f + 1) % m], v); put(i, p + Vector3(0, 1.0 + sin(v * PI) * 1.1, 0), 0.22 * (1.0 - j / 50.0), hue[f % 2], (1.0 - j / 44.0) * (0.35 + 0.65 * e)); i += 1
	var c0 := Vector3(pond[0], Land.WATER + 1.5, pond[1]); var h: Vector3 = world.hero.global_position + Vector3(0.35, 1.55, 0)
	for j in 7:
		var a := t * 0.6 + TAU * j / 7.0; var p := c0 + Vector3(cos(a) * 1.1, 0.15 * sin(t * 1.3 + j), sin(a) * 0.7)
		if j == 6: p = p.lerp(h + Vector3(cos(t * 2.0) * 0.3, 0.12 * sin(t * 3.0), sin(t * 2.0) * 0.3), ease_((b - 1.5) / 2.5) * float(open))
		for s in 3: put(i, p, [0.16, 0.34, 0.9][s], Color(1.9, 1.75, 1.3), [1.0, 0.5, 0.16][s] * (0.25 + 0.75 * e)); i += 1
	while i < n: var q := r[i]; var z := fposmod(t * 0.07 + q.x, 1.0); put(i, ground(lerpf(low.x + 1.5, high.x - 1.5, q.y), lerpf(low.y + 1.5, high.y - 1.5, q.z), z * 2.6), 0.06, hue[i % 2], sin(z * PI) * 0.7); i += 1
	glow(spots[now].lerp(spots[(now + 1) % m], u) + Vector3(0, 1.4, 0.5), hue[now % 2] * 0.5, 1.4 + e)

func _dau_chan() -> void:      # eleven small lights run through the garden and out; a great one stays at the door
	var way := [Vector2(0, -3.0), Vector2(-1.9, -1.9), Vector2(-2.4, 0.4), Vector2(-1.2, 2.0), Vector2(1.6, 2.5), Vector2(4.4, 2.0), Vector2(6.9, 0.7)]; var i := 0; var e := ease_(k)
	var at := func(u: float) -> Vector2: var x := clampf(u, 0.0, 1.0) * (way.size() - 1); var f := mini(int(x), way.size() - 2); return (way[f] as Vector2).cubic_interpolate(way[f + 1], way[maxi(f - 1, 0)], way[mini(f + 2, way.size() - 1)], x - f)
	for j in 11:
		var u := fposmod(t / 13.0 - j * 0.055, 1.0) * 1.12; var p: Vector2 = at.call(u); var live := smoothstep(0.0, 0.05, u) * (1.0 - smoothstep(0.96, 1.05, u)); var hop := absf(sin(t * 5.0 + j * 1.7)) * 0.16; var c := Color(1.7, 1.45, 0.9).lerp(Color(1.0, 1.6, 1.3), (j % 3) / 3.0)
		put(i, ground(p.x, p.y, 0.55 + hop), 0.26, c, live * (0.15 + 0.85 * e)); put(i + 1, ground(p.x, p.y, 0.55 + hop), 0.85, c, live * (0.04 + 0.22 * e)); i += 2
		for s in 6: var w := (floorf(u * 46.0) - s) / 46.0; var g: Vector2 = at.call(w); var d: Vector2 = (at.call(w + 0.01) - g).normalized().orthogonal() * (0.09 if posmod(int(floorf(u * 46.0)) - s, 2) else -0.09); put(i, ground(g.x + d.x, g.y + d.y, 0.05), 0.15, Color(1.2, 1.3, 0.9), 0.0 if w < 0.0 or w > 1.0 else (1.0 - s / 6.0) * 0.75 * live); i += 1
	while i < n: var q := r[i]; var z := fposmod(t * 0.2 + q.x, 1.0); put(i, ground((q.y - 0.5) * 1.5, -3.0, z * 2.6), 0.10 + 0.1 * q.z, Color(2.3, 1.0, 0.35), sin(z * PI) * (0.25 + 0.75 * e)); i += 1
	glow(ground(0, -2.6, 1.4), Color("ffae5e"), 0.5 + 1.8 * e)

func _thuyen() -> void:      # the beam goes round; where it touches the water there is a boat, and children on it
	var top: Vector3 = spots[0] + Vector3(0, 5.1, 0) if spots else Vector3(0, 5, 0); var a := t * 0.45; var d := Vector3(sin(a), -0.30, cos(a)).normalized(); var i := 0; var e := ease_(k); beam.position = top; beam.look_at(top + d, Vector3.UP)
	for j in 40: var u := (j + 1) / 40.0; put(i, top + d * u * 17.0, 0.5 + u * 2.6, Color(1.5, 1.2, 0.7), 0.13 * (1.0 - u)); i += 1
	put(i, top, 1.5, Color(2.4, 1.9, 1.0), 0.9); i += 1
	var sail := fposmod(t * 0.35 + 17.0, 24.0) - 12.0; var c := Vector3((low.x + high.x) / 2.0 + sail, Land.WATER + 0.12 + 0.07 * sin(t * 1.1), low.y - 0.6); var to := Vector2(c.x - top.x, c.z - top.z).normalized(); var lit := maxf(smoothstep(0.90, 0.99, to.dot(Vector2(d.x, d.z).normalized())), e * 0.8) * smoothstep(12.0, 9.5, absf(sail)); var tilt := 0.06 * sin(t * 0.9)
	while i < n - 12: var l := form_[mini(i - 41, form_.size() - 1)]; put(i, c + Vector3(l.x - l.y * tilt, l.y + l.x * tilt, 0.0) * 1.15, 0.2, Color(0.9, 1.5, 1.9), lit * (0.75 + 0.25 * sin(t * 3.0 + i))); i += 1
	for j in 6: var p := c + Vector3(-0.9 + j * 0.36, 0.72 + 0.06 * absf(sin(t * 2.0 + j)), 0.05); put(i, p, 0.2, Color(2.2, 1.6, 0.8), lit); put(i + 1, p, 0.6, Color(2.0, 1.3, 0.6), lit * 0.25); i += 2
	glow(c + Vector3(0, 1.2, -0.4), Color("a8d8ff"), lit * 1.4)

func _muoi_ghe() -> void:      # over the pool the round table as it was: nine chairs of gold, and one that nobody sat in
	var c := Vector3(pond[0], Land.WATER + 0.45, pond[1]); var R := Vector2(pond[2] - 0.2, pond[3] - 0.1); var i := 0; var e := ease_(k); var form := [[-0.2, 0.0], [0.2, 0.0], [-0.2, 0.3], [0.0, 0.3], [0.2, 0.3], [-0.2, 0.6], [0.2, 0.6], [-0.2, 0.9], [0.2, 0.9], [-0.1, 1.05], [0.1, 1.05], [0.0, 1.18]]
	for j in 10:
		var a := TAU * j / 10.0 + PI / 2.0 + t * 0.03; var p := c + Vector3(cos(a) * R.x, 0, sin(a) * R.y); var side := Vector3(-sin(a) * R.x, 0, cos(a) * R.y).normalized(); var mine := ease_(k * 3.0 - j * 0.2) * 0.85 + 0.12; var last := j == 9
		for q in form: put(i, p + side * q[0] * 1.15 + Vector3(0, q[1] * 1.1, 0), 0.13, Color(0.25, 0.4, 1.3) if last else Color(1.9, 1.35, 0.55), mine * ((0.35 + 0.35 * sin(t * 1.7)) if last else 0.85 + 0.15 * sin(t * 2.0 + i))); i += 1
	for j in 34: var a := TAU * j / 34.0 - t * 0.1; put(i, c + Vector3(cos(a) * R.x * 0.55, 0.5, sin(a) * R.y * 0.55), 0.14, Color(1.6, 1.4, 1.0), 0.15 + 0.7 * e); i += 1
	while i < n: var q := r[i]; var u := fposmod(t * 0.06 + q.x, 1.0); var a := q.y * TAU + u * 5.0; put(i, c + Vector3(cos(a) * (R.x + 0.7) * (1.0 - u * 0.5), -0.3 + u * 3.0, sin(a) * (R.y + 0.7) * (1.0 - u * 0.5)), 0.11, Color(1.6, 0.8, 0.95), sin(u * PI) * 0.8); i += 1
	glow(c + Vector3(0, 1.4, 0.4), Color("ffd890"), 0.4 + 1.5 * e)

func _muoi_vong() -> void:      # rings of breath over the warm water: the first is gold, it was lent; nine are white, they are paid
	var i := 0; var e := ease_(k); var c := Vector3(pond[0], Land.WATER + 0.1, pond[1])
	for j in 10:
		var u := fposmod(t / 15.0 - j * 0.1, 1.0); var rad := 0.5 + 1.5 * sin(minf(u * 1.4, 1.0) * PI * 0.5); var col := Color(2.3, 1.5, 0.5) if j == 0 else Color(1.2, 1.55, 1.8)
		for s in 21: var a := TAU * s / 21.0 + t * 0.15 * (1 if j % 2 else -1); put(i, c + Vector3(cos(a) * rad, u * 6.4, sin(a) * rad * 0.42), 0.15, col, sin(u * PI) * (0.10 + 0.9 * e)); i += 1
	while i < n: var q := r[i]; var u := fposmod(t * (0.08 + q.w * 0.05) + q.x, 1.0); put(i, c + Vector3((q.y - 0.5) * pond[2] * 1.9 + sin(t * 0.5 + q.z * 9.0) * 0.3 * u, u * 2.4, (q.z - 0.5) * pond[3] * 1.8), 0.5 + u * 1.3, Color(0.75, 0.88, 1.0), sin(u * PI) * 0.09); i += 1
	glow(c + Vector3(0, 1.4, 0.4), Color("bfe4ff"), 0.4 + 1.3 * e)

func _chin_nhip() -> void:      # the mountain beats nine times and rests once; with every beat the seeds in the ground light up
	var step := t / 0.85; beat = int(step) % 10 + 1; var u := fposmod(step, 1.0); var e := ease_(k); var far := maxf(high.x - low.x, high.y - low.y) * 0.62
	for i in n:
		var q := r[i]; var x := lerpf(low.x + 1.2, high.x - 1.2, q.x); var z := lerpf(low.y + 1.2, high.y - 1.2, q.y); var d := Vector2(x - who.x, z - who.z).length() / far; var on := 0.0
		if beat < 10: on = maxf(0.0, 1.0 - absf(u - d) * 5.0)
		var up := e * (0.25 + 0.9 * q.z) * (0.75 + 0.25 * sin(t * 0.9 + q.w * 9.0)); var col := Color(0.8, 1.9, 0.6).lerp(Color(2.1, 1.5, 0.6), step_(q.w)); put(i, ground(x, z, 0.12 + up), 0.17 + 0.16 * on, col * 1.3, (0.10 + 0.40 * e) * (0.4 if beat == 10 else 1.0) + 0.85 * on)
	glow(who + Vector3(0, 1.4, 0.8), Color("c8f08a"), (0.5 + 1.2 * e) * (0.1 if beat == 10 else 1.0 - u * 0.6))
static func step_(x: float) -> float: return 1.0 if x > 0.7 else 0.0

func _chin_qua() -> void:      # nine years go round the child; she counts them, then she is silent. Later they hang in the tree as silver apples
	var step := t / 0.7; var at := int(step) % 13; beat = mini(at + 1, 10); var i := 0; var e := ease_(k); var tree: Vector3 = spots[0] if spots else who
	for j in 9:
		var a := TAU * j / 9.0 + t * 0.25; var p := who + Vector3(cos(a) * 0.95, 0.75 + 0.1 * sin(t * 1.5 + j), sin(a) * 0.7); var g := j * 2.4; var h := tree + Vector3(cos(g) * (0.7 + 0.13 * j), 2.2 + 0.22 * j, 0.5 + sin(g) * 0.7); var mine := ease_((b - j * 0.7) / 2.5) * float(open); p = p.lerp(h, mine)
		var on := 0.25 + 0.75 * float(at >= j and at < 9); on = on if at < 9 else 0.12; put(i, p, 0.24, Color(1.6, 1.8, 2.1), on); put(i + 1, p, 0.9, Color(1.2, 1.5, 2.0), on * 0.28); i += 2
	while i < n: var q := r[i]; var u := fposmod(t * 0.055 + q.x, 1.0); put(i, ground(tree.x + (q.y - 0.5) * 7.0 + sin(t * 0.6 + q.w * 9.0) * 0.5, tree.z + 0.6 + (q.z - 0.3) * 4.5, 3.8 * (1.0 - u)), 0.10, Color(1.3, 1.45, 1.7), sin(u * PI) * (0.35 + 0.55 * e)); i += 1
	glow((who + Vector3(0, 1.2, 0.5)).lerp(tree + Vector3(0, 3.0, 1.2), ease_(b / 8.0) * float(open)), Color("d6e6ff"), (0.9 + e) * (0.12 if at >= 9 else 0.6 + 0.05 * at))
