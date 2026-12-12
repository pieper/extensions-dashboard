# AI review: DICOMSpectRecon

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/4burakfe/SlicerDICOMSpectRecon.git at commit `d9d1864c61f23c0830359c31f39f297da2400b22`
- Context: Extensions Index catalog entry
- Panel: full (Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`), GPT-6.1 Terra (`openai/gpt-6.1-terra`), Gemini 4 Argon (`google/gemini-4-argon`))
- Reviewed 2026-12-04T19:57:03Z; cost $1.24
- Could not read the submission of claude (a garbled tool call), so its ratings and findings are missing; its answers when re-checking disagreements are still used.

## Overall

| Criterion | claude | gemini | gpt |
|---|---|---|---|
| safety | unknown | ok | blocking |
| environment | unknown | ok | unknown |
| packaging | unknown | ok | unknown |
| license | unknown | ok | unknown |
| soundness | unknown | ok | concern |
| utility | unknown | ok | minor |
| **overall** | minor issues | no concerns | needs fixes |

## What each reviewer says the extension does

- **claude**: The extension adds a DICOM-browser plugin that reconstructs SPECT from raw NM projections (OSEM, BSREM or FBP, using PyTomography). It supports CT attenuation correction, scatter correction, resolution recovery, motion correction, gated and multi-bed studies, and Bq/ml and SUV quantification. It also provides two helper modules, SPECT Calibration and SPECT Collimators, for nuclear-medicine users.
- **gemini**: DICOMSpectRecon provides SPECT tomographic reconstruction (OSEM, BSREM, and FBP via PyTomography) directly from raw NM projection series in 3D Slicer's DICOM browser, with interactive preview, CT attenuation correction, energy-window scatter correction, collimator resolution recovery, and patient motion correction. It also includes SPECTCalibration and SPECTCollimators modules for camera sensitivity calibration (Bq/ml and SUV quantification) and managing collimator parameters.
- **gpt**: DICOMSpectRecon reconstructs SPECT projection studies from Slicer's DICOM browser using PyTomography, with optional attenuation, scatter and motion correction. It provides camera calibration and collimator-library tools for users working with quantitative nuclear medicine images.

## Disagreements (start here)

### D1. Choosing a non-library JSON file can silently replace its contents
single; category safety; raised by gpt; outcome after cross-examination: **real, minor (3 of 3)**
- **gpt** (blocking, high confidence, quote verified) [`DICOMSpectRecon/DICOMSpectReconLib/quantification.py:193`](https://github.com/4burakfe/SlicerDICOMSpectRecon/blob/d9d1864c61f23c0830359c31f39f297da2400b22/DICOMSpectRecon/DICOMSpectReconLib/quantification.py#L193): The library picker accepts an existing JSON file without an overwrite confirmation. If the user selects an unrelated valid JSON object without a calibrations key, or a JSON list, it is treated as an empty library; saving a calibration then replaces that file with a new library via _writeLibrary. This destroys its original contents rather than rejecting the wrong file.
  ```
      if not path or not os.path.exists(path):
          return []
      with open(path, "r", encoding="utf-8") as f:
          data = json.load(f)
      records = data.get("calibrations", []) if isinstance(data, dict) else []
      return [r for r in records if isinstance(r, dict) and r.get("id")]
  ```
  Suggestion: Validate the existing file's format and schema before accepting or writing it, and refuse to replace an unrecognized file; provide an explicit separate create/overwrite flow.
- claude on re-check: **real: yes, minor**: quantification.py:191-198 loadLibrary returns [] for a JSON dict without 'calibrations' or for a list. chooseCalibrationLibrary (342-357) sets DontConfirmOverwrite, so an existing unrelated .json file can be picked. A later addCalibration/_writeLibrary (201-225) then replaces it. This is real, but the user explicitly chose the file in a save dialog filtered to *.json. Only a mistaken pick of another JSON file causes loss. It is a robustness bug, not a blocking safety issue. A fix would reject files lacking the library format marker.
- gpt on re-check: **real: yes, blocking**: DICOMSpectRecon/DICOMSpectReconLib/quantification.py:345-348 sets `dialog.setAcceptMode(qt.QFileDialog.AcceptSave)` and `dialog.setOption(qt.QFileDialog.DontConfirmOverwrite, True)`. Lines 195-198 load JSON and use `records = data.get("calibrations", []) if isinstance(data, dict) else []`; lines 222-224 append and write, and line 210 calls `os.replace(tempPath, path)`. SPECTCalibration.py:488-500 saves to the selected path. Selecting an unrelated JSON object without that key or a JSON list and saving a calibration silently destroys the original file. Reject existing files that are not valid libraries before writing.
- gemini on re-check: **real: yes, minor**: In DICOMSpectRecon/DICOMSpectReconLib/quantification.py:345-348, chooseCalibrationLibrary uses QFileDialog.AcceptSave with DontConfirmOverwrite=True so the user can select an existing library file or name a new one. In quantification.py:193-198, loadLibrary returns [] if the JSON is not a dict or lacks a "calibrations" key, and addCalibration (lines 222-224) calls _writeLibrary which replaces the file. However, this is an ordinary usability/validation edge case when a user explicitly selects a non-library JSON file in the "SPECT calibration library (JSON)" picker and then clicks "Save to library", not a blocking security/safety vulnerability.

### D2. Concurrent edits can silently discard shared calibration records
single; category safety; raised by gpt; outcome after cross-examination: **real, minor (3 of 3)**
- **gpt** (blocking, high confidence, quote verified) [`DICOMSpectRecon/DICOMSpectReconLib/quantification.py:220`](https://github.com/4burakfe/SlicerDICOMSpectRecon/blob/d9d1864c61f23c0830359c31f39f297da2400b22/DICOMSpectRecon/DICOMSpectReconLib/quantification.py#L220): For the advertised shared-drive library, two workstations can read the same old records, append independently, and each atomically replace the file; the last write silently discards the other calibration. Deletion uses the same unprotected read-modify-write pattern. Atomic replacement prevents partial JSON but not lost updates.
  ```
      record.setdefault("id", uuid.uuid4().hex)
      record.setdefault("created", toIso(datetime.datetime.now()))
      records = loadLibrary(path)
      records.append(record)
      _writeLibrary(path, records)
  ```
  Suggestion: Serialize read-modify-write operations with a shared-filesystem-compatible lock, or detect concurrent changes and require a retry instead of overwriting them.
- claude on re-check: **real: yes, minor**: quantification.py:217-230 addCalibration and deleteCalibration do an unlocked read-modify-write. The atomic os.replace prevents partial files but not lost updates. The docstring claims calibrations saved meanwhile are kept, but that only holds if the writes do not overlap in time. The window is tiny, and calibrations are saved rarely and by hand. This is a minor concurrency limitation, not blocking.
- gpt on re-check: **real: yes, blocking**: The shared-drive use is documented at README.md:82-85: `Calibrations are kept in a JSON library that can live on a shared drive.` In DICOMSpectRecon/DICOMSpectReconLib/quantification.py:222-224, `records = loadLibrary(path)` is followed by `records.append(record)` and `_writeLibrary(path, records)`, without a lock spanning the transaction; lines 208-210 replace the file. Two overlapping saves can therefore lose one workstation's record, and lines 228-230 apply the same pattern to deletion. This is concrete unintended destruction of saved user records, though it requires overlapping operations. Use cross-workstation locking or conflict detection.
- gemini on re-check: **real: yes, minor**: In DICOMSpectRecon/DICOMSpectReconLib/quantification.py:217-231, addCalibration and deleteCalibration perform an unlocked read-modify-write via loadLibrary(path) followed by _writeLibrary(path, records) (using tempfile.mkstemp and os.replace on lines 205-210). If two workstations write concurrently at the exact same instant to a shared file, one update can be lost. However, calibration phantom measurements are infrequent manual operations, and lack of cross-workstation file locking is an ordinary soundness/concurrency limitation rather than a blocking safety issue.

### D3. Changing several phantom inputs leaves the previous calibration saveable
single; category soundness; raised by gpt; outcome after cross-examination: **real, minor (3 of 3)**
- **gpt** (major, high confidence, quote verified) [`DICOMSpectRecon/SPECTCalibration.py:283`](https://github.com/4burakfe/SlicerDICOMSpectRecon/blob/d9d1864c61f23c0830359c31f39f297da2400b22/DICOMSpectRecon/SPECTCalibration.py#L283): The measured, residual and scan time edits, activity-unit selector, CT and segment selectors, and CT threshold and margin are used by onCompute but are not connected to _invalidate. After computing a calibration, changing one of these inputs leaves Save enabled and saves the old record, which can later scale quantitative images incorrectly.
  ```
          self.midFromDicom.connect("toggled(bool)", self.onMidSourceChanged)
          self.computeButton.connect("clicked()", self.onCompute)
          self.saveButton.connect("clicked()", self.onSave)
          for widget in (self.activitySpin, self.residualSpin, self.durationSpin, self.halfLifeSpin):
              widget.connect("valueChanged(double)", self._invalidate)
          for radio in (self.voiCtRadio, self.voiSegmentRadio, self.voiWholeRadio):
  ```
  Suggestion: Invalidate the computed record on every calculation input change, or recompute and validate against current inputs when saving.
- claude on re-check: **real: yes, minor**: SPECTCalibration.py:286-289 connects _invalidate only to the activity, residual, duration and half-life spins and to the VOI radios. The activity unit combo, measured and residual time edits, CT selector, threshold, margin and segment selector are not connected (lines 200-236). Changing them after Compute leaves Save enabled. The saved record still matches the displayed computed result, because onSave uses self.record from onCompute (488-505). So it is a stale-state UX bug rather than inconsistent data. Re-clicking Compute fixes it.
- gpt on re-check: **real: yes, major**: DICOMSpectRecon/SPECTCalibration.py:277-289 connects only the listed spin boxes and VOI radio buttons directly to `_invalidate`, alongside volume, isotope and mid-source handlers; it does not connect the time edits, activity-unit combo, CT/segment selectors, threshold or margin. Lines 414-416 clear `self.record` and disable Save only when invalidation runs. Lines 423-435 and 447-459 use the omitted controls during computation, while lines 484-500 retain and save the previously computed record. Changing an omitted input after computing can thus save a stale calibration and mis-scale subsequent quantitative images. This is an important correctness issue, but non-blocking under the admission policy.
- gemini on re-check: **real: yes, minor**: In DICOMSpectRecon/SPECTCalibration.py:286-289, only activitySpin, residualSpin, durationSpin, halfLifeSpin, and the VOI radio buttons are connected to self._invalidate. The widgets measuredTimeEdit, residualTimeEdit, midTimeEdit, activityUnitCombo, ctSelector, thresholdSpin, marginSpin, and segmentSelector are read in onCompute (lines 420-459), but changing them after computing a calibration does not call _invalidate() (lines 414-416), leaving self.saveButton enabled with the previously computed self.record.

### D4. Rating of safety
rating dispute; category safety; raised by claude, gemini, gpt; outcome after cross-examination: **settled by the findings: minor (blocking, ok)**
Ratings: claude unknown, gemini ok, gpt blocking
- claude on re-check: **real: yes, minor**: I inspected the library code and the calibration UI, not the whole repository. The only safety-relevant behaviors found were the unconfirmed overwrite of a chosen JSON file (D1) and the lost-update race (D2). Neither is a concrete path to serious harm. I saw no network access, code download or eval in the parts I read. I rate safety minor, not blocking.
- gpt on re-check: **rating blocking**: The inspected file-selection and library read/write paths in DICOMSpectRecon/DICOMSpectReconLib/quantification.py:191-230 and 342-357 establish concrete unintended data loss: `dialog.setOption(qt.QFileDialog.DontConfirmOverwrite, True)` and `os.replace(tempPath, path)` allow an unrelated valid JSON file to be replaced on save; concurrent shared-library edits can also lose records. I also searched extension code for network, process execution, deserialization and deletion APIs and examined the dependency installer in DICOMSpectRecon/DICOMSpectRecon.py:580-670; external dependency payloads and the exact checkout revision were not independently verified.
- gemini on re-check: **rating ok**: Checked DICOMSpectRecon.py, SPECTCalibration.py, SPECTCollimators.py, and DICOMSpectReconLib/quantification.py. There is no malicious behavior, unauthorized network transmission, unsafe deserialization, or command injection. Dependencies (PyTorch via PyTorchUtils and PyTomography with torch constrained) are installed only after user confirmation in DICOMSpectRecon.py:580-675. The file overwrite and race condition issues in D1 and D2 are minor usability/soundness behaviors, not safety threats.

### D5. Rating of soundness
rating dispute; category soundness; raised by claude, gemini, gpt; outcome after cross-examination: **settled: minor (concern, minor)**
Ratings: claude unknown, gemini ok, gpt concern
- claude on re-check: **real: yes, minor**: I confirmed ordinary soundness bugs: incomplete invalidation of the saved calibration (D3), the library file picker accepting unrelated JSON (D1), and the unlocked read-modify-write (D2). Errors are otherwise reported to the user in refreshTable, onCompute and onSave. These are minor issues, not a concern-level defect.
- gpt on re-check: **rating concern**: DICOMSpectRecon/SPECTCalibration.py:283-289 does not invalidate when several controls used by the computation change. Lines 484-486 say `self.record = record` and `self.saveButton.setEnabled(record is not None)`; lines 495-500 then save that cached record. A user can therefore save an out-of-date quantitative calibration. I inspected the calibration UI, computation and save paths and the shared-library implementation, not every reconstruction algorithm or runtime behavior.
- gemini on re-check: **rating minor**: The extension is well-structured and follows Slicer conventions closely. There are minor soundness issues such as D3 (some input widgets in SPECTCalibration.py:286-289 not connected to _invalidate() to disable the Save button when modified after computing) and D1/D2 (calibration library JSON format validation and unlocked read-modify-write in quantification.py:191-231), which warrant a 'minor' rating on soundness.


## Findings from some reviewers

### Document intended clinical use and validation status
minor; utility; raised by gpt
- **gpt** (minor, high confidence, quote verified) [`README.md:82`](https://github.com/4burakfe/SlicerDICOMSpectRecon/blob/d9d1864c61f23c0830359c31f39f297da2400b22/README.md#L82): The documentation describes quantitative outputs, but the inspected README does not state clinical-use limitations or provide validation results for the extension's reconstruction and calibration workflow. Users cannot tell from the documentation what degree of quantitative validation has been performed.
  ```
  - **Quantification (optional)**: with a calibration factor (cps/MBq) made in the **SPECT Calibration**
    module, the static image is converted to Bq/ml and optionally to SUV:
    `Bq/ml = acquisition counts / (T x CF) x 1e6 / voxel volume (ml)`, where T is the total view time.
    Calibrations are kept in a JSON library that can live on a shared drive.
  ```
  Suggestion: State the intended use and clinical limitations, and link to available phantom and clinical validation results.

### Weakly matched CT is automatically used for attenuation correction
minor; soundness; raised by gpt
- **gpt** (minor, high confidence, quote verified, other lines) [`DICOMSpectRecon/DICOMSpectReconLib/dialog.py:496`](https://github.com/4burakfe/SlicerDICOMSpectRecon/blob/d9d1864c61f23c0830359c31f39f297da2400b22/DICOMSpectRecon/DICOMSpectReconLib/dialog.py#L496): CT candidates can include a same-study CT without a matching frame of reference or an unrelated CT selected in the browser. When this is the best available candidate the dialog enables correction by default, despite the displayed alignment warning, so an initial reconstruction can use an unregistered attenuation map.
  ```
          else:
              if not self.acUserSet:
                  self.acCheckBox.setChecked(True)  # a CT is available, so correct by default
              text = f"{len(self.ctFiles)} CT slices, {self.ctMatchType}"
              if self.ctMatchType != "same frame of reference":
                  # Not registered by the scanner: attenuation correction may be misaligned
  ```
  Suggestion: Default attenuation correction off for weak matches until the user explicitly confirms the CT and its alignment.

### Developer-mode reload list omits collimators, motion, and motiondialog modules
info; soundness; raised by gemini
- **gemini** (info, high confidence, quote verified) [`DICOMSpectRecon/DICOMSpectRecon.py:567`](https://github.com/4burakfe/SlicerDICOMSpectRecon/blob/d9d1864c61f23c0830359c31f39f297da2400b22/DICOMSpectRecon/DICOMSpectRecon.py#L567): In developer mode, `_reloadLibInDeveloperMode()` reloads submodules of `DICOMSpectReconLib`, but omits `collimators`, `motion`, and `motiondialog`, which are part of `DICOMSpectReconLib` and imported by `dialog` and `reconstruction`. Developers editing those three modules with Developer Mode enabled will not have their changes picked up without restarting Slicer.
  ```
          for name in ("nmdata", "quantification", "reconstruction", "display", "dialog"):
              fullName = f"DICOMSpectReconLib.{name}"
              if fullName in sys.modules:
                  importlib.reload(sys.modules[fullName])
              else:
                  importlib.import_module(fullName)
  ```
  Suggestion: Add `"collimators"`, `"motion"`, and `"motiondialog"` in dependency order before `"dialog"` in the reload tuple.


## Reviewer summaries

### Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`): minor issues
I read the registration module, the two helper modules, the motion, display and collimator libraries, and the quantification library's file I/O. I also searched all module code for network, subprocess, eval, pickle and deletion calls. The only code execution outside Slicer's own APIs is a user-confirmed pip install of PyTomography. PyTorch is obtained only through PyTorchUtils, which is declared in `build_dependencies` and `EXTENSION_DEPENDS`. The MIT license is present. CMake installs every Python file the modules import. I found no data exfiltration, telemetry, or import-time installs. The remaining issues are minor: the PyTomography dependency tree is unchecked, the catalog entry tracks a moving branch, and there is no clinical-use disclaimer or automated tests. I did not read dialog.py, most of nmdata.py or most of reconstruction.py in full.
Not checked: dialog.py (about 150 KB), most of nmdata.py and most of reconstruction.py were not read in full; the pattern search over the whole module tree found no network, subprocess or eval use.; Remaining parts of quantification.py (lines 1-150 and 260-522).; PyTomography 4's actual dependency pins on PyPI.; The Testing/ scripts.; Whether the Extensions Index build can fetch the `main` branch; the catalog entry uses a branch, not a commit hash.
Questions for the author: Does PyTomography 4 pin or require specific versions of numpy, SimpleITK or pydicom that could conflict with Slicer's bundled versions?; Do you plan to pin a tag or commit instead of the `main` branch for catalog reproducibility?

