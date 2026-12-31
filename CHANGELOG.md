# Changelog

What changes for whoever uses sanguina. Each version has its figures in the [arena](https://pdf-arena.com), on a MacBook
with an Apple M4 and 16 GB. They come from [results.jsonl](test/arena/results.jsonl), which also has the times and the
memory, and `python3 test/arena/round.py --check` fails if they are not those. The columns are seeds: each writes the
arena's files in another way. [docs/results.md](docs/results.md) says what these numbers do not prove.

## Unreleased

- A shape of a million sides in a few rows of the page stops when the time is over. It went on to its end, several times longer.
- The corner where a dashed outline begins and ends is drawn as in the other readers: two dashes that meet there are not joined.
- Small pictures that ask to be smooth when they are enlarged (`/Interpolate`), as many logos and photographs do, are. They were drawn in squares.
- Fonts, pictures, colours and opacities that a form uses and its own list of resources lacks are taken from the page. They were left out.
- A stamp or another annotation with several drawings that does not say which one it shows is drawn by its value, or as off. It was not seen. Fields of forms are as they were.
- Letters of CFF fonts whose numbers are left as sums (`add`, `sub`, `neg`, `roll` and the others of Type 2) come out whole. They lost pieces.
- What comes after a picture written inside the content is drawn too when a string or a name with accents or other binary bytes follows its `EI`, or when
  `Q`, a name or a comment is written next to it without a space. All the rest of the page was lost in silence.
- A code without a character in the table of a font shows the one that the table has for those (`notdef` ranges), and takes its width.
- Nothing is seen between the strips or tiles that a picture is cut in when they are turned by any angle too, and they keep all their ink.
- On a crowded page, shapes under an eighth of a pixel written side by side, one after another, hide what was there: more than a third of it was seen through them.
- Letters whose outline is drawn the other way round no longer make a hole where they lie on the one beside them, nor in text used as a clip.
- TrueType letters begin where the font's table of widths says, not where the numbers of their outline do. In some fonts a hyphen, an accented letter or a
  symbol was drawn to one side.
- Translucent letters that overlap are darker where they do, if the page asks for it (`/TK false`).
- The line around a translucent letter that is filled and stroked (`2 Tr`) hides its fill, as around any other shape, also under a soft mask. The fill was seen through it.
- `ß` and other letters of TrueType fonts with a map for Windows and one for the Macintosh are the right ones where the document does not name them. Some came out as others.
- Text whose table of codes is made from a vertical one is only written downwards if it says so.
- Type 1 fonts with `ISOLatin1Encoding` show their letters. They were boxes.
- Between the stripes or dots of a pattern, what lies behind in the same knockout group is seen.
- A group that takes the leading, a colour that paints nothing or the resources from outside is drawn with those of each copy. When it was drawn many times, some
  copies had those of another.
- Letters of a Type 1 font that lists its codes in octal or one after another, or that does not say them, are seen. They were boxes.
- Of a key that a dictionary has twice the last value counts, as in other readers, and not the first: pages came out with another size, other widths or nothing.
- A code that the table of a font gives twice shows what the last one says, as in other readers.
- Letters of a Type 3 font with a width below 0 go backwards, as those of some scripts written from right to left. They were drawn over one another.
- Symbols of a TrueType font that has them from F100 or F200 on are seen. They were boxes.
- An accent that a TrueType font makes smaller together with its place is where it belongs.
- Code 219 of `MacRomanEncoding` is the sign of any currency (¤), as PDF says, and not the euro.
- A TrueType font whose `head` table is missing or says no size gives way to another font, and one with only its signature or version wrong is used. The first drew
  huge letters, and the second was left out.
- Large turned cells of a pattern that have other patterns inside are sharper, and take less time and memory.
- Letters of a Type 3 font filled with a pattern show its colours. With large cells they came out black.
- Forms and groups side by side no longer show the page between them where they end with their box: that edge was cut twice.
- The marks of very small cells of a pattern blend with the page when they ask for it (`Multiply` and the others), as those of large cells did.
- The marks of a pattern that lie many steps away from the start of their cell are drawn. They were lost in silence.
- A drawing whose content is one stream of more than 1 GB is drawn whole, up to 1.6 GB, as when it comes in many. Its end was missing.
- Pages with hundreds of soft masks take some 10 to 50 times less, and those that ran out of time come out whole.
- Text of only spaces used as a clip hides what comes after it. A picture or a gradient that filled it covered the page.
- A pattern chosen outside of a form stays where it was when the form paints with it. It moved with the form.
- Accents, dashes and quotes of TrueType fonts that are marked as symbolic and have an encoding are the right ones: some came out as another letter. Fonts of that
  kind without a character map show their letters, and not boxes.
- A pattern of more than 1,000 dashes set in the page itself (`d`) is drawn whole. Only the first 1,000 lengths were used, and the page did not say so. Thousands
  of strokes with a very long one take much less time.
- Text in Arial, Times New Roman and the other families that are taken from the system is also drawn with those of the system when the file carries a copy that is
  broken, and not only when it carries none. It came out in a font of ours, of another shape.
- A picture with a soft mask of another size, or smooth, that is drawn many times in the same place, or turned, takes the memory of one.
- A turned picture whose mask has more samples than it, such as a logo or a shadow of one flat colour, keeps its shape. It was a translucent box.
- Nothing is painted with a pattern space until a pattern is chosen, nor with a pattern that is not there: it was black. A colour space that is not there leaves the colour as it was.
- In a knockout group, a group with smooth edges over other things no longer has a thin line around it, of the colour that is below all of them.
- Lines and curves with no point to begin at are not drawn, as in other readers.
- The colour space that a picture inside the content of a form names is looked for in the page too.
- Shadings made by a program so steep that the last bit of a number is seen are worked out from the size of the page, and not from a rounded scale.
- A shading between two circles of which one has a radius under zero paints the circles that there are. The shading was left out.
- Patches of a mesh that share a side that bends have no white dots between them.
- Heavy drawings whose content comes in many long streams take less time and memory.
- An ink whose function is missing or makes no sense is taken as a colour space that is not known, as in other readers. What was painted with it was black, or was not seen. The page says that it is not whole.
- Letters past the end of a cut table of glyphs (`CIDToGIDMap`) are those of their own number, as in other readers. They were boxes.
- A pattern that does not say which type it is leaves the colour that there was, and the page says that it is not whole. Nothing was drawn, in silence.
- A picture whose colour space makes no sense is not drawn, as in other readers, and the page says that it is not whole. Its colours were guessed, in silence.
- A colour profile (ICC) that is damaged gives way to the plain space with as many colours, as in other readers. What was left of it was used, and the page came out black or in other colours.
- A gradient that leaves out its last colour goes to white, as in other readers. It lost the inks after the first. If it has fewer inks in one of its colours than in the other, the page says that it is partial.

## 0.3.0 (2026-12-30)

Thin lines, hatches, tiles, pictures in strips and groups are drawn nearer to what the page says, text and values that were missing are seen, heavy drawings
are quicker, and files made to do harm take less time and memory.

### What is drawn better

Text and forms:

- Text that was missing or wrong is there: in colours that the file leaves undefined, in some Chinese fonts, in fonts whose data begins with a zero, and the
  signs that a document names well and its font does not. A font that is cut short gives way to another, and no longer comes out in pieces.
- The value of a text field or of a list, the boxes of buttons that are off and the tick of a check box are seen in more forms, as in those of OpenOffice.
- Round letters, discs and curves have their right size and smoother edges, and the bends of a line are not darker than the rest.
- Letters that are small drawings of their own (Type 3 fonts) take the pen, the dashes and the opacity of the text.

Lines, hatches and maps:

- Hatches, boards and other patterns are even, with no pale line between their cells.
- Shapes of one drawing that touch leave no faint line between them, as in maps, boards and meshes. It is so in most of them, not in all.
- On crowded pages, thin lines and strips keep their width. Some vanished, or came out much too dark or too faint.
- A shape written 65,536 times in the same place no longer vanishes.

Pictures:

- A scan or a logo cut in strips or tiles shows no lines between them, and thin strips keep their ink.
- White scans have no grey line around them, and letters that are small pictures have their edges.
- Turned pictures have smooth borders between their squares, so turned QR codes are read more often.
- Pictures with a mask or an opacity inside, those of two or of many inks, and some logos in Flate have the shape and the colours that the file says.
- What comes after a picture written inside the page is no longer lost. It could be, with pictures of ArcGIS and ReportLab among others.

Colours, groups and layers:

- Groups inside groups stay sharp, and copies of a group with a blend mode, such as Difference, are neither too dark nor too light.
- Faint layers one over another keep their colours better.
- Gradients made of triangles or patches in spot inks, CMYK or Lab go through the inks, as the standard says.
- A soft mask that paints nothing hides all, and a note whose drawing is in a hidden layer is not seen.

The whole page:

- An encrypted file with something after its end is no longer blank.
- A page with a huge content comes out the same each time, on a computer with the same number of threads.
- A page says that it is partial in more cases where something is missing: a JPEG 2000 picture that is cut, contents too deep one inside another, or gradients that are
  left half way.

### What is faster

The times are of Linux servers, unless they say otherwise, and only for comparing with 0.2.1.

- Huge drawings, also those inside a form, as programs that put a page inside another write them: one of 1.4 million blocks takes 2.8 s, and took 6.5.
- Photographs drawn many times on a page: from 0.3 to 1.4 s of work, where it was from 3.4 to 9.
- Large scans of one ink, pictures with a table of colours, photographs made smaller, and pages of many small faxes.
- Gradients made of many triangles or thin patches: a page of 3,500 strips takes 0.5 s of work, and took 12.
- Drawings computed by long functions, such as fractals, in less than half of the work, and pages of 100,000 clips in about a third.
- Large compressed streams, and files ciphered with AES.
- `--profile` of the command says why a page takes that long, and not only where.

### Files made to do harm

- The command gives a page 30 s, and not 80. What is not drawn by then is left out, and the page says so. `SANGUINA_LIMIT` gives it other seconds. The reader still waits for
  60, as before, while you go on reading.
- The clock is looked at in places where it was not: a page of more than ten million clips, or of a hundred million blanks drawn many times, went far past its time.
- Fonts padded with half a gigabyte, letters of thousands of moves that draw nothing and millions of dash patterns no longer fill the memory.
- A list of more than four million things is left out, and the pages that need it say so.
- Forms may be some 600 deep one inside another, and groups, patterns, soft masks and Type 3 letters some 200. It was 110 for all, and what was deeper was left out in
  silence.
- Damaged files with many streams that never end, tiny JPEG 2000 pictures that ask for millions of pieces, and functions of thousands of conditions are read much sooner.

### What gets worse or slower

- A page that needs more than 30 s in the command, and came out whole in 80, is now partial. On a slow computer that can be a huge picture: one of 46341 × 46341 took 53 s
  with 8 threads.
- Pages with many copies of groups may take two or three times the memory, up to 1.1 GB in those that were tried. Most take less time, but some take two or three times the
  work.
- Huge pictures are unpacked by many threads at once, with 4 threads or more: sooner, but with some 40% more work and about 1 GB of memory.
- A page of many thousands of small pictures takes more work: from 7 to 15% in the real ones that were tried, and up to half as much again in those made for it. One of 200,000 takes
  381 MB, and took 229.
- A page of 100,000 clips takes 560 MB, and took 330; if they are inside a form, 454 and not 325.
- A page of more than 50 MB of tiny shapes under many wide clips takes about twice the work: it is the price of drawing it the same each time.
- A form of more than four million shapes may take twice the work, and a few pixels change where its parts meet.
- In pictures of seven inks or more, places where many inks are mixed may be off in their colour, by 20 levels of 255 on average in the worst made for it.
- Lines under 0.3 pixels between two filled cells can still vanish on a crowded page.

### In the arena

It got 0.993 out of 1, on a MacBook with an M4, with the arena at 87e449d1, on 30 December 2026, and one seed. The arena changed its rules later that day, with a new axis for text and
another formula, and this version is not measured with them. That arena also scored in another way than before, so this does not compare with the figures of the versions below: with it and another seed, 0.2.1 got 0.966, and this version, a little before it was finished, 0.994. All the ordinary and the hard pages are drawn and accepted, and it holds out
against all of its 277 hostile files and 150 damaged ones. Two pages of 236 of conformance fail, and two real pages: one of 792 of pdf.js and one of 1254 drawn by lot. It took up to 6.9 GB in
one of the hard pages. [The results](docs/results.md#v030) have the rest.

## 0.2.1 (2026-12-28)

Three faults, corrected: one that 0.2.0 brought, and two older ones.

- A page whose drawing needs a calculator function of more than a million steps is drawn again. 0.2.0 left the drawing out, and said that
  the page was partial. One of the hard pages of PDF Arena, enigma, is like that; ordinary files rarely are. The limit is again the
  four million steps of 0.1.9.
- Gradients of long calculator functions, made to hang the reader, went past the 80 s of a page, in the versions before too. Each of those
  functions looks at the clock now whenever it is asked, and the page says that it is partial.
- A colour profile that names an empty list as its other colour space stopped the engine, in 0.1.9 too. Now its colours are drawn. It is one
  of the 199 hostile files of the arena, which counts only what the system stops: 0.2.0 held out against 198 of them.

What gets worse against 0.1.9: a page of millions of shaded triangles takes about 16% longer (2.7 → 3.1 s).

With the arena's files of 28 December 2026 (f390635b), which are not those of the figures below, and against 0.1.9:

<!-- figures 4cf4baa f781af3 2026-12-28 -->
| Suite | 525608750 | 929882226 | 840069937 |
|---|---|---|---|
| Stability, hostile files | 195 / 199 → 199 / 199 | 195 / 199 → 199 / 199 | 195 / 199 → 199 / 199 |
| Real pages, pdf.js | 791 / 792 | 791 / 792 | 791 / 792 |
| Fidelity | 0.974 → 0.978 | 0.969 → 0.972 | 0.968 → 0.972 |
| Interactivity | 0.988 → 0.989 | 0.987 → 0.988 | 0.989 |
| **Overall, as the arena computes it** | 0.988 → 0.993 | 0.987 → 0.992 | 0.987 → 0.992 |
| Interactivity, as if all took 1.45 times longer | 0.9777 → 0.9778 | 0.9701 → 0.9774 | 0.9785 → 0.9790 |
| Overall, as if all took 1.45 times longer | 0.9862 → 0.9910 | 0.9837 → 0.9896 | 0.9852 → 0.9900 |

Full before and after: everyday pages, conformance, monsters, the monsters in other writings, mutations, internet.

## 0.2.0 (2026-12-28)

**Fault, corrected in 0.2.1:** a calculator function of more than a million steps is refused, and what it draws is missing.

Translucent layers keep their colours, and files made to hang the reader or to fill the memory no longer do.

- Where four or more translucent shapes lie one over another, their colours no longer drift: they are added up in 16 bits, and
  each step was rounded to one of 256 levels. Forty layers of an opacity of 0.01 came out 11 levels too dark, on any page.
- Gradients computed by a function are asked at points that are right to one or two bits more. It is only seen with functions
  that turn the last bit into another colour, as fractals.
- A damaged or malicious picture in JBIG2 that names one large symbol a thousand times, or lays it without end, asked for more than
  24 GB or never finished. Now each symbol is there once, what such a picture may have at a time and do has a limit for its size, and
  it looks at the clock. Text, line art and fax in JBIG2 of up to an A0 at 600 dots per inch are drawn whole: 0.1.9 left the largest
  ones blank or cut, some without saying so. Halftones are drawn up to 200 million pixels at least, as before; a fine one in an A0 at
  600 is still left out, and the page says that it is partial. A text without symbols in JBIG2 no longer stops the engine.
- A soft mask in JPEG or JPEG 2000 whose real size is not the one it says stopped the engine. Now it covers its picture.
- A fax of a few bytes that says it is 80,000 x 80,000, and is shown larger than its size, asked for more than 9 GB. Of a picture so
  large only the part that is seen is kept, now in 0.8 GB. CCITT also looks at the clock.
- A calculator function with braces that no `if` or `ifelse` uses left the engine running for ever. Now it is no function, and what
  needs it is not drawn. The steps of all the calculators of a page have a limit too.
- A content that unpacks into more than a thousand million blanks took up to 30 s, and now 1. ASCII85 has the limit of size of the other
  filters, and a page says that it is partial if one of its streams was cut there.
- A chain of 20,000 clips, a function with a hundred thousand nested conditions, and pictures or meshes whose colours a long function
  says, went past the limit of 80 s for a page. They look at the clock now. A calculator has a million steps at most,
  and a page that loses a colour for that, or for one that makes no sense, says that it is partial.
- A font that declares 200,000 kinds of codes took 20 s or more for a page of text. Now it takes no longer than another.
- JPEG 2000 looks at the clock too, and has a limit of blocks, precincts and packets, that of precincts for the whole page.
  A file of 2 KB that asked for a precinct for each pixel took more than 6 GB, and one with many changes of order never ended.
- A font of two bytes that is not in the file but says its characters is taken from the font of the system with that name, as the fonts
  of one byte were. Letters of Arial Bold outside western Europe were drawn thin (`issue2840` and `issue5244` of pdf.js).
- A huge page that adds a slanted clip in each megabyte takes no longer than in 0.1.8. In 0.1.9 it took 3 to 5 times longer, and with
  480 of them it ended partial. A page made mostly of `q` and `Q` is also read as fast as before.

What gets worse: pages with many translucent layers take longer, up to a quarter in the public files that were tried. A small one may
take almost twice as long, which is a few milliseconds, and it is up to three times when they are under a soft mask of thousands of
shapes and drawn very large. A layer in 16 bits takes more memory while its rows are painted. Some damaged pages that ended whole now
say that they are partial, with the same pixels: what a limit cuts is no longer kept quiet. A calculator of more than a million steps
is refused, where 0.1.9 took four million. A chain of thousands of clips under many shapes still uses the 80 s of a page. Rarely, on a
page with other translucent things, a pile of groups that are opaque as a whole, with faint things inside, may show a line between one
band of rows and the next.

This version was not measured on macOS: 0.2.1, which corrects it, was, and its figures are above. On
Linux, with the arena's files of today (f390635b), it held out against 198 of its 199 hostile files (0.2.1 corrects the other) and 150
damaged ones, with two seeds, and drew its 101 pages of conformance. Of 1358 pages of public files, 24 are not as in 0.1.9, nearly all
of them with translucent things: by four levels of 255 at most, but in one page of blend modes, where a few hundred pixels change
more.

## 0.1.9 (2026-12-27)

Pages with millions of tiny shapes are drawn sooner, the layers of a document can be chosen, and links open on Windows.

- On Windows, links to the web open in the browser, as in the other systems.
- When the browser does not open, the reader says so, and the address stays to be copied. It said nothing, on any system.
- The layers of a document, as those of a plan or a map, are seen or not as you like (F6, or Layers, only there when it has some):
  in the order and the groups that the document gives them, one at a time where it says so, and not the ones it locks. The page
  stays in its place, and the search, the text and the links are of what is seen. A button puts them back as the document has
  them. Nothing of this is written in the file or kept.
- A group of thousands of layers that has itself inside kept a page busy for seconds, past any limit of time. Now it ends at once,
  and the page says that it is partial.
- Pages with millions of tiny shapes, as a map of a whole city seen from far, are drawn in about 70% of the time and with a
  little less memory, and their smallest details are closer to what they should be.

What gets worse: a page with 22 million lines without length needs 14% more memory, 2.0 → 2.3 GB, though it takes 1.9 s and took
3.1. Shapes of a third of a pixel, repeated by the thousand over the same place, are 0.1 levels of 255 further from the right
colour. A huge page that adds one more slanted clip in each megabyte, and never takes them out, is 3 to 5 times slower, and with
hundreds of them it ends partial and says so: it was only seen in pages made to look for it, and is to be corrected in the next
version.

Against 0.1.8. Measured at aeccfb3; only texts, results and the number of the version changed after it.

<!-- figures aeccfb3 a833eae 2026-12-27T15 -->
| Suite | 525608750 |
|---|---|
| Real pages, pdf.js | 791 / 792 |
| Fidelity | 0.974 |
| Interactivity | 0.982 → 0.991 |
| **Overall, as the arena computes it** | 0.991 → 0.993 |
| Interactivity, as if all took 1.45 times longer | 0.9722 → 0.9805 |
| Overall, as if all took 1.45 times longer | 0.9891 → 0.9908 |

Full before and after: everyday pages, conformance, monsters, hostile files, mutations, internet.

On a seed that no engine had seen before, 935381044, run once with each: the same suites full, 791 / 792 of pdf.js, fidelity
0.975, interactivity 0.985 → 0.989, overall 0.992 → 0.993.

## 0.1.8 (2026-12-27)

The reader becomes one for every day, there are files to download, and pages with much text or large photographs are drawn sooner.

- Each version has files to download, for macOS on Apple processors and for Linux (x86-64 and ARM), and for Windows
  as an experiment: the reader and the command, with their sums. [docs/downloads.md](docs/downloads.md) says how to begin, and what macOS answers to what is not
  signed with an Apple account.
- On Windows, letters that a document lacks come from the fonts of the system.
- The engine can read the text of a page, with the place of each letter and in reading order, columns included. It is for the
  reader: drawing is the same and takes the same.
- Arabic and Hebrew are read from right to left, with the numbers and the Latin words in them as they go, their columns too,
  and with letters instead of shapes of letters. Vowels and points do not matter to find a word. Where the document says what
  a piece of it stands for (`ActualText`), that is what is found and copied.
- Notes and fields without a drawing are read with their words whole, also in letters that their font lacks: they came with a
  space between each two.
- The reader finds words: Ctrl+F (Cmd+F on macOS), Enter or F3 for the next one and with Shift for the one before. Case,
  accents and words cut at the end of a line do not matter. All that is found is marked, and the window goes on meanwhile.
- Text is selected with the mouse, across pages too, and copied with Ctrl+C. Two clicks take a word, three a line, Shift and a
  click make the selection longer, and Ctrl+A takes the page. Out of the text, the mouse still moves the pages.
- The reader follows the links of a document, and Alt+Left and Alt+Right (Cmd+[ and Cmd+]) go back and forward. A link to the
  web shows where it goes, the host first and by itself, and only opens it, in the browser, if you say so; only `http`,
  `https` and `mailto`. Links to programs, scripts and other files do nothing.
- The outline of a document opens at the side (F9, or Contents), and marks where you are. Pages are called as the document
  calls them (iv, A-3), and the page box takes those names too.
- Small pictures of the pages open at the side too (F7, or Pages), and a click goes to one. Only those in sight are drawn, after
  the page that is read and what is being searched, and few are kept.
- When the file of a document changes on the disk, as when LaTeX or Typst write it again, the reader reads it again and stays
  in the same page and place, with the same zoom. One that is half written is not shown until it is whole.
- In a document with hundreds of thousands of pages in one list, going from a page to the next does not go through the whole list
  again.
- Ctrl+I (Cmd+I, or More and Properties) shows what a document says about itself: title, author, dates, version, sizes of its
  pages, fonts and whether it has a password.
- The reader asks for the password of a document that needs one, says why a file cannot be opened, takes paths with quotes or
  from the home folder, and on macOS files are chosen with the dialog of the system (Cmd+O). It remembers nothing of any of them: the password is
  overwritten as soon as it is used, and its field has only dots, also to copy from.
- The reader has a scroll bar, says when a page or a long copy is taking its time, and shows nothing that is of no use before
  a document is open.
- The bar of the reader has the name of the document, and its path when you click on it; its buttons go in groups, and what is
  on is marked. The outline is plain lines.
- The boxes to write in have an edge, can be read in the dark window, and their cursor is where the text ends: letters were
  counted as if all were as wide.
- The reader turns the pages (Ctrl+R), fits a whole one in the window (Ctrl+2), shows two side by side (Ctrl+3) and takes the
  whole screen (Ctrl+Shift+F). F1 has the list of keys.
- On macOS, `sh reader/build.sh app` makes an application with its icon, which opens PDFs with a double click or "Open with". On
  Linux there is a `.desktop` file. Neither is installed, nor becomes the usual program for PDFs.
- A file that another program cuts short or writes again while it is open no longer ends the reader, up to 256 MB.
- The window of the reader is dark or light (F8), and tells a screen reader the page, its text and what a search finds, where
  Blood's window library has one to talk to: macOS, not Linux.
- A letter that comes again in the same size is moved, not made straight from its curves again, and showing a string no longer
  moves its whole font in memory. Placing letters takes less than half (515 → 220 ms in 575 pages of the internet turned one
  after another) and those pages 13% less in all. Up to 1 MB of sides is kept for each thread, plus one letter, and a page
  where every letter has another size takes no longer than before. Two of every three pages change, in 0.015% of their
  pixels: nearly all by one level of 255 and none by more than 17, where a curve is cut into one piece more or less.
- Pages with large photographs are drawn sooner. A JPEG without restart markers is read by many threads too, each from a place in
  the middle; one with them is read by many threads however large it is; and a Flate picture that unpacks to more than eight
  times its size is reduced by many. On pages of the internet, from the engine with the change above to this one: 32.7 → 11.5 ms
  with a photograph of 10 megapixels, 8.0 → 5.6 ms with one of 5, and 11.1 → 7.7 ms with a Flate picture of 9. The pixels
  are the same. It costs memory in some: those pages take 35 → 34, 21 → 28 and 29 → 60 MB.
- A page with a huge picture packed with Flate stops when its time is over, and says that it is partial.
- JPEG without loss, of 2 to 16 bits per sample.
- Brotli with large windows. Reading any Brotli looks at the clock.
- Pages with hundreds of transparent groups as large as the page, or with thousands of patterns that are a shading, no longer go
  on for many seconds after their time is over.
- The letters of a Type 3 font that names no resources find those of the form where they are written, not only those of the page.
- The pixels of all the pictures and shadings of a page have a limit together: a page of hundreds of large ones took 1.5 GB, and now stops
  below 1 GB and says that it is partial.
- A page that uses a picture, a form, a shading, a pattern or a font that the file does not have, or that makes no sense, says that it is partial. It was left out in silence.
- Letters filled with a pattern whose cells are written in the same font are filled. Only their outline was seen.
- Text in the cells of a pattern no longer moves the text that it fills, nor loses what comes after.
- A JPEG 2000 picture coded for high throughput (part 15) is left out and the page says that it is partial. It was drawn as noise.

What gets worse: the memory of some pages with large photographs, as said above.

Against 0.1.7. Measured at b6847b5; only texts and results changed after it.

<!-- figures b6847b5 47e085b 2026-12-27 -->
| Suite | 525608750 |
|---|---|
| Real pages, pdf.js | 791 / 792 |
| Fidelity | 0.974 |
| Interactivity | 0.983 → 0.985 |
| **Overall, as the arena computes it** | 0.991 → 0.992 |
| Interactivity, as if all took 1.45 times longer | 0.9659 → 0.9755 |
| Overall, as if all took 1.45 times longer | 0.9879 → 0.9898 |

Full before and after: everyday pages, conformance, monsters, hostile files, mutations, internet.

On a seed that no engine had seen before, 759649128, run once with each: the same suites full, 791 / 792 of pdf.js, fidelity
0.975, interactivity 0.977 → 0.983, overall 0.990 → 0.991. Part of that is noise: 0.1.7 opened pages slower in that run (3.9 ms)
than in the one that is stored (3.1).

## 0.1.7 (2026-12-27)

Huge and crowded pages, and pages with several pictures, are drawn sooner. Documents with a password open, and more of what
a page can have is drawn: annotations, form fields, and colours with the profile of a printing press.

- A document of a few hundred bytes with a layer that depends on itself ended the program, or kept it busy without end. Now
  the page is drawn, and says that it is partial.
- Colour spaces that share a large table of a function keep one copy of it, not one each: 1500 of them took more than 5 GB. What
  the functions of a page may keep has a limit, and reading them looks at the clock.
- A huge picture packed with Flate is unpacked, freed of its predictor and reduced by many threads, a piece at a time. The
  page of gigapixel takes 2.8 s on its own, and took 10 to 13 (in the arena, 4 and 13 to 16); its drawing is the same to the
  last bit. It needs about 450 MB, and needed 36 (without counting the file). A picture that shrank to less than an eighth
  is read by one thread, as before. One whose stream has much more than it should takes little more memory than its rows, and
  of several pictures read at once only the longest is unpacked by many threads.
- Shapes smaller than a pixel that lie side by side share the pixel out by their areas, instead of being painted on a grid
  four times finer. The page of abismo takes a third less, 1.1 → 0.73 s. A quarter of its pixels change, nearly all by one
  or two levels of 255 and none by more than 38; the largest changes are where dark letters lie over tiny buildings.
  Against a drawing eight times larger, the mean error of that page goes from 2.3 to 2.4 levels of 255; on 11 random pages
  crowded with such shapes it goes down. Of 4178 other pages compared one changes, by one level.
- The pictures of a page wait until its content is read, and then many threads unpack them at the same time. Pages of the
  internet with several take from 1.4 to 2.6 times less, as 19.8 → 7.5 ms, 16.8 → 7.7 and 14.2 → 7.2. Their drawings are the
  same to the last bit: 4946 pages compared. Turning pages needs 4 MB more on average, and 17 at most.
- A page that draws large pictures thousands of times stops at the 80 seconds and says that it is partial. The clock was only
  looked at every 512 pictures.
- A JPEG that says it has restart markers and has none is no longer looked through to its end at each place where one should
  be: a PDF of 2 KB took more than 110 s. The clock is also looked at inside a JPEG, and a page left halfway says so.
- The memory of a JPEG counts its coefficients and all its components: a file of less than 1 KB took 4.4 GB. One that would
  need more than 1 GB is left out, and the page says that it is partial.
- Large tables of functions are no longer copied for each thread that reads a long content, nor for each cell of a pattern: a
  page of 11 MB with twenty of them took 2.7 GB, and now 0.4. A picture whose stream is much longer than it should is
  read by rows, not whole: a page with a hundred of them took 1.4 GB, and now 30 MB.
- Calculator functions whose steps multiply, add and take a remainder, with whole numbers below 2^24, do it four steps at a
  time and with numbers of 32 bits, where it is exact. The page of enigma takes 2.4 s, and took 9.3; its drawing is the same.
- In pictures of 16 bits and four inks, a pixel with all of them full was left transparent instead of black.
- A document that needs a password opens with it, the user's or the owner's: in the variable `SANGUINA_PASSWORD`, with
  `--password TEXT` before the file, or `Doc.open_with` in the engine. RC4, AES-128 and AES-256.
- Streams compressed with Brotli (`BrotliDecode`) are read.
- A content that cannot be decompressed leaves the page partial.
- A stencil filled with a tiling pattern keeps the soft mask that was set.
- On macOS, the fonts of the system are also used in annotations, in patterns and in forms inside other forms.
- On Linux, letters that neither the document nor the fonts of the engine have come from the fonts of the system, if any of
  them has them. A page that needs them is drawn twice the first time. The families that macOS brings (Arial, Times New
  Roman...) are also used if they are installed.
- Text in fonts of two bytes that the file does not carry uses the fonts of the engine for the letters that they have. It was
  left out where the system had no other font.
- Annotations that do not bring their own drawing are drawn: borders of links, highlights, underlines, lines, shapes, ink, free
  text, notes and stamps. Form fields too: texts, lists, check boxes and buttons, with their borders and colours.
- Colours with the profile of a printing press (ICC, CMYK) are those of the profile, not those of general inks. Also RGB with
  a table.
- In vertical writing with a font that the document does not carry, brackets, commas and long vowels are those of vertical
  text.
- A layer that says it is not for the screen is hidden, if the document wants that to count (`AS`).
- Objects that a file marks as free for old readers and lists in a stream for the others are found.
- `DeviceN` whose inks are all `/None` paints nothing.
- Plain greys, colours and inks are the ones that the page says (`DefaultGray`, `DefaultRGB`, `DefaultCMYK`).
- In an encrypted document, a stream that says how it is ciphered itself (`/Crypt`) is read that way.
- Type 1 fonts whose letters are asked for by number no longer show the letter next to it.
- Text of fonts that the document does not carry, written with the numbers of their glyphs, is shown as in the usual fonts. It is
  a guess, and the page is partial.
- A group that takes the place of others (`/K`) and blends is blended with what is below them, and leaves alone what it does not paint.
- Notes and other annotations that ask not to be turned with the page stay upright on turned pages.
- Letters of a font that the document does not carry are seen even if it says that they are almost of no width.
- JPEG with arithmetic coding, sequential and progressive, is read.
- Colours with a profile whose table is of version 4 (`mAB`), greys with a profile, and `CalGray` and `CalRGB` with their gamma and
  their white, are the ones they say.
- Arabic and Hebrew in fields and notes that bring no drawing are joined and go from right to left, also with numbers and
  Latin letters in between.
- A JPEG whose header says more rows than the document does has those of the document. It was grey if there were many more.
- `CalRGB` without a matrix is no longer taken for the colours of the screen.
- An inline image with both the short key and the long one for something follows the short one.
- Pages and fonts that a file writes as streams are read.
- Brackets in fields and notes that go from right to left stay with what they have inside, and the spaces at the end of a line do not go
  to its beginning.
- Annotations with up to 100,000 numbers and texts of up to 200,000 bytes are drawn whole; past that, the page says that it is partial.

What gets worse: photographs in CMYK with a profile are slower, as their colours are now the profile's (one of 12 megapixels
at 1000 pixels wide, 31 → 37 ms). A page drawn at once after one with several pictures takes up to
1.5 times longer, 1 ms more in the pages looked at: with many cores at work the processor lowers its speed, and takes a
moment to raise it again. With a pause between both pages it takes the same as before. The page of marcas_abiertas goes from
0.168 to 0.205 s. The page of gigapixel needs more memory, as said above.

Against 0.1.6. Measured at 47e085b; only texts and results changed after it.

<!-- figures 47e085b bde63a8 2026-12-27T07 -->
| Suite | 525608750 | 929882226 | 840069937 |
|---|---|---|---|
| Real pages, pdf.js | 791 / 792 | 791 / 792 | 791 / 792 |
| Fidelity | 0.974 | 0.972 | 0.972 |
| Interactivity | 0.974 → 0.983 | 0.971 → 0.983 | 0.974 → 0.982 |
| **Overall, as the arena computes it** | 0.990 → 0.991 | 0.988 → 0.991 | 0.989 → 0.991 |
| Interactivity, as if all took 1.45 times longer | 0.9568 → 0.9659 | 0.9533 → 0.9653 | 0.9568 → 0.9647 |
| Overall, as if all took 1.45 times longer | 0.9861 → 0.9879 | 0.9849 → 0.9873 | 0.9856 → 0.9872 |

Full before and after: everyday pages, conformance, monsters, hostile files, mutations, internet.

On a seed that no engine had seen before, 301844034, run once: the same suites full, 791 / 792 of pdf.js, fidelity 0.975,
interactivity 0.973 → 0.984, overall 0.990 → 0.992.

## 0.1.6 (2026-12-27)

Pages with photographs, faxes, large letters or the same small picture many times are drawn sooner.

- A picture that comes again on a page, enlarged, is not unpacked again if its data, resources and colour are the same. What
  is kept for this has a limit, 256 MB for each page; past it, pictures are read each time, as before.
- JPEG: where the file has markers to start again from, several threads read it, and otherwise the pixels are worked out
  while the rest is read.
- Faxes are read by whole bytes, and grey pictures stay as they are until they are painted.
- The points of a curve are worked out two numbers at a time.
- A JPEG can ask for its whole picture to be read again in every ten bytes. 0.1.5 had not finished one of 1 MB after 40 s.
  Now there is a limit, that file takes less than 4 s, and the page says that it is partial.

By turns with 0.1.5, median of eight, in pages of the internet: enlarged to 4000 pixels, 15.9 → 11.6 ms, 58 → 48 and
12.4 → 10.5; at 1000 pixels, 60 → 41 and 27 → 17. Most pages, which have none of this, take the same.

Known cost: a JPEG with those markers takes up to 34 MB more. The rest of the memory is the same.

The drawings are the same: 4178 pages and the 51 of the monsters, to the last bit. In damaged files some differ: of 1200
JPEG and fax pages with bytes spoiled on purpose, 4. In the four the damage looks like the start of another scan; 0.1.5
painted grey over good rows, and now more of the picture is kept.

Against 0.1.5. Measured at bde63a8; only texts and results changed after it.

<!-- figures bde63a8 c98790b 2026-12-27T03 -->
| Suite | 525608750 | 929882226 | 840069937 |
|---|---|---|---|
| Real pages, pdf.js | 791 / 792 | 791 / 792 | 791 / 792 |
| Fidelity | 0.974 | 0.972 | 0.972 |
| Interactivity | 0.958 → 0.974 | 0.959 → 0.974 | 0.960 → 0.975 |
| **Overall, as the arena computes it** | 0.986 → 0.990 | 0.986 → 0.989 | 0.986 → 0.989 |

Full before and after: everyday pages, conformance, monsters, hostile files, mutations, internet.

On a seed that no engine had seen before, 273788506, run once: the same suites full, 791 / 792 of pdf.js, fidelity 0.971,
interactivity 0.974, overall 0.989.

## 0.1.5 (2026-12-26)

Some files with a very long content are drawn sooner, and two kinds of broken file no longer stop the program.

- A long stream is always inflated by all the threads that can. One of them could take a few bytes in the middle for the end
  of the stream, and then a single thread did it all again. It only shows in some files: of eleven of the arena's giant pages,
  in two, 847234910 (1.6 → 1.1 s, and 3.1 → 2.2 GB) and 759911325 (1.7 → 1.1 s). The others gain up to 0.1 s, and the
  rest of the files take the same.
- A picture squeezed to almost nothing, or a CFF font with absurd offsets or subroutine numbers, no longer stops the program.
  0.1.4 stops on such a file.

The drawings are the same: 4178 pages and the 51 of the monsters, to the last bit.

Against 0.1.4. Measured at 2bf7d27; only texts, results and the number of the version changed after it.

<!-- figures 2bf7d27 4fb334c 2026-12-26 -->
| Suite | 525608750 | 929882226 | 840069937 |
|---|---|---|---|
| Real pages, pdf.js | 791 / 792 | 791 / 792 | 791 / 792 |
| Fidelity | 0.974 | 0.972 | 0.972 |
| Interactivity | 0.958 → 0.956 | 0.957 → 0.956 | 0.958 → 0.956 |
| **Overall, as the arena computes it** | 0.986 | 0.986 → 0.985 | 0.986 → 0.985 |

Full before and after: everyday pages, conformance, monsters, hostile files, mutations, internet.

The score does not gain anything on these seeds. What interactivity loses is the clock: with both engines by turns on the same
120 pages, eight times, the difference is 0.1%, more in opening and less in zoom.

On a seed that no engine had seen before, 759911325, run once: the same suites full, 791 / 792 of pdf.js, fidelity 0.977,
interactivity 0.962, overall 0.988.

## 0.1.4 (2026-12-26)

Pages with a great many lines, nested clips or patterns come closer to the exact drawing.

- Where a page is painted on a finer grid, clips inside clips, and strips and cells that lie side by side, are all or nothing
  at each of its points. Before, what is below showed through the sides that they share. Shapes that only cross keep their
  exact coverage.
- Dashes far shorter than a pixel are drawn as a whole line, that much fainter. The arena's page of them takes 0.04 s
  instead of 0.3 s, and 0.1 GB instead of 0.6 GB.
- The small pictures from which cells of patterns are repeated have more points: 4 or 6 for each pixel, not 2 or 4.
- Outlines that pile up many times over each pixel are read at twice as many points.

- The reader shows the page as it was, enlarged or shrunk, at once: it only waits when it has nothing to show. The longest
  time that its window did not answer, in ms, in three runs of the same scrolls and zooms, by turns with 0.1.3: guiones
  40 → 15 (scroll) and 51 → 48 (zoom), babel 121 → 87 and 114 → 50.

Known cost, in the arena's monsters: ovillo takes 0.9 s more, cebolla 0.2 to 0.4 s more, and the enlarged page of babel up
to 0.3 s more and, with one seed, 0.2 GB more. Ordinary pages take the same.

Against 0.1.3. Measured at 7384e01; only the reader, texts, results and the number of the version changed after it.

<!-- figures 7384e01 4a19d53 2026-12-26 -->
| Suite | 525608750 | 929882226 | 840069937 |
|---|---|---|---|
| Real pages, pdf.js | 791 / 792 | 791 / 792 | 791 / 792 |
| Fidelity | 0.968 → 0.974 | 0.961 → 0.972 | 0.962 → 0.972 |
| Interactivity | 0.951 → 0.960 | 0.950 → 0.958 | 0.951 → 0.956 |
| **Overall, as the arena computes it** | 0.984 → 0.987 | 0.982 → 0.986 | 0.982 → 0.985 |

Full before and after: everyday pages, conformance, monsters, hostile files, mutations, internet.

Interactivity did not change: 0.1.3 had 0.958 to 0.960 in an earlier run of the same day, and the difference is the clock.
What this version gains is the fidelity, 0.001 to 0.002 of the overall score.

On a seed that no engine had seen before, 503746895, run once: the same suites full, 791 / 792 of pdf.js, fidelity 0.968,
interactivity 0.958, overall 0.985.

## 0.1.3 (2026-12-26)

Faster where it was slowest, with the same pixels, and a reader whose window goes on while a page is drawn.

- Contents of many megabytes are inflated, run and sorted by many threads: the arena's giant page takes 1.0 to 1.1 s
  instead of 2.7 to 3.0 s (1.6 s on the seed not seen before), and less memory.
- JPEG 2000 pictures cut into small tiles are decoded several tiles at a time, and rows of pictures lose their predictor in
  another thread: the pages that opened slowest take a third of the time.
- The reader draws its pages in another thread. Until one is ready it shows the page as it was, enlarged or shrunk, and it
  drops the drawings that are no longer needed.
- Two crashes of 0.1.2 are fixed. Two kinds of broken picture stopped the engine: a JPEG 2000 that never says how it is
  coded, and a mask of 9 to 15 bits.

The longest time that the window did not answer, in ms, in three runs of the same scrolls and zooms on macOS:

| Document | Scroll | Zoom |
|---|---|---|
| Ordinary, 54 pages | 33 → 25 | 62 → 37 |
| guiones, a thousand lines of tiny dashes | 29 → 32 | 1727 → 46 |
| babel, patterns inside patterns | 1682 → 222 | 989 → 199 |

What is left in babel is the window waiting for a core while the drawing uses them all. It was measured with the window in
the background, where macOS gives it no preference.

Against 0.1.2. Measured at fc1cf65; only texts, results, a test of the reader and the number of the version changed
after it.

<!-- figures fc1cf65 df40c3a 2026-12-26 -->
| Suite | 525608750 | 929882226 | 840069937 |
|---|---|---|---|
| Real pages, pdf.js | 791 / 792 | 791 / 792 | 791 / 792 |
| Fidelity | 0.968 | 0.961 | 0.962 |
| Interactivity | 0.927 → 0.960 | 0.927 → 0.959 | 0.927 → 0.958 |
| **Overall, as the arena computes it** | 0.979 → 0.985 | 0.977 → 0.984 | 0.978 → 0.984 |

Full before and after: everyday pages, conformance, monsters, hostile files, mutations, internet.

On a seed that no engine had seen before, 847234910, run once: the same suites full, 791 / 792 of pdf.js, fidelity 0.963,
interactivity 0.951, overall 0.983.

## 0.1.2 (2026-12-26)

Pages closer to the exact drawing, where many sides meet in a pixel.

- Where more sides pass than there are pixels, coverage is worked out on a grid two or four times finer. Ordinary pages
  seldom need it, and take the same time.
- A page that is not a whole number of pixels is cut at its edge, not stretched to fill the last one.
- Patterns and groups drawn as shrunk pictures are read between their points, not at the nearest one.
- The measurements are kept in the repository, and one command compares two versions
  ([docs/measuring.md](docs/measuring.md#measure-a-round)).

Known cost: crowded pages take longer, also when zooming in the reader. The worst of the arena's, cebolla, takes about 1 s
more.

Against 0.1.1. Measured at 9ee1367; only texts, results and the number of the version changed after it.

<!-- figures 9ee1367 fd46941 2026-12-26 -->
| Suite | 525608750 | 929882226 | 840069937 |
|---|---|---|---|
| Real pages, pdf.js | 790 / 792 → 791 / 792 | 790 / 792 → 791 / 792 | 790 / 792 → 791 / 792 |
| Fidelity | 0.937 → 0.968 | 0.936 → 0.961 | 0.938 → 0.962 |
| Interactivity | 0.923 → 0.928 | 0.924 → 0.926 | 0.924 → 0.927 |
| **Overall, as the arena computes it** | 0.972 → 0.979 | 0.972 → 0.977 | 0.972 → 0.978 |

Full before and after: everyday pages, conformance, monsters, hostile files, mutations, internet.

On a seed that no engine had seen before, 716626589, run once: the same suites full, 791 / 792 of pdf.js, fidelity 0.966,
interactivity 0.928, overall 0.979.

## 0.1.1 (2026-12-26)

Mostly text: pages that came out blank now have their letters, and a page that lacks something says so.

- Chinese, Japanese and Korean text in fonts that the file does not carry. The encodings that PDF only names are inside the
  engine; the letters come from macOS's Arial Unicode.
- On macOS, Arial, Times New Roman, Georgia, Verdana and six more families come from the system when a document names them
  without carrying them.
- Files whose empty password is the owner's, not the user's, open.
- Type 3 fonts may name their codes by a known encoding, and CFF fonts may use the Expert one.
- Gradients keep their narrow stripes.
- Which TrueType fonts run the programs of their glyphs depends on what those programs do, not on a list of names.
- A missing letter, an unknown encoding or a picture that cannot be read marks the page as partial.

Known limits: pictures compressed with Brotli are not read. Without macOS's fonts, only the letters of western Europe are
there.

Against 0.1.0. Measured at 31bdac6; only the README and the number of the version changed after it.

<!-- figures 31bdac6 dd64f1f 2026-12-26 -->
| Suite | 525608750 | 929882226 | 840069937 |
|---|---|---|---|
| Real pages, pdf.js | 779 / 792 → 790 / 792 | 779 / 792 → 790 / 792 | 779 / 792 → 790 / 792 |
| Real pages, internet | 2431 / 2433 → 2433 / 2433 | 2431 / 2433 → 2433 / 2433 | 2431 / 2433 → 2433 / 2433 |
| Fidelity | 0.937 | 0.936 | 0.938 |
| Interactivity | 0.902 → 0.926 | 0.904 → 0.926 | 0.904 → 0.925 |
| **Overall, as the arena computes it** | 0.966 → 0.972 | 0.966 → 0.972 | 0.966 → 0.972 |

Full before and after: everyday pages, conformance, monsters, hostile files, mutations.

## 0.1.0 (2026-12-26)

First version of the engine and of its small desktop reader, both written in Blood 0.0.23.

- The engine draws PDF pages with its own parser, fonts, image codecs, colour, transparency and rasteriser.
- `sanguina FILE.pdf SIDE PREFIX PAGE...` draws pages to PPM files, with the arena's adapter protocol.
- `--profile FILE` writes where the time of each page goes, in the command and in the reader.
- It builds on Linux x86-64 and macOS arm64.

Known limits: some Chinese and Japanese pages come out blank, and not every page that lacks something says so.

<!-- figures dd64f1f 2026-12-26 -->
| Suite | 525608750 | 929882226 (first run) | 840069937 (first run) |
|---|---|---|---|
| Real pages, pdf.js | 779 / 792 | 779 / 792 | 779 / 792 |
| Real pages, internet | 2431 / 2433 | 2431 / 2433 | 2431 / 2433 |
| Fidelity | 0.937 | 0.936 | 0.938 |
| Interactivity | 0.902 | 0.904 | 0.904 |
| **Overall, as the arena computes it** | 0.966 | 0.966 | 0.966 |

Full: everyday pages, conformance, monsters, hostile files, mutations.
