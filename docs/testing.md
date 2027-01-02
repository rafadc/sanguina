# Checking a change

The times are of 27 December 2026, on a shared Linux server with 4 of its 8 processors (x86-64, clang 19), and while others used
it: on a computer of your own they are shorter.

## When to run what

**While working**, the least that answers the question:

| Command | Time after a change in the engine |
|---|---|
| `blood check` | 3 to 4 s |
| `blood test -k TEXT`: the tests with TEXT in their names | 5 to 9 s (with `--release`, 16 to 32) |
| `blood build --dev sanguina.main -o sanguina-dev` | 6 to 9 s (the normal build, 13) |

An engine built with `--dev` draws the same pixels, but some pages take ten times longer: it is to try a page, not to compare
or to time.

**Once before handing over**, with everything in its place:

    blood test --release --timeout 90
    blood build sanguina.main -o sanguina && python3 test/smoke.py ./sanguina
    python3 test/compare.py OLD ./sanguina          # if it touches the engine: OLD is the engine of main
    python3 test/odd.py ./sanguina                  # if it touches the engine: before asking for a review
    sh reader/build.sh test                         # if it touches the reader, or what it uses of the engine

Or, where the gate is prepared, all of it but the reader, with the hostile files, the hard pages and the faults of before, in one command: `python3 test/gate.py` ([gate.md](gate.md)).

If it touches what reads a file, also `mix.py` and `extremes.py`, and if it touches a picture, a profile or a font, `damage.py`; if it touches threads, also the thread sanitizer.

**Before a merge**, `compare.py` with `--all`.

