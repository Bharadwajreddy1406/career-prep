---
tags:
  - ai-agents
  - ai-agents/voice
type: note
---

# Paper - Building Realtime Voice Agents from Scratch

[[0_Voice to Voice Agents - Index|← Index]]

**Paper:** *Building Enterprise Realtime Voice Agents from Scratch: A Technical Tutorial*, Salesforce AI Research, arXiv 2603.05413 (v2, March 2026).

## The paper in 4 lines

- **Question:** how do you build a voice agent that answers in real time, can call tools, and can be self-hosted?
- **Tested:** speech-to-speech models (mainly Qwen3-Omni) against a cascaded pipeline (STT → LLM → TTS).
- **Answer:** S2S models are close, but can't yet be fully self-hosted at real-time speed. The cascaded pipeline is the practical choice today.
- **Result:** their pipeline reaches about **755 ms** to first audio, with tool calling.

Background: [[1_Types of Speech-to-Speech Agents|Types of Speech-to-Speech Agents]], [[2_Cascaded Voice Pipeline|Cascaded Voice Pipeline]], [[1_Voice Agent Latency Metrics|Voice Agent Latency Metrics]].

---

## Big ideas

1. **Voice agent = LLM agent + voice I/O.** The hard part is the agent (reasoning, tools, guardrails), not the voice layer.
2. **Real-time comes from streaming and overlap**, not from one fast model.
3. **The sentence buffer is the key piece.** It sends each finished sentence to TTS while the LLM keeps writing.

---

## Why the S2S options fell short

| Setup | Time to first audio | Problem |
| --- | --- | --- |
| Qwen2.5-Omni | about 13 s | Audio is made at about half real-time speed (RTF 1.93x). No tool calling. |
| Qwen3-Omni on Hugging Face Transformers | about 146 s | 4.6 tokens/s, RTF 2.91x. The software is slow, not the model. |
| Qwen3-Omni on vLLM | 516 ms (text only) | Only the Thinker runs. No self-hosted Talker, so no audio out. |
| Qwen3-Omni on DashScope (Alibaba cloud) | about 702 ms | Fastest result, but cloud only, and tool calling is partial. |

**Takeaway:** S2S models are not slow by nature. What is missing is a fast Talker you can host yourself.

---

## The pipeline they built

| Stage | Choice | Numbers |
| --- | --- | --- |
| STT | Deepgram Nova-3 over WebSocket, 20 ms chunks | median 337 to 509 ms |
| LLM | Qwen2.5-7B-Instruct on vLLM 0.8.5, one H200 GPU, OpenAI-style API with streaming and tools | TTFT median about 337 ms |
| TTS | ElevenLabs `eleven_turbo_v2_5`, streaming | TTFB about 220 ms, RTF 0.05 to 0.10 |
| VAD | Silero VAD, end of turn after 700 ms of silence | |
| Turns | IDLE → LISTENING → PROCESSING → SPEAKING, plus INTERRUPTED for barge-in | |
| Transport | WebSocket with raw PCM; browser plays audio with an AudioWorklet | in: 16 kHz, out: 24 kHz |

**Demo agent:** a hospital receptionist with 5 tools: check availability, schedule, cancel, patient info, doctor info.

---

## Numbers to remember

| What | Value |
| --- | --- |
| Measured TTFA | **755 ms** (best 729 ms) = LLM TTFT 296 + sentence detection 143 + TTS synthesis 316 |
| Sequential estimate, self-hosted LLM | about 947 ms |
| Sequential estimate, cloud GPT-4.1-mini | about 958 ms |
| vLLM vs Transformers (Qwen3-Omni) | 168 vs 4.6 tokens/s, about **36×** |
| vLLM cold start | first request about 4.3 s, so warm up the model |
| Most steady part | ElevenLabs TTS |
| Most variable part | LLM TTFT |

**TTFA comparison:**

```
Qwen3-Omni, DashScope cloud        ~702 ms
Qwen3-Omni vLLM Thinker + TTS      ~736 ms   (estimate: 516 + 220)
Cascaded pipeline (theirs)         ~755 ms
Qwen2.5-Omni                       ~13 s
Qwen3-Omni, Transformers           ~146 s
```

---

## What to watch out for in this paper

- **"Self-hosted" is a stretch.** Only the LLM runs on their GPU. Deepgram and ElevenLabs are cloud APIs. Self-hostable STT and TTS models (Whisper, Orpheus, CosyVoice, Kokoro) are mentioned but not tested.
- **The top three results are within about 50 ms** (702, 736, 755). The case for cascaded rests on control, tools and self-hosting, not on speed.
- **736 ms is an estimate** (516 + 220), not a measurement. It also skips the STT stage entirely.
- **Some sums don't add up.** 947 ms is listed as STT + TTFT + TTFB, but 337 + 337 + 219 = 893. The 958 ms cloud figure doesn't match its parts either (402 + 457 + 221 = 1080).
- **Throughput numbers disagree.** 34 ms between tokens means about 29 tokens/s, yet the paper reports 17.5 tokens/s for the same setup.
- **TTFT figures measure different things.** 337 ms is text-in to first token; 516 ms includes processing the audio input.
- **RTF in Table 2 covers all inference**, text generation included, so it is not purely the Talker's speed.
- **Narrow test:** one scenario (hospital), one GPU type, small-scale benchmarks.

## Quick recap

- Voice agent = LLM agent + streaming voice I/O. The agent is the hard part.
- Real-time = streaming + overlap, with a **sentence buffer** feeding TTS.
- S2S is close but not self-hostable yet: there's no fast Talker.
- Their stack: Deepgram → Qwen2.5-7B on vLLM → ElevenLabs, **about 755 ms** with tools.
- Caveat: only the LLM is truly self-hosted.
