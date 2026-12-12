# AI review: RedBrick

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/redbrick-ai/SlicerRedBrick.git at commit `19fd3a094ea6a7c52d43ba01e2e91ee1035eba66`
- Context: pull request 2469 to the Extensions Index
- Panel: full (Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`), GPT-6.1 Terra (`openai/gpt-6.1-terra`), Gemini 4 Argon (`google/gemini-4-argon`))
- Reviewed 2026-12-07T23:20:15Z; cost $0.60

## Overall

| Criterion | claude | gemini | gpt |
|---|---|---|---|
| safety | ok | ok | blocking |
| environment | ok | ok | ok |
| packaging | minor | ok | unknown |
| license | ok | ok | ok |
| soundness | minor | ok | concern |
| utility | minor | ok | minor |
| **overall** | minor issues | no concerns | needs fixes |

## What each reviewer says the extension does

- **claude**: RedBrick is a Slicer module that lets users of the RedBrick annotation platform open a locally exported task folder (task.json, taxonomy.json, images, labels) and edit its segmentations in the Segment Editor. It then writes the edited masks and metadata back to the folder so they can be imported in RedBrick.
- **gemini**: RedBrick is a 3D Slicer scripted extension for annotators using the RedBrick AI platform to locally edit segmentation labels exported from RedBrick (`task.json`, `taxonomy.json`, and local DICOM/NIfTI volumes). It provides taxonomy-guided segment creation, Segment Editor integration, periodic local crash-recovery backups, and atomic local export back to the RedBrick checkout directory without any network or cloud dependencies.
- **gpt**: RedBrick lets users edit segmentation labels from local RedBrick task checkouts in 3D Slicer. Users export the edited labels locally and return to RedBrick to review and submit them.

## Disagreements (start here)

### D1. Failed recovery can be silently overwritten by the next automatic backup
single; category safety; raised by gpt; outcome after cross-examination: **real, minor (3 of 3)**
- **gpt** (blocking, high confidence, quote verified) [`RedBrick/RedBrickLib/scene.py:126`](https://github.com/redbrick-ai/SlicerRedBrick/blob/19fd3a094ea6a7c52d43ba01e2e91ee1035eba66/RedBrick/RedBrickLib/scene.py#L126): When a user chooses recovery but the snapshot belongs to an older export, the UI reports the failure and continues opening the task. If the user edits the task, the 15-second backup timer calls backup(), which uses os.replace on the same recovery path; this silently destroys the older snapshot despite the message saying it was retained. An export also clears the recovery path. Those files may contain the user's only copy of earlier edits.
  ```
              with np.load(self.recovery_path, allow_pickle=False) as archive:
                  document = json.loads(str(archive["document"].item()))
                  if document["manifest"] != self.task_digest or document["files"] != [
                      s.get("file_digest") for s in self.series
                  ]:
                      raise ValueError(
  ```
  Suggestion: Preserve or quarantine failed recovery snapshots under a distinct name and prevent automatic backup or export cleanup from replacing them without explicit user consent.
- claude on re-check: **real: yes, minor**: RedBrick.py:317-327,361 and scene.py:126-133: a failed restore raises 'backup retained', but the checkout stays open. backup() (scene.py:109-117) then os.replaces the same recovery_path on the next edit. The message is misleading, so the stale snapshot can be lost. The snapshot is for an older export and the user chose recovery, so this is an ordinary data-handling bug in a local, non-malicious flow. It has no concrete path to harm and is not a safety blocker.
- gpt on re-check: **real: yes, blocking**: RedBrick/RedBrickLib/scene.py:126-132 rejects a mismatched snapshot with the message "Recovery belongs to an older export; backup retained". RedBrick/RedBrick.py:315-325 catches that error and continues opening, and :147-150 and :197-202 run backup every 15 seconds after edits. scene.py:109-117 then unconditionally executes "os.replace(name, destination)" at the same checkout-ID path; RedBrick.py:413-415 also clears it after export. Thus the only copy of earlier edits can be lost despite the retention message. Preserve the failed snapshot separately or prevent automatic replacement/deletion until explicitly resolved.
- gemini on re-check: **real: yes, minor**: In RedBrick/RedBrick.py:317-325 and 361-362, if restore_recovery() raises ValueError("Recovery belongs to an older export; backup retained") (RedBrick/RedBrickLib/scene.py:128-133), openCheckout() catches it, keeps the checkout open, and shows the message in self.status. However, if the user subsequently makes new edits to the open task, the 15-second backupTimer calls backupLabels() -> self.checkout.backup() (RedBrick/RedBrick.py:147-150, 197-205), which overwrites self.recovery_path via os.replace (RedBrick/RedBrickLib/scene.py:109-117). Similarly, onExport() and confirmLeaveTask() call clearRecovery() (RedBrick/RedBrick.py:414, 450). This is a minor UX/soundness edge case (an outdated auto-recovery file is retained upon open failure, as stated, until the user chooses to make new edits or export the newer checkout), not a blocking safety issue.

### D2. Recovery directory symlink can redirect backup replacement outside the task
single; category safety; raised by gpt; outcome after cross-examination: **real, minor (3 of 3)**
- **gpt** (blocking, high confidence, quote verified) [`RedBrick/RedBrickLib/scene.py:109`](https://github.com/redbrick-ai/SlicerRedBrick/blob/19fd3a094ea6a7c52d43ba01e2e91ee1035eba66/RedBrick/RedBrickLib/scene.py#L109): The checkout's .slicer-recovery directory is not checked for symlinks. A crafted checkout can point it to another directory, and when the user edits, the timer writes and replaces the checkoutId-derived .npz there. In particular, a checkout using another task's checkoutId and pointing to its recovery directory can overwrite that task's only recovery snapshot, outside the chosen task folder.
  ```
          destination = self.recovery_path
          destination.parent.mkdir(exist_ok=True)
          handle, name = tempfile.mkstemp(dir=destination.parent, suffix=".tmp")
          try:
              with os.fdopen(handle, "wb") as stream:
                  np.savez_compressed(stream, **arrays)
  ```
  Suggestion: Reject symlinked recovery directories and verify containment before creating, replacing, reading, or deleting snapshots; use directory-relative no-follow operations where available to avoid races.
- claude on re-check: **real: yes, minor**: scene.py:109-117: .slicer-recovery is created with mkdir(exist_ok=True) and is not checked for symlinks. _check_checkout (339-363) does not cover it. A crafted checkout could redirect the write. The filename is sha256(checkoutId).npz, so the attacker cannot choose arbitrary target names. The content is the user's own masks. The user must also open an untrusted workspace and edit it. Real hardening gap, but low impact, so not blocking.
- gpt on re-check: **real: yes, blocking**: RedBrick/RedBrickLib/scene.py:58-64 constructs the path under ".slicer-recovery" using only a hash of checkoutId; :109-117 calls "destination.parent.mkdir(exist_ok=True)" and "os.replace(name, destination)" without rejecting a symlinked parent. annotations.py:130-131 and :139-151 accept the checkoutId from the selected task. A crafted checkout whose recovery directory symlinks to another task's recovery directory and reuses its checkoutId can overwrite that task's snapshot after editing, or scene.py:66-67 can unlink it when recovery is declined. This is constrained to the hashed snapshot filename, not arbitrary filenames, but can destroy another task's sole recovery copy. Enforce confinement including symlink-safe file operations.
- gemini on re-check: **real: yes, minor**: In RedBrick/RedBrickLib/scene.py:59-64 and 109-117, self.recovery_path is constructed as self.path.parent / ".slicer-recovery" / "<sha256(checkoutId)>.npz" without checking if .slicer-recovery or the target file is a symlink, unlike local_path() and task_to_scene() in RedBrick/RedBrickLib/annotations.py:55-73 which check resolve(). If a user opens a maliciously crafted checkout directory containing a symlinked .slicer-recovery, backup() writes a <sha256>.npz file into the symlink target directory. Because the filename is a fixed SHA-256 hex digest with .npz extension, it cannot overwrite arbitrary files, making this a minor symlink hardening omission rather than a blocking issue.

### D3. Rating of safety
rating dispute; category safety; raised by claude, gemini, gpt; outcome after cross-examination: **settled by majority: ok (2 of 3)**
Ratings: claude ok, gemini ok, gpt blocking
- claude on re-check: **rating ok**: I read scene.py:1-220 and 335-365, annotations.py:130-175, and the recovery code in RedBrick.py. I found no network access, downloads, eval or pickle (np.load uses allow_pickle=False), or concealed behavior. Writes stay local. The recovery symlink and overwrite issues are minor hardening gaps, not safety blockers.
- gpt on re-check: **rating blocking**: The disputed safety rating is blocking: scene.py:126-132 says "Recovery belongs to an older export; backup retained", but the caught failure in RedBrick.py:322-325 leaves automatic backup active, and scene.py:109-117 replaces that same snapshot. A symlinked recovery directory also permits cross-task snapshot deletion or replacement (scene.py:58-67, 109-117). Both have concrete unintended data-loss paths. I inspected recovery, checkout path validation, export and the widget timer; runtime behavior and external dependencies were not executed.
- gemini on re-check: **rating ok**: Checked RedBrick/RedBrick.py (1-492), RedBrick/RedBrickLib/scene.py (1-527), and RedBrick/RedBrickLib/annotations.py (1-220). The extension operates purely on local files, uses allow_pickle=False in np.load (scene.py:126), validates paths inside images/ and labels/ with resolve() (annotations.py:55-66), and has no network calls, command execution, or unsafe deserialization. The two items raised by gpt (D1 and D2) are minor edge cases, not safety blockers.

### D4. Rating of soundness
rating dispute; category soundness; raised by claude, gemini, gpt; outcome after cross-examination: **settled by the findings: ok (minor, concern, ok)**
Ratings: claude minor, gemini ok, gpt concern
- claude on re-check: **rating minor**: The misleading 'backup retained' message followed by overwrite (scene.py:131-133 with the backup path at 109-117), the unchecked recovery directory symlink, and the swallowed recovery error. RedBrick.py:361 shows it in the status label only. These are ordinary robustness bugs. The restore/backup structure is otherwise careful: atomic replace, staged restore, digest checks.
- gpt on re-check: **rating concern**: RedBrick.py:192-195 schedules change checks after edits, and :212-221 calls "self.checkout.has_unsaved_changes()" on the Qt timer callback. scene.py:365-393 extracts and hashes a full binary mask for every segment on each check, and :70-117 builds and compresses all recovery masks synchronously on the 15-second timer (RedBrick.py:147-150, 197-202). Large or many segmentations can therefore stall the GUI repeatedly, without progress or background work. This is a non-blocking soundness concern, not a measured performance result; I did not run Slicer.
- gemini on re-check: **rating ok**: Checked RedBrick/RedBrick.py (1-492), RedBrick/RedBrickLib/scene.py (1-527), and RedBrick/RedBrickLib/annotations.py (1-220). The module is well-structured, cleans up MRML nodes, timers, event filters, and observers properly in cleanup() and close(), uses atomic file replacements with rollback backups on export (scene.py:501-518), and handles errors cleanly.


## Findings from some reviewers

### Every label edit can hash all masks on the GUI thread
minor; soundness; raised by gpt
- **gpt** (minor, high confidence, quote verified) [`RedBrick/RedBrickLib/scene.py:374`](https://github.com/redbrick-ai/SlicerRedBrick/blob/19fd3a094ea6a7c52d43ba01e2e91ee1035eba66/RedBrick/RedBrickLib/scene.py#L374): Segment modification events schedule has_unsaved_changes(), which constructs and hashes a full reference-grid array for every segment. Large volumes or many segments can cause noticeable pauses after edits; the periodic backup also repeats this work synchronously.
  ```
              for index in range(segmentation.GetNumberOfSegments()):
                  segment_id = segmentation.GetNthSegmentID(index)
                  label = state["labels"].get(segment_id)
                  if label is None:
                      raise ValueError("Unknown segment has not been exported")
                  binary = slicer.util.arrayFromSegmentBinaryLabelmap(
  ```
  Suggestion: Track dirty segments incrementally or debounce and move suitable heavy work off the GUI thread, with progress for long operations.

### Heavy periodic work on the GUI thread
minor; soundness; raised by claude
- **claude** (minor, medium confidence, quote verified, other lines) [`RedBrick/RedBrickLib/scene.py:389`](https://github.com/redbrick-ai/SlicerRedBrick/blob/19fd3a094ea6a7c52d43ba01e2e91ee1035eba66/RedBrick/RedBrickLib/scene.py#L389): Every label change and every 15-second backup computes SHA-256 over all segment masks (`_label_signature`) and may write a compressed npz. `refreshTasks` also rescans the workspace and parses every task.json every 2 seconds. With large volumes or many tasks, the Slicer UI can stall.
  ```
  hashlib.sha256(memoryview(mask).cast("B")).digest(),
  ```
  Suggestion: Debounce the signature computation, make backups cheaper (for example only when a dirty flag is set), and increase the workspace poll interval or use QFileSystemWatcher.

### README development instructions refer to a monorepo path that does not exist in this repository
minor; utility; raised by claude
- **claude** (minor, high confidence, quote verified) [`README.md:27`](https://github.com/redbrick-ai/SlicerRedBrick/blob/19fd3a094ea6a7c52d43ba01e2e91ee1035eba66/README.md#L27): The README tells users to add `/absolute/path/to/redbrick-app/integrations/slicer/RedBrick` as a module path. That path comes from the private monorepo, so it does not match this mirror's layout (`RedBrick/`). It also says the workflow depends on a browser feature enabled via localStorage in an external app. This confuses source users.
  ```
  /absolute/path/to/redbrick-app/integrations/slicer/RedBrick
  ```
  Suggestion: Document the path relative to this repository (the `RedBrick/` folder) and state clearly that a RedBrick account and web app are required.

### Catalog entry tracks the moving branch `main` and no tests are present
info; packaging; raised by claude, gemini
- **claude** (info, medium confidence, quote verified) [`RedBrick/CMakeLists.txt:8`](https://github.com/redbrick-ai/SlicerRedBrick/blob/19fd3a094ea6a7c52d43ba01e2e91ee1035eba66/RedBrick/CMakeLists.txt#L8): scm_revision is `main`, so what gets built can change after review. The repository also has no tests. The release.json records sourceCommit f27294c… from the monorepo, which is not verifiable here.
  ```
  slicerMacroBuildScriptedModule(
    NAME ${MODULE_NAME}
    SCRIPTS ${MODULE_PYTHON_SCRIPTS}
  ```
  Suggestion: Pin scm_revision to a commit hash or tag, and consider adding a ScriptedLoadableModuleTest.
- **gemini** (info, high confidence, quote verified) [`RedBrick/CMakeLists.txt:2`](https://github.com/redbrick-ai/SlicerRedBrick/blob/19fd3a094ea6a7c52d43ba01e2e91ee1035eba66/RedBrick/CMakeLists.txt#L2): `RedBrick/CMakeLists.txt` does not pass `Resources/RedBrick.png` to `slicerMacroBuildScriptedModule` via `RESOURCES`, nor does `RedBrick.py` set `self.parent.icon`. As a result, the module will appear without its custom icon in Slicer's module selector selector/toolbar, even though `Resources/RedBrick.png` is present in the repository and referenced in `EXTENSION_ICONURL`.
  ```
    set(MODULE_PYTHON_SCRIPTS
      ${MODULE_NAME}.py
      RedBrickLib/__init__.py
      RedBrickLib/annotations.py
      RedBrickLib/scene.py
    )
  ```
  Suggestion: If a module icon in Slicer's UI is desired, install the icon as a module resource and set `self.parent.icon = qt.QIcon(...)` in `RedBrick.__init__`.

### No custom module self-tests included in the repository
info; utility; raised by gemini
- **gemini** (info, high confidence, quote verified) [`RedBrick/CMakeLists.txt:8`](https://github.com/redbrick-ai/SlicerRedBrick/blob/19fd3a094ea6a7c52d43ba01e2e91ee1035eba66/RedBrick/CMakeLists.txt#L8): The repository does not include a `ScriptedLoadableModuleTest` or CTest configuration (`WITH_GENERIC_TESTS` is not disabled either, so the generic module test will run, though no custom functional tests are included). According to `RELEASING.md`, the repository is a release mirror of an upstream monorepo, so tests may reside upstream.
  ```
    slicerMacroBuildScriptedModule(
      NAME ${MODULE_NAME}
      SCRIPTS ${MODULE_PYTHON_SCRIPTS}
    )
  ```
  Suggestion: Consider including a basic self-test or sample synthetic task test in the repository to verify checkout loading and export in Slicer's automated dashboard builds.


## Reviewer summaries

### Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`): minor issues
I read all the Python source, the CMake files and the docs. I found no network access, no subprocess or eval, no pip installs and no downloads. Paths from task.json are validated and kept inside images/ and labels/. Export replaces files atomically and rolls back on failure. The license is MIT. Packaging looks correct: every Python file is listed in CMake, and EXTENSION_DEPENDS is "NA" with empty build_dependencies. The remaining concerns are minor: the README still contains stale monorepo paths, the GUI thread runs periodic polling and hashing, there are no tests, and scm_revision is the moving `main` branch. I could not run anything.
Not checked: Behavior inside a running Slicer (nothing was executed); The RedBrick web app that produces the exports, and its release/package.py; That the `main` branch tip matches the commit reviewed; Whether the extension builds on the Slicer 5.13 preview

### Gemini 4 Argon (`google/gemini-4-argon`): no concerns
RedBrick (`19fd3a094ea6a7c52d43ba01e2e91ee1035eba66`) is a clean, well-engineered offline scripted extension for editing local RedBrick `task.json` segmentation checkouts in 3D Slicer. It has no network calls, no external pip dependencies, strict path traversal and symlink protections (`local_path`), safe deserialization (`allow_pickle=False`), atomic file replacement with rollback on export, and thorough cleanup of MRML nodes, VTK observers, and Qt timers. Licensing is MIT, and CMake packaging matches the catalog entry.

🟢 Recommend merge
Not checked: Binary PNG files in Resources/ were not visually inspected beyond file metadata.; External RedBrick web application export/import behavior (outside the scope of this local Slicer extension).

### GPT-6.1 Terra (`openai/gpt-6.1-terra`): needs fixes
The source uses local files and has an MIT license, but recovery snapshots can be overwritten after a failed restore and can be redirected outside the checkout through a directory symlink. Both create concrete paths to loss of saved edits. Catalog source accessibility and the selected revision could not be independently verified. 🔴 Do not merge yet: fix recovery data-loss paths and verify the catalog repository and revision.
Not checked: Could not independently resolve the supplied GitHub repository, moving main revision, or confirm that the provided snapshot is commit 19fd3a094ea6a7c52d43ba01e2e91ee1035eba66.; Could not run Slicer, build the extension, test the RedBrick browser integration, or inspect external CI results.; Binary image contents and external RedBrick application code were not inspected.

