"""Portable Windows job runner. Control entrypoints are fixed; model files remain local."""
import datetime
import contextlib
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import sys
import subprocess
import tempfile
import traceback

P=Path(__file__).resolve().parent
ROOT=P.parent
sys.path.insert(0,str(P))
sys.dont_write_bytecode=True
os.environ['DOI7_HOME']=str(P)
from results17 import GAME,PRODUCT,persist,show,target as installed
from assets17 import prepare as prepare_assets
def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def verify(root):
    entries=json.loads((root/'app/inventory.json').read_text(encoding='utf8'))
    if not {'BAT-DAU.cmd','app/boot.py','app/runtime/python/python.exe','app/models17.py'}<=set(entries):
        raise RuntimeError('Thiếu danh sách thành phần. Giải nén đầy đủ Doi7-Studio.')
    for file,checksum in entries.items():
        path=root/file
        if path.resolve()!=path or not path.resolve().is_relative_to(root) or path.is_symlink() or not path.is_file() or sha(path)!=checksum:
            raise RuntimeError('Thiếu hoặc thay đổi tệp '+file)
    print('PACKAGE OK',len(entries),flush=True)
    return entries


def writable_c(root):
    if os.name!='nt':
        return True
    if root.drive.upper()!='C:' or root.resolve()!=root:
        return False
    try:
        for d in [root,root/'app']:
            with tempfile.TemporaryDirectory(dir=d,prefix='kiem-tra-'):
                pass
        return True
    except OSError:
        return False


def migrate(entries):
    # Do not copy unverified files, user logs or model weights with the app.
    # Reuse an identical installation and preserve previous versions.
    original=installed()
    home=original.parent
    fingerprint=sha(P/'inventory.json')
    for target in (original,home/(PRODUCT+'-'+fingerprint[:10])):
        manifest=target/'app/inventory.json'
        if not target.exists() and not target.is_symlink():
            break
        if (target.is_dir() and target.resolve()==target and manifest.is_file() and
            manifest.resolve()==manifest and sha(manifest)==fingerprint and writable_c(target)):
            verify(target)
            print('Giữ nguyên bản đã cài tại',target,flush=True)
            return target
    else:
        raise FileExistsError('Đã có dữ liệu khác ở '+str(original)+'. Giải nén vào một thư mục trống trên C.')
    if shutil.disk_usage(home).free<=sum((ROOT/name).stat().st_size for name in entries)+256*1024**2:
        raise OSError('Không đủ dung lượng lưu bộ công cụ.')
    with tempfile.TemporaryDirectory(dir=home,prefix='Doi7-cai-') as temp:
        staged=Path(temp)/PRODUCT
        for name in [*entries,'app/inventory.json']:
            dest=staged/name
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ROOT/name,dest)
        (staged/'models').mkdir(exist_ok=True)
        verify(staged)
        prepare_assets(staged/'app')
        staged.rename(target)
    print('Đã cài tại',target,flush=True)
    return target


class Log:
    def __init__(self,stream,log):
        self.stream=stream
        self.log=log
    def write(self,s):
        self.log.write(s)
        self.log.flush()
        self.stream.write(s)
        self.stream.flush()
        return len(s)
    def flush(self):
        self.log.flush()
        self.stream.flush()
    def isatty(self):
        return self.stream.isatty()


def setup_runtime():
    if os.name=='nt':
        os.environ['TEAM_SERVER']=str(P/'runtime/llama/llama-server.exe')
        os.environ['TEAM_SERVER_GPU']=str(P/'runtime/vulkan/llama-server.exe')
        os.environ['TEAM_WEIGHTS']=os.environ['TEAM_MODELS']=str(ROOT/'models')
        os.environ.pop('DOI7_OLD',None)
        node=P/'runtime/node/node.exe'
        os.environ['PATH']=os.pathsep.join([str(P/'runtime/python'),str(P/'runtime/node'),os.environ.get('PATH','')])
    else:
        node=Path(os.environ.get('DOI7_NODE') or shutil.which('node')).resolve()
    os.environ['DOI7_NODE']=str(node)
    return node


