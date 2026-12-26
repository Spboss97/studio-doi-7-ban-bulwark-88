"""Pictures of moves on the real page, chosen the way a person does it:  chup.py <folder of the lord of the deep> <Edge profile folder> <move>:<frame>:<picture name> ..."""
import http.server, time, threading, subprocess, sys
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(s): time.sleep(50); s.send_response(200); s.send_header('Content-Type', 'image/gif'); s.end_headers()
    def log_message(s, *a): pass
v = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=v.serve_forever, daemon=True).start(); q = sys.argv[1].replace('\\', '/').rstrip('/') + '/'; turn = threading.Semaphore(3)
def one(a):
    j, f, name = a.split(':'); h = 'xem_%s.html' % name
    open(q + 'QA/' + h, 'w').write('''<body style="margin:0"><iframe id="a" src="../Xem-Vuc-Sau.html" style="border:0;width:100vw;height:100vh"></iframe><img style="display:none" src="http://127.0.0.1:%d/x"><script>let n=setInterval(()=>{const d=a.contentDocument,c=d&&d.getElementById('clip');if(!c||c.options.length<25||d.getElementById('status'))return;clearInterval(n);setTimeout(()=>{c.value='%s';c.dispatchEvent(new Event('change'));const t=d.getElementById('time');t.value='%s';t.dispatchEvent(new Event('input'))},1500)},500)</script>''' % (v.server_address[1], j, f))
    with turn:
        try: r = subprocess.run(['C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', '--headless=new', '--user-data-dir=' + sys.argv[2] + '-' + name, '--allow-file-access-from-files', '--disable-web-security', '--window-size=1500,900', '--hide-scrollbars', '--screenshot=' + q + 'QA/' + name + '.png', 'file:///' + q + 'QA/' + h], capture_output=True, text=True, timeout=170); print(name, r.stderr[-90:])
        except subprocess.TimeoutExpired: print(name, 'Edge stopped at the time limit')
T = [threading.Thread(target=one, args=(a,)) for a in sys.argv[3:]]; [t.start() for t in T]; [t.join() for t in T]
