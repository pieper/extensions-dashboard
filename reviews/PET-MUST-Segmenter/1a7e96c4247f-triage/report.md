# AI review: PET-MUST-Segmenter

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/kyliekeijzer/Slicer-PET-MUST-segmenter.git at commit `1a7e96c4247fdb26df773c10d17c71662c6fab50`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-08T21:07:33Z; cost $0.09

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | concern | concern |
| environment | blocking | concern | concern |
| packaging | minor | ok | minor |
| license | concern | ok | ok |
| soundness | concern | ok | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | needs fixes | needs fixes |

## What each reviewer says the extension does

- **deepseek**: MUST-segmenter is a semi-automated PET segmentation module for 3D Slicer that delineates lesions with several SUV-based thresholding methods (fixed SUV, 41% SUVmax, liver/PERCIST/A50P/brain-based, majority voting) and exports MATV and PyRadiomics PET features to Excel. It targets nuclear-medicine researchers and clinicians working with 18F-FDG PET/CT lymphoma and lung-cancer studies.
- **flash-lite**: PET-MUST-Segmenter is a 3D Slicer extension for semi-automated PET image segmentation (Multiple SUV Thresholding) and feature extraction.
- **haiku**: MUST-segmenter is a 3D Slicer scripted module for semi-automated, multi-threshold SUV-based segmentation of PET lesions, with feature and MATV extraction to Excel. It is aimed at PET researchers and clinicians working with DICOM PET/CT data, and depends on SlicerRadiomics.

## Disagreements (start here)

