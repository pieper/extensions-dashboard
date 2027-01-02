# AI review: GelDosimetryAnalysis

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/SlicerRt/GelDosimetryAnalysis.git at commit `d0b50997f97b8daed340a10e9af7b01be0f43b94`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2027-01-02T09:04:30Z; cost $0.05

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | minor |
| environment | ok | ok | ok |
| packaging | ok | ok | minor |
| license | concern | ok | blocking |
| soundness | minor | ok | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: GelDosimetryAnalysis is a Slicer slicelet for 3D gel-based radiation dosimetry: it loads CT/dose/CBCT and optical-CT gel volumes, registers them, builds a calibration curve from PDD and a calibration gel, applies the calibration polynomial, and runs a gamma dose comparison with line profiles. Its users are medical-physics/research staff commissioning and validating radiotherapy deliveries.
- **flash-lite**: GelDosimetryAnalysis is a 3D Slicer extension acting as a slicelet for 3D gel-based radiation dosimetry analysis, enabling registration, calibration, dose comparison, and line profile analysis.
- **haiku**: GelDosimetryAnalysis is a SlicerRT-based slicelet that guides radiotherapy physicists and researchers through 3D gel dosimetry: registering planning CT, CBCT and measured optical-CT data, calibrating optical attenuation against PDD data, fitting a polynomial, and comparing doses. It also ships a hidden C++ module (GelDosimetryAnalysisAlgo) that applies the polynomial to volumes.

## Automatic checks (no AI; no vote removes these)

