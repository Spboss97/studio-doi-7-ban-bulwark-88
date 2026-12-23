"""The shift that works by itself on the PC: no net, no manager. It takes the jobs of viec-ca-truc.json one after the other and keeps what is done, so it goes on
where it stopped after a power cut. The writer (a language model on the graphics card) writes, the testers (Godot without a window) play all maps with ever new lots.
python ca-truc.py lam [seconds] | nghi (rest: everybody lays down the work) | tiep (go on) | dung (stop) | xem (how far they are) | mot JOB KEY (one piece of writing, shown)
What comes out: ca-truc/BAO-CAO.md (for people), ca-truc/loi-thoai, ca-truc/chieu, ca-truc/loi.txt. Nothing of it enters the game before the manager has read it."""
import ctypes, difflib, hashlib, json, os, random, re, socket, subprocess, sys, threading, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); from lam_map import GODOT, ROOT, WIN; from de_bai import briefs
CA = ROOT / "ca-truc"; BOOK = CA / "so.json"; REST = CA / "NGHI"; STOP = CA / "DUNG"; LIST = Path(__file__).resolve().parent / "viec-ca-truc.json"; PORT = 8124; MODEL = r"C:\Users\PC\Doi7-Studio-19\models\Qwen3.5-9B-Q4_K_M.gguf"; lock = threading.RLock(); INF_ = float('inf')
LOW = dict(creationflags=0x4000 | 0x08000000) if WIN else {}      # below normal, no window: whoever sits at the PC comes first
B = briefs(); KEYS = [b["key"] for b in B.values()]; now = {"writer": "", "tests": 0, "hold": ""}


# ---------------------------------------------------------------- the book: what is done
def read(p, other):
    try: return json.loads(Path(p).read_text(encoding="utf8"))
    except (OSError, ValueError): return other
def save(p, d): p = Path(p); p.parent.mkdir(parents=True, exist_ok=True); t = p.with_suffix(".tam"); t.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf8"); os.replace(t, p)
book = read(BOOK, {}); [book.setdefault(k, v) for k, v in (("tests", {}), ("faults", []), ("tried", {}), ("fps", {}), ("since", time.strftime("%d/%m %H:%M")), ("hours", 0.0))]
def note(text):
    CA.mkdir(exist_ok=True)
    with lock, open(CA / "nhat-ky.txt", "a", encoding="utf8") as f: f.write(time.strftime("%d/%m %H:%M:%S  ") + text + "\n")
def version(): return hashlib.sha256((ROOT / "TEP.txt").read_bytes()).hexdigest()[:10]


# ---------------------------------------------------------------- when to hold still
def away():      # seconds since somebody touched mouse or keys
    if not WIN: return 9999
    class L(ctypes.Structure): _fields_ = [("n", ctypes.c_uint), ("t", ctypes.c_uint)]
    l = L(8, 0); ctypes.windll.user32.GetLastInputInfo(ctypes.byref(l)); return ((ctypes.windll.kernel32.GetTickCount() - l.t) & 0xffffffff) / 1000
def playing():      # the game is open: all power to the player
    if not WIN: return False
    if time.time() - playing.at > 15: playing.at = time.time(); playing.yes = "Avalon.exe" in subprocess.run(["tasklist", "/FI", "IMAGENAME eq Avalon.exe", "/NH"], capture_output=True, text=True, errors="replace", **LOW).stdout
    return playing.yes
playing.at = 0; playing.yes = False
def hold():      # why nobody may work now, "" when they may. A rest that was forgotten ends after 45 minutes
    if STOP.exists(): return "dừng"
    try:
        if time.time() - REST.stat().st_mtime < 2700: return "quản lý bảo nghỉ"
    except OSError: pass
    return "đang có người chơi game" if playing() else ""
def may():
    while (h := hold()) and h != "dừng": now["hold"] = h; time.sleep(3)
    now["hold"] = h; return not h


# ---------------------------------------------------------------- the writer
srv = {"p": None}
def server(on):
    if on and srv["p"] and srv["p"].poll() is None: return True
    if srv["p"]: srv["p"].terminate(); srv["p"].wait(20); srv["p"] = None
    if not on: return False
    try:      # one that a power cut or a closed window left behind: only our own, by its number, and only if it still is that program
        old = (CA / "llama.pid").read_text().strip()
        if "llama-server" in subprocess.run(["tasklist", "/FI", f"PID eq {int(old)}", "/NH"], capture_output=True, text=True, errors="replace", **LOW).stdout: subprocess.run(["taskkill", "/PID", old, "/F"], capture_output=True, **LOW); time.sleep(2)
    except (OSError, ValueError): pass
    exe = next(Path(r"C:\Users\PC\Doi7-Studio-19\app\runtime\vulkan").rglob("llama-server.exe")); model = os.environ.get("TRUC_MODEL", MODEL); log = open(CA / "llama.log", "w")
    srv["p"] = subprocess.Popen([str(exe), "-m", model, "--port", str(PORT), "--host", "127.0.0.1", "-c", "24576", "-ngl", "99", "-np", "3"], stdout=log, stderr=log, **LOW); (CA / "llama.pid").write_text(str(srv["p"].pid))
    for _ in range(120):
        try: urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=2); return True
        except Exception:
            if srv["p"].poll() is not None: break
            time.sleep(1)
    note("máy chủ của người viết không chạy được, xem ca-truc/llama.log"); return False
def ask(msgs, schema, seed, heat=.7):
    body = {"messages": msgs, "temperature": heat, "top_p": .9, "seed": seed, "max_tokens": 1600, "response_format": {"type": "json_schema", "json_schema": {"name": "x", "schema": schema}}, "chat_template_kwargs": {"enable_thinking": False}}
    q = urllib.request.Request(f"http://127.0.0.1:{PORT}/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"}); return json.loads(json.loads(urllib.request.urlopen(q, timeout=240).read())["choices"][0]["message"]["content"])
obj = lambda **p: {"type": "object", "properties": p, "required": list(p), "additionalProperties": False}; words_ = lambda lo, hi: {"type": "string", "minLength": lo, "maxLength": hi}

# --- is it Vietnamese? every syllable is taken apart: beginning, middle, end
MARKS = str.maketrans("àáảãạằắẳẵặầấẩẫậèéẻẽẹềếểễệìíỉĩịòóỏõọồốổỗộờớởỡợùúủũụừứửữựỳýỷỹỵ", "aaaaaăăăăăâââââeeeeeêêêêêiiiiioooooôôôôôơơơơơuuuuuưưưưưyyyyy")
SYL = re.compile(r"^(ngh|ng|gh|gi|qu|kh|nh|ph|th|tr|ch|b|c|d|đ|g|h|k|l|m|n|p|r|s|t|v|x)?(uyê|uya|oai|oay|oeo|uây|uôi|uyu|ươi|ươu|iêu|yêu|oă|oa|oe|uâ|uê|uơ|uy|uô|ươ|iê|yê|ia|ưa|ua|ai|ao|au|ay|âu|ây|eo|êu|iu|oi|ôi|ơi|ui|ưi|ưu|i|e|ê|a|ă|â|o|ô|ơ|u|ư|y|oo)(ng|nh|ch|c|m|n|p|t)?$")
NAMES = set("cai elen bram odo maud gunnar anselm pip edric avalon camlann".split())
def foreign(t): return [w for w in re.findall(r"[^\W\d_]+", t.lower()) if w not in NAMES and not SYL.match(w.translate(MARKS))]
def alike(t, others): return next((o for o in others if difflib.SequenceMatcher(None, t.lower(), o.lower()).ratio() > .72), None)

