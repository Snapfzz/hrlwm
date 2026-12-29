# Book integration

A book (or any fiction layer) builds on the formal core and a historical pack without copying them. The book owns its fiction. The pack owns real history.

## What belongs where

| In hrlwm | In the book |
|---|---|
| Lean core `Hrlwm.*` (calendar, era names, evidence, raw layer, ledger, rules) | Fictional people, story events, chapters |
| Pack `DaiViet.*`: real people, sources, chronicles, geography, units, leap months | Plot rules, canon, seed and harvest, motifs, character arcs |
| Pack data in `packs/<pack>/` | Prose checks, craft notes, book bench cases and red team |
| Source fetchers, raw-layer builder, bench and mutation runners | Diagrams, decision log |

Rule of thumb: a rule that needs only real-history data goes into the pack. A rule that needs a fictional person, a chapter or a scene stays in the book.

## Lean: require by git

The book's Lake package requires the core and the pack from this repository. Pin `rev` to a commit you have checked.

```toml
[[require]]
name = "hrlwm"
git = "https://github.com/Snapfzz/hrlwm"
subDir = "packages/formal/core"
rev = "<commit>"

[[require]]
name = "dai-viet"
git = "https://github.com/Snapfzz/hrlwm"
subDir = "packages/formal/packs/dai-viet-1516-1631"
rev = "<commit>"
```

Use the Lean toolchain pinned in `packages/formal/core/lean-toolchain`. For local development, point `path` at a checkout instead:

```toml
[[require]]
name = "hrlwm"
path = ".hrlwm/packages/formal/core"

[[require]]
name = "dai-viet"
path = ".hrlwm/packages/formal/packs/dai-viet-1516-1631"
```

`rev` must be a commit the remote can serve (reachable from a branch or tag). A shallow clone cannot serve it. `.hrlwm` is an untracked symlink to the checkout (git-ignore it). The pack itself requires the core by relative path, so a path require of the pack and a git require of the core resolve to the same package name, which Lake de-duplicates. Keep both requires on the same revision.

## Pack data at run time

The pack's Lean reads its tables from files, not from the build. The book's executables take the checkout root from `HRLWM_ROOT` (default `.hrlwm`) and read `packs/<pack>/` below it. With a git require, set `HRLWM_ROOT` to a checkout at the pinned revision, for example `.lake/packages/hrlwm` when Lake clones the repository. Pack data is not committed: run `python3 -I <checkout>/packages/tools/historical/pack.py fetch` once in that checkout to download the release asset pinned by `packs/<pack>/pack.lock.json`.

## Python tools

The runners and fetchers need no installation. Run them from a checkout of this repository:

    python3 -I benchmarks/evals/historical/bench.py --world <book>/world --family G0
    python3 -I packages/tools/historical/build-records.py

To import code from `packages/python/hrlwm/`, install the SDK (`pip install .`) or set `PYTHONPATH=packages/python`.

## Extending the pack with fiction

1. Keep real people in the pack's `Person` type. Define the book's person type with a constructor that embeds it, and abbreviations so existing names still work:

   ```lean
   inductive Nguoi where
     | real (p : DaiViet.Person)
     | invented1 | invented2
   @[match_pattern] abbrev tranCao : Nguoi := .real .tranCao
   ```

2. Run pack rules over real people only: write `Nguoi.toPerson?` and convert the book's person table to `List (Life Person)`.
3. Write rules that need both kinds of people in the book, over `Nguoi`.
4. Add the book's data and generators beside the world. Read pack data through `HRLWM_ROOT`.
5. A book's bench cases and mutation plan live with the world. Both runners take `--world <dir>` and read `book.json`:

   ```json
   {"id": "my-book", "book": ".."}
   ```

   `book` is the book directory, relative to the world directory. The runners expect the world directory to contain `.hrlwm`.

## Running the evals against a book

Commit both repositories first. The bench measures committed trees only and refuses uncommitted tracked changes in either repository. See [benchmarks/evals/historical](../benchmarks/evals/historical/README.md).

## Upgrading a source checkout

Replace crates/ with packages/ and use packages/python on PYTHONPATH. Update Lake dependencies to packages/formal/core and packages/formal/packs before refreshing manifests. Examples and tools also moved under packages. Historical pack data remains in packs. Rebuild generated artifacts after updating file references.
