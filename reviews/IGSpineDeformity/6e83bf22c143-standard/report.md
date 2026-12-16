# AI review: IGSpineDeformity

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/SenonETS/SlicerIGSpineDeformity.git at commit `6e83bf22c143c4c1188daab55ba19c475a407ee5`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2026-12-16T03:44:28Z; cost $0.07

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | ok | ok | ok |
| packaging | minor | ok | minor |
| license | concern | ok | concern |
| soundness | concern | ok | minor |
| utility | minor | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: A single-module Slicer extension ("Lamina Landmark Labeling") for labeling left/right lamina landmarks on freehand 3D ultrasound sequences and deriving lamina/spinal-cord curves for scoliosis (Cobb angle) analysis; it targets researchers working with tracked ultrasound spine data.
- **flash-lite**: The IGSpineDeformity extension provides a Slicer scripted module (Lamina Landmark Labeling) for spine deformity analysis using freehand 3D ultrasound imaging.
- **haiku**: IGSpineDeformity is a Slicer scripted module (Lamina Landmark Labeling) for placing and editing lamina and spinal-cord landmark curves on freehand 3D ultrasound sequences, for spine deformity and Cobb-angle analysis in research. It is meant for researchers working with the associated TUFFC 2024 and SPIE 2023 lamina-extraction work.

## Disagreements (start here)

