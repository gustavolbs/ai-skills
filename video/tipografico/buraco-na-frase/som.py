# Todo o som e sintetizado aqui. Nao usa arquivo de terceiros.
import numpy as np,subprocess
from scipy.signal import butter,sosfilt
SR=48000;FPS=30;N=620;n=int(SR*N/FPS)+SR
out=np.zeros((n,2));R=np.random.default_rng(3)
C=dict(um=0,dois=96,tres=192,quatro=288,cinco=388,seis=496);QUEDA=20;PINO=C['seis']+40
def t(d):return np.arange(int(d*SR))/SR
def pp(x,tipo,f):return sosfilt(butter(2,f,tipo,fs=SR,output='sos'),x)
def poe(x,q,g=1,pan=0):
    i=int(q/FPS*SR);x=np.asarray(x)*g
    if i<0:x=x[-i:];i=0
    L=min(len(x),n-i);a=(pan+1)*np.pi/4
    out[i:i+L,0]+=x[:L]*np.cos(a);out[i:i+L,1]+=x[:L]*np.sin(a)
def env(T,a,d):return np.minimum(T/a,1)*np.exp(-T/d)
def sino(f0,d,dec,h=(1,.35,.12)):
    T=t(d);return sum(k*np.sin(2*np.pi*f0*(i+1)*T)*np.exp(-T*(i+1)/dec) for i,k in enumerate(h))*np.minimum(T/.003,1)
def toque(f0=900,d=.07,dec=.018):
    T=t(d);return np.sin(2*np.pi*f0*T)*np.exp(-T/dec)+.25*pp(R.normal(size=len(T)),'highpass',3000)*np.exp(-T/.005)
def baque(f0=95,f1=38,d=.6):
    T=t(d);f=f1+(f0-f1)*np.exp(-T/.05);return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-T/.16)
def sopro(d,a,b,sobe=True):
    T=t(d);x=R.normal(size=len(T));P=8;o=np.zeros(len(T));u=T/d
    for k in range(P):
        fc=a*(b/a)**(k/(P-1));w=np.exp(-((u*(P-1)-k)/1.1)**2);o+=pp(x,'bandpass',[fc*.7,min(fc*1.4,20000)])*w
    return o*(u**2 if sobe else np.sin(np.pi*u))
# 1. o chao treme, racha e abre
T=t(.6);poe(pp(R.normal(size=len(T)),'lowpass',160)*(T/.6)**2,QUEDA-17,1.1)
for i in range(9):poe(pp(R.normal(size=int(.03*SR)),'highpass',1500)*np.exp(-t(.03)/.006),QUEDA-6+i*.8,.22,R.uniform(-.5,.5))
poe(baque(120,34,.9),QUEDA,.95);poe(pp(R.normal(size=int(.5*SR)),'lowpass',900)*np.exp(-t(.5)/.11),QUEDA,.6)
for i in range(16):poe(toque(R.uniform(350,900),.05,.01),QUEDA+6+i*1.5+R.uniform(0,1.5),.10,R.uniform(-.7,.7))
for i,o in enumerate([2,3,1,4,0,5]):
    T=t(.35);poe(np.sin(2*np.pi*np.cumsum(900*np.exp(-T*4.5))/SR)*env(T,.01,.13),QUEDA+4+i*1.5,.13,(o-2.5)/5)
# o buraco engole o texto e o fundo abre
for c in list(C.values())[1:]:
    poe(sopro(.62,300,5200),c-18,.30);T=t(.3);poe(np.sin(2*np.pi*np.cumsum(150+420*(T/.3)**2)/SR)*env(T,.02,.12),c-5,.28);poe(baque(80,40,.4),c-1,.45)
# 2. letras passam; as da direita tropecam; o p cai e quica
i0=C['dois']
for i in range(17):poe(toque(1500+i*18,.04,.008),i0+6+i*.9,.07,-.4+i*.05)
for k in range(9):
    q=i0+21+k*2.6
    poe(toque(520,.05,.012),q+7,.16,-.5)
    if k<4:
        T=t(.16);poe(np.sin(2*np.pi*np.cumsum(230-70*np.sin(np.pi*T/.16))/SR)*np.sin(np.pi*T/.16),q+6,.20)
