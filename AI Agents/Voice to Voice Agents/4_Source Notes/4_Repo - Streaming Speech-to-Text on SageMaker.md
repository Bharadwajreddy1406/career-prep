---
tags:
  - ai-agents
  - ai-agents/voice
type: note
---

# Repo - Streaming Speech-to-Text on SageMaker

[[0_Voice to Voice Agents - Index|← Index]]

**Source:** a sample from AssemblyAI's SageMaker samples repo (link in [[1_Voice Agents - Sources|Sources]]).

## What it shows

How to run a speech-to-text model **inside your own AWS account** and stream live audio to it. You get the transcript back as the person speaks.

**Important:** this is **only the STT stage**. There is no LLM and no TTS. It's the first box of a [[2_Cascaded Voice Pipeline|Cascaded Voice Pipeline]]. "Agent" in its name means the model is tuned for voice agents, mainly for good end-of-turn detection.

---

## Key terms

| Term | Meaning |
| --- | --- |
| **SageMaker endpoint** | A model running on an AWS GPU machine that your code calls over the network |
| **AWS Marketplace model** | A ready-made model you subscribe to, then deploy into your own account |
| **Bidirectional stream** | One open connection where you send audio and receive text at the same time |
| **Turn** | One stretch of the caller speaking, from start to finish |
| **Endpointing** | Deciding that a turn has ended |

---

## How the data flows

```
Microphone (16 kHz, mono, 16-bit)
   │  tiny chunks, ~50 ms each
   ▼
STT model on your SageMaker endpoint
   │  small JSON messages
   ▼
Your code: shows partial text live, keeps the final text of each turn
```

The messages say things like "session started", "speech started", "here is a partial turn", "here is the final turn" and "session ended".

---

## Example: handling partial and final turns

My own small demo of the idea (not the repo's code). The messages are simulated, so it runs without AWS:

```python
import json

# Pretend these JSON messages arrived from a streaming STT service, one by one
incoming = [
    '{"type": "Begin"}',
    '{"type": "Turn", "transcript": "what time", "end_of_turn": false}',
    '{"type": "Turn", "transcript": "what time is my", "end_of_turn": false}',
    '{"type": "Turn", "transcript": "What time is my appointment?", "end_of_turn": true}',
    '{"type": "Termination"}',
]

for raw in incoming:
    msg = json.loads(raw)
    if msg["type"] != "Turn":
        print(f"[{msg['type']}]")
    elif msg["end_of_turn"]:
        print("FINAL   ->", msg["transcript"], " (send this to the LLM)")
    else:
        print("partial ->", msg["transcript"])
```

**Output:**

```
[Begin]
partial -> what time
partial -> what time is my
FINAL   -> What time is my appointment?  (send this to the LLM)
[Termination]
```

Partials keep changing; only the final one goes to the LLM.

---

## Things worth knowing

- **Audio chunk size:** 50 ms is typical. At 16 kHz with 2 bytes per sample, that's 16,000 × 0.05 × 2 = **1,600 bytes** per chunk.
- **Turn modes:** you can tune the model for lower latency, for higher accuracy, or a balance of the two (the default). A manual mode lets *your* code decide when a turn ends.
- **Force a turn to end:** the client can send a "force endpoint" message, for example when your own VAD is sure the caller stopped. Final text then arrives about 150 to 250 ms after speech ends.
- **Capacity:** one GPU handles tens of streams at once, depending on the GPU.
- **Privacy:** the model runs in your account with no internet access, so audio never leaves your AWS account.

---

## Common mistakes

- **Expecting a full voice agent.** It only transcribes. You add the LLM and TTS.
- **Sending partials to an LLM.** Wait for the final turn.
- **Wrong audio format.** It expects 16 kHz mono 16-bit PCM by default. A 44.1 kHz stereo file gives bad results.

## Quick recap

- Self-hosted streaming STT on SageMaker: the first stage of a voice agent.
- Small audio chunks in; partial and final turns out.
- You can tune turn detection, or end a turn yourself.
- Self-hosting means the audio stays in your own account.
