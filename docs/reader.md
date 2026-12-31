# Using the reader

How to build it is in [build.md](build.md#the-reader).

The bar has the name of the document. A click on it shows its path, to write another one; on macOS there is also a dialog
to choose it. With Ctrl, or Cmd on macOS:

- `F` finds words, whatever their case and accents. Enter goes to the next place and Shift+Enter to the one before.
- The mouse selects text, across pages too, and `C` copies it. Two clicks take a word, three a line, and `A` the page.
  Out of the text, the mouse moves the page, and at the right edge there is a scroll bar.
- Links go to their place, and Alt+Left comes back. One to the web shows its address, and the browser only opens if you
  say so: `http`, `https` and `mailto`. Programs, scripts and other files are never opened.
- `I` shows the properties of the document: title, author, dates, version, number and size of the pages, fonts, and whether it
  has a password.
- F7 shows small pictures of the pages, F9 the outline of the document, and F6 its layers. The page box takes the names that the document gives its pages.
- `+`, `-` and the wheel change the zoom; `0` fits the width, `1` is the real size and `2` fits the page. `3` shows two
  pages side by side, `R` turns them, Shift+`F` takes the whole screen, and F8 makes the window dark.

F1 lists all the keys. A document with a password asks for it. If a page could not be drawn whole, the reader says so.
When the file changes, it is read again in the same place, once it is whole: with `%%EOF` at its end and its table of objects
where it says. One that needs a password, or a repair, has to be opened again: nobody
keeps the password, and a repair may take long. Nothing is remembered about the
documents. A file of more than 256 MB is not kept in memory nor read again: if another program cuts it short while it is open,
the reader ends.

## Layers

Some documents, as plans and maps, have layers. F6, or the button Layers, which is only there when there are some, shows them in the
order and the groups of the document, and a click on one turns it on or off. The locked ones do not change, and of the ones that
the document wants one at a time, one goes off when another goes on. The page stays in its place, and what is searched, copied or
followed is what is seen. "As the document has them" goes back to that.

What was changed stays when the file is read again, and is forgotten when another document is opened: nothing is written in the
file. The panel shows 1000 lines at a time, and only the default configuration of a document with several.

## All the keys

On macOS, Cmd takes the place of Ctrl.

| Keys | What they do |
|---|---|
| Ctrl+O | Choose another file, or write its path |
| Page Down, Page Up | A screen down or up |
| Arrows | Move a little |
| Home, End | First and last page |
| Alt+Left, Alt+Right | Back and forward after a jump (also Ctrl+[ and Ctrl+]) |
| Ctrl+F | Find |
| Enter, F3, Ctrl+G | Next place found; with Shift, the one before |
| Ctrl+plus, Ctrl+minus | Zoom (also Ctrl and the wheel) |
| Ctrl+0 | Fit the width |
| Ctrl+1 | Real size |
| Ctrl+2 | Fit the whole page |
| Ctrl+3 | One page or two side by side |
| Ctrl+R | Turn to the right; with Shift, to the left |
| Ctrl+Shift+F | Full screen, with the pages alone |
| F9 | Outline of the document |
| F7 | Small pictures of the pages |
| F6 | Layers of the document, to see them or not |
| Ctrl+I | Properties of the document |
| F8 | Dark or light window |
| Drag on the text | Select; two clicks take a word, three a line |
| Shift+click | Make the selection longer |
| Drag out of the text | Move the pages; at the right edge, the scroll bar |
| Ctrl+C | Copy what is selected |
| Ctrl+A | Select the page |
| Tab, Shift+Tab | Go to the next button or box, or to the one before |
| Escape | Close what is open; leave the full screen |
| Ctrl+Q | Leave |
| F1 | This list |

## What it does not do

It does not print, edit, sign or check signatures, nor fill in forms. Blood's window library sets some limits too: it takes
no files dropped on the window, does not say whether the system is dark or light, and on Linux has no dialog for files and
does not talk to screen readers. On Windows the reader does not use the dialog for files either; the library talks to screen
readers there, but nobody has tried it with the reader. Arabic and Hebrew are found, selected and copied in the order in which they are read, with
a simple version of the algorithm of Unicode: writing of several directions, one inside another, may come out in another order.

## While a page is drawn

Pages are drawn in another thread. Meanwhile the window goes on: it shows the page as it was, enlarged or shrunk, or blank
if it was never drawn, and what is no longer needed is dropped half way. A page that is not done in 60 s stays as it is by then, and the reader says that it is not
whole.

## Fonts

Text in a font that the file does not carry uses the free fonts inside the engine. They only have the letters of
western Europe. On macOS, Arial, Times New Roman, Impact and a few more that a document names come from the system, and
so do Chinese, Japanese, Korean, Cyrillic and others, from its Arial Unicode. A copy in the file that is broken counts as none. On Linux the engine looks for them in the
fonts installed in `/usr/share/fonts`, `/usr/local/share/fonts`, `~/.local/share/fonts` and `~/.fonts`. Where there is no font with a letter, the
page says that it is partial. The encodings of Asian fonts that PDF only names are inside the engine too.
