---
tags:
  - ai-agents
  - ai-agents/voice
type: concept
---

# Cascaded Voice Pipeline

[[0_Voice to Voice Agents - Index|← Index]]

How a **cascaded** voice agent works: speech goes through STT, then an LLM, then TTS. For other designs, see [[1_Types of Speech-to-Speech Agents|Types of Speech-to-Speech Agents]].

## The five parts

| Part | Job | Example |
| --- | --- | --- |
| **Transport** | Carries audio between the caller and your server | WebSocket, WebRTC (browser apps), SIP or Twilio (phone calls) |
| **STT** (speech-to-text) | Turns speech into text while the person talks | Deepgram Nova-3, AssemblyAI Universal-Streaming |
| **LLM** | Understands the request, calls tools, writes the reply | Qwen2.5-7B on vLLM, GPT-4.1-mini |
| **TTS** (text-to-speech) | Speaks the reply | ElevenLabs, AssemblyAI TTS |
| **Orchestration** | Runs the loop: whose turn it is, interruptions, history | Pipecat, LiveKit, or your own code |

```
Mic ─► Transport ─► STT ─► LLM (+ tools) ─► Sentence buffer ─► TTS ─► Transport ─► Speaker
                     ▲                                                        │
                     └──────────── Orchestration (turns, barge-in) ───────────┘
```

---

## 1. Streaming is what makes it real-time

**Streaming** means each stage sends out small pieces as soon as it has them, instead of waiting for the whole result. The next stage starts work immediately, so the stages **overlap**.

