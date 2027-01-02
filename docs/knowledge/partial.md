---
type: Engine note
title: When a page is partial
description: The flags that say that a page is not whole, how they reach the page, and what does not count.
---

# When a page is partial

The command says it as `"parcial":true` ([build.md](../build.md)). The rule is in 3c74915: a page is partial only if something
is left out. So it is not a general warning, and it must not appear in pages that are read well.

## The flags

`Doc.draw` (`page.blood`) joins three at the end: `g.partial || g.s.late || d.short`.

| Flag | Who sets it | Meaning |
|---|---|---|
| `Gen.partial` | `Gen.lost` | something is missing or makes no sense; the drawing goes on |
| `Gen.partial` | `Gen.give_up` | a limit was reached; the content also stops |
| `Scene.late` | `Scene.paint` | there was no time to paint everything |
| `Doc.short` | whoever only has the document: functions, spaces, profiles, long pictures | something could not be had |

- Use `Gen.lost` and not `g.partial = true` for what is missing: it does not count inside a hidden layer.
- What is drawn apart has to bring its flag back: `Gen.take_back` for the picture of a group or a cell, `Made.partial` for a
  piece.
- In a thread, `short` does not mean partial. Each one has a smaller budget, so what it could not have is thrown away and the
  main thread does it again; only that one tells ([threads](threads.md)). If a new kind of thread forgets it, a page is cut in
  silence.

## What counts, and is easy to doubt

- A document that is still locked: all its pages (`Doc.draw`).
- A letter without a font that has it. But not if the file's own font draws its mark for missing letters: every reader shows
  the same box (5da3746).
- A page with one of our fonts where there was no time to draw it again with that of the system (`short_of`, `system.blood`).
- Letters that are guessed from glyph numbers because the font is nowhere (c62c29e).
- An object that the page names and is not in the file (970d6fe).
- Contents one inside another past `MAX_DEPTH` (`Gen.too_deep`). One that is inside itself is left out without a word: it has no end, and no reader draws it.
- JPEG 2000 of high throughput (a60d7a1).
- A JPEG 2000 picture whose colours have more than 6 components (`SEEN_COLOURS`; a seventh channel is kept for the opacity), or with 5 channels or more in a colour space that only the picture names and is not known here: the first four are shown as CMYK. They are too where neither the page nor the picture says what the colours are, and that is not partial: nobody can say how it should look (the hostile file `jpx_componentes`, of 60 channels).
- A JPEG 2000 picture without some of its tiles or packets (`Work.torn`): the data ends, or makes no sense from there on. But not if they are of a
  resolution that is not drawn at that size, so the same file may be partial enlarged and whole when small.

## What does not count

- What the end of [COVERAGE.md](../../COVERAGE.md#what-is-left-out-without-saying-so) lists: overprint, blending in other
  colours, and so on.
- What would leave no mark on the page, such as what a hidden layer has.

**Change this card when** a flag is added, or it changes what counts. What is not drawn goes in COVERAGE.md.
