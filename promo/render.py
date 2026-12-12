"""Render index.html to video frames.

Usage:
  python render.py stills 1.5 5.2 12        -> stills/frame_<t>.jpg
  python render.py video                    -> out/videnti_silent.mp4
"""
import http.server, os, subprocess, sys, threading, functools
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.abspath(__file__))
FPS = 30
PORT = 8765


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    h = functools.partial(Quiet, directory=ROOT)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def open_page(p):
    args = ["--ignore-gpu-blocklist", "--enable-webgl", "--hide-scrollbars"]
    b = None
    for ch in ("chrome", "msedge"):
        try:
            b = p.chromium.launch(channel=ch, args=args)
            break
        except Exception as e:
            print("launch", ch, "failed:", str(e).splitlines()[0])
    page = b.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
    errs = []
    page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.goto(f"http://127.0.0.1:{PORT}/index.html")
    page.wait_for_function("window.ready !== undefined")
    page.evaluate("window.ready")
    return b, page, errs


def main():
    mode = sys.argv[1]
    serve()
    with sync_playwright() as p:
        b, page, errs = open_page(p)
        if mode == "stills":
            os.makedirs(os.path.join(ROOT, "stills"), exist_ok=True)
            for t in sys.argv[2:]:
                page.evaluate(f"window.renderAt({float(t)})")
                page.screenshot(path=os.path.join(ROOT, "stills", f"frame_{t}.jpg"), type="jpeg", quality=85)
        else:
            import imageio_ffmpeg
            end = page.evaluate("window.TIMELINE.END")
            n = int(round(end * FPS))
            os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
            out = os.path.join(ROOT, "out", "videnti_silent.mp4")
            ff = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS),
                                   "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "17",
                                   "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
            for i in range(n):
                page.evaluate(f"window.renderAt({i / FPS})")
                ff.stdin.write(page.screenshot(type="jpeg", quality=95))
                if i % 60 == 0:
                    print(f"frame {i}/{n}", flush=True)
            ff.stdin.close()
            ff.wait()
            print("wrote", out)
        if errs:
            print("PAGE ERRORS:", *errs, sep="\n  ")
        b.close()


if __name__ == "__main__":
    main()
