"""Blueprint graphs written as lines of Python: a small hand for building them, and the change to the walking blueprint that lets the legs go on while the arms fight"""
import unreal
E = unreal.BlueprintEditorLibrary; GE = unreal.BlueprintGraphEditor
def pin(n, k, out=False): p = E.find_output_pin(n, k) if out else E.find_input_pin(n, k); assert p and p.is_valid(), '%s has no pin %s, but %s' % (n.get_name(), k, [str(q.get_pin_name()) for q in E.list_all_pins(n)]); return p
def join(a, b): assert a.try_create_connection(b), 'cannot join %s of %s to %s of %s' % (a.get_pin_name(), a.get_owning_node().get_name(), b.get_pin_name(), b.get_owning_node().get_name())
def turn_type(t): return t if not isinstance(t, str) else E.get_basic_type_by_name(t)
LIB = dict(M='/Script/Engine.KismetMathLibrary:', S='/Script/Engine.KismetSystemLibrary:', G='/Script/Engine.GameplayStatics:', A='/Script/Engine.Actor:', P='/Script/Engine.Pawn:', C='/Script/Engine.Character:', W='/Script/Engine.SceneComponent:', K='/Script/Engine.PrimitiveComponent:', B='/Script/Engine.SkeletalMeshComponent:', N='/Script/Engine.AnimInstance:', I='/Script/Engine.PlayerController:', E='/Script/Engine.MeshComponent:', T='/Script/Engine.StaticMeshComponent:')
class V:      # what comes out of a node
    def __init__(s, p): s.p = p
