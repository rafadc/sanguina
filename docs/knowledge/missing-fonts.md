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

- **A bold letter is looked for in a bold font.** What is wanted is the letter and whether the font of ours that stands in is bold (`BOLD`, `system.blood`), and what is
  brought says its weight in its header (`Face.bold`). Until 0.2.1 the first font with the letter served for all, and bold headings in Cyrillic or Polish came out thin on Linux
  (`issue2840`, `issue5244`), and a font of one byte did not even say which of ours stood in for it, so its letters came as Helvetica. If only a font of the other weight has the letter, it serves, and is not brought twice. Italic is not looked for, nor serifs.
  On macOS the Arial Unicode goes first, and it has one weight: there it changes nothing.
- **Drawing opens no files.** A page notes the letters that it lacked (`Fonts.wanted`), `Doc.draw_whole` looks for them, and
  draws the page **again**. So the first page with such letters takes twice as long, and both drawings share one deadline.
  Whoever calls `Doc.draw` directly does not have those letters.
- **The same PDF gives other pixels on another machine**, and may be partial on one and whole on the other. Before comparing
  two engines, or Linux with macOS, see that both have the same fonts.
- A letter is only looked for once in a document, and at most 12 fonts are brought (`MAX_BROUGHT`).
- Our fonts only have western Europe. Letters with marks that they lack are put together from the letter and the mark
  (30c4f62).
- Courier New is not in the families on purpose ([ideas left out](left-out.md)).
- The only real page that the arena refuses, `bug1050040`, is about this: a broken copy of Times New Roman, and a stand-in of
  another shape ([results.md](../results.md)).
- The programs of TrueType glyphs only run in fonts that cannot do without them. They are known by what they do, and the
  header of `hint.blood` has the numbers.
- Fonts are kept between pages (6aeab24) up to `MAX_FONTS`.

**Change this card when** the order changes, a family is added, or fonts are looked for in another place.
