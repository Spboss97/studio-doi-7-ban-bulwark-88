"""Đội 7 Studio: standard-library Win32 desktop and accessible console fallback."""
from pathlib import Path
import collections
import ctypes as c
import os
import queue
import subprocess
import sys
import threading
import time

TITLE = 'Đội 7 Studio'
ACTIONS = {
    'play':'Chơi Avalon',
    'job':'Giao việc cho cả đội',
    'resume':'Tiếp tục lượt dở',
    'preflight':'Kiểm tra mô hình',
    'download':'Tải mô hình còn thiếu',
    'hardware':'Kiểm tra CPU và GPU',
    'test':'Kiểm thử game',
    'campaign':'Thử chiến dịch 100 ải',
    'log':'Mở nhật ký',
    'downloads':'Mở Tải xuống',
    'manager':'Quản lý cùng ChatGPT',
    'folder':'Mở thư mục đang dùng',
}
ROSTER = [
    ('G01   S01','Đọc luật và cân bằng','Qwen3 1.7B'),
    ('G02   S02','Đọc hành vi đối thủ','Granite 4.0 H Micro'),
    ('G03   S03','Lập trình GameDev','Qwen2.5 Coder 7B'),
    ('G04   S04','Văn học và truyền thuyết','SmolLM2 360M'),
    ('G05   S05','Kịch bản và hội thoại','Qwen2.5 0.5B'),
    ('G06   S06','Hình ảnh và chuyển động','Qwen3 VL 2B'),
    ('G07   S07','Kiểm định chất lượng','Qwen3 4B'),
    ('T08   M09','Tìm lỗi và giám sát sửa lỗi','Nhiều mô hình'),
    ('H10   N11   B12','Nhân vật, quái và trùm','Kịch bản và hình ảnh'),
]
TASKS = tuple(ACTIONS)[:8]+('manager',)
VC_URL='https://aka.ms/vs/17/release/vc_redist.x64.exe'
COLORS = dict(ink='#091523',rail='#101e2e',pane='#132538',border='#2b4358',
              field='#0c1928',text='#f4f1e6',muted='#b8c9d8',gold='#f0c985',
              teal='#86dbc6',focus='#ffffff',warn='#ffae93')

def vc_ready():
    if os.name=='nt':
        try:c.WinDLL('msvcp140.dll')
        except OSError:return False
    return True

def model_status(root):
    from models17 import status
    return status(root,root.parent)

def readiness(root):
    try:
        s=model_status(root)
        n,total=s['present']+s['adjacent'],s['total']
        if s['missing']:
            return f"{n}/{total} tệp tìm thấy  ·  Thiếu {s['missing_bytes']/1e9:.2f} GB"
        return f"{n}/{total} tệp tìm thấy  ·  Chưa kiểm tra mã tệp"
    except Exception:
        return 'Dùng Kiểm tra mô hình để xem tình trạng'

def latest_log(root):
    work=root/'work'
    paths=[p for p in work.glob('*/Nhat-ky.txt') if p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(work.resolve())]
    return max(paths,key=lambda p:p.stat().st_mtime_ns,default=None)

def last_lines(root):
    try:
        path=latest_log(root)
        if path:
            with path.open('rb') as handle:
                handle.seek(max(0,path.stat().st_size-8192))
                return [path.parent.name,*handle.read().decode('utf-8','replace').splitlines()[-12:]]
    except OSError:
        pass
    return ['Chơi Avalon ngay cả khi chưa có mô hình.',
            'Để dựng bản mới, kiểm tra mô hình rồi giao việc cho cả đội.',
            'Phản hồi và báo cáo được lưu trong Tải xuống.']

def open_result(root,action):
    if action=='log':
        path=latest_log(root)
        if not path:raise FileNotFoundError('Chưa có nhật ký. Hãy chạy một tác vụ trước.')
    elif action=='folder':path=root.parent
    elif action=='downloads':
        from results17 import downloads
        base=downloads()
        path=base/'Avalon-17'
        if not path.is_dir():path=base
    else:raise ValueError(action)
    if os.name=='nt':os.startfile(str(path))
    elif action=='log':print('\n'.join(last_lines(root)))
    return str(path)

def command(root,action):
    if action not in TASKS:raise ValueError('Tác vụ không hợp lệ.')
    python=root/'runtime/python/python.exe' if os.name=='nt' else Path(sys.executable)
    return [str(python),'-B','-X','utf8',str(root/'boot.py'),'--'+action]

