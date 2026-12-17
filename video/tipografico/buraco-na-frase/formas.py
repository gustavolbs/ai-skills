# Letras da Space Grotesk 700 e o buraco, como formas SVG. Saida: formas.json
import json,math,random
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
f=instantiateVariableFont(TTFont('fonte.woff2'),{'wght':700})
gs=f.getGlyphSet();cm=f.getBestCmap();U=f['head'].unitsPerEm;G={}
for c in sorted(set('Tem um buraco no meio desta frase.Na primeira vez, ele atrapalha.Na segunda, você já lê pulando.Na terceira, nem repara mais.Na sua rua foi igual.Há quanto tempo você desvia do mesmo buraco?')):
    n=cm[ord(c)];p=SVGPathPen(gs,ntos=lambda v:str(round(v,1)));gs[n].draw(p);G[c]={'d':p.getCommands(),'w':gs[n].width/U}
def blob(r,s,n=26,j=.07,cy=0):
    R=random.Random(s);P=[]
    for i in range(n):
        a=2*math.pi*i/n;q=r*(1+R.uniform(-j,j));P.append((q*math.cos(a),cy+q*math.sin(a)))
    return 'M'+' L'.join(f'{x:.1f} {y:.1f}' for x,y in P)+'Z'
def racha(r,s=9,n=7):
    R=random.Random(s);o=[]
    for i in range(n):
        a=2*math.pi*i/n+R.uniform(-.25,.25);cima=math.sin(a)<-.8
        x,y=r*.95*math.cos(a),r*.95*math.sin(a);L=r*R.uniform(.35,.8);P=[(x,y)]
        for _ in range(5):
            a+=R.uniform(-.45,.45);x+=L/5*math.cos(a);y+=L/5*math.sin(a);P.append((x,y))
        l=[];d=[]
        for q,(px,py) in enumerate(P):
            w=r*.035*(1-q/5);l.append((px-w*math.sin(a),py+w*math.cos(a)));d.append((px+w*math.sin(a),py-w*math.cos(a)))
        if not cima:o.append('M'+' L'.join(f'{u:.1f} {v:.1f}' for u,v in l+d[::-1])+'Z')
    return o
json.dump({'em':U,'g':G,'borda':blob(104,4),'parede':blob(97,5,j=.05),'meio':blob(88,6,j=.05,cy=6),'fundo':blob(78,7,j=.05,cy=13),'rachas':racha(100)},open('formas.json','w'),ensure_ascii=False)
