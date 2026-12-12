# AI review: OpenDose3D

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://gitlab.com/opendose/opendose3d.git at commit `a9ec026195b0a730a9127c44a02adca23dbeb01d`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-04T11:23:48Z; cost $0.09

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | ok | concern |
| environment | blocking | ok | concern |
| packaging | minor | ok | minor |
| license | ok | ok | ok |
| soundness | concern | ok | minor |
| utility | ok | ok | ok |
| **overall** | needs fixes | no concerns | incomplete |

## What each reviewer says the extension does

- **deepseek**: OpenDose3D is a 3D Slicer extension for full 3D dosimetry in molecular radiotherapy (Lu-177/other isotopes) from multi-time-point SPECT/CT or PET/CT: it calibrates and segments volumes, fits time-activity curves, computes absorbed dose rate/dose volumes (local energy deposition or Gate Monte Carlo), and exports reports. It targets nuclear-medicine physicists and researchers, and is explicitly labelled beta / not for clinical use.
- **flash-lite**: OpenDose3D implements 3D dosimetry for molecular radiotherapy across multiple time points, providing calibration, gamma comparison, lesion segmentation, time-integration fitting, and report generation in 3D Slicer.
- **haiku**: OpenDose3D is a 3D Slicer extension for full 3D absorbed-dose (dosimetry) calculation in molecular radiotherapy across multiple time points, with Gate Monte Carlo file generation, calibration, gamma comparison and PDF reporting. It is intended for nuclear medicine and medical physics researchers who work with SPECT/CT and PET data.

## Disagreements (start here)

### D1. checkRequirements() pip-installs an unpinned list including packages Slicer bundles
single; category environment; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (blocking, high confidence, quote verified) `OpenDose3D/Logic/utils.py` line 111: The list at lines 118-121 contains 'scipy', 'pydicom', 'pillow', 'matplotlib', 'scikit-image', 'pymedphys', 'lmfit', 'reportlab', 'coverage', 'cpu-cores', 'sentry-sdk' with no version constraints, and line 135 calls `pip_install(pkg)` for each missing one. pip_install without pins can upgrade or downgrade packages that Slicer bundles (scipy, pydicom, pillow, matplotlib), breaking Slicer core and other extensions; pymedphys additionally pulls a large dependency tree. The code's own comments acknowledge this is bad practice.
  ```
  def checkRequirements():
      # Install all requirements
      # Updating pip is bad practice inside modules
      # Updating modules that are currently existing in Slicer is bad practice inside Slicer
      from slicer.util import pip_install
  ```
  Suggestion: Do not install at import. Ask the user before installing anything, pin nothing that Slicer bundles, and prefer the Slicer PyTorch/extension-manager mechanisms for heavy dependencies.

### D2. pip installs run at module import via checkRequirements() in Logic/sentry.py
single; category environment; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (blocking, high confidence, quote verified) `OpenDose3D/Logic/sentry.py` line 6: Logic/sentry.py executes checkRequirements() at import time, and Logic/logging.py:5 (`from Logic import sentry`) is imported by OpenDose3D.py, Calibration.py, Gamma.py and OpenDose3DLesions.py. So merely loading the extension (or Slicer scanning the module) triggers package installation into Slicer's shared Python environment, for users who never open the module, with no confirmation dialog.
  ```
  from Logic.utils import checkRequirements
  
  checkRequirements()
  import sentry_sdk as sentry
  ```
  Suggestion: Remove the module-level checkRequirements() call; import sentry_sdk lazily inside init()/extras() and report a clear error if it is missing, or gate installation behind an explicit user prompt.

### D3. Gate.generate recursively deletes a patient-named directory in the user-chosen output folder
single; category safety; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote verified) `OpenDose3D/Logic/gate.py` line 37: patientName comes from the DICOM PatientName attribute (line 29-30) and is joined to the user-selected output directory; if a directory of that name already exists there it is removed recursively without confirmation. A user who points the output at an existing study/data folder that happens to contain a subfolder named like the patient loses that folder's contents.
  ```
          folderPatient = self.directory / patientName
          if folderPatient.exists():
              rmtree(str(folderPatient))
          folderPatient.mkdir()
  ```
  Suggestion: Never rmtree a user directory: create a uniquely named subfolder, or ask for confirmation before overwriting, and sanitise patientName with get_valid_filename before using it as a path component.

