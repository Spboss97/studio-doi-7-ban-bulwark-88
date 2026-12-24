class_name Heaven
extends Node
## The clock, the sun and the moon, and the weather of a map. maps/troi.json says for every map at what hour it begins and which weathers follow each other.
## Whoever makes creatures and people can ask it: hour, kind, is_night(), wetness, and listen to the three signals.

signal night_came; signal day_came; signal weather_changed(kind: String)

const DAY := 720.0     # seconds for one day and one night
const LASTS := 100.0   # seconds a weather stays
const BLEND := 14.0    # seconds from one weather to the next

# hour | tint of the light, strength | strength of what comes from all sides | tint of the mist | lamps
const HOURS := [
	[0.0, Color(0.60, 0.74, 1.0), 0.62, 0.92, Color(0.46, 0.56, 0.78), 1.5], [4.7, Color(0.62, 0.73, 1.0), 0.56, 0.88, Color(0.48, 0.55, 0.76), 1.5], [5.55, Color(0.80, 0.70, 0.92), 0.05, 0.84, Color(0.66, 0.60, 0.76), 1.3],
	[6.4, Color(1.0, 0.72, 0.54), 0.78, 0.84, Color(1.0, 0.80, 0.72), 1.0], [7.8, Color(1.0, 0.91, 0.80), 1.0, 0.94, Color(1.0, 0.95, 0.90), 0.7], [10.0, Color(1, 1, 1), 1.04, 1.0, Color(1, 1, 1), 0.55], [14.0, Color(1, 1, 1), 1.04, 1.0, Color(1, 1, 1), 0.55],
	[15.6, Color(1.0, 0.95, 0.87), 1.0, 0.96, Color(1.0, 0.97, 0.93), 0.7], [17.0, Color(1.0, 0.86, 0.71), 0.97, 0.90, Color(1.0, 0.90, 0.81), 1.0], [18.2, Color(1.0, 0.73, 0.56), 0.86, 0.82, Color(1.0, 0.74, 0.64), 1.2], [18.95, Color(0.76, 0.62, 0.84), 0.05, 0.82, Color(0.62, 0.56, 0.76), 1.4], [20.0, Color(0.60, 0.74, 1.0), 0.60, 0.92, Color(0.46, 0.56, 0.78), 1.5], [24.0, Color(0.60, 0.74, 1.0), 0.62, 0.92, Color(0.46, 0.56, 0.78), 1.5]]
# the black river: its colours were chosen for the night, and its day is only a grey light
const GLOOM := [
	[0.0, Color(1, 1, 1), 0.90, 0.92, Color(0.82, 0.88, 1.0), 1.4], [4.8, Color(1, 1, 1), 0.85, 0.90, Color(0.85, 0.90, 1.0), 1.4], [5.55, Color(1.0, 0.90, 0.95), 0.05, 0.95, Color(1.0, 0.98, 1.05), 1.3], [6.8, Color(1.06, 0.92, 0.84), 0.95, 1.10, Color(1.35, 1.25, 1.20), 1.1],
	[10.0, Color(1.12, 1.06, 0.98), 1.45, 1.25, Color(1.70, 1.65, 1.60), 0.8], [15.0, Color(1.12, 1.06, 0.98), 1.40, 1.22, Color(1.65, 1.60, 1.55), 0.8], [18.0, Color(1.12, 0.82, 0.74), 1.0, 1.0, Color(1.30, 1.10, 1.08), 1.15], [18.95, Color(1.0, 0.9, 1.0), 0.05, 0.94, Color(0.95, 0.90, 1.05), 1.35], [20.0, Color(1, 1, 1), 0.88, 0.92, Color(0.82, 0.88, 1.0), 1.4], [24.0, Color(1, 1, 1), 0.90, 0.92, Color(0.82, 0.88, 1.0), 1.4]]

