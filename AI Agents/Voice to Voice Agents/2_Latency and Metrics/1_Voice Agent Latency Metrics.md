---
tags:
  - ai-agents
  - ai-agents/voice
type: concept
---

# Voice Agent Latency Metrics

[[0_Voice to Voice Agents - Index|← Index]]

**Latency** is the delay between the caller finishing and hearing the agent. In a voice call, silence feels broken. These metrics tell you where the time goes.

## The metrics at a glance

| Metric | Full name | Question it answers | Measured on |
| --- | --- | --- | --- |
| **TTFT** | Time to first token | How fast does the LLM start replying? | LLM |
| **TTFB** | Time to first byte | How fast does TTS send the first bit of audio? | TTS |
| **TTFA** | Time to first audio | How long does the caller wait to hear *anything*? | Whole pipeline |
| **ITL** | Inter-token latency | How long between two LLM tokens? | LLM |
| **Throughput** | Tokens per second | How fast does the LLM write? | LLM |
| **RTF** | Real-time factor | Can audio be made faster than it plays? | TTS or speech model |

**TTFA is the headline number.** It is what the caller actually feels.

A **token** is a small piece of text the LLM produces, about ¾ of a word.

---

## TTFT: time to first token

The time from sending the request to getting the LLM's first token.

**Example:** you send "Is Dr. Rao free?" at 0 ms, and the first token "Dr" arrives at 337 ms. TTFT = **337 ms**.

For voice, TTFT matters more than total speed, because the sentence buffer only needs the *first sentence*.

---

## TTFB: time to first byte

The same idea for TTS: the time from sending text to getting the first byte of audio back.

**Example:** ElevenLabs in the paper had TTFB ≈ **220 ms**.

---

## TTFA: time to first audio

Everything the caller waits through, added up. In the paper's measured pipeline:

```
TTFA = LLM TTFT + sentence detection + TTS synthesis
     =   296    +        143         +      316       = 755 ms
```

- **Sentence detection** is the time the sentence buffer waits for the first full sentence.
- Note that this breakdown has **no STT term**. It starts timing once the transcript is ready.

**Sequential estimate:** if you just add the separate benchmarks (STT + TTFT + TTFB), you get an *upper bound*. The real pipeline is faster because the stages overlap.

---

## ITL and throughput

**ITL** is the gap between two tokens. **Throughput** is how many tokens arrive per second. One follows from the other:

```
throughput = 1000 / ITL (in ms)
```

**Example:** ITL = 34 ms, so throughput = 1000 / 34 ≈ **29 tokens/s**.

This formula is a sanity check, not something the paper states. The paper reports both 34 ms ITL *and* 17.5 tokens/s for the same setup, and those two numbers don't agree.

---

## RTF: real-time factor

```
RTF = time to generate the audio / length of the audio
```

- **RTF < 1:** faster than real time. Streaming plays smoothly.
- **RTF > 1:** slower than real time. The caller hears gaps.

**Example** (Qwen2.5-Omni in the paper): 26.5 s to generate 13.8 s of audio.

```
RTF = 26.5 / 13.8 ≈ 1.92   (the paper prints 1.93x)
```

That is almost 2× slower than real time, so it is not usable for live speech. ElevenLabs TTS had RTF 0.05 to 0.10: 10 to 20 times faster than real time.

---

## Speedup

How much faster one setup is than another.

**Example:** Qwen3-Omni on vLLM ran at 168 tokens/s; on plain Hugging Face Transformers, 4.6 tokens/s.

```
speedup = 168 / 4.6 ≈ 36×
```

**Lesson:** the serving engine matters as much as the model. **vLLM** is an inference server built for fast LLM serving.

---

## Try it: all the examples in one script

```python
# Numbers from the Salesforce paper (milliseconds unless noted)
llm_ttft, sentence_detect, tts_synthesis = 296, 143, 316
print("TTFA:", llm_ttft + sentence_detect + tts_synthesis, "ms")

processing_s, audio_s = 26.5, 13.8          # Qwen2.5-Omni, text + audio
print("RTF:", round(processing_s / audio_s, 2))

itl_ms = 34                                  # inter-token latency
print("Throughput:", round(1000 / itl_ms, 1), "tokens/s")

print("Speedup:", round(168 / 4.6, 1), "x")  # vLLM vs Transformers
```

**Output:**

```
TTFA: 755 ms
RTF: 1.92
Throughput: 29.4 tokens/s
Speedup: 36.5 x
```

---

## The latency budget

A **latency budget** splits the total time you can afford across the stages, the way you split money in a monthly budget. People notice gaps longer than about **500 to 700 ms**.

| Stage | Typical target |
| --- | --- |
| STT final transcript | 200 to 500 ms |
| LLM first token | 150 to 400 ms |
| TTS first audio | 200 to 400 ms |
| Network | 50 to 150 ms |

```python
# Per-stage latency budget (milliseconds): best case and worst case
budget = {
    "STT final transcript": (200, 500),
    "LLM first token":      (150, 400),
    "TTS first audio":      (200, 400),
    "Network":              (50, 150),
}
best = sum(low for low, high in budget.values())
worst = sum(high for low, high in budget.values())
print(f"Best case:  {best} ms")
print(f"Worst case: {worst} ms")
print("Feels natural (under ~700 ms)?", "yes" if best <= 700 else "no", "/", "yes" if worst <= 700 else "no")
```

**Output:**

```
Best case:  600 ms
Worst case: 1450 ms
Feels natural (under ~700 ms)? yes / no
```

**Lesson:** every stage has to be near its best case. One slow stage pushes the whole call past "feels natural". Ways to win time are in [[3_Voice Agent Architecture Patterns|Voice Agent Architecture Patterns]].

---

## Accuracy metrics (just as important)

A fast agent that mishears is useless.

- **WER** (word error rate): the share of words the STT got wrong.
- **Entity error rate:** the error rate on the details that matter: phone numbers, emails, names, dates, amounts.

**Example:** the caller says card ending "4152" and STT hears "4155". WER barely moves (1 word in 20), but the payment fails. Measure entity errors, not only WER.

---

## Common mistakes

- **Comparing TTFT across setups that measure different things.** The paper's 337 ms is text-in to first token; its 516 ms includes processing the audio input.
- **Optimizing throughput instead of TTFT.** For voice, the first sentence matters most.
- **Trusting averages.** Look at the median (P50) *and* the slow tail. In the paper the LLM's TTFT varied the most.
- **Budgeting with best-case numbers only.** Add up the worst cases too.
- **Forgetting cold starts.** The first vLLM request took about 4.3 s. Warm up the model.
- **Reading RTF backwards.** Lower is better. Above 1 means gaps in the audio.

## Quick recap

- **TTFT** = LLM starts. **TTFB** = TTS starts. **TTFA** = caller hears something (the one that matters).
- Measured TTFA in the paper: 296 + 143 + 316 = **755 ms**.
- **Throughput ≈ 1000 / ITL.**
- **RTF = generation time / audio length.** It must be below 1.
- vLLM vs Transformers: **about 36× faster**. The serving engine matters.
- **Latency budget:** STT + LLM + TTS + network, about 600 ms at best. Keep every stage near its best case.
- Track **entity errors**, not only WER.
