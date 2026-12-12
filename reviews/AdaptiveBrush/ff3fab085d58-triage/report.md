# AI review: AdaptiveBrush

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/benzwick/SlicerAdaptiveBrush.git at commit `ff3fab085d58e5e824345f3f922121f8775df906`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-08T08:43:32Z; cost $0.15

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | minor | ok | concern |
| packaging | concern | ok | minor |
| license | unknown | ok | ok |
| soundness | minor | ok | unknown |
| utility | ok | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: AdaptiveBrush adds an "Adaptive Brush" Segment Editor effect that grows/limits a paint brush by image-intensity similarity and edge detection, aimed at clinicians and researchers doing semi-automatic 3D Slicer segmentations. The repository also ships a Tester module (recipes, gold standards, Optuna parameter optimization) and a Reviewer module (DICOM-SEG based results review and rating).
- **flash-lite**: AdaptiveBrush is a 3D Slicer scripted segment editor effect and suite of testing/reviewer modules that provides intensity-similarity based segmentation with edge/boundary stopping.
- **haiku**: AdaptiveBrush is a Slicer scripted extension that adds an adaptive (intensity-similarity) brush Segment Editor effect, plus companion Tester and Reviewer modules for optimizing and reviewing segmentation parameters. It targets Slicer users doing segmentation and the developers who tune the algorithms.

## Disagreements (start here)

### D1. PyYAML installed on first use without user confirmation
partial; category environment; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (minor, high confidence, quote no quote) no file cited: _ensure_yaml() calls slicer.util.pip_install("pyyaml") with no confirmation dialog, unlike DependencyManager which asks first. It runs the first time a YAML optimization config is loaded in the Tester module, silently modifying the shared Slicer Python environment.
- **haiku** (major, high confidence, quote verified) [`SegmentEditorAdaptiveBrushTester/SegmentEditorAdaptiveBrushTesterLib/OptimizationConfig.py:41`](https://github.com/benzwick/SlicerAdaptiveBrush/blob/ff3fab085d58e5e824345f3f922121f8775df906/SegmentEditorAdaptiveBrushTester/SegmentEditorAdaptiveBrushTesterLib/OptimizationConfig.py#L41): OptimizationConfig._ensure_yaml calls slicer.util.pip_install('pyyaml') directly, with no confirmation dialog as DependencyManager does for other packages. This changes the shared Slicer Python environment when the user opens the Tester features. PyYAML is a package Slicer may already bundle, so the install could also alter an existing version.
  ```
  logger.info("Installing PyYAML...")
          slicer.util.pip_install("pyyaml")
  ```
  Suggestion: Ask the user before installing, or check for an existing yaml import first and do not install silently.

### D2. Reviewer module's Python library is not listed for install by CMake
single; category packaging; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote no quote) no file cited: SegmentEditorAdaptiveBrushReviewer/CMakeLists.txt sets MODULE_PYTHON_SCRIPTS to only ${MODULE_NAME}.py, while the repository contains SegmentEditorAdaptiveBrushReviewerLib/ with 12 modules (DicomManager.py, RatingManager.py, ResultsLoader.py, DICOMLabelMapSegPlugin.py, ...). If the module's top-level script imports that package (the analogous main module ships its Lib folder this way), the installed extension will not contain it and the Reviewer module will fail to import/load for users who install from the Extensions Manager, even though it works when run from the source checkout.

### D3. Tester module installs a small subset of its Lib, TestCases and data files
single; category packaging; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote no quote) no file cited: SegmentEditorAdaptiveBrushTester/CMakeLists.txt lists only 10 of the 24 SegmentEditorAdaptiveBrushTesterLib modules (OptimizationConfig, OptunaOptimizer, GoldStandardManager, SegmentationMetrics, TestRunner dependencies are partly missing) and only 3 of 27 TestCases, and installs none of configs/, recipes/ or GoldStandards/. A packaged install would therefore break the tester's imports and its documented recipe/gold-standard/optimization workflows.

### D4. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern

### D5. Rating of packaging
rating dispute; category packaging; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (concern, ok, minor)**
Ratings: deepseek concern, flash-lite ok, haiku minor


## Findings from some reviewers

