# Linked Blender static assets

Milestone 4 uses an optional, separate Blender process. It creates and updates
static models through fixed Python and validated JSON, then applies the resulting
asset through the existing edit API. It does not introduce a second timeline or
renderer. The command line and the Mac app run the same bridge
(`vrimmer_core/src/blender/`); the app reaches it through
`vrimmer_core/include/vrimmer_blender.h`. On iOS the app shows its Blender actions
switched off, because Blender runs on a Mac. The in-app agent does not run Blender.

## In the app

- **Add Blender Asset** (the Add menu and Search) makes a cube and a sphere in
  Blender and puts them at the playhead as one linked 3D model.
- A linked model clip has a **Blender** section in the Inspector: the Blender
  version it was made with, its revision, Open in Blender, Re-export and Show
  Blender Files. All of them are in Search too.
- **Open in Blender** opens a working copy, `<assets>/blender/working/<clip
  ID>.blend`, made from the clip's revision the first time. Revisions are never
  opened for editing. Edit it, save it in Blender, then Re-export.
- **Re-export** asks first, because a `.blend` is not sandboxed. It then exports
  the working copy (or the revision when there is none) as a new revision and
  swaps it into the clip as one undo step. The clip's timing, transforms, effects,
  keys and per-node changes stay. Every mesh keeps its `vrimmerId`; meshes added or
  duplicated by hand get one of their own. Animation, cameras and lights in the
  scene are not exported.
- If the CLI or an agent updated the model after the working copy was made,
  Re-export reads the newer revision, and Open in Blender sets the old copy aside
  as `<clip ID>.old-N.blend` and makes a new one.
- A failed, timed out (two minutes) or cancelled job leaves the clip as it was and
  says why. What it left is kept as `<assets>/blender/failed-*/`, with
  `failure.json` and Blender's own output in `blender.log`. If the project was
  edited while Blender worked, the finished revision is kept but not applied.
- The app looks in `/Applications`, where macOS says Blender is, in
  `~/Applications`, in Homebrew's two folders and on PATH. `VRIMMER_BLENDER` in its
  environment takes precedence. Settings > System Diagnostics shows the Blender it
  found and its version.
- The Mac app is not sandboxed, which is what lets it start Blender. With App
  Sandbox on, Blender would inherit the sandbox.

## Quick start

Build with `sh tool/build_cli.sh`. On macOS, the bridge checks
`/Applications/Blender.app/Contents/MacOS/Blender`, then `blender` on PATH.
`--executable` takes precedence over `VRIMMER_BLENDER`, which takes precedence over
default discovery. An invalid explicit path is an error, not a silent fallback.
Nothing installs Blender. Version discovery accepts 4.x and 5.x. `verify_blender.py`
was last run on 5.2.0 LTS; create, re-export and update were also run on 5.3.0.
Other versions still need verification.

```sh
build/cli/vrimmer blender discover
build/cli/vrimmer new film.vrim --ratio 16:9 --fps 30
build/cli/vrimmer shape film.vrim solid --fill '#15151F' --duration 5s --role main
build/cli/vrimmer blender create film.vrim create.json --duration 5s
```

The background is needed by Vrimmer's existing exporter, which needs at least one
video or image clip. Models alone do not satisfy that requirement.

`create.json`:

```json
{
  "objects": [
    {
      "id": "hero",
      "primitive": "cube",
      "rotation": [15, 0, 25],
      "color": [0.8, 0.02, 0.02, 1],
      "metallic": 0.2,
      "roughness": 0.4
    },
    {
      "id": "satellite",
      "primitive": "sphere",
      "location": [2.5, 0, 0],
      "scale": [0.5, 0.5, 0.5]
    }
  ]
}
```

The command returns `refs.model`, the clip ID, source/model paths, object IDs,
Blender version, warnings, and the ordinary edit diff. Progress is JSON on stderr;
stdout remains one JSON response.

```sh
build/cli/vrimmer blender update film.vrim CLIP_ID update.json --trust-source
build/cli/vrimmer undo film.vrim
build/cli/vrimmer redo film.vrim
```

`update.json`:

```json
{"objects":[{"id":"hero","rotation":[15,0,65],"color":[0.02,0.8,0.02,1]}]}
```

Updates reopen the linked `.blend`, locate `vrimmerId` custom properties, and
change only the listed object properties. Other objects remain in the scene.
IDs, not display names, identify targets. Updates cannot add/delete objects or
change primitive type in this first version. The whole static GLB is re-exported;
this is not incremental mesh streaming or bidirectional scene synchronization.

## Supported job data

- `objects`: 1–100 entries, unique IDs matching `[A-Za-z][A-Za-z0-9_-]{0,63}`.
- `primitive`: `cube`, `sphere`, `cylinder`, or `plane`; create only.
- `location`: XYZ in Blender scene units, Z up.
- `rotation`: XYZ Euler angles in degrees.
- `scale`: three positive values.
- `color`: linear RGBA in 0–1, alpha must be 1 (opaque only).
- `metallic`, `roughness`: scalar in 0–1.

