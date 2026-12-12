# AI review: MRUSLandmarking

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/koegl/SlicerMRUSLandmarking.git at commit `22c871f6b4011b7426ce5f53d42f9a93791367b5`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-03T22:03:33Z; cost $0.04

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | ok | concern |
| environment | minor | ok | minor |
| packaging | minor | ok | minor |
| license | ok | ok | ok |
| soundness | concern | ok | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: MRUSLandmarking is a 3D Slicer scripted module that provides a workflow UI for placing and inspecting corresponding landmarks across pre-operative MR and intra-operative US volumes (volume switching, MR/US overlay opacity, 3-over-3 layouts, MR/US FOV intersection, landmark curves, and a dedicated AMIGO dataset case loader), aimed at researchers doing image-to-patient/registration landmarking.
- **flash-lite**: MRUSLandmarking is a 3D Slicer extension that provides a specialized user interface and workflow shortcuts for landmarking and correlating MR and ultrasound (US) images.
- **haiku**: MRUSLandmarking is a 3D Slicer scripted extension that provides a GUI for landmarking MR and ultrasound volumes: common field-of-view intersection via segment editor, view switching, keyboard shortcuts, and landmark status tracking. It is aimed at researchers working on MR-US registration and landmark datasets such as RESECT.

## Disagreements (start here)

### D1. "Update landmark curves" deletes every markup curve node in the scene, not just its own
single; category safety; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`MRUSLandmarking/MRUSLandmarking.py:672`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarking.py#L672): Pressing 'Update landmark curves' iterates over all vtkMRMLMarkupsCurveNode nodes in the whole MRML scene and removes them, with no confirmation and no check that they were created by this module. Any curve a user drew manually (e.g. a trajectory or measurement curve) or produced with another extension is destroyed together with its measurements; if the user has not saved the scene the geometry is lost.
  ```
              # delete old curve nodes
              for curve_node in slicer.mrmlScene.GetNodesByClass("vtkMRMLMarkupsCurveNode"):
                  slicer.mrmlScene.RemoveNode(curve_node)
              self.curve_nodes = {}
  ```
  Suggestion: Only remove the curve nodes this module created (track their IDs in self.curve_nodes / set an attribute), or ask the user before removing nodes it does not own.

