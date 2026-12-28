---
tags:
  - ai-agents
  - ai-agents/voice
type: concept
---

# Voice Agent Observability

[[0_Voice to Voice Agents - Index|← Index]]

**Observability** means recording enough about each call that you can later answer "what happened, and why?" without having been on the call. A voice agent is several models running in real time, so one bad moment could come from the listening, the thinking, a tool, or the speaking. You can only tell which if every part leaves a trail.

---

## Terms

| Term | Meaning |
| --- | --- |
| **Session** | One whole call, from connect to hang-up. |
| **Turn** | One exchange: the caller speaks, the agent answers. |
| **Trace** | The full record of one turn (or session), made of timed steps. |
| **Span** | One timed step inside a trace, such as "STT", "LLM" or "tool call", with a start and end time. |
| **Event** | A single moment worth recording, like "turn ended", "first audio" or "error". |
| **Session ID / turn ID** | The keys that tie every recording, transcript line, span and error back to the same call and turn. |

---

## The five things to capture

| # | Capture | Why you need it | Watch out for |
| --- | --- | --- | --- |
| 1 | **Session audio recording** | The only ground truth: you can *hear* the cut-off, the noise, or the mispronounced name | Needs the caller's **consent**, plus retention and deletion rules. Audio is personal data. |
| 2 | **Turn-by-turn transcript with timestamps** | Shows what the agent *thought* was said, and when, so you can line it up with the audio | Store both the partial and the final text, plus when each turn started and ended |
| 3 | **LLM inputs and outputs, with latency per stage** | Shows *why* it answered that way (the exact prompt and context) and *where the time went* | Prompts can contain personal data, so mask it before storing |
| 4 | **Tool calls with arguments and results** | Most wrong answers are a wrong tool, wrong arguments or a bad result, not a bad sentence | Record failures and timeouts too, not just successes |
| 5 | **Errors pinned to a moment in the session** | "TTS failed" is useless; "TTS failed 2.1 s into turn 3" lets you jump straight to it in the audio | Every error needs a session ID, turn ID and timestamp |

**The key idea is linking.** All five share the **same clock and the same IDs**. Then one click takes you from an error, to the turn, to the transcript line, to the exact second of audio, to the prompt the LLM saw.

---

## One turn as a trace

![Turn trace waterfall](../../../shared_Images/voice-turn-trace.png)

A trace lays the stages out on one timeline, so the slow step stands out at a glance. In this turn, the tool call ate 670 ms of the 1.9 s.

### Example: from raw events to a latency breakdown

```python
# One turn of a call, as timestamped events (ms since the call started)
events = [
    {"t": 12000, "turn": 3, "type": "user_speech_end"},
    {"t": 12350, "turn": 3, "type": "turn_end_detected"},
    {"t": 12420, "turn": 3, "type": "stt_final", "text": "Is Dr. Rao free on Friday?"},
    {"t": 12780, "turn": 3, "type": "llm_first_token"},
    {"t": 12780, "turn": 3, "type": "tool_start", "name": "check_availability",
     "args": {"doctor": "Rao", "day": "Friday"}},
    {"t": 13450, "turn": 3, "type": "tool_end", "result": {"slots": ["16:30"]}},
    {"t": 13900, "turn": 3, "type": "tts_first_audio"},
    {"t": 14100, "turn": 3, "type": "error", "where": "tts", "detail": "retry after timeout"},
]

at = {e["type"]: e for e in events}
stages = [
    ("endpointing", "user_speech_end", "turn_end_detected"),
    ("final transcript", "turn_end_detected", "stt_final"),
    ("LLM first token", "stt_final", "llm_first_token"),
    ("tool call", "tool_start", "tool_end"),
    ("reply to first audio", "tool_end", "tts_first_audio"),
]
print("turn 3:", at["stt_final"]["text"])
for name, a, b in stages:
    ms = at[b]["t"] - at[a]["t"]
    print(f"  {name:22} {ms:5} ms  " + "#" * (ms // 50))
total = at["tts_first_audio"]["t"] - at["user_speech_end"]["t"]
print(f"  {'voice-to-voice':22} {total:5} ms")
tool = at["tool_start"]
print("  tool:", tool["name"], tool["args"], "->", at["tool_end"]["result"])
for e in events:
    if e["type"] == "error":
        print(f"  error at {e['t'] - at['user_speech_end']['t']} ms after the caller stopped: {e['where']} - {e['detail']}")
```

**Output:**

```
turn 3: Is Dr. Rao free on Friday?
  endpointing              350 ms  #######
  final transcript          70 ms  #
  LLM first token          360 ms  #######
  tool call                670 ms  #############
  reply to first audio     450 ms  #########
  voice-to-voice          1900 ms
  tool: check_availability {'doctor': 'Rao', 'day': 'Friday'} -> {'slots': ['16:30']}
  error at 2100 ms after the caller stopped: tts - retry after timeout
```

**Check:** 350 + 70 + 360 + 670 + 450 = **1,900 ms**. The stages add up to the voice-to-voice time, which tells you no time is missing between steps. If they don't add up, some step isn't being recorded.

**What to log for every stage:** the session ID, turn ID, stage name, start and end time, and the stage's input and output, with personal data masked.

---

## What it lets you answer

| Question | Where the answer comes from |
| --- | --- |
| "Why did it cut me off?" | Audio + transcript timestamps + the endpointing span |
| "Why did it say the wrong slot?" | Tool arguments and result, then the LLM input that used them |
| "Why is it slow today?" | The latency breakdown per stage, compared across many turns (p50 and p95) |
| "Why did the caller hang up?" | The errors and long gaps just before the hang-up |
| "Did it hear the number right?" | Audio vs the final transcript (entity errors) |

These traces are also the raw material for **evals**: you replay real turns to test changes. Turn-detection metrics such as false cut-offs and dead air come from the same data. See [[4_Turn Detection and Endpointing|Turn Detection and Endpointing]].

---

## Common mistakes

- **Logging only the transcript:** without audio you can't tell mishearing from misunderstanding.
- **Separate clocks or missing IDs:** if audio, transcript and LLM logs can't be lined up, you can't debug a moment.
- **Only measuring total latency:** a single "1.9 s" number hides *which* stage is slow.
- **Recording without consent, or keeping audio forever:** voice is personal data. Ask first, mask, and set a retention period.
- **Logging tool successes only:** timeouts and errors are the calls you most need to see.
- **Averages only:** the slow tail (p95) is what callers remember.

## Quick recap

- Capture five things: **audio, timestamped transcripts, LLM inputs/outputs with per-stage latency, tool calls, and errors pinned in time**.
- Link them all with the **same IDs and clock**, so you can jump from an error to the exact second of audio.
- A per-turn **trace** shows where the time went; the stages should add up to the voice-to-voice total.
- Handle audio and prompts as personal data: consent, masking, retention.
- The same traces power debugging, latency tracking and evals.
