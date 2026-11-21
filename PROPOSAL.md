# Proposal: `tools/geoprep` — a C++17 geometry preprocessor

**Status:** design only. Nothing is built. This document exists so the decision
can be made on evidence rather than on enthusiasm.

[`STANDARDS.md`](../../STANDARDS.md) names geometry/mesh preprocessing for this
project as the strongest C++ candidate in the stack. Having read the actual
pipeline, that is **half right**, and the half that is wrong matters. This
proposal says which half, then designs the part that survives scrutiny.

## Verdict first

| Candidate job | Worth C++? | Why |
|---|---|---|
| **Mesh decimation / GLB optimization** | **Yes** | Real compute, real algorithm, a measurable 15.8 MB problem. The only genuine case here. |
| Unit normalization (feet ↔ metres) | No | One multiply by `0.3048`. It is already a constant named `F` in every script. |
| Coordinate-system fixing | No | A 4x4 matrix applied once. `mathutils` does it in a line. |
| Normal / scale sanity checks | No | `validate_model.py` does all of it today in well under a second, with assertions against the drawings. Rewriting it in C++ makes it slower to change and no faster to run. |
| `.skp` / `.dwg` → Blender conversion | **No — and it is not a C++ problem** | See below. This is the assumption that does not survive. |

### The conversion premise is wrong

The expectation is that this project converts CAD geometry into Blender and
that a C++ tool could do it better. It does not convert anything.

- **The building is constructed procedurally.** `build_building.py` emits boxes
  and beams from hardcoded feet dimensions taken off the PDFs — `216`, `75`,
  `24`, `27.125`, `(12, 14)` overhead doors. There is no import step to
  accelerate.
- **The DWG is used as 2D guides only.** `extract_cad.py` reads *already
  decoded* JSON and filters `LINE` and `LWPOLYLINE` entities into polylines. No
  meshes involved.
- **The SketchUp model was never opened.** `validate_model.py` records it
  literally: `'sketchup_status': 'No supported importer available; SKP geometry
  not validated.'` And `assumptions_and_conflicts.md` tells the client the same.

C++ does not fix that. Reading `.skp` requires Trimble's proprietary SketchUp
SDK; reading `.dwg` requires the ODA File Converter or LibreDWG. Both are
licensing and format problems, not performance problems. **Assimp reads
neither.** If opening the client's SKP is valuable — and it might be, as an
independent check against a model built entirely from PDF transcription — the
answer is the SketchUp SDK or a DWG→DXF conversion step, in whatever language.
Do not let it justify this tool.

### What is actually worth doing

One thing, narrowly:

> `website/public/media/ondrick.glb` is **15.8 MB**, the single largest asset on
> the presentation site, shipped to every client who opens the viewer.

`export_web_scene.py` already does a real optimization pass — it merges
evaluated geometry by material so that thousands of one-foot wall ribs collapse
into a few dozen draw calls, then welds vertices with
`bmesh.ops.remove_doubles`. What it does **not** do is reduce triangle count.
Every rib, seam and downspout ships at full resolution to a browser that orbits
the building from fifty feet away.

That is a decimation problem: genuine compute, a genuine algorithm (quadric
error metrics), a genuine library ecosystem, and a number that gets visibly
better. It is the one place C++ earns its seat.

## Honesty about the alternative

Before the design, the case against it, stated plainly:

**`gltfpack` already does this.** It is meshoptimizer's CLI, it is mature, and
`gltfpack -i ondrick.glb -o out.glb -si 0.5` would likely get most of the win
this afternoon with no code at all. Any honest version of this proposal has to
say so.

So the argument for building `geoprep` is not "nothing else can do this." It is:

1. **Architecture-specific error control.** Generic decimation does not know
   that the eave must stay at 24'-0" and the ridge at 27'-1 1/2". A tool built
   here can decimate *and then re-measure against the controlling dimensions*,
   refusing to emit anything that moved a governing plane. Given that this
   project's whole credibility rests on dimensional fidelity, that guard rail is
   worth more than the file-size saving.
2. **Selective budgets by collection.** `Building` should barely be touched;
   `Context`, `Site` and the illustrative vehicles and trees can lose most of
   their triangles unnoticed. A per-material or per-collection budget is exactly
   the policy `gltfpack` has no way to express.