THING = dict(tent="lều vải", round_tent="lều tròn", stall="sạp hàng", forge="lò rèn", campfire="đống lửa trại", bench="ghế gỗ", crates="thùng gỗ", barrels="thùng rượu", ghost_lantern="đèn ma", lantern="đèn lồng", boat="thuyền", wreck="xác thuyền", willow="cây liễu", dead_tree="cây chết", oak="cây sồi", hollow_oak="sồi rỗng", apple_tree="cây táo", silver_tree="cây bạc", pine="cây thông", yew="cây thủy tùng", ash_tree="cây tro",
 house="nhà", burnt_house="nhà cháy", well="giếng", windmill="cối xay gió", haystack="đống rơm", scarecrow="bù nhìn", cart="xe thồ", grave="nấm mộ", chest="rương", standing_stone="cột đá", mushrooms="nấm", altar="bàn thờ", skull_pile="đống sọ", net_rack="giàn lưới", mine_gate="cửa mỏ", mine_cart="xe goòng", rail="đường ray", ore="quặng", crane="cần trục", chapel="nhà nguyện", bell_tower="tháp chuông", abbey_wall="tường tu viện", candles="nến", statue="tượng đá", crypt="hầm mộ",
 dock="cầu tàu", ship="tàu", lighthouse="hải đăng", stilt_hut="nhà sàn", castle_wall="tường thành", tower="tháp canh", weapon_rack="giá vũ khí", dummy="hình nhân tập", sword_grave="mộ kiếm", horse_bones="xương ngựa", cairn="ụ đá", ice_spikes="cột băng", crystal="pha lê", basalt="cột đá đen", obsidian="đá vỏ chai", vent="khe khói", dragon_bones="xương rồng", white_tower="tháp trắng", column="cột đá", arch="cổng vòm", throne="ngai vàng", swan="thiên nga", banner="cờ", sign="biển chỉ đường")
FAM = dict(soi="sói xám", linh_khien="lính cầm khiên", cung_gai="cung thủ bắn gai", hon_lanh="hồn ma lạnh", tu_si_suong="tu sĩ sương", qua_sat="quạ mỏ sắt", linh_xuong="lính xương", coc_dam="cóc đầm lầy", doi_do="dơi đỏ", ky_si="kỵ sĩ lưu đày", dom_lua="đốm lửa ma", nhen_dem="nhện dệt đêm")
CLAN = ["Rừng Thẳm", "Thiết Giáp", "Băng Lam", "Tro Đỏ", "Dạ Tinh", "Hoàng Kim", "Huyết Nguyệt", "Gió Lốc", "Độc Nha", "Sấm Tím", "Vương Miện"]
LAND = ["Làng Tro: bè lũ Quạ đốt làng đúng đêm hồi chuông thứ nhất im bặt", "Rừng Hươu Trắng: rừng sồi vàng, con hươu trắng đã hóa quái giữ mộ", "Đầm Sương: đầm lầy sương mù, đèn ma gọi tên người", "Mỏ Đồng Đỏ: đường hầm sập, thợ mỏ mắc kẹt", "Tu Viện Câm: chín năm không một lời cầu kinh", "Bến Đò Đen: bến cảng mưa đêm, lão lái đò mất bóng", "Thành Đổ: tòa thành thua trận, người lính cuối cùng còn canh gác", "Đồng Băng Camlann: chiến trường cũ vùi dưới tuyết, hồn lính còn đứng gác", "Núi Lửa Ngủ: núi đang thức dậy, dung nham chảy", "Đảo Avalon: hòn đảo bạc của các vị vua đã khuất, nơi Elen chờ"]
MAIN = [("bram", "Trưởng làng Bram, già, thương Cai như cháu", "ta", "cháu", "cháu", "ông"), ("odo", "Thợ săn Odo, trầm lặng, thuộc rừng", "tôi", "cậu", "tôi", "bác"), ("maud", "Bà góa Maud, hiền, hay lo", "già", "con", "con", "bà"), ("gunnar", "Thợ mỏ Gunnar, thô mộc, thẳng tính", "tôi", "cậu", "tôi", "bác"), ("anselm", "Thầy dòng câm Anselm, chỉ viết lên bảng đá, câu nào cũng ngắn", "tôi", "anh", "tôi", "thầy"),
 ("pip", "Cậu bé lái đò Pip, lanh lợi, sợ bóng tối", "em", "anh", "anh", "em"), ("edric", "Lão binh Edric, giữ lời thề", "ta", "ngươi", "tôi", "ông"), ("linh_ma", "Người lính ma, buồn, nhớ trận cũ", "ta", "ngươi", "tôi", "ông"), ("hien_gia", "Hiền giả mù, nói ít mà sâu", "ta", "cậu", "tôi", "ngài"), ("elen", "Elen, em gái của Cai", "em", "anh", "anh", "em")]
SIDE = dict(lai_buon=("Lái buôn, dẻo miệng, tốt bụng", "tôi", "cậu", "tôi", "bác"), tho_ren=("Thợ rèn, bận tay, nói cộc", "tôi", "cậu", "tôi", "bác"), dan_0=("Người đàn bà trong làng, mất chồng", "tôi", "cậu", "tôi", "chị"), dan_1=("Người nông dân, mất hết của", "tôi", "cậu", "tôi", "bác"), dan_2=("Bà cụ, thấy nhiều chuyện", "ta", "cháu", "cháu", "bà"))
AGES = dict(gia=("ta", "cháu", "cháu", dict(nam="ông", nu="bà")), tre_con=("em", "anh", "anh", dict(nam="em", nu="em")), trung_nien=("tôi", "cậu", "tôi", dict(nam="bác", nu="bác")), thanh_nien=("tôi", "cậu", "tôi", dict(nam="anh", nu="chị")))
WHO_HE_IS = "Cai là một chàng trai lạ mang thương, mất trí nhớ, không biết mình là ai, vừa đánh quái cứu người vừa đi tìm lại ký ức. Không ai ở đây biết anh là ai, không ai được nói về quá khứ hay người thân của anh."      # he remembers at the end of the ninth chapter (COT-TRUYEN-MO-DAU.md)
TELLS = re.compile(r"\bElen\b|(em gái|anh trai|cha|bố|mẹ|gia đình|em) (của )?(cậu|cháu|ngươi|con|anh)\b|\bcậu (là|từng là) (con|anh|chuông sư)", re.I)
ABOUT = ["một chuyện mình thấy đêm qua ở đây", "một người quen bị quái hại", "một vật ở đây", "người thân mình đang chờ", "tiếng động mình nghe trong đêm", "con đường phía trước, chỗ nào nguy hiểm", "một cô bé áo trắng đi qua, không để lại dấu chân: lúc nào, dáng vẻ ra sao", "ngày hồi chuông im, mình đang làm gì", "miếng ăn và cái lạnh hôm nay", "việc mình hối hận nhất", "một lời đồn quanh đây mà mình không tin", "một món đồ cũ mình giữ bên người", "việc mình làm mỗi sáng", "một lời khuyên về cách đánh hoặc cách chạy"]

