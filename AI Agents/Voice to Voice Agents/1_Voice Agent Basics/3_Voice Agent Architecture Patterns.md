---
tags:
  - ai-agents
  - ai-agents/voice
type: concept
---

# Voice Agent Architecture Patterns

[[0_Voice to Voice Agents - Index|← Index]]

There is more than one way to connect "hear → think → speak". This note compares four patterns and helps you choose. It builds on [[2_Cascaded Voice Pipeline|Cascaded Voice Pipeline]].

## The four patterns at a glance

| Pattern | One-line idea | Good for |
| --- | --- | --- |
| 1. Wait-for-each chain | STT → LLM → TTS, each waits for the previous one to finish | learning, demos |
| 2. Streaming chain | Same chain, but stages overlap | real-time production agents |
| 3. One speech model | A single model takes audio in and gives audio out | quick, casual prototypes |
| 4. One-provider chain | Streaming chain, with STT and TTS (sometimes the LLM too) from one vendor, wired by a framework | shipping fast with control |

---

## 1. Wait-for-each chain

Each stage finishes completely before the next starts.

```
[ STT: full transcript ] → [ LLM: full reply ] → [ TTS: full audio ] → caller hears it
```

**Example:** STT takes 500 ms, the LLM 1,000 ms, TTS 400 ms. The caller waits **1.9 s** in silence.

- **Good:** simplest to build and debug.
- **Bad:** the waits add up. Anything over about 0.7 s feels slow on a call.

## 2. Streaming chain

Same three stages, but each passes along pieces as soon as it has them:

- The LLM starts as soon as the STT marks the turn finished.
- The LLM streams tokens, which a **sentence buffer** collects into sentences.
- TTS speaks sentence 1 while the LLM is still writing sentence 2.

**Example:** with the same models, the caller hears audio after roughly STT + first LLM sentence + first TTS audio, often **under 1 s**.

- **Good:** fast, and you still have the text at every step.
- **Bad:** harder to build. Ordering, cancelling and buffering all need care.

## 3. One speech model

One model does everything: audio in, audio out (for example, Qwen-Omni-style models or cloud "realtime" APIs).

- **Good:** one API call, quick to start.
- **Bad:**
  - You can't swap in a better STT.
  - Often there's no transcript to read or log.
  - Little control over turn-taking.
  - Weaker on exact details like an email spelled out letter by letter or a 16-digit card number.

More on this in [[1_Types of Speech-to-Speech Agents|Types of Speech-to-Speech Agents]].

## 4. One-provider chain

A streaming chain where the speech parts come from one vendor and a framework (for example Pipecat or LiveKit) runs the loop. You usually bring your own LLM.

- **Good:** one key, one bill, one set of logs. The framework already handles transport, turn-taking and interruptions.
- **Bad:** you depend on one vendor's speech models.

---

## How to choose

| What matters most | Pick |
| --- | --- |
| Full control of every stage, specific providers | 2. Streaming chain, built yourself |
| Ship a reliable agent quickly | 4. One-provider chain on a framework |
| A demo by this afternoon, nothing critical | 3. One speech model |
| Names, numbers and IDs must be exactly right | 2 or 4 (keep a transcript, pick a strong STT) |

| | Streaming chain | One speech model | One-provider chain |
| --- | --- | --- | --- |
| Control per stage | highest | lowest | high |
| Time to first working agent | slowest | fastest | fast |
| Can read transcripts | yes | often no | yes |
| Bills and logs to watch | three | one | one or two |

---

## The orchestrator's five jobs

The **orchestrator** is the code (or framework) that runs the loop. It is usually the hardest part:

1. **Turn detection:** has the caller finished, or just paused to think?
2. **Barge-in:** if the caller talks over the agent, stop and cancel the TTS audio still playing.
3. **Error recovery:** reconnect dropped connections, retry timeouts, switch provider if one fails.
4. **Context:** keep the conversation history across turns.
5. **Audio routing:** move audio in and out, and play it smoothly.

**Example of barge-in done right:**

```
Agent (speaking): "Your order shipped on Monday and should arrive—"
Caller:           "Wait, which order?"
Orchestrator:     stops playback, cancels the TTS request, sends the new words to the LLM
Agent:            "The one for the blue chair."
```

---

## Making the LLM voice-friendly

Chat-style answers sound bad when read aloud. Set the LLM up for speech:

| Setting | Why |
| --- | --- |
| Pick a small, fast model | Time to first token matters more than cleverness on simple calls |
| Ask for 1 to 3 sentences | Listeners can't skim |
| Cap the output (about 50 to 150 tokens) | Stops long speeches |
| No markdown, bullets or emoji | TTS would read them out |
| Stream the output | Feeds the sentence buffer immediately |

**Example:**

```
Chat-style:  "**Sure!** Here are your options:\n- Friday 4:30\n- Monday 10:00"
Voice-style: "I can do Friday at 4:30 or Monday at 10. Which works for you?"
```

---

## Small tricks that cut latency

- **Stream everything:** STT, LLM and TTS.
- **Same region:** run every service close together, so network hops stay short.
- **Pre-warm connections:** open the STT and TTS connections before the caller speaks.
- **Send sentences to TTS:** not word by word (sounds choppy), not the whole reply (too slow).
- **Keep idle connections alive:** some TTS sessions close after a few minutes of silence, so send a small ping now and then.

---

## Build it yourself or use a framework?

| Build your own when | Use a framework when |
| --- | --- |
| You need full control of every layer | You want to ship quickly |
| You want specific providers per stage | You don't want to hand-build turn-taking and barge-in |
| You have unusual latency or hosting needs | Standard transport (WebRTC, phone) is fine |

---

## Common mistakes

- **Shipping a wait-for-each chain to production.** 1.9 s of silence feels broken.
- **Choosing one speech model for a task that needs exact details.** Card numbers and emails suffer, and you can't see why.
- **Forgetting to cancel TTS on barge-in.** The agent talks over the caller.
- **Long, formatted LLM replies.** Ask for short, plain sentences.
- **Spreading services across regions.** Every extra network hop adds delay.

## Quick recap

- Four patterns: wait-for-each, streaming, one speech model, one-provider chain.
- **Streaming chain** = the production default. **One-provider chain** = the same thing, faster to ship.
- The orchestrator handles turns, barge-in, errors, context and audio.
- Make the LLM short, plain and streaming.
- Stream, co-locate, pre-warm, send sentences.
