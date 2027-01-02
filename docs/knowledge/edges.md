---
type: Engine note
title: Curves and strokes
description: How a curve is cut into lines and a stroke into sides so that they cover what they should, and what counts ink twice.
---

# Curves and strokes

Coverage is a sum of areas with a sign (`Acc`, `raster.blood`): exact for the sides that it is given, so what is wrong comes from the
sides (`path.blood`), or from ink that is there twice. Both are seen in any page with letters or round shapes.

- **The points of a curve are not on the curve.** Lines between points of it leave a sliver out on each, always at the same side: every
  round shape came out small, and every hole large. `curve_point` moves the inner points out so that the area is that of the curve.
  The same number of sides is 2 to 4 times nearer.
- **In a stroke they are moved out half as much.** The pieces that cover what a curve does are longer than it by what they were shorter before, and the ink of a line goes with its length. Moved out whole,
  the thin lines of fractal came out too dark, and it went from 0.166 to 0.174 levels with one seed and from 0.190 to 0.204 with another; with a half it is 0.166 and 0.194. `Stroker.arc` moves its points out whole: round ends and joins are areas.
- **The inner sides of a bend meet where they cross** (`Stroker.join`), and not at the vertex. Through the vertex, what the two bars share counts
  twice: in a ring that is π h² too much, h being half the width. If a segment is too short for its width (`reach`), they go through the
  vertex as before.
- **A stroke that folds back over itself still counts the fold twice**, wherever the pixel is not full, unless `piled` sends it to `Dense`. It can be corrected, and it
  takes too long: see [ideas left out](left-out.md).
- **A closed line that comes back by its own points is stroked once** (`Line.comes_back`): Allegro writes every track of a circuit so, as `0 0 m a l b l a l h S`, and tracks half a pixel wide came out
  nearly black (`6125045`, page 1: 87 levels off in the worst blocks). Where it turns, its end is that of a corner that turns all the way round: a round one, or a flat one.

- **A line of width 0 is a pixel of the page wide, and not a point of the picture that it is drawn in** (`Gen.across`). Cells and repeated groups come from pictures with 4 to 12 points for each pixel, where it had 0.08 to 0.21 pixels of
  ink. PDFium and Poppler have a whole pixel everywhere, and MuPDF some 0.2. One picture of a group serves copies of up to twice its size: those of a group with such lines go by their size too (`Gen.copy_key`), and so do cells: those under `SMALL_CELL` are made twice as fine, so one of 15 pixels and another of 30 had the same picture.
- **A closed outline with dashes is not closed.** Where its last dash meets the first there is no join, only the two ends, also if one dash goes all the way round: MuPDF, PDFium and Poppler do so,
  and the standard does not say. Until 0.3.0 the two were one dash with a corner.
- **A dash that would begin where the line ends is not begun**: with caps it would be a dot. The three judges leave it out, and draw one that begins just before. The lengths are sums of roots, so "where it ends" has some room
  (a ten-millionth of the segment).
- **Dashes too fine to be seen are a proportion only in a line with some turns of them** (`few_turns`). Each line begins the pattern again, so one shorter than its first dash is all ink, and thousands of them side by side
  are an area, not a grey. `Gen.paint` parts the path: the long ones go first, whole and fainter, and the short ones over them, cut with the pattern as it is, in a group if they are translucent. Ghostscript, Poppler and PDFKit do so; PDFium
  paints the proportion. Cutting the whole path for one short line took 2 GB with 300,000 long ones, and a limit for that made equal lines come out differently. A pattern of more than 16 lengths is always a proportion.

## Parts of a path that touch

Two parts that turn against each other and share a side take away from one another in the pixels that both have, and paper is seen between them.
`Path.alike` gives the same path with those parts turned the other way.

- **It turns a part only when nothing else can change**: not if it crosses another, for it may be a hole, however thin; nor if one of its own turn in the
  same pixel has to stay, for then those two would take away from each other, where they did not. Both were wrong at first, and are measured in pixels.
- Two parts do not cross if their boxes do not, or if a line along a side of one of them has each on its own side (`Path.apart`). That is looked at for parts
  with straight sides and up to `MOST_CORNERS` corners; one that fits in a dent of another is taken to cross it. **Others are taken by their boxes**, so
  countries of a map in one path are left as they are, and so is most of a mesh of cells with dents.
- Up to a hundredth of a pixel, and of the smaller part, is not a crossing: numbers rounded to three places overlap by some 0.002 pixels, and with less room one such
  pair left the whole mesh as it was. A part that is only a line covers nothing, so it crosses nothing.
- A hole is most often written beside its outline, or is one of thousands in one large part, as in clips that leave letters out. So the largest part and those just
  before and after are looked at first, and if that settles all of them there is no grid. A box inside a part that fills its own box needs no test of shapes.
  Three pages of the internet with paths of 1,900 to 5,700 parts took 4.3 to 4.8% more instructions than without `alike` for long paths, and take 2.3 to 2.9%.
