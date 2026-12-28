"""Check a live SVG really animates when shown as an <img> (how Obsidian and GitHub show it).

Run:  uv run --no-project --with playwright==1.56.0 --with pillow python scripts/check_live.py file.svg
Saves check_a.png and check_b.png (1 s apart) next to the SVG and says whether they differ.
"""
import sys, time, pathlib
from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops
f = pathlib.Path(sys.argv[1]).resolve()
html = f.with_name("_check.html")
html.write_text(f'<html><body style="margin:0"><img src="{f.name}" style="width:100%"></body></html>')
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1200, "height": 700})
    pg.goto(html.as_uri()); time.sleep(5)
    a = f.with_name("check_a.png"); c = f.with_name("check_b.png")
    pg.screenshot(path=str(a)); time.sleep(1); pg.screenshot(path=str(c)); b.close()
html.unlink()
moving = ImageChops.difference(Image.open(a).convert("RGB"), Image.open(c).convert("RGB")).getbbox() is not None
print("animating as <img>:", moving, "| look at", a.name, "to confirm the Manrope font")
