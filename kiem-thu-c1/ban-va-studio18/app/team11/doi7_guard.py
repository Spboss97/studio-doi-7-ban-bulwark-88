"""Đội 7 · lớp bảo vệ điều phối và QA (bản vá C1, 21/12/2026).

Không cần thư viện ngoài. Mọi hàm chỉ đọc/ghi trong thư mục được truyền vào.
1. Mô hình: kiểm mọi vị trí ứng viên, báo đủ từng tệp thiếu/sai, không để một bản hỏng che bản tốt.
2. Tải tiếp: tệp .partial rỗng, quá cỡ, đủ cỡ nhưng sai mã, hoặc máy chủ bỏ qua Range đều tự xử lý; tệp hỏng được cách ly, không xóa.
3. Ghi kết quả nguyên tử: một lượt bị cắt giữa chừng không để lại JSON dở.
4. Tiếp tục lượt dựng: cùng công việc dùng lại thư mục lượt chưa xong, các phiếu đã có bằng chứng không phải hỏi lại.
5. Nghiệm thu hồ sơ: chỉ công nhận khi từng phiếu có tệp vết hợp lệ (đúng mô hình, kết thúc 'stop', JSON đúng schema).
"""
import datetime, hashlib, json, os, tempfile
from pathlib import Path

# ---------------------------------------------------------------- ghi/đọc an toàn

def atomic_write_text(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix='.' + path.name + '.', suffix='.tmp')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def atomic_write_json(path, value):
    atomic_write_text(path, json.dumps(value, ensure_ascii=False, indent=1) + '\n')


def read_json_safe(path):
    """Trả (giá_trị, lỗi). lỗi là None, 'missing' hoặc 'truncated'."""
    path = Path(path)
    if not path.is_file():
        return None, 'missing'
    try:
        return json.loads(path.read_text(encoding='utf-8')), None
    except (ValueError, UnicodeDecodeError):
        return None, 'truncated'


def heal_traces(folder, log=print):
    """Cách ly mọi tệp vết .json không đọc được (bị cắt khi mất điện) để lượt tiếp tục hỏi lại phần đó."""
    moved = []
    folder = Path(folder)
    if not folder.is_dir():
        return moved
    for p in sorted(folder.glob('*.json')):
        if p.is_symlink():
            continue
        rec, err = read_json_safe(p)
        if err or not isinstance(rec, dict) or not {'role', 'key', 'request', 'finish', 'answer'} <= set(rec):
            dest = quarantine(p, 'cat-giua-chung')
            moved.append(dest.name)
            log('Cách ly vết hỏng', p.name, '->', dest.name)
    return moved


def quarantine(path, reason):
    """Đổi tên tệp hỏng thành <tên>.hong-<lý do>-<n> để giữ bằng chứng và cho phép làm lại."""
    path = Path(path)
    n = 1
    while True:
        dest = path.with_name(f'{path.name}.hong-{reason}-{n}')
        if not dest.exists():
            path.rename(dest)
            return dest
        n += 1

# ---------------------------------------------------------------- mô hình

def sha256_file(path, cache=None):
    path = Path(path)
    st = path.stat()
    key = f'{path.resolve()}|{st.st_size}|{st.st_mtime_ns}'
    if cache is not None and key in cache:
        return cache[key]
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(2 ** 22), b''):
            h.update(block)
    digest = h.hexdigest()
    if cache is not None:
        cache[key] = digest
    return digest


def _load_cache(folder):
    data, err = read_json_safe(Path(folder) / '.sha256-cache.json')
    return data if isinstance(data, dict) else {}


def scan_models(config, folders, cache_dir=None):
    """config: nội dung models.json. folders: danh sách thư mục theo thứ tự ưu tiên.
    Trả báo cáo {'ok': {tên: đường dẫn}, 'missing': [...], 'bad': [...], 'shadowed': [...]}.
    Một tệp chỉ 'missing' khi không vị trí nào có bản đúng; bản sai được liệt kê nhưng không chặn bản đúng ở chỗ khác."""
    folders = [Path(f) for f in folders]
    cache = _load_cache(cache_dir) if cache_dir else None
    report = {'ok': {}, 'missing': [], 'bad': [], 'shadowed': []}
    for role, model in config.items():
        for spec in model['files']:
            names = list(dict.fromkeys([spec.get('local', spec['name']), spec['name']]))
            good, bad = None, []
            for folder in folders:
                for name in names:
                    p = folder / name
                    if not p.is_file() or p.is_symlink():
                        continue
                    size = p.stat().st_size
                    if size != spec['size']:
                        bad.append({'role': role, 'file': spec['name'], 'path': str(p), 'reason': f'sai kích thước {size} thay vì {spec["size"]}'})
                    elif sha256_file(p, cache) != spec['sha256']:
                        bad.append({'role': role, 'file': spec['name'], 'path': str(p), 'reason': 'sai SHA-256'})
                    elif good is None:
                        good = p
            key = spec.get('local', spec['name'])
            if good is not None:
                report['ok'][key] = str(good)
                report['shadowed'].extend(bad)
            else:
                report['bad'].extend(bad)
                report['missing'].append({'role': role, 'file': spec['name'], 'local': key, 'size': spec['size'],
                                          'had_bad_copy': bool(bad)})
    if cache_dir and cache is not None:
        try:
            atomic_write_json(Path(cache_dir) / '.sha256-cache.json', cache)
        except OSError:
            pass
    return report


