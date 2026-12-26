# noi.py: everything that stands free: does its foot touch the ground?
import collections; bad = collections.defaultdict(list); total = 0
for a in act.get_all_level_actors():
    f = str(a.get_folder_path()); k = a.get_actor_label()
    if not f.endswith(('Vat', 'Cay')) or not isinstance(a, unreal.StaticMeshActor) or a.get_actor_scale3d().x > 60: continue
    c, e = a.get_actor_bounds(False); r = max(e.x, e.y) / 100
    if r > 9 and f.endswith('Vat') or k.startswith(('lua', 'tan', 'Den', 'fly', 'drift', 'lintel', 'q_', 'tia', 'lamp')): continue
    total += 1; x, y = c.x / 100, -c.y / 100; q = min(r * .5, .8) if f.endswith('Vat') else .25; p = a.get_actor_location(); x, y = (p.x / 100, -p.y / 100) if f.endswith('Cay') and k != 'fir' else (x, y); low = (c.z - e.z) / 100 if f.endswith('Vat') else p.z / 100; h = [g(x + math.cos(i * 1.57) * q, y + math.sin(i * 1.57) * q) for i in range(4)]
    if low > min(h) + .06 and min(h) > -4.9: bad[k].append((round(low - min(h), 2), round(x, 1), round(y, 1)))
say('looked at', total); [say(k, len(v), sorted(v)[::-1][:4]) for k, v in sorted(bad.items(), key=lambda t: -len(t[1]))]

# and everything laid by the thousand: the pivots of the instances over or under the land
bad = collections.Counter(); n = 0; worst = {}
for a in act.get_all_level_actors():
    f = str(a.get_folder_path())
    if not f.endswith(('DuoiTan', 'Lang')): continue
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        o = c.static_mesh; b = o and o.get_bounding_box(); step = max(1, c.get_instance_count() // 400)
        if not o or o.get_name().startswith(('house', 'roof', 'gate', 'mill', 'smoke', 'falling')): continue
        for i in range(0, c.get_instance_count(), step):
            t = c.get_instance_transform(i, True); t = t if isinstance(t, unreal.Transform) else t[-1]; p = t.transform_location(unreal.Vector((b.min.x + b.max.x) / 2, (b.min.y + b.max.y) / 2, b.min.z)); d = p.z / 100 - ground(p.x / 100, -p.y / 100); n += 1
            if d > .12: bad[o.get_name()] += 1; worst[o.get_name()] = max(worst.get(o.get_name(), (0,)), (round(d, 2), round(p.x / 100, 1), round(-p.y / 100, 1)))
say('of the small things looked at', n, 'in the air', sum(bad.values())); [say(k, v, worst[k]) for k, v in bad.most_common(25)]
