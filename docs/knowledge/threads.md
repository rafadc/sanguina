---
type: Engine note
title: Threads
description: What each thread copies, what is shared, and what is forgotten when a field is added to Doc.
---

# Threads

## Where they are

- Painting: `Scene.render` gives out bands of 32 rows. The scene is only read, and each worker has its own buffers.
- Reading a huge content: `Gen.run_pieces`, that of the page or of a form alike, for it is `Gen.run` that calls it. The header of
  `pieces.blood` tells the three steps. A piece is not cut again (`Doc.piece` is out of reach meanwhile), nor is what is `Gen.apart`: cells,
  letters and soft masks. So a form inside another, or drawn a hundred times, never has more threads than one.
- **What a form goes on with from outside is not in its content, so `Piece.scan` does not see it.** The graphics state goes to each piece in its `Snap`, but what `Gen` keeps besides does not, unless `Gen.arm` copies it.
  A form is not cut inside a text mode that clips (4 to 7), a text object that is open, or a group that blends in inks (`Gen.press`): up to 0.3.4 it was, and gave other pixels with several threads.
  Known and not mended: strings of letters under a pixel are joined in one shape (`Gen.join_small`), but not over a cut, of a page or of a form: some 24 samples of a page of 200 by 200, by up to 65 levels.
- **There are no rounds in `pieces.blood`.** The threads take pieces from a channel and give them back by another, and the main thread joins them
  in order. At most `AT_ONCE` wait to be joined, so that the memory has a limit. The main thread lends its place while it waits in `recv`:
  it comes back only when some thread stops. Making pieces itself meanwhile gained nothing ([ideas left out](left-out.md)).
- For that the threads see the document while the main thread changes it. `Parts` has the fields of `Doc` without the bytes of the file, and `Doc.trade`
  changes them for those of a `Doc`: a view of `d.file` would forbid any change of `d`. **A new field of `Doc` goes there too.**
- In `wide.blood` two batches (`Wide`) take turns: one is written while the next is inflated. The last 32 KB of each go on to the next before the rest is written.
- **A strand of `wide.blood` that began in a false block costs only itself.** The first of a batch knows where it begins, so it is right; each one
  that is used begins where a right one ended, so it is right too. One that does not fit had begun where no block does: it is skipped, and
  the one before does its part, or the stream had ended there, and then nothing after it counts. What comes from before the beginning of the stream is
  looked for when the first strand has done all its part, also that of its neighbours. Before, that threw away the batch, and 88% of gigapixel was left to one thread. After stored data a block begins
  in a whole byte, and a strand may begin there.
- When the first strand of a batch of a huge picture cannot go on, one thread goes on for `AGAIN` bytes and they try again (`long_rows`).
- **A strand from the middle costs about 1.7 times what the same bytes cost in order**: gigapixel whole, with 3 threads on a shared x86-64, 59.6 s of
  inflating added up over the threads where one took 35.5, so 22.4 s on the clock, and the other parts of the page, that shared the processors, ate that gain
  (62 → 61 s in all), and its own memory went from 0.2 to 1 GB. So with fewer than `MANY_HANDS` threads, 4, one inflates and the others have the rows.
  With 8 threads on 8 busy processors, one round: 80 → 53 s on the clock, 137 → 191 s of processor and 0.2 → 1 GB of its own.
  **The 4 was measured** on an M4: gigapixel by turns with two engines that only differ in that, three turns each, one strand → many:

  | Threads | s | s of processor |
  |---|---|---|
  | 3 | 8.05 → 7.48 (−7%) | 14.5 → 19.5 |
  | 4 | 8.36 → 6.60 (−21%) | 14.8 → 20.5 |
  | 5 | 8.39 → 6.02 (−28%) | 14.9 → 21.4 |
  | 6 | 8.42 → 5.70 (−32%) | 14.9 → 22.4 |
  | 8 | 8.63 → 5.58 (−35%) | 15.1 → 24.5 |
  | 10 | 8.44 → 5.70 (−32%) | 14.9 → 25.4 |

  Its own memory goes from 45 MB to 1 GB with any of them. A computer that has only 4 processors has not been measured.
  With the bound at 4 (PR 53) and 4 threads, gigapixel went from 8.16 to 6.40 s, and another huge picture, of 13000 × 13000 in RGB, from 0.81 to 0.29 s, with 459 MB
  of its own and not 44. With 1, 3 and 8 threads nothing changed. `Doc.cells` asks for it, and not `wide_rows`, so
  that the tests use the strands with 3 threads too.
