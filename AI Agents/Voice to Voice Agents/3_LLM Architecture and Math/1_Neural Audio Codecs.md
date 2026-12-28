---
tags:
  - ai-agents
  - ai-agents/llm
type: concept
---

# Neural Audio Codecs

[[0_Voice to Voice Agents - Index|← Index]]

A **neural audio codec** turns audio into a short sequence of **integer tokens**, and turns tokens back into audio. It's the "tokenizer for sound". It lets a normal next-token language model read and write speech, which is how speech-to-speech models work inside (see [[1_Types of Speech-to-Speech Agents|Types of Speech-to-Speech Agents]]).

![Codec and audio LM pipeline](../../../shared_Images/codec-audio-lm-pipeline.png)

---

## Terms

| Term | Meaning |
| --- | --- |
| **Sample** | One number giving the air pressure at one instant. Audio is a long list of samples. |
| **Sample rate** | Samples per second: 16 kHz = 16,000 numbers every second. |
| **Token** | One integer from a fixed list, which is what an LLM reads and predicts. |
| **Encoder** | A neural network that squeezes audio into far fewer, richer vectors. |
| **Frame** | One encoder output vector, covering a slice of time. |
| **Frame rate** | Frames per second, for example 12.5 frames/s = one frame every 80 ms. |
| **Latent** | The compressed vector the encoder produces, before it becomes a token. |
| **Quantize** | Snap a continuous value to the nearest item in a fixed list. |
| **Codebook** | The fixed list of "centers" a vector can snap to. A center's position in the list is its token. |
| **Decoder** | A network that turns the vectors back into audio. |
| **Codec** | Encoder + quantizer + decoder. The name comes from compression formats like MP3. |

---

## 1. Why text is easy and audio is hard

| | Text | Audio (raw) |
| --- | --- | --- |
| 10 seconds is… | a few dozen tokens | **160,000 samples** at 16 kHz |
| One token means… | a word piece | one tiny pressure value |
| The model must link… | words a sentence apart | samples **thousands of steps** apart |

If every sample is a token, the model drowns in length:
- A 2,048-token context holds only **0.13 s** of audio, shorter than one word.
- Generating sample by sample is painfully slow. The source's small test model took about **30 minutes to generate 10 s** of audio, and it produced babble and crackle with no real words.

**The fix:** compress audio into far fewer tokens, model *those*, then decompress.

---

## 2. Step one: an autoencoder

An **autoencoder** is an encoder plus a decoder, trained so that the output matches the input:

```
audio ──► encoder ──► small vectors (latent) ──► decoder ──► audio again
```

The encoder **downsamples time**. For example, it turns every 128 samples into one vector of 32 numbers, so 16,000 samples/s becomes 125 frames/s. But each frame is still a list of decimals, and an LLM needs **integers from a fixed list**. Next comes quantization.

---

## 3. Step two: vector quantization (VQ)

**Vector quantization** snaps each frame vector to the **nearest center** in a codebook. The center's index becomes the token.

- **Learning the centers:** like k-means clustering. Start with random centers, assign each vector to its nearest center, then move each center to the average of its vectors. If a center is never used, move it somewhere useful. If you don't, it stays dead (**codebook collapse**).
- **Training through the snap:** "pick the nearest" has no gradient, so the network can't learn through it directly.
  - **Straight-through estimator:** use the snapped value going forward, but pass the gradient back as if nothing had been snapped.
  - **Commitment loss:** add a penalty for each vector's distance from its center, so the encoder learns to produce vectors that snap with little error.

**The catch:** good quality needs a huge codebook. A million centers is slow and wastes memory.

---

## 4. Step three: residual vector quantization (RVQ)

**RVQ** uses several small codebooks in a row instead of one giant one:

1. **Level 1** snaps the frame to its nearest coarse center.
2. Work out the **residual**: what level 1 got wrong (frame − center).
3. **Level 2** snaps the *residual* to its own codebook.
4. Repeat for as many levels as you want. Each level fixes the error the previous one left.

Each frame becomes **one token per level**. Two levels with 1,024 centers each give 1,024 × 1,024 ≈ **1 million combinations**, while storing only 2,048 centers.

![RVQ step by step (animated)](../../../shared_Images/codec-rvq-steps.gif)

