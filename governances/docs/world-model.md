# The world as a code of provisions

A world model is like a body of law. Prose is flexible, but it must rest on the world model: every fact the story states is a provision that exists, holds at that point in the story, and is cited. This page describes what is built; items marked "not built" are not.

## Provisions

A provision is one fact of the world. It carries

* a **path id** that a person can read and type: `/world/<namespace>/<type>/<id>[/<attribute>[/<sub>]]`, for example `/world/demo/person/bao` or `/world/demo/person/bao/death`;
* a **content id** (`fid`, kind `provision`, see [labels](labels.md#content-anchored-ids-fid)) that survives renaming a path;
* a **validity interval**: `valid_from` .. `valid_to` (inclusive; empty `valid_to` means still valid) and `known_from`, the point from which the fact can be known. Time is an integer in one unit per world (years for the Đại Việt pack, a story date for a book);
* a **source** and the **exact quote** it rests on (a locator `<path under sources/>:<line>`, `canon:<ref>`, or `chapter:<file>#<scene>`);
* the **label block** of [labels](labels.md): basis, status, label state, labeller.

A provisions table is a TSV (`packages/python/hrlwm/world/model.py` lists the columns). Kinds: `person`, `place`, `object`, `custody`, `fact`, `claim`.

## References

A reference points from a scene (or a claim) to a provision. It has a relation, and the relation fixes what it may point at and what must be true at the referencing point `t`:

| Relation | Points at | Must hold at `t` |
|---|---|---|
| `present` | a person | the person is valid at `t` (alive) |
| `at` | a place | the place is valid at `t` |
| `holds` | a custody provision | the custody is valid at `t` (this person holds the object now) |
| `uses` | an object | the object is valid at `t` |
| `knows` | a fact | `known_from` is not after `t` (nobody knows it before it can be known) |

Build failures, each with a reason code in [`reasons.tsv`](../../packages/python/hrlwm/schema/reasons.tsv) (stage `world`, family `reference`): `ref_dangling` (no such path), `ref_wrong_kind`, `ref_not_yet_valid`, `ref_no_longer_valid`, `ref_not_yet_known`.

## Where the kernel comes in

`packages/formal/core/Hrlwm/World.lean` defines `Provision`, `Ref`, the Boolean `Ref.ok` and the theorem `Ref.ok_sound` (tagged `@[proved]`, so [`hrlwm audit`](pipeline.md#audit) lists its axioms). A generated module states that every reference of a scene is `ok` over the provisions and proves it with `decide +kernel`. A dangling, mistyped, not-yet-valid or no-longer-valid reference makes the Lean build fail; the basis of that finding is `proved` (kernel-checked, not `native_decide`). The same module states that the paths are pairwise distinct.

The Python twin (`hrlwm world check`) runs the same rules and prints one finding per reference with the reason code, so an author gets the message before the build. The kernel is the judge; the twin is a convenience, and a test (`benchmarks/tests/test_world.py`) shows that each seeded bad spec is rejected by the kernel as well as by the twin.

## The book layer: scene specs

Each chapter has a machine-readable **scene spec**, a sidecar `<chapter>.world.tsv` with columns `scene, t, rel, ref, note`: at story point `t`, in scene `scene`, the provision `ref` is used with relation `rel`. The workflow is:

1. Draft the scene spec first. List who is present, where, which object changes hands, who knows what.
2. `hrlwm world check --world DIR` (Python twin) and `hrlwm world gen --world DIR` then `lake build` in the world's Lean directory (kernel). Fix the spec until both pass.
3. Write the prose. The spec is checked by the kernel; the prose is checked by the reading layer.
4. `hrlwm world uncited --world DIR CHAPTER` (no model) flags every sentence that mentions a provision (by its surface forms) that the scene's spec does not cite, as an `uncited_fact` gap row. A cited sub-attribute (`/person/bao/death`) covers a mention of its parent.
5. With a reading layer configured, [`hrlwm jev`](reading-layer.md) asks the model, for each sentence and each cited provision, whether the sentence agrees with it, contradicts it, or does not speak of it. A contradiction is a `provision_contradicted` gap row, with the span that mentions the provision (`span_not_in_sentence` when the model names no such span).

Prose never enters the Lean build: a sentence is not a provision. A new fact that prose needs is first added as a provision (and its spec line), not smuggled in by the sentence.

## What is demonstrated

* **The pack world.** `hrlwm world check --pack dai-viet-1516-1631` reads the pack's people, their lives and the chronicle claims as provisions: 170 provisions and 115 references (every claim cites the person's life interval; a death or birth claim uses `knows` of the death or birth fact at the proposition's own year), and no findings. The generated Lean (`DaiViet/Gen/World*.lean`) proves them with the kernel; a handwritten `WorldCheck.lean` cross-checks the generated person spans and claims against the pack's `persons` and `loiChep` with `native_decide` (labelled `executed`).
* **A synthetic book.** `packages/examples/book-world/` is a world of nine provisions and three short chapters with scene specs (`chapters/ch0N.md`, `.world.tsv`), written for this repository and containing no real novel text. It is a Lake package (`lean/`, package `book-demo`) whose generated modules build with `lake build`. `packages/examples/book-world/bad/` holds five seeded failures: a dangling reference, a reference to a person after death (`dead`), a use before the object exists (`not-yet`), knowledge before the fact is known (`not-known`), and a place cited as a person (`wrong-kind`). `benchmarks/tests/test_world.py` requires the kernel to reject each of them.

## Commands

```sh
hrlwm world check (--world DIR | --pack ID)     # Python twin: one finding per bad reference
hrlwm world gen --world DIR [--check]           # write (or verify) the generated Lean package of a world
hrlwm world cite --world DIR CHAPTER            # the provisions a chapter's scene spec uses
hrlwm world uncited --world DIR CHAPTER         # prose mentions of a provision the spec does not cite
```

A world directory has a `world.json` (name, time unit, Lean prefix and directory, provisions tables, chapters directory).

## Not built

* No parser of prose into scene specs: the spec is written by the author (or proposed by a model and reviewed); the reading layer only checks the prose against it.
* The reading layer's check of "this sentence agrees with this provision" is a model reading. It is voted and cached, never a proof, and its output has basis `model`.
* A person's validity is one interval; a person who leaves and returns would need two provisions.
* Relations beyond the five above (`is_kin`, `owes`, ...) are not built. Add one by adding a `Rel` constructor, its kind, its validity rule and a seeded bad example.
