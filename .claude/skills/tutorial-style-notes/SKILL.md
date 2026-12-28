---
name: tutorial-style-notes
description: Write or rewrite notes as beginner-friendly tutorials, like W3Schools or GeeksforGeeks, on any topic (AI, LLMs, languages, DevOps, system design, DSA, and so on). Use when the user asks for "tutorial style", "beginner friendly", "like W3Schools/GfG", "write it this way", "so anyone can read it", or asks to write up articles, papers, repos or learnings into the vault, or to restructure a topic folder with an index.
---

# Tutorial-Style Notes

Notes are for revising at any point in a career, and for a newcomer to understand on a first read. Write like a good W3Schools or GeeksforGeeks page, not a textbook. This works for any subject.

## 1. Writing rules

1. **Plain language, short sentences.** One idea per sentence. No buzzwords.
2. **Explain every technical term the first time it appears**, in a few words or a small table. Example: "A **cache** is a small, fast store that keeps recent results so you don't compute them again."
3. **Clear headings, short sections.** A reader should find any idea by scanning the headings.
4. **One small, practical example per concept, with its output.**
   - Run every code example and paste the real output. Never invent output.
   - When code can't be run (it installs something, needs network or cloud access, or changes the system), show a realistic output and label it as an example.
   - Work numbers through in examples: show the formula, the values, then the result.
5. **No long introductions, theory or filler.** Start with what the thing is and why it matters, in one or two lines.
6. **Prefer a table or a short example to a paragraph.** Use ASCII flows (`A ──► B ──► C`) for pipelines and processes.
7. **End every concept note with two sections:**
   - `## Common mistakes`: real pitfalls, each one line with a bold lead-in.
   - `## Quick recap`: 4 to 7 bullets for revision.
8. **Not verbose.** If a section doesn't help someone understand or revise, cut it.

## 2. Teach the layer that doesn't change

Tools, providers and APIs change. Ideas last. Write about the **concepts underneath**: what each part does, why it exists, how the parts fit together, the trade-offs, and the math or numbers that explain the behaviour.

**Fine to write:**
- Variable, field, function and message names when they make an example clear (`end_of_turn`, `max_tokens`, `proxy_pass`).
- How a specific tool or provider does something, used to illustrate a concept. For example: "OpenAI streams tokens as server-sent events; Anthropic sends typed events such as `content_block_delta`." Comparing providers this way is useful.
- Real numbers that teach something: latencies, ratios, limits, complexity, formulas.

**Avoid:** integration how-to, meaning sentences and sections like:
- "To connect to the API, install the SDK, set your key, and call `client.create(...)`."
- "Step 1: sign up. Step 2: create a key. Step 3: deploy the endpoint."
- SDK setup, auth and key handling, deploy or run steps for a vendor product, and price lists or plan limits (they change).

**Rewrite test:** if a sentence only helps someone *call a particular product*, cut it or turn it into the idea behind it.

| Instead of | Write |
| --- | --- |
| "Send a `ForceEndpoint` message to the API to end the turn." | "The client can tell the speech-to-text service to end the turn now. Some services expose this as a message such as `ForceEndpoint`." |
| "Install `openai`, set `OPENAI_API_KEY`, call `chat.completions.create` with `stream=True`." | "Streaming returns the reply in small pieces as it's generated, so you can show or speak the first words early." |

Runbooks for your own setup (for example, an nginx server runbook) are the exception: their whole point is the steps. Still explain why each step exists.

## 3. Write in your own words

- **Don't paste paragraphs or code from articles, papers, docs or repos.** Understand the idea, then explain it your own way.
- Build your own small, self-contained example that shows the same idea: plain code with simulated data, so it runs anywhere.
- Short exact facts are fine: numbers, names, settings. Cite the source in the source note.
- Check claims against the source. When a source's numbers don't add up, say so (in a "What to watch out for" section).

## 4. Folder and file structure

For a topic with several notes:

