"""Render a live SVG to a GIF (fallback) by stepping its SMIL clock frame by frame.

Run:  uv run --no-project --with playwright==1.56.0 --with imageio-ffmpeg \
          python scripts/render_gif.py in.svg out.gif [fps] [preview_seconds ...]
Preview seconds (e.g. 1.2 6.5) also save preview_<t>.png next to the GIF, for checking layout.
"""
import sys, pathlib, subprocess, tempfile, re
import imageio_ffmpeg
from playwright.sync_api import sync_playwright

src, out = sys.argv[1], sys.argv[2]
fps = int(sys.argv[3]) if len(sys.argv) > 3 else 50
previews = [float(x) for x in sys.argv[4:]]
svg = pathlib.Path(src).read_text()
W, H = map(int, re.search(r'viewBox="0 0 (\d+) (\d+)"', svg).groups())
T = float(re.search(r'dur="([\d.]+)s" repeatCount="indefinite"', svg.split("</style>")[1]).group(1))
with tempfile.TemporaryDirectory() as d, sync_playwright() as p:
    d = pathlib.Path(d)
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": W, "height": H})
    pg.set_content(f'<html><body style="margin:0">{svg}</body></html>')
    pg.evaluate("document.fonts.ready")
    pg.evaluate("document.querySelector('svg').pauseAnimations()")
    def shot(t, path):
        pg.evaluate(f"document.querySelector('svg').setCurrentTime({t})")
        pg.screenshot(path=str(path))
    for t in previews:
        shot(t, pathlib.Path(out).with_name(f"preview_{t:.1f}.png"))
    n = int(T * fps)
    for i in range(n):
        shot(i / fps, d / f"f{i:05d}.png")
    b.close()
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-framerate", str(fps),
                    "-i", str(d / "f%05d.png"),
                    "-vf", "split[a][b];[a]palettegen=max_colors=128:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle",
                    "-loop", "0", out], check=True)
print(f"{n} frames at {fps} fps -> {out} ({pathlib.Path(out).stat().st_size // 1024} KB)")
