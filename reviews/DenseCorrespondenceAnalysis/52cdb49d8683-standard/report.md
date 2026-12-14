# AI review: DenseCorrespondenceAnalysis

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/SlicerMorph/SlicerDenseCorrespondenceAnalysis.git at commit `52cdb49d8683f69fa1f88cc034e44c48628dc3be`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2026-12-14T09:34:48Z; cost $0.09

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | minor |
| environment | concern | ok | concern |
| packaging | minor | ok | minor |
| license | ok | ok | ok |
| soundness | minor | ok | minor |
| utility | minor | ok | minor |
| **overall** | needs fixes | no concerns | minor issues |

## What each reviewer says the extension does

- **deepseek**: DeCA (Dense Correspondence Analysis) is a SlicerMorph extension for geometric morphometrics: it builds an atlas from a set of surface meshes plus landmarks, computes dense point correspondences (DeCA/DeCAL tabs), optionally analyses asymmetry, and visualises per-point shape/asymmetry magnitudes as heat maps. It targets biologists and morphometrics researchers working with 3D surface scans.
- **flash-lite**: Dense Correspondence Analysis (DeCA) extension for 3D Slicer / SlicerMorph, providing surface registration, landmarking, and asymmetry analysis tools.
- **haiku**: DeCA is a Slicer extension for dense point-correspondence shape analysis of surface meshes: it builds an atlas, runs rigid and non-rigid alignment, and produces heat-map results for DeCA and DeCAL. It is aimed at morphometrics researchers working with 3D models and landmarks.

## Disagreements (start here)

