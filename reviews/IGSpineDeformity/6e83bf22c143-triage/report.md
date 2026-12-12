# AI review: IGSpineDeformity

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/SenonETS/SlicerIGSpineDeformity.git at commit `6e83bf22c143c4c1188daab55ba19c475a407ee5`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-08T08:42:37Z; cost $0.03

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | ok | ok | ok |
| packaging | minor | ok | minor |
| license | concern | ok | concern |
| soundness | minor | ok | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: A Slicer scripted module ("Lamina Landmark Labeling") for labeling left/right lamina landmarks on frames of a freehand 3D ultrasound sequence, from which a spinal-cord curve is derived and projected to anatomical planes for scoliosis/Cobb-angle analysis. It targets researchers doing IGT spine-deformity work with tracked 2D ultrasound sequences.
- **flash-lite**: IGSpineDeformity is a 3D Slicer extension designed for spine deformity analysis using freehand 3D ultrasound imaging, featuring the Lamina Landmark Labeling module for extracting and analyzing spinal curves.
- **haiku**: Provides a Slicer scripted module (Lamina Landmark Labeling) for placing and sequencing spinal lamina and spinal-cord landmarks on freehand 3D ultrasound sequences, supporting spine deformity (scoliosis/Cobb) analysis for research users. It is aimed at researchers working with the associated IEEE TUFFC paper.

## Disagreements (start here)

