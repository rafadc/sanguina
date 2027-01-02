---
type: Engine note
title: Pictures that wait, and JPEG from the middle
description: Which pictures are unpacked together, which are not, how those side by side share a pixel, and the trap of reading a JPEG from the middle.
---

# Pictures that wait, and JPEG from the middle

## Pictures that wait

While the content is read, a picture only leaves an empty paint in the list (`Gen.put_off`). At the end `Gen.fetch` unpacks
all of them in many threads. Three pages went from 19.8, 16.8 and 14.2 ms to 7.5, 7.7 and 7.2
([PR 14](https://github.com/rafadc/sanguina/pull/14)).

Those that are much work go before, while the content is still read (`Gen.send`): one thread reads the content and the others had nothing to do until it ended.
They go in errands by the channels of `Doc.post`, and `Gen.fetch` waits for them.

- It begins (`Gen.with_post`, from `Gen.steps`) when those that wait add up to `AHEAD`, `REST` operators later, and only if the page has `TO_COME` bytes of content more. Begun at the
  start of each page, for what might come, it made every light page 0.1 to 0.3 ms slower; with less content than that there is nothing to do meanwhile, and the pages lost up to 2 ms.
- `REST` is there because a picture is often painted twice in a row.
- One that the page draws again goes with its last use, and is unpacked once. For that the rest of the content is looked at once, when the first ones would go, and the names before each `Do` are
  counted (`Gen.look_ahead`). They are only counted: nothing is read from the file for it, and a wrong count changes when a picture goes, not what is drawn. What is inside a form has the
  name of the form. A form that is not named again but draws twice what has gone still has it unpacked twice.
- Each errand copies what the document has read so far, so there are `ERRANDS` of them in a page while it is read, and none if the copy is more work than its pictures.
- `CARRIERS` errands are done at the same time. One after another, a large picture kept the next ones waiting, and pages with few large ones lost 2 to 3 ms. One thread alone waits for
  the first, and the channel is closed before the last `fetch`, or those that wait would be missing in the last picture.
- With those on their way, they have no more samples than are read together at the end (`PICTURES_ROOM`).
- `Doc.post` is only in the document of the thread that reads the page, and not in `Parts`: a thread that had it could wait for itself.
- With one thread all is read at the end, as before.

These do not wait, and are read in their turn:

- Turned pictures, and those that are in the scene already (`Gen.put_off`).
- CCITT and JBIG2, because their memory cannot be known before; JPEG 2000 counts six times its size; and any picture of more
  than half of `PICTURES_ROOM` (`Doc.extent`).
- All of them, if the content was cut in pieces (`run_pieces` puts `waits` off while it lasts).

What follows from it:

- Nobody may look at the paint of a picture before `Gen.fetch`. A new way of drawing that needs the pixels at once has to read
  them itself.
- A file can lie about the size of a picture. In a thread each one has room for four bytes per sample that it says, and
  `SPARE` more. If that is not enough, it is left for the main thread, alone.
- One that fails leaves an operation with an empty rectangle, and the page is partial.
- Pictures of the same stream go together, and the longest group goes first: if not, one long picture is left alone at the
  end.

## Pictures that are made smaller

Each pixel is the average of the samples under it (`Shrink`). **At an edge it is the average of what the picture has there**, and how much of the pixel the
picture covers is said only once, by the rectangle that paints it (`Band.paint`). So the weights of a cell always add up to one: `span` gives those
of its two ends and `part_of` that of the ones between, both over what is inside the picture. Until 0.2.1 the ones between were shared over the
whole cell: at 3/4 of cover black over white was 96 and not 64, and a white scan in greys, which have no alpha, had a line of 223 around it.

A row of samples goes to the cells by the shortest way that gives **the same sums in the same order**, because floats added in another order are
other floats, and other pixels (`Reader.squeeze`):

- A sample of 1, 2, 4 or 8 bits that is a place in a table (one ink, Indexed) is added from a table of its colours as floats (`Shrink.tones`), with no row of
  colours in between. Not in a picture of 4,096 samples or fewer: a page may have thousands of them, and filling the table costs more than it saves.
- All the rest is a row of colours first (`Convert.row`). Three or four components of a byte (Lab, ICC, /Decode) look in a memo of colours. Four inks without a profile are not looked for: `cmyk8` makes eight of them at once, with the sums of `cmyk` in the same order, sooner than a photograph finds them in the memo. It mixes the sixteen colours around a sample, out of 81, once for each sixteen that there are among the eight. They are nearly always the same for all: in 91% of the eights of a made photograph. Against one table of sixteen, as until 0.3.3, eight samples take 55 ns where they took 50, 89 with one ink in both of its halves, and 228 where all of them are noise. A page with a photograph or a flat colour takes the same within the noise, and one of pure noise of 3 megapixels 152 ms of processor where it took 78. Three tones of each ink, chosen for each sample, were tried first: 98 and 244 to 307 ns. Eight that are the same as the eight before are not made again: a flat colour was always found in the memo, and took longer without it. 16 bits, a
  colour key and more components go through the slow loop, that reads bit by bit.

In the arena's huge pages this was 85 to 97% of the time, most of it in `Convert.row`; they take 39 to 68% less processor time since.

Rows of colours go **four at a time** (`Shrink.squash_four`), up to 32,768 samples long. In a row each sum waits for the one before, and the other three rows go on
meanwhile, so the sums of each row do not change. Their floats are made some 256 samples at a time: whole, those of four rows leave the nearest memory, and
the photographs of the arena, with many samples to a cell, took 4 to 25% longer than one by one. With this they take 10 to 14% less.

Left out:

- Plain RGB with no row of colours, only one of floats. Its photographs of the arena won 1 to 13%, and with three samples to a cell it lost 13 to 19%. Taking the
  three bytes of each sample one by one took half as long again.
- Four rows at a time for the tables of colours: from 18% less to 15% more, by kind. The pages 330, 342 and 346 won nothing.
- Looking first whether a sample is as the one before. It wins a little in flat pictures and loses more in those with grain.

## Rules that are pictures

dvips, Distiller, Skia and others write a rule as a picture of one sample, or of a row of them, stretched over the page. MuPDF, PDFium and Poppler paint every pixel that a picture touches, so the rules are black and up to two
pixels too thick, and ours were a grey with the exact ink. In six seeds of the surprise set of the arena it was the cause of 11 of the 18 pages that failed, two of them in its published results (`0092021`).
`Scene.rule` (`seam.blood`) makes such a picture as many whole pixels thick as come nearest, and never under one: up to `RULE` pixels, `RULE_LONG` times longer than that, and with samples that are not about as wide as high. Those of a scan are, so the strips of
a logo stay as they are.

- **A strip of a pile stays as it is too**: a picture that touches another, or lies in part on another as thin, along half of its length. It is looked for when the whole list is known. Looking only at the picture written just before or after was not enough: in a photograph (`7414435`) the
  strips lie a little on each other and in a logo (`1245475`) they are written in another order, and paper was seen between them, 6 to 8 levels off where there was 1. A gap of two hundredths of a pixel, as two decimals leave, counts as touching (`RULE_GAP`). The sides of a frame touch only at the corners, and are rules.
- **A plain rectangle that ends against a rule goes where the rule goes** (`Scene.meet_rules`), less than a pixel: the field of a cell, a black box. Otherwise there was up to half a pixel of paper between them, or the field covered a part of the rule.
  Two other ways were left out. Rules against a rectangle as they were: those under coloured headers were faint. And those on every pixel that they touch, as the others do: one of 0.67 pixels is one pixel or two by where it falls, in the same table.
  Only if the rule goes along half of that side or more.

- A clip that ends inside a pixel, of the size of the rule or that of the page, gives way to it (a clip of its own, wider). What the edge of the page cuts is as thick as what is left inside. Otherwise the rule lost the row that the clip covers in part, and a page still failed for it (`7225585`).
- To every pixel that it touches, as the others do, was left out: the bars of a bar code run together. So two of the eleven pages may still fail: one with rules of 0.7 to 1.5 pixels that the others make 2 and 3 (`7572039`), and a logo in strips (`6791201`), which is a stain in the others.

## Pictures side by side

A scan or a logo is often written as strips or tiles, and their sides fall inside pixels. **Painted one after another, each fades what the one before left there**:
two that share a pixel by halves let a quarter of the paper through, 64 levels under black, and in a logo of 600 rows to the inch, seen at 73, eight share each pixel and a
third of its ink was lost. Until 0.2.1 it was so with any picture in strips. MuPDF, PDFium and Poppler take whole pixels for each picture, so they have no seams, but the sides are ragged.

`Band.tile` (`seam.blood`) paints a picture that comes just before or after another. What it covers whole goes as always. A pixel that it covers in part is noted (`Seam`): how much of
each of its sixteenths is covered, and the colours by their part. A colour hides what there was where it lies on it, and is added where it lies beside. In a sixteenth that two cover in part they
are taken to lie side by side, as far as they fit, so strips may be of any height. A shape or a letter closes first the seams that it reaches (`Band.close_within`), and a group or a run of specks closes all. What is closed is out of the list and of the rows too, so only what is open is kept, one for each pixel at the most, and on the finer grid a picture goes this way only if there are seams where it is (`Band.open_in`): 2,500 rules between large rectangles, each pair a little above the last, took 27 s in one thread and not 3.5. When a letter closed all, the field of a cell and its border, with the text between them, let a row of paper through. A border that is a filled path with slanted ends, a mitred side, is a shape, and still does (`1112514`).

**A plain rectangle next to a picture, or to another plain one, in the list shares the pixels too** (`Band.flat`), and goes on doing so while there are seams: many programs cut a page in two halves, each with its clip, a picture and a black rectangle over it, and
the line between them was seen, or write a logo as strips that are a black rectangle with a white stencil over it, and there were grey lines between them. A pixel remembers colours by their sum and not where each one lies, so
a picture over a rectangle of its own size hid only a part of it: one that covers the one just before it takes its place, and leaves of it what it lets through (`Seam.hide`); in a pile of them, each takes the place of all. Only on the grid of the page: on a finer one `Band.join_sides` sees to it.
When only those beside a picture shared, a code of squares with a logo had lines between some of its squares and not between others.
A turned picture does not share with a plain rectangle, which has no side in common with it: alone, its sides are exact, and shared out they are told by sixteenths (up to 4 levels off, in a quarter of the everyday pages).
Plain ones with no picture let the page through in MuPDF. Sharing is nearer to the drawing made large, and takes the same time. Where a frame lies over a part of a pixel of its field it is a little farther, as the sum does not say which was above (`160F-2019`, 16 levels in one row).

**In a row that a plain rectangle covers in part, most pixels are as those beside them**, and a `Seam` has more than 200 bytes. With one for each, the table of `5944742` p14 took 31% more instructions than before plain ones shared. So a stretch of 16 pixels or more is one
`Seam` for all of them (`LongSeam`), up to 16 in a row: what covers it from side to side goes on it at once, and what reaches a part of it, as a rule that crosses or a letter, splits it, and only the pixels that it reaches have a place each (`Band.take_run`).
It was not enough to keep a stretch only where nothing else was open in the row: the rules down a table cross all its rows. Now that page takes 6% more than before, and the sums are the same, one by one. Under a clip with a mask each pixel goes alone, and a test compares both.
What is left is in rules thinner than two pixels that go down, whose pixels differ. Of the instructions some 2.4 million for each page are only the count: `callgrind` counts each byte that `rep stosb` clears (`Seams.place`).

- A corner that is looked for, as `Band.join_sides` does for plain rectangles on a finer grid, was not enough: the strips of a logo have each its own width, and share no corner.
- The rectangle of the clip cuts the picture and does not fade it. A strip often has a clip of its own size, and with both its sides were faded twice.
- Only in runs of pictures, by the list of the band. One that is alone in it goes through `Band.paint`, and **is cut by its clip there too**: when it was not, a side with a clip of its own changed from 128 to 191 where the picture beside it ended. Quarter turns count as upright.
- **A clip that is not a rectangle cuts the picture too**, where it is one inside the pixel (`Band.cut_part`): an upright or a level side, or the corner of both, as in the notch that layout programs leave round a drawing. Each picture was faded
  by its mask, and where two of them met the paper was seen by up to a quarter: three pages of the surprise set failed for it. A mask says only how much of a pixel is left. Which side is told by the pixels around it, whose product has to be what the mask says, within
  3 levels; how much is always what the mask says, so a picture that is alone is painted as before. What the clip hides whole is left open for others.
  A slanted or curved side fades as before, and so does a soft mask. Two that meet on a slanted side still show the paper. Of the five pages of `compare.py --all` that change, four are nearer to themselves drawn 4 times larger (up to 13 levels), and the edge of a
  shadow, `bug1771477`, is half a level farther. 10,000 small pictures, each with a clip of this kind, take 7 to 12% more, and 40 as large as the page one over another the same. The pixels between the sides are skipped 32 at a time (`Band.run_end`): looked at one by one they took half as much again.
  So are those that the clip or a soft mask hides (`Band.shown`): with masks that hide half of the page, one over another, they were a third of the instructions of the page.
- **Those at any other angle** (`PT_WARP`) share the same pixels in `Band.turned`. Each is what lies between two pairs of parallel lines, which its paint has. How much of a sixteenth is on one side of a line is told by how far
  its middle is from it, so what one picture leaves is exactly what the next has. In a corner it is the product of both, which is not exact. A clip fades them, as it does in `Band.paint`: strips that each have a turned clip of their own still have seams.
  Each row is told from the lines where it begins, where it is whole and where it ends (`narrow_to`): with every pixel asked, 40 large ones one over another took 1.8 times the time of before.
  What it costs now, in processor time, against the engine before it: pictures of 180 x 180 turned by the same angle one over another, at 1000 pixels, 10 take 16% less, 20 take 5% more, 40 take
  56 to 73% more and 80 take 52% more. 60,000 small ones of random size and angle take 14 to 17% more, 48,400 in a grid 8% more, and 200,000 take 65% more and 407 MB instead of 239. 400 thin strips take 22% less.
- Large pictures one over another leave noted pixels only at their two sides, so `Seams.rows` has two stretches for each row. With one, each picture looked at all that it covered: 20 as large as the page at 4000 pixels took 1.6 times the time of before, and now 1.1.
- **Known:** where two meet, the column of `22060_A1_01_Plans` is 9 levels too dark. So is all of the picture, by 6 to 9, before and after: it has black under what its soft mask hides, and `Doc.picture` makes the colours and the mask smaller apart.
  Until 0.2.1 the paper seen between the two made up for it, there only.
- **Known:** a picture with a clip of its own size and a frame painted on that same side shows a little more under the frame than until 0.2.1: 191 where it was 223 and white is right. Without the clip it was always 191. In
  `perf_patterns_tiling_images`, all of such cells, those pixels went from 2.3 to 4.6 levels from the page drawn 4 times larger.
- **A pixel that is full begins anew** (`Band.seam_at`): what comes next lies over all of it, so it is closed, and the new ones share it out among themselves. The sum does not say where each colour lies, and until then
  each strip of a second pile, 0.05 points high over as many of another colour, faded its own neighbours as much as what was below: a third of the colour below was left, 15 to 22 levels. It is exact now, and no strip has more ink than before.
  Only if it is covered whole (`ALL_PARTS`, half a level): closed with a hole that the next strip fills, the paper would be seen in it. And not if the new one covers just the last one, whose place it takes. In 1,359 public pages 47 pixels change.
- Its limit: pictures that lie on each other and end in the same sixteenth are added there, and not hidden, so the side of one drawn twice is up to a quarter of a pixel too dark.
- **Known:** a pile of thin strips over another is exact only if both are laid in the same direction. In the opposite one the first strip takes the place of the last of the pile below, and up to 64 levels of the colour below are seen; with turned strips drawn twice, up to 69.

What it costs, in processor time over that of before: 200,000 small pictures 31 to 55% more (and 381 MB of memory where it took 229, with 3 threads), 3,000 thin columns 45 to 55% (205 MB where it took 72),
300 layers of large pictures 6 to 23%, and 20 layers 5 to 13%. In the real pages with thousands of small pictures that were tried it was 7 to 15%, and in the others nothing that could be measured. Summing each pixel with plain loops, and asking of each pixel covered whole whether
something was left there (now `Seams.rows` says where in the row), took up to twice the time of before.

With made pages of strips from 0.05 to 7.7 pixels high (`strips`, `test/odd.py`) the distance to the exact answer goes from 0.7 to 19 levels, up to 46 where they fill the page and 48 with a clip for each, to 0.04 to 0.39. Of the 56 pages of
`compare.py --all` that change by more than a level, 48 are nearer to themselves drawn 4 times larger.

## Pictures that are magnified

A picture that is not made smaller is kept at its own size, up to `MAX_WHOLE` samples (`image.blood`). A larger one keeps only what
falls in the page (`Place.own`, `Place.seen`): 80,000 by 80,000 samples of fax are 800 MB packed and 6.4 GB as bytes. Whoever
reads its pixels has to go through `Place.own`; the soft mask of a picture forgot it once and stopped the engine. A
mask may say a size that it does not have, so `veil_of` scales it. Such a picture is often drawn in strips, so what came out of its
stream is kept in the list (`Scene.pack`, up to `MAX_LOADED` bytes, the oldest go first): 300 strips of one took 7.6 s without it. To try this way
with all the samples, build a copy with a `MAX_WHOLE` of 10: no page may differ.

**With `/Interpolate true` they go from the centre of a sample to that of the next**, along each side that is magnified, as in MuPDF and PDFium (within 0.7 levels of both on made pages; Poppler also
smooths, half a sample away). `span` gives those weights, so all the ways have them: stretched (`PT_GROW`), on the grid of the page, and turned (`Image.warp_row`). A picture with a mask is then never
stretched whole, but made on the grid: the colours and the mask are smoothed apart, as those two do, and each by what its own dictionary says. The product of both was 4.7 levels away from them, and apart it is 0.5.
Not so if it is turned: `Image.warp_row` reads the two together, and the mask is smoothed with its picture, by what the picture says.
Without the key a sample keeps its square, at any size, though PDFium and Poppler smooth those enlarged less than some 3 or 4 times.

**One that is not kept whole is made once for all the copies that would come out the same** (`Scene.made`, the last of each stream): those in the same place of the grid, and turned ones of the same size
wherever they are. 300 copies as large as the page, at 1000 pixels and with a mask of another size or smooth, took 704 MB and 14.6 s with 2 threads, and take 31 MB and 5.8 s.

## Pictures that are turned

A turned picture is first made about as large as it is drawn, if it had more samples, so a pixel covers at most about one of them on each side.
`Image.warp_row` reads one point for each pixel, between the four nearest samples, but **goes from one to the next in the width of a pixel, not from centre to
centre**. So each sample keeps its square, as ISO 32000 wants without `/Interpolate`, and a pixel over a border has of both what it covers. With four
points that took the nearest sample, as before, a border had only four places to be, and it took longer. Going from centre to centre wins in the arena and
loses to the eye ([left out](left-out.md)). Each side has its own width: a picture of two rows, very stretched, has a sharp border too.

The colours and the mask share those samples, so there are as many as the one that has more, or as pixels if the others would be cut
(`shared_side`). They were those of the colours, and a flat colour of one sample with a logo in its mask, turned a little, came out as a faint box. Where they would be over `MAX_CUT`, there are as many as fit in it, in the same proportion:
until 0.3.2 it went back to those of the colours, and the faint box with it.
Those of the colours are still what is left when the pictures of the page have no room for more (`Scene.most_stored`): the picture loses the detail of its mask, and the page not its picture.
Masks over `MAX_CUT` have only half of that room: 11 of them left none for three turned photographs that came after. One that is there already is used again without looking at the room.

## How much of a JPEG is read

A JPEG, or a JPEG 2000, is read at a half, a quarter or an eighth of its size if that is enough, the same for both sides. What it needs is told for its longer side (`Doc.wanted`), and is what the side that is
reduced least asks for. Until 0.3.3 it was what the longer side asked for: a cover of 901 x 3366 samples seen at 613 x 788 was read at a half, 450 columns for 613 pixels.
It costs time only where a picture loses more of its longer side than of the other: made pages of 901 x 3366 in 600 x 800 and 1000 x 4000 in 800 x 800 go from 10 to 31 and from 12 to 22 ms, and from 23 and 19 levels off
the exact mean to 0.3. The others, squeezed or not, take the same.

## Photographs that are drawn many times

A JPEG that may be drawn again leaves its planes in the list too (`Scene.keep_photo`), as they were read: at a half, a quarter or an eighth of their size if that is
enough. The next use reads no file if it would ask for the same size (`Loaded.serves`, by the rule of the JPEG itself, `block_side`), and its pixels are the same as if it
did. So do JPEGs that are the mask of a picture. What is kept is for one stream, one set of resources and one way of being a mask: the colours, /Decode and
/Mask are in the dictionary of the stream, and names of spaces in the resources.

- All of them together have 16 MB (`MAX_PHOTOS`), or their part of it in each thread (`Doc.share`), and the oldest go first. They never push out a huge scan, which
  has a limit of its own. Each counts as 64 KB or more, so that a file cannot leave a million tiny ones to be looked through.
- `Gen.fetch` knows which use of a picture is the last one of those that wait (`Scene.last`), and then nothing is kept: a page of 400 different photographs takes
  the memory that it took. Those that do not wait may leave up to the limit until the content ends.
- Each thread has its own, so none waits for another. A list inside another, as the cell of a pattern, takes what there is and gives it back (`Gen.child`,
  `Gen.take_back`): with a list for each, 16 patterns one inside another kept 16 times the limit.
- One that the clock or a cancelled drawing cut short is not kept (`Doc.short`).

What is unpacked whole goes the same way, with the same limit: Flate up to 8 MB (`WHOLE_FLATE`), and what comes with no compression, in CCITT, JBIG2 or JPEG 2000 without an
opacity of its own. A page with two pictures of 635 x 635 drawn five times in all unpacked them five times, two thirds of its instructions: 19.8 → 8.8 ms
with 4 threads and 29.9 → 17.6 with one, with the same pixels.

The limit was 4 MB. By rows, one thread inflates a batch while the page waits, and the samples go through a list of floats four times as large; whole, the thread that has it goes on
by itself and the others unpack the rest. Pictures of 5 to 7.6 MB, with 6 threads and with one: 26 → 14 and 34 → 18 ms, 30 → 20 and 40 → 26. One of them alone takes less memory (43 → 32 MB) and six
in the same page more (49 → 79 MB, with 4 threads). With 16 MB, one of 15 MB goes from 34 to 32 ms, and takes 15 MB more: not worth it. Smaller batches by rows gain nothing.

Only the unpacking changed: where one of 4 to 8 MB is drawn larger than it is, it goes on the grid of the page, as by rows (`Rows.grid`, `STRETCHED_FLATE`). Stretched while
painting, as the smaller ones are, it rounds three times. Levels from the samples by what they cover, in made pages of 1300 x 1500 enlarged 1.1 and 1.7 times: 0.16 and 0.11 on the grid, never more than
0.5; 0.22 and 0.16 stretched, up to 2. MuPDF, PDFium and Poppler are nearer to the grid too, by 0.01 to 0.03 (a page of noise, the same). With a mask the two ways mean different things: stretched, a sample has its colour and its
opacity together, which is what the standard says of squares (0.007 levels and not 0.044 in one page); on the grid the two are added up apart, as those three do, and it is 0.01 to 0.02 nearer to them.

Whole does not mean all the stream: of the last filter, if it is Flate, only what the rows need is inflated, and `HELP` more (`Doc.needed`), with the rows of the predictor whole. A picture of
7.7 MB whose 875 KB unpack to 900 MB took 912 MB, and eight of under 4 MB 950. What is left out is not missing, so the page is not partial. LZW and ASCII85 go to the end, for they say
what is damaged after the rows too.

Not done: a larger Flate picture drawn many times is still inflated each time. It goes by rows and is never whole. Whole, one of 3200 x 3200 in RGB is 31 MB, twice the limit.
It would need the picture kept already reduced, by halves as a JPEG is, and then its pixels change. Keeping it as it is, or as it was made smaller, is in [left-out](left-out.md).

## JPEG 2000

- Nearly all the time is in two places: the blocks (`Tier`, with `Mq`) and the wavelet (`unwave`). In real scans they were 76 to 97% of the page.
- **The flags of a block are one word of 32 bits for each column of a stripe**, four samples with what is known of the samples around them. A pass
  asks of the whole word if it has something to do there, and most columns have nothing. What a sample says to its neighbours is written when
  it is found (`Tier.light`), up to eight words, and not asked again for each sample.
- **A pass works on a copy of the state of `Mq`** (`twin`, `place`, `go`) and gives it back at the end. Behind a reference the compiler writes
  it to memory at each bit. `Mq` is shared with JBIG2.
- **JBIG2 reads paper in one step.** Where the two rows before are of one colour the context is the same pixel after pixel, and while the probable bit comes only the interval
  changes: `Mq.run` says by a division how many come before anything else has to. It is asked every eighth pixel, as a grey made of points is full of such contexts with no run after them,
  and asking at each one took 70% more instructions there. A page of 2480 × 3506, scanned, 0.11 → 0.06 s; the grey logo of another, as before.
- The table of `Mq` has 128 entries, and not the 94 that are used, so that an index cut to 7 bits needs no check.
- **The wavelet goes by rows of memory**: a row has its low and high halves apart while it is lifted, and the columns are done in strips of 64, many at
  once. One column at a time misses the cache at each step.
- Each tile becomes bytes as soon as it is done (`Slate`), so the numbers of 32 bits are only kept for the tiles that are being read. It is where the memory goes down, in
  pictures of many tiles; one of a single tile gains little.
- All of it gives the same samples as before, bit for bit, also with damaged data: two tests hold it to numbers and to a plain version.

## JPEG

Three ways, in this order (`jpeg.blood`):

1. With all its restart markers: each thread takes a stretch. If they fall at the end of rows of units, as layout programs write them, it takes those
   rows and turns each block into pixels as soon as it has read it (`Jpeg.bands`): the coefficients never leave the nearest memory. Otherwise
   a turn of them is read first and then turned into pixels.
2. Without them: `Jpeg.leap`, from places in the middle. The header of `leap.blood` tells why that works.
   What the threads read waits until it is known how they meet, so a blank block is kept as its level alone (`Blocks`), not as 64 numbers: in a
   scanned page nearly all are so, and touching that memory took more than reading. With 4 threads, a white page of 2544 x 3360: 17.7 → 8.4 ms of the JPEG.
   No thread reads more units than the whole picture has: the data may go on for hundreds of megabytes past a picture of one block, and
   the room for what is read does not stop a thread soon, for a blank block takes almost none.
3. One thread reads, while others turn the rows already read into pixels.

In a scan of more than 4,000 blocks a table of 1,024 entries gives the code and its number in one step (`Huff.quick`); in a small one, filling it takes longer than what it
saves. `idct` turns its floats into bytes several at once (`bytes_px`): the processor has no such step for bytes, but adding 2^23 leaves the number in the low bits. The blocks read at a half have a way of their own
for each row (`four_px`), with the same numbers: left to the compiler, their sixteen pixels were taken out of the vectors one by one. `Huff.fast` is an array and not a list, and `quick` a list that only a large scan
makes, looked at once for each block: as an array inside each of the eight codes it cost 65,000 instructions more in each picture of 16x16. And
`Jpeg.fill` is put inside `Jpeg.block` by order, so the loop over the coefficients looks at no length and keeps its bits at hand. All of it is 1.5 to 11% fewer instructions in four pages of photographs.
Pages with one large photograph in CMYK or RGB, with 6 threads: 29.3 → 24.8 and 33.4 → 25.9 ms, the same pixels.

**The trap of the second.** Two threads meet when both begin a unit in the same bit, so `Jpeg.place` must give the same place
however many bytes each one has read ahead. It did not with bytes of 255 used as filling, and the threads met where they
should not (acda7a3, [PR 21](https://github.com/rafadc/sanguina/pull/21)). Whoever changes how bits are read in `jpeg.blood`
changes this too.

One photograph went from 32.7 to 11.5 ms with it and others from 8.0 to 5.6 and from 11.1 to 7.7, but it takes more memory: up
to twice (PR 21). In the arena it is worth little, about 0.0002 of the score by its estimate, because few of its pages are so.

**Change this card when** another kind of picture waits or stops waiting, or JPEG has another way.
