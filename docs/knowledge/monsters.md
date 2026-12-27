---
type: Engine note
title: The giant page and the monsters
description: What each hard page of the arena is, which part of the engine draws it and what is slow.
---

# The giant page and the monsters

The arena makes these files with a seed. The engine must not recognise them (AGENTS.md, "Rules"): each way here checks its own
conditions, and serves any file that meets them.

Seconds with v0.1.9 on an M4, seed 525608750 ([results.jsonl](../../test/arena/results.jsonl)). Each is measured once, so
small differences are noise.

| Page | What it has | What draws it | s |
|---|---|---|---|
| firmamento | a sky computed by calculator functions | `batch.blood`, tiles of 16 × 16 | 7.2 |
| cebolla | 100,000 clips, one inside another | chains of clips, `scene.blood` | 4.3 |
| gigapixel | a picture of 46341 × 46341, in Flate | `wide_rows`, `image.blood`: never whole in memory | 4.2 |
| malla | 36 million shaded triangles | `shade.blood` | 2.9 |
| enigma | whole numbers of 32 bits in functions | `batch.blood` | 2.5 |
| ovillo | a path of a million sides | `raster.blood` | 2.1 |
| helipuerto | 22 million lines without length | batches, then `pieces.blood` | 1.9 |
| infinito | a million pages, in a very deep tree | `doc.blood`, page tree | 0.2 to 1.8 |
| oraculo | calculator functions | `batch.blood` | 1.5 |
| **abismo, the giant page** | 1.4 million blocks, a million buildings and as many labels | `pieces`, `wide`, `speck`, `Gen.smear` | 0.7 |
| fractal | forms, groups and blends, nested | `Gen.group_picture`, `interp.blood` | 0.5 |
| babel | 42 patterns, nested | cells drawn once, larger | 0.05, enlarged 0.4 |
| guiones | 10^13 dashes | `Stroker.dashes`, `path.blood` | 0.05 |

With another seed the same page may take longer: with 759649128 cebolla took 7.4 s and babel, enlarged, 2.8.

## What matters

- **Only abismo gives points for time.** The others only have to end in 90 s ([score](arena-score.md)). With 0.1.9 it takes 0.51 to
  0.57 s, and 0.71 to 0.85 with 0.1.8, in the interactivity suite, which measures it apart.
- abismo is sensitive to everything small: joining some branches made short functions stop being inlined, and it was 7 to 8%
  slower (56272c0, [PR 16](https://github.com/rafadc/sanguina/pull/16)). Measure it, and cebolla too, after any change in `interp`, `path`,
  `raster` or `font`, even one that does not touch it.
- **How abismo is drawn since 0.1.9.** Each thread that reads a piece adds up at once, in a page of its own, the runs of more
  than 1024 specks of plain colour (`Gen.hold`), and leaves what they put in each pixel as one element (`Dots`). A long stroke cut
  in pieces leaves its areas by pixel (`Gen.add_up`), and one thinner than 0.05 pixels is laid along its middle (`Gen.add_thin`).
  The simplest operators are read straight from the bytes (`Gen.quick`). By turns with main on the M4, four seeds: 712 to 739 ms
  → 497 to 516, 5.4 → 4.1 s of processor, 2.0 → 1.75 GB. helipuerto goes from 3.1 to 1.9 s, with 14% more memory.
- What a run counts for a batch (`Gen.add_made`) is a balance: each batch ends in whole pixels, so with more of them the memory goes
  down and the error up. helipuerto, 0.153 levels off from the list, is 0.124 with 3 sides for each pixel of a run, and was 0.183
  with 8.
- **A run is never a colour until its band is painted**, because the next piece may have more for the same pixel, beside it. The
  first try gave colours: a page tiled with quarters of a pixel in 16 passes came out 61 levels wrong, and the giant page took 440 ms.
  Each pixel of a run (`Share`) has the colours added up, the eighths that are taken, and how much of each sixteenth is covered. The
  band joins the runs with the rule of `Band.speck`, and chooses its grid as if it had the list, for each run says how many sides it
  has: 19 of the 27 bands of abismo with runs want the finer one. There each sixteenth goes to its place.
- Against the same page drawn eight times larger, abismo is 0.66 levels off on average, and from the list 1.03. The list paints on
  the finer grid specks that lie side by side one over another, and in a run they are added.
- Of a stroke whose pieces cover some pixel too much when they are together, only the list knows more: the page is drawn again
  whole (`Scene.again`), and that is seen when the stroke ends, before anything of it is painted.
- To try this code on the small pages of the samples, build an engine with `piece` 1000 and `dotted` 0 (`doc.blood`) and `RUN` 16
  (`speck.blood`): 12 of 8032 pages change, and none is worse by more than 0.001 levels. With the usual numbers no page of the samples is large enough.
- It is one long Flate stream too. A thread that inflated from the middle could take a false end for the real one, and then
  everything was done again by a single thread (a096418).
- firmamento cannot go to 32 bits: its sines need 64. At most 1.4 times is left there (PR 14).
- helipuerto took 8.1 GB before the batches of b09dbf2. gigapixel takes up to 2.5 GB, the pages of the file included.
- Crowded bands are painted on a finer grid (`Scene.detail`, which explains why). That is what costs time in cebolla, ovillo,
  babel and fractal: the seconds are in [results.md](../results.md).

## Known limits of 0.1.9

Found in the review of [PR 32](https://github.com/rafadc/sanguina/pull/32), with pages made for it. The times come from a server
with other work, so they are approximate.

- **To be corrected in the next version.** When each piece of 1 MB of a huge page adds one more slanted clip and never takes it
  out, the page is 3 to 5 times slower than in 0.1.8: with 160 pieces, 29 s against 7.6, and with 480 it ends partial and says so,
  where 0.1.8 draws it whole. `Gen.begin_run` (`speck.blood`) asks for the mask at the size of the page, and each piece builds the
  whole chain from its first clip. No file of the samples does this.
- A zigzag of 560 MB, partial in both, takes 36.6 s against 12.9.
- Memory can grow: 560 → 886 MB, 627 → 926 and 1191 → 1718 in three pages made for it.
- `clip_mask` does not look at the clock inside a chain: 20,000 clips go past the limit of 80 s. 0.1.8 does the same.

**Change this card when** the way of one of these pages changes, or after a round whose times are far from the table.
