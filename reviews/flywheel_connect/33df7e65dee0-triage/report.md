# AI review: flywheel_connect

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://gitlab.com/flywheel-io/scientific-solutions/app/slicer_flywheel_connect.git at commit `33df7e65dee0e946c139c39779e7b44e4899a9db`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-07T09:05:48Z; cost $0.05

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | ok | concern |
| environment | blocking | ok | concern |
| packaging | minor | ok | concern |
| license | ok | ok | ok |
| soundness | concern | ok | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: Flywheel Connect lets a user log in to a Flywheel research data-management instance with an API key, browse Groups/Projects/Collections/Sessions/Acquisitions in a tree, download and load imaging files into 3D Slicer, and upload Slicer outputs back to Flywheel as container files or as an Analysis. It targets research imaging users who store data in Flywheel.
- **flash-lite**: Flywheel Connect is a 3D Slicer extension that enables browsing a Flywheel instance's project hierarchy, downloading datasets/DICOMs, loading supported image formats into Slicer, and uploading Slicer scene outputs or analysis files back to Flywheel.
- **haiku**: Flywheel Connect lets 3D Slicer users browse a Flywheel instance (groups, projects, collections, containers), download and load supported image files into Slicer, and upload Slicer outputs back as container files or analyses. It is intended for Flywheel users and researchers who already have a Flywheel API key.

## Disagreements (start here)

### D1. Python package installed into Slicer's environment at module import
severity dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (blocking, high confidence, quote verified) `flywheelconnect/flywheel_connect.py` line 36: This code runs at import of the module file, i.e. whenever Slicer loads the extension's module (including for users who never open the Flywheel panel, since scripted modules are imported at startup). It silently pip-installs a third-party package into Slicer's shared Python environment with no user confirmation, which can break Slicer or other extensions and is exactly the import-time installation the index policy asks reviewers to block.
  ```
  if not importlib.util.find_spec("fw_pyqt_management"):
      slicer.util.pip_install("fw-pyqt-management")
  ```
  Suggestion: Move the dependency installation into an explicit user-triggered action (e.g. a 'Install dependencies' button or first-use prompt with a progress dialog), or ship the dependency through the extension build; never install at import.
- **flash-lite** (minor, high confidence, quote verified) `flywheelconnect/flywheel_connect.py` line 36: 
  ```
  if not importlib.util.find_spec("fw_pyqt_management"):
      slicer.util.pip_install("fw-pyqt-management")
  ```
  Suggestion: Declare dependencies in extension packaging rather than installing packages dynamically at module import time.
- **haiku** (major, high confidence, quote verified) `flywheelconnect/flywheel_connect.py` line 36: On import of the module, if fw_pyqt_management is absent, the code runs an unpinned pip install. This happens at module load, not on explicit user confirmation, and the version in required_modules.json (0.0.6) is not enforced here. The package's transitive requirements can then alter the shared Slicer Python environment, and the result may differ from the tested version.
  ```
  if not importlib.util.find_spec("fw_pyqt_management"):
      slicer.util.pip_install("fw-pyqt-management")
  ```
  Suggestion: Pin the version from required_modules.json, prompt the user before installing, and install only from the widget setup rather than at module import.

### D2. 'Clear Cache' recursively deletes a user-specified directory without confirmation
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) `flywheelconnect/flywheel_connect.py` line 447: The cache directory is free text entered by the user (onCacheDirTextBoxChanged, lines 300-309) and persisted in the config; the validator regex is loose. Clicking 'Clear Cache' then recursively deletes that path (or `<path>/<instance>`, and `<path>` itself when no instance is set yet) with no confirmation and no check that the directory is actually a Flywheel cache. A user who points the cache at an existing data folder loses its contents irreversibly.
  ```
      def on_clear_cache_pushed(self):
          """Clear the cache directory."""
          # TODO: Add a confirmation dialog?
          if self.tree_management.cache_dir.exists():
              shutil.rmtree(self.tree_management.cache_dir)
  ```
  Suggestion: Require explicit confirmation showing the exact path, refuse to delete paths that do not look like a Flywheel cache (e.g. no expected sub-structure), and never delete the configured root itself.
