# AI review: NeuroStrip

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/dyollb/SlicerNeuroStrip at commit `1576f50b2883dede76ac284782caf166b6b3760c`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2027-01-02T08:56:23Z; cost $0.06

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | minor | minor | minor |
| packaging | blocking | ok | blocking |
| license | ok | ok | ok |
| soundness | concern | ok | minor |
| utility | minor | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: NeuroStrip is a 3D Slicer scripted module that runs a CNN-based skull-stripping (brain masking) model on MRI volumes, producing a brain mask labelmap and an optional masked brain volume. It targets researchers and clinicians who want automated brain extraction inside Slicer without leaving the application.
- **flash-lite**: Provides CNN-based skull stripping (brain masking) from MRI using the NeuroStrip library in 3D Slicer.
- **haiku**: NeuroStrip is a 3D Slicer extension that runs a CNN-based skull-stripping model (the neurostrip library, CPU via onnxruntime) on a loaded MRI volume and produces a brain mask and an optional masked volume. It is aimed at neuroimaging researchers who want brain masking inside Slicer's Segmentation category.

## Disagreements (start here)

### D1. Missing NeuroStrip/CMakeLists.txt: extension cannot be configured or built
partial; category packaging; raised by deepseek, haiku; outcome after cross-examination: **real, blocking (3 of 3)**
- **deepseek** (blocking, high confidence, quote verified) [`CMakeLists.txt:22`](https://github.com/dyollb/SlicerNeuroStrip/blob/1576f50b2883dede76ac284782caf166b6b3760c/CMakeLists.txt#L22): The root project adds the NeuroStrip subdirectory, but the repository listing of NeuroStrip/ shows only NeuroStrip.py, Resources/Icons/NeuroStrip.png, Resources/Icons/NeuroStrip1.png and Resources/UI/NeuroStrip.ui - there is no CMakeLists.txt in that directory, and a repository-wide search for slicerMacroBuildScriptedModule returns nothing. CMake aborts with 'does not contain a CMakeLists.txt file', so the catalog build produces no extension package; even if it configured, no install() rule exists to place NeuroStrip.py, the .ui file or the icons, so the module could not load.
  ```
  add_subdirectory(NeuroStrip)
  ```
  Suggestion: Add NeuroStrip/CMakeLists.txt using slicerMacroBuildScriptedModule(NAME NeuroStrip) so that NeuroStrip.py and the Resources directory are installed, and verify the extension builds from the catalog entry.
- **haiku** (blocking, medium confidence, quote verified) [`CMakeLists.txt:21`](https://github.com/dyollb/SlicerNeuroStrip/blob/1576f50b2883dede76ac284782caf166b6b3760c/CMakeLists.txt#L21): Slicer's extension build configures the source tree via CMake. add_subdirectory on a folder without CMakeLists.txt fails configuration, so the extension cannot be built or packaged from the catalog entry. The Python module is also never installed by CMake (no scripted_module/ SCRIPTS or RESOURCES install rules anywhere in the repo), so the module would not load even if configuration succeeded.
  ```
  # Extension modules
  add_subdirectory(NeuroStrip)
  ```
  Suggestion: Add NeuroStrip/CMakeLists.txt that calls slicerMacroBuildScriptedModule(NAME NeuroStrip SCRIPTS NeuroStrip.py RESOURCES Resources/UI/NeuroStrip.ui Resources/Icons/NeuroStrip.png Resources/Icons/NeuroStrip1.png) (or an equivalent), or remove the add_subdirectory line and install the files explicitly.
- haiku on re-check: **rating blocking**: CMakeLists.txt:22 reads `add_subdirectory(NeuroStrip)`. The repo listing of NeuroStrip/ (list_files, depth 4) shows only NeuroStrip.py, Resources/Icons/NeuroStrip.png, Resources/Icons/NeuroStrip1.png and Resources/UI/NeuroStrip.ui. There is no NeuroStrip/CMakeLists.txt, and a repo-wide search for slicerMacroBuildScriptedModule returned nothing. CMake will abort at configure time. The root CMakeLists.txt (lines 1-26) also has no install rules, and the only install( search hit was none, so NeuroStrip.py, the .ui file and the icons are never installed. Both halves of the finding hold. The extension cannot be configured, built or loaded from the catalog entry, which is a blocking packaging failure under the admission requirement for a mechanically usable entry.
- flash-lite on re-check: **rating blocking**: CMakeLists.txt line 22 calls add_subdirectory(NeuroStrip), but there is no NeuroStrip/CMakeLists.txt or any script rule installing the module python files.
- deepseek on re-check: **real: yes, blocking**: Verified: root CMakeLists.txt line 22 is `add_subdirectory(NeuroStrip)`, but `NeuroStrip/` contains only NeuroStrip.py, Resources/Icons/NeuroStrip.png, Resources/Icons/NeuroStrip1.png and Resources/UI/NeuroStrip.ui (list_files of NeuroStrip, depth 6). A repository-wide search for `slicerMacroBuildScriptedModule|add_subdirectory|install(` returns only CMakeLists.txt:22 and the pip line in NeuroStrip.py:37 - no slicerMacroBuildScriptedModule and no install() rules anywhere. CMake configuration of the catalog build therefore aborts on the missing NeuroStrip/CMakeLists.txt, and even if it configured, NeuroStrip.py, NeuroStrip/Resources/UI/NeuroStrip.ui and the icons would never be installed (the widget loads them via `slicer.util.loadUI(self.resourcePath("UI/NeuroStrip.ui"))`, NeuroStrip.py:139). This is a mechanical packaging failure: no package is produced from the catalog entry -> blocking.

### D2. Output geometry copy uses a Python list for GetIJKToRASDirections
single; category soundness; raised by deepseek; outcome after cross-examination: **real, major (2 of 3)**
- **deepseek** (major, medium confidence, quote verified) [`NeuroStrip/NeuroStrip.py:342`](https://github.com/dyollb/SlicerNeuroStrip/blob/1576f50b2883dede76ac284782caf166b6b3760c/NeuroStrip/NeuroStrip.py#L342): GetIJKToRASDirections expects a vtkMatrix4x4 (or a mutable C array); a nested Python list is not filled in place by VTK, so the call either raises or leaves the identity matrix. The output mask/masked volume then gets identity IJK-to-RAS directions instead of the input volume's, so for oblique or flipped acquisitions the mask is misaligned with the input volume in the slice views. The same pattern is repeated for the masked volume at lines 357-359.
  ```
                      directionMatrix = np.eye(3, 3).tolist()
                      tempMaskNode.GetIJKToRASDirections(directionMatrix)
                      outputMask.SetIJKToRASDirections(directionMatrix)
  ```
  Suggestion: Copy geometry from the input volume instead, e.g. outputMask.CopyOrientation(inputVolume) (or SetIJKToRASMatrix(inputVolume.GetIJKToRASMatrix())) plus SetSpacing/SetOrigin, and drop the list-based direction copy.
- haiku on re-check: **rating concern**: NeuroStrip/NeuroStrip.py:342-344 reads `directionMatrix = np.eye(3, 3).tolist()` / `tempMaskNode.GetIJKToRASDirections(directionMatrix)` / `outputMask.SetIJKToRASDirections(directionMatrix)`. VTK fills output arguments in place only for mutable buffers such as numpy arrays or vtkMatrix4x4 objects, not Python lists. The list therefore stays at identity, or the call raises, and the output gets identity directions instead of the loaded mask's directions. Lines 357-359 repeat the same pattern for the masked volume. Origin and spacing are copied (lines 340-341, 355-356) but directions are not, so oblique or flipped acquisitions would be misaligned in the slice views. I did not confirm the exact VTK Python behavior, which may be a silent no-op or an exception, but either outcome is wrong. Ordinary correctness bug, not a safety issue: major, which supports concern for soundness.
- flash-lite on re-check: **rating minor**: NeuroStrip/NeuroStrip.py lines 342-343 pass a python list to GetIJKToRASDirections which expects a vtkMatrix4x4 or mutable c-array buffer.
- deepseek on re-check: **real: unsure, major**: The code is exactly as quoted (NeuroStrip.py:342-344 and again 357-359): `directionMatrix = np.eye(3, 3).tolist()` / `tempMaskNode.GetIJKToRASDirections(directionMatrix)` / `outputMask.SetIJKToRASDirections(directionMatrix)`. The direction is re-derived from the temporary NIfTI node instead of from inputVolume, and the call relies on VTK writing back into a *nested* Python list for a C parameter declared `double dirs[3][3]`. I could not verify VTK/Slicer Python wrapping behaviour for multidimensional output arrays without running Slicer, so I cannot confirm whether it raises (making Apply fail for every run, since the call is outside any try/except inside `process`) or silently leaves the pre-filled identity matrix (misaligned mask for flipped/oblique acquisitions). Either outcome is a soundness defect; not a safety issue.

### D3. Rating of packaging
rating dispute; category packaging; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: blocking (blocking, blocking, blocking)**
Ratings: deepseek blocking, flash-lite ok, haiku blocking
- haiku on re-check: **rating blocking**: Same evidence as D1: CMakeLists.txt:22 adds a subdirectory with no CMakeLists.txt, and there are no install rules anywhere in the repo. The packaging criterion should be blocking. Also note that NeuroStrip.py:37 runs `slicer.util.pip_install("neurostrip[cpu]")` after a user confirmation. That is not a packaging issue, but it does pull in dependencies from PyPI, which reviewers should check against the environment rules (not verified here).
- flash-lite on re-check: **rating blocking**: Packaging fails due to missing NeuroStrip/CMakeLists.txt and missing install rules.
- deepseek on re-check: **rating blocking**: Packaging is unusable from the catalog entry: CMakeLists.txt:22 `add_subdirectory(NeuroStrip)` points at a directory with no CMakeLists.txt (NeuroStrip/ holds only NeuroStrip.py, two icons and one .ui file), and no slicerMacroBuildScriptedModule/install() rule exists in the repository (search returns no matches). The build cannot configure and nothing would be installed, so the extension cannot be built or loaded as a packaged extension.

### D4. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, concern, concern)**
Ratings: deepseek concern, flash-lite ok, haiku minor
- haiku on re-check: **rating concern**: The soundness defect in D2 is real (NeuroStrip/NeuroStrip.py:342-344 and 357-359 lose the IJK-to-RAS directions of the loaded output). That is a major correctness issue, so soundness should be concern, not ok or minor. The remaining soundness points are lower-severity: the code swallows nothing at line 329-331 (it logs and re-raises), and the slicer.util.loadLabelVolume/loadVolume calls at lines 336 and 349 use temp files with no cleanup of the files themselves. Neither is a blocking issue.
- flash-lite on re-check: **rating concern**: Soundness is impacted by geometry copying bugs and packaging failure preventing module loading.
- deepseek on re-check: **rating concern**: Soundness problems beyond D2: process() runs the network prediction synchronously on the GUI thread with no progress reporting (NeuroStrip.py:306-331, called from onApplyButton 261-271 with only a wait cursor); if the predictor writes no mask the code silently produces nothing (`if mask_path.exists():`, line 334) and the user gets an empty output node without an error; the device is hardcoded `device="cpu"` (line 327) although README documents `neurostrip[gpu]`; the bundled test asserts a template magic value `self.assertEqual(outputScalarRange[1], 605)  # Maximum value in mask` (line 413) on the masked volume, which is a leftover from the module template and unlikely to hold. Positives: state is kept in a parameter node via parameterNodeWrapper (107-115), observers are removed in cleanup()/exit() (173-196), and temporary files go into `tempfile.TemporaryDirectory()` (306). Overall concern rather than ok.


## Findings all reviewers agree on

### Third-party pip install into Slicer's Python with unverified dependency set
minor; environment; raised by deepseek, flash-lite, haiku
- **deepseek** (minor, medium confidence, quote verified) [`NeuroStrip/NeuroStrip.py:32`](https://github.com/dyollb/SlicerNeuroStrip/blob/1576f50b2883dede76ac284782caf166b6b3760c/NeuroStrip/NeuroStrip.py#L32): The install is user-confirmed and happens on module enter rather than at import, which is acceptable, but the transitive requirements of neurostrip[cpu] (onnxruntime and whatever else its pyproject declares) could not be inspected from this repository; if it pins or downgrades numpy or another package Slicer bundles, it would affect all of Slicer. A pip failure inside enter() is also not caught, and if the user declines the dialog it reappears on every module entry.
  ```
      msg = "Extra python packages (neurostrip and onnxruntime) are required."
      msg += "\nClick OK to install them for NeuroStrip."
      if not slicer.util.confirmOkCancelDisplay(msg):
          logging.info('Installation of neurostrip aborted by user')
          return
      slicer.util.pip_install("neurostrip[cpu]")
  ```
  Suggestion: Document the exact dependency set (or pin it), wrap pip_install in try/except with a user-visible error, and remember the user's decline for the session.
- **flash-lite** (minor, high confidence, quote verified) [`NeuroStrip/NeuroStrip.py:37`](https://github.com/dyollb/SlicerNeuroStrip/blob/1576f50b2883dede76ac284782caf166b6b3760c/NeuroStrip/NeuroStrip.py#L37): The module installs `neurostrip[cpu]` via pip inside `enter()` when not already installed. Depending on whether `neurostrip[cpu]` pulls in `torch` from PyPI instead of requiring Slicer's PyTorch extension, this could conflict with Slicer's bundled Python environment or PyTorch requirements. (Note: neurostrip[cpu] or its dependencies like onnxruntime or torch might install PyPI torch if not careful, though `neurostrip[cpu]` targets CPU inference; Slicer extensions should ensure PyTorch utilities are used if PyTorch is involved).
  ```
      slicer.util.pip_install("neurostrip[cpu]")
  ```
  Suggestion: Verify whether `neurostrip` depends on PyTorch or ONNX Runtime, and if PyTorch is pulled from PyPI, use PyTorchUtils to install PyTorch correctly.
- **haiku** (minor, medium confidence, quote verified) [`NeuroStrip/NeuroStrip.py:37`](https://github.com/dyollb/SlicerNeuroStrip/blob/1576f50b2883dede76ac284782caf166b6b3760c/NeuroStrip/NeuroStrip.py#L37): The install modifies Slicer's shared Python environment. It is gated by a confirmation dialog, which is adequate consent, but the transitive dependencies of neurostrip (for example onnxruntime, numpy, or torch) were not verified. Pulling torch from PyPI would violate the PyTorch-extension policy.
  ```
  slicer.util.pip_install("neurostrip[cpu]")
  ```
  Suggestion: Verify neurostrip's dependency tree for torch, numpy or other Slicer-bundled packages and state the result; pin or document compatibility.


## Findings from some reviewers

### CNN inference runs synchronously on the GUI thread without progress
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`NeuroStrip/NeuroStrip.py:263`](https://github.com/dyollb/SlicerNeuroStrip/blob/1576f50b2883dede76ac284782caf166b6b3760c/NeuroStrip/NeuroStrip.py#L263): onApplyButton calls logic.process directly, which exports the volume, runs neurostrip.predict (a CNN inference, potentially tens of seconds to minutes on CPU) and reloads results, all on the main Qt thread. Slicer's UI is frozen for the whole run with only a wait cursor, and there is no progress reporting or cancellation, which users may interpret as a hang.
  ```
          with slicer.util.tryWithErrorDisplay(
              _("Failed to compute results."), waitCursor=True
          ):
  ```
  Suggestion: Run the prediction in a worker thread (e.g. slicer.util.ProgressDialog with a CLI-style worker) or at least show a modal progress dialog and keep the UI responsive.
- **haiku** (minor, high confidence, quote verified) [`NeuroStrip/NeuroStrip.py:323`](https://github.com/dyollb/SlicerNeuroStrip/blob/1576f50b2883dede76ac284782caf166b6b3760c/NeuroStrip/NeuroStrip.py#L323): Long CNN inference and export block the Qt event loop, so Slicer appears frozen and the user cannot cancel. The waitCursor is the only feedback.
  ```
  neurostrip.predict(
                      image_path=input_path,
  ```
  Suggestion: Run inference in a worker thread or show a progress dialog; consider a cancel option.

### Declined dependency install is not retried and the flag is set lazily
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`NeuroStrip/NeuroStrip.py:183`](https://github.com/dyollb/SlicerNeuroStrip/blob/1576f50b2883dede76ac284782caf166b6b3760c/NeuroStrip/NeuroStrip.py#L183): After a successful pip_install in installPythonDependencies, _dependenciesInstalled is still False, so the check runs again on the next enter. If the user declines, the prompt reappears on every enter. The behavior is minor but confusing.
  ```
  if not self._dependenciesInstalled:
                  self._dependenciesInstalled = checkPythonDependencies()
  ```
  Suggestion: Re-check after install and keep the prompt state explicit.

### No clinical-use disclaimer or model provenance/validation information
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`README.md:73`](https://github.com/dyollb/SlicerNeuroStrip/blob/1576f50b2883dede76ac284782caf166b6b3760c/README.md#L73): This is an AI/CNN segmentation tool intended for brain MRI. The README and module help text (NeuroStrip.py lines 54-62) give no statement that results are for research use and not for clinical decision making, and no information on the model's training data, validation performance, or where the weights come from (they are fetched by the neurostrip package at runtime).
  ```
  ## License
  
  This plugin follows the same MIT license as the NeuroStrip library.
  ```
  Suggestion: Add a research-use disclaimer and a short model card (training data, validation, known limitations) to the README and module help.

### Output masked-volume selector allows overwriting the input volume
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`NeuroStrip/Resources/UI/NeuroStrip.ui:105`](https://github.com/dyollb/SlicerNeuroStrip/blob/1576f50b2883dede76ac284782caf166b6b3760c/NeuroStrip/Resources/UI/NeuroStrip.ui#L105): The output masked volume combo accepts any vtkMRMLScalarVolumeNode, including the node currently selected as input. process() then calls outputMaskedVolume.SetAndObserveImageData(...) (line 352), replacing the user's source image data in place. This is a user-chosen output, so it is a usability/data-loss risk rather than a safety block, but it is easy to trigger by accident.
  ```
           <widget class="qMRMLNodeComboBox" name="outputMaskedVolume">
  ```
  Suggestion: Exclude the selected input volume from the output selectors, or warn/refuse when input and output nodes are the same.

### README instructions do not match the repository layout and UI
minor; utility; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`README.md:27`](https://github.com/dyollb/SlicerNeuroStrip/blob/1576f50b2883dede76ac284782caf166b6b3760c/README.md#L27): There is no slicer_plugin directory in this repository (the module lives in NeuroStrip/), and README line 57 refers to a checkbox for the masked volume that the .ui file does not contain (the output masked volume is an optional node combo). Users following the manual-install or usage instructions will not find what is described.
  ```
  4. Navigate to and select the `slicer_plugin` directory containing the `NeuroStrip.py` file
  ```
  Suggestion: Update the README to point at the NeuroStrip directory and describe the actual output selectors.
- **haiku** (minor, high confidence, quote verified) [`README.md:27`](https://github.com/dyollb/SlicerNeuroStrip/blob/1576f50b2883dede76ac284782caf166b6b3760c/README.md#L27): The repo contains NeuroStrip/NeuroStrip.py, not slicer_plugin/. Users following the 'From Source' steps will be misdirected.
  ```
  4. Navigate to and select the `slicer_plugin` directory containing the `NeuroStrip.py` file
  ```
  Suggestion: Change the instruction to the NeuroStrip/ directory.

### Test asserts a hard-coded intensity maximum and depends on a generic testing-data file
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`NeuroStrip/NeuroStrip.py:411`](https://github.com/dyollb/SlicerNeuroStrip/blob/1576f50b2883dede76ac284782caf166b6b3760c/NeuroStrip/NeuroStrip.py#L411): The sample data URL is a SlicerTestingData SHA256 blob named NeuroStrip.nrrd (lines 92-96); the test hard-codes the maximum intensity 605 of that specific file and exact mask values 0/1. Any change to the sample file, the model, or preprocessing makes the test fail for reasons unrelated to a regression, and the test also requires the neurostrip package to be installed, so it fails on a clean Slicer.
  ```
          outputScalarRange = outputMaskedVolume.GetImageData().GetScalarRange()
          self.assertEqual(outputScalarRange[0], 0)
          self.assertEqual(outputScalarRange[1], 605)  # Maximum value in mask
  ```
  Suggestion: Assert structural properties instead (mask non-empty, mask values subset of {0,1}, output geometry matches input) and skip or install dependencies explicitly in the test.

### License of the runtime-downloaded neurostrip package and model weights not verifiable here
info; license; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`README.md:75`](https://github.com/dyollb/SlicerNeuroStrip/blob/1576f50b2883dede76ac284782caf166b6b3760c/README.md#L75): The extension code is MIT, but the actual algorithm and weights are delivered by the PyPI package neurostrip[cpu] at runtime. The README asserts the library is MIT; that claim and the license of any bundled model weights could not be checked from this repository, so distribution permission for the downloaded material is unverified rather than known to be missing.
  ```
  This plugin follows the same MIT license as the NeuroStrip library.
  ```
  Suggestion: State the license of the neurostrip package and of the model weights explicitly in the README, and confirm the PyPI project is the author's own.

### Sample data source registered for all users at startup (standard template behavior)
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`NeuroStrip/NeuroStrip.py:65`](https://github.com/dyollb/SlicerNeuroStrip/blob/1576f50b2883dede76ac284782caf166b6b3760c/NeuroStrip/NeuroStrip.py#L65): This is the stock Slicer scripted-module template: it registers a Sample Data entry pointing to Slicer's own testing-data release with a matching SHA256 checksum (lines 92-96). It is a global side effect but harmless and does not download anything until the user requests the sample.
  ```
          slicer.app.connect("startupCompleted()", registerSampleData)
  ```
  Suggestion: No change required; keep the checksum in sync with the URL.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
The module code itself is small, readable and local-only: no telemetry, no eval/exec/pickle, no network servers, and the only download is Slicer's own checksummed testing data. However, the extension cannot be built as submitted: the root CMakeLists.txt does `add_subdirectory(NeuroStrip)` but the NeuroStrip directory has no CMakeLists.txt, so CMake configuration fails and no module or resources are installed. There are also correctness issues (broken IJK-to-RAS direction copy, inference on the GUI thread) and an unverified third-party pip dependency installed into Slicer's Python. License (MIT) is present for the extension itself.
Not checked: The neurostrip PyPI package (https://pypi.org/project/neurostrip/) and its dependency tree, including onnxruntime and any numpy/scipy pins, could not be inspected (no network access).; The neurostrip library source at https://github.com/dyollb/neurostrip and the license/provenance of its model weights could not be inspected.; The content of the sample data blob at the SlicerTestingData SHA256 URL (whether it is a brain MRI and its intensity range) could not be verified.; No build or test was run; the CMake failure is inferred from the absence of NeuroStrip/CMakeLists.txt and the add_subdirectory call.; The exact commit 1576f50b2883dede76ac284782caf166b6b3760c could not be resolved; the catalog entry selects the moving branch 'main'.
Questions for the author: Where is NeuroStrip/CMakeLists.txt? The root project calls add_subdirectory(NeuroStrip) but the directory has no CMakeLists.txt, so the extension cannot configure.; What are the exact dependencies of neurostrip[cpu] (does it pin or downgrade numpy, scipy, or other packages Slicer bundles)?; Is the PyPI project 'neurostrip' the same as github.com/dyollb/neurostrip, and what license covers the model weights it downloads?; Should the output mask geometry be copied from the input volume rather than from the temporary NIfTI node?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
🟢 Recommend merge. The NeuroStrip 3D Slicer extension is cleanly implemented using standard ScriptedLoadableModule patterns, includes tests, sample data integration, proper license (MIT), and valid packaging structure. The automatic python dependency installation (`neurostrip[cpu]`) runs via user confirmation dialog. No blocking issues found.
Not checked: Runtime behavior of `neurostrip` package on PyPI and its exact dependency tree regarding PyTorch.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
The Python logic is small and mostly conventional: it installs neurostrip only after a user OK dialog, runs inference on temp files, and registers a checksummed sample. The main problem is packaging. The root CMakeLists.txt calls add_subdirectory(NeuroStrip), but the repository tree shows no NeuroStrip/CMakeLists.txt, so configuration would likely fail and the extension cannot be built from the catalog entry. Licence (MIT) is fine. Soundness issues are minor: inference runs on the GUI thread, and the README points to a nonexistent slicer_plugin folder. I rate the entry as needs fixes pending confirmation of the missing CMake file.
Not checked: Could not fetch the upstream repository at the pinned revision (scm_revision is 'main', a moving branch), so the exact commit examined is unknown and the CMake file absence is based only on the provided file listing.; Did not inspect the neurostrip PyPI package or its dependency tree (torch, onnxruntime, Slicer-bundled packages).; Did not inspect NeuroStrip/Resources/UI/NeuroStrip.ui in detail beyond its existence.; Did not verify the sample data URL or its checksum remotely.; Did not run the build, the Slicer module, or the tests.
Questions for the author: Does NeuroStrip/CMakeLists.txt exist in the source repository at the revision the catalog will build? If not, how is the module installed?; Which neurostrip version is pinned, and does neurostrip[cpu] pull torch or other packages that conflict with Slicer's bundled packages?; Should scm_revision be a fixed commit rather than 'main' for reproducible review?

