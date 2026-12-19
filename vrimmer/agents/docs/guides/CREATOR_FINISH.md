# Finish a 30-second short and its thumbnail

**One project, two outputs.** In the Apple editor, pause on the title and type
**thumbnail** in Search commands. Choose **Export Frame at Playhead (PNG
Thumbnail)**. It saves the full-size composite, including the canvas background,
not the smaller playback preview or editing handles. The same command is in the
top bar’s More menu. For JPEG or a different time, use **Export → Export specific
frame** and scrub there. A **Contact Sheet** is a grid, not the thumbnail.

## Repeatable creator check

Give the tester only the two PNGs and three WAVs in the synthetic source folder
below. No plug-ins, accounts, console commands or outside editor are needed for
the edit. Start by asking for a short with a fading title, sound and a matching
thumbnail. Record what the tester tries first, any wrong turn, and where help is
needed. Use the following as a check sheet, not instructions to read aloud.

1. Start a blank 16:9, 1080p, 30 fps project in **Edit**. Save it in its own
   folder. Use **Import Media** and drag the two textures onto the main track,
   one from 0 to 15 seconds and the other from 15 to 30. Choose a blue **Canvas
   background** (#206090) and set both clips to 15% opacity.
2. At 2 seconds, **Add Text**: RISE, white, bold, centered. End it at 8 seconds.
   Key its opacity from 0% at 2 seconds to 100% at 3. At 4 seconds the letters
   should be solid; at 20 seconds they should be gone.
3. Put the 220 Hz bed on its own audio track from 0 to 30 seconds at 10% volume.
   Trim one second from each end of the eight-second 440 Hz voice stand-in and
   place the remaining six seconds at 2 seconds, at normal volume. Place the
   whoosh on a third track at the 15-second cut, at 50% volume. At low listening
   volume, solo or mute each track to check it, then clear solo and mute.
4. Clear any In/Out range. **Export video** at the project size and rate. Return
   to 4 seconds, search **thumbnail** and save the PNG. Compare the title,
   placement and background with the movie at 4 seconds. Check the cut and
   whoosh at 15 seconds, then that only the bed remains at 20 seconds.
5. **Collect Media into Project Folder**. Check for zero missing or failed
   files, save, and close the project. Move only the disposable source folder
   out of the way. Reopen the saved project, run **Validate Project**, scrub
   the same three positions, and confirm the title and audio still edit.

## Reproduction and automation

ProjectImportExportTests
contains `creatorShortReopensWithMatchingThumbnailAndSound()`. It starts from a
temporary copy of blank.vrim,
creates two different Vrimmer light leaks (seeds 17 and 23), two mono 48 kHz
test tones and a 600 ms Vrimmer whoosh (seed 42). No personal footage or
microphone is used. It collects, saves, moves the original files offline, and
reopens **before** exporting, so the test cannot pass by reading the originals.

For the manual check, opt in to retaining the temporary fixture by setting
`VRIMMER_KEEP_CREATOR_FIXTURE=1` in the **test process** environment. Find
`Vrimmer creator fixture:` in the test log. Use the five files in `offline/`
as inputs to a fresh project. The reference `collected/` contains `Rise.vrim`,
`media/`, `Rise.mp4` and `Rise.png` after a successful run. Otherwise the test
cleans up its directory.

Include these filters in the joint macOS test run from HANDOFF;
do not start another worktree build:

```text
-only-testing:VrimmerTests/ProjectImportExportTests
-only-testing:VrimmerTests/ExportSettingsWiringTests
-only-testing:VrimmerTests/SearchCommandsTests
-only-testing:VrimmerTests/ExportDriftTests
```

The automated run uses the editor model and native export lane. It moves the
playhead to 20 seconds after the thumbnail request at 4 seconds and checks that
the 1920×1080 PNG still shows the title. It decodes the same instant of a small
320×180 movie, checks the title and background against the PNG, and compares
100 ms audio windows for the bed, louder voice and cut effect. The small movie
limits test cost. This is a composition and signal check, **not** a bit-exact
color test, performance result or listening test. A separate test rejects a
pending save if the project is reopened. Search tests distinguish a single
frame from a contact sheet. Human discovery, real speech intelligibility,
the system save panel and iOS sharing still require hands-on checks.

**Baseline to compare:** on `1f8881b6f`, search for “thumbnail” over an active
timeline. The single-frame action was absent from these results, although
available by its original name. Its quick PNG also used black rather than a
custom canvas background and read the playhead again after waiting. To see
the timing difference, invoke it while playing through a title, wait until
the title disappears, then save. The new command locks the requested time
and project identity, not a copy of the entire edit: linked sources still
follow the normal pre-export check.
