# narracao + efeitos discretos + cama musical suave, tudo sintetizado aqui
import json,numpy as np,soundfile as sf
from scipy.signal import resample_poly,butter,sosfilt
SR=48000;D=json.load(open('voz.json'));ini=np.cumsum([0]+[d['dur'] for d in D]);N=int(ini[-1]*SR)+SR
voz=np.zeros(N);fx=np.zeros(N);rng=np.random.default_rng(3)
for k,d in enumerate(D):
    for f in d['falas']:
        a,sr=sf.read(f['arq']);a=resample_poly(a,SR,sr);n=int(SR*.012);a[:n]*=np.linspace(0,1,n);a[-n:]*=np.linspace(1,0,n);a=a/np.sqrt(np.mean(a[np.abs(a)>.02]**2))*.115;i=int((ini[k]+f['ini'])*SR);voz[i:i+len(a)]+=a
def poe(t,a,g):
    i=int(t*SR);a=a[:max(0,N-i)];fx[i:i+len(a)]+=a*g
def env(d,k):t=np.arange(int(d*SR))/SR;return t,np.exp(-t*k)*np.minimum(1,t/.004)
def moeda(p=1):t,e=env(.5,9);return (np.sin(6.2832*1975*p*t)+.6*np.sin(6.2832*2637*p*t)+.25*np.sin(6.2832*3951*p*t))*e
def pop(p=1):t,e=env(.12,38);return np.sin(6.2832*(330*p*t+900*p*np.exp(-t*60)/-60))*e
def papel():t,e=env(.22,20);return sosfilt(butter(2,[900,5200],'band',fs=SR,output='sos'),rng.normal(size=len(t)))*e
def tecla():t,e=env(.05,90);return sosfilt(butter(2,[600,3800],'band',fs=SR,output='sos'),rng.normal(size=len(t)))*e
def sopro(d=.5):t=np.arange(int(d*SR))/SR;return sosfilt(butter(2,[300,1600],'band',fs=SR,output='sos'),rng.normal(size=len(t)))*np.sin(np.pi*t/d)**2
def certo():
    a=np.zeros(int(.7*SR))
    for i,f in enumerate((659.3,987.8)):
        t,e=env(.5,7);j=int(i*.09*SR);a[j:j+len(t)]+=np.sin(6.2832*f*t)*e
    return a
T=lambda k,s:ini[k]+s
for i in range(18):poe(T(0,2.5+i*.09),pop(.8+.03*i),.05)
for i in range(9):poe(T(1,.1+i*.14),papel(),.07)
for i in range(6):poe(T(1,2.0+i*.1),moeda(1+.04*i),.018)
for b in(.35,.68,1.0,1.42):poe(T(2,b),tecla(),.16)
poe(T(2,1.5),sopro(),.10)
for i in range(7):poe(T(3,.15+i*.2),papel(),.05)
poe(T(3,1.95),pop(.6),.09);poe(T(3,3.7),pop(.7),.08)
for i in range(3):poe(T(3,4.7+i*.28),pop(.55),.07)
poe(T(4,.5),pop(),.06);poe(T(5,.25),pop(1.2),.08);poe(T(6,.35),pop(.9),.08)
for b in(.7,.86,1.02,2.2,2.55,2.9):poe(T(7,b),papel(),.09)
poe(T(7,1.9),moeda(.8),.05);poe(T(7,3.0),pop(.55),.09)
for i in range(6):poe(T(8,.55+i*.16),moeda(1+.05*i),.016)
for i in range(4):poe(T(8,2.75+i*.28),pop(.55),.07)
for i in range(18):poe(T(9,.75+i*.085),papel(),.035);poe(T(9,3.75+i*.13),moeda(1+.02*i),.022)
poe(T(10,.85),tecla(),.14);poe(T(10,.8),moeda(),.04);poe(T(10,1.0),sopro(),.09);poe(T(10,1.85),certo(),.05);poe(T(10,2.75),pop(),.06)
poe(T(11,.5),pop(.6),.09);poe(T(11,2.4),tecla(),.14);poe(T(11,2.55),sopro(),.09);poe(T(11,3.75),tecla(),.16);poe(T(11,4.0),sopro(1.0),.12);poe(T(11,6.15),certo(),.05);poe(T(11,7.1),moeda(),.04)
poe(T(12,.8),papel(),.10);poe(T(12,2.8),pop(1.2),.08)
poe(T(13,.9),pop(),.06);poe(T(13,1.3),pop(1.2),.05);poe(T(14,.75),certo(),.05)
for i in range(18):poe(T(15,.15+i*.12),pop(.8+.03*i),.055)
poe(T(16,.1),sopro(.9),.08);poe(T(16,.5),certo(),.04)
# cama: acordes lentos; mais abertos depois da virada (tomada 9)
t=np.arange(N)/SR;cama=np.zeros(N);A=[(220,261.6,329.6),(174.6,220,261.6),(146.8,220,293.7),(164.8,207.7,246.9)];B=[(261.6,329.6,392),(196,246.9,293.7),(220,261.6,329.6),(174.6,220,261.6)]
p=0.;i=0
while p<ini[-1]:
    c=(A if p<ini[9] else B)[i%4];L=5.2;a,b=int(p*SR),min(N,int((p+L+1.6)*SR));u=np.arange(b-a)/SR;e=np.minimum(1,u/1.4)*np.clip((L+1.6-u)/1.6,0,1)
    for f in(c[0]/2,*c):cama[a:b]+=e*(np.sin(6.2832*f*u)+.35*np.sin(6.2832*f*1.003*u+1)+.12*np.sin(6.2832*2*f*u))*(.6 if f==c[0]/2 else .35)
    p+=L;i+=1
cama=sosfilt(butter(2,1400,fs=SR,output='sos'),cama)*.024
v=np.convolve(np.abs(voz),np.ones(4800)/4800,'same');cama*=1-.45*np.clip(v/.05,0,1)
fim=np.clip((ini[-1]-t)/1.2,0,1);m=(voz+fx*1.2+cama)*np.where(t>ini[-1]-1.2,fim,1);m=np.tanh(m*1.15)/1.15
sf.write('trilha.wav',np.stack([m,m],1)[:int(ini[-1]*SR)],SR);rms=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-9);print('voz',rms(voz),'fx',rms(fx),'cama',rms(cama),'pico',np.abs(m).max())
