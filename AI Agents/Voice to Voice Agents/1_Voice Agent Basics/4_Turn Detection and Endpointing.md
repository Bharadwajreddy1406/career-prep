---
tags:
  - ai-agents
  - ai-agents/voice
type: concept
---

# Turn Detection and Endpointing

[[0_Voice to Voice Agents - Index|← Index]]

**Turn detection**, also called **endpointing**, is how a voice agent decides that the caller has *finished speaking* and it's safe to reply. It is the hardest timing problem in a voice agent.
- Decide too early and the agent cuts people off.
- Decide too late and the caller sits in silence wondering if the line dropped.

---

## Terms

| Term | Meaning |
| --- | --- |
| **Turn** | One stretch of one person speaking, from their first word to when they're done. |
| **Endpoint** | The moment the system declares "this turn is over". |
| **VAD** (voice activity detection) | A tiny, fast model that labels each slice of audio *speech* or *not speech*. It knows nothing about meaning. |
| **Thinking pause** | A pause in the middle of a thought: "My account number is…" (looks it up for 2 s). |
| **Backchannel** | Short listener sounds like "uh-huh" or "okay" that don't take the turn. |
| **Dead air** | Silence after the caller stops, before the agent speaks. |
| **Barge-in** | The caller starts talking while the agent is speaking. |

**VAD ≠ endpointing.** VAD answers "is there sound of speech right now?" Endpointing answers "has this person finished what they wanted to say?" Endpointing usually *uses* VAD as an input.

---

## Why it's hard: one dial, two failures

Every turn detector trades off between two mistakes:

| Too eager | Too patient |
| --- | --- |
| Cuts the caller off mid-sentence | Leaves dead air after every reply |
| Agent answers half a question | Caller says "hello? are you there?" |
| Caller has to repeat themselves | Conversation feels slow and robotic |

These are the top complaints in practice. In a survey of 455 builders, **55%** named "users having to repeat themselves" as the top frustration and **47.5%** named "agent interrupts mid-sentence". See [[5_Report - What Makes a Good Voice Agent (Builder Survey)|the survey report]].

---

## Where endpointing sits in latency

Speech-to-text has **three different latencies**, and they're often mixed up:

| Latency | What it measures | How much it matters |
| --- | --- | --- |
| Partial transcript | Time for live, unfinished text to appear while the caller talks | Least |
| Final transcript | Time to the finished text after the turn ends | Medium |
| **Endpointing** | Time from the caller going quiet to the system deciding "done" | **Most** |

Endpointing comes **first**. Nothing downstream can start until it decides, so its delay adds straight to dead air.

**Example:** endpointing waits 800 ms, and the final transcript takes another 200 ms.

```
time before the LLM sees any text = 800 + 200 = 1,000 ms
```

Even a very fast transcript can't hide a slow endpoint. Then the LLM and TTS still add their own time on top (see [[1_Voice Agent Latency Metrics|Latency Metrics]]).

**Consistency matters as much as speed.** Compare an agent that always replies after 400 ms with one that averages 300 ms but sometimes takes 1,200 ms. The second has the lower average but feels worse, because people notice the long gaps. Track the **distribution** (p50 and p95), not just the average.

> Natural conversation has a gap of only about 200 ms between turns. That figure is often quoted, without a source. Production agents usually aim for a total voice-to-voice time of about 0.5 to 1.5 s.

---

## The ways to decide a turn is over

| Approach | How it decides | Good | Bad |
| --- | --- | --- | --- |
| **Push-to-talk** | The user holds a button, or says a wake word | Never wrong | Feels like a walkie-talkie; impossible on phone calls |
| **Endpoint word** | The user says a fixed word ("over", "send") | Simple | Only fits special apps, such as dictation |
| **Silence timer** | Turn over after N ms of silence (from VAD) | Simple, cheap, most common | One N can't fit "yes" *and* a spelled-out email |
| **Audio model** | A small model listens to tone and rhythm: does the voice *sound* finished? | Fast, catches falling intonation | Voices vary a lot; noise hurts it |
| **Text model** (semantic) | A model reads the transcript: is this a complete thought? | Works across accents and voices | Only sees words, and still needs VAD to know when to check |
| **Hybrid** | Short pause → check words + audio → end, or keep waiting up to a ceiling | Best of both | More moving parts |

Systems moved down this table over time:

1. A silence timer.
2. A model that outputs an "end of turn" **confidence score**, where you tuned a threshold.
3. Hybrid detectors that use the words *and* the audio, with a few preset modes instead of many knobs.

### The silence timer's core problem

A silence timer only sees *how long* the quiet lasts, not *why*.