### D2. Debug button with hardcoded personal developer paths ships in the user UI
severity dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (minor, high confidence, quote verified) [`MRUSLandmarking/MRUSLandmarking.py:799`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarking.py#L799): onMisc1Button (wired to a button labelled 'misc1' in Resources/UI/MRUSLandmarking.ui:416) walks that absolute path, loads every NRRD and writes '/Users/fryderykkogl/Desktop/temp/<name>.nii.gz' (line 815), silently swallowing all errors with a bare except. On any other machine it is dead code, but it is a shipped path-writing routine that targets a folder the user never selected, and it documents the author's local dataset layout. It should not be part of a distributed extension.
  ```
              main_path = "/Users/fryderykkogl/Data/TCIA/3. TCIA cases - images and segmentations/nrrd"
  ```
  Suggestion: Remove onMisc1Button / the 'misc1' and 'misc2' buttons (or move them behind a developer flag) and never write to hardcoded absolute paths.
- **flash-lite** (info, medium confidence, quote verified) [`MRUSLandmarking/MRUSLandmarking.py:797`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarking.py#L797): In MRUSLandmarking/MRUSLandmarking.py, lines 798-800, `onMisc1Button` hardcodes a local macOS user path (`/Users/fryderykkogl/...`), which will fail on any other user's machine. While likely an unfinished development/debug button, clicking it will throw a FileNotFoundError or fail silently depending on permissions.
  ```
      def onMisc1Button(self):
          try:
              main_path = "/Users/fryderykkogl/Data/TCIA/3. TCIA cases - images and segmentations/nrrd"
  ```
  Suggestion: Remove or guard hardcoded absolute developer paths.
- **haiku** (major, high confidence, quote partly verified) [`MRUSLandmarking/MRUSLandmarking.py:799`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarking.py#L799): A visible 'misc1' button (MRUSLandmarking.ui line 416-420) walks a hardcoded personal macOS directory, loads each matching NRRD, and writes NIfTI files to another hardcoded path. On other machines it silently does nothing, or on machines that happen to have these paths, it writes files. The bare 'except: pass' at lines 823-824 hides all per-file failures. No user has asked for this, and it is not documented.
  ```
  main_path = "/Users/fryderykkogl/Data/TCIA/3. TCIA cases - images and segmentations/nrrd"
  ...
  save_path = "/Users/fryderykkogl/Desktop/temp/" + file.split("/")[-1].split(".")[0] + ".nii.gz"
  ```
  Suggestion: Remove onMisc1Button and the misc1 button from MRUSLandmarking.ui, or move it to a developer-only script. Do not ship hardcoded user paths. Replace bare except with specific exceptions and report errors.

### D3. Unbounded while loop in update_circle_node can freeze the Slicer GUI
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote verified) [`MRUSLandmarking/MRUSLandmarkingLib/utils_views.py:133`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarkingLib/utils_views.py#L133): The loop terminates only if the currently displayed background (or foreground) volume ID appears in the VolumeCircle built from the input selectors. As soon as a view shows a volume that is not one of the selected ones (e.g. the 3-over-3 bottom row was filled from another layout, a linked composite node still points at an old volume, or a volume was deleted/replaced), the condition can never become true and the loop spins forever on the GUI thread. In practice Slicer hangs and the user must kill it, losing unsaved work. The shortcuts a/s and the landmark jumping (z/x) all reach this function.
  ```
      if direction == "forward":
          while widget.nodes_circle.current_volume_node.volume_id != widget.compositeNode.GetBackgroundVolumeID():
              widget.nodes_circle.get_next_node()
  ```
  Suggestion: Bound the traversal by VolumeCircle.current_length (or compare against a set of known IDs) and raise a clear error instead of looping.

### D4. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D5. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern


## Findings from some reviewers

### Catalog entry tracks branch 'main' rather than a pinned revision
minor; packaging; raised by haiku; **quote not found in source**
- **haiku** (minor, medium confidence, quote file not found) [`MRUSLandmarking.json`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking.json): The catalog entry points at a moving branch, so the built artifact can change without a catalog update, and the exact reviewed source is not fixed. The review metadata given says commit 22c871f6, which the entry does not record.
  ```
  "scm_revision": "main",
  ```
  Suggestion: Pin scm_revision to a reviewed commit hash or release tag, per the index practice for reproducible builds.

### Compiled __pycache__ artifacts are committed to the repository
minor; packaging; raised by deepseek, haiku; **quote not found in source**
- **deepseek** (minor, high confidence, quote no quote) [`MRUSLandmarking/MRUSLandmarkingLib/__pycache__/utils.cpython-39.pyc:1`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarkingLib/__pycache__/utils.cpython-39.pyc#L1): MRUSLandmarking/MRUSLandmarkingLib/__pycache__/ contains four .cpython-39.pyc files that ship with the source checkout; .gitignore (lines 9-18) only ignores MRUSLandmarking/__pycache__/ and Resources/__pycache__/, not MRUSLandmarkingLib/__pycache__/. These are stale byte-code of the author's Python 3.9 and must not be distributed; the PSD/PNG material under misc/ (~3 MB) is also repository weight rather than deliverables.
  Suggestion: Remove the __pycache__ directory from the repository and ignore '**/__pycache__/' in .gitignore.
- **haiku** (minor, medium confidence, quote file not found) [`MRUSLandmarking/MRUSLandmarkingLib/__pycache__/`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarkingLib/__pycache__/): The .gitignore lists __pycache__ paths, yet the source tree includes four cached bytecode files. These are generated artifacts that are platform and Python-version specific, and they add noise to the source of record.
  ```
  MRUSLandmarking/MRUSLandmarkingLib/__pycache__/  (4 files)
  ```
  Suggestion: Remove the __pycache__ directory from version control and rely on .gitignore.

### Global module-level reload and main-window shortcuts
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`MRUSLandmarking/MRUSLandmarking.py:16`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarking.py#L16): The reloads run on every import of the module file. The widget also creates single-letter QShortcuts ('a', 's', 'd', 'q', 'w', 'x', 'z', '1'-'3') on the main window (lines 433-443), which fire globally whenever the main window has focus, even outside this module. This is a side effect for users who never open the module, and could interfere with other extensions' key handling.
  ```
  importlib.reload(MRUSLandmarkingLib.utils)
  importlib.reload(MRUSLandmarkingLib.utils_landmarks)
  importlib.reload(MRUSLandmarkingLib.utils_views)
  ```
  Suggestion: Scope the shortcuts to the module's widget (or activate them only on enter and remove them on exit), and drop the module-level reloads in favor of standard Slicer reload handling.

### Hardcoded dependency on a color node named "Iron"
minor; soundness; raised by flash-lite
- **flash-lite** (minor, high confidence, quote partly verified) [`MRUSLandmarking/MRUSLandmarkingLib/utils.py:6`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarkingLib/utils.py#L6): In MRUSLandmarking/MRUSLandmarkingLib/utils.py, lines 6-15, `markup_curve_adjustment` assumes that a color table or node named "Iron" exists in the MRML scene. If "Iron" is not present in the scene, `getFirstNodeByName("Iron")` returns `None`, causing `iron.GetID()` to throw an AttributeError and crashing the "Update landmark curves" feature.
  ```
  iron = slicer.util.getFirstNodeByName("Iron")
      dispNode.SetAndObserveColorNodeID(iron.GetID())
  ```
  Suggestion: Check if `iron` is None before accessing `.GetID()`, or fall back to a standard color node (e.g. `slicer.vtkMRMLColorTableNode.Grey` or similar).

### Opening the module silently changes slice-view linking for the whole application
minor; environment; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`MRUSLandmarking/MRUSLandmarkingLib/utils_views.py:193`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarkingLib/utils_views.py#L193): link_views() is called from MRUSLandmarkingWidget.__init__ (MRUSLandmarking.py:70) and sets LinkedControl(True) on every existing slice composite node and on the scene default node, so all future scenes created in this Slicer session are linked. This state persists after the user leaves the module and changes the behaviour of other modules and layouts without informing the user.
  ```
      sliceCompositeNodes = slicer.util.getNodesByClass("vtkMRMLSliceCompositeNode")
      defaultSliceCompositeNode = slicer.mrmlScene.GetDefaultNodeByClass("vtkMRMLSliceCompositeNode")
  ```
  Suggestion: Do the linking inside enter()/setup() only for the views the module uses, remember the previous state, and restore it in exit()/cleanup().

### README keyboard shortcuts do not match the implemented bindings
minor; soundness; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`README.md:54`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/README.md#L54): The code binds 'z' and 'x' for landmark jumping (MRUSLandmarking.py:428-431) and 'a'/'s' for volume switching, while the README documents 'y'/'x' and even lists '2' twice for forward/backward opacity. Users following the documentation will not find the documented behaviour.
  ```
  4. **y** - move forwards through the created landmarks (the landmark list hast to be named 'F')
  5. **x** - move backwards through the created landmars
  ```
  Suggestion: Regenerate the shortcut sections of README.md from the actual key bindings.
- **haiku** (minor, high confidence, quote verified) [`README.md:54`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/README.md#L54): The code binds 'z' to backward landmark jumps and 'x' to forward jumps (MRUSLandmarking.py lines 428-431), and 's'/'a' for volume switching, with 'w' decrementing opacity. The README says 'y' and 'x' and lists '2' twice. Users following the documentation get wrong behavior.
  ```
  4. **y** - move forwards through the created landmarks (the landmark list hast to be named 'F')
  5. **x** - move backwards through the created landmars
  ```
  Suggestion: Update the README shortcut list to match the __create_shortcuts bindings.

### Registered test does not test anything
minor; utility; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified, other lines) [`MRUSLandmarking/MRUSLandmarking.py:127`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarking.py#L127): MRUSLandmarking/CMakeLists.txt:31 registers this class as a ctest, but logic.process(None, None) returns immediately because of the early 'if volumes is None and current_views is None: return'. The CI test therefore always passes regardless of regressions, and Testing/Python/CMakeLists.txt has the real test commented out, so users get an untested extension.
  ```
          logic = MRUSLandmarkingLogic()
  
          logic.process(None, None)
  ```
  Suggestion: Add a test that creates synthetic scalar volumes, runs the intersection/landmark logic and asserts node/curve outcomes, or drop the misleading test registration.
- **haiku** (minor, high confidence, quote verified, other lines) [`MRUSLandmarking/MRUSLandmarking.py:127`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarking.py#L127): logic.process(None, None) returns immediately (lines 981-982), so the test verifies nothing. Testing/Python/CMakeLists.txt has the real test commented out. The module has no meaningful automated tests for the intersection, landmark, or view logic.
  ```
  logic = MRUSLandmarkingLogic()
  
          logic.process(None, None)
  
          self.delayDisplay('Test passed')
  ```
  Suggestion: Add tests with sample data for the intersection and landmark-status functions, and enable them in CMake.

### Selected-volume list grows on each reset click
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified, other lines) [`MRUSLandmarking/MRUSLandmarking.py:290`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarking.py#L290): onResetViewsButton appends the selected volume IDs to self.volumes_ids without clearing it, so repeated clicks duplicate entries. This breaks the index-based background/foreground logic (volumes_ids[-1], volumes_ids[-2]) and can select the wrong volumes. The same pattern is used in updateParameterNodeFromGUI, which rebuilds the list.
  ```
  for selector in self.input_selectors:
                    if selector.currentNode():
                        self.volumes_ids.append(selector.currentNode().GetID())
  ```
  Suggestion: Rebuild the list from scratch (self.volumes_ids = [...]) instead of appending.

### Single-letter shortcuts installed on the main window are never removed and are duplicated on each module-open
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`MRUSLandmarking/MRUSLandmarking.py:440`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarking.py#L440): The QShortcut objects are parented to the Slicer main window and only the (key, callback) tuples are stored, so they cannot be disabled or destroyed; they fire while any module is active, and each module re-open creates another set of the same shortcuts. Keys such as 'a', 's', 'd', 'x', 'z' therefore interfere with other modules and with typing in text fields.
  ```
          for (shortcutKey, callback) in self.shortcuts:
              shortcut = qt.QShortcut(slicer.util.mainWindow())
              shortcut.setKey(qt.QKeySequence(shortcutKey))
              shortcut.connect('activated()', callback)
  ```
  Suggestion: Keep the QShortcut objects, enable them only in enter() and disable/delete them in exit()/cleanup(), and use modifier-based key sequences.

### Top-level sort key in sort_landmarks is effectively constant
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`MRUSLandmarking/MRUSLandmarkingLib/utils_landmarks.py:46`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarkingLib/utils_landmarks.py#L46): x[0] is the label and x[0][0] is only its first character, so for labels like 'L1 US1' the key is always the empty string and the sort is a no-op. The subsequent grouping then keeps landmark numbers in first-occurrence order, so the 'sorted' markup list can come out in a wrong landmark order (e.g. L1, L10, L2) while the function's name and UI button promise ordering.
  ```
      sort_list = sorted(sort_list, key=lambda x: x[0][0].split(' ')[0][1:])
  ```
  Suggestion: Sort on the numeric landmark index parsed from the label (x[0].split(' ')[0]) and add a guard for labels that do not match the documented L{idx} scheme.

### Research-only terms and no clinical-use disclaimer in the module documentation
info; license; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`License.txt:147`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/License.txt#L147): The bundled license correctly limits the extension to research use, but README.md and the module help text never mention this, so a user could adopt the landmarking workflow intra-operatively (it explicitly loads intra-operative MR/US data) without seeing the research-only warning.
  ```
    4. The Software has been designed for research purposes only and has
       not been reviewed or approved by the Food and Drug Administration
       or by any other agency. YOU ACKNOWLEDGE AND AGREE THAT CLINICAL
       APPLICATIONS ARE NEITHER RECOMMENDED NOR ADVISED.
  ```
  Suggestion: State the research-only restriction in README.md and in the module helpText/acknowledgementText.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Readable, self-contained Python module (no network, no pip installs) with a valid Slicer BSD license and a catalog entry whose dependencies match. Main problems are robustness/data-safety, not malice: "Update landmark curves" silently deletes every markup curve node in the scene, and the volume-switching helper can spin in an unguarded while loop and freeze the GUI. There are also developer leftovers: a button hardcoded to the author's home directory paths, a no-op test, and a dead top-level sort key. Overall: needs fixes (all major issues are ordinary correctness/data-loss bugs, no blocking security or licensing problem found).
Not checked: I could not run Slicer or the extension, so the crash/hang paths (unbounded while loop in update_circle_node, segment-editor effect calls in MRUSLandmarkingLogic.process) are reasoned from the code, not reproduced.; The binary/PSD screenshot material under misc/ (GUIpreview.psd and the PNGs) was not opened or inspected for embedded content.; The sample dataset zip linked from README.md (GitHub releases 'SampleData') was not downloaded, so its licensing/provenance and contents are unverified.; I did not resolve the git revision 22c871f6b4011b7426ce5f53d42f9a93791367b5 or the moving 'main' branch against the live repository; the catalog entry selects scm_revision 'main', so an approval would not pin the reviewed commit.; No build or ctest run was performed (no shell), so build success and module loading from the packaged extension were not verified.
Questions for the author: 'Update landmark curves' removes every vtkMRMLMarkupsCurveNode in the scene. Can it be restricted to the curves the module itself created (or confirmed with the user)?; Can the volume-circle traversal in utils_views.update_circle_node be bounded so a background/foreground volume outside the selection cannot hang Slicer?; Are the 'misc1'/'misc2' buttons intended for release? onMisc1Button contains the absolute path of your own machine and writes files to a hardcoded Desktop folder.; Would you consider pinning the catalog entry to a commit instead of the moving 'main' branch, and removing the committed __pycache__/*.pyc files?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
MRUSLandmarking is a well-structured 3D Slicer extension offering specialized tools for landmarking, viewing, and aligning MR and ultrasound images. All core files, CMake integration, UI logic, and license terms were inspected. The extension adheres to Slicer conventions, contains no security concerns or environment side-effects, and is ready for integration into the extensions catalog.
Not checked: Full execution of Qt UI widgets in Slicer runtime environment.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
No malicious behavior or network access found in the Python code I read. The main problem is developer debug code shipped in the UI: a visible "misc1" button that walks a hardcoded personal macOS path (/Users/fryderykkogl/...), loads every matching NRRD, and writes NIfTI files to another hardcoded personal path, with a bare except swallowing errors. Also: committed __pycache__ files, a branch ref ("main") instead of a pinned revision, no tests, and a README shortcut list that doesn't match the code. I could not run anything or read the 3 MB .psd. Recommend fixing before listing.
Not checked: The 3 MB misc/GUIpreview.psd and other binary assets (icon.psd, sample images) were not inspected.; The live scm_url/scm_revision 22c871f6 was not fetched, so I could not confirm the reviewed commit matches the files shown.; Full contents of MRUSLandmarking.ui beyond lines 405-430 were not read, and the icon PNG was not decoded.; Ultrasound/MRI-specific behavior was not run, since the review could not execute Slicer or any code.; The rest of the Lib logic was reviewed only by reading it, with no runtime testing.