- A strand that has all it may hold (`MAX_STRAND`) stops there. It did not begin in a false block, and to begin again at each block after that one took a
  content that swells to 1 GB twice the time.
- `Doc.decode_together` inflates in many threads what is read whole, from `MIDDLE` bytes. Pictures that are read together do it only while they
  are at most half as many as the threads (`Doc.share`).
- A lattice (ShadingType 5): each thread draws some rows on a canvas of its own as large as they are (`Slab`), and they are put one over another in
  their order (`Canvas.lattice`).
- Patches (ShadingType 6 and 7) go the same way, `PATCHES` or more at a time and up to 16 times as many (`patches_each`: a part has them all in memory, and a PDF of 31 KB took 1.2 GB with no limit), if none takes a side from the one before: then each has the same bytes and a thread may begin anywhere.
  Their limit of cells is for all of them in order, so when those of a round may pass it, nothing of that round is kept and one thread goes on from there.
  A real page with 13,068 patches: 39 → 17 ms with 8 threads, 39 → 20 to 23 with 4, with the same pixels and 3% more processor time in its document. The stream of a mesh is inflated by many threads too.
- **With inks or other amounts that are colours only at the end, the marks of what was painted have to go on with the pixels** (`Canvas.on`). They did not, and a lattice of over
  40,000 vertices in CMYK came out blank with more than one thread.
- **The streams of a content share one buffer** (`Long`), that takes room once: what is out for what was read, times what is left to read of all of them. Up to
  0.3.0 each long stream guessed alone, and counted as its own what the ones before had given: from the second on it asked for much more than all the content, up to the
  limit, and moved everything again. On Linux, 4 threads on 2 processors, only unpacking a writing of helipuerto in 40 streams, 0.8 GB:
  1.69 → 1.03 GB, and 17.4 → 11.4 s of processor, of which the system 6.6 → 2.7. On the Mac the whole page (writing 1 of seed 512907364),
  five runs each by turns: 494a48e has a peak of 9.1 GB and takes 2.96 s, and with this change on that same commit 2.1 GB and 1.63 s. The drawings are the same, and whole.
- **A page far down in a tree of very many levels** (`skim.blood`). Each level of infinito is an object in some stream of objects, by lot, so all of them have to
  be unpacked, and one thread parsed their three million objects to use two numbers of each. After 24 levels, threads unpack them and leave
  12 bytes for each object: whether it is a level, its kids and how many pages it says. Going down is a walk over that table, and only what is given to the
  page is read whole. A mark every 1024 levels lets the next page start near. What is odd, ciphered or not in the table goes the old way.
  Finding page 982,335 and drawing it at 16 pixels, five turns on a busy server, 2 threads: 8.0 → 6.3 s in the middle and 4.2 → 3.1 at best, 0.77 → 0.32 GB;
  the next pages 0.92 → 0.26 s, nearly all of it drawing. With two threads it takes more processor in all (4.2 → 4.9 s at best): the gain is in sharing it.
  `Doc.page_size` and the links have no threads and skim alone.
  The header of a stream may name one object millions of times: no more are kept than the table has in that stream. The threads stop at the deadline of the
  page, and then the old way finds it.
- The strokes of the letters of a string (`Gen.ink_letters`). The letters wait until the string ends, or until they have `INKED_ALL` parts, and are painted in their
  order, so the list is the same as by one thread. Only strokes that depend on nothing else wait: plain colours, no dashes, no transparency.
  One with more than `INKED_PARTS` parts, or too wide, does not wait, and those that wait are painted before it. From `INKED_FEW` parts on it is
  worth it: waking the threads takes as long as some six Latin letters, and with no limit pages of strings of two letters took 50% longer. Word writes its false bold so, a string for each word.
