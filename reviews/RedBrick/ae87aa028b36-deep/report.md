# AI review: RedBrick

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/redbrick-ai/SlicerRedBrick.git at commit `ae87aa028b368148588522ef5f8a34644e6a80e4`
- Context: pull request 2469 to the Extensions Index
- Panel: deep (Claude Opus 5.5 (`anthropic/claude-opus-5.5`), GPT-6.2 Astra (`openai/gpt-6.2-astra`), Gemini 4 Neon (`google/gemini-4-neon`), Claude Sonnet 5.5, code only (`anthropic/claude-sonnet-5.5`))
- Reviewed 2026-12-12T20:11:28Z; cost $1.57

## Overall

| Criterion | astra | neon | opus |
|---|---|---|---|
| safety | blocking | ok | minor |
| environment | ok | ok | ok |
| packaging | ok | ok | ok |
| license | ok | ok | ok |
| soundness | minor | minor | minor |
| utility | ok | ok | minor |
| **overall** | needs fixes | minor issues | minor issues |

## What each reviewer says the extension does

- **astra**: RedBrick lets annotators edit exported RedBrick tasks in Slicer's Segment Editor using the project's taxonomy and label identities. It writes masks and task metadata locally; the annotator returns to RedBrick to import, review and submit them.
- **neon**: RedBrick is a local offline 3D Slicer scripted module that lets RedBrick AI annotators open exported segmentation tasks, create or refine labels using Slicer's Segment Editor according to the project taxonomy, and export updated NIfTI masks and task.json locally for re-import into RedBrick. It operates entirely on local files with no network calls, authentication, or extra Python package installs.
- **opus**: RedBrick lets annotators who use the RedBrick AI web platform open a task exported to a local folder in 3D Slicer. They create or refine segmentation labels from the project taxonomy with the Segment Editor, then export the masks and task.json back to the same folder so RedBrick can import them.

## Disagreements (start here)