Vector values must be finite and bounded to absolute 10,000. Unknown fields are
rejected. No arbitrary scripts, expressions, operator names, or external source
paths are accepted in job JSON. Blender exports its coordinate conversion to glTF;
Vrimmer's existing importer converts glTF to its world and fits the entire asset.
The asset's Blender dimensions do not represent fixed canvas pixels.

The CLI job JSON itself generates static procedural meshes; texture baking,
custom shader graphs, rendered image sequences, EXR, HDR, and direct mesh
editing inside Vrimmer are outside the bridge's scope. However, Vrimmer's model
importer and Metal 3D engine support glTF/GLB node animations, skeletal rigs,
morph targets (shape keys), cut-boundary animation blends and keyed animation
mixing (`set_model_animation`), importing cameras and lights
(`cameras_and_lights`), and PBR material maps (base colour, normal,
metallic-roughness, occlusion and emissive on UV0/UV1), as well as OBJ `.mtl`
multi-part materials and normal/bump maps. Active-scene glTF/GLB nodes can be
transformed independently in the clip's data (`metadata.modelNodeTransforms`,
drawn by the engine); controls for it in the app are separate work. The editor's
Model… import and project validation still inspect glTF/GLB content and warn
when unsupported extensions or features are present.

## Ownership, persistence, and undo

Assets go under `<project>_assets/blender/revision-*/`:

- `scene.blend`: editable source
- `model.glb`: exported static geometry/materials
- `manifest.json`: bridge schema, revision, Blender version, object IDs, job,
  creation time, and parent source reference
- `result.json`: source object identities returned by the fixed bridge script

Each job writes into a `.pending-*` sibling first. Exit status, required files,
GLB header/length, model inspection and returned identities are checked before a
single directory rename publishes the revision. This is structural validation,
not a general glTF conformance validator. Rendering is verified separately.

The clip's `metadata.blender` holds a versioned link. Source and manifest names
are relative to the model's directory, so moving the complete asset directory
preserves the active link. Historical manifest `parent_source` is provenance and
may be absolute; it is not required to reopen the active source. General project
media collection remains a separate feature.

`add_model` accepts the link. `replace_model_asset` updates the path and link
through the shared edit API, preserving identity, timing, transforms, effects,
and keyframes. These edit operations do not execute Blender. The CLI orchestrates
the asynchronous work, then commits one undo step using the existing project lock
and revision check. It does not hold that lock during Blender execution.

If the timeline changed while Blender ran, the edit is rejected and the completed
asset folder is reported for recovery. It does not overwrite the newer timeline.
Undo restores previous references, not external file writes. Revision folders
remain for redo/recovery and are not automatically garbage-collected. Treat these
folders as immutable; a future update writes another revision. An update to a
shared asset refreshes only the selected clip, not its duplicates.

Unique model paths invalidate existing preview identities on refresh. The native
model cache also compares file size as well as modification time for same-path
imports. Same-size, same-timestamp arbitrary external rewrites are not detected;
bridge revisions avoid that ambiguity entirely.

## Failure, cancellation, and trust

`--timeout` is seconds, defaults to 120, and is bounded to (0, 3600]. Ctrl-C or
SIGTERM cancels the running CLI job. The process gets SIGTERM, followed by SIGKILL
if it does not exit within two seconds. Streams are drained with bounded diagnostic
retention. The CLI removes failed/unpublished job folders and the app keeps them
as `failed-*`; previous revisions stay.
A force-killed host can leave a `.pending-*` directory, which is never published
into a clip. No global native-export cancellation is used.

Blender launches with `-b --factory-startup --disable-autoexec` and an explicit
Python exit code. Opening a source additionally uses `use_scripts=False`.
**This is not a sandbox.** Use `--trust-source` only for sources you trust. A
modified or malicious `.blend`, Blender plugins, or an explicitly configured
executable can still pose risks. The bridge does not claim to isolate arbitrary
Python or arbitrary `.blend` content.

## Verification

- `vrimmer_core/tests/blender_test.cpp` (`vrimmer_blender_test`): tests with a
  script in Blender's place for strict validation, discovery, create, update,
  re-export, undo/redo, trust, links, missing source, crash, corrupt output,
  timeout, cancellation, stale revisions, kept folders, the working copy, and
  per-node changes through a re-export that reorders the file's nodes.
- `apple-native/Tests/VrimmerTests/BlenderBridgeTests.swift`: the same from the
  app's actions, and the Inspector section's states.
- `tool/verify_blender.py`: actual Blender creation/update, native rendered pixel
  checks, old-file preservation, reopening, undo/redo, missing Blender, timeout,
  cancellation and pending-folder cleanup. Requires macOS GPU access and the CLI build (`tool/build_cli.sh`).

```sh
sh tool/build_cli.sh
python3 tool/verify_blender.py /tmp/vrimmer-blender-check
```

Use a new output directory. It retains the project, source revisions, before/after
and undo/redo PNGs, and `verification.json` with timings and the tested version.
Blender may crash in Metal initialization in a GPU-restricted sandbox; a discovery
success alone does not prove it can execute a job.
