---
tags:
  - python
  - python/uv
type: note
---

# uv - Python Package Manager

**uv** is a fast tool from Astral that manages Python versions, virtual environments and packages for a project. One tool replaces:

- `pip` and `pip-tools`
- `virtualenv` and `venv`
- `pyenv` (partly) and `pipx` (partly)
- even parts of `poetry`

**The big idea:** don't use it as a faster `pip` (`uv pip install requests`). That works, but it skips uv's project features. Use `uv add`, `uv sync` and `uv run`, so your dependency files stay correct by themselves.

---

## Key terms

| Term | Meaning |
| --- | --- |
| **Virtual environment** (`.venv`) | A private folder of packages for one project, so projects don't clash. |
| **`pyproject.toml`** | The project's settings file. It lists the dependencies you asked for. |
| **Lock file** (`uv.lock`) | The exact version of *every* package, including dependencies of dependencies. Commit it so everyone gets the same versions. |
| **Dependency** | A package your code needs, such as `requests`. |
| **Dev dependency** | Needed only while developing, such as `pytest` or `ruff`. |

---

## 1. Python versions

```bash
uv python install 3.12        # download and install a Python version
uv python list                # show installed and downloadable versions
uv python pin 3.12            # use 3.12 in this project
```

**Output of `uv python pin 3.12`:**

```
Pinned `.python-version` to `3.12`
```

It writes a `.python-version` file, the same idea as pyenv.

---

## 2. Create a project

```bash
uv init my_project            # or `uv init` inside an existing folder
```

**Output:**

```
Initialized project `my_project` at `/home/you/my_project`
```

**Files created:**

```
.git/
.gitignore
.python-version
main.py
pyproject.toml
README.md
```

A plain `uv init` makes an **app** with `main.py`. For a `src/` layout, use `uv init --lib` (a library) or `uv init --package` (an installable app).

---

## 3. Virtual environments

You rarely need these, because `uv run` and `uv sync` create `.venv` for you.

```bash
uv venv                       # create .venv
uv venv --python 3.12         # with a specific Python
source .venv/bin/activate     # Linux / macOS
.venv\Scripts\activate        # Windows (PowerShell)
```

---

## 4. Add and remove packages

```bash
uv add requests                       # one package
uv add fastapi sqlalchemy openai      # several
uv add --dev pytest ruff mypy         # dev only (same as --group dev)
uv add --group ai openai              # a named group
uv sync --group ai                    # install that group too
uv remove requests
```

`uv add` does three things: it installs the package, adds it to `pyproject.toml`, and updates `uv.lock`. You no longer edit `requirements.txt` by hand.

**Output of `uv add requests`:**

```
Resolved 6 packages in 411ms
Installed 5 packages in 13ms
 + certifi==2026.11.20
 + charset-normalizer==3.5.3
 + idna==3.22
 + requests==2.34.2
 + urllib3==2.8.1
```

**From other places:**

```bash
uv add -r requirements.txt                                  # import an old requirements file
uv add git+https://github.com/astral-sh/ruff                # from Git
uv add git+https://github.com/encode/httpx --branch master  # a specific branch (also --tag, --rev)
uv add --editable ./libs/common                             # a local package, editable
```

**Editable** means code changes in that folder take effect without reinstalling. It's the uv version of `pip install -e`. Your *own* project, if it's a package (`--lib` / `--package`), is installed editable by `uv sync` automatically.

---

## 5. Sync and lock

```bash
uv sync                       # install exactly what uv.lock says
uv sync --locked              # CI: fail if uv.lock is out of date with pyproject.toml
uv sync --frozen              # install from uv.lock as is, without checking it
uv lock                       # (re)create uv.lock
uv lock --upgrade             # upgrade everything within your version limits
uv lock --upgrade-package openai   # upgrade one package
```

`uv sync` replaces `pip install -r requirements.txt`.

**Upgrade one package and install it:**

```bash
uv add openai --upgrade-package openai
```

---

## 6. Run things

```bash
uv run app.py                 # run a script
uv run -m mypackage           # run a module
uv run pytest                 # run a tool from the project
uv run ruff check .
uv run --python 3.13 app.py   # try another Python, no switching
```

`uv run` picks the right Python, makes sure `.venv` matches the lock file (installing anything missing), and runs the command. You don't need to activate anything.

**Example:** in a fresh `uv init` project:

```bash
uv run main.py
```

```
Hello from my_project!
```

---

## 7. One-off and installed tools

```bash
uvx black .                   # run a tool once, in a temporary environment
uvx ruff --version
uvx --from httpie http --version   # when the command name differs from the package name
uvx cookiecutter
uv tool install ruff          # install a CLI tool permanently (like pipx)
uv tool upgrade ruff
uv tool list
uv tool uninstall ruff
```

**Output of `uvx --from httpie http --version`:**

```
3.2.4
```

---

## 8. Export to requirements.txt

For tools or people who still want `requirements.txt`:

