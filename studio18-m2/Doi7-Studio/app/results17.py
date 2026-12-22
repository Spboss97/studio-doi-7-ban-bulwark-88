"""Installation location and per-run results on Windows. No hardcoded Downloads translation."""
from pathlib import Path
import ctypes
import datetime
import hashlib
import json
import os
import shutil
import tempfile
import uuid

PRODUCT='Doi7-Studio'
GAME='Avalon-17.html'
FOLDERID_DOWNLOADS='374DE290-123F-4565-9164-39C4925E467B'
FOLDERID_LOCALAPPDATA='F1B32785-6FBA-4FCF-9D55-7B8E7F157091'


def target():
    local=os.environ.get('LOCALAPPDATA')
    home=Path(local) if local else None
    if not home or not home.is_absolute() or home.drive.upper()!='C:' or not home.is_dir():
        home=known_folder(FOLDERID_LOCALAPPDATA,create=False)
    if home and home.drive.upper()=='C:' and home.is_dir() and home.resolve().drive.upper()=='C:':
        return home.resolve()/PRODUCT
    raise RuntimeError('Không có thư mục LocalAppData thuộc tài khoản trên ổ C. Đã dừng trước khi sao chép.')


def downloads():
    if os.name!='nt':
        # Used only by release QA in its temporary, isolated directory.
        return Path(os.environ['AVALON17_TEST_DOWNLOADS']).resolve(strict=True)
    return known_folder(FOLDERID_DOWNLOADS)


def known_folder(guid_id, create=True):
    shell=ctypes.WinDLL('shell32')
    com=ctypes.WinDLL('ole32')
    get=shell.SHGetKnownFolderPath
    get.argtypes=[ctypes.c_void_p,ctypes.c_uint32,ctypes.c_void_p,ctypes.POINTER(ctypes.c_void_p)]
    get.restype=ctypes.c_long
    com.CoTaskMemFree.argtypes=[ctypes.c_void_p]
    com.CoTaskMemFree.restype=None
    guid=ctypes.create_string_buffer(uuid.UUID(guid_id).bytes_le)
    ptr=ctypes.c_void_p()
    try:
        hr=get(guid,0x8000 if create else 0,None,ctypes.byref(ptr))  # KF_FLAG_CREATE
        if hr!=0 or not ptr.value:
            raise OSError('Windows không trả về thư mục '+guid_id+', HRESULT 0x%08X'%(hr & 0xffffffff))
        return Path(ctypes.wstring_at(ptr.value))
    finally:
        if ptr.value:
            com.CoTaskMemFree(ptr)


def persist(root,source,kind):
    # Use unique names in the actual shell folder (including user redirections).
    parent=downloads()/'Avalon-17'
    parent.mkdir(parents=True,exist_ok=True)
    stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
    folder=Path(tempfile.mkdtemp(dir=parent,prefix=kind+'-'+stamp+'-'))
    def copy(path,name):
        if not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(root):
            raise ValueError('Không sao chép đường dẫn lạ '+str(path))
        dest=folder/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        with path.open('rb') as src,dest.open('xb') as out:
            shutil.copyfileobj(src,out,length=2**20)
    if kind=='Mau':
        copy(root/GAME,GAME)
        copy(root/'checks/production.json','QA/production.json')
        for p in (root/'sample').glob('*'):
            copy(p,p.name if p.name in ('Kiem-thu-game.json','THE-GIOI.json') else 'QA/'+p.name)
    elif kind in ('Cot-truyen','Ky-thi','Dich'):
        copy(source/'HOAN-TAT.txt','HOAN-TAT.txt')
        if (source/'Avalon-Cot-truyen.html').is_file():
            copy(source/'Avalon-Cot-truyen.html','Avalon-Cot-truyen.html')
        if (source/'Doi-ngu-19.html').is_file():
            copy(source/'Doi-ngu-19.html','Doi-ngu-19.html')
        for origin,label in [('checks','QA'),('traces','Phan-hoi'),('run','Lua-chon')]:
            for p in (source/origin).rglob('*.json'):
                copy(p,Path(label)/p.relative_to(source/origin))
    elif kind in ('Luot','Thu','Loi','May'):
        if kind=='Luot':
            copy(source/GAME,GAME)
            copy(source/'HOAN-TAT.txt','HOAN-TAT.txt')
            if (source/'Doi-ngu.html').is_file():
                copy(source/'Doi-ngu.html','Doi-ngu.html')
        if kind=='Thu':
            copy(root/GAME,GAME)
        for p in source.glob('*.json'):
            copy(p,p.name)
        for p in source.glob('*.txt'):
            if p.name!='HOAN-TAT.txt':
                copy(p,p.name)
        for origin,label in [('checks','QA'),('traces','Phan-hoi'),('run','Lua-chon')]:
            for p in (source/origin).rglob('*.json'):
                copy(p,Path(label)/p.relative_to(source/origin))
    else:
        raise ValueError(kind)
    copy(root/'DOC-TOI.txt','DOC-TOI.txt')
    copy(root/'NGUON.txt','NGUON.txt')
    if (folder/GAME).exists():
        with (folder/GAME).open('rb') as f:
            digest=hashlib.file_digest(f,'sha256').hexdigest()
        expected=json.loads(((source if kind=='Luot' else root)/'checks/production.json').read_text('utf-8'))['gameSHA256']
        if digest!=expected:
            raise ValueError('Bản ở Downloads không khớp với bản đã dựng.')
        (folder/'SHA256.txt').write_text(digest+'  '+GAME+'\n',encoding='ascii')
    print('DOWNLOADS',folder,flush=True)
    return folder


def show(out):
    if os.name=='nt':
        try:
            os.startfile(str(out))
            print('Đã gửi yêu cầu mở',out)
        except OSError:
            print('Hãy mở thủ công',out)

