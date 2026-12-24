class_name Ills
extends RefCounted
## What clings to somebody for a while: good and bad. Cai carries one of these (the screen shows it above his life), and so does every creature that has been wounded.
## put() lays something on, step() lets the time pass and says how much life it costs. Which blow brings what stands in BY.

signal new(id: String)
# id -> what it is called, good?, seconds, colour, what it does (told the first time)
const ALL := {
	"chay": ["Bỏng", false, 4.0, "ff7a2a", "Bỏng: mất máu dần"],
	"doc": ["Nhiễm độc", false, 6.0, "9ad83a", "Nhiễm độc: mất máu dần, hồi máu kém đi"],
	"mau": ["Chảy máu", false, 3.5, "f0445a", "Chảy máu: mất máu dần"],
	"cham": ["Chậm", false, 1.3, "8fd8ff", "Chậm: đi chậm lại"],
	"te": ["Tê điện", false, 3.0, "ffe45a", "Tê điện: năng lượng không hồi"],
	"yeu": ["Suy yếu", false, 4.0, "b088f0", "Suy yếu: đánh nhẹ đi một phần năm"],
	"giap": ["Vỡ giáp", false, 4.0, "d0a878", "Vỡ giáp: trúng đòn đau hơn"],
	"bang": ["Đóng băng", false, 1.0, "9fe4ff", "Đóng băng: đứng im"],
	"choang": ["Choáng", false, 0.5, "ffd860", "Choáng: đứng im"],
	"hoi": ["Hồi phục", true, 6.0, "6fe08a", "Hồi phục: máu lên dần"],
	"nhanh": ["Nhanh nhẹn", true, 10.0, "8ff0e0", "Nhanh nhẹn: chạy nhanh, năng lượng hồi nhanh"],
	"manh": ["Hăng máu", true, 15.0, "ffb04a", "Hăng máu: đánh mạnh hơn"],
	"thep": ["Da sồi", true, 90.0, "c8a868", "Da sồi: nhận ít sát thương hơn một phần năm"],
	"tinh": ["Mắt quạ", true, 90.0, "c8b0ff", "Mắt quạ: dễ chí mạng hơn"],
	"chuong": ["Chuông hộ thân", true, 3.0, "ffe0a0", "Chuông hộ thân: đỡ một phần sát thương"],
	"no": ["Cuồng nộ", true, 1.0, "ff5040", ""], "khien": ["Thủ thế", true, 1.0, "b8c8d8", ""],
	"vang": ["Cộng hưởng", true, 1.0, "ffc864", ""]}
const BY := {"lua": "chay", "doc": "doc", "to": "doc", "mau": "mau", "set": "te", "bong": "yeu", "hon": "yeu", "da": "giap"}      # the element of a blow -> what it may leave behind
const COSTS := {"chay": 0.40, "doc": 0.50, "mau": 0.35}      # so much of the blow is lost once more, spread over the time
var on := {}                              # id -> {left, whole, each}
var all_ := []                            # the same, for the screen: worst first

func put(id: String, secs := -1.0, each := 0.0) -> void:
	var t: float = secs if secs > 0 else float(ALL[id][2]); var was: bool = on.has(id); var q: Dictionary = on.get(id, {left = 0.0, whole = t, each = 0.0})
	if t >= q.left: q.left = t; q.whole = t
	q.each = maxf(q.each, each); on[id] = q
	if not was: new.emit(id)
func has(id: String) -> bool: return on.has(id)
func off(id: String) -> void: on.erase(id)
func clear() -> void: on.clear()
func cure() -> void: for id in on.keys(): if not ALL[id][1]: on.erase(id)

## A blow of n has landed: does something of its element stay?
func after(b: Dictionary, n: float, chance: float) -> void:
	var id: String = BY.get(b.get("el", ""), ""); if id == "" or randf() > (1.0 if b.get("sure", false) else chance): return
	put(id, -1.0, n * float(COSTS[id]) / float(ALL[id][2]) if COSTS.has(id) else 0.0)

func step(dt: float) -> float:
	var n := 0.0
	for id in on.keys():
		var q: Dictionary = on[id]; if COSTS.has(id): n += q.each * minf(dt, q.left)
		q.left -= dt; if q.left <= 0: on.erase(id)
	return n

