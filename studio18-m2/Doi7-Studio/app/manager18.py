"""Read-only job inspection. Private receipts and exceptions are never printed."""
from pathlib import Path
from html import escape
from datetime import datetime
import os, sys, re, json, tempfile, secrets

NAMES={
 'G01':'Tốc độ và phạm vi giao chiến','S01':'Đội hình và nhịp giao chiến',
 'G02':'Chiêu thức của sói, cung thủ, kỵ sĩ','S02':'Nhện, pháp sư và hồi sinh',
 'G03':'Lập trình hệ số độ khó','S03':'Lập trình cách chia đội',
 'G04':'Mở đầu hành trình','S04':'Điềm báo và lời nguyền',
 'G05':'Phe phái và lời thề','S05':'Tên các mức khó',
 'G06':'Dấu hiệu nhận biết quái','S06':'Nhịp bước, vỗ cánh và lấy đà',
 'H10':'Nhân vật Cai và thế thương','N11':'Hình thể và dáng đi của quái',
 'B12':'Trang phục và tuyệt chiêu trùm',
 'T08':'Chạy thử và phát hiện lỗi','M09':'Phân việc sửa lỗi và kiểm tra lại',
 'G07':'Duyệt bản đồ, di chuyển và độ khó','S07':'Duyệt kỹ năng quái và trùm'
}
TASKS={'--job':'Dựng Avalon','--resume':'Tiếp tục dựng Avalon','--hardware':'Kiểm tra thiết bị',
 '--campaign':'Thử chiến dịch','--test':'Thử trò chơi','--preflight':'Kiểm tra mô hình','--download':'Tải mô hình'}
TESTS={'recount':'Đếm lại ấn sau hồi sinh','roundtrip':'Lưu và tải lại tiến độ','frames':'Đo các khớp khi di chuyển'}
OWNERS={'combat':'Chiến đấu','interface':'Giao diện','motion':'Chuyển động'}
COMMANDS=[('AVALON-STATUS','TRANG-THAI.cmd','Đọc tóm tắt'),('AVALON-JOB','GIAO-VIEC.cmd','Giao một lượt mới'),
 ('AVALON-RESUME','TIEP-TUC.cmd','Tiếp tục lượt dở')]
def num(v):
 return v if type(v) is int and 0<=v<10**12 else 0
def obj(v):return v if isinstance(v,dict) else {}
def rows(v):return [r for r in v if isinstance(r,dict)] if isinstance(v,list) else []
def safe(path):
 try:return path.is_absolute() and path.resolve(strict=True)==path and not path.is_symlink()
 except (OSError,ValueError,RuntimeError):return False
def text(path,cap=1500000):
 try:
  if safe(path) and path.is_file():
   with path.open('rb') as stream:
    stream.seek(max(0,path.stat().st_size-cap))
    return stream.read(cap).decode('utf-8','replace')
 except OSError:pass
 return ''
def load(path):
 try:return json.loads(text(path))
 except (ValueError,RecursionError):return None
def stamp(path):
 try:return path.stat().st_mtime_ns if safe(path) else 0
 except OSError:return 0
