---
tags:
  - python
  - python/asyncio
  - concurrency
type: concept
---

# Async IO

**asyncio** is Python's built-in library for running many waiting tasks (network calls, file reads, timers) at the same time on **one thread**. This note covers how it works, then asks whether other languages work the same way. The short answer is no.

---

## 1. Key terms

| Term | Meaning |
| --- | --- |
| **Concurrency** | Many tasks *in progress* at once, taking turns. |
| **Parallelism** | Many tasks *running* at the same instant, on different CPU cores. |
| **Coroutine** | A function defined with `async def`. Calling it gives a paused task; it runs when awaited. |
| **`await`** | "Pause me here until this is done, and let other tasks run meanwhile." |
| **Event loop** | The scheduler that runs coroutines and switches between them at each `await`. |
| **I/O-bound** | The work is mostly *waiting* (network, disk), not computing. asyncio shines here. |

---

## 2. Example: waiting together

Two tasks that each wait 1 second. First one after the other, then together with `asyncio.gather` (run several coroutines at once and collect their results).

```python
import asyncio
import time


async def fetch(name, seconds):
    print(f"start {name}")
    await asyncio.sleep(seconds)        # waiting for I/O: other tasks can run
    print(f"done  {name}")
    return name


async def main():
    started = time.perf_counter()
    await fetch("A", 1)
    await fetch("B", 1)
    print(f"one after another: {time.perf_counter() - started:.1f}s")

    started = time.perf_counter()
    results = await asyncio.gather(fetch("A", 1), fetch("B", 1))
    print(f"together with gather: {time.perf_counter() - started:.1f}s", results)


asyncio.run(main())
```

**Output:**

```
start A
done  A
start B
done  B
one after another: 2.0s
start A
start B
done  A
done  B
together with gather: 1.0s ['A', 'B']
```

With `gather`, both waits overlap, so the total is about 1 second instead of 2. There is still only one thread.

---

## 3. Example: never block the loop

asyncio is **cooperative**: a task only gives up control at an `await`. A normal blocking call, like `time.sleep`, freezes every task.

```python
import asyncio
import time


async def bad():
    time.sleep(1)               # blocks the whole event loop


async def good():
    await asyncio.sleep(1)      # gives control back to the loop


async def main():
    started = time.perf_counter()
    await asyncio.gather(bad(), bad())
    print(f"time.sleep:    {time.perf_counter() - started:.1f}s")

    started = time.perf_counter()
    await asyncio.gather(good(), good())
    print(f"asyncio.sleep: {time.perf_counter() - started:.1f}s")


asyncio.run(main())
```

**Output:**

```
time.sleep:    2.0s
asyncio.sleep: 1.0s
```

---

## 4. Do all languages work like this?

No. There are a few families of concurrency models, and asyncio belongs to one of them.

| Model | How it works | Examples | Uses many cores? |
| --- | --- | --- | --- |
| **Cooperative single-threaded event loop** | One thread; coroutines hand over control at `await` | Python `asyncio`, Node.js (libuv), JavaScript in browsers | No (unless you add workers) |
| **M:N green threads + runtime scheduler** | Many lightweight "threads" run on a few real OS threads, scheduled by the language runtime | **Go (goroutines)**, Erlang/Elixir processes, Java Virtual Threads (Project Loom) | Yes |
| **OS threads / processes** | Heavy threads, switched by the operating system at any time | Classic `threading`, `multiprocessing`, C++ threads | Yes |
| **Actor model** | Isolated actors that only talk by sending messages | Erlang, Akka, Orleans | Yes |

- **Green thread:** a thread managed by the language runtime instead of the operating system. It's cheap, so you can have thousands.
- **M:N scheduling:** M green threads run on N OS threads.

Python asyncio is family 1. Go is family 2. They feel similar when writing I/O code, but they work differently underneath.

---

## 5. How Go does it

Go has **no event loop for you to manage**.

- You write normal sequential code.
- You start concurrent work with the `go` keyword: `go doSomething()`.
- Tasks communicate through **channels** (`chan`), which are typed pipes between goroutines.
- The Go **runtime scheduler**:
  - runs thousands of goroutines on a few OS threads (M:N);
  - parks a goroutine automatically when it waits on I/O or a channel;
  - runs goroutines in parallel on several CPU cores (`GOMAXPROCS`);
  - can pause a long-running goroutine by force (preemption, since Go 1.14). In asyncio, a task keeps control until it reaches an `await`.

