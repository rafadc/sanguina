---
type: Engine note
title: Budgets of time and memory
description: Which limits there are, who looks at the clock, and which parts do not look.
---

# Budgets of time and memory

## Time

- A page has 30 s (`LIMIT`, `app/main.blood`), or the seconds that `SANGUINA_LIMIT` says. It was 80, for the arena gives 90 to a monster, but
  it cuts its hostile files at **45 s** (`LIMITE` in its `estabilidad.py`), and there a partial page counts as held: forms that draw the next one ten times, 15 levels
  deep, used up the 80 s. The slowest hard page, firmamento, takes 6.7 s on an M4 and some 10 on an M1 Pro. What the checks draw on a slow server asks for 80.
- The same deadline is in three places: `Gen.deadline` for reading the content, `Scene.deadline` for painting, and `Doc.until`
  for what only has the document at hand. `Doc.draw` (`page.blood`) sets them and puts the counters of the page back to zero.
- A page may end after its deadline: each painting has at least 3 s (`GRACE_NS`, `Scene.paint`), so that what was read is
  seen. A batch or the picture of a group is a painting too.
- Annotations have their turn even if the content was stopped (`Gen.annotations` clears `stop`).

Who looks, and at a cancelled drawing too:

| Where | When |
|---|---|
| `Gen.tick`, `interp.blood` | every 2048 units of work; `tick(2048)` looks at once, for what is dear |
| `Gen.text_in`, `font.blood` | each 8 letters that a font had not been asked for: the program of one may have two million steps |
| `Gen.forget`, `Gen.run`, `interp.blood` | after each batch, and a unit for each 4 KB of a content that is run: a form of 160 MB of blanks, drawn many times, has no operators |
| `Band.run`, `scene.blood` | every `LOOK` units: pixels and sides. Groups that are open then are still blended for `CLOSING_NS`, so that a page all in one group shows what was painted, and then dropped: 590 of them in Multiply took 20 s more |
| `Band.paint`, `scene.blood` | before each row of a shape that `Dense` counts. The rest of the shape is left out |
| `late`, `later.blood` | long Flate pictures, JPEG (`Jpeg.over`), Brotli, pictures read together, the rows of CCITT, the packets and blocks of JPEG 2000, the pictures that keep only what is seen, meshes and functions asked for each pixel |
| `Room`, `jbig2.blood` | every 4 million units of work (`spend`) |
| `Scene.look`, `Band.apply_clip`, `scene.blood` | every 64 clips of a chain, and every `LOOK` sides of one. The mask of a chain that is cut hides all, and is not kept |
| `eval`, `func.blood` | each time that a calculator of more than `DEAR_STEPS`, or a table with more than that many samples around a point, is asked, for whoever asks: the thousand steps of a gradient and the rows of a shading did not look. Past the time a calculator says 0 and a table its nearest sample, and `any_cut` makes the page partial |
| `Doc.spare_time`, `doc.blood` | before each function, colour space or profile, and each of the maps of codes that are built one on another (`Doc.cmap`: up to `MAX_PARENTS`, with `MAX_SPACES` rows of spaces of codes among all, and past either the page is partial. Of too many rows the shortest stay: a file with 200,000 of four bytes and a last one of two, the only one that its text uses, lost that one. Each letter looks for its row by halves, and one by one only among those with holes, as `<8140> <FEFE>`, up to `MAX_HOLED`) |
| `Doc.spend`, `nav.blood` | links, outline, labels and properties, with a time of their own |

An array or dictionary has a limit of things (`MOST_ITEMS`, `obj.blood`), and so have all of a document (`ALL_ITEMS`). One past it reads as `LOST`, and `skip_rest`
goes to its end without reading it, so that what comes after it is still there. That has a limit too (`MOST_SKIP`: a file has twelve of 240 MB), and past it what is around the list
is lost with it. In a document whoever asks for it is told (`Doc.resolve`), so only the
pages that need it are partial; the content of a page and the tables of characters are read with a store of their own, which says it with `Store.full`.

