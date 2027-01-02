---
type: Engine note
title: Colour
description: Why CMYK has a formula of its own, what is done with ICC profiles, and where blending is in the inks.
---

# Colour

Every colour becomes RGB of the screen as soon as it is read, and blending is in RGB, with one exception. Blending the
whole page in inks was written and left out ([ideas left out](left-out.md)).

The exception (`ink.blood`): an isolated group of a form, or the group of a page, of four inks, that blends and has only plain colours made of inks or greys. Its elements are listed twice, once
with what cyan, magenta and yellow leave of the paper as red, green and blue, and once, in a group over them, with what black leaves. When that one closes, both become the colour that
the inks give. `Gen.inks` remembers what inks each colour was made of. With a picture, a shading, a pattern, a soft mask inside, an isolated group inside, a knockout or a colour of the screen, the group goes in RGB, and so it does if two mixes of inks give the same colour.
**What decides must be in the group itself**, or its copies differ: its picture is kept by what it paints and not by how it blends. At first a group shared the inks of the one around and lost them when that one went to RGB, so a copy drawn alone had another colour
if one inside came before; a group inside was elements in the first copies and a picture in the next; and a soft mask was seen only the first time. Now each isolated group is told apart, and `Gen.press` is taken away as soon as one of those comes, also where the page cuts it off. The states of a form are looked at once (`Gen.presses`):
asked at each of 300,000 copies they took 30 s and the page was partial.

A page is known to be so only at the end of its content (`Gen.run_page`): then all that is listed goes in an isolated group, and if anything of the above came, the list stays as it was. An isolated group inside that
blends nothing and has the same space is as the rest of the page; one whose states have a mode goes by itself, and the page in RGB, for its copies have to be alike. Annotations are over it, in RGB.
Few real pages qualify: of 270 pages with such a group, of 50 files, one changes, because the others have pictures, shadings, colours of the screen or nothing that blends over something. That one comes nearer to MuPDF (2.31 to 2.24 levels) and goes farther from PDFium (4.35 to 4.47) and Poppler (5.18 to 5.37).

## CMYK without a profile

There is no right answer: the PDF does not say which inks they are. The arena leaves eight pages of the internet out for that
reason ("each engine converts it in its own way", `EXCLUIDAS` in its `internet.py`).

So `cmyk` (`color.blood`) is **fitted to what common readers show**, not taken from a norm (879caef). It mixes the colours of
the 81 ways to print four inks one over another with none, half or all of each (`INKS`), with a correction for how each ink spreads between them (`SPREAD`).
Each of red, green and blue was fitted by least squares to the mean of MuPDF and PDFium on 14,641 colours, eleven tones of each ink. The whole inks weigh sixty times more: a page
of one flat colour is judged by that colour alone, and three to seventeen levels were enough for the arena to fail it. Three things look like errors and are not:

- Values under 0 or over 255 in `INKS`: colours that a screen cannot show. Cut them only at the end, or the mixes near them
  change. For the fit, what the readers show as 0 or 255 asks only for that or beyond: taken as 0, it pulled the tones near it up to 39 levels away.
- The black ink alone is not fitted but put there: (35, 31, 32), as in MuPDF, PDFium and Poppler within one level: all the text has it.
- Poppler is not in the fit. Its mixes of whole inks are those of the others, but its tones are 6 to 7 levels from them, and it never goes to 0 in red.

With 16 colours and one correction for each ink, as until 0.3.3, the mean was 3.0 levels from MuPDF and 2.8 from PDFium, 27 at most; with 81 it is 1.2 and 1.2, 18 at most. From Poppler it is the same, 6.6 and 6.7.
To put the whole inks in the table of 16 made the tones between them worse (5.5 levels off MuPDF on average to 6.1 and 7.1).

- The simple formula, 1 - min(1, C + K), is in the standard, but gives brighter colours: pure cyan is (0, 255, 255) there, and
  (0, 173, 239) in `INKS`.

## ICC profiles

`Doc.profile` (`color.blood`) and `profile.blood`:

- A profile of RGB that is nearly sRGB is taken as the RGB of the screen. It is measured on 125 colours, not known by its
  name.
- One with curves and a matrix, or a grey one, is computed. One with a table is turned once into a table of RGB, and then each
  colour is a mean of its neighbours.
- **Black.** The darkest that a press does becomes the black of the screen (`table_profile`). That is not all the inks at
  once: no paper takes so much. The inks for black come from the opposite table of the profile, `B2A0` (`press_black`).
  Without it, all the inks.
- Values that the screen cannot show stay in the table, for the means near them to be right.
- A profile that cannot be read gives way to the device space with as many components. So does a damaged one
  (`sound_profile`): MuPDF, PDFium and Poppler use nothing of one whose header is wrong or that lacks a part that is used.
- A document may repeat one profile in many streams. It is recognised by its content too, and the nodes of all have a limit
  for the page.

## Between the corners of a mesh

- What goes little by little is the components, and each pixel is then converted (ISO 32000-2, 8.7.4.5.5). Two colours of a table of inks may have anything between them.
- With one component it is a ramp of colours, as with `/Function`. With two to four the canvas keeps them as four bytes (`Canvas.inks`), and `Canvas.dye` converts at the end only what is seen: neighbours are often alike.
- Not in Gray, RGB nor Indexed, where it would be the same or has no sense, nor with more than four components, which do not fit in a pixel.

## What it costs

A CMYK photograph of 12 megapixels with a profile went from 31 to 37 ms at 1000 pixels when its profile began to count
([CHANGELOG](../../CHANGELOG.md), 0.1.7).

**Change this card when** the formula, the test for sRGB or the black of profiles changes, or other groups blend in
inks.
