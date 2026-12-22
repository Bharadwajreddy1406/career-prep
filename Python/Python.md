---
tags:
  - python
  - hub
type: hub
---

# Python

This is the home page for everything I learn about Python. It covers language concepts and the tools I use to set up Python projects.

## How this folder is organised

- **Concepts** has one note per language idea, with small code examples.
- **Tooling** has notes on package managers, environments, and other project tools.

## Concepts

- [[Decorators]]: how to wrap a function to add behaviour. It builds up to a tracing decorator that records start, end, duration, and errors, plus an async version for coroutines.
- [[Async IO]]: how the `asyncio` event loop runs many waiting tasks on one thread, with `gather` and blocking examples. It compares asyncio with Go's goroutines and channels, OS threads, and actors, and ends with the best resources for learning the event loop in depth.

## Tooling

- [[uv - Python Package Manager]]: a cheat sheet for using `uv` instead of `pip`, `venv`, and `pyenv`, with real command output and common mistakes.

## Python in other notes

These notes use Python, but they belong to another topic.

- [[Deep Agents - Human in the Loop]]: pausing a LangChain agent for human approval.
- [[Internet Search Quickstart]]: a small Deep Agent with web search.
- [[Observability]]: tracing, which uses the decorators above.
- [[Go]]: the Go notes, for comparing with Python's concurrency.

## Adding a new note

1. Put language ideas in `Concepts`, such as generators, context managers, or type hints. Put project tools in `Tooling`, such as pytest or Ruff. Create a new subfolder only when a topic has several notes.
2. Name the file after the idea. File names must be unique across the whole vault.
3. Start the note with the frontmatter below, and add a link to it on this page with a one-line summary.

```yaml
---
tags:
  - python
  - python/<topic>
type: concept   # or note, for tooling
---
```
