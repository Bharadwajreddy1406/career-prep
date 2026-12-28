"""Helpers for 'live' animated SVG diagrams: one looping timeline (SMIL), Manrope embedded."""
import base64, pathlib
HERE = pathlib.Path(__file__).parent
FONT = base64.b64encode((HERE / "manrope-latin.woff2").read_bytes()).decode()
BG, CARD, INK, MUT, DIM, LINE = "#2d3142", "#363b50", "#f5f5f5", "#bfc0c0", "#8a90a6", "#6b7088"
ORANGE, CYAN, VIOLET, GREEN = "#f08a59", "#6cc4d8", "#b49cf0", "#7fd39b"

class Timeline:
    def __init__(self, total):
        self.T = total
    def kt(self, *pairs):
        """pairs of (time_s, value) -> (values, keyTimes) over the whole loop, holding ends."""
        pts = sorted(pairs)
        if pts[0][0] > 0: pts = [(0, pts[0][1])] + pts
        if pts[-1][0] < self.T: pts = pts + [(self.T, pts[-1][1])]
        vals = ";".join(str(v) for _, v in pts)
        kts = ";".join(f"{min(t / self.T, 1):.5f}" for t, _ in pts)
        return vals, kts
    def anim(self, attr, *pairs, calc="linear"):
        v, k = self.kt(*pairs)
        return f'<animate attributeName="{attr}" values="{v}" keyTimes="{k}" dur="{self.T}s" repeatCount="indefinite" calcMode="{calc}"/>'
    def fade(self, t_in, t_out=None, d=0.35):
        t_out = t_out if t_out is not None else self.T - 0.45
        return self.anim("opacity", (0, 0), (t_in, 0), (t_in + d, 1), (t_out, 1), (min(t_out + d, self.T), 0))
    def slide(self, t_in, dy=10, d=0.45):
        v, k = self.kt((0, f"0 {dy}"), (t_in, f"0 {dy}"), (t_in + d, "0 0"))
        return (f'<animateTransform attributeName="transform" type="translate" values="{v}" keyTimes="{k}" '
                f'dur="{self.T}s" repeatCount="indefinite" calcMode="spline" keySplines="{";".join(["0 0 1 1"] + ["0.2 0.8 0.2 1"] + ["0 0 1 1"] * (k.count(";") - 2))}"/>')
    def motion(self, path_id, t0, d):
        """Travel along path once per loop between t0 and t0+d (eased)."""
        k = f"0;{t0/self.T:.5f};{(t0+d)/self.T:.5f};1"
        return (f'<animateMotion dur="{self.T}s" repeatCount="indefinite" keyPoints="0;0;1;1" keyTimes="{k}" '
                f'calcMode="spline" keySplines="0 0 1 1;0.45 0 0.55 1;0 0 1 1"><mpath href="#{path_id}"/></animateMotion>')
    def blink(self, t0, d, fin=0.12):
        return self.anim("opacity", (0, 0), (t0, 0), (t0 + fin, 1), (t0 + d - fin, 1), (t0 + d, 0))

def flow(path_id, d, color=LINE, t_in=0.0, tl=None, speed=1.0, w=1.6, dash="7 7"):
    """A connector: always-flowing dashes along path d, fading in at t_in."""
    return (f'<path id="{path_id}" d="{d}" fill="none" stroke="none"/>'
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-dasharray="{dash}" stroke-linecap="round" opacity="0">'
            f'<animate attributeName="stroke-dashoffset" from="0" to="-14" dur="{0.5/speed:.3f}s" repeatCount="indefinite"/>'
            + (tl.fade(t_in) if tl else "") + '</path>')

def packet(path_id, t0, d, color, tl, r=5, label=None):
    """A glowing dot (or a labelled pill) travelling along a path."""
    if label:
        w = len(label) * 6.6 + 18
        body = (f'<rect x="{-w/2:.1f}" y="-11" width="{w:.1f}" height="22" rx="11" fill="{BG}" stroke="{color}" stroke-width="1.5"/>'
                f'<text y="4" text-anchor="middle" font-size="11" font-weight="700" fill="{color}">{label}</text>')
    else:
        body = (f'<circle r="{r*2.4}" fill="{color}" opacity="0.18"/><circle r="{r*1.5}" fill="{color}" opacity="0.28"/>'
                f'<circle r="{r}" fill="{color}"/>')
    return f'<g opacity="0">{body}{tl.motion(path_id, t0, d)}{tl.blink(t0, d)}</g>'

