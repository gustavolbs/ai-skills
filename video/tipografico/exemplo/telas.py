import math,random,re,base64,glob
from playwright.sync_api import sync_playwright
F='fonte.woff2'
b64=base64.b64encode(open(F,'rb').read()).decode()
AZ,BR,NV,CL='#034EFF','#FFFFFF','#000E2E','#F6F8FC'
CX,CY=540,900
def blob(r,seed=4,n=26,j=.07):
    R=random.Random(seed);P=[]
    for i in range(n):
        a=2*math.pi*i/n;q=r*(1+R.uniform(-j,j));P.append((CX+q*math.cos(a),CY+q*math.sin(a)))
    return 'M'+' L'.join(f'{x:.1f} {y:.1f}' for x,y in P)+'Z'
def rachas(r,cor,seed=9,n=7,op=1,comp=(.35,.75)):
    R=random.Random(seed);s=''
    for i in range(n):
        a=2*math.pi*i/n+R.uniform(-.25,.25)
        cima=math.sin(a)<-.8
        x,y=CX+r*.95*math.cos(a),CY+r*.95*math.sin(a);L=r*R.uniform(*comp);pts=[(x,y)];k=5
        for _ in range(k):
            a+=R.uniform(-.45,.45);x+=L/k*math.cos(a);y+=L/k*math.sin(a);pts.append((x,y))
        # afina ate a ponta
        l=[];d=[]
        for q,(px,py) in enumerate(pts):
            w=r*.035*(1-q/k);l.append((px-w*math.sin(a),py+w*math.cos(a)));d.append((px+w*math.sin(a),py-w*math.cos(a)))
        if cima: continue
        s+='<path d="M'+' L'.join(f'{u:.1f} {v:.1f}' for u,v in l+d[::-1])+f'Z" fill="{cor}" opacity="{op}"/>'
    return s
def buraco(r=165,borda='#0A1230',fundo='#02040C',rac=True,**k):
    return (rachas(r,borda,**k) if rac else '')+f'''<path d="{blob(r*1.04)}" fill="{borda}"/><clipPath id="cb"><path d="{blob(r*.97,5)}"/></clipPath>
    <path d="{blob(r*.97,5)}" fill="#27314F"/><g clip-path="url(#cb)"><path d="{blob(r*.97,6)}" transform="translate(0 {r*.13})" fill="#131A33"/><path d="{blob(r*.95,7)}" transform="translate(0 {r*.25})" fill="{fundo}"/></g>'''
def t(x,y,s,tx,cor,an='middle',ex=''):
    return f'<text x="{x}" y="{y}" font-size="{s}" fill="{cor}" text-anchor="{an}" {ex}>{tx}</text>'
def let(x,y,s,c,cor,rot=0,op=1):
    return f'<text transform="translate({x} {y}) rotate({rot})" font-size="{s}" fill="{cor}" opacity="{op}" text-anchor="middle" dy=".35em">{c}</text>'
def flux(y0,amp,wid=230):
    P=[]
    for x in range(-20,1101,10):
        P.append((x,y0+amp*math.exp(-((x-CX)/wid)**2)))
    return 'M'+' L'.join(f'{a} {b:.1f}' for a,b in P)
def svg(bg,c,defs=''):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920"><defs>{defs}</defs><rect width="1080" height="1920" fill="{bg}"/>{c}</svg>'
T=[]
# 1
T.append(svg(AZ,t(540,640,236,'Tem um',BR)+buraco(175)+t(540,1290,206,'no meio',BR)+t(540,1490,172,'desta frase.',BR)))
# 2
c=t(540,420,150,'Na primeira',NV)+t(540,600,150,'vez, ele',NV)+buraco(150)
for ch,x,y,r in [('a',92,900,0),('t',176,902,3),('r',252,908,8),('a',338,926,20)]: c+=let(x,y,190,ch,NV,r)
for ch,x,y,r in [('a',742,922,-17),('l',822,904,-7),('h',900,900,-2),('a',1000,900,0)]: c+=let(x,y,190,ch,NV,r)
c+=let(548,935,120,'p','#8FA6E8',38,.95)
T.append(svg(CL,c))
# 3
arc='M 40 1010 C 190 1010 250 660 540 660 S 890 1010 1040 1010'
c=t(540,470,170,'Na segunda,',BR)+buraco(165)
c+=f'<path id="a3" d="{arc}" fill="none"/><text font-size="178" fill="{BR}" text-anchor="middle"><textPath href="#a3" startOffset="50%">você já lê</textPath></text>'
for ch,x,y,r in [('p',165,1330,-8),('u',283,1290,-4),('l',370,1268,0),('a',460,1262,3),('n',575,1272,5),('d',695,1296,7),('o',812,1332,9),('.',893,1362,10)]: c+=let(x,y,196,ch,BR,r)
T.append(svg(AZ,c))
# 4
L='';
for i in range(9):
    y=CY-60-i*105; L+=f'<path d="{flux(y,-max(0,165-i*26),250)}" fill="none" stroke="{AZ}" stroke-width="3" opacity="{.30-.025*i:.2f}"/>'
    y=CY+60+i*105; L+=f'<path d="{flux(y,max(0,165-i*26),250)}" fill="none" stroke="{AZ}" stroke-width="3" opacity="{.30-.025*i:.2f}"/>'
