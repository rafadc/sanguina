# What sanguina does of PDF 2.0

By the clauses of ISO 32000-2:2020, looked up in the code of the engine, not in its plans. "Yes" is done, "in part" says what is
missing, and "no" is left out, on purpose where it says why. A feature that is not in the list was not looked at.

When something is left undrawn, the page says that it is partial, with the exceptions of the last section.

## Syntax (clause 7)

| What | Done | Notes |
|---|---|---|
| Objects, strings, names, comments | yes | An array or dictionary of more than four million things is left out, and the pages that need it are partial |
| Cross-reference tables, streams and hybrid files | yes | `/XRefStm` too |
| Object streams | yes | |
| Incremental updates, damaged files | yes | A file whose tables are wrong is read from end to end |
| Page tree and what pages inherit | yes | |
| Streams in another file (`/F`) | no | On purpose: a PDF does not make the engine open other files. The page is partial |
| ASCIIHex, ASCII85, LZW, Flate, RunLength, with predictors | yes | Several in a row too |
| Brotli | yes | Later than PDF 2.0. Large windows too |
| CCITT groups 3 and 4 | yes | |
| JBIG2 | yes | Generic, refinement, symbol, text and halftone regions, Huffman and arithmetic |
| DCT (JPEG) | yes | Sequential and progressive, Huffman and arithmetic, 8 and 12 bits; and without loss, which PDF does not ask for. Not hierarchical |
| JPX (JPEG 2000) | in part | Part 1 of the standard. Not high throughput (part 15). Colours of up to 6 components. With more, or with 5 channels or more in a colour space that is not known, the page is partial. Where nobody names one, the first four are shown as CMYK. `/Decode` counts only in masks |
| Encryption with a password | yes | RC4 and AES of 128 and 256 bits, revisions 2 to 6, user's or owner's password, `/Crypt` in a stream |
| Permissions of an encrypted document | no | They are not enforced. The engine only draws |
| Encryption with certificates | no | The page is partial |
| Functions of types 0, 2, 3 and 4 | yes | Samples between points are linear also if `/Order` asks for cubic. A large picture whose colours come from a table of 7 inputs or more is read from fewer of the samples around each point: exact where few inks are mixed or the table is a plain sum, near it if not, and the page is not partial |

## Graphics (clause 8)

| What | Done | Notes |
|---|---|---|
| Paths, clipping, dashes, joins and ends of line | yes | |
| MediaBox, CropBox, Rotate, UserUnit | yes | A CropBox out of the MediaBox does not count. The other boxes do not change what is seen |
| DeviceGray, DeviceRGB, DeviceCMYK and their `Default` spaces | yes | Inks without a profile go to the screen by a fitted model |
| CalGray, CalRGB, Lab | yes | |
| ICCBased | in part | Matrix with curves, greys, and tables of versions 2 and 4. Not chosen by rendering intent. Other profiles are taken for the device space with as many components |
| Indexed, Separation, DeviceN | yes | Always by their alternate space. `NChannel` and its attributes are not used |
| Output intents, black point compensation, rendering intents | no | |
| Overprint (`OP`, `op`, `OPM`) | no | It is painted as if it were off |
| Tiling patterns, coloured or not | yes | |
| `/ExtGState` of a shading pattern | yes | `/BM`, `/ca` and its soft mask, over the one of the page |
| Shadings of types 1 to 7 | yes | `/AntiAlias` is not used: edges are always soft. Between the corners of a mesh in a space of more than four components go the colours, and not the components |
| Pictures, stencils, masks by shape and by colour, inline images | yes | `/SMask` and `/SMaskInData` rule over `/Mask`, and any of them over the soft mask of the state. `/Interpolate` counts where a picture is magnified. `/Alternates` and `/OPI` are not used |
| Forms and groups | yes | A form that stands for a page of another file draws its own content. One inside another up to some 600 forms, or 200 groups, patterns, soft masks or Type 3 letters, and past that the page is partial |
| Layers | in part | Groups, membership with `/P` and `/VE`, `/OFF`, `/ON`, `/BaseState`, `/Intent` and `/AS` for the screen, without `Zoom`. In the reader they are turned on and off, with `/Order`, `/Locked` and `/RBGroups`. Only the default configuration (`/D`), not the ones in `/Configs` |

## Text (clause 9)