def environment(download=False):
    env=os.environ.copy()
    env.pop('DOI7_STUDIO_OPTIN',None)
    env.pop('DOI7_MANAGER_REPLY',None)
    if download:env['DOI7_STUDIO_OPTIN']='confirmed'
    env['PYTHONUNBUFFERED']='1'
    return env

def outcome(action,code):
    if not code:
        return {'job':'Đội đã hoàn tất và xuất kết quả','resume':'Đã hoàn tất lượt dở',
                'manager':'Đã lưu báo cáo quản lý tại máy','play':'Đã gửi yêu cầu mở game','preflight':'Mô hình đã qua kiểm tra',
                'hardware':'Đã xuất báo cáo CPU và GPU','download':'Đã kiểm tra tệp tải về'
               }.get(action,'Đã hoàn tất kiểm thử')
    if code==2:return 'Thiếu mô hình. Chọn Tải mô hình còn thiếu'
    if code==3:return 'Cần xem lại kết quả kiểm thử'
    return f'Tác vụ chưa hoàn tất · mã {code}'

def run_task(root,action,events,confirmed=False):
    try:
        if action=='download' and not confirmed:raise PermissionError('Chưa xác nhận tải.')
        with subprocess.Popen(command(root,action),cwd=root,env=environment(confirmed and action=='download'),
                              stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                              encoding='utf-8',errors='replace',creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0)) as proc:
            for line in proc.stdout:
                events.put(('line',line.rstrip()[:900]))
            code=proc.wait()
    except Exception as exc:
        events.put(('line',str(exc)))
        code=1
    events.put(('done',code))

def console(root):
    print('\n'+TITLE+'  /  Avalon · 19 hồ sơ · 7 mô hình')
    print('Thư mục đang dùng',root.parent)
    print('Quản lý cùng ChatGPT mở báo cáo tại máy. Bạn chọn nội dung gửi cho ChatGPT.')
    if not vc_ready():print('Thiếu Visual C++ x64. Vẫn chơi được game. Hỗ trợ từ Microsoft',VC_URL)
    for seat,label,model in ROSTER:
        print(f'{seat:<16} {label:<30} {model}')
    while True:
        print('\n'+readiness(root))
        for i,label in enumerate(ACTIONS.values(),1):print(f'{i:2}. {label}')
        print(' 0. Đóng Studio')
        try:answer=input('Chọn tác vụ bằng số rồi nhấn Enter  ').strip()
        except (EOFError,KeyboardInterrupt):return
        if answer in ('0','q','Q'):return
        if answer not in {str(i+1) for i in range(len(ACTIONS))}:continue
        action=tuple(ACTIONS)[int(answer)-1]
        try:
            if action in TASKS:
                run=subprocess.run(command(root,action),cwd=root,env=environment())
                print(outcome(action,run.returncode))
            else:print(open_result(root,action))
        except (Exception,KeyboardInterrupt) as exc:print('Không hoàn tất tác vụ.',exc)


