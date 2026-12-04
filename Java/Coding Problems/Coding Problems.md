---
tags:
  - java
  - dsa
  - hub
type: hub
---

# Coding Problems

These are problems I solved in Java. Most of them are story-style versions of well-known problems. The original list was called "Java programs in FS".

All the problem notes sit in this one folder. They are grouped by technique below and tagged by technique in their frontmatter, so you can also search for a tag such as `#dsa/greedy`.

Back to [[Java]].

## Problems by technique

### Backtracking

- [[Agent Code Translation]]: list every letter combination for a string of phone keypad digits.
- [[Building Blocks Wall]]: check whether all the blocks can form the four sides of a square. The saved solution only checks that the total length divides by 4. A complete answer needs backtracking.

### Trees

- [[Build Tree from Inorder and Postorder]]: rebuild a binary tree, then print the nodes between two levels.
- [[Build Tree from Inorder and Preorder]]: rebuild a binary tree, then print the nodes between two levels in spiral order.
- [[Pair Sum to K Across Two BSTs]]: find one value from each of two BSTs that adds up to K.

### Sliding window and hashing

- [[Find Anagram Positions]]: find every index where an anagram of a word starts inside a longer text.
- [[Sushi Conveyor Belt]]: total the time a robot arm takes to move along a belt and serve an order.

### Bit manipulation

- [[Find the Two Numbers That Appear Once]]: find the only two values without a pair. The saved solution uses a HashMap. The constant-space answer the problem asks for uses XOR.
- [[Robot Signal]]: check whether a list of bytes follows the multi-byte rules (this is UTF-8 validation).

### Greedy

- [[Maximum Items That Can Be Delivered into Building Rooms]]: sort the items and fit as many as possible into a row of rooms.
- [[Minimum Suffix Flips to Reach Final State]]: count the fewest suffix flips needed to reach a target binary string.
- [[Youth Festival]]: attend the most programs when you can attend only one per day.

### Dynamic programming

- [[Toggle Sequence (Wiggle Sequence)]]: find the longest subsequence whose differences switch between positive and negative.

### Trie

- [[Most Frequent Dishes (With Trie)]]: return the P most frequent words, with ties broken alphabetically.

### Graphs

- [[Spirit Bottles]]: count the people in a grid who cannot reach the boundary.

## Code-only files

These are plain Java files with no write-up. Obsidian shows them only if "Detect all file extensions" is turned on under Settings, Files and links.

- [[DSU1.java]]: Disjoint Set Union with path compression. The `union()` method is still empty.
- [[SegmentTree.java]]: a segment tree for range-sum queries and point updates.
- [[TrieExample.java]]: a trie with insert, search, prefix check, and autocomplete.

## Adding a new problem

1. Create the note in this folder. Name it after the problem, in title case.
2. Add this frontmatter, using the technique as the second tag:

```yaml
---
tags:
  - java
  - dsa/<technique>
type: problem
---
```

3. Add a link to the note above, under its technique, with a one-line summary. If no heading fits, add a new one.