def workspace(action):
    base=P/'work'
    base.mkdir(exist_ok=True)
    if base.is_symlink() or not base.resolve().is_relative_to(P):
        raise ValueError('Thư mục đầu ra đã chuyển hướng.')
    if action=='--resume' or (action=='--job' and os.environ.get('DOI7_LUOT_MOI')!='1'):
        previous=sorted(d for d in base.glob('17-job-*') if d.is_dir() and not (d/'DA-XUAT.txt').exists())
        # Automatic recovery is for interrupted jobs only. A finalized HOLD
        # or CHECKED result must never silently consume a new build request.
        # Explicit --resume can still inspect/retry an unexported result.
        if action=='--job':
            previous=[d for d in previous if not (d/'HOAN-TAT.txt').exists()]
        if not previous and action=='--resume':
            raise RuntimeError('Không có lượt dở để tiếp tục. Hãy giao việc mới.')
        # A crash before the first trace may leave a newer empty folder.
        # Prefer the newest candidate with traces, retaining the empty
        # fallback for genuinely interrupted jobs that have no traces yet.
        # A genuinely interrupted job (no HOAN-TAT.txt) comes before a
        # finalized HOLD/FAILED one, so --resume recovers it even when a
        # newer finalized run exists.
        def traced(d):
            return any((d/'traces').glob('*.json'))
        out=next((d for key in ((lambda d:not (d/'HOAN-TAT.txt').exists() and traced(d)),traced)
                  for d in reversed(previous) if key(d)),
                 previous[-1] if previous else None)
        if out and (not out.resolve().is_relative_to(base) or any(p.is_symlink() or not p.resolve().is_relative_to(out) for p in out.rglob('*'))):
            raise ValueError('Thư mục cần tiếp tục đã chuyển hướng.')
    else:out=None
    if out is None:
        kind='job' if action=='--job' else 'story' if action=='--story' else 'hardware' if action=='--hardware' else 'test'
        tag=('19-' if kind=='story' else '17-')+kind+'-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'-'
        out=Path(tempfile.mkdtemp(prefix=tag,dir=base))
    for folder in ('traces','checks','run'):
        (out/folder).mkdir(exist_ok=True)
    return out


def launch(out,action,node):
    from build import assemble,atomic
    from deploy import test,job_test,route_failure
    print('Thư mục kết quả',out)
    if action in ('--test','--campaign'):
        data=test(out,node,P,campaign=action=='--campaign')
        print('QA OK',len(data['runs']),'lượt.')
        receipt=persist(P,out,'Thu')
        print('Kết quả tại',receipt/'Kiem-thu-game.json')
        return
    if action in ('--preflight','--hardware'):
        sys.path.insert(0,str(P/'team10'))
        from backend import probe_hardware
        probe=probe_hardware(out)
        print('Luồng CPU có thể dùng',probe['threads'])
        print('GPU dự kiến',', '.join(probe.get('selected',[])) or 'chạy bằng CPU')
        if probe.get('fallback'):
            print('Vulkan',probe['fallback'].get('reason',''))
        receipt=persist(P,out,'May')
        print('Báo cáo thiết bị',receipt/'QA/Hardware.json')
        if action=='--hardware':
            return
    import models17
    db,missing=models17.import_adjacent(P,ROOT)
    if action=='--download':
        db,missing=models17.download(P,missing)
        if missing:
            raise RuntimeError('Chưa xác minh đủ mô hình. Xem nhật ký và thử lại.')
        print('WEIGHTS OK',len(db),'mô hình.',flush=True)
        return
    if missing:
        print('Chưa đủ mô hình. Chưa khởi động suy luận. Còn thiếu',len(missing),'tệp.')
        for path,_,entry in missing:
            print('•',path.name,'hoặc',entry['name'])
        print('Đặt tệp có sẵn vào',ROOT/'models','hoặc chọn tải các mô hình còn thiếu trong ứng dụng.')
        raise SystemExit(2)
    if os.name=='nt':
        import ctypes
        try:
            ctypes.WinDLL('msvcp140.dll')
        except OSError as exc:
            raise RuntimeError('Thiếu Microsoft Visual C++ Redistributable x64. Xem DOC-TOI.txt hoặc https://aka.ms/vs/17/release/vc_redist.x64.exe') from exc
        for binary in (node,os.environ['TEAM_SERVER']):
            probe=subprocess.run([str(binary),'--version'],capture_output=True,stdin=subprocess.DEVNULL,timeout=45)
            if probe.returncode:
                raise RuntimeError('Chưa chạy được '+str(binary)+'. Xem DOC-TOI.txt.')
    print('WEIGHTS OK',len(db),'mô hình.',flush=True)
    import actors, agents
    actors.BASE=out
    # The seven team models come from db. Extra hires of Studio 19 (translator,
    # assistant) are found and hash-checked once by agents.paths.
    extra_paths={};team_paths=agents.paths
    def paths(role):
        if role in db:return db[role]
        if role not in extra_paths:extra_paths[role]=team_paths(role)
        return extra_paths[role]
    actors.paths=agents.paths=paths
    import staff17
    if action=='--preflight':
        print('PREFLIGHT OK')
        return
    if action=='--story':
        return story(out,node)
    # Exceptions inside staff17.work (server exit, lost connection) stay
    # resumable. An Exception after the team has answered is a finished
    # FAILED result: --job must open a new run instead of replaying the same
    # traces and seed, while --resume can still retry it explicitly.
    # KeyboardInterrupt/SystemExit and power loss leave no marker.
    job=staff17.work(out)
    stage='team'
    try:
        if len(set(job['profiles']))!=17 or not job['rules'] or any(r['failed'] or not r['tested'] for r in job['rules'].values()):
            raise RuntimeError('Kết quả đội chưa đủ hoặc luật GameDev chưa đạt.')
        print('Đã kiểm tra phản hồi đầu vào. Bắt đầu ghép trò chơi.')
        stage='build'
        try:
            dest=assemble(out,dev=False,local=True)
        except Exception as exc:
            route_failure(out,exc,'build')
            raise
        stage='job_test'
        data=job_test(out,node)
        stage='audit'
        audit=staff17.audit(out,data)
        evidence=staff17.evidence_gate(out)
    except Exception as exc:
        atomic(out/'HOAN-TAT.txt',json.dumps(dict(system=platform.system(),status='FAILED',version=17,stage=stage,
               error=(type(exc).__name__+': '+str(exc))[:3000],browserConfirmed=False),ensure_ascii=False,indent=2))
        print('AVALON17 FAILED stage='+stage)
        raise
    complete=len(set(audit['profiles']))==19 and audit['agrees'] and evidence['release']=='allow'
    audit['evidenceGate']=evidence['release']
    status='CHECKED' if complete else 'HOLD'
    result=dict(system=platform.system(),status=status,version=17,rules=job['rules'],audit=audit,
                automatedChecks=data['checks'],gameSHA256=sha(dest),browserConfirmed=False)
    atomic(out/'HOAN-TAT.txt',json.dumps(result,ensure_ascii=False,indent=2))
    print('AVALON17',status,'profiles='+str(len(set(audit['profiles']))),'checks='+str(data['checks']))
    result_dir=persist(P,out,'Luot')
    if complete:atomic(out/'DA-XUAT.txt',str(result_dir))
    print('Báo cáo',result_dir/'HOAN-TAT.txt')
    if not complete:
        raise SystemExit(3)
    show(result_dir/GAME)


