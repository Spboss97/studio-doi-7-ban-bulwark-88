"""The fight, drawn as Blueprint graphs inside Unreal (called by nv.py): what Cai does with his weapons, the arrow, the wolf.
Cai (BP_Cai): Bo the set he carries (0 sword 1 axe 2 bow 3 two knives 4 staff; keys 1..5), Tay a weapon is in his hands, Yen when a foe was last near, Ban he is busy until then. He draws only when a foe is within SEE or he is told to strike, and puts it away QUIET seconds after the last foe is gone. The staff is always in his hand."""
import os, json, unreal, so_do as Q
from so_do import Draw, V, E, SETS, var, func
HERE = os.path.dirname(os.path.abspath(__file__)); NOTE = lambda: json.load(open(os.path.dirname(HERE) + '/cai-moi/lam/danh.json')); lib = unreal.EditorAssetLibrary; AT = '/Game/Avalon/CaiMoi/Di'; CAI = AT + '/BP_Cai.BP_Cai_C'; SEE, QUIET = 700., 3.
KEYS = ('One', 'Two', 'Three', 'Four', 'Five'); FORCE = dict(kiem=(26, 26, 32), riu=(34, 34, 48), cung=(30, 30, 40), dao=(15, 15, 26), gay=(20, 20, 30)); REACH = dict(kiem=(125, 115), riu=(120, 115), cung=(0, 0), dao=(100, 105), gay=(135, 130))
# what each set shows on him: piece -> (mesh, where it rests, with which sets)
ITEMS = dict(kiem=('kiem', 'kiem', (0,)), bao_kiem=('bao_kiem', 'bao_kiem', (0,)), moc=('moc', 'moc', (0,)), riu=('riu', 'riu', (1,)), vong_riu=('vong_riu', 'vong_riu', (1,)), cung=('cung', 'cung', (2,)), vong_cung=('vong_cung', 'vong_cung', (2,)), ong_ten=('ong_ten', 'ong_ten', (2,)), moc_ten=('moc_ten', 'moc_ten', (2,)), dao_r=('dao', 'dao_r', (3,)), dao_l=('dao', 'dao_l', (3,)), bao_dao_r=('bao_dao', 'bao_dao_r', (3,)), bao_dao_l=('bao_dao', 'bao_dao_l', (3,)), moc_dao=('moc_dao', 'moc_dao', (3,)), gay=('gay', None, (4,)), mui_ten=('mui_ten', None, ()))
HELD = (('kiem', 0, 'r'), ('riu', 1, 'r'), ('cung', 2, 'l'), ('dao_r', 3, 'r'), ('dao_l', 3, 'l'))
def in_hand(s): h = NOTE()['hands'][s]; return unreal.Transform(unreal.Vector(*h['at']), unreal.Quat(*h['quat']).rotator())
REAL, INT, BOOL = 'real', 'int', 'bool'
def errors(bp): return [(str(g.get_name()), n.get_name()) for g in E.list_graphs(bp) for n in Q.GE.get_graph_editor(g).list_nodes_with_errors()]
class Man(Draw):
    now = property(lambda s: s.f('S.GetGameTimeInSeconds')); mesh = property(lambda s: s.get('Mesh')); me = property(lambda s: s.f('/Script/Engine.ActorComponent.GetOwner', self=s.get('CapsuleComponent')))
    def add(s, a, b): return s.f('M.Add_DoubleDouble', A=a, B=b)
    def sub(s, a, b): return s.f('M.Subtract_DoubleDouble', A=a, B=b)
    def less(s, a, b): return s.f('M.Less_DoubleDouble', A=a, B=b)
    def both(s, a, b): return s.f('M.BooleanAND', A=a, B=b)
    def either(s, a, b): return s.f('M.BooleanOR', A=a, B=b)
    def no(s, a): return s.f('M.Not_PreBool', A=a)
    def same(s, a, b): return s.f('M.EqualEqual_IntInt', A=a, B=b)
    def pick(s, c, a, b): return s.f('M.SelectFloat', bPickA=c, A=a, B=b)
    def key(s, k, f='IsInputKeyDown'): return s.f('I.' + f, self=s.f('G.GetPlayerController', PlayerIndex=0), Key=k)
    def own(s, f, of=None, cls=None): n = s.seat(s.G.add_call_function_node('%s:%s' % (cls or s.bp.generated_class().get_path_name(), f))); assert n, 'no own function ' + f; of and Q.join(of.p, E.find_self_pin(n)); return s.step(n)
    def later(s, f, t): s.do('S.K2_SetTimer', FunctionName=f, Time=t, bLooping=False)
    def far(s, a, b): return s.f('M.VSize', A=s.f('M.Subtract_VectorVector', A=a, B=b))
