# AI review: MedAnnotator

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/huohuayuzhong/SlicerMedAnnotator.git at commit `0710a9c21fda221bfa2b5b8b9054039dac1e5591`
- Context: pull request 2479 to the Extensions Index
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2027-01-01T03:30:21Z; cost $0.08

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | ok | ok | ok |
| packaging | ok | ok | minor |
| license | ok | ok | ok |
| soundness | minor | ok | minor |
| utility | ok | ok | ok |
| **overall** | minor issues | no concerns | minor issues |

## What each reviewer says the extension does

- **deepseek**: MedAnnotator is a bilingual (English/Simplified Chinese) 3D Slicer workbench for offline annotation of CT, MR and radiograph images with image-level labels, instance boxes, segmentation masks, landmarks/skeletons and paths, exporting each task as a self-contained `.medanno.zip` bundle together with its JSON template. It targets research annotation teams who need a local, scriptable labelling tool with batch radiograph queues and progress/activity summaries.
- **flash-lite**: MedAnnotator is a 3D Slicer scripted extension for annotating grayscale images (CT, MR, radiograph) with boxes, segmentations/masks, landmarks, paths, and attributes, featuring a bilingual workbench and export capabilities.
- **haiku**: MedAnnotator is a 3D Slicer scripted module for annotating grayscale CT, MR and radiograph images with boxes, instance masks, landmarks and polylines, saved as local .medanno.zip bundles. It targets researchers and annotators, and includes synthetic Practice examples and offline help.

## Automatic checks (no AI; no vote removes these)

