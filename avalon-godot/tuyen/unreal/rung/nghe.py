"""Keeps one Unreal open and does what is laid in lenh/: every NAME.py there is run in turn, what it says goes to NAME.txt, NAME.py becomes NAME.xong. It works through files of this folder alone, nothing listens on the net.
UnrealEditor.exe AvalonRung.uproject -ExecCmds="py E:/AI/Avalon-Rung/nghe.py"      a lenh/dong.py that calls quit_editor() closes it."""
import glob, os, sys, time, traceback
import unreal
HERE = os.path.dirname(os.path.abspath(__file__)); BOX = HERE + '/lenh'; os.makedirs(BOX, exist_ok=True); sys.path.insert(0, HERE)
class Ear:
    def __init__(s): s.t = 0; s.busy = False; s.h = unreal.register_slate_post_tick_callback(s.tick)
    def tick(s, dt):
        if s.busy or time.time() - s.t < .5: return
        s.t = time.time()
        for f in sorted(glob.glob(BOX + '/*.py')):
            s.busy = True; out = open(f[:-3] + '.txt', 'w', encoding='utf8'); say = lambda *a: (out.write(' '.join(str(q) for q in a) + '\n'), out.flush()); t = time.time()
            try: code = open(f, encoding='utf8').read(); os.replace(f, f[:-3] + '.xong'); exec(compile(code, f, 'exec'), {'__name__': '__main__', '__file__': f, 'say': say, 'unreal': unreal, 'HERE': HERE})
            except Exception: say(traceback.format_exc())
            say('HET %.1f s' % (time.time() - t)); out.close(); s.busy = False; break
unreal.load_object(None, '/Script/UnrealEd.Default__EditorPerformanceSettings').set_editor_property('bThrottleCPUWhenNotForeground', False)      # keeps working behind other windows
unreal.SystemLibrary.execute_console_command(None, 't.MaxFPS 30')      # and leaves the graphics card to others
EAR = Ear(); open(BOX + '/san-sang.txt', 'w').write(time.strftime('%H:%M:%S'))