def story(out,node):
    # Studio 19: the 19 profiles build one story map. The manager grades,
    # teaches and reassigns; accepted packs are kept in story19/packs.
    import staff19
    from build import atomic
    if os.environ.get('DOI7_EXAM'):
        sys.path.insert(0,str(P/'story19'))
        import exam19
        exam19.run(out)
        atomic(out/'HOAN-TAT.txt',(out/'exam.json').read_text(encoding='utf8'))
        print('Báo cáo',persist(P,out,'Ky-thi')/'HOAN-TAT.txt')
        return
    if os.environ.get('DOI7_NOTES'):   # the editor's notes on the translation go back to D13, line by line
        notes=json.loads((P/'story19'/'notes_vi.json').read_text(encoding='utf8'))
        done=[staff19.revise_pack(out/('map%02d'%int(n)),int(n),x) for n,x in notes.items()]
        atomic(out/'HOAN-TAT.txt',json.dumps(dict(version=19,revise=done),ensure_ascii=False,indent=2))
        for x in done:print('SUA',json.dumps(x,ensure_ascii=False),flush=True)
        print('Báo cáo',persist(P,out,'Dich')/'HOAN-TAT.txt')
        return
    if os.environ.get('DOI7_TRANSLATE'):
        done=[staff19.translate_pack(out/('map%02d'%n),n,redo=os.environ.get('DOI7_REDO')=='1') for n in staff19.map_list(os.environ['DOI7_TRANSLATE'])]
        atomic(out/'HOAN-TAT.txt',json.dumps(dict(version=19,translate=done),ensure_ascii=False,indent=2))
        for x in done:print('DICH',json.dumps(x,ensure_ascii=False),flush=True)
        print('Báo cáo',persist(P,out,'Dich')/'HOAN-TAT.txt')
        if any(x['state']=='failed' for x in done):raise SystemExit(3)
        return
    if os.environ.get('DOI7_MAPS'):
        return story_many(out,staff19.map_list(os.environ['DOI7_MAPS']),int(os.environ.get('DOI7_PARALLEL','3')))
    n=staff19.next_map(os.environ.get('DOI7_MAP'))
    print('Studio 19 giao việc map',n,flush=True)
    pack,gate,log=staff19.work(out,n)
    import build19
    build19.report(out)
    dest=build19.assemble(out) if gate['release']=='allow' else None
    status='CHECKED' if gate['release']=='allow' else 'HOLD'
    result=dict(system=platform.system(),status=status,version=19,map=n,gate=gate,
                retakes=sum(len(r['steps'])>1 for r in log),assisted=gate.get('assisted',[]),gameSHA256=sha(dest) if dest else None)
    atomic(out/'HOAN-TAT.txt',json.dumps(result,ensure_ascii=False,indent=2))
    print('AVALON19',status,'map='+str(n),'profiles='+str(gate['profiles']),'traces='+str(gate['traces']))
    result_dir=persist(P,out,'Cot-truyen')
    print('Báo cáo',result_dir/'HOAN-TAT.txt')
    if status!='CHECKED':
        raise SystemExit(3)