- **check**: Archive committed, [`MedAnnotator/Resources/Examples/Axes.medanno.zip`](https://github.com/huohuayuzhong/SlicerMedAnnotator/blob/0710a9c21fda221bfa2b5b8b9054039dac1e5591/MedAnnotator/Resources/Examples/Axes.medanno.zip)
- **check**: Archive committed, [`MedAnnotator/Resources/Examples/CT.medanno.zip`](https://github.com/huohuayuzhong/SlicerMedAnnotator/blob/0710a9c21fda221bfa2b5b8b9054039dac1e5591/MedAnnotator/Resources/Examples/CT.medanno.zip)
- **check**: Archive committed, [`MedAnnotator/Resources/Examples/CTBoxes.medanno.zip`](https://github.com/huohuayuzhong/SlicerMedAnnotator/blob/0710a9c21fda221bfa2b5b8b9054039dac1e5591/MedAnnotator/Resources/Examples/CTBoxes.medanno.zip)
- **check**: Archive committed, [`MedAnnotator/Resources/Examples/DR.medanno.zip`](https://github.com/huohuayuzhong/SlicerMedAnnotator/blob/0710a9c21fda221bfa2b5b8b9054039dac1e5591/MedAnnotator/Resources/Examples/DR.medanno.zip)
- **check**: Archive committed, [`MedAnnotator/Resources/Examples/DRBox.medanno.zip`](https://github.com/huohuayuzhong/SlicerMedAnnotator/blob/0710a9c21fda221bfa2b5b8b9054039dac1e5591/MedAnnotator/Resources/Examples/DRBox.medanno.zip)
- **check**: Archive committed, [`MedAnnotator/Resources/Examples/DRDraft.medanno.zip`](https://github.com/huohuayuzhong/SlicerMedAnnotator/blob/0710a9c21fda221bfa2b5b8b9054039dac1e5591/MedAnnotator/Resources/Examples/DRDraft.medanno.zip)
- **check**: Archive committed, [`MedAnnotator/Resources/Examples/MR.medanno.zip`](https://github.com/huohuayuzhong/SlicerMedAnnotator/blob/0710a9c21fda221bfa2b5b8b9054039dac1e5591/MedAnnotator/Resources/Examples/MR.medanno.zip)
- **check**: Runs code built at run time (exec/eval), [`tests/test_public.py:127`](https://github.com/huohuayuzhong/SlicerMedAnnotator/blob/0710a9c21fda221bfa2b5b8b9054039dac1e5591/tests/test_public.py#L127): `exec(snippet, scope)`
- **note**: Code files no reviewer read (29 of 59 code files), [`MedAnnotator/MedAnnotatorLib/activity_masks.py`](https://github.com/huohuayuzhong/SlicerMedAnnotator/blob/0710a9c21fda221bfa2b5b8b9054039dac1e5591/MedAnnotator/MedAnnotatorLib/activity_masks.py): `MedAnnotator/MedAnnotatorLib/activity_masks.py, MedAnnotator/MedAnnotatorLib/activity_ui.py, MedAnnotator/MedAnnotatorLib/geometry.py, MedAnnotator/MedAnnotator`

## Findings from some reviewers

### Batch case loading blocks the GUI thread without progress reporting
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified, other lines) [`MedAnnotator/MedAnnotatorLib/dr_ui.py:244`](https://github.com/huohuayuzhong/SlicerMedAnnotator/blob/0710a9c21fda221bfa2b5b8b9054039dac1e5591/MedAnnotator/MedAnnotatorLib/dr_ui.py#L244): prepare() reads and decodes the DICOM image and any .seg.nrrd sidecars (up to 128 MiB per file) synchronously inside a wait-cursor context on the main thread. For large radiographs or slow network drives Slicer appears frozen with no progress or cancel, which users may read as a crash.
  ```
            with busy():
                try:
                    s = prepare(work, index, template)
  ```
  Suggestion: Show a progress dialog or move the read/decode step to a worker thread (slicer.util.createProgressDialog / qSlicerCoreApplication processEvents) while keeping the scene mutation on the main thread.

### Committed binary example bundles (flagged by the automatic check)
minor; packaging; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`MedAnnotator/MedAnnotatorLib/demo.py:1`](https://github.com/huohuayuzhong/SlicerMedAnnotator/blob/0710a9c21fda221bfa2b5b8b9054039dac1e5591/MedAnnotator/MedAnnotatorLib/demo.py#L1): The seven *.medanno.zip files under Resources/Examples are synthetic and are regenerated and verified by tools/make_examples.py (verify_examples). They are in the extension's CMake resource list, so they are needed at runtime for Practice. Their presence is consistent with the stated design. The concern is only that binary data is committed in git, which adds repo size.
  ```
  """Deterministic geometric phantoms for offline practice, never derived from patient data."""
  import numpy as np
  ```
  Suggestion: Keep the generator check in CI so the committed binaries stay in sync with the source.

### Revision backups are written to a sibling folder outside the chosen results folder
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`MedAnnotator/MedAnnotatorLib/dr_ui.py:103`](https://github.com/huohuayuzhong/SlicerMedAnnotator/blob/0710a9c21fda221bfa2b5b8b9054039dac1e5591/MedAnnotator/MedAnnotatorLib/dr_ui.py#L103): When a saved result is re-exported, the module creates '<results>_history' next to the folder the user selected and copies the previous bundle there. This writes outside the directory the user chose (though it is announced in the batch dialog text) and can fail on read-only parents, aborting the save.
  ```
            # Back up the previous revision away from the active results folder.
            history = work.output.parent / (work.output.name + "_history")
            history.mkdir(exist_ok=True)
  ```
  Suggestion: Offer the backup location as a choice, or fall back to writing the backup inside the results folder when the parent is not writable.

### Windows launcher writes to Slicer settings and LOCALAPPDATA on explicit user opt-in
minor; safety; raised by haiku
- **haiku** (minor, medium confidence, quote verified, other lines) [`tools/start.py:86`](https://github.com/huohuayuzhong/SlicerMedAnnotator/blob/0710a9c21fda221bfa2b5b8b9054039dac1e5591/tools/start.py#L86): register_module() adds MedAnnotator's folder to Slicer's Additional module paths. This happens only after a Yes answer to an explicit prompt, with conflict checks. It is a persistent change to Slicer's settings, so the user should be able to undo it, and the prompt explains how. This is consistent with disclosure and opt-in, not concealment.
  ```
      if not message(f"{prompt}\n\n{folder}", confirm=True):
          return
      # Do not overwrite changes made by another Slicer while the dialog was open.
  ```
  Suggestion: Consider removing the registration from the settings in a documented uninstall path.

### Catalog entry pins a moving ref ("5.12") rather than the reviewed commit
info; packaging; raised by deepseek
- **deepseek** (info, medium confidence, quote no quote) no file cited: The catalog entry uses scm_revision "5.12" while this review covers commit 0710a9c21fda221bfa2b5b8b9054039dac1e5591. Branch/tag references are supported by the index, but the code users build is whatever that ref points to at build time, so the reviewed commit is not guaranteed to be what ships. I could not resolve the ref (no network access).
  Suggestion: Consider pinning the reviewed commit hash, or confirm that "5.12" is an intentional maintenance branch.

### Committed .medanno.zip example archives are self-generated synthetic phantoms
info; safety; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`MedAnnotator/CMakeLists.txt:7`](https://github.com/huohuayuzhong/SlicerMedAnnotator/blob/0710a9c21fda221bfa2b5b8b9054039dac1e5591/MedAnnotator/CMakeLists.txt#L7): The seven committed archives are produced by tools/make_examples.py from numpy phantoms (demo.chest_data/leg_data) and are re-generated and byte-compared by make_examples.verify_examples(), which tests/test_public.py:90-93 calls. They contain no patient data and are read through the bounded Bundle reader. Committed binary examples are a packaging choice, not concealment.
  ```
    foreach(case_name IN ITEMS MR CTBoxes DRBox CT DR DRDraft Axes)
      list(APPEND EXAMPLES "Resources/Examples/${case_name}.medanno.zip")
    endforeach()
  ```
  Suggestion: None required; the regeneration check already prevents local data from being committed.
- **haiku** (info, medium confidence, quote verified) [`MedAnnotator/CMakeLists.txt:1`](https://github.com/huohuayuzhong/SlicerMedAnnotator/blob/0710a9c21fda221bfa2b5b8b9054039dac1e5591/MedAnnotator/CMakeLists.txt#L1): The catalog entry says scm_revision '5.12' but the PR text gives commit 0710a9c. I could not confirm that the tag resolves to that commit, so the exact source reviewed is unconfirmed.
  ```
  set(MODULE_NAME MedAnnotator)
  ```
  Suggestion: Pin scm_revision to the commit hash, or confirm that the tag resolves to 0710a9c21fda221bfa2b5b8b9054039dac1e5591.

### Module metadata leaves contributors empty
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`MedAnnotator/MedAnnotator.py:16`](https://github.com/huohuayuzhong/SlicerMedAnnotator/blob/0710a9c21fda221bfa2b5b8b9054039dac1e5591/MedAnnotator/MedAnnotator.py#L16): The module's Help/About panel will show no contributors even though the extension CMakeLists sets EXTENSION_CONTRIBUTORS. Cosmetic metadata only; does not affect loading or behaviour.
  ```
          parent.contributors = []
  ```
  Suggestion: Populate parent.contributors with the same names used in EXTENSION_CONTRIBUTORS.

### Windows launcher runs a static PowerShell command to locate Slicer
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`Start-MedAnnotator.cmd:20`](https://github.com/huohuayuzhong/SlicerMedAnnotator/blob/0710a9c21fda221bfa2b5b8b9054039dac1e5591/Start-MedAnnotator.cmd#L20): The .cmd is a user-invoked portable launcher (not installed by CMake, not part of the extension build). It runs a fixed PowerShell script that reads registry/uninstall entries and shortcuts to find Slicer.exe, validates the launcher files, and starts Slicer with --additional-module-paths. No code is downloaded or executed from the found paths; shortcut arguments are discarded. Consistent with the comment, not deceptive.
  ```
  rem One built-in Windows PowerShell command, no policy changes or downloaded code.
  rem Paths are passed as data. Shortcut arguments are never run.
  ```
  Suggestion: None required.

### exec() in tests runs code blocks from the repository's own documentation
info; safety; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`tests/test_public.py:125`](https://github.com/huohuayuzhong/SlicerMedAnnotator/blob/0710a9c21fda221bfa2b5b8b9054039dac1e5591/tests/test_public.py#L125): The flagged exec executes the two ```python blocks extracted from docs/en/format.md and docs/zh/format.md, i.e. repository-controlled text, not user data or downloaded content. It is a documentation-consistency test and only runs when a developer runs the test suite; it is not imported by the Slicer module. Looks like a deliberate but harmless test technique, not concealment.
  ```
                with contextlib.redirect_stdout(io.StringIO()):
                    for snippet in code:
                        exec(snippet, scope)
  ```
  Suggestion: Optionally note in docs/en/testing.md that this test executes the documented snippets, so contributors know the docs are executable.
- **haiku** (info, high confidence, quote verified) [`tests/test_public.py:126`](https://github.com/huohuayuzhong/SlicerMedAnnotator/blob/0710a9c21fda221bfa2b5b8b9054039dac1e5591/tests/test_public.py#L126): The code blocks come from the repo's own docs/{en,zh}/format.md and run only under the test suite, not in the module at user runtime. This looks like a harmless test design choice, not concealed behavior. The risk would only arise if the docs were changed by an untrusted party and the tests were run in a privileged environment.
  ```
                    for snippet in code:
                        exec(snippet, scope)
  ```
  Suggestion: Optionally check the snippets with a dedicated example test or run them via a fixed list, to reduce reliance on exec.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): minor issues
Well-engineered, defensive pure-Python extension. I found no network access, no package installation, no downloads, no eval/exec/pickle in module code, and no global side effects on Slicer's environment; archive and JSON input are size-bounded and path-validated, and files are written atomically to user-chosen locations. Apache-2.0 LICENSE.txt is present and installed by CMake; the committed `.medanno.zip` examples are self-generated synthetic phantoms, and the `exec` in tests only runs code blocks from the repository's own documentation. CMake installs every Python file and resource the module loads. Remaining items are non-blocking: a moving `scm_revision` ref, synchronous batch loading on the GUI thread, and a sibling `_history` backup folder.
Not checked: Could not resolve scm_revision "5.12" or confirm that commit 0710a9c is what that ref points to (no network access).; Did not build the extension or run any CMake/Slicer test; packaging assessment is from reading CMakeLists.txt and the import graph only.; Did not open the committed .medanno.zip archives or MR.nrrd to inspect their contents; their synthetic origin is inferred from tools/make_examples.py and the regeneration test in tests/test_public.py.; Did not read docs/MedAnnotator-Guide.docx (binary, 858 KB).; Did not fully read several library modules: segment.py, instances.py, landmarks.py, guides.py, geometry.py, template_editor.py, activity_ui.py, activity_masks.py, the remainder of tasks.py/views.py/dr_batch.py/workbench.py, and the 81 KB zh_CN.py translation table.; Did not read the <head> of MedAnnotator/Resources/Help/activity.html, so its Content-Security-Policy (present in the generated pages per tools/build_docs.py:60) was not verified for that page.; Did not inspect the remaining test scripts (slicer_ui.py, slicer_batch.py, native_feedback.py, install_extension.py, etc.) beyond the ones cited.
Questions for the author: Is scm_revision "5.12" an intentional maintenance branch, or should the catalog entry pin the reviewed commit 0710a9c?; Should the batch loader report progress or run off the GUI thread for large radiographs and sidecar masks?; Is writing revision backups to a sibling '<results>_history' folder intended, and what happens when the parent folder is read-only?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
MedAnnotator is a robust, well-documented 3D Slicer extension for image annotation and segmentation tasks. Inspection of the source code, build configuration, tests, and catalog entry shows no security concerns, side effects, or packaging defects. The use of exec in test scripts is strictly confined to executing trusted test/documentation snippets within the test suite. All criteria are fully met.
Not checked: Complete execution of all GUI interaction tests in a real 3D Slicer window (inspected static code, test structure, and tool scripts instead).

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
I found no network transmission, package installation, or shared-environment changes in the files I read. The flagged exec() is in a test that runs the author's own docs snippets, not at runtime. The Apache-2.0 LICENSE is present. The main gaps are that I reviewed only part of the source (the full repo was not readable), the scm_revision is a tag ('5.12') that I could not resolve to a commit, and the committed example bundles are binary files. Overall this looks like a careful, locally-scoped tool with minor issues.
Not checked: Only the files shown in the prompt and the excerpts I read were examined. I did not read the full text of workbench.py, views.py, tasks.py, segment.py, dr_batch.py, activity.py, geometry.py, guides.py, and other modules.; The source at scm_revision 5.12 / commit 0710a9c was not resolved. I could not verify that the tag matches the reviewed commit.; Not verified: the runtime behavior in Slicer, any GUI threading concerns, CI results, and the test outcomes.; docs/MedAnnotator-Guide.docx (binary) and the Help HTML/PNG assets were not inspected for content.; Activity-tracking code (activity.py, activity_ui.py) was not read. It records local task counters, and I did not confirm whether any of that is transmitted. Search found no network calls in the files inspected.; Size and provenance of the committed example zip files were not checked beyond the generator code in tools/make_examples.py.
Questions for the author: Does the activity tracker (activity.py) send anything off the machine, or is it stored only in the bundle comment? Please state this explicitly in the docs.; Please pin scm_revision to the commit hash 0710a9c21fda221bfa2b5b8b9054039dac1e5591, or confirm that tag 5.12 resolves to it.; Is the Help page's contact email (huangyechong@​sensecare.com) intended to be shown to users in the Slicer module help text?