### D4. Sentry extras forward raw attachment content/name/url without anonymisation
single; category safety; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote verified) `OpenDose3D/Logic/sentry.py` line 36: Only the FileError and DICOMError branches anonymise; IOError stores the attachment verbatim as 'content', ConventionError as 'name', NetworkError as 'url' and the fallback branch as 'extra' (lines 66-69). Any caller that passes DICOM-derived text (patient name, file content, path) to `logger.critical(..., extras=sentry.extras(err, data))` in a prod-configured install sends it to the hardcoded sentry.io project. AGENTS.md:91 requires anonymising before logging at critical level.
  ```
          if isinstance(exception, IOError):
              extras['issue'] = 'io'
              if attachment:
                  extras['content'] = attachment
  ```
  Suggestion: Anonymise every branch (or drop the attachment entirely) before it reaches Sentry, and add a test asserting no raw attachment text is forwarded.

### D5. Unpinned runtime pip installs into Slicer's shared Python environment
single; category environment; raised by haiku; outcome after cross-examination: **not re-checked**
- **haiku** (major, high confidence, quote verified, other lines) `OpenDose3D/Logic/utils.py` line 123: Logic/utils.py checkRequirements() installs a list of packages via slicer.util.pip_install whenever they are missing, with no version pins and no clear user confirmation. It runs at import time of Logic/sentry.py (line 8), which OpenDose3D.py imports via Logic.sentry, so installs can occur on module load. Unpinned installs can change or downgrade packages that Slicer bundles (e.g., scipy, scikit-image, pydicom), affecting other extensions.
  ```
      for pkg in spectList:
          try:
              distribution(pkg)
          except PackageNotFoundError:
              missing.append(pkg)
  ```
  Suggestion: Pin versions compatible with Slicer's bundled packages, ask the user before installing, and avoid installing at import time (sentry.py:8).

### D6. anonymizePath is broken: missing imports and an always-true OS condition
single; category safety; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) `OpenDose3D/Logic/vtkutils.py` line 130: vtkutils.py imports only numpy, vtk and vtk.util.numpy_support, so `platform` and `re` are undefined and the call raises NameError; additionally `os == 'Darwin' or 'Linux'` is always truthy, so the Windows branch is dead. The helper that Logic/sentry.py:44 relies on to strip user names from paths before sending them to Sentry therefore never anonymises anything — it raises inside the error-reporting path instead.
  ```
  def anonymizePath(path):
      # NOTE only usable for darwin/linux or windows
      os = platform.system()
      if os == 'Darwin' or 'Linux':
          path = re.sub(r'Users\/\w+', 'Users/user', path)
  ```
  Suggestion: Import platform and re, use `os == 'Darwin' or os == 'Linux'`, and cover it with a unit test (the existing sentryTest only exercises the non-prod short-circuit).

### D7. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D8. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (blocking, ok, concern)**
Ratings: deepseek blocking, flash-lite ok, haiku concern

### D9. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (concern, ok, minor)**
Ratings: deepseek concern, flash-lite ok, haiku minor


## Findings from some reviewers

### DVK data downloaded at runtime without integrity verification
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) `OpenDose3D/Logic/dbutils.py` line 40: Dose voxel kernel JSON is fetched from a GitLab raw URL and written into the extension's Resources/JSON/DVK directory with no checksum or signature check and no user confirmation; the content is then json.load-ed and used in the dosimetry computation. A compromised or redirected upstream would silently change computed dose values. The write also targets the installed extension directory, which may be read-only.
  ```
          r = requests.get(fileToRetrieve)
          if r.status_code == 200:  # download successful
              with fileToSave.open('wb') as outfile:
                  outfile.write(r.content)
  ```
  Suggestion: Verify a published checksum before use, ask the user before downloading, and write to a user-writable cache directory.