# cloud 0..1 | mist 0..1 | wind | wet 0..1 | snow that comes to lie 0..1 | drifting shadows of clouds | lightnings a minute | hue of light and mist | what is in the air: share of the most there can be
const NONE := {"cloud": 0.0, "mist": 0.0, "wind": 1.0, "wet": 0.0, "lie": 0.0, "drift": 0.25, "bolts": 0.0, "hue": Color.WHITE, "aurora": 0.0, "blood": 0.0, "eclipse": 0.0, "warm": 0.0, "air": {}}
const KINDS := {
	"quang": {"name": "Trời quang"},
	"may": {"name": "Nhiều mây", "cloud": 0.45, "drift": 0.55, "wind": 1.2},
	"gio": {"name": "Gió lớn", "cloud": 0.12, "drift": 0.45, "wind": 2.3, "air": {"leaves": 1.0, "dust": 0.8}},
	"suong": {"name": "Sương mù", "cloud": 0.35, "mist": 0.85, "wind": 0.5, "wet": 0.25, "drift": 0.0},
	"mua_phun": {"name": "Mưa phùn", "cloud": 0.55, "mist": 0.25, "wet": 0.6, "drift": 0.15, "air": {"rain": 0.25}},
	"mua": {"name": "Mưa", "cloud": 0.72, "mist": 0.28, "wind": 1.4, "wet": 1.0, "drift": 0.0, "hue": Color(0.93, 0.96, 1.0), "air": {"rain": 0.65}},
	"dong": {"name": "Dông, sấm chớp", "cloud": 0.90, "mist": 0.32, "wind": 2.1, "wet": 1.0, "drift": 0.0, "bolts": 9.0, "hue": Color(0.86, 0.90, 1.0), "air": {"rain": 1.0, "leaves": 0.4}},
	"nang_mua": {"name": "Nắng sau mưa", "cloud": 0.0, "mist": 0.12, "wet": 0.85, "drift": 0.40, "warm": 1.0, "wind": 0.8},
	"tuyet": {"name": "Tuyết rơi", "cloud": 0.40, "mist": 0.20, "wind": 0.8, "lie": 0.62, "drift": 0.0, "air": {"snow": 1.0}},
	"bao_tuyet": {"name": "Bão tuyết", "cloud": 0.70, "mist": 0.62, "wind": 2.6, "lie": 0.85, "drift": 0.0, "hue": Color(0.92, 0.96, 1.0), "air": {"snow": 0.6, "blizzard": 1.0, "drift": 1.0}},
	"tro": {"name": "Mưa tro", "cloud": 0.50, "mist": 0.35, "drift": 0.0, "hue": Color(0.98, 0.90, 0.84), "air": {"ash": 1.0}},
	"tan_lua": {"name": "Bão tàn lửa", "cloud": 0.42, "mist": 0.22, "wind": 1.9, "drift": 0.0, "hue": Color(1.0, 0.80, 0.66), "air": {"embers": 1.0, "ash": 0.35}},
	"sam_kho": {"name": "Sấm khô", "cloud": 0.75, "mist": 0.30, "wind": 1.7, "drift": 0.0, "bolts": 11.0, "hue": Color(0.96, 0.84, 0.90), "air": {"ash": 0.8, "embers": 0.5}},
	"bui": {"name": "Bão bụi", "cloud": 0.30, "mist": 0.60, "wind": 2.2, "drift": 0.20, "hue": Color(1.0, 0.88, 0.70), "air": {"dust": 1.0, "sand": 1.0}},
	"mua_hoi": {"name": "Mưa bốc hơi", "cloud": 0.65, "mist": 0.55, "wind": 1.1, "wet": 0.7, "drift": 0.0, "air": {"rain": 0.6, "steam": 1.0}},
	"canh_hoa": {"name": "Mưa cánh hoa", "wind": 1.2, "drift": 0.30, "air": {"petals": 1.0}},
	"dom_dom": {"name": "Đêm đom đóm", "day": "Trời quang", "mist": 0.10, "wind": 0.6, "air": {"fireflies": 1.0}},
	"cuc_quang": {"name": "Cực quang", "day": "Trời quang", "wind": 0.7, "aurora": 1.0},
	"trang_mau": {"name": "Trăng máu", "day": "Trời quang", "mist": 0.15, "wind": 0.7, "blood": 1.0},
	"nhat_thuc": {"name": "Nhật thực", "night": "Trời quang", "wind": 0.5, "drift": 0.0, "eclipse": 1.0}}
