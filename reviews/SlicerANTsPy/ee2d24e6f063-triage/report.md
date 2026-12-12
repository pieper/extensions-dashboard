# AI review: SlicerANTsPy

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/SlicerMorph/SlicerANTsPy.git at commit `ee2d24e6f063089e752092f0bc5e53cbf6e039ec`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-10T10:55:38Z; cost $0.04

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | ok | concern |
| environment | concern | ok | concern |
| packaging | ok | ok | ok |
| license | ok | ok | ok |
| soundness | concern | ok | minor |
| utility | ok | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: SlicerANTsPy exposes the ANTsPy (antspyx) registration library inside 3D Slicer and adds a GUI for pairwise registration, groupwise registration, template building and Jacobian-based tensor morphometry, aimed at researchers doing volumetric/landmark-based image registration (notably the SlicerMorph community).
- **flash-lite**: SlicerANTsPy exposes Advanced Normalization Tools (ANTs) via the ANTsPy Python library within 3D Slicer, providing a graphical user interface for pairwise registration, groupwise registration, template building, and tensor-based morphometry.
- **haiku**: SlicerANTsPy exposes the ANTsPy (antspyx) registration, groupwise template building, and Jacobian/covariate analysis library inside 3D Slicer, with a custom GUI for pairwise, groupwise, and template registration for morphometry researchers. It installs the Python packages it needs from PyPI at runtime and ships Apache-2.0 licensed Python modules, CMake build files, and CI smoke tests.

## Disagreements (start here)

