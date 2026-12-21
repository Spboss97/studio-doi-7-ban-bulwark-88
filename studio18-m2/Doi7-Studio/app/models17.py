"""Resolve pinned local GGUFs, import verified offline copies and resume downloads."""
from pathlib import Path
import hashlib
import http.client
import json
import os
import re
import shutil
import sys
import tempfile
import urllib.parse
import urllib.request

# Only process-local reuse. A new preflight always reads the weight data again.
_verified = {}
_WINDOWS = os.name == 'nt'
_BUFFER = 4 * 1024**2


def digest(path):
    path = Path(path)
    def signature():
        st = path.stat()
        return path, st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns
    key = signature()
    if key not in _verified:
        with path.open('rb') as f:
            result = hashlib.file_digest(f, 'sha256').hexdigest()
        if key != signature():
            raise OSError('Tệp đang thay đổi, chờ đồng bộ xong rồi thử lại ' + str(path))
        _verified[key] = result
    return _verified[key]


def _store(root):
    root = Path(root).resolve()
    return (root.parent if root.name.lower() == 'app' else root) / 'models'


def _mkdir(folder):
    if _WINDOWS and folder.resolve().drive.upper() != 'C:':
        raise ValueError('Thư mục đích phải nằm trên ổ C.')
    if folder.is_symlink() or folder.resolve() != folder.absolute():
        raise ValueError('Thư mục mô hình đã chuyển hướng ' + str(folder))
    folder.mkdir(exist_ok=True)


def _entries(root):
    catalog = json.loads((Path(root) / 'upgrade/models.json').read_text(encoding='utf8'))
    if not catalog:
        raise ValueError('Danh mục mô hình trống.')
    for role, meta in catalog.items():
        repo, rev = meta['repo'], meta['revision']
        if (not re.fullmatch(r'[\w-][\w.-]*/[\w-][\w.-]*', repo) or
                not re.fullmatch('[0-9a-f]{40}', rev) or not meta['files']):
            raise ValueError('Thông tin nguồn sai cho ' + role)
        for entry in meta['files']:
            names = list(dict.fromkeys([entry.get('local', entry['name']), entry['name']]))
            if not all(re.fullmatch(r'[\w-][\w.-]*\.gguf', n) for n in names):
                raise ValueError('Sai tên tệp ' + role)
            if (not re.fullmatch('[0-9a-f]{64}', entry['sha256']) or
                    type(entry['size']) is not int or entry['size'] <= 0):
                raise ValueError('Sai thông số kiểm tra ' + role)
            url = 'https://huggingface.co/' + repo + '/resolve/' + rev + '/' + entry['name']
            yield role, names, url, entry


def locations(root):
    root = Path(root).resolve()
    store = _store(root)
    paths = [store, store / 'verified', root / 'models']
    if _WINDOWS:
        versions = ['Doi7-Avalon-17', 'Doi7-Avalon-16', 'Doi7-Avalon', 'Doi7-13',
                    'Doi7-11', 'Doi7-10', 'Doi7-09']
        parents = [store.parent.parent, Path('C:/')]
        paths.extend(p / v / 'models' for p in parents for v in versions if p.drive.upper() == 'C:')
    else:
        paths.extend(Path(os.environ[k]) for k in ('TEAM_MODELS', 'TEAM_WEIGHTS') if os.environ.get(k))
    return list(dict.fromkeys(paths))


def _adjacent(source):
    if not source:
        return []
    source = Path(source).resolve()
    if source.is_file():
        source = source.parent
    paths = [source / 'models', source.parent / 'models', source / 'offline/models',
             source.parent / 'offline/models']
    # Explorer may create one extra folder when extracting the distribution.
    if source.name.casefold() == 'doi7-studio' and source.parent.name.casefold().startswith('doi7'):
        paths.append(source.parent.parent / 'models')
    return list(dict.fromkeys(paths))


def _find(folders, names, entry, full, local=True):
    for folder in folders:
        for name in names:
            path = folder / name
            try:
                if not path.is_file() or path.is_symlink():
                    continue
                path = path.resolve()
                if local and _WINDOWS and path.drive.upper() != 'C:':
                    continue
                if path.stat().st_size == entry['size'] and (not full or digest(path) == entry['sha256']):
                    return path
                if full:
                    print('Giữ nguyên tệp không khớp', path, flush=True)
            except OSError as exc:
                if full:
                    print('Không đọc được', path, exc, flush=True)
    return None


