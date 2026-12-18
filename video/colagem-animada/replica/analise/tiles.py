# usage: tiles.py VID FRAMES... -> per-frame psnr and worst 24x32 tiles (x,y,mse) vs reference
import sys,subprocess,math
sys.path.insert(0,'.'); from px import *
vid=sys.argv[1]
def frame(path,n):
    return subprocess.run(['ffmpeg','-v','error','-i',path,'-vf',f'select=eq(n\\,{n})','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
for a in sys.argv[2:]:
    f=int(a); r=load('../'+__import__('os').environ.get('RF','refq')+'/%03d.png'%f); q=frame(vid,f-1)
    tot=0;tiles={}
    for y in range(H):
        for x in range(W):
            i=(y*W+x)*3; e=sum((r[i+k]-q[i+k])**2 for k in range(3))/3; tot+=e
            tiles[(x//24,y//32)]=tiles.get((x//24,y//32),0)+e
    mse=tot/(W*H); worst=sorted(tiles.items(),key=lambda t:-t[1])[:6]
    print(f,'psnr %.2f'%(10*math.log10(255**2/mse)),' '.join('(%d,%d):%.0f%%'%(k[0]*24,k[1]*32,100*v/tot) for k,v in worst))