def story_many(out,maps,parallel):
    # Several story maps at once: the script is fixed, so maps do not depend on
    # each other. Each map has its own folder, servers and receipts; llama.cpp
    # fits each server's layers into the GPU memory that is free at launch.
    import staff19,build19
    from build import atomic
    from concurrent.futures import ThreadPoolExecutor
    print('Studio 19 giao việc song song các map',maps,'tối đa',parallel,'map một lúc',flush=True)
    def one(n):
        sub=out/('map%02d'%n);sub.mkdir(exist_ok=True)
        try:
            pack,gate,log=staff19.work(sub,n)
            build19.report(sub)
            return dict(map=n,sub=sub,gate=gate,log=log)
        except Exception as exc:
            print('map',n,'lỗi',type(exc).__name__,str(exc)[:300],flush=True)
            return dict(map=n,sub=sub,error=type(exc).__name__+': '+str(exc)[:300])
    with ThreadPoolExecutor(max(1,parallel)) as pool:
        done=list(pool.map(one,maps))
    summary=[]
    for r in done:
        n,sub=r['map'],r['sub']
        if 'error' in r:
            summary.append(dict(map=n,status='FAILED',error=r['error']));continue
        gate=r['gate']
        dest=build19.assemble(sub) if gate['release']=='allow' else None
        status='CHECKED' if dest else 'HOLD'
        result=dict(system=platform.system(),status=status,version=19,map=n,gate=gate,
                    retakes=sum(len(x['steps'])>1 for x in r['log']),assisted=gate.get('assisted',[]),gameSHA256=sha(dest) if dest else None)
        atomic(sub/'HOAN-TAT.txt',json.dumps(result,ensure_ascii=False,indent=2))
        print('AVALON19',status,'map='+str(n),'profiles='+str(gate['profiles']),'traces='+str(gate['traces']),flush=True)
        print('Báo cáo',persist(P,sub,'Cot-truyen')/'HOAN-TAT.txt',flush=True)
        summary.append(dict(map=n,status=status,problems=gate['problems'],vietnamese=gate.get('vietnamese')))
    atomic(out/'HOAN-TAT.txt',json.dumps(dict(version=19,maps=summary),ensure_ascii=False,indent=2))
    print('AVALON19 SONG-SONG',' '.join('%d:%s'%(x['map'],x['status']) for x in summary),flush=True)
    if any(x['status']!='CHECKED' for x in summary):
        raise SystemExit(3)


