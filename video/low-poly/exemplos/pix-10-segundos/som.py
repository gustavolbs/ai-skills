# efeitos discretos + cama, sincronizados com as palavras da fala
import json,re,numpy as np,soundfile as sf
from scipy.signal import resample_poly,butter,sosfilt
SR=48000;F=json.load(open('fala.json'));a,sr=sf.read('narra.wav');voz=resample_poly(a,160,147);N=len(voz);fx=np.zeros(N);rng=np.random.default_rng(5);t=np.arange(N)/SR
def q(b,w):return next(x[1] for x in F[b]['pal'] if re.sub(r'[^a-zà-ú]','',x[0].lower())==w)
ib=lambda b:F[b]['ini']
def poe(x,a,g):
    i=max(0,int(x*SR));a=a[:max(0,N-i)];fx[i:i+len(a)]+=a*g
def env(d,k,at=.004):u=np.arange(int(d*SR))/SR;return u,np.exp(-u*k)*np.minimum(1,u/at)
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def moeda(p=1):u,e=env(.5,9);return(np.sin(6.2832*1975*p*u)+.6*np.sin(6.2832*2637*p*u))*e
def pop(p=1):u,e=env(.13,34);return np.sin(6.2832*(330*p*u-15*p*np.exp(-u*60)))*e
def baque():u,e=env(.5,12);return np.sin(6.2832*(62*u-1.2*np.exp(-u*30)))*e+.25*bp(rng.normal(size=len(u)),80,700)*e
def papel():u,e=env(.2,22);return bp(rng.normal(size=len(u)),900,5200)*e
def tecla():u,e=env(.05,90);return bp(rng.normal(size=len(u)),600,3800)*e
def sopro(d=.6,a=250,b=1500):u=np.arange(int(d*SR))/SR;return bp(rng.normal(size=len(u)),a,b)*np.sin(np.pi*u/d)**2
def motor(d):u=np.arange(int(d*SR))/SR;return (np.sign(np.sin(6.2832*47*u))*.3+np.sin(6.2832*94*u)+bp(rng.normal(size=len(u)),60,400)*2)*np.minimum(1,np.minimum(u/.3,(d-u)/.3))
def certo():
    o=np.zeros(int(.7*SR))
    for i,f in enumerate((659.3,987.8)):
        u,e=env(.5,7);j=int(i*.09*SR);o[j:j+len(u)]+=np.sin(6.2832*f*u)*e
    return o
def erro():u,e=env(.35,9);return np.sign(np.sin(6.2832*150*u))*e
for k in range(3):poe(.35+k,tecla(),.20)
poe(q(0,'em')+.02,sopro(.4),.10);poe(q(0,'em')+.28,baque(),.16);poe(ib(1)+.35,sopro(.8),.12);poe(ib(1)+.85,baque(),.16)
poe(ib(2)-.1,sopro(2.0,120,900),.22);poe(q(2,'quatro'),pop(.7),.10);poe(q(3,'mandar')-.12,tecla(),.22);poe(q(3,'mandar'),sopro(.7),.14)
poe(q(4,'ana')-.2,sopro(1.2),.08);poe(q(4,'não')+.05,erro(),.05);poe(q(4,'não')+.05,baque(),.12)
d=q(5,'mas')-ib(5);poe(ib(5),motor(d+.1),.028);poe(q(5,'mas')-.08,baque(),.16)
for i in range(22):poe(ib(6)+.15+i*.085,papel(),.06)
poe(q(6,'guardada'),pop(.8),.10);poe(q(6,'banco') if 0 else F[6]['pal'][-2][1]-.5,sopro(1.0),.08)
for i in range(4):poe(ib(7)+.35+i*.16,pop(.9+.08*i),.07)
poe(q(7,'telefone'),pop(1.1),.10)
for i in range(16):poe(ib(8)+.15+i*.14,tecla(),.06)
poe(q(8,'lista'),pop(.8),.10);poe(ib(9)-.06,papel(),.14);poe(q(9,'conta')+.12,certo(),.07)
poe(ib(10)-.1,sopro(1.2,80,500),.22);g=q(11,'cinquenta')-.15;p=q(11,'põe')
poe(g,tecla(),.16);poe(g+.1,pop(.6),.10);poe(p-.2,sopro(.7),.07);poe(p+.88,baque(),.12);poe(p+.95,moeda(),.05);poe(q(11,'as'),sopro(1.1),.10)
for i in range(6):poe(ib(12)+.4+i*.07,tecla(),.07)
poe(q(12,'dela')+.25,certo(),.09);poe(ib(13),papel(),.05);poe(ib(14)+.1,sopro(1.3,300,2200),.16);poe(q(14,'poucos'),moeda(),.05)
for w in('madrugada','domingo'):poe(q(15,w)-.2,papel(),.14)
a0,b0=q(16,'trezentos')-.25,q(16,'milhões')+.25
x=a0
while x<b0:poe(x,tecla(),.08);x+=.055
poe(b0,baque(),.18);poe(b0+.02,moeda(.8),.04)
for w in('último','pra'):poe(q(17,w)+.18,baque(),.13)
cama=np.zeros(N);A=[(220,261.6,329.6),(174.6,220,261.6),(130.8,196,261.6),(196,246.9,293.7)];p=0.;i=0
while p<N/SR:
    c=A[i%4];L=4.0;s,e=int(p*SR),min(N,int((p+L+1)*SR));u=np.arange(e-s)/SR;ev=np.minimum(1,u/.8)*np.clip((L+1-u),0,1)
    for f in(c[0]/2,*c):cama[s:e]+=ev*(np.sin(6.2832*f*u)+.3*np.sin(6.2832*f*1.004*u+1))*(.55 if f==c[0]/2 else .28)
    for k in range(8):
        j=s+int(k*.5*SR);u2,e2=env(.28,14);m=min(len(u2),N-j)
        if m>0:cama[j:j+m]+=(np.sin(6.2832*c[[0,1,2,1][k%4]]*2*u2)*e2)[:m]*.45
    p+=L;i+=1
cama=sosfilt(butter(2,2200,fs=SR,output='sos'),cama)*.026;v=np.convolve(np.abs(voz),np.ones(4800)/4800,'same');cama*=1-.4*np.clip(v/.05,0,1)
m=(voz*.9+fx+cama)*np.clip((N/SR-t)/.6,0,1);m=np.tanh(m*1.1)/1.1;sf.write('trilha.wav',np.stack([m,m],1),SR);r=lambda x:round(20*np.log10(np.sqrt(np.mean(x**2))+1e-9),1);print('voz',r(voz),'fx',r(fx),'cama',r(cama),'pico',np.abs(m).max())
