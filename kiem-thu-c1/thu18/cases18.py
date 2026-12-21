"""Ca thử trên mã Studio 18 (mã nguồn rời). Chạy: python3 -I cases18.py <thư_mục_app> <tên_ca>. In một dòng JSON.
Mô hình là tệp giả vài KB có SHA-256 thật, máy chủ mô hình là stub_llama_server.py, mạng Hugging Face được giả lập."""
import hashlib, io, json, os, shutil, stat, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
APP_SRC = Path(sys.argv[1]).resolve()
CASE = sys.argv[2]
ROLES = ['reader_a', 'reader_b', 'gamedev', 'literature', 'screenwriter', 'av', 'qa']
FILES = {'reader_a': ['reader_a0.gguf'], 'reader_b': ['reader_b0.gguf'], 'gamedev': ['coder.gguf'],
         'literature': ['SmolLM2-360M-Instruct-Q4_K_M.gguf'], 'screenwriter': ['qwen2.5-0.5b-instruct-q4_k_m.gguf'],
         'av': ['av0.gguf', 'avproj.gguf'], 'qa': ['qa.gguf']}

tmp = Path(tempfile.mkdtemp(prefix='s18-'))
app = tmp / 'Doi7-Studio' / 'app'
shutil.copytree(APP_SRC, app)
kho = tmp / 'kho'
kho.mkdir()
cfg = {}
for role in ROLES:
    files = []
    for n in FILES[role]:
        data = (n * 400).encode()[:4096 + len(n)]
        (kho / n).write_bytes(data)
        files.append({'local': n, 'name': n, 'size': len(data), 'sha256': hashlib.sha256(data).hexdigest()})
    cfg[role] = {'repo': 'stub/' + role.replace('_', '-'), 'revision': '0' * 40, 'license': 'apache-2.0', 'files': files}
(app / 'upgrade/models.json').write_text(json.dumps(cfg, indent=1))
roster = json.loads((app / 'pairs/roster/roster.json').read_text(encoding='utf-8-sig'))
for role in roster:
    for seat in ('original', 'copy'):
        roster[role][seat]['model'] = cfg[role]
(app / 'pairs/roster/roster.json').write_text(json.dumps(roster))
server = HERE / 'stub_llama_server.py'
server.chmod(server.stat().st_mode | stat.S_IEXEC)
os.environ.update(TEAM_SERVER=str(server), DOI7_HOME=str(app), DOI7_CPU='1')
STORE = tmp / 'Doi7-Studio' / 'models'


def stub(modes):
    (HERE / 'STUB_MODE.json').write_text(json.dumps(modes))


def team(out):
    sys.path[:0] = [str(app), str(app / 'team10'), str(app / 'team11')]
    import actors, agents
    actors.BASE = out
    lookup = lambda role: [kho / n for n in FILES[role]]
    actors.paths = agents.paths = lookup
    import staff17
    return actors, staff17


def job():
    out = tmp / 'Doi7-Studio' / 'app' / 'work' / '17-job-20261221-000000-x'
    for d in ('traces', 'checks', 'run'):
        (out / d).mkdir(parents=True, exist_ok=True)
    return out


def trace(out, id, role, key, finish='stop', answer='{"verdict": "pass"}'):
    p = out / 'traces' / f'{id.lower()}-{role}-{key}.json'
    p.write_text(json.dumps({'time': 't', 'key': key, 'role': f'{id.lower()}-{role}', 'sha256': cfg[role]['files'][0]['sha256'], 'repo': cfg[role]['repo'], 'id': 'chatcmpl-test',
                             'request': {'model': f'{id.lower()}-{role}', 'messages': [{'role': 'user', 'content': 'x'}], 'response_format': {'type': 'json_schema', 'json_schema': {'name': 'answer', 'strict': True, 'schema': {'type': 'object', 'properties': {'verdict': {'type': 'string', 'enum': ['pass', 'fail']}}, 'required': ['verdict'], 'additionalProperties': False}}}},
                             'finish': finish, 'answer': answer}))
    return p


def leads(out):
    req = {'T08': {'credits': 'recount', 'restore': 'roundtrip', 'walking': 'frames'},
           'M09': {'frames': 'motion', 'credit': 'combat', 'save': 'interface'}}
    hires = {}
    for id in ('T08', 'M09'):
        hires[id] = dict(profiles='x', former='retired', applicants=[dict(model='qa', assignment=req[id], score=3, accepted=True)],
                         matched=True, effective=req[id], source='qa')
        (out / 'run' / f'{id}.json').write_text(json.dumps(hires[id]))
        trace(out, id, 'qa', 'candidate1')
    (out / 'checks' / 'lead-training.json').write_text(json.dumps(hires))