3. **Jack wants C++ in the stack, and this is where it belongs.** That is a
   legitimate reason, as long as it is named as one rather than disguised as a
   performance necessity.

**If none of those three land, use `gltfpack` and close this document.** That is
a real outcome, not a failure.

## Libraries

| Library | For | Tradeoff |
|---|---|---|
| **meshoptimizer** | Simplification, vertex cache/fetch optimization, quantization | The right default: tiny, permissive (MIT), header-light, no dependency tree, and `simplifySloppy`/`simplify` are exactly the two knobs needed. Weakness: it optimizes for rendering, not for geometric guarantees — it will not tell you the ridge moved. |
| **OpenMesh** | Half-edge mesh with incremental QEM decimation | Clean, well-documented half-edge structure and a decimater with pluggable modules, so a custom "never move a governing plane" constraint is a natural fit. Weakness: LGPL-ish licensing (fine here — internal tooling), and slower than meshoptimizer on large meshes. |
| **CGAL** | Exact-predicate geometry, robust boolean ops, remeshing | Unmatched correctness; if this ever needs real boolean cleanup or watertightness repair, CGAL is the only serious answer. Weakness: heavy. Header-only but enormous compile times, a Boost/GMP/MPFR dependency chain, and GPL unless licensed. Badly oversized for decimation. |
| **libIGL** | Research-grade geometry processing, `igl::decimate`, normals, winding | Delightfully direct API over Eigen matrices; excellent for prototyping a measurement pass. Weakness: Eigen-shaped data model means converting to and from it, and it is optimized for expressiveness over throughput. |
| **tinygltf** | Reading and writing `.glb` | Single-header, handles GLB containers and buffer views without ceremony. Effectively mandatory if the tool speaks glTF, which it should. |

**Recommendation:** `meshoptimizer` + `tinygltf` for v1 — two small dependencies
via CMake `FetchContent`, no system packages. Reach for **OpenMesh** only when
the constrained decimater in milestone 3 needs a real half-edge structure.
CGAL and libIGL are named here for completeness and should stay unused.

## Shape

Per `STANDARDS.md`, `tools/<name>/` with C++17, built standalone, invoked as a
subprocess:

```
tools/geoprep/
  CMakeLists.txt
  README.md
  include/geoprep/
    mesh.hpp          # Mesh: positions, indices, material id, source collection
    gltf_io.hpp       # load/save .glb via tinygltf
    decimate.hpp      # budgets, ratios, per-group policy
    measure.hpp       # bounding boxes, governing-plane extraction, unit scale
    report.hpp        # the JSON result
  src/
    main.cpp          # CLI parsing, subcommand dispatch
    gltf_io.cpp
    decimate.cpp
    measure.cpp
    report.cpp
  tests/
    CMakeLists.txt
    test_measure.cpp      # a known box has known bounds, in feet and metres
    test_decimate.cpp     # ratio respected; governing planes unmoved
    test_gltf_roundtrip.cpp
    fixtures/
      unit_box.glb
```

Tests via Catch2 or doctest, pulled with `FetchContent`, registered with
`ctest`.

## CLI

One binary, three subcommands. Output is JSON on stdout so Python can consume it
— the tool is a subprocess, not a library.

```
geoprep measure <in.glb> [--units ft|m] [--json]
```
Reports per-group triangle and vertex counts, world-space bounds, detected unit
scale, degenerate-triangle and non-manifold-edge counts, and the extracted
governing planes (lowest floor, eave, ridge). Read-only. This is the honesty
pass, and it ships first.

```
geoprep decimate <in.glb> <out.glb>
    --target-ratio 0.4                 # global default
    --group "Building*=0.95"           # per-group override, glob on material/collection
    --group "Context*=0.2"
    --preserve-planes 0,24,27.125      # feet; refuse to move these
    --plane-tolerance 0.01             # feet
    --weld 1e-5
    --report out.json
```
Decimates per group, then re-measures. **If any preserved plane moved beyond
tolerance, it exits non-zero and writes nothing.** That refusal is the feature.

```
geoprep check <in.glb> --expect expectations.json
```
Validates a GLB against the controlling dimensions — the same contract
`validate_model.py` asserts against the Blender scene, applied to the shipped
web asset. Exit code is the answer; CI-friendly.