def busy(path):
 if not safe(path):return False
 try:
  with path.open('r+b') as stream:
   if os.name=='nt':
    import msvcrt
    try:msvcrt.locking(stream.fileno(),msvcrt.LK_NBLCK,1)
    except OSError as exc:return True if exc.errno in (11,13,35,36) else None
    msvcrt.locking(stream.fileno(),msvcrt.LK_UNLCK,1)
   else:
    import fcntl
    try:fcntl.flock(stream,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:return True
    fcntl.flock(stream,fcntl.LOCK_UN)
 except OSError:return None
 return False
def people(data):
 return {i for i in data if isinstance(i,str) and i in NAMES} if isinstance(data,list) else set()
def person(role):
 name=str(role).partition('-')[0].upper()
 return name if name in NAMES else None
def hardware(dirs):
 reports=[d/'checks/Hardware.json' for d in dirs]
 for f in sorted(reports,key=stamp,reverse=True):
  rs=rows(obj(load(f)).get('runs'))
  if not rs:continue
  r=rs[-1]
  devices=rows(r.get('devices'))
  driver='Chỉ mới dò thiết bị' if r.get('type')=='probe' else 'Chưa xác nhận suy luận'
  used=[q for q in rows(r.get('completions')) if q.get('backend') in ('cpu','vulkan')]
  offload=max([0]+[num(q.get('layersOffloaded')) for q in rows(r.get('attempts')) if q.get('backend')=='vulkan' and q.get('status')=='ready'])
  if used:
   if used[-1]['backend']=='cpu':driver='CPU đã phản hồi' + (' sau khi Vulkan gặp lỗi' if r.get('fallback') else '')
   elif offload:driver='Vulkan đã phản hồi · '+str(offload)+' lớp trên GPU'
  if r.get('failure'):driver='Lỗi suy luận'
  return str(num(r.get('threads')) or '?')+' luồng CPU · '+str(len(devices))+' thiết bị Vulkan được phát hiện · '+driver
 return 'Chưa có báo cáo thiết bị'
def summarize(root):
 p=Path(root).resolve()
 work=p/'work'
 doing=busy(p/'turn.lock')
 jobs=[q for q in work.glob('17-*-*') if q.is_dir() and safe(q) and re.fullmatch(r'17-(?:job|test|hardware)-[a-zA-Z0-9_-]+',q.name)] if safe(work) else []
 curr=obj(load(work/'current.json'))
 latest=max(jobs,key=lambda q:max(stamp(q/'Nhat-ky.txt'),stamp(q)),default=None)
 chosen=next((q for q in jobs if q.name==curr.get('folder')),None)
 # A running --resume can refer to an older folder. Never replace it with
 # the most recent successful build while that lock is held.
 if chosen and (doing or latest is None or stamp(work/'current.json')>=stamp(latest/'Nhat-ky.txt')):latest=chosen
 action=str(curr.get('action','')) if chosen and chosen==latest else ''
 if action not in TASKS:
  action='--job' if latest and latest.name.startswith('17-job-') else '--test' if latest else ''
 active=bool(doing and chosen and chosen==latest)
 if doing and not active:latest=None;action=''
 live=latest or work/'__none__'
 checks=live/'checks'
 log=text(live/'Nhat-ky.txt',64000)
 work_info=obj(load(checks/'work17.json'))
 end=obj(load(live/'HOAN-TAT.txt'))
 audit=obj(end.get('audit'))
 qa=obj(load(live/'Kiem-thu-game.json'))
 explicit=rows(obj(load(checks/'repair-routing.json')).get('tickets'))
 lead=rows(load(checks/'lead-review.json'))
 routed=rows(load(checks/'test-routing.json'))
 profile=people(audit.get('profiles'))
 checked=people(work_info.get('profiles'))
 gate=obj(load(checks/'Nghiem-thu-ho-so.json'))
 finish=end.get('status')=='CHECKED' and profile==set(NAMES) and audit.get('agrees') is True and gate.get('release')=='allow'
 failed=end.get('status') in ('HOLD','FAILED') or 'Traceback (most recent call last)' in log or 'Chưa hoàn tất.' in log
 activity={i:'Chưa có phiếu' for i in NAMES}
 receipts=0
 tr=live/'traces'
 if safe(tr):
  for path in tr.glob('*.json'):
   trace=obj(load(path))
   role=person(trace.get('role'))
   if not role:continue
   receipts+=1
   try:
    from team10.backend import trace_ready
    valid=trace_ready(path,trace.get('role',''),trace.get('key',''))
   except (ValueError,TypeError,OSError,ImportError,KeyError):valid=False
   if valid:activity[role]='Đã phản hồi'
   else:activity[role]='Cần kiểm tra'
 for name in checked:
  if activity[name]=='Đã phản hồi':activity[name]='Đã duyệt đầu vào'
 for name in ['G07','S07']:
  vote=obj(obj(audit.get('votes')).get(name)).get('vote')
  if vote=='pass':activity[name]='Duyệt đạt'
  if vote=='fail':activity[name]='Đề nghị sửa'
 current_run=rows(obj(load(checks/'Hardware.json')).get('runs'))
 if active and current_run:
  h=current_run[-1];who=person(h.get('role'))
  if who and not h.get('completions') and not h.get('failure'):activity[who]='Đang xử lý'
 tasks={}
 for t in routed+lead+explicit:
  case,owner=str(t.get('test')),str(t.get('owner',t.get('assignOnFailure')))
  if case not in TESTS or owner not in OWNERS:continue
  tasks[case]=(TESTS[case],OWNERS[owner], 'Đã đạt' if t.get('passed') is True else 'Cần sửa và thử lại')
 if finish and not active:
  for k,(task,owner,state) in list(tasks.items()):
   if any(r.get('test')==k and r.get('passed') is True for r in lead):tasks[k]=(task,owner,'Đã đạt')
 training=rows(load(checks/'training.json'))
 for role in ['G03','S03']:
  history=[row for row in training if row.get('actor')==role]
  if history and any(num(r.get('failed')) for r in history):
   good=history[-1].get('failed')==0 and num(history[-1].get('tested'))>0
   tasks[role]=(NAMES[role],role,'Đã đạt' if good else 'Cần sửa và thử lại')
   if not good:activity[role]='Cần kiểm tra'
 for role in ('H10','N11','B12'):
  check=obj(load(checks/(role+'-poses.json')))
  if check.get('issues'):
   tasks[role]=('Kiểm tra tư thế',role,'Đã đạt' if check.get('remaining')==[] else 'Cần sửa và thử lại')
 pending=sum(x[2]!='Đã đạt' for x in tasks.values())
 expected=0;present=0;adjacent=0
 try:
  from models17 import status
  stock=status(p,p.parent)
  expected=num(stock.get('total'));present=num(stock.get('present'));adjacent=num(stock.get('adjacent'))
 except (ImportError,OSError,ValueError,TypeError,KeyError,RuntimeError):pass
 status='Chưa giao việc'
 info='Chọn Giao việc trong Studio để bắt đầu.'
 if doing:
  status='Đang chạy'
  info='Đang chuẩn bị tác vụ.' if not latest else 'Đang thu phản hồi và kiểm tra.'
  if action in ('--job','--resume'):
   if checked:info='Đang ghép và kiểm tra trò chơi.'
   if qa:info='Đang chờ kết luận QA hoặc xuất kết quả.'
  elif action:info=TASKS[action]
 elif latest:
  status='Chưa hoàn tất';info='Kiểm tra nhật ký rồi tiếp tục lượt dở.'
  if finish and safe(live/'DA-XUAT.txt'):
   status='Đạt kiểm tra tự động';info='Đã xuất kết quả. Cần kiểm tra hình ảnh và thao tác khi chơi.'
  elif finish:
   status='Chưa xuất xong';info='Đã đạt QA. Kiểm tra thư mục Tải xuống.'
  elif 'Chưa đủ mô hình.' in log or 'Chưa khởi động suy luận' in log:
   status='Thiếu mô hình';info='Bổ sung các tệp còn thiếu rồi kiểm tra lại.'
  elif failed or pending:
   status='Cần xử lý'
   if safe(live/'Loi-cau-truc.txt'):info='Kiểm tra cấu trúc giao diện thất bại.'
   elif safe(live/'Loi-game.txt'):info='Kiểm thử trò chơi thất bại.'
   elif pending:info='Xem danh sách cần sửa và chạy lại phép thử.'
   elif 'Chưa đủ nhân sự' in log:info='Có hồ sơ chưa qua bài kiểm tra đầu vào.'
   elif 'Sai tư thế' in log or 'Cần sửa động tác' in log:info='Chưa đạt kiểm tra các góc chuyển động.'
   elif 'Server exit' in log or 'Server not ready' in log:info='Máy chủ mô hình chưa khởi động được.'
   elif 'Visual C++' in log:info='Cần kiểm tra thư viện Visual C++ x64.'
   elif 'Không thể xuất' in log:info='Chưa ghi được kết quả vào thư mục Tải xuống.'
   elif end.get('status')=='HOLD':info='Đội QA chưa phê duyệt bản dựng.'
   else:info='Tác vụ báo lỗi. Mở nhật ký tại máy để xem chi tiết.'
  elif action in ('--test','--campaign') and qa and 'QA OK' in log:
   status='Kiểm thử đạt';info='Đã xuất kết quả kiểm thử.'
  elif action=='--preflight' and 'PREFLIGHT OK' in log:
   status='Đủ mô hình';info='Đã xác minh các tệp cho lượt kiểm tra này.'
  elif action=='--hardware' and current_run:
   status='Đã dò thiết bị';info='Chỉ số sử dụng thực tế cần một lượt suy luận.'
  elif action=='--download' and expected and present==expected:
   status='Đã có tệp';info='Chạy kiểm tra mô hình để xác minh nội dung.'
 if doing is None:status='Chưa rõ trạng thái';info='Không đọc được khóa tác vụ.'
 running=sum(s not in ('Chưa có phiếu','Đang xử lý') for s in activity.values())
 comparison='Chưa quét được tệp' if not expected else f'{present}/{expected} tệp đúng kích thước'
 if adjacent:comparison+=' · '+str(adjacent)+' tệp có thể nhập'
 data=dict(root=p.parent,job=latest,task=TASKS.get(action,'Khởi động Studio'),status=status,info=info,activity=activity,
           responses=running,checks=num(end.get('automatedChecks')) or num(qa.get('checks')),tasks=list(tasks.values()),
           hardware=hardware(jobs),models=comparison,pending=pending,receipts=receipts,finished=finish and not doing)
 return data
def brief(d):
 selected=[i for i,v in d['activity'].items() if v in ('Cần kiểm tra','Đề nghị sửa','Đang xử lý')]
 return '\n'.join([
  'Đội 7 Studio 18 · '+d['task']+' · '+d['status'],d['info'],
  f"{d['responses']}/19 hồ sơ có phản hồi · {d['receipts']} phiếu · {d['checks']} điều kiện đã kiểm tra.",
  d['models']+'.',d['hardware']+'.',
  *(['Hồ sơ cần theo dõi · '+', '.join(selected)] if selected else []),
  'Số việc chờ sửa hoặc thử lại · '+str(d['pending']),
  *[' · '.join(row) for row in d['tasks'] if row[2]!='Đã đạt']
 ])

STYLE="""
:root{color-scheme:dark;--ink:#091522;--light:#fff4df;--mid:#b4c7cd;--gold:#f0ca88;--aqua:#8de0d0;--line:#294150;--mut:#89a6b4}
*{box-sizing:border-box}
body{background:radial-gradient(ellipse at 84% 0%,#1b4147 0,transparent 560px),var(--ink);color:var(--light);font:16px/1.55 "Segoe UI",Arial,sans-serif;margin:0}
main{max-width:1170px;margin:auto;padding:29px 32px 72px}
.top,.row,.section-head,nav,.number,.brand,.counter,.job{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
.top,.section-head,.job,.counter{justify-content:space-between}
.brand,.eyebrow{color:var(--gold);text-transform:uppercase;font-weight:700;font-size:11px;letter-spacing:2.4px}
.brand svg{width:36px}.top{border-bottom:1px solid #986f416b;padding-bottom:19px}.stamp{color:var(--mid);font-size:13px}
header{display:grid;grid-template-columns:1.26fr 1fr;gap:36px;align-items:center;margin:27px 0 23px}
h1,h2,h3{margin:0;font-family:Georgia,serif;line-height:1.22}h1{font-size:clamp(34px,5.7vw,58px);margin:8px 0 10px}
h2{font-size:26px}h3{font-size:19px;margin:0 0 9px}
p{margin:8px 0 12px;color:var(--mid)}
a,.copy{display:inline-flex;justify-content:center;align-items:center;gap:7px;text-decoration:none;font-size:14px;font-weight:650;min-height:41px;padding:8px 14px;cursor:pointer;background:#193846;border:1px solid #446471;color:var(--light);border-radius:7px}
a:hover,.copy:hover{border-color:var(--gold)}a:first-child,.copy.main{background:linear-gradient(#f7d99b,#e7b965);color:#271c0d;border-color:#ffedbb}
nav{gap:7px;margin-top:18px}
.panel{background:#102332;border:1px solid var(--line);border-radius:13px;padding:21px}
.panel.focus{border-color:#9b835652;background:linear-gradient(120deg,#192e3e,#0c1e2a)}
.big{font:700 41px/1.25 Georgia,serif;margin-bottom:6px}
.number{justify-content:space-between;color:var(--mid);font-size:14px;gap:5px}
.number strong{color:var(--aqua)}
.meter{display:flex;gap:4px;margin:14px 0 16px}.meter i{height:8px;background:#315063;flex:1;border-radius:2px}.meter .lit{background:var(--aqua)}
.path{font:13px/1.6 Consolas,monospace;color:var(--mut);overflow-wrap:anywhere;border-top:1px solid var(--line);padding-top:14px}
.path b{font:600 13px "Segoe UI",sans-serif;color:var(--gold);margin-right:8px}
.split{display:grid;grid-template-columns:minmax(0,1.04fr) minmax(0,.96fr);gap:18px;margin:23px 0}
.pill{display:inline-block;padding:2px 8px;border:1px solid #3d5869;color:var(--mid);border-radius:20px;font:600 12px/1.6 "Segoe UI",sans-serif;white-space:nowrap}
.good{color:var(--aqua);background:#12373c;border-color:#286357}
.warn{background:#372a25;color:#ffd691;border-color:#885b3b}
.section-head{margin:16px 0}.section-head small{color:var(--mid)}
.job{border-bottom:1px solid var(--line);padding:9px 0;font-size:14px}
.job small{display:block;color:var(--mid)}.job:last-child{border-bottom:0}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.member{display:grid;grid-template-columns:44px 1fr;gap:8px;align-items:center;padding:12px;background:#102332;border:1px solid var(--line);border-radius:8px}
.member .id{font:700 17px Georgia,serif;color:var(--gold)}
.member span{font-size:14px}.member b{display:block;color:var(--aqua);font-size:12px;font-weight:500}
.member b.dim{color:var(--mut)}
textarea{width:100%;padding:12px;background:#071727;border:1px solid #385161;border-radius:7px;font:14px/1.55 Consolas,monospace;color:#daf1ed;resize:vertical;margin-bottom:8px;overflow-wrap:anywhere}
.detail{font-size:13px;color:var(--mid)}.setup{margin-top:22px}summary{font-size:18px;color:var(--gold);font-weight:600;cursor:pointer}
.cmd{padding:16px 0;border-top:1px solid var(--line);display:grid;grid-template-columns:168px 1fr auto;gap:14px;align-items:center}
.cmd:last-child{padding-bottom:0}.cmd strong{font-size:14px}.cmd small{display:block;color:var(--mid)}
.cmd textarea{margin:0}.msg{font-size:13px;color:var(--aqua)}.tiny{font-size:13px}
:focus-visible{outline:3px solid var(--gold);outline-offset:3px}
@media(max-width:900px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}header,.split{grid-template-columns:1fr;gap:14px}.cmd{grid-template-columns:1fr}.cmd .copy{justify-self:start}}
@media(max-width:550px){.grid{grid-template-columns:1fr}main{padding:20px 14px}.panel{padding:15px}.top{gap:6px}.stamp{display:block}nav a{flex:1}.section-head{gap:6px}}
"""
COPY="""document.addEventListener('click',async e=>{
 const b=e.target.closest('[data-copy]');if(!b)return;
 const t=document.getElementById(b.dataset.copy);t.focus();t.select();
 const m=document.getElementById(b.dataset.copy+'-msg');
 let ok=false;
 try{await navigator.clipboard.writeText(t.value);ok=true}
 catch(_){try{ok=document.execCommand('copy')}catch(_){}}
 m.textContent=ok?'Đã sao chép.':'Đã chọn nội dung. Nhấn Ctrl+C để sao chép.';
});"""
def pathlink(path,label):
 if path and safe(path):
  return '<a href="'+escape(path.as_uri())+'">'+escape(label)+'</a>'
 return ''
def copier(name,value,button,height=2,primary=False):
 field=f'<textarea id="{name}" readonly aria-label="{escape(button)}" rows="{height}">'+escape(value)+'</textarea>'
 return field+'<div><button type="button" data-copy="'+name+'" class="copy'+(' main' if primary else '')+'">'+escape(button)+'</button> <span id="'+name+'-msg" class="msg" role="status"></span></div>'
def registration(package):
 boxes=[]
 for i,(name,filename,note) in enumerate(COMMANDS):
  file=package/'Quan-ly'/filename
  if not safe(file):cmd='Không tìm thấy tệp lệnh tại thư mục đang chạy.'
  elif any(c in str(file) for c in ('%','"',chr(10),chr(13))):cmd='Chuyển thư mục sang đường dẫn không chứa dấu phần trăm hoặc dấu ngoặc kép rồi mở lại báo cáo.'
  else:
   command='cmd.exe /d /v:off /s /c ""'+str(file)+'""'
   cmd=copier('cmd'+str(i),command,'Sao chép lệnh')
  boxes.append('<div class="cmd"><div><strong>'+name+'</strong><small>'+note+'</small></div>'+cmd+'</div>')
 return ''.join(boxes)
def rendered(d,download):
 e=escape
 root=d['root'];app=root/'app';job=d['job']
 target=None
 if job:
  try:
   request=Path(text(job/'DA-XUAT.txt',4096).strip())
   if request.is_absolute() and request.parent==download and request.name.startswith('Luot-') and safe(request):
    target=request
  except (ValueError,OSError):pass
 nav=pathlink(target/'Avalon-17.html','Chơi bản đã dựng') if target and d['finished'] else ''
 nav+=pathlink(app/'Avalon-17.html','Chơi bản mẫu')+pathlink(root,'Thư mục đang chạy')
 if target:nav+=pathlink(target,'Xem kết quả')
 if job:nav+=pathlink(job,'Hồ sơ lượt')+pathlink(job/'Nhat-ky.txt','Nhật ký riêng')
 members=''
 for key,name in NAMES.items():
  v=d['activity'][key];cl=' class="dim"' if v=='Chưa có phiếu' else ''
  members+=f'<article class="member"><div class="id">{key}</div><span>{e(name)}<b{cl}>{e(v)}</b></span></article>'
 tickets=''
 for label,owner,state in d['tasks']:
  tickets+='<div class="job"><div>'+e(label)+'<small>'+e(owner)+'</small></div><span class="pill '+('good' if state=='Đã đạt' else 'warn')+'">'+e(state)+'</span></div>'
 if not tickets:tickets='<p>Chưa có phiếu phân công sửa lỗi hoặc thử lại trong lượt này.</p>'
 nonce=secrets.token_hex(12)
 now=datetime.now().strftime('%H:%M · %d/%m/%Y')
 meter=''.join('<i class="lit"></i>' if i<d['responses'] else '<i></i>' for i in range(19))
 return f"""<!doctype html><html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none';base-uri 'none';form-action 'none';style-src 'unsafe-inline';script-src 'nonce-{nonce}'">
<title>Đội 7 Studio · Bảng điều hành</title><style>{STYLE}</style></head>
<body><main>
<div class="top"><div class="brand"><svg viewBox="0 0 42 48" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M21 2 39 10 36 31 21 46 6 31 3 10Z M21 2V12 M7 13 21 20 35 13 M21 20V37 M7 28 21 37 35 28"/><path fill="currentColor" d="M21 9 24 19 21 29 18 19Z"/></svg>Đội 7 Studio 18</div><span class="stamp">Bản chụp lúc {now}</span></div>
<header><div><div class="eyebrow">Avalon · {e(d['task'])}</div><h1>{e(d['status'])}</h1>
<p>{e(d['info'])}</p><nav>{nav}</nav></div>
<section class="panel focus"><div class="number"><span><strong class="big">{d['responses']}</strong> / 19 hồ sơ có phản hồi</span><span>{d['receipts']} phiếu</span></div>
<div class="meter">{meter}</div><div class="number"><span>Điều kiện đã kiểm tra</span><strong>{d['checks']}</strong></div>
<div class="number"><span>Mô hình</span><strong>{e(d['models'])}</strong></div><p class="tiny">Báo cáo thiết bị gần nhất · {e(d['hardware'])}</p></section></header>
<div class="path"><b>Thư mục đang chạy</b>{e(str(root))}</div>
<div class="split"><section class="panel"><div class="job"><h2>Sửa lỗi và thử lại</h2><span class="pill {'warn' if d['pending'] else 'good'}">{d['pending']} việc chờ</span></div>
{tickets}<p class="detail">T08 chọn phép thử. M09 phân người xử lý khi có lỗi. Mở lại mục quản lý trong Studio để xem tiến độ mới nhất.</p></section>
<section class="panel"><h2>Bàn giao cho ChatGPT</h2><p class="detail">ChatGPT quản lý trong cuộc trò chuyện khi bạn gửi bản tóm tắt. Studio chạy quy trình cục bộ và không đăng nhập ngầm.</p>
{copier('share',brief(d),'Sao chép tóm tắt',6,True)}
<p class="detail">Chỉ chia sẻ phần tóm tắt trên. Báo cáo đầy đủ và nhật ký chứa đường dẫn riêng trên máy.</p></section></div>
<div class="section-head"><h2>Phân công trong đội</h2><small>19 hồ sơ dùng chung 7 mô hình · G bản gốc · S bản sao</small></div>
<div class="grid">{members}</div>
<details class="panel setup"><summary>Đăng ký lệnh cố định với TRIGGERcmd</summary>
<p>Chỉ đăng ký nếu bạn muốn cho phép điều khiển từ xa. Trong Command Editor, chọn Add Command. Điền đúng tên vào Trigger, dán lệnh vào Command và lưu. Chọn Ground <b>foreground</b>, Return Output <b>true</b>, Allow Parameters <b>false</b> và Quote Parameters <b>false</b>. Kiểm tra AVALON-STATUS trước khi giao việc.</p>
<p class="detail">Báo cáo này không tự đăng ký lệnh. AVALON-JOB khởi động một lượt suy luận và có thể dùng nhiều tài nguyên. AVALON-RESUME tiếp tục lượt chưa xuất kết quả.</p>
{registration(root)}</details>
</main><script nonce="{nonce}">{COPY}</script></body></html>"""
def launch(root,status_only=False):
 try:
  d=summarize(root)
  print(brief(d),flush=True)
  if status_only:return 0
  from results17 import downloads
  base=downloads()/'Avalon-17';base.mkdir(exist_ok=True,parents=True)
  out=Path(tempfile.mkdtemp(dir=base,prefix='Quan-ly-'+datetime.now().strftime('%Y%m%d-%H%M%S')+'-'))
  page=out/'Bang-dieu-hanh.html'
  page.write_text(rendered(d,base),encoding='utf8')
  print('Bảng điều hành',page,flush=True)
  if os.name=='nt':
   try:os.startfile(str(page))
   except OSError:
    if not page.is_file():raise
    print('Đã lưu báo cáo. Windows chưa mở được trình duyệt. Hãy mở thủ công tệp HTML sau bằng Edge hoặc Chrome.',flush=True)
    print(page,flush=True)
  return 0
 except Exception:
  print('Chưa đọc được trạng thái Đội 7. Kiểm tra gói và quyền ghi tại máy.',flush=True)
  return 1
