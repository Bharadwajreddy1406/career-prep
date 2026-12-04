---
tags:
  - ai-agents
  - ai-agents/deep-agents
  - hub
type: hub
---

# LangChain Deep Agents

Deep Agents is LangChain's agent harness. It gives an agent a to-do list for planning, sub-agents for separate tasks, a file system for context, and human approval for risky tool calls.

Back to [[AI Agents]]. This framework is used in [[OpenShell Deep Agents PoC]].

## My notes

- [[Deep Agents - Human in the Loop]]: how to pause the agent and ask a person to approve, edit, or reject a tool call. A checkpointer is required.
- [[Deep Agents - Models and Evaluations]]: which models are tested, provider profiles, and choosing a model at runtime.
- [[Deep Agents - Code Snippets]]: empty for now. Add reusable snippets here.

## Example: internet search agent

- [[Internet Search Quickstart]]: a small agent that uses the provider's built-in web search tool.
- [[Internet Search System Prompt]]: the extra system prompt I gave that agent.

## Built-in tool prompts

These are the prompts that Deep Agents gives the model for its own built-in tools. They are useful when writing tool descriptions of your own.

- [[Task Tool Prompt (Subagents)]]: tells the model when and how to start a sub-agent.
- [[Write Todos Tool Prompt]]: tells the model when and how to keep a to-do list.

## Resources

- [[Deep Agents - Sources]]: the official documentation, grouped by feature, plus useful articles.
- [[Deep Agents - Docs for Writing Code]]: the documentation pages I need open while writing code, such as tools, backends, and context offloading.
- [[Deep Agents - Production Resources]]: deploying Deep Agents, multi-tenancy, and managed alternatives.
- [[Context Engineering Problems]]: context rot, and how to keep an agent focused on long tasks.
- Official examples: https://github.com/langchain-ai/deepagents/tree/main/examples
