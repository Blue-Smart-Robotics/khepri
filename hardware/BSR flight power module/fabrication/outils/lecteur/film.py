"""film.py <debut> <pas> : images de l'animation, etape par etape, puis un morceau mp4 par etape"""
import sys,subprocess,os
from playwright.sync_api import sync_playwright
FPS=12; os.makedirs("film",exist_ok=True)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--no-sandbox"]); p=b.new_page(viewport=dict(width=1280,height=720)); p.goto("file:///home/claude/work/depot/assemblage.html"); p.wait_for_function("()=>window.film",timeout=120000); p.evaluate("window.arret=true")
    p.add_style_tag(content="#cde,#nom{display:none!important}")
    for i in range(int(sys.argv[1]),p.evaluate("film.E.length"),int(sys.argv[2])):
        n=p.evaluate(f"film.E[{i}].k.length"); note=p.evaluate(f"film.E[{i}].note.length"); f=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","image2pipe","-c:v","mjpeg","-framerate",str(FPS),"-i","-","-c:v","libx264","-pix_fmt","yuv420p","-crf","24","-r",str(FPS),f"film/{i:02d}.mp4"],stdin=subprocess.PIPE)
        p.evaluate(f"film.aller({i})"); p.wait_for_timeout(300); im=None
        for k in range(int(n*1.3*FPS)+1): p.evaluate(f"film.image({i},{k/FPS})"); im=p.screenshot(type="jpeg",quality=88); f.stdin.write(im)
        for _ in range(int(FPS*max(1.5,min(5,note/60)))): f.stdin.write(im)
        f.stdin.close(); f.wait(); print(i,n,flush=True)
    b.close()