def cast_of(key):      # who can be spoken to on this map: the one of the land, the merchant, the smith, villagers, and the new one made for this map
    b = next(q for q in B.values() if q["key"] == key); p = read(ROOT / "maps" / f"{key}.json", {}); m = MAIN[b["land"] - 1]; stands = {t[2] for t in p.get("people", [])}; r = {m[0]: m[1:]}
    [r.update({w: SIDE[w]}) for w, k in (("lai_buon", "stall"), ("tho_ren", "forge")) if k in stands]; r.update({w: SIDE[w] for w in ("dan_0", "dan_1", "dan_2")}); n = read(CA / "npc" / f"{key}.json", None)
    if n: a = AGES[n["tuoi"]]; r["moi"] = (f"{n['ten']}, {n['nghe']}. {n['dang']} {n['chuyen']} Việc nhờ Cai: " + (f"diệt {n['can']['so']} con {FAM[n['can']['quai']]}" if n["can"]["kieu"] == "diet_quai" else f"tìm {n['can']['vat']}" if n["can"]["kieu"] == "tim_do" else f"đưa tin về {n['can']['vat']}"), a[0], a[1], a[2], a[3][n["phai"]])
    return b, p, r
def talks(): return [f"{k}.{w}" for k in KEYS if (ROOT / "maps" / f"{k}.json").exists() for w in list(cast_of(k)[2]) + ([] if (CA / "npc" / f"{k}.json").exists() else ["moi"])]
def lines_task(key):
    k, who = key.split("."); b, p, cast = cast_of(k); a = cast[who]; sky = read(ROOT / "maps" / "troi.json", {}).get(k, {}); q = read(ROOT / "maps" / "quai.json", {})["vung"][str(b["land"])]; r = random.Random(key)
    seen = [THING[t] for t in dict.fromkeys(t[0] for t in p.get("things", [])) if t in THING]; r.shuffle(seen); foes = [FAM[f] for f in q["loai"]]; r.shuffle(foes); seen = (seen + ["con đường", "ngọn đèn", "mái nhà"])[:3]
    about = [f"{foes[0]}: nó hại người thế nào, tránh ra sao", f"{foes[1]}: nghe hay thấy gì thì biết nó tới gần", *[f"{t}: chuyện gắn với nó" for t in seen], *r.sample(ABOUT[3:], 5)]; r.shuffle(about)
    sys_ = f"""Bạn viết lời thoại tiếng Việt cho game nhập vai trung cổ, buồn, đẹp và kiệm lời. {WHO_HE_IS if b['land'] < 10 else 'Cai là chuông sư trẻ mang thương, vừa nhớ lại mình là ai, đi tìm em gái Elen.'} Mười hồi chuông đã im, quái vật tràn ra.
Mỗi lần Cai lại gần, người ở đây nói đúng một câu. Viết 10 câu như vậy cho một người, mỗi câu theo một đề tài đã cho, đúng thứ tự.
- Người nói tự xưng "{a[1]}", gọi Cai là "{a[2]}". Không câu nào là lời của Cai.
- Mỗi câu đứng một mình vẫn hiểu được, nói một điều cụ thể: ai, vật gì, lúc nào, làm gì. Đọc lên phải giống người Việt nói chuyện thật, không giống văn dịch.
- 8 đến 22 tiếng một câu. Không từ hiện đại, không ngoặc kép, không tên mới, không nói chung chung, không mở đầu các câu giống nhau.
Câu hay:
Qua cầu cẩn thận, con ạ. Đầm Sương đã nuốt những đôi ủng tốt hơn đôi của con nhiều.
Thuyền của tôi chìm rồi, cả lưới cũng mất.
Đêm nào mấy ngọn đèn cũng gọi tên tôi, nhưng tôi không đi theo.
Giếng này còn nước, nhưng múc lên toàn mùi khói.
Nhện dệt đêm chỉ bắt kẻ đứng yên. Cứ bước đều, đừng ngoái lại.
Câu dở, đừng viết kiểu này:
Đừng nhìn vào đèn lồng, nó làm cho mồ hôi lạnh.
Cây chết giữ tay người đi qua bằng nỗi đau của bóng tối."""
    text = f"Nơi này: {b['name']}, thuộc {LAND[b['land'] - 1]}.\nCảnh: {sky.get('y', '')}\n" + ("Trùm của vùng đang chờ ngay phía trước.\n" if b["stage"] == 10 else "") + f"Người nói: {a[0]}.\nĐề tài của 10 câu:\n" + "\n".join(f"{i + 1}. {t}" for i, t in enumerate(about))
    schema = obj(loi={"type": "array", "minItems": 10, "maxItems": 10, "items": words_(18, 150)}); return [{"role": "system", "content": sys_}, {"role": "user", "content": text}], schema, dict(a=a, name=a[0].split(",")[0].split()[-1].lower(), about=about, who=a[0], land=b["land"])
MODERN = re.compile(r"điện thoại|máy tính|năng lượng|hệ thống|nhiệm vụ|kỹ năng|cấp độ|trò chơi|người chơi|\bphút\b|ki-lô|công nghệ|nền tảng|còi xe|nắp chai|bê tông|\bmap\b|nhân vật|\bnpc\b", re.I)
said = {}      # every line that is kept, so that no two people say the same
def line_fault(t, c, near):      # what is wrong with one line, "" when nothing
    me, you = c["a"][1:3]; k = len(t.split()); f = [w for w in foreign(t) if w != c["name"]]; low = t.lower()
    if f: return "có chữ không phải tiếng Việt: " + ", ".join(f[:4])
    if k < 6 or k > 26: return f"{k} tiếng, cần 8 đến 22"
    if c.get("land", 10) < 10 and TELLS.search(t): return "nói về quá khứ hoặc người thân của Cai: " + TELLS.search(t)[0] + ". Cai mất trí nhớ, không ai biết anh là ai"
    if MODERN.search(t): return "có từ hiện đại hoặc từ của trò chơi: " + MODERN.search(t)[0]
    if not re.search(r"[.!?…]$", t.strip()): return "thiếu dấu câu ở cuối"
    if re.search(r"[\"“”\[\]{}<>*#_/:]", t): return "có ký hiệu lạ"
    if me != you and re.match(rf"{you} (nghe|thấy|nhớ|từng|mất|sợ) ", low) and "?" not in t and not re.search(r"\b(không|chưa|chứ|à|nhé|thì)\b", low): return f"người nói tự xưng \"{me}\", còn \"{you}\" là Cai"
    hit = [w for w in {"cậu", "cháu", "ngươi", "tôi", "em", "anh"} - {me, you} if re.search(rf"(?:^|[.,!?] ){w}[ ,.!?]", low)]
    if hit and not re.search(rf"\b({me}|{you})\b", low): return f"xưng hô sai \"{hit[0]}\": người nói xưng \"{me}\", gọi \"{you}\""
    w = set(re.findall(r"\w+", low)); a = alike(t, [o for o, ow in near if len(w & ow) > .45 * min(len(w), len(ow))]); return f"gần giống câu đã có \"{a}\"" if a else ""
def lines_faults(key, d, c):
    out = []; near = [q for f, ls in list(said.items()) if f != key for q in ls]
    for i, t in enumerate(d["loi"]):
        e = line_fault(t, c, near + [(o, set(re.findall(r"\w+", o.lower()))) for o in d["loi"][:i]])
        if e: out.append(f"Câu {i + 1} \"{t}\": {e}. Đề tài: {c['about'][i]}")
    head = [" ".join(t.lower().split()[:2]) for t in d["loi"]]; twice = {h for h in head if head.count(h) > 2}
    if twice: out.append("quá nhiều câu mở đầu giống nhau: " + ", ".join(twice)); return out
    return out
