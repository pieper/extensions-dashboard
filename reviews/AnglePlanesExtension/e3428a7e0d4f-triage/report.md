# AI review: AnglePlanesExtension

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension.git at commit `e3428a7e0d4f86c43e39ffa4c679759cb79f6783`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-11T04:54:59Z; cost $0.08

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | ok | concern |
| environment | ok | ok | ok |
| packaging | minor | ok | minor |
| license | ok | ok | ok |
| soundness | concern | ok | concern |
| utility | minor | ok | concern |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: AnglePlanes is a Slicer scripted module for measuring the angle between two planes (either Slicer slice planes or planes defined by three landmarks on a model), reporting pitch/yaw/roll angles and their complements, and saving/loading plane positions. It targets dental/craniofacial shape analysis users (tier 1, DCBIA-OrthoLab).
- **flash-lite**: The AnglePlanes extension provides a 3D Slicer scripted module to calculate angles between planes defined by Slicer slice nodes or custom landmarks placed on 3D surface models.
- **haiku**: Angle Planes is a Slicer scripted module (Quantification/Shape Analysis) that computes angles between two planes, each defined either from Slicer's built-in slice planes or from three fiducial landmarks on a model. It is aimed at orthodontic and craniofacial researchers who need angular measurements between anatomical planes.

## Disagreements (start here)