def describe(report):
    lines = []
    for m in report['missing']:
        lines.append(f"THIẾU  {m['role']:12} {m['local']} ({m['size']:,} byte)" + (' · chỉ tìm thấy bản sai' if m['had_bad_copy'] else ''))
    for b in report['bad']:
        lines.append(f"SAI    {b['role']:12} {b['path']} · {b['reason']}")
    for b in report['shadowed']:
        lines.append(f"BỎ QUA {b['role']:12} {b['path']} · {b['reason']} (đã dùng bản đúng ở nơi khác)")
    return lines


def download_resume(url, dest, spec, opener, log=print):
    """Tải tiếp vào dest.with_suffix('.gguf.partial'), kiểm mã rồi đổi tên nguyên tử.
    opener(url, offset) -> đối tượng có .status, .headers, .read(n), .geturl()."""
    dest = Path(dest)
    tmp = dest.with_name(dest.name + '.partial')
    if tmp.is_symlink():
        raise ValueError('Tệp tạm là liên kết, không dùng: ' + str(tmp))
    for attempt in (1, 2):
        offset = tmp.stat().st_size if tmp.exists() else 0
        if offset > spec['size']:
            log(f'  {tmp.name} lớn hơn kích thước đúng, cách ly và tải lại từ đầu.')
            quarantine(tmp, 'qua-co')
            offset = 0
        if offset == spec['size'] and sha256_file(tmp) != spec['sha256']:
            log(f'  {tmp.name} đủ kích thước nhưng sai SHA-256, cách ly và tải lại từ đầu.')
            quarantine(tmp, 'sai-ma')
            offset = 0
        if offset < spec['size']:
            response = opener(url, offset)
            if not response.geturl().startswith('https://'):
                raise RuntimeError('Chỉ chấp nhận HTTPS.')
            resumed = offset and response.status == 206 and response.headers.get('Content-Range', '').startswith(f'bytes {offset}-')
            if offset and not resumed:
                log('  Máy chủ không tải tiếp được, tải lại từ đầu.')
                offset = 0
            with tmp.open('r+b' if tmp.exists() else 'wb') as out:
                out.seek(offset)
                out.truncate()
                while part := response.read(2 ** 20):
                    offset += len(part)
                    if offset > spec['size']:
                        raise ValueError('Tệp vượt kích thước dự kiến.')
                    out.write(part)
                out.flush()
                os.fsync(out.fileno())
        if tmp.stat().st_size == spec['size'] and sha256_file(tmp) == spec['sha256']:
            if dest.exists():
                raise FileExistsError(dest)
            os.replace(tmp, dest)
            return dest
        if attempt == 1:
            log('  Tệp tải về chưa đúng, thử lại một lần.')
            if tmp.exists() and tmp.stat().st_size >= spec['size']:
                quarantine(tmp, 'sai-ma')
    raise ValueError(f'Không tải được bản đúng của {dest.name}. Tệp dở được giữ để kiểm tra.')

# ---------------------------------------------------------------- tiếp tục lượt dựng

def job_key(mode, job_bytes=b''):
    return mode + '-' + hashlib.sha256(mode.encode() + b'\0' + job_bytes).hexdigest()[:12]


def run_dir(results, mode, job_bytes=b'', fresh=False):
    """Trả (thư mục, đang_tiếp_tục). Cùng chế độ và cùng nội dung công việc thì dùng lại lượt chưa xong gần nhất."""
    results = Path(results)
    results.mkdir(parents=True, exist_ok=True)
    key = job_key(mode, job_bytes)
    if not fresh:
        for d in sorted(results.glob(key + '-*'), reverse=True):
            state, err = read_json_safe(d / 'trang-thai.json')
            if d.is_dir() and not d.is_symlink() and state and state.get('status') != 'done':
                return d, True
    stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
    d = Path(tempfile.mkdtemp(dir=results, prefix=f'{key}-{stamp}-'))
    atomic_write_json(d / 'trang-thai.json', {'status': 'running', 'mode': mode, 'started': stamp, 'steps': {}})
    return d, False


def mark(out, step, status='done', **info):
    p = Path(out) / 'trang-thai.json'
    state, err = read_json_safe(p)
    state = state or {'status': 'running', 'steps': {}}
    state['steps'][step] = dict(status=status, time=datetime.datetime.now().isoformat(timespec='seconds'), **info)
    atomic_write_json(p, state)


def finish(out, status='done'):
    p = Path(out) / 'trang-thai.json'
    state, err = read_json_safe(p)
    state = state or {'steps': {}}
    state['status'] = status
    atomic_write_json(p, state)

