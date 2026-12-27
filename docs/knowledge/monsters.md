---
type: Engine note
title: The giant page and the monsters
description: What each hard page of the arena is, which part of the engine draws it and what is slow.
---

# The giant page and the monsters

The arena makes these files with a seed. The engine must not recognise them (AGENTS.md, "Rules"): each way here checks its own
conditions, and serves any file that meets them.

Seconds with v0.1.8 on an M4, seed 525608750 ([results.jsonl](../../test/arena/results.jsonl)). Each is measured once, so
small differences are noise.

| Page | What it has | What draws it | s |
|---|---|---|---|
| firmamento | a sky computed by calculator functions | `batch.blood`, tiles of 16 × 16 | 7.2 |
| cebolla | 100,000 clips, one inside another | chains of clips, `scene.blood` | 4.8 |
| gigapixel | a picture of 46341 × 46341, in Flate | `wide_rows`, `image.blood`: never whole in memory | 4.1 |
| malla | 36 million shaded triangles | `shade.blood` | 2.9 |
| helipuerto | 22 million lines without length | batches, then `pieces.blood` | 2.9 |
| enigma | whole numbers of 32 bits in functions | `batch.blood` | 2.5 |
| ovillo | a path of a million sides | `raster.blood` | 2.0 |
| infinito | a million pages, in a very deep tree | `doc.blood`, page tree | 0.2 to 1.8 |
| oraculo | calculator functions | `batch.blood` | 1.5 |
| **abismo, the giant page** | 1.4 million blocks, a million buildings and as many labels | `pieces`, `wide`, `speck`, `Gen.smear` | 1.0; since then, less (below) |
| fractal | forms, groups and blends, nested | `Gen.group_picture`, `interp.blood` | 0.5 |
| babel | 42 patterns, nested | cells drawn once, larger | 0.05, enlarged 0.5 |
| guiones | 10^13 dashes | `Stroker.dashes`, `path.blood` | 0.05 |

With another seed the same page may take longer: with 759649128 cebolla took 7.4 s and babel, enlarged, 2.8.

## What matters

- **Only abismo gives points for time.** The others only have to end in 90 s ([score](arena-score.md)). With 0.1.8 it takes 0.71 to 0.81
  s in the interactivity suite, which measures it apart.
- abismo is sensitive to everything small: joining some branches made short functions stop being inlined, and it was 7 to 8%
  slower (56272c0, [PR 16](https://github.com/rafadc/sanguina/pull/16)). Measure it, and cebolla too, after any change in `interp`, `path`,
  `raster` or `font`, even one that does not touch it.
- **How abismo is drawn after 0.1.8.** Each thread that reads a piece draws at once, in a page of its own, the runs of more than
  1024 specks of plain colour (`Gen.hold`, `Gen.fill_live`), and leaves the pixels that they touched as one element. A long
  stroke cut in pieces leaves its areas by pixel (`Gen.add_up`), and one thinner than 0.05 pixels is laid along its middle
  (`Gen.add_thin`). The simplest operators are read straight from the bytes (`Gen.quick`). By turns with main on the M4, four
  seeds: 703 to 744 ms → 441 to 448, 5.4 → 3.6 s of processor, 2.0 → 1.6 GB.
- What does not fit goes back to the list, in two ways: a piece whose specks lie on each other is read again (`Gen.redo`), and
  a page whose stroke covers a pixel too many times is drawn again whole (`Scene.again`).
- Of those 445 ms, about 165 are inflating, 75 the first reading that looks for where to cut, 185 the pieces, and 40 joining,
  painting and writing.
- It is a little further from the same page drawn eight times larger: 1.10 levels on average, and it was 1.03.
- It is one long Flate stream too. A thread that inflated from the middle could take a false end for the real one, and then
  everything was done again by a single thread (a096418).
- firmamento cannot go to 32 bits: its sines need 64. At most 1.4 times is left there (PR 14).
- helipuerto took 8.1 GB before the batches of b09dbf2. gigapixel takes up to 2.5 GB, the pages of the file included.
- Crowded bands are painted on a finer grid (`Scene.detail`, which explains why). That is what costs time in cebolla, ovillo,
  babel and fractal: the seconds are in [results.md](../results.md).

**Change this card when** the way of one of these pages changes, or after a round whose times are far from the table.