### D1. Automatic recovery writes can leave the selected checkout through a linked directory
severity dispute; category safety; raised by astra, neon, opus; outcome after cross-examination: **real, minor (3 of 3)**
- **astra** (blocking, high confidence, quote verified) [`RedBrick/RedBrickLib/scene.py:108`](https://github.com/redbrick-ai/SlicerRedBrick/blob/ae87aa028b368148588522ef5f8a34644e6a80e4/RedBrick/RedBrickLib/scene.py#L108): The parent is task/.slicer-recovery (lines 58–64). Unlike labels/, it is never checked for redirection. If a supplied workspace contains a directory link to a writable shared location, the 15-second timer will write the edited masks and label metadata there without a destination prompt. No existing snapshot or guessed filename is needed. If the link targets another task's recovery folder and the checkout IDs match, replace at line 117 or unlink at line 67 also affects that task's backup. The hash constrains the basename, not the directory.
  ```
          arrays["document"] = np.array(json.dumps(document))
          destination = self.recovery_path
          destination.parent.mkdir(exist_ok=True)
          handle, name = tempfile.mkstemp(dir=destination.parent, suffix=".tmp")
  ```
  Suggestion: Enforce task-local containment for all recovery operations, including existence checks, restore and discard. Reject redirected directories and linked snapshot inputs, and perform file operations against the validated directory. Add a test verifying an external sentinel directory remains untouched.
- **neon** (minor, high confidence, quote verified) [`RedBrick/RedBrickLib/scene.py:109`](https://github.com/redbrick-ai/SlicerRedBrick/blob/ae87aa028b368148588522ef5f8a34644e6a80e4/RedBrick/RedBrickLib/scene.py#L109): Unlike `images/`, `labels/`, `task.json`, and `taxonomy.json`, the `.slicer-recovery` directory (and recovery `.npz` target path) is not checked for symlinks or verified to remain inside `self.path.parent`. In a crafted or symlinks-containing workspace where `.slicer-recovery` points to another checkout's recovery directory (or another writable directory) with a matching `checkoutId`, `backup()` can replace a `.npz` file outside the task folder and `clear_recovery()` can unlink it. Because the filename is a fixed SHA-256 hex digest with `.npz` suffix and `np.load` uses `allow_pickle=False`, arbitrary file overwrite is bounded to `<sha256>.npz`, making this a minor local path-confinement hardening issue rather than a blocking exploit.
  ```
          destination = self.recovery_path
          destination.parent.mkdir(exist_ok=True)
          handle, name = tempfile.mkstemp(dir=destination.parent, suffix=".tmp")
  ```
  Suggestion: Verify that `destination.parent` is not a symlink and resolves to `self.path.parent / ".slicer-recovery"`, and that `destination` itself is not a symlink before reading, replacing, or unlinking it.
- **opus** (minor, medium confidence, quote verified) [`RedBrick/RedBrickLib/scene.py:109`](https://github.com/redbrick-ai/SlicerRedBrick/blob/ae87aa028b368148588522ef5f8a34644e6a80e4/RedBrick/RedBrickLib/scene.py#L109): In a crafted task folder, .slicer-recovery could be a symlink to another location. Backups would then be written there, and clear_recovery would unlink a <sha256>.npz file there. The file name comes from a hash of the checkoutId, so the impact is limited to recovery snapshots that share that name.
  ```
          destination = self.recovery_path
          destination.parent.mkdir(exist_ok=True)
          handle, name = tempfile.mkstemp(dir=destination.parent, suffix=".tmp")
  ```
  Suggestion: Before writing or deleting, resolve the recovery folder and require that it is a real folder inside the task folder.
- opus on re-check: **real: yes, minor**: The behavior is real. In scene.py lines 58-64, recovery_path is built as self.path.parent / ".slicer-recovery" / <sha256(checkoutId)>.npz. backup() (lines 109-117) calls mkdir, mkstemp and os.replace on that path, and clear_recovery() (line 67) unlinks it. The code never checks whether .slicer-recovery is a symlink or still inside the task folder. A search of RedBrick for is_symlink and resolve( shows such checks only for workspace folders, task and taxonomy files (annotations.py lines 13-23, 62-72, 140) and for the labels output (scene.py lines 249 and 352). The severity is minor, not blocking. Harm needs a workspace someone crafted with a directory link, which is not ordinary use. The data written is the user's own segmentation masks plus digests, so nothing goes over the network. The only file that can be replaced or deleted is <sha256 of the same checkoutId>.npz, which is a recovery snapshot of this module's own format, not arbitrary user data. Under the calibration, replacing data the module itself created is minor. Recommended fix: refuse a symlinked .slicer-recovery, or check that its resolved path stays inside the task folder.
- astra on re-check: **real: yes, blocking**: RedBrick/RedBrickLib/scene.py:58–67 constructs the path under `.slicer-recovery` and clears it with `self.recovery_path.unlink(missing_ok=True)`. `_check_checkout()` (339–363) checks the manifest, taxonomy and label outputs, not the recovery directory. Lines 109–111 are:
        destination = self.recovery_path
        destination.parent.mkdir(exist_ok=True)
        handle, name = tempfile.mkstemp(dir=destination.parent, suffix=".tmp")
An existing link to a writable directory is followed. Lines 97–108 and 113–117 show that the snapshot contains voxel masks and label metadata, not just a change indicator. A linked parent pointing at a synced or mounted share can therefore place new annotation data there without the user choosing that destination. No filename collision is needed for disclosure. Replacement or deletion, by contrast, affects only the exact hash-named entry; a link at the filename alone does not redirect `os.replace` or `unlink` to its referent.
- neon on re-check: **real: yes, minor**: Verified in RedBrick/RedBrickLib/scene.py:58-68 and 109-120. Unlike task.json, taxonomy.json, images/, and labels/ (validated in RedBrick/RedBrickLib/annotations.py:17,23,55-66,71-73 and scene.py:249,352), recovery_path (scene.py:59-64) does not check whether self.path.parent / '.slicer-recovery' is a symlink or resolves inside the task folder. In backup() (scene.py:109-120), destination.parent.mkdir(exist_ok=True) follows an existing directory symlink, tempfile.mkstemp(dir=destination.parent, suffix='.tmp') writes the compressed masks/metadata there, and os.replace(name, destination) writes <sha256(checkoutId)>.npz in the symlink target (triggered every 15s on unsaved edits by backupTimer in RedBrick/RedBrick.py:156-159,206-213). Likewise clear_recovery() (scene.py:66-68) unlinks <sha256(checkoutId)>.npz in that target directory. However, under the rubric this is minor rather than blocking: it does not occur in ordinary use (requires a crafted task folder containing a pre-existing directory symlink on .slicer-recovery that the user explicitly opens and edits), cannot overwrite or delete arbitrary user files because the basename is strictly a 64-hex SHA-256 digest plus '.npz' (with

### D2. Rating of safety
rating dispute; category safety; raised by astra, neon, opus; outcome after cross-examination: **settled by majority: minor (2 of 3)**
Ratings: astra blocking, neon ok, opus minor
- opus on re-check: **rating minor**: The only disputed safety finding (D1) is a real but minor hardening gap: the recovery folder in scene.py lines 58-67 and 109-117 is not checked for links. There is no concrete path to serious harm in ordinary use, and loading the recovery file uses np.load with allow_pickle=False (line 126). A minor finding supports a minor rating, not blocking. Rating ok would ignore a verified gap.
- astra on re-check: **rating blocking**: The D1 write is part of normal editing once a task with a redirected recovery directory is open. RedBrick/RedBrick.py:156–159:
        self.backupTimer = qt.QTimer()
        self.backupTimer.setInterval(15000)
        self.backupTimer.connect("timeout()", self.backupLabels)
        self.backupTimer.start()
Lines 206–213 call backup for unsaved changes without an export prompt. The prompt at 326–336 concerns restoring or discarding an existing snapshot, not consent to its destination. I rate safety blocking for the concrete conditional disclosure, not for routine replacement of the module's own backups or any claim of deliberate transmission. Confine recovery reads, writes and deletions to a verified checkout-local directory, or use private application storage.
- neon on re-check: **rating minor**: Across the entire codebase (RedBrick/RedBrick.py, RedBrick/RedBrickLib/annotations.py, RedBrick/RedBrickLib/scene.py, CMakeLists.txt, RedBrick/CMakeLists.txt), there are no network calls, telemetry, subprocess/shell executions, dynamic code execution, unsafe deserialization (scene.py:126 uses allow_pickle=False), or pip installs, and path containment is enforced for task.json, taxonomy.json, images/, and labels/ (annotations.py:17-24,55-66,71-73; scene.py:249,352). The only verified safety issue is D1 (missing symlink/containment check on .slicer-recovery in scene.py:59-68,109-120), which is a minor defense-in-depth gap rather than a concrete path to serious harm in ordinary use. Per the rubric ('a minor one supports minor'), the appropriate safety rating is minor.


## Findings all reviewers agree on

### A terminated export can leave new masks paired with old task metadata
minor; soundness; raised by astra, neon, opus
- **astra** (minor, high confidence, quote verified) [`RedBrick/RedBrickLib/scene.py:508`](https://github.com/redbrick-ai/SlicerRedBrick/blob/ae87aa028b368148588522ef5f8a34644e6a80e4/RedBrick/RedBrickLib/scene.py#L508): Each replacement is atomic, but the batch is not. Task JSON is staged last. Process termination after replacing a mask can bypass rollback, leaving a mask with values not present in the old segmentMap; validation can then prevent reopening the task. This concerns the requested output files rather than unrelated files.
  ```
                      if exists:
                          shutil.copyfile(state["output"], backup)
                      backups.append((state["output"], backup if exists else None))
                      os.replace(path, state["output"])
              except Exception:
  ```
  Suggestion: Keep a persistent transaction record and recover incomplete exports on open, or switch a complete staged generation into use in one commit.
- **neon** (minor, high confidence, quote verified) [`RedBrick/RedBrickLib/scene.py:503`](https://github.com/redbrick-ai/SlicerRedBrick/blob/ae87aa028b368148588522ef5f8a34644e6a80e4/RedBrick/RedBrickLib/scene.py#L503): `export()` stages all mask files and `task.json` to temporary files and rolls back on caught Python exceptions, which handles ordinary filesystem errors well. However, because masks are replaced one by one before `task.json` is replaced and rollback backups live in an ephemeral temporary directory, an abrupt crash (power loss or SIGKILL) mid-loop can leave updated masks on disk alongside the old `task.json`. On reopen, `validate_mask()` will reject any newly introduced voxel values not listed in the old `task.json`, preventing the task from opening without manual repair or re-export from RedBrick.
  ```
                  for state, path in staged:
                      backup = self.directory / (
                          str(state["entry"]["seriesIndex"]) + ".backup"
                      )
                      exists = state["output"].exists()
                      if exists:
  ```
  Suggestion: Document this limitation or keep a persistent journal/backup until the final `task.json` replacement completes, and/or fsync the replaced files before cleanup.
- **opus** (minor, medium confidence, quote verified) [`RedBrick/RedBrickLib/scene.py:503`](https://github.com/redbrick-ai/SlicerRedBrick/blob/ae87aa028b368148588522ef5f8a34644e6a80e4/RedBrick/RedBrickLib/scene.py#L503): Masks are replaced with os.replace one by one, and task.json is replaced last. Rollback runs only for exceptions it catches, and the rollback copies live in a temporary scratch folder. If Slicer or the machine dies between replacements, new masks can sit next to the old task.json. Reopening the task can then fail mask validation because the masks contain values the old task.json does not list. The affected files are the module's own export outputs in the task folder.
  ```
                  for state, path in staged:
                      backup = self.directory / (
                          str(state["entry"]["seriesIndex"]) + ".backup"
                      )
                      exists = state["output"].exists()
  ```
  Suggestion: Write a commit marker or journal next to the task folder so the batch can be completed or rolled back on the next open, or keep the previous files until task.json has been replaced.

### Checking dirty state copies and hashes every segment on the GUI thread
minor; soundness; raised by astra, neon, opus
- **astra** (minor, high confidence, quote verified) [`RedBrick/RedBrickLib/scene.py:379`](https://github.com/redbrick-ai/SlicerRedBrick/blob/ae87aa028b368148588522ef5f8a34644e6a80e4/RedBrick/RedBrickLib/scene.py#L379): This runs inside the every-series/every-segment signature loop, which also hashes each full mask at line 389. RedBrick.py:201–211 schedules that work with a zero-delay GUI timer and repeats the check at backup time, even when unchanged. Large multi-label tasks can stall interactive editing.
  ```
                  binary = slicer.util.arrayFromSegmentBinaryLabelmap(
                      node, segment_id, referenceVolumeNode=state["reference"]
                  )
                  mask = np.ascontiguousarray(binary != 0, dtype=np.uint8)
  ```
  Suggestion: Track which segments may have changed, debounce exact comparisons and reuse the computed result for backup instead of rescanning the entire task.
- **neon** (minor, high confidence, quote verified) [`RedBrick/RedBrickLib/scene.py:379`](https://github.com/redbrick-ai/SlicerRedBrick/blob/ae87aa028b368148588522ef5f8a34644e6a80e4/RedBrick/RedBrickLib/scene.py#L379): `onLabelsChanged` starts a 0 ms `QTimer` that calls `updateUnsavedChanges()` -> `has_unsaved_changes()` -> `_label_signature()` on the GUI thread. Every segmentation modification converts every segment in every series to a full reference-grid numpy array and computes its SHA-256 hash. For large 3D volumes or tasks with many segments/series, this can noticeably stall interactive painting or editing on the GUI thread (and `backupLabels` repeats the work every 15 seconds).
  ```
                  binary = slicer.util.arrayFromSegmentBinaryLabelmap(
                      node, segment_id, referenceVolumeNode=state["reference"]
                  )
                  mask = np.ascontiguousarray(binary != 0, dtype=np.uint8)
  ```
  Suggestion: Debounce `labelChangeTimer` (e.g., 250–500 ms instead of 0 ms) or track dirty state via segment modification timestamps/MTime before recomputing full-volume hashes.
- **opus** (minor, high confidence, quote verified) [`RedBrick/RedBrickLib/scene.py:379`](https://github.com/redbrick-ai/SlicerRedBrick/blob/ae87aa028b368148588522ef5f8a34644e6a80e4/RedBrick/RedBrickLib/scene.py#L379): onLabelsChanged starts a zero-delay timer that calls has_unsaved_changes, and that calls _label_signature. This extracts and SHA-256-hashes a full-grid array for every segment in every series. With large volumes or many labels the interface can lag after each stroke. The 15-second backup timer repeats similar work.
  ```
                  binary = slicer.util.arrayFromSegmentBinaryLabelmap(
                      node, segment_id, referenceVolumeNode=state["reference"]
                  )
                  mask = np.ascontiguousarray(binary != 0, dtype=np.uint8)
  ```
  Suggestion: Debounce the check with a longer delay, track only the segments that changed, or use a modified flag.

### Undoing edits back to the saved state can leave a superseded recovery snapshot
minor; soundness; raised by astra, neon, opus
- **astra** (minor, high confidence, quote verified, other lines) [`RedBrick/RedBrick.py:48`](https://github.com/redbrick-ai/SlicerRedBrick/blob/ae87aa028b368148588522ef5f8a34644e6a80e4/RedBrick/RedBrick.py#L48): After a backup, undoing all changes makes the condition false. The saved-state cleanup in scene.py:73–75 is therefore skipped, and confirmLeaveTask also skips cleanup when the task is clean. The next open can offer to recover edits the user already undid.
  ```
          try:
              if self.checkout.has_unsaved_changes():
                  self.checkout.backup()
  ```
  Suggestion: On a verified return to the saved signature, clear the current session's superseded backup, including when the user closes before the next timer tick.
- **neon** (minor, high confidence, quote verified) [`RedBrick/RedBrick.py:206`](https://github.com/redbrick-ai/SlicerRedBrick/blob/ae87aa028b368148588522ef5f8a34644e6a80e4/RedBrick/RedBrick.py#L206): `CheckoutScene.backup()` has logic to delete the recovery snapshot when `signature == self._saved_signature` (lines 73–75 of `scene.py`). However, `RedBrickWidget.backupLabels()` checks `if self.checkout.has_unsaved_changes():` before calling `self.checkout.backup()`, and `confirmLeaveTask()` only calls `clearRecovery()` when `has_unsaved_changes()` is true. If a user makes edits, waits 15 seconds for a recovery snapshot to be written, and then undoes all edits back to the saved state, neither `backupLabels()` nor `confirmLeaveTask()` removes the obsolete `.npz` snapshot, so reopening the task later prompts to recover stale edits.
  ```
      def backupLabels(self):
          if self._cleaned or self._opening or not self.checkout:
              return
          try:
              if self.checkout.has_unsaved_changes():
                  self.checkout.backup()
  ```
  Suggestion: Call `self.checkout.backup()` directly in `backupLabels()` (since `backup()` already checks `_saved_signature` and clears the recovery file) or clear recovery in `updateUnsavedChanges()` / `clearCheckout()` when there are no unsaved changes.
- **opus** (minor, high confidence, quote verified) [`RedBrick/RedBrick.py:206`](https://github.com/redbrick-ai/SlicerRedBrick/blob/ae87aa028b368148588522ef5f8a34644e6a80e4/RedBrick/RedBrick.py#L206): backup() clears the snapshot when the labels match the saved state, but it is called only when there are unsaved changes. If a user reverts to the exported state, the old snapshot stays. Closing the task does not prompt or clear it, so the next time the task opens a pointless recovery is offered.
  ```
      def backupLabels(self):
          if self._cleaned or self._opening or not self.checkout:
              return
          try:
              if self.checkout.has_unsaved_changes():
                  self.checkout.backup()
  ```
  Suggestion: Call backup() or clear_recovery() when the labels match the saved state, or clear the snapshot on a clean close.

### No automated round-trip test or example checkout in the submitted tree
info; utility; raised by astra, neon, opus
- **astra** (info, high confidence, quote verified) [`RedBrick/CMakeLists.txt:8`](https://github.com/redbrick-ai/SlicerRedBrick/blob/ae87aa028b368148588522ef5f8a34644e6a80e4/RedBrick/CMakeLists.txt#L8): The module build registers scripts only and the repository listing contains neither test scripts nor a loadable sample task. The README explains the workflow, but trying the documented end-to-end flow requires RedBrick project access.
  ```
  slicerMacroBuildScriptedModule(
    NAME ${MODULE_NAME}
    SCRIPTS ${MODULE_PYTHON_SCRIPTS}
  )
  ```
  Suggestion: Provide a small synthetic checkout and tests for import/edit/export/reopen, recovery after undo, and refusal of redirected output directories.
- **neon** (info, high confidence, quote verified) [`RedBrick/CMakeLists.txt:8`](https://github.com/redbrick-ai/SlicerRedBrick/blob/ae87aa028b368148588522ef5f8a34644e6a80e4/RedBrick/CMakeLists.txt#L8): The extension does not include automated Slicer module tests (`ScriptedLoadableModuleTest` / `TESTING_PYTHON_SCRIPTS`) or sample synthetic checkout data so users or Slicer's CDash test dashboard can verify the module without an external RedBrick project account.
  ```
  slicerMacroBuildScriptedModule(
    NAME ${MODULE_NAME}
    SCRIPTS ${MODULE_PYTHON_SCRIPTS}
  )
  ```
  Suggestion: Consider adding a `ScriptedLoadableModuleTest` (or unit tests for `annotations.py` and `scene.py`) using a small synthetic NIfTI volume, `task.json`, and `taxonomy.json`.
- **opus** (info, high confidence, quote verified) [`RedBrick/CMakeLists.txt:8`](https://github.com/redbrick-ai/SlicerRedBrick/blob/ae87aa028b368148588522ef5f8a34644e6a80e4/RedBrick/CMakeLists.txt#L8): The repository has no ScriptedLoadableModuleTest and no synthetic checkout, so the module cannot be tested in Slicer without a RedBrick export.
  ```
  slicerMacroBuildScriptedModule(
    NAME ${MODULE_NAME}
    SCRIPTS ${MODULE_PYTHON_SCRIPTS}
  )
  ```
  Suggestion: Add a test that builds a small synthetic task folder and runs the open, edit and export cycle.


## Findings from some reviewers

### Export can turn an unambiguous numeric class into an ambiguous category name
minor; soundness; raised by astra
- **astra** (minor, high confidence, quote verified) [`RedBrick/RedBrickLib/scene.py:480`](https://github.com/redbrick-ai/SlicerRedBrick/blob/ae87aa028b368148588522ef5f8a34644e6a80e4/RedBrick/RedBrickLib/scene.py#L480): annotations.py:85–96 accepts numeric class IDs, but rejects string categories matching multiple segmentation classes. With two classes of the same name under different taxonomy parents, a task distinguished by numeric IDs can open and export successfully, then fail to reopen because export always writes the name.
  ```
                      entry["segmentMap"][str(label["value"])] = {
                          **(old if old.get("id") == label["labelId"] else {}),
                          "id": label["labelId"],
                          "category": obj["category"],
                      }
  ```
  Suggestion: Preserve a valid numeric category on round trip, and serialize an unambiguous identifier for new labels where the format supports it; otherwise reject ambiguous export before replacing files.

### Incomplete path validation for new label files when _hasMask is False
minor; soundness; raised by neon
- **neon** (minor, high confidence, quote verified) [`RedBrick/RedBrickLib/scene.py:247`](https://github.com/redbrick-ai/SlicerRedBrick/blob/ae87aa028b368148588522ef5f8a34644e6a80e4/RedBrick/RedBrickLib/scene.py#L247): When a series has no existing mask (`_hasMask` is False, i.e., a fresh export), `scene.py` constructs `output = self.path.parent / entry["labelFile"]` and checks `output.parent.resolve() != self.path.parent / "labels"`, but does not check `output.is_symlink()` or verify that `output` itself is not a symlink or directory (nor that `entry["labelFile"]` has no `..` traversal in its final component like `labels/sub/..`—though `output.parent.resolve()` catches `labels/sub/..`, a symlink at `labels/0.nii.gz` would still pass). In `export()`, `os.replace(path, state["output"])` safely replaces a symlink rather than following it, and `labels/` is only created by RedBrick, so the practical risk is low, but checking `output.is_symlink()` and using a unified path-validation helper keeps fresh-export validation consistent with `local_path()`. Also note that if `self.path.parent / "labels"` does not yet exist on Windows/macOS where `output.parent.resolve()` resolves symlinks on parent paths, `self.path.parent` is already resolved from `read_checkout`, so comparing against `(self.path.parent / "labels").resolve()` is safer if `labels` is a directory.
  ```
              else:
                  output = self.path.parent / entry["labelFile"]
                  if output.parent.resolve() != self.path.parent / "labels":
                      raise ValueError("Labels must stay inside the task folder")
  ```
  Suggestion: Validate `entry["labelFile"]` with the same path-component checks as `local_path` (single path under `labels/`, ending in `.nii.gz`, no symlinks) even when `_hasMask` is False.

### Missing explicit UTF-8 encoding when reading taxonomy.json and writing task.json
minor; soundness; raised by neon
- **neon** (minor, high confidence, quote verified) [`RedBrick/RedBrickLib/scene.py:22`](https://github.com/redbrick-ai/SlicerRedBrick/blob/ae87aa028b368148588522ef5f8a34644e6a80e4/RedBrick/RedBrickLib/scene.py#L22): `scene.py` (line 22) and `annotations.py` (line 74) read `taxonomy.json` using `Path.read_text()` without specifying `encoding="utf-8"`, and `scene.py` (line 489) writes `task.json` via `os.fdopen(handle, "w")` without `encoding="utf-8"`. On Windows with non-UTF-8 system locale encodings (such as cp1252), UTF-8 characters in taxonomy class names or task metadata can cause `UnicodeDecodeError` when opening a checkout or corrupt/fail when exporting `task.json`. By contrast, `discover_checkouts` in `annotations.py` (line 25) explicitly uses `encoding="utf-8"`.
  ```
          self.taxonomy = json.loads((self.path.parent / "taxonomy.json").read_text())
  ```
  Suggestion: Pass `encoding="utf-8"` to `read_text(encoding="utf-8")` in `scene.py:22` and `annotations.py:74`, and to `os.fdopen(handle, "w", encoding="utf-8")` in `scene.py:489`.

### Taxonomy decoding depends on the host text encoding
minor; soundness; raised by astra, opus
- **astra** (minor, high confidence, quote verified) [`RedBrick/RedBrickLib/annotations.py:74`](https://github.com/redbrick-ai/SlicerRedBrick/blob/ae87aa028b368148588522ef5f8a34644e6a80e4/RedBrick/RedBrickLib/annotations.py#L74): Here and at scene.py:22 the taxonomy is read without encoding="utf-8". On a non-UTF-8 locale, UTF-8 class names can be misdecoded or fail to load, even though task discovery explicitly uses UTF-8. The task writer is less concerning: json.dump defaults to ASCII escaping.
  ```
      taxonomy = json.loads(taxonomy_path.read_text())
  ```
  Suggestion: Decode the taxonomy once as UTF-8 and reuse it; specify UTF-8 for JSON output for consistency.
- **opus** (minor, high confidence, quote verified) [`RedBrick/RedBrickLib/annotations.py:74`](https://github.com/redbrick-ai/SlicerRedBrick/blob/ae87aa028b368148588522ef5f8a34644e6a80e4/RedBrick/RedBrickLib/annotations.py#L74): On Windows with a non-UTF-8 locale, a taxonomy that contains non-ASCII class names can fail to decode or be decoded wrongly. scene.py line 22 has the same problem. discover_checkouts already passes encoding="utf-8".
  ```
      taxonomy = json.loads(taxonomy_path.read_text())
  ```
  Suggestion: Pass encoding="utf-8", or use json.loads(path.read_bytes()).


## Reviewer summaries

### GPT-6.2 Astra (`openai/gpt-6.2-astra`): needs fixes
The source and CMake files support the advertised offline workflow, with no SDK, package installer or upload client. The main admission issue is the recovery directory: a redirected directory can cause automatic writes of segmentation data outside the chosen workspace, even without a filename collision. I confirm the earlier export-interruption and backup-collision scenarios, but not the characterization of an interrupted, user-requested export as a blocking safety defect. The encoding issue affects taxonomy reads; the JSON writer normally emits ASCII escapes. The hashing, stale-recovery and test-coverage observations also hold. 🔴 Do not merge yet: confine recovery reads, writes and deletions to the active checkout.
Not checked: Reviewed the supplied source snapshot identified as ae87aa028b368148588522ef5f8a34644e6a80e4; the remote main ref and its current commit were not independently resolved.; No build, Slicer runtime, filesystem fault injection, browser import, CI results or PR checklist were available to verify dynamically.; Did not inspect PNG pixels, direct-download release archives or the separate monorepo release workflow.

### Gemini 4 Neon (`google/gemini-4-neon`): minor issues
Clean, minimal offline 3D Slicer extension with no network calls, no pip installs, clear MIT licensing, valid CMake packaging, and careful path/digest validation. I confirmed all six earlier-review findings as real, agreeing with the re-check downgrade of the two earlier `blocking` safety items (mid-export crash inconsistency and `.slicer-recovery` symlink check) to `minor` soundness issues rather than safety blocks, and added one minor soundness note on fresh-export `labelFile` validation. No suspicious, concealed, or unsafe behavior was found.

🟢 Recommend merge
Not checked: Runtime execution inside 3D Slicer (could not build, install, or run the module or CMake packaging).; Binary image contents of Resources/RedBrick.png, Resources/editing.png, and Resources/exported.png beyond file presence and sizes.; External RedBrick web application's export/import implementation and private monorepo release scripts.; Remote git branch `main` resolution beyond the provided commit snapshot ae87aa028b368148588522ef5f8a34644e6a80e4.
Questions for the author: Could you confirm whether `encoding="utf-8"` will be added to the remaining `taxonomy.json` reads and `task.json` writes so non-ASCII class/task names work reliably on Windows?; Consider whether adding symlink checks for `.slicer-recovery` and debouncing `labelChangeTimer` would fit your upcoming release.

### Claude Opus 5.5 (`anthropic/claude-opus-5.5`): minor issues
I read every source file at the given commit. The extension does what it says and works only on local files. I found no network calls, subprocess, eval, exec, pickle, obfuscated code, package installs or text aimed at reviewers. np.load uses allow_pickle=False, and checkout paths are checked so they stay inside the task folder. CMake installs all four Python files, EXTENSION_DEPENDS is NA, which matches the empty build_dependencies, and the code is MIT-licensed. The earlier review's leads hold up, but all are minor: export can be interrupted partway, a symlinked recovery folder is not checked, labels are hashed on the GUI thread, two JSON reads lack an explicit encoding, an outdated recovery snapshot can be left behind, and there are no tests. None blocks admission. 🟢 Recommend merge.
Not checked: That scm_revision 'main' currently points to commit ae87aa0; no network access; release.json and the binary PNG resources (the PNGs are referenced only as icon and screenshots); The RedBrick web app's export and import side, and the monorepo release scripts mentioned in RELEASING.md; Whether the extension actually builds or loads on the Slicer factory
Questions for the author: Could export use a journal or commit marker so an interrupted export can be detected and completed or rolled back when the task is reopened?; Would you consider adding a small synthetic task.json and taxonomy.json sample and a self-test?

