# AI review: MRUSLandmarking

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/koegl/SlicerMRUSLandmarking.git at commit `22c871f6b4011b7426ce5f53d42f9a93791367b5`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2027-01-02T01:51:55Z; cost $0.06

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | ok | minor |
| environment | minor | ok | ok |
| packaging | minor | minor | minor |
| license | ok | ok | minor |
| soundness | minor | ok | concern |
| utility | minor | ok | concern |
| **overall** | needs fixes | minor issues | needs fixes |

## What each reviewer says the extension does

- **deepseek**: MRUSLandmarking is a Slicer scripted module that gives a workflow UI for placing and inspecting corresponding landmarks across pre-operative MR, intra-operative US/MR volumes, with volume switching shortcuts, a 3-over-3 view, US field-of-view intersection, and landmark curves. It targets researchers doing MR/US registration and landmark annotation (AMIGO/RESECT-style datasets).
- **flash-lite**: MRUSLandmarking is a Slicer extension that provides a user interface focused on landmarking MR and US images.
- **haiku**: MRUSLandmarking is a 3D Slicer scripted module that provides a UI for placing and reviewing landmarks on paired MR and ultrasound volumes. It builds a US field-of-view intersection, offers multi-view and keyboard-driven volume switching, and loads RESECT-style case folders. It is aimed at researchers working on MR-US registration.

## Automatic checks (no AI; no vote removes these)

- **defect**: Compiled Python bytecode committed, [`MRUSLandmarking/MRUSLandmarkingLib/__pycache__/__init__.cpython-39.pyc`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarkingLib/__pycache__/__init__.cpython-39.pyc)
- **defect**: Compiled Python bytecode committed, [`MRUSLandmarking/MRUSLandmarkingLib/__pycache__/utils.cpython-39.pyc`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarkingLib/__pycache__/utils.cpython-39.pyc)
- **defect**: Compiled Python bytecode committed, [`MRUSLandmarking/MRUSLandmarkingLib/__pycache__/utils_landmarks.cpython-39.pyc`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarkingLib/__pycache__/utils_landmarks.cpython-39.pyc)
- **defect**: Compiled Python bytecode committed, [`MRUSLandmarking/MRUSLandmarkingLib/__pycache__/utils_views.cpython-39.pyc`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarkingLib/__pycache__/utils_views.cpython-39.pyc)

## Disagreements (start here)

### D1. "Update landmark curves" deletes every curve markup node in the scene, including user-created ones
single; category safety; raised by deepseek; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`MRUSLandmarking/MRUSLandmarking.py:672`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarking.py#L672): onUpdateFlow removes all vtkMRMLMarkupsCurveNode instances in the scene, not just the ones this module created (self.curve_nodes is reset right after, so the module does not even track its own). A user who has drawn curve markups with the Markups module (e.g. a trajectory or a manually drawn path) and then clicks 'Update landmark curves' loses that work with no confirmation and no undo. The module's own README describes the button as merely updating curves joining corresponding landmarks.
  ```
              # delete old curve nodes
              for curve_node in slicer.mrmlScene.GetNodesByClass("vtkMRMLMarkupsCurveNode"):
                  slicer.mrmlScene.RemoveNode(curve_node)
              self.curve_nodes = {}
  ```
  Suggestion: Only remove the curve nodes this module created (keep their IDs in self.curve_nodes and remove those), or ask for confirmation before clearing all curve nodes.