c=L+buraco(165)
for k,(y,a,w,s,tx) in enumerate([(548,-70,300,176,'Na terceira,'),(850,-190,290,176,'nem repara'),(1105,190,290,200,'mais.')]):
    c+=f'<path id="f{k}" d="{flux(y,a,w)}" fill="none"/><text font-size="{s}" fill="{NV}" text-anchor="middle" style="letter-spacing:{'.02em' if k==2 else '-.04em'}"><textPath href="#f{k}" startOffset="50%">{tx}</textPath></text>'
T.append(svg(CL,c))
# 5
def cam(y): return 540+285*math.exp(-((y-CY)/330)**2)
def carro(y,cor,vid='#0B1328'):
    x=cam(y);dx=(cam(y-8)-cam(y+8))/16;an=math.degrees(math.atan(dx))
    return f'''<g transform="translate({x:.0f} {y}) rotate({an:.1f})"><rect x="-66" y="-118" width="140" height="250" rx="40" fill="#000" opacity=".28"/><rect x="-78" y="-72" width="156" height="34" rx="10" fill="#0B1020"/><rect x="-78" y="52" width="156" height="34" rx="10" fill="#0B1020"/>
    <rect x="-70" y="-125" width="140" height="250" rx="40" fill="{cor}"/><path d="M-54 -52 Q0 -84 54 -52 L46 -8 Q0 -24 -46 -8Z" fill="{vid}"/><path d="M-46 66 Q0 78 46 66 L54 94 Q0 112 -54 94Z" fill="{vid}"/><rect x="-46" y="-6" width="92" height="70" rx="16" fill="#fff" opacity=".18"/><rect x="-58" y="-119" width="30" height="14" rx="7" fill="#FFF3C4"/><rect x="28" y="-119" width="30" height="14" rx="7" fill="#FFF3C4"/></g>'''
R=random.Random(2);gr=''.join(f'<circle cx="{R.randint(0,1080)}" cy="{R.randint(0,1920)}" r="{R.uniform(1,3.2):.1f}" fill="{R.choice(["#55607E","#1C2438"])}" opacity=".55"/>' for _ in range(1500))
tr='M'+' L'.join(f'{cam(y):.0f} {y}' for y in range(-20,1941,20))
c=gr+''.join(f'<rect x="{x}" width="16" height="1920" fill="#F6F8FC" opacity=".9"/>' for x in (46,1018))
c+=f'<path d="{tr}" fill="none" stroke="#232B40" stroke-width="150" opacity=".55" stroke-linejoin="round"/>'
c+=buraco(165,borda='#161C2C',fundo='#020308',comp=(.5,1.1))
c+=carro(1290,'#FFD23F')+carro(905,BR)+carro(530,AZ)
c+=t(540,330,178,'Na sua rua',BR)+t(540,1600,196,'foi igual.',BR)
T.append(svg('#39435C',c))
# 6
logo=open('logo.svg').read()
logo=re.sub(r'<svg [^>]*>','<svg x="390" y="1455" width="300" height="88" viewBox="0 0 384 113" fill="none">',logo,count=1)
rua='';
for d,w in [('M-40 1010 L1120 800',64),('M250 -40 L420 1960',50),('M860 -40 L760 1960',64),('M-40 560 L1120 400',34),('M-40 1420 L1120 1260',44),('M-40 1700 L1120 1640',30),('M560 -40 L610 760',26)]:
    rua+=f'<path d="{d}" stroke="#FFFFFF" stroke-width="{w}" fill="none"/>'
pin=f'<ellipse cx="540" cy="1236" rx="92" ry="20" fill="{NV}" opacity=".16"/><path d="M540 1232 C500 1130 350 1050 350 900 A190 190 0 0 1 730 900 C730 1050 580 1130 540 1232Z" fill="{AZ}"/>'
c=f'<g>{rua}</g>'+''.join(t(540,300+i*118,104,x,NV) for i,x in enumerate(['Há quanto tempo','você desvia do','mesmo buraco?']))+pin+buraco(112,rac=False)+logo
T.append(svg('#E4EAF6',c))
H=lambda s:f'<style>@font-face{{font-family:SG;src:url(data:font/woff2;base64,{b64});font-weight:300 700}}*{{margin:0}}text{{font-family:SG;font-weight:700;letter-spacing:-.035em}}</style>{s}'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page(viewport={'width':1080,'height':1920})
    for i,s in enumerate(T,1):
        pg.set_content(H(s));pg.evaluate('document.fonts.ready');pg.wait_for_timeout(150);pg.screenshot(path=f'tela-{i}.png')
from PIL import Image
W=Image.new('RGB',(3*540+4*30,2*960+3*30),'#C9D0DE')
for i in range(6): W.paste(Image.open(f'tela-{i+1}.png').convert('RGB').resize((540,960)),(30+(i%3)*570,30+(i//3)*990))
W.save('telas.png')