- **haiku** (minor, medium confidence, quote verified) `OpenDose3D/Logic/dbutils.py` line 40: Logic/dbutils.py downloads DVK kernel archives from a GitLab raw URL and writes them to the module's Resources directory. There is no checksum or signature verification, and a failed download is only logged, after which readDVK may return an empty dict or raise later.
  ```
          r = requests.get(fileToRetrieve)
          if r.status_code == 200:  # download successful
              with fileToSave.open('wb') as outfile:
                  outfile.write(r.content)
  ```
  Suggestion: Verify a checksum for downloaded data, surface failures to the user, and avoid writing into the installed extension directory.

### Hardcoded Sentry DSN written into the user's config.ini
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) `OpenDose3D/Logic/config.py` line 99: The ingest endpoint is baked into the source and persisted to config.ini; combined with OpenDose3D.py:186 (`sentry.init()`) any install whose config.ini says env=prod reports errors to that third-party project. The default written by config.write() is env='test', so reporting is off unless the user edits the file, but there is no in-UI consent or disclosure of what is transmitted.
  ```
      config["sentry"] = {
          "dns": "https://e2f1b6f0916c4f169572536431ac62c4@sentry.io/1779783"
      }
  ```
  Suggestion: Document the telemetry in the module help/README, make enabling it an explicit opt-in in the UI, and let users supply their own DSN.
- **haiku** (minor, medium confidence, quote verified) `OpenDose3D/Logic/config.py` line 99: Logic/config.py writes a hardcoded Sentry DSN and sets env to 'test' by default. Sentry is initialised at module load (OpenDose3D.py:186). Data is sent only when env is 'prod', so the default is opt-out-safe, but a user who changes env to prod sends error reports (userID, OS platform info, and exception extras) to a third-party server without an explicit in-UI consent step. The extras helpers in Logic/sentry.py attach paths and DICOM payloads that depend on anonymisation being correct.
  ```
      config["sentry"] = {
          "dns": "https://e2f1b6f0916c4f169572536431ac62c4@sentry.io/1779783"
      }
  ```
  Suggestion: Document the telemetry in the User Manual, add an explicit opt-in dialog, and make the default env value explicit about not sending data.

### Large binary sample data committed and Logic/__init__.py not installed
minor; packaging; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) `OpenDose3D/CMakeLists.txt` line 12: MODULE_PYTHON_SCRIPTS does not list Logic/__init__.py, so the installed package relies on implicit namespace packages; and the repository commits ~15 MB of sample DICOM (OpenDose3D/Resources/DICOM/...) plus ~30 MB of documentation PNGs, which inflate every extension download. Neither breaks loading as far as I could verify.
  ```
  set(MODULE_PYTHON_SCRIPTS
    ${MODULE_NAME}.py
    Calibration.py
  ```
  Suggestion: Add Logic/__init__.py to MODULE_PYTHON_SCRIPTS and move the sample DICOM to a downloadable test-data location.

### Process-wide logging record factory is replaced at import
minor; environment; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) `OpenDose3D/Logic/logging.py` line 142: Importing the extension monkey-patches the global logging record factory for the whole Slicer process, changing the record class of every log record produced by Slicer core and other extensions. It is idempotent and the intent (surviving numpy array arguments) is documented, but it is a global side effect that affects code outside this extension.
  ```
      if getattr(logging.getLogRecordFactory(), '_formatSafeLogRecords', False):
          return
      _formatSafeLogRecordFactory._formatSafeLogRecords = True
      logging.setLogRecordFactory(_formatSafeLogRecordFactory)
  ```
  Suggestion: Scope the workaround to this extension's own loggers/handlers, or at least document the global effect in the module help.

### ProcessesLogic.maximumRunningProcesses is never set when a value is passed
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) `OpenDose3D/Logic/Process.py` line 23: When the caller supplies maximumRunningProcesses the attribute is never assigned, so the very next line raises AttributeError and any later use in run() (line 112) fails. The constructor argument is therefore unusable.
  ```
          if not maximumRunningProcesses:
              cpu_cores, _, _ = getSystemCoresInfo()
              self.maximumRunningProcesses = cpu_cores
          self.logger.info(
              f"Launching convolution in {self.maximumRunningProcesses} CPU cores")
  ```
  Suggestion: Assign `self.maximumRunningProcesses = maximumRunningProcesses` in the else branch (or unconditionally before the if).

