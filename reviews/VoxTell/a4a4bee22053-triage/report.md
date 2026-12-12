# AI review: VoxTell

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/lassoan/SlicerVoxTell at commit `a4a4bee2205338a4e75d0e3701e9b1b071e6da89`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-09T06:28:55Z; cost $0.03

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | concern |
| environment | blocking | ok | concern |
| packaging | ok | ok | ok |
| license | minor | ok | minor |
| soundness | concern | ok | minor |
| utility | ok | ok | ok |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: VoxTell is a 3D Slicer scripted module that runs the DKFZ VoxTell free-text-promptable 3D segmentation model on a selected CT/MRI/PET volume, creating one segment per text prompt (e.g. "liver", "right kidney"). It targets research users who want prompt-based segmentation inside Slicer, with GPU inference recommended.
- **flash-lite**: VoxTell is a 3D Slicer extension that enables prompt-based 3D medical image segmentation using plain-language text prompts (such as 'liver' or 'right kidney') via the VoxTell deep learning model developed at DKFZ.
- **haiku**: VoxTell is a 3D Slicer scripted extension that runs the VoxTell free-text promptable 3D segmentation model on a selected volume and writes one segment per text prompt into a segmentation node. It is for researchers who want prompt-based segmentation inside Slicer.

## Disagreements (start here)