- "Yes." then 700 ms of silence: really done.
- "My email is john…" then 700 ms while they think: **not** done.

Both look identical to a timer.

---

## How a hybrid detector works

![How a turn ends (animated)](../../../shared_Images/endpointing-decision.gif)

1. **VAD** notices the caller went quiet and starts a timer.
2. After a short **min_silence** (often 100 to 500 ms), it runs an **end-of-turn check**: do the words and tone sound like a finished thought?
3. **Sounds finished:** end the turn. The final transcript goes to the LLM.
4. **Not yet:** keep the turn open. If the caller speaks again, start over.
5. **max_silence** is a hard ceiling. If silence lasts that long, end the turn anyway, so the agent never waits forever.

So `min_silence` controls **how fast** the agent can answer. `max_silence` controls **how long** it will wait for someone who's mid-thought.

---

## Example: a phone number with a pause

A caller says "my number is five five five", pauses 900 ms, then says "oh one two three". The toy code below compares a silence timer with a content-aware check. The content check here is just "a phone number needs 7 digits"; real systems use a trained model.

```python
# Each item: (word, silence in ms AFTER the word)
call = [("my", 80), ("number", 90), ("is", 120),
        ("five", 60), ("five", 60), ("five", 900),   # caller pauses mid-number
        ("oh", 60), ("one", 60), ("two", 60), ("three", 1500)]

DIGITS = {"oh", "zero", "one", "two", "three", "four",
          "five", "six", "seven", "eight", "nine"}

def silence_only(words, threshold_ms=700):
    """End the turn after a fixed amount of silence."""
    heard = []
    for word, gap in words:
        heard.append(word)
        if gap >= threshold_ms:
            return " ".join(heard)
    return " ".join(heard)

def looks_complete(heard):
    """Toy content check: a phone number needs 7 digits."""
    digits = [w for w in heard if w in DIGITS]
    return not digits or len(digits) >= 7

def content_aware(words, min_ms=200, max_ms=2500):
    """Check the words after a short pause; force-end only at max_ms."""
    heard = []
    for word, gap in words:
        heard.append(word)
        if gap >= max_ms:
            return " ".join(heard)                 # hard ceiling
        if gap >= min_ms and looks_complete(heard):
            return " ".join(heard)                 # sounds finished
    return " ".join(heard)

print("silence only :", silence_only(call))
print("content aware:", content_aware(call))
```

**Output:**

```
silence only : my number is five five five
content aware: my number is five five five oh one two three
```

![Silence timer vs content-aware check (animated)](../../../shared_Images/endpointing-phone-number.gif)

The silence timer sends "my number is 555" to the LLM, which replies to half a number, and "oh one two three" arrives as a confusing new turn. The content-aware check notices 3 of 7 digits, waits, and ends the turn once the number is complete.

---

## Hard cases

| Case | Why it breaks a timer | What helps |
| --- | --- | --- |
| **Phone and card numbers** | People read digits in groups, with pauses between | Content check, or more patience while collecting digits |
| **Emails** | Spelled slowly: "j … dot … smith … at …" | The same: hold the turn until the entity is complete |
| **Names, addresses, codes** | Long, unfamiliar, read in pieces | A context hint ("expecting an address") |
| **Thinking pauses** | "My account number is…", then a 2 s lookup | Words that clearly aren't finished keep the turn open |
| **Short answers** | "Yes." should end fast | A content check ends it quickly, with no fixed long wait |
| **Background noise, far-away mic** | VAD mistakes noise for speech, or misses quiet speech | Noise suppression, a tuned VAD threshold, a more patient mode |
| **Two voices in the room** | Someone else's speech keeps the turn open or triggers barge-in | Primary-speaker isolation, speaker diarization |

These "entities" (numbers, emails, names) are exactly where a cut-off hurts most. They're also where errors matter most for the task. See word vs entity errors in [[1_Voice Agent Latency Metrics|Latency Metrics]].

---

## Tuning knobs

The names differ between tools, but the ideas are the same everywhere.

| Knob | Raise it → | Lower it → |
| --- | --- | --- |
| `min_silence` (wait before checking) | fewer cut-offs, slower replies | faster replies, more cut-offs |
| `max_silence` (hard ceiling) | more patience for slow speakers, longer dead air when wrong | snappier, but may cut long pauses |
| VAD **confidence threshold** | ignores noise, may miss quiet speech | catches quiet speech, may trigger on noise |
| VAD **start length** (speech needed before counting it) | ignores coughs and clicks | reacts to very short words faster |
| **Mode / preset** | "patient" for noisy audio or important data | "fast" for quick yes/no menus |