def marks(l, c):      # a second pair of eyes: marks for every line
    sys_ = """Bạn là biên tập viên tiếng Việt rất khó tính của một tựa game. Cho điểm từng câu thoại, 1 đến 10.
9-10: nghĩa rõ, có hình ảnh riêng, đọc lên đúng như người Việt nói. 7-8: tốt, còn hơi thường. 5-6: hiểu được nhưng sượng hoặc chung chung. 1-4: vô nghĩa, sai lẽ thường, như văn dịch, lẫn người nói với người nghe.
Phần lớn câu chỉ đáng 4 đến 7. Đừng nương tay."""
    r = ask([{"role": "system", "content": sys_}, {"role": "user", "content": f"Người nói: {c['who']}. Tự xưng \"{c['a'][1]}\", gọi người nghe là \"{c['a'][2]}\".\n" + "\n".join(f"{i + 1}. {t}" for i, t in enumerate(l))}], obj(diem={"type": "array", "minItems": len(l), "maxItems": len(l), "items": {"type": "integer", "minimum": 1, "maximum": 10}}), 5, .1)["diem"]; return r
def write_lines(key):      # several drafts; for each subject the line with the highest mark stays
    msgs, schema, c = lines_task(key); best = [None] * 10
    for i in range(5):
        if hold(): return None
        try: d = ask(msgs, schema, random.randrange(1 << 30), .7 + .06 * i)["loi"]; near = [q for f, ls in list(said.items()) if f != key for q in ls] + [(b[1], set(re.findall(r"\w+", b[1].lower()))) for b in best if b]; m = marks(d, c)
        except (OSError, ValueError, KeyError) as e: note(f"loi-thoai {key}: {e!r}"); return None
        for k, t in enumerate(d):
            others = near + [(o, set(re.findall(r"\w+", o.lower()))) for q, o in enumerate(d) if q < k]
            if best[k]: others = [o for o in others if o[0] != best[k][1]]
            if (best[k] is None or m[k] > best[k][0]) and not line_fault(t, c, others): best[k] = (m[k], t)
        if i >= 2 and all(b and b[0] >= 7 for b in best): break
    with lock: book["tried"][f"loi-thoai/{key}"] = book["tried"].get(f"loi-thoai/{key}", 0) + 1
    good = [b for b in best if b and b[0] >= 5]; heads = {}
    if len(good) < 8: save(CA / "loi-thoai" / "chua-dat" / f"{key}.json", {"loi": [b[1] if b else "" for b in best], "diem": [b[0] if b else 0 for b in best]}); return False
    save(CA / "loi-thoai" / f"{key}.json", {"loi": [b[1] for b in good], "diem": [b[0] for b in good], "nguoi": c["who"], "vong": i + 1, "duyet": ""}); keep("loi-thoai", key); return True

# --- a skill of its own for each of the 132 creatures, put together from what the game can already show
HOW = dict(rush="lao thẳng", rend="cào xé trước mặt", leap="nhảy bổ", shield="húc khiên", charge="xông tới theo đường thẳng", bash="nện đất gần", double="hai mũi tên", kite="lùi lại rồi bắn", pierce="mũi tên xuyên", blink="biến ra sau lưng", drain="hút máu gần", chill="vòng băng làm chậm", mend="hồi máu cho bạn", curse="vùng nguyền", thorns="gai mọc dưới chân", swoop="bổ nhào từ trên", talons="ba nhát vuốt", twice="hai nhát chém", cleave="chém rộng", venom="vũng độc", spit="phun độc xa", mire="bùn làm chậm", sonic="tiếng thét hình quạt", lance="đâm thương dài",
 fire="cầu lửa", spiral="lửa xoáy nhiều hướng", ember="tàn lửa rơi", web="lưới tơ", snare="bẫy tơ", howl="hú, gọi đàn", bulwark="dựng tường khiên", rain="mưa tên", shade="bóng đánh hai phía", wisp="hồn lửa đuổi theo", feather="mưa lông vũ", scythe="lưỡi hái quét", geyser="cột nước độc", hunger="vòng hút máu", trample="giẫm đạp theo đường", flare="nổ lửa quanh mình", cocoon="kén tơ trói", fan="bốn mũi tên xòe quạt")
SK = dict(soi=["rush", "rend", "leap", "howl"], linh_khien=["shield", "charge", "bash", "bulwark"], cung_gai=["double", "kite", "pierce", "rain", "fan"], hon_lanh=["blink", "drain", "chill", "shade"], tu_si_suong=["mend", "curse", "thorns", "wisp"], qua_sat=["swoop", "rush", "talons", "feather"], linh_xuong=["twice", "bash", "cleave", "scythe"], coc_dam=["venom", "spit", "mire", "geyser"], doi_do=["drain", "leap", "sonic", "hunger"], ky_si=["charge", "lance", "cleave", "trample"], dom_lua=["fire", "spiral", "ember", "flare"], nhen_dem=["web", "venom", "snare", "cocoon"])
MOVES = {"rush", "leap", "charge", "swoop", "trample", "blink", "shade", "kite", "feather"}; HARD = {"rain", "scythe", "geyser", "trample", "flare", "spiral", "hunger", "meteor", "wisp"}
TEMPER = ["rừng, gai, sống dai", "giáp nặng, chậm, lì đòn", "băng, làm chậm", "lửa, tàn tro, liều lĩnh", "bóng đêm, đánh lén", "vàng, kiêu hãnh, đánh có nhịp", "máu, càng đau càng hung", "gió, nhanh, đổi chỗ liên tục", "độc, ăn mòn dần", "sấm, dồn dập", "vua chúa, uy nghi, đòn lớn"]
SKILLS_ = [f"{k}-{c:02}" for c in range(11) for k in FAM]
def skill_task(key):
    k, c = key.rsplit("-", 1); c = int(c); also = {0: ["thorns", "mend"], 1: ["bulwark", "shield"], 2: ["chill"], 3: ["fire", "ember", "flare"], 4: ["shade", "blink"], 5: ["lance", "cleave"], 6: ["drain", "hunger"], 7: ["rush", "feather"], 8: ["venom", "spit"], 9: ["sonic", "spiral"], 10: ["rain", "scythe"]}[c]; may_ = list(dict.fromkeys(SK[k] + also))
    sys_ = """Bạn thiết kế chiêu riêng cho từng loài quái trong một game nhập vai hành động nhìn từ trên xuống. Mỗi chiêu ghép từ 2 hoặc 3 bước có sẵn trong game, tung nối nhau.
Luật:
- Người chơi phải đọc được và né được: bước sau cách bước trước ít nhất 0,3 giây, cả chiêu không quá 1,6 giây.
- Bước đầu là một bước của chính loài đó. Các bước phải hợp nhau: lao tới rồi chém, làm chậm rồi giáng đòn, nổ giữa rồi khép hai bên.
- lech là góc lệch so với người chơi, tính bằng độ; dùng hai góc đối nhau để khép đường chạy, 0 là nhắm thẳng.
- ten: tên chiêu tiếng Việt, 2 đến 5 tiếng, gợi hình, không trùng tên khác. ta: một câu tiếng Việt cho người chơi biết chiêu này làm gì và né thế nào."""
    text = f"Loài: {FAM[k]}. Phe {CLAN[c]}: {TEMPER[c]}.\nBước được dùng:\n" + "\n".join(f"- {s}: {HOW[s]}" for s in may_) + f"\nBước đầu phải là một trong: {', '.join(SK[k])}."
    schema = obj(ten=words_(5, 34), ta=words_(30, 150), khi={"enum": ["gan", "xa", "mau_thap"]}, buoc={"type": "array", "minItems": 2, "maxItems": 3, "items": obj(chieu={"enum": may_}, tre={"type": "number", "minimum": 0, "maximum": 1.6}, lech={"enum": [-60, -40, -20, 0, 20, 40, 60]})}); return [{"role": "system", "content": sys_}, {"role": "user", "content": text}], schema, dict(kind=k)
