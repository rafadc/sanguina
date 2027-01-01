---
okf_version: "0.3"
title: What is not obvious about sanguina
description: Cards for whoever changes the engine, with what the code does not say by itself and where each fact comes from.
---

# What is not obvious about sanguina

Read the card of the part that you are going to change. Each one ends with when it has to be changed. All were checked against
the code of version 0.1.8 (a833eae), and after it those whose part changed. They link to the comments, documents and pull requests
that explain something, and do not repeat them.

The format is [Open Knowledge Format](https://github.com/open-knowledge-format/open-knowledge-format) 0.3: Markdown files with
a small header, of which only `type` is required. There is nothing to run.

## The engine

* [Budgets of time and memory](budgets.md) - Which limits there are, who looks at the clock, and which parts do not look.
* [When a page is partial](partial.md) - The flags that say that a page is not whole, how they reach the page, and what does not count.
* [Threads](threads.md) - What each thread copies, what is shared, and what is forgotten when a field is added to Doc.
* [Curves and strokes](edges.md) - How a curve becomes lines and a stroke becomes sides without losing area or counting ink twice.
* [Fonts that the file lacks](missing-fonts.md) - Which font is used instead, in which order, and why the same PDF differs between machines.
* [Colour](colour.md) - Why CMYK has a formula of its own, what is done with ICC profiles, and where blending is in the inks.
* [Pictures that wait, and JPEG from the middle](pictures.md) - Which pictures are unpacked together, which are not, how those side by side share a pixel, and the trap of reading a JPEG from the middle.
* [The giant page and the monsters](monsters.md) - What each hard page of the arena is, which part of the engine draws it and what is slow.

## The work around it

* [How PDF Arena scores](arena-score.md) - The sums of the score, and which parts still have margin.
* [Traps of Blood 0.0.23](blood-traps.md) - What the compiler and the library do that costs hours.
* [Ideas left out](left-out.md) - What was tried or thought of and is not in main, with the reason and the number.