def card(x, y, w, h, icon, title, sub, accent, tl, t_in, glows=()):
    """A node card that slides in, with optional glow windows [(t0, t1), ...]."""
    glow = ""
    for t0, t1 in glows:
        glow += (f'<rect x="{x-4}" y="{y-4}" width="{w+8}" height="{h+8}" rx="16" fill="none" stroke="{accent}" stroke-width="2" opacity="0">'
                 + tl.anim("opacity", (0, 0), (t0, 0), (t0 + 0.25, 0.95), (t1 - 0.25, 0.95), (t1, 0)) + '</rect>')
    return (f'<g opacity="0">{tl.fade(t_in)}<g>{tl.slide(t_in)}'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{CARD}" stroke="#4a5068" stroke-width="1.2"/>{glow}'
            f'<g transform="translate({x + w/2},{y + 30})">{icon(accent)}</g>'
            f'<text x="{x + w/2}" y="{y + 68}" text-anchor="middle" font-size="14" font-weight="700" fill="{INK}">{title}</text>'
            f'<text x="{x + w/2}" y="{y + 86}" text-anchor="middle" font-size="11" font-weight="500" fill="{MUT}">{sub}</text>'
            f'</g></g>')

def captions(items, x, y, tl, size=15):
    """items: [(t0, t1, text, color)] - cross-fading captions."""
    o = ""
    for t0, t1, s, c in items:
        o += (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="600" fill="{c}" opacity="0">{s}'
              + tl.anim("opacity", (0, 0), (t0, 0), (t0 + 0.3, 1), (t1 - 0.3, 1), (t1, 0)) + '</text>')
    return o

def document(W, H, body, tl, title_text):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Manrope, sans-serif">'
            f'<title>{title_text}</title>'
            f'<style>@font-face{{font-family:Manrope;font-weight:400 800;src:url(data:font/woff2;base64,{FONT}) format("woff2")}}</style>'
            f'<rect width="{W}" height="{H}" fill="{BG}"/>'
            f'<g opacity="1">{tl.anim("opacity", (0, 0), (0.15, 1), (tl.T - 0.35, 1), (tl.T, 0))}{body}</g></svg>')

# ---- simple line icons, drawn around (0,0), ~28px ----
def ic_person(c): return f'<g fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round"><circle cy="-5" r="6"/><path d="M -11,12 Q 0,0 11,12"/></g>'
def ic_ear(c): return f'<g fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round"><path d="M -8,-2 a8,8 0 1 1 16,0 v4 a8,8 0 0 1 -16,0z"/><path d="M -12,-2 v6 M 12,-2 v6"/></g>'
def ic_wave_text(c): return (f'<g fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round"><path d="M -13,0 v0 M -9,-6 v12 M -5,-3 v6"/>'
                             f'<path d="M 1,-6 h12 M 1,0 h9 M 1,6 h12"/></g>')
def ic_chip(c): return (f'<g fill="none" stroke="{c}" stroke-width="2"><rect x="-9" y="-9" width="18" height="18" rx="3"/>'
                        f'<path d="M -4,-13 v4 M 4,-13 v4 M -4,9 v4 M 4,9 v4 M -13,-4 h4 M -13,4 h4 M 9,-4 h4 M 9,4 h4" stroke-linecap="round"/><circle r="3" fill="{c}" stroke="none"/></g>')
def ic_list(c): return f'<g fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round"><path d="M -11,-7 h22 M -11,0 h22 M -11,7 h13"/></g>'
def ic_speaker(c): return (f'<g fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M -12,-4 h5 l7,-6 v20 l-7,-6 h-5z"/>'
                           f'<path d="M 4,-4 q 4,4 0,8 M 8,-8 q 8,8 0,16"/></g>')
def ic_gear(c): return f'<g fill="none" stroke="{c}" stroke-width="2"><circle r="6"/><path d="M 0,-12 v4 M 0,8 v4 M -12,0 h4 M 8,0 h4 M -8.5,-8.5 l3,3 M 5.5,5.5 l3,3 M -8.5,8.5 l3,-3 M 5.5,-5.5 l3,-3" stroke-linecap="round"/></g>'