### D1. Source header restricts use to non-profit research while LICENSE is Apache-2.0
partial; category license; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py:4`](https://github.com/SenonETS/SlicerIGSpineDeformity/blob/6e83bf22c143c4c1188daab55ba19c475a407ee5/sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py#L4): The repository ships a full Apache-2.0 LICENSE (which permits commercial use, modification and redistribution), but every copy of the module source carries a header limiting modification to non-profit research. Users and downstream packagers cannot tell which terms govern the distributed code; a research-only restriction is also a term the extension index must surface to users. This is a conflicting-terms problem, not an unfamiliar-license problem.
  ```
  # Permission given to modify the code only for Non-Profit Research		#
  # as long as you keep this declaration at the top 						#
  ```
  Suggestion: Either remove the non-profit-research header and rely on Apache-2.0, or state the restriction consistently (e.g. a LICENSE note plus README statement) so the distribution permission is unambiguous.
- **haiku** (major, high confidence, quote verified) [`sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py:4`](https://github.com/SenonETS/SlicerIGSpineDeformity/blob/6e83bf22c143c4c1188daab55ba19c475a407ee5/sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py#L4): The top-of-file notice says 'Permission given to modify the code only for Non-Profit Research as long as you keep this declaration', while the repository LICENSE is Apache-2.0, which grants modification and redistribution without that limit. Users and the index cannot tell which terms govern the module's source, which could block or complicate distribution and downstream commercial use.
  ```
  # Permission given to modify the code only for Non-Profit Research		#
  # as long as you keep this declaration
  ```
  Suggestion: Clarify the licensing in the source header and LICENSE: either remove the non-profit restriction or state explicitly that it is an additional term, and confirm with the author which governs.

### D2. Rating of license
rating dispute; category license; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D3. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: minor (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern


## Findings from some reviewers

### Catalog pins a moving branch rather than a reviewed revision
minor; soundness; raised by haiku; **quote not found in source**
- **haiku** (minor, high confidence, quote file not found) [`IGSpineDeformity.json:5`](https://github.com/SenonETS/SlicerIGSpineDeformity/blob/6e83bf22c143c4c1188daab55ba19c475a407ee5/IGSpineDeformity.json#L5): scm_revision is 'main', so the source the index builds can change after review without a catalog update. This review covers the state read at the time, not a fixed commit.
  ```
  "scm_revision": "main",
  ```
  Suggestion: Pin scm_revision to a specific commit SHA that was reviewed.

### Curve observer tags stored in a dict keyed only by sequence-browser ID, so tags are overwritten
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py:326`](https://github.com/SenonETS/SlicerIGSpineDeformity/blob/6e83bf22c143c4c1188daab55ba19c475a407ee5/sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py#L326): The same dictionary key (the sequence browser ID) is assigned three times for the left, right and spinal-cord curves, so only the last observer tag is retained and the earlier observers can never be removed. Repeated scene imports therefore accumulate observers on curve nodes, causing duplicated callbacks and stale references.
  ```
  self.dict_uiObserverTag_onClickCurveControlPoint[nodeSeqBrowser.GetID()] = nodeCurve_Left.AddObserver( \
  ```
  Suggestion: Key the dict by (browser ID, curve role) or store a list of tags per browser, and remove them in onSceneStartClose/cleanup.

### Frame landmark deletion removes all control points without confirmation
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified, other lines) [`sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py:594`](https://github.com/SenonETS/SlicerIGSpineDeformity/blob/6e83bf22c143c4c1188daab55ba19c475a407ee5/sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py#L594): onPushButton_DeleteFrameLandmark_Clicked() clears both the proxy and the current frame point list immediately, unlike the neighbouring delete-frame path which asks qMessageBox_Question first. A mis-click discards the user's manual labeling for the frame with no undo prompt.
  ```
  proxyNode_Landmarks.RemoveAllControlPoints()
  ```
  Suggestion: Ask for confirmation (or offer undo) before RemoveAllControlPoints().

### Global 'left'/'right' keyboard shortcuts installed on the Slicer main window and never removed
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py:376`](https://github.com/SenonETS/SlicerIGSpineDeformity/blob/6e83bf22c143c4c1188daab55ba19c475a407ee5/sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py#L376): initializeShortCut() binds the bare Left/Right arrow keys to module callbacks on the main window, and cleanup() only calls removeObservers(), so the shortcuts stay active after the user leaves the module and are re-created on every setup(). This hijacks arrow-key navigation for all other Slicer modules and viewers for the rest of the session.
  ```
  shortcut = qt.QShortcut(qt.QKeySequence(strQKeySequence), slicer.util.mainWindow())
  ```
  Suggestion: Use a module-specific key sequence or a widget-scoped shortcut, and delete the QShortcut objects in cleanup()/exit().

### Hard-coded image width and column/row bounds tie the logic to one ultrasound system
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified, other lines) [`sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py:1444`](https://github.com/SenonETS/SlicerIGSpineDeformity/blob/6e83bf22c143c4c1188daab55ba19c475a407ee5/sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py#L1444): Valid_ColIdx_Start/End and Valid_RowIdx_Start/End are fixed constants (168/470, 1/478) and the padding correction only triggers when the frame width is exactly 640, so landmarks imported from model output are mapped incorrectly for any other transducer or image size. This is a correctness limitation rather than a safety issue, but it silently produces wrong RAS positions for other data.
  ```
  if tupleImShape_TargetFrame[0] == 640:  # image with black padding left and right
  ```
  Suggestion: Derive the valid region from the image geometry or make it a configurable parameter, and warn the user when the frame size is unexpected.

### Output .npy files are written into the scene root directory without a user-chosen path
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py:1227`](https://github.com/SenonETS/SlicerIGSpineDeformity/blob/6e83bf22c143c4c1188daab55ba19c475a407ee5/sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py#L1227): obtainStr_SceneFileFolder() always returns slicer.mrmlScene.GetRootDirectory() (line 1614; the storage-node-based branch is commented out), so 'Output' silently writes files named after node names into the scene root/temporary folder, overwriting any same-named file without asking. Users cannot tell where their data went, and the file is lost when the temporary scene directory is cleaned.
  ```
  strFilePath_NumpyLandmark = f'{self.logic.obtainStr_SceneFileFolder(nodeSeqBrowser_Selected)}/{strFileName_NumpyLandmark}'
  ```
  Suggestion: Ask the user for a destination with qt.QFileDialog.getSaveFileName (or write to slicer.app.temporaryPath and report the path), and warn before overwriting.
- **haiku** (minor, medium confidence, quote partly verified) [`sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py:1227`](https://github.com/SenonETS/SlicerIGSpineDeformity/blob/6e83bf22c143c4c1188daab55ba19c475a407ee5/sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py#L1227): Landmark .npy outputs are written with np.save to the scene root directory, and the path is built by string formatting. Repeated saves silently overwrite earlier outputs with the same name, and an unwritable directory raises an unhandled exception in the GUI callback.
  ```
  strFilePath_NumpyLandmark = f'{self.logic.obtainStr_SceneFileFolder(nodeSeqBrowser_Selected)}/{strFileName_NumpyLandmark}'
          np.save(strFilePath_NumpyLandmark, arr_NumpyLandmarks_OneSequence)
  ```
  Suggestion: Let the user choose the output location with a save dialog, check for existing files before overwriting, and catch and report write errors to the user.

### README declares SlicerIGSIO/SlicerIGT/SlicerOpenIGTLink dependencies that are not declared in CMake
minor; packaging; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`CMakeLists.txt:16`](https://github.com/SenonETS/SlicerIGSpineDeformity/blob/6e83bf22c143c4c1188daab55ba19c475a407ee5/CMakeLists.txt#L16): README.md line 4 lists '### SlicerIGSIO, SlicerIGT, SlicerOpenIGTLink' as extension dependencies, while CMakeLists.txt declares none and the catalog entry has an empty build_dependencies. If the module really relies on those extensions at runtime, users who install only IGSpineDeformity get a module that fails or misbehaves; if it does not rely on them, the README is misleading. I could not verify runtime use of igsio/OpenIGTLink APIs in the module.
  ```
  set(EXTENSION_DEPENDS "NA") # Specified as a list or "NA" if no dependencies
  ```
  Suggestion: Declare the actual dependencies in EXTENSION_DEPENDS (and the catalog entry's build_dependencies) or correct the README.
- **haiku** (minor, medium confidence, quote verified) [`README.md:3`](https://github.com/SenonETS/SlicerIGSpineDeformity/blob/6e83bf22c143c4c1188daab55ba19c475a407ee5/README.md#L3): README states the extension depends on SlicerIGSIO, SlicerIGT and SlicerOpenIGTLink, but EXTENSION_DEPENDS is "NA" and parent.dependencies lists only Markups and Sequences. If the module needs those extensions at runtime, users installing from the catalog will hit load or runtime failures; if it does not, the README is misleading. I did not find direct IGSIO/IGT API use in the module (search).
  ```
  ## Extension Dependency:
  	### SlicerIGSIO, SlicerIGT, SlicerOpenIGTLink
  ```
  Suggestion: Confirm whether these extensions are required. If so, list them in EXTENSION_DEPENDS and build_dependencies and in parent.dependencies; if not, remove them from the README.

### Template process() and unit test are stubs, so nothing is verified
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified, other lines) [`sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py:2652`](https://github.com/SenonETS/SlicerIGSpineDeformity/blob/6e83bf22c143c4c1188daab55ba19c475a407ee5/sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py#L2652): Logic.process() contains only 'pass' between timing statements, and test_sl_01__LaminaLandmark_Labeling1() only calls delayDisplay around 'pass'. The CMakeLists registers this as a ctest (slicer_add_python_unittest), so the extension reports a passing test that exercises none of the landmark/curve logic; regressions in the numpy import/export or curve computation would go undetected.
  ```
  self.delayDisplay("Starting the test")
  ```
  Suggestion: Add at least a smoke test that creates a sequence browser with a couple of frames, drops landmarks, and round-trips the .npy export/import.

### Unit test is commented out and no clinical-use disclaimer is present
minor; utility; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`sl_01__LaminaLandmark_Labeling/Testing/Python/CMakeLists.txt:2`](https://github.com/SenonETS/SlicerIGSpineDeformity/blob/6e83bf22c143c4c1188daab55ba19c475a407ee5/sl_01__LaminaLandmark_Labeling/Testing/Python/CMakeLists.txt#L2): The module's test registration is disabled, so the build runs no extension-specific tests. The module targets spinal deformity analysis, and no disclaimer that it is research-only or not for clinical decisions appears in the files read.
  ```
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Enable a basic test or document why it is absent, and add a research-use / not-for-clinical-diagnosis statement to the README and module help.

### No clinical-use disclaimer for a measurement tool
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`README.md:1`](https://github.com/SenonETS/SlicerIGSpineDeformity/blob/6e83bf22c143c4c1188daab55ba19c475a407ee5/README.md#L1): The module is presented as supporting scoliosis/Cobb-angle analysis from ultrasound, which is a clinical measurement context, but neither README nor the module help text states that it is research-only and not for clinical diagnosis. Users could over-trust the derived spinal-cord curve.
  ```
  # SlicerIGSpineDeformity: spine deformity analysis using freehand 3D ultrasound imaging
  ```
  Suggestion: Add a short research-use-only disclaimer to README and the module acknowledgementText.

### np.load of a user-selected .npy file relies on numpy's default allow_pickle=False
info; safety; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py:1317`](https://github.com/SenonETS/SlicerIGSpineDeformity/blob/6e83bf22c143c4c1188daab55ba19c475a407ee5/sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py#L1317): The file is chosen by the user via a file dialog, and numpy >= 1.16.3 defaults allow_pickle=False, so object-array payloads are rejected rather than deserialized. No concrete path to code execution was found, but the intent is implicit; making it explicit documents the safety property.
  ```
  arr_SeqNumpyLandmarks = np.load(strFilePath_NumpyLandmarks)
  ```
  Suggestion: Pass allow_pickle=False explicitly and show a clear error if the file cannot be loaded.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
No malicious or network behavior: the module is pure local MRML/markups/sequence manipulation, with no pip installs, downloads, subprocesses, eval/exec or telemetry. The main admission problem is licensing: the repository ships Apache-2.0, but the module header restricts modification to "Non-Profit Research", which conflicts with the LICENSE and must be clarified. Secondary issues: README-declared extension dependencies (SlicerIGSIO/IGT/OpenIGTLink) are not in EXTENSION_DEPENDS, global "left"/"right" QShortcuts on the Slicer main window, an observer-tag dict that overwrites entries, and stub process()/test code. Recommend do not merge yet pending license clarification.
Not checked: Whether the module actually calls SlicerIGSIO / SlicerIGT / SlicerOpenIGTLink APIs at runtime (I did not grep for igsio/IGTL/OpenIGTLink usage before stopping), so the dependency mismatch is reported as a possible defect only.; The .ui file (sl_01__LaminaLandmark_Labeling/Resources/UI/sl_01__LaminaLandmark_Labeling.ui) was not read, so widget names/behaviour beyond those referenced in the .py were not verified.; Lines ~400-1150, ~1700-2600 and ~2790-2832 of the module were not read in full; findings there may exist.; The binary PNG assets and the 1.2 MB icon were not inspected (no image analysis possible).; The Dropbox sample scene and YouTube tutorials linked from README were not fetched or verified.; The exact commit 6e83bf22c143c4c1188daab55ba19c475a407ee5 could not be resolved against the remote repository; the catalog entry pins scm_revision 'main', so the reviewed content is the snapshot provided, not a verified commit.; No build or test run was performed (no execution environment).
Questions for the author: Which license governs the extension: Apache-2.0 as in LICENSE, or the 'Non-Profit Research only' header in the module source? Please make them consistent.; Does the module require SlicerIGSIO, SlicerIGT or SlicerOpenIGTLink at runtime? If so, why is EXTENSION_DEPENDS set to "NA"?; Is the catalog entry intentionally tracking the moving 'main' branch rather than a fixed commit?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
The IGSpineDeformity extension is clean, well-structured, follows Slicer ScriptedLoadableModule conventions without environment interference or safety issues, and is distributed under the Apache 2.0 license. The catalog entry is valid and matches the source repository.

🟢 Recommend merge
Not checked: We did not execute the full CMake build or unit tests inside a Slicer binary environment, but inspected source files, CMake configurations, and Python scripts.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I found no network calls, pip installs, subprocess use, pickle loads, or eval/exec in the main module, and np.load is called without allow_pickle. Files are written to the scene root directory via np.save. Concerns: the module header (lines 1-6) grants modification only for non-profit research, which conflicts with the Apache-2.0 LICENSE and is an extra restriction; README lists SlicerIGSIO/SlicerIGT/SlicerOpenIGTLink dependencies while EXTENSION_DEPENDS is "NA" and the module declares only Markups and Sequences; the catalog tracks branch "main" rather than a pinned revision; the test registration is commented out and there is no clinical-use disclaimer. Overall: minor-to-needs-fixes, with no safety issue found in the portions read.
Not checked: Did not read the bulk of the 2832-line module (lines 141-1204, 1346-1603, 1617-2832), so GUI logic, parameter-node handling and observer cleanup were not reviewed in full.; The .ui file and the binary PNG assets were not inspected beyond file listing and size.; The external Dropbox sample scene and YouTube tutorials linked from the README were not accessed.; The upstream source at scm_revision 'main' was not resolved or cloned; the reviewed content is the snapshot provided in this review.; Runtime behavior, Slicer API compatibility and the claimed dependency on SlicerIGSIO/SlicerIGT/SlicerOpenIGTLink were not verified by execution.; No CI results were available.