### D1. Adding a landmark before any plane exists raises KeyError in updateAllLandmarkComboBox
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote verified) [`AnglePlanes/AnglePlanes.py:1107`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/AnglePlanes.py#L1107): onPointAddedEvent (line 1027) calls updateAllLandmarkComboBox for every new landmark. If no plane has been created yet, selectPlaneForMidPoint is empty and planeControlsDictionary[''] raises KeyError inside a VTK observer callback, so the landmark bookkeeping (landmarkDescription) is left half-updated and the user sees a Python error in the console. The same unguarded lookup exists in onChangeMiddlePointFiducialNode (lines 272-275).
  ```
          key = self.interface.selectPlaneForMidPoint.currentText
          plane = self.interface.planeControlsDictionary[key]
  ```
  Suggestion: Return early when the combo box text is empty or the key is not in planeControlsDictionary.

### D2. Module help text says the module is an unusable alpha
partial; category utility; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (minor, high confidence, quote verified) [`AnglePlanes/AnglePlanes.py:28`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/AnglePlanes.py#L28): The module help shown to users states the module is unusable, which contradicts the working UI and discourages use, while README.md (13 lines) gives no workflow, no sample data and no statement that the computed angles are not a validated clinical measurement. For a quantification tool used in craniofacial analysis this leaves users without guidance on correctness or limitations.
  ```
              This is an alpha version of the module.
              It can't be used for the moment.
  ```
  Suggestion: Update the help text to describe the actual workflow, add a short tutorial with sample data, and add a research-use-only disclaimer.
- **haiku** (major, high confidence, quote verified) [`AnglePlanes/AnglePlanes.py:28`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/AnglePlanes.py#L28): The module's own help text tells users the module is alpha and 'can't be used for the moment'. Users who open it from the Extension Manager see this text, which signals that the module is not yet functional for analysis. The README has no usage instructions or sample data.
  ```
  This is an alpha version of the module.
                It can't be used for the moment.
  ```
  Suggestion: Update the help text to match the current state, add a short tutorial in README.md (inputs, landmark placement, plane definition, angle output), and document any validation or intended-use limits.

### D3. Plane files are loaded with pickle.load, allowing code execution from a shared file
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`AnglePlanes/AnglePlanes.py:1582`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/AnglePlanes.py#L1582): The 'Load planes' button (connected at line 142) opens any file the user picks and unpickles it. A .p file received from a colleague, a course or a data-sharing site can execute arbitrary Python with the user's privileges as soon as it is opened; the saved content is only a dict of 4x4 matrices, so pickle is not needed. The UI even describes the format as a text file ('Save the positions of the red/green/yelow planes as a txt file', AnglePlanes.ui:493), which makes users less suspicious of the binary file they are asked to open.
  ```
              fileObj = open(filename, "rb")
              tempDictionary = pickle.load(fileObj)
  ```
  Suggestion: Serialize the matrices as JSON (json.dump/json.load) and keep the .json/.txt extension; if legacy .p files must be read, refuse them or warn explicitly that pickle files can run code.
- **haiku** (major, high confidence, quote verified) [`AnglePlanes/AnglePlanes.py:1582`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/AnglePlanes.py#L1582): readPlanes() opens a user-chosen file in binary mode and calls pickle.load on it. Unpickling is code execution: a .p file shared by a colleague or downloaded from the internet can run arbitrary Python inside Slicer when the user clicks 'Read planes'. The feature only needs a dict of 3x4 matrices, so JSON or NumPy text would avoid the risk.
  ```
  fileObj = open(filename, "rb")
              tempDictionary = pickle.load(fileObj)
  ```
  Suggestion: Replace pickle with JSON (or a validated numeric format) for saving and loading plane matrices, validate shape and type of loaded values, and use a with-block for file handling.

### D4. nodeRemovedCallback removes all DisplayModifiedEvent observers of a model node
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`AnglePlanes/AnglePlanes.py:209`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/AnglePlanes.py#L209): When any model node is removed from the scene, this callback strips every observer of DisplayModifiedEvent on that node, not just the one added at line 201. Other loaded modules (and Slicer internals) that observe display changes on that node lose their callbacks, which can leave other extensions in an inconsistent state. The same pattern is used for the scene-level observers added directly with AddObserver at line 144, which cleanup() never removes.
  ```
              callData.RemoveObservers(callData.DisplayModifiedEvent)
  ```
  Suggestion: Store the observer tag returned by AddObserver and remove it with RemoveObserver(tag); register the scene observer through VTKObservationMixin.addObserver so cleanup() removes it.

### D5. time.sleep(0.08) inside the point-modified observer freezes the GUI and can lose the observer
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified, other lines) [`AnglePlanes/AnglePlanes.py:1066`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/AnglePlanes.py#L1066): Every landmark drag fires onPointModifiedEvent, which removes its own observer, does surface projection and ROI recomputation on the GUI thread, then sleeps 80 ms before re-adding the observer. Dragging a landmark therefore stutters the 3D view, and if any call in between raises (e.g. projectOnSurface on a model without polydata, or findROI on a missing hardenModelID) the observer is never re-added and landmark editing silently stops working for the rest of the session.
  ```
          time.sleep(0.08)
          # Add the observer again
          PointModifiedEventTag = obj.AddObserver(obj.PointModifiedEvent, self.onPointModifiedEvent)
  ```
  Suggestion: Do not sleep in the callback; guard the body with try/finally so the observer is always restored, and debounce with a QTimer.singleShot(0, ...) or a short QTimer instead of blocking.
- **haiku** (minor, medium confidence, quote verified) [`AnglePlanes/AnglePlanes.py:1066`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/AnglePlanes.py#L1066): Every fiducial move blocks the Qt event loop for 80 ms, which makes the UI feel unresponsive during markup editing. The observer is also removed and re-added around the sleep, so events that arrive during the sleep can be lost.
  ```
  time.sleep(0.08)
          # Add the observer again
  ```
  Suggestion: Remove the sleep and use a debounced QTimer or a guard flag so that re-entrant callbacks are handled without blocking.

### D6. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D7. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D8. Rating of utility
rating dispute; category utility; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern


## Findings from some reviewers

### Catalog pins a moving branch instead of a commit
minor; packaging; raised by haiku; **quote not found in source**
- **haiku** (minor, high confidence, quote file not found) [`AnglePlanesExtension.json:1`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanesExtension.json#L1): scm_revision is 'master', so the index builds whatever is at the tip of the branch rather than the reviewed source. Branch references are allowed by policy, but the reviewed commit (e3428a7) is not what the entry will fetch, and later changes will not be reviewed.
  ```
  "scm_revision": "master",
  ```
  Suggestion: Pin scm_revision to the reviewed commit or a release tag, and re-review on updates.

### Category mismatch between CMake metadata and module metadata
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`AnglePlanes/AnglePlanes.py:20`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/AnglePlanes.py#L20): The extension metadata says 'Shape Analysis' while the module's ScriptedLoadableModule metadata says 'Quantification'. Users see different categories depending on where they look, and the catalog category may not match the module's placement in Slicer's module menu.
  ```
  parent.categories = ["Quantification"]
  ```
  Suggestion: Align parent.categories with EXTENSION_CATEGORY, or confirm that the difference is intentional.

### Hidden harden copies are added to the scene and saved with it
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified, other lines) [`AnglePlanes/AnglePlanes.py:810`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/AnglePlanes.py#L810): createIntermediateHardenModel deep-copies every visible model into a hidden node that is not marked SetSaveWithScene(False) (contrast with the helper volumes at line 472). These duplicates are written into the .mrml scene, roughly doubling scene size and confusing users who inspect the saved file. Line 811 also calls AddNode on a node that may already be in the scene when the copy was found by name.
  ```
          hardenModel.HideFromEditorsOn()
          slicer.mrmlScene.AddNode(hardenModel)
  ```
  Suggestion: Call hardenModel.SetSaveWithScene(False) and only AddNode when the node is not already in the scene.

### JSON stored in node attributes is corrupted by naive quote replacement
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`AnglePlanes/AnglePlanes.py:1602`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/AnglePlanes.py#L1602): encodeJSON/decodeJSON swap double quotes for single quotes and back. Any landmark label or attribute value containing an apostrophe (e.g. a patient or operator name typed into a markup label) produces a string that json.loads cannot parse, raising an exception inside the point-added/modified observers and leaving the landmark bookkeeping inconsistent.
  ```
          encodedString = json.dumps(input)
          encodedString = encodedString.replace('\"', '\'')
  ```
  Suggestion: Store the JSON string unmodified (json.dumps output is already a valid attribute string) and drop the quote replacement.

### Registered unittest appears unable to run
minor; packaging; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`AnglePlanes/AnglePlanes.py:1651`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/AnglePlanes.py#L1651): AnglePlanes/CMakeLists.txt:28 registers this class with slicer_add_python_unittest, but the test uses the widget class object rather than a widget instance, so widget.logic (an instance attribute set in setup()) is not available and the test errors out. It also writes 'test.p' into the current working directory instead of a temporary directory. The test therefore does not provide the CI signal it appears to provide.
  ```
          widget = slicer.modules.AnglePlanesWidget
  
          self.delayDisplay('Saving planes')
          widget.logic.savePlanes("test.p")
  ```
  Suggestion: Instantiate the widget (slicer.util.selectModule / widgetRepresentation) or test AnglePlanesLogic directly, and write temporary files under slicer.app.temporaryPath.

### Test downloads model data over plain HTTP without integrity check
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`AnglePlanes/AnglePlanes.py:1631`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/AnglePlanes.py#L1631): AnglePlanesTest.downloaddata() fetches two .vtk models over unencrypted HTTP into slicer.app.temporaryPath and loads them with slicer.util.loadModel. A network attacker (or a compromised/repurposed midas item) can substitute the payload that is parsed by the VTK reader during CI and on any developer machine running the test. Impact is limited to test data, but there is no checksum or HTTPS.
  ```
              ('http://slicer.kitware.com/midas3/download?items=213632', '01.vtk', slicer.util.loadModel),
              ('http://slicer.kitware.com/midas3/download?items=213633', '02.vtk', slicer.util.loadModel),
  ```
  Suggestion: Use https:// URLs and verify a SHA256 of each downloaded file before loading, or ship a tiny synthetic model in the test instead of downloading.
- **haiku** (minor, high confidence, quote verified) [`AnglePlanes/AnglePlanes.py:1631`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/AnglePlanes.py#L1631): The sole test downloads sample meshes over http (not https) from a legacy host, and the CTest registration is commented out. The test cannot run offline, and the integrity of the downloaded data is not verified. Automated validation of the angle computation is therefore absent.
  ```
  ('http://slicer.kitware.com/midas3/download?items=213632', '01.vtk', slicer.util.loadModel),
  ```
  Suggestion: Use https, pin a checksum for the sample data, or add small bundled test data. Re-enable the CTest registration in AnglePlanes/Testing/Python/CMakeLists.txt.

### Use of unsafe pickle deserialization
minor; soundness; raised by flash-lite; **quote not found in source**
- **flash-lite** (minor, high confidence, quote quote not found) [`AnglePlanes/AnglePlanes.py:5`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/AnglePlanes.py#L5): The module uses Python's built-in `pickle` module to serialize and deserialize plane configurations (`pickle.dump` / `pickle.load`), which is an insecure deserialization mechanism if untrusted pickle files are loaded by the user. While this is initiated via user-facing file dialogs, it's a soundness/safety practice worth noting in Slicer scripted modules.
  ```
  5  import pickle
  ```
  Suggestion: Consider using JSON or another safe serialization format instead of pickle for storing user settings and plane matrices.

### acos() called without clamping the normalized dot product
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`AnglePlanes/AnglePlanes.py:1236`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/AnglePlanes.py#L1236): For nearly parallel or antiparallel normals, floating-point error can push the ratio slightly outside [-1, 1] and math.acos raises ValueError, aborting the angle computation with a traceback instead of reporting 0 or 180 degrees. The per-axis blocks below (lines 1256, 1280, 1306) only guard the upper bound with 'inter >= [[0.99999]]' and do not guard the lower bound.
  ```
          angle = acos(scalar_product / (norm1 * norm2))
  ```
  Suggestion: Clamp with min(1.0, max(-1.0, value)) before acos, and use plain floats instead of 1x1 numpy matrices for the comparison.

### cmake_minimum_required(VERSION 2.8.9) is rejected by CMake 4.x
minor; packaging; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`CMakeLists.txt:1`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/CMakeLists.txt#L1): CMake 4.0 removed compatibility with cmake_minimum_required values below 3.5, so configuring this extension fails outright on any build machine with a current CMake. Even on CMake 3.x it emits deprecation warnings. The rest of the entry (scm_url, build_subdirectory '.', empty build_dependencies) is consistent and the referenced files exist.
  ```
  cmake_minimum_required(VERSION 2.8.9)
  ```
  Suggestion: Raise the minimum to at least 3.5 (Slicer's own minimum) in both CMakeLists.txt files.

### macOS .DS_Store metadata files committed
minor; packaging; raised by deepseek, haiku; **quote not found in source**
- **deepseek** (info, high confidence, quote no quote) [`AnglePlanes/.DS_Store:1`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/.DS_Store#L1): AnglePlanes/.DS_Store and AnglePlanes/Resources/.DS_Store (6148 bytes each) are macOS metadata committed to the repository, and AnglePlanes.png / AnglePlanesExtension.png duplicate Resources/Icons/AnglePlanes.png. Resources/Icons/MarkupsAddFiducial.png is not installed by CMake and is not referenced by the module code. None of this affects loading, but it is repository noise.
  Suggestion: Remove the .DS_Store files, add them to .gitignore, and drop the unused icon or install it if it is meant to be used.
- **haiku** (minor, high confidence, quote quote not found) [`AnglePlanes/.DS_Store:1`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/.DS_Store#L1): Finder metadata files are committed to the repository and included in the source tree. They are noise, and they leak the author's local folder layout and view settings. The .gitignore should exclude them.
  ```
  AnglePlanes/.DS_Store  (6148 bytes, binary)
  AnglePlanes/Resources/.DS_Store  (6148 bytes, binary)
  ```
  Suggestion: Delete the .DS_Store files and add '.DS_Store' to .gitignore.

### onCloseScene removes model nodes by name instead of the internal harden copies
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`AnglePlanes/AnglePlanes.py:516`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/AnglePlanes.py#L516): The internal copies are named 'SurfaceRegistration_<name>_hardenCopy_<pid>' (line 806), so GetNodesByName(model.GetName()) returns the user's own model (or another node that happens to share the name), and that node is removed. The intended harden copies are never cleaned up, and a user model that shares a name with another node can be deleted. Impact is limited because this runs on EndCloseEvent, but the logic is inverted.
  ```
              hardenModel = slicer.mrmlScene.GetNodesByName(model.GetName()).GetItemAsObject(0)
              slicer.mrmlScene.RemoveNode(hardenModel)
  ```
  Suggestion: Track the harden copy node IDs (or use a dedicated name prefix) and remove exactly those nodes; do not look nodes up by the source model's name.
- **haiku** (minor, low confidence, quote verified) [`AnglePlanes/AnglePlanes.py:516`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/AnglePlanes.py#L516): onCloseScene finds nodes by the model's name and removes the first match. That match may be the user's original model rather than the intermediate 'hardenCopy' node, so the wrong node could be removed. Whether this fires depends on whether models are still present at EndCloseEvent, which I could not verify.
  ```
  hardenModel = slicer.mrmlScene.GetNodesByName(model.GetName()).GetItemAsObject(0)
              slicer.mrmlScene.RemoveNode(hardenModel)
  ```
  Suggestion: Track the intermediate harden nodes by ID (store their IDs in the logic) and remove only those nodes, never nodes located by display name.

### License appendix still has template placeholders
info; license; raised by haiku
- **haiku** (info, high confidence, quote verified) [`LICENSE.txt:190`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/LICENSE.txt#L190): LICENSE.txt is the unmodified Apache 2.0 text, and the copyright notice in the appendix still reads as a placeholder. This does not block distribution, but attribution is unclear.
  ```
  Copyright [yyyy] [name of copyright owner]
  ```
  Suggestion: Fill in the copyright holder and year in the appendix, or add a NOTICE file.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Reviewed the full source at the catalog revision (AnglePlanes.py, both .ui files, CMake files, LICENSE, README). No telemetry, no package installation, no obfuscation, Apache-2.0 license present, and CMake installs every file the module loads. Main problems are soundness and one safety issue: "Load planes" deserializes a user-chosen file with pickle (arbitrary code execution from a shared file), the bundled test downloads models over plain HTTP, and several GUI-thread/observer bugs (time.sleep in a point-modified callback, RemoveObservers wiping other modules' observers, KeyError when adding a landmark before any plane exists). Documentation is thin and the module help text still says it "can't be used".
Not checked: Could not verify the exact source revision e3428a7e0d4f86c43e39ffa4c759cb79f6783 against the upstream repository (no network access); the review is based on the file contents provided for that revision.; Could not run the extension or its test in Slicer, so runtime behaviour (e.g. whether the registered unittest actually fails, and whether the KeyError path is reached in practice) is inferred from reading the code.; Could not check CI/build results for this extension or the license/terms of the test data hosted at slicer.kitware.com/midas3 (items 213632, 213633).; Could not inspect the binary PNG icons or .DS_Store files for embedded content.
Questions for the author: Why are plane positions stored with pickle rather than JSON, and can the format be changed to JSON (or at least refuse to unpickle files) before users start exchanging these files?; Is the registered unittest (AnglePlanesTest) actually executed in CI, and does it pass? It appears to use the widget class instead of an instance.; Should the hidden 'SurfaceRegistration_*_hardenCopy_*' nodes be excluded from the saved scene (SetSaveWithScene(False))?; Can the test data be fetched over HTTPS with a checksum, or replaced by a small synthetic model?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
The AnglePlanesExtension is a well-structured 3D Slicer scripted module for calculating angles between planes. It follows Slicer module conventions, includes unit tests, uses Apache 2.0 licensing, and does not alter the shared Python environment or introduce safety hazards.

🟢 Recommend merge
Not checked: Exact behavior of C++ UI loading and Slicer layout manager in live runtime beyond unit tests.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
The module is a single-file ScriptedLoadableModule with an Apache-2.0 LICENSE.txt, no pip installs, no network use in the module code, and no startup side effects, so the environment and safety picture is mostly clean. The main concerns are (1) readPlanes() unpickles a user-selected file, which can execute code if the file is untrusted; (2) the catalog pins the branch "master" rather than a commit; (3) the module's own help text says it is an alpha that "can't be used for the moment", and the README is minimal. Scene-close code that removes nodes by name is fragile. I could not run Slicer or fetch the source revision, so behaviour is judged from the listed files only.
Not checked: The source revision e3428a7 and the live 'master' branch were not fetched; the file contents are taken from the review bundle only.; The .ui files (Resources/UI/AnglePlanes.ui, PlaneControl.ui) and icon files were not read, so widget-level behaviour and resource references are unverified.; Slicer runtime behaviour (scene-close ordering, observer lifetimes, widget loading) was not run; the test suite was not executed.; Git history and maintenance activity, upstream issues, and the commit-level diff against any previous catalog revision were not available.; The external test data at slicer.kitware.com was not fetched or checked against a checksum.