| What | Done | Notes |
|---|---|---|
| Spacing, scale, rise and the eight ways of painting text | yes | |
| Text knockout (`TK`) | in part | The fill and the line of a letter (`2 Tr`) are one object. The letters of one string are painted as a single shape, or one by one with `/TK false`. The strings of a text object take each other's place where they overlap, unless there is a soft mask that begins or something that is not text among them, a letter of a Type 3 font with its own colours whose translucent parts overlap, or so many letters that they are painted by batches (32 million sides). Under a soft mask set before `BT` they do so only as far as the mask lets through: where it is grey they still mix in part. Letters filled with a pattern are one shape unless something else makes them translucent, so with `/TK false` a cell that is itself translucent is not seen twice where they overlap |
| Type 1, CFF, TrueType and OpenType fonts | yes | The programs of TrueType glyphs only run for the fonts that cannot do without them |
| Variable fonts, multiple masters | no | They are drawn as they come, without moving their axes |
| Colour glyphs of OpenType | no | |
| Type 3 fonts | yes | With the graphics state of the text, but for the colours after `d1`. Those written with `3 Tr` are not seen, as both editions of the standard say. With `7 Tr` they are, and ISO 32000-2 says that they are not |
| Composite fonts, with the named encodings of Chinese, Japanese and Korean | yes | Vertical writing too |
| Fonts that the file does not carry | in part | Free ones of western Europe inside the engine, and those of the system. If no font has a letter, the page is partial |
| Taking the text out (`ToUnicode`, `ActualText`) | in part | For the reader, to search and copy. The order is that of the page as it is seen, not that of the logical structure |

## Rendering (clause 10)

| What | Done | Notes |
|---|---|---|
| Halftones, transfer functions, black generation, flatness, smoothness | no | On purpose: they are for printing devices, and this one draws for a screen |
| Stroke adjustment (`SA`) | no | |

## Transparency (clause 11)

| What | Done | Notes |
|---|---|---|
| Alpha, the 16 blend modes | yes | |
| Isolated and knockout groups | in part | In a knockout group the soft mask of the graphics state counts as shape, as if `/AIS` were true. A group inside one leaves no hole where nothing of it is seen: its shape is not kept apart from its alpha |
| Soft masks by alpha and by luminosity, with `/BC` and `/TR` | yes | `/Matte` in the masks of pictures too |
| `/AIS` | in part | In a knockout group: the soft mask of a picture, and the opacity of the graphics state (`/ca`, `/CA`) for what does not blend. Not that of a group inside, nor of what has a blend mode |
| Blending in the colours of the group (`/CS`) | in part | In the four inks (11.3.5.1), in isolated groups of a form that blend and have only plain colours, of inks or greys, and no isolated group or soft mask inside. Two mixes of inks that are the same colour in RGB, as two very dark ones, send the group to RGB, for they cannot be told apart. All else is in RGB, also the group of the page, and a group of inks with a picture, a shading or an isolated group inside. A group in greys keeps the colours that are painted in it. So magenta over cyan in Screen is white in MuPDF, and here (237, 174, 248), as in PDFium and Poppler: a page of inks that blends does not look as it would printed |

## Interactive features (clause 12) and others

| What | Done | Notes |
|---|---|---|
| Annotations with their own drawing | yes | With `Hidden`, `NoView` and `NoRotate`, and `Invisible` for those of a kind that is not in the standard. `NoZoom` is not used, nor the `/BM` of the annotation itself (PDF 2.0): only that of its drawing |
| Annotations without it | in part | Links, text notes, free text, lines, shapes, ink, highlights and other marks of text, and stamps. Not carets, redactions, files, sounds, films, screens, watermarks, 3D and rich media |
| Form fields | in part | Drawn from their values: texts, lists, check boxes and buttons. Of `NeedAppearances` only this: a text or a list whose drawing has no text gets its value written, a button without a drawing for its state gets its box, and a field whose drawing paints nothing is drawn again. They cannot be filled in |
| XFA forms | no | PDF 2.0 advises against them. The page that the file has for others is drawn |
| Signatures | in part | Their drawing is shown. They are not checked |
| Outlines, destinations, page labels, links | in part | In the reader. Links go to a place of the same document or to the web, and never to other files or programs |
| Other actions, JavaScript | no | On purpose |
| Films, sound, 3D, attached files, collections, measures | no | On purpose |
| Logical structure, tagged PDF, metadata | no | They do not change what is seen |

## What is left out without saying so

The page is not partial for overprint, blending in other colours, `/TK`, `/AIS`, output intents and all that is for printing, nor
for the annotations without a drawing in the list above. They would mark many pages that are read well.