def skill_faults(key, d, c):
    out = []; old = {f.stem: read(f, {}) for f in (CA / "chieu").glob("*.json") if f.stem != key}; s = d["buoc"]; t = [q["tre"] for q in s]; sig = lambda x: tuple((q["chieu"], q["lech"]) for q in x["buoc"])
    if s[0]["chieu"] not in SK[c["kind"]]: out.append(f"bước đầu {s[0]['chieu']} không phải của loài này")
    if t[0] != 0: out.append("bước đầu phải có tre = 0")
    if any(b - a < .3 for a, b in zip(t, t[1:])): out.append("các bước phải cách nhau ít nhất 0.3 giây và theo thứ tự thời gian")
    if t[-1] > 1.6: out.append("cả chiêu quá 1.6 giây")
    if sum(q["chieu"] in MOVES for q in s) > 1: out.append("chỉ được một bước làm con quái di chuyển (" + ", ".join(sorted(MOVES)) + ")")
    if sum(q["chieu"] in HARD for q in s) > 1: out.append("chỉ được một bước mạnh (" + ", ".join(sorted(HARD)) + ")")
    if len({(q["chieu"], q["lech"]) for q in s}) < len(s): out.append("hai bước y hệt nhau")
    if any(sig(o) == sig(d) for o in old.values() if o): out.append("trùng cách ghép với loài khác: đổi bước hoặc góc")
    if any(o.get("ten", "").lower() == d["ten"].lower() for o in old.values()): out.append(f"tên {d['ten']} đã có")
    if not 2 <= len(d["ten"].split()) <= 5: out.append("tên phải 2 đến 5 tiếng")
    for f in (d["ten"], d["ta"]):
        if foreign(f): out.append(f"\"{f}\": có chữ không phải tiếng Việt: {', '.join(foreign(f)[:4])}")
    if re.search(r"\b(" + "|".join(HOW) + r")\b", d["ta"]): out.append("câu tả không được dùng mã của bước")
    return out

# --- somebody new for every map: who they are, what they want of the hero, where they stand
FOLK_NAMES = "Aldous Alys Anwen Bera Berta Bryn Cadoc Cerys Conn Dagna Dewi Drustan Eda Edwin Egil Elwyn Emrys Enid Erla Esme Ewan Faye Finn Freya Gareth Gisla Greta Gwen Hagen Halla Hilda Hugo Idris Ingrid Iona Isolde Ivar Joss Kari Keir Kendra Lars Leif Liv Lowri Mabon Maren Marta Merrin Mira Morag Nesta Nia Nils Olwen Orin Osric Oswin Perrin Petra Quill Ragna Rhosyn Rolf Rowan Runa Sable Selma Sigrun Silas Sindri Solveig Sten Sunniva Tamsin Tegan Thora Tilda Torben Tove Ulric Una Vera Vidar Wendel Wilma Wulf Yngvar Yrsa Ysolt Alaric Beric Cuthbert Dunstan Elspeth Fenwick Godric Hester Ida Jorund Kerrin Linnea Magda Nerys Oda Pell Rikke Sorrel Tyra Vigdis Wynn Asta Bodil Corwin Dagmar".split()
HOLD = dict(den_long="đèn lồng", gay="gậy", gio="giỏ mây", luoi="lưới cá", cuoc="cuốc", xeng="xẻng", sach="sách", nen="nến", dan="đàn", chuong="chuông nhỏ", bua="búa", noi="nồi canh", hoa="bó hoa", bup_be="búp bê vải", mai_cheo="mái chèo", cung="cung cũ", khong="tay không"); COLS = dict(tro="xám tro", nau="nâu đất", reu="xanh rêu", lam="xanh lam", do="đỏ sẫm", vang="vàng rơm", trang="trắng ngà", den="đen than", tim="tím", dong="đỏ đồng")
def folk_task(key):
    b = next(q for q in B.values() if q["key"] == key); p = read(ROOT / "maps" / f"{key}.json", {}); sky = read(ROOT / "maps" / "troi.json", {}).get(key, {}); q = read(ROOT / "maps" / "quai.json", {})["vung"][str(b["land"])]; seen = [t for t in dict.fromkeys(t[0] for t in p.get("things", [])) if t in THING and t not in ("rail", "banner", "ice_spikes", "vent", "basalt")][:14]; i = KEYS.index(key); names = random.Random(5).sample(sorted(set(FOLK_NAMES)), len(set(FOLK_NAMES)))[i:]
    old = [read(f, {}) for f in (CA / "npc").glob(f"{key[:3]}-*.json") if f.stem != key]; sys_ = """Bạn tạo nhân vật phụ cho game nhập vai trung cổ, buồn và đẹp. Mỗi map một người mới, không ai giống ai: khác tuổi, khác nghề, khác nỗi niềm. Người ấy phải thuộc về đúng nơi đó: nghề và quần áo hợp cảnh. Cai mất trí nhớ: người này không biết Cai là ai, không nhắc tới Elen hay người thân của Cai.
- nghe: nghề hoặc hoàn cảnh, 2 đến 6 tiếng. dang: một câu tả hình dáng, quần áo, một nét khó quên. chuyen: một câu kể vì sao họ ở lại đây.
- can: việc họ nhờ Cai, làm được ngay trên map này. xong: câu họ nói khi việc đã xong.
- Người già xưng "ta" gọi Cai là "cháu"; trẻ con xưng "em" gọi "anh"; người khác xưng "tôi" gọi "cậu".
Chỉ tiếng Việt, không từ hiện đại, không ngoặc kép."""
    text = f"Tên người này: {names[0]}.\nNơi: {b['name']}, thuộc {LAND[b['land'] - 1]}.\nCảnh: {sky.get('y', '')}\nVật trên map: {', '.join(f'{t} ({THING[t]})' for t in seen)}.\nQuái: {', '.join(f'{k} ({FAM[k]})' for k in q['loai'])}." + ("\nĐã có trong vùng này, đừng làm giống: " + "; ".join(f"{o['nghe']} ({o['tuoi']})" for o in old if o) if old else "")
    schema = obj(nghe=words_(4, 40), tuoi={"enum": ["tre_con", "thanh_nien", "trung_nien", "gia"]}, phai={"enum": ["nam", "nu"]}, dang=words_(30, 170), chuyen=words_(30, 170), cam={"enum": list(HOLD)}, ao={"enum": list(COLS)}, khan={"enum": list(COLS)}, dung_canh={"enum": seen or ["campfire"]}, can=obj(kieu={"enum": ["diet_quai", "tim_do", "dua_tin"]}, quai={"enum": q["loai"]}, so={"type": "integer", "minimum": 3, "maximum": 10}, vat=words_(3, 30)), xong=words_(20, 150)); return [{"role": "system", "content": sys_}, {"role": "user", "content": text}], schema, dict(name=names[0], old=old)