### D1. Assumed patient weight and injected dose are used silently for SUV normalisation
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`MUSTsegmenter/MUSTsegmenter.py:1372`](https://github.com/kyliekeijzer/Slicer-PET-MUST-segmenter/blob/1a7e96c4247fdb26df773c10d17c71662c6fab50/MUSTsegmenter/MUSTsegmenter.py#L1372): If the DICOM header lacks weight/dose/timing, the SUV map is computed from hard-coded assumptions (75 kg, 420 MBq, 105 min) and every downstream threshold, MATV and radiomics feature is then quantitatively wrong. The `isEstimated` flag returned by computeSuvMap is discarded at line 484 (`suvMap, isEstimated = self.computeSuvMap(petImageFileList)`), so nothing warns the user; the only trace is a print to the Python console. For a tool whose output feeds clinical research measurements this is a silent wrong-result path.
  ```
        weight = 75000
        isEstimated = True
        decay = np.exp(-np.log(2) * (1.75 * 3600) / 6588)  # 90 min waiting time, 15 min preparation
        injectedDoseDecay = 420000000 * decay  # 420 MBq
  ```
  Suggestion: Surface isEstimated to the user (errorDisplay/confirm dialog) and refuse to continue, or clearly label the resulting segmentations/Excel output as estimated.

### D2. `except Error as e:` is an undefined name, so the SUV fallback path never executes
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`MUSTsegmenter/MUSTsegmenter.py:1368`](https://github.com/kyliekeijzer/Slicer-PET-MUST-segmenter/blob/1a7e96c4247fdb26df773c10d17c71662c6fab50/MUSTsegmenter/MUSTsegmenter.py#L1368): `Error` is never imported or defined in the file (no `from ... import Error`). When the try block at lines 1335-1367 fails (missing PatientWeight, RadiopharmaceuticalInformationSequence, AcquisitionTime, etc.), Python evaluates the except expression, raises NameError, and the intended estimation branch is dead code. The user gets an unhandled traceback and no segmentation instead of the documented fallback, and the whole performSegmentation call aborts after the wait cursor was set (line 470), leaving Slicer with an override cursor.
  ```
      except Error as e:
        print(e)
        # make estimation
        traceback.print_exc()
        weight = 75000
  ```
  Suggestion: Catch the concrete exceptions (AttributeError, KeyError, IndexError, ValueError, TypeError) or bare `except Exception as e:`, and reset the cursor in a finally block.
- **haiku** (major, high confidence, quote verified) [`MUSTsegmenter/MUSTsegmenter.py:1368`](https://github.com/kyliekeijzer/Slicer-PET-MUST-segmenter/blob/1a7e96c4247fdb26df773c10d17c71662c6fab50/MUSTsegmenter/MUSTsegmenter.py#L1368): The except clause refers to `Error`, which is not defined or imported in the module. If any exception is raised in the decay-calculation try block (for example a missing RadiopharmaceuticalInformationSequence or RadionuclideHalfLife tag), Python raises NameError while evaluating the except clause. The estimated-SUV fallback is never reached, and computeSuvMap fails, so segmentation aborts for that patient.
  ```
        except Error as e:
          print(e)
          # make estimation
          traceback.print_exc()
  ```
  Suggestion: Catch the intended exception type (for example AttributeError, ValueError, IndexError or KeyError), or use a bare Exception with a logged warning, and tell the user when the SUV estimate is used.

### D3. Rating of license
rating dispute; category license; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: ok (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku ok

### D4. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern


## Findings all reviewers agree on

### PyTorch installed with pip_install('torch') instead of the PyTorch extension / PyTorchUtils
blocking; environment; raised by deepseek, flash-lite, haiku
- **deepseek** (blocking, high confidence, quote verified, other lines) [`MUSTsegmenter/MUSTsegmenter.py:302`](https://github.com/kyliekeijzer/Slicer-PET-MUST-segmenter/blob/1a7e96c4247fdb26df773c10d17c71662c6fab50/MUSTsegmenter/MUSTsegmenter.py#L302): When torch is not already present, the module installs the full PyTorch wheel from PyPI into Slicer's shared Python environment. The index policy explicitly lists `pip_install("torch")` as a blocking environment change: it pulls a multi-GB CUDA/CPU wheel, can conflict with the Slicer PyTorch extension's managed install, and affects every other extension in that Slicer installation. torch is used only for a single Conv3d correlation in calculateSuvPeak (lines 891-906), so the dependency is also disproportionate.
  ```
      except ModuleNotFoundError:
        if slicer.util.confirmOkCancelDisplay("MUST-segmenter requires the 'PyTorch' Python package. "
                                              "Click OK to install it now."):
          slicer.util.pip_install('torch')
  ```
  Suggestion: Add PyTorch to build_dependencies/EXTENSION_DEPENDS and obtain torch through PyTorchUtils (slicer.util.pip_install only after PyTorchUtils' own confirmation), or replace the Conv3d call with numpy/scipy (e.g. scipy.ndimage or a simple sliding-window sum) and drop the torch dependency entirely.
- **flash-lite** (blocking, high confidence, quote verified, other lines) [`MUSTsegmenter/MUSTsegmenter.py:136`](https://github.com/kyliekeijzer/Slicer-PET-MUST-segmenter/blob/1a7e96c4247fdb26df773c10d17c71662c6fab50/MUSTsegmenter/MUSTsegmenter.py#L136): The extension installs PyTorch via direct pip install (`slicer.util.pip_install('torch')`) rather than using Slicer's PyTorchUtils extension and declaring PyTorchUtils as a build/runtime dependency. According to Slicer Extensions Index review policy, PyTorch must be installed through the Slicer PyTorch extension to prevent environment and binary conflicts.
  ```
      try:
        from torch.nn import Conv3d
        from torch import tensor
        self.Conv3d = Conv3d
        self.torchTensor = tensor
      except ModuleNotFoundError:
  ```
  Suggestion: Use PyTorchUtils (listing it in `build_dependencies` and `EXTENSION_DEPENDS`) to install PyTorch safely in Slicer.
- **haiku** (major, high confidence, quote verified) [`MUSTsegmenter/MUSTsegmenter.py:326`](https://github.com/kyliekeijzer/Slicer-PET-MUST-segmenter/blob/1a7e96c4247fdb26df773c10d17c71662c6fab50/MUSTsegmenter/MUSTsegmenter.py#L326): When the logic is constructed (widget setup, line 56), a missing torch triggers slicer.util.pip_install('torch'). This bypasses the Slicer PyTorch extension (PyTorchUtils), so the wrong build can land in Slicer's shared Python environment and affect other extensions. The index policy requires request-changes for this pattern. openpyxl and pandas are also installed at startup-time module use, which is similar.
  ```
        slicer.util.pip_install('torch')
            from torch.nn import Conv3d
            from torch import tensor
  ```
  Suggestion: Declare PyTorchUtils in build_dependencies/EXTENSION_DEPENDS and use its PyTorchUtilsLogic.installTorch flow. Keep the other installs behind explicit user confirmation, and install only when the module is actually used, not on every widget setup.


## Findings from some reviewers

### 68 MB sample-data archive and Thumbs.db committed to the source repository
minor; packaging; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`Sample Data/README.MD:3`](https://github.com/kyliekeijzer/Slicer-PET-MUST-segmenter/blob/1a7e96c4247fdb26df773c10d17c71662c6fab50/Sample Data/README.MD#L3): The repository ships a 68 MB 'Sample Data/Sample Data.zip' plus screenshots/Thumbs.db (225 KB). Large binary payloads in the source repository bloat every clone and the extension build/package; the SelfTest already downloads the archive on demand (line 1560), so the committed copy is redundant for users.
  ```
  This sample dataset ("Sample Data.zip") contains a PET/CT DICOM series and is retrieved from [The Cancer Imaging Archive (TCIA)](https://www.cancerimagingarchive.net/)
  ```
  Suggestion: Remove the committed archive (and Thumbs.db) and rely on the on-demand download, or host the sample data as a release asset.
- **haiku** (minor, medium confidence, quote verified) [`Sample Data/README.MD:3`](https://github.com/kyliekeijzer/Slicer-PET-MUST-segmenter/blob/1a7e96c4247fdb26df773c10d17c71662c6fab50/Sample Data/README.MD#L3): Sample Data/Sample Data.zip (68 MB) is stored in git. The extension's tests fetch the same file from GitHub at runtime, so the archive could be hosted or fetched on demand instead of living in the source tree and inflating clones.
  ```
  This sample dataset ("Sample Data.zip") contains a PET/CT DICOM series and is retrieved from [The Cancer Imaging Archive (TCIA)]
  ```
  Suggestion: Remove the archive from the repository and document the external download. Add the TCIA source licence terms for the dataset to the README.

### Bare except clauses hide failures and leave state inconsistent
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified, other lines) [`MUSTsegmenter/MUSTsegmenter.py:136`](https://github.com/kyliekeijzer/Slicer-PET-MUST-segmenter/blob/1a7e96c4247fdb26df773c10d17c71662c6fab50/MUSTsegmenter/MUSTsegmenter.py#L136): Several bare `except:` blocks (lines 138, 171, 182, 194, 434, 477, 599, 621, 869, 1061) swallow every error, including programming errors and KeyboardInterrupt. Here a failure to export the avoidance-region segmentation silently disables organ filtering, so the user believes avoidance regions were applied when they were not; similar silent skips occur in extractFeatures (lines 596-601, 619-623).
  ```
      try:
        organSegmentations = self.getArrayFromSegmentationNode(petVolume, organSegmentsNode)
      except:
        organSegmentations = None
  ```
  Suggestion: Catch specific exceptions and report unexpected ones with slicer.util.errorDisplay or by re-raising.

### Long voxel-wise segmentation runs on the GUI thread without progress reporting
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`MUSTsegmenter/MUSTsegmenter.py:470`](https://github.com/kyliekeijzer/Slicer-PET-MUST-segmenter/blob/1a7e96c4247fdb26df773c10d17c71662c6fab50/MUSTsegmenter/MUSTsegmenter.py#L470): performSegmentation, calulateMATV and extractFeatures run a pure-Python 6-connected flood fill per seed (seedGrowSegmentation, lines 1215-1244) plus PyRadiomics extraction directly in the button slot. On a whole-body PET volume with several seeds this blocks Slicer's event loop for a long time with only a wait cursor and no progress bar or cancel, so the application appears hung and the cursor override is not restored if any exception occurs.
  ```
      qt.QApplication.setOverrideCursor(qt.Qt.WaitCursor)
  
      petImageFileList = self.getPetFilesLists(petVolume, reversed)
  ```
  Suggestion: Run the work in a slicer.util.ProgressDialog / CLI-style worker with progress and cancellation, and restore the cursor in a finally block.
- **haiku** (minor, medium confidence, quote verified, other lines) [`MUSTsegmenter/MUSTsegmenter.py:470`](https://github.com/kyliekeijzer/Slicer-PET-MUST-segmenter/blob/1a7e96c4247fdb26df773c10d17c71662c6fab50/MUSTsegmenter/MUSTsegmenter.py#L470): performSegmentation, calulateMATV and extractFeatures do full-volume loops, seed growing and PyRadiomics calls synchronously in the Qt event loop. Large PET series can freeze Slicer for a long time, and only a wait cursor is shown.
  ```
        qt.QApplication.setOverrideCursor(qt.Qt.WaitCursor)
  
        petImageFileList = self.getPetFilesLists(petVolume, reversed)
  ```
  Suggestion: Show a progress dialog or use slicer.util.tryWithErrorDisplay / processEvents between lesions, and restore the cursor in a finally block so an exception does not leave the wait cursor set.

### Module fails to open with an unhandled AttributeError when SlicerRadiomics is not installed
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`MUSTsegmenter/MUSTsegmenter.py:332`](https://github.com/kyliekeijzer/Slicer-PET-MUST-segmenter/blob/1a7e96c4247fdb26df773c10d17c71662c6fab50/MUSTsegmenter/MUSTsegmenter.py#L332): checkRequirements is called from MUSTsegmenterLogic.__init__, which the widget calls in setup(). If the SlicerRadiomics extension is absent, `slicer.modules.slicerradiomics` raises AttributeError before the friendly errorDisplay at lines 337-339 can run, so the module widget fails to load instead of telling the user to install the dependency. Instantiating another module's widget representation as an install trigger is also an undocumented side effect on the shared environment.
  ```
      slicer.modules.slicerradiomics.widgetRepresentation()  # SlicerRadiomics installs additional python packages on widget instantiation
      try:
        from radiomics import featureextractor
        self.featureextractor = featureextractor
      except ModuleNotFoundError:
  ```
  Suggestion: Guard with `if not hasattr(slicer.modules, 'slicerradiomics')` and show the errorDisplay; do not instantiate another module's widget representation.

### No research-use / clinical disclaimer for a measurement tool
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`README.md:2`](https://github.com/kyliekeijzer/Slicer-PET-MUST-segmenter/blob/1a7e96c4247fdb26df773c10d17c71662c6fab50/README.md#L2): The module produces SUV thresholds, MATV and radiomics features that feed research and potentially clinical decisions, but neither README.md nor the module helpText/acknowledgementText (lines 23-29) states that the output is not validated for clinical use. Users have no explicit warning that results must be verified.
  ```
  ***MU***ltiple ***S***UV ***T***hresholding (MUST)-segmenter is a semi-automated PET image segmentation tool that enables delineation of 
  multiple lesions at once, and extracts the lesions' features.
  ```
  Suggestion: Add a short 'not for clinical use without validation' statement to README.md and the module helpText.

### Outputs are written into the DICOM series folder and one file is overwritten without a counter
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`MUSTsegmenter/MUSTsegmenter.py:565`](https://github.com/kyliekeijzer/Slicer-PET-MUST-segmenter/blob/1a7e96c4247fdb26df773c10d17c71662c6fab50/MUSTsegmenter/MUSTsegmenter.py#L565): savePath is derived from the DICOM storage location (getScanFilesPath, lines 1392-1403), i.e. Slicer's DICOM database directory or the drag-and-drop source folder, not a user-chosen output folder. calulateMATV writes MATV_patient_<id>.xlsx unconditionally, silently overwriting a previous run's results, while the other exporters (lines 611-616, 674-679, 791-797) add a counter. If the DICOM folder is read-only (common for shared/network databases) the write fails with an unhandled exception.
  ```
      volumeDf = self.pd.DataFrame(self.matvRows)
      savePath = "/".join(self.petSeriesPath.split('/')[:-1])
      volumeFilePath = f'{savePath}/MATV_patient_{self.patientID}.xlsx'
      volumeDf.to_excel(volumeFilePath, index=False)
  ```
  Suggestion: Let the user pick an output directory (or default to a writable folder), and use the same non-overwriting counter logic for the MATV file.
- **haiku** (minor, medium confidence, quote verified) [`MUSTsegmenter/MUSTsegmenter.py:566`](https://github.com/kyliekeijzer/Slicer-PET-MUST-segmenter/blob/1a7e96c4247fdb26df773c10d17c71662c6fab50/MUSTsegmenter/MUSTsegmenter.py#L566): savePath is the parent of the PET DICOM directory (for example lines 566-567 and 608-609). Results are written into the DICOM storage tree, not a user-chosen folder, and the module raises no warning about this. Files are not overwritten because of the counter, but the location may be surprising or read-only.
  ```
        savePath = "/".join(self.petSeriesPath.split('/')[:-1])
        volumeFilePath = f'{savePath}/MATV_patient_{self.patientID}.xlsx'
        volumeDf.to_excel(volumeFilePath, index=False)
  ```
  Suggestion: Let the user pick the output folder, or default to a clearly named results directory. Also handle write errors that occur in calulateMATV, unlike saveMetrics.

### Redistribution terms of the bundled TCIA sample data are not stated
minor; license; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`Sample Data/README.MD:21`](https://github.com/kyliekeijzer/Slicer-PET-MUST-segmenter/blob/1a7e96c4247fdb26df773c10d17c71662c6fab50/Sample Data/README.MD#L21): The extension code is Apache-2.0 (LICENSE), but the repository redistributes a patient PET/CT DICOM series taken from a TCIA collection without stating that collection's license. TCIA collections are commonly CC BY-NC (non-commercial) or otherwise restricted, which would limit redistribution of the bundled archive and require a note to users. I could not verify the collection's terms from this environment, so this is flagged as unclear permission rather than a confirmed conflict.
  ```
  Li, P., Wang, S., Li, T., Lu, J., HuangFu, Y., & Wang, D. (2020). *A Large-Scale CT and PET/CT Dataset for Lung Cancer Diagnosis* [Data set]. The Cancer Imaging Archive. https://doi.org/10.7937/TCIA.2020.NNC2-0461
  ```
  Suggestion: State the TCIA collection's license in Sample Data/README.MD (and in the extension description if non-commercial), or drop the bundled archive and link to the TCIA collection instead.
- **haiku** (minor, medium confidence, quote verified) [`Sample Data/README.MD:21`](https://github.com/kyliekeijzer/Slicer-PET-MUST-segmenter/blob/1a7e96c4247fdb26df773c10d17c71662c6fab50/Sample Data/README.MD#L21): The sample PET/CT data is from TCIA and is redistributed in the repository, but the README gives only a citation and no licence statement. The extension's own Apache-2.0 licence does not cover this third-party data, so users cannot tell whether redistribution is permitted.
  ```
  Li, P., Wang, S., Li, T., Lu, J., HuangFu, Y., & Wang, D. (2020). *A Large-Scale CT and PET/CT Dataset for Lung Cancer Diagnosis* [Data set]. The Cancer Imaging Archive.
  ```
  Suggestion: State the TCIA collection licence (for example CC BY 3.0) and confirm that redistribution of the derived sample is allowed.

### patientAge can remain unset, breaking brain-region thresholding
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`MUSTsegmenter/MUSTsegmenter.py:1324`](https://github.com/kyliekeijzer/Slicer-PET-MUST-segmenter/blob/1a7e96c4247fdb26df773c10d17c71662c6fab50/MUSTsegmenter/MUSTsegmenter.py#L1324): In this branch self.patientAge is assigned only when PatientBirthDate is empty; if the birth date exists but StudyDate/PatientBirthDate cannot be parsed, patientAge is never set. computeSeedSuvThresholds then evaluates `(self.patientAge - 20)` at line 1203 and raises AttributeError, aborting the brain-region segmentation after other segmentations were already created.
  ```
          except (ValueError, AttributeError):
            try:
              birth_date = dicomSeries.PatientBirthDate
              if not birth_date:
                print("Birthdate not available")
                self.patientAge = 50
  ```
  Suggestion: Initialise self.patientAge to a default before the try blocks and always assign a value in every branch.

### Parameter node is a stub and stores no module state
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`MUSTsegmenter/MUSTsegmenter.py:117`](https://github.com/kyliekeijzer/Slicer-PET-MUST-segmenter/blob/1a7e96c4247fdb26df773c10d17c71662c6fab50/MUSTsegmenter/MUSTsegmenter.py#L117): The parameter node is created and observed but never stores any of the many user choices (thresholds, VOI size, reversed, ROI filter, organ segmentation name), so settings are lost when the scene is closed or the module is re-entered. This is a Slicer convention gap rather than a defect that harms users.
  ```
      def updateGUIFromParameterNode(self, caller=None, event=None):
        if self._parameterNode is None:
          return
        self.ui.performSegmentationButton.enabled = True
  ```
  Suggestion: Persist the widget selections in the parameter node and restore them in updateGUIFromParameterNode.

### SelfTest downloads and extracts an archive from the moving master branch
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`MUSTsegmenter/MUSTsegmenter.py:1560`](https://github.com/kyliekeijzer/Slicer-PET-MUST-segmenter/blob/1a7e96c4247fdb26df773c10d17c71662c6fab50/MUSTsegmenter/MUSTsegmenter.py#L1560): The SelfTest fetches the sample archive from the repository's master branch (not a pinned revision) and calls zipFile.extractall on it. This only runs when a user explicitly starts the SelfTest, and the content is the project's own data, so it is not a data-exfiltration or code-execution path; it is noted because the payload is not pinned and extractall does not sanitise member paths.
  ```
      zipUrl = "https://github.com/kyliekeijzer/Slicer-PET-MUST-segmenter/raw/master/Sample%20Data/Sample%20Data.zip"
  ```
  Suggestion: Pin the download to a tagged revision and validate archive member paths before extraction.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
No malicious behavior, no telemetry, no eval/exec, Apache-2.0 code license, and the catalog entry/CMake wiring is consistent (EXTENSION_DEPENDS matches build_dependencies). However the module installs PyTorch with `slicer.util.pip_install('torch')` instead of the PyTorch extension/PyTorchUtils, which the index policy explicitly blocks. Soundness problems are also material: `except Error as e:` is a NameError so the SUV fallback never runs, the fallback's assumed weight/dose is never surfaced to the user, and outputs are written into the DICOM series folder. A 68 MB TCIA sample-data archive is committed and its redistribution terms are not stated. Needs fixes.
Not checked: Contents of 'Sample Data/Sample Data.zip' (68 MB binary, not readable with the available tools) - could not verify what DICOM data or metadata it contains.; MUSTsegmenter/Resources/UI/MUSTsegmenter.ui (21 KB) was not read, so widget names/behaviour referenced from the Python code were not cross-checked.; MUSTsegmenter/Testing/Python/ file contents were not read (its CMakeLists.txt has the unittest registration commented out).; Could not verify that commit 1a7e96c4247fdb26df773c10d17c71662c6fab50 exists or matches the current master branch, nor whether the extension builds on any platform (no network/build access).; Could not verify the TCIA collection's license terms for the bundled sample data, nor the licenses of the pip packages installed at runtime (openpyxl, pandas, torch).; Did not inspect the binary screenshots or Thumbs.db beyond their sizes.; Did not verify whether SlicerRadiomics' widgetRepresentation() installs packages without its own user confirmation.
Questions for the author: Can the torch dependency be removed (the Conv3d use is a single correlation) or obtained through the Slicer PyTorch extension / PyTorchUtils instead of pip_install('torch')?; What are the redistribution terms of the TCIA sample dataset bundled in 'Sample Data/Sample Data.zip', and can the archive be removed from the repository in favour of an on-demand download?; Should the module refuse to run, or clearly label its output, when SUV normalisation falls back to assumed weight/dose values?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): needs fixes
The PET-MUST-Segmenter extension is well-documented and provides a comprehensive PET segmentation and feature extraction tool with sample data and self-tests. However, it installs PyTorch via direct `pip_install('torch')` instead of using the required `PyTorchUtils` extension and dependency mechanism. This violates the Slicer Extensions Index policy.
Not checked: Large sample data zip file contents (68 MB)

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
Catalog entry and source reviewed at the provided commit (master, not pinned). The module code is straightforward: no network calls, subprocess, eval/exec or pickle were found, and data stays local apart from pip installs and an optional test-data download. Main problems: PyTorch is installed directly via pip_install('torch') at logic construction instead of through PyTorchUtils, and openpyxl/pandas/torch are installed on widget setup behind a confirmation dialog. There is also an undefined name `Error` in the PET decay-correction path that turns the intended fallback into a NameError. The entry is usable, but it needs fixes before it is accepted.
Not checked: The source at commit 1a7e96c4 was not independently resolved; the entry uses branch 'master', and I did not verify the revision.; Binary files (screenshots, icon, Thumbs.db, the 68 MB sample zip) were not inspected.; The Testing/Python CMake registration and the SelfTest were read but not executed; no Slicer runtime was available.; The Slicer/SlicerRadiomics APIs used (slicer.modules.slicerradiomics, ExportAllSegmentsToLabelmapNode) were not checked against the targeted Slicer version.; The UI file MUSTsegmenter.ui was not read, so widget name bindings were not verified.; No CI report was provided for this entry.

