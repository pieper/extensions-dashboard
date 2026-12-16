# AI review: ImpactSynth

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/vboussot/SlicerImpactSynth at commit `188d1959ef0c6782fcebc9a533b0ccb9964410bf`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2026-12-16T15:11:51Z; cost $0.03

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | unknown |
| environment | minor | ok | unknown |
| packaging | minor | ok | minor |
| license | ok | ok | minor |
| soundness | minor | ok | minor |
| utility | minor | ok | ok |
| **overall** | minor issues | no concerns | minor issues |

## What each reviewer says the extension does

- **deepseek**: ImpactSynth is a 3D Slicer front-end for the TotalSynth deep-learning models that generate synthetic CT from MRI or CBCT, plus evaluation, uncertainty and segmentation of the result. It is aimed at radiotherapy / medical-imaging researchers who want sCT generation inside Slicer.
- **flash-lite**: ImpactSynth is a 3D Slicer extension providing deep learning-based whole-body synthetic CT generation from MRI or CBCT, quantitative evaluation, uncertainty estimation, and segmentation powered by the KonfAI framework.
- **haiku**: ImpactSynth is a Slicer scripted module that runs KonfAI-packaged TotalSynth models to generate synthetic CT from MRI or CBCT, evaluates the sCT against a reference CT, estimates uncertainty, and runs CT-trained segmentation on the sCT. It is aimed at radiotherapy and imaging researchers who use 3D Slicer.

## Findings from some reviewers