def folk_faults(key, d, c):
    out = []; me, you = {"gia": ("ta", "cháu"), "tre_con": ("em", "anh")}.get(d["tuoi"], ("tôi", "cậu")); said = [t for f in (CA / "npc").glob("*.json") if f.stem != key for t in [read(f, {}).get("xong", "")]]
    for t in [d["xong"]]:
        n = len(t.split())
        if n < 7 or n > 28: out.append(f"\"{t}\": {n} tiếng, cần 8 đến 24")
        if MODERN.search(t): out.append(f"\"{t}\": có từ hiện đại hoặc từ của trò chơi")
        if (a := alike(t, said)): out.append(f"\"{t}\" gần giống \"{a}\"")
        if re.match(rf"{you} (nghe|thấy|nhớ|từng|đã|mất|sợ) ", t.lower()) and "?" not in t: out.append(f"\"{t}\": người nói tự xưng \"{me}\"")
    for t in [d["xong"], d["dang"], d["chuyen"], d["nghe"], d["can"]["vat"]]:
        f = [w for w in foreign(t) if w != c["name"].lower()]
        if f: out.append(f"\"{t}\": có chữ không phải tiếng Việt: {', '.join(f[:4])}")
    if any(o.get("nghe", "").lower() == d["nghe"].lower() for o in c["old"]): out.append(f"nghề {d['nghe']} đã có trong vùng này")
    if sum(o.get("tuoi") == d["tuoi"] and o.get("phai") == d["phai"] for o in c["old"]) >= 3: out.append("vùng này đã có ba người cùng tuổi cùng phái, chọn khác")
    n = d["nghe"].split()
    if len(n) > 7 or n[0].lower() in ("ta", "tôi", "em", "là") or re.search(r"[,.!?]", d["nghe"]): out.append(f"nghe là tên nghề hoặc hoàn cảnh, 2 đến 6 tiếng, ví dụ: người gác giếng, thợ vá lưới. Không phải câu nói: \"{d['nghe']}\"")
    if "_" in d["can"]["vat"]: out.append("vat phải viết bằng tiếng Việt thường, không gạch dưới: " + d["can"]["vat"])
    he, she = r"\b(ông|lão|chàng|cậu bé)\b", r"\b(bà|cô|nàng|cô bé|vợ)\b"
    if re.search(she if d["phai"] == "nam" else he, d["dang"].lower()) and not re.search(he if d["phai"] == "nam" else she, d["dang"].lower()): out.append(f"dang không khớp với phái {d['phai']}")
    if re.match(r"(ta|tôi|em) ", d["dang"].lower()): out.append("dang tả người ấy từ bên ngoài, không phải lời người ấy nói")
    if d["can"]["kieu"] == "diet_quai" and d["can"]["so"] < 3: out.append("số quái cần diệt từ 3 đến 10")
    for w, k in (("búa", "bua"), ("đèn lồng", "den_long"), ("gậy", "gay"), ("giỏ", "gio"), ("mái chèo", "mai_cheo"), ("cuốc", "cuoc"), ("xẻng", "xeng")):
        if re.search(rf"tay (cầm|ôm|xách|chống)[^,.]*{w}", d["dang"].lower()) and d["cam"] != k: out.append(f"dang nói tay cầm {w} nhưng cam là {d['cam']}")
    return out

# --- ideas for the sculptors: one unlike all others for each chapter, one great one for each family of creatures. Four ideas each, the manager picks
IDEA = {**{f"chuong-{i + 1:02}-{k}": ("npc", i) for i in range(10) for k in range(1, 5)}, **{f"{k}-{n}": ("quai", k) for k in FAM for n in range(1, 4)}}
def idea_task(key):
    what, w = IDEA[key]; old = [read(f, {}) for f in (CA / "y-tuong").glob(key.rsplit("-", 1)[0] + "-*.json") if f.stem != key]; no = "\nCác ý đã có, phải khác hẳn: " + "; ".join(f"{o['ten']}: {o['y']}" for o in old if o) if old else ""
    if what == "npc": sys_ = """Bạn lên ý tưởng cho thợ nặn hình 3D. Hãy nghĩ một nhân vật phụ chỉ có thể sinh ra ở vùng đất này, không giống ai trong các vùng khác: dáng người, đồ mang trên lưng, vật cầm tay, một nét kỳ lạ nhìn từ xa đã nhận ra."""; text = f"Vùng: {LAND[w]}.\nNhân vật chính của vùng đã có, phải khác: {MAIN[w][1]}." + no
    else: sys_ = """Bạn lên ý tưởng cho thợ nặn hình 3D. Hãy nghĩ một con quái tinh anh: đầu đàn của loài này, to gần gấp đôi, mạnh hơn, nhiều chi tiết hơn: giáp vỡ, sừng, chiến lợi phẩm, vết thương cũ, vật nó cướp được."""; text = f"Loài: {FAM[w]}, chiêu của loài: {', '.join(HOW[s] for s in SK[w])}." + no
    schema = obj(ten=words_(4, 40), y=words_(40, 220), dang=words_(20, 160), tren_nguoi={"type": "array", "minItems": 3, "maxItems": 5, "items": words_(5, 80)}, net_nho_doi=words_(15, 140), chuyen_dong={"type": "array", "minItems": 3, "maxItems": 4, "items": words_(15, 140)}); return [{"role": "system", "content": sys_ + "\nViết tiếng Việt cụ thể, tả được bằng mắt. y: ý chính một câu. dang: vóc dáng và tư thế. tren_nguoi: các chi tiết cần nặn. net_nho_doi: điều nhìn từ xa đã nhận ra. chuyen_dong: cách đi, cách đứng, một động tác riêng. Không từ hiện đại, không tên nước ngoài."}, {"role": "user", "content": text}], schema, dict(old=old)
def idea_faults(key, d, c):
    out = [f"\"{t}\": có chữ không phải tiếng Việt: {', '.join(foreign(t)[:4])}" for t in [d["ten"], d["y"], d["dang"], d["net_nho_doi"]] + d["tren_nguoi"] + d["chuyen_dong"] if foreign(t)]
    if any(o.get("ten", "").lower() == d["ten"].lower() or alike(d["y"], [o.get("y", "")]) for o in c["old"]): out.append("ý này giống ý đã có, nghĩ hướng khác hẳn")
    return out

WRITE = {"y-tuong": (lambda: list(IDEA), idea_task, idea_faults, lambda d: d), "npc": (lambda: KEYS, folk_task, folk_faults, lambda d: d), "loi-thoai": (talks, lines_task, lines_faults, lambda d: d), "chieu": (lambda: SKILLS_, skill_task, skill_faults, lambda d: d)}
def keep(job, key):
    if job == "loi-thoai": said[key] = [(q, set(re.findall(r"\w+", q.lower()))) for q in read(CA / job / f"{key}.json", {}).get("loi", [])]
def write(job, key, tries=5):
    if job == "loi-thoai": return write_lines(key)
    # asks, looks, sends it back with the faults; keeps the best
    msgs, schema, c = WRITE[job][1](key); best = None; first = msgs; r = book["tried"].get(f"{job}/{key}", 0)
    for i in range(tries):
        try: d = ask(msgs, schema, random.randrange(1 << 30), .7 + .05 * i)
        except (OSError, ValueError, KeyError) as e: note(f"{job} {key}: {e!r}"); return None
        f = WRITE[job][2](key, d, c)
        if best is None or len(f) < len(best[1]): best = (d, f)
        if not f: break
        msgs = first + [{"role": "assistant", "content": json.dumps(d, ensure_ascii=False)}, {"role": "user", "content": "Người kiểm tra thấy các lỗi sau:\n- " + "\n- ".join(f[:8]) + "\nViết lại toàn bộ, sửa hết lỗi, giữ nguyên những gì đã tốt."}]
    with lock: book["tried"][f"{job}/{key}"] = r + 1
    if best and not best[1]: save(CA / job / f"{key}.json", {**({"ten": c["name"]} if job == "npc" else {}), **WRITE[job][3](best[0]), "vong": i + 1, "duyet": ""}); keep(job, key); return True
    save(CA / job / "chua-dat" / f"{key}.json", {"bai": best[0], "loi": best[1]}); return False