### Same task in both: a producer and a consumer

**Python (`asyncio.Queue`):**

```python
import asyncio


async def producer(queue):
    for item in ["a", "b", "c"]:
        await queue.put(item)
    await queue.put(None)               # signal: no more items


async def consumer(queue):
    while (item := await queue.get()) is not None:
        print("got", item)


async def main():
    queue = asyncio.Queue()
    await asyncio.gather(producer(queue), consumer(queue))


asyncio.run(main())
```

**Go (channel):**

```go
package main

import "fmt"

func producer(ch chan<- string) {
	for _, item := range []string{"a", "b", "c"} {
		ch <- item
	}
	close(ch) // signal: no more items
}

func main() {
	ch := make(chan string)
	go producer(ch) // start concurrent work with `go`
	for item := range ch {
		fmt.Println("got", item)
	}
}
```

**Output (both):**

```
got a
got b
got c
```

### Mental mapping

| Python asyncio | Go equivalent |
| --- | --- |
| `async def` + `await` | Normal function + `go` |
| `asyncio.Event` | Channel or `sync.Cond` |
| `asyncio.Queue` | `chan` |
| `asyncio.create_task` | `go func()` |
| Single-threaded event loop | Runtime scheduler (multi-threaded) |
| You must never block | The runtime handles most blocking for you |

Patterns such as one producer waking many waiting subscribers are natural in both: `asyncio.Event` or `Queue` in Python, and channels or `sync.Cond` in Go.

---

## 6. Where to learn the event loop in depth

**Start here**

1. **Official Python docs, "A Conceptual Overview of asyncio"**: https://docs.python.org/3/howto/a-conceptual-overview-of-asyncio.html. It builds exactly this mental model. The `.rst` source on GitHub is good too.
2. **"asyncio from ground up"** (Leanpub): https://leanpub.com/asyncio. It builds a working event loop in about 30 lines of plain Python before introducing `async`/`await`.
3. **Łukasz Langa's YouTube series**: search "Łukasz Langa asyncio". He is a Python core developer.
4. **500 Lines or Less, "A Web Crawler With asyncio Coroutines"**: https://aosabook.org/en/500L/a-web-crawler-with-asyncio-coroutines.html, by Jesse Jiryu Davis and Guido van Rossum.

**Books**

- *Python Concurrency with asyncio*, by Matthew Fowler
- *Using Asyncio in Python*, by Caleb Hattingh (shorter, practical)
- *Python Asyncio Mastery* and *Python Asyncio Jump-Start*, by Jason Brownlee (SuperFastPython)

**Hands-on and internals**

- Real Python: "Python's asyncio: A Hands-On Walkthrough"
- Talks titled "Demystifying AsyncIO: Building Your Own Event Loop" (Arthur Pastel and others)

**The Go side**

- Go scheduler articles (search "morsmachine go scheduler")
- *Concurrency in Go*, by Katherine Cox-Buday
- *The Go Programming Language* (Donovan and Kernighan), the concurrency chapters

Related: [[Go]], and [[Decorators]] for timing async functions.

---

## Common mistakes

- **Calling a blocking function inside `async def`** (`time.sleep`, `requests.get`). It freezes every task. Use async versions (`asyncio.sleep`, `httpx.AsyncClient`), or `asyncio.to_thread` for blocking code.
- **Forgetting `await`.** `fetch("A", 1)` without `await` creates a coroutine that never runs. Python warns: `coroutine ... was never awaited`.
- **Awaiting one by one when the tasks are independent.** Use `asyncio.gather` to overlap them.
- **Using asyncio for CPU-heavy work.** It is one thread, so it doesn't speed up computation. Use `multiprocessing` for that.
- **Assuming Go works the same way.** Go runs goroutines on many cores and can pause them by force; asyncio does neither.

## Quick recap

- asyncio = one thread, one event loop, tasks switch at `await`.
- Good for I/O-bound work. `gather` overlaps waits: two 1 s waits take 1 s, not 2.
- Never block the loop. One `time.sleep` stalls everything.
- Four families: event loop (Python, Node), green threads (Go, Erlang, Java Loom), OS threads, actors.
- Go: `go` + channels, a multi-core scheduler, no event loop to manage.
