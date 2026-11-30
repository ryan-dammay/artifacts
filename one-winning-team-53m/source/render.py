import subprocess, sys, os, time
from scene import *
r = Renderer()
out_tmp = "53M_tmp.mp4"
cmd = ["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
       "-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","-movflags","+faststart",out_tmp]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
N = int(DUR*FPS)
info = skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
t0=time.time()
for i in range(N):
    s = r.render(i/FPS)
    arr = s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
    p.stdin.write(arr.tobytes())
    if i % 30 == 0: print(i, round(time.time()-t0), flush=True)
p.stdin.close(); rc = p.wait()
if rc == 0: os.rename(out_tmp, "53m-one-winning-team-3840x2160.mp4"); print("done")
else: print("ffmpeg failed", rc)
