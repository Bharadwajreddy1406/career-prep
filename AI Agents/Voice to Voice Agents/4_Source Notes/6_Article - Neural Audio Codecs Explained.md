---
tags:
  - ai-agents
  - ai-agents/llm
type: note
---

# Article - Neural Audio Codecs Explained

[[0_Voice to Voice Agents - Index|← Index]]

**Source:** an illustrated, hands-on explainer by a researcher at a speech-model lab, from around late 2025. Link in [[1_Voice Agents - Sources|Sources]]. The concepts are merged into [[1_Neural Audio Codecs|Neural Audio Codecs]].

## What it's about

How to get audio into an LLM. The author builds it up step by step, training real models at each stage and letting you hear the results:
- a model that predicts raw samples one at a time
- an autoencoder
- VQ (vector quantization)
- RVQ (residual vector quantization)
- a trained codec
- semantic tokens

## Main takeaways

1. **Raw samples fail.** 10 s of audio is 160,000 samples, so a model predicting samples babbles, and is far slower than real time.
2. **Compress first.** An autoencoder plus quantization turns audio into a short grid of integer tokens that a normal LLM can predict.
3. **RVQ beats one giant codebook.** Stack small codebooks, each one quantizing the previous level's error.
4. **Several levels per frame are a modelling problem.** Flattening makes the sequence longer; predicting all levels at once is harder. There's no standard yet.
5. **Semantic tokens are the turning point.** With a first level distilled from a speech-understanding model, the LM starts producing real words. Keep the semantic tokens and regenerate the rest, and you get the same words in a new voice.
6. **Speech LLMs still lag text LLMs.** Many miss tone and pitch, and the best designs lean on a parallel text "inner monologue".

## Numbers worth remembering

| What | Value |
| --- | --- |
| Raw audio in 10 s at 16 kHz | 160,000 samples |
| A 2,048-token context with raw samples | 128 ms of audio |
| Time to generate 10 s sample by sample (small model, one H100) | about 30 min |
| The author's codec | 128× downsampling → 125 frames/s, 4 to 16 RVQ levels |
| The production codec used later | 24 kHz in, **12.5 frames/s**, trained with 32 levels |
| Semantic loss weight in one speech model | 100× |
| Training data | 10,000 h of audiobooks; 8 GPUs for about 5 days |

## How it compares with the other sources

| Topic | This article | Other notes |
| --- | --- | --- |
| Speech-to-speech models | Explains the *inside*: codec tokens + LM | [[1_Types of Speech-to-Speech Agents\|Types of S2S Agents]] explains the *levels* (native, Thinker/Talker, cascaded) |
| Why cascaded still wins | Speech LLMs reason worse and lean on text | Same conclusion as [[1_Paper - Building Realtime Voice Agents from Scratch\|the paper]] |

## What to watch out for

- **It's written by a lab that builds its own codec and speech model**, so the further reading is centred on that lab's work. The author says so.
- **Some claims are opinions,** for example that speech LLMs are weak, or that one model was the "first end-to-end" voice AI.
- **The sound quality and coherence verdicts can't be checked from text;** you have to listen to the clips.
- **It gives no codebook sizes or bitrates for its codecs.** The bitrate in the concept note uses a published codec spec instead.

## Quick recap

- Audio → encoder → RVQ tokens → LM → decoder → audio.
- Raw samples are too long, so compress first, then model the tokens.
- Semantic level 1 carries the words, and acoustic levels carry the voice.
- More levels mean better sound and longer sequences.
- Speech LLMs still rely on text internally (the modality gap).
