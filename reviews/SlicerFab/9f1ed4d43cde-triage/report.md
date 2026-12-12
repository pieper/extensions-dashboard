# AI review: SlicerFab

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/SlicerFab/SlicerFab at commit `9f1ed4d43cde4b90d6b3a49ba8039b05c01cebc9`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-06T01:30:56Z; cost $0.02

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | ok | concern |
| environment | ok | ok | ok |
| packaging | minor | ok | minor |
| license | blocking | blocking | blocking |
| soundness | concern | ok | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | needs fixes | needs fixes |

## What each reviewer says the extension does

- **deepseek**: SlicerFab generates stacks of full-color bitmap slice images from a Slicer volume rendering, for bitmap-based multi-material 3D printing, plus an unfinished "Constructor" module for composing volumes. It targets researchers/clinicians who want to print anatomical models without segmentation.
- **flash-lite**: SlicerFab is a 3D Slicer extension providing tools for 3D object fabrication, specifically generating bitmap stacks from volume renderings for multimaterial 3D printing.
- **haiku**: SlicerFab provides a "BitmapGenerator" module that slices a Slicer volume rendering (through its ROI) into a stack of PNG images for bitmap-based multimaterial 3D printing. It is aimed at researchers with compatible printers who want to print volume renderings without segmentation.

## Disagreements (start here)

### D1. Missing License File
single; category license; raised by flash-lite; outcome after cross-examination: **not re-checked**
- **flash-lite** (blocking, high confidence, quote no quote) no file cited: The repository does not contain any license file (LICENSE, COPYING, etc.) or license statement in CMakeLists.txt or README.md. This prevents verifying distribution permissions for the extension and its bundled files (such as workflow DICOM images and notebooks).
  Suggestion: Add a standard open-source license file (e.g., MIT, Apache 2.0, or similar) to the repository root.

