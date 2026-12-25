"""Trees grown by Unreal's own Procedural Vegetation Editor: its sample graphs with other seeds, exported as Nanite foliage to /Game/Rung/Cay/SM_<kind>_<n>. grow([(kind, sample, n, seed), ...]) goes on by itself; lenh/cay-xong.txt tells, its last line is HET."""
import os, time, traceback
import unreal
HERE = os.path.dirname(os.path.abspath(__file__)); R = '/ProceduralVegetationEditor/SampleAssets/StarterContent/'; TO = '/Game/Rung/Cay'
SAMPLE = dict(Fir=R + 'ConiferTree_01/PVE_Sample_Conifer_Tree_01', Birch=R + 'DeciduousTree_01/PVE_Sample_Deciduous_Tree_01', Shrub=R + 'Deciduous_Shrub_01/PVE_Sample_Deciduous_Shrub_01')
sub = unreal.get_editor_subsystem(unreal.ProceduralVegetationEditorSubsystem); lib = unreal.EditorAssetLibrary
class Grow:
    def __init__(s, l): s.l = l; s.i = -1; s.r = None; s.out = open(HERE + '/lenh/cay-xong.txt', 'w', encoding='utf8'); s.h = unreal.register_slate_post_tick_callback(s.tick)
    def say(s, *a): s.out.write(' '.join(str(q) for q in a) + '\n'); s.out.flush()
    def tick(s, dt):
        try:
            if s.r is None:
                s.i += 1
                if s.i >= len(s.l): s.end(); return
                kind, n, seed = s.l[s.i]; p = '%s/PVE_%s_%d' % (TO, kind, n); s.g = unreal.load_asset(p) if lib.does_asset_exist(p) else sub.create_graph('PVE_%s_%d' % (kind, n), TO, unreal.load_asset(SAMPLE[kind]))
                if hasattr(s.g, 'get_editor_property') and seed:
                    for q in sub.get_graph(s.g).get_editor_property('nodes') if not isinstance(s.g, unreal.ProceduralVegetationGraph) else s.g.get_editor_property('nodes'):
                        c = q.get_settings()
                        if 'Grower' in type(c).__name__: c.set_editor_property('seed', seed)
                s.t = time.time(); s.step = 'grow'; s.r = sub.execute_graph(s.g); return
            done = s.r.is_complete; done = done() if callable(done) else done
            if not done and time.time() - s.t < 240: return
            s.say(s.l[s.i], s.step, '%.0f s' % (time.time() - s.t), 'error:', s.r.error, str(s.r.value)[:500])
            if s.step == 'grow' and not str(s.r.error):
                e = sub.get_export_settings(s.g)[0]; p = e.settings; kind, n, _ = s.l[s.i]; d = unreal.DirectoryPath(); d.set_editor_property('path', TO)
                for k, v in dict(mesh_name='SM_%s_%d' % (kind, n), content_browser_folder=d, export_mesh_type=unreal.PVExportMeshType.STATIC_MESH, create_nanite_foliage=True, replace_policy=unreal.PVAssetReplacePolicy.REPLACE).items(): p.set_editor_property(k, v)
                s.t = time.time(); s.step = 'export'; s.r = sub.export_with_settings(s.g, e.node_name, p, True, True)
            else: s.r = None
        except Exception: s.say(traceback.format_exc()); s.end()
    def end(s): unreal.unregister_slate_post_tick_callback(s.h); s.say('HET'); s.out.close()
KEEP = []
def grow(l): KEEP.append(Grow(l))
