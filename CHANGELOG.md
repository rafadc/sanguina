# Changelog

What changes for whoever uses sanguina. Each version has its figures in the [arena](https://pdf-arena.com), on a MacBook
with an Apple M4 and 16 GB. They come from [results.jsonl](test/arena/results.jsonl), which also has the times and the
memory, and `python3 test/arena/round.py --check` fails if they are not those. The columns are seeds: each writes the
arena's files in another way. [docs/results.md](docs/results.md) says what these numbers do not prove.

## Unreleased

- **Letters that are filled and stroked**, as the false bold of office programs, are drawn sooner with several threads, above all enlarged.
- **Pages with a few large transparent groups that blend**, drawn some ten times over the whole page, take up to fifteen times less.
- **Photographs squeezed in one direction**, as a cover kept with more rows to the inch than columns, are as sharp in the other as they should be. They were read at the detail of the direction that loses most.
- **Pictures that meet under clips with notches or curves**, as layout programs cut a background or the shadow round a drawing, show no faint line where they meet.
- **Colours in CMYK without a profile**, as in most things made for a press, are nearer to those of other readers: a yellow or a magenta over a whole page was up to 17 levels off.
- **Shapes that blend with what is below**, as the marks of a highlighter, are painted sooner: a page with many large ones takes about a third of the time.
- **Scanned pages in JPEG, mostly white**, are drawn sooner with several threads: at 4000 pixels about 15% on Linux (x86-64, 4 threads), and 5 to 8% on the Mac.
- **Lines of width 0**, which ask for the thinnest line there is, are as thick inside a pattern or a group that repeats as on the page. They came out some ten times fainter.
- **Pictures with a soft mask in a group that replaces what is below** (knockout) leave a hole where the mask hides them, as the standard asks unless the page says `/AIS true`. Since 0.3.2 what was below stayed there, as in most readers.
- **Fonts whose own table of codes is built on another** (`usecmap`) show all their letters. Of one built on `Identity-H` only the letters that it gives itself were seen, and none of the others if only the program of the table says what it is built on.
- **Patterns whose cell has more than one blend mode** blend each mark with the page, as the standard says, also when their cells are many or turned. They were painted as if nothing blended.
- **Pictures with a mask of their own** (`/Mask`, by shape or by colour) leave aside the soft mask that the page has set, as the standard says. Only a soft one of their own did.
- **Gradients used as a pattern with a soft mask in their own graphics state** are seen through it, as the standard says. No other reader looked at does so.
- **Translucent things in a group that replaces what is below** (knockout) let it show if the page says `/AIS true`, as in PDFium and Poppler.
- **Layers that are not meant for viewing** (their `/Intent` is another than that of the document) are seen, whatever the list says of them, as in PDFium. They could be hidden.
- **Annotations of a kind that nobody knows** are not shown if they ask for that (the `Invisible` flag).
- **Pictures in JPEG 2000 with five or six inks** have their colours. They were painted as if the first four were CMYK. With more, the page says that it is not whole.
- **A damaged JPEG 2000 picture no longer stops the engine**: one whose palette has no columns, names one that is not there or says that it has more bits than it can. It is left out, and the page says that it is not whole.
- **The command writes its drawings with less work**, above all large ones, and pages with very many thin strips of pictures are drawn sooner.
- **Faxes whose rows are filled up to a byte and have marks between them** (`/EncodedByteAlign` with end-of-line marks) are read also when it is the mark that ends with the byte, and in group 4, as in MuPDF and PDFium. They came out as noise.
- **Pages with large pictures and much else** are drawn sooner with several threads: the pictures are unpacked while the rest of the page is read. On a Linux server with 8 threads those that gain most take up to 30% less.
- **Fonts with enormous letters take much less memory**, damaged or not: 1,500 letters of 50,000 points each took 1.8 GB and take 0.6, and a small font whose letters repeat themselves without end took over 4 GB and takes 2.2.
- **Dashed lines with a pen of an absurd width**, as in a damaged file, no longer take 1.4 GB and 20 seconds: only the dashes that are seen are made.
- **Pages with many short pieces of compressed data**, as those of text with several fonts, take up to 4% less work.
- **Huge forms drawn inside a clip of letters, an open text or a group that blends in CMYK** are the same with one thread and with several. Over 4 MB of content, what the letters should have hidden was seen, or the colours were others.
- **Photographs in JPEG** are unpacked with less work: pages of them take 1.5 to 11% fewer instructions.

## 0.3.4 (2027-01-02)

The rules of tables and fractions are sharp, black ink is the black of other readers, and the squares of a QR code or of a table no longer show lines between them. Scanned pages, maps, charts and pages with photographs open sooner.

### What is drawn better

Pages and text:

- **Rules that are written as a stretched picture**, as many programs do in tables and fractions, are sharp and as dark as they should be. They came out as a faint grey over two rows of pixels.
- **Backgrounds and pictures that fill the page** reach its edge. If their size was rounded to a little less, the last row of pixels was paler.
- **Fields of forms whose own drawing is empty**, in a form that asks for them to be drawn again, have their border, background and value. Nothing was seen of them.
- **Text of only spaces used as a clip** leaves the clip as it was, as the standard says. Since 0.3.1 it hid what came after it.
- **Damaged fonts whose letters reach far from their place** are painted letter by letter. Where a letter turned the other way it made holes in those of the same line.

Lines and shapes:

- **Plain rectangles that touch**, as the squares of a QR code, the cells of a table or the steps of a gradient, show no line where they meet, also with text between them, as the field of a cell and its border.
- **The tracks of printed circuits**, and other lines written as going and coming back by the same points, have their own width. Thin ones came out too dark.
- **Lines shorter than a dash that is too fine to be seen** have all their ink, for each line begins its dashes again. They came out as faint as a long one.

Pictures and colours:

- **Black ink** (`0 0 0 1 k`) is the black of other readers, (35, 31, 32), and no longer a little darker.
- **A small soft mask with no data, or with data that cannot be read**, hides its picture, and the page says that it is partial, as a large one did. The picture was seen without it, and nothing was said.
- **Pictures of more than a million samples of side** are drawn, up to four million. They were left out.
- **Pictures cut in strips thinner than a pixel** hide what is below when they lie over others cut in the same way. A third of it was still seen.
- **Colours of four inks with a profile** begin with no ink, as the format says, and not with black.
- **Large meshes of colours in CMYK**, as those of drawing programs, are seen. They could be missing.
- **Isolated groups of four inks with plain colours** blend in those inks, as the format says. Cyan in Screen over black is white.
- **JPEG 2000 pictures** do not listen to `/Decode`, as the format says, unless they are a mask.
- **A `/Predictor` from 3 to 9**, which does not exist, is taken as none at any size. Only large pictures did.

### What gets quicker or lighter

The times were measured on a busy Linux computer, with pages of each kind, real or made for it.

- **Scanned pages in JBIG2** are drawn in about half the time.
- **JPEG photographs** are read sooner, above all those with a mark at the end of each row of blocks, as layout programs write them.
- **Photographs in CMYK** are turned into the colours of the screen sooner.
- **Pages with a picture without loss of four to eight megabytes**, as a whole page at 150 dpi, are drawn in about two thirds of the time. Their pixels are the same, also enlarged.
- **Pages with the same picture in several places**, as logos and textures, are drawn sooner: it is unpacked once.
- **Wide lines of very many short pieces**, as the curves of a chart or the coasts of a map, are drawn several times sooner.
- **Round gradients**, as the shade around a photograph, are painted about twice as fast.
- **Smooth shadings of thousands of patches**, as drawing programs make them, are drawn in about half the time.
- **Pages with turned patterns inside others** are drawn sooner, above all enlarged: only what is seen of each cell is read.
- **Pages with a drawing repeated at many sizes and proportions** are drawn several times sooner, with less memory and a little nearer to what they should be.
- **Soft masks made of tens of thousands of white shapes**, one over another, are drawn about three times sooner.

### What gets slower, or is not drawn whole

- Lines with a dash too fine to be seen, where short and long ones are mixed, now that the short ones have all their ink. In pages made to find it, 5,000 translucent ones went from 0.7 to 3.1 s of processor, and 3,000 wide ones that cross the page from 8 to 15. 300,000 short lines in one drawing take 267 MB and not 76.
- **Pictures of several million samples of side in RGB or CMYK**, that were left out before, take about half a minute on a busy computer. The page may come out partial, and says so. In greys they take 3 to 10 s.
- Coloured cells with a real gap between them keep it, however thin. For that, one of the surprise pages of the arena, 3248349, with gaps of 0.24 points, was right in 0.3.3 and is not now.

### In the arena

With a new seed, on a MacBook with an M4, this version gets 99.609 out of 100 and 0.3.3 gets 99.285. If all took 1.45 times longer they would get 99.584 and 99.235. We measured it, not the arena. The arena's own figure for 0.3.3, 99.448, is of another seed and another computer.

All the pages are right in conformance (489, and 482 in 0.3.3), everyday pages (408), text (177) and the documents of pdf.js (792), and so are the 318 hostile files and the 150 damaged ones. Of the 1263 surprise pages 1260 are right, and 1261 were in 0.3.3. The hard pages are as near to their answer as before, and turning pages takes 0.0041 points off the total, where it took 0.0255. [The results](docs/results.md#v034) have the rest.

## 0.3.3 (2027-01-01)

Scanned books and maps open sooner, footers that were missing are seen, and the lines that showed between the pieces of some pages and logos are gone. Drawings that repeat themselves many times are sharper.

### What is drawn better

Pages:

- **What is not to be printed** is seen on the screen, as the footer that some archives of papers add to each page. Some documents lost it.
- **Pages and logos cut in pieces, each with a plain rectangle and a picture**, show no line where the pieces meet.
- **Links and other annotations whose border has dashes of no length** (`/Border [10 10 10 [0]]`) have no border. A thick black frame was drawn round them.
- **A page with a broken font that should be drawn again with the one of the system**, and has no time for it, says that it is not whole. The same page could come out with other letters on a slower computer, without a word.

Text:

- **Tables of codes (CMap) built one on another** are read up to a hundred deep, and past that the page says so. From the sixth on they were left out without a word, and letters were missing or were others.
- **Translucent letters of Type 3 fonts, and those with a fill and a line,** take the place of the others of their text object where they overlap, as those of other fonts did. They were mixed.
- **Strings of letters smaller than a pixel**, one after another in one colour, are painted as one shape. Each was painted over the one before, and what is below was seen through a text that covers all of it. Loose letters of Type 3 fonts as small as that are as they were.

Drawings, pictures and colours:

- **Drawings repeated many times one inside another** (copies of a transparent group) are sharper, and their thin outlines are no longer too dark.
- **A picture with a very large mask**, turned a little, has the detail of the mask. With over 16 million samples in the mask it came out as an even veil.
- **Soft masks made of very many small shapes** that lie side by side cover all that they should. Paper was seen between the shapes.
- **Thin strips of several colours side by side**, narrower than a pixel, leave the mean of their colours. Some widths left only one of the colours.
- **A dash that would begin just where a line ends** is not drawn. With round or square ends it left a dot there.
- **Stencils painted with a gradient** (`/ImageMask`) keep inside the box of the gradient, its `/BBox`.
- **A gradient pattern may bring its own blend mode and opacity** (`/ExtGState`).
- **Gradients made of many pieces**: a function may join up to 50,000 others. With over 4,096 the gradient was missing.
- **Blends of flat colours on pages that repeat heavy groups** are as exact as on the others. A difference of two nearly equal colours was up to 9 levels too light.

### What gets quicker or lighter

The times are of one page of each kind, on a MacBook with an M4 where it is said, and else of processor on a busy Linux server.

- JPEG 2000 pictures, as those of many scanned books and maps, are drawn sooner: five real pages take 8 to 32% less time on the Mac, and six take 28 to 55% less on Linux with one thread. Some take about half of the memory, and one a little more.
- Many large translucent letters in one text object are painted over four times sooner. On the Mac one page went from 2.8 to 0.6 s.
- Pages that ask thousands of times for the same layers open at once: what a layer is, is worked out once in a page. On the Mac one went from about 3 s to a moment.

### What gets slower, or is not drawn whole

- Some pages that repeat a group many times, now that the copies are sharper. On the Mac, of the two hard pages of the arena that do so, the first page of infinito takes 1.2 to 2 times as long, 0.19 s at most, and its others up to 19% more. fractal takes 5 to 15% more.
- Pages with hundreds of turned copies of a heavy group may take two to three times as long. On Linux one with 500 copies went from 3.7 to 9.7 s. The most that we have found is 12 s more of processor. A page that 0.3.2 finished just before the limit of 30 s may come out partial, and says so.
- A soft mask of a million small shapes, now that it covers all that it should: 2.2 s and not 0.8.
- Pictures with masks of over 16 million samples, turned a little: eleven of them with three photographs took 0.6 s and take 1.4.
- 200,000 translucent letters of a Type 3 font in one text object: 0.85 s and not 0.54.
- **A file with a table of codes (CMap) of more than 100,000 rows of valid codes**, or of more than 1,000 with holes, as `<8140> <FEFE>`, may miss letters, and its page says that it is not whole. So does a page whose functions join more than a million others. They had no such limits, and no file of our sample gets to them.

### In the arena

The whole score was not measured again. That of 0.3.1 was 0.9977 out of 1 with one seed and 0.9939 with another. What was measured of 0.3.3, on a MacBook with an M4 and with the same two seeds, is as in 0.3.1: the 353 tests of conformance, the 177 pages of text, the 288 hostile files and the 150 damaged ones are right with both, and so were the everyday pages just before the last two corrections, but for one of 408 with the second. fractal and infinito are nearer to the answer than in 0.3.2 in 19 of 20 drawings with five seeds, and the same in the other. [The results](docs/results.md#v033) have the rest.

## 0.3.2 (2027-01-01)

Damaged files come out as in other readers: with another font where theirs is broken, with no stains over the page, and with a word when something is missing. Some heavy drawings and documents
protected with AES-256 open sooner, and a fault that 0.3.1 also has is gone: letters and shapes with an invisible outline were too thin.

### What is drawn better

- **Letters and shapes with an invisible outline** (a line with no opacity, `/CA 0`) keep their whole fill. Half of the width of the line was missing from it. It was so in 0.3.1.
- **Groups that replace what is below them** (knockout) keep what is behind the hidden parts of a picture: those that a mask, a soft mask or a colour hides.
- **Letters of Type 3 fonts that do not give their scale** (`/FontMatrix`) have the size that they say. They were a thousand times smaller.
- **A gradient that leaves out its last colour** goes to white. It lost the inks after the first.
- **Meshes of colours that fold over themselves** show the side that the standard says is above.
- **A layer that is off** is seen if the document does not list it among its layers.

### Damaged files

Nearly all of it is now as in other readers. Where it says that the page says so, the reader tells you that the page could not be drawn whole.

Text:

- **Text whose font is damaged or cut short** is drawn with another one. Its letters were missing, or most of them, in Type 1 and CFF fonts.
- **Broken letters no longer cover the page.** Nothing is seen of a letter whose data make no sense, and a TrueType font that says that it has no letters shows none. What was left of them was a stain.
- **A letter of a CFF font of which only the end is damaged** is drawn.
- **Text whose table of codes (CMap) is damaged** uses what there is of it. It lost up to a hundred codes at a time. Letters past the end of a cut table of glyphs (`CIDToGIDMap`) are those of their own number, and not boxes.

Pictures and colours:

- **A picture whose data ends early** has its last rows as samples of zero, and what is below is not seen there. If whole rows are missing, the page says so.
- **A damaged JBIG2 picture** goes on to its last row. It ended where its data did, sometimes at two thirds.
- **Damaged LZW and ASCII85 data** ends where it stops making sense, and the page says so. The rest was noise.
- **A picture with an impossible number of bits or a colour space that makes no sense** is not drawn, and the page says so. A soft mask with such a number of bits is left out, with its picture if it has more than 16.
- **A damaged colour profile (ICC)** gives way to the plain colours of its kind. The page came out black or in other colours.
- **An ink whose function is missing or makes no sense** no longer comes out black or unseen, and the page says so. A pattern that does not say its type leaves the colour that there was, and the page says so.

Whole pages:

- **Pages that were blank for an odd number in a reference** (its generation) are seen.
- **A page whose contents are something else than contents** says that it is not whole. So does one with a gradient that has fewer inks in one of its colours than in the other.

### What gets quicker or lighter

The times are of one page of each kind, on a MacBook with an M4 where it is said, and else on a busy Linux server.

- Documents protected with AES-256 whose password is checked in full open some 2.7 times sooner on the Mac.
- Patterns with turned cells take 18 to 38% less time on the Mac, in the four pages that were tried.
- A page filled thousands of times takes a moment, and not half a minute: what a rectangle over its whole width hides is not painted.
- Dozens of patterns that each paint twice with the next one, in the same boxes, are drawn whole. On the Mac two pages of them went from 15 and 33 s to less than one, and from more than 4 GB of memory to 0.13. The second ended half drawn. Such pages still do if they have some 30 and each has boxes of its own,
  or if the page has more than 4.5 million pixels.
- Drawings with thousands of clips one inside another take much less time when there is something faint under them, and are nearer to what they should be. One went from 2.4 to 0.7 s on the Mac.
- A page far down in a document whose pages hang one from another, a million levels deep, opens sooner and with less memory, and the pages near it at once. On the Mac one went from 1.5 to 0.4 s, and from 1.37 to 0.28 GB.

### What gets slower

- Some 16 patterns that each paint twice with the next one, each with boxes of its own, take up to half as long again: 2.3 s and not 1.5, on Linux.
- Two of the files made to do harm take a little more on the Mac: 2.75 s and not 2.46 one that asks thousands of times whether a layer is seen, and 11.9 and not 11.7 one of forms inside forms.

### In the arena

The whole score was not measured again. That of 0.3.1 was 0.9977 out of 1 with one seed and 0.9939 with another. What was measured of 0.3.2, on a MacBook with an M4 and with the same two seeds, is as in 0.3.1: the 353 tests of
conformance, the 288 hostile files and the 150 damaged ones are right with both, and so are the everyday pages, but for one of 408 with the second. [The results](docs/results.md#v032) say with which engine each part was measured.

## 0.3.1 (2026-12-31)

About fifty corrections. Letters that came out as boxes, as other letters or out of their place are right, enlarged pictures are smooth when they ask for it, forms and patterns take the
colours and fonts that they should, and pages with hundreds of soft masks no longer run out of time.

### What is drawn better

Text and fonts:

- **Letters that were boxes are seen**: in some old fonts (Type 1) that list their codes in a less usual way, take them from a standard list or do not say them, and in some TrueType fonts, above all of symbols.
- **Letters with missing pieces are whole.** It happened in some fonts (CFF) that leave their numbers as sums to be done.
- **Letters that were others are the right ones**: accents, dashes, quotes and `ß` in some TrueType fonts, codes that the font's table gives twice, and the sign of any currency (¤), that was a euro.
- **Letters are in their place.** In some TrueType fonts a hyphen, an accented letter or a symbol was drawn to one side, or an accent apart from its letter. In some fonts made of small
  drawings (Type 3), those of scripts written from right to left were one over another.
- **Letters that a font lacks** show the sign that the document chose for those cases, with its width, so the rest of the line is in its place.
- **Arial, Times New Roman and the other usual families** are drawn with the font of the system also when the copy that the file carries is broken. A broken font no longer makes huge letters, and one with only its version
  wrong is used.
- **Letters that lie one on another** no longer make a hole where they do, if their outlines are drawn in opposite directions. Translucent ones are darker there, when the page asks for it.
- **Translucent letters written over others of the same piece of text** take their place and do not mix with them, as the standard says, unless the page asks for the other.
- **Letters of Type 3 fonts filled with a pattern** show its colours. With large patterns they were black.
- **The line around a translucent letter** hides its fill, as around any other shape. The fill was seen through it.
- **Text is written downwards** only if its table of codes says so, and not when that table is just made from a vertical one.

Pictures:

- **Small pictures that ask to be smooth** when they are enlarged, as many logos and photographs do, are. They were drawn in squares.
- **Turned pictures cut in strips or tiles**, such as a drawing scanned a little askew, show no lines between them and are not washed out. 0.3.0 did it only for upright ones.
- **Turned logos and shadows** of one flat colour with a detailed mask keep their shape. They were translucent boxes.
- **The rest of a page is no longer lost after a small picture** written inside its content. It could be, in silence, when text with accents or some other signs came just after the picture.

Forms, patterns, colours and transparency:

- **What a form uses and does not bring** (fonts, pictures, colours, opacities) is taken from the page, as other readers do. It was left out.
- **A group that is drawn many times on a page**, such as a logo or a symbol, no longer takes the colour, the line spacing or the fonts of another of its copies.
- **Forms side by side** no longer show the page between them.
- **Patterns** stay where they were when a form paints with one chosen outside of it, blend with the page when they ask for it also if their cells are very small, and keep the marks that lie far from their cell. Those were lost in silence.
- **Large turned patterns with other patterns inside** are sharper.
- **Nothing is black for a pattern that is missing or not chosen yet.** Nothing is painted with it. A colour space that is missing leaves the colour as it was.
- **Text of only spaces used as a clip** hides what comes after it. A picture or a gradient that filled it covered the page.
- **Groups that replace what is below them** (knockout) no longer have a thin line around some of their parts, and show what lies between the stripes or dots of a pattern.
- **Very steep shadings** made by a program, where the last bit of a number is seen, are worked out from the size of the page, and not from a rounded scale.
- **Shadings between two circles** of which one has a radius below zero are drawn, with the circles that there are. They were left out.
- **Meshes of colours** have no white dots between patches that share a side that bends.

Lines and shapes:

- **The corner where a dashed outline begins and ends** is as in other readers: two dashes that meet there are not joined.
- **Patterns of more than 1,000 dashes** are drawn whole. The page did not say that some were left out.
- **Areas filled with a great many tiny squares**, each far smaller than a pixel, hide what is below them. More than a third of it was seen through.
- **Lines and curves with no point to begin at** are not drawn, as in other readers.

Whole pages:

- **Files that say the same thing twice** in one place, such as the size of a page or the widths of its letters, are read as in other readers: the last one counts. Some pages had another size, or nothing.
- **Drawings with more than 1 GB in one piece** are drawn whole, up to 1.6 GB. Their end was missing.
- **Stamps and other annotations with several drawings** that do not say which one they show are seen.

### What gets quicker or lighter

- Pages with hundreds of soft masks take some 10 to 50 times less, and those that were tried and ran out of time come out whole.
- A smooth picture with a soft mask, drawn many times in the same place, takes the memory of one: 300 copies went from 704 MB to 31, in less than half of the time.
- Pages with many thousands of fonts or pictures in one list find each at once. One with 64,000 fonts went from 9.7 to 3.2 s of work, and one with 4,000 takes the same.
- Thousands of strokes with a very long pattern of dashes take much less time.
- Large turned patterns with other patterns inside, in those that were tried, take less time and memory.
- Heavy drawings whose content comes in many long streams take less time and memory. One of 0.8 GB in 40 streams, drawn whole on a Mac, went from 8.8 to 2.1 GB, and from 2.9 to 1.6 s.
- A shape with a million sides in a few rows of the page stops when the time is over. It went on to its end, several times longer.

### What gets slower

- Pages with dozens of large turned pictures one over another take up to 73% more work, and one of 200,000 small ones takes 407 MB, and took 239.
- Large turned patterns one inside another, many levels deep, may take twice the work, and a page with dozens of large shapes filled with the same one, between two and three times.
- A form that is drawn many times and paints with a pattern chosen outside of it is drawn anew each time. A page of them went from 6.4 to 17.7 s and from 30 to 357 MB, and one with 3,000 is not finished, and says so.
- Some files made to do harm take up to a third more, on a Mac: 1.11 s and not 0.84 the one that most. Another uses 4.2 GB, and used 3.5.
- Thousands of very large translucent letters in one piece of text take 3 to 5 times longer, in line with how many they are: one page of them went from 0.55 to 2.74 s.

### In the arena

It gets 0.998 out of 1 (0.9977) with one seed and 0.994 (0.9939) with another, on a MacBook with an M4 and 16 GB, on 31 December 2026, with the arena at 5c64ab2d. On the same computer 0.3.0 gets
0.962 and 0.974, with the arena before that day's tests: it then went to 353 of conformance and 288 of stability. By the arena's own measure, 0.3.0 passes 344 of those 353.

With both seeds all the tests of conformance and of text, the hard pages, the 288 hostile files and the 150 damaged ones are right. With the first so is all the rest. With the second, one everyday page of 408 fails, as
in 0.3.0, and one real page of 4,537. Conformance and text were measured with the engine of the version, the rest with three from just before it, and joined by the arena's formula. [The results](docs/results.md#v031) say which.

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

It gets 0.974 out of 1 (0.9738) by the rules that the arena has since the evening of 30 December 2026, on a MacBook with an M4. By those of that morning (87e449d1) it got 0.993: the
new ones count text apart, and each group of ordinary pages multiplies the score. Neither compares with the figures of the versions below. With the arena of that morning and another
seed, 0.2.1 got 0.966, and this version, a little before it was finished, 0.994.

By the rules of now, 407 of 408 everyday pages are right, 174 of 177 of text and 237 of 239 of conformance. What follows is by those of that morning. All the ordinary and the hard pages are drawn and accepted, and it holds out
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