```
<Topic>/
├── 0_<Topic> - Index.md        ← start page, links every note
├── 1_<Section>/                ← concept notes, read in number order
│   ├── 1_<Concept>.md
│   └── 2_<Concept>.md
├── 2_<Section>/
├── 3_<Planned Section>/        ← can stay empty until notes arrive
├── 4_Source Notes/             ← one short note per paper / article / repo / video
│   ├── 1_Paper - <Title>.md
│   ├── 2_Article - <Title>.md
│   └── 3_Repo - <What it does>.md
└── 5_Resources/
    └── 1_<Topic> - Sources.md  ← links only
```

- **Number prefixes** (`0_`, `1_`, `2_`) set the reading order of folders and files.
- **No vendor or company names in file or folder names.** Name a file after the idea (`Article - How Caching Works`), not the company. Vendors can be named inside the note.
- **File names must be unique across the whole vault**, because Obsidian links by file name.
- **Concept notes merge ideas from all sources.** Source notes stay short: what it is, main takeaways, key numbers, how it compares with other sources, a quick recap.
- **Small topics** (one or two notes) don't need numbered folders: a hub note plus the notes is enough.

## 5. The index note

- Opens with a 2 to 3 line plain definition of the topic.
- **"Explore by topic"** near the top: one line per question a reader might have, pointing to the note that answers it. Example: "Why is my query slow? → Indexes: what an index is and when the database uses one."
- Then one table per numbered section: `# | Note | What you learn`.
- Lists planned sections and topics that have no notes yet.
- Inside tables, escape the alias pipe: `[[1_Note Name\|Note Name]]`.

## 6. Every note

- Starts with frontmatter: one broad tag, one narrower tag, and a type.

  ```yaml
  ---
  tags:
    - <broad-topic>
    - <broad-topic>/<subtopic>
  type: concept   # hub, concept, note, resource
  ---
  ```

- Has `# Title` (no number prefix). Notes inside an indexed topic put a back-link on the next line: `[[0_<Topic> - Index|← Index]]`.
- Images go in `shared_Images/`. Embed them with a **standard Markdown link and a relative path**, for example `![Turn states](../../../shared_Images/voice-turn-state-machine.gif)`, with spaces written as `%20`. This form shows in Obsidian **and** on GitHub; Obsidian's `![[name.png]]` doesn't render on GitHub.
- **Font: Manrope in every image**, static or animated. No serif, italic or mono fonts in diagrams.
- Replace ASCII flow and state diagrams with images:
  - **Live animated SVGs** (the `live-diagrams` skill) for anything that moves: pipelines, request flows, state walks. They have flowing dashes, travelling packets, cards that build in and captions, they're perfectly smooth, and they play in Obsidian and on GitHub.
  - **Static PNGs** (diagram-design skill, dark skin) for pure structure.
- GIFs are only a fallback where an SVG can't be shown. Render them from the live SVG with `live-diagrams/scripts/render_gif.py`. With no sudo, `ffmpeg` comes from the `imageio-ffmpeg` pip package; the pip package called `ffmpeg` has no binary.
- No video files (`.mp4`): they don't play inline on GitHub and make the repo heavy.
- No secrets, real customer domains, IPs, emails or internal hostnames. Use example values (`example.com`, `you@example.com`, `<your server IP>`).

## 7. Before you finish

- [ ] Every code example was run, and the output is real (or labelled as an example).
- [ ] No integration how-to: no "to connect to X, do Y" sentences.
- [ ] Nothing pasted from a source except short facts.
- [ ] Each concept note ends with Common mistakes and Quick recap.
- [ ] Every `[[link]]` resolves, and no file name is duplicated in the vault.
- [ ] In an indexed topic, every note links back to the index, and the index links every note.
- [ ] If you moved or renamed files from a terminal, you updated every `[[link]]` to them.
- [ ] Don't commit or push unless the user asks. When they do, push from the vault's own terminal.
