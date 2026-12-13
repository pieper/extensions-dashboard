# AI review: CMFreg

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/DCBIA-OrthoLab/CMFreg.git at commit `fad328b405d3bb6a793b1e2464e120ef5dbf73bb`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2026-12-13T05:13:50Z; cost $0.09

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | minor |
| environment | ok | ok | ok |
| packaging | ok | ok | minor |
| license | ok | ok | ok |
| soundness | minor | ok | concern |
| utility | minor | ok | minor |
| **overall** | minor issues | no concerns | minor issues |

## What each reviewer says the extension does

- **deepseek**: CMFreg is a cranio-maxillofacial registration toolkit for 3D Slicer: seven C++ command-line modules (voxel-based Growing/NonGrowing registration, Downsize, MaskCreation, LabelAddition, LabelExtraction, ApplyMatrix) plus a Python "Surface Registration" module for landmark-, surface- (ICP) and ROI-based model registration. It targets clinicians and researchers doing longitudinal CBCT/model superimposition in orthodontics and maxillofacial surgery.
- **flash-lite**: CMFreg is a 3D Slicer extension that provides tools for cranio-maxillofacial registration, including surface registration, ROI-based registration, fiducial registration, and various CLI utility modules for image down-scaling, mask creation, and matrix application.
- **haiku**: CMFreg is a Slicer extension for cranio-maxillofacial (CMF) registration of baseline and follow-up scans. It bundles CLI wrappers (Growing, NonGrowing, Downsize, MaskCreation, LabelAddition, LabelExtraction, ApplyMatrix) around BRAINSFit and ResampleScalarVectorDWIVolume, plus a scripted Surface Registration module (ICP and landmark-based) for clinicians and researchers.

## Automatic checks (no AI; no vote removes these)