A dictionary with more than `MANY_KEYS` has the order of its keys after it (`Store.sort_keys`), half as many things again, counted in `ALL_ITEMS`. Without it each search
went through the list: 64,000 fonts used once each took 9.7 s of processor and take 3.2, and a form with 8,000 fonts drawn 4,000 times, up to 6 s and now 0.9. Who goes over the
keys in order still finds them as they were written, also those that are there twice. Two million keys take 0.6 s more to read.

The outlines of letters are kept for the whole document up to 8 million numbers, 64 MB, in one font and in all (`MAX_OUTLINED`, `font.blood`). Past it they are forgotten and made again for who asks
for them (`Font.forget_outlines`), so nothing is left out, and a place in `Font.paths` is only good until another outline is asked for. The program of a letter has two million steps, up to 32 MB of
outline: 255 letters that call themselves took all the memory there is. Leaving out those past the limit made `glifos_compartidos` of the arena partial, which is a valid page of 1,500 letters with 50,000 points.
A string is always painted whole, up to `MAX_EDGES`, 2.1 GB. Painting a long one in parts of 4 million sides was tried and left out: it took a quarter of the memory, but where two parts meet in a pixel
their inks are laid one over the other and not joined, up to 51 levels farther from the answer, and a string of a hundred million letters in one place went on until the clock, for nothing was ever too long.
But a thread that makes a piece of a content leaves a string of more than `LONG_STRING` sides to who joins the pieces (`Gen.heavy`), or each of them would hold those 2.1 GB.
The pieces of a Type 1 font (`/Subrs`) are kept by their number in a map, not in a list with holes: one with the number 65535 alone made 1.5 MB of a few bytes, for each font.

A mesh of patches has a limit of its own besides the clock: 60 million cells (`Canvas.fuel`, `shade.blood`). A patch that does not fit in what is left of them is
not drawn, and the page is partial. `Canvas.patch` counts the cells of each way by the length of that way. A way that bends, or four colours
out of one plane, ask for more, up to the count of the longest way: by the length alone, thin patches with curved short sides left ten times more seams
between neighbours, and the colours of a function across them were wrong by more than 8 levels in 60 times more pixels. With one count for both, 3,500 strips a pixel
wide and as tall as the page spent 57 million of the 60, and 12 s.
What is left between the chords of a side that bends and those that it has by its shape alone is painted too (`Canvas.side`), so the two patches that share it meet, however each is cut.
It is at most 512 thin triangles for a patch, and is not counted as cells.

An inline image is gone over once only to know where it ends (`Doc.coded_end`), and a Flate one is inflated for it, some 256 KB at a time. If the data has no end
it is looked for up to the end of the content, or to where that seems to end it (so an end only counts with `EI` after it and no other `BI` before), and so in each of the next ones: `ASTRAY` (`interp.blood`) is how many bytes a page may lose so. Past them only the letters
`EI` count, as they do for the filters that have no end of their own.
An `EI` with a sign and binary bytes just after it, in a filter that is not followed, only counts if there is no better one up to the end of the content. What was gone over in vain for that
is added to `astray` too, and past `ASTRAY` the first one counts at once: 100,000 such pictures take some 4 s.

Who does **not** look, as read in the code and not measured with a hostile file:

- A whole stream in `inflate_told`, and `ascii85`. They only have limits of size.
- `Scene.func_tiles` (`shade.blood`) looks at the clock but not at whether the drawing was cancelled.
- With a deadline of 0 there is no limit, and then `Gen.tick` and `Scene.paint` do not look at a cancelled drawing either.

## Contents one inside another

- Each one is a call inside another, so the limit is the stack: 8 MB in the main thread and in those of the tasks. Without a limit (x86-64, optimised) forms and groups were drawn at a depth of
  1800 and stopped the engine at 2400; soft masks and Type 3 letters, 1200 and 1800; cells of patterns, 500 and 800. That is why `MAX_DEPTH` is 600 and those that are not forms
  count as three (`HEAVIER`). On a Mac what breaks is 3.2 times farther for forms and 3.5 for cells, optimised, and 2.0 and 2.5 with `--dev`. Measure it again before raising it, or if what a level
  keeps on the stack grows.
