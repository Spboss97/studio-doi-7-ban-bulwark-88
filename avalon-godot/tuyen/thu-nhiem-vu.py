"""Reads the side quests (maps/nhiem-vu/*.json) against what the game has: python tuyen/thu-nhiem-vu.py -> OK, or one line for each fault.

Creatures live in that chapter, things exist, every spoken line has its English, nobody tells the secret before its chapter, givers in towns and cities have a place there."""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent; MAPS = ROOT / "maps"; bad = []
J = lambda p: json.loads(p.read_text(encoding="utf8")) if p.exists() else {}
SRC = "".join(p.read_text(encoding="utf8") for p in sorted((ROOT / "scripts").glob("*.gd")))
FOES = """soi qua_sat linh_xuong dom_lua linh_khien|soi cung_gai nhen_dem qua_sat ky_si|coc_dam tu_si_suong hon_lanh doi_do nhen_dem|doi_do linh_xuong nhen_dem linh_khien dom_lua|tu_si_suong hon_lanh linh_xuong qua_sat doi_do
coc_dam hon_lanh qua_sat linh_khien cung_gai|linh_khien ky_si linh_xuong cung_gai qua_sat|soi ky_si hon_lanh linh_xuong cung_gai|dom_lua doi_do linh_xuong ky_si coc_dam|ky_si tu_si_suong hon_lanh soi linh_khien""".replace("\n", "|").split("|")
SHOPS = set("vu_khi giap duoc luong tap_hoa ren thuoc khach_1 khach_2 khach_3 trang_suc quang chu_thanh gac".split())
EN = J(MAPS / "anh/nhiem-vu.json"); FOLK = {**J(MAPS / "pho/tran.json"), **J(MAPS / "pho/thanh.json")}
ALL = {}; people = {}; spoken = set(); kills = 0


def thing(t):      # vp-qu_04 may be made of a list in items.gd: the stem and the number apart
    return t in SRC or f'"{t[3:]}"' in SRC or (re.fullmatch(r"vp-(qu|co|tl)_(0\d|10)", t) and t[3:6] in SRC)


for n in range(1, 11):
    here = set(); qs = J(MAPS / f"nhiem-vu/c{n:02d}.json")
    for i, q in qs.items():
        say = lambda m: bad.append(f"{i}: {m}")
        if i in ALL: say("twice")
        ALL[i] = n; town = q["map"].startswith(("tran-", "thanh-")); kinds = [s["kind"] for s in q["steps"]]; kills += "ha" in kinds
        lines = q["ask"] + [q["remind"]] + q["thanks"] + [l for s in q["steps"] for l in s.get("say", []) + s.get("lines", [])]; spoken |= set(lines); text = json.dumps(q, ensure_ascii=False) + " ".join(EN.get(l, "") for l in lines)
        if town:
            if q["who"] not in SHOPS: say("no such place " + q["who"])
            if FOLK.get(q["map"]) and q["who"] not in FOLK[q["map"]]: say(f"nobody at {q['who']} in {q['map']}")
        else: here.add(q["map"])
        if not 1 <= len(kinds) <= 3 or not 2 <= len(q["ask"]) <= 5 or not 2 <= len(q["thanks"]) <= 4: say("too many or too few steps or lines")
        for s in q["steps"]:
            if s.get("foe") and s["foe"] not in FOES[n - 1].split(): say(f"{s['foe']} does not live there")
            if s.get("thing") and not thing(s["thing"]): say("no such thing " + s["thing"])
            if s["kind"] == "cham" and len(s["say"]) != s["n"]: say("as many lines as places, please")
            if s["kind"] not in "cham ha nhat dua gap giu".split(): say("kind " + s["kind"])
            if s["kind"] != "gap" and s["n"] < 1: say("n")
            if re.fullmatch(r"c\d\d-m\d\d", s.get("map", "")) and int(s["map"][1:3]) != n: say("another chapter: " + s["map"])
        for g in q["give"]:
            if not thing(g): say("no such gift " + g)
        for p in ([q] if q.get("npc") else []) + [s for s in q["steps"] if s["kind"] == "gap"]: people.setdefault(p["npc"], set()).add((p["who"], p["sex"], p["age"]))
        if n < 5 and "Mari" in text: say("Mari before chapter 5")
        if n < 9 and re.search(r"Elen\b|Varro|Corvan", text): say("a name that must wait")
        for l in lines:
            if l not in EN: say("no English: " + l[:50])
            elif re.search(r"[()\[\]*\d]|Cai: ", EN[l]): say("marks or figures in the English: " + EN[l][:60])
    if len(here) < 4: bad.append(f"chapter {n}: only on {len(here)} maps")
for f in sorted((MAPS / "nhiem-vu").glob("*.json")):
    for i, q in J(f).items():
        if q["after"] and ALL.get(q["after"], 99) > ALL[i]: bad.append(f"{i}: comes after {q['after']}, which is later or missing")
for w, p in people.items():
    if len(p) > 1: bad.append(f"{w} has two bodies or ages: {p}")
bad += ["English that nobody says: " + l[:60] for l in EN if l not in spoken]
if len(ALL) != 62: bad.append(f"{len(ALL)} quests, not 62")
if kills * 3 > len(ALL): bad.append("too much killing")
print(f"{len(ALL)} quests, {len(people)} people, {len(spoken)} lines"); print("\n".join(bad) or "OK"); sys.exit(bool(bad))