- haiku on re-check: **rating concern**: Verified at MRUSLandmarking/MRUSLandmarking.py:672-675. onUpdateFlow calls slicer.mrmlScene.GetNodesByClass("vtkMRMLMarkupsCurveNode") and removes every curve node in the scene, not only the ones the module created. Line 675 then resets self.curve_nodes, so the module does not track or remove only its own nodes. The button has no confirmation step, so user-drawn curve markups are lost without warning. I rate this major (a data-loss soundness bug) rather than blocking. The harm is limited to in-session scene markup nodes, not files, and there is no malicious intent. The rubric's 'deleting the user's data' blocking case is about files or data the module did not create, and this is arguably that, so a reviewer could reasonably argue for blocking. I did not find evidence of a malicious or exfiltration path.
- flash-lite on re-check: **real: yes, major**: Lines 673-674 in MRUSLandmarking/MRUSLandmarking.py iterate over all vtkMRMLMarkupsCurveNode in slicer.mrmlScene and remove every single one of them, without checking if they belong to the module or prompting the user.
- deepseek on re-check: **real: yes, major**: MRUSLandmarking/MRUSLandmarking.py:672-675 is exactly as quoted: the handler removes every node of class vtkMRMLMarkupsCurveNode in the whole scene ('for curve_node in slicer.mrmlScene.GetNodesByClass("vtkMRMLMarkupsCurveNode"): / slicer.mrmlScene.RemoveNode(curve_node)') and then resets self.curve_nodes = {}, so it neither filters by ownership nor keeps any record. Any curve markups the user created in the Markups module are destroyed without confirmation, while the UI label (Resources/UI/MRUSLandmarking.ui:280-282 'Update landmark curves') and README.md:42-44 promise only that 'pressing this button updates curves that join corresponding landmarks'. I keep this at major rather than blocking: the affected data is in-scene markup nodes (not files on disk), only one node class is touched (fiducial lists survive), and the loss requires the user to press the button. It is still an unexpected, undocumented destruction of data the module did not create, so it drives the safety rating to concern.

