---
tags:
  - ai-agents
  - ai-agents/voice
type: note
---

# Report - What Makes a Good Voice Agent (Builder Survey)

[[0_Voice to Voice Agents - Index|← Index]]

**Source:** AssemblyAI's "Voice agent report", a survey of **455 people building voice agents**, run in Q4 2025 and Q1 2026. It's a vendor report, so its advice leans toward "buy good speech infrastructure". Link in [[1_Voice Agents - Sources|Sources]].

## What it's about

What the people who actually build voice agents say: how far along they are, what annoys their users, what breaks, what they prioritise, and how they measure success.

**Main message:** the teams that win aren't the ones with the biggest budget or newest model. They fixed the basic experience first: the caller is heard correctly the first time and is never made to repeat themselves.

---

## Who answered

| Group | Share |
| --- | --- |
| Hands-on building experience | 70% |
| Actively building (not just evaluating) | 87.5% |
| Director level or above | 38% |
| Engineering / technical leads | 30% |
| Managers | 22% |
| Individual contributors | 10% |

Industries: mostly technology and software, plus healthcare, automotive, financial services, telecom, energy and retail (no shares given).

---

## 1. Most respondents are already building

| Stage | Share |
| --- | --- |
| Built and shipped their own agent | 40% |
| Built, or tried to build | 30% |
| Shipped a third-party agent | 17.5% |
| Evaluated options | 7.5% |
| Research only | 5% |

**Worked check:** 40 + 30 + 17.5 = **87.5% building**, and 7.5 + 5 = **12.5% not building** (the report rounds it to 13%).

Market context the report quotes from other sources:
- Voice AI funding grew **8x in 2024**, to about **$2.1B**.
- Voice agent market: **$2.4B in 2024**, growing about **34.8% a year**.
- **22%** of a recent Y Combinator batch build with voice.

---

## 2. The experience gap: what users hate

**95%** of respondents have been frustrated by a voice agent themselves. **32.5%** say their users still prefer a human.

