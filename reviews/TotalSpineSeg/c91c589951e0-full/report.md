# AI review: TotalSpineSeg

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/neuropoly/SlicerTotalSpineSeg.git at commit `c91c589951e02825217deb4b5fca438fb72079fc`
- Context: pull request 2461 to the Extensions Index
- Panel: full (Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`), GPT-6.1 Terra (`openai/gpt-6.1-terra`), Gemini 4 Argon (`google/gemini-4-argon`))
- Reviewed 2026-12-01T05:16:20Z; cost $0.41
- Could not read the submission of claude (a garbled tool call), so its ratings and findings are missing; its answers when re-checking disagreements are still used.

## Overall

| Criterion | claude | gemini | gpt |
|---|---|---|---|
| safety | unknown | ok | blocking |
| environment | unknown | ok | blocking |
| packaging | unknown | ok | unknown |
| license | unknown | ok | unknown |
| soundness | unknown | ok | concern |
| utility | unknown | ok | minor |
| **overall** | minor issues | no concerns | needs fixes |

## What each reviewer says the extension does

- **claude**: Scripted Slicer module that runs the TotalSpineSeg nnU-Net pipeline on MRI/CT volumes. It segments vertebrae, discs, spinal cord and canal, and imports the results as segmentations or volumes. Aimed at researchers and clinicians doing spine analysis.
- **gemini**: TotalSpineSeg is a 3D Slicer extension for automatic segmentation of vertebrae, intervertebral discs, spinal cord, and spinal canal in spine MRI and CT scans using the TotalSpineSeg AI model. It is designed for clinicians and researchers working with spine imaging.
- **gpt**: TotalSpineSeg provides automated spinal structure segmentation of MRI and CT volumes in 3D Slicer using the TotalSpineSeg model. It is intended for users analyzing vertebrae, discs, spinal cord and canal, including researchers.

## Disagreements (start here)

### D1. Apply fallback can download PyTorch without asking
severity dispute; category environment; raised by gemini, gpt; outcome after cross-examination: **real, minor (2 of 2)**
- **gemini** (info, high confidence, quote verified) [`TotalSpineSeg/TotalSpineSeg.py:212`](https://github.com/neuropoly/SlicerTotalSpineSeg/blob/c91c589951e02825217deb4b5fca438fb72079fc/TotalSpineSeg/TotalSpineSeg.py#L212): When dependencies are missing, `checkDependenciesAndToggleUI` only hides `inputsCollapsibleButton`, leaving `outputsCollapsibleButton`, `advancedCollapsibleButton`, and `applyButton` visible alongside the installation prompt. Hiding or disabling the other sections until dependencies are installed would match the intended UI behavior described in comments and README.
  ```
          if missingPackages:
              if hasattr(self.ui, 'inputsCollapsibleButton'):
                   self.ui.inputsCollapsibleButton.hide()
              self.installWidget.show()
              self.installLabel.setText(f"The following packages are missing:\n{', '.join(missingPackages)}\n\nPlease install them to use this module.")
              self.installButton.show()
  ```
  Suggestion: Also hide or disable `outputsCollapsibleButton`, `advancedCollapsibleButton`, and `applyButton` while `installWidget` is shown.
- **gpt** (blocking, high confidence, quote verified, other lines) [`TotalSpineSeg/TotalSpineSeg.py:212`](https://github.com/neuropoly/SlicerTotalSpineSeg/blob/c91c589951e02825217deb4b5fca438fb72079fc/TotalSpineSeg/TotalSpineSeg.py#L212): If PyTorch is the only missing dependency when Apply is pressed, no installation prompt is shown; installPackages subsequently calls torchLogic.installTorch(askConfirmation=False) at line 852. The Apply button remains outside the inputs section that is hidden on a failed dependency check, so this fallback is reachable when an input remains selected. This can trigger a large shared-environment download without explicit consent.
  ```
          if missingPackages:
              # Filter out extensions from the confirmation list as they handle their own confirmation/installation flow
              # or are assumed to be confirmed by the user's intent to use the module.
              # Only ask confirmation for Python packages that might be unexpected.
              displayPackages = [p for p in missingPackages if p not in ["PyTorch", "NNUNet"]]
              
  ```
  Suggestion: Ask for explicit confirmation listing PyTorch and the approximate download size before installing it, including in the Apply fallback, or delegate confirmation to PyTorchUtils.
- gpt on re-check: **real: yes, blocking**: TotalSpineSeg/TotalSpineSeg.py:212-217 hides only the inputs and displays the install prompt; line 345 says `self.ui.applyButton.enabled = self.ui.inputVolumeSelector.currentNode() is not None`, and lines 286-291 can select the first scene volume automatically. The separate Apply button is in TotalSpineSeg/Resources/UI/TotalSpineSeg.ui:682-691. In onApplyButton, TotalSpineSeg/TotalSpineSeg.py:427-434 excludes PyTorch from the confirmation list: `displayPackages = [p for p in missingPackages if p not in ["PyTorch", "NNUNet"]]`; line 444 calls installPackages, and lines 848-852 call `torchLogic.installTorch(askConfirmation=False)` when the extension is installed but torch is absent. Thus pressing Apply can trigger a large installation without confirmation; the separate Install Dependencies button does not make Apply informed consent. Fix by requiring confirmation or disabling Apply until installation is explicitly requested.
- gemini on re-check: **real: yes, minor**: In TotalSpineSeg/TotalSpineSeg.py lines 212-217, checkDependenciesAndToggleUI only hides inputsCollapsibleButton when missingPackages is non-empty, leaving outputsCollapsibleButton, advancedCollapsibleButton, and applyButton visible (and initializeParameterNode auto-selects the first scalar volume node at lines 288-291, enabling applyButton). In onApplyButton (lines 427-436), displayPackages filters out 'PyTorch' and 'NNUNet', so if only those are missing no confirmation dialog is shown before calling installPackages, which calls torchLogic.installTorch(askConfirmation=False) at line 852. However, this is only reachable if the user explicitly clicks Apply while an installation prompt is already prominently displayed at the top of the module widget, so it is a minor UI/confirmation issue rather than a blocking defect.

### D2. Input image can be overwritten by selecting it as a soft output
single; category safety; raised by gpt; outcome after cross-examination: **real, minor (2 of 2)**
- **gpt** (blocking, high confidence, quote verified) [`TotalSpineSeg/TotalSpineSeg.py:1129`](https://github.com/neuropoly/SlicerTotalSpineSeg/blob/c91c589951e02825217deb4b5fca438fb72079fc/TotalSpineSeg/TotalSpineSeg.py#L1129): The input and cord/canal selectors all accept scalar volume nodes. If a user selects the input volume as either soft-output destination, successful processing silently replaces its voxel data and orientation with the result, destroying the in-scene input and potentially leading to loss if subsequently saved. Existing segmentation output nodes are likewise cleared at lines 1146–1149 without an overwrite warning.
  ```
          if isSoft:
              tempNode = slicer.util.loadVolume(path, {"show": False})
              if tempNode:
                  node.SetAndObserveImageData(tempNode.GetImageData())
                  node.CopyOrientation(tempNode)
  ```
  Suggestion: Reject input/output aliases and duplicate output nodes before running; require explicit confirmation before replacing existing nonempty output nodes, or always create new output nodes.
- gpt on re-check: **real: yes, blocking**: TotalSpineSeg/Resources/UI/TotalSpineSeg.ui:40-43, 379-382 and 459-462 specify `vtkMRMLScalarVolumeNode` for input, cord and canal, so a user can select the same volume. TotalSpineSeg/TotalSpineSeg.py:475-480 passes the selected nodes to processing, and 1095-1100 imports the soft results into them. Lines 1129-1133 say `node.SetAndObserveImageData(tempNode.GetImageData())` and `node.CopyOrientation(tempNode)`, replacing the in-scene input without warning; saving it afterward could overwrite the original file. Separately, lines 1146-1149 call `node.GetSegmentation().RemoveAllSegments()` on an existing output without warning. Reject input/output aliasing and warn before replacing populated outputs.
- gemini on re-check: **real: yes, minor**: In TotalSpineSeg/TotalSpineSeg.py lines 1129-1134, importResult overwrites the selected outputCord or outputCanal scalar volume node's image data and orientation in-place via SetAndObserveImageData and CopyOrientation, and lines 1148-1149 clear all segments on existing output segmentation nodes. However, writing output into the user-selected output node in the MRML scene is standard 3D Slicer module convention (no files on disk are overwritten without user action, and output selectors default to None or newly created nodes). Checking that outputCord/outputCanal are not the same node as inputVolume would be a nice safeguard, so this is a minor soundness/usability point, not a blocking safety issue.

### D3. Rating of safety
rating dispute; category safety; raised by claude, gemini, gpt; outcome after cross-examination: **settled by the findings: minor (blocking, ok)**
Ratings: claude unknown, gemini ok, gpt blocking
- gpt on re-check: **rating blocking**: The concrete data-loss path in D2 is sufficient for a blocking safety rating: TotalSpineSeg/TotalSpineSeg.py:1130-1133 contains `node.SetAndObserveImageData(tempNode.GetImageData())` and `node.CopyOrientation(tempNode)`; lines 1146-1149 also clear existing output segments. I inspected the local module, UI and build scripts, including temporary-file handling at 921-928 and 1081-1108. The downloaded upstream package and weights, their network behavior, and the exact commit identity could not be verified with the available repository-only tools, so this is not a complete safety audit.
- gemini on re-check: **rating ok**: Checked TotalSpineSeg/TotalSpineSeg.py; there is no malicious behavior, unauthorized data transmission, or unsafe code execution. In-scene node overwriting when an output selector points to an existing node is standard Slicer behavior and not a safety defect.

### D4. Rating of environment
rating dispute; category environment; raised by claude, gemini, gpt; outcome after cross-examination: **settled by the findings: minor (blocking, minor)**
Ratings: claude unknown, gemini ok, gpt blocking
- gpt on re-check: **rating blocking**: The unconfirmed large-install path in D1 warrants blocking under the policy's explicit requirement for user confirmation. TotalSpineSeg/TotalSpineSeg.py:431 says `displayPackages = [p for p in missingPackages if p not in ["PyTorch", "NNUNet"]]`; lines 443-444 install the missing packages and line 852 calls `torchLogic.installTorch(askConfirmation=False)`. CMakeLists.txt:13 declares `set(EXTENSION_DEPENDS "PyTorch NNUNet")`, and module imports at TotalSpineSeg/TotalSpineSeg.py:1-10 do not themselves install packages. The upstream totalspineseg package and its transitive requirements were not accessible for inspection; no pin/downgrade conclusion is inferred from them.
- gemini on re-check: **rating minor**: Checked TotalSpineSeg/TotalSpineSeg.py lines 195-263, 409-469, 772-897. Dependencies (PyTorch via PyTorchUtils, nnunetv2 via SlicerNNUNetLib, and totalspineseg/kornia/pandas/dicom2nifti) are only installed on explicit user action (Install Dependencies button or Apply button), not at import or startup. The edge case where clicking Apply while only PyTorch/NNUNet are missing skips a secondary confirmation dialog (lines 431-436) is minor since the missing-packages banner is already displayed in the module UI.

### D5. Rating of soundness
rating dispute; category soundness; raised by claude, gemini, gpt; outcome after cross-examination: **settled: minor (concern, minor)**
Ratings: claude unknown, gemini ok, gpt concern
- gpt on re-check: **rating concern**: The module can silently report completion even when requested outputs are missing: TotalSpineSeg/TotalSpineSeg.py:1118-1124 returns if an output folder or files are absent, while lines 1110-1114 log `Processing completed` and invoke `self.processingFinishedCallback(True)` regardless. On process failure, lines 1081-1085 return before the temporary-directory cleanup at 1106-1108, leaving the input copy created at 921-928. The test at 1225-1231 sets `testLogic = False` and skips processing. I also inspected parameter-node handling, cleanup, and the QProcess flow; no Slicer runtime or actual inference was available.
- gemini on re-check: **rating minor**: Checked TotalSpineSeg/TotalSpineSeg.py. The module follows ScriptedLoadableModule conventions, runs inference asynchronously via QProcess (lines 1042-1057), uses temporary directories, and cleans up observers. Minor issues exist such as leaving the Outputs/Apply UI visible when dependencies are missing (lines 212-217) and not preventing the user from selecting the input volume as the soft-segmentation output volume (lines 1129-1134).


## Findings from some reviewers

### Disabled test references non-existent `setupPythonRequirements` method
minor; soundness; raised by gemini, gpt
- **gemini** (minor, high confidence, quote verified) [`TotalSpineSeg/TotalSpineSeg.py:1225`](https://github.com/neuropoly/SlicerTotalSpineSeg/blob/c91c589951e02825217deb4b5fca438fb72079fc/TotalSpineSeg/TotalSpineSeg.py#L1225): `TotalSpineSegLogic` does not define `setupPythonRequirements()` (it defines `checkDependencies()` and `installPackages(...)`). If `testLogic` is ever enabled, the test will raise an `AttributeError`. Additionally, `waitForCompletion=True` passes `proc.stdout` (a stream object) to `CalledProcessError(output=...)` if the process fails, and does not pass the actual exit code to `onProcessFinished`.
  ```
          testLogic = False
          if testLogic:
              logic = TotalSpineSegLogic()
              logic.setupPythonRequirements()
              logic.process(inputVolume, outputStep1, waitForCompletion=True)
  ```
  Suggestion: Update the test to call `logic.installPackages(logic.checkDependencies())` if enabled, and clean up `logProcessOutput` / `waitForCompletion` error handling.
- **gpt** (minor, high confidence, quote verified) [`TotalSpineSeg/TotalSpineSeg.py:1225`](https://github.com/neuropoly/SlicerTotalSpineSeg/blob/c91c589951e02825217deb4b5fca438fb72079fc/TotalSpineSeg/TotalSpineSeg.py#L1225): The registered test downloads sample data but always skips processing and assertions. It cannot detect broken inference invocation, incorrect output import or terminology errors despite displaying a pass message.
  ```
          testLogic = False
          if testLogic:
              logic = TotalSpineSegLogic()
              logic.setupPythonRequirements()
              logic.process(inputVolume, outputStep1, waitForCompletion=True)
          else:
  ```
  Suggestion: Add deterministic tests with mocked inference outputs and an optional integration test for the actual model.

### Failed inference leaves patient images in the temporary directory
minor; safety; raised by gpt
- **gpt** (minor, high confidence, quote verified) [`TotalSpineSeg/TotalSpineSeg.py:1081`](https://github.com/neuropoly/SlicerTotalSpineSeg/blob/c91c589951e02825217deb4b5fca438fb72079fc/TotalSpineSeg/TotalSpineSeg.py#L1081): The input and optional localizer are written into a temporary directory at lines 921–928 and 936–1004, but this error return bypasses the cleanup at lines 1106–1108. Failed runs therefore leave copies of medical images and potentially partial outputs on disk until external cleanup.
  ```
          if exitCode != 0:
              self.log("Process failed with exit code " + str(exitCode))
              if self.processingFinishedCallback:
                  self.processingFinishedCallback(False)
              return
  ```
  Suggestion: Clean up temporary patient data on failure and exceptions as well as success, or clearly inform users if retaining it for debugging.

### Missing requested outputs are reported as a successful run
minor; soundness; raised by gpt
- **gpt** (minor, high confidence, quote verified) [`TotalSpineSeg/TotalSpineSeg.py:1116`](https://github.com/neuropoly/SlicerTotalSpineSeg/blob/c91c589951e02825217deb4b5fca438fb72079fc/TotalSpineSeg/TotalSpineSeg.py#L1116): If inference exits successfully but a requested output folder or image is missing, importResult returns without an error. onProcessFinished then removes the temporary output and calls the success callback, leaving an empty or previous output node while reporting processing finished.
  ```
      def importResult(self, node, folder, prefix, isSoft=False, applyTerm=False, colorNodeID=None, renameSacrum=False):
          import glob
          if not os.path.exists(folder):
              self.log(f"Folder {folder} not found.")
              return
              
  ```
  Suggestion: Validate each requested output and its successful import before reporting success or deleting intermediate results.

### Step 2 sacrum is renamed as a generic vertebrae segment
minor; soundness; raised by gpt
- **gpt** (minor, high confidence, quote verified, other lines) [`TotalSpineSeg/TotalSpineSeg.py:1021`](https://github.com/neuropoly/SlicerTotalSpineSeg/blob/c91c589951e02825217deb4b5fca438fb72079fc/TotalSpineSeg/TotalSpineSeg.py#L1021): importResult renames segment 50 or sacrum to Vertebrae when renameSacrum is true (lines 1158–1164). That behavior is also applied to Step 2, whose output is described as an instance segmentation, so the sacrum loses its anatomical name even if terminology is disabled.
  ```
          if outputStep2:
              self.importResult(outputStep2, os.path.join(outputFolder, "step2_output"), "TotalSpineSeg_Step2", applyTerm=useStandardNames, renameSacrum=True)
  ```
  Suggestion: Restrict the binary-vertebrae rename to Step 1 and preserve the sacrum name for Step 2; add a test for both naming modes.

### Extension metadata URLs point to personal fork instead of neuropoly repository
info; packaging; raised by gemini
- **gemini** (info, high confidence, quote verified) [`CMakeLists.txt:7`](https://github.com/neuropoly/SlicerTotalSpineSeg/blob/c91c589951e02825217deb4b5fca438fb72079fc/CMakeLists.txt#L7): `CMakeLists.txt` and `TotalSpineSeg.py` help text point to `https://github.com/yw7/SlicerTotalSpineSeg`, whereas the catalog entry points to `https://github.com/neuropoly/SlicerTotalSpineSeg.git`. Updating these URLs to the canonical `neuropoly` repository avoids broken links if the personal fork diverges or is removed.
  ```
  set(EXTENSION_HOMEPAGE "https://github.com/yw7/SlicerTotalSpineSeg")
  set(EXTENSION_CATEGORY "Segmentation")
  set(EXTENSION_CONTRIBUTORS "Dr. Yehuda Warszawer")
  set(EXTENSION_DESCRIPTION "3D Slicer extension for fully automatic segmentation of vertebrae, intervertebral discs, spinal cord and spinal canal in MRI and CT images using the TotalSpineSeg AI model. License: LGPL-3.0.")
  set(EXTENSION_ICONURL "https://raw.githubusercontent.com/yw7/SlicerTotalSpineSeg/main/TotalSpineSeg/Resources/Icons/TotalSpineSeg.png")
  set(EXTENSION_SCREENSHOTURLS "https://raw.githubusercontent.com/yw7/SlicerTotalSpineSeg/main/Screenshot01.jpg")
  ```
  Suggestion: Update `EXTENSION_HOMEPAGE`, `EXTENSION_ICONURL`, `EXTENSION_SCREENSHOTURLS`, and module `helpText` to reference `https://github.com/neuropoly/SlicerTotalSpineSeg`.


## Reviewer summaries

### Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`): minor issues
The extension is a reasonable adaptation of SlicerTotalSegmentator. It declares PyTorch and NNUNet as dependencies, installs nnunetv2 through the NNUNet extension logic, and installs only when the user clicks a button. Weights are downloaded by TotalSpineSeg after a one-time consent prompt. The licence is LGPL-3.0 and the catalog entry looks usable. Remaining concerns: `totalspineseg` is pip-installed from a GitHub zip together with a pin on `kornia`, and its own requirements could pull or pin shared packages. The PyTorch and NNUNet installs on Apply skip the confirmation dialog. The shipped self-test is stale. I found no malicious behavior. I could not inspect the upstream package.
Not checked: The totalspineseg package's requirements, to see whether it pulls or pins torch, numpy, SimpleITK or similar; Whether the tag r20260730 exists in neuropoly/totalspineseg; The license of the model weights; The TotalSpineSeg.ui contents; Runtime behavior inside Slicer

### Gemini 4 Argon (`google/gemini-4-argon`): no concerns
TotalSpineSeg is a well-structured 3D Slicer scripted extension wrapping the TotalSpineSeg AI model for spine MRI and CT segmentation. It properly delegates `PyTorch` and `nnunetv2` installation to the `PyTorch` and `NNUNet` Slicer extensions, asks for user confirmation before installing Python packages or downloading model weights, runs inference asynchronously in a background `QProcess`, and is licensed under LGPL-3.0. Only minor non-blocking suggestions were noted.

🟢 Recommend merge
Not checked: Contents and transitive dependencies of https://github.com/neuropoly/totalspineseg/archive/refs/tags/r20260730.zip and its downloaded model weights (no network access in review environment).

### GPT-6.1 Terra (`openai/gpt-6.1-terra`): needs fixes
The extension has a concrete data-loss path: an input volume can be selected as a soft-output node and overwritten. A fallback path can also install PyTorch without a specific confirmation. Non-blocking issues include incorrect segmentation naming and incomplete failure handling. The downloaded inference package and model were not available for inspection, and the catalog branch could not be resolved. 🔴 Do not merge yet: address the data-loss and installation-consent issues, and complete review of the selected revision and downloaded dependencies.
Not checked: The catalog references the moving main branch; no network or git tools were available to resolve it or verify that the supplied source corresponds to commit c91c589951e02825217deb4b5fca438fb72079fc.; The downloaded totalspineseg tag r20260730, its transitive requirements, inference behavior, model download destination, model weights and their licenses were unavailable for inspection.; No Slicer execution, build, automated checks, CI reports, or prior revision comparison were available.; The source and dependencies of the PyTorch and NNUNet extensions were not available for inspection.
Questions for the author: Can you provide the exact source revision and licensing, dependency metadata, and model-weight provenance for the downloaded TotalSpineSeg release?