### D1. Landmark-output path calls vtkMatrix4x4.DeepCopy with a numpy array and two arguments
single; category soundness; raised by deepseek; outcome after cross-examination: **real, major (2 of 3)**
- **deepseek** (major, medium confidence, quote verified) [`sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py:1842`](https://github.com/SenonETS/SlicerIGSpineDeformity/blob/6e83bf22c143c4c1188daab55ba19c475a407ee5/sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py#L1842): vtkMatrix4x4.DeepCopy takes a single vtkMatrix4x4 target; here it is given a 16-element numpy array plus a second argument. In the VTK Python wrapping this raises TypeError (or, at best, leaves vec_NormFeatureVec16 all zeros). The call sits inside obtainArr_NumpySeqTransform_NormFeatureVec16, which is invoked by the 'Output' button right after the landmark .npy file is written (lines 1236-1240), so the user gets a traceback and no transform feature file, or a silently all-zero file that would corrupt downstream model training.
  ```
  mat4x4_SonixTablet_2_World.DeepCopy(vec_NormFeatureVec16, mat4x4_SonixTablet_2_World)
  ```
  Suggestion: Fill the numpy vector explicitly, e.g. iterate over the 4x4 elements (or use vtk.util.numpy_support / GetElement) instead of calling DeepCopy with a numpy target, and add a unit test that exercises the output path.
- haiku on re-check: **rating concern**: sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py:1841-1842 reads `vec_NormFeatureVec16 = np.zeros([16])` then `mat4x4_SonixTablet_2_World.DeepCopy(vec_NormFeatureVec16, mat4x4_SonixTablet_2_World)`. vtkMatrix4x4.DeepCopy takes one matrix or one 16-element buffer, not a numpy array plus a second matrix, so this two-argument call matches no overload and should raise TypeError. It is reached from the Output button: lines 1239-1240 call obtainArr_NumpySeqTransform_NormFeatureVec16 and then np.save. The landmark .npy is already written at line 1231 before this, so the user gets a partial output and a traceback with no transform feature file. The deepseek claim of a silently all-zero file is less likely than the TypeError. This is a broken feature, not a safety issue, so major for soundness, not blocking. I did not verify the VTK overload set at runtime; the judgment relies on the standard vtkMatrix4x4 API.
- flash-lite on re-check: **rating blocking**: sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py line 1842 calls mat4x4_SonixTablet_2_World.DeepCopy(vec_NormFeatureVec16, mat4x4_SonixTablet_2_World), passing a numpy array where a vtkMatrix4x4 is expected, which will raise a TypeError when executed.
- deepseek on re-check: **real: no, info**: Read sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py:1823-1849 and the caller at 1235-1241. Disputed line 1842: `mat4x4_SonixTablet_2_World.DeepCopy(vec_NormFeatureVec16, mat4x4_SonixTablet_2_World)`. The premise that DeepCopy takes only a single vtkMatrix4x4 is wrong: vtkMatrix4x4 also declares static overloads `DeepCopy(double destination[16], vtkMatrix4x4* source)` and `DeepCopy(vtkMatrix4x4* destination, double elements[16])`, which VTK's Python wrapping exposes and which accept a contiguous float64 numpy array for `double[16]`. The argument types here (16-element numpy array, vtkMatrix4x4) match the first static overload, and the effect is exactly what the surrounding code intends: flattening the 4x4 into vec_NormFeatureVec16 (line 1841 `vec_NormFeatureVec16 = np.zeros([16])`, then line 1845 rescaling indices 3/7/11). So it neither raises nor leaves the vector all-zero. I could not execute VTK to confirm empirically, so this rests on the API signature, but the specific claim in the finding is incorrect. Even if it failed, the impact would be a traceback after the landmark .npy was already written (line 1231) - a soundness bug, not safety.

### D2. Source header restricts use to non-profit research while LICENSE is Apache-2.0
partial; category license; raised by deepseek, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py:4`](https://github.com/SenonETS/SlicerIGSpineDeformity/blob/6e83bf22c143c4c1188daab55ba19c475a407ee5/sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py#L4): The repository LICENSE is the unmodified Apache-2.0 text, which grants everyone the right to use, modify and distribute the work, including commercially. The per-file header of the only module says modification is permitted 'only for Non-Profit Research' and requires the declaration to be kept. A redistributor (including the Slicer extension build, or a company using the module) cannot tell which terms govern: the two statements are contradictory, so distribution permission is unclear rather than clearly granted.
  ```
  # Permission given to modify the code only for Non-Profit Research
  ```
  Suggestion: Remove the restrictive header (or replace it with an Apache-2.0-compatible copyright notice), or, if non-profit-only terms are intended, replace LICENSE with matching terms and state them in the README so users know the restriction up front.
- **haiku** (major, high confidence, quote verified) [`sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py:4`](https://github.com/SenonETS/SlicerIGSpineDeformity/blob/6e83bf22c143c4c1188daab55ba19c475a407ee5/sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py#L4): The root LICENSE is Apache-2.0, which grants unrestricted redistribution and modification. The source header adds a non-profit limit on modification. It is unclear whether users may commercially reuse or modify the module, and a catalog reviewer cannot confirm distribution permission without the author clarifying the terms.
  ```
  # Permission given to modify the code only for Non-Profit Research		#
  ```
  Suggestion: Have the author state a single license for the module in the header and the LICENSE file, or add an explicit exception to the Apache terms. Remove or update the conflicting header line.
- haiku on re-check: **rating concern**: Header lines 1-6 of the module file read: `# Copyright (C)` ... `# Permission given to modify the code only for Non-Profit Research` ... `# as long as you keep this declaration at the top`. The LICENSE file (line 1 'Apache License', and the standard grant of copyright and distribution licenses in section 2) grants unrestricted redistribution and modification. The header is a real conflicting statement about modification scope and it is not reconciled anywhere in the repo. The header restricts modification, not distribution, so it is not an explicit prohibition on distribution. Under AGENTS.md this is unclear permission that needs the author to clarify, so it is a major clarification item, not a blocking defect. The per-file notice should be fixed or the author should confirm which terms govern.
- flash-lite on re-check: **rating concern**: sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py lines 1-6 contain a per-file header restricting code modification to non-profit research, conflicting with the repository's Apache-2.0 LICENSE.
- deepseek on re-check: **real: yes, minor**: Both texts exist and conflict. sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py:1-6: `# Permission given to modify the code only for Non-Profit Research` / `# as long as you keep this declaration at the top`. LICENSE:1-3 is the unmodified Apache License 2.0, whose section 2 (LICENSE:66-71) grants the right to `prepare Derivative Works of` and section 4 (LICENSE:89-92) permits redistribution `with or without modifications`. So the per-file notice restricts modification while the LICENSE grants it unconditionally. Minor rather than blocking because the header restricts modification, not distribution or use: the extension build redistributes the source unmodified, which Apache-2.0 clearly permits, and a recipient can rely on the broader Apache grant from the same copyright holder. The practical harm is downstream ambiguity for anyone who wants to modify the module, not an absence of permission to ship the extension. A one-line clarification from the author would resolve it.

### D3. Rating of license
rating dispute; category license; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, concern)**
Ratings: deepseek concern, flash-lite ok, haiku concern
- haiku on re-check: **rating concern**: The conflict in D2 is real (module header line 4 vs root LICENSE Apache-2.0). Permission is unclear rather than missing, and the header adds a non-commercial-style limit on modification that users need to know about. That supports concern, not ok. It is not blocking because the Apache grant is present and the author can resolve it by clarifying the header or the license.
- flash-lite on re-check: **rating concern**: License terms are contradictory between root Apache-2.0 and non-profit modification header in source files.
- deepseek on re-check: **real: yes, minor**: Rating the license criterion from what I inspected (LICENSE:1-201, sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py:1-6, CMakeLists.txt:1-30, README.md:1-44): distribution permission for the extension itself is granted by the Apache-2.0 LICENSE, and I found no bundled third-party code, model weights or datasets in the repository (only .py, .ui, .png and CMake files). The only defect is the contradictory non-profit modification clause in the module header, which is a minor ambiguity, not a missing or prohibiting term. Hence `minor`, not `concern` (deepseek/haiku) and not `ok` (flash-lite).