```bash
uv export > requirements.txt
uv export --no-hashes > requirements.txt
```

**Output (start of file):**

```
# This file was autogenerated by uv via the following command:
#    uv export --no-hashes
certifi==2026.11.20
    # via requests
```

---

## 9. See the dependency tree

```bash
uv tree
```

**Output:**

```
demo v0.1.0
├── requests v2.34.2
│   ├── certifi v2026.11.20
│   ├── charset-normalizer v3.5.3
│   ├── idna v3.22
│   └── urllib3 v2.8.1
└── pytest v9.2.0 (group: dev)
    ├── iniconfig v2.3.1
    ├── packaging v26.4
    ├── pluggy v1.7.0
    └── pygments v2.21.0
```

---

## 10. Scripts with their own dependencies

A single script can list its own packages in a comment block. `uv run` installs them in a temporary environment, with no project and no `.venv`. This is great for automation scripts.

```python
# /// script
# dependencies = [
#     "requests",
# ]
# ///
import requests

print(requests.__name__, "is available")
```

```bash
uv run fetch.py
```

**Output:**

```
requests is available
```

Add a package to a script's block with `uv add --script fetch.py rich`.

---

## 11. Workspaces (monorepos)

A **workspace** is several related packages in one repo that share one lock file and can import each other, like Cargo (Rust) or npm workspaces.

```
repo/
├── pyproject.toml
├── apps/
│   ├── api/
│   └── worker/
└── libs/
    ├── common/
    └── ai/
```

In the root `pyproject.toml`:

```toml
[tool.uv.workspace]
members = ["apps/*", "libs/*"]
```

---

## 12. Cache and environment variables

```bash
uv cache dir                  # where downloads are cached, e.g. /home/you/.cache/uv
uv cache clean                # delete the cache
```

| Variable | What it does |
| --- | --- |
| `UV_CACHE_DIR=~/.cache/uv` | Change the cache location |
| `UV_OFFLINE=1` | Never use the network |
| `UV_INDEX_URL=https://...` | Use a package mirror. Newer uv prefers `UV_DEFAULT_INDEX`. |

---

## 13. Workflows

**Everyday project:**

```bash
uv init
uv add fastapi sqlalchemy openai
uv add --dev pytest ruff mypy
uv run uvicorn app:app --reload
uv run pytest
uv run ruff check .
uv lock
git add pyproject.toml uv.lock
```

**CI/CD** (fast, repeatable):

```bash
uv sync --locked
uv run pytest
uv run ruff check .
uv run mypy
```

**AI/ML project** (LangGraph, Deep Agents, OpenAI SDKs):

```bash
uv init
uv python pin 3.12
uv add openai langchain langgraph fastapi uvicorn pydantic-settings
uv add --dev pytest ruff mypy ipykernel
uv sync
uv run python main.py
```

**What to commit:** `pyproject.toml`, `uv.lock` and `.python-version`. **Never commit** `.venv`. A teammate then just runs `uv sync`.

---

## Old tool → uv

| Old | uv |
| --- | --- |
| `pip install` | `uv add` |
| `pip install -r requirements.txt` | `uv sync` |
| `virtualenv` / `python -m venv` | `uv venv` (or let `uv run` do it) |
| `pip freeze` | `uv export` |
| `pip-tools` | `uv lock` |
| `pipx` | `uv tool` / `uvx` |
| `pyenv` | `uv python` |
| `python script.py` | `uv run script.py` |
| `pip install -e .` | automatic for packaged projects; `uv add --editable <path>` for others |

---

## Common mistakes

- **Using `uv pip install` in a uv project.** It installs the package but doesn't record it in `pyproject.toml` or `uv.lock`. Use `uv add`.
- **Writing `uv add openai@latest`.** That is not valid: uv treats `latest` as a local path and fails. Use `uv add openai --upgrade-package openai` or `uv lock --upgrade-package openai`.
- **Not committing `uv.lock`.** Teammates and CI then get different versions.
- **Another project's venv still active.** uv warns `VIRTUAL_ENV=... does not match the project environment path .venv and will be ignored`. Run `deactivate`, or just ignore the warning, since `uv run` uses the project's `.venv` anyway.
- **Expecting `src/` from a plain `uv init`.** You get `main.py`. Use `--lib` or `--package` for a `src/` layout.
- **`uvx http` for httpie.** The package is `httpie`, so use `uvx --from httpie http`.
- **Using `--frozen` in CI when you mean `--locked`.** `--frozen` won't notice a stale lock file; `--locked` fails loudly.

## Quick recap

- `uv init` → `uv add` → `uv run`. That is the whole daily loop.
- `uv add` updates `pyproject.toml` and `uv.lock` for you. Commit both.
- `uv sync` installs exactly the lock file. In CI, use `uv sync --locked`.
- `uv python pin 3.12` fixes the Python version for everyone.
- `uvx tool` runs a CLI tool once. `uv tool install` keeps it.
- Scripts can carry their own dependencies in a `# /// script` block.
