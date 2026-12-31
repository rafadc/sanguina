---
type: Engine note
title: Fonts that the file lacks
description: Which font is used instead, in which order, and why the same PDF differs between machines.
---

# Fonts that the file lacks

What a user sees is in [reader.md](../reader.md#fonts). This is what it means for the engine.

## The order

1. The font inside the file, always, if it can be read. A CFF font whose private part would end after the data does not count: something was
   lost in it, and its letters are out of place.
2. If it names one of the known families (`FAMILIES`, `font.blood`: Arial, Times New Roman, Georgia and others), the one of
   the system. It is brought before drawing, by `Doc.bring_fonts`. A font of two bytes is asked for the
   character if the file says it, and else for the glyph of that number.
3. One of our fourteen, chosen by `stand_in` from words in the name and the flags of the descriptor. With no clue, the one
   like Helvetica.
4. For each letter that this one lacks, `Fonts.letter` (`system.blood`) asks the Arial Unicode of macOS, then ours of that
   family, then those that `Doc.bring_letters` found in the folders.

## What is not obvious

- **Drawing opens no files.** A page notes the letters that it lacked (`Fonts.wanted`), `Doc.draw_whole` looks for them, and
  draws the page **again**. So the first page with such letters takes twice as long, and both drawings share one deadline.
  Whoever calls `Doc.draw` directly does not have those letters.
- **The same PDF gives other pixels on another machine**, and may be partial on one and whole on the other. Before comparing
  two engines, or Linux with macOS, see that both have the same fonts.
- A letter is only looked for once in a document, and at most 12 fonts are brought (`MAX_BROUGHT`).
- Our fonts only have western Europe. Letters with marks that they lack are put together from the letter and the mark
  (30c4f62).
- Courier New is not in the families on purpose ([ideas left out](left-out.md)).
- `Doc.bring_fonts` only brings the families that the file does not carry: to know whether a copy is broken it has to be unpacked. So a font whose copy
  cannot be opened is noted while drawing (`Fonts.broken`), `Doc.bring_broken` brings its family, and the page is drawn **again**, with all the fonts read anew.
  Only then: a page whose copies are good pays nothing. The page was already whole, with a font of ours, and must not come out cut for this: the second drawing
  is not begun if less time is left than the first took, and if it is cut the first one is given. The clock decides then which letters are seen, so that page is partial
  (`short_of`); not if the system has no such font, for more time would change nothing.
- `bug1050040` of pdf.js was the only real page that the arena refused, for this: a broken copy of Times New Roman, and one of ours in its place. By the arena's
  sums 2.16% of its blocks were other than those of Poppler with Times New Roman (it allows 1%), and now none.
- That copy cannot be mended. It lost a byte inside `glyf`, and with it put back the tables after it have the right sums again, but the letters from J to Z and
  others, the g of that page among them, are still garbage.
- The programs of TrueType glyphs only run in fonts that cannot do without them. They are known by what they do, and the
  header of `hint.blood` has the numbers.
- A TrueType glyph is moved so that the box in its header begins at the bearing of `hmtx`, whatever bit 1 of `head` says: MuPDF, PDFium and Poppler do.
  A piece that says it has the metrics of the whole (0x200) decides for it. A bearing that `hmtx` is too short to have is 0 for them, and here.
- Fonts are kept between pages (6aeab24) up to `MAX_FONTS`.

**Change this card when** the order changes, a family is added, or fonts are looked for in another place.