### D2. Developer-specific bulk load/export routine shipped as a UI button with hardcoded macOS paths
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **real, minor (3 of 3)**
- **deepseek** (minor, high confidence, quote verified) [`MRUSLandmarking/MRUSLandmarking.py:799`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarking.py#L799): onMisc1Button (exposed as the 'misc1' button in the UI) walks a hardcoded path on the author's machine and writes .nii.gz files into '/Users/fryderykkogl/Desktop/temp/'. On other users' machines the walk finds nothing, so it is dead code rather than a data-loss path, but it is unreviewable debug code shipped to users and the inner 'except: pass' silently swallows every error.
  ```
              main_path = "/Users/fryderykkogl/Data/TCIA/3. TCIA cases - images and segmentations/nrrd"
  ```
  Suggestion: Remove onMisc1Button/onMisc2Button and their UI buttons, or replace the hardcoded paths with a user-selected directory.
- **haiku** (major, high confidence, quote partly verified) [`MRUSLandmarking/MRUSLandmarking.py:799`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarking.py#L799): The misc1Button handler walks an author-only directory, loads every matching .nrrd, and saves converted .nii.gz files to a hardcoded Desktop path. On other machines the walk finds nothing, so the impact is limited. Any user whose filesystem contains that path would have files written there. Bare except/pass hides all failures, and the routine has no user-visible purpose. This is leftover debugging code and should not ship.
  ```
  main_path = "/Users/fryderykkogl/Data/TCIA/3. TCIA cases - images and segmentations/nrrd"
   save_path = "/Users/fryderykkogl/Desktop/temp/" + file.split("/")[-1].split(".")[0] + ".nii.gz"
   except:
   pass
  ```
  Suggestion: Remove onMisc1Button and its UI button, or make it take a user-selected path and report errors instead of swallowing them.
- haiku on re-check: **rating minor**: Verified at MRUSLandmarking/MRUSLandmarking.py:797-824. The hardcoded path at line 799 ('/Users/fryderykkogl/Data/TCIA/...') is walked with os.walk, and .nrrd files are loaded and saved as .nii.gz to '/Users/fryderykkogl/Desktop/temp/' (lines 815-818). The inner 'except:' / 'pass' at lines 823-824 swallows every error. On other machines the walk yields nothing, so there is no data loss, and the impact is limited to unreviewable debug code that can write only to a fixed path. It is not a data-destruction path, so I would not rate it major. It should be removed before release. Haiku's 'major' is overstated. Deepseek's 'minor' is the closer rating.
- flash-lite on re-check: **real: yes, major**: Lines 799 and 815 in MRUSLandmarking/MRUSLandmarking.py contain hardcoded absolute paths (/Users/fryderykkogl/...) pointing to the author's local desktop and data directory, and lines 823-824 use a bare except: pass.
- deepseek on re-check: **real: yes, minor**: MRUSLandmarking/MRUSLandmarking.py:797-827 confirms deepseek's reading: onMisc1Button uses the hardcoded author path 'main_path = "/Users/fryderykkogl/Data/TCIA/3. TCIA cases - images and segmentations/nrrd"', writes to "save_path = "/Users/fryderykkogl/Desktop/temp/" + ...", and swallows everything with a bare 'except: pass' (lines 823-824). It is wired to a UI button labelled 'misc1' (Resources/UI/MRUSLandmarking.ui:416-418). On any other machine os.walk finds nothing and saveNode would fail into the bare except, so there is no realistic path to another user's data being written or overwritten; the concrete defect is unreviewable, purposeless debug code shipped in the GUI (plus silent error swallowing). That is minor, not major, under the rubric.

### D3. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, concern, concern)**
Ratings: deepseek concern, flash-lite ok, haiku minor
- haiku on re-check: **rating concern**: Safety rating: the checked code shows no network transmission, no remote code download, and no dependency installation. The real safety issues are D1 (removal of user scene nodes without confirmation) and D2 (hardcoded developer paths and a bare except that writes to a fixed Desktop folder). I did not find a blocking path to harm and did not find evidence of malicious behavior. Based on the verified D1 deletion behavior I rate safety 'concern', which sits between deepseek's 'concern' and haiku's 'minor' and is closer to deepseek. Flash-lite's 'ok' does not account for D1. I did not fully inspect the rest of the file (lines 831 to 1115), the UI setup, or any network code, so this is limited to what I read.
- flash-lite on re-check: **rating concern**: Unconditional deletion of all curve nodes in the scene regardless of origin represents a significant safety/data-loss risk for user work in Slicer.
- deepseek on re-check: **rating concern**: On safety I inspected imports (MRUSLandmarking/MRUSLandmarking.py:1-18: numpy, logging, vtk, qt, slicer, SegmentEditorEffects, functools, importlib, os) and searched the whole package for pip_install/requests/urllib/subprocess/eval/exec/pickle/torch with no hits, so there is no network, download, install or deserialization behavior. The concrete safety defect is the scene-wide deletion of user curves at MRUSLandmarking.py:672-675 (major), plus the dead hardcoded-path routine at 799/815 (minor). A major finding in this category supports 'concern'; I disagree with 'ok' (there is a real, user-triggerable deletion of data the module did not create) and with 'minor' (the deletion is not limited to the module's own outputs).

### D4. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, concern, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern
- haiku on re-check: **rating concern**: Soundness is weakened by verified issues. onUpdateFlow (MRUSLandmarking.py:668-713) deletes all curve nodes scene-wide, including user data (D1). The onMisc1Button bare 'except: pass' (lines 823-824) hides failures silently, which conflicts with the rubric's requirement that errors be reported to the user. Debug code (lines 797-824) remains in the shipped module. Deepseek's 'minor' understates the scene-wide deletion, and flash-lite's 'ok' does not account for it. Haiku's 'concern' matches my reading. I did not run the code, so index or runtime behavior in onUpdateFlow (e.g. max_len indexing into fiducial_nodes) is not verified.
- flash-lite on re-check: **rating concern**: Hardcoded developer paths, dead code, silent exception swallowing, and destructive scene-wide node deletion indicate major soundness and robustness issues.
- deepseek on re-check: **rating concern**: Soundness defects I verified in MRUSLandmarking/MRUSLandmarking.py: the update handler destroys all curve nodes and re-creates its own dict each call (672-682), so the module does not track its own outputs; onMisc1Button (797-827) is hardcoded author-only code with 'except: pass'; onLoadCaseButton hardcodes a fixed dataset layout and range ('if case_number < 1 or case_number > 114:' line 856) and reads 'os.listdir(data_folder_path)' (874) which throws for any missing folder; MRUSLandmarkingLib/utils_landmarks.py:178-183 relies on bare asserts whose messages surface only via generic errorDisplay. Heavy segment-editor work runs on the GUI thread in MRUSLandmarkingLogic.process (1016-1058). These plus the D1 data loss justify 'concern' rather than darkseek's 'minor' or flash-lite's 'ok'.

### D5. Rating of utility
rating dispute; category utility; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: minor (minor, minor, minor)**
Ratings: deepseek minor, flash-lite ok, haiku concern
- haiku on re-check: **rating minor**: Utility: the verified issues are that the shipped UI includes a developer-only 'misc1' routine (MRUSLandmarking.py:187 connects misc1Button, and lines 797-824 hardcode the author's paths) and a scene-wide curve deletion (lines 672-675). Both reduce usability, but the module's core landmark features are not shown to be broken. The Testing/Python folder contains one file, which suggests limited automated tests. I did not read the README or the docs, so I cannot verify the documentation or tutorial coverage that deepseek cites. I rate utility 'minor', which is closer to deepseek than to haiku's 'concern'. Flash-lite's 'ok' is too generous given the leftover debug code.
- flash-lite on re-check: **rating minor**: 
- deepseek on re-check: **rating minor**: Utility is reasonable but incomplete: README.md:1-63 documents the workflow section by section (fields of view, view controls, landmarks, keyboard shortcuts) and points to RESECT-derived sample data (README.md:6-7), and the UI carries usage hints (Resources/UI/MRUSLandmarking.ui:300-302 naming scheme, 341-355 landmark inspection). Against that, there is no clinical-use disclaimer anywhere in README.md despite the module targeting intraoperative MR/US landmarking, no model/AI component to validate, and the shipped GUI still contains unexplained 'misc1'/'misc2' buttons (MRUSLandmarking.ui:416-425). I did not verify test coverage or maintenance activity, so I rate 'minor' rather than haiku's 'concern'.


## Findings all reviewers agree on

### Compiled Python bytecode committed to the repository
minor; packaging; raised by deepseek, flash-lite, haiku; **quote not found in source**
- **deepseek** (minor, high confidence, quote quote not found) [`MRUSLandmarking/MRUSLandmarkingLib/__pycache__/utils.cpython-39.pyc:1`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarkingLib/__pycache__/utils.cpython-39.pyc#L1): Four .pyc files (__init__, utils, utils_landmarks, utils_views, cpython-39) are committed although .gitignore lists /__pycache__/. They are not installed by CMake (only the .py files are in MODULE_PYTHON_SCRIPTS), so they do not affect runtime, but they are unreviewable binaries that could diverge from the sources and should not be in the repository.
  ```
  MRUSLandmarking/MRUSLandmarkingLib/__pycache__/utils.cpython-39.pyc
  ```
  Suggestion: Delete the __pycache__ directory from the repository and extend .gitignore to cover MRUSLandmarking/MRUSLandmarkingLib/__pycache__/.
- **flash-lite** (minor, high confidence, quote quote not found) [`MRUSLandmarking/MRUSLandmarkingLib/__pycache__/__init__.cpython-39.pyc:1`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarkingLib/__pycache__/__init__.cpython-39.pyc#L1): Compiled Python bytecode files under `__pycache__` were committed to the repository, which is unnecessary and bloats packaging.
  ```
  MRUSLandmarking/MRUSLandmarkingLib/__pycache__/__init__.cpython-39.pyc
  ```
  Suggestion: Remove compiled `__pycache__` files from version control and add `__pycache__/` to `.gitignore`.
- **haiku** (info, high confidence, quote no quote) [`MRUSLandmarking/MRUSLandmarkingLib/__pycache__/utils.cpython-39.pyc`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarkingLib/__pycache__/utils.cpython-39.pyc): Four cpython-39 .pyc files are committed. This looks like an accidental commit of local build output rather than deliberate content. It is harmless in practice because Python validates .pyc files against source mtimes, but it adds clutter and can go stale. .gitignore exists and should cover __pycache__.
  Suggestion: Delete the __pycache__ directory from the repository and confirm .gitignore covers it.


## Findings from some reviewers

### Global QShortcuts on main window are never removed and can fire while typing
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`MRUSLandmarking/MRUSLandmarking.py:440`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarking.py#L440): Single-letter and digit shortcuts (a, s, d, q, w, x, z, 1, 2, 3) are attached to the whole main window with default context. They are not removed in cleanup(), so they remain after the module is closed and may interfere with text entry elsewhere in Slicer.
  ```
  for (shortcutKey, callback) in self.shortcuts:
   shortcut = qt.QShortcut(slicer.util.mainWindow())
   shortcut.setKey(qt.QKeySequence(shortcutKey))
   shortcut.connect('activated()', callback)
  ```
  Suggestion: Store the QShortcut objects, disable or delete them in cleanup(), and consider restricting their context or enabling them only while the module is shown.

### IndexError when fewer than two volumes are selected
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`MRUSLandmarking/MRUSLandmarkingLib/utils_views.py:120`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarkingLib/utils_views.py#L120): initialise_views() is called from change_view() and onView3o3Button() and indexes volumes_ids[1] unconditionally; with exactly one volume selected (the UI allows selecting a single volume) this raises IndexError, which is caught and shown as a generic 'Could not change view' error. onResetViewsButton has the same pattern with volumes_ids[-2].
  ```
          if current_background_id not in widget.volumes_ids and current_foreground_id not in widget.volumes_ids:
              update = True
  
          if update is True:
              widget.compositeNode.SetBackgroundVolumeID(widget.volumes_ids[1])
              widget.compositeNode.SetForegroundVolumeID(widget.volumes_ids[0])
  ```
  Suggestion: Guard for len(widget.volumes_ids) < 2 and report a clear message.

### Intersection computation runs synchronously on the GUI thread without progress
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`MRUSLandmarking/MRUSLandmarking.py:1016`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarking.py#L1016): logic.process() builds threshold segmentations and applies logical operators for up to five volumes directly in the button handler; the README itself tells users to 'wait for a few seconds'. The GUI is blocked with no progress reporting or cancel, and the temporary segmentation node and segment editor node are left in the scene afterwards.
  ```
          for idx, volume in enumerate(usVolumes):
              segmentEditorWidget.setMasterVolumeNode(volume)
  ```
  Suggestion: Run the computation with a progress dialog (or in a CLI/worker) and clean up the temporary segmentation/segment-editor nodes.

### Label visibility checkbox restores the wrong state on error
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`MRUSLandmarking/MRUSLandmarking.py:734`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarking.py#L734): previous_state is computed after the click has already toggled the checkbox, so on failure the handler sets the checkbox to the state it just moved away from, leaving the UI inconsistent with the actual control-point visibility.
  ```
              previous_state = not self.ui.labelVisCheck.checked
              MRUSLandmarkingLib.utils_landmarks.check_if_landmark_list_is_selected(self)
  ```
  Suggestion: Capture the state before the toggle or simply leave the checkbox untouched on failure.

### Opening the module force-links all slice views in the scene
minor; environment; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`MRUSLandmarking/MRUSLandmarkingLib/utils_views.py:193`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarkingLib/utils_views.py#L193): MRUSLandmarkingWidget.__init__ calls link_views(), which sets LinkedControl(True) on every existing slice composite node and on the scene default node. Merely opening the module therefore changes the user's (and other modules') view-linking state for the whole scene, and the change is not reverted in cleanup().
  ```
      sliceCompositeNodes = slicer.util.getNodesByClass("vtkMRMLSliceCompositeNode")
      defaultSliceCompositeNode = slicer.mrmlScene.GetDefaultNodeByClass("vtkMRMLSliceCompositeNode")
  ```
  Suggestion: Only link views when the user asks for it (e.g. the 'Sync all views' button) and restore the previous state on cleanup.

### README shortcuts and dataset rules do not match the code
minor; utility; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`README.md:54`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/README.md#L54): The code binds 'z' and 'x' to landmark navigation (MRUSLandmarking.py:428-431), not 'y'. The README also says the list must be named 'F', which the code does not check, and it lists the US-name rule as us1–us6 while the code matches us1–us10. Users following the docs will get the wrong behavior.
  ```
  4. **y** - move forwards through the created landmarks (the landmark list hast to be named 'F')
   5. **x** - move backwards through the created landmars
  ```
  Suggestion: Update the README shortcut table and the naming rules to match the code.

### Registered test is a stub
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified, other lines) [`MRUSLandmarking/MRUSLandmarking.py:127`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarking.py#L127): The only test calls process(None, None), which returns immediately at the first guard, so it exercises nothing; MRUSLandmarking/Testing/Python/CMakeLists.txt has its unittest commented out. There is no automated check that the module loads or that the intersection/landmark logic works.
  ```
          logic = MRUSLandmarkingLogic()
  
          logic.process(None, None)
  
          self.delayDisplay('Test passed')
  ```
  Suggestion: Add a test that loads a small volume pair, runs the intersection, and verifies the resulting segmentation.

### Sort landmarks creates a new duplicate node on every click
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`MRUSLandmarking/MRUSLandmarkingLib/utils_landmarks.py:77`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarkingLib/utils_landmarks.py#L77): Each press adds another '<name>_sorted' fiducial node to the scene and never removes or reuses the previous one, so repeated sorting litters the scene with near-duplicate landmark lists that the user may then save or annotate by mistake.
  ```
      sorted_markups = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLMarkupsFiducialNode",
                                                          widget.current_landmarks_list.GetName() + "_sorted")
  ```
  Suggestion: Reuse/remove the previously created sorted node, or sort in place.

### Threshold button resolves volumes by name instead of by node
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`MRUSLandmarking/MRUSLandmarking.py:521`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarking.py#L521): The already-selected node is re-resolved through slicer.util.getNode(name), which matches by name and can return a different node (or raise) when two nodes share a name; the display node of the wrong volume would then be thresholded.
  ```
                      current_name = volume.GetName()
  
                      if "us" in current_name.lower():
                          volNode = slicer.util.getNode(current_name)
  ```
  Suggestion: Use the selected node directly: volume.GetDisplayNode().

### Unbounded while loop in update_circle_node
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`MRUSLandmarking/MRUSLandmarkingLib/utils_views.py:133`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarkingLib/utils_views.py#L133): The loop walks the circular list until the displayed volume ID matches. If the currently displayed background/foreground is not one of the selected volumes (e.g. the user changed the layout or volumes in another module), the loop never terminates and Slicer hangs.
  ```
      if direction == "forward":
          while widget.nodes_circle.current_volume_node.volume_id != widget.compositeNode.GetBackgroundVolumeID():
              widget.nodes_circle.get_next_node()
  ```
  Suggestion: Bound the loop by the circle length and raise a clear error if the ID is not found.

### Undeclared dependency on Segmentations module
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`MRUSLandmarking/MRUSLandmarking.py:34`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarking.py#L34): The code uses SegmentEditorEffects (line 6), slicer.modules.segmentations (line 901), and qMRMLSegmentEditorWidget (line 963), but only Markups is declared. Slicer may load the module in a state where these are unavailable.
  ```
  self.parent.dependencies = ["Markups"]
  ```
  Suggestion: Add "Segmentations" (and "SegmentEditor" if needed) to self.parent.dependencies.

### Unit test does not test the module
minor; utility; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`MRUSLandmarking/Testing/Python/CMakeLists.txt:2`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/Testing/Python/CMakeLists.txt#L2): The only registered test, MRUSLandmarkingTest.test_MRUSLandmarking1, calls logic.process(None, None), which returns immediately. No intersection, landmark, or view behavior is tested, so regressions will not be caught.
  ```
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Add tests that load two synthetic US volumes, run the intersection, and check the output segment.

### volumes_ids accumulates duplicates in onResetViewsButton
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`MRUSLandmarking/MRUSLandmarking.py:451`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarking.py#L451): volumes_ids is already populated by updateParameterNodeFromGUI/initializeParameterNode; appending again on every RESET click grows the list and makes volumes_ids[-1]/[-2] (used for background/foreground) point at stale entries, so RESET can restore the wrong volumes.
  ```
              # try to select nodes from selectors
              for selector in self.input_selectors:
                  if selector.currentNode():
                      self.volumes_ids.append(selector.currentNode().GetID())
  ```
  Suggestion: Rebuild volumes_ids from the selectors instead of appending to it.
- **haiku** (minor, high confidence, quote verified) [`MRUSLandmarking/MRUSLandmarking.py:451`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarking.py#L451): onResetViewsButton appends to self.volumes_ids without clearing it. Repeated clicks leave duplicate IDs, and change_view and the volume-cycling logic then index into a corrupted list.
  ```
  # try to select nodes from selectors
   for selector in self.input_selectors:
   if selector.currentNode():
   self.volumes_ids.append(selector.currentNode().GetID())
  ```
  Suggestion: Reassign self.volumes_ids from the selectors, or remove the loop, since updateParameterNodeFromGUI already maintains the list.

### Debug buttons 'misc1'/'misc2' exposed in the module UI
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`MRUSLandmarking/Resources/UI/MRUSLandmarking.ui:416`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/Resources/UI/MRUSLandmarking.ui#L416): Two unlabelled buttons with no documentation remain in the panel; 'misc1' is the hardcoded-path export described above and 'misc2' duplicates the 'x' shortcut. They confuse users and are not described in README.md.
  ```
          <widget class="QPushButton" name="misc1Button">
           <property name="text">
            <string>misc1</string>
  ```
  Suggestion: Remove them or give them meaningful labels and documentation.

### Research-only terms in license with no matching user-facing disclaimer
info; license; raised by haiku
- **haiku** (info, high confidence, quote verified) [`License.txt:147`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/License.txt#L147): The license permits distribution, but it states that the software is for research only and not for clinical use. The module's helpText (MRUSLandmarking.py:36-42) does not say this, so clinical users may not see it.
  ```
  4. The Software has been designed for research purposes only and has
   not been reviewed or approved by the Food and Drug Administration
   or by any other agency. YOU ACKNOWLEDGE AND AGREE THAT CLINICAL
   APPLICATIONS ARE NEITHER RECOMMENDED NOR ADVISED.
  ```
  Suggestion: Add a research-use-only note to the module help text and README.

### Several megabytes of screenshots and a PSD source file committed
info; packaging; raised by deepseek; **quote not found in source**
- **deepseek** (info, high confidence, quote quote not found) [`misc/icon.psd:1`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/misc/icon.psd#L1): misc/ holds five ~400-600 KB workflow screenshots plus icon.psd and outline_button*.png design sources; MRUSLandmarking.png at the root duplicates Resources/Icons/MRUSLandmarking.png. This is repository weight only, not a functional problem.
  ```
  misc/icon.psd  (368668 bytes, binary)
  ```
  Suggestion: Keep the screenshots referenced by README.md and drop the PSD/duplicate design files.

### Submodules reloaded at import time
info; soundness; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`MRUSLandmarking/MRUSLandmarking.py:16`](https://github.com/koegl/SlicerMRUSLandmarking/blob/22c871f6b4011b7426ce5f53d42f9a93791367b5/MRUSLandmarking/MRUSLandmarking.py#L16): Reloading the library modules on every import of the module file is a development leftover; it re-executes module code and can produce duplicate module objects if other code holds references. Harmless here (the modules only define functions/classes) but unnecessary.
  ```
  importlib.reload(MRUSLandmarkingLib.utils)
  importlib.reload(MRUSLandmarkingLib.utils_landmarks)
  importlib.reload(MRUSLandmarkingLib.utils_views)
  ```
  Suggestion: Drop the importlib.reload calls.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
No network access, downloads, pip installs, eval/pickle or obfuscation; the code is a plain ScriptedLoadableModule and the bundled License.txt is the standard Slicer BSD-style license, so distribution is permitted. The main issue is that "Update landmark curves" removes every vtkMRMLMarkupsCurveNode in the scene, including curves the user created elsewhere, without confirmation (major). Several ordinary bugs (index errors with one volume, unbounded while loop, duplicated nodes, stub test) and leftover developer debug code with hardcoded personal paths. Committed __pycache__ bytecode and large misc/ assets are packaging nits.
Not checked: Could not decompile the four committed .pyc files (MRUSLandmarkingLib/__pycache__/*.cpython-39.pyc) to confirm they match the .py sources; they are not installed by CMake, so they do not affect the built extension.; No network access: could not verify that the 'main' revision of https://github.com/koegl/SlicerMRUSLandmarking.git resolves, nor that the README sample-data release asset (SampleData.zip) exists.; Could not inspect the binary assets (misc/*.png, misc/icon.psd, MRUSLandmarking.png) or the automated hint's misc/GUIpreview.psd, which is not present in the file listing I could read.; Did not run the module or its test in Slicer, so runtime behaviour (intersection, 3-over-3 view switching, landmark jumping) is assessed from source only.
Questions for the author: Why does 'Update landmark curves' remove every vtkMRMLMarkupsCurveNode in the scene rather than only the curves the module created?; Are the 'misc1'/'misc2' buttons and the hardcoded /Users/fryderykkogl paths intended to ship to users?; Could the committed __pycache__/*.pyc files be removed from the repository?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): minor issues
MRUSLandmarking is a well-structured 3D Slicer scripted extension designed for multimodal MR and US landmarking workflows. Static code inspection reveals no security, safety, or environment concerns. The license is appropriate, and the build setup correctly installs all required Python scripts and resources. The only minor defect is the presence of committed Python bytecode (`__pycache__`) files in the repository. The extension is robust, handles exceptions gracefully via Slicer utility dialogs, and meets all admission requirements.
Not checked: Complete dynamic runtime behavior inside 3D Slicer (verified via static code analysis)

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I found no malicious or concealed behavior, no network transmission, no package installation, and no Slicer-environment changes. The license is the 3D Slicer BSD-style terms, which permit distribution. The main problems are soundness: a developer-specific debug routine with hardcoded macOS paths is exposed as a UI button, and there are several state and robustness bugs. Packaging is mostly consistent, but bytecode and large design files are committed, and the module has no real tests. I would fix the debug routine and the issues below before offering the extension to users.
Not checked: Resources/UI/MRUSLandmarking.ui was not in the provided contents, so I could not confirm the widget names or whether the misc1Button is visible to users.; Large design files misc/GUIpreview.psd (about 3 MB) and misc/icon.psd were not readable. The automatic hint lists GUIpreview.psd, but I could not confirm it in the file listing.; The source repository at the pinned revision was not fetched. The revision is 'main', so I could not confirm the exact commit reviewed or test the build in Slicer.; I did not run the module, the tests, or CI, and I did not check the sample-data URL in the README.; The .gitignore contents were not read.
Questions for the author: Is onMisc1Button intended to remain? It references a personal macOS path and writes to a hardcoded Desktop folder.; Should 'Segmentations' be added to the declared module dependencies?; Does the intended landmark-navigation shortcut use 'y' (README) or 'z'/'x' (code)?

