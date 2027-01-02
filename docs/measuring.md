# Measuring

The results are in [results.md](results.md).

## Reproduce

Nothing in the arena was changed: its scripts run as they are, from a checkout of
[pdf-arena](https://github.com/devruso-php-caca/pdf-arena) at f390635b (3377830 for the results up to v0.1.9, and 2e92a6a for those of Linux), inside a
container with a hard limit of 12 GB (`docker run --memory 12g --memory-swap 12g --cpu-shares 128 --shm-size 1g`, Debian
trixie with clang, cmake, Python 3 with numpy, Pillow and fontTools, Poppler and Node). Some scripts describe the
machine with macOS's `sysctl`; on Linux put one in the PATH that answers `hw.memsize` and `hw.ncpu`.

    S=525608750
    python3 generar.py todos --semilla $S
    python3 conforme.py todos --semilla $S
    python3 hostil.py todos --semilla $S
    python3 corrientes.py --semilla $S
    python3 letras.py --semilla $S                       # the pages of text
    python3 medir/referencia.py                          # the exact answers of the monsters; more than an hour of CPU
    python3 medir/versiones.py generar                   # each monster in three other writings
    python3 medir/arena.py compilar                      # the judges, MuPDF, PDFium and Poppler
    python3 medir/reales.py bajar && python3 medir/internet.py bajar
    python3 medir/reales.py consenso && python3 medir/internet.py consenso

    cp /path/to/sanguina lectores/bin/                   # the arena has sanguina among its readers: this takes its place
    for suite in arena versiones conformidad paginas_corrientes texto estabilidad reales internet interactividad; do
        python3 medir/$suite.py medir --lectores sanguina
    done

On macOS there is no container. Put everything in one folder and make `out` and `lectores` links to folders whose names
end in `.noindex`, or Spotlight will read thousands of broken PDFs while you measure. The system does not enforce a limit
of memory: watch `ri_phys_footprint` from outside. The arena's adapter of Poppler needs its library installed.
`medir/arena.py compilar` also builds the adapter of PDFKit there.

The overall score is the one that the arena's own page computes (`datosPortada` in `docs/visor.js`):

    for suite in conformidad estabilidad interactividad reales; do python3 medir/$suite.py web; done
    python3 /path/to/this/test/arena/score.py $PWD
    node /path/to/this/test/arena/score.js docs

## Measure a round

[test/arena/results.jsonl](../test/arena/results.jsonl) keeps what every engine got: a line for each seed, with the counts, the
scores, the times, the memory and the conditions. So the engine of before is not measured again in each round. On macOS, with
Blood in the PATH and the Python that runs the arena's scripts:

    python3 test/arena/round.py HEAD --before v0.1.0 ARENA ARENA_B ARENA_C

Each ARENA is a checkout prepared as in "Reproduce", with one of the three seeds to compare with: 525608750, 929882226 and
840069937. They share `out/reales`, `out/internet` and `lectores` by links. The command builds both commits, measures what
is not stored, adds it to the file and prints the table of before and after.

When the arena has changed, one more option takes the three checkouts to the commit that is asked for, and all the rest is the same. This
was the whole round of v0.2.1:

    caffeinate -i python3 test/arena/round.py v0.2.1 --before v0.1.9 --update f390635b ARENA ARENA_B ARENA_C

- What was changed in a checkout, which are results and lists, stays in its `out/round/before-COMMIT`, and our own results also go on.
- If the scripts that write the files are others, it writes them all again with the seed of the checkout, and the computed answers. That is
  noted in `out/round/written`, step by step, so it is only once. A checkout that was prepared by hand is also written once.
  A checkout takes 16 GB with the PDFs of the internet, and the command asks for 20 free for each one left. With five processors of a
  Linux server it took 75 minutes, most of them in `corrientes.py`, the computed answers and the other writings. On the M4, 23 minutes
  for each checkout, 8 more for the judges the first time, and 18 to measure two engines. Without much room, prepare and measure one seed at
  a time: a new checkout only needs the links and `out/hostil/semilla.json` with its seed, `{"semilla": 929882226}`.
- The logs are in `out/round`. If it stops, give the same command again: the files that were written, and an engine that was measured whole, are not
  done again.
- It stops, and says so, if the programs of the judges have changed: then they have to be built again by hand.

Before a release, whatever has changed, draw all the hard pages in their four writings with the engine of before and the new one:

    python3 test/arena/monsters.py OLD NEW ARENA ARENA_B            # -t THREADS -m GB, for all of them together

It draws several at once, as many as fit in the threads and the memory: with 4 GB, never two of the largest together. What comes out
worse, or partial, is drawn again alone, with all the threads, before it counts. What OLD draws is kept ([testing.md](testing.md#the-comparator)), and its
time is then of another day; `--time` draws all of it one by one.

It ends with 1 if one is blank, partial or late and was not before. On Linux it says that one is late, but does not count it. v0.2.0 went out with enigma blank because only two of them had been
drawn. It needs no judges: with the files written, it can be done on Linux too, under a limit of memory (`systemd-run`).

The arena counts as holding out whatever does not end by a signal, and a trap of Blood (an index out of bounds, an overflow) ends with the
code 101. So its 199 of 199 may hide one, as it did up to v0.2.0. This says them, in the hostile files and the mutations, and `round.py` also does:

    python3 test/arena/traps.py ENGINE ARENA/out/hostil ARENA_B/out/hostil

There must be none.

With `--table` and without arenas it only prints the table. Commit the new lines with the change that they measure.

The engine of before is measured again, by itself, when:

- the arena's scripts or lists change, but not when it only adds readers;
- the machine, macOS, a judge or the pages that the judges agree on change;
- the check of the clock fails: 120 pages of the internet, four times, against the stored times. More than 5% apart, or more
  than the noise if that is higher, and the stored times are not used. It takes less than a minute. The monsters are not in
  it: the arena times them only once, so take a small difference in their times as noise.

If the passes of that check differ from each other by more than 10%, the machine is busy: the command stops without
measuring.

The judges draw again only if they or the lists change. The hostile files go first and alone, because the arena gives them 45 s, then the rest
in the order in which a correction may be needed. Only the pages of pdf.js and the everyday ones, which have no clock, run at the same time. The command
does not start if another measurement is running.

From 87e449d1 on, the arena has no fidelity apart: each hard page is worth 1 less a sixteenth of its distance from the computed answer. It also has surprise
PDFs, 600 of the internet that are drawn by lot with the seed. The first round of a seed downloads them (600 MB) and the judges draw them.

That arena uses Ghostscript as a witness of which pages may be looked at closely. Without it, `nogs.py` goes in its place: for the pages of pdf.js it takes the choice
that the arena publishes, and for the surprise PDFs nobody takes pages out, so that part is somewhat stricter than the arena's.

An engine that uses over 12 GB is stopped, and the arena allows 24. The command says `KILLED`: then measure that file again by itself before counting it as a failure.

The table also has an estimate of the score on the arena's own Mac, an M1 Pro: the times measured here, made longer by what that Mac takes in
each kind of page (`SLOWER` in `slowest.py`: from 1.0 to turn a page to 1.38 to open one), with the arena's own sums and the times of the judges
that it publishes. It takes for granted that all the pages of a kind slow down the same, and some of the numbers are not sure
([which](knowledge/arena-score.md#the-arenas-machine-against-ours)), so it is good to choose what to work on, not to announce. Older results say
"as if all took 1.45 times longer", which was too much, and are not put beside new ones. `--table` with the arenas
gives it for older results too, while the checkouts keep them.

A seed that was never run is for the last check before a release, because after that it is not new: other seeds need
`--release`, and the table marks the first run of each one.

To compare how two engines turn pages, count instructions, or leave out the writing of the drawing. Writing keeps the processor awake, and the next page looks faster for it: on the Mac an
engine that writes with less work turned pages 9% slower in the sum, with fewer instructions. Times taken as the arena takes them are only for the score, and the writing is not tuned for
them. Put a copy of one of the engines among the turns too: what it differs from the other copy is the noise.

## Where the time goes

`--profile FILE`, before everything else, writes how often a page goes through each part of the engine and how long it
stays there. The command and the reader take it alike:

    ./sanguina --profile times.txt FILE.pdf 1000 out 1 2 3
    ./sanguina-reader --profile times.txt FILE.pdf       # written when the window closes

The file is plain text. First comes what was asked for and how long it took: opening and each page, or in the reader
each scroll, zoom and jump. Then a table of the parts in the order of the work, and the same table as a summary, the
slowest first. The line after it says how much of the time the named parts cover.

              own      %       total     slowest     threads      passes  part
           14.316   46.2      14.316      14.316      14.316           1  JPEG
           12.981   41.9      12.981      12.981      12.981           1  output
            3.055    9.8      17.371      17.371      15.393           1  pictures: samples to pixels
            0.277    0.8       0.277       0.074       1.866          32  * compose: pictures, shadings

- `own` is the column to look at: milliseconds in that part and in none of those that it calls. `total` counts them too.
- `slowest` is the longest single pass.
- `own`, `total` and `slowest` are time on the clock. `threads` adds up what every thread worked, so where it is much more
  than `own`, the work was shared out. Parts with `*` run in the threads that paint, and split the time that the painting
  took by the work of each. JPEG and JPEG 2000 are timed from outside: their `threads` is only the clock.
  In a huge picture `inflate` is only the wait for the thread that unpacks.
- In the reader, pages are drawn while the window works, so the parts may cover more than the whole time.
- `output` is writing the image file, which the arena does not count in the time of a page.

After the tables comes why it takes that long:

    What holds it up most (output apart)
    1. inflate: 78.660 of 139.900 ms (56.2%). For 51.700 ms one thread worked and the others had nothing to do.
    2. pictures: samples to pixels: 29.116 of 139.900 ms (20.8%). 2.0 threads worked in it on average. It took 12 MB of new memory.

- Each thread keeps a log of what it did, in stints of 20 microseconds or more. At the end they are put side by side, and each moment is shared
  among the threads that work in it. What a part gets, `held`, is about what the page would win if that part took nothing: when a
  thread works alone all of the moment is its part's, and with ten at work each has a tenth. All of them add up to the whole time.
- `alone`: one thread worked in that part and nobody else did anything. It is what could be shared out.
- `new MB` is what the memory grew while the main thread was in the part, and `peak MB` the most there was. They are looked at every half
  millisecond. Memory that was given back and is taken again counts again.
- Then a line for each thread: what it worked, what it waited for others, and how long it had nothing to do. No engine lock is waited for. A
  thread that the system stops, for its own locks or for another program, counts as working: compare with the processor time that `slowest.py` gives.
- **What is not seen:** JPEG, JPEG 2000 and a long stream inflated in many threads are timed from outside, so with one thread seen there may be more. That time
  is said apart (`perhaps alone`).
- The last line is the same in JSON, for a script. `began` and `ended` are the clock of the system, to know what the process took before and after.

It holds names of parts, page numbers and times: nothing from the document, not even its name. If it cannot be
written, the program says so and draws the page all the same. It replaces an earlier profile, but never a file of
another kind. On or off, it makes no difference that can be told from the noise (under 1% on the pages it was tried on).

### Which pages to work on

    python3 test/arena/slowest.py ENGINE ARENA                  # a table: what each page takes from the score, its time, and what holds it up
    python3 test/arena/slowest.py ENGINE ARENA --only hard      # or turn, open, enlarge
    python3 test/arena/slowest.py NEW ARENA --before OLD        # by turns, and which parts changed

It draws the pages that the arena times, without `--profile`, and once more with it. The loss is that of the arena's own sums, for the arena's M1 Pro
if this is our M4; `--slower 1` is for this computer as it is, and another number for one that many times slower. It also
gives what a process takes outside its pages, its processor time, and `--json` for the rest. A page of `turn` is
profiled by itself, with its fonts not read yet. Where other programs run, only the processor time says something.
