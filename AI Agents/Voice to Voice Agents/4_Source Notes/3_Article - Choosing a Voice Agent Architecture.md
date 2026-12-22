---
tags:
  - ai-agents
  - ai-agents/voice
type: note
---

# Article - Choosing a Voice Agent Architecture

[[0_Voice to Voice Agents - Index|← Index]]

**Source:** AssemblyAI blog, "voice agent architecture" (November 2026). It's a vendor article, so its benchmarks are its own. Link in [[1_Voice Agents - Sources|Sources]].

## What it's about

How to connect STT, LLM and TTS into a voice agent, which pattern to pick, and how much time each stage may take.

## Main takeaways

1. **Four patterns:** a wait-for-each chain, a streaming chain, one speech-to-speech model, and an orchestrated chain from one provider. Full comparison in [[3_Voice Agent Architecture Patterns|Voice Agent Architecture Patterns]].
2. **The streaming chain is the one to aim for.** It keeps the transcript and still answers in under a second.
3. **The orchestrator is the hard part:** turn detection, barge-in, error recovery, context and audio routing.
4. **Listening sets the ceiling.** If the STT mishears a name or number, nothing later can fix it.
5. **Make the LLM voice-friendly:** a fast model, 1 to 3 short sentences, no markdown, streamed output.
6. **Latency budget:** each stage gets a share of roughly 0.6 to 0.9 s. Worked out in [[1_Voice Agent Latency Metrics|Voice Agent Latency Metrics]].

## Numbers worth remembering

| What | Value |
| --- | --- |
| Delay that starts to feel unnatural | over about 500 to 700 ms |
| STT final transcript | 200 to 500 ms |
| LLM first token | 150 to 400 ms |
| TTS first audio | 200 to 400 ms |
| Network | 50 to 150 ms |
| Well-tuned streaming total | about 600 to 900 ms |
| Wait-for-each example | 500 + 1,000 + 400 = 1.9 s |

## How it compares with the paper

- **Agrees:** stream every stage, and send sentence-sized chunks to TTS.
- **Differs on turn-taking:** the paper ends a turn after 700 ms of silence (Silero VAD). The article says a good STT should decide the end of a turn from the meaning too, not silence alone, so it waits while someone reads out a phone number.
- **Adds:** cancel TTS on barge-in, pre-warm connections, keep idle TTS sessions alive with a ping.
- **Not covered:** a turn state machine, human hand-off, scaling.

## Quick recap

- Aim for the streaming chain. Use a framework if you want to ship fast.
- The orchestrator and the STT accuracy decide quality.
- Keep the total under about 0.9 s, and keep replies short and plain.
