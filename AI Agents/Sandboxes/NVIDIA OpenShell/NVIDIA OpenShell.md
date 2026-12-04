---
tags:
  - ai-agents
  - ai-agents/openshell
  - hub
type: hub
---

# NVIDIA OpenShell

OpenShell runs AI agents inside sandbox containers. A gateway creates the sandboxes and applies their policies. A supervisor inside each sandbox enforces those policies. I ran it locally with Docker.

Back to [[AI Agents]]. This sandbox is used in [[OpenShell Deep Agents PoC]].

## My notes

- [[OpenShell - Quick Start]]: the `docker run` command for the gateway, and why I changed it from the one in the official docs.
- [[OpenShell - Local Setup Log]]: every step and command I used to get the gateway and a sandbox working on port 9090. Read this first if the setup breaks again.
- [[OpenShell - Environment Details]]: the gateway image name and the prerequisites for the Docker driver.
- [[OpenShell - Code Examples]]: empty for now.

## Resources

- [[OpenShell - Sources]]: links to the official documentation, with short notes on the supervisor, compute drivers, installation, and Kubernetes.
