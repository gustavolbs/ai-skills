import subprocess,sys
W,H=288,512
def load(p):
    return subprocess.run(['ffmpeg','-v','error','-i',p,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
def px(r,x,y): i=(y*W+x)*3; return tuple(r[i:i+3])
