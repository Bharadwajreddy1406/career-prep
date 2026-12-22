---
tags:
  - ai-agents
  - hub
type: hub
---

# AI Agents

This is the home page for my work on AI agents. It covers my own projects and proofs of concept, the frameworks I have tried, the sandboxes I ran agents in, and what I learned by studying other agents' prompts and tools.

## How this folder is organised

| Folder | What goes in it |
| --- | --- |
| `Projects` | My own designs and proofs of concept. Each project gets one note or canvas. |
| `Frameworks` | One folder per agent framework, such as LangChain Deep Agents or AWS Strands. |
| `Sandboxes` | Tools that run agents in an isolated environment, such as NVIDIA OpenShell. |
| `Agent Harnesses` | Notes on how existing coding agents are built: their system prompts, tools, and sub-agents. |
| `Resources` | Links that apply to agents in general, not to one framework. |

Inside each topic folder, my own notes sit at the top level. Link collections and reading lists go into a `Resources` subfolder. This keeps what I wrote apart from what I collected.

## Projects

- [[Helix Architecture v1.canvas]]: a multi-agent design with a main agent and three specialist agents for data, knowledge, and visualization.
- [[OpenShell Deep Agents PoC]]: running a LangChain Deep Agent inside an NVIDIA OpenShell sandbox.

## Frameworks

- [[LangChain Deep Agents]]: LangChain's agent harness, with planning, sub-agents, a file system, and human approval.
- [[AWS Strands]]: AWS's open-source agent SDK, which I used from TypeScript.

## Sandboxes

- [[NVIDIA OpenShell]]: a gateway that runs agents inside policy-controlled sandbox containers.

## Voice agents

- [[0_Voice to Voice Agents - Index|Voice to Voice Agents]]: agents you talk to: the types of speech-to-speech systems, how the STT → LLM → TTS pipeline streams, latency metrics, and notes on the Salesforce paper and AssemblyAI's guide.

## Agent harnesses

- [[VS Code Copilot]]: the system prompt, tool definitions, and built-in Ask, Plan, and Explore agents used by GitHub Copilot in VS Code.

## Python

Python notes that are not specific to agents, such as decorators, asyncio, and `uv`, are in [[Python]].

## General resources

- [[Agent Memory and Prompt Optimization Tools]]: mem0, Zep, and DSPy.
- [[Agent Orchestration Articles]]: articles on orchestrating many agents in an enterprise setting.

Related notes outside this folder: [[HITL]] and [[Interrupts]] in Concepts and Resources.

## Adding new material

1. **A new framework or sandbox.** Create a folder under `Frameworks` or `Sandboxes`. Add a hub note with the same name as the folder, and link that hub from this page.
2. **A new note in an existing topic.** Put it in the topic folder. If its name would be generic, such as "Sources" or "Quick Start", prefix it with the topic, for example `OpenShell - Quick Start.md`. File names must be unique across the whole vault.
3. **A list of links.** Put it in the topic's `Resources` subfolder. If it is not tied to one topic, put it in `AI Agents/Resources`.
4. **Frontmatter.** Start every note with the block below, then link it from the nearest hub note.

```yaml
---
tags:
  - ai-agents
  - ai-agents/<topic>
type: note   # one of: hub, note, resource, log, prompt, project
---
```
