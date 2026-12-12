# AI review: DenseCorrespondenceAnalysis

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/SlicerMorph/SlicerDenseCorrespondenceAnalysis.git at commit `52cdb49d8683f69fa1f88cc034e44c48628dc3be`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-10T10:56:29Z; cost $0.04

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | minor | minor | minor |
| packaging | minor | ok | minor |
| license | ok | ok | ok |
| soundness | minor | ok | concern |
| utility | ok | ok | minor |
| **overall** | minor issues | no concerns | minor issues |

## What each reviewer says the extension does

- **deepseek**: DeCA (Dense Correspondence Analysis) is a SlicerMorph extension for biologists doing 3D geometric morphometrics: it builds a dense-correspondence atlas from a set of surfaces plus homologous landmarks, propagates dense semi-landmarks to every specimen (DeCAL), optionally runs an asymmetry analysis, and visualizes per-specimen shape/asymmetry heat maps.
- **flash-lite**: Dense Correspondence Analysis (DeCA) extension for 3D Slicer provides tools for dense surface registration, shape analysis, asymmetry analysis, and automated pseudo-landmarking.
- **haiku**: DeCA is a ScriptedLoadableModule-based SlicerMorph extension for dense surface correspondence (DeCA), landmark-based template correspondence (DeCAL), and results visualization, aimed at morphometrics researchers. It is BSD-2 licensed and its catalog entry points at the main branch of its own GitHub repository.</purpose>
<parameter name="summary">I found no malicious, networked, or data-exfiltrating behavior in the inspected code. The one notable item is a runtime pip install of scipy, but only as a fallback inside an opt-in code path, and scipy is normally bundled with Slicer. The catalog entr

## Disagreements (start here)

### D1. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern


## Findings all reviewers agree on