**Example** (the paper's own round numbers, for illustration):

```
Turn-based (each stage waits for the previous one to finish):
  STT 400 ms + LLM full reply 800 ms + TTS full audio 400 ms = 1600 ms of silence

Streaming (each stage starts on the first piece it gets):
  STT 400 ms + LLM first sentence 300 ms + TTS first audio 200 ms = 900 ms of silence
```

The caller hears the first sentence while the LLM is still writing the second.

---

## 2. Audio input: small chunks

The browser or phone sends raw audio in tiny pieces.

- **PCM** is raw, uncompressed audio: a list of numbers, one per sample.
- A common format is **16 kHz, 16-bit, mono**: 16,000 samples a second, 2 bytes each.

**Example:** how many bytes is one 20 ms chunk?

```
16,000 samples/s × 0.020 s = 320 samples
320 samples × 2 bytes      = 640 bytes per chunk
```

The Salesforce pipeline sends exactly that: 20 ms chunks of 640 bytes. AssemblyAI's sample sends 50 ms chunks (1,600 bytes).

---

## 3. STT: partial and final transcripts

Streaming STT sends two kinds of results:

- **Partial:** a guess while the person is still talking. It can change.
- **Final:** the settled text for that stretch of speech.

**Example output** while a caller says "book me for Friday":

```
partial: "book"
partial: "book me for"
partial: "book me for fri"
final:   "Book me for Friday."   ← send this to the LLM
```

Only send **final** text to the LLM. Partials are for showing live captions.

---

## 4. VAD and turn-taking: when has the caller finished?

- **VAD** (voice activity detection) is a small model that says "someone is speaking" or "silence". The paper uses **Silero VAD**, a 2 MB model that runs on a CPU.
- **Endpointing** (turn detection) decides the caller has *finished their turn*. The simplest rule is "700 ms of silence means done".

**Why silence alone is not enough:**

```
Caller: "My number is 98450... uh... 12345"
                              ↑ a 900 ms pause here
A pure silence rule ends the turn early, and the agent replies to "My number is 98450".
```

Newer STT models (for example AssemblyAI's) decide the end of a turn from the words *and* the audio, so they wait while someone reads out digits or an email.

### The turn state machine

The agent is always in one of these states:

```
IDLE ──speech──► LISTENING ──700 ms silence──► PROCESSING ──► SPEAKING ──done──► IDLE
                     ▲                                            │
                     └──────────── INTERRUPTED ◄──caller talks────┘
```

**Barge-in** is when the caller talks over the agent. The agent must stop its audio immediately (`SPEAKING → INTERRUPTED`) and go back to listening.

**Example trace:**

```
IDLE        → caller starts talking
LISTENING   → "Is Dr. Rao free on Friday?" ... 700 ms silence
PROCESSING  → LLM calls check_availability(doctor="Rao", day="Friday")
SPEAKING    → "Dr. Rao is free at 4.30. Shall I—"
INTERRUPTED → caller: "Yes, book it"
LISTENING   → ...
```

---

## 5. LLM: the tool loop

The LLM may need to call **tools** (functions your code runs, like `schedule_appointment`) before it can answer. The loop:

1. Send the conversation to the LLM.
2. If it asks for a tool, run the tool and add the result to the conversation.
3. Repeat until the LLM replies with text.

```python
while True:
    reply = llm.chat(messages, tools=TOOLS)
    if not reply.tool_calls:
        break                                   # plain text: speak it
    for call in reply.tool_calls:
        result = run_tool(call.name, call.args)
        messages.append({"role": "tool", "content": result})
```

**Example run:**

```
LLM → tool: check_availability(doctor="Rao", day="Friday")
tool → {"slots": ["16:30"]}
LLM → text: "Dr. Rao is free Friday at 4.30. Shall I book it?"
```

Voice adds one rule: **keep replies short**. People can't skim audio.

---

## 6. The sentence buffer: the key piece

TTS sounds unnatural when you send it half-words. So a **sentence buffer** collects the LLM's tokens until a sentence is complete, then sends that sentence to TTS while the LLM keeps writing.

**Rules (from the paper):**

1. A sentence ends at `.` `!` or `?` followed by a space.
2. Ignore abbreviations like `Dr.` and decimals like `4.30`.
3. Don't send anything shorter than 10 characters.
4. When the LLM finishes, flush whatever is left.

```python
import re

ABBREVIATIONS = {"dr.", "mr.", "mrs.", "ms."}
MIN_LENGTH = 10


def sentence_buffer(tokens):
    """Collect LLM tokens and yield one full sentence at a time."""
    buffer = ""
    for token in tokens:
        buffer += token
        # A sentence ends at . ! or ? followed by a space
        for match in re.finditer(r"[.!?](?=\s)", buffer):
            end = match.end()
            candidate = buffer[:end].strip()
            last_word = candidate.split()[-1].lower()
            if last_word in ABBREVIATIONS:        # "Dr." is not an ending
                continue
            if re.search(r"\d\.$", candidate) and re.match(r"\s*\d", buffer[end:]):
                continue                          # "4.5" is a decimal, not an ending
            if len(candidate) < MIN_LENGTH:       # too short to send alone
                continue
            yield candidate
            buffer = buffer[end:]
            break
    if buffer.strip():                            # LLM finished: flush the rest
        yield buffer.strip()


# Tokens arrive a few characters at a time, like a streaming LLM
tokens = ["Sure! ", "Dr. ", "Rao is ", "free at ", "4.30 ", "today. ", "Shall I ", "book it? ", "The fee ", "is $4.50"]
for sentence in sentence_buffer(tokens):
    print("TO TTS ->", sentence)
```

**Output:**

```
TO TTS -> Sure! Dr. Rao is free at 4.30 today.
TO TTS -> Shall I book it?
TO TTS -> The fee is $4.50
```

Notice that `Sure!` was too short, so it waited and joined the next sentence. `Dr.` and `4.30` did not split it, and the last part was flushed at the end.

---

## 7. TTS and audio output

- TTS **streams** audio back: it starts sending sound before the whole sentence is synthesized.
- Output is often **24 kHz PCM**. Phone lines use **8 kHz μ-law** (a compressed phone format).
- In the browser, an **AudioWorklet** (a small audio script that runs on its own thread) plays the chunks without stutter.
- On barge-in, **cancel** the audio that is still queued.

---

## Common mistakes

- **Waiting for the full LLM reply before calling TTS.** That throws away the whole streaming advantage.
- **Sending partial transcripts to the LLM.** They change; you answer the wrong question.
- **Ending turns on silence alone.** It cuts people off mid-number. Tune turn detection on real calls.
- **Not stopping audio on barge-in.** The agent keeps talking over the caller.
- **Long, list-style replies.** They are fine in chat, but tiring to listen to.
- **Not warming up the LLM.** The first request after a vLLM cold start took about 4.3 s in the paper. Send a dummy request at startup.

## Quick recap

- Five parts: transport, STT, LLM, TTS, orchestration.
- Real-time comes from **streaming + overlap**, not from one fast model.
- STT sends partials (changing) and finals (settled). Only finals go to the LLM.
- VAD detects speech. Endpointing decides the turn is over.
- States: IDLE → LISTENING → PROCESSING → SPEAKING, with barge-in back to LISTENING.
- The **sentence buffer** feeds TTS one complete sentence at a time.
- Keep voice replies short, and cancel audio when interrupted.