### D1. User-selected pickle file is deserialized with pickle.load
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`ANTsRegistration/ANTsPyRegistration.py:2032`](https://github.com/SlicerMorph/SlicerANTsPy/blob/ee2d24e6f063089e752092f0bc5e53cbf6e039ec/ANTsRegistration/ANTsPyRegistration.py#L2032): The 'load cache' button (ui.loadPickleButton, connected at line 709) unpickles whatever file the user selects in `loadCachePathLineEdit`. `pickle.load` executes arbitrary code from the file, so a cache file received from a collaborator or downloaded from a tutorial page gives that file's author code execution inside the user's Slicer session. The module only ever writes this cache itself, so the risk is limited to files the user did not create, but the UI does not say so.
  ```
      def unpickleDBM(self):
          import pickle
          with open(self.ui.loadCachePathLineEdit.currentPath, 'rb') as handle:
              self.logic.dbm = pickle.load(handle)
  ```
  Suggestion: Store the DBM result in a non-executable format (JSON/npz) or, if pickle is kept, restrict loading to files under ANTsPyTemporaryPath() and warn the user that only caches produced by this module should be loaded.
- **haiku** (minor, medium confidence, quote verified) [`ANTsRegistration/ANTsPyRegistration.py:2032`](https://github.com/SlicerMorph/SlicerANTsPy/blob/ee2d24e6f063089e752092f0bc5e53cbf6e039ec/ANTsRegistration/ANTsPyRegistration.py#L2032): unpickleDBM() passes a user-chosen path straight to pickle.load. Unpickling a file from an untrusted source can run arbitrary code. The risk is limited to a file the user picks, but cache files may be shared between labs or downloaded with example data.
  ```
      def unpickleDBM(self):
          import pickle
          with open(self.ui.loadCachePathLineEdit.currentPath, 'rb') as handle:
              self.logic.dbm = pickle.load(handle)
  ```
  Suggestion: Store the DBM as a non-executable format (JSON, NPZ, or a pandas/CSV-based structure), or warn users not to load cache files from untrusted sources.

### D2. antspyx and dependencies are pip-installed on module entry without user confirmation
single; category environment; raised by haiku; outcome after cross-examination: **not re-checked**
- **haiku** (major, high confidence, quote partly verified) [`ANTsRegistration/ANTsPyRegistration.py:1109`](https://github.com/SlicerMorph/SlicerANTsPy/blob/ee2d24e6f063089e752092f0bc5e53cbf6e039ec/ANTsRegistration/ANTsPyRegistration.py#L1109): enter() calls self.logic.installANTsPyX() every time the module is opened (once per session). If antspyx is not importable, it runs slicer.util.pip_install for antspyx==0.6.3 --no-deps and then pip installs pandas, pyyaml, statsmodels, webcolors, matplotlib and scikit-learn into Slicer's shared Python. There is no confirmation dialog, no progress, and no size warning. The sibling ITKANTsCommon.installITK does ask via confirmOkCancelDisplay, so the two installers are inconsistent. Users who open the module get a large install with no consent, and the install blocks the GUI thread.
  ```
      def enter(self):
          ...
          self.initializeParameterNode()
          self.logic.installANTsPyX()
  ```
  Suggestion: Ask the user before installing, as ITKANTsCommon.installITK does (confirmOkCancelDisplay, skipped under testing), and show progress. Consider running the install only when the user clicks a run button.

### D3. antspyx and seven dependencies are pip-installed into Slicer's Python on module open, without confirmation and unpinned
partial; category environment; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`ANTsRegistration/ANTsPyRegistration.py:2935`](https://github.com/SlicerMorph/SlicerANTsPy/blob/ee2d24e6f063089e752092f0bc5e53cbf6e039ec/ANTsRegistration/ANTsPyRegistration.py#L2935): The first time a user opens the module, `enter()` calls `self.logic.installANTsPyX()` (ANTsRegistration/ANTsPyRegistration.py:1115), which pip-installs antspyx plus seven packages into Slicer's shared Python with no confirmation dialog and no progress reporting. The antspyx wheel and its dependencies are hundreds of megabytes, and the second call installs unpinned `pandas pyyaml statsmodels webcolors matplotlib scikit-learn`, so pip is free to upgrade or downgrade Slicer-bundled numpy/scipy/pillow etc. The code itself acknowledges this hazard for antspyx (the `--no-deps` workaround) but leaves the hand-listed dependencies unconstrained. Compare ITKANTsCommon.installITK, which does ask via `slicer.util.confirmOkCancelDisplay`.
  ```
              antspyx_deps = 'pandas pyyaml statsmodels webcolors matplotlib scikit-learn'
              logging.info(f"Installing antspyx {ANTSPYX_VERSION} from PyPI")
              slicer.util.pip_install(f'antspyx=={ANTSPYX_VERSION} --no-deps')
              slicer.util.pip_install(antspyx_deps)
  ```
  Suggestion: Ask for confirmation before the antspyx install (as installITK does), show progress, and constrain the dependency install so Slicer's bundled numpy/scipy cannot be replaced (e.g. `--no-deps` per package plus explicit checks, or verify versions afterwards and warn).
- **haiku** (minor, medium confidence, quote partly verified) [`ANTsRegistration/ANTsPyRegistration.py:2935`](https://github.com/SlicerMorph/SlicerANTsPy/blob/ee2d24e6f063089e752092f0bc5e53cbf6e039ec/ANTsRegistration/ANTsPyRegistration.py#L2935): The --no-deps workaround protects scipy only for antspyx itself. The follow-up pip_install of pandas, statsmodels, scikit-learn and matplotlib has no constraints, so its resolver may pull numpy or scipy versions different from those Slicer bundles. The comment acknowledges the scipy risk. CI (Testing/ci_deps.py lines 119-133) checks that scipy and numpy still import afterwards, but no pip constraints file is used to enforce the pins.
  ```
  antspyx_deps = 'pandas pyyaml statsmodels webcolors matplotlib scikit-learn'
              ...
              slicer.util.pip_install(antspyx_deps)
  ```
  Suggestion: Use a constraints file that pins the numpy and scipy versions Slicer bundles, or install with --no-deps and list the transitive requirements explicitly. Verify with the CI check on both release and preview Slicer.

### D4. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D5. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D6. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (concern, ok, minor)**
Ratings: deepseek concern, flash-lite ok, haiku minor


## Findings from some reviewers

### Duplicate Exponential class definition and empty default settings in the transform table
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`ANTsRegistration/ANTsPyRegistrationLib/util.py:170`](https://github.com/SlicerMorph/SlicerANTsPy/blob/ee2d24e6f063089e752092f0bc5e53cbf6e039ec/ANTsRegistration/ANTsPyRegistrationLib/util.py#L170): `Exponential` is defined twice in util.py (lines 170-174 and 176-180); the second definition silently replaces the first, so the first settings format is dead code and the transform list shows only one Exponential entry with the B-spline-style settings. Several transforms (TimeVaryingVelocityField, TimeVaryingBSplineVelocityField, Exponential) also have an empty `settingsDefault`, so the settings cell starts blank.
  ```
  class Exponential(antsTransform):
    def __init__(self):
      super().__init__()
      self.settingsFormat = '<b>gradientStep</b>, <b>updateFieldVarianceInVoxelSpace</b>, <b>velocityFieldVarianceInVoxelSpace</b>, &lt;<b>numberOfIntegrationSteps</b>&gt;'
      self.settingsDefault = ''
  ```
  Suggestion: Remove the duplicate class (the second is presumably meant to be a different transform) and give the empty defaults a sensible value.

### Install-once flag is set before the install succeeds and the import failure is swallowed by a bare except
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`ANTsRegistration/ANTsPyRegistration.py:2921`](https://github.com/SlicerMorph/SlicerANTsPy/blob/ee2d24e6f063089e752092f0bc5e53cbf6e039ec/ANTsRegistration/ANTsPyRegistration.py#L2921): `_antsInstallChecked` is set before the install is attempted and the `import ants` is wrapped in a bare `except:`, so any failure (including a partially broken install or a missing shared library) is treated as 'not installed', and a failed pip install is never retried in that session. Also, an already-installed antspyx of a different version is accepted silently even though ANTSPYX_VERSION is pinned for a reason. The user sees no error if the install fails; the failure surfaces later as an ImportError in the registration code.
  ```
      def installANTsPyX(self):
          # Only check installation once per session
          if self._antsInstallChecked:
              return
          
          self._antsInstallChecked = True
  ```
  Suggestion: Catch ImportError specifically, check `ants.__version__` against ANTSPYX_VERSION, reset `_antsInstallChecked` on failure, and report install failures to the user.

### Long registrations run on the GUI thread with no progress or cancel
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified, other lines) [`ANTsRegistration/ANTsPyRegistration.py:1049`](https://github.com/SlicerMorph/SlicerANTsPy/blob/ee2d24e6f063089e752092f0bc5e53cbf6e039ec/ANTsRegistration/ANTsPyRegistration.py#L1049): Registrations, template building and the Jacobian/ILR regression all run synchronously on the GUI thread with only `slicer.app.processEvents()` and a disabled widget; there is no progress bar and no cancel. A groupwise registration or template build over a micro-CT series can take many minutes, during which Slicer appears frozen and the user cannot cancel. The heavy imports are correctly deferred into functions, so this is a responsiveness issue rather than an import-time one.
  ```
          self.uiWidget.enabled = False
          self.ui.generateJacobianButton.text = "Jacobian analysis in progress..."
          slicer.app.processEvents()
  ```
  Suggestion: Run the long operations in a `slicer.util.ProgressDialog`/`qt.QTimer`-driven worker or a CLI-style background thread with progress and cancellation.

### Table restore from parameters fails on an empty parameter list and depends on dict ordering
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`ANTsRegistration/ANTsPyRegistrationLib/Widgets/tables.py:112`](https://github.com/SlicerMorph/SlicerANTsPy/blob/ee2d24e6f063089e752092f0bc5e53cbf6e039ec/ANTsRegistration/ANTsPyRegistrationLib/Widgets/tables.py#L112): If `parameters` is empty, the loop never runs, `N` is undefined and the `while` raises NameError; the same method also relies on `parameters.values()` order matching column order in `setNthRowGUIFromParameters` (line 121), which breaks silently if a preset JSON has keys in a different order. Presets are user-editable files in the presets directory, so a hand-edited preset can hit both paths.
  ```
      def setGUIFromParameters(self, parameters):
        for N,params in enumerate(parameters):
          if N == self.model.rowCount():
            self.addRowAndSetHeight()
          self.setNthRowGUIFromParameters(N, params)
        while self.model.rowCount()-1 > N:
  ```
  Suggestion: Guard the empty case (`N = -1` before the loop) and map values by column name rather than by dict iteration order.

### Temporary files default to a folder under the user's default scene path instead of Slicer's temporary directory
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`ANTsRegistration/ANTsPyRegistration.py:73`](https://github.com/SlicerMorph/SlicerANTsPy/blob/ee2d24e6f063089e752092f0bc5e53cbf6e039ec/ANTsRegistration/ANTsPyRegistration.py#L73): All intermediate NIfTI/TFM files (including displacement fields that the code itself describes as 'hundreds of MB') are written to a directory created under `slicer.app.defaultScenePath` (typically the user's Documents folder) rather than `slicer.app.temporaryPath`. Users get an unexpected ANTsPyTemp folder in their documents, and the files are not cleaned up by Slicer's temporary-directory handling.
  ```
  def ANTsPyTemporaryPath():
      return slicer.util.settingsValue("ANTsPy/TemporaryPath", os.path.join(slicer.app.defaultScenePath, "ANTsPyTemp"))
  ```
  Suggestion: Default to `slicer.app.temporaryPath` (or a subdirectory of it) and keep the setting for users who want a different location.

### itk-ants installed with an open version range and full dependency resolution
minor; environment; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`ITKANTsCommon/ITKANTsCommon.py:99`](https://github.com/SlicerMorph/SlicerANTsPy/blob/ee2d24e6f063089e752092f0bc5e53cbf6e039ec/ITKANTsCommon/ITKANTsCommon.py#L99): itk-ants is installed with an open lower bound and with dependencies, so pip resolves `itk` and its numpy requirement at install time; a future itk release can pull a numpy/scipy version that differs from the one Slicer bundles, breaking Slicer for that user. A confirmation dialog is shown (good), but the resolved versions are not pinned or verified afterwards.
  ```
            slicer.util.pip_install("itk-ants>=0.7.0")
  ```
  Suggestion: Pin the itk-ants version (as antspyx is pinned) and check the resulting numpy/scipy versions after install, warning the user if Slicer's bundled versions changed.

### Apache-2.0 license present but the copyright holder placeholder is unfilled
info; license; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`LICENSE.txt:190`](https://github.com/SlicerMorph/SlicerANTsPy/blob/ee2d24e6f063089e752092f0bc5e53cbf6e039ec/LICENSE.txt#L190): The repository ships the Apache 2.0 text, which permits distribution of the extension, and the runtime dependencies it downloads (antspyx, itk-ants) are themselves permissively licensed. The LICENSE.txt is the unmodified template with the copyright placeholder left unfilled, so the file does not actually state who holds the copyright; this is a documentation gap rather than a distribution problem.
  ```
    Copyright [yyyy] [name of copyright owner]
  ```
  Suggestion: Fill in the copyright line (e.g. 'Copyright 2024 Kitware Inc. and SlicerMorph contributors').

### CMake installs all imported Python files; leftover backup UI file and a developer-only script are shipped in the repo
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`ANTsRegistration/CMakeLists.txt:5`](https://github.com/SlicerMorph/SlicerANTsPy/blob/ee2d24e6f063089e752092f0bc5e53cbf6e039ec/ANTsRegistration/CMakeLists.txt#L5): Every Python file imported by the module is listed for install and exists in the tree; the resources (icon, three preset JSONs, the .ui file) are all present, and `EXTENSION_DEPENDS "NA"` matches the catalog entry's empty `build_dependencies`. Two leftovers are not installed and not imported: `ANTsRegistration/Resources/UI/ANTsRegistration.ui.backup` and `Scripts/AverageImage.py`, the latter containing a hard-coded developer path `input_directory = "D:/ANTsData/MouseOutputs"`.
  ```
  set(MODULE_PYTHON_SCRIPTS
    ${MODULE_NAME}.py
    ANTsPyRegistrationLib/__init__.py
    ANTsPyRegistrationLib/util.py
    ANTsPyRegistrationLib/Widgets/__init__.py
    ANTsPyRegistrationLib/Widgets/delegates.py
  ```
  Suggestion: Delete the .ui.backup file and either move Scripts/AverageImage.py into the module (with a file dialog instead of the hard-coded D:/ path) or drop it.

### Catalog points at a moving branch and the repo has leftover backup UI file
info; packaging; raised by haiku
- **haiku** (info, high confidence, quote verified) [`ANTsRegistration/Resources/UI/ANTsRegistration.ui.backup:1089`](https://github.com/SlicerMorph/SlicerANTsPy/blob/ee2d24e6f063089e752092f0bc5e53cbf6e039ec/ANTsRegistration/Resources/UI/ANTsRegistration.ui.backup#L1089): scm_revision is 'main', so the built code can change without a catalog update; the reviewed revision is only the commit named in the task. ANTsRegistration/Resources/UI/ANTsRegistration.ui.backup is leftover cruft and is not packaged.
  ```
  <widget class="QPushButton" name="loadPickleButton">
  ```
  Suggestion: Pin scm_revision to a tagged release or commit, and delete the .backup file.

### Good documentation and tutorial, but no research-use disclaimer and no registered module tests
info; utility; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`README.md:24`](https://github.com/SlicerMorph/SlicerANTsPy/blob/ee2d24e6f063089e752092f0bc5e53cbf6e039ec/README.md#L24): The README documents the four workflows (pairwise, groupwise, template building, Jacobian analysis) and links a step-by-step tutorial with a 29-specimen dataset, and the repo has CI that loads the modules and exercises the dependency install. There is no clinical-use disclaimer and no statement of validation for the morphometry output, which matters for a tool aimed at research morphometrics; the module's own ctest hooks are commented out (`#slicer_add_python_unittest(...)`), so the in-repo test coverage is the CI scripts only.
  ```
  **[ANTsPy Volumetric Registration Tutorial](https://github.com/SlicerMorph/Tutorials/blob/main/ANTsPy/README.md)**
  ```
  Suggestion: Add a short research-use-only note and enable at least one module test in Testing/Python/CMakeLists.txt.

### Stray standalone script with hard-coded Windows paths
info; soundness; raised by haiku
- **haiku** (info, high confidence, quote verified) [`Scripts/AverageImage.py:28`](https://github.com/SlicerMorph/SlicerANTsPy/blob/ee2d24e6f063089e752092f0bc5e53cbf6e039ec/Scripts/AverageImage.py#L28): Scripts/AverageImage.py runs at import time and reads D:/ANTsData/MouseOutputs. It is not listed in any CMakeLists.txt, so it is not installed and does not affect users. It is confusing as repository content.
  ```
  input_directory = "D:/ANTsData/MouseOutputs"
  ```
  Suggestion: Move it to a documented examples folder with a parameterized path, or remove it.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
A well-structured, Apache-2.0 ANTsPy registration extension with complete CMake install lists, no telemetry and no image data leaving the machine. Two issues should be fixed before offering it: the first module open silently pip-installs antspyx plus seven unpinned packages into Slicer's shared Python (no confirmation, risk of replacing Slicer's numpy/scipy), and the 'load cache' button unpickles a user-chosen file. Remaining findings are ordinary bugs (duplicate Exponential class, NameError on empty preset, GUI-thread registrations, temp files under the default scene path) and leftovers such as a .ui.backup and a hard-coded D:/ script.
Not checked: The remaining ~2,800 lines of ANTsRegistration/ANTsPyRegistration.py (registration, groupwise, template-building and preset code between lines 560-1980 and 2110-2880, 3050-3396) were not read line by line; findings there may be missed.; Testing/ci_common.py, Testing/ci_load.py, Testing/check_module_manifest.py, Testing/cmake_manifest.py, .github/workflows/slicer-smoke.yml and .github/actions/slicer/* were not read.; The preset JSON files and the .ui file were not inspected for embedded code or unexpected content.; The binary images (ANTsWasm.png, AntsPy_GUI.png, SlicerANTsPy.png) were not inspected.; The catalog entry pins scm_revision 'main' rather than the commit ee2d24e6; I reviewed the source as provided and could not verify that it corresponds to a specific commit or that the branch tip is unchanged.; No build or Slicer run was performed; packaging was assessed by comparing CMakeLists contents with the files present.

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
SlicerANTsPy is a well-structured and implemented 3D Slicer extension that integrates ANTsPy for advanced image registration and morphometry. The code complies with Slicer scripted module conventions, handles dependencies cleanly without disrupting Slicer's bundled packages, provides appropriate licensing (Apache 2.0), and includes robust CI workflows and testing infrastructure. 🟢 Recommend merge.
Not checked: Comprehensive manual testing of every ANTsPy registration preset and tensor-based morphometry feature across all operating systems due to lack of a live Slicer execution environment.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
No malicious or concealed behavior found in the files read. The main concern is that ANTsPyRegistration.py's enter() calls installANTsPyX(), which runs slicer.util.pip_install for antspyx and several dependencies (lines 1113-1115, 2933-2938) with no confirmation, unlike ITKANTsCommon.installITK, which asks first. The second pip_install has no version constraints and could move numpy/scipy/pandas, though CI checks for this. The pickle load of a user-selected file is a minor deserialization risk. License (Apache-2.0) and CMake manifests look consistent. The 3400-line main module was only partly read.
Not checked: ANTsRegistration/ANTsPyRegistration.py (about 3400 lines) was only partly read: lines 1-80, 1095-1125, 2010-2060, 2090-2125 and 2900-2990, plus grep hits. Registration, file-writing and temporary-file logic was not fully audited.; Testing/ci_*.py, check_module_manifest.py, and the slicer GitHub action were not read beyond grep hits and the verdict.sh script. CI run results were not available.; Resources/UI/.ui files and Presets JSON were not inspected.; Upstream licenses of antspyx, itk-ants and their transitive dependencies were not checked; they are fetched from PyPI at runtime.; The exact scm_revision was not resolved; the review assumes the commit given in the task.; Whether the PyPI packages install cleanly on Slicer's current Python was not verified; this is only evidenced by the CI workflow design.