### Documentation links a tutorial video that is not in the repository
minor; utility; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`README.md:40`](https://github.com/vboussot/SlicerImpactSynth/blob/188d1959ef0c6782fcebc9a533b0ccb9964410bf/README.md#L40): Screenshots/SlicerImpactSynth-tutorial.mp4 does not exist in the repository (the Screenshots folder contains only main.png and tutorial/01-08 images), so the link in README.md:40 and TUTORIAL.md:3 is broken. The README also embeds a GitHub user-attachment URL (line 37) that may not be reachable from the extension's own documentation.
  ```
  **[Watch the walkthrough](Screenshots/SlicerImpactSynth-tutorial.mp4)** (2 min, with captions), recorded on a head-and-neck MRI/CT pair and a head-and-neck CBCT/CT pair of the public SynthRAD2025 dataset.
  ```
  Suggestion: Commit the video (or host it and link to the hosted copy) or remove the dead link.
- **haiku** (minor, medium confidence, quote verified) [`README.md:40`](https://github.com/vboussot/SlicerImpactSynth/blob/188d1959ef0c6782fcebc9a533b0ccb9964410bf/README.md#L40): The README and TUTORIAL.md link a local MP4 that does not appear in the file listing. The link would be broken unless the file is added or the link is changed to the user-attachments URL.
  ```
  **[Watch the walkthrough](Screenshots/SlicerImpactSynth-tutorial.mp4)** (2 min, with captions)
  ```
  Suggestion: Commit the MP4 (or use a hosted URL) or update both links.

### KonfAI imported at module-import time, so its import side effects run at Slicer startup
minor; environment; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`ImpactSynth/ImpactSynth.py:17`](https://github.com/vboussot/SlicerImpactSynth/blob/188d1959ef0c6782fcebc9a533b0ccb9964410bf/ImpactSynth/ImpactSynth.py#L17): Slicer imports every installed scripted module at startup to discover it, so this top-level import executes KonfAI's module-level code for all users who have ImpactSynth installed, even those who never open the module. Any side effect in KonfAI (package checks, pip installs, logging configuration) therefore happens at startup; it also means the module fails to load with an ImportError if KonfAI is missing rather than showing a friendly message. I could not inspect KonfAI to see whether its import has side effects.
  ```
  import slicer
  from KonfAI import KonfAIAppTemplateWidget, KonfAICoreWidget, _is_reload_setup
  ```
  Suggestion: Move the KonfAI import inside setup() (as already done for the version check at line 100) and show a clear error if KonfAI is not installed.
- **haiku** (info, high confidence, quote verified) [`ImpactSynth/ImpactSynth.py:18`](https://github.com/vboussot/SlicerImpactSynth/blob/188d1959ef0c6782fcebc9a533b0ccb9964410bf/ImpactSynth/ImpactSynth.py#L18): Package installation into Slicer's Python, model downloads from Hugging Face, and subprocess execution of konfai-apps are described in the docs (README.md:134, TUTORIAL.md:27-28) but are implemented in the KonfAI extension. A reviewer must audit that dependency before approval.
  ```
  from KonfAI import KonfAIAppTemplateWidget, KonfAICoreWidget, _is_reload_setup
  ```
  Suggestion: Reference the reviewed KonfAI revision, and document the first-run pip install and download behaviour with user consent wording.

### Module depends on a private KonfAI symbol
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`ImpactSynth/ImpactSynth.py:119`](https://github.com/vboussot/SlicerImpactSynth/blob/188d1959ef0c6782fcebc9a533b0ccb9964410bf/ImpactSynth/ImpactSynth.py#L119): The module imports and calls _is_reload_setup, a private (underscore-prefixed) helper of the KonfAI extension. The API-version guard only checks the major version, so a KonfAI release that renames or removes this private helper will break ImpactSynth setup with an AttributeError/ImportError even though the declared API major still matches.
  ```
  if _is_reload_setup("SlicerImpactSynth"):
      self.konfai_core.enter()
  ```
  Suggestion: Expose the helper as public API in KonfAI, or guard the call with hasattr/getattr and a fallback.

### PyTorch runtime requirement is documented but not declared as an extension dependency
minor; packaging; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`CMakeLists.txt:13`](https://github.com/vboussot/SlicerImpactSynth/blob/188d1959ef0c6782fcebc9a533b0ccb9964410bf/CMakeLists.txt#L13): README.md:133 and TUTORIAL.md:13-14 state that PyTorch must come from the SlicerPyTorch extension, but only KonfAI is declared in EXTENSION_DEPENDS and in the catalog build_dependencies. If KonfAI's own entry does not declare SlicerPyTorch, users can install ImpactSynth without PyTorch and the module will fail at run time. Whether KonfAI declares it transitively could not be verified.
  ```
  set(EXTENSION_DEPENDS "KonfAI")
  ```
  Suggestion: Declare the PyTorch extension (SlicerPyTorch) in EXTENSION_DEPENDS and in the catalog build_dependencies, or confirm that KonfAI already declares it.
- **haiku** (info, medium confidence, quote verified) [`CMakeLists.txt:7`](https://github.com/vboussot/SlicerImpactSynth/blob/188d1959ef0c6782fcebc9a533b0ccb9964410bf/CMakeLists.txt#L7): The catalog entry uses scm_revision 'main', so the built code can change without a catalog update. This is supported by policy but means the reviewed commit (188d1959) may differ from what users build.
  ```
  set(EXTENSION_HOMEPAGE "https://github.com/vboussot/SlicerImpactSynth")
  ```
  Suggestion: Pin scm_revision to a reviewed commit for stable builds.

### Python unittest target registered but the module contains no test
minor; packaging; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`ImpactSynth/CMakeLists.txt:24`](https://github.com/vboussot/SlicerImpactSynth/blob/188d1959ef0c6782fcebc9a533b0ccb9964410bf/ImpactSynth/CMakeLists.txt#L24): ImpactSynth.py has no unittest.TestCase subclass and no __main__ block (searches for 'unittest', 'def test' and '__main__' in the file return nothing), and ImpactSynth/Testing/Python/CMakeLists.txt has its only test line commented out. The registered ctest therefore exercises nothing, so regressions in the module (for example the KonfAI API-version guard) are not caught by CI.
  ```
  # Register the unittest subclass in the main script as a ctest.
  # Note that the test will also be available at runtime.
  slicer_add_python_unittest(SCRIPT ${MODULE_NAME}.py)
  ```
  Suggestion: Add a minimal ScriptedLoadableModuleTest subclass to ImpactSynth.py, or remove the slicer_add_python_unittest call.

### konfai-apps is pip-installed into Slicer's Python on first module opening (code lives in KonfAI, not inspectable here)
minor; environment; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`README.md:133`](https://github.com/vboussot/SlicerImpactSynth/blob/188d1959ef0c6782fcebc9a533b0ccb9964410bf/README.md#L133): The documented behaviour installs a PyPI package into Slicer's shared Python environment when the module is first opened. That is acceptable only if the user is asked for confirmation and if the package does not pull or pin torch/numpy itself; the installing code is in the KonfAI extension (SlicerKonfAI), which is outside this repository and was not available for inspection. This is a review gap that should be closed by reviewing the KonfAI extension's install logic.
  ```
  1. Install **3D Slicer ≥ 5.10**, then from the **Extensions Manager** the **PyTorch** extension (SlicerPyTorch) and **ImpactSynth**. The **KonfAI** extension is installed with it.
  2. Restart Slicer and open **Impact Synth** (category **Image Synthesis**). On the first opening, `konfai-apps` is installed into Slicer's Python.
  ```
  Suggestion: Confirm in the KonfAI extension that the install is user-confirmed, that it does not install or pin torch (PyTorch must come from the SlicerPyTorch extension), and that it does not downgrade Slicer-bundled packages.

### Cited arXiv identifier could not be verified
info; utility; raised by deepseek
- **deepseek** (info, low confidence, quote verified) [`README.md:18`](https://github.com/vboussot/SlicerImpactSynth/blob/188d1959ef0c6782fcebc9a533b0ccb9964410bf/README.md#L18): The TotalSynth paper is cited as arXiv:2609.13838, an identifier in the September 2026 range, which looks future-dated relative to the code. I could not access arXiv to confirm it exists; if it is a placeholder, the model provenance claim rests only on the Hugging Face model card.
  ```
  > [arXiv:2609.13838](https://arxiv.org/abs/2609.13838)
  ```
  Suggestion: Verify the arXiv identifier (or replace it with the published reference) so users can check the model's validation.

### No functional tests in the module
info; utility; raised by haiku
- **haiku** (info, high confidence, quote verified) [`ImpactSynth/Testing/Python/CMakeLists.txt:2`](https://github.com/vboussot/SlicerImpactSynth/blob/188d1959ef0c6782fcebc9a533b0ccb9964410bf/ImpactSynth/Testing/Python/CMakeLists.txt#L2): The only Slicer unit test registration is commented out, so there is no automated check that the module loads or that the KonfAI wiring works after changes.
  ```
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Add at least a load/instantiation test.

### Same 723 KB icon committed twice
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`ImpactSynth/CMakeLists.txt:9`](https://github.com/vboussot/SlicerImpactSynth/blob/188d1959ef0c6782fcebc9a533b0ccb9964410bf/ImpactSynth/CMakeLists.txt#L9): ImpactSynth.png at the repository root and ImpactSynth/Resources/Icons/ImpactSynth.png are both 723764 bytes, i.e. the same image stored twice. This is only repository bloat; the root copy is used for EXTENSION_ICONURL.
  ```
  set(MODULE_PYTHON_RESOURCES
    Resources/Icons/${MODULE_NAME}.png
    )
  ```
  Suggestion: Keep one copy and reference it from both places, or accept the duplication.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): minor issues
The repository is a very thin wrapper: ImpactSynth.py only instantiates KonfAI widgets from the KonfAI extension, and all inference, model download, evaluation and remote-server logic lives in SlicerKonfAI/KonfAI, which I could not inspect. In this repo I found no network code, no eval/exec/pickle, no file deletion, no telemetry, no secrets and no reviewer-directed text; the Apache-2.0 LICENSE permits distribution and the catalog entry is consistent (EXTENSION_DEPENDS matches build_dependencies, all Python files are installed). Remaining issues are non-blocking: KonfAI is imported at module-import time (runs at Slicer startup for every user), no real tests despite a registered unittest target, a broken link to a tutorial video that is not in the repo, and a documented PyTorch requirement not declared as a dependency.
Not checked: The KonfAI / SlicerKonfAI extension source (https://github.com/vboussot/SlicerKonfAI), which contains the actual inference, evaluation, model download from Hugging Face, pip install of konfai-apps, remote-server client and process management — none of that code is in this repository and it was not a; The Hugging Face model weights VBoussot/ImpactSynth and the referenced apps (VBoussot/TotalSegmentator-KonfAI, VBoussot/MRSegmentator-KonfAI, VBoussot/ImpactSeg): their licenses, download mechanism and whether torch.load/pickle is used on downloaded checkpoints.; The tutorial video Screenshots/SlicerImpactSynth-tutorial.mp4 (5 MB, not readable/not present) and the binary screenshots/icon contents.; Whether the catalog scm_revision 'main' currently resolves to the stated commit 188d1959ef0c6782fcebc9a533b0ccb9964410bf, and whether the extension builds on the Slicer build farm (no network or build access).; Whether KonfAI's catalog entry declares the SlicerPyTorch extension, which would make the PyTorch dependency transitive.; The arXiv references (2609.13838, 2508.09823, 2510.21358, 2503.24121) and the SynthRAD 2025 challenge results.
Questions for the author: Where does the code that downloads the TotalSynth weights and pip-installs konfai-apps live, and does it ask the user before installing into Slicer's Python?; Does the KonfAI extension declare the SlicerPyTorch extension as a dependency, or should ImpactSynth declare it too?; Is Screenshots/SlicerImpactSynth-tutorial.mp4 intentionally omitted from the repository, and is the arXiv:2609.13838 reference correct?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
ImpactSynth is a well-structured and documented 3D Slicer extension that integrates Valentin Boussot's TotalSynth models and the KonfAI framework for synthetic CT generation from MRI and CBCT images. Inspection of the repository files, CMake configuration, and Python module implementation reveals clean adherence to Slicer scripted module conventions, proper use of the KonfAI API without unsafe environment modifications, and valid Apache 2.0 licensing. There are no blocking or major issues.
Not checked: Runtime testing of PyTorch models downloaded from Hugging Face via KonfAI

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
The reviewed module is a thin wrapper: ImpactSynth.py only imports KonfAI widgets, checks an API major version, and registers Hugging Face app IDs. The Slicer-facing behaviour that matters (installing konfai-apps into Slicer's Python, downloading models, running subprocesses, transmitting data) lives in the KonfAI build dependency, which I could not inspect, so safety and environment are not fully assessed. Packaging is consistent: the single module script and icon are installed by CMake, and EXTENSION_DEPENDS matches build_dependencies. The README and TUTORIAL link to a 2-minute MP4 that is not in the file listing, and scm_revision is the moving branch 'main'. License is Apache-2.0 with the LICENSE file present. Model-weight license is not stated.
Not checked: KonfAI extension source (build dependency), including the konfai-apps install logic, subprocess handling, and the KonfAICoreWidget/KonfAIAppTemplateWidget implementations; Hugging Face model repositories (VBoussot/ImpactSynth, the segmentation apps) and their licences, checksums and any data sent during inference; Whether the Screenshots/SlicerImpactSynth-tutorial.mp4 file exists in the source repository at revision 188d1959; The exact source revision: only the branch 'main' is given, and I could not resolve it; The ImpactSynth icon and screenshot contents (binary files not read); Whether the module builds and loads in Slicer; no build or run was performed
Questions for the author: Does the repository contain Screenshots/SlicerImpactSynth-tutorial.mp4 at the reviewed commit, or should the link point to the GitHub user-attachments URL?; Which KonfAI revision is required, and does the KonfAI extension ask the user before installing konfai-apps or downloading model weights?; What is the license of the TotalSynth model weights and of the segmentation apps on Hugging Face?; Could scm_revision be pinned to a tested commit instead of 'main'?