- Neighbours are looked for in a grid with about as many cells as parts (`beside`). What is compared has a limit, by the number of parts, and past
  `MANY_PAIRS` in any case the path stays as it was: the grid does not help if all the parts are one over another, or in one corner. The slices of a fan all meet in
  its middle, so with a limit of 20,000 one of 150 slices was not corrected. `FEW_PAIRS` is 100,000, and those of up to
  some 180 are; with 400,000 one of 250 was too, but one of 640 at 2000 scales took 73 s, 27 without `alike`. The boxes to compare are counted from the grid before
  comparing any, so a path with too many costs little more than the grid. A small drawing has less, by its pixels: thousands of tiny
  fans on a page took 16 to 24 times what they had.
- **The answer may depend on the path and the scale, and on nothing else.** A limit for all the paths of a page would be simpler for a form that is drawn thousands of
  times, but each piece of a cut content would have its own, and the pixels would change with the threads. So the last answers that took long are kept
  (`Path.alike_again`), and the same path again costs only to see that it is the same: a fan of 150 slices drawn 3000 times took 22 s, 13
  without `alike`, and 7 so. Each time at another scale nothing kept serves, and `FEW_PAIRS` bounds what each one costs: a fan of 640 at 2000 scales takes 40 s of
  processor, 38 without `alike`, and one of 150 at 3000 scales 24, 20 without.
- **A path that is cut in pieces (`pieces.blood`) is judged whole.** No thread sees it all, and at first a board in a content of 4 MB came out right with one thread and
  not with two. A piece only begins with a new part, so each says which ways its parts turn; if there are both in the whole path, and no more than
  `MOST_PARTS`, the thread that joins them reads that path again. The scan knows the number before anything is drawn, so longer paths pay nothing.
- **What ordinary pages pay is `turns_both_ways`**: with one part a look at the verbs, with many that turn alike one pass over the points, which keeps nothing.
  With both turns it ends at the first part of the other one. Copy the path only when something turns, and take boxes with plain comparisons: with `min`
  and `max`, and a copy each time, it was 7% of a page of long paths.

## Figures

Mean distance per pixel of the edge, in levels of 255, from the exact areas:

| Made page | Before | Now |
|---|---|---|
| Discs of radius 1.5, 3, 6, 12, 30 and 90 | 1.11, 0.50, 1.10, 1.17, 0.86, 0.42 | 0.31, 0.16, 0.33, 0.41, 0.33, 0.18 |
| Ellipses | 0.75 | 0.24 |
| Waves, wide and small | 0.43, 0.50 | 0.13, 0.19 |
| Rings 0.3, 1 and 3 wide | 0.50, 1.29, 2.74 | 0.27, 0.58, 0.78 |
| Letters of rounds of radius 2, 3, 4 and 6 | 0.75, 1.62, 1.17, 1.63 | 0.17, 0.62, 0.51, 0.76 |

Of the 28 pages of the sample that change most and can be judged so, 25 are nearer to themselves drawn 8 times larger and 3 farther, by up to 0.002. The processor time of real pages stays the same.

To judge a page without an exact answer, draw it 8 times larger and take the mean of each 8 × 8 (not for patterns: see [monsters](monsters.md)).

## A rectangle and its clip

A rectangle under a clip of rectangles is what both share, worked out once (`Scene.cuts`), and not its coverage times that of the clip. A form most often ends
with what is in it, and half a pixel by half a pixel left a quarter: forms of 1.03 points side by side let 7% of the page through where 3% is what any two edges that meet leave,
and those of 0.1, which come out exact without a box, 13%. A side that is the same in both stays where `Band.join_sides` puts it. Where the sides of the
rectangle go to lines of the finer grid (`Band.touches`) the clip cuts it after that: cut before, the side of the clip went to a line too (`crowd tiles clip` of `odd.py`, 0.203 levels off, and 0.003 now).
Other shapes are still multiplied by the clip. Groups side by side still fade each other in the pixel that they share, as in MuPDF: each is a layer of its own, and `Seam` knows only pictures.

## Many turns

- `Dense` counts the turns in 16 bits, and 65,536 shapes in one place came out as none. Where a band has more than `MOST_TURNS` sides one way, those that are the same are joined into one with
  the turns of all (`Dense.join_same`), and the rows of pixels that still have too many are counted in 32 bits (`wide`). Only counting in 32 bits was right too, and took over 30 s for a square as large as the page
  written 65,536 times. Every other row goes as before: a wide line of very many short pieces has more sides than that in a band, and not in any row.
- A pixel that no side goes through (`busy`) is as the last point before it: wholly in or out, without looking at its points.

**Change this card when** `curve_point`, `Stroker` or `Path.alike` changes.