- Unpacking: pictures (`later.blood`), also while the content is still read ([pictures](pictures.md)), a long Flate stream (`wide.blood`), a JPEG (`leap.blood`, or by its restart markers),
  the tiles of JPEG 2000 (`jpx.blood`).

## Doc is copied by hand

`read_some` (`later.blood`), and `Gen.in_pieces` and `make_all` (`pieces.blood`), write `Doc { file: ... }` field by field, and `Gen.send`
(`later.blood`) writes a `Parts`. **A new field of `Doc` that matters has to be added in the four.** If not, it silently has its default value there and nothing fails to compile. It
happened with the clock and with `short`: [PR 14](https://github.com/rafadc/sanguina/pull/14) warned of it, a6f4e6b corrected
it.

What each thread has:

- Copied: the objects read so far, the table of references and the cache. In `pieces.blood` also the fonts of the system.
- For each form that is cut they are copied again. So `Gen.run_pieces` wants a content as long as a part of the copy (`COPIED`), and after
  `MAX_VAIN` contents that could not be cut it tries no more in that page.
- What that costs: a form that is one huge path cannot be cut, and drawn 5 times it is read 4 times for nothing (9.1 s in 0.2.0, 14.6 now). A
  huge form that is clipped away, drawn 400 times, ends sooner (51 s, now 35) with 1.7 times the processor time.
- That copy costs. From `MAX_COPY` objects, or if the work saved is less than the copy (`WORTH`), there are no threads. So a
  document with a million objects can be slower in a page that looks simple.
- In `pieces.blood` also the sides of the clips of before the piece (`Gen.old_edges`), and a page of 48 bytes a pixel for the
  runs of specks, only up to 2 million pixels (`MAX_DOTTED`) and if the content has 16 bytes for each of them (`Doc.dotted`): with
  less, those pages would take more than the list.
- What a run takes counts for `Gen.long_enough` and for `Gen.after`. If only one of them knew it, each piece from then on would be run
  again by the main thread alone: helipuerto went from 1.8 to 3.7 s.
- **What a group has cost is only known by the main thread** (`Gen.spent`), and that decides whether its next copy comes from a picture. A piece
  with a `Do` is always run by it, and so is one where a letter draws a group. The key of a group (`group_key`) must be the same when a piece is
  run again: the dashes go in it by what they are, not by their place, which changes.
- **`group_key` has all that a group takes from outside**, or a copy is drawn with what another one had: all of `Gs` but what `group_picture` puts itself, and the
  resources where its names are looked for (its own or those of whoever draws it, and `Gen.spare`). A new field of `Gs` goes there too.
- `Gen.laid` has what a run of specks hides from the list. Without it a huge group read in pieces seemed cheap, and was read again at each copy.
- Shared: the bytes of the file.
- Smaller budgets: `samples` and `nodes` begin high, so that all the threads together do not keep many times the limit.
- What does not fit in that budget is read again by the main thread. The result must be the same as with one thread, and tests
  compare reading in turn with reading together (`waits_the_same` in `later.blood`).

## Rules that are not written elsewhere

- Threads inside threads: only the first picture, the longest one, may use many threads for itself (`Doc.alone`).
- No atomic inside `Doc`, nor in what it holds: it made everything a tenth slower. The reason is in the comment of `Tasks`,
  `prof.blood`.
- `Prof` cannot be shared. Each thread takes a `twin` and they are joined at the end.
- A font is out of the list while its letters are shown, because it is too large to move. A glyph that uses its own font finds
  it away: ask `Fonts.has` first.
- With a single thread the reader cannot leave a drawing halfway ([PR 6](https://github.com/rafadc/sanguina/pull/6)).
- A page drawn at once after one with several pictures takes up to 1.5 times longer, and the engine does nothing more. What
  fits is that the processor lowers its speed with many cores at work; the speed was not measured (36ce727,
  [PR 16](https://github.com/rafadc/sanguina/pull/16)). Leave a pause between pages before looking for a regression there.

**Change this card when** a new part uses threads, or `Doc` is copied in another place or in another way.
