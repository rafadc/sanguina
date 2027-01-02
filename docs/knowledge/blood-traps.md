---
type: Compiler note
title: Traps of Blood 0.0.23
description: What the compiler and the library do that costs hours.
---

# Traps of Blood 0.0.23

Three are in [AGENTS.md](../../AGENTS.md), "Traps of the compiler", and are not repeated. The skill of Blood has its own list
(`references/traps.md`). These are the ones met here. They were not tried again one by one: each has the place where it was
found.

## Speed

- **A change can make another function slow.** When code grows, the compiler stops inlining small functions in it, with no
  warning. A hot and small one needs `@inline(always)`; `@inline` alone was not enough (b3538c3, 56272c0).
  Between 82c1e67 and a233409d three more became calls in files that had not changed: `u8at`, 300 million of them in a page of ours with huge shared glyphs (7% more instructions), `thirty_seconds`
  and `Gen.n`. Compare the calls of both builds with callgrind: one that had none and has millions is the cause.
- `.all()` of a SIMD mask is one of those: with one use more somewhere else it became a call, and cebolla went from 5 to 6 s. In
  the loops of pixels compare `bitmask()`, which is always in place (`ONES`, `scene.blood`).
- `v.get(i)` and `map.get(k)` clone what they give. Index, or use `get_view` (skill, `references/traps.md`).
- **`min`, `max` and `push_byte` of the library are calls in some builds**, and nothing in the code says it: `std.f64.min` and `max` ask `is_nan`, which was a tenth of a page
  of text, 2% of another and 15% of a page of thin strips of a picture (`part_of`, `image.blood`: two functions deep). In what is done for each pixel, side or letter use `min32`, `max32`,
  `min64` and `max64` (`raster.blood`), and write long lists by index in a `Vec.filled` (`ppm_of`: three calls for each pixel).
  On the Mac these two came with 8019f95, which touches none of it: a quarter more instructions in turning pages. On Linux the three calls were there before too.
- There is no limit for a unit to ask for, only `@inline(always)` for each function. What the library has cannot be marked.
- To find such a case: the instructions that `/usr/bin/time -l` counts on macOS change by 0.2% between runs, when the time changes by
  3%, and so tell which commit it was. Then compare which functions are called in two builds with `--symbols` (`otool -tvV`).
- To time pages of 1 ms, write the drawings to a disk in memory: on the SSD two copies of one engine differed by up to 4%, and on it by
  0.3% after 40 rounds.
- An atomic inside `Doc` made everything a tenth slower (`Tasks`, `prof.blood`).
- Arithmetic is checked, also in release. The loops of pixels and bits have `@overflow(wrap)`, and there nobody checks the
  sums: look at their bounds.

## Safety

- The same check means that a number of the file plus one can stop the program, if it is as large as an integer can be. Limit
  it before the sum, or use `saturating_sub` and the like. It was found in four places (2bf7d27); `test/extremes.py` looks for
  more.

## Language

- `match` has no ranges, and a closure that captures something cannot be kept in a `let`: pass it straight to the call
  ([PR 1](https://github.com/rafadc/sanguina/pull/1)).
- Bind first what is read from `d`, and then call: `let o = d.get(x, "W")` and `d.nums(o)`. All the engine is written so.
- The namespace `sg` is flat, and `reader/build.sh` puts the reader in the same one: a new name in the engine can clash with
  one of the reader. Build both.

## Tools

- A test has 30 s. A slow one is made smaller, or cut in several (a833eae).
- `blood test --release` optimises most of the engine again after a change, even with `-k`: 16 to 32 s, and all the tests take 30.
  Without `--release` it is 5 to 9.
- A test that gives little time to something large, and counts on it not ending, fails on a faster computer or in `--release`. Give
  it much less time than it needs, and a document of its own to each check.
- A package that names `ui` has to download it, even to build the command. That is why the reader is put together in a
  temporary folder (`reader/build.sh`).
- A downloaded package may not have inline assembly, and `ui` has it on Linux: there it needs a checkout of Blood (PR 1,
  [build.md](../build.md#linux)).
- For the systems with an older glibc, `tools/linux.sh` builds with `BLOOD_NO_RELR=1`.

How to test, and what each check finds, is in [testing.md](../testing.md).

**Change this card when** the version of Blood changes: try each one again, and take out those that are gone.