### D4. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, concern)**
Ratings: deepseek concern, flash-lite ok, haiku minor
- haiku on re-check: **rating concern**: The D1 defect is real: sl_01__LaminaLandmark_Labeling.py:1842 `mat4x4_SonixTablet_2_World.DeepCopy(vec_NormFeatureVec16, mat4x4_SonixTablet_2_World)` is reached from the Output path at lines 1239-1240, so the transform output fails. That is a concrete soundness defect in a user-facing feature, so concern fits better than ok or minor. It is not a safety block.
- flash-lite on re-check: **rating concern**: Soundness is impacted by broken code that raises TypeError during execution of the transform feature extraction.
- deepseek on re-check: **real: yes, minor**: Rating soundness from the parts I read: the module follows ScriptedLoadableModule/ScriptedLoadableModuleWidget with a logic class and parameter node (sl_01__LaminaLandmark_Labeling.py:116-205); imports are limited to vtk/qt/numpy/slicer (lines 7-20); no pip installs, network calls, eval/exec or pickle anywhere in the file (searched). Real quality problems I did see: debug `print(...)` calls throughout (lines 135, 150, 175, 1217, 1241), a block of dead/debug code left in the load path marked `#   To be removed` (lines 1318-1341), a commented-out whole function (lines 1278-1294), and potentially long work on the GUI thread (obtainArr_NumpySeqScan_SkinBottom_dim4, lines 1852-1865, copies every frame of a 4D volume; obtainArr_NumpyLandmark_OneSequence, lines 1806-1820) with no progress reporting. Line 1835 calls `slicer.util.getNode(STR_NodeName_AntiTransverse_Rotate90)` inside the per-frame loop, which raises if that node is absent. These are ordinary robustness/quality issues, not a broken module, so `minor` rather than `concern` or `ok`.


## Findings from some reviewers

### Arrow-key shortcuts are installed on the Slicer main window and never removed
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py:376`](https://github.com/SenonETS/SlicerIGSpineDeformity/blob/6e83bf22c143c4c1188daab55ba19c475a407ee5/sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py#L376): initializeShortCut() is called from setup() and creates application-wide QShortcut objects for the plain Left and Right arrow keys on the main window. They are not stored or deleted in cleanup(), so after a user opens this module once, arrow keys are intercepted globally for the rest of the session, which can break slice navigation, spin boxes and other modules' keyboard handling.
  ```
  shortcut = qt.QShortcut(qt.QKeySequence(strQKeySequence), slicer.util.mainWindow())
  ```
  Suggestion: Parent the shortcuts to the module widget (so they are destroyed with it), keep references, and remove/disable them in cleanup()/exit(); consider a modifier combination instead of bare arrow keys.

### No automated tests: the bundled test is a stub
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`sl_01__LaminaLandmark_Labeling/Testing/Python/CMakeLists.txt:2`](https://github.com/SenonETS/SlicerIGSpineDeformity/blob/6e83bf22c143c4c1188daab55ba19c475a407ee5/sl_01__LaminaLandmark_Labeling/Testing/Python/CMakeLists.txt#L2): The only test class (lines 2627-2656) calls setUp() and then 'pass', and the additional Python test registration is commented out, so the WITH_GENERIC_TESTS build test verifies nothing. Regressions such as the DeepCopy bug above would not be caught.
  ```
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Add at least a logic-level test that builds a small sequence-browser scene, labels two landmarks and checks the exported array shape/values.

