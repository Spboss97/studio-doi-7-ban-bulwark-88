#!/usr/bin/env python3
"""Stub thay llama-server: trả lời /health, /v1/models, /v1/chat/completions.
Hành vi chọn bằng tệp STUB_MODE (json {alias: mode}) cạnh tệp này hoặc biến môi trường STUB_MODE_FILE.
mode: ok (JSON hợp lệ theo schema), length (bị cắt, finish=length), garbage (không phải JSON), empty ({}), crash (thoát ngay)."""
import json, os, sys, http.server, pathlib

args = sys.argv[1:]
port = int(args[args.index('--port') + 1])
alias = args[args.index('--alias') + 1]
modes_file = pathlib.Path(os.environ.get('STUB_MODE_FILE', pathlib.Path(__file__).with_name('STUB_MODE.json')))
modes = json.loads(modes_file.read_text()) if modes_file.exists() else {}
mode = modes.get(alias, modes.get('*', 'ok'))
if mode == 'crash':
    sys.exit(3)


ORACLE = pathlib.Path(os.environ.get('STUB_ORACLE', pathlib.Path(__file__).with_name('ORACLE.json')))


def answer(cfg):
    rf = cfg.get('response_format') or {}
    schema = rf.get('json_schema', {}).get('schema', {})
    known = json.loads(ORACLE.read_text(encoding='utf8')).get(alias, {}) if mode == 'oracle' and ORACLE.exists() else {}
    out = {}
    for k, v in schema.get('properties', {}).items():
        out[k] = known[k] if k in known else v['enum'][0] if 'enum' in v else 'x'
    return out


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, obj):
        body = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == '/health':
            self._send({'status': 'ok'})
        elif self.path == '/v1/models':
            self._send({'data': [{'id': alias}]})
        else:
            self.send_error(404)

    def do_POST(self):
        cfg = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        finish, content = 'stop', json.dumps(answer(cfg))
        if mode == 'length':
            finish, content = 'length', content[: len(content) // 2]
        elif mode == 'garbage':
            content = 'Tôi nghĩ đáp án là...'
        elif mode == 'empty':
            content = '{}'
        self._send({'id': 'stub-1', 'model': alias, 'usage': {'prompt_tokens': 1, 'completion_tokens': 1},
                    'choices': [{'finish_reason': finish, 'message': {'content': content}}]})


http.server.HTTPServer(('127.0.0.1', port), H).serve_forever()