def status(root, source=None):
    """Size-only startup estimate. Never used to authorize inference."""
    local, nearby, store = locations(root), _adjacent(source), _store(root)
    result = dict(total=0, present=0, adjacent=0, missing=0, total_bytes=0,
                  available_bytes=0, adjacent_bytes=0, missing_bytes=0,
                  free_bytes=shutil.disk_usage(store.parent).free, directory=str(store))
    for _, names, _, entry in _entries(root):
        result['total'] += 1
        result['total_bytes'] += entry['size']
        if _find(local, names, entry, False):
            kind, size = 'present', 'available_bytes'
        elif _find(nearby, names, entry, False, False):
            kind, size = 'adjacent', 'adjacent_bytes'
        else:
            kind, size = 'missing', 'missing_bytes'
        result[kind] += 1
        result[size] += entry['size']
    return result


def _destination(store, name):
    path = store / name
    return store / 'verified' / name if path.exists() or path.is_symlink() else path


def inspect(root):
    folders, store = locations(root), _store(root)
    db, missing = {}, []
    for role, names, url, entry in _entries(root):
        db.setdefault(role, [])
        print('Kiểm tra SHA-256', role, names[0], flush=True)
        path = _find(folders, names, entry, True)
        if path:
            db[role].append(path)
        else:
            missing.append((_destination(store, names[0]), url, entry))
    return db, missing


def _prepare(root, target):
    store = _store(root)
    if target.parent not in (store, store / 'verified'):
        raise ValueError('Sai thư mục mô hình.')
    _mkdir(store)
    if target.parent != store:
        _mkdir(target.parent)
    if target.exists() or target.is_symlink():
        raise FileExistsError('Giữ nguyên tệp hiện có ' + str(target))


def _publish(temp, target, entry):
    if temp.stat().st_size != entry['size'] or digest(temp) != entry['sha256']:
        raise ValueError('Tệp sai kích thước hoặc SHA-256 ' + str(temp))
    if _WINDOWS:
        temp.rename(target)  # Windows refuses an existing destination.
    else:
        os.link(temp, target)
        temp.unlink()


def import_adjacent(root, source):
    """Use local C copies first, then import only the absent entries."""
    db, missing = inspect(root)
    folders = _adjacent(source)
    imported = 0
    for target, _, entry in missing:
        names = list(dict.fromkeys([target.name, entry['name']]))
        src = _find(folders, names, entry, True, False)
        if not src:
            continue
        _prepare(root, target)
        print('Dùng mô hình ngoại tuyến', src, flush=True)
        if src.stat().st_dev == target.parent.stat().st_dev:
            try:
                os.link(src, target)
            except OSError as exc:
                if _WINDOWS and src.drive.upper() == 'C:':
                    raise OSError('Không tạo được liên kết trên ổ C. Giữ nguyên ' + str(src)) from exc
            else:
                imported += 1
                continue
        if shutil.disk_usage(target.parent).free < entry['size'] + 256 * 1024**2:
            raise OSError('Thiếu dung lượng cho ' + str(target))
        with tempfile.NamedTemporaryFile(dir=target.parent, suffix='.part', delete=False) as out:
            tmp = Path(out.name)
            try:
                with src.open('rb') as stream:
                    shutil.copyfileobj(stream, out, _BUFFER)
                out.close()
                _publish(tmp, target, entry)
            finally:
                out.close()
                tmp.unlink(missing_ok=True)
        imported += 1
    return inspect(root) if imported else (db, missing)


def _partial(target):
    path = target.with_suffix('.gguf.partial')
    if path.is_symlink() or (path.exists() and (not path.is_file() or path.stat().st_nlink != 1)):
        raise ValueError('Tệp tải dở không an toàn ' + str(path))
    return path


def _quarantine(path):
    # Preserve an invalid partial without blocking a fresh request on retry.
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=path.name + '.', suffix='.bad', delete=False) as f:
        backup = Path(f.name)
    path.replace(backup)
    print('Giữ bản tải dở không khớp tại', backup, flush=True)