def fn(bp, name, draw): d = func(bp, name); d.__class__ = Man; draw(d); ok = E.compile_blueprint(bp); assert ok and not errors(bp), '%s does not compile: %s' % (name, errors(bp))
def tick(bp, name, after=None):      # each frame; after: the pin the older steps end with
    g = E.find_event_graph(bp); d = Man(bp, g, after or E.find_then_pin(E.add_event_override(bp, 'ReceiveTick', unreal.IntPoint(-400, 1600)))); d.n = 200; d.own(name)
def cai(bp, after):
    J = NOTE()['sets']; seq = E.get_object_reference_type(unreal.AnimSequence); tr = E.get_struct_type(unreal.Transform.static_struct()); vals = {}
    for n, t, v in (('Bo', INT, -1), ('Muon', INT, 0), ('Dem', INT, 0), ('Tay', BOOL, False), ('Danh', BOOL, False), ('Co_ten', BOOL, False), ('Yen', REAL, -100.), ('Ban', REAL, 0.), ('Di', REAL, 0.), ('Cam', REAL, 0.), ('Dai', REAL, 0.), ('Luc', REAL, 0.), ('Lap', REAL, 0.), ('Manh', REAL, 0.), ('Mau', REAL, 100.), ('Dinh', INT, 0), ('Dich', E.get_object_reference_type(unreal.Actor), None), ('Hinh', seq, None), ('Tay_phai', tr, in_hand('r')), ('Tay_trai', tr, in_hand('l'))): assert var(bp, n, t), n; vals[n] = v
    CLIPS = [(s, c, 'H_%s_%s' % (s, c)) for s in SETS for c in [b['name'] for b in J[s]['blows']] + ['hit'] + ([] if s == 'gay' else ['rut', 'cat'])]
    for s, c, n in CLIPS: var(bp, n, seq); vals[n] = lib.load_asset(AT + '/Don/K_%s_%s' % (s, c)); assert vals[n], n
    d0 = unreal.get_default_object(bp.generated_class())
    for n, _, _s in HELD: o = REST[n]; var(bp, 'Nghi_' + n, tr); vals['Nghi_' + n] = o[1]
    assert E.compile_blueprint(bp); obj = unreal.get_default_object(bp.generated_class())
    for n, v in vals.items(): v is None or obj.set_editor_property(n, v)
    HOOPS = {1: 'vong_riu', 2: 'vong_cung'}; hoops = lambda d, i, on: i in HOOPS and d.do('W.SetVisibility', self=d.get(HOOPS[i]), bNewVisibility=on)      # an empty loop hangs flat, it does not stand in the air
    hang = lambda d, n, bone, t: d.do('W.K2_AttachToComponent', self=d.get(n), Parent=d.mesh, SocketName=bone, LocationRule='KeepWorld', RotationRule='KeepWorld', ScaleRule='KeepWorld')      # it stays where it is and glides to its place (settle)
    def take(d): d.set('Tay', True); d.cases(lambda: d.get('Bo'), 4, lambda i: [hang(d, n, s + 'Hand', 'Tay_phai' if s == 'r' else 'Tay_trai') for n, k, s in HELD if k == i] + [hoops(d, i, False)])
    def leave(d): d.set('Tay', False); d.cases(lambda: d.get('Bo'), 4, lambda i: [hang(d, n, REST[n][0], 'Nghi_' + n) for n, k, s in HELD if k == i] + [hoops(d, i, True)])
    fn(bp, 'Cam_lay', take); fn(bp, 'Tra_lai', leave)
    def pick(what):
        def draw(d):
            def put(i):
                s = SETS[i]
                if what == 'danh': d.cases(lambda: d.get('Dem'), 3, lambda k: (lambda b: (d.set('Hinh', d.get('H_%s_%s' % (s, b['name']))), d.set('Dai', b['long']), d.set('Luc', b['strike']), d.set('Lap', b['nock'] or 0.), d.set('Manh', float(FORCE[s][k]))))(J[s]['blows'][k])); return
                if s == 'gay' and what != 'hit': return
                d.set('Hinh', d.get('H_%s_%s' % (s, what))); d.set('Dai', dict(rut=J[s].get('draws', 0), cat=J[s].get('puts', 0), hit=.45)[what]); what == 'hit' or d.set('Luc', J[s]['take' if what == 'rut' else 'lets'])
            d.cases(lambda: d.get('Bo'), 5, put)
        return draw
    for w in ('rut', 'cat', 'hit', 'danh'): fn(bp, 'Lay_' + w, pick(w))
    fn(bp, 'Choi', lambda d: (d.do('N.PlaySlotAnimationAsDynamicMontage', self=d.f('B.GetAnimInstance', self=d.mesh), Asset=d.get('Hinh'), SlotNodeName='DefaultSlot', BlendInTime=.10, BlendOutTime=.16), d.set('Ban', d.add(d.now, d.get('Dai')))))
    fn(bp, 'Rut', lambda d: (d.own('Lay_rut'), d.own('Choi'), d.later('Cam_lay', d.get('Luc')))); fn(bp, 'Cat', lambda d: (d.own('Lay_cat'), d.own('Choi'), d.later('Tra_lai', d.get('Luc'))))
    def nock(d): d.set('Co_ten', True); d.do('W.SetVisibility', self=d.get('mui_ten'), bNewVisibility=True)
    fn(bp, 'Lap_ten', nock)
    def hit(d):
        fwd = lambda k, up=0: d.f('M.TransformLocation', T=d.f('A.GetTransform'), Location='%f,0,%f' % (k, up))      # a place before him
        def shoot():
            d.set('Co_ten', False); d.do('W.SetVisibility', self=d.get('mui_ten'), bNewVisibility=False); near = d.both(d.f('S.IsValid', Object=d.get('Dich')), d.less(d.far(d.f('A.K2_GetActorLocation'), d.f('A.K2_GetActorLocation', self=d.get('Dich'))), 190.)); d.when(near, lambda: d.do('G.ApplyDamage', DamagedActor=d.get('Dich'), BaseDamage=d.get('Manh'), DamageCauser=d.me), loose)
        def loose():
            n = d.seat(d.G.create_node_from_name('Game|SpawnActorfromClass', unreal.Vector2D(0, 0), [])); Q.pin(n, 'Class').set_pin_value(AT + '/BP_Ten.BP_Ten_C'); Q.pin(n, 'CollisionHandlingOverride').set_pin_value('AlwaysSpawn')
            aim = d.f('M.SelectVector', bPickA=d.f('S.IsValid', Object=d.get('Dich')), A=d.f('A.K2_GetActorLocation', self=d.get('Dich')), B=fwd(2000., 40)); d.feed(n, 'SpawnTransform', d.f('M.MakeTransform', Location=fwd(75., 50), Rotation=d.f('M.FindLookAtRotation', Start=fwd(75., 50), Target=aim))); d.step(n)
        def cut(i):
            a, r = REACH[SETS[i]]; d.do('G.ApplyRadialDamage', BaseDamage=d.get('Manh'), Origin=fwd(float(a)), DamageRadius=float(r), DamageCauser=d.me, bDoFullDamage=True, DamagePreventionChannel='ECC_Camera')
        d.cases(lambda: d.get('Bo'), 5, lambda i: shoot() if i == 2 else cut(i))
    fn(bp, 'Trung', hit)
    fn(bp, 'Ra_don', lambda d: (d.own('Lay_danh'), d.own('Choi'), d.set('Ban', d.add(d.now, d.f('M.Multiply_DoubleDouble', A=d.get('Dai'), B=.86))), d.set('Yen', d.now), d.later('Trung', d.get('Luc')), d.set('Dem', d.f('M.Percent_IntInt', A=d.f('M.Add_IntInt', A=d.get('Dem'), B=1), B=3)), d.when(d.same(d.get('Bo'), 2), lambda: d.later('Lap_ten', d.get('Lap')))))
    fn(bp, 'Dau', lambda d: (d.set('Mau', d.sub(d.get('Mau'), 5.)), d.set('Dinh', d.f('M.Add_IntInt', A=d.get('Dinh'), B=1)), d.when(d.both(d.get('Tay'), d.less(d.get('Ban'), d.now)), lambda: (d.own('Lay_hit'), d.own('Choi')))))
    def choose(d):
        d.set('Bo', d.get('Muon')); d.set('Dem', 0); d.set('Co_ten', False); d.set('Tay', d.same(d.get('Bo'), 4)); d.set('Ban', d.add(d.now, .2))
        for n, (_, _r, on) in ITEMS.items():
            c = [d.same(d.get('Bo'), k) for k in on]; c = None if not c else c[0] if len(c) == 1 else d.either(*c); d.do('W.SetVisibility', self=d.get(n), bNewVisibility=c or False)
        d.do('W.SetVisibility', self=d.get('gear_strap'), bNewVisibility=d.either(d.same(d.get('Bo'), 1), d.same(d.get('Bo'), 2)))
    fn(bp, 'Chon', choose)
    def each(d):
        dt = lambda: d.f('G.GetWorldDeltaSeconds'); speed = lambda: d.f('M.VSizeXY', A=d.f('A.GetVelocity')); busy = lambda: d.less(d.now, d.get('Ban'))
        def shape():
            d.set('Di', d.f('M.FInterpTo', Current=d.get('Di'), Target=d.pick(d.either(d.f('/Script/Engine.NavMovementComponent.IsFalling', self=d.get('CharacterMovement')), d.less(15., speed())), 1., 0.), DeltaTime=dt(), InterpSpeed=9.)); d.set('Cam', d.f('M.FInterpTo', Current=d.get('Cam'), Target=d.pick(d.get('Tay'), 1., 0.), DeltaTime=dt(), InterpSpeed=14.)); abp = AT + '/Dong_tac/Cai_ABP_Danh.Cai_ABP_Danh_C'
            def tell(a): [d.set(n, v, of=a, cls=abp) for n, v in (('Di', d.get('Di')), ('Cam', d.get('Cam')), ('Bo', d.get('Bo')), ('Phai', d.pick(d.same(d.get('Bo'), 2), 0., 1.)), ('Trai', d.pick(d.either(d.same(d.get('Bo'), 1), d.either(d.same(d.get('Bo'), 2), d.same(d.get('Bo'), 3))), 1., 0.)))]
            d.cast('Cai_ABP_Danh', d.f('B.GetAnimInstance', self=d.mesh), tell)
        def face():
            look = d.f('M.FindLookAtRotation', Start=d.f('A.K2_GetActorLocation'), Target=d.f('A.K2_GetActorLocation', self=d.get('Dich'))); yaw = d.f('M.BreakRotator', out='Yaw', InRot=look); d.when(d.both(d.both(busy(), d.get('Tay')), d.both(d.f('S.IsValid', Object=d.get('Dich')), d.less(speed(), 60.))), lambda: d.do('A.K2_SetActorRotation', NewRotation=d.f('M.RInterpTo', Current=d.f('A.K2_GetActorRotation'), Target=d.f('M.MakeRotator', Yaw=yaw), DeltaTime=dt(), InterpSpeed=12.), bTeleportPhysics=False))
        def settle():
            for n, k, s in HELD: d.do('W.K2_SetRelativeTransform', self=d.get(n), bSweep=False, bTeleport=True, NewTransform=d.f('M.TInterpTo', Current=d.f('W.GetRelativeTransform', self=d.get(n)), Target=d.f('M.SelectTransform', A=d.get('Tay_phai' if s == 'r' else 'Tay_trai'), B=d.get('Nghi_' + n), bPickA=d.both(d.get('Tay'), d.same(d.get('Bo'), k))), DeltaTime=dt(), InterpSpeed=16.))
        def arrow():
            fist = lambda s, t: d.f('M.TransformLocation', T=d.f('W.GetSocketTransform', self=d.mesh, InSocketName=s), Location=d.f('M.BreakTransform', out='Location', InTransform=d.get(t))); keep = lambda v: d.do('E.SetScalarParameterValueOnMaterials', self=d.get('cung'), ParameterName='Keo', ParameterValue=v); r, l = fist('rHand', 'Tay_phai'), fist('lHand', 'Tay_trai')
            d.when(d.get('Co_ten'), lambda: (d.do('W.K2_SetWorldLocationAndRotation', self=d.get('mui_ten'), NewLocation=r, NewRotation=d.f('M.MakeRotFromZ', Z=d.f('M.Subtract_VectorVector', A=l, B=r)), bSweep=False, bTeleport=True), keep(d.f('M.FMax', A=0., B=d.sub(d.far(l, r), 7.7)))), lambda: keep(0.))
        def mind():
            press = lambda: d.either(d.key('LeftMouseButton'), d.get('Danh')); quiet = lambda: d.sub(d.now, d.get('Yen')); staff = lambda: d.same(d.get('Bo'), 4)
            d.when(busy(), None, lambda: d.when(d.same(d.get('Muon'), d.get('Bo')),
                lambda: d.when(d.get('Tay'), lambda: d.when(press(), lambda: d.own('Ra_don'), lambda: d.when(d.both(d.no(staff()), d.less(QUIET, quiet())), lambda: d.own('Cat'))), lambda: d.when(d.either(press(), d.less(quiet(), .25)), lambda: d.own('Rut'))),
                lambda: d.when(d.both(d.get('Tay'), d.no(staff())), lambda: d.own('Cat'), lambda: d.own('Chon'))))
        d.seq(*[(lambda i, k: lambda: d.when(d.key(k, 'WasInputKeyJustPressed'), lambda: d.set('Muon', i)))(i, k) for i, k in enumerate(KEYS)], shape, face, settle, arrow, mind)
    fn(bp, 'Nhip', each); tick(bp, 'Nhip', after); return E.compile_blueprint(bp), errors(bp)