### Unpinned `slicer.util.pip_install('scipy')` fallback can overwrite Slicer's bundled scipy
minor; environment; raised by deepseek, flash-lite, haiku
- **deepseek** (minor, high confidence, quote verified) [`DeCA/DeCA.py:1924`](https://github.com/SlicerMorph/SlicerDenseCorrespondenceAnalysis/blob/52cdb49d8683f69fa1f88cc034e44c48628dc3be/DeCA/DeCA.py#L1924): When the user ticks "Compute fast correspondences" and `from scipy.spatial import cKDTree` raises ImportError, the module silently installs the latest scipy from PyPI into Slicer's shared Python environment without asking. scipy is bundled with Slicer, so this path would replace/downgrade the bundled build (and can pull a numpy incompatible with Slicer's VTK/numpy), affecting every other module and extension for that user. The path is unlikely to trigger on a stock Slicer (scipy is present), which is why I rate it minor rather than blocking, but the fallback should not modify the shared environment.
  ```
          except ImportError:
            try:
              slicer.util.pip_install('scipy')
              from scipy.spatial import cKDTree
  ```
  Suggestion: Drop the pip_install and just log the warning and fall back to the exact vtkCellLocator path (which the code already does when cKDTree stays None); or ask the user for explicit confirmation before installing anything.
- **flash-lite** (minor, high confidence, quote verified) [`DeCA/DeCA.py:1926`](https://github.com/SlicerMorph/SlicerDenseCorrespondenceAnalysis/blob/52cdb49d8683f69fa1f88cc034e44c48628dc3be/DeCA/DeCA.py#L1926): The extension automatically runs pip_install('scipy') at runtime if scipy is not found when the fast correspondence option is triggered. Installing packages dynamically without user confirmation or pre-specification can modify Slicer's shared environment or fail unexpectedly.
  ```
              slicer.util.pip_install('scipy')
  ```
  Suggestion: Declare scipy in build_dependencies or require the user to install it via the Extension Manager / Python console rather than invoking pip_install dynamically.
- **haiku** (minor, high confidence, quote verified) [`DeCA/DeCA.py:1926`](https://github.com/SlicerMorph/SlicerDenseCorrespondenceAnalysis/blob/52cdb49d8683f69fa1f88cc034e44c48628dc3be/DeCA/DeCA.py#L1926): When the opt-in fast correspondence path is used and scipy cannot be imported, the code runs slicer.util.pip_install into Slicer's shared Python environment without asking the user. It is not triggered at import, and scipy is normally bundled with Slicer, so the practical impact is limited. A failed or unexpected install could still change the shared environment for all modules.
  ```
  slicer.util.pip_install('scipy')
  ```
  Suggestion: Remove the auto-install, or ask the user for confirmation first. Otherwise, fall back to the exact method with a clear message.


## Findings from some reviewers

### EXTENSION_DEPENDS "SlicerMorph" does not match the catalog entry's empty build_dependencies
minor; packaging; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`CMakeLists.txt:13`](https://github.com/SlicerMorph/SlicerDenseCorrespondenceAnalysis/blob/52cdb49d8683f69fa1f88cc034e44c48628dc3be/CMakeLists.txt#L13): The extension source declares a build dependency on SlicerMorph, but the catalog entry has "build_dependencies": [] and DeCA.py sets `self.parent.dependencies = []` (line 30). The build system uses the catalog entry to order/install dependencies, so the two disagree about whether SlicerMorph is required. In practice the only SlicerMorph use is `import MergeMarkups` inside runMergeLandmarks (line 1185), which is guarded and degrades gracefully, so this is a metadata inconsistency rather than a broken build.
  ```
  set(EXTENSION_DEPENDS "SlicerMorph") # Specified as a space separated string, a list or 'NA' if any
  ```
  Suggestion: Either add "SlicerMorph" to the entry's build_dependencies (and keep EXTENSION_DEPENDS), or drop EXTENSION_DEPENDS and document SlicerMorph as an optional runtime dependency for the merge step.
- **haiku** (minor, medium confidence, quote verified) [`CMakeLists.txt:13`](https://github.com/SlicerMorph/SlicerDenseCorrespondenceAnalysis/blob/52cdb49d8683f69fa1f88cc034e44c48628dc3be/CMakeLists.txt#L13): scm_revision is 'main', so the built extension can change without a catalog update, and the reviewed source cannot be pinned. EXTENSION_DEPENDS names SlicerMorph, but build_dependencies is empty. This may be intentional for a runtime-only dependency, but it does not match the rubric's expectation that the two agree.
  ```
  set(EXTENSION_DEPENDS "SlicerMorph") # Specified as a space separated string, a list or 'NA' if any
  ```
  Suggestion: Pin scm_revision to a reviewed commit, or justify the branch. Confirm whether SlicerMorph belongs in build_dependencies, and keep the two in sync.

### Hardcoded developer absolute paths in denseCorrespondenceCPD
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`DeCA/DeCA.py:1866`](https://github.com/SlicerMorph/SlicerDenseCorrespondenceAnalysis/blob/52cdb49d8683f69fa1f88cc034e44c48628dc3be/DeCA/DeCA.py#L1866): This function writes error-check meshes to a fixed path on the original author's machine. On any other computer the directory does not exist, so the PLY writes fail (or, worse, silently write nowhere) whenever this code path is used; it also leaks the developer's local directory layout into the distributed source. The active pipeline uses denseSurfaceCorrespondencePair with self.errorCheckPath instead, so this looks like dead code, but it is reachable if anything calls denseCorrespondenceCPD.
  ```
          plyWriterSubject.SetFileName("/Users/sararolfe/Dropbox/SlicerWorkspace/SMwSML/Data/UBC/DECAOutCPD/" + str(i) + ".ply")
  ```
  Suggestion: Delete denseCorrespondenceCPD, or route its output through the user-selected errorChecking folder like denseSurfaceCorrespondencePair does.

### No active automated tests
minor; utility; raised by deepseek, haiku
- **deepseek** (info, medium confidence, quote verified) [`DeCA/Testing/Python/CMakeLists.txt:2`](https://github.com/SlicerMorph/SlicerDenseCorrespondenceAnalysis/blob/52cdb49d8683f69fa1f88cc034e44c48628dc3be/DeCA/Testing/Python/CMakeLists.txt#L2): The Testing/Python CMakeLists is entirely commented out, so no dedicated module test is built; the only test hook is slicer_add_python_unittest on DeCA.py in DeCA/CMakeLists.txt:25. For a research tool whose outputs feed published morphometrics, a small end-to-end test on a couple of sample meshes would catch regressions such as the ones noted above.
  ```
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Add a minimal test with two or three tiny meshes/landmark sets exercising runAlign + runDeCAL and asserting point counts and file outputs.
- **haiku** (minor, high confidence, quote verified) [`DeCA/Testing/Python/CMakeLists.txt:2`](https://github.com/SlicerMorph/SlicerDenseCorrespondenceAnalysis/blob/52cdb49d8683f69fa1f88cc034e44c48628dc3be/DeCA/Testing/Python/CMakeLists.txt#L2): The only test registration is commented out, so the DeCA module has no unit test and no CI coverage of the correspondence code paths, including the fast path whose results the docs report.
  ```
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Add a small test that runs exact and fast correspondence on a tiny synthetic mesh and checks the outputs.

### Subsetting handler creates its output folder without exist_ok and without error handling
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`DeCA/DeCA.py:852`](https://github.com/SlicerMorph/SlicerDenseCorrespondenceAnalysis/blob/52cdb49d8683f69fa1f88cc034e44c48628dc3be/DeCA/DeCA.py#L852): Running "Run subsetting" a second time on the same DeCAL output raises FileExistsError, which is not caught, so the click produces an unhandled exception in the GUI instead of a message. The handler also does not set the shared self._busy guard used by the other three run handlers, and it assigns the (None) return value of runSubsetLandmarks back into lmDirectorySubset, which is harmless but shows the flow was not exercised.
  ```
      topDir = os.path.dirname(self.DCLLandmarkDirectory.currentPath)
      lmDirectorySubset = os.path.join(topDir, "DeCALSubset")
      os.makedirs(lmDirectorySubset)
  ```
  Suggestion: Use `os.makedirs(lmDirectorySubset, exist_ok=True)` inside a try/except that reports failures to the user, and set/clear self._busy around the work.

### generateNewAtlas returns None on alignment failure but callers unpack its result
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`DeCA/DeCA.py:659`](https://github.com/SlicerMorph/SlicerDenseCorrespondenceAnalysis/blob/52cdb49d8683f69fa1f88cc034e44c48628dc3be/DeCA/DeCA.py#L659): When runAlign raises ValueError (e.g. mismatched mesh/landmark sets), generateNewAtlas logs the message and returns None. Both call sites then do `self.atlasModel, self.atlasLMs = self.generateNewAtlas(...)` (lines 634 and 733), which raises `TypeError: cannot unpack non-iterable NoneType object` instead of showing the intended error. The user sees a Python traceback in the Slicer console and the run aborts without the logged explanation being the last thing they see.
  ```
      except ValueError as errorText:
        log.appendPlainText(str(errorText))
        return
  ```
  Suggestion: Return `(None, None)` and have callers check for None and return early, or raise and catch at the call site.

### Bare except blocks hide failures
info; soundness; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`DeCA/DeCA.py:511`](https://github.com/SlicerMorph/SlicerDenseCorrespondenceAnalysis/blob/52cdb49d8683f69fa1f88cc034e44c48628dc3be/DeCA/DeCA.py#L511): setUpDeCADir swallows every exception (including permission errors and disk-full) at debug level and returns an empty dict; the caller then only says 'Output folders could not be created'. Similar bare `except:` blocks around loadModel/loadMarkups (lines 622, 722) and onSubjectIDSelect (line 567) discard the underlying reason, making user-side diagnosis hard.
  ```
      except:
        logging.debug('Result directory failed: Could not create output folder')
  ```
  Suggestion: Catch OSError explicitly and surface the exception text in the module log panel.

### Long computations run on the GUI thread and pump the event loop
info; soundness; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`DeCA/DeCA.py:525`](https://github.com/SlicerMorph/SlicerDenseCorrespondenceAnalysis/blob/52cdb49d8683f69fa1f88cc034e44c48628dc3be/DeCA/DeCA.py#L525): Atlas building and dense correspondence run synchronously in the button handler and call slicer.app.processEvents() to keep the progress bar alive. The author added a self._busy re-entrancy guard (lines 51-56) for the three main handlers, which mitigates the classic re-entrancy hazard, but the GUI still blocks for hours on large datasets and the guard is not applied to onSubsetApplyButton or onGetPointNumberButton.
  ```
        progressBar.setFormat(f"{message}: {current}/{total}")
        slicer.app.processEvents()
  ```
  Suggestion: Consider a cliLogic/worker-thread or slicer.cli.run-based design so long runs do not depend on processEvents(); at minimum apply the _busy guard to every handler that touches shared state.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): minor issues
Reviewed the catalog entry, CMake files, LICENSE, README, docs and the 2109-line DeCA/DeCA.py. No malicious or concealed behavior, no telemetry, no eval/exec/pickle, no bundled binaries or model weights; BSD-2-Clause license permits distribution. Main issues are non-blocking: an unguarded `slicer.util.pip_install('scipy')` fallback that can modify Slicer's bundled scipy, an `EXTENSION_DEPENDS "SlicerMorph"` / `build_dependencies: []` mismatch, a `generateNewAtlas` error path that returns None and is unpacked by callers, hardcoded developer absolute paths in an unused function, and `os.makedirs` without `exist_ok` in the subsetting handler. Recommend merge with these fixed opportunistically.
Not checked: DeCA/DeCA.py lines 1000-1044, 1310-1860 and 2011-2109 were not read in full (runMirroring, runAlign, runDCAlign, runMean, importLandmarks/importMeshes, procrustesImposition, the unittest class at the end), so those functions were only assessed indirectly.; The two GitHub Actions workflows (.github/workflows/claude.yml, claude-code-review.yml) were not inspected; they run in the extension's own repository, not in Slicer, but I cannot rule out that they expose secrets or execute PR-supplied code.; The exact source revision could not be resolved: the catalog entry pins scm_revision "main" (a moving branch), so the reviewed code is the working tree provided, not a verified commit 52cdb49.; No build or load test was possible (no Slicer, no CMake run), so I could not confirm the extension actually builds or that the module loads from the catalog entry.; docs/data/*.csv and docs/figures/*.png were not opened; I did not verify whether the per-specimen CSVs contain any identifying information.; The claim in docs/KD-fast-correspondence-eval.md that the fast method is off by default and bit-identical when unchecked was verified only at the UI level (fastCorrespondenceCheckBoxDCL.checked = False, line 352) and by reading _closestPointsToMesh; the numerical results were not reproduced.
Questions for the author: Why does the fast-correspondence path call slicer.util.pip_install('scipy') at all, given scipy ships with Slicer? Would you accept removing it and falling back to the exact vtkCellLocator path?; Should SlicerMorph be listed in the catalog entry's build_dependencies, or is it intended as an optional runtime dependency only for the merge step?; Is denseCorrespondenceCPD (with the /Users/sararolfe/... paths) still used anywhere, or can it be deleted?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
The DenseCorrespondenceAnalysis extension is well-structured, implements shape and dense correspondence analysis tools for SlicerMorph, and provides clear documentation and a BSD license. A minor environment concern is the dynamic invocation of slicer.util.pip_install('scipy') when the optional fast correspondence method is used. Overall, no blocking safety or packaging issues are present.
Not checked: Full execution of the Slicer module GUI and test suite in an active 3D Slicer environment.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues

Not checked: Most of DeCA/DeCA.py (about 2109 lines) was not read; I only read targeted search hits and parts of lines 640-680, 1080-1130, and 1890-1960.; The extension was not built, loaded, or run in Slicer. Behavior of the GUI, threading, and output files is unverified.; The scm_url repository at revision main was not fetched, and the commit was not verified.; Dependency versions, the Slicer version targeted, and the SlicerMorph dependency were not checked.; The docs' numerical claims (runtime, correlations) were read but not reproduced. The CSV and PNG files were not inspected.; The Claude workflow files were read only for their trigger and permission settings.

