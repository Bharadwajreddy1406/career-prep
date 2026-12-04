---
tags:
  - ai-agents
  - ai-agents/project
type: project
---

# OpenShell Deep Agents PoC

The goal of this proof of concept is to run a LangChain Deep Agent inside an NVIDIA OpenShell sandbox. OpenShell provides the isolated environment and the security policies. Deep Agents provides the agent itself.

Back to [[AI Agents]].

## The two parts

- [[NVIDIA OpenShell]]: how I set up the gateway locally, and the problems I fixed along the way.
- [[LangChain Deep Agents]]: the framework, its built-in tools, and the internet search example.

## Status

- The OpenShell gateway runs locally on port 9090, and a sandbox named `deepagent-sandbox` starts correctly. The full steps are in [[OpenShell - Local Setup Log]].
- There are no notes yet on running the Deep Agent inside the sandbox. Add them here when that step is done.
