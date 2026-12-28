---
tags:
  - ai-agents
  - ai-agents/voice
type: concept
---

# Types of Speech-to-Speech Agents

[[0_Voice to Voice Agents - Index|← Index]]

**S2S** means **speech-to-speech**: audio goes in, audio comes out. There are three ways to build that. The difference is *where the thinking happens*: in speech, or in text.

## Level 1: Truly native speech

The model listens and speaks in **speech tokens** (small chunks of audio turned into numbers). There is no text step at all.

- **Example:** Moshi. It answers in about 200 ms and is **full duplex**: it can listen and talk at the same time, like a phone call.
- **Good:** fastest and most natural.
- **Bad:** weak reasoning, and **no function calling**, so it cannot use tools like "check the calendar".

## Level 2: Text LLM with speech in and out

Speech comes in and goes out, but inside, the model thinks in **text**. These models have two parts:

| Part | Job |
| --- | --- |
| **Thinker** | Takes audio in and produces text (the reasoning) |
| **Talker** | Turns that text into speech |

- **Examples:** Qwen3-Omni, Qwen2.5-Omni, GLM-4-Voice, Kimi-Audio.
- Only **Qwen3-Omni** supports function calling.
- **Catch:** at the time of the paper you could not self-host a fast Talker. Qwen3-Omni's realtime voice was only fast on Alibaba's cloud API (DashScope).

## Level 3: Cascaded pipeline

Three separate models, chained one after another:

![Cascaded voice pipeline](../../../shared_Images/voice-cascaded-pipeline.png)

- **STT** (speech-to-text, also called ASR): turns the caller's voice into text.
- **LLM** (large language model): reads the text, calls tools and writes the reply.
- **TTS** (text-to-speech): reads the reply out loud.

- **Examples:** almost every production voice product: Vapi, Retell, and agents built with Pipecat or LiveKit.
- **Good:** you can read the text at every step (easy to debug and log), swap any one model, and use any LLM with tools.
- **Bad:** three hops add latency, unless every stage **streams** (see [[2_Cascaded Voice Pipeline|Cascaded Voice Pipeline]]).

## A middle option: hybrid

Still cascaded, but the stages overlap to save time. For example, the LLM starts working on a stable partial transcript before the caller has quite finished.

## Side-by-side

| | Level 1: Native | Level 2: Speech LLM | Level 3: Cascaded |
| --- | --- | --- | --- |
| Thinks in | speech | text | text |
| Tool calling | no | Qwen3-Omni only | yes, any LLM |
| Self-hostable | yes | only the Thinker | yes (each part) |
| Can you read a transcript? | no | partly | yes, at every step |
| Example | Moshi | Qwen3-Omni | Deepgram → Qwen → ElevenLabs |

## Which should you pick?

**Today, pick the cascaded pipeline.** It is the only option that gives you tools, logs and self-hosting together. Look at Level 2 again once a fast, self-hostable Talker exists. The paper names vLLM-Omni adding Talker support as the thing to watch.

## Common mistakes

- **Thinking S2S models are slow by nature.** They are not. What is missing is optimized, self-hostable software to run the Talker.
- **Picking S2S for a regulated business.** Without a text transcript you lose logs, compliance review and an easy way to debug tool calls.
- **Assuming cascaded means slow.** With streaming, a cascaded pipeline reaches about 755 ms, within about 50 ms of the best cloud S2S result (702 ms).

## Quick recap

- S2S = speech in, speech out.
- Level 1 thinks in speech (Moshi): fast, no tools.
- Level 2 thinks in text inside one model (Qwen3-Omni): Thinker + Talker. The Talker can't be self-hosted at speed yet.
- Level 3 chains STT → LLM → TTS: what production uses.
- Pick cascaded today. Watch for a self-hostable Talker.


https://arxiv.org/pdf/2603.05413  Salesforce Paper