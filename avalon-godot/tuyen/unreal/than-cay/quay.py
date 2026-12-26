"""Pictures of the moves. python quay.py <rigged .blend> <out dir> <size> <samples> <side: front quarter side back> move:frame,frame ..."""
import sys, bpy, math, os; from mathutils import Vector
f, out, size, spp, side = sys.argv[1:6]; bpy.ops.wm.open_mainfile(filepath=f); sc = bpy.context.scene; rig = bpy.data.objects['ThanCay_Xuong']; cam = sc.camera; a = dict(front=0, quarter=-32, side=90, back=180)[side]; a = math.radians(a); at = Vector((0, 0, 1.95)); cam.location = at + Vector((math.sin(a) * 13.6, -math.cos(a) * 13.6, .7)); cam.rotation_euler = (at - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 36 * 13.6 / 5.6
sc.render.resolution_x = sc.render.resolution_y = int(size); sc.cycles.samples = int(spp); sc.cycles.max_bounces = 2; sc.render.film_transparent = False; bpy.data.objects['Nen'].is_shadow_catcher = False; g = bpy.data.materials.new('Dat'); g.use_nodes = True; g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.10, .10, .11, 1); bpy.data.objects['Nen'].data.materials.append(g); sc.render.use_persistent_data = True; sc.render.image_settings.file_format = 'PNG'
for w in sys.argv[6:]:
    n, l = w.split(':'); act = bpy.data.actions[n]; rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]
    for k in (l.split(',') if ',' in l or l.isdigit() else range(*map(int, l.split('-')))): 
        p = '%s/%s_%s_%03d.png' % (out, n, side, int(k))
        if os.path.exists(p): continue
        sc.frame_set(int(k)); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