class Draw:
    """d = Draw(bp, graph, first pin); d.do('G.ApplyDamage', DamagedActor=.., ..) adds a step; d.f(...) only a value; d.get('Var'), d.set('Var', value); d.when(cond, yes, no): yes and no are functions that draw their steps"""
    def __init__(s, bp, graph, last=None): s.bp = bp; s.g = graph; s.G = GE.get_graph_editor(graph); s.last = last; s.n = 0
    def seat(s, n): E.set_node_pos(n, unreal.IntPoint(300 * (s.n % 40), 2600 + 260 * (s.n // 40))); s.n += 1; return n
    def feed(s, n, k, v):
        if v is None: return
        p = E.find_self_pin(n) if k == 'self' else pin(n, k)
        if isinstance(v, V): join(v.p, p)
        else: p.set_pin_value({True: 'true', False: 'false'}.get(v, str(v)) if isinstance(v, bool) else str(v))
    def node(s, name, **a):
        lib, f = name.split('.', 1); n = s.seat(s.G.add_call_function_node(LIB.get(lib, lib + ':') + f)); assert n, 'no function ' + name
        for k, v in a.items(): s.feed(n, k, v)
        return n
    def f(s, name, out='ReturnValue', **a): return V(pin(s.node(name, **a), out, True))
    def step(s, n):
        if s.last is not None: join(s.last, E.find_execute_pin(n))
        s.last = E.find_then_pin(n); return n
    def do(s, name, out=None, **a): n = s.step(s.node(name, **a)); return V(pin(n, out, True)) if out else n
    def get(s, name, of=None, cls=''):
        n = s.seat(s.G.add_get_member_variable_node(name, cls)); of and join(of.p, E.find_self_pin(n)); return V(pin(n, name, True))
    def set(s, name, v, of=None, cls=''):
        n = s.seat(s.G.add_set_member_variable_node(name, cls)); of and join(of.p, E.find_self_pin(n)); s.feed(n, name, v); s.step(n)
    def when(s, cond, yes=None, no=None):
        n = s.seat(s.G.add_branch_node()); join(cond.p, E.find_condition_pin(n)); join(s.last, E.find_execute_pin(n))
        for side, k in ((E.find_then_pin(n), yes), (E.find_else_pin(n), no)):
            if k: s.last = side; k()
        s.last = None      # what follows must be drawn inside yes or no
    def seq(s, *parts):
        n = s.seat(s.G.create_node_from_name('Utilities|FlowControl|Sequence', unreal.Vector2D(0, 0), [])); join(s.last, E.find_execute_pin(n))
        while len(E.list_output_pins(n)) < len(parts): s.G.add_node_pin(n)
        for q, k in zip(E.list_output_pins(n), parts): s.last = q; k()
        s.last = None
    def cast(s, cls, thing, yes, no=None):
        n = s.seat(s.G.create_node_from_name('Utilities|Casting|CastTo' + cls, unreal.Vector2D(0, 0), [])); assert n, 'no cast to ' + cls; join(s.last, E.find_execute_pin(n)); join(thing.p, pin(n, 'Object')); o = [q for q in E.list_output_pins(n) if str(q.get_pin_name()).startswith('As')][0]; s.last = E.find_then_pin(n); yes(V(o)); s.last = None
    def cases(s, x, n, k):      # k(i) drawn for each whole number x may be; only that one is gone through
        def at(i):
            if i < n: s.when(s.f('M.EqualEqual_IntInt', A=x(), B=i), lambda: k(i), lambda: at(i + 1))
        at(0)
def func(bp, name):
    g = E.add_function_graph(bp, name); G = GE.get_graph_editor(g); d = Draw(bp, g, E.find_then_pin(next(n for n in G.list_all_nodes() if isinstance(n, unreal.K2Node_FunctionEntry)))); return d
def var(bp, name, kind, value=None):
    ok = E.add_member_variable(bp, name, turn_type(kind)); E.set_blueprint_variable_instance_editable(bp, name, True); return ok
def both(ab, hip='abdomen'):      # a blow takes the whole man while he stands; while he goes, only what is above the hips
    g = E.find_graph(ab, 'AnimGraph'); G = GE.get_graph_editor(g); N = {n.get_name(): n for n in G.list_all_nodes()}; slot = next(n for n in N.values() if isinstance(n, unreal.AnimGraphNode_Slot)); rig = next(n for n in N.values() if isinstance(n, unreal.AnimGraphNode_ControlRig)); O = lambda n: E.list_output_pins(n)[0]; pose = lambda n: next(p for p in E.list_input_pins(n) if 'Pose' in p.get_pin_type_display_string() or str(p.get_pin_name()) in ('Source', 'Pose')); src = pose(slot).list_connected_pins()[0]
    def make(name): L = [x for x in G.list_available_nodes([]) if name(x)]; assert L, 'no such node'; n = G.create_node_from_name(L[0], unreal.Vector2D(0, 900), []); assert n, L[0]; return n
    def keep(p):      # a pose kept to be used more than once -> how to use it
        old = {x for x in G.list_available_nodes([]) if 'CachedPoses' in x}; n = make(lambda x: 'CachedPoses' in x and 'ew' in x.split('|')[-1][:3].lower() or 'CachedPoses|NewSave' in x); join(p, pose(n)); new = [x for x in G.list_available_nodes([]) if 'CachedPoses' in x and x not in old]; assert new, 'nothing to use, only %s' % old; return lambda: O(make(lambda x: x == new[0]))
    pose(slot).break_pin_links(); rigin = pose(rig); rigin.break_pin_links(); base = keep(src); join(base(), pose(slot)); blow = keep(O(slot))
    lay = make(lambda x: x.lower().replace(' ', '').endswith('layeredblendperbone')); q = lay.get_editor_property('node'); fil = unreal.BranchFilter(); fil.set_editor_property('bone_name', hip); fil.set_editor_property('blend_depth', 0); ls = unreal.InputBlendPose(); ls.set_editor_property('branch_filters', [fil]); q.set_editor_property('layer_setup', [ls]); q.set_editor_property('mesh_space_rotation_blend', True); lay.set_editor_property('node', q)
    P = [p for p in E.list_input_pins(lay)]; names = [str(p.get_pin_name()) for p in P]; join(base(), P[names.index('BasePose')]); join(blow(), next(p for p, k in zip(P, names) if k.startswith('BlendPoses'))); two = make(lambda x: x == 'Animation|Blends|Blend'); join(blow(), pin(two, 'A')); join(O(lay), pin(two, 'B')); v = G.add_get_member_variable_node('GroundSpeed'); m = G.add_call_function_node('/Script/Engine.KismetMathLibrary:MapRangeClamped'); join(pin(v, 'GroundSpeed', True), pin(m, 'Value')); [pin(m, k).set_pin_value(str(x)) for k, x in dict(InRangeA=8., InRangeB=70., OutRangeA=0., OutRangeB=1.).items()]; join(pin(m, 'ReturnValue', True), pin(two, 'Alpha')); join(O(two), rigin)
    ok = E.compile_blueprint(ab); return ok, [n.get_name() for n in G.list_nodes_with_errors()], names