- **check**: Runs code built at run time (exec/eval), [`SurfaceRegistration/SurfaceRegistration.py:60`](https://github.com/DCBIA-OrthoLab/CMFreg/blob/fad328b405d3bb6a793b1e2464e120ef5dbf73bb/SurfaceRegistration/SurfaceRegistration.py#L60): `scriptedModulesPath = eval('slicer.modules.%s.path' % moduleName.lower())`
- **check**: Downloads over plain HTTP (slicer.kitware.com), [`SurfaceRegistration/SurfaceRegistration.py:1375`](https://github.com/DCBIA-OrthoLab/CMFreg/blob/fad328b405d3bb6a793b1e2464e120ef5dbf73bb/SurfaceRegistration/SurfaceRegistration.py#L1375): `('http://slicer.kitware.com/midas3/download?items=213632', '01.vtk', slicer.util.loadModel),`
- **check**: Downloads over plain HTTP (slicer.kitware.com), [`SurfaceRegistration/SurfaceRegistration.py:1376`](https://github.com/DCBIA-OrthoLab/CMFreg/blob/fad328b405d3bb6a793b1e2464e120ef5dbf73bb/SurfaceRegistration/SurfaceRegistration.py#L1376): `('http://slicer.kitware.com/midas3/download?items=213633', '02.vtk', slicer.util.loadModel),`
- **check**: Downloads over plain HTTP (slicer.kitware.com), [`SurfaceRegistration/SurfaceRegistration.py:1377`](https://github.com/DCBIA-OrthoLab/CMFreg/blob/fad328b405d3bb6a793b1e2464e120ef5dbf73bb/SurfaceRegistration/SurfaceRegistration.py#L1377): `('http://slicer.kitware.com/midas3/download?items=227775', 'surfaceTransform.h5',`

## Disagreements (start here)

### D1. onCloseScene removes the first node sharing each model's name, which may not be the harden copy
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **real, minor (3 of 3)**
- **deepseek** (minor, medium confidence, quote verified) [`SurfaceRegistration/SurfaceRegistration.py:232`](https://github.com/DCBIA-OrthoLab/CMFreg/blob/fad328b405d3bb6a793b1e2464e120ef5dbf73bb/SurfaceRegistration/SurfaceRegistration.py#L232): The handler looks up a node by the model's own name (so it resolves to the model itself, not the 'SurfaceRegistration_<name>_hardenCopy_<pid>' node it intends to clean up) and removes it. It is registered on EndCloseEvent (line 179), by which point the scene has already been cleared, so today the loop is effectively a no-op; if the event were ever changed to CloseEvent this would delete the user's own model nodes. Either way the cleanup logic is wrong.
  ```
  hardenModel = slicer.mrmlScene.GetNodesByName(model.GetName()).GetItemAsObject(0)
              slicer.mrmlScene.RemoveNode(hardenModel)
  ```
  Suggestion: Track the harden-copy node IDs created by createIntermediateHardenModel and remove exactly those, or drop the handler and rely on scene clearing.
- **haiku** (major, medium confidence, quote verified) [`SurfaceRegistration/SurfaceRegistration.py:232`](https://github.com/DCBIA-OrthoLab/CMFreg/blob/fad328b405d3bb6a793b1e2464e120ef5dbf73bb/SurfaceRegistration/SurfaceRegistration.py#L232): The loop iterates over every vtkMRMLModelNode and removes the first node whose name equals the model's name. The harden copies are named 'SurfaceRegistration_<name>_hardenCopy_<pid>', so a user model whose name matches is not guaranteed to be skipped. The code runs on EndCloseEvent, so the practical impact is limited, but it can remove the wrong node and does not check that the node is a module-created copy. It also does not handle a None result from GetItemAsObject.
  ```
  hardenModel = slicer.mrmlScene.GetNodesByName(model.GetName()).GetItemAsObject(0)
              slicer.mrmlScene.RemoveNode(hardenModel)
  ```
  Suggestion: Track the harden copy IDs the module created (for example via an attribute or a stored list) and remove only those, after checking the node name pattern and HideFromEditors state.
- haiku on re-check: **rating minor**: Verified in SurfaceRegistration/SurfaceRegistration.py:226-233. The loop iterates over all vtkMRMLModelNode objects and calls `slicer.mrmlScene.GetNodesByName(model.GetName()).GetItemAsObject(0)`, so it looks up the model by its own name, not the `SurfaceRegistration_<name>_hardenCopy_<pid>` name used at line 748 and line 756. It then removes whatever node comes back first. The lookup therefore resolves to the model itself or to a same-named user node, so the cleanup is wrong as written. Registration at line 179 is `AddObserver(slicer.mrmlScene.EndCloseEvent, self.onCloseScene)`. By the time EndCloseEvent fires, the scene has normally been cleared, so the model list should be empty and the loop should do nothing in ordinary use. That makes the damage path unlikely, not impossible. It is not a safety block, since it needs a non-clearing close path and the module does not overwrite user files on purpose. The haiku 'major' rating overstates it. The unguarded `RemoveNode(None)` and the wrong-name lookup are soundness bugs with no ordinary-use harm, so `minor` fits. The code runs on EndCloseEvent, so the module's own harden copies are generally gone by then. I did not verify Slicer's ex
- flash-lite on re-check: **rating minor**: In SurfaceRegistration/SurfaceRegistration.py:226-233, onCloseScene loops over all vtkMRMLModelNodes and calls GetNodesByName(model.GetName()), which finds the model itself rather than the harden copy. This is a sound coding bug of minor severity.
- deepseek on re-check: **real: yes, minor**: Verified in SurfaceRegistration/SurfaceRegistration.py:226-233: `def onCloseScene(self, obj, event):` then `list = slicer.mrmlScene.GetNodesByClass("vtkMRMLModelNode")` and inside the loop `hardenModel = slicer.mrmlScene.GetNodesByName(model.GetName()).GetItemAsObject(0)` / `slicer.mrmlScene.RemoveNode(hardenModel)`. The harden copies are created with a different name at lines 748-756: `hardenModel = slicer.mrmlScene.GetNodesByName("SurfaceRegistration_" + model.GetName() + "_hardenCopy_" + str(` ... `hardenModel.SetName("SurfaceRegistration_" + model.GetName() + "_hardenCopy_" + str(slicer.app.applicationPid()))`, so the lookup by the model's own name can never resolve to the intended copy; it resolves to a node named like the model itself (typically the model, or another user node with that name) and removes it. The handler is registered on EndCloseEvent (line 179: `self.sceneCloseTag = slicer.mrmlScene.AddObserver(slicer.mrmlScene.EndCloseEvent, self.onCloseScene)`), which fires after the scene has been cleared, so in ordinary use the node list is empty and the loop is a no-op; the harden copies are therefore simply never cleaned up. No concrete path to user data loss today, so 

### D2. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: minor (minor, minor, minor)**
Ratings: deepseek minor, flash-lite ok, haiku concern
- haiku on re-check: **rating minor**: The soundness concerns I could confirm are ordinary bugs, not harm. (1) The D1 cleanup at SurfaceRegistration/SurfaceRegistration.py:226-233 has the wrong lookup and no None guard. (2) In enter(), lines 201-202 do `if fixedFidlist: if fixedFidlist.GetAttribute("connectedModelID") != fixedModel.GetID():` with no check that `fixedModel` is non-None, so a fiducial list selected with no model would raise AttributeError. The same pattern is at lines 206-207 for movingModel. (3) Line 223 indexes `landmarkDescription[markupID]` with no key check, which can raise KeyError on a mismatched JSON attribute. These are ordinary robustness defects that would surface as Python errors in the GUI, and I found no concrete path to data loss or exposure. That supports `minor`, not `concern`. The haiku 'concern' is defensible only if the None-dereference paths are common in normal workflow, which I did not establish. The flash-lite 'ok' understates the unguarded paths. I did not run the code, so the reachability of the None-dereference cases is inferred from reading the code.
- flash-lite on re-check: **rating minor**: Soundness has a minor bug in the scene close handler, so minor is the appropriate rating.
- deepseek on re-check: **rating minor**: I read SurfaceRegistration/SurfaceRegistration.py lines 1-560, 700-880, 1340-1420 and 1600-1837 (the C++ modules, CMakeLists.txt, README and LICENSE were not inspected for this item). The module is a normal ScriptedLoadableModule with a working logic class, ICP/fiducial/ROI registration, and a test class with unit and end-to-end tests, so it broadly does what it claims. The defects I found are ordinary bugs and convention violations rather than anything that breaks the module: the wrong-name cleanup in onCloseScene (lines 226-233, see D1); no `cleanup()` method anywhere in the file (search for 'def cleanup' returns nothing), so the scene observer added at line 179 and the model observers added at line 853 (`modelModifieTagEvent = inputModel.AddObserver(inputModel.TransformModifiedEvent, self.onModelModified)`) are never removed on widget teardown; bare `except: pass` around observer removal at lines 432-435 and 447-450; `eval('slicer.modules.%s.path' % moduleName.lower())` at line 60 (constant string, not user input); and long work on the GUI thread, e.g. `slicer.cli.run(fiducialRegistration, None, parameters, wait_for_completion=True)` at line 717 and the synchronous `icp.Update()


## Findings from some reviewers

### BRAINSFit arguments passed as single argv entries containing spaces
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`Growing/Growing.cxx:186`](https://github.com/DCBIA-OrthoLab/CMFreg/blob/fad328b405d3bb6a793b1e2464e120ef5dbf73bb/Growing/Growing.cxx#L186): Each option and its value are pushed as one string, which is passed to itksysProcess without shell splitting. Whether BRAINSFit parses this correctly depends on its argument handling; if it does not, the registration silently runs with default parameters. Affected lines include 186-187, 191-192, 196-197, 218-219 and the NonGrowing equivalents.
  ```
  		args.push_back("--minimumStepLength 0.0000001");
  		args.push_back("--numberOfIterations 10000");
  ```
  Suggestion: Push the flag and its value as separate argv entries, e.g. '--minimumStepLength' then '0.0000001'.

### CLI wrappers ignore subprocess exit codes and report success
minor; soundness; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`Growing/Growing.cxx:211`](https://github.com/DCBIA-OrthoLab/CMFreg/blob/fad328b405d3bb6a793b1e2464e120ef5dbf73bb/Growing/Growing.cxx#L211): Run() returns the child exit status, but the return value is discarded for BRAINSFit and ResampleScalarVectorDWIVolume calls. main() returns EXIT_SUCCESS even if registration failed. The Python side then uses a stale or missing transform without the user being told. NonGrowing.cxx has the same pattern.
  ```
  	Run(args,0);
  	
  	std::vector<const char*> args2;
  ```
  Suggestion: Check each Run() return value, return EXIT_FAILURE on error, and surface the failure in the Slicer UI.

### ICP and a sleep run on the GUI thread without progress reporting
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`SurfaceRegistration/SurfaceRegistration.py:736`](https://github.com/DCBIA-OrthoLab/CMFreg/blob/fad328b405d3bb6a793b1e2464e120ef5dbf73bb/SurfaceRegistration/SurfaceRegistration.py#L736): onComputeButton() -> applySurfaceRegistration() -> runICP() executes vtkIterativeClosestPointTransform synchronously in the GUI thread with up to 2000 iterations over full surface meshes, so Slicer freezes with no progress bar or cancel option. Similarly, onPointModifiedEvent calls time.sleep(0.08) (line 1078) on every landmark drag, adding visible lag.
  ```
  icp.SetMaximumNumberOfIterations(numberOfIterations)
          icp.SetMaximumMeanDistance(maxDistance)
          icp.SetMaximumNumberOfLandmarks(numberOfLandmarks)
          icp.SetCheckMeanDistance(int(checkMeanDistance))
          icp.SetStartByMatchingCentroids(int(matchCentroids))
          icp.Update()
  ```
  Suggestion: Run the ICP in a background thread or via a CLI with progress reporting, and remove the sleep in favour of a re-entrancy guard.

### JSON state stored in node attributes by swapping quotes is fragile
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`SurfaceRegistration/SurfaceRegistration.py:1358`](https://github.com/DCBIA-OrthoLab/CMFreg/blob/fad328b405d3bb6a793b1e2464e120ef5dbf73bb/SurfaceRegistration/SurfaceRegistration.py#L1358): encodeJSON replaces every double quote with a single quote and decodeJSON reverses it, so any landmark label or attribute value containing an apostrophe (e.g. "patient's condyle") produces invalid JSON and json.loads raises, breaking the landmark bookkeeping stored in the node attribute. Slicer node attributes can hold JSON directly, so the transformation is unnecessary.
  ```
  encodedString = encodedString.replace('\"', '\'')
  ```
  Suggestion: Store json.dumps(...) verbatim and parse with json.loads without quote substitution.

### No clinical-use disclaimer and no tests for the C++ CLIs
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`README.md:4`](https://github.com/DCBIA-OrthoLab/CMFreg/blob/fad328b405d3bb6a793b1e2464e120ef5dbf73bb/README.md#L4): The extension performs registration used to plan orthognathic/maxillofacial treatment, but the README and module help text carry no statement that results must be verified by a clinician and are not a medical device. Additionally, all seven C++ CLI CMakeLists have their BUILD_TESTING blocks commented out (e.g. Growing/CMakeLists.txt:20-22), so only the Python module is covered by tests.
  ```
  Cranio-Maxillofacial registration
  ```
  Suggestion: Add a short clinical-use disclaimer to README.md and the module acknowledgement/help text, and enable at least smoke tests for the CLIs.

### Self-test downloads sample data over plain HTTP without integrity check
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`SurfaceRegistration/SurfaceRegistration.py:1375`](https://github.com/DCBIA-OrthoLab/CMFreg/blob/fad328b405d3bb6a793b1e2464e120ef5dbf73bb/SurfaceRegistration/SurfaceRegistration.py#L1375): downloaddata() is only invoked from SurfaceRegistrationTest.runTest(), i.e. when the module's self-test is run, not during normal use. The payloads are a VTK model and three HDF5 transforms loaded through slicer.util.loadModel/loadTransform, so no code is executed; the risk is limited to a network attacker substituting test data over unencrypted HTTP, which would only corrupt test results. Still, plain HTTP and no checksum is below current Slicer practice.
  ```
  ('http://slicer.kitware.com/midas3/download?items=213632', '01.vtk', slicer.util.loadModel),
  ```
  Suggestion: Switch the URLs to https:// and, if possible, verify a checksum before loading.
- **haiku** (minor, high confidence, quote verified) [`SurfaceRegistration/SurfaceRegistration.py:1375`](https://github.com/DCBIA-OrthoLab/CMFreg/blob/fad328b405d3bb6a793b1e2464e120ef5dbf73bb/SurfaceRegistration/SurfaceRegistration.py#L1375): These URLs are used only by the self-test downloader (downloaddata) and are not reached during normal module use. Over plain HTTP, the downloaded VTK/H5 files could be altered in transit, and they are then loaded into the scene. Impact is limited to developers running tests. Looks like an outdated URL, not deliberate.
  ```
  ('http://slicer.kitware.com/midas3/download?items=213632', '01.vtk', slicer.util.loadModel),
              ('http://slicer.kitware.com/midas3/download?items=213633', '02.vtk', slicer.util.loadModel),
  ```
  Suggestion: Use HTTPS and verify checksums, or host the test data in a maintained location (for example the SlicerTestingData or a data-store extension).

### enter() dereferences the fixed/moving model without a None check
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`SurfaceRegistration/SurfaceRegistration.py:202`](https://github.com/DCBIA-OrthoLab/CMFreg/blob/fad328b405d3bb6a793b1e2464e120ef5dbf73bb/SurfaceRegistration/SurfaceRegistration.py#L202): If a fiducial list is selected but the corresponding model selector is empty (fixedModel is None), GetID() raises AttributeError and the module fails to enter, leaving the widget in a broken state. The same pattern appears in undoDisplay (line 799) where parentTrans may be None.
  ```
  if fixedFidlist.GetAttribute("connectedModelID") != fixedModel.GetID():
  ```
  Suggestion: Guard both branches with 'if fixedFidlist and fixedModel:' and 'if parentTrans:' before dereferencing.

### eval() used to look up the module path (flagged by automatic check)
minor; safety; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`SurfaceRegistration/SurfaceRegistration.py:60`](https://github.com/DCBIA-OrthoLab/CMFreg/blob/fad328b405d3bb6a793b1e2464e120ef5dbf73bb/SurfaceRegistration/SurfaceRegistration.py#L60): moduleName is the literal 'SurfaceRegistration' assigned on the previous line, so the evaluated expression is always 'slicer.modules.surfaceregistration.path'. No user or file input reaches eval, so there is no injection path. It is a style problem (getattr(slicer.modules, name).path would be cleaner), not a safety defect.
  ```
  scriptedModulesPath = eval('slicer.modules.%s.path' % moduleName.lower())
  ```
  Suggestion: Replace with getattr(slicer.modules, moduleName.lower()).path or use slicer.modules.<name>.path directly.
- **haiku** (minor, high confidence, quote verified) [`SurfaceRegistration/SurfaceRegistration.py:59`](https://github.com/DCBIA-OrthoLab/CMFreg/blob/fad328b405d3bb6a793b1e2464e120ef5dbf73bb/SurfaceRegistration/SurfaceRegistration.py#L59): moduleName is a hardcoded literal, so the eval has no external input and no injection path. It is an unnecessary and misleading use of eval. It looks like a harmless mistake, not concealed behavior.
  ```
  moduleName = 'SurfaceRegistration'
          scriptedModulesPath = eval('slicer.modules.%s.path' % moduleName.lower())
  ```
  Suggestion: Replace with getattr(slicer.modules, moduleName.lower()).path.

### hideAllModels skips the first three model nodes by hard-coded index
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`SurfaceRegistration/SurfaceRegistration.py:1151`](https://github.com/DCBIA-OrthoLab/CMFreg/blob/fad328b405d3bb6a793b1e2464e120ef5dbf73bb/SurfaceRegistration/SurfaceRegistration.py#L1151): displayModels() calls hideAllModels() on every model/landmark selection change, which turns off the visibility of every model node except the first three in the scene. Users who have other models loaded (e.g. a reference scan) will see them silently disappear from the 3D view whenever they pick a fixed/moving model. This is a usability bug, not data loss.
  ```
  for i in range(3, numNodes):
  ```
  Suggestion: Iterate over all model nodes and only skip the nodes the module itself created (harden copies), identified by ID rather than by index.
- **haiku** (minor, medium confidence, quote verified) [`SurfaceRegistration/SurfaceRegistration.py:1150`](https://github.com/DCBIA-OrthoLab/CMFreg/blob/fad328b405d3bb6a793b1e2464e120ef5dbf73bb/SurfaceRegistration/SurfaceRegistration.py#L1150): hideAllModels hides models from index 3 onward, so the first three model nodes in the scene are never hidden, which is inconsistent with the rest of the module's display logic. This is a logic error that may leave unrelated models visible.
  ```
  numNodes = slicer.mrmlScene.GetNumberOfNodesByClass("vtkMRMLModelNode")
          for i in range(3, numNodes):
  ```
  Suggestion: Iterate over range(numNodes) and skip only the intentionally excluded nodes by identity, not by position.

### time.sleep on the GUI thread during landmark events
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`SurfaceRegistration/SurfaceRegistration.py:1078`](https://github.com/DCBIA-OrthoLab/CMFreg/blob/fad328b405d3bb6a793b1e2464e120ef5dbf73bb/SurfaceRegistration/SurfaceRegistration.py#L1078): onPointModifiedEvent sleeps 80 ms on every markup move, blocking the Qt event loop and making the interaction sluggish with many landmarks. It also removes and re-adds the observer around the sleep.
  ```
          time.sleep(0.08)
  ```
  Suggestion: Remove the sleep and the observer toggling, or use a QTimer-based debounce.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): minor issues
No blocking safety, environment, packaging or license issue found. The extension is a plain Slicer CLI + scripted-module bundle: no pip installs, no import-time side effects, no telemetry, no network use outside the module's own self-test. The flagged `eval` is a constant-string lookup of the module's own path (harmless), and the flagged HTTP downloads occur only in `SurfaceRegistrationTest.downloaddata()` and fetch sample models/transforms from Slicer's own kitware server (no code execution). Apache-2.0 license is present and permits distribution. Remaining issues are ordinary correctness/robustness bugs (name-based node removal on scene close, GUI-thread ICP, fragile JSON encoding, several None dereferences) and thin documentation — non-blocking.
Not checked: Could not verify that commit fad328b405d3bb6a793b1e2464e120ef5dbf73bb exists or matches the catalog entry's scm_revision 'master' (no network access); the review is of the file contents supplied for that commit.; Could not build the extension or run its tests, so compile-time issues (e.g. the unusual 'itksys_VA_LIST::basic_string<char>' typedef in LabelExtraction/LabelExtraction.cxx:82) are unverified.; Did not inspect the full 28 KB SurfaceRegistration/Resources/UI/SurfaceRegistration.ui beyond confirming it contains no embedded <script> or <connections> entries.; Did not verify the availability or integrity of the sample data hosted at slicer.kitware.com/midas3.
Questions for the author: Why does onCloseScene look up nodes by the model's own name rather than the harden-copy node IDs the module creates?; Would you consider switching the self-test download URLs to HTTPS and adding checksums?; Is the ICP intended to run synchronously on the GUI thread for large CBCT-derived surface meshes?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
The CMFreg extension is well-structured, implements valid Slicer scripted and CLI modules for cranio-maxillofacial registration, includes comprehensive unit tests, and is licensed under the Apache 2.0 license. The automated checks flagged HTTP download links in unit tests for fetching sample test data, which is standard and safe. 🟢 Recommend merge.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
I found no malicious or concealed behavior, no data transmission, no package installation, and no global environment changes. The four automatic flags are benign: the eval uses a hardcoded module name, and the three plain-HTTP URLs appear only in the test-data downloader. The main issues are soundness: onCloseScene can remove the wrong scene nodes by name, the CLI wrappers ignore subprocess exit codes, and the module has no user documentation beyond the README. Packaging looks consistent. Source revisions and the README were not fully verified, so the review is partial.
Not checked: README.md was not read.; The .ui resource (SurfaceRegistration/Resources/UI/SurfaceRegistration.ui) was not opened to confirm the name and content.; ApplyMatrix, MaskCreation, LabelAddition, LabelExtraction .cxx and .xml files were not read.; scm_revision 'master' was not resolved to a commit; no remote repository access was used.; Whether the test-data URLs on slicer.kitware.com still resolve was not checked.; The CI build and test results were not available.; Runtime behavior, including whether BRAINSFit accepts the space-joined arguments, was not executed.
Questions for the author: Can scm_revision be pinned to a specific commit instead of 'master'?; Is onCloseScene intended to remove only the module's harden copies? If so, how is that ensured given name-based lookup?; Should CLI wrappers return failure when BRAINSFit fails?; Are the test-data URLs still valid, and can they move to HTTPS or the SlicerTestingData store?