def fresh(name, parent):
    p = AT + '/' + name
    if lib.does_asset_exist(p): lib.delete_asset(p)
    return E.create_blueprint_asset_with_parent(p, parent)
def shaft(mesh):      # an arrow: flies, stays where it struck
    bp = fresh('BP_Ten', unreal.Actor); part = parts(bp); s = part(unreal.SphereComponent, 'Mui', None); s.set_editor_property('sphere_radius', 5.); s.set_collision_profile_name('BlockAllDynamic'); m = part(unreal.StaticMeshComponent, 'Than', 'Mui'); m.set_editor_property('static_mesh', mesh); m.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); m.set_editor_property('relative_rotation', unreal.MathLibrary.make_rot_from_zx(unreal.Vector(1, 0, 0), unreal.Vector(0, 1, 0))); m.set_editor_property('relative_location', unreal.Vector(-70, 0, 0)); f = part(unreal.ProjectileMovementComponent, 'Bay', None)
    for k, v in dict(initial_speed=3400., max_speed=3400., projectile_gravity_scale=.12, rotation_follows_velocity=True).items(): f.set_editor_property(k, v)
    unreal.get_default_object(bp.generated_class()).set_editor_property('initial_life_span', 9.); E.compile_blueprint(bp); e = E.add_event_override(bp, 'ReceiveHit', unreal.IntPoint(0, 0)); d = Man(bp, E.find_event_graph(bp), E.find_then_pin(e)); d.do('G.ApplyDamage', DamagedActor=V(Q.pin(e, 'Other', True)), BaseDamage=32.); d.do('K.SetCollisionEnabled', self=d.get('Mui'), NewType='NoCollision'); d.do('W.K2_AttachToComponent', self=d.get('Mui'), Parent=V(Q.pin(e, 'OtherComp', True)), LocationRule='KeepWorld', RotationRule='KeepWorld', ScaleRule='KeepWorld'); g = E.find_graph(bp, 'UserConstructionScript'); G = Q.GE.get_graph_editor(g); c = Man(bp, g, E.find_then_pin(next(n for n in G.list_all_nodes() if isinstance(n, unreal.K2Node_FunctionEntry)))); c.do('/Script/Engine.MovementComponent.SetUpdatedComponent', self=c.get('Bay'), NewUpdatedComponent=c.get('Mui')); ok = E.compile_blueprint(bp); lib.save_loaded_asset(bp, False); return ok, errors(bp)