- **haiku** (major, medium confidence, quote verified) `flywheelconnect/flywheel_connect.py` line 450: The cache-directory text field accepts any absolute path matching a simple regex, so a user (or a config file edit) can set it to a directory such as /home/user/Documents. Clear Cache then calls shutil.rmtree on cache_dir/instance without confirmation. The TODO shows the confirmation is known to be missing. Any folder named after the instance under that path is removed along with its contents, which can destroy user data.
  ```
  if self.tree_management.cache_dir.exists():
      shutil.rmtree(self.tree_management.cache_dir)
  ```
  Suggestion: Add a confirmation dialog, restrict the cache root to a dedicated subfolder (e.g. require a 'flywheel_cache' suffix), and refuse to delete paths outside it.

### D3. AttributeError in selection handler: .main_window on setChecked() result
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) `flywheelconnect/flywheel_connect.py` line 596: `QCheckBox.setChecked()` returns None, so `.main_window` raises AttributeError every time the tree selection changes while the 'As Analysis' box is checked. The exception is raised inside the selectionChanged slot, so the checkbox state is not corrected and Qt prints a traceback; the intended behaviour (unchecking when the selection is not a valid analysis target) never happens.
  ```
          if self.asAnalysisCheck.isChecked():
              self.asAnalysisCheck.setChecked(analysis_valid).main_window
  ```
  Suggestion: Replace with `self.asAnalysisCheck.setChecked(analysis_valid)`.

### D4. Connecting to Flywheel clears the whole MRML scene without confirmation
single; category safety; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) `flywheelconnect/flywheel_connect.py` line 433: Pressing 'Connect Flywheel' unconditionally clears the scene with close=False, so any unsaved work in the current Slicer session (loaded volumes, segmentations, annotations) is destroyed with no save prompt and no confirmation dialog. README.md lines 132-136 document the behaviour, but documentation does not prevent the loss for a user who clicks Connect while working.
  ```
  slicer.mrmlScene.Clear(0)
  ```
  Suggestion: Ask for confirmation (or offer to save the scene) before clearing, and only clear when the scene is non-empty.

### D5. PyQt6/PyQt6-sip declared as dependencies, bringing a second Qt
partial; category environment; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote verified) `pyproject.toml` line 20: poetry.lock resolves pyqt6 6.7.1 together with pyqt6-qt6 6.7.2 (lines 792-823). If the runtime-installed `fw-pyqt-management` (or any other install path) resolves these declared dependencies, a full Qt 6 runtime is installed into Slicer's environment alongside Slicer's own Qt, which is a known source of crashes and import conflicts for the whole application. I could not verify whether `fw-pyqt-management` actually depends on PyQt6, so this is a risk rather than a confirmed install.
  ```
  PyQt6 = "^6.2.3"
  PyQt6-sip = "^13.2.1"
  ```
  Suggestion: Remove PyQt6/PyQt6-sip from the runtime dependency set (Slicer provides Qt via PythonQt) and confirm that the pip-installed helper package does not pull PyQt6/PyQt6-Qt6.
- **haiku** (minor, medium confidence, quote verified) `pyproject.toml` line 20: pyproject.toml lists PyQt6 and PyQt6-sip as dependencies. Slicer bundles its own Qt and PythonQt, so installing PyQt6 into Slicer's environment risks conflicts with Slicer's Qt for all users. It is not clear from the repo whether this is pulled in at runtime.
  ```
  PyQt6 = "^6.2.3"
  PyQt6-sip = "^13.2.1"
  ```
  Suggestion: Confirm whether fw-pyqt-management truly requires PyQt6 at runtime; if so, document it or avoid installing it into Slicer's Python environment.

### D6. check_requirements() at import installs a pinned third-party package
single; category environment; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) `flywheelconnect/flywheel_connect.py` line 41: Resources/required_modules.json pins `fw-pyqt-management` to version 0.0.6 with `"upgrade": false`, and this call executes at import time. The behaviour of `check_requirements` (what it installs, whether it downgrades anything Slicer bundles) is inside a third-party package I could not inspect, so the exact set of packages modified in Slicer's environment is unverified; the call site itself is import-time installation without consent.
  ```
  check_requirements(REQUIRED_MODULES)
  ```
  Suggestion: Do not call dependency installation at import; if a pinned helper package is required, document it and install it only after explicit user confirmation, and state which packages it pulls in.