# ---------------------------------------------------------------- nghiệm thu hồ sơ

def check_trace(path, expect_model_sha=None, schema=None):
    """Trả (trạng_thái, chi_tiết, câu_trả_lời). trạng_thái 'ok' mới được tính là bằng chứng."""
    rec, err = read_json_safe(path)
    if err:
        return err, str(path), None
    return check_record(rec, expect_model_sha, schema)


def check_record(rec, expect_model_sha=None, schema=None):
    if not isinstance(rec, dict) or 'answer' not in rec or 'finish' not in rec:
        return 'malformed', 'thiếu trường answer/finish', None
    allowed = {expect_model_sha} if isinstance(expect_model_sha, str) else set(expect_model_sha or ())
    if allowed and rec.get('sha256') not in allowed:
        return 'wrong_model', f"mô hình {str(rec.get('sha256'))[:12]} khác mô hình đăng ký", None
    if rec['finish'] != 'stop':
        return 'not_stop', f"mô hình dừng vì {rec['finish']}", None
    schema = schema or (rec.get('request', {}).get('response_format', {}) or {}).get('json_schema', {}).get('schema')
    if not schema:
        # Việc viết mã (ví dụ G03, S03) trả văn bản, không phải JSON: chỉ cần câu trả lời không rỗng.
        if not isinstance(rec['answer'], str) or not rec['answer'].strip():
            return 'empty', 'câu trả lời rỗng', None
        return 'ok', '', rec['answer']
    try:
        ans = json.loads(rec['answer'])
    except (TypeError, ValueError):
        return 'invalid_json', 'câu trả lời không phải JSON', None
    if not isinstance(ans, dict) or not ans:
        return 'empty', 'câu trả lời rỗng', None
    props = schema.get('properties', {})
    missing = [k for k in schema.get('required', []) if k not in ans]
    extra = [k for k in ans if k not in props] if schema.get('additionalProperties') is False else []
    wrong = [k for k, v in ans.items() if k in props and 'enum' in props[k] and v not in props[k]['enum']]
    if missing or extra or wrong:
        return 'schema_mismatch', f'thiếu {missing} thừa {extra} sai giá trị {wrong}', None
    return 'ok', '', ans


def accept_profiles(roster, ballots, out=None):
    """roster: {'profiles': {id: {'ballots': n, 'model_sha': ...}}, 'expected_profiles': 19, 'expected_ballots': 32}.
    ballots: {id: [đường dẫn tệp vết, ...]}. Mỗi tệp chỉ được tính cho một hồ sơ.
    Trả báo cáo; release='allow' chỉ khi đủ số hồ sơ, đủ số phiếu và mọi phiếu 'ok'."""
    seen = {}
    rows, problems = {}, []
    for pid, spec in roster['profiles'].items():
        files = ballots.get(pid, [])
        checked = []
        for f in files:
            real = str(Path(f).resolve())
            if real in seen:
                checked.append({'file': str(f), 'status': 'duplicate', 'detail': 'đã tính cho ' + seen[real]})
                continue
            seen[real] = pid
            status, detail, _ = check_trace(f, spec.get('models') or spec.get('model_sha'))
            checked.append({'file': str(f), 'status': status, 'detail': detail})
        good = sum(c['status'] == 'ok' for c in checked)
        need = spec['ballots']
        state = 'accepted' if good >= need and len(checked) == need else 'hold'
        if good < need:
            problems.append(f'{pid}: có {good}/{need} phiếu có bằng chứng')
        if len(checked) > need:
            problems.append(f'{pid}: nộp {len(checked)} phiếu, chỉ cần {need}')
        for c in checked:
            if c['status'] != 'ok':
                problems.append(f"{pid}: {Path(c['file']).name} · {c['status']} · {c['detail']}")
        rows[pid] = {'state': state, 'ok': good, 'need': need, 'ballots': checked}
    unknown = sorted(set(ballots) - set(roster['profiles']))
    for pid in unknown:
        problems.append(f'{pid}: không có trong danh sách hồ sơ, không tính')
    accepted = sum(r['state'] == 'accepted' for r in rows.values())
    total_ok = sum(r['ok'] for r in rows.values())
    exp_p, exp_b = roster.get('expected_profiles', len(roster['profiles'])), roster.get('expected_ballots')
    if len(roster['profiles']) != exp_p:
        problems.append(f'Danh sách có {len(roster["profiles"])} hồ sơ, cần {exp_p}')
    release = 'allow' if accepted == exp_p and (exp_b is None or total_ok == exp_b) and not problems else 'hold'
    report = {'release': release, 'accepted_profiles': accepted, 'expected_profiles': exp_p,
              'ballots_with_evidence': total_ok, 'expected_ballots': exp_b, 'problems': problems, 'profiles': rows}
    if out is not None:
        atomic_write_json(Path(out) / 'Nghiem-thu-ho-so.json', report)
    return report
