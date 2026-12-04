---
tags:
  - ai-agents
  - ai-agents/copilot
  - hub
type: hub
---

# VS Code Copilot

These notes capture how GitHub Copilot's agent mode in VS Code is built. They are a reference for writing system prompts, tool definitions, and sub-agents of my own.

Back to [[AI Agents]].

## Captured material

- [[Copilot Agent System Prompt]]: the full system prompt that Copilot sends for one agent turn.
- [[Copilot Tool Definitions]]: the JSON schema of every tool Copilot can call, such as `create_file` and `run_in_terminal`.

## Built-in agents

- [[Copilot Ask Agent]]: answers questions and never changes files.
- [[Copilot Plan Agent]]: researches a task and writes a step-by-step plan. It can call the Explore agent.
- [[Copilot Explore Agent]]: a fast, read-only sub-agent for searching the codebase.
