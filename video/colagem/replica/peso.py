# ink weight per line: area difference / outline length = how much bolder the template stroke is (px per side)
import numpy as np, subprocess, sys
ref = np.load(sys.argv[1]); qd = sys.argv[2]
def png(p):
    return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',p,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout,np.uint8).reshape(512,288,3)
cases = [  # name, frame, rows, cols, bg, ink
 ('IMAGEM',60,(150,205),(10,280),(250,87,30),(11,9,5)),
 ('SUA',60,(88,142),(10,280),(250,87,30),(11,9,5)),
 ('INEG',70,(268,312),(10,280),(250,87,30),(235,226,210)),
 ('FALTA',0,(282,325),(10,280),(235,226,210),(11,9,5)),
 ('parece',0,(255,282),(10,280),(235,226,210),(11,9,5)),
 ('NORTE',119,(240,330),(10,215),(235,226,210),(11,9,5)),
]
for n,f,(r0,r1),(c0,c1),bg,ink in cases:
    out=[]
    for im in (ref[f].astype(float), png(f'{qd}/frame-{f:05d}.png').astype(float)):
        bg_=np.array(bg,float); ink_=np.array(ink,float)
        a=((im[r0:r1,c0:c1]-bg_)@(ink_-bg_))/((ink_-bg_)@(ink_-bg_))
        a=np.clip(a,0,1)
        gy,gx=np.gradient(a); per=np.hypot(gx,gy).sum()
        out.append((a.sum(),per))
    (A1,P1),(A2,P2)=out
    print(f'{n:7s} area ref {A1:7.0f} rep {A2:7.0f}  outline {P1:5.0f}/{P2:5.0f}  bolder by {(A1-A2)/((P1+P2)/2):+.2f} px/side')