### D2. No license file or license statement anywhere in the repository
partial; category license; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (blocking, high confidence, quote no quote) no file cited: A case-insensitive search for 'licen[cs]e|copyright|GPL|BSD|Apache|MIT' over the whole repository matched only contributor names (CMakeLists.txt:9, BitmapGenerator.py:22) and unrelated words ('primitives', 'combinations'). The root listing contains CMakeLists.txt, README.md and three PNGs, with no LICENSE/COPYING file, and README.md has no license section. Without terms, neither the extension code nor the bundled DICOM/BMP data may be redistributed through the extension catalog.
- **haiku** (blocking, high confidence, quote no quote) no file cited: The extension and the bundled DICOM sample data (workflow/dcm/*.dcm) and printed outputs have no license file or license header in the repository. Without explicit terms, redistribution through the Extensions Index is not clearly permitted. The admission policy requires licensing terms that allow the intended distribution.
  Suggestion: Add a LICENSE file (any permissive or equivalent license) at the repository root, and state the license and source/permission for the included DICOM data in the README or a data README.

### D3. Error handler itself raises, so failures are silently swallowed
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote no quote) no file cited: In the except block, `e.message` does not exist on Python 3 exceptions, so the handler raises AttributeError and the traceback/log line is never produced. Combined with line 155 (`GetFirstNodeByClass` returns None when no volume-rendering display node exists), clicking Apply with no volume rendering produces no user-visible error at all; the user only sees the button reset.

### D4. Exception handler uses Python 2 attribute e.message
single; category soundness; raised by haiku; outcome after cross-examination: **not re-checked**
- **haiku** (major, high confidence, quote verified) [`BitmapGenerator/BitmapGenerator.py:159`](https://github.com/SlicerFab/SlicerFab/blob/9f1ed4d43cde4b90d6b3a49ba8039b05c01cebc9/BitmapGenerator/BitmapGenerator.py#L159): Slicer uses Python 3, where exceptions have no .message attribute. Any failure during generation therefore raises AttributeError inside the except block, hiding the original error from the user and the log. The handler is the only error report path for the Generate button.
  ```
  except Exception as e:
          logging.error("Error: {0}".format(e.message))
  ```
  Suggestion: Use str(e) (or repr(e)) and report the error to the user, for example with slicer.util.errorDisplay, instead of only logging it.

### D5. Possible patient data committed in workflow/dcm
single; category safety; raised by haiku; outcome after cross-examination: **not re-checked**
- **haiku** (major, low confidence, quote no quote) [`workflow/dcm/00371_2.16.840.1.113669.632.21.1942305818.2958364502.25743615642045781.dcm:1`](https://github.com/SlicerFab/SlicerFab/blob/9f1ed4d43cde4b90d6b3a49ba8039b05c01cebc9/workflow/dcm/00371_2.16.840.1.113669.632.21.1942305818.2958364502.25743615642045781.dcm#L1): The repository includes eleven DICOM files (about 530 KB each) under workflow/dcm. Clinical DICOM files often carry PatientName, PatientID, and dates in the header. I could not read the binary headers, so I cannot confirm whether they are de-identified. If they are not, distributing them through the index exposes personal health information.
  Suggestion: Verify the DICOM headers are de-identified (or remove them), and document the data source and consent. Keep large sample data out of the source repo or host it as downloadable sample data.

### D6. Ten clinical DICOM files committed with no provenance or de-identification statement
single; category safety; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote no quote) no file cited: workflow/dcm contains ten 530 KB DICOM files whose names embed a real DICOM UID root (2.16.840.1.113669...), and workflow/output/textFile.txt points at a personal 'D:/Dropbox/WYSS/...' path, indicating these came from a real clinical workflow. I could not read the binary headers, so I cannot confirm whether patient identifiers were removed; if they were not, PHI is published in a public GitHub repository.

### D7. Volume rendering and ROI state is not restored on error
single; category soundness; raised by haiku; outcome after cross-examination: **not re-checked**
- **haiku** (major, high confidence, quote verified) [`BitmapGenerator/BitmapGenerator.py:285`](https://github.com/SlicerFab/SlicerFab/blob/9f1ed4d43cde4b90d6b3a49ba8039b05c01cebc9/BitmapGenerator/BitmapGenerator.py#L285): generate() changes the user's volume property shading and the ROI (cropping, radius, visibility, XYZ) before the slice loop. Restoration happens only at the end of the function, with no try/finally. If windowToImage, the QImage conversion, or the file save raises mid-loop, the user's volume rendering stays with shading disabled and the ROI moved to a slab position. This is user-visible state corruption, not data loss.
  ```
  originalShade = volumeRenderingNode.GetVolumePropertyNode().GetVolumeProperty().GetShade()
      volumeRenderingNode.GetVolumePropertyNode().GetVolumeProperty().SetShade(False)
  ```
  Suggestion: Wrap the slice loop and the state changes in try/finally so ROI, shade, camera transform, and alpha/gradient settings are always restored.

### D8. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D9. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern


## Findings from some reviewers

### Constructor module is disabled in CMake but its broken code remains in the tree
minor; packaging; raised by deepseek
- **deepseek** (minor, high confidence, quote no quote) no file cited: CMakeLists.txt line 22 comments out `add_subdirectory(Constructor)`, so Constructor.py is never installed; it is also internally broken (ConstructorWidget.onApplyButton calls `logic.run(input, output, ...)` while `ConstructorLogic.run(self)` takes no arguments). Dead code that cannot be loaded is confusing but does not break the build.

### Dead hard-coded Windows path and unused variable
minor; soundness; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`BitmapGenerator/BitmapGenerator.py:358`](https://github.com/SlicerFab/SlicerFab/blob/9f1ed4d43cde4b90d6b3a49ba8039b05c01cebc9/BitmapGenerator/BitmapGenerator.py#L358): A hard-coded 'c:/tmp/test.png' is assigned but never used. The actual write uses filePath. This is harmless but confusing, and it indicates leftover debugging code.
  ```
  filename = "c:/tmp/test.png"
  ```
  Suggestion: Remove the unused variable.

### Dead, broken Constructor module tracked in the repository
minor; soundness; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`Constructor/Constructor.py:147`](https://github.com/SlicerFab/SlicerFab/blob/9f1ed4d43cde4b90d6b3a49ba8039b05c01cebc9/Constructor/Constructor.py#L147): Constructor is commented out in the root CMake file, so it is not built. Its code is still broken: run() takes no arguments while the widget calls logic.run(a, b, c, d), and onApplyButton is never reached through a real build. Leaving it in the tree confuses users and reviewers.
  ```
      def run(self):
        """
        Run the actual algorithm
        """
  ```
  Suggestion: Remove Constructor from the repository, or keep it in a separate development branch.

### Empty output folder writes slices to filesystem root
minor; soundness; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`BitmapGenerator/BitmapGenerator.py:156`](https://github.com/SlicerFab/SlicerFab/blob/9f1ed4d43cde4b90d6b3a49ba8039b05c01cebc9/BitmapGenerator/BitmapGenerator.py#L156): The default output path is not set (the line is commented out), and the README says '/tmp by default'. If the user clicks Generate without choosing a folder, filePattern becomes '/slice_%04d.png', which writes to the root of the filesystem (or fails on Windows). Files with the same names are silently overwritten.
  ```
  filePattern = self.dirPath.currentPath + '/slice_%04d.png' # underscore not dash - will need 2 serial names for both materials
  ```
  Suggestion: Validate that the output folder is set and exists before generating, show an error otherwise, and set a sensible default such as slicer.app.temporaryPath. Update the README to match.

### No real tests; test code is not built
minor; utility; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`BitmapGenerator/Testing/Python/CMakeLists.txt:2`](https://github.com/SlicerFab/SlicerFab/blob/9f1ed4d43cde4b90d6b3a49ba8039b05c01cebc9/BitmapGenerator/Testing/Python/CMakeLists.txt#L2): The Testing/Python CMake files contain only commented-out lines, so no test runs in CI. The in-module test downloads MRHead from the network via SampleData, which is not offline-safe.
  ```
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Enable a unit test that exercises the slicing logic on a small synthetic volume without network access.

### Notebook workflow is Python 2 code with missing imports and hard-coded paths
minor; utility; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`workflow/150209_bmpWorkflow.ipynb:170`](https://github.com/SlicerFab/SlicerFab/blob/9f1ed4d43cde4b90d6b3a49ba8039b05c01cebc9/workflow/150209_bmpWorkflow.ipynb#L170): workflow/150209_bmpWorkflow.ipynb uses a Python 2 print statement, calls scipy.ndimage.zoom with only 'import scipy as sp' present, and uses 'D:/Dropbox/...' paths. It cannot be run as-is, and it exposes a personal machine path (also in workflow/output/textFile.txt). The module does not implement this workflow, so users may be confused.
  ```
  myArrayResized = scipy.ndimage.zoom(myArray, (myYRatio,myXRatio), order=3) # 0 for nearest, 1 for bilinear, 2 for cubic
  ```
  Suggestion: Port the workflow to Python 3 with explicit imports and relative paths, or document it as an archived experiment. Remove personal paths.

### Output folder is not validated; empty path writes to filesystem root
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote no quote) no file cited: `filePattern = self.dirPath.currentPath + '/slice_%04d.png'` is built without checking that the folder exists or is writable; with an empty ctkPathLineEdit the pattern becomes '/slice_0000.png'. `imagePixmap.save(filePath)` at line 368 ignores its boolean result, so a failed write is reported as success ('Generated to %s').

### Scene state is not restored if generation fails mid-way
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote no quote) no file cited: Shade, ROI radius/center/visibility, camera user transform, alpha bit planes and gradient background are modified before the render loop and restored only after it (lines 374-387). Any exception inside the loop (e.g. a failed pixmap save) leaves the user's volume rendering ROI cropped to a 1 mm slab, shading off, and the extra 3D widget visible.

### Several megabytes of binary data committed instead of downloaded on demand
minor; packaging; raised by deepseek
- **deepseek** (minor, high confidence, quote no quote) no file cited: workflow/dcm (~5.3 MB of DICOM), workflow/output/Material1+Material2 (20 BMPs, ~1 MB) and slices.png (1.09 MB) are committed to the source repository. They are not needed to build or run the module and inflate every clone and extension package.

### Source pinned to unpinned branch 'master'
minor; packaging; raised by haiku; **quote not found in source**
- **haiku** (minor, high confidence, quote quote not found) no file cited: scm_revision is 'master', so the index builds whatever commit is on the branch at build time. The reviewed source is not reproducible, and a later change could alter what gets distributed without review. The policy allows branch references but notes the approval covers only the source actually reviewed.
  ```
  "scm_revision": "master",
  ```
  Suggestion: Pin scm_revision to a reviewed commit hash.

### Stale code and no license/clinical-use statement in the documentation
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote no quote) no file cited: README.md gives a short usage list and cites the paper, but the bundled workflow notebook is Python 2 (`print "slice " + str (myCounter) ...`) and the module has no license or intended-use statement; users cannot tell under what terms the tool may be used or redistributed.

### Unused six import at module import time
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote no quote) no file cited: `from six.moves.urllib.request import urlretrieve` is never used in the file, yet it executes when the module is imported. If the Slicer Python environment does not provide `six`, the whole module fails to load for a dependency it does not need.

### cmake_minimum_required(VERSION 2.8.9) is below what modern CMake accepts
minor; packaging; raised by deepseek
- **deepseek** (minor, medium confidence, quote no quote) no file cited: CMake 4.x removed compatibility with versions below 3.5 and errors out on this line, so the extension cannot be configured with a newer CMake than the one currently used by the Slicer superbuild.

### Binary sample outputs committed to the source repository
info; packaging; raised by haiku
- **haiku** (info, medium confidence, quote verified) [`workflow/output/textFile.txt:6`](https://github.com/SlicerFab/SlicerFab/blob/9f1ed4d43cde4b90d6b3a49ba8039b05c01cebc9/workflow/output/textFile.txt#L6): The repository contains generated BMP outputs (workflow/output/Material1 and Material2) and PDF/DICOM binaries. These add to clone size and are not needed by the extension.
  ```
  Material1 = D:/Dropbox/WYSS/5_bmp-software/09_FullWorkflow/output/Material1/Material1_xxxx.bmp
  ```
  Suggestion: Move large sample data out of the repository or provide a download link.

### Dead debug variable and hacky module-level attribute assignment
info; soundness; raised by deepseek
- **deepseek** (info, high confidence, quote no quote) no file cited: `filename = "c:/tmp/test.png"` (line 358) is assigned and never used, and lines 390-392 attach threeDWidget/threeDViewNode/volumeRenderingNode onto `slicer.modules.BitmapGeneratorWidget` 'for debugging convenience', which mutates the module object from the logic class.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Reviewed the catalog entry, CMake files, both Python modules, README, and the bundled workflow notebook. No malicious behavior, no network transmission of user data, no package installation, no global side effects at import. The blocking problem is licensing: the repository contains no LICENSE/COPYING file and no license statement anywhere, so distribution permission is not established. Secondary issues: 10 clinical DICOM files (~5.3 MB) of unverifiable provenance committed to the repo, an error handler that itself raises (`e.message`), scene state not restored on exception, no output-folder validation, and a disabled/dead Constructor module. Recommendation: 🔴 Do not merge yet (missing distribution terms).
Not checked: Could not read the binary DICOM files under workflow/dcm, so patient-identifier removal could not be verified.; Could not read the binary PNG/BMP assets or workflow/workflow.pdf.; Could not resolve the source revision: the catalog entry pins the moving branch 'master', not commit 9f1ed4d43cde4b90d6b3a49ba8039b05c01cebc9, and no network access was available to confirm the commit or the repository's current contents.; Could not run the build or the module tests, so runtime behavior (including the e.message failure path) is inferred from reading the code.; Could not check GitHub repository metadata (topics, releases, issue activity) for maintenance assessment.
Questions for the author: Which license governs SlicerFab? Please add a LICENSE file at the repository root covering both the Python code and the bundled workflow data.; Were the DICOM files under workflow/dcm de-identified before being committed? If not, please remove them and replace them with synthetic or fully anonymized data.; Is the Constructor module intended to be shipped? If not, consider removing it; if yes, it needs to be re-enabled in CMakeLists.txt and its run() signature fixed.; Should the catalog entry pin a commit instead of the 'master' branch so that the reviewed source is reproducible?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): needs fixes
SlicerFab is a well-structured 3D Slicer extension containing modules for generating printable bitmap slices from volume renderings. Packaging, soundness, safety, and environment handling all conform to Slicer standards. However, the repository lacks any license file or licensing terms, which blocks approval until distribution permissions are established.
Not checked: Execution of CTest and GUI tests in a running 3D Slicer instance.
Questions for the author: What license is intended for SlicerFab?

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
The active module (BitmapGenerator) is a small, readable scripted module with no network access, no package installs, and no import-time side effects. The main blockers are the absence of any license file in the repository, which leaves distribution permission unestablished, and a committed workflow folder that includes DICOM files I could not inspect for patient data. Soundness issues: the module mutates the user's volume-rendering/ROI state without try/finally, an error handler uses the Python 2-only `e.message`, and an empty output folder writes to the filesystem root. The Constructor module is not built and is dead code. Tracked at tier 3 against an unpinned `master` branch.
Not checked: Binary files (DICOM, PNG, PDF, BMP) were not decoded; PHI in the DICOM headers could not be verified.; The live repository at scm_url and the revision 'master' were not fetched; the review is based only on the submitted file listing and contents.; No Slicer build, load, or test was run; the Slicer API usage (e.g., slicer.qMRMLThreeDWidget, vtkMRMLViewNode) was assessed from code reading only.; No license file was found in the listing; a LICENSE in an unlisted location could not be ruled out, though the full file list shows none.; The module's behavior on the targeted Slicer version was not verified against Slicer documentation.

