import http.server,threading,functools,sys
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
    def do_GET(s):
        if s.path.startswith('/?'):s.path='/index.html'
        super().do_GET()
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8199),functools.partial(Q,directory='/home/claude/appexpo/web'));threading.Thread(target=srv.serve_forever,daemon=True).start()
A=[a.split('|') for a in sys.argv[1:]]
with sync_playwright() as p:
    b=p.chromium.launch();cx=b.new_context(viewport={'width':402,'height':874},device_scale_factor=3,locale='pt-BR',timezone_id='America/Fortaleza');pg=cx.new_page();pg.clock.install(time='2026-12-10T09:41:00-03:00')
    pg.on('pageerror',lambda e:print('ERRO',str(e)[:400]));pg.on('console',lambda m:m.type=='error' and print('console',m.text[:300]))
    for n,q in A:
        pg.goto('http://127.0.0.1:8199/?'+q);pg.wait_for_timeout(3000);f=dict(x.split('=') for x in q.split('&')).get('f')
        if f:pg.get_by_test_id('filter.button').click();pg.wait_for_timeout(900);pg.get_by_role('radio',name=f).first.click();pg.wait_for_timeout(1800)
        pg.screenshot(path=f'/home/claude/appexpo/prints/{n}.png')
