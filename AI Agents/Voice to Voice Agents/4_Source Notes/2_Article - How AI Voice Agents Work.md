---
tags:
  - ai-agents
  - ai-agents/voice
type: note
---

# Article - How AI Voice Agents Work

[[0_Voice to Voice Agents - Index|← Index]]

**Source:** AssemblyAI blog, *AI voice agents: how they work and how to build one* (2026). Link in [[1_Voice Agents - Sources|Sources]].

Written by an STT vendor, so its benchmarks are its own. The advice holds regardless of which vendor you use.

## The main idea

The wiring is no longer the hard part. The hard part is **behaviour**: the prompt, the tools, recovering from mistakes, and handing over to a human. And everything depends on the STT hearing the details right.

---

## How one turn works

1. **Transport** brings the caller's audio in (WebRTC for apps, SIP or Twilio for phones).
2. **STT** turns speech into text and decides when the caller has finished.
3. **LLM** reads the text, calls tools (calendar, CRM, order lookup) and writes a reply.
4. **TTS** speaks the reply *while* the LLM is still writing.
5. **Orchestration** handles turn-taking, barge-in and history, usually with a framework such as LiveKit or Pipecat.

If the caller talks over the agent (**barge-in**), playback stops and the loop starts again from step 2.

More detail: [[2_Cascaded Voice Pipeline|Cascaded Voice Pipeline]].

---

## Accuracy: the details matter most

An **entity** is a detail that breaks the task when one character is wrong: a phone number, email, name, date or amount.

**Example:** the caller says card ending "4152", STT hears "4155", and the payment fails. The overall word accuracy still looks fine.

**AssemblyAI's own benchmark** (12,460 phone calls, 26 streaming models):

| Model | Word error rate | Entity error rate |
| --- | --- | --- |
| AssemblyAI STT-3.7 Realtime Agent | 4.53% | 13.2% |
| Soniox Realtime v6 | 6.02% | 15.2% |
| ElevenLabs Scribe v3 Live | 7.38% | 16.9% |
| Deepgram Nova-3 | 8.64% | 25.1% |

Dates and times were the hardest class for every model (17.7% to 43.9% errors).

---

## Three ways to build

| Path | What you do | Time | Best for |
| --- | --- | --- | --- |
| 1. Framework | LiveKit or Pipecat on top of speech APIs | an afternoon | most teams' first production agent |
| 2. Your own loop | Call the STT, LLM and TTS APIs yourself | a day or two | custom transport, no framework |
| 3. Fully custom | Self-host models, for example an open LLM through Ollama | days to weeks | on-premises, data residency, strict latency |

**Rule:** pick the simplest path that meets your needs. Every layer of control is a layer you maintain.

**What you usually tune in a framework** (Path 1):

| Knob | What it does |
| --- | --- |
| VAD threshold | How sure the VAD must be that someone is speaking before it reacts |
| Who decides the end of a turn | The VAD (silence) or the STT model (meaning + silence) |
| Extra wait after end of turn | Adds delay before replying. Keep it near zero if the STT is good |

---

## Architectures (the article's view)

- **Cascaded** (STT → LLM → TTS): easiest to debug, because you can read the text at every step. You can swap any model.
- **Speech-to-speech** (one model): you lose the text needed for logs, tool calls and compliance, and one vendor decides your accuracy.
- **Hybrid:** cascaded, but overlapped. For example, start the LLM on a stable partial transcript.

---

## Use cases

| Use case | What it must hear exactly |
| --- | --- |
| Customer service | order and account numbers, emails |
| Receptionist and scheduling | names, dates and times, phone numbers |
| Orders and payments | amounts, card digits, addresses |
| Lead qualification | short yes/no answers, company names |
| Healthcare intake | names, dates of birth, medicine names |

---

## Going to production: 6 steps

1. Pick **one narrow, high-volume task** and define success (for example, completion rate) before you code.
2. Map the happy path, the edge cases, and the **hand-off to a human**.
3. Start with the **default turn detection**. Tune it only after listening to real calls where the agent cut someone off.
4. Test with **real audio**: accents, background noise, speakerphones, 8 kHz phone lines.
5. Roll out in stages: internal users, then a small slice of customers, then everyone.
6. Track completion rate, escalation rate, handling time and misheard turns.

## Legal

- **US:** since a 2024 FCC ruling, AI voices count as "artificial" under the TCPA, so marketing calls need prior consent.
- **Healthcare:** you need a HIPAA BAA (an agreement that the vendor will protect patient data) with each vendor.
- **Redact PII** (personal data such as account numbers) from stored transcripts.

---

## Common mistakes

- **Building a "do anything" assistant.** Narrow agents ship; broad ones stall.
- **Ending turns on silence alone.** It cuts people off mid-number.
- **Testing with studio audio.** Real calls are noisy, and phone lines use 8 kHz.
- **Looking only at average accuracy.** Check entity errors.
- **Choosing speech-to-speech when you need logs.** You lose the transcript.

## Quick recap

- One turn: transport → STT → LLM → TTS, run by orchestration.
- Entities (numbers, names, dates) are where agents fail. Measure entity errors.
- Three build paths: framework → own loop → fully custom. Pick the simplest that works.
- Production: one narrow task, real audio, staged rollout, track completion.