### D7. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D8. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (blocking, ok, concern)**
Ratings: deepseek blocking, flash-lite ok, haiku concern

### D9. Rating of packaging
rating dispute; category packaging; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: minor (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern

### D10. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern


## Findings from some reviewers

### Errors swallowed and unguarded list indexing in file loading
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) `flywheelconnect/flywheel_connect.py` line 696: load_slicer_file logs errors and returns False rather than reporting them to the user. In the mrml branch, filtered_nodes[-1] can raise IndexError when the node list is empty and the file is not an mrml file, which is then caught and logged as a generic read failure.
  ```
  if not filtered_nodes and file_path.split(".")[-1] == "mrml":
      log.debug("Loaded Slicer Scene.")
      return True
  
  node = filtered_nodes[-1]
  ```
  Suggestion: Guard the indexing when filtered_nodes is empty and surface load failures to the user through slicer.util.errorDisplay or a status message.

### Flywheel API key stored in plaintext in the user's config file
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) `flywheelconnect/flywheel_connect.py` line 359: The API key (a long-lived credential granting access to the user's research data) is written to `~/.config/flywheel/fw_connect.json` (CONFIG_PATH, line 31) with default file permissions and no warning to the user; the module also reads the Flywheel CLI's `~/.config/flywheel/user.json` key (lines 321-328). On shared machines other local users may be able to read the key.
  ```
          if api_key:
              fw_client = flywheel.Client(api_key)
              self.config["api_key"] = api_key
  ```
  Suggestion: Store the key with restrictive permissions (0600) or in the OS keyring, and tell the user that the key is persisted.
- **haiku** (minor, medium confidence, quote verified) `flywheelconnect/flywheel_connect.py` line 359: After a successful connection, the API key is written into the Config object, which persists to ~/.config/flywheel/fw_connect.json. This is an unencrypted credential at rest in a user config file. The documentation does not mention that the key is saved to disk.
  ```
  if api_key:
      fw_client = flywheel.Client(api_key)
      self.config["api_key"] = api_key
  ```
  Suggestion: Document the storage behavior, make persistence opt-in, or rely on the Flywheel CLI's credential store instead of writing the key to a separate file.

### Incorrect Flywheel SDK version comparison
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) `flywheelconnect/flywheel_connect.py` line 786: For any 18.x or later SDK (e.g. 18.0.0) the second component is 0, so the condition is False and the code takes the pre-17.5 branch, calling `analysis.upload_file(outputs)` without `signed=False` — the exact behaviour the comment says must be avoided on newer SDKs.
  ```
          fw_version = list(map(int, flywheel.flywheel.SDK_VERSION.split(".")))
          if fw_version[0] >= 17 and fw_version[1] >= 5:
  ```
  Suggestion: Compare tuples, e.g. `tuple(fw_version[:2]) >= (17, 5)`.

### Load and upload failures are logged but never reported to the user
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified, other lines) `flywheelconnect/flywheel_connect.py` line 308: onLoadFilesPushed (and save_scene_to_flywheel, lines 944-945) swallow every exception into the log; a user whose download or upload failed sees nothing in the GUI and may believe data was transferred. Network transfers also run on the GUI thread with only a wait cursor, so Slicer appears frozen for large files with no progress or cancel.
  ```
              self.tree_management.set_cache_dir(self.cache_dir / self.instance)
          except Exception as exc:
              log.exception(exc)
          finally:
              qt.QApplication.restoreOverrideCursor()
  ```
  Suggestion: Show failures with `slicer.util.errorDisplay`/`slicer.util.warningDisplay`, and run long downloads/uploads with `slicer.util.progress` or a CLI node so the UI stays responsive.