**Before a release**, all of the above, whatever has changed, all the hard pages of the arena with `test/arena/monsters.py`, its hostile
files with `test/arena/traps.py`, and a round of the arena with a new seed ([measuring.md](measuring.md#measure-a-round)). If the round has to wait, the other two do not.

## What each one looks for

| Check | What it finds | Time |
|---|---|---|
| `blood test --release --timeout 90` | What each piece must do, next to its code. Numbers that overflow and places out of bounds stop the test | 30 s after a change, 70 s the first time |
| `test/smoke.py` | Whether the command draws at all: a page, a cut file, passwords, `--profile` | Under 1 s |
| `test/compare.py` | Pages that change, wanted or not | 30 s to 1 minute; with `--all`, 2 to 5, and less once OLD is kept |
| `test/odd.py ./sanguina` | Odd shapes, patterns, numbers and streams farther from their exact answer than before, or that depend on the threads | 2 minutes, 0.7 GB |
| `test/gate.py` | All of those, against main, and hostile files and hard pages that take longer, more memory or are farther from their answer: [gate.md](gate.md) | 4 minutes on a quiet computer, 7 to 14 with others on it and with the wait for the queue |
| `test/mix.py ./sanguina 1000 1 FOLDER...` | Crashes, hangs and too much memory when the objects of several PDFs are mixed | 40 s |
| `test/extremes.py ./sanguina 8000 1 FOLDER...` | Crashes and hangs with a huge or negative number in a real PDF | 90 s |
| `test/damage.py ./sanguina FOLDER...` | What stops the engine, or takes too much memory, when the header of a picture, a profile or a font is damaged | 1 minute |
| `blood test --tsan --timeout 300` | Two threads that use the same memory without agreeing | 5 minutes |
| `test/arena/monsters.py OLD NEW ARENA...` | A hard page that is blank, partial or late and was not before, in its four writings | 40 minutes for a checkout one page at a time, with 3 threads. Several at once: not measured whole |
| `test/arena/traps.py ENGINE FOLDER...` | A hostile file that stops the engine by a trap, which the arena does not count | 1 minute for each seed |
| `test/arena/test_slowest.py [ENGINE]` | Whether the sums of `slowest.py` are those of the arena, and `--profile` can be read by it | Under 1 s |
| `test/arena/round.py --check` | Figures in CHANGELOG.md that are not those stored | Under 1 s |
| `test/arena/round.py` | The score, and whether it is faster: the only one that decides about times | see [measuring.md](measuring.md) |

`mix.py` and `extremes.py` need a folder of PDFs: that of `compare.py` serves. `damage.py` writes most of its originals, and takes the fonts and more of the rest from there.
The memory of an engine is only enforced on Linux.

## The odd pages

    python3 test/odd.py ENGINE                      # against what is kept in odd.txt
    python3 test/odd.py ENGINE --against OLD        # against another engine
    python3 test/odd.py ENGINE cell 'stream cut'    # only those whose names begin so

It needs numpy. These are the pages with which reviewers found faults, or looked where nothing else does. The author runs them before asking for a
review, so that the reviewer can spend the time on new ones, and **a reviewer who finds a fault adds the page that shows it**.

The script makes them, and most have an answer that comes from no engine: the area under the shapes, summed from their numbers, or
what `zlib` gets of a stream. The others have the same page written in another way. A page is worse when it is a tenth farther from its answer than before, or
when one of its pixels is much farther. It also says which ones stop, end partial, change between 1 thread and 3, or take too long or too much memory.

[odd.txt](../test/odd.txt) has how far each page is from its answer: not a mark to reach, only where main is. When a change is accepted, for better
or worse, write it again with `--keep` in the same pull request, and say there which lines of it went up. Of a page that you add, or of one that got better,
`--keep NAME` writes only the lines whose names begin so.

It was tried with the engines that the reviews of PRs 39, 45, 46, 47 and 49 looked at first. It finds the faults of drawing that those reviews
found, and in the first version of PR 46 also those that only its second and third reviews found.

What it does not look at: how long a page takes, files that are damaged elsewhere than in a stream, text, and pieces of content smaller than the usual.

## Why the tests go with `--release`

Without optimising, correct tests passed their limit of 30 seconds. Nothing that the tests count on is lost: Blood 0.0.23 also
stops there at an overflow, a shift that is too long, an index or a slice out of bounds, a division by zero, a `requires` that is
not met and an `assert` that fails. They were tried one by one. What is lost is `dbg(...)`, which prints nothing, and the names in
the trace of a crash: for those, run that test again without `--release`.

`--guard` is another thing, that neither way has by itself: it looks for memory used after it is freed, or out of its block.

The tests of the reader go without `--release`: they are few and quick, and optimising them takes two or three times the processor
time.

## The comparator

    python3 test/compare.py OLD NEW                 # the sample
    python3 test/compare.py OLD NEW --all           # everything in corpus.txt
    python3 test/compare.py OLD NEW FOLDER...       # PDFs of your own

It draws the first three pages of each file with the two engines, says which ones differ, the worst first, and leaves both drawings
in `compare.noindex`. A page counts if a pixel changes, or if it says `partial` with only one of them.

What OLD draws is kept in `drawn`, in the cache below, and the next comparison with the same engine draws only NEW. `monsters.py` does
the same. The name of what is kept has the sum of the engine, of the PDF and of the fonts of the system, the side, the pages and the
threads, and the password of `SANGUINA_PASSWORD`: if any of them changes, it is drawn. A page that came out partial, or over 80 s (what
`compare.py`, `monsters.py`, `odd.py` and `mix.py` ask for with `SANGUINA_LIMIT`, unless it is set already), or that
the engine could not write, or an engine that did not end by itself or was built again meanwhile, is never kept. OLD has to be the engine itself: of
a script that calls it, only the script is looked at. There are 5 GB at most, and what has not been used for longest goes first; the whole folder can be removed at any time.

Measured on 29 December 2026 with `--all`, two engines that differ in 953 pages and other work beside it: 332 s before anything was kept,
248 s the first time and 154 s the second, with the same differences and the same drawings. They take 121 MB.

A time that was kept is of another day, so then it says nothing of times. With `--time` both engines draw by turns, nothing is taken
or kept, and it says how the times compare, but only to have an idea: on a busy computer they mean nothing.

[corpus.txt](../test/corpus.txt) has the addresses of 1181 public test files, of pdf.js, pypdf and the PDF Association, each at a
fixed commit and with its sum. They are downloaded once, 75 MB for the sample and 171 MB for all, to `~/.cache/sanguina` (or
`$XDG_CACHE_HOME/sanguina`), which all the checkouts share. No PDF goes in the repository.

The sample is 324 of them: the fewest that were found to run every piece of the engine that any of the 1181 runs, counted with
`blood build --pgo generate`. What none of them runs, and only the unit tests and the arena look at, is mostly huge contents cut in
pieces, crowds of shapes smaller than a pixel, JPEG with arithmetic coding or without loss, and reading text for the reader.

## What GitHub checks

- A pull request waits only for Linux: the unit tests of the engine and of the reader, both builds, `smoke.py`, `compare.py` with false
  engines, what the gate calls worse and how it ends, and the figures of the changelog.
- After each merge, the same on Linux and macOS. For a branch that touches the window or the system, ask for it before:
  `gh workflow run ci.yml --ref BRANCH`.
- With the tag of a version, the files to download are built and tried on macOS, Linux and Windows. It is the only place where the
  unit tests run on Windows.

`odd.py`, `compare.py`, `mix.py`, `extremes.py`, `damage.py`, the sanitizer and the arena do not run there: whoever makes the change runs them.

## Several people on one computer

On our servers everything heavy goes through a queue, `heavy NAME -m MEMORY -t THREADS -- COMMAND`. It is not in this repository. It gives each job a cap of
memory and lets it in when it fits beside the others; `heavy --help` says the rest. It is the same program on all of them, and the limits of each computer are
in `~/.config/heavy.json`:

    {"memory": "8G", "threads": 13, "quick_memory": "3G", "quick_threads": 4,
     "processors": 8, "leave_limit": "3G", "leave_computer": "4G"}

- `memory` and `threads` are for all the jobs together, and of them the `quick_` ones are kept for those with `-q`. Jobs use about 6 of each 10 threads
  that they ask for: 13 for 8 processors.
- `processors`, `leave_limit` and `leave_computer` can be left out. The first is never passed, whatever the jobs ask for. The other two are what has to stay free, with
  every job at its cap, under the limit of memory that the system gives to the user, and in the whole computer. Files that the system keeps in memory count as free.
- To change them, write the file and then run `heavy --check`. Jobs that were already waiting go on with the limits of before.

"PASSED ITS OWN CAP", from `heavy`, means that `-m` was too little for that job, not that the computer had no memory left.

## When a test passes its time

A test has 30 seconds if nothing else is said, and `--timeout 90` gives it more, because on a busy computer correct ones have passed
30. If one still does, run it by itself:

    blood test --release --timeout 300 -k "NAME OF THE TEST"

If it passes, it was the computer. If it always takes more than a few seconds, make it smaller, and break the code that it looks at to
see that it still fails. If it does not end, it is an error.

A test that wants to see something stop for lack of time must not count on a slow computer: give it much less time than it needs.