**Real values, for a sense of scale:**
- One streaming STT service offers three presets for `min_silence` / `max_silence`:
  - fast: **128 / 640 ms**
  - balanced: **128 / 1,280 ms**
  - patient: **512 / 2,560 ms**
- One open-source framework's VAD defaults:
  - **0.8 s** of silence to stop
  - **0.2 s** of speech to start
  - confidence **0.7**
  - minimum volume **0.6**

**Change patience during the call.** When the agent asks for a card number or an email, switch to a more patient setting (for example `min_silence` = 1,000 ms), then switch back afterwards. Telling the detector what answer is expected ("a phone number") also helps it wait.

---

## Layered turn detection

Strong setups stack cheap checks in front of smart ones:

1. **VAD** (very cheap, runs on CPU): is there speech at all? A short trigger, about 200 ms.
2. **Audio turn model** (small, about 30 ms per check on a CPU): does the voice sound finished? A full decision takes about 250 ms after the pause.
3. **The LLM itself:** it starts every reply with a one-character tag that is stripped before TTS:
   - ✓ means answer now
   - ○ means the turn is incomplete, so wait about 5 s
   - ◐ means it's a longer incomplete thought, so wait about 10 s

The LLM sees the whole conversation, so it knows that "my number is 98450" is only half of a 10-digit number.

### Gating on a confidence score

Some detectors return an **end-of-turn confidence** (0 to 1) instead of a yes or no. For a borderline score, your code can:
- wait a short grace period
- **start the LLM speculatively** and cancel it if the caller keeps talking (fast, but wastes some compute)
- force the turn to end

### Who owns the decision?

| Owner | How |
| --- | --- |
| The STT service | It decides and marks the final transcript as end of turn |
| The framework (orchestrator) | Its own VAD or turn model decides, then tells the STT to *force an endpoint* |
| Your own model | A classifier trained on your calls watches the transcript stream and forces the endpoint |

**Pick one owner.** If you add a framework "wait N ms" timer on top of a smart endpointer, the two add up. You get extra latency, and the dumb timer overrides the better signal.

---

## The other half: when does a turn *start*?

Detecting the start of speech drives **barge-in**: the agent must stop talking immediately.

**False starts** come from:
- coughs and keyboard clicks
- the agent hearing **its own voice** through the caller's speaker (echo)
- a TV or another person in the room

**Fixes:**
- Require a minimum length of speech before counting it as a start.
- Run echo cancellation **on the device**, not the server.
- Isolate the main speaker.
- Only treat it as a real start once actual words appear in the transcript, not just sound.

**After a real barge-in:**
1. Stop playback.
2. Cancel the TTS and drop any queued text.
3. Keep in the history only the words the caller actually **heard**, using the TTS word timestamps.

---

## How to measure it

The source admits that turn detection is hard to benchmark on its own. A false cut-off and a mishearing look the same downstream. These are practical metrics:

| Metric | Meaning |
| --- | --- |
| **False cut-off rate** | Share of turns ended while the caller was mid-thought |
| **Endpointing latency p50 / p95** | Time from the caller going quiet to "turn over". Watch the slow tail. |
| **Dead-air events** | Gaps long enough that the caller says "hello?" |
| **Entity error rate** | Errors on numbers, emails and names, where cut-offs do the most damage |
| **Product signals** | Hang-ups, repeated phrases, complaints about being interrupted |

Test with real call audio that includes digits, spelling, pauses and noise, not just clean sentences.

---

## Common mistakes

- **One fixed silence timer for everything:** it can't fit both "yes" and a spelled-out email.
- **Treating VAD as endpointing:** VAD only hears sound, not whether the thought is finished.
- **Only measuring the average:** a few 1.2 s gaps ruin the feel even if the mean looks good.
- **Stacking timers:** a framework delay on top of a smart endpointer adds latency and overrides it.
- **Same patience throughout the call:** be more patient while collecting numbers and emails, then go back to fast.
- **Ignoring false barge-ins:** echo, coughs and other voices make the agent cut itself off.
- **Saving the full reply after an interruption:** keep only what the caller actually heard.

## Quick recap

- Endpointing decides "the caller is done". Too early cuts people off; too late leaves dead air.
- It happens **before** everything else, so its delay adds straight to response time. Track p95, not just the average.
- Approaches range from push-to-talk to silence timers, audio models, text models and hybrids.
- Hybrid: a short `min_silence` triggers a check on words and tone, and `max_silence` is the hard ceiling.
- Numbers, emails, names and thinking pauses are where silence timers fail. Raise patience while collecting them.
- Turn **start** detection drives barge-in. Filter out echo, coughs and other voices.
- One component should own the decision. Measure false cut-offs, latency tail and entity errors.