### Registered unit test depends on test data that CMake never installs
minor; packaging; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) `flywheelconnect/Testing/data/CMakeLists.txt` line 2: flywheelconnect/CMakeLists.txt line 28 registers `slicer_add_python_unittest(SCRIPT ${MODULE_NAME}.py)`, and the test resolves data via `self.root_path = Path(__file__).parents[0]` plus `"Testing/data/T1w_MPR.nii.gz"` (flywheel_connect.py line 1019). Testing/data is not in MODULE_PYTHON_RESOURCES and its CMakeLists is entirely commented out, so in an installed extension the test cannot find its inputs and the ctest fails.
  ```
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Install the test data (or download it on demand in the test) and enable the Testing CMakeLists, or drop the registered unittest.
- **haiku** (minor, high confidence, quote verified) `flywheelconnect/Testing/data/CMakeLists.txt` line 2: The Testing/data directory contains roughly 150 MB of image and archive files (e.g. T1w_MPR.zip 29 MB, T1w_MPR.img 39 MB, 27 T1w_MPR.nrrd 25 MB). These are bundled in the source tree and increase clone size, and the test data they support is not registered with CTest.
  ```
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Move large test data to an external download (e.g. with SHA256 check) or Git LFS, and enable the test registration or remove the unused CMake stubs.

### Reliance on private pathlib attribute `_str` for path matching
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) `flywheelconnect/flywheel_connect.py` line 748: `_str` is a private CPython implementation detail that is only populated once `str(path)` has been evaluated; when empty, `'' in node.GetFileName()` is always True, so every storage node is treated as a cached input and the temp-directory exclusion silently stops working. This feeds the analysis input-file list in save_analysis and can produce wrong or failing `get_file()` lookups.
  ```
              if self.cache_dir._str in node.GetFileName() and
              # Ignore the current temp directory
              output_path._str not in node.GetFileName()
  ```
  Suggestion: Use `str(self.cache_dir)` and `str(output_path)` (or `Path.is_relative_to`) instead of the private attribute.

### ~150 MB of binary test volumes committed to the source repository
minor; packaging; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) `flywheelconnect/flywheel_connect.py` line 1032: The file listing reports T1w_MPR.img (39 MB), T1w_MPR.zip (29 MB), 27 T1w_MPR.nrrd (25 MB), 27 T1w_MPR.raw.gz (25 MB), T1w_MPR.nii.gz (24 MB) and an 8 MB .raw file under Testing/data. These are only used by the unit tests, are not installed, and bloat every clone and extension build; such data should be fetched on demand.
  ```
          file_path = str(self.root_path / "Testing/data/T1w_MPR.zip")
  ```
  Suggestion: Move the test volumes to a download-on-demand location (e.g. Slicer testing data or a release asset) and keep only the tiny headers in the repo.
- **haiku** (minor, medium confidence, quote verified) `flywheelconnect/flywheel_connect.py` line 1086: The test class loads files such as T1w_MPR3.hdr and 27 T1w_MPR.nhdr that are not in the listed data set. The Python test CMake registration is commented out, so the unit tests are not run in CI through CTest.
  ```
  file_path = str(self.root_path / "Testing/data/T1w_MPR3.hdr")
  ```
  Suggestion: Verify that the referenced fixtures exist, and enable the test registration in Testing/Python/CMakeLists.txt.

### Documentation links are stale or point to unofficial locations
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified) `flywheelconnect/flywheel_connect.py` line 76: The module help points at a GitHub repository while the source lives on GitLab, and INSTALLATION.md lines 14-19 send users to a personal Google Drive folder for offline packages. Neither is a safety issue, but users following the help link may land on an outdated or unrelated page.
  ```
          self.parent.helpText = (
              'See <a href="https://github.com/flywheel-apps/SlicerFlywheelConnect">'
              "Flywheel Connect website</a> for more information."
          )
  ```
  Suggestion: Point helpText and INSTALLATION.md at the GitLab project and the official Slicer extension catalog.

### License of the runtime-installed helper package not verified
info; license; raised by deepseek
- **deepseek** (info, low confidence, quote verified) `flywheelconnect/Resources/required_modules.json` line 2: The extension's own MIT license covers its code, but at runtime it installs `fw-pyqt-management` from PyPI; that package's license and its transitive dependencies were not available to inspect, so distribution permission for the full installed set is unverified.
  ```
    "fw_pyqt_management": {
      "package": "fw-pyqt-management",
      "version": "0.0.6",
      "upgrade": false
    }
  ```
  Suggestion: Document the license of `fw-pyqt-management` and its dependencies in the README.

