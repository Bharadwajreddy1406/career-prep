"""Worked example: the streaming voice pipeline. Run: python3 examples/pipeline_example.py out.svg"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))
from livekit import *
W, H, T = 1200, 600, 11.0
tl = Timeline(T)
NW, NH, Y = 130, 100, 150
xs = [30 + i * 202 for i in range(6)]            # gap 72
mid = Y + NH / 2
o = [f'<text x="40" y="58" font-size="24" font-weight="800" fill="{INK}">How a streaming voice agent answers</text>',
     f'<text x="40" y="86" font-size="13" font-weight="500" fill="{DIM}">Cascaded pipeline · every stage starts on the first piece of the last one</text>']
# connectors (behind cards)
cols = [CYAN, ORANGE, ORANGE, VIOLET, CYAN]
for i in range(5):
    o.append(flow(f"c{i}", f"M {xs[i]+NW+4},{mid} H {xs[i+1]-6}", cols[i], t_in=0.35 + 0.22 * (i + 1) + 0.15, tl=tl))
# orchestration bus + control lines
BX0, BX1, BY = xs[1], xs[4] + NW, 380
for j, i in enumerate(range(1, 5)):
    cx = xs[i] + NW / 2
    o.append(flow(f"o{i}", f"M {cx},{BY-4} V {Y+NH+6}", DIM, t_in=1.9, tl=tl, speed=0.6, w=1.2, dash="3 6"))
o.append(f'<g opacity="0">{tl.fade(1.75)}<g>{tl.slide(1.75)}'
         f'<rect x="{BX0}" y="{BY}" width="{BX1-BX0}" height="66" rx="12" fill="{CARD}" stroke="#4a5068" stroke-width="1.2"/>'
         f'<g transform="translate({BX0+34},{BY+33})">{ic_gear(DIM)}</g>'
         f'<text x="{BX0+62}" y="{BY+30}" font-size="14" font-weight="700" fill="{INK}">Orchestration</text>'
         f'<text x="{BX0+62}" y="{BY+48}" font-size="11" font-weight="500" fill="{MUT}">decides whose turn it is · handles barge-in · keeps the history</text></g></g>')
# cards
spec = [(ic_person, "Caller", "speaks", CYAN, [(2.3, 4.9)]),
        (ic_wave_text, "Speech-to-text", "audio to words", CYAN, [(2.5, 5.3)]),
        (ic_chip, "LLM + tools", "thinks, streams", ORANGE, [(5.2, 9.2)]),
        (ic_list, "Sentence buffer", "tokens to sentences", VIOLET, [(5.9, 9.4)]),
        (ic_speaker, "Text-to-speech", "sentence to audio", CYAN, [(6.9, 10.2)]),
        (ic_ear, "Caller", "hears the reply", CYAN, [(7.4, 10.3)])]
for i, (ic, t1, s, a, g) in enumerate(spec):
    o.append(card(xs[i], Y, NW, NH, ic, t1, s, a, tl, 0.3 + 0.22 * i, g))
# packets
t = 2.3
while t < 4.6: o.append(packet("c0", t, 0.7, CYAN, tl)); t += 0.28
o.append(packet("c1", 4.95, 0.8, ORANGE, tl, label="text"))
t = 5.5
while t < 8.9: o.append(packet("c2", t, 0.55, ORANGE, tl, r=3.5)); t += 0.14
o.append(packet("c3", 6.3, 0.75, VIOLET, tl, label="S1"))
o.append(packet("c3", 7.9, 0.75, VIOLET, tl, label="S2"))
t = 7.0
while t < 10.0: o.append(packet("c4", t, 0.7, CYAN, tl)); t += 0.28
# control pulses on the bus lines
for k, i in enumerate(range(1, 5)):
    for t0 in (3.0 + k * 0.15, 6.0 + k * 0.15, 8.6 + k * 0.15):
        o.append(packet(f"o{i}", t0, 0.6, DIM, tl, r=2.5))
# captions + step dots
CY = 520
o.append(captions([(0.0, 2.3, "Watch one turn flow through the pipeline", MUT),
                   (2.3, 4.95, "1 · The caller talks. Audio streams to speech-to-text in 20 ms chunks.", INK),
                   (4.95, 5.6, "2 · The turn ends. The final transcript goes to the LLM.", INK),
                   (5.6, 7.0, "3 · The LLM streams tokens. The buffer cuts them into sentences.", INK),
                   (7.0, T, "4 · The caller hears sentence 1 while the LLM is still writing sentence 2.", ORANGE)], 40, CY, tl))
lg = [(CYAN, "audio"), (ORANGE, "text and tokens"), (VIOLET, "sentences S1, S2"), (DIM, "control")]
x = 40
for c, s in lg:
    o.append(f'<circle cx="{x+5}" cy="{CY+34}" r="5" fill="{c}"/><text x="{x+16}" y="{CY+38}" font-size="11" font-weight="600" fill="{MUT}">{s}</text>')
    x += 30 + len(s) * 7
open(sys.argv[1], "w").write(document(W, H, "".join(o), tl, "Streaming voice pipeline"))
print("ok")
