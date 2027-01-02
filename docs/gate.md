# The quick gate

    python3 test/gate_files.py          # once for each computer: it writes and downloads what it needs, 7 GB
    python3 test/gate.py                # this checkout, as it is now, against the commit where it left origin/main

Run it on a change that touches the engine before asking for its review. It is for the faults that used to be found hours later, in the long checks before
a version. It builds the change, and the engine of main if it is not kept, and ends with a table: what passes, what got worse and by how much, and what was not run.
The table begins with the commit, or the engine, that it compared with: fetch origin first if that one is old. It needs `git`, Python with numpy and, if the computer has it, the queue ([testing.md](testing.md#several-people-on-one-computer)).

It ends with 0 if all of it passes, 1 if something got worse or the files are not here, and 2 if nothing got worse but something was not run: with `--only` or `--name`, with no room in the queue,
or without an answer that the arena computes. The last line says then "Passes, but not complete" and what is missing. Only 0 is a pass.

| Part | What is run | It fails if |
|---|---|---|
| `unit`, `smoke`, `odd` | The three checks, as they are in the checkout | They fail |
| `compare` | `compare.py --all` | A file stops, a page that was whole is not, or only one of the two draws it. Another size and other pixels are only told |
| `hostile`, `large` | The 318 hostile files of PDF Arena, with one seed. The four that take over 1.9 GB are in a job of their own, with a page of conformance that takes as much | One takes over 3 times what main takes and half a second more, or 100 MB more, or stops, or is partial or blank and was not |
| `hard` | Infinito and fractal with six seeds, and the other hard pages, abismo in four writings | The same, or a page is farther from its answer |
| `cases` | The 489 pages of conformance with one seed, and the faults of before | The same. The table names those that are wrong in main too. They stop nothing, unless the change leaves one clearly farther |
| `count` | The instructions of ten light pages, one of each kind | Never: it only tells what goes up |

All the others also fail if a file of theirs is missing, or if main itself draws nothing and does not say why.

`--only hostile,hard` runs only those, `--name abismo,infinito` only the pages with that in their names, and `--old ENGINE` and `--new ENGINE` take engines that are built.
`gate.py FOLDER` looks at another checkout. One older than pull request 223 has to be looked at so, with the gate of main: the files of its own are not kept any more.

## How it decides

Each page is drawn once with the change. What main takes, and how far it is from the answer, is measured once and kept for each engine: the first run after main moves is longer.
What looks worse is measured again, both engines by turns, and the least of each counts: a busy computer makes a page slower, never faster. The memory is that of the engine without the pages of the PDF, which it maps: the system takes them back when a job is near its cap, and the same engine was of 1773 MB in gigapixel once and of 2689 the next time, with 40 of its own. Of main it is the most seen that counts. A page that the clock stopped has then three times more.
A crash counts even if it is seen once. A page that is wrong, blank or partial in one drawing and right in another stops nothing, but is told under "To look at": it may be a race, or only the clock.
A page that is worse only by the clock, with the processor of before, or that our own limit of time stopped with no more processor than main takes, may be of the change, if it waits for something, or of a computer that gives it no turn.
So it is drawn alone when the others are done, main beside it each time, for what slows one slows both. It fails if it is slower than main in three of those turns, or crashes in one, and passes if once it is as main was: if main beside it was quicker in another turn, that is told under "To look at".
All those pages together have 150 seconds. Those of which nothing could be said by then are told, and the result is not complete:
run the gate again when the computer is quieter. What runs outside the queue goes before what is in it: with a few programs there a gate of twelve threads had four processors and a half. If what is kept of main is much slower than the change, main is measured again, for it may have been measured on a busy moment.

Two gates may run at once, each in its own folder: each stops only its own jobs, and what they keep of main is joined. In one folder they would empty each other's `compare.noindex`.
A signal to end (SIGTERM) ends its jobs too.
The jobs enter the queue in the order of `PARTS`, once the engine is built. With the unit tests beside the build and the hard pages first it was no shorter (7.0 to 9.3 minutes, for 6.3 and 7.0):
the hostile files are the longest, they then wait for the others, and the hard pages once passed the 5 minutes of a quick job and were drawn again.

**The instructions.** The time does not see a change that makes all the pages a little slower: in 2027 the compiler stopped putting a small function inline, and it was taken for a busy computer.
So `count` draws ten light pages at 400 pixels with one thread under `valgrind` (`COUNTED` in `test/gate.py`), and counts. The same engine gives the same to less than one in a thousand, also beside other work. Those of main are kept, for the same `valgrind` and libc.
It is told under "To look at" if all together go up by over 2%, or one page by over 5%. The writing of the PPM is some instructions for each pixel in all the pages, and another matter: two empty pages say how many, and it is told apart.
It takes about 10 seconds, and 20 more when main has moved. It says nothing of memory that is waited for, nor of what many threads do. Without `valgrind`, or if a page takes over 60 seconds or all of them over 90, the table says "not counted". If it cannot be installed, the package of Debian works unpacked in any
folder, with a script called `valgrind` in the `path` of the queue that sets `VALGRIND_LIB` to its `libexec/valgrind` and calls it with `exec`.

**The answers.** Infinito, fractal and the hard pages that can be computed have the exact answer of the arena's own sums, saved once. Conformance is judged as the arena does.
Of a page that main fails too, the distance that the arena computes counts, in times what it allows: the change fails if it is over a tenth farther, or draws nothing. Of a page of JBIG2, which has many cells, it is that of all the cells that are wrong.
For the others, the answer is what main draws four times larger, made small. A page is worse if in the mean it is a tenth and 0.03 levels (0.005 in the hard ones) farther than main, or if one square of 16 by 16 pixels
is a quarter and 4 levels farther than the same square was. The mean alone does not see a fault of a few letters.

`gate_files.py` works out only the first page of infinito and fractal, ten minutes or more for each. The answers of their other pages, and of babel, enigma and the rest, have to be put by hand in
`answers/SEED` of `~/.cache/sanguina/gate`, as `medir/referencia.py` of the arena writes them. Without them those pages are looked at only for their time, their memory and being whole, and the table names them. Of pergamino, malla and gigapixel nobody has an answer: the table names them too, and they do not count as missing.

**If a change is meant to be seen**, as another black, the pages whose answer is a drawing of main may fail. Look at them, say it in the pull request and, once it is in main, remove
`~/.cache/sanguina/gate/larger` and run `gate_files.py`.

## To add a case

A case is a page that stopped a version, or that a reviewer found. One of these:

- A page of a document of the public collection CC-MAIN-2021-31: `python3 test/gate_files.py --find 3949880 1 'even: QR code, PR 166' >> test/gate.txt`. That is its line, with its place and its sum; the document is never
  in the repository. Write `1@1600` for page 1 drawn at 1600 pixels. If the reason begins with `even`, it also fails when only some of the squares that were far come nearer: a QR code half
  mended is worse than a grey one.
- An everyday page of the arena, which has its own exact answer: `everyday SEED NUMBER WHY` in `test/gate.txt`.
- A page made by a script: one line in `MADE` of `test/gate.py`. If its exact answer can be summed, `odd.py` is the better place, and the gate runs it too.
- Any PDF of your own that cannot be shared: put it in `~/.cache/sanguina/gate/more`. Its first page is drawn, on that computer only.

Then run `gate_files.py` again, and the gate with an engine that has the fault, to see that it is found.

## When the arena changes its files

Put its commit in `ARENA` of `test/gate.py`, and how many pages there are now in `KINDS`, and run `gate_files.py`. The scripts, the hostile files and conformance go in folders with the name of the commit,
so a gate of before goes on working beside the new one. Draw the new files before with the engine of main: what takes over 1.9 GB goes in `LARGE`. Merge only when the files are on the computer that checks the
pull requests, or all of them will fail for lack of files. Infinito, fractal, the hard pages and the answers stay, unless `generar.py`, `figuras.py` or `medir/referencia.py` have changed: then
`hard` and `answers` have to go too. Once no gate of before is in use, its folders can be removed. Copy first `out` of the scripts of before
into the new ones: it says how the hard pages that stay were written, and without it an answer worked out later would be that of another drawing.

## What it was tried with

On 1 January 2027, with the commits that reviews or the long checks had stopped: 162 (a hostile file, `codigos_rangos`, a hundred times slower), 164 at its first commit (abismo) and at its second (heat maps),
166 (a QR code), 171 at 90e5077 (infinito with one seed) and 187 at 8e0e746 (a page fifteen times slower). It stops them all, each for its own fault. Four good ones were run too: 188, 190 and 191 pass, and 186
does not, for a page that 187 mended later.

## What it does not see

- Whether it is faster, or a little slower: only `round.py` decides about times. `count` only gives a sign.
- A fault that main has too, or a page that is as far from its answer as before but in another way.
- A hostile file that main leaves at 30 seconds (ten of them) is given only 8, with both engines: it sees there whether it ends and the memory, and nothing else.
  One that main ends, but near its 30, has more in `SLOW`: `torres_de_grupos` takes 23.5 with nothing else running, and came out partial on a busy computer.
- The four hostile files of over 1.9 GB and `cinco_forms_blancos`, if the queue has no room for them in 10 minutes. The table says it.
- Other seeds of the hostile files and of conformance, `mix.py`, `extremes.py`, `damage.py`, the thread sanitizer and the reader. Before a release all of that is run as always.

The files of the arena are for these checks only. The engine must never recognise any of them.