def parts(bp):
    SO = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SL = unreal.SubobjectDataBlueprintFunctionLibrary; made = {}
    def part(cls, name, under):
        hs = SO.k2_gather_subobject_data_for_blueprint(bp); byname = {str(SL.get_variable_name(SL.get_data(h))): h for h in hs}; h, why = SO.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=byname.get(under, hs[0]), new_class=cls, blueprint_context=bp)); SO.rename_subobject(h, name); q = SL.get_data(h); return SL.get_object_for_blueprint(q, bp) if hasattr(SL, 'get_object_for_blueprint') else SL.get_object(q)
    return part
def wolf():
    bp = fresh('BP_Soi', unreal.Character); at = AT + '/Soi/Con'; got = [lib.load_asset(p) for p in lib.list_assets(at, True)]; mesh = next(q for q in got if isinstance(q, unreal.SkeletalMesh)); clip = {q.get_name()[3:]: q for q in got if isinstance(q, unreal.AnimSequence)}; o = unreal.get_default_object(bp.generated_class())
    for k, v in dict(skeletal_mesh_asset=mesh, animation_mode=unreal.AnimationMode.ANIMATION_SINGLE_NODE, relative_location=unreal.Vector(-62, 0, -64), relative_rotation=unreal.Rotator(roll=0, pitch=0, yaw=-90), bounds_scale=1.6).items(): o.mesh.set_editor_property(k, v)
    o.capsule_component.set_editor_property('capsule_half_height', 63.); o.capsule_component.set_editor_property('capsule_radius', 62.); o.set_editor_property('use_controller_rotation_yaw', False)
    for k, v in dict(max_walk_speed=520., max_acceleration=1600., braking_deceleration_walking=5200., orient_rotation_to_movement=True, rotation_rate=unreal.Rotator(roll=0, pitch=0, yaw=420), run_physics_with_no_controller=True).items(): o.character_movement.set_editor_property(k, v)
    [c.set_collision_response_to_channel(unreal.CollisionChannel.ECC_CAMERA, unreal.CollisionResponseType.ECR_IGNORE) for c in (o.mesh, o.capsule_component)]      # the camera sees past it
    seq = E.get_object_reference_type(unreal.AnimSequence); vals = {}
    for n, t, v in (('Mau', REAL, 100.), ('Ban', REAL, 0.), ('Cho', REAL, 0.), ('Thay', REAL, 1300.), ('Dang', INT, -1), ('Chet', BOOL, False), *[('H_' + k, seq, clip[k]) for k in ('idle', 'run', 'attack1', 'attack2', 'hit', 'die')]): var(bp, n, t); vals[n] = v
    E.compile_blueprint(bp); o = unreal.get_default_object(bp.generated_class()); [o.set_editor_property(n, v) for n, v in vals.items()]
    play = lambda d, k, loop: d.do('B.PlayAnimation', self=d.mesh, NewAnimToPlay=d.get('H_' + k), bLooping=loop); him = lambda d: d.f('G.GetPlayerPawn', PlayerIndex=0); far = lambda d: d.f('A.GetDistanceTo', OtherActor=him(d))
    for i, k in enumerate(('idle', 'run')): fn(bp, 'La_' + k, lambda d, i=i, k=k: d.when(d.same(d.get('Dang'), i), None, lambda: (d.set('Dang', i), play(d, k, True), k == 'run' and d.do('B.SetPlayRate', self=d.mesh, Rate=.84))))
    fn(bp, 'Can', lambda d: d.when(d.both(d.no(d.get('Chet')), d.less(far(d), 250.)), lambda: d.cast('BP_Cai', him(d), lambda c: d.own('Dau', of=c, cls=CAI))))
    def bite(d): d.set('Ban', d.add(d.now, .9)); d.set('Cho', d.add(d.now, d.f('M.RandomFloatInRange', Min=1.7, Max=2.8))); d.set('Dang', -1); d.later('Can', .34); d.when(d.f('M.RandomBool'), lambda: play(d, 'attack1', False), lambda: play(d, 'attack2', False))
    fn(bp, 'Cong', bite)
    def each(d):
        look = lambda: d.f('M.FindLookAtRotation', Start=d.f('A.K2_GetActorLocation'), Target=d.f('A.K2_GetActorLocation', self=him(d))); turn = lambda: d.do('A.K2_SetActorRotation', NewRotation=d.f('M.RInterpTo', Current=d.f('A.K2_GetActorRotation'), Target=d.f('M.MakeRotator', Yaw=d.f('M.BreakRotator', out='Yaw', InRot=look())), DeltaTime=d.f('G.GetWorldDeltaSeconds'), InterpSpeed=7.), bTeleportPhysics=False)
        def warn(): d.when(d.less(far(d), SEE), lambda: d.cast('BP_Cai', him(d), lambda c: (d.set('Yen', d.now, of=c, cls=CAI), d.set('Dich', d.me, of=c, cls=CAI))))
        def act(): d.when(d.less(d.get('Ban'), d.now), lambda: d.when(d.less(far(d), 215.), lambda: (turn(), d.when(d.less(d.get('Cho'), d.now), lambda: d.own('Cong'), lambda: d.own('La_idle'))), lambda: d.when(d.less(far(d), d.get('Thay')), lambda: (d.do('P.AddMovementInput', WorldDirection=d.f('M.GetForwardVector', InRot=look()), ScaleValue=1.), d.own('La_run')), lambda: d.own('La_idle'))))
        d.when(d.get('Chet'), None, lambda: d.seq(warn, act))
    fn(bp, 'Nhip', each); tick(bp, 'Nhip'); e = E.add_event_override(bp, 'ReceiveAnyDamage', unreal.IntPoint(0, 900)); d = Man(bp, E.find_event_graph(bp), E.find_then_pin(e)); d.n = 400
    def die(): d.set('Chet', True); play(d, 'die', False); d.do('/Script/Engine.CharacterMovementComponent.DisableMovement', self=d.get('CharacterMovement')); d.do('K.SetCollisionEnabled', self=d.get('CapsuleComponent'), NewType='NoCollision'); d.do('A.SetLifeSpan', InLifespan=9.)
    def hurt(): play(d, 'hit', False); d.set('Dang', -1); d.set('Ban', d.add(d.now, .43))
    d.when(d.get('Chet'), None, lambda: (d.set('Mau', d.sub(d.get('Mau'), V(Q.pin(e, 'Damage', True)))), d.when(d.less(d.get('Mau'), .5), die, hurt))); ok = E.compile_blueprint(bp); lib.save_loaded_asset(bp, False); return ok, errors(bp)
REST = {}      # piece -> (bone, transform): filled in by nv.weapons
