---
tags:
  - java
  - hub
type: hub
---

# Java

This is the home page for everything I learn about Java. It links to every Java note in this vault, so start here when you want to revise.

## How this folder is organised

- **Concepts** has one note per idea. Each note asks one question, answers it in a few lines, and shows a small example with its output.
- **Coding Problems** has problems I solved in Java. They are grouped by technique in [[Coding Problems]].
- **Quiz PDFs** has quiz results exported from college. They are listed in [[Quiz PDFs]].

For LeetCode practice, see [[LEETCODE 🤖]]. That folder is kept separate on purpose.

## Concepts

### Core language

The first three notes came from OCA (Oracle Certified Associate) exam preparation.

- [[The new Keyword]]: how an object is created from a class.
- [[== vs equals()]]: comparing references versus comparing values.
- [[The static Keyword]]: members that belong to the class, not to an object.
- [[Static vs Instance Variables]]: one shared copy versus one copy per object.

### Object-oriented programming

- [[Interface vs Abstract Class]]: when to use each one.
- [[Polymorphism]]: one method call that behaves differently for each subclass.
- [[Overloading vs Overriding]]: the same name with new parameters, or the same method with a new body.
- [[Inheritance]]: building a new class on top of an existing one.

### Collections

- [[HashMap]]: storing and finding values by key.
- [[Array vs LinkedList]]: fixed size and fast index access, versus easy inserts and deletes.

### Exceptions

- [[Checked vs Unchecked Exceptions]]: which exceptions the compiler forces you to handle.
- [[The finally Block]]: code that always runs, whether or not an exception is thrown.

### JVM and memory

- [[Garbage Collection]]: how Java frees memory that is no longer used.

### Algorithms

- [[Recursion]]: a method that calls itself, and why it needs a base case.
- [[BFS vs DFS]]: visiting a graph level by level, or one branch at a time.

## Adding a new note

1. Pick the topic folder under `Concepts`. If none fits, create one, such as `Concepts/Generics` or `Concepts/Concurrency`.
2. Name the file after the idea, not a number. For example, use `Checked vs Unchecked Exceptions.md`, not `Q1.md`. File names must be unique across the whole vault.
3. Start the note with the frontmatter below. Then follow the same layout as the other notes: Question, Answer, Code Example, and Output.
4. Add a link to the new note on this page, under its topic, with a one-line summary.

```yaml
---
tags:
  - java
  - java/<topic>
type: concept
---
```