def writer(jobs):
    [keep("loi-thoai", f.name[:-5]) for f in (CA / "loi-thoai").glob("*.json")]
    for job in jobs:
        todo = lambda: [k for k in WRITE[job][0]() if not (CA / job / f"{k}.json").exists() and book["tried"].get(f"{job}/{k}", 0) < 3 and (job in ("chieu", "y-tuong") or (ROOT / "maps" / f"{k.split('.')[0]}.json").exists()) and not (k.endswith(".moi") and not (CA / "npc" / f"{k[:-4]}.json").exists())]
        while (l := todo()) and may():
            if not server(True): return
            now["writer"] = job; l = l[:3]
            with ThreadPoolExecutor(3) as ex: r = list(ex.map(lambda k: write(job, k), l))
            if all(q is None for q in r): time.sleep(20)
            if hold(): server(False)
    now["writer"] = ""; server(False)


# ---------------------------------------------------------------- how many creatures are enough: a middling player clears the map with more and more of them
COUNTS = {"thu-choi": [6, 9, 12, 16, 20, 25, 30, 36], "thu-do": [12, 16, 20, 25, 30, 36, 45, 60]}      # in what one usually wears by then; in everything the chapter has to give
WANT = lambda chapter, stage: (95 - 2 * (chapter - 1)) - (8 + 0.5 * (chapter - 1)) * (stage > 5)      # of a hundred tries so many should be won: 95 at the beginning, 64 at the end
def plays(): return [(j, k, n, r) for r in range(1, 4) for i in range(8) for j in COUNTS for k in KEYS if int(k[-2:]) in (1, 2, 8, 9) for n in COUNTS[j][i:i + 1]] + [(j, k, 0, r) for r in (1, 2) for j in COUNTS for k in KEYS]
def balance(v, job):      # per chapter: won of tried for each number, on the first maps and on the last; and the greatest number that is still won often enough
    d = {k: x for k, x in book.get("choi", {}).get(v, {}).items() if k.startswith(job + "/")}; rows = []; pick = {}
    for c in range(1, 11):
        for name, stages in (("đầu", (1, 2)), ("cuối", (8, 9))):
            cells = []; best = None; sound = True
            for n in COUNTS[job]:
                q = [x for k, x in d.items() if int(k.split("/")[1][1:3]) == c and int(k.split("/")[1][-2:]) in stages and int(k.split("/")[2]) == n and x["kq"] != "HETGIO"]
                if len(q) < 4: cells.append("…"); sound = False; continue
                won = 100 * sum(x["kq"] == "THANG" for x in q) / len(q); cells.append(f"{won:.0f}%")
                if sound and won >= WANT(c, stages[0]): best = n
                else: sound = False
            pick[f"{c}-{name}"] = best; rows.append(f"| {c}, màn {name} | " + " | ".join(cells) + f" | {WANT(c, stages[0]):.0f}% | {best or '…'} |")
    return rows, pick


# ---------------------------------------------------------------- the testers
def tests(jobs):      # rounds of ever new lots: first every map once, then again
    if any(j["viec"] == "thu-choi" for j in jobs): yield from plays()
    jobs = [j for j in jobs if j["viec"] != "thu-choi"]
    for r in range(1, 1 + max([j.get("vong", 1) for j in jobs] or [0])):
        for j in jobs:
            if r <= j.get("vong", 1):
                for k in KEYS: yield from ([(j["viec"], k, 0, r)] if j["viec"] in ("thu-di", "thu-dao") else [("thu-quai", k, n, r) for n in (100, 50)])
def test(q, v):
    job, key, n, lot = q; f = f"res://maps/{key}.json"; t = time.time(); extra = ["test", f, f"seed={lot * 1000 + 7}"] if job == "thu-di" else ["dao", "2", "6", f, f"lot={lot}"] if job == "thu-dao" else ["choi", f, f"lot={lot * 100 + n}"] + [f"con={n}"] * (n > 0) + ["do=day"] * (job == "thu-do") if job in COUNTS else ["quai", f, f"quai={n}", f"lot={lot * 1000 + n}"]
    try: r = subprocess.run([GODOT, "--headless"] + ([] if job == "thu-di" else ["--fixed-fps", "60"]) + ["--path", str(ROOT), "--"] + extra, capture_output=True, text=True, encoding="utf8", errors="replace", timeout=240, **LOW); out = r.stdout + r.stderr; code = r.returncode
    except subprocess.TimeoutExpired: out = ""; code = "quá giờ"
    good = {"thu-di": "RESULT OK", "thu-dao": "DAO OK", "thu-choi": "CHOI {", "thu-do": "CHOI {"}.get(job, "QUAI OK") in out; bad = [l[:200] for l in re.findall(r"^FAIL.*|SCRIPT ERROR.*", out, re.M)]
    if version() != v or hold() == "dừng": return      # the game changed under its feet: this look counts for nothing
    if job in COUNTS and (m := re.search(r"^CHOI (\{.*\})", out, re.M)):
        x = json.loads(m[1])
        with lock: book.setdefault("choi", {}).setdefault(v, {})["/".join(map(str, q))] = {k: x[k] for k in ("kq", "con", "ha", "giay", "mat", "binh", "dong", "gap")}
        if x["kq"] == "HETGIO": bad.append(f"FAIL creatures nobody can reach {x['con_lai']} Cai {x['cai']}"[:200])
    with lock:
        s = book["tests"].setdefault(v, {}); s["/".join(map(str, q))] = int(good and not bad)
        if not good or bad: book["faults"].append(dict(v=v, viec=job, map=key, so=n, luot=lot, luc=time.strftime("%d/%m %H:%M"), loi=bad[:3] or [f"không trả lời, mã {code}, sau {time.time() - t:.0f} giây: " + " | ".join(out.strip().splitlines()[-3:])[:300]])); book["faults"] = book["faults"][-400:]