### XML test suite disabled in CTest
minor; utility; raised by flash-lite
- **flash-lite** (minor, high confidence, quote verified) `OpenDose3D/Tests/CMakeLists.txt` line 29: 
  ```
  #slicer_add_python_unittest(SCRIPT xmlutilsTest.py SLICER_ARGS --no-main-window)
  ```
  Suggestion: Restoring XML import stack or leaving XML tests disabled permanently is acceptable as long as tests pass.

### installElastix.py installs an extension as an import side effect
minor; safety; raised by deepseek
- **deepseek** (minor, low confidence, quote verified) `OpenDose3D/Logic/CLIScripts/installElastix.py` line 35: Importing this module downloads and installs the SlicerElastix extension and can trigger a restart prompt, with `em.interactive = False` suppressing dialogs. I could not confirm whether this file is imported by the shipped modules (it is listed in MODULE_PYTHON_SCRIPTS), but if it is, installation happens without user consent.
  ```
  moduleLoader = importlib.util.find_spec("Elastix")
  if not moduleLoader:
      try:
          installModule("SlicerElastix")
          moduleLoader = importlib.util.find_spec("Elastix")
  ```
  Suggestion: Move the install into an explicit user-triggered action (button/menu) and keep the module import side-effect free.

### pickle.load on subprocess input and output
minor; safety; raised by haiku
- **haiku** (minor, medium confidence, quote verified) `OpenDose3D/Logic/CLIScripts/Convolution.py` line 33: Logic/CLIScripts/Convolution.py loads a pickle file from disk and Logic/Process.py calls pickle.loads on stdout from a spawned PythonSlicer process. Unpickling is code execution, so a tampered pickle file in a user-writable temp location would run arbitrary code. The risk is limited because the files are generated locally, but it is an unsafe deserialization pattern.
  ```
      with fileName.open('rb') as f:
          pickled = pickle.load(f)
  ```
  Suggestion: Replace pickle with a safe format such as JSON or NumPy .npz, or restrict the file location to a per-user private directory.

### pickle.loads on subprocess output
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) `OpenDose3D/Logic/Process.py` line 199: The child process is launched by this code (`self.start("PythonSlicer", [self.scriptPath, self.pickleFileName])`), so the risk is limited, but the script path comes from configuration and any failure path that lets foreign bytes reach stdout would be deserialised with pickle. The bare `except Exception` around it also hides corruption.
  ```
      def usePickledOutput(self, pickledOutput):
          # output = np.frombuffer(pickledOutput, dtype=float)
          try:
              output = pickle.loads(pickledOutput)
              self.result = [self.iteration, output['data']]
  ```
  Suggestion: Use a safe serialisation format (JSON/npz) for the process result, or at minimum validate the payload before unpickling.

### readFittingSettings is defined twice with different behaviour
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) `OpenDose3D/Logic/config.py` line 196: A second definition at lines 228-246 silently overrides this one, so the first (which returns the raw JSON without merging defaults) is dead code. Readers cannot tell which contract applies, and the surviving version does not use mergeDefaults like the other readers documented in AGENTS.md.
  ```
  def readFittingSettings() -> dict:
      # Load or create default fitting settings from JSON config file
      config_path = getConfigPath("fitting")
  ```
  Suggestion: Delete the duplicate and route the surviving reader through mergeDefaults for consistency with readOptions/readCalibration.

### Placeholder help text in Gamma module
info; utility; raised by flash-lite
- **flash-lite** (info, high confidence, quote verified) `OpenDose3D/Gamma.py` line 46: 
  ```
  self.parent.helpText += (
      self.getDefaultModuleDocumentationLink()
  )
  ```
  Suggestion: Provide a custom module documentation link if desired.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