ROLE_OF = {f'{s}0{i+1}': r for i, r in enumerate(ROLES) for s in 'GS'}


def models17_env():
    sys.path.insert(0, str(app))
    import models17
    os.environ['DOI7_STUDIO_OPTIN'] = 'confirmed'
    return models17


class FakeResp:
    def __init__(self, data, status, headers):
        self.buf, self.status, self.headers = io.BytesIO(data), status, headers

    def geturl(self): return 'https://huggingface.co/stub'
    def read(self, n=-1): return self.buf.read(n)
    def __enter__(self): return self
    def __exit__(self, *a): pass


def fake_net(honour_range=True, cut_first=None):
    import urllib.request
    calls = []

    def urlopen(req, timeout=None):
        name = req.full_url.rsplit('/', 1)[-1]
        data = (kho / name).read_bytes()
        rng = req.get_header('Range')
        off = int(rng.split('=')[1].rstrip('-')) if rng else 0
        calls.append(off)
        if off and honour_range:
            body, st, h = data[off:], 206, {'Content-Range': f'bytes {off}-{len(data)-1}/{len(data)}'}
        else:
            body, st, h = data, 200, {}
        if cut_first and len(calls) == 1:
            body = body[:cut_first]
        return FakeResp(body, st, h)
    urllib.request.urlopen = urlopen
    return calls


def place(skip=()):
    STORE.mkdir(parents=True, exist_ok=True)
    for role in ROLES:
        for n in FILES[role]:
            if n not in skip:
                shutil.copyfile(kho / n, STORE / n)


def good(name):
    for p in (STORE / name, STORE / 'verified' / name):
        if p.is_file() and p.read_bytes() == (kho / name).read_bytes():
            return True
    return False