# ---------------------------------------------------------------- their pictures, drawn here so that they are sharp at every size
const DRAW := {
	"chay": "<path d='M33 8c3 9 13 14 13 27a14 14 0 0 1-28 0c0-7 4-10 6-15 3 3 4 5 5 8 4-6 5-12 4-20z'/>",
	"doc": "<path d='M32 8c8 11 14 18 14 27a14 14 0 0 1-28 0c0-9 6-16 14-27z'/><circle cx='27' cy='34' r='4' fill='#10140a'/><circle cx='38' cy='34' r='4' fill='#10140a'/><path d='M28 43h9' stroke='#10140a' stroke-width='3'/>",
	"mau": "<path d='M24 10c6 9 10 14 10 21a10 10 0 0 1-20 0c0-7 4-12 10-21zM43 26c4 7 7 10 7 15a7 7 0 0 1-14 0c0-5 3-8 7-15z'/>",
	"cham": "<path d='M32 9v46M12 20.500l40 23M12 43.500l40-23M25 13l7 7 7-7M25 51l7-7 7 7M12 29l9-3-2-10M52 29l-9-3 2-10M12 35l9 3-2 10M52 35l-9 3 2 10' fill='none' stroke='COL' stroke-width='4'/>",
	"bang": "<path d='M24 8l10 12-3 26H15L12 22zM42 22l9 9-3 17H35l1-18z'/><path d='M22 12l2 14-4 18M43 26l-1 20' fill='none' stroke='#17303c' stroke-width='2.5'/>",
	"te": "<path d='M37 7L16 36h13l-4 21 23-31H34z'/>",
	"yeu": "<path d='M14 12l14 14-5 5L12 18zM35 32l8 8 5-3 3 3-5 5 6 6-4 4-6-6-5 5-3-3 3-5-7-7zM33 20l4 4-9 5 5 6-6 6 2-9-6-4z'/>",
	"giap": "<path d='M32 8l19 6v14c0 14-8 22-19 28C21 50 13 42 13 28V14z'/><path d='M34 8l-7 15 9 7-8 11 5 15' fill='none' stroke='#17110a' stroke-width='4'/>",
	"choang": "<path d='M32 9l5 13 14 1-11 9 4 14-12-8-12 8 4-14-11-9 14-1z'/><path d='M12 50c12 7 28 7 40 0' fill='none' stroke='COL' stroke-width='4'/>",
	"hoi": "<path d='M25 11h14v14h14v14H39v14H25V39H11V25h14z'/>",
	"nhanh": "<path d='M10 14l16 18-16 18h10l16-18-16-18zM30 14l16 18-16 18h10l16-18-16-18z'/>",
	"manh": "<path d='M32 6l7 8v24h-14V14zM17 40h30v6H17zM28 47h8v11h-8z'/>",
	"chuong": "<path d='M32 8c3 0 4 2 4 4 9 3 11 10 11 19 0 7 3 9 5 12H12c2-3 5-5 5-12 0-9 2-16 11-19 0-2 1-4 4-4zM26 47h12a6 6 0 0 1-12 0z'/>",
	"thep": "<path d='M32 8l19 6v14c0 14-8 22-19 28C21 50 13 42 13 28V14z'/><path d='M32 16v32M22 24l10 8 10-8M22 36l10 8 10-8' fill='none' stroke='#1a1408' stroke-width='3'/>",
	"tinh": "<path d='M6 32c14-19 38-19 52 0-14 19-38 19-52 0z'/><circle cx='32' cy='32' r='10' fill='#12151b'/><circle cx='32' cy='32' r='4'/>",
	"no": "<path d='M10 16l18 9-3 7-15-6zM54 16l-18 9 3 7 15-6zM14 44c10-10 26-10 36 0l-5 7c-8-7-18-7-26 0z'/>",
	"khien": "<path d='M32 8l19 6v14c0 14-8 22-19 28C21 50 13 42 13 28V14z'/>",
	"vang": "<circle cx='32' cy='32' r='8'/><path d='M32 14a18 18 0 1 1-.1 0M32 6a26 26 0 1 1-.1 0' fill='none' stroke='COL' stroke-width='4'/>"}
static var pics := {}
static func icon(id: String) -> Texture2D:
	if pics.has(id): return pics[id]
	var c := "#" + String(ALL[id][3]); var edge := "#58c878" if ALL[id][1] else "#d04a3c"
	var svg := "<svg xmlns='http://www.w3.org/2000/svg' width='64' height='64' viewBox='0 0 64 64'><rect x='2' y='2' width='60' height='60' rx='11' fill='#12151b' stroke='%s' stroke-width='4'/><g transform='translate(6.4 6.4) scale(.8)' fill='%s' stroke-linejoin='round' stroke-linecap='round'>%s</g></svg>" % [edge, c, String(DRAW[id]).replace("COL", c)]
	var im := Image.new(); if im.load_svg_from_string(svg, 1.5) != OK: im = Image.create(4, 4, false, Image.FORMAT_RGBA8); im.fill(Color(c))
	im.generate_mipmaps(); pics[id] = ImageTexture.create_from_image(im); return pics[id]