The extension is a substantial, well-documented dosimetry toolkit (Apache-2.0, extensive User_Manual, CI suites, catalog entry consistent with CMake). Two blocking environment problems: `Logic/sentry.py` calls `checkRequirements()` at module import, and that function `pip_install`s an unpinned list including packages Slicer bundles (scipy, pydicom, pillow, matplotlib) — reached by every module through `Logic/logging.py`. Safety concerns: Sentry error reporting (hardcoded DSN, enabled by a config flag) forwards raw `attachment` content for several exception types, and the `anonymizePath` helper it relies on is broken (missing imports, always-true condition); `Gate.generate` recursively deletes a directory named after the patient inside the user-chosen output folder. Several ordinary bugs (unset `maximumRunningProcesses`, duplicate `readFittingSettings`, bare excepts).
Not checked: The exact source revision: the catalog entry pins scm_revision 'master-stable' (a moving branch); I reviewed the file contents provided for commit a9ec026195b0a730a9127c44a02adca23dbeb01d but could not resolve or diff that commit against the branch tip.; Most of the code base was not read: OpenDose3D/Logic/OpenDose3DLogic.py (126 KB), Calibration.py (102 KB), dosimetry_comparison.py (89 KB), xmlexport.py, pdfexport.py, nonDicomFileSetDescriptor.py, fitutils*.py, vtkmrmlutils.py, NodeDICOM.py, FullTest.py and the CLIScripts pipeline (1-DPKgenerator.p; Whether Logic/CLIScripts/installElastix.py is actually imported by any shipped module (its import-time extension installation is therefore unconfirmed).; Provenance and licence of the bundled sample DICOM data (OpenDose3D/Resources/DICOM/) and of Resources/Gate/GateMaterials.db and MaterialsTable.txt.; The skills/ directory, wiki/ pages and AGENTS.md beyond the sections quoted; I did not audit them for reviewer-directed instructions beyond the files I read, where I found none.; Whether the extension actually builds and its CI suites pass (no build or test execution available to me).; Whether the Sentry DSN is still active or the project still receives reports.
Questions for the author: Why does Logic/sentry.py call checkRequirements() at import time, and can the pip installation be moved behind an explicit user prompt (and off the import path of Logic/logging.py)?; Which callers pass DICOM-derived data as `attachment` to `logger.critical(..., extras=sentry.extras(...))`, and is that data anonymised before it reaches Sentry?; Is Logic/CLIScripts/installElastix.py imported by any shipped module, and if so why does it install SlicerElastix at import rather than on a user action?; Is the recursive rmtree of the patient-named folder in Gate.generate intended, and can it be replaced by a uniquely named output folder?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
OpenDose3D is a mature 3D Slicer extension for molecular radiotherapy dosimetry. The source code adheres to Slicer module conventions, includes a comprehensive test suite with CTest integration, properly lists dependencies (SlicerElastix), and does not exhibit any safety, packaging, licensing, or environment issues. 🟢 Recommend merge
Not checked: Dynamic execution of all user workflows inside a running 3D Slicer session with real clinical DICOM data and GPU/CPU acceleration.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): incomplete
Catalog entry is well-formed (tier 3, SlicerElastix dependency matching EXTENSION_DEPENDS, master-stable revision). Source-level review was partial: I read the top-level CMakeLists, OpenDose3D module CMake, Logic config/utils/sentry/logging/gate/nodes, and key parts of OpenDose3D.py. I found no malicious or concealed behaviour. Concerns are the runtime pip installs of unpinned packages from the module logic (utils.checkRequirements runs at import of sentry.py), a hardcoded Sentry DSN with telemetry that is opt-in only via env=prod in config.ini, and a Pickle-based subprocess pipeline. The overall assessment is needs-fixes pending a deeper check of those items; the Apache 2.0 license is present.
Not checked: Full contents of OpenDose3D/OpenDose3D.py beyond lines 1-200, including the widget, Reload, and Clean Scene logic that deletes scene nodes.; OpenDose3D/Logic/OpenDose3DLogic.py (126 KB), Calibration.py, OpenDose3DLesions.py, Gamma.py beyond the first sections; I did not check for command injection, file deletion, or network calls in them.; Logic/CLIScripts/anonymise.py, 3-DPK.py, 4-DVK.py, and the rest of Convolution.py; the pipeline is run outside Slicer.; Whether the source revision master-stable resolves and matches the reviewed code; I did not access the remote repository.; Binary and large assets (DICOM files, PNG images, segmentation-1HR.seg.nrrd) were not inspected, and the IAEA DICOM sample data license was not verified.; The upstream CI and build reports were not available to me.; AGENTS.md and the skills/ and wiki/ documents were not reviewed as trust-sensitive text beyond keyword searches; none of the searched text attempted to instruct reviewers.

