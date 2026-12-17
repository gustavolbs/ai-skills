import sys,subprocess,os
from playwright.sync_api import sync_playwright
js=open('raea-previa/saida.js').read()
def abre(p):
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page(viewport={'width':1080,'height':1920})
    pg.on('pageerror',lambda e:print('ERRO',str(e)[:300]));pg.set_content('<style>*{margin:0}body{overflow:hidden}</style><div id=r style="position:relative;width:1080px;height:1920px"></div>');pg.add_script_tag(content=js);return pg
with sync_playwright() as p:
    pg=abre(p);n=pg.evaluate('info.n')
    if sys.argv[1]=='fotos':
        from PIL import Image;import io
        Q=[int(x) for x in sys.argv[2].split(',')];im=[]
        for q in Q:
            pg.evaluate(f'quadro({q})');im.append(Image.open(io.BytesIO(pg.screenshot(type='jpeg',quality=85))).resize((270,480)))
        c=8;W=Image.new('RGB',(c*276,((len(im)-1)//c+1)*486),'#888')
        for i,m in enumerate(im):W.paste(m,((i%c)*276+3,(i//c)*486+3))
        W.save('fotos.png')
    else:
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','mudo.mp4'],stdin=subprocess.PIPE)
        for q in range(n):
            pg.evaluate(f'quadro({q})');ff.stdin.write(pg.screenshot(type='jpeg',quality=95))
        ff.stdin.close();ff.wait()
