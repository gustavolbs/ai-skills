"""Uso: python3 render.py <pasta> quadros 1.2 5 9.8     folha.jpg com esses instantes (conferir ANTES de renderizar)
     python3 render.py <pasta> video [saida.mp4]        renderiza tudo em 2 processos e junta com trilha.wav (ou narra.wav)"""
import sys,base64,pathlib,subprocess,time,shutil
from concurrent.futures import ProcessPoolExecutor
pasta=pathlib.Path(sys.argv[1]).resolve();MOTOR=pathlib.Path(__file__).resolve().parent.parent/'motor';FPS=24
def pagina():
    ex=[f'<script src="{p.name}"></script>' for p in sorted(pasta.glob('dados*.js'))]
    h='<!doctype html><meta charset="utf-8"><body style="margin:0">'+f'<script>window.FONTE="{MOTOR.as_uri()}/fonte.ttf"</script><script src="{MOTOR.as_uri()}/three.min.js"></script><script src="{MOTOR.as_uri()}/brasil.js"></script><script src="fala.js"></script>'+''.join(ex)+f'<script src="filme.js"></script><script src="{MOTOR.as_uri()}/mundo.js"></script></body>'
    f=pasta/'_pagina.html';f.write_text(h);return f
def roda(args):
    ts,dest,ss=args;from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--allow-file-access-from-files']);g=b.new_page();g.on('pageerror',lambda e:print('ERRO',e));g.goto((pasta/'_pagina.html').as_uri()+f'?ss={ss}');d=g.evaluate('pronto');t0=time.time()
        for i,t in ts:pathlib.Path(dest%i).write_bytes(base64.b64decode(g.evaluate('t=>quadro(t)',t).split(',')[1]))
        b.close();return d,(time.time()-t0)/max(1,len(ts))
if __name__=='__main__':
    pagina();tmp=pasta/'_quadros';shutil.rmtree(tmp,ignore_errors=True);tmp.mkdir()
    if sys.argv[2]=='quadros':
        from PIL import Image
        T=[float(x) for x in sys.argv[3:]];print(roda((list(enumerate(T)),str(tmp/'%05d.jpg'),.8)));c=min(6,len(T));F=Image.new('RGB',(360*c,640*-(-len(T)//c)))
        for i in range(len(T)):F.paste(Image.open(tmp/f'{i:05d}.jpg').resize((360,640)),(i%c*360,i//c*640))
        F.save(pasta/'folha.jpg',quality=88);print(pasta/'folha.jpg')
    else:
        import re
        N=int(float(re.search(r'DURVOZ=([\d.]+)',(pasta/'fala.js').read_text())[1])*FPS);m=N//2;d=str(tmp/'%05d.jpg')
        with ProcessPoolExecutor(2) as ex:print(list(ex.map(roda,[([(i,i/FPS) for i in range(a,b)],d,1.3) for a,b in((0,m),(m,N))])))
        som=pasta/'trilha.wav';som=som if som.exists() else pasta/'narra.wav';out=sys.argv[3] if len(sys.argv)>3 else str(pasta/'video.mp4')
        subprocess.run(['ffmpeg','-v','error','-y','-framerate',str(FPS),'-i',d,'-i',str(som),'-af','loudnorm=I=-14:TP=-1.5:LRA=9','-ar','48000','-c:v','libx264','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],check=True);print(out)
    shutil.rmtree(tmp,ignore_errors=True);(pasta/'_pagina.html').unlink(missing_ok=True)