const MOST := {"rain": 2600, "snow": 2600, "blizzard": 2400, "drift": 70, "ash": 760, "embers": 420, "leaves": 260, "dust": 260, "sand": 150, "petals": 420, "steam": 70}

static var book := {}
var world: Node3D; var B := {}; var hour := 9.0; var kind := "quang"; var list: Array = ["quang"]; var at := 0; var idea := ""; var still := false; var viewed := true
var wetness := 0.0; var lying := 0.0; var lamps := 1.0; var dark := 0.0; var side := 1.0; var side_wind := 1.0
var now := NONE.duplicate(true); var from := NONE.duplicate(true); var to := NONE.duplicate(true); var part := 1.0; var pace := BLEND; var left := LASTS; var skip := 0.0
var air := {}; var glow := []; var pm: ProceduralSkyMaterial; var sky_at := -1.0
var bolt := DirectionalLight3D.new(); var strike := MeshInstance3D.new(); var next_bolt := 3.0; var flash := 0.0; var again := 0.0; var was_night := false; var rng := RandomNumberGenerator.new()

static func of(key: String) -> Dictionary:
	if book.is_empty(): book = JSON.parse_string(FileAccess.get_file_as_string("res://maps/troi.json"))
	return book.get(key, {})

static func brief(key: String) -> String:   # for the menu: the hour a map begins at and its first weather
	var d := of(key)
	return "%02d:%02d  %s" % [int(d.gio), int(round(fmod(d.gio, 1.0) * 60)), KINDS[d.troi[0]].name] if d else ""

func begin(w: Node3D, plan: Dictionary, file: String, sky: ProceduralSkyMaterial) -> void:
	world = w; B = w.B; pm = sky; rng.seed = int(plan.get("seed", 7)); side = -1.0 if plan.has("land") and int(plan.get("seed", 1)) % 2 == 0 else 1.0
	var d: Dictionary = of(file.get_file().get_basename())
	if d.is_empty(): d = {"gio": {"sang": 9.0, "chieu": 16.5, "dem": 22.0, "bao": 15.0}[plan.get("light", "sang")], "troi": ["quang", "may", "mua_phun"], "y": ""}
	hour = d.gio; list = d.troi; idea = d.y
	bolt.light_color = Color("cfdcff"); bolt.shadow_enabled = false; bolt.visible = false; bolt.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY; w.add_child(bolt); bolt.look_at_from_position(Vector3.ZERO, Vector3(0.35, -0.8, 0.5))
	var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color(3.2, 3.6, 5.0); m.cull_mode = BaseMaterial3D.CULL_DISABLED; m.disable_fog = true; strike.material_override = m; strike.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; strike.visible = false; w.add_child(strike)
	for k in list + ["quang"]: for a in KINDS[k].get("air", {}): need(a)
	for a in B.air: if a in MOST and not a in ["rain", "snow"]: need(a)
	set_now(hour, list[0]); was_night = is_night()

func need(a: String) -> void:   # makes what falls or drifts, before it is wanted
	if a in MOST and not air.has(a): air[a] = world.weather(a, MOST[a])

static func full(k: String) -> Dictionary: var d := NONE.duplicate(true); d.merge(KINDS[k], true); return d

func is_night() -> bool: return hour < 5.55 or hour >= 18.95
func daylight() -> float: return smoothstep(5.4, 6.8, hour) * (1.0 - smoothstep(17.9, 19.1, hour))

func set_now(h: float, k: String) -> void:   # at once, as if it had been so for long
	hour = h; kind = k; to = full(k); from = to.duplicate(true); now = to.duplicate(true); part = 1.0; wetness = now.wet; lying = now.lie; left = LASTS; sky_at = -1.0; apply()

func turn_to(k: String, seconds := BLEND) -> void:   # slowly
	for a in KINDS[k].get("air", {}): need(a)
	kind = k; from = now.duplicate(true); to = full(k); part = 0.0; pace = seconds; left = LASTS; weather_changed.emit(k)

func turn_next(seconds := BLEND) -> void: at = (at + 1) % list.size(); turn_to(list[at], seconds)