def tester(jobs):
    side = os.cpu_count() or 4
    while not STOP.exists():
        v = version(); done = book["tests"].get(v, {}); todo = [q for q in tests(jobs) if "/".join(map(str, q)) not in done and (ROOT / "maps" / f"{q[1]}.json").exists()]
        if not todo: now["tests"] = 0; time.sleep(20); continue
        it = iter(todo); run = set()
        with ThreadPoolExecutor(side) as ex:
            while may() and version() == v:
                run = {f for f in run if not f.done()}; most = side - 1 if away() > 300 else max(2, side // 2)      # half the PC while somebody works at it
                if len(run) < most and (q := next(it, None)): run.add(ex.submit(test, q, v))
                elif not run: break
                else: time.sleep(.2)
                now["tests"] = len(run)
        now["tests"] = 0
def speed():      # frames a second, only when nobody sits there: it needs the whole screen and the whole card
    v = version(); got = book["fps"].setdefault(v, {}); todo = [k for k in KEYS if k not in got and (ROOT / "maps" / f"{k}.json").exists()]
    if not todo or away() < 600 or now["writer"] or now["tests"] or hold(): return
    k = todo[0]; got[k] = []; book["fps"] = {v: got}
    try: out = subprocess.run([GODOT, "--path", str(ROOT), "--resolution", "1920x1080", "--", "fps", f"res://maps/{k}.json", "quai=100", "nhanh"], capture_output=True, text=True, encoding="utf8", errors="replace", timeout=90).stdout
    except subprocess.TimeoutExpired: out = ""
    got[k] = [[float(a), float(b)] for a, b in re.findall(r"^fps \S+\s+\S+\s+([\d.]+)\s+slowest hundredth\s+([\d.]+)", out, re.M)]


# ---------------------------------------------------------------- what the owner reads
def report():
    v = version()
    with lock: seen = json.loads(json.dumps(book))      # the others go on writing while he reads
    s = seen["tests"].get(v, {}); n = lambda j: [x for k, x in s.items() if k.startswith(j + "/")]; have = lambda j: len(list((CA / j).glob("*.json"))); f = [q for q in seen["faults"] if q["v"] == v]; g = [min(x[0] for x in q) for q in seen["fps"].get(v, {}).values() if q]; jobs = [j["viec"] for j in read(LIST, [])]
    t = [f"# Ca trực", "", f"Cập nhật {time.strftime('%H:%M ngày %d/%m')}. Ca trực đã làm {seen['hours']:.1f} giờ từ {seen['since']}. Bản game {v}.", "", "Lúc này: " + (f"tạm nghỉ vì {now['hold']}" if now["hold"] else "; ".join([f"người viết đang làm {now['writer']}"] * bool(now["writer"]) + [f"{now['tests']} người thử đang chạy"] * bool(now["tests"])) or "đã hết việc, chờ giao thêm"), "",
         "| Nhân viên | Việc | Đã xong | Ghi chú |", "|---|---|---|---|", f"| Người viết | 10 câu thoại cho từng NPC trên từng map | {have('loi-thoai')} / {len(talks())} | chưa đạt: {have('loi-thoai/chua-dat')} |", f"| Người viết | Chiêu riêng cho từng loài quái | {have('chieu')} / 132 | chưa đạt: {have('chieu/chua-dat')} |", f"| Người viết | Nhân vật mới cho từng map | {have('npc')} / 100 | chưa đạt: {have('npc/chua-dat')} |", f"| Người viết | Ý tưởng cho hoạ sĩ: NPC từng chương, quái tinh anh | {have('y-tuong')} / {len(IDEA)} | chưa đạt: {have('y-tuong/chua-dat')} |",
         f"| Người thử | Đi khắp map, đẩy vào từng vật | {len(n('thu-di'))} lượt | lỗi: {n('thu-di').count(0)} |", f"| Người thử | 6 người dân tự đi khắp map | {len(n('thu-dao'))} lượt | lỗi: {n('thu-dao').count(0)} |", f"| Người thử | 50 và 100 quái trên mỗi map | {len(n('thu-quai'))} lượt | lỗi: {n('thu-quai').count(0)} |", f"| Người đo | Tốc độ, chỉ đo khi không ai ngồi máy | {len(g)} map | " + (f"thấp nhất {min(g):.0f} FPS" if g else "chưa đo") + " |", ""]
    picks = {}
    for job, what in (("thu-choi", "đồ thường theo chương"), ("thu-do", "đủ bộ của chương: di vật, hộ phù, sáu món tốt nhất, đã rèn")):
        if not n(job): continue
        rows, picks[job] = balance(v, job); real = [x for k, x in seen.get("choi", {}).get(v, {}).items() if k.startswith(job + "/") and k.split("/")[2] == "0"]
        t += ["", f"## Bao nhiêu quái là vừa: {what}", "", f"Người chơi máy trung bình, 3 bình máu, đã đánh {len(n(job))} trận. Mỗi ô là phần trăm trận dọn sạch được map.", "", "| Chương | " + " | ".join(f"{k} con" for k in COUNTS[job]) + " | Cần đạt | Nên đặt |", "|---" * (len(COUNTS[job]) + 3) + "|"] + rows
        if real: t += ["", f"Với số quái đang đặt trong game: thắng {sum(x['kq'] == 'THANG' for x in real)} / {len(real)} trận."]
    if picks: save(CA / "so-quai.json", picks)
    if f: t += ["", "## Lỗi tìm được ở bản này", ""] + [f"- {q['map']}" + (f", {q['so']} quái" if q["so"] else "") + f", lượt {q['luot']}: {q['loi'][0]}" for q in f[-40:]]
    t += ["", "Bài viết chỉ vào game sau khi quản lý đọc duyệt. Muốn dừng: bấm đúp `Dung-ca-truc.bat`."]; tmp = CA / "BAO-CAO.tam"; tmp.write_text("\n".join(t), encoding="utf8"); os.replace(tmp, CA / "BAO-CAO.md"); (CA / "loi.txt").write_text("\n".join(json.dumps(q, ensure_ascii=False) for q in f), encoding="utf8")
    with lock: book["tests"] = {k: x for k, x in book["tests"].items() if k == v}; book["choi"] = {k: x for k, x in book.get("choi", {}).items() if k == v}; save(BOOK, book)


def work():
    key = socket.socket()
    try: key.bind(("127.0.0.1", 8199))
    except OSError: return print("ca trực đang chạy rồi")
    CA.mkdir(exist_ok=True); (CA / ".gdignore").touch(); STOP.unlink(missing_ok=True); jobs = read(LIST, []); note("vào ca"); write_ = [j["viec"] for j in jobs if j["viec"] in WRITE]; t = time.time()
    if WIN: ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)      # the PC does not fall asleep while they work
    th = [threading.Thread(target=guard, args=(writer, write_), daemon=True), threading.Thread(target=guard, args=(tester, [j for j in jobs if j["viec"].startswith("thu-")]), daemon=True)]; [q.start() for q in th]; busy = True; until = t + float(sys.argv[2]) if len(sys.argv) > 2 else INF_
    while not STOP.exists():
        if time.time() > until: STOP.touch(); break
        for _ in range(10):
            if STOP.exists(): break
            time.sleep(2)
        d = time.time() - t; t = time.time(); on = bool(now["writer"] or now["tests"]); book["hours"] += d / 3600 * on
        try:
            if any(j["viec"] == "do-toc-do" for j in jobs): speed()
        except Exception as e: note(f"đo tốc độ: {e!r}")
        if WIN and on != busy: busy = on; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001 if on else 0x80000000)
        try: report()
        except Exception as e: note(f"báo cáo: {e!r}")      # nothing may end this loop but the word to stop: with it goes everybody else
    server(False); [q.join(30) for q in th]; report(); note("hết ca"); os._exit(0)
def guard(f, a):      # one who stumbles gets up again
    for _ in range(50):
        try: return f(a)
        except Exception as e: import traceback; note(f"{f.__name__} vấp: {e!r}\n{traceback.format_exc()[-900:]}"); time.sleep(10)


if __name__ == "__main__":
    try: sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError: pass      # pythonw has no screen
    what = sys.argv[1] if len(sys.argv) > 1 else "lam"; CA.mkdir(exist_ok=True)
    if what == "lam": work()
    elif what == "nghi": REST.touch(); print("bảo nghỉ")
    elif what == "tiep": REST.unlink(missing_ok=True); print("làm tiếp")
    elif what == "dung": STOP.touch(); print("bảo dừng")
    elif what == "xem": print((CA / "BAO-CAO.md").read_text(encoding="utf8"))
    elif what == "mot":
        if server(True): r = [(k, write(sys.argv[2], k)) for k in sys.argv[3].split(",")]; server(False); print(r); [print(k, json.dumps(read(CA / sys.argv[2] / f"{k}.json", None) or read(CA / sys.argv[2] / "chua-dat" / f"{k}.json", None), ensure_ascii=False, indent=1)) for k, _ in r]
