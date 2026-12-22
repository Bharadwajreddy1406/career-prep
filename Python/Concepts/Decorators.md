---
tags:
  - python
  - python/decorators
  - observability
type: concept
---

# Decorators

A **decorator** wraps a function to add behaviour, such as logging or tracing, without changing the function itself. You use it by writing `@name` above a function.

---

## 1. Functions are values

In Python you can pass a function into another function, just like a number or a string.

```python
def greet(name):
    return f"Hello, {name}"


def call_function(fn):
    return fn("Alice")


print(call_function(greet))
```

**Output:**

```
Hello, Alice
```

We pass `greet`, not `greet()`. `greet` is the function itself; `greet()` would call it.

---

## 2. Your first decorator

Goal: print a line when a function starts and when it ends.

```python
from functools import wraps


def trace(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        print(f"Starting {fn.__name__}")
        result = fn(*args, **kwargs)
        print(f"Finished {fn.__name__}")
        return result

    return wrapper


@trace
def calculate_total(price, quantity):
    return price * quantity


print(calculate_total(10, 3))
```

**Output:**

```
Starting calculate_total
Finished calculate_total
30
```

| Piece | What it does |
| --- | --- |
| `fn` | The original function |
| `wrapper` | The new function that callers actually run |
| `*args, **kwargs` | Passes on whatever arguments the caller gave (positional and named) |
| `return result` | Keeps the original return value |
| `@wraps(fn)` | Copies the original function's name and docstring onto `wrapper` |

---

## 3. What `@trace` really means

`@trace` is just a shortcut. These two are the same:

```python
@trace
def calculate_total(price, quantity):
    return price * quantity
```

```python
def calculate_total(price, quantity):
    return price * quantity


calculate_total = trace(calculate_total)   # same as writing @trace above the def
print(calculate_total(10, 3))
```

**Output:**

```
Starting calculate_total
Finished calculate_total
30
```

After decorating, calling `calculate_total()` runs `wrapper()`, and `wrapper()` calls the original function.

---

## 4. Why `@wraps` matters

Without `@wraps`, the function loses its name and docstring (the text in `"""..."""`). Logs and debuggers then show `wrapper`.

```python
from functools import wraps


def no_wraps(fn):
    def wrapper(*args, **kwargs):
        return fn(*args, **kwargs)
    return wrapper


def with_wraps(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        return fn(*args, **kwargs)
    return wrapper


@no_wraps
def add(a, b):
    """Add two numbers."""
    return a + b


@with_wraps
def subtract(a, b):
    """Subtract b from a."""
    return a - b


print(add.__name__, add.__doc__)
print(subtract.__name__, subtract.__doc__)
```

**Output:**

```
wrapper None
subtract Subtract b from a.
```

---

## 5. A tracing decorator (timing + errors)

Real tracing needs a start time, an end time, the outcome, and the error type.

```python
from functools import wraps
from time import perf_counter


def trace(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        started = perf_counter()
        status = "finished"
        print(f"START {fn.__name__}")
        try:
            return fn(*args, **kwargs)
        except BaseException as error:
            status = "error"
            print(f"ERROR {type(error).__name__}")
            raise
        finally:
            duration = perf_counter() - started
            print(f"END {fn.__name__} status={status} duration={duration:.3f}s")

    return wrapper


@trace
def divide(a, b):
    return a / b


print(divide(10, 2))
try:
    divide(1, 0)
except ZeroDivisionError:
    print("caller still got ZeroDivisionError")
```

**Output:**

```
START divide
END divide status=finished duration=0.000s
5.0
START divide
ERROR ZeroDivisionError
END divide status=error duration=0.000s
caller still got ZeroDivisionError
```

- **`perf_counter()`** is a precise clock for measuring how long something takes.
- **`raise`** (with nothing after it) re-raises the same error. The decorator *observes* the failure; the caller still gets it.
- **`finally`** runs whether the function returns or raises, so it is the right place to end the trace.

---

## 6. Async functions need an async wrapper

An **async function** (`async def`) does not run when you call it. Calling it only creates a **coroutine**: a paused task that runs when someone `await`s it. See [[Async IO]].

So a normal wrapper that does `result = fn(*args, **kwargs)` measures only how long it takes to *create* the coroutine, not to run it. The fix is an `async` wrapper that `await`s the function.

```python
import asyncio
from functools import wraps
from time import perf_counter


def trace(fn):                      # the sync wrapper, used on an async function
    @wraps(fn)
    def wrapper(*args, **kwargs):
        started = perf_counter()
        result = fn(*args, **kwargs)    # only creates the coroutine
        print(f"sync trace:  {fn.__name__} took {perf_counter() - started:.3f}s")
        return result
    return wrapper


def trace_async(fn):
    @wraps(fn)
    async def wrapper(*args, **kwargs):
        started = perf_counter()
        try:
            return await fn(*args, **kwargs)
        finally:
            print(f"async trace: {fn.__name__} took {perf_counter() - started:.3f}s")
    return wrapper


class FakeAgent:                    # stands in for a real agent, e.g. a Strands Agent
    async def invoke_async(self, prompt):
        await asyncio.sleep(0.5)    # pretend the model takes 0.5 s
        return f"answer to {prompt!r}"


agent = FakeAgent()


@trace
async def wrong(prompt):
    return await agent.invoke_async(prompt)


@trace_async
async def execute_agent(prompt):
    return await agent.invoke_async(prompt)


async def main():
    await wrong("hi")
    print(await execute_agent("hi"))


asyncio.run(main())
```

**Output:**

```
sync trace:  wrong took 0.000s
async trace: execute_agent took 0.501s
answer to 'hi'
```

The sync wrapper reports 0 seconds even though the agent took half a second. The async wrapper measures the real time.

---

## Common mistakes

- **Forgetting `return result`.** The decorated function then always returns `None`.
- **Leaving out `@wraps(fn)`.** Logs and tracebacks show `wrapper` instead of the real name.
- **Catching the error and not re-raising it.** The caller never learns the call failed.
- **Using a sync wrapper on an `async def`.** It times coroutine creation (about 0 s), not the real work.
- **Writing `@trace()` when `trace` takes no arguments.** That calls `trace` with nothing and fails. Use `@trace`.
- **Passing `greet()` instead of `greet`.** That passes the result, not the function.

## Quick recap

- A decorator is a function that takes a function and returns a new one (`wrapper`).
- `@trace` above a `def` means `f = trace(f)`.
- Always use `*args, **kwargs`, `return result` and `@wraps(fn)`.
- For tracing: start the timer, `try` / `except` + `raise`, and finish in `finally`.
- Async functions need an `async def wrapper` that `await`s the function.