func _process(dt: float) -> void:
	if world == null: return
	if not still:
		var go := dt * 24.0 / DAY
		if skip > 0: var s := minf(skip, dt * 1.6); go += s; skip -= s
		hour = fmod(hour + go, 24.0); left -= dt
		if left <= 0: turn_next()
		if is_night() != was_night: was_night = not was_night; (night_came if was_night else day_came).emit()
		wetness = move_toward(wetness, to.wet, dt / (18.0 if to.wet > wetness else 55.0)); lying = move_toward(lying, to.lie, dt / 70.0)
	if part < 1.0:
		part = minf(1.0, part + dt / pace); var s := smoothstep(0.0, 1.0, part)
		for k in NONE: if k != "air": now[k] = lerp(from[k], to[k], s)
		now.air = {}
		for a in air: now.air[a] = lerpf(from.air.get(a, 0.0), to.air.get(a, 0.0), s)
		now.air.fireflies = lerpf(from.air.get("fireflies", 0.0), to.air.get("fireflies", 0.0), s)
	_lightning(dt); apply()

func _hours() -> Array:
	var T: Array = GLOOM if B.get("night", false) else HOURS
	for i in range(1, T.size()):
		if hour <= T[i][0]: var a: Array = T[i - 1]; var b: Array = T[i]; var s := smoothstep(0.0, 1.0, (hour - a[0]) / (b[0] - a[0])); return [0, a[1].lerp(b[1], s), lerpf(a[2], b[2], s), lerpf(a[3], b[3], s), a[4].lerp(b[4], s), lerpf(a[5], b[5], s)]
	return T[-1]