def _fetch_once(target, url, entry):
    tmp, total = _partial(target), entry['size']
    offset = tmp.stat().st_size if tmp.exists() else 0
    if offset > total or (offset == total and digest(tmp) != entry['sha256']):
        _quarantine(tmp)
        offset = 0
    if offset < total:
        print('Tải', target.name, 'từ byte', offset, '/', total, flush=True)
        request = urllib.request.Request(url, headers={'Range': 'bytes=%d-' % offset} if offset else {})
        with urllib.request.urlopen(request, timeout=180) as response:
            if urllib.parse.urlsplit(response.geturl()).scheme != 'https':
                raise RuntimeError('Nguồn không dùng HTTPS.')
            if response.status == 206:
                expected = 'bytes %d-%d/%d' % (offset, total - 1, total)
                if response.headers.get('Content-Range') != expected:
                    raise ValueError('Vùng dữ liệu tiếp tục không hợp lệ. Đã giữ tệp dở.')
            elif response.status == 200:
                if offset:
                    print('Máy chủ yêu cầu tải lại từ đầu.', flush=True)
                    _quarantine(tmp)
                    offset = 0
            else:
                raise RuntimeError('Máy chủ trả về HTTP ' + str(response.status))
            if response.headers.get('Content-Length') and int(response.headers['Content-Length']) != total - offset:
                raise ValueError('Máy chủ trả về kích thước không đúng.')
            with tmp.open('ab' if tmp.exists() else 'xb') as out:
                while chunk := response.read(_BUFFER):
                    if offset + len(chunk) > total:
                        raise ValueError('Vượt kích thước dự kiến.')
                    out.write(chunk)
                    offset += len(chunk)
                    if offset // (100 * 1024**2) > (offset - len(chunk)) // (100 * 1024**2):
                        print('  %d / %d MB' % (offset // 10**6, total // 10**6), flush=True)
    if tmp.stat().st_size < total:
        raise OSError('Tải chưa xong. Chọn tải lại để tiếp tục từ phần đã lưu.')
    if digest(tmp) != entry['sha256']:
        _quarantine(tmp)
        raise ValueError('Tệp tải về sai SHA-256. Chọn tải lại để thử lại.')
    _publish(tmp, target, entry)


def _fetch(target,url,entry):
    # Retry interrupted downloads from the partial bytes; validation errors
    # involving HTTPS or invalid ranges still stop rather than bypass checks.
    for attempt in range(3):
        try:return _fetch_once(target,url,entry)
        except (OSError,http.client.IncompleteRead) as exc:
            if attempt==2:raise
            print('Tải gián đoạn; thử tiếp từ phần đã lưu',target.name,flush=True)

def download(root, missing):
    """Single GUI opt-in or terminal confirmation. No network before that action."""
    db, needed = inspect(root)
    if not needed:
        return db, needed
    # Recompute destinations and URLs from the pinned catalog, never from user paths.
    selected = {entry['sha256'] for _, _, entry in missing}
    pending = [row for row in needed if row[2]['sha256'] in selected]
    if not pending:
        return db, needed
    total = sum(e['size'] for _, _, e in pending)
    print('Thiếu', len(pending), 'tệp. Tải tối đa %.3f GB từ Hugging Face.' % (total / 1e9), flush=True)
    if os.environ.get('DOI7_STUDIO_OPTIN') != 'confirmed':
        if not sys.stdin or not sys.stdin.isatty() or input('Nhập TAI để tải, Enter để hủy. ').strip() != 'TAI':
            print('Dừng trước khi tải.')
            raise SystemExit(2)
    remaining = 0
    for target, _, entry in pending:
        _prepare(root, target)
        tmp = _partial(target)
        used = tmp.stat().st_size if tmp.exists() else 0
        remaining += entry['size'] - used if 0 <= used < entry['size'] else entry['size']
    if shutil.disk_usage(_store(root)).free < remaining + 256 * 1024**2:
        raise OSError('Thiếu dung lượng trống cho mô hình trên ổ cài đặt.')
    for target, url, entry in pending:
        try:
            _fetch(target, url, entry)
        except OSError as exc:
            raise OSError('Tải gián đoạn. Chọn tải lại để tiếp tục ' + target.name + '. ' + str(exc)) from exc
    return inspect(root)
