## Concepts and conclusions Here.


### feel free to read 😎

---

## What is in this vault

This is my personal Obsidian vault. It holds what I learn, what I practise, and the resources I want to come back to. Most main folders have a hub note that links to everything inside it. The table below names each one. Start from the hub when you want to revise a topic.

| Folder | Hub note | What it holds |
| --- | --- | --- |
| `AI Agents` | `AI Agents.md` | Agent projects, frameworks, sandboxes, and studies of other agents. |
| `Java` | `Java.md` | Java concepts, coding problems solved in Java, and college quiz PDFs. |
| `Python` | `Python.md` | Python concepts, such as decorators and asyncio, and Python tooling, such as `uv`. |
| `Leetcode` | `LEETCODE 🤖.md` | LeetCode problems and topic notes. |
| `Go Lang` | `Go.md` | Notes from learning Go. |
| `Concepts and Resources` | `Concepts on Everything.md` | General concepts, such as human-in-the-loop and LLM rate limits. |
| `OTEL Tracing Observability` | `Observability.md` | Notes on OpenTelemetry tracing. |
| `Setting Up Nginx, Certbot in Ec2` | `Setting Up Nginx, Certbot in Ec2.md` | A runbook and concepts for serving apps behind nginx with HTTPS on EC2. |
| `shared_Images` | (none) | Images used by notes across the vault. |

## Rules for adding notes

These rules apply to anyone who adds notes here, including AI agents working from other projects.

1. **Find the right hub first.** Put the note in the folder of the closest hub. If no folder fits, create a new folder. Give it a hub note with the same name as the folder, and add the folder to the table above.
2. **Give every file a unique, descriptive name.** Obsidian links notes by file name, so two files must never share a name. Name a note after its idea, for example `Checked vs Unchecked Exceptions.md`, not `Q1.md`. Prefix a generic name with its topic, for example `OpenShell - Sources.md`.
3. **Keep your writing apart from collected links.** Notes you write go in the topic folder. Lists of links and reading material go in a `Resources` subfolder inside that topic.
4. **Start every note with frontmatter.** Use one broad tag, one narrower tag, and a type:

   ```yaml
   ---
   tags:
     - java
     - java/collections
   type: concept   # hub, concept, problem, note, resource, log, prompt, or project
   ---
   ```

5. **Link the new note from its hub,** with a one-line summary in plain English.
6. **Put images in `shared_Images`,** and embed them with a standard Markdown link and a relative path, such as `![Alt text](../shared_Images/name.svg)`, so they show on GitHub too. Animated diagrams are live SVGs (see `.claude/skills/live-diagrams`); everything uses the Manrope font.
7. **Never store secrets.** API keys, tokens, and passwords must not go into any note, because this vault is pushed to GitHub.
8. **Move or rename files inside Obsidian when you can.** Obsidian updates the links for you. If you move files from a terminal or a script, update every `[[link]]` to them by hand.