- It was 110, passed without a word.

## Layers

- What `Doc.hidden` says of a layer is kept for the page, by its reference (`Gen.veils`, up to `MOST_VEILS`), and goes to the children of a `Gen` and back. A page may ask thousands of times
  for the same one, and each time may look at thousands of members: `ocmd_miles`, 27 s of a busy server → 0.05.
- It is not kept if the answer was cut short or the time was over, because then it is not the answer.

## Tables of many inputs

- A point between the samples of a table has two of them in each input: 65,536 with 16 inks. A picture of 300 by 300 of noise in 16 inks took 20 s.
- `Convert` (`image.blood`) keeps the last colours by their samples, also when they are too many for a number (`WIDE_MEMO`): one flat colour of 16 inks
  took 15 s, and is asked for once.
- A picture whose pixels times the samples around a point (`table_work`) are more than `MOST_AROUND` is read from few of them: one more than inputs
  (`Func.across`), and only in the points that lie between two samples in more than `FEW_BETWEEN` inputs. An ink that is not there, or is whole, does not
  count, so real pictures, with some four inks in each place, are read as always. It is exact if the table is a sum of one part for each ink. In a random
  table, the worst one, noise in 13 and 16 inks is some 20 levels of 255 away on average.
- **That is decided before the picture is read, by its size and its tables, and never by the clock**: the same file has the same pixels on any computer and
  with any number of threads. Such a page is not partial. The clock is only the last limit, for many pictures, and then the page is partial.
- Only pictures of samples do it. The colours of fills and shadings are read from all the samples until the time is over.

## Pictures of groups

