---
name: live-diagrams
description: Make "live" animated diagrams for notes, in the style of ByteByteGo, Dashmotion and React Flow, as smooth animated SVGs that play in Obsidian and on GitHub. Use when a note needs an animated architecture or flow diagram, an infographic, a pipeline with data moving through it, a state machine walking through states, or when the user asks for smooth, moving, live, Twitter-style or animated diagrams.
---

# Live Diagrams

A **live diagram** is an animated SVG that looks like it's running:
- the boxes build in one by one
- the dashes on every connector keep flowing
- dots and labelled pills travel along the lines
- the box that's working glows
- captions explain each step

The browser draws it live at screen frame rate, so it's **perfectly smooth**, sharp at any zoom, and small (about 80 KB).

The approved reference is `shared_Images/voice-pipeline-live.svg`, which is built by `examples/pipeline_example.py`.

## When to use which image

| Content | Use |
| --- | --- |
| Data or requests moving through stages (pipelines, request flows, streaming) | **Live SVG** (this skill) |
| A process that walks through states or decisions | **Live SVG** |
| Pure structure that doesn't change (layers, schemas, an architecture snapshot) | Static PNG (diagram-design skill, dark skin, Manrope) |
| Somewhere an SVG can't be shown | GIF rendered from the live SVG (`scripts/render_gif.py`) |

## The style (keep every diagram consistent)

- **Background** `#2d3142`, **cards** `#363b50` with a `#4a5068` border, radius 12.
- **Font: Manrope only.** It's embedded in the SVG (`scripts/manrope-latin.woff2`, base64), so it shows correctly inside `<img>` on GitHub. It covers Latin only: avoid characters like → and write "to" instead.
- **Colours carry meaning**, with a legend at the bottom:

  | Colour | Hex | Meaning |
  | --- | --- | --- |
  | Cyan | `#6cc4d8` | audio |
  | Orange | `#f08a59` | text and tokens (also the main accent) |
  | Violet | `#b49cf0` | sentences or other chunks |
  | Green | `#7fd39b` | success |
  | Dim | `#8a90a6` | control signals |

- **Cards** have a small line icon on top, then a bold title (14 px), then a muted subtitle (11 px).
- **Connectors** are dashes `7 7`, flowing at 28 px/s from source to target, in the colour of the data they carry. Control lines are thinner (`3 6`) and slower.
- **Packets** are glowing dots, or short pills of 1 to 4 characters (`text`, `S1`). A pill must fit in the gap between cards.
- **The timeline:**
  - The loop is 8 to 12 s.
  - 0 to 2 s: build-up (cards slide in about 0.22 s apart, then the connectors fade in).
  - Middle: the live phase (packets travel, the active card glows).
  - Last 0.4 s: fade out, then the loop restarts.
- **Captions:** one per step, cross-fading, numbered "1 ·", "2 ·" and so on. The key insight goes last, in orange.
- **Size:** 1200 × 600 viewBox, title at the top left, legend at the bottom left.

## How it works

Everything runs on **one looping clock**. Each animation is a SMIL `<animate>`/`<animateMotion>` with `dur` = the loop length and `repeatCount="indefinite"`, and its `keyTimes` place the event inside the loop. The whole diagram therefore loops seamlessly, with no JavaScript, and plays inside `<img>`.

`scripts/livekit.py` provides:

| Helper | Does |
| --- | --- |
| `Timeline(T)` | The loop clock. `fade`, `slide`, `motion`, `blink` and `anim` build the timed animations. |
| `flow(id, d, color, t_in, tl)` | A connector: an invisible path with that `id` (for packets to follow) plus flowing dashes that fade in at `t_in` |
| `packet(id, t0, d, color, tl, label=None)` | A dot or pill travelling along path `id` from `t0` for `d` seconds, with easing |
| `card(x, y, w, h, icon, title, sub, accent, tl, t_in, glows)` | A card that slides in at `t_in` and glows during each `(start, end)` window |
| `captions([(t0, t1, text, color)], x, y, tl)` | Captions that cross-fade |
| `document(W, H, body, tl, title)` | Wraps everything with the embedded font, the background and the loop fade |
| `ic_person`, `ic_ear`, `ic_wave_text`, `ic_chip`, `ic_list`, `ic_speaker`, `ic_gear` | Simple line icons, about 28 px |

## Steps

1. **Plan the story:** 3 to 6 cards, which data moves where, and the 3 to 5 caption steps with their times. Draw in order: connectors first, then cards, then packets, then captions.
2. **Write a script** next to the example (copy `examples/pipeline_example.py`) and run it:
   `python3 my_diagram.py ../../../shared_Images/<name>-live.svg`
3. **Check the layout** at a few moments (this saves `preview_<t>.png` files):
   `uv run --no-project --with playwright==1.56.0 --with imageio-ffmpeg python scripts/render_gif.py in.svg /tmp/x.gif 10 1.5 5 8`
   Look at the previews. Check that pills fit between cards, nothing overlaps, and captions don't clip.
4. **Check it animates as an image:**
   `uv run --no-project --with playwright==1.56.0 --with pillow python scripts/check_live.py in.svg`
   It should say `animating as <img>: True`.
5. **Embed** with a standard Markdown link, so it shows in Obsidian and on GitHub:
   `![Streaming pipeline (animated)](../../../shared_Images/<name>-live.svg)`
6. **Only if needed,** make a GIF fallback at 25 to 50 fps (`render_gif.py`). It's about 1 to 2 MB, so don't make GIFs by default.

## Tools (no sudo needed)

- Playwright with its bundled Chromium, via `uv run --with playwright==1.56.0`.
- `ffmpeg` from the `imageio-ffmpeg` pip package. The pip package called `ffmpeg` has no binary.

## Common mistakes

- **Separate animations with their own `begin` times:** they drift and don't loop. Put everything on the one `Timeline` clock.
- **Loading the font from Google Fonts:** that doesn't load inside `<img>`. Keep the embedded base64 font.
- **Pills wider than the gap:** they overlap the cards. Use 1 to 4 characters.
- **Too much at once:** keep one story per diagram and at most 6 cards. Motion should guide the eye, not decorate.
- **Characters outside the font** (→, emoji) fall back to another font. Use words instead.
- **Committing a GIF for every diagram:** the SVG is smaller and smoother. GIFs are only a fallback.