### D1. Unannounced pip install of scipy into Slicer's shared Python environment
severity dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **real, minor (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`DeCA/DeCA.py:1926`](https://github.com/SlicerMorph/SlicerDenseCorrespondenceAnalysis/blob/52cdb49d8683f69fa1f88cc034e44c48628dc3be/DeCA/DeCA.py#L1926): When the user ticks "Compute fast correspondences" and runs DeCAL, `_closestPointsToMesh` tries `from scipy.spatial import cKDTree`; on ImportError it silently runs `slicer.util.pip_install('scipy')`. The checkbox tooltip (line 353) only describes the algorithmic difference and never says a package will be installed, so the user gets no informed confirmation. scipy is a package Slicer bundles, so pip resolution can also replace/upgrade Slicer's numpy in the shared environment, which affects every other extension and persists after the module is closed. The fallback is otherwise graceful (warning + exact method), so the fix is small: drop the pip_install and tell the user to install scipy themselves, or ask explicitly before installing.
  ```
  slicer.util.pip_install('scipy')
  ```
  Suggestion: Remove the pip_install call; on ImportError log a message such as "fast correspondence requires scipy; install it via the Python console (slicer.util.pip_install) or uncheck the option" and fall back to the exact method. If installation is kept, gate it behind an explicit modal confirmation that names the package and the download.
- **flash-lite** (info, high confidence, quote verified) [`DeCA/DeCA.py:1926`](https://github.com/SlicerMorph/SlicerDenseCorrespondenceAnalysis/blob/52cdb49d8683f69fa1f88cc034e44c48628dc3be/DeCA/DeCA.py#L1926): The module attempts to install scipy on demand if not present when the optional fast correspondence is requested. While user-initiated and non-blocking, automatic package installation via pip_install can sometimes fail or install packages incompatible with Slicer's bundled environment if not carefully managed. However, scipy is widely compatible and this is behind an opt-in checkbox.
  ```
  slicer.util.pip_install('scipy')
  ```
  Suggestion: Mention scipy requirement in documentation or rely on standard dependency declarations.
- **haiku** (major, high confidence, quote verified) [`DeCA/DeCA.py:1926`](https://github.com/SlicerMorph/SlicerDenseCorrespondenceAnalysis/blob/52cdb49d8683f69fa1f88cc034e44c48628dc3be/DeCA/DeCA.py#L1926): When the user enables the optional fast correspondence and scipy is missing, the extension installs a package into Slicer's shared Python environment without asking. Slicer normally bundles scipy, so this is a rare path, but it still changes the shared environment without informed consent.
  ```
              slicer.util.pip_install('scipy')
              from scipy.spatial import cKDTree
            except Exception:
  ```
  Suggestion: Ask the user for confirmation before installing, or fall back to the exact method with a message. Avoid installing packages from inside a computation.
- haiku on re-check: **rating minor**: The code does what the finding says. In DeCA/DeCA.py:1920-1930, when `useFast` is True, `from scipy.spatial import cKDTree` is tried first. On ImportError it runs `slicer.util.pip_install('scipy')` with no confirmation prompt and no version pin, then retries the import. The checkbox tooltip at DeCA/DeCA.py:353 describes only the accuracy difference and never mentions that a package may be installed. The install is therefore not announced, and it changes Slicer's shared Python environment for all users of that session. I rate it minor rather than major for these reasons: (1) it runs only after the user ticks an explicit opt-in checkbox and clicks Run DeCAL, not at import or startup; (2) the path is rare because Slicer normally bundles scipy; (3) the package is small and not a large download; (4) the failure is caught by `except Exception` and logged with `logging.warning` at lines 1928-1930, so it degrades gracefully. The rubric's concern about installs 'without user confirmation' applies to large downloads, and this is not one. The lack of disclosure in the tooltip is a usability and informed-consent gap, not a safety block. Unpinned scipy could in principle pull a numpy upgrade th
- flash-lite on re-check: **real: yes**: DeCA/DeCA.py lines 1925-1926 shows slicer.util.pip_install('scipy') being called automatically inside an ImportError try-except block when useFast is requested and scipy is missing, without separate explicit user consent for installation.
- deepseek on re-check: **real: yes, minor**: Verified in DeCA/DeCA.py:1911-1930. `_closestPointsToMesh(..., useFast=False)` does `if useFast:` then `try: from scipy.spatial import cKDTree` / `except ImportError:` / `try: slicer.util.pip_install('scipy')` / `from scipy.spatial import cKDTree` / `except Exception: logging.warning("Fast correspondence requires scipy, which could not be imported or installed; falling back to the exact method.")`. The path is reached only when the user ticks the opt-in checkbox defined at lines 351-354 (`self.fastCorrespondenceCheckBoxDCL.checked = False`, tooltip at line 353 describes only the algorithmic difference and never mentions installing a package), passed through line 808 `useFastCorrespondence=self.fastCorrespondenceCheckBoxDCL.checked` -> line 1156 -> line 1991 `useFast=useFast`. So the behavior is real: an unannounced pip install into Slicer's shared Python environment. Severity is minor rather than major because (a) it is not at import/startup and not automatic for users who never open the module or never enable the option, (b) scipy is normally bundled with Slicer so the branch is rarely taken, (c) the failure path is graceful (warning + exact fallback, lines 1928-1930), and (d) the

### D2. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: minor (minor, concern, minor)**
Ratings: deepseek concern, flash-lite ok, haiku concern
- haiku on re-check: **rating minor**: The environment criterion depends on D1, which is real but limited (DeCA/DeCA.py:1920-1930, opt-in only, rare path, scipy normally bundled). That supports minor, not concern. deepseek's and haiku's 'concern' overstates it, and flash-lite's 'ok' ignores the unannounced install entirely. Nothing else I searched shows a PyTorch install, an import-time install, a Qt/VTK-bundling package, or a sys.path change; the only pip_install call in the search results is DeCA/DeCA.py:1926. I did not check the full file for other global side effects (only the search results and lines 345-360 and 1905-1940 were read), so the rating is based on that partial inspection.
- flash-lite on re-check: **rating concern**: The automatic pip installation of scipy into Slicer's shared environment without explicit informed user consent warrants a concern rating under the environment criterion, as noted by deepseek and haiku.
- deepseek on re-check: **rating minor**: My own rating for the environment criterion is `minor`, based on the single environment finding above (DeCA/DeCA.py:1920-1930, `slicer.util.pip_install('scipy')`). It is a real but narrow, user-triggered, gracefully-degrading install of a package Slicer normally already ships, not an import-time or startup-time modification of the shared environment. I found no other environment side effects in DeCA/DeCA.py: no other `pip_install` call (search over the whole repository returned only line 1926), no `sys.path` manipulation, no environment-variable writes, no monkey-patching of Slicer/VTK, no global silencing of warnings or logging, and no torch/Qt/VTK-bundling packages. CMakeLists.txt:13 declares `EXTENSION_DEPENDS "SlicerMorph"` and DeCA/CMakeLists.txt:5-19 installs DeCA.py and the icon, so nothing is installed at import. I did not audit the SlicerMorph dependency's own environment behavior, which is outside this repository.


## Findings from some reviewers

### Dead CPD code writes to a hard-coded developer path
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified, other lines) [`DeCA/DeCA.py:1866`](https://github.com/SlicerMorph/SlicerDenseCorrespondenceAnalysis/blob/52cdb49d8683f69fa1f88cc034e44c48628dc3be/DeCA/DeCA.py#L1866): `denseCorrespondenceCPD` has no caller and calls `self.runCPDRegistration`, which does not exist in the class, so it can only raise AttributeError. If it were ever wired up it would try to write into a personal Dropbox path that does not exist on a user's machine (silent write failure) instead of the user-chosen output folder. Leftover development code; harmless today but misleading.
  ```
  plyWriterSubject.SetFileName("/Users/sararolfe/Dropbox/SlicerWorkspace/SMwSML/Data/UBC/DECAOutCPD/" + str(i) + ".ply")
  ```
  Suggestion: Delete `denseCorrespondenceCPD` (and the unused `writeErrorOption` parameter of `denseCorrespondence`), or route its output through the caller-supplied output directory.
- **haiku** (minor, high confidence, quote verified) [`DeCA/DeCA.py:1866`](https://github.com/SlicerMorph/SlicerDenseCorrespondenceAnalysis/blob/52cdb49d8683f69fa1f88cc034e44c48628dc3be/DeCA/DeCA.py#L1866): denseCorrespondenceCPD writes to a developer-specific absolute path. The function is never called, and runCPDRegistration is undefined, so it cannot run today. If it is ever revived it would fail on user machines, or write to an unexpected location.
  ```
  plyWriterSubject.SetFileName("/Users/sararolfe/Dropbox/SlicerWorkspace/SMwSML/Data/UBC/DECAOutCPD/" + str(i) + ".ply")
  ```
  Suggestion: Remove the dead function or make the output path a parameter.

### EXTENSION_DEPENDS lists SlicerMorph but build_dependencies is empty
minor; packaging; raised by deepseek, haiku
- **deepseek** (info, medium confidence, quote verified) [`CMakeLists.txt:13`](https://github.com/SlicerMorph/SlicerDenseCorrespondenceAnalysis/blob/52cdb49d8683f69fa1f88cc034e44c48628dc3be/CMakeLists.txt#L13): The extension declares a runtime dependency on SlicerMorph (used by runMergeLandmarks via `import MergeMarkups`, which degrades gracefully to a log message), but the catalog entry has "build_dependencies": []. This does not break the build (the import is optional and guarded), but the two declarations disagree; the index convention is to list runtime extension dependencies in build_dependencies.
  ```
  set(EXTENSION_DEPENDS "SlicerMorph") # Specified as a space separated string, a list or 'NA' if any
  ```
  Suggestion: Add "SlicerMorph" to build_dependencies in the catalog entry, or drop EXTENSION_DEPENDS if the dependency is genuinely optional.
- **haiku** (minor, medium confidence, quote verified) [`CMakeLists.txt:13`](https://github.com/SlicerMorph/SlicerDenseCorrespondenceAnalysis/blob/52cdb49d8683f69fa1f88cc034e44c48628dc3be/CMakeLists.txt#L13): The catalog entry sets build_dependencies to []. The policy asks that EXTENSION_DEPENDS match the entry's build_dependencies. The runtime dependency on SlicerMorph (MergeMarkups) is optional in code, so this is a metadata mismatch, not a load failure.
  ```
  set(EXTENSION_DEPENDS "SlicerMorph") # Specified as a space separated string, a list or 'NA' if any
  ```
  Suggestion: Align the catalog entry's build_dependencies with EXTENSION_DEPENDS (or change EXTENSION_DEPENDS), and set parent.dependencies in DeCA.py if the dependency is intended.

### Malformed file-filter pattern for point sets
minor; soundness; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`DeCA/DeCA.py:114`](https://github.com/SlicerMorph/SlicerDenseCorrespondenceAnalysis/blob/52cdb49d8683f69fa1f88cc034e44c48628dc3be/DeCA/DeCA.py#L114): The filter string has an unclosed parenthesis, so the file dialog may not filter correctly. The same bug is repeated at line 278. This is usability only.
  ```
  self.DCBaseLMSelector.nameFilters=["Point set (*.fcsv *.json *.mrk.json"]
  ```
  Suggestion: Use "Point set (*.fcsv *.json *.mrk.json)".

### No automated tests
minor; utility; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`DeCA/Testing/Python/CMakeLists.txt:2`](https://github.com/SlicerMorph/SlicerDenseCorrespondenceAnalysis/blob/52cdb49d8683f69fa1f88cc034e44c48628dc3be/DeCA/Testing/Python/CMakeLists.txt#L2): The only test registration is commented out, and no test files exist. Correspondence and alignment logic (about 2000 lines) has no regression tests, so behavior changes will not be caught.
  ```
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Add a small sample-data unit test for the DeCA and DeCAL pipelines, and register it.

### Registered ctest has no test class; Testing/ subdirectory never added
minor; packaging; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`DeCA/CMakeLists.txt:21`](https://github.com/SlicerMorph/SlicerDenseCorrespondenceAnalysis/blob/52cdb49d8683f69fa1f88cc034e44c48628dc3be/DeCA/CMakeLists.txt#L21): DeCA.py contains only `import unittest` (line 2) and no `class ...Test` or `__main__` block, so the registered ctest collects nothing and gives false assurance of test coverage. DeCA/Testing/CMakeLists.txt exists but is never added from DeCA/CMakeLists.txt, and DeCA/Testing/Python/CMakeLists.txt has its only test line commented out.
  ```
  if(BUILD_TESTING)
  
      # Register the unittest subclass in the main script as a ctest.
      # Note that the test will also be available at runtime.
      slicer_add_python_unittest(SCRIPT ${MODULE_NAME}.py)
    endif()
  ```
  Suggestion: Either add a minimal ScriptedLoadableModuleTest (e.g. instantiate the module and run a tiny synthetic mesh/landmark case) or drop the ctest registration and the empty Testing/ tree.

### Unguarded os.makedirs in subsetting crashes on a second run
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`DeCA/DeCA.py:853`](https://github.com/SlicerMorph/SlicerDenseCorrespondenceAnalysis/blob/52cdb49d8683f69fa1f88cc034e44c48628dc3be/DeCA/DeCA.py#L853): `onSubsetApplyButton` creates `<parent of landmark dir>/DeCALSubset` without exist_ok and without try/except, so running subsetting twice on the same output folder raises FileExistsError in the GUI thread with no user-facing message. It also writes outside the folder the user picked for DeCAL output (into its parent), which is surprising.
  ```
  lmDirectorySubset = os.path.join(topDir, "DeCALSubset")
      os.makedirs(lmDirectorySubset)
  ```
  Suggestion: Use `os.makedirs(lmDirectorySubset, exist_ok=True)` inside a try/except that reports the error in the log widget, and prefer a subfolder of the chosen output directory.
- **haiku** (minor, high confidence, quote verified) [`DeCA/DeCA.py:853`](https://github.com/SlicerMorph/SlicerDenseCorrespondenceAnalysis/blob/52cdb49d8683f69fa1f88cc034e44c48628dc3be/DeCA/DeCA.py#L853): os.makedirs without exist_ok raises FileExistsError on the second subsetting run in the same folder. The exception is not caught, so the user gets an unhandled error.
  ```
  lmDirectorySubset = os.path.join(topDir, "DeCALSubset")
        os.makedirs(lmDirectorySubset)
  ```
  Suggestion: Use os.makedirs(..., exist_ok=True), or create a timestamped folder as the other workflows do.

### currentSLMNode used before its None check in runMirroring
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`DeCA/DeCA.py:1410`](https://github.com/SlicerMorph/SlicerDenseCorrespondenceAnalysis/blob/52cdb49d8683f69fa1f88cc034e44c48628dc3be/DeCA/DeCA.py#L1410): `getLandmarkFileByID` returns None when no matching file exists, and the None check (`if currentSLMNode :`) comes only after the loop that dereferences it. In the semi-landmark branch a missing file therefore raises AttributeError instead of being skipped. The branch is currently unreachable because of the runAlign NameError above, so this is latent.
  ```
  currentSLMNode = self.getLandmarkFileByID(slmDirectory, subjectID)
              mirrorSLMNode =slicer.mrmlScene.AddNewNodeByClass("vtkMRMLMarkupsFiducialNode",subjectID)
              for i in range(currentSLMNode.GetNumberOfControlPoints()):
  ```
  Suggestion: Move the `if currentSLMNode:` guard above the loop and skip the subject when it is None.

### generateNewAtlas returns None on alignment failure, caller unpacks it
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`DeCA/DeCA.py:659`](https://github.com/SlicerMorph/SlicerDenseCorrespondenceAnalysis/blob/52cdb49d8683f69fa1f88cc034e44c48628dc3be/DeCA/DeCA.py#L659): `generateNewAtlas` returns nothing when `runAlign` raises ValueError (e.g. mismatched landmark counts or unmatched mesh/landmark filenames). Both callers do `self.atlasModel, self.atlasLMs = self.generateNewAtlas(...)` (lines 634 and 733), so the user sees a TypeError traceback instead of the descriptive message that was just logged, and the run aborts with an unhandled exception rather than a clean stop.
  ```
  except ValueError as errorText:
        log.appendPlainText(str(errorText))
        return
  ```
  Suggestion: Raise the ValueError from generateNewAtlas (or return a sentinel) and have the callers catch it and return after logging, as they already do for runAlign.

### runAlign references undefined outputSLMDirectory
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`DeCA/DeCA.py:1597`](https://github.com/SlicerMorph/SlicerDenseCorrespondenceAnalysis/blob/52cdb49d8683f69fa1f88cc034e44c48628dc3be/DeCA/DeCA.py#L1597): The parameter is named `outputSLMDirector` (typo) but the body reads `outputSLMDirectory`, which is never defined, so any call to runAlign raises NameError. All current callers pass positionally and never reach the semi-landmark branch, so the bug is latent, but the function is unusable as written and would break as soon as the semi-landmark path is used.
  ```
  def runAlign(self, baseMeshNode, baseLMNode, meshDirectory, lmDirectory, ouputMeshDirectory, outputLMDirectory, removeScaleOption, slmDirectory=False, outputSLMDirector=False, transformDirectory=None, progressCallback=None):
      semilandmarkOption = bool(slmDirectory and outputSLMDirectory)
  ```
  Suggestion: Rename the parameter to `outputSLMDirectory` (and fix the `ouputMeshDirectory` typo while there).

### No bundled sample data or automated test for a fairly complex pipeline
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`README.md:14`](https://github.com/SlicerMorph/SlicerDenseCorrespondenceAnalysis/blob/52cdb49d8683f69fa1f88cc034e44c48628dc3be/README.md#L14): Documentation is good (three tutorials, two papers, plus docs/KD-fast-correspondence-eval.md with data and figures), but there is no sample dataset in the repository and no automated test, so a reviewer or user cannot exercise the pipeline without their own meshes and landmark sets. Non-blocking.
  ```
  * [Introduction to DeCA ](https://github.com/SlicerMorph/Tutorials/blob/main/DeCA_1/README.md)
  ```
  Suggestion: Consider a small synthetic or public sample dataset and one end-to-end test that runs the atlas + DeCAL path on it.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Well-documented, published research extension (BSD-2-Clause, tutorials, evaluation docs) with no network access, no telemetry, no eval/pickle, and no data leaving the machine. The one admission-relevant problem is an unannounced `slicer.util.pip_install('scipy')` fallback behind the opt-in "fast correspondence" checkbox, which installs into Slicer's shared Python environment and can pull/upgrade numpy; the checkbox tooltip says nothing about installing anything. Everything else is ordinary code quality: dead code with a hard-coded developer path, a None-unpacking crash path, an unguarded `os.makedirs`, a latent NameError in `runAlign`, and no real automated test despite a registered ctest. Fix the pip install (or make it an explicit, informed prompt) and the entry is fine.
Not checked: Could not verify the exact source revision 52cdb49d8683f69fa1f88cc034e44c48628dc3be against the upstream repository (no network access); the catalog entry pins scm_revision "main", so the reviewed code is the snapshot provided.; Did not run the module in Slicer, so runtime behaviour of the VTK/Procrustes pipeline and the actual scipy availability in a stock Slicer install are unverified.; Did not inspect the binary files (DeCA.png, DeCA_Modules.png, docs/figures/*.png) beyond their presence and size.; Did not audit the two GitHub Actions workflows for supply-chain risk beyond reading them; they use anthropics/claude-code-action@​v1 with a repository secret and are not part of the shipped extension.
Questions for the author: Is the `slicer.util.pip_install('scipy')` fallback intended to run without asking the user? Could the fast-correspondence option instead require scipy to be present and tell the user how to install it?; Is `denseCorrespondenceCPD` still planned, or can the dead code with the hard-coded /Users/sararolfe path be removed?; Should the catalog entry list SlicerMorph in build_dependencies, given EXTENSION_DEPENDS in CMakeLists.txt?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
DenseCorrespondenceAnalysis (DeCA) is a well-engineered 3D Slicer extension developed by the SlicerMorph team for dense surface correspondence, landmarking, and asymmetry analysis. The code adheres to Slicer best practices, implementing robust resource management (scene state batching, full node cleanup, progress callbacks), clear input validation, and clean BSD 2-Clause licensing. All checks pass with no blocking or major issues. 🟢 Recommend merge.
Not checked: Complete runtime execution across diverse real-world datasets and clinical environments.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
The module code I read has no network calls, no eval/pickle, no hidden payloads, and writes only inside user-chosen or module-created output folders. Its main issues are a runtime pip_install of scipy in the optional fast path, dead code containing hardcoded developer paths, an EXTENSION_DEPENDS/build_dependencies mismatch, a malformed file-filter string, a non-idempotent os.makedirs in the subset path, and no automated tests. Overall, the findings are minor to moderate and none block distribution.
Not checked: I did not resolve scm_revision 'main' to a commit, so the reviewed source is unverified.; I did not run the extension in Slicer, and I did not confirm the SlicerMorph MergeMarkups behavior.; I did not inspect the DeCA/Resources/Icons contents or the tutorial links in README.md.; I did not check whether the figures and CSVs in docs/ are consistent with the reported results.; I did not verify the screenshot URLs in CMakeLists.txt line 12.
Questions for the author: Should SlicerMorph be listed in build_dependencies and parent.dependencies, or is it intentionally optional?; Is the scipy install on the fast path intended? Would you accept a fallback message instead of pip_install?; Can the dead denseCorrespondenceCPD function and its hardcoded paths be removed?

