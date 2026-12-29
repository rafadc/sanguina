---
type: Engine note
title: Pictures that wait, and JPEG from the middle
description: Which pictures are unpacked together, which are not, and the trap of reading a JPEG from the middle.
---

# Pictures that wait, and JPEG from the middle

## Pictures that wait

While the content is read, a picture only leaves an empty paint in the list (`Gen.put_off`). At the end `Gen.fetch` unpacks
all of them in many threads. Three pages went from 19.8, 16.8 and 14.2 ms to 7.5, 7.7 and 7.2
([PR 14](https://github.com/rafadc/sanguina/pull/14)).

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

## Pictures that are magnified

A picture that is not made smaller is kept at its own size, up to `MAX_WHOLE` samples (`image.blood`). A larger one keeps only what
falls in the page (`Place.own`, `Place.seen`): 80,000 by 80,000 samples of fax are 800 MB packed and 6.4 GB as bytes. Whoever
reads its pixels has to go through `Place.own`; the soft mask of a picture forgot it once and stopped the engine. A
mask may say a size that it does not have, so `veil_of` scales it. Such a picture is often drawn in strips, so what came out of its
stream is kept in the list (`Scene.pack`, up to `MAX_LOADED` bytes, the oldest go first): 300 strips of one took 7.6 s without it. To try this way
with all the samples, build a copy with a `MAX_WHOLE` of 10: no page may differ.

## Pictures that are turned

A turned picture is first made about as large as it is drawn, if it had more samples, so a pixel covers at most about one of them on each side.
`Image.warp_row` reads one point for each pixel, between the four nearest samples, but **goes from one to the next in the width of a pixel, not from centre to
centre**. So each sample keeps its square, as ISO 32000 wants without `/Interpolate`, and a pixel over a border has of both what it covers. With four
points that took the nearest sample, as before, a border had only four places to be, and it took longer. Going from centre to centre wins in the arena and
loses to the eye ([left out](left-out.md)). Each side has its own width: a picture of two rows, very stretched, has a sharp border too.

## JPEG

Three ways, in this order (`jpeg.blood`):

1. With all its restart markers: each thread takes a stretch.
2. Without them: `Jpeg.leap`, from places in the middle. The header of `leap.blood` tells why that works.
3. One thread reads, while others turn the rows already read into pixels.

**The trap of the second.** Two threads meet when both begin a unit in the same bit, so `Jpeg.place` must give the same place
however many bytes each one has read ahead. It did not with bytes of 255 used as filling, and the threads met where they
should not (acda7a3, [PR 21](https://github.com/rafadc/sanguina/pull/21)). Whoever changes how bits are read in `jpeg.blood`
changes this too.

One photograph went from 32.7 to 11.5 ms with it and others from 8.0 to 5.6 and from 11.1 to 7.7, but it takes more memory: up
to twice (PR 21). In the arena it is worth little, about 0.0002 of the score by its estimate, because few of its pages are so.

**Change this card when** another kind of picture waits or stops waiting, or JPEG has another way.
