# AI review: SlicerLiver

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/ALive-research/Slicer-Liver at commit `8d2ffdb4d01e19f40d9f4d1c47b0374d5f8a7a66`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-06T09:31:00Z; cost $0.06

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | concern |
| environment | concern | ok | concern |
| packaging | minor | ok | concern |
| license | ok | ok | ok |
| soundness | minor | ok | minor |
| utility | ok | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: SlicerLiver is a 3D Slicer extension for liver surgery planning: it provides a staged workflow (case setup, anatomy segmentation with an optional AI backend, vascular territories, resection planning with Bezier surfaces, volumetry and export) aimed at clinicians and researchers doing hepatic intervention planning.
- **flash-lite**: SlicerLiver is a comprehensive 3D Slicer extension for liver analysis, surgical planning, segmentation, vascular territories, volumetry, and resection planning.
- **haiku**: SlicerLiver is a multi-module 3D Slicer extension for liver resection planning, vascular territory (Couinaud segment) computation, and liver volumetry, aimed at hepatic surgery research and planning. It bundles a Python-scripted UI with C++ MRML/logic/VTK kits and optionally installs the TotalSegmentator AI backend on first use.

## Disagreements (start here)

### D1. Conditional LayerDisplayableManager dependency is not declared in the catalog entry
partial; category packaging; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (minor, medium confidence, quote verified, other lines) [`CMakeLists.txt:66`](https://github.com/ALive-research/Slicer-Liver/blob/8d2ffdb4d01e19f40d9f4d1c47b0374d5f8a7a66/CMakeLists.txt#L66): When the build Slicer does not ship LayerDM in core, the root CMakeLists appends LayerDisplayableManager to EXTENSION_DEPENDS and LiverResections/CMakeLists.txt:43 then calls `find_package(LayerDisplayableManager REQUIRED)`. The catalog entry's build_dependencies lists only SlicerVMTK, SegmentEditorExtraEffects and ExtraMarkups, so on a Slicer without core LayerDM the extension cannot configure. This is conditional on the Slicer version the index builds against, which I could not verify.
  ```
      list(APPEND EXTENSION_DEPENDS LayerDisplayableManager)
  ```
  Suggestion: Either declare LayerDisplayableManager in build_dependencies (if the index still resolves it) or document/verify that the index's Slicer always provides core LayerDM.
- **haiku** (major, medium confidence, quote verified) [`CMakeLists.txt:66`](https://github.com/ALive-research/Slicer-Liver/blob/8d2ffdb4d01e19f40d9f4d1c47b0374d5f8a7a66/CMakeLists.txt#L66): On Slicer builds without the core LayerDM module, CMake appends LayerDisplayableManager to EXTENSION_DEPENDS and requires it with find_package(...REQUIRED). The catalog build_dependencies list does not include it. The CMake comments say the LayerDM extension entry was removed from the index. On Slicer 5.12 the build may therefore fail, or the launcher may not get the LayerDM paths, unless the extension is provided some other way. I could not verify this by building.
  ```
  list(APPEND EXTENSION_DEPENDS LayerDisplayableManager)
  ```
  Suggestion: Confirm which Slicer versions the entry targets. Make the catalog build_dependencies match EXTENSION_DEPENDS for each supported Slicer version, or drop the 5.12 path if it is not supported.

### D2. TotalSegmentator installed via pip_install pulls PyTorch from PyPI into Slicer's shared Python
partial; category environment; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote verified) [`LiverSegmentation/LiverSegmentationLib/ToolWrappers/TotalSegmentator.py:43`](https://github.com/ALive-research/Slicer-Liver/blob/8d2ffdb4d01e19f40d9f4d1c47b0374d5f8a7a66/LiverSegmentation/LiverSegmentationLib/ToolWrappers/TotalSegmentator.py#L43): ensureBackendInstalled() runs `slicer.util.pip_install(TOTALSEGMENTATOR_REQUIREMENT)` (line 169). TotalSegmentator's PyPI requirements include torch (and nnunetv2), so accepting the dialog installs a PyPI torch build into the Slicer Python environment rather than using the Slicer PyTorch extension's PyTorchUtils. That can shadow/replace the torch that other extensions and Slicer's own AI modules rely on, and it affects every user of that Slicer installation, not just the surgeon who clicked OK. The review policy names exactly this pattern (packages that pull torch from PyPI as a dependency, e.g. nnunetv2) as a change request.
  ```
  TOTALSEGMENTATOR_REQUIREMENT = "TotalSegmentator>=2.4.0"
  ```
  Suggestion: Install torch through the Slicer PyTorch extension (PyTorchUtils, declared in build_dependencies/EXTENSION_DEPENDS) and install TotalSegmentator with --no-deps or with torch excluded, or delegate to the NNUNet extension's install logic. Keep the existing size-confirmation dialog.
- **haiku** (major, high confidence, quote verified) [`LiverSegmentation/LiverSegmentationLib/ToolWrappers/TotalSegmentator.py:43`](https://github.com/ALive-research/Slicer-Liver/blob/8d2ffdb4d01e19f40d9f4d1c47b0374d5f8a7a66/LiverSegmentation/LiverSegmentationLib/ToolWrappers/TotalSegmentator.py#L43): On user confirmation, ensureBackendInstalled calls slicer.util.pip_install("TotalSegmentator>=2.4.0"). That package depends on torch and nnU-Net, which pip will install from PyPI into Slicer's shared Python environment, bypassing the PyTorch extension (PyTorchUtils). This is the case the index policy names for change requests. It can conflict with a PyTorch build the user already has. The install is gated by a dialog, which reduces but does not remove the concern.
  ```
  TOTALSEGMENTATOR_REQUIREMENT = "TotalSegmentator>=2.4.0"
  ```
  Suggestion: Route the install through the PyTorch extension (ensure PyTorchUtils is installed and use its torch-install logic), or use the NNUNet extension's install logic, and document the download size and dependencies. Consider pinning an upper bound.

### D3. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern

### D4. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D5. Rating of packaging
rating dispute; category packaging; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern


## Findings from some reviewers

### Blocking subprocess read loop in runInference would freeze the GUI if called on the main thread
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`LiverSegmentation/LiverSegmentationLib/ToolWrappers/TotalSegmentator.py:318`](https://github.com/ALive-research/Slicer-Liver/blob/8d2ffdb4d01e19f40d9f4d1c47b0374d5f8a7a66/LiverSegmentation/LiverSegmentationLib/ToolWrappers/TotalSegmentator.py#L318): runInference reads the child's merged stdout with a blocking read1 loop and then process.wait(). If any caller invokes it from the Qt main thread (the docstring advertises it as the per-structure entry point), the Slicer UI freezes for the whole minutes-long inference. The job queue described in ADR-0034 uses QProcess instead, so this may be dead/legacy code, but nothing in the function prevents misuse.
  ```
      process = subprocess.Popen(
          command,
          stdout=subprocess.PIPE,
          stderr=subprocess.STDOUT,
      )
  ```
  Suggestion: Either remove runInference in favour of the QProcess job queue, or assert/document that it must only be called off the GUI thread.

### No clinical or research-use disclaimer found in README
minor; utility; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`README.md:19`](https://github.com/ALive-research/Slicer-Liver/blob/8d2ffdb4d01e19f40d9f4d1c47b0374d5f8a7a66/README.md#L19): The README describes resection planning, volumetry, and AI segmentation for hepatic surgery but has no statement that the outputs are not validated for clinical decisions. Users could take volumetry or resection results as clinical.
  ```
  SlicerLiver is an extension for the medical research software [3D Slicer]
  ```
  Suggestion: Add a clear research-use-only disclaimer and a note on AI-model validation to the README and the Slicer module help.

### Stale compiled bytecode committed to the repository
minor; packaging; raised by deepseek, haiku; **quote not found in source**
- **deepseek** (minor, high confidence, quote no quote) [`Liver/__pycache__/Liver.cpython-36.pyc:1`](https://github.com/ALive-research/Slicer-Liver/blob/8d2ffdb4d01e19f40d9f4d1c47b0374d5f8a7a66/Liver/__pycache__/Liver.cpython-36.pyc#L1): A Python 3.6 .pyc for the Liver module is checked in. It is a build artifact, is not installed by CMake, and can confuse readers or tooling (e.g. stale bytecode being imported from a source checkout).
  Suggestion: Remove Liver/__pycache__/ and add __pycache__/ to .gitignore.
- **haiku** (minor, medium confidence, quote quote not found) [`Liver/__pycache__/Liver.cpython-36.pyc:1`](https://github.com/ALive-research/Slicer-Liver/blob/8d2ffdb4d01e19f40d9f4d1c47b0374d5f8a7a66/Liver/__pycache__/Liver.cpython-36.pyc#L1): A Python 3.6 bytecode cache is committed under Liver/__pycache__. It is a build artifact that does not belong in the source tree and may confuse imports.
  ```
  Liver/__pycache__/Liver.cpython-36.pyc  (11828 bytes, binary)
  ```
  Suggestion: Remove the file and add __pycache__ to .gitignore (check whether .gitignore already excludes it).

### Extension screenshot URLs point at a directory that does not exist
info; packaging; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`CMakeLists.txt:13`](https://github.com/ALive-research/Slicer-Liver/blob/8d2ffdb4d01e19f40d9f4d1c47b0374d5f8a7a66/CMakeLists.txt#L13): The repository stores screenshots under Screenshots_tutorial/, not Screenshots/, so the extension-manager screenshots will 404. Cosmetic metadata only.
  ```
  set(EXTENSION_SCREENSHOTURLS "https://raw.githubusercontent.com/ALive-research/Slicer-Liver/main/Screenshots/Slicer-Liver_screenshot_01.png
  ```
  Suggestion: Point EXTENSION_SCREENSHOTURLS at Screenshots_tutorial/ (or rename the directory).

### Licence of downloaded TotalSegmentator model weights not stated
info; license; raised by haiku
- **haiku** (info, low confidence, quote verified) [`LiverSegmentation/LiverSegmentationLib/ToolWrappers/TotalSegmentator.py:37`](https://github.com/ALive-research/Slicer-Liver/blob/8d2ffdb4d01e19f40d9f4d1c47b0374d5f8a7a66/LiverSegmentation/LiverSegmentationLib/ToolWrappers/TotalSegmentator.py#L37): The extension downloads TotalSegmentator (a multi-GB backend with model weights) at runtime. The repository's BSD-3 licence covers only the extension's own code. The README does not say whether the downloaded weights permit the intended use, and the TotalSegmentator model licence has been restricted in some releases. I did not verify the terms of the weights.
  ```
  TOTALSEGMENTATOR_DOWNLOAD_SIZE = "~3 GB"
  ```
  Suggestion: Document the licence terms of the TotalSegmentator package and weights for end users, including any non-commercial restriction.

### Test-only network access to an external schema URL
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`Testing/Python/unit/test_terminology_assets.py:63`](https://github.com/ALive-research/Slicer-Liver/blob/8d2ffdb4d01e19f40d9f4d1c47b0374d5f8a7a66/Testing/Python/unit/test_terminology_assets.py#L63): A unit test fetches a remote DCMQI schema. This is test-only and sends no user data, but it makes the test suite network-dependent and will fail offline.
  ```
          with urllib.request.urlopen(DCMQI_SCHEMA_URL, timeout=15) as r:
  ```
  Suggestion: Vendor the schema or skip the test when the URL is unreachable.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Well-engineered, heavily documented extension (BSD-3, extensive ADRs, large pytest/CTest suite, CMake installs every Python file I checked). No malicious or concealed behavior found; no telemetry, no network servers, no eval/exec/pickle. The one substantive issue is environmental: the Stage-2 AI backend is installed with `slicer.util.pip_install("TotalSegmentator>=2.4.0")`, which pulls PyTorch (and nnunetv2) from PyPI into Slicer's shared Python environment instead of going through the PyTorch extension — the exact pattern the review policy asks to change. It is gated behind an explicit size-confirmation dialog, which limits but does not remove the risk. Packaging is otherwise sound; minor issues are a conditional LayerDisplayableManager dependency absent from build_dependencies, a committed .pyc, and broken screenshot URLs.
Not checked: The vendored PoissonRecon license (LiverResections/Algorithm/PoissonRecon/LICENSE) and its provenance/README were not opened, so third-party license compatibility for that drop is unverified.; The exact source revision: the catalog entry pins scm_revision 'preview' (a moving branch), so the reviewed code is the snapshot provided, not a fixed commit.; Whether the Slicer version used by the extension index provides LayerDM in core (which decides whether the conditional LayerDisplayableManager dependency breaks the build).; The large binary assets (SVG figures, tutorial GIFs) were not readable; only their sizes were reported.; The C++ algorithm, MRML, VTKWidgets and Logic sources were not audited line by line; only the CMake wiring and the Python entry points were inspected.; Clinical-use disclaimer and AI model provenance/validation statements in README.md were not read in full.; No build or test run was performed; CI results were not available to me.
Questions for the author: TotalSegmentator's PyPI requirements pull torch (and nnunetv2) from PyPI. Would you switch to installing torch via the Slicer PyTorch extension (PyTorchUtils) and installing TotalSegmentator without its torch dependency, as the review policy requires?; Does the Slicer version the extension index builds against always provide LayerDM in core? If not, should LayerDisplayableManager be added to the catalog build_dependencies?; Is runInference() in ToolWrappers/TotalSegmentator.py still used, or has it been fully superseded by the QProcess job queue?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
🟢 Recommend merge: SlicerLiver is a meticulously engineered, well-documented, and thoroughly tested 3D Slicer extension for liver resection planning, segmentation, and volumetry. The catalog entry is valid, build dependencies are correctly specified, and code inspection reveals robust adherence to Slicer conventions, secure lazy-loading of AI tools without import-time environment modification, and comprehensive test suites.
Not checked: Actual execution of C++ compilation and rendering on all target platforms (inspected CMake scripts, C++ sources, Python modules, and extensive test suites instead).

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I reviewed the catalog entry, the top-level and module CMake files, the README, the BSD-3 LICENSE, and the TotalSegmentator lazy-install wrapper. I found no malicious or concealed behavior, no telemetry, and no unconditional network or install at startup. The install is gated by a Qt confirmation dialog. Main concerns: the wrapper pip-installs an unpinned-upper-bound TotalSegmentator that pulls PyTorch from PyPI outside the PyTorch extension, which the index policy requires be changed. A conditional LayerDisplayableManager dependency that is absent from the catalog entry also needs confirmation. I did not build the extension or read most source files.
Not checked: I did not build the extension or run any tests. CI results were not available to me.; Most source files were not read, including the large Liver.py, LiverSegmentation.py, LiverVolumetry.py, and the C++ kits. The Python and C++ code outside the TotalSegmentator wrapper was checked only by keyword search.; The exact source revision 8d2ffdb4 was not resolved against the remote repository. The catalog revision is 'preview', a branch reference.; Licences of the vendored PoissonRecon code and of the downloaded TotalSegmentator weights were not verified.; Large files (SVG figures, GIFs) were not inspected.; The LiverSegmentation Python tests were not run, and the claims about the mocked backend were not verified.
Questions for the author: Why does the TotalSegmentator wrapper pip-install from PyPI rather than through the PyTorch extension? Is torch installed as a side effect, and has this been tested alongside an existing PyTorch install?; Which Slicer versions does the entry target? Does the catalog need LayerDisplayableManager in build_dependencies for Slicer 5.12?; What are the licence terms for the TotalSegmentator model weights, and do they permit the intended use?; Is there a research-use disclaimer for the clinical-style outputs (resection plans, volumetry)?