| User complaint | Share |
| --- | --- |
| **Having to repeat themselves** (the #1 barrier) | 55% |
| The agent cuts in mid-sentence | 47.5% |
| Misheard words | 45% |
| Background noise problems | 40% |
| Robotic, unnatural voice | 37.5% |
| Long pauses | 35% |
| Doesn't understand context | 30% |
| Struggles with accents or dialects | 27.5% |

**How to read it:** the top three complaints are all about **listening**, not about how clever the LLM is.
- Repeating yourself and misheard words both mean STT accuracy.
- Being cut off means turn detection. The agent has to tell a breath, a thinking pause, background noise and an "uh-huh" apart from a real end of turn. See the turn-taking section of [[2_Cascaded Voice Pipeline|Cascaded Voice Pipeline]].

**What frustration costs** (the report gives no numbers here):
- Customers leave.
- More calls get handed to humans, which wipes out the savings.
- The brand looks bad, and revenue is lost.

---

## 3. The confidence trap

**82.5%** feel confident building voice agents, yet **75%** still hit reliability problems.

| Top building challenge | Share |
| --- | --- |
| Accuracy and misunderstandings | 52.5% |
| Integrating with existing systems | 45% |
| High costs | 42.5% |

| More hurdles | Share |
| --- | --- |
| Security and compliance (voice carries personal data; HIPAA, SOC 2) | 62.5% |
| Reliability and uptime | 27.5% |
| Skills gaps (voice UX, conversational design, speech ML) | 25% |

Main points:
- **Benchmarks flatter you.** The report says real-world word error rate is often **2 to 3 times worse** than on clean benchmark audio. What matters most is getting the **critical tokens** right: names, emails, addresses and domain terms.
- **A chain fails as a whole.** If STT, the LLM or TTS goes down, the whole agent is down. Reliability is the product of all three stages.
- **Solve problems together, not one by one.** Fixing accuracy, then integration, then cost doesn't work, because each one affects the others.

Rough cost ranges the report gives:

| Item | Cost |
| --- | --- |
| Basic MVP | $40K to $100K+ |
| System integration | $1K to $50K |
| Training | $500 to $2K |
| Compliance add-ons | not given |

---

## 4. What the winning teams do differently

### What they prioritise

| Requirement | Share calling it critical |
| --- | --- |
| Speech-to-text accuracy | 76% |
| Understanding the conversation | 74% |
| Low latency | 74% |
| Integration | 70% |
| Handling background noise | 66% |
| Natural voice | 66% |
| Accent and dialect support | 62% |
| Low cost | 62% |

Cost comes **last** (tied with accents). Quality comes first, because poor accuracy costs more later in escalations.

### How they build

| Approach | Share | Why |
| --- | --- | --- |
| **Hybrid**: vendor parts for the hard basics + own logic | 44% | Fully custom was too slow, vendor-only too limiting |
| Third-party platform | 30% | Speed to market |
| Fully in-house | 22.5% | Maximum control |
| Still evaluating | 3.5% | |

**The idea behind hybrid:** buy the parts that are hard and the same for everyone (STT, TTS, turn detection). Build the parts that make your product different (business logic, flows, integrations).

### What they measure

| Metric | Share tracking it |
| --- | --- |
| Accuracy target above 95% | 47.5% |
| First call resolution | 40% |
| CSAT / NPS improvement | 37.5% |
| Latency targets | 35% |
| Containment rate | 32.5% |
| Cost per interaction | 30% |
| Shorter handling time | 27.5% |

Terms:
- **First call resolution:** the problem is solved on the first call, with no call-back.
- **Containment rate:** the share of calls the agent finishes without handing over to a human.
- **CSAT / NPS:** customer satisfaction scores from surveys.
- **Handling time:** how long one call takes from start to finish.

**92.5%** measure ROI by cost savings or customer satisfaction.

**Teams that find ROI:**
- invest in accuracy first
- track several metrics
- balance cost against experience
- show improvement within **60 to 90 days**

**Teams that struggle:**
- launch without clear success criteria
- optimise only for cost
- track vanity metrics
- cut costs before accuracy is solved

---

## 5. What's next

- Most respondents call voice agents "critical" or "a game-changer", with mainstream adoption **2 to 5 years** away.
- One builder's view: table stakes in **12 to 24 months**, and the main interface to their product in **3 to 5 years**.
- The themes builders mention:
  - standing out from competitors
  - voice as the main interface
  - automating repetitive calls
  - accessibility, including for people who can't easily read or type

---

## The report's checklist for a good agent

| Foundation | What it means |
| --- | --- |
| **Technical** | Accurate STT, low latency, noise handling. Needed, but not enough on its own. |
| **User experience** (where most fail) | Never make people repeat themselves, get turn-taking right, understand intent and not just words, remember context, use a fitting tone. |
| **Organisational** | Measure both cost and satisfaction, tackle accuracy, integration and cost together, set realistic expectations. |

**Bottom line:** a good voice agent is one people *want* to use.

Builders' own short definition of "good":
- follows its prompt
- knows when the caller has finished their thought
- moves between steps reliably
- pronounces words correctly
- starts speaking fast (low time to first audio)

---

## What to watch out for

- **Vendor bias.** The publisher sells STT and TTS. "Accuracy first" and "hybrid with vendor infrastructure" are both its sales pitch. A partner helped distribute the survey, so respondents may lean toward people close to vendors.
- **Small, self-selected sample.**
  - 455 people gives a margin of error of about **±4.6 points**: 1.96 × √(0.25 / 455) = 0.046.
  - So 76% vs 74%, or 66% vs 62%, are not real differences.
- **No questions or method published.** We don't know the wording, or whether a person could pick several answers. That's likely, because the shares add up to more than 100%.
- **Market date mismatch.** The report gives $47.5B for both "2032" and "2034". Check: $2.4B × 1.348¹⁰ = **$47.5B in 2034**, but × 1.348⁸ = **$26.2B in 2032**. So 2034 is the year that fits.
- **Unsupported numbers.**
  - The summary's "50% measure ROI mainly by cost savings" doesn't appear anywhere in the body.
  - "Real-world WER is 2 to 3 times worse", the cost ranges and the 60 to 90 days have no source.
- **No latency numbers.** For milliseconds, see [[1_Voice Agent Latency Metrics|Voice Agent Latency Metrics]].

## How it compares with the other sources

| Topic | This report | Other notes |
| --- | --- | --- |
| Biggest problem | Listening: repeats, mishearing, being cut off | [[1_Paper - Building Realtime Voice Agents from Scratch\|The paper]] focuses on latency instead |
| Turn-taking | 47.5% say agents cut in | Endpointing and barge-in in [[2_Cascaded Voice Pipeline\|Cascaded Voice Pipeline]] |
| Build approach | Hybrid is most common (44%) | Same "buy the basics, own the logic" idea as [[3_Voice Agent Architecture Patterns\|Architecture Patterns]] |
| Accuracy | Critical tokens beat average WER | Word errors vs entity errors in [[1_Voice Agent Latency Metrics\|Latency Metrics]] |

## Quick recap

- 455 builders; **87.5% are already building**, and 40% have shipped their own agent.
- The #1 user complaint is **having to repeat themselves (55%)**, followed by being cut off (47.5%) and misheard words (45%). All three are listening problems.
- 82.5% feel confident, but 75% hit reliability walls. Accuracy (52.5%) and compliance (62.5%) are the big hurdles.
- Teams rank **STT accuracy first (76%)** and **cost last (62%)**.
- **Hybrid (44%)** is the most common way to build: buy the hard basics, build what makes you different.
- Measure several things (accuracy, first call resolution, CSAT, containment), not only cost.
- It's a vendor survey with about ±4.6-point error, so read small gaps as ties.