func apply() -> void:
	var H := _hours(); var day := daylight(); var c: float = now.cloud; var ec: float = now.eclipse * day; var bl: float = now.blood * (1.0 - day); var au: float = now.aurora * (1.0 - day); var warm: float = now.warm * day
	var tint: Color = H[1].lerp(Color(0.86, 0.90, 1.0), c * 0.55 * day) * now.hue; tint = tint.lerp(Color(1.0, 0.40, 0.32), bl * 0.85).lerp(Color(0.80, 0.68, 0.98), ec * 0.8)
	var power: float = B.sun_e * H[2] * (1.0 - 0.58 * c) * (1.0 - 0.86 * ec) * (1.0 + 0.10 * warm) * (1.0 + 0.15 * bl); var round_: float = B.amb_e * H[3] * (1.0 - 0.16 * c) * (1.0 - 0.34 * ec)
	var gloom: bool = B.get("night", false); var night := 0.0 if gloom else 1.0 - smoothstep(5.2, 6.0, hour) * (1.0 - smoothstep(18.6, 19.5, hour)); var low := 0.0 if gloom else maxf(1.0 - absf(hour - 6.3) / 1.2, 1.0 - absf(hour - 18.2) / 1.2); low = smoothstep(0.0, 1.0, clampf(low, 0.0, 1.0))
	var white: float = B.get("snow", 0.0); var black: float = B.get("lava", 0.0)
	if black > 0: power = maxf(power, 1.25 * smoothstep(0.05, 0.6, H[2])); round_ = maxf(round_, 1.05)   # black rock drinks the light
	else: power *= 1.0 - (0.42 if white > 0 else 0.22) * night; round_ *= 1.0 - (0.30 if white > 0 else 0.08) * night
	if white > 0: power *= 1.0 + 0.35 * low; round_ += maxf(0.0, 0.58 - power * 0.55 - round_) * (1.0 - ec)
	else: round_ += maxf(0.0, (1.36 if B.get("cinder", 0.0) > 0 else 0.95) - power * 0.55 - round_) * (1.0 - ec)   # however late or stormy: whoever plays must see where he goes
	var all: Color = B.amb.lerp(Color(0.34, 0.46, 0.82), night * 0.72).lerp(Color(0.60, 0.62, 0.92), low * 0.42).lerp(Color(0.46, 0.42, 0.78), ec * 0.75).lerp(Color(0.86, 0.56, 0.62), bl * 0.45)
	var t := Time.get_ticks_msec() / 1000.0
	if au > 0: all = all.lerp(Color(0.40, 0.95, 0.72).lerp(Color(0.70, 0.50, 1.0), 0.5 + 0.5 * sin(t * 0.21)), au * 0.42); round_ *= 1.0 + 0.16 * au
	var mist: Color = B.fog * H[4]; mist = mist.lerp(H[4] * B.fog.get_luminance() * 1.12, low * (0.75 if white > 0 else 0.35)) * now.hue; mist = mist.lightened(0.22 * low * now.mist); mist = mist.lerp(Color(0.24, 0.20, 0.36), ec * 0.8).lerp(Color(0.40, 0.18, 0.20), bl * 0.6); mist.a = 1.0
	lamps = lerpf(H[5], 1.5, maxf(ec, c * 0.35)) * (1.0 if B.get("lava", 0.0) <= 0 else 1.15); dark = maxf(1.0 - day, ec)
	if viewed:
		var s: DirectionalLight3D = world.sun; s.light_color = tint; s.light_energy = power; s.shadow_opacity = 1.0 - 0.42 * c; s.shadow_blur = 1.3 + 2.2 * c; s.basis = Basis.looking_at(_light_way(), Vector3.UP)
		s.light_color = (B.sun * tint).lerp(Color(0.50, 0.66, 1.0) * now.hue, night * 0.85 * (1.0 - bl)).lerp(Color(0.66, 0.58, 0.92), ec * 0.8)   # the moon has its own colour, whatever the sun of the land is like
	var e: Environment = world.env; e.ambient_light_color = all; e.ambient_light_energy = round_ + flash * 0.5; e.fog_light_color = mist; e.background_color = Color(B.bg) * H[4] * now.hue; e.volumetric_fog_albedo = mist.lightened(0.35)
	e.adjustment_saturation = 1.06 - 0.24 * night * (1.0 - au) - 0.10 * c * day
	var m: float = now.mist; var f: float = world.far
	e.fog_depth_begin = f + B.near - 12.0 - 7.5 * m; e.fog_depth_end = f + lerpf(B.far - 16.0, 13.0, m); e.fog_density = lerpf(0.82, 0.90, m); e.volumetric_fog_density = B.vol * 0.55 * (1.0 + 2.6 * m + 0.4 * warm) * minf(1.0, 15.5 / f)   # the mist begins behind the hero, however far the camera stands: what he walks among stays clear
	bolt.visible = flash > 0.02 and viewed; bolt.light_energy = flash * 1.7; strike.visible = flash > 0.25 and strike.mesh != null
	var lit := lerpf(0.30, 1.0, day) * (1.0 - 0.6 * ec) * (1.0 - 0.3 * c)
	if absf(lit - sky_at) > 0.03: sky_at = lit; pm.energy_multiplier = lit   # what water and wet stones mirror
	for a in air:
		var share: float = maxf(now.air.get(a, 0.0), float(B.air.get(a, 0)) / MOST[a] if not a in ["rain", "snow"] else 0.0); var g: GPUParticles3D = air[a][0]; share *= Prefs.bits(); g.visible = share > 0.004; g.amount_ratio = clampf(share, 0.0, 1.0)
		if air[a][2]: air[a][1].albedo_color = Color(air[a][3] * Color(0.55, 0.61, 0.74).lerp(Color.WHITE, day) * (1.0 + flash), air[a][3].a)
	var flies: float = clampf(maxf(now.air.get("fireflies", 0.0), 0.45 if B.air.has("fireflies") else 0.0) * smoothstep(0.45, 0.95, dark) * (1.0 - now.air.get("rain", 0.0)), 0.0, 1.0) * Prefs.bits()
	for g in glow: g.visible = flies > 0.01; g.amount_ratio = flies
	var seen: Color = Color(0.40, 0.56, 0.78).lerp(Color(0.50, 0.57, 0.65), c).lerp(tint * 0.9, 0.45 * low) * lerpf(0.36, 1.0, day) * (1.0 - 0.6 * ec) * (1.0 + flash * 0.5); seen = seen.lerp(mist, 0.25); RenderingServer.global_shader_parameter_set("g_sky", Vector3(seen.r, seen.g, seen.b))   # what puddles mirror
	var gl := func(k: String, x: float) -> void: RenderingServer.global_shader_parameter_set(k, x)
	gl.call("g_wet", wetness * (0.35 if B.get("snow", 0.0) > 0 else 1.0)); gl.call("g_rain", now.air.get("rain", 0.0)); gl.call("g_cloud", now.drift * day * (1.0 - ec)); gl.call("g_stars", (1.0 - day) * (1.0 - smoothstep(0.1, 0.5, c)) * (1.0 - m)); gl.call("g_aurora", au)
	gl.call("g_snow", maxf(B.get("snow", 0.0), lying)); gl.call("g_wind", now.wind); Air.wind = now.wind; Air.rain = now.air.get("rain", 0.0); Air.snow = maxf(now.air.get("snow", 0.0), now.air.get("blizzard", 0.0)); Air.lying = lying; Air.damp = wetness; Air.heat = clampf(B.get("lava", 0.0), 0.0, 1.0)