### Generic sys.path insertion at import time
minor; environment; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`SegmentEditorAdaptiveBrushTester/SegmentEditorAdaptiveBrushTesterLib/GoldStandardManager.py:30`](https://github.com/benzwick/SlicerAdaptiveBrush/blob/ff3fab085d58e5e824345f3f922121f8775df906/SegmentEditorAdaptiveBrushTester/SegmentEditorAdaptiveBrushTesterLib/GoldStandardManager.py#L30): GoldStandardManager inserts a sibling Reviewer folder into sys.path at module import, so the Tester library's import behavior depends on global interpreter state and could shadow modules with the same names.
  ```
  _reviewer_path = Path(__file__).parent.parent.parent / "SegmentEditorAdaptiveBrushReviewer"
  if str(_reviewer_path) not in sys.path:
      sys.path.insert(0, str(_reviewer_path))
  ```
  Suggestion: Use relative or package-qualified imports, or insert the path only inside the function that needs it.

### Helper scripts pip-install packages into Slicer's environment without asking
minor; environment; raised by deepseek
- **deepseek** (minor, high confidence, quote no quote) no file cited: scripts/install_deps.py runs sys.executable -m pip install scikit-image scikit-learn and scripts/run_reviewer_tests.py calls slicer.util.pip_install("pytest") without any confirmation. scikit-image/scikit-learn pull numpy/scipy requirements, so an unconstrained install can upgrade packages Slicer bundles. These are developer scripts, which limits exposure, but running them changes the Slicer environment for all extensions.

### Runtime optional dependencies not declared; source pinned to branch
minor; packaging; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`CMakeLists.txt:13`](https://github.com/benzwick/SlicerAdaptiveBrush/blob/ff3fab085d58e5e824345f3f922121f8775df906/CMakeLists.txt#L13): EXTENSION_DEPENDS is "NA" although the Tester uses optuna and the effect uses scikit-learn and scikit-image (installed on demand). The catalog entry pins scm_revision to "main", so the built artifact can change without review.
  ```
  set(EXTENSION_DEPENDS "NA") # Specified as a list or "NA" if no dependencies
  ```
  Suggestion: Document the on-demand Python packages in the README. Pin scm_revision to a reviewed commit in the catalog entry.

### Unbounded version constraints for runtime-installed optional packages
minor; environment; raised by deepseek
- **deepseek** (minor, medium confidence, quote no quote) no file cited: DependencyManager installs scikit-learn with ">=1.0" and scikit-image with ">=0.19" after user confirmation; with no upper bound pip resolves latest releases and their numpy/scipy requirements against Slicer's pinned versions, which can upgrade or conflict with packages Slicer bundles and affect other modules. The confirmation dialog (line 272) at least makes the install informed and opt-in.

### Catalog entry pins a moving branch rather than a commit
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote no quote) no file cited: scm_revision is "main", so an approval covers whatever the branch tip is at build time rather than the reviewed source. Branch references are permitted by the index policy, but users may receive unreviewed code in later builds.

### No network, telemetry or credential access in the inspected module code
info; safety; raised by deepseek
- **deepseek** (info, medium confidence, quote no quote) no file cited: Searches over SegmentEditorEffect.py, SegmentEditorAdaptiveBrush.py and the Reviewer library found no urllib/requests/socket usage, no telemetry, no eval/exec/pickle and no secrets; the only HTTP strings are documentation links. Image data stays local in the code I read.

