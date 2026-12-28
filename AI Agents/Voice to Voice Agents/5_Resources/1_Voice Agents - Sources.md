---
tags:
  - ai-agents
  - ai-agents/voice
type: resource
---

# Voice Agents - Sources

[[0_Voice to Voice Agents - Index|← Index]]

| Source | What it is | My notes |
| --- | --- | --- |
| [AI voice agents: how they work and how to build one](https://www.assemblyai.com/blog/ai-voice-agents) | AssemblyAI's guide: parts of a voice agent, build paths, accuracy, production | [[2_Article - How AI Voice Agents Work\|Article - How AI Voice Agents Work]] |
| [assemblyai-sagemaker-samples / stt-3-7-realtime-agent](https://github.com/AssemblyAI-Solutions/assemblyai-sagemaker-samples/tree/main/stt-3-7-realtime-agent) | Code sample: streaming STT on a SageMaker endpoint | [[4_Repo - Streaming Speech-to-Text on SageMaker\|Repo - Streaming Speech-to-Text on SageMaker]] |
| [Voice agent architecture](https://www.assemblyai.com/blog/voice-agent-architecture) | AssemblyAI article: four ways to wire STT, LLM and TTS, latency budget, build vs framework | [[3_Article - Choosing a Voice Agent Architecture\|Choosing a Voice Agent Architecture]] |
| [Voice agent report: what actually makes a good voice agent](https://www.assemblyai.com/voice-agent-report) | AssemblyAI survey of 455 voice agent builders (Q4 2025 to Q1 2026): user frustrations, challenges, priorities, build approach, metrics | [[5_Report - What Makes a Good Voice Agent (Builder Survey)\|Report - What Makes a Good Voice Agent]] |
| [Turn detection (endpointing) for voice agents](https://www.assemblyai.com/blog/turn-detection-endpointing-voice-agent) | Article: silence vs semantic vs hybrid endpointing, the three STT latencies, tuning, barge-in | [[4_Turn Detection and Endpointing\|Turn Detection and Endpointing]] |
| [Voice AI & Voice Agents: An Illustrated Primer](https://voiceaiandvoiceagents.com/) | Long open guide by Pipecat authors: latency, turn detection, interruptions, tool calls, transport, evals, hosting | Partly in [[4_Turn Detection and Endpointing\|Turn Detection and Endpointing]]; more notes to come |
| [Neural audio codecs: how to get audio into LLMs](https://kyutai.org/codec-explainer/) | Kyutai's illustrated explainer: autoencoders, VQ, RVQ, semantic tokens, audio LMs | [[6_Article - Neural Audio Codecs Explained\|Article - Neural Audio Codecs Explained]] |
| [Building Enterprise Realtime Voice Agents from Scratch (arXiv 2603.05413)](https://arxiv.org/abs/2603.05413) | Salesforce AI Research paper: S2S models vs a cascaded pipeline | [[1_Paper - Building Realtime Voice Agents from Scratch\|Paper - Building Realtime Voice Agents from Scratch]] |

## To read next

Not read yet. The two frameworks are the ones both sources name for orchestration.

- AssemblyAI streaming API docs: https://www.assemblyai.com/docs/api-reference/streaming-api/streaming-api
- Pipecat: https://github.com/pipecat-ai/pipecat
- LiveKit Agents: https://github.com/livekit/agents
