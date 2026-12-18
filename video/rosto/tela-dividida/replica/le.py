"""Lê um vídeo inteiro como array numpy (quadros, altura, largura, 3). Uso interno da réplica."""
import subprocess, json, numpy as np
def le(path, w=None, h=None):
    info = json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','json',path]))['streams'][0]
    W, H = w or info['width'], h or info['height']
    vf = ['-vf', f'scale={W}:{H}:flags=bicubic'] if (w or h) else []
    raw = subprocess.check_output(['ffmpeg','-v','error','-i',path,*vf,'-f','rawvideo','-pix_fmt','rgb24','-'])
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