def run():
    r = {}
    if CASE == 'T1_vet_bi_cat_khi_tiep_tuc':
        stub({'*': 'ok'})
        out = job()
        a, s = team(out)
        schema = a.obj(verdict=['pass', 'fail'])
        a.send('G07', 'accept', 'Results: {"maps": true}', 32, schema)
        f = out / 'traces' / 'g07-qa-accept.json'
        f.write_text(f.read_text()[:120])  # mất điện khi đang ghi vết
        ans = a.send('G07', 'accept', 'Results: {"maps": true}', 32, schema)  # chạy lại (Tiếp tục lượt dở)
        r['tra_loi'] = json.loads(ans)
        r['cach_ly'] = sorted(p.name for p in (out / 'traces').iterdir() if 'hong' in p.name)
    elif CASE == 'T2_vet_bi_cat_o_specialist':
        stub({'*': 'ok'})
        out = job()
        a, s = team(out)
        fields = s.schema('H10')
        roles = json.loads((app / 'external/roles.json').read_text(encoding='utf-8-sig'))
        s.specialist(out, 'H10', 'av', 'brief', roles['H10'], s.D['H10'][0], fields, 80)
        f = next((out / 'traces').glob('h10-av-brief.json'))
        f.write_text(f.read_text()[:100])
        data = s.specialist(out, 'H10', 'av', 'brief', roles['H10'], s.D['H10'][0], fields, 80)
        r['ket_qua_H10'] = data
    elif CASE == 'T3_dem_ho_so_khong_bang_chung':
        out = job()
        a, s = team(out)
        for id, role in ROLE_OF.items():
            trace(out, id, role, 'brief')
        for id in ('H10', 'N11', 'B12'):
            trace(out, id, 'av', 'brief')
        leads(out)
        trace(out, 'S05', 'screenwriter', 'brief', finish='length', answer='{"rook')
        trace(out, 'G04', 'literature', 'brief', answer='Tôi nghĩ đáp án là...')
        prof = s.roster(out)
        r['so_ho_so_duoc_tinh'] = len(prof)
        r['co_S05_G04'] = [x for x in ('S05', 'G04') if x in prof]
        if len(prof) == 19:
            raise RuntimeError('Đủ 19 hồ sơ dù S05 bị cắt (finish=length) và G04 không phải JSON')
    elif CASE == 'T4_vet_hong_lam_sap_nghiem_thu':
        out = job()
        a, s = team(out)
        for id, role in ROLE_OF.items():
            trace(out, id, role, 'brief')
        for id in ('H10', 'N11', 'B12'):
            trace(out, id, 'av', 'brief')
        leads(out)
        p = out / 'traces' / 'g02-reader_b-brief.json'
        p.write_text(p.read_text()[:60])
        prof = s.roster(out)
        r['so_ho_so_duoc_tinh'] = len(prof)
        r['G02_duoc_tinh'] = 'G02' in prof
    elif CASE == 'T5_du_19_ho_so_hop_le':
        out = job()
        a, s = team(out)
        for id, role in ROLE_OF.items():
            trace(out, id, role, 'brief')
        for id in ('G03', 'S03'):  # việc viết mã: trả JavaScript, không có schema JSON
            q = trace(out, id, 'gamedev', 'brief')
            rec = json.loads(q.read_text()); rec['request'].pop('response_format'); rec['answer'] = 'function f(m){return m}'
            q.write_text(json.dumps(rec))
        for id in ('H10', 'N11', 'B12'):
            trace(out, id, 'av', 'brief')
        leads(out)
        prof = s.roster(out)
        r['so_ho_so_duoc_tinh'] = len(prof)
        if len(prof) != 19:
            raise RuntimeError('Bộ vết đầy đủ nhưng chỉ tính ' + str(len(prof)))
    elif CASE == 'T6_tiep_tuc_tu_boot':
        out = job()
        a, s = team(out)
        trace(out, 'G01', 'reader_a', 'brief')
        bad = trace(out, 'S01', 'reader_a', 'brief')
        bad.write_text(bad.read_text()[:70])
        import boot
        picked = boot.workspace('--resume')
        r['thu_muc'] = picked.name
        r['vet_con_lai'] = sorted(p.name for p in (picked / 'traces').iterdir())
        prof = s.roster(picked)
        r['ho_so_tinh_duoc'] = prof
    elif CASE.startswith('M'):
        m = models17_env()
        if CASE == 'M1_partial_rong':
            place(skip={'qa.gguf'})
            (STORE / 'qa.gguf.partial').write_bytes(b'')
            fake_net()
        elif CASE == 'M2_partial_du_co_sai_ma':
            place(skip={'qa.gguf'})
            (STORE / 'qa.gguf.partial').write_bytes(b'X' * (kho / 'qa.gguf').stat().st_size)
            fake_net()
        elif CASE == 'M3_partial_qua_co':
            place(skip={'qa.gguf'})
            (STORE / 'qa.gguf.partial').write_bytes((kho / 'qa.gguf').read_bytes() + b'rac')
            fake_net()
        elif CASE == 'M4_may_chu_bo_qua_range':
            place(skip={'qa.gguf'})
            (STORE / 'qa.gguf.partial').write_bytes((kho / 'qa.gguf').read_bytes()[:100])
            fake_net(honour_range=False)
        elif CASE == 'M5_ban_sai_che_ban_dung':
            place(skip={'qa.gguf'})
            (STORE / 'qa.gguf').write_bytes(b'hong' * 10)
            (STORE / 'verified').mkdir()
            shutil.copyfile(kho / 'qa.gguf', STORE / 'verified' / 'qa.gguf')
            calls = fake_net()
            db, missing = m.inspect(app)
            r['thieu'] = len(missing)
            r['tai'] = len(calls)
            return r
        elif CASE == 'M6_bao_du_tep_thieu':
            place(skip={'qa.gguf', 'coder.gguf', 'av0.gguf'})
            (STORE / 'coder.gguf').write_bytes(b'sai' * 7)
            db, missing = m.inspect(app)
            r['tep_thieu'] = sorted(e['local'] for _, _, e in missing)
            return r
        elif CASE == 'M7_dut_mang_roi_tai_lai':
            place(skip={'qa.gguf'})
            calls = fake_net(cut_first=1000)
            errs = []
            for _ in range(2):
                try:
                    db, missing = m.inspect(app)
                    m.download(app, missing)
                    break
                except Exception as e:
                    errs.append(type(e).__name__)
            r['loi_lan_dau'] = errs
            r['offset_moi_lan'] = calls
            r['model_dung'] = good('qa.gguf')
            return r
        db, missing = m.inspect(app)
        m.download(app, missing)
        r['model_dung'] = good('qa.gguf')
    else:
        raise SystemExit('ca không có ' + CASE)
    return r


try:
    res = run()
    print(json.dumps({'case': CASE, 'ket_qua': 'chay_xong', **res}, ensure_ascii=False, default=str))
except BaseException as e:
    if isinstance(e, SystemExit) and str(e.code).startswith('ca không'):
        raise
    print(json.dumps({'case': CASE, 'ket_qua': 'loi', 'loai': type(e).__name__, 'thong_bao': str(e)[:300]}, ensure_ascii=False))
finally:
    shutil.rmtree(tmp, ignore_errors=True)