- A small picture of a group is made from a larger one ([monsters](monsters.md#copies-of-a-group)). A page may ask for a picture for each shape of each group, and
  each costs some 70,000 pixels where it cost 4,000. `Gen.enlarged` counts them: up to `EXTRA` they come from 256 pixels across, up to twice as many from 128, and
  then from 64, as all did before. **It counts pixels and never time**, so a file has the same pixels on any computer and with any threads, and the page
  is not partial.
- It goes down by steps so that the change is not seen, and far away: some 400 pictures. With all of it spent from the start no pixel of fractal changes by more than 2 levels, and pages
  of copies of crowded groups not at all, for there the grid is finer already. Only a group with detail thinner than a 64th of it, and not crowded, would change.
- At the most it adds some 3 s of processor: a page of 4,000 copies, all of other proportions, takes 4.8 s and not 2.4.
- **The first ones come from 512 pixels, with a limit of their own** (`FINER`: pixels, 100 for each operation, and one for each 8 pixels that they paint), and never those of a group that is dear by itself (`DEAR`).
  Without what they paint, a group of 1,000 translucent rectangles as large as itself went from 45 s, whole, to the end of its time. One that alone passes the limit is read again for a small picture.
  With only the limit of pixels, 4,000 copies of 9,000 rectangles went from 17 s of processor to 37, for few pictures and each twice as long; so it is 2 or 3 s more. fractal needs 10 such pictures.
- **The eight points across each pixel of small copies cost up to 12 s more of processor** in the worst page found, with their limits (`EIGHT_ROOM`, `READ_ROOM`, in [monsters](monsters.md)). A page that ended just before the limit of time may now be cut.
  An isolated group of 300 small rectangles, turned, on Linux with 3 threads at side 1000, 0.3.2 and 0.3.3: 2,000 copies of 27 pixels 8.3 and 18.5 s of processor (3.6 and 7.6 s), 500 of 60 pixels 9.6 and 21.4 (3.7 and 9.7),
  and 150 of 120 pixels 6.7 and 16.6 (2.6 and 7.1). With one thread and the 30 s of always, 9,300 copies of 27 pixels were whole in 3 runs of 4 with 0.3.2 (27 to 30 s) and partial in 4 of 4 with 0.3.3;
  with 7,800 or fewer both are whole, and with 12,000 both partial.
- **Copies inside pictures are read between sixteen points up to `SHARP` points** in all the page, and then between four. fractal reads 12 million, infinito 8.
  Nor is it done where the grid is finer than the pixels of the picture.
- What each pixel has in it is kept always, before and after: it costs the same in all, and without it the change would be seen.
- `GROUP_MOST` is the end of all of them: 1 GB. There was none, and 20,000 copies of one small group, each with other proportions, passed 2 GB.

## Memory

- One limit for each thing is not enough: a small file can use one object thousands of times. That is why there are sums for
  the whole page: bytes unpacked (`MAX_INFLATED`), samples of functions (`MAX_SAMPLES`), nodes of profiles (`MAX_NODES`), precincts of JPEG 2000 (`JP_LAID`) and
  pixels of pictures (`MAX_STORED`, `Scene.crowded`). See 78919e5 and [PR 9](https://github.com/rafadc/sanguina/pull/9). A new
  thing that a page can repeat needs its sum.
- **A function of type 3 may join 50,000 others** (`MAX_PIECES`): `Doc.nums` reads 100,000 numbers of a list, and /Encode has two for each piece. Each piece counts in `MAX_SAMPLES` too, and all the functions of a page join a million at most (`MAX_JOINED`): each has its own copy of its list, and a thousand that name one of 10,000 took 236 MB. The piece of a value is found by halves (`Func.piece`), so many cost no more time than few.
- **A content may be longer than any other stream.** What comes out of a stream has 1 GiB (`MAX_STREAM`), and a content 1.6 GB (`MAX_CONTENT`), of one stream or
  of many. Up to 0.3.0 one stream alone had the first limit, and in one of its writings helipuerto is a form of 1.02 GiB: its last strokes were missing. In 32
  writings, of 8 seeds, it goes from 0.82 to 1.02 GiB. Only the last filter has the longer limit, and what a content of many streams has already
  counts, so less can be in memory at once than when each of them had 1 GiB for itself. A form run by the thread of a piece keeps 1 GiB, for there are many at once.
  With fewer than 3 threads one of them inflates, and its buffer only doubled: 0.7 GiB and then 1.4, both there while it was moved. From 64 MB on it grows to what
  the whole will take if the rest swells as what is out (`Inflate.more`).
  To read a content little by little would take less memory, but it is not a small change: the pieces are cut, and run again, from anywhere in it, and a `q` may be
  closed 1 GB later.
- What is drawn from a picture is not its size. A picture of 80,000 by 80,000 that is magnified was kept whole, one byte for each
  sample: from `MAX_WHOLE` samples on, only what falls in the page is kept (`Place.own`, `image.blood`).
- A thing that a file names many times is there once: the symbols of JBIG2 are numbers of `Jb2.pool`. Each dictionary that brought
  those of another copied them, and a file of 200 KB took more than 6 GB.
- **A limit of memory counts what is there at one time.** The first version of `Room` took from it the bitmap of each region and never gave
  it back, so valid scans in stripes lost their end, or all their letters. Now `Jb2.run` gives back at the end of each segment all that is
  not kept. What does not go down, as `Room.work`, is work, and goes with the size of the picture.
- The memory of a JBIG2 is four times its pixels, for a halftone with cells of 2 by 2 (`JB_TIMES`), and never over `JB_MOST`: a halftone with
  cells of 4 by 4 or less in an A0 at 600 dots per inch does not fit, and its page is partial.
- Threads that unpack at the same time share these limits (`Doc.share`): blocks and precincts of JPEG 2000 (`JP_BLOCKS`, `JP_PRECINCTS`, for the tiles
  that go together, `Jpx.asks`) and the bitmaps of JBIG2. `JP_LAID` is work: the precincts of all
  the tiles of all the pictures of a page. A header of a few bytes can ask for all of them, so an empty one has to be cheap: its trees are made
  when a packet brings something (some 3,400 of the 4,800 instructions that each took were for them). What does not fit in a part is read again by the thread that has it all.
- Limit the work, not only the memory: a picture drawn 4,095 times took 378 s before it looked at the clock
  ([PR 14](https://github.com/rafadc/sanguina/pull/14)), and a progressive JPEG up to 4.4 GB
  ([PR 16](https://github.com/rafadc/sanguina/pull/16), 259ebe7).
- **Before lowering a limit, look at how near the largest valid files come to it**, the hard pages of the arena too. The one of steps of a
  calculator (`MAX_STEPS`) went from 4 million to 1 in 0.2.0, and enigma, with 1.1 million, came out blank. It is the clock that holds a
  long calculator, not that limit.
- **What is set again must not be kept again.** Each `gs` with a `/D` of 50,000 lengths took 0.4 MB: 0.8 GB for 2,000 of them. Now the pattern of a list is
  read and kept once (`Gen.dash_ids`), and the one that is set already is not kept again, by `d` either (`Gen.dash`),
  nor a long one that was set before (`Gen.dash_sums`): 400 copies of a form with one of 50,000 passed the limit. `MAX_DASHES` is the limit of the page, for both:
  more than 16 million lengths of different patterns stop it, and it is partial. 400 patterns of 50,000 do so; when `gs` had no limit they were drawn, with 556 MB.
  Both take all the lengths of a pattern: valid pages have long ones. What each stroke has to know of it (`Cadence`: its sum, its longest gap and where the phase falls) is worked
  out once for each pattern of more than 64 lengths and kept (`Gen.cadences`), and once for all the lines of a path. A path of 300,000 lines with one of 50,000
  lengths took 77 s, and takes 2. Up to 0.3.0 as many strokes apart went through all of it each, so `d` took only the first 1,000 lengths and did not say so. Now
  300,000 strokes with 50,000 lengths take what they take with two (23 s of processor in one thread, 21 of them to paint), and with `gs`, which did not end in 30 s, 20.
- A stream whose length lies ends at the next `endstream` or `endobj`. Each word is looked for by a `Next` (`doc.blood`), that remembers its last search: a file of
  80,000 streams that never end was gone through once for each. Forwards, backwards or mixed, a word that is nowhere is looked for once. It remembers
  one stretch only: streams read by turns from two long stretches, each closed far away, are still looked for each time. `endobj` is looked for
  only up to the next `endstream`: without that, 160,000 streams that end well, with one `endobj` half way, took 48 s instead of 0.5.
- A page of millions of elements is painted and forgotten every `Doc.batch` elements (`Gen.forget`), in a form too, and in a group that
  changes nothing (`Op.loose`: opaque, Normal, not isolated, not knockout, without a soft mask). In any other group, or once there is
  a soft mask, the whole list stays in memory up to `MAX_EDGES` (`Gen.may_forget`).
- **What a batch cannot free must not ask for the next one.** The sides of the clips stay (`Gen.extra`). They were counted, so past
  `Doc.batch` × 8 of them there was a batch, with all of them copied, after each operator, and the clock is looked at each 2048: a file of 1 MB
  with 14 million clips in the page did not end in 0.2.1. Now it takes 12 s, with the same 2.2 GB.
- Each thread of `Gen.run_pieces` has a copy of the clips and dashes of before. Over a million (`MAX_COPY`) the content is not cut: a form
  that leaves two million clips, drawn 50 times, passed 6 GB.
- The peak of the hostile files, 3.1 to 3.5 GB, moves from round to round with the same engine. It is not a regression by
  itself: compare the rounds in [results.jsonl](../../test/arena/results.jsonl)
  ([PR 21](https://github.com/rafadc/sanguina/pull/21)).

To find what does not look at the clock, run the hostile files with `SANGUINA_LIMIT=5` and see which one takes longer: PR 16 did so.

**Change this card when** a limit of a whole page is added or removed, or something new looks at the clock or stops looking.