T=t(.5);poe(np.sin(2*np.pi*np.cumsum(760*np.exp(-T*3.2))/SR)*env(T,.02,.2),i0+21+4*2.6+13,.24)
for k,g in ((31,.55),(38,.28),(43,.14)):poe(baque(240,120,.12),i0+21+4*2.6+k,g)
# 3. pulos
i0=C['tres'];esc=[523.25,587.33,659.25,783.99,880,1046.5,1174.66,1318.5]
for i in range(11):poe(toque(1600+i*18,.04,.008),i0+6+i*.8,.07,-.4+i*.07)
def boing(f):
    T=t(.2);return np.sin(2*np.pi*np.cumsum(f*(1+.45*(T/.2)))/SR)*env(T,.005,.07)
for i in range(10):poe(boing(330+i*26),i0+24+i*1.9,.16,-.6+i*.12)
for i in range(8):poe(sino(esc[i],.4,.1),i0+42+i*2.2,.13,-.5+i*.14)
# 4. curva lisa
i0=C['quatro'];T=t(2.7);x=pp(R.normal(size=len(T)),'bandpass',[500,2600]);poe(x*np.sin(np.pi*T/2.7)**1.5,i0+2,.16)
for q,f in ((8,392),(17,493.88),(28,587.33)):poe(sino(f,1.4,.5),i0+q,.15)
# 5. carros
i0=C['cinco']
for k,a in enumerate((4,25,46,67)):
    d=1.9;T=t(d);q=i0+a+(2100-900)/38;u=T-d/2;v=np.exp(-(u/.30)**2);fq=118*(1-.16*np.tanh(u*5))*(1+.04*k)
    ph=2*np.pi*np.cumsum(fq)/SR;m=np.tanh(1.5*np.sin(ph)+.8*np.sin(2*ph)+.4*np.sin(3*ph))
    p=pp(R.normal(size=len(T)),'bandpass',[350,2200]);poe((m*.22+p*.5)*v,q-d/2*FPS,.30,.45)
for q in (10,19,32,38):poe(pp(R.normal(size=int(.12*SR)),'bandpass',[700,3500])*np.exp(-t(.12)/.03),i0+q+4,.16,-.3 if q in(10,32) else .3)
# 6. pergunta e pino
i0=C['seis']
for i in range(40):poe(toque(1500+i*9,.035,.007),i0+9+i*.75,.05,-.3+(i%14)*.045)
poe(baque(200,70,.35),PINO+3,.75);poe(toque(1300,.09,.02),PINO+3,.3)
for k,f in enumerate((523.25,783.99,1046.5)):poe(sino(f,1.9,.7),PINO+4+k*2.4,.15,-.2+.2*k)
for k,f in enumerate((1318.5,1567.98)):poe(sino(f,1.2,.4),PINO+25+k*2.4,.09)
# base: pulso grave e um acorde leve por cena; para no fim para a pergunta respirar
AC={'um':(130.81,),'dois':(110,130.81,164.81),'tres':(87.31,130.81,174.61),'quatro':(98,146.83,196),'cinco':(110,164.81,220),'seis':(87.31,130.81,174.61)}
P=list(C.items())+[('fim',N)]
for (nm,a),(_,b) in zip(P,P[1:]):
    d=(b-a)/FPS+.3;T=t(d)
    if nm!='um':
        w=sum(np.sin(2*np.pi*f*T)+.3*np.sin(4*np.pi*f*T) for f in AC[nm])/len(AC[nm]);poe(pp(w,'lowpass',900)*np.minimum(T/.25,1)*np.minimum((d-T)/.35,1),a,.10)
q=C['dois']
while q<C['seis']-6:
    poe(baque(105,46,.22),q,.34);poe(pp(R.normal(size=int(.05*SR)),'highpass',6500)*np.exp(-t(.05)/.012),q+8,.09,.2);poe(sino(AC['dois'][0]*2,.2,.05),q+12,.07);q+=16
M=out[:int(SR*N/FPS)];k=int(.35*SR);M[-k:]*=np.linspace(1,0,k)[:,None]**1.5
M=np.tanh(M*1.15);M/=np.abs(M).max()/.89
import wave
w=wave.open('som.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((M*32767).astype('<i2').tobytes());w.close()
