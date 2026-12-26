extends SceneTree
func _initialize():
	go()
func go():
	var d=GLTFDocument.new(); var s=GLTFState.new(); print("load ",d.append_from_file("../out/Model/VucSau.glb",s)); var n=d.generate_scene(s); root.add_child(n)
	var sk:Skeleton3D=n.find_children("*","Skeleton3D",true,false)[0]; var ap:AnimationPlayer=n.find_children("*","AnimationPlayer",true,false)[0]; print(sk.get_bone_count()," bones ",ap.get_animation_list().size()," moves")
	var T=JSON.parse_string(FileAccess.get_file_as_string("res://moc.json")); var worst=0.0
	for c in T:
		ap.play(c); await process_frame; ap.pause(); ap.seek(T[c].t,true); await process_frame; var w=0.0; var wb=""
		for b in T[c].x:
			var p=sk.get_bone_global_pose(sk.find_bone(b)).origin; var e=p.distance_to(Vector3(T[c].x[b][0],T[c].x[b][1],T[c].x[b][2]))
			if e>w: w=e; wb=b
		worst=max(worst,w); print("%s %.4f %s %d"%[c,w,wb,ap.get_animation(c).get_track_count()])
	print("worst ",worst," root ",sk.get_bone_global_pose(0).origin," motion scale ",sk.motion_scale); quit()
