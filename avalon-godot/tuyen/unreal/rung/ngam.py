# ngam.py: heads of a job (before anh12.py or noi.py): eyes and targets given as height over the ground
import importlib, chup, unreal, json, math
from dung_rung import P as E
importlib.reload(chup)
W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); act = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); LAND = [a for a in act.get_all_level_actors() if isinstance(a, unreal.LandscapeProxy)]
def g(x, y):
    p = lambda z: unreal.Vector(x * 100, -y * 100, z); h = unreal.SystemLibrary.line_trace_multi(W, p(9000), p(-6000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, False); z = None
    for q in h or []:
        t = q.to_tuple()
        if any(isinstance(e, unreal.LandscapeProxy) for e in t if e is not None): z = t[4].z / 100 if hasattr(t[4], 'z') else z
    return -5. if z is None else max(z, -5.)
def shot(l, settle=6): chup.shoot([(n, E(x, y, g(x, y) + u), E(X, Y, g(X, Y) + U), f) for n, x, y, u, X, Y, U, f in l], size=(1280, 720), settle=settle)
