class_name Gear
extends RefCounted
## How things sit on Cai: which bone, how turned. Gear.fit(actor, ["vk-giu_thanh", "tb-mu_da", "tb-khien_go"]).

const FIST := Basis(Vector3(1, 0, 0), Vector3(0, 0, 1), Vector3(0, -1, 0))        # a thing's shaft (+y) along the bone's z
const PLACES := {"mu": "Mũ", "giap": "Giáp", "gang": "Găng", "ung": "Ủng", "choang": "Áo choàng", "khien": "Khiên", "phu": "Hộ phù"}
const TWO := ["thuong", "nang", "cung", "gay"]                                    # both hands are needed: the shield goes on the back

const STANCES := {"kiem": "kiem", "nang": "nang", "dao": "dao", "cung": "cung", "tay": "tay"}
const BLOWS := {"thuong": ["thrust", "sweep", "slam"], "kiem": ["slash1", "slash2", "stab"], "nang": ["swing", "rise", "smash"], "dao": ["cut1", "cut2", "cut3"], "cung": ["shoot", "shoot2", "volley"], "gay": ["cast", "sweep", "raise"], "tay": ["punch1", "punch2", "kick"]}

## Fist and guard: these have a guard close above the place they are held by, and the first finger went into it. So far (metres) they stand higher in the fist.
const LIFT := {"vk-but_kiem": 0.043, "vk-kiem_mau": 0.034, "vk-nanh_song": 0.029, "vk-kiem_linh": 0.017, "vk-kiem_dot": 0.015, "vk-giu_thanh": 0.014, "vk-vo_danh": 0.013, "vk-long_qua": 0.012, "vk-kiem_cong": 0.012, "vk-dao_san": 0.019, "vk-dao_vang": 0.012, "vk-dao_suong": 0.011, "vk-dai_da": 0.015, "vk-dai_lua": 0.011, "vk-dai_kiem": 0.010}
static func held(id: String) -> Transform3D: return Transform3D(FIST, Vector3(0, 0, LIFT.get(id, 0.0)))

static func fit(a: Actor, ids: Array, forge := 1) -> void:
	for id in ids: if String(id).begins_with("vk-"): arm(a, id, forge)
	for id in ids: if String(id).begins_with("tb-"): put(a, id, forge)

## His own sword, asleep in its sheath: at the left hip, the hilt before him, the tip behind; short enough to be in nobody's way.
const HIP := Transform3D(Basis(Vector3(-0.09, -0.22, 0.97), Vector3(0.09, -0.97, -0.22), Vector3(0.99, 0.06, 0.08)), Vector3(0.212, 0.045, 0.10))
static func own(a: Actor, there: bool) -> void:
	if there != a.hung.has("ngu"): a.hang("ngu", "hips", Thing.make("vp-kiem_ngu") if there else null, Transform3D(HIP.basis.orthonormalized(), HIP.origin))

static func kind_of(id: String) -> String: return Thing.read(id).meta.get("kind", "thuong") if id != "" else "tay"
static func place_of(id: String) -> String: return "vk" if id.begins_with("vk-") else String(Thing.read(id).meta.get("slot", ""))

## The weapon in his fist. Knives come in pairs, a bow lies in the left hand.
static func arm(a: Actor, id: String, forge := 1) -> Thing:
	a.hang("vk", "", null); a.hang("vk2", "", null); a.hang("bell", "", null); a.set_meta("weapon", id); a.set_meta("away", false); a.take_stance(STANCES.get(kind_of(id), ""))
	if a.hung.has("khien"): put(a, a.get_meta("khien"), int(a.get_meta("khien_forge", 1)))
	if id == "": return null
	var k := kind_of(id); var t := Thing.make(id, forge)
	if k == "cung": a.hang("vk", "itemL", t, held(id)); t.add_child(BowString.new().of(a, t))
	else: a.hang("vk", "itemR", t, held(id))
	if k == "dao": a.hang("vk2", "itemL", Thing.make(id, forge), held(id))
	for q in ["vk", "vk2"]: if a.hung.has(q): var h: Thing = a.hung[q].get_child(0); h.add_child(OffGround.new().of(a, h))
	return t

static func put(a: Actor, id: String, forge := 1) -> void:
	var p := place_of(id)
	if p == "khien":
		a.set_meta("khien", id); a.set_meta("khien_forge", forge); var t := Thing.make(id, forge)
		if a.get_meta("away", false) or kind_of(a.get_meta("weapon", "")) in TWO + ["dao"]: a.hang("khien", "chest", t, Transform3D(Basis(Vector3.UP, PI) * Basis(Vector3.BACK, 0.22), Vector3(0.0, -0.02, -0.255)))      # over the cloak
		else:                                                                          # strapped across the forearm, upright while he stands on guard (fight.py)
			var q: Array = a.body.meta.shield; a.hang("khien", "foreL", t, Transform3D(Basis(Vector3(q[0], q[1], q[2]), Vector3(q[3], q[4], q[5]), Vector3(q[6], q[7], q[8])), Vector3(q[9], q[10], q[11])))
	elif p == "phu": a.hang("phu", "hips", Thing.make(id, forge), Transform3D(Basis(Vector3.UP, 0.62), Vector3(0.118, 0.075, 0.150)))
	else: a.dress(p, id, forge)

static func off(a: Actor, p: String) -> void:
	if p == "vk": arm(a, "")
	elif p in ["khien", "phu"]: a.hang(p, "", null)
	else: a.dress(p, "")

## A thing he holds only for a moment in the hand that is free: the bell when he carries no shaft to strike the ground with, a bottle.
static func lend(a: Actor, id: String) -> void:
	var k := kind_of(a.get_meta("weapon", "")); var right := id == "vp-chuong_tay" and k in ["cung", "tay"]; a.hang("bell", "", null)
	for q in ["vk", "vk2"]: if a.hung.has(q): a.hung[q].visible = id == "" or a.get_meta("away", false) or not (q == "vk2" or (k == "cung" and not right))
	if id != "": a.hang("bell", "itemR" if right else "itemL", Thing.make(id, 1), Transform3D(FIST, Vector3.ZERO))