### User-confirmed package install path is reasonable
info; safety; raised by haiku
- **haiku** (info, high confidence, quote verified) [`SegmentEditorAdaptiveBrush/SegmentEditorAdaptiveBrushLib/DependencyManager.py:272`](https://github.com/benzwick/SlicerAdaptiveBrush/blob/ff3fab085d58e5e824345f3f922121f8775df906/SegmentEditorAdaptiveBrush/SegmentEditorAdaptiveBrushLib/DependencyManager.py#L272): DependencyManager prompts with confirmOkCancelDisplay before pip_install, skips prompts in CI/headless mode, and reports failures to the user. This follows Slicer practice. Not a defect.
  ```
  user_accepted = slicer.util.confirmOkCancelDisplay(
                  message, windowTitle=f"Install {spec.name}?"
  ```
  Suggestion: None.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
The core effect module is packaged properly and I found no network traffic, telemetry, credential access, or obfuscation in the code I inspected; optional heavy dependencies (scikit-image, scikit-learn) are installed only at runtime after an explicit confirmation dialog, which is good practice. The main problems are packaging: the Reviewer module's CMake list installs only the top-level .py, so its whole SegmentEditorAdaptiveBrushReviewerLib/ folder is not installed, and the Tester list omits most of its Lib and TestCases files plus its configs/recipes/GoldStandards data. I could not read LICENSE, so distribution permission is unverified. Recommendation: 🔴 Do not merge yet until the Reviewer/Tester CMake install lists are confirmed complete.
Not checked: LICENSE contents and any third-party/model/data licensing terms (NCI IDC DICOM-SEG sample data referenced by recipes and gold standards).; Whether SegmentEditorAdaptiveBrushReviewer.py and SegmentEditorAdaptiveBrushTester.py actually import the Lib subpackages at module load, and whether missing installs would fail hard or degrade — I inferred this from the CMake lists and the directory contents, not from reading the import statements.; SegmentEditorEffect.py (194KB) in depth: only pattern searches for network/eval/exec/pickle/pip were run, not a full read of the brush algorithm.; The Reviewer and Tester module main scripts (~90KB and ~15KB) and their Testing/Python tests.; CLAUDE.md, ROADMAP.md, the .claude/ agents and skills files, CI workflows and packaging script (.github/scripts/package_extension.py), which may contain additional install or file-copy behavior.; Whether the referenced scm revision ff3fab085d58e5e824345f3f922121f8775df906 matches the current 'main' tip, and whether CI builds succeed on all platforms.; Runtime behavior in a real Slicer instance (no execution permitted).
Questions for the author: SegmentEditorAdaptiveBrushReviewer/CMakeLists.txt does not list any SegmentEditorAdaptiveBrushReviewerLib/*.py files — does the Reviewer module import that package, and if so how is it expected to be installed?; SegmentEditorAdaptiveBrushTester/CMakeLists.txt omits most SegmentEditorAdaptiveBrushTesterLib modules, most TestCases, and all configs/recipes/GoldStandards — is the Tester module intended to work in an installed extension, or only from a source checkout?; Why is pyyaml installed via slicer.util.pip_install without the confirmation dialog used by DependencyManager?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
AdaptiveBrush is a feature-rich, well-tested 3D Slicer segmentation extension with clean CMake packaging, responsible optional dependency installation, and thorough documentation. No blocking or major concerns identified.
Not checked: Dynamic execution of unit tests in Slicer as we lack a live Slicer environment.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
Partial review. The main effect module is loaded via CMake and its optional-dependency handling (DependencyManager.py) prompts the user before pip_install and skips prompting in CI/headless mode; I found no network calls, telemetry, eval/exec, or pickle use in the code I searched. Concerns: the Tester module installs PyYAML via slicer.util.pip_install on first use without a confirmation dialog (OptimizationConfig.py:42), and the Tester/Reviewer modules insert their paths into sys.path at import (GoldStandardManager.py:30-32). The catalog entry is tier 1, pins scm_revision to "main" rather than a commit, and has EXTENSION_DEPENDS "NA" while the code depends on scikit-learn/scikit-image/optuna at runtime. The LICENSE is Apache-2.0. I did not inspect the full effect file, the test suite, or the CI workflows.
Not checked: SegmentEditorEffect.py (194 KB) was not read beyond its import header, so the effect logic, its painting code, and any Slicer API misuse are unverified.; Tester and Reviewer module bodies, including DICOM handling, file writes, and temp-folder use, were not read.; CMake coverage: I did not verify that every Python file imported by the Tester and Reviewer modules is listed in their CMakeLists.txt.; CI workflows (.github/workflows/tests.yml, package-extension.yml) and .github/scripts/package_extension.py were not inspected.; The upstream source at scm_url/main was not fetched; I reviewed only the repository files supplied in the prompt and the searches I ran.; Bundled data (GoldStandards NRRD/DICOM, sample images) licensing was not checked; the LICENSE is Apache-2.0 but third-party data terms were not reviewed.; No tests were run and no Slicer environment was used.
Questions for the author: Why is PyYAML installed silently in OptimizationConfig._ensure_yaml rather than via the confirmation flow used by DependencyManager?; Should scm_revision be pinned to a specific reviewed commit rather than 'main'?; Should EXTENSION_DEPENDS or the README list the optional on-demand packages (scikit-learn, scikit-image, optuna)?