### Observers on markups and display nodes are added but never removed
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py:214`](https://github.com/SenonETS/SlicerIGSpineDeformity/blob/6e83bf22c143c4c1188daab55ba19c475a407ee5/sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py#L214): cleanup() only calls VTKObservationMixin.removeObservers(), which covers observers registered through addObserver(). The observers added directly with AddObserver on the proxy markup node (lines 312-318), on every lamina/spinal-cord curve (lines 326-340) and on curve display nodes (AddObserver_SeqBrowserProxy_Landmarks / AddObserver_nodeDisplay_Curve) are not tracked by the mixin and are only partially removed in onSceneStartClose. After module reload or scene changes, stale callbacks can fire on deleted nodes and raise errors in the Python console.
  ```
  self.removeObservers()
  ```
  Suggestion: Track every AddObserver tag in a dict and remove them all in cleanup() and onSceneStartClose().

### Output files are written into the scene folder with names derived from node names, overwriting silently
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py:1231`](https://github.com/SenonETS/SlicerIGSpineDeformity/blob/6e83bf22c143c4c1188daab55ba19c475a407ee5/sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py#L1231): obtainStr_SceneFileFolder returns slicer.mrmlScene.GetRootDirectory() and the file name is built from the sequence-browser name, so pressing 'Output' twice (or for two sequences whose names map to the same file name) overwrites the previous .npy without any confirmation. The data is the module's own output, so this is a usability/data-loss risk rather than a safety issue, but users are not warned.
  ```
  np.save(strFilePath_NumpyLandmark, arr_NumpyLandmarks_OneSequence)
  ```
  Suggestion: Ask for an output folder/file with a file dialog, or check for an existing file and prompt before overwriting.
- **haiku** (minor, medium confidence, quote partly verified) [`sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py:1227`](https://github.com/SenonETS/SlicerIGSpineDeformity/blob/6e83bf22c143c4c1188daab55ba19c475a407ee5/sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py#L1227): The file name is derived from the sequence node name and written to the scene root folder. If a file with that name already exists, np.save replaces it silently. A user who keeps earlier annotations in the same folder could lose them without warning.
  ```
  strFilePath_NumpyLandmark = f'{self.logic.obtainStr_SceneFileFolder(nodeSeqBrowser_Selected)}/{strFileName_NumpyLandmark}'
  ...
  np.save(strFilePath_NumpyLandmark, arr_NumpyLandmarks_OneSequence)
  ```
  Suggestion: Check for an existing file and confirm before overwriting, or add a timestamp or unique suffix to the file name.

### Per-frame loops run on the GUI thread without progress reporting
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified, other lines) [`sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py:1863`](https://github.com/SenonETS/SlicerIGSpineDeformity/blob/6e83bf22c143c4c1188daab55ba19c475a407ee5/sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py#L1863): obtainArr_NumpySeqScan_SkinBottom_dim4 allocates a 4-D array of every frame of the scan sequence and obtainArr_NumpyLandmark_OneSequence (lines 1806-1820) loops over all frames computing matrices, both called synchronously from button slots. For the sequences this module targets (hundreds of frames, 640x480 images) the UI freezes with no progress bar or cancel option.
  ```
  arrSeq_Scan_SkinBottom_dim4[:, :, :, idx_Frame] = slicer.util.arrayFromVolume(nodeSeq_2DScan.GetNthDataNode(idx_Frame))
  ```
  Suggestion: Run the export in a slicer.util.ProgressDialog / CLI-style worker with progress and cancellation, or at least show a progress dialog around the loop.

### README lists extension dependencies not declared in the catalog or CMake
minor; packaging; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`README.md:4`](https://github.com/SenonETS/SlicerIGSpineDeformity/blob/6e83bf22c143c4c1188daab55ba19c475a407ee5/README.md#L4): CMakeLists.txt sets EXTENSION_DEPENDS "NA" and the module only uses core Markups and Sequences (self.parent.dependencies at line 122); no igsio/igtl/OpenIGTLink API is referenced anywhere in the module. Users reading the README may install three extensions they do not need, and the catalog entry's empty build_dependencies is nevertheless correct.
  ```
  ### SlicerIGSIO, SlicerIGT, SlicerOpenIGTLink
  ```
  Suggestion: Either remove the dependency section from the README or declare the real dependencies in EXTENSION_DEPENDS/build_dependencies if they are in fact required at runtime.
- **haiku** (minor, medium confidence, quote verified) [`README.md:3`](https://github.com/SenonETS/SlicerIGSpineDeformity/blob/6e83bf22c143c4c1188daab55ba19c475a407ee5/README.md#L3): The README says the module needs SlicerIGSIO, SlicerIGT, and SlicerOpenIGTLink. CMakeLists.txt:16 sets EXTENSION_DEPENDS "NA", and the catalog entry has build_dependencies: []. The module's own dependency list is only Markups and Sequences. Users who install the extension alone may hit missing-module errors, or the index may build without them present.
  ```
  ## Extension Dependency:
  	### SlicerIGSIO, SlicerIGT, SlicerOpenIGTLink
  ```
  Suggestion: Either list the required extensions in EXTENSION_DEPENDS and build_dependencies, or confirm they are not actually imported and update the README.

### Test class is a stub and the testing CMake entry is commented out
minor; utility; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py:2652`](https://github.com/SenonETS/SlicerIGSpineDeformity/blob/6e83bf22c143c4c1188daab55ba19c475a407ee5/sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py#L2652): The only test does nothing and passes unconditionally. Regressions in labeling, saving, or loading would not be caught. Sequences/SeqBrowser behavior is especially fragile in this module.
  ```
  self.delayDisplay("Starting the test")
  
            pass
  
            self.delayDisplay('Test passed')
  ```
  Suggestion: Add a small test with a synthetic sequence browser that exercises landmark placement and the .npy save/load round trip. Re-enable the Testing/Python entry.

### 1.2 MB PNG committed twice
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`sl_01__LaminaLandmark_Labeling/CMakeLists.txt:10`](https://github.com/SenonETS/SlicerIGSpineDeformity/blob/6e83bf22c143c4c1188daab55ba19c475a407ee5/sl_01__LaminaLandmark_Labeling/CMakeLists.txt#L10): SlicerIGSpineDeformity.png and sl_01__LaminaLandmark_Labeling/Resources/Icons/sl_01__LaminaLandmark_Labeling.png are both 1,201,477 bytes, i.e. the same large image is stored twice in the repository and shipped in the extension package. This is only a repository-size/package-size point, not a loading problem.
  ```
  Resources/Icons/${MODULE_NAME}.png
  ```
  Suggestion: Downscale the module icon to the usual 128x128 size and keep a single copy.

### Dead code that would delete frames from the user's loaded sequences
info; soundness; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py:198`](https://github.com/SenonETS/SlicerIGSpineDeformity/blob/6e83bf22c143c4c1188daab55ba19c475a407ee5/sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py#L198): onPushButton_DeleteWholeFrameDataNode_Clicked (lines 1253-1276) removes the current frame from the scan, transform and landmark sequences, i.e. it edits the user's imported data, not only module-created nodes. The button is currently disconnected, so it is unreachable; if it is re-enabled it should keep the confirmation dialog it already has and be clearly labelled.
  ```
  # self.ui.pushButton_DeleteWholeFrameDataNode.clicked.connect(self.onPushButton_DeleteWholeFrameDataNode_Clicked)
  ```
  Suggestion: Delete the unused handler or keep it behind an explicit confirmation and document that it modifies imported sequences.

### Large binary PNG committed twice and used as module icon
info; packaging; raised by haiku
- **haiku** (info, medium confidence, quote no quote) [`sl_01__LaminaLandmark_Labeling/Resources/Icons/sl_01__LaminaLandmark_Labeling.png`](https://github.com/SenonETS/SlicerIGSpineDeformity/blob/6e83bf22c143c4c1188daab55ba19c475a407ee5/sl_01__LaminaLandmark_Labeling/Resources/Icons/sl_01__LaminaLandmark_Labeling.png): The file listing shows the 1,201,477-byte icon in Resources/Icons, the same size as the 1,201,477-byte root SlicerIGSpineDeformity.png. This is a large binary committed to the repo, but it is part of the module package and does not affect safety.
  Suggestion: Optionally shrink the icon and the root screenshot.

### No clinical-use disclaimer for a scoliosis-analysis tool
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`README.md:1`](https://github.com/SenonETS/SlicerIGSpineDeformity/blob/6e83bf22c143c4c1188daab55ba19c475a407ee5/README.md#L1): The extension is presented with peer-reviewed publications on lamina curve extraction and Cobb-angle analysis but the README and module help text (lines 125-133) contain no statement that it is a research tool not intended for clinical diagnosis. Users may over-trust the derived curves.
  ```
  # SlicerIGSpineDeformity: spine deformity analysis using freehand 3D ultrasound imaging
  ```
  Suggestion: Add a short research-use-only disclaimer to the README and the module acknowledgement/help text.

### np.load of a user-selected .npy relies on numpy's default allow_pickle=False
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py:1317`](https://github.com/SenonETS/SlicerIGSpineDeformity/blob/6e83bf22c143c4c1188daab55ba19c475a407ee5/sl_01__LaminaLandmark_Labeling/sl_01__LaminaLandmark_Labeling.py#L1317): The user picks an arbitrary .npy file and it is loaded with np.load. Current numpy defaults to allow_pickle=False, so a pickle payload would raise instead of executing; the code is therefore not exploitable as written, but the safety depends on the numpy default rather than on the call.
  ```
  arr_SeqNumpyLandmarks = np.load(strFilePath_NumpyLandmarks)
  ```
  Suggestion: Pass allow_pickle=False explicitly so the guarantee is visible and survives future numpy changes.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
No network access, no downloads, no eval/pickle/exec, no pip installs and no import-time side effects: the module only manipulates MRML nodes and writes .npy files into the scene folder. Two substantive issues: (1) the source header restricts use to non-profit research while the repository LICENSE is Apache-2.0 — conflicting distribution terms; (2) a likely runtime bug in the "Output" path (`vtkMatrix4x4.DeepCopy` called with a numpy array and two arguments), plus observer/shortcut leaks and GUI-thread loops. Packaging is essentially fine (CMake installs the module and resources; EXTENSION_DEPENDS "NA" matches build_dependencies []), though the README advertises IGSIO/IGT/OpenIGTLink dependencies the code does not use. Tests are stubs and there is no clinical-use disclaimer.
Not checked: Lines 930-1119, 1159-1190, 2279-2400 and 2558-2600 of sl_01__LaminaLandmark_Labeling.py were not read in full (only searched), so the delete-landmark slots and curve-visibility helpers were reviewed only partially.; The .ui file was only searched for object names, not read line by line; widget wiring beyond the names used in the Python code was not verified.; Binary files (SlicerIGSpineDeformity.png, the icon, SL_ScreenShot.PNG) were not inspected beyond their sizes.; The remote repository at commit 6e83bf22c143c4c1188daab55ba19c475a407ee5 could not be fetched; the catalog entry pins scm_revision "main", so the reviewed content is the snapshot provided, not a verified commit.; No build or runtime test was possible, so the DeepCopy defect and the shortcut/observer behaviour are inferred from the code, not observed.; The Dropbox sample scene and the YouTube tutorials linked from the README were not accessed.
Questions for the author: The module header says modification is permitted 'only for Non-Profit Research' while LICENSE is Apache-2.0. Which terms apply to redistribution of this extension?; Was obtainArr_NumpySeqTransform_NormFeatureVec16 (line 1842) ever exercised? vtkMatrix4x4.DeepCopy expects a vtkMatrix4x4 target, not a numpy array.; Are SlicerIGSIO / SlicerIGT / SlicerOpenIGTLink actually required at runtime, or should the README dependency section be removed?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
The IGSpineDeformity extension is well-structured, follows Slicer scripted module conventions, is licensed under Apache 2.0, and presents no safety, environment, or packaging concerns. Recommend merge.
Not checked: Complete execution path testing of every UI widget method in Slicer GUI

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I found no malicious, network, or environment-changing behavior in the parts I read. The module uses no subprocess, pip, eval, pickle, or network calls. File I/O is limited to user-driven np.load/np.save (.npy) in the sequence scene folder. The main concerns are documentation and licensing. The source header grants modification rights only for non-profit research, which conflicts with the Apache-2.0 LICENSE file. The README lists dependencies that the catalog and CMake do not declare. The test suite is empty. About 1,700 lines of the 2,832-line module were not read, so this is a partial review.
Not checked: Did not read sl_01__LaminaLandmark_Labeling.py lines 151-1194, 1321-1513, 1626-2559 in full. The 2,832-line module was covered by targeted searches and selected reads only.; Did not read Resources/UI/sl_01__LaminaLandmark_Labeling.ui or the SL_ScreenShot.PNG and icon contents.; Did not resolve scm_url or verify that revision 'main' or the commit 6e83bf22 exists. Did not build the extension or run the Slicer test suite.; Did not check the Dropbox scene file or YouTube tutorials linked from README.md; they were not fetched.; Did not inspect the .gitignore or the upstream SenonETS dependency repositories.
Questions for the author: Which license governs the distributed code: Apache-2.0 (LICENSE) or the non-profit-only permission in the source header?; Are SlicerIGSIO, SlicerIGT, and SlicerOpenIGTLink required at runtime? If so, why are they not in EXTENSION_DEPENDS and build_dependencies?; Should the catalog entry pin a commit rather than the moving 'main' branch?

