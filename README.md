# sanguina

A small, free PDF reader for macOS and Linux, and for Windows as an experiment. It draws the pages with its own engine, written
from nothing in
[Blood](https://github.com/anomalyco/blood), a new programming language.

<p>
  <img src="docs/images/reader-light.png" width="49%" alt="The reader with a document open and its contents at the side">
  <img src="docs/images/reader-dark.png" width="49%" alt="The same document in a dark window, with two pages side by side">
</p>

## What you can do with it

- Read, with the zoom you like, one page or two side by side, turned, or on the whole screen, in a light or a dark window.
- Find words, whatever their case and accents, and select and copy text.
- Follow the links and come back, and move by the contents of the document.
- See or hide the layers of a plan or a map.
- Open documents that have a password.

F1 shows all the keys, and [the guide](docs/reader.md) explains them.

## Why it is different

- **It is written from nothing.** There is no PDF library underneath: what reads the fonts, the pictures and the colours is its
  own too.
- **It is quick with heavy documents.** Pages are drawn by many threads, away from the window, so you can move on while a
  heavy one is not ready.
- **It says when something is missing.** If a page could not be drawn whole, the reader tells you.
- **It remembers nothing about what you read.** There is no list of recent files, and passwords are not kept.
- **It opens nothing behind your back.** A link to the web shows its address, and the browser opens only if you say so.
  Links to programs, scripts and other files do nothing.

## How to get it

Download it from the [last version](https://github.com/rafadc/sanguina/releases/latest):

- **macOS** 15 or newer, on Apple processors: `sanguina-reader-…-macos-arm64.zip`. Open it and move the app to Applications. It
  is not signed with an Apple account, so the first time macOS does not open it, and says that it "could not verify" it. Press
  Done, and then Open Anyway in System Settings, Privacy & Security:
  [how to allow it](docs/downloads.md#macos-the-first-time), step by step.
- **Linux**, x86-64 or arm64, from Ubuntu 22.04 on: `sanguina-reader-…-linux-….tar.gz`. Take it out and run `sanguina-reader`:
  [how to put it in the menu](docs/downloads.md#linux).
- **Windows** 10 or 11, as an experiment: `sanguina-reader-…-windows-x86_64.zip`. Take out the whole folder and open
  `sanguina-reader.exe`: [what Windows may say](docs/downloads.md#windows).

Or build it, with Blood 0.0.23 and clang 16 or newer:

    git clone https://github.com/rafadc/sanguina
    cd sanguina
    sh reader/build.sh app

That leaves `sanguina-reader.app` in the folder, to open with a double click. On Linux it needs a few more
things: [how to build it](docs/build.md) says which, and has the command that turns pages into pictures.

## What it does not do yet

It does not print, fill in forms, edit, or sign or check signatures. On Linux and Windows it has no dialog to choose files.
It does not talk to screen readers on Linux, and nobody has tried them on Windows. [The guide](docs/reader.md#what-it-does-not-do) has the other limits.

Blood 0.0.23 is pre-alpha, a very early stage, and so is this. Expect faults, and keep another reader at hand.

## How it scores

With the tests of [PDF Arena](https://pdf-arena.com), run by us on a MacBook with an M4, version 0.2.1 gets 0.992 to 0.993 out of 1:
[the results, and what they do not say](docs/results.md). Version 0.3.0 is still to be measured.
<!-- 0.3.0: when it is measured, its number goes above in place of that of 0.2.1, and the last sentence goes -->

## More

- [Using the reader](docs/reader.md): the keys, the limits and the fonts.
- [The downloads](docs/downloads.md): what each file is, and how to check it.
- [Building](docs/build.md): macOS, Linux and the command.
- [Results](docs/results.md) and [how they are measured](docs/measuring.md).
- [What changed in each version](CHANGELOG.md).
- [Working on the code](AGENTS.md).

## Licence

[MIT](LICENSE). The fonts and other data inside it have their own: see [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).
