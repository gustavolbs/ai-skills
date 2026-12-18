# per letter: best subpixel shift of the replica onto the template, and error before/after (tells if the gap is position or shape)
import numpy as np, subprocess, sys
ref=np.load(sys.argv[1]); qd=sys.argv[2]
def png(p): return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',p,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout,np.uint8).reshape(512,288,3)
def shift(a,dy,dx):
    F=np.fft.fft2(a); ky=np.fft.fftfreq(a.shape[0])[:,None]; kx=np.fft.fftfreq(a.shape[1])[None]
    return np.real(np.fft.ifft2(F*np.exp(-2j*np.pi*(ky*dy+kx*dx))))
for name,f,(r0,r1) in [('SUA',70,(80,148)),('IMAGEM',70,(145,212)),('INEG',70,(262,318)),('FALTA',0,(278,330)),('IDENT',0,(330,384)),('parece',0,(248,286)),('NORTE',119,(232,340))]:
    T=ref[f,r0:r1].astype(float).mean(2); R=png(f'{qd}/frame-{f:05d}.png')[r0:r1].astype(float).mean(2)
    bg=np.median(T); ink=np.abs(T-bg)>40
    cols=ink.any(0); runs=[];c=0
    while c<288:
        if cols[c]:
            s=c
            while c<288 and cols[c]: c+=1
            runs.append((s,c))
        else: c+=1
    out=[]
    for s,e in runs:
        a,b=max(s-4,0),min(e+4,288)
        t=T[:,a:b]; r=R[:,a:b]; m0=((t-r)**2).mean(); best=(m0,0,0)
        for dy in np.arange(-2,2.01,0.25):
            for dx in np.arange(-2,2.01,0.25):
                m=((t-shift(r,dy,dx))[3:-3,3:-3]**2).mean()
                if m<best[0]: best=(m,dy,dx)
        out.append(f'{s}:{best[2]:+.2f},{best[1]:+.2f} {10*np.log10(255**2/max(m0,1e-3)):.0f}->{10*np.log10(255**2/max(best[0],1e-3)):.0f}')
    print(name,' | '.join(out))
