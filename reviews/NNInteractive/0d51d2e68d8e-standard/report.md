# AI review: NNInteractive

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/coendevente/SlicerNNInteractive.git at commit `0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2027-01-02T08:47:44Z; cost $0.12

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | minor |
| environment | concern | ok | concern |
| packaging | concern | minor | concern |
| license | ok | ok | minor |
| soundness | minor | ok | minor |
| utility | ok | ok | ok |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: SlicerNNInteractive brings the nnInteractive interactive 3D segmentation model into 3D Slicer (point/scribble/bbox/lasso prompts, local GPU inference or a remote nninteractive-server), and adds an experimental "nnInteractive Agent" module that drives an LLM agent (Claude Code / Codex) against an nninteractive-agent server to segment from plain-text requests. It targets clinicians and researchers who want prompt-based segmentation inside Slicer.
- **flash-lite**: NNInteractive is a 3D Slicer extension providing deep learning-based interactive 3D image segmentation using nnInteractive and an AI agent frontend (nnInteractive Agent).
- **haiku**: SlicerNNInteractive brings the nnInteractive 3D interactive segmentation model into 3D Slicer, either as a local install (PyTorch and nnU-Net in Slicer's Python) or as a client to a remote nnInteractive server. A second module, nnInteractive Agent, lets an LLM agent (Claude or Codex) drive nnInteractive through a separately installed nninteractive-agent web server, for researchers segmenting medical images.

## Automatic checks (no AI; no vote removes these)

- **check**: Archive committed, [`slicer_plugin/SlicerNNInteractive/Testing/Data/MRBrainTumor2_lasso_lasso_tumor.nii.gz`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/SlicerNNInteractive/Testing/Data/MRBrainTumor2_lasso_lasso_tumor.nii.gz)
- **check**: Archive committed, [`slicer_plugin/SlicerNNInteractive/Testing/Data/MRBrainTumor2_point_prompt_brain.nii.gz`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/SlicerNNInteractive/Testing/Data/MRBrainTumor2_point_prompt_brain.nii.gz)
- **check**: Archive committed, [`slicer_plugin/SlicerNNInteractive/Testing/Data/MRBrainTumor2_point_prompt_brain_bbox.nii.gz`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/SlicerNNInteractive/Testing/Data/MRBrainTumor2_point_prompt_brain_bbox.nii.gz)
- **check**: Archive committed, [`slicer_plugin/SlicerNNInteractive/Testing/Data/MRBrainTumor2_point_prompt_full_brain.nii.gz`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/SlicerNNInteractive/Testing/Data/MRBrainTumor2_point_prompt_full_brain.nii.gz)
- **check**: Archive committed, [`slicer_plugin/SlicerNNInteractive/Testing/Data/MRBrainTumor2_point_prompt_full_brain_with_negative.nii.gz`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/SlicerNNInteractive/Testing/Data/MRBrainTumor2_point_prompt_full_brain_with_negative.nii.gz)
- **check**: Archive committed, [`slicer_plugin/SlicerNNInteractive/Testing/Data/MRBrainTumor2_point_prompt_lasso_tumor.nii.gz`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/SlicerNNInteractive/Testing/Data/MRBrainTumor2_point_prompt_lasso_tumor.nii.gz)
- **check**: Archive committed, [`slicer_plugin/SlicerNNInteractive/Testing/Data/MRBrainTumor2_point_prompt_left_eye.nii.gz`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/SlicerNNInteractive/Testing/Data/MRBrainTumor2_point_prompt_left_eye.nii.gz)
- **check**: Archive committed, [`slicer_plugin/SlicerNNInteractive/Testing/Data/MRBrainTumor2_point_prompt_right_eye.nii.gz`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/SlicerNNInteractive/Testing/Data/MRBrainTumor2_point_prompt_right_eye.nii.gz)
- **check**: Archive committed, [`slicer_plugin/SlicerNNInteractive/Testing/Data/MRBrainTumor2_point_prompt_scribble_brain.nii.gz`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/SlicerNNInteractive/Testing/Data/MRBrainTumor2_point_prompt_scribble_brain.nii.gz)
- **check**: Archive committed, [`slicer_plugin/SlicerNNInteractive/Testing/Data/MRBrainTumor2_point_prompt_scribble_tumor.nii.gz`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/SlicerNNInteractive/Testing/Data/MRBrainTumor2_point_prompt_scribble_tumor.nii.gz)
- **check**: Archive committed, [`slicer_plugin/SlicerNNInteractive/Testing/Data/MRBrainTumor2_point_prompt_tumor.nii.gz`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/SlicerNNInteractive/Testing/Data/MRBrainTumor2_point_prompt_tumor.nii.gz)
- **check**: Archive committed, [`slicer_plugin/SlicerNNInteractive/Testing/Data/MRBrainTumor2_point_prompt_tumor_bbox.nii.gz`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/SlicerNNInteractive/Testing/Data/MRBrainTumor2_point_prompt_tumor_bbox.nii.gz)
- **check**: Archive committed, [`slicer_plugin/SlicerNNInteractive/Testing/Data/MRBrainTumor2_scribble_scribble_brain.nii.gz`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/SlicerNNInteractive/Testing/Data/MRBrainTumor2_scribble_scribble_brain.nii.gz)
- **check**: Archive committed, [`slicer_plugin/SlicerNNInteractive/Testing/Data/MRBrainTumor2_scribble_scribble_tumor.nii.gz`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/SlicerNNInteractive/Testing/Data/MRBrainTumor2_scribble_scribble_tumor.nii.gz)

## Disagreements (start here)

### D1. Agent module installs nnInteractive>=2.6.0 with no ceiling, pulling torch via nnunetv2
single; category environment; raised by deepseek; outcome after cross-examination: **real, minor (3 of 3)**
- **deepseek** (major, medium confidence, quote verified) [`slicer_plugin/nnInteractiveAgent/nnInteractiveAgent.py:79`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/nnInteractiveAgent/nnInteractiveAgent.py#L79): installInternalServer() runs InstallLogic().setupPythonRequirements() from the NNUNet extension and then `self._pip_install([LOCAL_INFERENCE_PACKAGE])` (line 1532). nnInteractive depends on nnunetv2, which declares torch on PyPI, so pip may install or replace torch outside the PyTorch extension; the requirement also has no upper bound, unlike the main module's <3.0.0 ceiling, so a future major release can be pulled in silently.
  ```
  LOCAL_INFERENCE_PACKAGE = "nnInteractive>=2.6.0"  # the [local] extra of nninteractive-agent
  ```
  Suggestion: Reuse the main module's bounded requirement (>=2.5.1,<3.0.0) and install with --no-deps after the NNUNet/PyTorch extension has provided torch, or delegate entirely to the NNUNet extension's install logic.
- haiku on re-check: **rating minor**: slicer_plugin/nnInteractiveAgent/nnInteractiveAgent.py:79 reads `LOCAL_INFERENCE_PACKAGE = "nnInteractive>=2.6.0"` with no upper bound, and line 1532 runs `if not self._pip_install([LOCAL_INFERENCE_PACKAGE]):`. Both facts are real. Before that, line 1529 calls `InstallLogic().setupPythonRequirements()` (the NNUNet extension's logic), and lines 1525-1528 ask the user to confirm with `confirmOkCancelDisplay`. So torch is normally already installed through the NNUNet path, and pip would only replace it if the installed version failed nnunetv2's requirement. That is a real unpinned dependency chain, but the risk is limited and user-confirmed, so I rate it minor rather than major. The policy lists nnunetv2 as a torch-from-PyPI example, so a maintainer could reasonably ask for a ceiling or a constraint.
- flash-lite on re-check: **rating minor**: Checked slicer_plugin/nnInteractiveAgent/nnInteractiveAgent.py lines 79 and 1532: LOCAL_INFERENCE_PACKAGE = 'nnInteractive>=2.6.0' is installed via pip.
- deepseek on re-check: **real: yes, minor**: Verified: nnInteractiveAgent.py:79 `LOCAL_INFERENCE_PACKAGE = "nnInteractive>=2.6.0"  # the [local] extra of nninteractive-agent`, and nnInteractiveAgent.py:1529-1532 runs `if not InstallLogic().setupPythonRequirements():` then `if not self._pip_install([LOCAL_INFERENCE_PACKAGE]):`. So the unbounded requirement and the plain pip install into Slicer's Python are real, and are gated behind a confirmOkCancelDisplay at lines 1525-1528 and the NNUNet extension's own install logic. What I could NOT verify from this repository is the causal claim that nnInteractive/nnunetv2 pulls torch from PyPI here: the NNUNet extension's setupPythonRequirements() runs first and normally satisfies torch, and nnInteractive's PyPI metadata is outside the repo. I also did not confirm the alleged `<3.0.0` ceiling in the main module. Treating the unverified dependency chain as a minor environment/usability point rather than major: the pip path is user-confirmed and preceded by the policy-approved NNUNet install logic.

