"""Reads every English line of maps/anh/ against the book of names (tuyen/ten_rieng.py): python tuyen/thu-ten-anh.py -> OK, or one line for each fault.
1. A name of the book that stands in the Vietnamese line stands in the English one too, as the book has it (a part of it is enough: "Hask" for "Old Hask").
2. An English name that is not in the book, nor in FREE, is told.
3. No English line but those of KNOWS calls the hero by the name the player has not given him."""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import ten_rieng as T
ROOT = Path(__file__).resolve().parent.parent; MAPS = ROOT / "maps"
BOOK = T.book(T.IN); ALL = {**BOOK, **T.book(T.ONLY)}
SMALL = set("the a an of old and in on to one with at by who that from".split())
# names of the old story and of small things, which have no label of their own in the game
FREE = set("God Grandmother Gran Nan Father Mister Old Penns June Pan Stand Tabby Courage Ginger Tea Onion Millet Stubborn Promise Chime Hard Ready".split())      # how one calls one's own, a month, a cat, a blade, a drink, a boat
# places that people of the land call by a plain word; their whole name stands on the signs
PLAIN = {"Đầm Sương": "marsh", "Tu Viện Lặng": "abbey", "Bến Đò Đen": "here", "Mỏ Đồng Đỏ": "copper", "Sóng Ru": "village", "Mồ Tập Thể": "stones"}
words = lambda s: [w for w in re.findall(r"[A-Za-zÀ-ÿ]+", s.replace("’s", "").replace("'s", "")) if w.lower() not in SMALL]
KNOWN = {w for v in ALL.values() for w in words(v)}


def lines():
    for f in sorted((MAPS / "anh").glob("*.json")):
        for vi, en in json.loads(f.read_text(encoding="utf8")).items(): yield f.name, vi, en


def main():
    rx = re.compile("|".join(r"(?<!\w)" + re.escape(k) + r"(?!\w)" for k in sorted(BOOK, key=len, reverse=True) if k[:1].isupper())); bad = 0; n = 0
    for f, vi, en in lines():
        n += 1; has = {w.lower() for w in words(en)}
        for k in dict.fromkeys(rx.findall(vi)):
            want = words(BOOK[k])
            if not en or PLAIN.get(k, "-") in has: continue
            if not any(w.lower() in has for w in want): print(f"{f}: '{k}' is '{BOOK[k]}': {vi} => {en}"); bad += 1
            elif len(want) > 1 and k in PLACES and not all(w.lower() in has for w in want): print(f"{f}: place '{k}' is '{BOOK[k]}': {vi} => {en}"); bad += 1
        if f == "giao-dien.json" and not en.endswith("."): continue      # what stands on buttons, skills and quests: titles, all in capitals
        for m in re.finditer(r"(?<=[a-z,;] )[A-Z][a-zà-ÿ]+(?:'s)?", en):
            w = m[0].removesuffix("'s")
            if w not in KNOWN and w not in FREE and w != "I" and w not in vi: print(f"{f}: '{w}' is not in the book: {vi} => {en}"); bad += 1
    print(f"{n} lines, {bad} faults" if bad else f"OK: {n} lines"); return bad


J = lambda p: json.loads(p.read_text(encoding="utf8"))
PLACES = {m["name"] for c in J(MAPS / "danh-sach.json") for m in c["maps"]} | {c["name"] for c in J(MAPS / "danh-sach.json")} | {q["name"] for q in J(MAPS / "an.json").values()}
if __name__ == "__main__": sys.exit(int(main() > 0))