### Example: two-level RVQ on one frame

```python
import math

def nearest(vec, codebook):
    """Return (index, center) of the closest center."""
    dists = [math.dist(vec, c) for c in codebook]
    i = dists.index(min(dists))
    return i, codebook[i]

# Level 1: 4 coarse centers. Level 2: 4 small "correction" centers.
L1 = [(0, 0), (10, 0), (0, 10), (10, 10)]
L2 = [(-2, -2), (2, -2), (-2, 2), (2, 2)]

frame = (8.3, 1.6)                     # one encoder output (a 2-number "frame")

i1, c1 = nearest(frame, L1)
residual = (frame[0] - c1[0], frame[1] - c1[1])
i2, c2 = nearest(residual, L2)
rebuilt = (c1[0] + c2[0], c1[1] + c2[1])

print("frame      :", frame)
print("level 1    : token", i1, "-> center", c1, " error", round(math.dist(frame, c1), 2))
print("residual   :", tuple(round(v, 1) for v in residual))
print("level 2    : token", i2, "-> center", c2)
print("rebuilt    :", rebuilt, " error", round(math.dist(frame, rebuilt), 2))
print("tokens sent:", [i1, i2])
```

**Output:**

```
frame      : (8.3, 1.6)
level 1    : token 1 -> center (10, 0)  error 2.33
residual   : (-1.7, 1.6)
level 2    : token 2 -> center (-2, 2)
rebuilt    : (8, 2)  error 0.5
tokens sent: [1, 2]
```

One extra level cut the error from 2.33 to 0.5. Real codecs do this with vectors of hundreds of numbers and 8 to 32 levels.

**Quality has a ceiling.** RVQ can only get as close as the unquantized autoencoder does. A weak encoder and decoder can't be rescued by adding more levels.

---

## 5. What the tokens look like

![RVQ token grid and flattening](../../../shared_Images/codec-rvq-tokens.png)

- A clip becomes a **grid**: one column per frame (time) and one row per RVQ level.
- **Level 1** is coarse. Higher levels add finer detail.

### Semantic vs acoustic tokens

| | Semantic tokens | Acoustic tokens |
| --- | --- | --- |
| Carry | **What** was said (the words, the content) | **How** it sounded: voice, tone, room, detail |
| Like | Text tokens | The fine print of the recording |
| Made by | Training level 1 to match a speech-understanding model (**distillation**) | The remaining RVQ levels |

**Test that shows the difference:** keep the semantic tokens of a clip and let a model regenerate all the other levels. You get **the same words in a different voice**.

**Why it matters:** an LM trained on purely acoustic tokens learns the *sound* of speech (intonation, rhythm) but rarely forms real words. Adding a semantic level makes it produce real words, because now it has something text-like to predict.

---

## 6. The numbers: token rate, bitrate, context

```python
import math

def tokens_per_second(frame_rate, levels):
    return frame_rate * levels

def bitrate_kbps(frame_rate, levels, codebook_size):
    return frame_rate * levels * math.log2(codebook_size) / 1000

print("raw samples, 16 kHz     :", 16000, "tokens/s")
print("codec, 125 fps x 8      :", tokens_per_second(125, 8), "tokens/s")
print("codec, 12.5 fps x 8     :", tokens_per_second(12.5, 8), "tokens/s")
print("12.5 fps x 8 x 2048 codes:", round(bitrate_kbps(12.5, 8, 2048), 2), "kbps")
print("16 kHz 16-bit PCM       :", 16000 * 16 / 1000, "kbps")

context = 2048
for name, rate in [("raw samples", 16000), ("125 fps x 8", 1000), ("12.5 fps x 8", 100)]:
    print(f"2048-token context with {name:12}: {context / rate:.2f} s of audio")
```

**Output:**

```
raw samples, 16 kHz     : 16000 tokens/s
codec, 125 fps x 8      : 1000 tokens/s
codec, 12.5 fps x 8     : 100.0 tokens/s
12.5 fps x 8 x 2048 codes: 1.1 kbps
16 kHz 16-bit PCM       : 256.0 kbps
2048-token context with raw samples : 0.13 s of audio
2048-token context with 125 fps x 8 : 2.05 s of audio
2048-token context with 12.5 fps x 8: 20.48 s of audio
```

