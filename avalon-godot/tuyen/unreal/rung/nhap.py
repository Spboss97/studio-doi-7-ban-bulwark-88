"""The free models and surfaces of Tai/ into /Game/Rung/Mau and /Game/Rung/Chat (CC0, polyhaven.com). Inside Unreal. What is there already is passed over."""
import glob, os, time
import unreal
HERE = os.path.dirname(os.path.abspath(__file__)); lib = unreal.EditorAssetLibrary; tools = unreal.AssetToolsHelpers.get_asset_tools()
def bring(files):
    l = []
    for f, to in files:
        t = unreal.AssetImportTask()
        for k, v in dict(filename=f, destination_path=to, automated=True, replace_existing=True, save=False).items(): t.set_editor_property(k, v)
        l.append(t)
    tools.import_asset_tasks(l)
def models(names, say, most=100):
    t0 = time.time()
    for n in names:
        to = '/Game/Rung/Mau/' + n
        if lib.does_directory_exist(to) and lib.list_assets(to, True): continue
        if time.time() - t0 > most: say('more to do, from ' + n); return False
        bring([(HERE + '/Tai/mau/%s/%s.gltf' % (n, n), to)])
        for p in lib.list_assets(to, True):
            o = lib.load_asset(p)
            if isinstance(o, unreal.StaticMesh):
                s = o.get_editor_property('nanite_settings')
                if not s.get_editor_property('enabled'): s.set_editor_property('enabled', True); o.set_editor_property('nanite_settings', s)
                b = o.get_bounding_box(); q = b.max - b.min; say(n, o.get_name(), '%.0f x %.0f x %.0f cm' % (q.x, q.y, q.z), 'low %.0f' % b.min.z, 'tris', o.get_num_triangles(0), [str(m.material_slot_name) for m in o.static_materials])
        lib.save_directory(to, False, True)
    say('ALL MODELS'); return True
def surfaces(say):
    l = []
    for d in sorted(glob.glob(HERE + '/Tai/chat/*')):
        n = os.path.basename(d); to = '/Game/Rung/Chat/' + n
        if lib.does_directory_exist(to) and lib.list_assets(to, True): continue
        l += [(f.replace('\\', '/'), to) for f in glob.glob(d + '/*.jpg') if 'Displacement' not in f or 1]
    if l: bring(l)
    for p in lib.list_assets('/Game/Rung/Chat', True):
        o = lib.load_asset(p)
        if not isinstance(o, unreal.Texture2D): continue
        k = o.get_name(); C = unreal.TextureCompressionSettings
        want = C.TC_NORMALMAP if 'nor' in k else None if k == 'Diffuse' else C.TC_MASKS
        if want is None: continue
        if o.get_editor_property('compression_settings') != want: o.set_editor_property('compression_settings', want)      # only what is wrong: every setting rebuilds the picture, and hundreds at once eat all the memory
        if o.get_editor_property('srgb'): o.set_editor_property('srgb', False)
    lib.save_directory('/Game/Rung/Chat', False, True); say('surfaces', len(l))