Global flags: `--verbose`, `--threads N`, `--dry-run`.

## Build and run

```sh
cmake -S tools/geoprep -B tools/geoprep/build -DCMAKE_BUILD_TYPE=Release
cmake --build tools/geoprep/build -j
ctest --test-dir tools/geoprep/build --output-on-failure

./tools/geoprep/build/geoprep measure website/public/media/ondrick.glb --units ft
```

Dependencies come from `FetchContent` (meshoptimizer, tinygltf, doctest), so the
only prerequisites are CMake 3.20+ and a C++17 compiler. No system packages, no
vcpkg, no Conan.

Wiring into the pipeline is one line appended to `export_web_scene.py`, after
the GLB is written:

```python
subprocess.run([
    str(ROOT/'tools/geoprep/build/geoprep'), 'decimate',
    str(out/'ondrick.glb'), str(out/'ondrick.glb'),
    '--target-ratio', '0.4',
    '--group', 'Building*=0.95',
    '--preserve-planes', '0,24,27.125',
    '--report', str(ROOT/'output/geoprep-report.json'),
], check=True)   # non-zero exit = geometry drifted; fail the build
```

The existing `.gitignore` covers `node_modules/`, `dist/`, `artifacts/` and
`coverage/` but **not** `build/`. If this is green-lit, add `build/`,
`CMakeCache.txt`, `CMakeFiles/`, `compile_commands.json` and `*.o` in the same
commit as the CMake skeleton — not before, since there is nothing to ignore yet.

## Milestone 1 — an afternoon

**Build `geoprep measure` only. Do not write a decimator on day one.**

1. CMake skeleton, `FetchContent` for tinygltf and doctest, a `geoprep` target
   that compiles and prints `--help`.
2. `gltf_io`: load a `.glb` into `std::vector<Mesh>`, preserving material name
   and node name. No writing yet.
3. `measure`: per-group triangle/vertex counts, world-space AABB, a unit-scale
   guess from overall extent, degenerate-triangle count.
4. JSON to stdout.
5. Two tests: a unit box round-trips with correct bounds; a known-degenerate
   fixture is counted correctly.

**Definition of done:**

```sh
geoprep measure website/public/media/ondrick.glb --units ft --json
```

prints a triangle budget per material for the real 15.8 MB asset, and the
building's overall bounds come back as **216 x 75** feet with a ridge at
**27.125**. If those numbers match `validate_model.py`, the foundation is
trustworthy and milestone 2 (decimation) is worth starting. If they do not, the
loader is wrong and nothing built on top of it would have been safe.

That is a real afternoon, it produces something immediately useful even if the
project stops there, and it fails loudly rather than quietly.

## Milestones 2 and 3

- **2 — decimation.** meshoptimizer `simplify` per group, `--target-ratio` and
  `--group` overrides, GLB writing, report. Success metric: `ondrick.glb` under
  6 MB with no visible change when orbiting at the viewer's default distance.
- **3 — the constrained decimater.** `--preserve-planes` with a hard refusal.
  This is where OpenMesh may replace meshoptimizer for the `Building` group, and
  it is the part that makes the tool genuinely this project's own rather than a
  wrapper around someone else's.

## What would make this a bad idea

Recorded so the decision can be revisited honestly:

- If `gltfpack -si 0.5` gets the GLB under 6 MB with no visible degradation, the
  file-size argument is gone and only the dimensional guard rail remains. That
  is a thinner reason, though not a worthless one.
- If the presentation site is retired or the client sign-off lands, the 15.8 MB
  asset stops mattering and this tool has no user.
- If milestone 1's measurements disagree with `validate_model.py`, stop and find
  out why before writing another line — that disagreement is a more valuable
  finding than the tool.

## Recommendation

Build **milestone 1 only**, as a timeboxed afternoon. It is genuinely useful on
its own — nothing currently measures the shipped web asset against the drawings
— and it is the cheapest possible test of whether the rest is worth it. Decide
on milestones 2 and 3 after seeing whether milestone 1's numbers agree with
`validate_model.py`.

Do not port unit conversion, coordinate fixing or the existing validation into
C++. They are three lines of Python each, they are correct today, and moving
them would be motion without progress.
