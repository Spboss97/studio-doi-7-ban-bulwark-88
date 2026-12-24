"""The three towns and three cities that lie between the chapters: python tuyen/map_pho.py [tran-1 ...]. Drawn in map_tran_ve.py and map_thanh_ve.py; writes maps/KEY.json and their lines in maps/troi.json.
Their place in the order of the maps stands in scripts/land.gd (ENDS)."""
import json, sys
from map_an import MAPS, Map, curve, blob, hall, ring
import map_tran_ve, map_thanh_ve


def main(only):
    old = (MAPS / "troi.json").read_text(encoding="utf8"); sky = json.loads(old)
    towns = map_tran_ve.ALL(lambda key, *a, **k: Map(key, *a, land=map_tran_ve.LAND[key], **k), curve, blob, hall, ring)
    for m in towns + map_thanh_ve.ALL(Map, curve, blob, hall, ring):
        sky[m.key] = {"gio": m.hour, "troi": list(m.sky), "y": m.idea}
        if only and m.key not in only: continue
        p = m.make(); p.pop("hidden", None); p |= {"city": True, "stage": 1, "quai": 0, "secret": False, "loot": p.get("loot", [])}
        (MAPS / f"{m.key}.json").write_text(json.dumps(p, ensure_ascii=False), encoding="utf8", newline="\n")
        print(f"{m.key} {m.name}: {len(p['things'])} things, {len(p['folk'])} people" + "".join("\n   LOST " + q for q in m.lost))
    (MAPS / "troi.json").write_text("{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in sky.items()) + "\n}" + ("\n" if old.endswith("\n") else ""), encoding="utf8", newline="\n")


if __name__ == "__main__": main(sys.argv[1:])
