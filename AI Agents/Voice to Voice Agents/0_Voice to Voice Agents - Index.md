---
tags:
  - ai-agents
  - hub
type: hub
---

# Voice to Voice Agents - Index

This is the start page for everything on voice agents, and on the LLM ideas behind them. Every note in this folder links back here.

## What is a voice agent? (in 30 seconds)

A voice agent is software you can simply talk to. It hears what you say, figures out what you need, does the work (looks up an order, books a slot, updates a record), and answers you out loud, all within about a second, like a person on a call.

**Formula to remember:** voice agent = LLM agent (thinking + tools) + voice in/out (speech-to-text, text-to-speech, streaming).

---

## Explore by topic

Start with the question in front of you.

- **What kinds of voice agents are there?** [[1_Types of Speech-to-Speech Agents|Types of Speech-to-Speech Agents]]: native speech models, speech LLMs (Thinker + Talker) and cascaded pipelines, and why cascaded wins today.
- **How does speech become a spoken reply?** [[2_Cascaded Voice Pipeline|Cascaded Voice Pipeline]]: STT → LLM → TTS, streaming, and the sentence buffer that lets the agent speak while it is still thinking.
- **When has the caller finished talking?** [[4_Turn Detection and Endpointing|Turn Detection and Endpointing]]: silence timers vs content-aware detection, min/max silence, hard cases like phone numbers, and barge-in.
- **Which design should I build?** [[3_Voice Agent Architecture Patterns|Voice Agent Architecture Patterns]]: four ways to wire the pipeline, how to choose, and the orchestrator's five jobs.
- **Why is my agent slow?** [[1_Voice Agent Latency Metrics|Voice Agent Latency Metrics]]: TTFT, TTFA, RTF, and a latency budget that shows which stage eats the time.
- **How do I debug a bad call?** [[2_Voice Agent Observability|Voice Agent Observability]]: the five things to record, linked by session and turn, and a per-turn trace.
- **Why does it mishear names and numbers?** [[1_Voice Agent Latency Metrics|Voice Agent Latency Metrics]] (accuracy section) and [[2_Article - How AI Voice Agents Work|How AI Voice Agents Work]]: word errors vs entity errors.
- **How does an LLM hear and speak audio?** [[1_Neural Audio Codecs|Neural Audio Codecs]]: encoder, VQ and RVQ tokens, semantic vs acoustic tokens, token rates and bitrate.
- **How do the models work inside?** Section 3, LLM Architecture and Math: attention, MoE and serving math (coming).
- **What do users hate, and what do builders struggle with?** [[5_Report - What Makes a Good Voice Agent (Builder Survey)|What Makes a Good Voice Agent]]: a survey of 455 builders. Repeating yourself is the #1 complaint, and accuracy is rated above cost.
- **What did a real team measure?** [[1_Paper - Building Realtime Voice Agents from Scratch|Building Realtime Voice Agents from Scratch]]: a working pipeline at about 755 ms, and where the paper is weak.

---

## 1. Voice Agent Basics

Start here. Read in order.

| # | Note | What you learn |
| --- | --- | --- |
| 1.1 | [[1_Types of Speech-to-Speech Agents\|Types of Speech-to-Speech Agents]] | The three levels: native speech, speech LLM (Thinker + Talker), cascaded pipeline. Which to pick today. |
| 1.2 | [[2_Cascaded Voice Pipeline\|Cascaded Voice Pipeline]] | How STT → LLM → TTS works with streaming, the sentence buffer, VAD, turn-taking and barge-in. |
| 1.3 | [[3_Voice Agent Architecture Patterns\|Voice Agent Architecture Patterns]] | Four ways to wire the pipeline, how to choose, and build vs framework. |
| 1.4 | [[4_Turn Detection and Endpointing\|Turn Detection and Endpointing]] | How an agent knows the caller is done: approaches, tuning knobs, hard cases, barge-in and how to measure it. |

## 2. Latency and Metrics

| # | Note | What you learn |
| --- | --- | --- |
| 2.1 | [[1_Voice Agent Latency Metrics\|Voice Agent Latency Metrics]] | TTFT, TTFB, TTFA, RTF, throughput, the latency budget, and accuracy metrics, with worked examples. |
| 2.2 | [[2_Voice Agent Observability\|Voice Agent Observability]] | What to record on every call (audio, transcripts, LLM traces, tool calls, errors), how to link them, and a per-turn latency trace. |

## 3. LLM Architecture and Math

The models inside a voice agent: how they work, with the math and formulas.

| # | Note | What you learn |
| --- | --- | --- |
| 3.1 | [[1_Neural Audio Codecs\|Neural Audio Codecs]] | How audio becomes tokens: autoencoder, VQ, RVQ, semantic vs acoustic tokens, token rate and bitrate math, how the LM handles several levels. |

Topics planned as I read:

- Transformers and attention (the core formula)
- Tokens, embeddings and decoding
- Mixture of experts (MoE), used by Qwen3-Omni
- Thinker / Talker models in detail
- Serving math: KV cache, batching, why vLLM is fast

## 4. Source Notes

One note per paper, article, repo or report I read. The ideas from these are merged into sections 1 to 3.

| # | Note | Type |
| --- | --- | --- |
| 4.1 | [[1_Paper - Building Realtime Voice Agents from Scratch\|Building Realtime Voice Agents from Scratch]] | Paper |
| 4.2 | [[2_Article - How AI Voice Agents Work\|How AI Voice Agents Work]] | Article |
| 4.3 | [[3_Article - Choosing a Voice Agent Architecture\|Choosing a Voice Agent Architecture]] | Article |
| 4.4 | [[4_Repo - Streaming Speech-to-Text on SageMaker\|Streaming Speech-to-Text on SageMaker]] | Code repo |
| 4.5 | [[5_Report - What Makes a Good Voice Agent (Builder Survey)\|What Makes a Good Voice Agent (Builder Survey)]] | Survey report |
| 4.6 | [[6_Article - Neural Audio Codecs Explained\|Neural Audio Codecs Explained]] | Article |

## 5. Resources

- [[1_Voice Agents - Sources\|Voice Agents - Sources]]: every link, and what to read next.

---

## How to add a note

1. **Pick the section.** A concept goes in 1, 2 or 3. A summary of one paper, article or repo goes in `4_Source Notes`. Plain links go in `5_Resources`.
2. **Number it.** Use the next number in that folder: `4_Concept Name.md` or `5_Paper - Title.md`. Numbers only set the reading order.
3. **Name it after the idea, not the vendor.** Use `Article - How AI Voice Agents Work`, not the company's name. File names must be unique across the vault.
4. **Write in your own words.** Explain the idea and build your own example; don't paste code or paragraphs from the source.
5. **Link it** from the right table above, and put the back-link under the title: `[[0_Voice to Voice Agents - Index|← Index]]`.
6. **Start with frontmatter:**

```yaml
---
tags:
  - ai-agents
  - ai-agents/voice     # or ai-agents/llm for section 3
type: concept           # or note (source notes), or resource
---
```