### D1. `pip_install("voxtell")` pulls nnunetv2, which installs torch from PyPI outside PyTorchUtils
partial; category environment; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (blocking, medium confidence, quote verified) [`VoxTell/VoxTell.py:844`](https://github.com/lassoan/SlicerVoxTell/blob/a4a4bee2205338a4e75d0e3701e9b1b071e6da89/VoxTell/VoxTell.py#L844): The module correctly installs torch through PyTorchUtils first (VoxTell.py:788-836), but then pip-installs `voxtell` with no version constraint. The author's own comment states this also installs nnunetv2, and nnunetv2 is imported at VoxTell.py:557 and 902 while never being installed explicitly anywhere in the code — so it can only arrive through voxtell's dependency chain. nnunetv2 declares torch as a dependency, so pip resolves torch from PyPI: if the PyTorchUtils-installed torch does not satisfy nnunetv2's constraint, pip replaces the CUDA-enabled build with a PyPI wheel, silently disabling GPU inference for this module and for every other extension that relies on PyTorchUtils' torch. This is the exact pattern the index policy lists as requiring changes ("packages that pull torch from PyPI as a dependency (for example nnunetv2; use the NNUNet extension's install logic instead)").
  ```
          # Install voxtell (this will also install nnunetv2 and other dependencies)
          if importlib.util.find_spec("voxtell") is None:
              logging.info("Installing voxtell...")
              slicer.util.pip_install("voxtell")
  ```
  Suggestion: Do not let pip resolve torch. Install voxtell with `--no-deps` and install its non-torch dependencies explicitly with constraints, or install nnunetv2/voxtell via the NNUNet extension's install logic, and verify afterwards that the PyTorchUtils torch is still the one importable.
- **haiku** (major, medium confidence, quote verified) [`VoxTell/VoxTell.py:845`](https://github.com/lassoan/SlicerVoxTell/blob/a4a4bee2205338a4e75d0e3701e9b1b071e6da89/VoxTell/VoxTell.py#L845): setupPythonRequirements calls slicer.util.pip_install("voxtell") directly. voxtell depends on nnunetv2, which declares torch as a dependency. If the torch installed by PyTorchUtils does not satisfy voxtell's transitive constraints, pip replaces torch from PyPI inside Slicer's shared Python environment, which can break other extensions and ignores the TORCH_VERSION_REQUIREMENT guard, which is only checked after the fact. Use the NNUNet extension's install approach or pass constraints so pip cannot change torch.
  ```
  if importlib.util.find_spec("voxtell") is None:
              logging.info("Installing voxtell...")
              slicer.util.pip_install("voxtell")
  ```
  Suggestion: Install voxtell with --no-deps (or with a constraints file pinning the installed torch) and install its non-torch dependencies explicitly, or follow the NNUNet extension's install logic; verify torch is unchanged after install.

### D2. Inference runs synchronously on the GUI thread with no progress dialog or cancel
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified, other lines) [`VoxTell/VoxTell.py:371`](https://github.com/lassoan/SlicerVoxTell/blob/a4a4bee2205338a4e75d0e3701e9b1b071e6da89/VoxTell/VoxTell.py#L371): `onApplyButton` calls the whole pipeline (model load, preprocessing, sliding-window inference, per-segment import) directly in the Qt slot. On CPU this can take many minutes; the only UI refresh is `qt.QCoreApplication.processEvents(qt.QEventLoop.ExcludeUserInputEvents)` inside `appendStatusMessage` (VoxTell.py:235), which keeps the window painting but gives the user no cancel button and no progress bar, and re-enters the event loop from inside a slot. Slicer convention is to run long work off the GUI thread or in a `slicer.cli.run`-style progress dialog.
  ```
          qt.QApplication.setOverrideCursor(qt.Qt.WaitCursor)
          try:
              segmentationNode = self.logic.runSegmentation(
                  inputVolume,
                  prompts,
  ```
  Suggestion: Move the pipeline into a worker thread (e.g. `qt.QThread`/`slicer.util.createProgressDialog` with a cancel flag) and report progress through signals rather than `processEvents`.

### D3. Unpinned pip installs can upgrade/downgrade packages Slicer bundles
single; category environment; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote verified) [`VoxTell/VoxTell.py:852`](https://github.com/lassoan/SlicerVoxTell/blob/a4a4bee2205338a4e75d0e3701e9b1b071e6da89/VoxTell/VoxTell.py#L852): `pip_install("voxtell")` (line 847) and `pip_install("huggingface_hub")` (lines 854 and 876) are unversioned and run in Slicer's shared Python. voxtell's chain (nnunetv2 and friends) declares numpy, scipy, SimpleITK, requests, Pillow and similar packages that Slicer bundles; pip may upgrade or downgrade them, which affects users who never open this module and can break other extensions or Slicer itself. Unpinned installs also mean a future voxtell release can change behavior without any change in this repository.
  ```
          if importlib.util.find_spec("huggingface_hub") is None:
              logging.info("Installing huggingface_hub...")
              slicer.util.pip_install("huggingface_hub")
  ```
  Suggestion: Pin the versions you tested (or use a constraints file) and avoid reinstalling packages Slicer already provides; at minimum check the resolved versions and warn the user before changing Slicer-bundled packages.

### D4. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern

### D5. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (blocking, ok, concern)**
Ratings: deepseek blocking, flash-lite ok, haiku concern

### D6. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (concern, ok, minor)**
Ratings: deepseek concern, flash-lite ok, haiku minor


## Findings from some reviewers

### A failed run leaves an existing output segmentation without its closed-surface representation
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`VoxTell/VoxTell.py:1013`](https://github.com/lassoan/SlicerVoxTell/blob/a4a4bee2205338a4e75d0e3701e9b1b071e6da89/VoxTell/VoxTell.py#L1013): When the user selects an existing segmentation, its closed-surface representation is removed to speed up segment insertion, but it is only recreated at VoxTell.py:1064-1065, after the `with tempfile.TemporaryDirectory()` block. Any exception in the segment loop (e.g. `Failed to load generated label volume` at line 1037, or a terminology error) propagates out and the restore never runs, so the user's pre-existing segmentation is left without its surface representation and with partially added segments. The user's own data is modified in a way that is not rolled back.
  ```
              if segmentation.ContainsRepresentation(closedSurfaceRepresentationName):
                  recreateClosedSurface = True
                  removeClosedSurfaceStartTime = time.perf_counter()
                  segmentation.RemoveRepresentation(closedSurfaceRepresentationName)
  ```
  Suggestion: Wrap the segment-creation loop in try/finally and recreate the closed-surface representation in the finally block (or work on a temporary segmentation and merge on success).

### Model weights license and terms not verified
minor; license; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`VoxTell/VoxTell.py:880`](https://github.com/lassoan/SlicerVoxTell/blob/a4a4bee2205338a4e75d0e3701e9b1b071e6da89/VoxTell/VoxTell.py#L880): The extension downloads VoxTell weights from Hugging Face (mrokuss/VoxTell) at runtime. Their license terms were not in the repository, so users' right to use the model for their purpose (including any non-commercial clause) is unclear. Extension MIT license covers only the extension code.
  ```
  downloadPath = snapshot_download(
              repo_id="mrokuss/VoxTell",
  ```
  Suggestion: State the model license and any usage restrictions in README.md, and link to the model card.

### Model-weight and dependency license terms are not stated
minor; license; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`README.md:53`](https://github.com/lassoan/SlicerVoxTell/blob/a4a4bee2205338a4e75d0e3701e9b1b071e6da89/README.md#L53): The extension code is MIT (LICENSE.txt), which permits distribution, but the README documents no license or usage restrictions for the downloaded `voxtell_v1.1` weights or for the `voxtell`/`nnunetv2` packages it installs. Users cannot tell from the repository whether the weights are usable commercially or only for research. I could not verify the Hugging Face repository's license terms from this environment.
  ```
  - The extension does **not** send data to any external services.
  - Model files are downloaded from the official VoxTell Hugging Face repository (`mrokuss/VoxTell`).
  ```
  Suggestion: State the license of the VoxTell model weights (and of the voxtell package) in the README, and flag any non-commercial or research-only restriction.

### Output segmentation geometry is overwritten without checking it matches the input volume
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`VoxTell/VoxTell.py:1008`](https://github.com/lassoan/SlicerVoxTell/blob/a4a4bee2205338a4e75d0e3701e9b1b071e6da89/VoxTell/VoxTell.py#L1008): If the user picks an existing segmentation that was built on a different volume, this silently replaces its reference geometry with the current input volume's geometry, so pre-existing segments are re-interpreted in the new frame and results can be misaligned. There is no check or warning that the selected output segmentation belongs to the selected input volume.
  ```
              segmentationNode.SetReferenceImageGeometryParameterFromVolumeNode(inputVolumeNode)
  ```
  Suggestion: Compare the segmentation's reference geometry with the input volume and warn or refuse when they differ, or create a new segmentation node in that case.

### PyTorchUtils install is called with askConfirmation=False and a torch version exclusion
minor; environment; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`VoxTell/VoxTell.py:819`](https://github.com/lassoan/SlicerVoxTell/blob/a4a4bee2205338a4e75d0e3701e9b1b071e6da89/VoxTell/VoxTell.py#L819): The code suppresses PyTorchUtils' own confirmation dialog and forces `torch!=2.9.*` (VoxTell.py:486), so a user who already has torch 2.9 gets a different torch build installed into the shared environment. The user did click "Install dependencies and model", so consent exists, but the button text does not say that PyTorch will be replaced, and the exclusion is a workaround rather than a tested pin.
  ```
              if "askConfirmation" in installParameters:
                  installKwargs["askConfirmation"] = False
              if "torchVersionRequirement" in installParameters:
                  installKwargs["torchVersionRequirement"] = self.TORCH_VERSION_REQUIREMENT
  ```
  Suggestion: Keep the confirmation (or state in the button/tooltip that PyTorch may be reinstalled) and document why 2.9.x is excluded; prefer an explicit tested version range over a bare exclusion.

### Remove-all-segments deletes user data without confirmation
minor; soundness; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`VoxTell/VoxTell.py:313`](https://github.com/lassoan/SlicerVoxTell/blob/a4a4bee2205338a4e75d0e3701e9b1b071e6da89/VoxTell/VoxTell.py#L313): The button immediately removes every segment from the selected output segmentation, which may include manual segmentations the user made earlier. There is no confirmation dialog, so an accidental click is unrecoverable within the module.
  ```
  segmentation.RemoveAllSegments()
          self.updateSegmentListWidget()
  ```
  Suggestion: Ask for confirmation (slicer.util.confirmOkCancelDisplay) before removing segments.

### Source pinned to moving branch 'main'
minor; soundness; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`CMakeLists.txt:1`](https://github.com/lassoan/SlicerVoxTell/blob/a4a4bee2205338a4e75d0e3701e9b1b071e6da89/CMakeLists.txt#L1): scm_revision is "main", so the catalog does not identify a reviewed commit; the build can change without review. Policy treats branch references as non-blocking but this review covers only the stated commit a4a4bee.
  ```
  cmake_minimum_required(VERSION 3.16.3...3.19.7 FATAL_ERROR)
  ```
  Suggestion: Pin scm_revision in the catalog entry to a reviewed commit hash.

### `import torch` on module open to read GPU memory
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified, other lines) [`VoxTell/VoxTell.py:182`](https://github.com/lassoan/SlicerVoxTell/blob/a4a4bee2205338a4e75d0e3701e9b1b071e6da89/VoxTell/VoxTell.py#L182): `updateDeviceMemoryWarning` is called from `setup()` (line 104) and on every device change, importing torch (and initializing CUDA) just to read the VRAM size. This adds seconds to the first module open even for users who never run a segmentation, and the broad `except Exception: warningText = ""` hides any failure.
  ```
              try:
                  import torch
                  if torch.cuda.is_available():
                      totalMemoryBytes = torch.cuda.get_device_properties(0).total_memory
  ```
  Suggestion: Defer the torch import until the user actually runs a segmentation, or query VRAM lazily when the Advanced section is expanded.

### Inference test self-skips, so CI exercises almost nothing
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`VoxTell/VoxTell.py:1130`](https://github.com/lassoan/SlicerVoxTell/blob/a4a4bee2205338a4e75d0e3701e9b1b071e6da89/VoxTell/VoxTell.py#L1130): In a clean CI build the dependencies and model are absent, so `test_VoxTellSegmentationIfReady` returns immediately and only the instantiation/helper tests run. The pipeline itself (preprocessing, crop insertion, segment import) is never covered by automated tests.
  ```
          if not logic.areDependenciesInstalled():
              self.delayDisplay("Skipping segmentation test: dependencies are not installed.")
              return
  ```
  Suggestion: Add unit tests for the pure-Python helpers (torch version parsing, terminology lookup, cache keys) that run without torch or the model.

### No clinical-use disclaimer
info; utility; raised by haiku
- **haiku** (info, medium confidence, quote verified) [`README.md:4`](https://github.com/lassoan/SlicerVoxTell/blob/a4a4bee2205338a4e75d0e3701e9b1b071e6da89/README.md#L4): The README describes segmentation of CT/MRI/PET for research but has no statement that outputs are not for clinical decisions, nor validation information for the model.
  ```
  It is intended for research workflows where users need fast, prompt-based 3D segmentation directly in Slicer.
  ```
  Suggestion: Add a research-use-only disclaimer and a short note on model validation.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Well-structured ScriptedLoadableModule with a clear README/tutorial, MIT license, matching CMake/EXTENSION_DEPENDS, and no data exfiltration or obfuscation. The blocking problem is environment: after installing torch via PyTorchUtils, the module runs `slicer.util.pip_install("voxtell")`, which by the author's own comment pulls nnunetv2 — the exact package the index policy names as installing torch from PyPI — plus unpinned deps that can upgrade/downgrade Slicer-bundled numpy/scipy/SimpleITK/requests in the shared environment. Secondary issues: inference runs synchronously on the GUI thread with no cancel, and an existing output segmentation loses its closed-surface representation if a run fails. Model-weight license terms are not stated.
Not checked: The exact `scm_revision` was not resolved: the catalog entry uses `scm_revision: "main"` (a moving branch), so the reviewed source is the snapshot provided, not a pinned commit.; voxtell's and nnunetv2's declared dependency lists (including whether they pin or require torch, numpy, scipy, SimpleITK, requests) could not be inspected — no network access to PyPI.; The license and usage terms of the Hugging Face model repository `mrokuss/VoxTell` could not be verified.; The `voxtell` package source (whether it phones home, downloads additional payloads, or uses unsafe deserialization internally) was not inspected.; No build or runtime execution was performed; CMake/CTest behavior and the actual GPU/CPU inference path were not exercised.
Questions for the author: Does `voxtell` declare `torch` (directly or via nnunetv2) as a pip dependency, and what happens to the PyTorchUtils-installed CUDA torch when `pip_install("voxtell")` runs on a machine that already has it?; Would you be willing to install voxtell with `--no-deps` plus an explicit, pinned dependency list (or via the NNUNet extension's install logic) so torch and Slicer-bundled packages are never touched by pip?; What license do the `voxtell_v1.1` model weights carry, and may they be redistributed/used commercially?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
SlicerVoxTell is a well-structured extension that integrates the VoxTell free-text promptable 3D medical image segmentation model into 3D Slicer. All code adheres to Slicer conventions, uses PyTorchUtils correctly, includes proper licensing (MIT), and provides comprehensive setup and test mechanisms. 🟢 Recommend merge
Not checked: Dynamic network interactions at runtime during model download (huggingface_hub snapshot_download) and voxtell execution.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
The code is a single ScriptedLoadableModule with no startup-time installs, no telemetry, and no obvious malicious behavior; dependency install and model download happen only on explicit button clicks. The main admission concern is that the install path runs pip_install("voxtell"), which pulls nnunetv2 and therefore torch from PyPI, bypassing the PyTorch extension for torch. Source is pinned to branch "main", not a commit, and the model license was not verified.
Not checked: Source at scm_url/commit a4a4bee was not fetched; review is based only on the files supplied in the prompt (VoxTell.py, CMakeLists, README, LICENSE).; VoxTell/Resources/UI/VoxTell.ui and the icon were listed but not read.; The voxtell, nnunetv2 and PyTorchUtils package dependency trees and their torch constraints were not inspected.; Hugging Face model card and license for mrokuss/VoxTell were not inspected.; No CI build or test results were available; nothing was executed.