### Stray DICOM-conversion artifacts committed under Images/
info; utility; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) `Images/ConvDicoms.dat` line 1: Images/ contains `*.png.DicomTags`, `*.png.nii.gz` and this ConvDicoms.dat marker, which look like leftovers from running the screenshots through a DICOM conversion tool. They are harmless but add noise and could confuse users about what the extension ships.
  ```
  {"BrowseToExtension.png": true, "ExtensionWizard.png": true, "SelectExtension.png": true}
  ```
  Suggestion: Remove the conversion artifacts and keep only the PNG screenshots.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
The extension is a well-documented Flywheel client with an MIT license and a usable catalog entry, but it installs Python packages into Slicer's shared environment at module import (`slicer.util.pip_install("fw-pyqt-management")` plus `check_requirements(...)` with a pinned version), which is a blocking environment issue under the index policy; its own `pyproject.toml` also declares PyQt6/PyQt6-sip, which would bring a second Qt. There are also concrete data-loss paths (scene cleared on connect, `shutil.rmtree` of a user-specified cache directory without confirmation), a plaintext API-key store, and several real code bugs (`.main_window` on a `setChecked()` result, `Path._str` usage, wrong SDK version comparison). Recommend fixes before merge.
Not checked: Source of the runtime dependency `fw-pyqt-management` (0.0.6) and of `flywheel-sdk` — no network access, so what `check_requirements` installs and whether it pulls PyQt6 or downgrades Slicer-bundled packages is unverified.; The exact commit 33df7e65dee0e946c139c39779e7b44e4899a9db: the catalog entry pins the branch `main`, so the reviewed tree is whatever the checkout provided, not a verified commit.; Contents of the large binary test volumes (T1w_MPR.nii.gz/.img/.zip, 27 T1w_MPR.nrrd/.raw.gz, MFJK1C1F2...raw) — reported by the file listing but not readable, so their provenance and any embedded patient identifiers are unverified.; CI results (GitLab CI includes an external `sse-qa-ci` template) and whether the extension builds on all platforms.; Behaviour of `check_developer_mode()` and `TreeManagement`/`Config` from `fw_pyqt_management` (cache_selected_for_open, symlink creation, upload paths) — third-party code not available.; License terms of the bundled test data and of the Flywheel SDK.
Questions for the author: Why is `fw-pyqt-management` installed with `slicer.util.pip_install` at module import instead of being installed on explicit user request or shipped with the extension?; Does `fw-pyqt-management` depend on PyQt6/PyQt6-Qt6? If so, how do you avoid installing a second Qt into Slicer's environment?; Can the scene clear on connect and the recursive cache deletion be gated behind a confirmation dialog that shows the affected path?; Where do the ~150 MB of test volumes under Testing/data come from, and are they de-identified and redistributable?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
The `flywheel_connect` extension provides integration between 3D Slicer and Flywheel data management instances. The code is well-structured, follows Slicer conventions, includes unit tests, and provides proper licensing and documentation. The dynamic installation of `fw-pyqt-management` on import is a minor issue but presents no safety concerns. All admission requirements are met.
Not checked: Runtime behavior of flywheel SDK and network requests against Flywheel API instances

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
The catalog entry is structurally simple (MIT license, branch scm_revision "main", no build dependencies). The module code, however, has a few material issues: an unpinned runtime pip install of fw-pyqt-management at module import despite a pinned version in required_modules.json, a Clear Cache button that recursively deletes a directory accepted from a loosely validated text field with no confirmation, and the API key stored in plaintext in a config file. Several large binary test fixtures are committed to the repository. I did not inspect the external fw_pyqt_management package, the flywheel SDK, or the source at the pinned revision beyond this file set, so these conclusions are limited to what was read.
Not checked: The external fw_pyqt_management package (check_requirements, check_developer_mode, Config, TreeManagement) was not available, so its install and runtime behavior are unverified.; The source at the pinned branch 'main' was not resolved to a specific commit; the reviewed revision is the one in the catalog text only.; Flywheel SDK and PyQt6 license terms and transitive dependencies were not inspected.; Build and CTest results and CI reports were not available.; Remaining files (poetry.lock, docs, screenshots, .gitignore) were not analyzed in full.; The Windows-specific paths and symlink behavior, and the file upload code that relies on str.split('/') for IDs, were not tested.