def native(root,testing=False):
    # Every HWND, HDC, pointer and return value has its native width on Windows x64.
    from ctypes import wintypes as w
    P=c.c_void_p
    U=w.UINT
    I=c.c_int
    S=c.c_wchar_p
    WP=c.c_size_t
    LP=c.c_ssize_t
    R=w.RECT
    PR=c.POINTER(R)
    CALLBACK=c.WINFUNCTYPE(LP,P,U,WP,LP)

    class WindowClass(c.Structure):
        _fields_=[('style',U),('proc',CALLBACK),('classExtra',I),('windowExtra',I),
                  ('module',P),('icon',P),('cursor',P),('brush',P),('menu',S),('name',S)]
    class Draw(c.Structure):
        _fields_=[('kind',U),('id',U),('item',U),('action',U),('state',U),
                  ('hwnd',P),('dc',P),('box',R),('data',WP)]
    class Startup(c.Structure):
        _fields_=[('version',U),('debug',P),('noThread',I),('noCodecs',I)]

    user=c.WinDLL('user32',use_last_error=True)
    gdi=c.WinDLL('gdi32',use_last_error=True)
    kernel=c.WinDLL('kernel32',use_last_error=True)
    def bind(dll,name,out,*args):
        fn=getattr(dll,name)
        fn.restype=out
        fn.argtypes=args
        return fn
    def u(name,out,*args):return bind(user,name,out,*args)
    module=bind(kernel,'GetModuleHandleW',P,S)(None)
    register=u('RegisterClassW',w.ATOM,c.POINTER(WindowClass))
    unregister=u('UnregisterClassW',I,S,P)
    create=u('CreateWindowExW',P,U,S,S,U,I,I,I,I,P,P,P,P)
    destroy=u('DestroyWindow',I,P)
    show=u('ShowWindow',I,P,I)
    default=u('DefWindowProcW',LP,P,U,WP,LP)
    begin=u('BeginPaint',P,P,P)
    end=u('EndPaint',I,P,P)
    fill=u('FillRect',I,P,PR,P)
    frame=u('FrameRect',I,P,PR,P)
    draw=u('DrawTextW',I,P,S,I,PR,U)
    focusrect=u('DrawFocusRect',I,P,PR)
    update=u('InvalidateRect',I,P,PR,I)
    send=u('SendMessageW',LP,P,U,WP,LP)
    settext=u('SetWindowTextW',I,P,S)
    gettext=u('GetWindowTextW',I,P,P,I)
    enable=u('EnableWindow',I,P,I)
    ask=u('MessageBoxW',I,P,S,S,U)
    timer=u('SetTimer',WP,P,WP,U,P)
    killtimer=u('KillTimer',I,P,WP)
    postquit=u('PostQuitMessage',None,I)
    getmsg=u('GetMessageW',I,c.POINTER(w.MSG),P,U,U)
    translate=u('TranslateMessage',I,c.POINTER(w.MSG))
    dispatch=u('DispatchMessageW',LP,c.POINTER(w.MSG))
    dialog=u('IsDialogMessageW',I,P,c.POINTER(w.MSG))
    rgb=lambda hexvalue:int.from_bytes(bytes.fromhex(hexvalue.lstrip('#')),'little')
    brush=bind(gdi,'CreateSolidBrush',P,U)
    color=bind(gdi,'SetTextColor',U,P,U)
    background=bind(gdi,'SetBkColor',U,P,U)
    transparent=bind(gdi,'SetBkMode',I,P,I)
    delete=bind(gdi,'DeleteObject',I,P)
    select=bind(gdi,'SelectObject',P,P,P)
    createfont=bind(gdi,'CreateFontW',P,*([I]*5+[U]*8+[S]))
    fonts={}
    brushes={}
    work=R()
    if not u('SystemParametersInfoW',I,U,U,P,U)(48,0,c.byref(work),0):raise c.WinError(c.get_last_error())
    scale=min(1.0,(work.right-work.left-28)/1050,(work.bottom-work.top-58)/704)
    if scale<0.62:raise RuntimeError('Màn hình nhỏ. Chuyển sang trình đơn văn bản.')
    px=lambda n:round(scale*n)
    def rectangle(x,y,width,height):
        return R(px(x),px(y),px(x+width),px(y+height))
    def ink(key):
        code=COLORS.get(key,key)
        if code not in brushes:brushes[code]=brush(rgb(code))
        return brushes[code]
    def font(size,bold=False,face='Segoe UI'):
        key=(size,bold,face)
        if key not in fonts:
            fonts[key]=createfont(-max(10,px(size)),0,0,0,600 if bold else 400,0,0,0,1,0,0,5,0,face)
        return fonts[key]
    def text(dc,box,label,size=15,tone='text',bold=False,center=False,face='Segoe UI'):
        color(dc,rgb(COLORS[tone]))
        transparent(dc,1)
        previous=select(dc,font(size,bold,face))
        draw(dc,label,-1,c.byref(box),0x8000|0x800|0x20|4|int(center))
        select(dc,previous)
    def block(dc,x,y,width,height,key):
        fill(dc,c.byref(rectangle(x,y,width,height)),ink(key))
    def label(dc,x,y,width,height,string,*style):
        text(dc,rectangle(x,y,width,height),string,*style)
    # GDI+ is included in Windows. A missing picture leaves a usable text banner.
    image=P()
    token=WP()
    try:
        gdip=c.WinDLL('gdiplus')
        startup=bind(gdip,'GdiplusStartup',I,c.POINTER(WP),c.POINTER(Startup),P)
        shutdown=bind(gdip,'GdiplusShutdown',None,WP)
        load_image=bind(gdip,'GdipLoadImageFromFile',I,S,c.POINTER(P))
        free_image=bind(gdip,'GdipDisposeImage',I,P)
        canvas=bind(gdip,'GdipCreateFromHDC',I,P,c.POINTER(P))
        quality=bind(gdip,'GdipSetInterpolationMode',I,P,I)
        picture=bind(gdip,'GdipDrawImageRectRectI',I,P,P,*([I]*9+[P]*3))
        free_canvas=bind(gdip,'GdipDeleteGraphics',I,P)
        if startup(c.byref(token),c.byref(Startup(1,None,0,0)),None)==0:
            load_image(str(root/'art'/'cover.png'),c.byref(image))
    except (OSError,AttributeError):
        pass
    events=queue.Queue()
    history=collections.deque(last_lines(root),maxlen=220)
    installed='Mở thư mục  ·  '+str(root.parent)
    titles=dict(ACTIONS,folder=installed)
    buttons={}
    edit=None
    task=None
    side={}
    error=None
    since=0
    mood='teal'
    runtime_available=vc_ready()
    status='Chọn tác vụ' if runtime_available else 'Thiếu Visual C++ x64 cho mô hình'
    if not runtime_available:
        mood='warn'
        history.extend(['Vẫn có thể chơi game. Đội AI cần Microsoft Visual C++ x64.', 'Chọn liên kết này trong nhật ký và sao chép vào trình duyệt.',VC_URL])
    models=readiness(root)
    play_ready=(root/'Avalon-17.html').is_file()
    actions=tuple(ACTIONS)
    layout=[(24,178,275,43),(24,230,275,43),(24,282,275,43),
            (24,373,275,43),(24,425,275,43),
            (24,516,275,43),(24,568,275,43),(24,620,275,43),
            (733,507,128,35),(871,507,152,35),
            (350,456,243,40),(350,662,673,31)]

    def panel(dc):
        block(dc,0,0,1050,704,'ink')
        block(dc,0,0,1050,125,'pane')
        block(dc,0,124,1050,2,'gold')
        block(dc,0,126,324,578,'rail')
        block(dc,323,126,1,578,'border')
        if image.value:
            graphics=P()
            if canvas(dc,c.byref(graphics))==0:
                try:
                    quality(graphics,7)
                    picture(graphics,image,px(555),0,px(495),px(124),360,85,1300,326,2,None,None,None)
                finally:free_canvas(graphics)
            block(dc,554,0,2,124,'gold')
        else:
            label(dc,580,30,430,62,'A V A L O N',34,'gold',False,True,'Georgia')
        label(dc,28,13,500,25,'A V A L O N     /     X Ư Ở N G   T R Ò   C H Ơ I',13,'gold',True)
        label(dc,26,34,512,53,TITLE,38,'text',True)
        label(dc,29,86,514,24,('Game có sẵn   ·   ' if play_ready else 'Thiếu game   ·   ')+models,15,'teal' if play_ready else 'warn')
        for y,heading in [(141,'TRÒ CHƠI'),(336,'MÔ HÌNH AI'),(479,'THIẾT BỊ VÀ KIỂM THỬ')]:
            label(dc,25,y,274,30,heading,13,'gold',True)
        label(dc,350,140,665,38,'19 hồ sơ làm việc trên 7 mô hình',24,'text',True)
        label(dc,350,178,668,24,'G là bản gốc, S là bản sao. Năm chuyên viên cùng dùng các mô hình của đội.',15,'muted')
        for i,(ids,name,model) in enumerate(ROSTER):
            y=205+27*i
            block(dc,350,y,673,27,'pane' if i%2==0 else 'rail')
            label(dc,364,y,140,27,ids,14,'teal' if i<7 else 'gold',True)
            label(dc,500,y,275,27,name,15,'text')
            label(dc,777,y,238,27,model,15,'muted')
        label(dc,350,501,370,36,status,17,mood,True)
        label(dc,606,455,416,41,'Báo cáo tại máy. Bạn chọn nội dung gửi cho ChatGPT.',14,'muted')
    def button(item):
        action=actions[item.id-101]
        play=action=='play'
        selected=bool(item.state&1)
        disabled=bool(item.state&4)
        main=action in ('job','manager')
        tone,bg,line=('muted','rail','border') if disabled else (
            ('ink','teal' if selected else 'gold','gold') if play else
            ('text','#21535d' if selected else '#19434b','#60a99e') if main else
            ('text','#29445e' if selected else '#1a3046','#3b566e'))
        fill(item.dc,c.byref(item.box),ink(bg))
        frame(item.dc,c.byref(item.box),ink(line))
        text(item.dc,item.box,titles[action],16 if item.id<109 else 14,tone,True,True)
        if item.state&16:
            box=item.box
            inset=R(box.left+4,box.top+4,box.right-4,box.bottom-4)
            focusrect(item.dc,c.byref(inset))


    def refresh_log():
        settext(edit,'\r\n'.join(history))
        send(edit,0xb1,0x7fffffff,0x7fffffff)  # EM_SETSEL
        send(edit,0xb7,0,0)  # EM_SCROLLCARET
    def mark(hwnd,title,tone):
        nonlocal status,mood
        status,mood=title,tone
        settext(hwnd,TITLE+'   ·   '+title)
        area=rectangle(346,495,381,49)
        update(hwnd,c.byref(area),False)
    def controls(busy):
        for k in TASKS:
            separate=k in ('play','manager') and k!=task
            enable(buttons[k],k not in side and (not busy or separate) and (k!='play' or play_ready))
    def click(hwnd,choice):
        nonlocal task,since
        if choice not in TASKS:
            try:open_result(root,choice)
            except Exception as exc:ask(hwnd,str(exc),TITLE,0x40)
            return
        # Playing the sample and reading a report never acquire the inference lock.
        if choice in side or choice==task:return
        if task:
            if choice in ('play','manager'):
                side[choice]=queue.Queue()
                controls(True)
                threading.Thread(target=run_task,args=(root,choice,side[choice]),daemon=True).start()
            return
        confirmed=False
        if choice=='download':
            try:
                state=model_status(root)
                maxbytes=state['total_bytes']
                available=state['missing_bytes']
                note=f'Theo kích thước, còn thiếu khoảng {available/1e9:.2f} GB.'
            except Exception as exc:
                ask(hwnd,'Chưa đọc được danh mục mô hình.\n'+str(exc),TITLE,0x30)
                return
            question=(note+f'\n\nSau khi kiểm tra, chỉ tải các tệp còn thiếu từ Hugging Face '
                      f'(tối đa {maxbytes/1e9:.2f} GB). Có thể phát sinh phí dữ liệu.\n\n'
                      'Thư mục lưu\n'+str(root.parent/'models')+'\n\nBạn muốn tải ngay?')
            if ask(hwnd,question,'Đồng ý tải mô hình?',0x124)!=6:return
            confirmed=True
        task=choice
        since=time.monotonic()
        controls(True)
        history.clear()
        history.append('Đang thực hiện  ·  '+ACTIONS[task])
        mark(hwnd,ACTIONS[task]+'  ·  00:00','gold')
        refresh_log()
        threading.Thread(target=run_task,args=(root,choice,events,confirmed),daemon=True,name='studio-job').start()
    def progress(hwnd):
        nonlocal task,models
        changed=False
        for _ in range(250):
            try:kind,value=events.get_nowait()
            except queue.Empty:break
            changed=True
            if kind=='line':
                history.append(value)
                if 'msvcp140' in value.lower() or 'visual c++' in value.lower():
                    history.append('Microsoft Visual C++ x64   https://aka.ms/vs/17/release/vc_redist.x64.exe')
                continue
            title=outcome(task,value)
            history.append('—   '+title)
            models=readiness(root) if task!='preflight' or value else 'Mô hình đã qua kiểm tra'
            mark(hwnd,title,'teal' if value==0 else 'warn')
            task=None
            controls(False)
            update(hwnd,None,False)
        for choice in list(side):
            for _ in range(60):
                try:kind,value=side[choice].get_nowait()
                except queue.Empty:break
                changed=True
                if kind=='done':
                    del side[choice]
                    history.append('—   '+outcome(choice,value))
                    controls(task is not None)
                    break
                history.append(value)
        if changed:refresh_log()
        if task:
            seconds=int(time.monotonic()-since)
            line=f'{ACTIONS[task]}  ·  {seconds//60:02}:{seconds%60:02}'
            if line!=status:mark(hwnd,line,'gold')
    @CALLBACK
    def window(hwnd,msg,wp,lp):
        nonlocal error
        try:
            if msg==0x14:return 1  # WM_ERASEBKGND
            if msg==0x0f:
                paint=c.create_string_buffer(128)
                dc=begin(hwnd,paint)
                try:panel(dc)
                finally:end(hwnd,paint)
                return 0
            if msg==0x2b and 101<=wp<=100+len(actions):
                button(c.cast(lp,c.POINTER(Draw)).contents)
                return 1
            if msg in (0x138,0x133):
                color(wp,rgb(COLORS['muted']))
                background(wp,rgb(COLORS['field']))
                return int(ink('field'))
            if msg==0x111 and 101<=wp<=100+len(actions):
                choice=actions[wp-101]
                if buttons.get(choice)==lp:click(hwnd,choice)
                return 0
            if msg==0x113:
                progress(hwnd)
                return 0
            if msg==0x10:
                if task or side:
                    ask(hwnd,'Tác vụ vẫn đang chạy. Hãy đợi đến khi tác vụ kết thúc để giữ kết quả.',TITLE,0x40)
                    return 0
                destroy(hwnd)
                return 0
            if msg==2:
                killtimer(hwnd,1)
                if not testing:postquit(0)
                return 0
            return default(hwnd,msg,wp,lp)
        except Exception as exc:
            error=exc
            if not testing:postquit(1)
            return 0

    name='Doi7Studio'+str(id(window))
    klass=WindowClass(3,window,0,0,module,u('LoadIconW',P,P,P)(None,32512),
                      u('LoadCursorW',P,P,P)(None,32512),None,None,name)
    if not register(c.byref(klass)):raise c.WinError(c.get_last_error())
    hwnd=None
    try:
        style=0x00ca0000|0x02000000  # Caption, system menu, minimize, clip child controls.
        framebox=rectangle(0,0,1050,704)
        if not u('AdjustWindowRect',I,PR,U,I)(c.byref(framebox),style,False):raise c.WinError(c.get_last_error())
        width=framebox.right-framebox.left
        height=framebox.bottom-framebox.top
        hwnd=create(0,name,TITLE,style,(work.left+work.right-width)//2,(work.top+work.bottom-height)//2,
                    width,height,None,None,module,None)
        if not hwnd:raise c.WinError(c.get_last_error())
        for i,(k,location) in enumerate(zip(actions,layout)):
            child=create(0,'BUTTON',titles[k],0x5001000b,*map(px,location),hwnd,i+101,module,None)
            if not child:raise c.WinError(c.get_last_error())
            buttons[k]=child
            send(child,0x30,font(15,True),0)
        edit=create(0x200,'EDIT','',0x50a108c4,px(350),px(551),px(673),px(100),hwnd,201,module,None)
        if not edit:raise c.WinError(c.get_last_error())
        send(edit,0x30,font(14,False,'Segoe UI'),0)
        send(edit,0xc5,250000,0)
        controls(False)
        refresh_log()
        if not timer(hwnd,1,220,None):raise c.WinError(c.get_last_error())
        capture=testing and os.environ.get('DOI7_UI_CAPTURE')=='1'
        if not testing or capture:
            show(hwnd,5)
            u('UpdateWindow',I,P)(hwnd)
            u('SetFocus',P,P)(buttons['play'] if play_ready else buttons['job'])
        if testing:
            # Draw the banner and all controls even on a hidden desktop.
            dc=u('GetDC',P,P)(hwnd)
            try:
                panel(dc)
                for i,(key,child) in enumerate(buttons.items()):
                    value=c.create_unicode_buffer(32768)
                    if not gettext(child,value,len(value)) or value.value!=titles[key]:
                        raise ValueError('Sai tên nút '+key)
                    button(Draw(4,101+i,0,1,0,child,dc,rectangle(*layout[i]),0))
            finally:u('ReleaseDC',I,P,P)(hwnd,dc)
            if error:raise error
            if not capture:return dict(buttons=len(buttons),cover=bool(image.value),visible=False)
        stop=time.monotonic()+10 if testing else None
        message=w.MSG()
        while True:
            alive=getmsg(c.byref(message),None,0,0)
            if alive<0:raise c.WinError(c.get_last_error())
            if alive==0 or (stop and time.monotonic()>=stop):break
            if message.message==0x100 and message.wParam in (13,32) and message.hWnd in buttons.values():
                if not message.lParam&(1<<30):send(message.hWnd,0xf5,0,0)
                continue
            if not dialog(hwnd,c.byref(message)):
                translate(c.byref(message))
                dispatch(c.byref(message))
        if error:raise error
        if testing:return dict(buttons=len(buttons),cover=bool(image.value),visible=True)
    finally:
        if hwnd and u('IsWindow',I,P)(hwnd):destroy(hwnd)
        unregister(name,module)
        for handle in (*fonts.values(),*brushes.values()):delete(handle)
        if image.value:free_image(image)
        if token.value:shutdown(token)

def selftest(root):
    return native(Path(root).resolve(),testing=True)

def launch(root):
    root=Path(root).resolve()
    if os.name=='nt' and os.environ.get('DOI7_CONSOLE')!='1':
        try:return native(root)
        except Exception as exc:
            print('Không mở được giao diện đồ họa. Đang chuyển sang trình đơn văn bản.',str(exc))
    return console(root)

