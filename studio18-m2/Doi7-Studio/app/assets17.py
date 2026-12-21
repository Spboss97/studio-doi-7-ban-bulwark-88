"""Restore duplicate assets using only checksummed local content from this package."""
from pathlib import Path
import base64
import hashlib
import json


def generated(root):
    return json.loads((root/'assets17.json').read_text(encoding='utf8'))


def prepare(root):
    files=generated(root)
    images=None
    for name,digest in files.items():
        path=root/name
        if path.parent not in (root/'art',root/'runtime/vulkan') or path.is_symlink() or path.resolve()!=path:
            raise ValueError('Không dùng đường dẫn đã chuyển hướng '+name)
        if not path.exists():
            if path.parent==root/'art':
                if images is None:
                    html=(root/'Avalon-17.html').read_text(encoding='utf8')
                    mark='\nconst PNG='
                    if html.count(mark)!=1:
                        raise ValueError('Thiếu danh sách tranh của bản mẫu.')
                    images,_=json.JSONDecoder().raw_decode(html,html.index(mark)+len(mark))
                    del html
                header,b64=images[path.stem].split(',',1)
                if path.suffix!='.png' or header!='data:image/png;base64':
                    raise ValueError(name)
                payload=base64.b64decode(b64,validate=True)
            else:
                payload=(root/'runtime/llama'/path.name).read_bytes()
            if hashlib.sha256(payload).hexdigest()!=digest:
                raise RuntimeError('Nguồn không khớp '+name)
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as target:
                target.write(payload)
        with path.open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=digest:
                raise RuntimeError('Sai mã kiểm tra '+name)
    print('ASSETS OK',len(files),flush=True)