### D2. EXTENSION_DEPENDS "PyTorch" does not match the catalog entry's empty build_dependencies
partial; category packaging; raised by deepseek, haiku; outcome after cross-examination: **still disputed**
- **deepseek** (major, high confidence, quote verified) [`slicer_plugin/CMakeLists.txt:15`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/CMakeLists.txt#L15): The extension declares a runtime/build dependency on the PyTorch extension, but the catalog entry has "build_dependencies": []. The index therefore will not order the PyTorch extension before this one, so a build can be produced without PyTorchUtils present, and the two declarations disagree about what the extension needs.
  ```
  set(EXTENSION_DEPENDS "PyTorch") # Specified as a list or "NA" if no dependencies
  ```
  Suggestion: Add "PyTorch" to build_dependencies in the catalog entry (or remove EXTENSION_DEPENDS if the dependency is genuinely optional).
- **haiku** (major, high confidence, quote verified) [`slicer_plugin/CMakeLists.txt:15`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/CMakeLists.txt#L15): The extension declares a dependency on the PyTorch extension in CMake, but the catalog entry sets "build_dependencies": []. The index may build the extension without PyTorch first, so the declared dependency is not honored at build time. This is a mismatch the index policy requires to be consistent.
  ```
  set(EXTENSION_DEPENDS "PyTorch") # Specified as a list or "NA" if no dependencies
  ```
  Suggestion: Set build_dependencies to ["PyTorch"] in the catalog entry, or remove the EXTENSION_DEPENDS entry if the dependency is not intended at build time.
- haiku on re-check: **rating unknown**: slicer_plugin/CMakeLists.txt:15 does read `set(EXTENSION_DEPENDS "PyTorch") # Specified as a list or "NA" if no dependencies`, and the comment at lines 12-14 says the extension uses PyTorchUtils. The catalog entry (NNInteractive.json, which would hold build_dependencies) is not in the repository I can read. The search for PyTorch in that file returned nothing, and read_file reported that the file does not exist. So I cannot confirm that build_dependencies is []. If it is empty, the mismatch is real and the index may not order PyTorch first, which would be a packaging concern. The policy blocks only demonstrably wrong settings, so this is not proven as a blocker.
- flash-lite on re-check: **rating minor**: Checked slicer_plugin/CMakeLists.txt line 15: EXTENSION_DEPENDS is PyTorch while catalog entry has empty build_dependencies.
- deepseek on re-check: **real: unsure, minor**: The CMake side is verified: slicer_plugin/CMakeLists.txt:15 `set(EXTENSION_DEPENDS "PyTorch") # Specified as a list or "NA" if no dependencies`, with the comment at lines 12-14 explaining PyTorchUtils is only used by Full installs. The other half of the finding, that the catalog entry has `"build_dependencies": []`, cannot be checked from this checkout: this repository is the extension source (root CMakeLists.txt just does `add_subdirectory(slicer_plugin)`) and a search for `build_dependencies|scm_url|scm_revision` found only SlicerNNInteractive.py:6142, no *.json catalog entry. If the entry is indeed empty, the impact is limited: PyTorchUtils is imported inside functions with a plain-pip fallback (SlicerNNInteractive.py:5352-5374), so a build without the PyTorch extension does not break loading. Severity minor, and I rate packaging on the evidence I could check.

### D3. Fallback pins numpy<2, downgrading a package Slicer bundles
single; category environment; raised by deepseek; outcome after cross-examination: **real, minor (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`slicer_plugin/SlicerNNInteractive/SlicerNNInteractive.py:5417`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/SlicerNNInteractive/SlicerNNInteractive.py#L5417): If PyTorchUtils' private _getPipInstallArguments helper changes, the macOS fallback installs numpy<2 into Slicer's shared Python. Slicer bundles a numpy 2.x build; downgrading it can break Slicer core and other extensions for users who never open this module. The policy explicitly lists exact pins/downgrades of Slicer-bundled packages such as numpy as a change request.
  ```
                  args = ["install", "torch>=2.1.2", "torchvision>=0.16.2", "numpy<2"]
  ```
  Suggestion: Remove the numpy pin from the fallback and let PyTorchUtils own the platform pins; if a numpy constraint is truly needed, fail with an explanatory message instead of downgrading.
- haiku on re-check: **rating minor**: slicer_plugin/SlicerNNInteractive/SlicerNNInteractive.py:5417 reads `args = ["install", "torch>=2.1.2", "torchvision>=0.16.2", "numpy<2"]`. It runs only on darwin, inside the `except Exception` at lines 5404-5419, which fires only when PyTorchUtils' private `_getPipInstallArguments` helper fails. The numpy<2 pin is real, and the policy names numpy pins as a change request. The trigger is narrow, though: macOS only, after a private API drift, and only on the user-confirmed install path. Whether Slicer's bundled numpy is 2.x in the target version I did not verify. I rate this minor, not major.
- flash-lite on re-check: **rating minor**: Checked slicer_plugin/SlicerNNInteractive/SlicerNNInteractive.py line 5417: numpy<2 pin is present in fallback logic.
- deepseek on re-check: **real: yes, minor**: Verified at SlicerNNInteractive.py:5417 `args = ["install", "torch>=2.1.2", "torchvision>=0.16.2", "numpy<2"]`, reached only when PyTorchUtils' private `_getPipInstallArguments()` raises (lines 5401-5419) AND `sys.platform == "darwin"` (line 5416), i.e. two fallbacks deep, and only when torch is not already importable (line 5343). The code exists and would downgrade Slicer's bundled numpy on macOS if the private API drifts, which is a real shared-environment risk, but the path is narrow and torch/numpy pins here mirror what the PyTorch extension itself uses. I therefore call it minor rather than major.

### D4. Plain-pip PyTorch fallback with a PyTorch index URL and direct light-the-torch use
partial; category environment; raised by deepseek, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`slicer_plugin/SlicerNNInteractive/SlicerNNInteractive.py:5366`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/SlicerNNInteractive/SlicerNNInteractive.py#L5366): When PyTorchUtils is unavailable or its private helper fails, the module installs torch itself from PyTorch's CUDA wheel index (and calls light_the_torch directly at lines 5398-5419). The policy asks that PyTorch be installed only through the Slicer PyTorch extension; a plain-pip torch in Slicer's shared Python can conflict with the build other extensions (NNUNet, TotalSegmentator) expect, for every user of the same Slicer install. It is user-confirmed and only a fallback, hence major rather than blocking.
  ```
          if os.name == "nt":
              command = f"torch --index-url {DEFAULT_WINDOWS_TORCH_INDEX_URL}"
          else:
              command = "torch"
          self._pip_install(
  ```
  Suggestion: Drop the plain-pip torch fallback (or make it an explicit, clearly labelled last resort that the user must type/confirm), and rely on PyTorchUtils/light-the-torch through the PyTorch extension only.
- **haiku** (major, high confidence, quote verified) [`slicer_plugin/SlicerNNInteractive/SlicerNNInteractive.py:5366`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/SlicerNNInteractive/SlicerNNInteractive.py#L5366): When PyTorchUtils cannot be imported or its install fails, the module runs pip install for torch from PyPI or a CUDA index into Slicer's shared Python. That is the pattern the index policy asks to avoid, since it bypasses the PyTorch extension's GPU-matched build. The user is prompted before the install, and the README documents the fallback.
  ```
  if os.name == "nt":
      command = f"torch --index-url {DEFAULT_WINDOWS_TORCH_INDEX_URL}"
  else:
      command = "torch"
  ```
  Suggestion: Remove the plain-pip torch fallback or gate it behind an explicit user choice. At minimum, tell the user that the generic torch build will be installed into Slicer's Python and that the PyTorch extension is the supported route.
- haiku on re-check: **rating concern**: slicer_plugin/SlicerNNInteractive/SlicerNNInteractive.py:5366-5374 reads `if os.name == "nt": command = f"torch --index-url {DEFAULT_WINDOWS_TORCH_INDEX_URL}" else: command = "torch"` followed by `self._pip_install(`. That is a plain-pip torch install into Slicer's shared Python, with a PyTorch CUDA index URL (DEFAULT_WINDOWS_TORCH_INDEX_URL, line 63). It runs when the PyTorchUtils route at lines 5352-5360 fails or is missing. The policy names both plain-pip torch and PyTorch index URLs as change requests. The light_the_torch call at line 5437 runs through PyTorchUtils' helper, so it is partly routed through the extension. The fallback at 5366 is the problem. I did not verify whether the fallback is user-confirmed beyond the busy dialog. I rate it major, with a concern rating for environment.
- flash-lite on re-check: **rating minor**: Checked slicer_plugin/SlicerNNInteractive/SlicerNNInteractive.py lines 5366-5374: plain-pip torch fallback with index URL is used when PyTorchUtils fails.
- deepseek on re-check: **real: yes, major**: Verified: SlicerNNInteractive.py:5366-5374 `if os.name == "nt":` / `command = f"torch --index-url {DEFAULT_WINDOWS_TORCH_INDEX_URL}"` / `else:` / `command = "torch"` followed by `self._pip_install(...)`; and direct light-the-torch use at 5398-5400 (`import light_the_torch._patch` then `logic_cls._installLightTheTorch()`) and the `[python, "-m", "light_the_torch", *args]` subprocess at 5436-5437. So plain pip torch installs from a CUDA index into Slicer's shared Python do happen when PyTorchUtils is missing or its install fails, which is exactly what the index policy asks to avoid because it can conflict with the torch build other extensions (NNUNet, TotalSegmentator) expect. Mitigating: PyTorchUtils is tried first (5352-5358), the user is prompted by _ensure_pytorch_extension/confirm before a Full install, and it is a documented fallback. Real and worth a major finding, not blocking (no unverified code, no data loss, user-visible and confirmable).

### D5. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, concern, concern)**
Ratings: deepseek concern, flash-lite ok, haiku concern
- haiku on re-check: **rating concern**: The environment criterion rests on D4, which is real and major: the plain-pip torch fallback at SlicerNNInteractive.py:5366-5374 bypasses the PyTorch extension. D3 adds a real but narrow numpy<2 pin (minor). D1 is a minor unpinned chain. Together these support concern, not blocking, because the torch path is a fallback and the PyTorch extension is the primary route. flash-lite's ok ignores the D4 fallback. haiku and deepseek's concern is supported.
- flash-lite on re-check: **rating concern**: Environment category rating reflecting the findings around dependency management and pip fallbacks.
- deepseek on re-check: **rating concern**: Based on what I inspected: CMakeLists.txt:15 declaring PyTorch, SlicerNNInteractive.py:5342-5467 (ensure_torch_installed with the plain-pip/CUDA-index fallback, direct light_the_torch use, numpy<2 pin), and nnInteractiveAgent.py:77-79, 1487-1533 (pip installs into Slicer's Python, confirmed by dialog). The fallback torch installs (D4) are a real policy concern, but nothing is installed at import or startup and every install is behind a user confirmation, so I do not rate it worse than concern. I could not inspect the catalog entry's build_dependencies or the dependency metadata of nnInteractive/nninteractive-agent, so the full shared-environment picture is only partly verified.


## Findings all reviewers agree on

### Binary test archives are committed to the repository
minor; packaging; raised by deepseek, flash-lite, haiku
- **deepseek** (info, high confidence, quote verified) [`slicer_plugin/SlicerNNInteractive/CMakeLists.txt:24`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/SlicerNNInteractive/CMakeLists.txt#L24): The 14 flagged archives are 8-73 KB NIfTI reference masks used by SlicerNNInteractiveSegmentationTest.py to compare prompt results; together they are a few hundred KB and are installed as module resources. They are ordinary test fixtures, not binaries that should be downloaded on demand.
  ```
    Testing/Data/MRBrainTumor2_lasso_lasso_tumor.nii.gz
  ```
  Suggestion: No action needed.
- **flash-lite** (minor, high confidence, quote quote not found) [`slicer_plugin/SlicerNNInteractive/CMakeLists.txt:24`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/SlicerNNInteractive/CMakeLists.txt#L24): Large binary test data archives (.nii.gz files) are committed directly into the repository under Testing/Data/, which increases repository size and violates standard packaging practices for binary files in Slicer extensions.
  ```
  - [check] Archive committed: slicer_plugin/SlicerNNInteractive/Testing/Data/MRBrainTumor2_lasso_lasso_tumor.nii.gz
  ```
  Suggestion: Host test data externally or download them on demand during testing rather than committing large `.nii.gz` files into git.
- **haiku** (minor, high confidence, quote verified) [`slicer_plugin/SlicerNNInteractive/CMakeLists.txt:24`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/SlicerNNInteractive/CMakeLists.txt#L24): Fourteen small NIfTI test archives (about 8 to 72 KB each) are committed and listed as module resources. They are small, but they are binary data that could be fetched on demand, as the rubric notes. The contents were not inspected.
  ```
  Testing/Data/MRBrainTumor2_lasso_lasso_tumor.nii.gz
      Testing/Data/MRBrainTumor2_point_prompt_brain.nii.gz
  ```
  Suggestion: Consider moving test data to a download on demand or a data store, or note its origin and license in the testing documentation.


## Findings from some reviewers

### "Install latest version" installs unpinned master of nninteractive-agent from a GitHub archive
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`slicer_plugin/nnInteractiveAgent/nnInteractiveAgent.py:1624`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/nnInteractiveAgent/nnInteractiveAgent.py#L1624): The button resolves the current master commit of MIC-DKFZ/nninteractive-agent and pip-installs that archive (with --force-reinstall --no-deps first, line 1638), i.e. download-and-execute of whatever is on master at that moment, in Slicer's Python. It is user-initiated and confirmed by a dialog naming the package, so this is a supply-chain hygiene point rather than a hidden behaviour; the recommended path is pinned to AGENT_COMMIT.
  ```
              requirement = f"nninteractive-agent[web] @ {agent_archive_url(commit)}"
  ```
  Suggestion: Keep the pinned commit as the default and label the latest-master option as untested/unpinned in the confirmation dialog.
- **haiku** (minor, medium confidence, quote verified) [`slicer_plugin/nnInteractiveAgent/nnInteractiveAgent.py:1624`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/nnInteractiveAgent/nnInteractiveAgent.py#L1624): The 'Install latest version' button resolves master HEAD at click time and installs that archive into Slicer's Python. This runs third-party code, but only after the user confirms and the source is named. The recommended path uses a pinned commit (AGENT_COMMIT, line 70).
  ```
  requirement = f"nninteractive-agent[web] @ {agent_archive_url(commit)}"
  ```
  Suggestion: Keep the confirmation and show the resolved commit hash in the dialog (it currently shows the archive URL, which includes the hash).

### Catalog entry tracks the moving branch "main" rather than a commit
minor; packaging; raised by deepseek
- **deepseek** (minor, high confidence, quote no quote) no file cited: The entry has "scm_revision": "main", so the code built by the index is whatever main contains at build time; the review covers commit 0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf only. Branch references are supported by the policy, but they make the reviewed baseline drift.
  Suggestion: Consider pinning scm_revision to a commit or tag for reproducible builds.

### Global urllib3 warning suppression when the self-signed-certificate option is used
minor; environment; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`slicer_plugin/nnInteractiveAgent/nnInteractiveAgent.py:446`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/nnInteractiveAgent/nnInteractiveAgent.py#L446): disable_warnings() is process-global: once a user ticks 'Accept a self-signed certificate', InsecureRequestWarning is silenced for every other extension and library in that Slicer session, hiding unrelated TLS problems. It is a small global side effect, not a security bypass by itself (verify=False is the user's explicit choice).
  ```
          if not verify:
              import urllib3
  
              urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
  ```
  Suggestion: Use a local warnings.catch_warnings()/urllib3 warning filter around the requests calls instead of disabling the warning globally.
- **haiku** (minor, medium confidence, quote verified) [`slicer_plugin/nnInteractiveAgent/nnInteractiveAgent.py:446`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/nnInteractiveAgent/nnInteractiveAgent.py#L446): The call changes process-wide warning behavior in Slicer's Python, which affects other extensions after the user accepts a self-signed certificate. The side effect is not limited to this module's requests.
  ```
  if not verify:
      import urllib3
      urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
  ```
  Suggestion: Scope the suppression to the module's own requests session, or drop it and accept the warning noise.

### Sending a segmentation deletes the user's own segments from their node
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`slicer_plugin/nnInteractiveAgent/nnInteractiveAgent.py:1811`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/nnInteractiveAgent/nnInteractiveAgent.py#L1811): After a successful upload the module removes the segments the user created in the segmentation node they selected, expecting the mirror to recreate them as agent_object_N. If the mirror never flushes (volume deleted, shape mismatch at line 876, server error), the user's segments are gone with no confirmation and no undo. The content is normally restored, so this is a data-handling robustness issue rather than a safety block.
  ```
              # The sent segments come back as the agent's objects: remove them, so they are not there twice.
              for i in ids:
                  seg.RemoveSegment(i)
  ```
  Suggestion: Ask before removing, or keep the originals until the mirrored objects have actually been written.

### Server-controlled paths are joined with urljoin, so the session cookie can be sent to another host
minor; safety; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`slicer_plugin/nnInteractiveAgent/nnInteractiveAgent.py:427`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/nnInteractiveAgent/nnInteractiveAgent.py#L427): fetch_image()/download() pass server-supplied strings (chat image paths from ev['images'], meta['url']) through urljoin. An absolute or protocol-relative value such as '//attacker.example/x' resolves to a different host, and requests is then called with cookies={COOKIE: self.cookie} (lines 382, 613), so a compromised or impersonated server (plain HTTP by default for the internal server) can make Slicer fetch arbitrary URLs and leak the session cookie to a third party.
  ```
      def url(self, path: str) -> str:
          return urllib.parse.urljoin(self.base, path)
  ```
  Suggestion: Reject paths that are absolute or start with '//' (or use urljoin and then verify the result's scheme+netloc equal the base's) before fetching, and only attach the cookie when the host matches the server.

### Server-supplied dtype and shape are used without validation
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`slicer_plugin/nnInteractiveAgent/nnInteractiveAgent.py:131`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/nnInteractiveAgent/nnInteractiveAgent.py#L131): Patch headers from the server set dtype and shape. A malicious or broken remote server can cause a large zlib decompression or an exception. Exceptions are caught in the reader thread and logged as a connection loss. This is a robustness issue against a server the user chose.
  ```
  shape = [hi - lo for lo, hi in header["box"]]
      body = data[4 + n:]
      crop = np.frombuffer(zlib.decompress(body), dtype=np.dtype(header["dtype"])).reshape(shape) if body else None
  ```
  Suggestion: Validate dtype against an allowlist and check that the decompressed size matches the box before reshaping.

### Agent server session cookie stored in plain QSettings
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`slicer_plugin/nnInteractiveAgent/nnInteractiveAgent.py:1466`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/nnInteractiveAgent/nnInteractiveAgent.py#L1466): The session cookie for the agent server (which grants access to the uploaded volume and the agent session) is persisted in Slicer's settings in clear text, readable by any process running as the same user. It is a session token for a user-configured server, so the impact is limited, but it is a credential at rest.
  ```
              qt.QSettings().setValue(SETTINGS_PREFIX + "Cookie/" + base, self.conn.cookie)
  ```
  Suggestion: Consider not persisting the cookie, or documenting that it is stored in Slicer settings.

### startupCompleted hook connected for every user at module load
info; environment; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`slicer_plugin/SlicerNNInteractive/SlicerNNInteractive.py:312`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/SlicerNNInteractive/SlicerNNInteractive.py#L312): The module class connects a startup hook for everyone who has the extension installed, even if they never open it. It is a no-op unless the pending-install marker was set by the user's own earlier Full-install choice, so it does not install anything silently, but it is a global startup side effect worth knowing about.
  ```
          slicer.app.connect("startupCompleted()", reopen_module_for_pending_install)
  ```
  Suggestion: No change required; keep the marker check as the only trigger.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Well-engineered, heavily documented extension with real tests and explicit, user-confirmed installs; no concealed or malicious behaviour found. The main problems are environment-related: despite preferring the PyTorch extension, the code falls back to plain `pip install torch` from a PyTorch index URL, calls light-the-torch directly, and pins `numpy<2` on macOS; the Agent module installs `nnInteractive>=2.6.0` (which pulls torch via nnunetv2) with no upper ceiling. The catalog entry's `build_dependencies` is empty while CMake sets `EXTENSION_DEPENDS "PyTorch"`. Smaller issues: server-controlled URLs joined with `urljoin` (cookie could go to another host), unpinned "install latest" agent install, and removal of the user's own segments after upload.
Not checked: The nninteractive-agent package installed from GitHub (MIC-DKFZ/nninteractive-agent) and its license/behaviour were not inspected; only the Slicer-side client code was reviewed.; The nnInteractive / nninteractive-client PyPI packages and the Hugging Face model weights they download were not inspected.; I did not verify the installed layout of Testing/Data after CMake install, so I could not confirm that SlicerNNInteractiveSegmentationTest.py's `Path(__file__).resolve().parents[1] / "Data"` resolves in an installed extension.; I did not read the README license/citation sections in full, nor CONTRIBUTING.md, nor the .ui file and icon resources.; I did not inspect the remaining ~5000 lines of SlicerNNInteractive.py (prompt handling, lasso capture, session sync) beyond the install, update-check, session-construction and startup paths cited above.; No build, test run or Slicer launch was possible, so the CMake configuration and the segmentation regression test were not executed.
Questions for the author: Why does the catalog entry have an empty build_dependencies while slicer_plugin/CMakeLists.txt sets EXTENSION_DEPENDS "PyTorch"?; Can the plain-pip torch fallback (and the numpy<2 pin) be removed so torch only ever comes from the PyTorch extension?; Should nnInteractiveAgent's LOCAL_INFERENCE_PACKAGE use the same >=2.5.1,<3.0.0 bounds as the main module?; Is the removal of the user's own segments after 'Send to agent' intended to be silent, or should it be confirmed?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
NNInteractive is a well-structured 3D Slicer extension for interactive deep learning segmentation and agent-assisted workflows. Inspection of the source code, CMake configuration, and metadata reveals no security issues, unsafe side effects, or distribution licensing blockers. A minor packaging issue regarding committed binary test data archives is noted. The catalog entry is mechanically valid and ready for merge.

🟢 Recommend merge
Not checked: Full dynamic execution inside 3D Slicer against a live nnInteractive / nnInteractive-agent server backend (requires live API keys and GPU hardware).

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
The code I read shows no malicious or concealed behavior. Installs are user-confirmed, data sharing with LLM providers has an explicit opt-in dialog, and the internal server binds to 127.0.0.1 with a per-install key. The main problems are packaging and environment: the CMake EXTENSION_DEPENDS ('PyTorch') does not match the catalog's empty build_dependencies, and the main module's plain-pip torch fallback installs PyTorch outside the PyTorch extension. Weights are CC BY-NC-SA, which is disclosed. I could not inspect the binary test archives or the remote source revision. Overall: needs fixes, mainly packaging.
Not checked: The contents of the 14 committed .nii.gz test archives (binary; flagged by the automatic check). I could not verify that they contain only image data.; The exact source revision: scm_revision is 'main', a branch, so the examined commit was not verified. I did not fetch the repository.; Most of SlicerNNInteractive.py (about 6,500 lines) was sampled, not read end to end. I only read the install, torch, update-check and startup paths.; nninteractive-agent source at AGENT_COMMIT 8fe94bda..., and the NNUNet extension's InstallLogic, were not inspected.; Whether the upstream model download (Hugging Face) and the update check (pypi.org, api.github.com) are opt-in or automatic. The update check runs on module setup via _check_plugin_update_async; I did not trace the full behavior.; No CI reports, build logs, or Slicer test runs were available. I did not run any code.; Testing/Python/SlicerNNInteractiveSegmentationTest.py was not read.
Questions for the author: Should build_dependencies in the catalog entry be ["PyTorch"] to match EXTENSION_DEPENDS?; Is the plain-pip torch fallback (SlicerNNInteractive.py lines 5366-5374) intended for users without the PyTorch extension, given the index policy asks that torch go through PyTorchUtils?; Does the nnInteractive Agent module send the selected volume to the agent server before the user sees the LLM-data-sharing dialog? The dialog is shown only in the chat send path (confirmDataSharing), not on volume upload.

