---
type: Engine note
title: The giant page and the monsters
description: What each hard page of the arena is, which part of the engine draws it and what is slow.
---

# The giant page and the monsters

The arena makes these files with a seed. The engine must not recognise them (AGENTS.md, "Rules"): each way here checks its own
conditions, and serves any file that meets them.

Seconds at 5e55e98 on an M4, seed 525608750 and the arena at f390635b, the median by turns ([results](../results.md#after-v021)); the other pages of infinito, once.

| Page | What it has | What draws it | s |
|---|---|---|---|
| firmamento | a sky computed by calculator functions | `batch.blood`, tiles of 16 × 16 | 6.9 |
| cebolla | 100,000 clips, one inside another | chains of clips, `nest.blood` | 2.0 |
| gigapixel | a picture of 46341 × 46341, in Flate | `wide_rows`, `image.blood`: never whole in memory | 5 to 8 |
| malla | 36 million shaded triangles | `shade.blood` | 0.4 |
| enigma | whole numbers of 32 bits in functions | `batch.blood` | 2.4 |
| ovillo | a path of a million sides | `raster.blood` | 1.7 |
| helipuerto | 22 million lines without length | batches, then `pieces.blood` | 1.6 |
| infinito | a million pages, in a very deep tree | `doc.blood`, page tree | 0.05 to 1.7 |
| oraculo | calculator functions | `batch.blood` | 1.3 |
| **abismo, the giant page** | 1.4 million blocks, a million buildings and as many labels | `pieces`, `wide`, `speck`, `Gen.smear` | 0.4 |
| fractal | forms, groups and blends, nested | `Gen.group_picture`, `interp.blood` | 0.1 |
| babel | 42 patterns, nested | cells drawn once, larger | 0.03, enlarged 0.3 |
| guiones | 10^13 dashes | `Stroker.dashes`, `path.blood` | 0.04 |

With another seed the same page may take longer: with 759649128 cebolla took 7.4 s and babel, enlarged, 2.8.

## What matters

- **Only abismo gives points for time.** The others only have to end in 90 s, in each of their four writings ([score](arena-score.md)). With 0.1.9 it takes 0.51 to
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
- **Where its processor time goes** (0.2.0 and after, 563 MB of content, x86-64): the paths and their specks about half; inflating, a fifth to a
  quarter; the million labels, a tenth; reading the pieces to know what they leave (`Piece.scan`), 8 to 12%; painting the bands, a tenth. Running what
  the pieces leave takes 1 to 2 ms, and putting the lists together 0.1 to 0.2 s. Nobody has looked inside the first with a sampling
  profiler: the server had none. Pieces of 1 MB are the right size there: with 0.25 MB it takes 1.3 to 1.5 times longer and 1.48 GB, not 1.22, and with
  4 MB nothing is won.
- **On the M4, by turns, five runs each:** 528 → 445 ms after four changes of December 2026, and 4.21 → 3.84 s of processor. Where the wall time goes now, with the
  threads that work on average: inflating and writing it 133 ms (8.1), `Piece.scan` 45 (9.2), making the pieces and joining them 218 (9.0), painting the
  bands 47 (7.9), and the process and its end the rest. Shared perfectly over the ten cores it would be some 0.38 s, so what is left is
  calculation and not waiting. What gave it:
  the blocks of Flate are looked for at 45 places at once (`next_block`); most operators are found by masks of 64 bytes (`Kinds`); the pieces are joined
  while others are made; and a batch is written while the next is inflated ([threads](threads.md)). What gave nothing is in [ideas left out](left-out.md).
- **`Gen.quick` has to take what is common, in all the ways it is written.** Two of each three buildings of abismo left it once or more, for `/DeviceRGB cs` or
  `scn`, and nearly all the labels, for `+0`, `BT/F` or `Tm(a)Tj` with nothing in between. Each time the operand is read again by the lexer, and the name
  looked for in the resources. Taking them there (`Gen.tint`, `Gen.same_space`), and in `next_op` too, making the pieces costs 11% less for the buildings and 34% less
  for the labels, whose scan costs 23% less: one thread, by turns with a fixed work, on x86-64. The long strokes stay the same. Not measured on the M4 yet.
- **The strands and the first reading, again (December 2026).** Counted with valgrind at 560841a, the whole page is 52.5 thousand million instructions at 1008 pixels: inflating
  17%, `Piece.scan` with `next_op` 12%, `Gen.quick` 24%, writing the picture nothing. What came out of looking at the inputs and not at the code:
  a copy comes with 0.4 letters, and 58% of the copies are longer than 16, so asking after 16 was wrong every other time. `marked` copies 32 at once and
  reads as `huffman` does (12 to 16% less for a block). A quarter of what building tables costs was for false blocks: now the letters of a
  guessed block must have a whole code (`Inflate.strict`), and `next_block` adds the lengths up by threes. By turns, a strand costs 8 to 10% less with the loop, 3 to 8% less with
  the search and 1 to 8% less with the check, 14 to 20% in all, and the whole inflating goes from 9.13 to 7.41 thousand million instructions. Runs of path operators are gone over in one loop (`more_path`): blocks take 40% less
  to scan, labels 28% less, all together 21 to 26%. One thread, the least of many turns on x86-64.
  The whole page with 3 threads, 19 turns each: 34.2 → 31.5 s of processor in the middle one and 29.0 → 27.8 in the least, 12.2 → 11.2 and 10.4 → 9.8 on the clock. Not measured on the M4.
  In `--profile` the time of `Piece.scan` counts as one thread alone, but many share it.
- **What runs alone in abismo is in no single place**: looked at from outside with 3 threads, one worked while the rest waited in 4 to 7% of the samples, at the ends of
  the batches, in the last pieces and when the memory is given back.
- **What is left of abismo is spread out.** In samples of the whole page, with the inflating as 100 of some 460 to 480: `Gen.quick` 80, most of it the digits of the
  numbers; adding up the specks some 120, in six functions; `next_op` and `Piece.scan` 45; the thin strokes 21. No other function has more than 5% by itself.
- **To measure labels, the font has to bring its widths**, as those of abismo do. Without them each letter goes the long way of `Gen.text_in`, which hides the rest.
- To try this code on the small pages of the samples, build an engine with `piece` 1000 and `dotted` 0 (`doc.blood`) and `RUN` 16
  (`speck.blood`): 12 of 8032 pages change, and none is worse by more than 0.001 levels. With the usual numbers no page of the samples is large enough.
- It is one long Flate stream too. A thread that inflated from the middle could take a false end for the real one, and then
  everything was done again by a single thread (a096418).
- **firmamento is loops written out** (`Batch.find_loops`, `Batch.spin`). A calculator has no loops, so whoever needs one writes its rounds one after another: here
  some 10,000 of z² + c, the first 415 alone and the rest with a sine that tests each. What a round leaves depends only on a few registers, its
  state, so a point whose state comes back to the last bit goes round the same way for ever and needs no more rounds. In firmamento all of them do, and
  some 3.4% of the work is needed. The rounds are found by numbering what each step computes, whatever the order it is written in, and
  nothing is taken for granted: a loop whose sums are not whole numbers, or that meets one that is not a number, runs step by step as before.
  Two steps get one number (`Values.step`) only if they leave the same bits for -0, the infinities and what is not a number too: with `-1 exp` after it the sign of a
  zero is seen. A test tries all the pairs of steps. Of two that are not numbers a sum keeps the sign of the first, which only `S_XOR` can see: a program with one
  joins no sums turned round.
  With 3 threads on a busy x86-64 server at 1000 pixels: 155 s and 366 of processor (cut at 80, with 239, in the usual engine) → 7 to 12 s and 15 to 19, in the
  four writings, with the same bytes. oraculo has such loops too: 56 to 71 s of processor → 22 to 25. enigma has none that come back, and takes the same.
  Not measured on the M4: the 6.9 and 1.3 s of the table are from before.
  The state is compared every 8 rounds (`LOOKS`). In each round, a loop of three steps that never comes back took 1.75 times as long as without all this; now 1.1.
- **Where the time of the others goes** (samples of all the threads, 3 of them, x86-64, December 2026). helipuerto: nothing has more than 9%; `marked`, `Gen.quick`
  and `next_op` have 8 to 9 each, `Acc.line` 7, `Band.speck` 6. It took 72 to 81 s on the busy server, with some 205 of processor. fractal:
  `Band.join` 34%, `Band.lay_copy` 29, `Moments.under` 9, `Band.widen` 5: the sums that keep it sharp. gigapixel: below.
- helipuerto took 8.1 GB before the batches of b09dbf2. gigapixel takes up to 2.5 GB, the pages of the file included.
- Crowded bands are painted on a finer grid (`Scene.detail`, which explains why). That is what costs time in ovillo and
  babel: the seconds are in [results.md](../results.md).
- **The sides of a band are told from the boxes of its elements, and a box has sides above and below where the element only goes through.** So eight copies of a group with six shapes as large as the page crowded every band,
  and all their blends went 16 times over: ten copies at 800 pixels took 11 s of processor, and 0.9 now. Where a band would take long (`DEAR_BAND`) the sides of rectangles and of shapes with up to `FEW_SIDES` are counted one by one (`Scene.not_here`).
  Only there, so that no other page changes: of 1,359 public pages and eight hard ones none does.
- **Few sides for a band may all be in one place**, as those of 450 outlines one inside another or of ten copies with a margin: on the grid of the page they were up to 123 levels off. So they are counted in squares of 8 x 8 pixels too
  (`Scene.crowded_spot`), without those exactly between two pixels, and one square with as many as a crowded band has (`CROWD`) keeps the finer grid. Such pages take as long as they did. Below that it is as on a page with fewer copies:
  ten copies each 0.3% smaller, at 800 pixels, are up to 14 levels from the exact page, as five of them always were, and at 600 they keep the finer grid.
- What an opaque rectangle over a whole band hides is not painted (`tops`, in `Scene.render`), but it still counts for the grid. Without it a band
  went to the coarse one, and rectangles that touch over such a rectangle let the paper be seen between them (a test of `scene.blood` fails).
- **What makes a band crowded are sides that are in it.** The box of a soft mask is not one, nor are those of a rectangle that covers the whole band: counted, 600 masks over
  a page painted it all 16 times over, and did not end in 30 s. A pixel of a soft mask costs some hundred times one of a fill, so they have a limit of their own there (`FINE_VEILS`), and each mask
  is only made under the elements that are seen through it (`Scene.needed`, which there is only while a list is painted: while the page is read, `Gen.hold` asks for clips too).
- **Black over black and white over white are left out** (`Band.already`): where all the box of a shape has its colour, nothing that it covers changes, and the bytes of those two are never
  rounded. Two everyday pages have a mask of 70,000 white squares, seven deep, and on the finer grid it was nearly all of their time: 1.14 → 0.36 s and 0.51 → 0.19. Other colours
  could be a level away where a shape is half covered, so they are painted. So is one that lets something through, as under a soft mask (`Op.sheer`): it changes nothing itself, but from it on the
  layer keeps more than bytes (`Band.deepen`), and without it a later pixel could be a level away.
- **A soft mask chooses its own grid** (`Band.soft_mask`), by the shapes in its list, where the page has the coarse one: a million boxes side by side left a third of the paper to be seen, and nothing if the page painted them itself. What it adds has a limit
  for each band, `Band.veiled`, and past it the masks are as they were. Paints and blends count 16 times there, as in `Scene.detail`, and a mask inside another goes on with what the outer one has left: with
  85 KB of blends, or 85 masks inside each of 20, a page that was whole did not end in time. What is inside another mask is not counted, so a mask with something seen through one stays on the coarse grid, and that one chooses its own.

## Where they differ from the computed answer

Levels of 255 with the seed 344430630, on Linux, found by comparing pixel by pixel with `referencia.py`.
The page is the first one unless it says another. The last column is of the seed 525608750.

| Page | 0.1.9 | 0.2.0 | after it | the other seed, 0.2.0 → after it |
|---|---|---|---|---|
| oraculo | 1.136 | 0.500 | 0.052 | |
| fractal | 0.835 | 0.911 | 0.166 | 0.824 → 0.194 |
| infinito, pages 1, 982335 and 999999 | 0.579, 0.404, 0.570 | 0.547, 0.382, 0.538 | 0.339, 0.236, 0.330 | 0.485, 0.423, 0.377 → 0.240, 0.297, 0.263 |
| guiones | 0.408 | 0.251 | 0.120 | 0.276 → 0.115 |
| babel, page and enlarged | 0.643, 0.452 | the same | 0.393, 0.418 | 0.629, 0.427 → 0.321, 0.332 |
| ovillo | 0.416 | the same | 0.335 | 0.483 → 0.393 |
| cebolla | 0.407 | the same | 0.116 | 0.301 → 0.094 |
| helipuerto, gigapixel, firmamento, enigma | 0.161, 0.125, 0.055, 0.049 | the same | not measured | |

- **oraculo**: a function that turns the last bit of its input into another colour. The coordinates rounded only once from their
  exact value are as far from the arena's answer (1.13) as any others. Going back through each matrix by itself is a
  little more exact, and is what most who write it by hand do, so more bits are the same: most of what is gained is that agreement,
  not a better drawing.
  **It is only seen with the arena's scripts from 26 December 2026 on** (e4924dd). Since then its own sum multiplies in the order that the file
  writes, (xy)k, and the same formula is used for all seeds. Before, it did (kx)y: the last bits were others whatever the engine did, and
  almost nothing is gained. With 525608750, whose drawing is the same in both, changing only that order in the old sum gives the new figures. The
  lines of `results.jsonl` that say 3377830 are from before. The key of the file changes nothing.

  | Seed | From e4924dd | Before it |
  |---|---|---|
  | 344430630 | 1.136 → 0.500 | 0.408 → 0.403 |
  | 525608750 | 0.968 → 0.318 | 0.975 → 0.950 |
  | 929882226 | 1.058 → 0.698 | 0.400 → 0.394 |
  | 840069937 | 1.194 → 0.635 | 0.375 → 0.373 |

  **What was left was the arithmetic from the pixel to the function**, not the function: where the coordinates are, bit by bit, those of the arena, the
  drawing is 0.05 levels off. From 33% to 58% of them were. Two sums make them all the same (`View.back` and `Mat.back`): the point of the page
  is `x · width / pixels` and `height − y · height / pixels`, from the numbers of the box and not from a scale that is rounded already, and the matrix of the
  shading goes back with the inverse of its numbers. One without the other leaves 48% to 80%, or 62% to 72%. The error is about the same
  as before, some 0.3 to 0.4 of the last bit: it agrees with the usual way of writing it, and is not more exact.
  It is for shadings laid on the page itself. Inside a scaled form, or in the picture of a group, the matrix is another and goes back whole.

  | Seed, four writings | Before | After |
  |---|---|---|
  | 344430630 | 0.499 | 0.052 |
  | 638306376 | 0.659 | 0.061 |
  | 840069937 | 0.632 | 0.054 |
  | 980886247, turned by 90 | 0.743 | 0.050 |

- **guiones**: dashes too small to be seen are whole lines with an opacity (`Gen.blur_dashes`), three layers of them, added up in 16 bits
  (`Layer.deep`). What was left was the colour of each line, in bytes: `Op.rest` has what the byte lacks (0.251 → 0.121).
- **fractal and infinito**: see "Copies of a group" below. What is left of infinito is the noise of its small stars, whose shading is asked once for
  each point of the picture, and the first copies, which are drawn one by one until the group is known to take long.
- **cebolla**: see "Clips one inside another" below. Its curves were half of what was left after the 64 points (0.262 → 0.137).
- The last corrections of curves and strokes are in [their card](edges.md): cebolla gains most (0.139 → 0.116, 0.111 → 0.094), and fractal loses a little with one seed (0.190 → 0.194).
- **ovillo**: its needles are 0.004 pixels wide and what is left is the noise of counting (`Dense`). The points of a row were 0.008 apart, and are
  0.002, in half as many rows: 0.416 → 0.339, in a quarter less time. With 32 rows 0.273, and half as long again. A strip of tiny marks one row
  high can be up to 12 levels off, for its height is seen worse.
  The arena's answer, with 16 lines in each pixel, is itself 0.20 from one with 40.
  Its time went in waiting for memory: a side writes in the 16 rows of points of a pixel, each a megabyte long. The sides are put in order by
  columns first (`Dense.row`), and their places come out eight at a time: 174 → 113 s of processor on a shared x86-64. Noting the places and adding them
  up row after row was slower (+23%): there may be a million sides in a row, and they still fell all over the megabyte.
- **babel**: its first cells are painted one by one, and all that is inside them is read from pictures of the cells of the next level. Three things were
  wrong there. A pixel read 16 points of the 36 of the picture that are under it, some twice as much as others: now all that is under it is
  added up by lines (`Image.tile_row`), which allows cells 12 times finer (`SMALL_CELL`). All the pixels have the same shape in the picture, so
  where each line begins and ends only changes with how far the pixel is from a row of it: it is worked out once for each of `PLACES`, with whole
  numbers after it. Each thread keeps it from one row to the next (`Cuts`): done again for each row, shapes a pixel wide took half as long again as before. Enlarged pages of turned patterns take 40 to 48% less, and thin shapes a tenth to a quarter. With 64 places it is 5 to 10% faster still, and babel
  0.001 farther from its answer; with 128 it is as near as with the exact place (0.4037 and 0.4133, 0.4036 and 0.4133 before). A picture of an odd number of pixels let the page
  be seen between the halves of its cell: its size is a multiple of 4 (0.45 → 0.40, 0.43 → 0.33). And the shapes that touch and turn against each other took
  away from one another along their side (`Path.alike`: 0.643 → 0.588, 0.629 → 0.605). Only the last reading matters, that of the page: with the
  exact mean also between one picture and the next, nothing is gained. One line
  for each row is enough, but where the cell is only 4 times finer: there two (0.455 → 0.418 enlarged). Two everywhere take up to twice the time in pages full of
  patterns, for 0.01 levels. A page may have hundreds of patterns: past `FINE_PIXELS` no more are drawn so fine, or one of them took 101 MB where it took 40.
  Compare these pages with one thread (`BLOOD_THREADS=1`): with three, the processor time of the same page goes from one to three times from run to run.
- **The cells of a pattern are read only where they are seen** (`cells` in `Band.paint`): in each row, between the first and the last point that the clips let through. The box of a turned cell has much more in it, and babel enlarged read
  some 11 pages to paint less than one. On a finer grid, each row of pixels asks only for what its rows before did not. The pixels are the same.
  Not for straight cells: `Image.tile_row` reads them in another way if the row is short, which rounds differently (5 pixels by 1 level in one file), and they are not dear. With one thread, babel enlarged goes from 5.98 to 5.00 s at side 1008, 1.69 to 1.41 and 5.55 to 2.95
  with other two files, and from 26.5 to 7.5 at 3000; ten pages of plain patterns, 17.7 to 13.6 in all, when straight cells went this way too.
- **Large turned cells** (`under` in `Gen.tiling`). In babel enlarged the cells that matter have 1000 x 1000 pixels, just the size from which a cell was not made a picture, so
  rounding decided: in about half of the seeds they came from a picture of 4000 x 4000, and the pictures of the cells inside them were read twice. That blurs
  marks of a pixel (0.92 of the 1.157 levels of the seed 638306376 were there), and took 117 s of processor and 436 MB. Now cells from `LARGE_CELL` to a million pixels that have patterns inside and are
  at least half as large as all that is seen of them are painted one by one. Below them goes a picture of the cell no finer than the page, and each cell only paints the pixels
  wholly inside it (`Clip.inner`): the page is not seen in the joints. By seed, before and after, on Linux:

  | Seed | levels | processor | memory |
  |---|---|---|---|
  | 638306376 | 1.157 → 0.368 | 117 → 36 s | 436 → 80 MB |
  | 840069937 | 0.372 → 0.272 | 154 → 49 s | 440 → 79 MB |
  | 929882226 | 0.517 → 0.393 | 116 → 50 s | 356 → 80 MB |
  | 525608750, with cells of a million pixels or more | 0.332, the same | the same | the same |

  Most of what is left is of the arena's answer: with 16 x 16 points in each pixel it is 0.22 to 0.33 levels from one with 53 x 53.
  A shape that more than `MOST_LARGE` of them reach takes the finer picture as before: with sides almost parallel, 3.5 million cells of 600,000 pixels reached a page, and it took 38 s of
  processor and not 2.4, and came out partial. A square cell that is large enough touches 16 at most, however it is turned, and those of babel never passed 4 (11 seeds, and sides from 500 to 3000 in two of them).
  Each shape reads its cells again, where the finer picture was read once for all: 50 bars across the page, with 5000 marks in the cell, take 92 s of processor and not 38, and with 500 bars the clock stops both, with 419 MB and not 88.
  Only the cells of one level go this way (`Gen.in_large`). With all of them, six levels of cells one inside another took 49 s of processor instead of 5. As it is, ten levels take twice what they took.
  Without patterns inside, the finer picture is nearer to the exact page, and nothing changes ([left out](left-out.md)).
- `Path.alike`, which turns parts of a path that touch, has a card of its own: [edges](edges.md).
- **Skewed cells and those little larger than a pixel** have more of the picture under each pixel than 12 times across: past `MOST_READ` only 16 points are read, and on
  a finer picture they leave out more. `Gen.tiling` draws the cell less fine until all of it is read. A cell under 0.13 pixels one way is
  never read whole, for its picture has at least 4 pixels there: that way all the picture is one pixel, its mean (`flatten`), and the other way it is as fine as ever.
  With 16 points of it, cells of 0.13 x 8.2 pixels were up to 132 levels off.
  There the size is not rounded to 4 pixels. And in a cell longer than some 2500 pixels the picture has less than two rows for each pixel, for it has at most 4000: one
  line through each is not enough, and the points are read (2 x 7000 pixels turned by 45 degrees: 2.2 levels off, and 10.7 with the lines).
- **What nobody can gain**: the digits in a corner of each page are 0.05 to 0.08 levels, for the arena looks at 16 points of each pixel there and
  the engine is nearer to the same with 256. The arena's answers to infinito are made with 841 to 1225 points in each pixel, and are 0.08 to 0.14 levels from the exact page.
  They are not what infinito loses, as in babel: with seeds 792533160 and 512907364 the engine is at 0.14 to 0.39 from a denser answer, so an exact drawing would gain some 0.05 points, and would still be
  at some 0.05 to 0.12 levels from the answer. Less than that is had only with nearly the same points as the answer.
- **Straight cells of which there are few** are painted one by one, but a joint inside a pixel was seen there: it gets 0.3 of one cell over 0.7 of the next, and the page
  through both, and a shape that ends with its cell is cut twice (up to 143 levels in one row of pixels). They come from a picture too, if a joint is inside a pixel
  (`Mat.splits`) and something is painted in the pixel next to it (`Scene.beside`; `APART` remembers that there is nothing). Not if something in the cell has a blend mode: in a picture there is no page behind to blend with (45 levels off
  on average, over a coloured page). Nor once the pictures hold `JOINT_PIXELS`: 3000 patterns of 25.3 pixels took 524 MB, and 20 MB one by one. From `LARGE_CELL` on they are still painted one
  by one, with their joints: the picture of a cell of 333 pixels full of a shading took 8 times the instructions of its page. The price is that the edges inside a cell are
  as in any picture, some 5 to 14 levels off at worst where they were exact.
- **A cell with several blend modes is several pictures** (`Scene.runs`), painted one after another, each with its mode: the marks of a cell blend with the page (11.6.7, and MuPDF; PDFium and Poppler blend them only with each other).
  The list is cut where the mode changes, and where a mark falls on another of a mode that is not the same done twice as done once with both, as Difference, or as Darken and Lighten if one of the two is translucent, or there are more than 64 of them. If that makes too many pictures, those two are not cut. Up to `MOST_MODES`, while there is room (`Gen.room_for`), and past them the cell is one picture that does not blend.
  Of cells smaller than a pixel only the means are known, and what two modes do side by side in the same pixel is then near, and not exact. A shape that is translucent, or blends itself, has the cell as one thing, as before.
- **Cells painted one by one that are the same again** (`Gen.cells_again`). Patterns whose cell is as large as the page, and that each paint twice with the next one, are 2 to the number of patterns: 40 of
  them ended partial at the clock. Once the cells under a shape have cost `DEAR`, the next shape with the same box over the same place of the pattern takes them from a picture of the box, made pixel by pixel by
  `Gen.tiling` itself in a list of its own. It goes by work and never by the clock. What a cell cost is taken away from those around it (`Gen.saved`), or each level would have a picture. Laying one counts too
  (`LAID`): without it the page went to laying 65,536 pictures. With 64 pixels for a cell a page of 1008 pixels takes half the time, but at 2000 the pictures fill `CELLS_ROOM` in eight levels and it does not end.
  Not in a knockout group, nor if something in the cells blends, nor over `MOST_AGAIN` pixels: at 4000 pixels, with a copy for each list inside another, it took 3.4 GB. Those end at the clock, as before.
  A list that the clock stopped is not painted: each has its own `GRACE_NS`, and it went 17 s past its time.
  The pixels that the cells paint count as well (`PLAIN`). By their number alone, 20 patterns at 2100 pixels had a picture only after 131,072 cells of 400,000 pixels, and it took 24 s where cells one by one took 16:
  the list of a picture is shorter than that of the page, so `Scene.detail` gives it a finer grid, with 4 or 16 times the pixels. Now it is 2 s. With 2048 for `PLAIN`, 15 patterns at 1000 pixels took three times as long as one by one.
  Between 16 and 17 patterns at 1000 pixels, each with boxes of its own, it still takes up to half as long again (1.5 and 2.3 s), for that same grid. With 30 of those at 2100 pixels, or 40 at 1000, there is a picture for each box and the page ends at the clock.
  An opaque rectangle over all the page forgets what was dear (`Scene.hides_all`): a pattern hidden each time had a picture that nobody saw. A picture made only when it is seen would need the lists of all those inside it kept until then.
- **Marks that blend, in cells that come from a picture.** In the picture there is no page behind. If all that the cell paints has one blend mode (`Scene.one_blend`), the picture is laid
  with it. That is exact for `Multiply` and `Screen`, also where marks overlap. With several modes they still blend only among themselves.
- **Marks far from the start of their cell.** One step of a pattern whose box reaches over many is made of copies of the cell. Up to `MOST_OVER` steps each way all are drawn. Past that
  only the 16 nearest were, and marks further away were lost in silence. Now the cell is run once with nothing painted (`Gen.reach`) and only the copies that leave something in the
  step are drawn. If they are more than `MOST_COPIES` it is as before, and the page is partial unless those drawn, which go on top, cover it all and nothing in the cell blends.
- **Where a pattern is anchored.** Its matrix begins in the space of the content that has it as a resource, not of the one that paints with it (8.7.3.1). So a form keeps, for the colours that it
  takes from outside, the space of whoever chose them (`Gs.fb` and `Gs.sb`), and copies of a group that paints with it do not share a picture unless they are in the same place of the
  pattern. Only those (`Gen.lent`): a pattern is often left chosen, and with it in the key of every group 300 copies of a dear one went from 0.4 to 3-4 s and from 20 to 280 MB. A copy may
  be cut where it would paint with it, so the picture, which has all of the group, is the last to tell. MuPDF does so too; PDFium and Poppler move the pattern with the form.
- `Image.straight_row` and `upright_row` read a picture that is not turned: what is the same for the whole row is worked out once. The pixels are those of the long way, bit by bit.
- Hatches drawn 8 times larger by this engine are not an exact answer: there large cells are painted one by one, and their seams are up to 4 levels off on average. Take the
  exact areas of the lines.
- To see how a page differs, make a model of its way of drawing in a few lines of numpy, and trust it only when it gives the same figure as the engine: the
  first one of babel took its cells for a picture, and what it promised was not there.

## Copies of a group

- `Gen.group_picture`: once the copies of an isolated group have cost `DEAR`, the next come from a picture of it. It has eight points or more
  across each pixel of the page, or four if the copy is longer than `EIGHT` pixels, in 16 bits, and the copies are blended point by point (`Band.lay_copy`), on a grid that is chosen for the whole
  page by what there is to paint (`COPY_WORK`).
- **What was wrong was not the detail.** Drawn 2 and 4 times larger the old fractal was as far away as before (0.911, 0.866, 0.873). Three things were:
  the copies were cut by the box of the group, and so was their picture, so their edge was faint twice, and that adds up in each level (0.40 → 0.19); a
  picture of a few points was drawn with those few, and not as the mean of a larger one (`SHORTEST`: 0.92 → 0.42); and blends were of means.
- To look for this, cut the fractal at each depth (`gen_fractal(out, profundidad=n)`) and draw it 16 pixels wide: an error that
  grows with the depth is in how a level is joined to the next, and is seen in a second.
- **A blend of means is not the mean of the blends** (`Moments`). The difference of a grey and a grey is black, but if one of them is black and white stripes
  thinner than a point it is a grey. ISO 32000 (11.3) composes at each point, and so does the arena since its answers of 344430630 were made again. Each pixel of a picture, and of
  a layer once a copy is laid there, has eight numbers: the means of its colours by alpha, of alpha, of the squares of the colours by alpha, and of the
  square of alpha. All of them average as they are. Each side is then taken as part of the pixel with one alpha, and colours at one deviation to
  each side of their mean, and the blend is worked out there: in two or four points. Black and white stripes under one colour are exact in the 16 modes.
- What is below and what is laid are taken as not tied to each other, for nothing says how they fall inside the pixel. Copies exactly one over another are tied.
- **A soft mask is opacity, in all of the pixel, and not a part of it** (`Band.join`, `Layer.spreads`). Taken as a part, as the side of a shape is, a flat colour got a spread:
  a copy in Difference with a mask of 0.4, laid twice over one colour, was 6 levels off, and 0.5 without the spread. The sides of a shape under a soft mask are taken as opacity too.
- **The square of a flat colour is that of the colour as it is painted, with its `rest`** (`Layer.spreads`). Of the byte alone, it did not go with the mean and was taken for a spread:
  a Difference of two colours that are nearly the same was up to 9 levels too light.
- **Where one deviation goes out of 0 to 1 the points are not at the same distance** (`two_of`): cut there, the mean would be another, and nine white stripes for each
  black one under Multiply were 4.5 levels off. The four modes that mix colours need as much of each point, and there the three colours only go nearer.
- The three colours go together, to one side or to the other. With signs that set them apart, in eight points, the four modes that mix colours were no nearer (Luminosity
  0.824 and 0.837, Saturation 1.223 and 1.197), grey stripes were wrong, and it took a quarter longer.
- A group with copies goes on its parent with its eight numbers (`Band.close`), and one that is not isolated is blended with all that shows from below (`Band.behind`).
  On a page where nothing is blended there are only the means, which are exact in Normal.
- **A copy inside another picture is read between sixteen points** (Catmull-Rom, `Image.between_sixteen`), and one on the page between four. Each level of groups inside groups
  reads the one inside it, and between four points each reading blurs a little more: after five readings, black and white stripes of a pixel were 48 and 207, and they are 35 and 221. The result is
  kept between the least and the most of the four nearest, for past them there would be a halo at each side of an edge, and that adds up too.
- On the page there is one reading and no more, and there sixteen points are not nearer: hairs and small text were up to 6% farther.
- Small pictures are made from one of 512, so that what is inside a point is seen; then from 256 (`SHORTEST`), and from 128 and then 64 on a page of very many (`FINER` and `EXTRA`,
  [budgets](budgets.md)). Never from one more than 256 times larger: the sum of 512 by 512 points of 16 bits does not fit in 32, and a group
  one point wide stopped the engine. In a crowded band the grid of the picture is four times finer already, and all its points count (`Layer.gather`).
- The functions `min` and `max` of `std.simd.f32x4` stay as calls in Blood 0.0.23, and were a third of the time of a blend: `min4` and `max4`.
- **Eight points, and not four, because each level reads the one inside it.** With four, what was left of infinito and fractal was half of it the blur of those readings. With seeds 512907364, 647351059 and 792533160
  the first page of infinito goes from 0.253, 0.223 and 0.637 levels to 0.189, 0.170 and 0.390, one in the middle from 0.247 to 0.149, and fractal from 0.535, 0.507 and 0.489 to 0.408, 0.395 and 0.382 (0.380 in the third of infinito, and 0.398, 0.381 and 0.369, without the limits below), in 10 to 35% more processor time. With sixteen for the smallest copies, or a grid of the page twice as fine, nothing more is gained.
- **A stroke is counted by points in these pictures** (`folds` in `Band.paint`): the outline of a star of fractal has a tenth less ink than the sum of its areas, for it folds over itself at each tip, and that made the whole page too dark (0.25 levels of
  the 0.64 above). On the page it would take too long ([left out](left-out.md)), and a picture is drawn once for all its copies.
  That is dear, so there is room for 2 million pixels under such strokes in all of the page (`FOLD_ROOM`), and then the areas are added as before. With half of that fractal and infinito lose it.
  In a crowded band, whose grid is four times finer, each of its squares has its part of the points and not all of them (`Dense.begin`).
- **What is sharper here has a limit in all of the page, looked at before painting**, and each has a page of ours that took 2 to 4 times longer without it:
  - Painting the pictures of eight points (`EIGHT_ROOM`, 20 million pixels). The elements count too (30,000 squares of 3 by 3, 4 and 11 s), and the rows that their sides cross: six strokes of 3,000 long sides took 8 s more.
    The number of sides does not do: fractal has as many, but short.
  - Reading them (`READ_ROOM`, 2 million pixels of the page under copies): 40,000 copies of 14 pixels, 6 and 20 s. Past it the picture is drawn with eight and kept with four, which is read as fast as before and is nearer all the same,
    for its blends were finer: about half of the gain. With half of the room a tenth of the gain is lost, with twice as much there is no more.
  - Their memory (`READ_MOST`, `READ_LONG`): one for a copy of 255 pixels takes 64 MB, and on a page of 3,000 by 3,000 the room for reading is gone after thirty of them.
  - Copies drawn again (`AGAIN_WORK`, 4 million).
- **A picture is read with as many points as see all of it, and no more** (`Mat.points`): each sees two of its pixels, so six need three. With a power of two it was four, and 16 readings in place of 9 were most of the time of a page of many copies.
  Reading with whole numbers was no faster, and two of each four points, on a diagonal, lost half of the gain.
- Its pictures are of up to 2048 points and 128 MB in all (`GROUP_ROOM`). After that they are of 512, and past 1 GB there are no more (`GROUP_MOST`): the copies are drawn one by one.
  One with eight points counts there as if it had four (`Gen.finest`). When it counted whole, two of them took the room of a copy of 240 pixels that came later in the first page of infinito with seed 904417731, and it had two points across each pixel:
  0.262 levels before there were eight points, 0.388 with them, and 0.249 now.
- **Copies stretched each in its own way share pictures** (`STRETCHED`): after sixteen in a page, both sides of a new picture go by powers of two and not only the longer one. A copy whose own picture is already made keeps it: without that, equal copies before and after the sixteen differed (1.19 levels on average and 35 at most, 0.04 and 21 before all this). Before, each proportion had its own. A page of
  4000 small copies of 2000 shapes, none like another, used one thread for 90 s and was left unfinished; it ends in 10 s, with 36 MB and not 362. Other pages made for it, one thread at side 1400: 13.9 → 2.4 s, 4.6 → 1.6, and one that was left unfinished at 31 s ends in 3.8. Against the same pages
  drawn four times larger they are nearer, for the shorter side has more points: 0.263 → 0.214 levels, 0.383 → 0.323, 0.393 → 0.312, 0.185 → 0.156. With 64 in place of sixteen the first ones are most of the time (15 s and not 5 at side 400). The pages of the arena do not have so many: the same pixels.
- They are in `Scene.groups`, once, and go from a list to the one inside it as the functions do. They were also copied to each list that used them.
- **A large copy comes from a picture only if drawing the group again costs much more** (`SMALL`, `AGAIN_TIMES`, `Gen.spent`). A group of nothing but copies costs little more than its own pixels, and a picture of it would fill `GROUP_ROOM` and leave the small copies, which
  need their eight points, with pictures of 512: infinito 0.380 and 1.071. It is so until `AGAIN_WORK` has been drawn again; then it has to cost less than the copy: a point of a picture is
  a quarter of a pixel or a half, so drawing is more exact, and in pages of 3000 to 8000 pixels it takes a half or a third of the time. What a copy
  costs is its sides and elements, and the pixels of the copies inside it that came from pictures (`Gen.laid`). Without those the fractal, which
  is nearly all copies, seemed cheap and lost what it had gained (0.164 → 0.307).
  Only what it draws itself, and not the groups inside it, says whether to draw it again for some more work (`AGAIN_SHAPE`): a page of ours with 300 copies of a group of 30,000 shapes took 5 s more, and ended past the limit
  of time. The groups inside count as shapes until they have a picture, so all the work of the group would be too much: fractal 0.369 and 0.515.
- **A copy may be laid on a finer or a coarser grid, and must always see the whole pixel** (`Mat.points`, `Image.copied`): point by point in a deep layer, which every
  layer with a copy is, and on a coarser grid; the picture may have several points in each. A single point of the picture for
  each pixel leaves jagged edges.
- It is quicker than before from some hundreds of copies on, above all in large pages: 3000 of 130 points at 2000 pixels end in 32 s, and did not in 80.
  With 60 copies it takes the same.
- **Known:** large copies of a cheap group that lie exactly one over another keep the error of blending each side by its mean, as in 0.2.1
  (7.5 levels in a page made for it; from pictures it would be 0.9).
- **Known:** Luminosity over copies of groups of half transparent shapes is farther than with the means alone: 1.8 levels (rms) and not 1.0 in a page made for it.
  Difference over the same shapes is nearer, 2.4 and not 4.8.

Levels of 255 from the new answers of the arena, at 1008 pixels: with a mean for each pixel, with the eight numbers, and also with the sixteen points and pictures from 512:

| Page | 344430630, mean | eight | sixteen | 525608750, mean | eight | sixteen |
|---|---|---|---|---|---|---|
| fractal | 2.451 | 0.591 | 0.485 | 2.498 | 0.913 | 0.853 |
| infinito, page 1 | 0.452 | 0.428 | 0.316 | 0.546 | 0.446 | 0.369 |
| infinito, page 982335 | 0.281 | 0.259 | 0.223 | 0.589 | 0.492 | 0.460 |
| infinito, page 999999 | 0.428 | 0.405 | 0.301 | 0.520 | 0.435 | 0.415 |

The answers of 525608750 were made with 12 by 12 points in each pixel, and not with the 29 to 35 of the arena.

What is left of fractal is a little too dark, all of it alike (0.28 and 0.23). A part is the folds of strokes thinner than a pixel, counted twice ([left out](left-out.md)).

## Clips one inside another

- `Scene.nest`: 64 bits for each pixel, one for each point, and a clip is an *and*. A colour painted under a whole clip is only noted, and a point
  takes it when a later clip leaves it out. So the work goes with the sides of the clips and not with what they let through: cebolla goes from 96 s
  of processor to 34 on the server, with four times the points.
- It is for the first elements of a crowded band, while they are opaque, of one colour and without soft masks. The rest is painted over it as
  always. A clip thinner than a point is not for it, nor a shape thinner than a pixel: a straight one falls on one more or one less of the 8 rows,
  so a rule of 0.05 of a pixel was gone, or 2.5 times too dark.
- **Up to 64 other elements may go before them**, a group whole: they are painted as always and this goes over them. Before, one faint shape at the
  bottom of a band sent all its clips the slow way. In cebolla of seed 344430630 four bands
  of 32 took half of the processor time, and were painted worse: where they change, 1.41 levels from the exact page and now 0.39 (64 of their 128 rows, 8 by 8 points).
- **Only if from there on each clip is inside the one before** (`chain` in `Scene.nested`), as in cebolla. A form with a clip in it, drawn 155 times in one place, is not that: the points are
  a coarser answer than exact coverages on the grid of 4 (a leaning side can be 8% of a pixel off), and `left` ended among the copies. The rest went over one colour for each pixel, and dark dots of the
  copies below were seen at the sides: 7.2 levels off where it changed, and 0.5 without. What goes before is painted on the grid of the whole band and given to the points as it is, for the same reason.
- What comes after them still goes over one colour for each pixel. On the finer grid cebolla was farther from its answer, 0.112 and 0.081 with two seeds, and not 0.082 and 0.067. **Known:** copies of a shape that begin
  among these and go on after them let some of the ones below through. So it is, as in 0.3.1, with many copies of a few clips and a shape when nothing at all goes before them: 70 levels off at
  the worst pixel, and 19 when something does.
- Of each clip a band only looks at the sides near it (`Heights`: how high each 16 sides go), and works out where they cross the rows of points only in the
  slices of 4 pixels where some side goes through what is left of the clip in use (`Nest.cuts`). Judging a side by its whole box, and not by its part in the slice, spared so
  little that it took 9 to 40% longer than without any of this.
- That page at 1008 pixels, two turns, 2 threads of a busy server: 61.7 → 31.0 s, and 112.8 → 49.5 s of processor.

## Translucent layers in 16 bits

- A byte for each colour drifts: every layer rounds the same way, and forty of an opacity of 0.01 are 11 levels too dark. `Layer.deep` keeps
  four numbers of 16 bits for each pixel, in 256ths of a level, and `flatten` gives the bytes back.
- **It is chosen for the whole page, or the whole group, never for a band** (`Scene.pile`: some square of 64 pixels with four
  translucent elements). A choice made band by band left a straight line between a crowded band and the next.
- Translucent is what has an opacity, a soft mask, or a picture with an SMask (`Op.sheer`). **Known:** a group of full opacity with faint things
  inside does not count, if it is painted apart (knockout, or with a blend inside). On a page with a pile, thirty of them leave a line between the
  rows that have something else translucent and the rest: 228 and 217, where 0.1.9 has 217 in all. Counting them is right, but
  `perf_transparency_alpha` takes 1.6 times longer.
- Small pages pay most: some made for it, with little more than four translucent elements, take 1.3 to 1.9 times longer, from 2 to 4 ms and from
  10 to 17.
- Its time is in the memory: a deep layer is twice as large. A band with much over it is painted a few rows at a time (`Scene.slices`),
  so that it fits in the cache. Without that, and without the product of 16 bits by 16 (`high_half`), it was 3 to 6 times slower.
- What a band keeps from one call to the next has a size: with few rows it is smaller, and a whole band must not use it (`Band.rows`,
  `Band.spare_mask`). It is only seen in pages over some 3000 pixels high, where a thread has several bands one after another.
- A plain colour that takes the place of what there is (`Op.replace`, the letters of a text object) goes through `Band.solid`, as the one that mixes does, and `lay`
  fades 32 pixels at a time where the cover is the same. Going through a row of colours, `letras_translucidas` took four times longer, with the same pixels.
- **Flat shapes that blend go eight pixels at a time** (`Band.mix_over`, `mix8`), in the modes that take each colour by itself and need no root or division: the same sums in the same order as `mix`, so the same pixels, and a test compares them in all modes.
  Sixty copies of a group that blends 84 → 28 s of processor; of 19 pages with blends, one in Multiply takes 39% fewer instructions, three from 21 to 24% fewer and the rest up to 9%. Groups of eight with nothing to paint are left out first,
  without writing on them. Only the stretches with something in them are looked at, blended and laid (`inked`): 1,200 thin strokes from side to side of the page have a few points at both ends of each row,
  and going over all the rest twice was four fifths of their instructions. It is not the blending, 3% of them, and from the first point to the last is still the whole row. Nothing of this is in fractal and infinito, where blends are 69% and 32% of the time: their points go through `Band.join`, which already takes the colours of a point four at a time.
- A soft mask is made again for each part of a band: one of 60,000 shapes under 30 faint layers takes 2.1 s at 5000 pixels, and 0.7 before.
- `Paint.point` must stay out of line. Inlined, the loops of every other paint took 10% more processor time.

## Specks on the finer grid

- `Band.paint` is given the pixels of the *page* that an element touches. On a finer grid a rectangle takes its own first and last columns:
  only those two are not whole, and the ones between them were filled up to the pixel. Crowds of specks came out up to 6 times too dark, and a thin
  rule as wide as half a pixel. It is seen in ordinary files: `issue1905` of pdf.js went from 58 to 3.5 levels off in what changed.
- A side that two rectangles share is the exception (`Band.join_sides`): each would cover its part of the point, and the paper would be seen
  through both. Strips of 0.2 pixels that touch came out half as dark, and many programs write gradients so. A side is shared if at one of
  its ends another rectangle has the *opposite* side, and then both go to the same line of the grid. A rule drawn twice has the same sides, not
  opposite ones, and stays exact. All or nothing for each rectangle that touches others was not enough: strips thinner than a point were left.
- **Strips thinner than a point, joined on both sides, do not go to the lines of the grid.** Each point has one strip, the one under a place of the point that changes from row to row (`chosen`), so strips of
  several colours by turns leave the mean of them. On the lines, the same strip had every point if the width of the strips went a whole number of times in it: at 1/8 of a pixel one colour was all that was seen.
  PDFium and Poppler do that still. Thin slanted strips, and thin strokes side by side, are as they were.
- The ends are noted to 1/32 of a pixel. Strips with gaps thinner than that are taken as touching, and come out up to 27 levels too dark on
  average, against 83 before; and upright hairs of 0.001 to 0.005 at random, up to 54, against 106 to 120. A speck with both ends in one place is near itself, so those are never joined.
- Its columns may be none, if both sides are on one line. `Band.paint` must leave there: `lay` stops the engine if it gets an empty row.
- **Specks under a 64th of a pixel (`DUST`) are only added up while they are one tiling** (`Tiler`): each one goes on with its row, always towards the same end, or begins the row
  next to it, always at the same side. So no two of a tiling can lie on each other. What is of another tiling, or of none, is laid over it beyond `DUSTY`, which is right for dust at random.
  A tiling cut between two runs is followed by what `Dots` notes of its beginning and its end. Squares side by side in another order (mixed, or like a chessboard) still leave 93 of 255 of what is below.
- A tiling that covers only part of a pixel and is painted again in the very same place comes out darker than before tilings were known: painted twice, from 12.4 to 19.8 levels off, and three
  times, from 24.7 to 31.3. Each coat is exact now, and one is laid over the other as if they had nothing to do with each other, as with any edge painted twice. Painted once it goes from 6.7 off to 0.7.
- Tried and left out, for dust: a place among the eighths and the finer grid when they lie on others (dust and thin lines at random lost up to 31 levels of their ink on its points, and by
  pieces it was not asked for, so the drawing went by the threads); and to take as a tiling whatever touches the speck before, up to what fits in the eighths that are taken (they grow quicker
  than the ink, so rows of 6 at random were added up until all was black).
- What a speck covers of a point is often less than 1 of 255. It goes up or down by turns (by its number), so that a crowd adds up right.
- The picture of a group is in 16 bits, but the specks (`Specks`) are shared out in bytes: `Band.part` must `flatten` before them and
  what comes next, or all that was under them is lost.

## Strings of letters under a pixel

- Each pixel has parts of many strings, and one painted over another lets through what is below: a patch of text that covers all of it left 40 to 140 of 255. `Gen.join_small` makes one
  shape of those that come one after another with the same colour, up to `MAX_SMALL` sides. If they are translucent, only in one text object, where they do not mix.
- In one shape, two that turn in opposite ways take away from each other. The outlines of glyphs always turn the same way, and so do the bars of `Gen.smear`.
- Not in a run of specks: `Gen.hold` counts them in the list one by one, and in the pixels they are shared out anyway. The labels of abismo that are wider than a speck are joined: against the page
  drawn 4 times larger by 0.3.2, what changes went from 1.99 to 0.80 levels in two of its writings and from 2.47 to 1.01 in the other two, in the same time.
- A string has many more sides than its box shows, so `Scene.detail` looks at how many it has (`dense`): none is painted with the specks on the pixels of the page. Before that, two writings
  of abismo had their labels on the finer grid and two did not, and joining the strings changed which: two came nearer to the large page and two went from 1.0 to 1.9 levels off.
- **The specks over such a string go with it to the grid 4 times finer if they lie at random**, as those of abismo: left on the pixels of the page, two of its writings go from 1.2 to 1.8 levels off. If each begins where
  the one before ends, as the cells of a heat map, or if the grid is only twice as fine, the strings are painted first and apart (`Band.under`), and the specks on the pixels of the page: on the finer
  grid cells of 0.1 to 0.3 pixels went from 0.3 to between 12 and 36 levels off, and cells of 0.4 with gaps on a page of 1600 x 1600 from 3.2 to 7.0. Cells written in no order are known because each is of the size of the
  one before and a whole number of times that size away from it (`tiles`): cells of 0.2 to 0.8 pixels were 7 to 13 levels off, and are 0.3. Under 1/32 of a pixel of area they stay on the finer grid: on the pixels of the page those of 0.1 go from 23 to 47.
- A bar of `Gen.smear` is as long as its string and has its ink, so it is lower than the letters. Rows of letters that touch but leave most of their advance empty are still seen as grey.

## Known limits

Found in the review of [PR 32](https://github.com/rafadc/sanguina/pull/32), with pages made for it. The times come from a server
with other work, so they are approximate.

- **The mask of a run of specks is only made when it pays** (`Gen.dear_mask`, `speck.blood`): when the specks listed since the last
  run cost more than the clips that the mask lacks. It goes on from the last mask of that thread, and not from the first clip. In
  0.1.9 each run made it whole: a page that adds one slanted clip in each piece of 1 MB was 3 to 5 times slower than in 0.1.8.
  The decision looks only at the piece: it begins with a credit of one speck for each 32 bytes, and counts the clips since its own last
  run. In 0.2.0 and 0.2.1 it looked at what the thread had from other pieces, which are others each time, so the giant page had some
  4% of its pixels one level away from one run to the next. What it costs: under many clips that are the same for the whole page, a mask
  dearer than that credit is never made in a piece where the thread would have had it. With 60 slanted clips over 114 MB of specks, 0.18 → 0.24 s,
  but it is about twice under 30 to 60 clips as wide as the page with short specks: 10 → 18 s of processor time with 60 clips and 57 MB, and
  421 → 721 MB of memory with 30.
  The same page is the same each time *for one number of threads*. `dotted` (`pieces.blood`) still counts them, so a page near its limit
  is drawn one way with 3 and another with 8.
  Without the credit abismo took 12% more time and 16% more memory.
- A zigzag of 560 MB, partial in both, takes 36.6 s against 12.9 of 0.1.8.
- Memory can grow: 560 → 886 MB, 627 → 926 and 1191 → 1718 in three pages made for it.
- The cost of a group (`Gen.spent`) counts sides and elements, not the pixels they paint. A copy of 160 to 260 pixels of a group of 68,000
  sides and 30 blended sheets seems dearer than its picture, and is not: if each has other proportions, no picture is used twice, and the page
  takes up to three times the processor time (4 copies at 600 pixels, 8.3 → 25.3 s). To wait until a picture is asked for a second time was not tried: the first copy would be
  drawn in another way than the rest, and the hard pages would have to be measured again.
- A chain of thousands of clips under many shapes uses up the time of the page, and ends partial.
- The arena writes its pages in other ways too, with the content in a Form or in a group. Up to 0.2.0 one thread ran it and nothing was
  painted before the end; now it goes the way of the page ([threads](threads.md)). What is still run by one thread: a huge content in a
  cell of a pattern, in a letter of Type 3 or in a soft mask, and one named by another content that is in pieces already.

  By turns with 0.2.0, 5 threads, on a server with much other work (1000 pixels, seed 525608750):

  | Page | 0.2.0 | Now |
  |---|---|---|
  | abismo in a Form | 6.5 s, 2.45 GB | 2.8 s, 1.19 GB |
  | abismo in a group, in ASCII85 | 6.2 s, 2.51 GB | 3.8 s, 1.57 GB |
  | helipuerto in a Form, in ASCII85 | 41.5 s, 4.16 GB | 15.1 s, 1.96 GB |
  | helipuerto in a group | 37.9 s, 4.13 GB | 17.5 s, 1.89 GB |

  The same pages as the page's own content take 2.8 to 3.2 s and 14 to 18 s in both. The drawing in a Form is now that of the page: abismo is
  0.09 levels from it, which is what two of its writings differ, and was 0.52.
- cebolla in a form that is one Flate stream takes 454 MB, and in 0.2.0 325: `inflate_wide` needs about 120 MB to work in, and now forms
  use it too. Without it, 202 MB and not 326 at 100 pixels; the drawing itself takes the same.
- One in ASCII85 over Flate, as some of those writings, is unpacked by one thread ([ideas left out](left-out.md)).
- gigapixel is one Flate stream with a predictor. With fewer than 4 threads a single one inflates it, and that is most of its time; with more, many do
  (`MANY_HANDS`, in [threads](threads.md)). Its rows take the five predictors by turns, so `paeth4`, which wants four rows of Paeth together, never serves there.
  Half of the samples are in `huffman`. The predictors were 46 for each 100 of those, and are 32 since the pixel on the left stays at hand and
  Paeth is chosen with fewer steps that wait for it (`nearest`): some 7% of the page.

**Change this card when** the way of one of these pages changes, or after a round whose times are far from the table.