def main():
    source=ROOT
    action=sys.argv[1] if len(sys.argv)==2 else '--studio' if len(sys.argv)==1 else '?'
    if len(sys.argv)==3 and sys.argv[1]=='--relocated':
        source=Path(sys.argv[2]).resolve(strict=True)
        if sha(source/'app/inventory.json')!=sha(P/'inventory.json'):
            raise ValueError('Gói nguồn đã thay đổi.')
        action='--studio'
    if action not in ('--studio','--job','--story','--test','--campaign','--resume','--verify','--download','--preflight','--play','--hardware','--manager'):
        raise ValueError('Lệnh không hợp lệ.')
    entries=verify(ROOT)
    if action=='--verify':
        return
    if action=='--manager':
        from manager18 import launch as manager
        return manager(P,status_only=False)
    if action=='--play':
        sample=persist(P,P,'Mau')
        show(sample/GAME)
        return
    if not writable_c(ROOT):
        if action!='--studio' or source!=ROOT:
            raise RuntimeError('Cần thư mục có quyền ghi trên ổ C. Chạy BAT-DAU.cmd để cài.')
        dest=migrate(entries)
        args=[str(dest/'app/runtime/python/python.exe'),'-B','-X','utf8',str(dest/'app/boot.py'),'--relocated',str(ROOT)]
        raise SystemExit(subprocess.run(args,cwd=dest).returncode)
    work=P/'work'
    work.mkdir(exist_ok=True)
    tmp=work/'tmp'
    if work.is_symlink() or not work.resolve().is_relative_to(P):
        raise ValueError(work)
    tmp.mkdir(exist_ok=True)
    if tmp.is_symlink() or not tmp.resolve().is_relative_to(P):
        raise ValueError(tmp)
    tempfile.tempdir=str(tmp)
    for key in ['TEMP','TMP','TMPDIR']:
        os.environ[key]=str(tmp)
    node=setup_runtime()
    sys.path.insert(0,str(P/'team11'))
    from runtime import reserve
    with reserve(P/'assets.lock'):
        prepare_assets(P)
    if action=='--studio':
        from ui import studio
        open_studio=getattr(studio,"launch",studio.console)
        if source!=ROOT:
            # Local import is explicit in the one-click installation flow.
            # A failed GGUF import must not prevent opening the bundled game.
            import models17
            try:
                if models17.status(P,source)['adjacent']:
                    print('Đang kiểm tra và đưa các mô hình có sẵn vào ổ C…',flush=True)
                    with reserve(P/'turn.lock'):
                        models17.import_adjacent(P,source)
            except (ValueError,OSError,RuntimeError) as exc:
                print('Chưa nhập được mô hình. Game vẫn sẵn sàng.',exc,flush=True)
        print('Đội 7 Studio',ROOT,flush=True)
        return open_studio(P)
    with reserve(P/'turn.lock'):
        out=workspace(action)
        from build import atomic
        atomic(work/'current.json',json.dumps(dict(folder=out.name,action=action,
               started=datetime.datetime.now(datetime.timezone.utc).isoformat())))
        os.chdir(out)
        source=sys.stdout,sys.stderr
        with (out/'Nhat-ky.txt').open('a',encoding='utf8') as log:
            sys.stdout,sys.stderr=(Log(s,log) for s in source)
            try:
                launch(out,action,node)
            except Exception:
                traceback.print_exc()
                print('Chưa hoàn tất. Xem nhật ký tại',out/'Nhat-ky.txt')
                try:
                    persist(P,out,'Loi')
                except Exception as error:
                    print('Không thể xuất nhật ký ra Downloads',str(error))
                raise SystemExit(1)
            finally:
                sys.stdout,sys.stderr=source


def status_reply():
    # A status poll must not create a work directory, acquire the model lock,
    # block on a multi-GB checksum, or expose local exception details.
    try:
        entries=json.loads((P/'inventory.json').read_text('utf8'))
        for name in ('boot.py','manager18.py','results17.py','models17.py'):
            if sha(P/name)!=entries['app/'+name]:
                raise ValueError('Invalid component')
        from manager18 import launch as manager
        return manager(P,status_only=True)
    except Exception:
        print('DOI7_STATUS_UNAVAILABLE')
        return 1


def managed_run():
    # Fixed commands only. Keep paths, tracebacks and model logs on the PC.
    rc=0
    with open(os.devnull,'w',encoding='utf8') as sink,contextlib.redirect_stdout(sink),contextlib.redirect_stderr(sink):
        try:
            rc=main() or 0
        except SystemExit as exc:
            rc=exc.code if isinstance(exc.code,int) else 1
        except KeyboardInterrupt:
            rc=130
        except Exception:
            rc=1
    print('DOI7_ACTION',sys.argv[1][2:],'exit='+str(rc))
    return status_reply() or rc


if __name__=='__main__':
    try:
        if sys.argv[1:]==['--status']:
            raise SystemExit(status_reply())
        if os.environ.get('DOI7_MANAGER_REPLY')=='1' and sys.argv[1:] in (['--job'],['--resume']):
            raise SystemExit(managed_run())
        raise SystemExit(main())
    except KeyboardInterrupt:
        raise SystemExit(130)
    except Exception as exc:
        print('Không thể tiếp tục.',exc,flush=True)
        if '--studio' not in sys.argv and '--relocated' not in sys.argv:
            traceback.print_exc()
        raise SystemExit(1)