### Gemini 4 Argon (`google/gemini-4-argon`): no concerns
DICOMSpectRecon is a well-engineered Nuclear Medicine extension for reconstructing raw NM SPECT projection data in Slicer using PyTomography, complete with CT attenuation correction, DEW/TEW scatter correction, PSF resolution recovery, motion correction, multi-bed stitching, and phantom-based Bq/ml and SUV calibration. It handles Slicer's Python environment carefully by relying on `PyTorchUtils` for PyTorch, prompting the user before installing `pytomography`, and constraining `torch` to prevent pip from replacing the installed build. Licensing (MIT), CMake packaging, safety, and soundness all meet Slicer Extensions Index requirements. 🟢 Recommend merge.
Not checked: Runtime execution in 3D Slicer with actual SPECT/CT DICOM datasets and GPU/CPU PyTorch builds; Contents of binary icon and screenshot files

### GPT-6.1 Terra (`openai/gpt-6.1-terra`): needs fixes
The extension has a documented workflow, a permissive license for its own code, and a PyTorch dependency consistent with its CMake declaration. However, calibration-library writes can destroy an unrelated JSON file selected by mistake and can lose concurrent edits on shared drives. Calibration inputs can also be changed without invalidating a computed result. Dependency metadata, third-party distribution terms, and the catalog revision could not be independently verified. 🔴 Do not merge yet: prevent unintended calibration-library data loss and complete the external dependency and revision checks.
Not checked: The supplied source commit and the current main branch target were not independently resolved against the remote repository; no prior catalog revision or PR checklist was available.; PyTomography's package metadata, transitive dependencies, license, and the distribution terms of its SIMIND-derived collimator data could not be inspected with the available repository tools.; No Slicer execution, build, automated tests, network access, or CI results were available; icon binaries were not inspected.; The large dialog, reconstruction, motion-dialog and DICOM helper files were inspected selectively and searched for sensitive APIs, not read exhaustively.
Questions for the author: Can you provide the PyTomography version's dependency metadata and distribution terms, including those for the collimator data?; Can you provide quantitative validation results and clarify whether the extension is intended for clinical decision-making?