- **check**: Downloads over plain HTTP (slicer.kitware.com), [`GelDosimetryAnalysis/GelDosimetryAnalysis.py:2235`](https://github.com/SlicerRt/GelDosimetryAnalysis/blob/d0b50997f97b8daed340a10e9af7b01be0f43b94/GelDosimetryAnalysis/GelDosimetryAnalysis.py#L2235): `self.dicomZipFileUrl = 'http://slicer.kitware.com/midas3/download/item/300651/GelDosimetryTestData.zip'`

## Disagreements (start here)

### D1. No license file or license terms found for distribution
single; category license; raised by haiku; outcome after cross-examination: **not re-checked**
- **haiku** (blocking, medium confidence, quote no quote) no file cited: The repository file listing and the module listing show no LICENSE or COPYING file, and a search of GelDosimetryAnalysis/ for license, copyright, GPL, BSD, or MIT returned no matches. Without explicit terms, the index cannot confirm that redistribution of the extension is permitted, which admission requires.
  Suggestion: Add a LICENSE file to the source repository, with terms the authors agree to (for example BSD or MIT, matching SlicerRT). If one exists elsewhere, point to it in the PR.

### D2. No license terms for the Python sources and no LICENSE file in the repository
single; category license; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote verified) [`GelDosimetryAnalysisAlgo/qSlicerGelDosimetryAnalysisAlgoModule.cxx:5`](https://github.com/SlicerRt/GelDosimetryAnalysis/blob/d0b50997f97b8daed340a10e9af7b01be0f43b94/GelDosimetryAnalysisAlgo/qSlicerGelDosimetryAnalysisAlgoModule.cxx#L5): Only the C++/header files carry a license reference, and the referenced COPYRIGHT.txt is not in the repository. The Python implementation that users actually run (GelDosimetryAnalysis.py, GelDosimetryAnalysisLogic.py, LineProfileLogic.py, ~190 kB) has no copyright or license statement at all, and a repository-wide search for 'license'/'copyright' finds nothing in them. Distribution permission for the majority of the extension is therefore not stated, which the index's distribution-permission requirement does not allow.
  ```
    Copyright (c) Kitware Inc.
  
    See COPYRIGHT.txt
    or http://www.slicer.org/copyright/copyright.txt for details.
  ```
  Suggestion: Add a LICENSE (or COPYRIGHT.txt) file at the repository root and a short license header to the three Python files, stating terms that permit redistribution (e.g. the Slicer/BSD-3-Clause terms already referenced by the C++ files).

### D3. Rating of license
rating dispute; category license; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (concern, ok, blocking)**
Ratings: deepseek concern, flash-lite ok, haiku blocking

### D4. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: minor (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern


## Findings from some reviewers

### Export of calibration CSV crashes when no polynomial was fitted (dead hasattr guard)
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`GelDosimetryAnalysis/GelDosimetryAnalysisLogic/GelDosimetryAnalysisLogic.py:504`](https://github.com/SlicerRt/GelDosimetryAnalysis/blob/d0b50997f97b8daed340a10e9af7b01be0f43b94/GelDosimetryAnalysis/GelDosimetryAnalysisLogic/GelDosimetryAnalysisLogic.py#L504): The attribute is unconditionally created in __init__ (line 34: 'self.calibrationPolynomialCoefficients = None'), so hasattr is always True and the friendly early return never runs. A user who presses export before fitting reaches len(self.calibrationPolynomialCoefficients) on None (line 514) and gets a TypeError instead of the intended message.
  ```
      if not hasattr(self, 'calibrationPolynomialCoefficients'):
        message += 'Calibration polynomial has not been fitted to the curve yet!\nClick Fit polynomial in step 4/B to do the fitting.\n'
        return message
  ```
  Suggestion: Test 'if self.calibrationPolynomialCoefficients is None:' instead of hasattr.

### GUI-blocking CLI polling loops; busy cursor not restored on failure
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`GelDosimetryAnalysis/GelDosimetryAnalysisLogic/GelDosimetryAnalysisLogic.py:77`](https://github.com/SlicerRt/GelDosimetryAnalysis/blob/d0b50997f97b8daed340a10e9af7b01be0f43b94/GelDosimetryAnalysis/GelDosimetryAnalysisLogic/GelDosimetryAnalysisLogic.py#L77): Registration and fiducial jobs (also lines 116-121 and 156-161) are run by polling the CLI node in a loop on the GUI thread with delayDisplay, so long registrations freeze the slicelet; worse, the restoreOverrideCursor at line 82 sits inside the try block, so when the surrounding 'except Exception' (line 89) fires the whole application is left with a busy cursor until restart. A failed CLI (status 'CompletedWithErrors') is also not distinguished from success.
  ```
        waitCount = 0
        while cliBrainsFitRigidNode.GetStatusString() != 'Completed' and waitCount < 200:
          self.delayDisplay( "Register PlanCT to CBCT using rigid registration... %d" % waitCount )
          waitCount += 1
        self.delayDisplay("Register PlanCT to CBCT using rigid registration finished")
        qt.QApplication.restoreOverrideCursor()
  ```
  Suggestion: Use a vtkObservationMixin observer on the CLI node / qSlicerCLIProgressBar, check the final status, and restore the cursor in a finally block.
- **haiku** (minor, medium confidence, quote verified) [`GelDosimetryAnalysis/GelDosimetryAnalysisLogic/GelDosimetryAnalysisLogic.py:78`](https://github.com/SlicerRt/GelDosimetryAnalysis/blob/d0b50997f97b8daed340a10e9af7b01be0f43b94/GelDosimetryAnalysis/GelDosimetryAnalysisLogic/GelDosimetryAnalysisLogic.py#L78): The loop gives up after 200 checks and continues even if registration has not completed, so a stale or missing transform may be used. The outer except (lines 89-91) prints a traceback and returns None, and the cursor override is not restored on that path. These are correctness and usability problems, not safety problems.
  ```
  while cliBrainsFitRigidNode.GetStatusString() != 'Completed' and waitCount < 200:
            self.delayDisplay( "Register PlanCT to CBCT using rigid registration... %d" % waitCount )
  ```
  Suggestion: Wait on the CLI node's completion state with a timeout that reports an error to the user, and restore the override cursor in a finally block.

### LineProfileLogic uses logging without importing it
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`GelDosimetryAnalysis/GelDosimetryAnalysisLogic/LineProfileLogic.py:61`](https://github.com/SlicerRt/GelDosimetryAnalysis/blob/d0b50997f97b8daed340a10e9af7b01be0f43b94/GelDosimetryAnalysis/GelDosimetryAnalysisLogic/LineProfileLogic.py#L61): LineProfileLogic only imports math and __main__ symbols (lines 1-2), so this branch raises NameError whenever the profile ruler has a non-linear parent transform, aborting the line-profile computation at onRulerModified/update instead of reporting the unsupported case. Line 90 uses print for the analogous volume case, which is inconsistent but harmless.
  ```
          logging.warning("Cannot handle non-linear transforms - ignoring transform of the input ruler")
  ```
  Suggestion: Add 'import logging' at the top of LineProfileLogic.py and use logging.warning consistently.
- **haiku** (minor, high confidence, quote verified) [`GelDosimetryAnalysis/GelDosimetryAnalysisLogic/LineProfileLogic.py:61`](https://github.com/SlicerRt/GelDosimetryAnalysis/blob/d0b50997f97b8daed340a10e9af7b01be0f43b94/GelDosimetryAnalysis/GelDosimetryAnalysisLogic/LineProfileLogic.py#L61): The file imports only `from __main__ import vtk, qt, ctk, slicer` (line 1) and `math` (line 2). When a ruler has a non-linear parent transform, this line raises NameError and interrupts the line-profile update. This looks like a careless omission.
  ```
  logging.warning("Cannot handle non-linear transforms - ignoring transform of the input ruler")
  ```
  Suggestion: Add `import logging` at the top of LineProfileLogic.py.

### No README/tutorial or clinical-use disclaimer in the repository
minor; utility; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`CMakeLists.txt:13`](https://github.com/SlicerRt/GelDosimetryAnalysis/blob/d0b50997f97b8daed340a10e9af7b01be0f43b94/CMakeLists.txt#L13): Documentation consists of two short workflow text files and pointers to the Slicer wiki; there is no README, no sample-data description usable offline, and no statement that this radiotherapy dosimetry tool is for research/QA use and not a clinical device. The self-test (which would serve as a usage example) requires a network download to run.
  ```
  set(EXTENSION_HOMEPAGE "https://www.slicer.org/slicerWiki/index.php/Documentation/Nightly/Modules/GelDosimetry")
  ```
  Suggestion: Add a README with the workflow, the source/provenance of the PDD and gel data used, and a research-use disclaimer.

### No clinical-use or research-only disclaimer
minor; utility; raised by haiku
- **haiku** (minor, medium confidence, quote no quote) no file cited: The module produces dose calibration and comparison results used in radiotherapy commissioning. I found no statement that it is for research use only or is not validated for treatment decisions, so users could treat its output as clinically validated.
  Suggestion: Add a research-use disclaimer to the module help text and the extension description.

### Test data downloaded over plain HTTP without integrity check
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`GelDosimetryAnalysis/GelDosimetryAnalysis.py:2235`](https://github.com/SlicerRt/GelDosimetryAnalysis/blob/d0b50997f97b8daed340a10e9af7b01be0f43b94/GelDosimetryAnalysis/GelDosimetryAnalysis.py#L2235): The URL is consumed at lines 2267-2270 by DICOMUtils.LoadDICOMFilesToDatabase, i.e. the zip is fetched, extracted and imported into a temporary DICOM database. Because the transfer is unencrypted and nothing verifies a checksum, an on-path attacker could substitute different DICOM content that the test then loads; the effect is limited to the test path (no user images or identifiers are sent anywhere and no code from the archive is executed). This looks like a legacy Kitware midas3 URL rather than intent.
  ```
  self.dicomZipFileUrl = 'http://slicer.kitware.com/midas3/download/item/300651/GelDosimetryTestData.zip'
  ```
  Suggestion: Use the https:// variant of the URL (midas3 supports HTTPS) or verify a SHA256 of the archive before extraction.
- **haiku** (minor, high confidence, quote verified) [`GelDosimetryAnalysis/GelDosimetryAnalysis.py:2235`](https://github.com/SlicerRt/GelDosimetryAnalysis/blob/d0b50997f97b8daed340a10e9af7b01be0f43b94/GelDosimetryAnalysis/GelDosimetryAnalysis.py#L2235): The download is unencrypted and could be altered in transit. It runs only in the self-test (TestSection_01_LoadDicomData), not during normal use, and the payload is DICOM data rather than code. This looks like an outdated URL, not deliberate behavior.
  ```
  self.dicomZipFileUrl = 'http://slicer.kitware.com/midas3/download/item/300651/GelDosimetryTestData.zip'
  ```
  Suggestion: Switch to https:// and verify the zip's hash before loading.

### Catalog tracks a moving branch rather than a reviewed commit
info; packaging; raised by haiku; **quote not found in source**
- **haiku** (info, high confidence, quote file not found) [`GelDosimetryAnalysis.json`](https://github.com/SlicerRt/GelDosimetryAnalysis/blob/d0b50997f97b8daed340a10e9af7b01be0f43b94/GelDosimetryAnalysis.json): The build follows whatever master points to, so the reviewed source (commit d0b50997) may not match what is built later. Branch references are allowed by the index, so this is not a blocker.
  ```
  "scm_revision": "master",
  ```
  Suggestion: Pin scm_revision to a reviewed commit or release tag.

### std::vector used without #include <vector>
info; packaging; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`GelDosimetryAnalysisAlgo/Logic/vtkApplyPolynomialFunctionOnVolume.cxx:77`](https://github.com/SlicerRt/GelDosimetryAnalysis/blob/d0b50997f97b8daed340a10e9af7b01be0f43b94/GelDosimetryAnalysisAlgo/Logic/vtkApplyPolynomialFunctionOnVolume.cxx#L77): The file includes only vtkObjectFactory/vtkSmartPointer/vtkImageData; it currently compiles only because a VTK header pulls in <vector> transitively. This is build fragility, not a functional defect.
  ```
    std::vector<double> coefficients;
    coefficients.resize(self->GetPolynomialCoefficients()->GetNumberOfTuples());
  ```
  Suggestion: Add '#include <vector>' (and <cmath> for pow) to vtkApplyPolynomialFunctionOnVolume.cxx.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
A mature, self-contained radiotherapy-QA slicelet: no telemetry, no pip installs, no environment or sys.path changes, only a PyTorch-free Python + VTK/C++ stack, and all four Python files are installed by CMake. Soundness is typical of older SlicerRT code (GUI-blocking CLI polling loops, a cursor not restored on exception, a couple of dangling-logic bugs). The one mechanically flagged item is a plain-HTTP test-data download, used only by the self-test, with no user data leaving the machine. The substantive gap is distribution permission: no LICENSE file and no license statement in any of the Python sources that make up the extension. Add license terms; other items are non-blocking.
Not checked: GelDosimetryAnalysis/GelDosimetryAnalysis.py lines ~900-1960 (gamma comparison, calibration handlers, layout switching) were not read in full; findings there may be missed.; The exact source revision could not be verified: the catalog entry selects the moving branch 'master' rather than the commit d0b50997f97b8daed340a10e9af7b01be0f43b94, so what I reviewed is the state of the files provided here, not a pinned commit.; Binary assets (GelDosimetryAnalysis_DataFlow.png, GelDosimetry_Logo*.png, Resources/Icons/GelDosimetryAnalysis.png, qSlicerGelDosimetryAnalysisAlgoModuleWidget.ui) were not opened; the 3 MB GelDosimetry_Logo.xcf is a GIMP source file mentioned in the scan hints and is not present among the read file; Licensing/provenance of the remote test data (GelDosimetryTestData.zip containing DICOM and VFF files) and of the PDD reference data could not be checked.; No build or runtime test was possible; the behaviour of SlicerRT modules (DoseComparison, VffFileReader) that this extension calls was taken from the calls alone.; Only the catalog entry shown in the prompt was available; I could not verify CI status or a successful packaged build for this revision.
Questions for the author: Can you add a LICENSE file at the repository root and license/copyright headers to the three Python files (GelDosimetryAnalysis.py, GelDosimetryAnalysisLogic.py, LineProfileLogic.py)?; Can the test data URL be switched to https (or the archive pinned by checksum), and what are the source and terms of the DICOM/VFF test data?; Could the CLI registration calls use the standard observation/progress mechanism so the GUI does not block and the busy cursor is always restored?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
GelDosimetryAnalysis is a well-structured 3D Slicer extension providing a specialized slicelet for radiation gel dosimetry analysis. Inspection of CMake configuration files, C++ modules, and Python logic/UI modules reveals adherence to Slicer best practices, proper memory management, clean module architecture, and no safety or environment concerns. 🟢 Recommend merge
Not checked: Dynamic runtime behavior inside 3D Slicer application and full dataset execution

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I found no malicious or concealed behavior, no data transmission, and no package installs or global environment changes in the code I read. The main blocker is distribution: I found no LICENSE or COPYING file in the repository listing or in the module files, so redistribution terms are unconfirmed. Other issues are an HTTP self-test data URL, a missing `import logging` in LineProfileLogic.py, swallowed registration errors, and no research-use disclaimer. I read only part of the 2540-line main module, so coverage is partial.
Not checked: Most of GelDosimetryAnalysis/GelDosimetryAnalysis.py (I read only lines 1-60 and 2200-2290 of 2540), including the slicelet UI, registration and calibration wiring, and any other file I/O.; The source repository itself. I could not resolve scm_revision 'master' or confirm that commit d0b50997 exists.; Whether a LICENSE file exists in the full repository but was omitted from the listings.; The icon and the Qt .ui files (Resources/Icons, Resources/UI), which were not opened.; GelDosimetry_Logo.xcf (3 MB), which the tools cannot read and which the text scan flagged as large.; Whether the C++ Algo module and the Python module build and load against the targeted Slicer version. No build was run.; Whether the external test-data URL is still live and whether its contents match the expected DICOM set.
Questions for the author: Where is the license for this extension stated? Please add a LICENSE file if none exists.; Should scm_revision be pinned to a reviewed commit or release tag rather than 'master'?; Can the self-test data URL be switched to HTTPS, or can its hash be verified?; Is this module intended for clinical use? If not, please add a research-use disclaimer.