func _light_way() -> Vector3:   # the sun goes over the land from one side to the other between 5.55 and 18.95, the moon in the night
	var day := hour >= 5.55 and hour < 18.95; var s := (hour - 5.55) / 13.4 if day else fmod(hour - 18.95 + 24.0, 24.0) / 10.6
	return Vector3(lerpf(-0.90, 0.90, s) * side, -(0.40 + 0.52 * sin(PI * s)), -0.30).normalized() if day else Vector3(lerpf(-0.62, 0.62, s) * -side, -0.80, -0.32).normalized()

func _lightning(dt: float) -> void:
	flash = maxf(0.0, flash - dt * 4.2)
	if again > 0: again -= dt; if again <= 0: flash = maxf(flash, 0.7)
	if now.bolts < 1.0 or still: return
	next_bolt -= dt
	if next_bolt > 0: return
	next_bolt = 60.0 / now.bolts * rng.randf_range(0.45, 1.7); flash = rng.randf_range(0.55, 1.0); again = 0.16 if rng.randf() < 0.55 else 0.0   # never more than two flashes in a row: hard on the eyes
	thunderbolt(Vector3(rng.randf_range(-20, 20), 0, rng.randf_range(-15, -9))); Sound.later("sam", rng.randf_range(0.35, 1.6), rng.randf_range(-6.0, 0.0))      # the farther, the later

func thunderbolt(foot: Vector3) -> void:   # a crooked band of light from the clouds to the ground, with a side branch
	foot.y = maxf(Land.h(foot.x, foot.z), Land.WATER); var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var band := func(a: Vector3, b: Vector3, wide: float, n: int) -> Vector3:
		var p := a; var mid := a; var w := wide
		for i in n:
			var q := a.lerp(b, (i + 1.0) / n) + (Vector3(rng.randf_range(-0.55, 0.55), rng.randf_range(-0.2, 0.2), 0) if i < n - 1 else Vector3.ZERO); var o := Vector3((q - p).y, -(q - p).x, 0).normalized(); var v := lerpf(wide, wide * 0.45, (i + 1.0) / n)
			for k in [p - o * w, p + o * w, q + o * v, p - o * w, q + o * v, q - o * v]: st.add_vertex(k)
			if i == n / 2: mid = q
			p = q; w = v
		return mid
	var mid: Vector3 = band.call(foot + Vector3(rng.randf_range(-3, 3), 13, 0), foot, 0.075, 14); band.call(mid, mid + Vector3(rng.randf_range(-3, 3), -3.4, 0), 0.035, 6); strike.mesh = st.commit()

func has_own(g: GPUParticles3D) -> bool: return g in glow or air.values().any(func(q): return q[0] == g)      # how much of these falls is reckoned in apply()

func words() -> String:
	var k: Dictionary = KINDS[kind]; var nm: String = k.get("day", k.name) if daylight() > 0.5 else k.get("night", k.name)
	var p := "Bình minh" if hour >= 5 and hour < 7 else "Buổi sáng" if hour >= 7 and hour < 11 else "Giữa trưa" if hour >= 11 and hour < 13.5 else "Buổi chiều" if hour >= 13.5 and hour < 17 else "Hoàng hôn" if hour >= 17 and hour < 19 else "Buổi tối" if hour >= 19 and hour < 23 else "Đêm khuya"
	return "%02d:%02d  %s\n%s" % [int(hour), int(fmod(hour, 1.0) * 6) * 10, p, nm]