**Formulas:**
- tokens per second = frame rate × levels
- bitrate = frame rate × levels × log₂(codebook size)
- seconds of audio in the context = context length ÷ tokens per second

A low frame rate (12.5/s) is what makes long conversations fit in context. That's **160×** fewer tokens than raw samples. The 1.1 kbps is about **230×** smaller than raw 16-bit audio.

> The 12.5 frames/s, 8 levels and 2,048 codes match the published setup of a well-known open codec (Mimi, used by Moshi). The source article gives the frame rate but not the codebook size. Double-check before quoting.

---

## 7. How the LM handles several levels

Each time step has several tokens (one per level), but an LM predicts one token at a time.

| Pattern | How | Trade-off |
| --- | --- | --- |
| **Flatten** | Line up every level of frame 1, then every level of frame 2, and so on | Simple, but the sequence gets *levels ×* longer: slower and shorter memory |
| **Parallel** | Predict all levels of a frame in one step | Fast, but harder: the levels depend on each other |
| **Hybrid patterns** | Delays between levels, or a small second model that predicts the levels inside each frame | Most real models do something like this; there's no single standard |

**More levels = better sound but longer sequences.** That's the main trade-off. Some codecs are trained with **RVQ dropout**, which randomly drops the top levels during training, so the same codec works at 8 levels or at 32.

### Adding text

- Most audio LLMs **interleave** text and audio tokens in one sequence.
- Another design runs **parallel streams**: the user's audio, the agent's audio, and the agent's **text "inner monologue"**.
- In that design the text stream helps a lot. Most of the "thinking" ends up happening in text, and the audio streams behave much like built-in STT and TTS.

---

## 8. How codecs are trained

| Loss | What it pushes |
| --- | --- |
| **Spectral loss** | The spectrograms (frequency-over-time pictures) of the input and output should match, at several time-window sizes |
| **Adversarial loss** | A second network (the *discriminator*) tries to tell real audio from rebuilt audio, and the codec learns to fool it. This gives noticeably crisper sound. |
| **Commitment loss** | Encoder outputs should stay close to their codebook centers |
| **Semantic (distillation) loss** | Level 1 should match the features of a speech-understanding model |

---

## Limitations and open problems

- **Quality vs length:** every extra level improves sound and lengthens the sequence.
- **Semantic vs acoustic balance:**
  - Weight the semantic level too little and the model babbles.
  - Weight it too much and the voice quality suffers.
  - One model weights its semantic loss **100×**.
- **The modality gap:** speech LLMs still reason worse than text LLMs and lean on text internally. Many still miss tone. A simple check: ask one whether your voice is high or low.
- **Data artifacts:** models copy quirks of their training audio, such as sudden voice switches where clips were joined and memorized audiobook boilerplate.
- **Alternatives exist:** continuous (not quantized) audio latents modelled with diffusion-style methods are an active research direction.

---

## Common mistakes

- **Treating raw samples as tokens:** the sequences are far too long, so generation is slow and incoherent.
- **Thinking more levels is free:** each level adds tokens per second to every sequence.
- **Mixing up frame rate and sample rate:** 24 kHz audio can become just 12.5 frames/s.
- **Expecting quantization to fix a bad autoencoder:** RVQ can't beat the unquantized reconstruction.
- **Ignoring dead codebook entries:** unused centers waste capacity, so reset them.
- **Assuming "speech-to-speech" means "reasons in audio":** many models think mostly in a text stream.

## Quick recap

- A codec maps audio to integer tokens: **encoder → quantizer → decoder**.
- **VQ** snaps each frame to the nearest codebook center. **RVQ** stacks small codebooks, and each level fixes the last one's error.
- Each frame becomes **one token per level**. Level 1 can be **semantic** (what was said), and the rest are **acoustic** (how it sounded).
- Tokens per second = frame rate × levels. Bitrate = that × log₂(codebook size). 12.5 fps × 8 levels = 100 tokens/s ≈ 1.1 kbps.
- The LM must handle several levels per frame: flatten (long), parallel (hard), or a hybrid.
- Main trade-offs: quality vs sequence length, and semantic vs acoustic weighting.
