# AI review: UHFMRTools

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/harellab/SlicerUHFMRTools at commit `983606e1007c4f41d24f67c735ef75431fd0a017`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-07T00:50:39Z; cost $0.03

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | ok | ok | ok |
| packaging | blocking | ok | blocking |
| license | unknown | ok | unknown |
| soundness | concern | ok | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: UHFMRTools is a 3D Slicer extension for post-acquisition processing of ultra-high-field MRI; its single module, BackgroundNoiseSuppression, removes MP2RAGE background ("salt-and-pepper") noise from UNI images using the corresponding INV1/INV2 magnitude images. It targets neuroimaging researchers working with 7T MP2RAGE data.
- **flash-lite**: UHFMRTools is a 3D Slicer extension that provides tools for processing ultra-high field (UHF) MRI images, specifically implementing MP2RAGE background noise suppression (denoising).
- **haiku**: UHFMRTools is a 3D Slicer scripted extension for post-acquisition processing of ultra-high-field MRI, currently offering an MP2RAGE background-noise suppression module. It is aimed at MRI researchers who use Slicer on UHF MP2RAGE data.

## Disagreements (start here)

### D1. add_subdirectory(Modules) has no Modules/CMakeLists.txt — extension cannot configure/build
partial; category packaging; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (blocking, high confidence, quote verified) [`BackgroundNoiseSuppression/CMakeLists.txt:33`](https://github.com/harellab/SlicerUHFMRTools/blob/983606e1007c4f41d24f67c735ef75431fd0a017/BackgroundNoiseSuppression/CMakeLists.txt#L33): This call is outside the if(BUILD_TESTING) block, so it always runs. The repository listing for BackgroundNoiseSuppression/Modules/ shows only __init__.py and mp2rage_contrasts.py; there is no CMakeLists.txt there. CMake aborts with 'The source directory .../BackgroundNoiseSuppression/Modules does not contain a CMakeLists.txt file', so the extension cannot be built from the catalog entry and no user can install it. (If the file exists but was invisible to my listing tool, this should be verified by a build.)
  ```
  add_subdirectory(Modules)
  ```
  Suggestion: Either add BackgroundNoiseSuppression/Modules/CMakeLists.txt that installs mp2rage_contrasts.py (e.g. slicerMacroBuildScriptedModule / MODULE_PYTHON_SCRIPTS-style install), or remove line 33 and keep the algorithm in the module file.
- **haiku** (blocking, high confidence, quote verified) [`BackgroundNoiseSuppression/CMakeLists.txt:33`](https://github.com/harellab/SlicerUHFMRTools/blob/983606e1007c4f41d24f67c735ef75431fd0a017/BackgroundNoiseSuppression/CMakeLists.txt#L33): The module CMake file unconditionally calls add_subdirectory(Modules). The Modules directory contains only __init__.py and mp2rage_contrasts.py, so CMake configuration will fail with a missing CMakeLists.txt error and the extension will not build. Also, mp2rage_contrasts.py is not installed by any CMake rule, so the import the code would need is not packaged either.
  ```
  add_subdirectory(Modules)
  ```
  Suggestion: Either remove the add_subdirectory(Modules) line, or add a Modules/CMakeLists.txt that installs __init__.py and mp2rage_contrasts.py via slicerMacroBuildScriptedModule (SCRIPTS or the module's Python sources). If the module is meant to import mp2rage_contrasts, install it and fix the import (see the commented-out line in BackgroundNoiseSuppression.py).

### D2. LICENSE.txt listed but could not be verified
severity dispute; category license; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (info, low confidence, quote no quote) [`LICENSE.txt`](https://github.com/harellab/SlicerUHFMRTools/blob/983606e1007c4f41d24f67c735ef75431fd0a017/LICENSE.txt): The file exists (1079 bytes, consistent with a short permissive license) but read_file reported it as binary, so I could not confirm that the terms permit redistribution of the extension. This is a review limitation, not a verified defect; the sample data it downloads lives in a separate repository whose license was also not inspected.
  Suggestion: Confirm the license text and that the SlicerDataRepository sample data is redistributable.
- **haiku** (major, low confidence, quote no quote) [`LICENSE.txt`](https://github.com/harellab/SlicerUHFMRTools/blob/983606e1007c4f41d24f67c735ef75431fd0a017/LICENSE.txt): The repository file index lists LICENSE.txt at the root, but the read and search tools could not open it, so I could not confirm the license terms that govern distribution of the extension. Permission to distribute must be confirmed by the reviewer or author before acceptance.
  Suggestion: Confirm LICENSE.txt is readable and contains a distribution-permitting license (e.g., MIT, BSD, Apache). Add a license header to the Python sources if desired.

### D3. Rating of packaging
rating dispute; category packaging; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: blocking (2 of 3)**
Ratings: deepseek blocking, flash-lite ok, haiku blocking

### D4. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern


## Findings from some reviewers

### Algorithm duplicated in the module file; intended Modules import is commented out and would not work
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`BackgroundNoiseSuppression/BackgroundNoiseSuppression.py:16`](https://github.com/harellab/SlicerUHFMRTools/blob/983606e1007c4f41d24f67c735ef75431fd0a017/BackgroundNoiseSuppression/BackgroundNoiseSuppression.py#L16): The whole mp2rage_contrasts.py content is copy-pasted at lines 379-466 of the module file, so two copies of the same numerical code must be kept in sync; a fix in one place silently leaves the other stale. The commented import also could not work as written because Modules/ is not installed by CMake (MODULE_PYTHON_SCRIPTS lists only BackgroundNoiseSuppression.py).
  ```
  #from Modules.mp2rage_contrasts import make_mp2rage_from_unsigned
  # TODO figure out module import
  ```
  Suggestion: Install Modules/mp2rage_contrasts.py via CMake and import it, or delete the duplicate file and keep one implementation.
- **haiku** (minor, high confidence, quote verified) [`BackgroundNoiseSuppression/BackgroundNoiseSuppression.py:16`](https://github.com/harellab/SlicerUHFMRTools/blob/983606e1007c4f41d24f67c735ef75431fd0a017/BackgroundNoiseSuppression/BackgroundNoiseSuppression.py#L16): The real import of make_mp2rage_from_unsigned is commented out with a TODO, so the module depends on the pasted duplicate at the bottom of the file. Any fix to mp2rage_contrasts.py will not reach the running module.
  ```
  #from Modules.mp2rage_contrasts import make_mp2rage_from_unsigned
  # TODO figure out module import
  ```
  Suggestion: Resolve the packaging of Modules/ (see the CMake finding) and restore the import, or document the chosen approach.

### Geometry consistency check uses a 1e-15 tolerance on IJK-to-RAS matrices
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`BackgroundNoiseSuppression/BackgroundNoiseSuppression.py:228`](https://github.com/harellab/SlicerUHFMRTools/blob/983606e1007c4f41d24f67c735ef75431fd0a017/BackgroundNoiseSuppression/BackgroundNoiseSuppression.py#L228): Volumes that are geometrically identical but whose matrices differ by ordinary floating-point round-off (e.g. spacing written as 0.6999999 vs 0.7 in different files, or a re-exported NRRD) will be rejected with 'IJK to RAS matrix ... does not match', blocking legitimate MP2RAGE series. A tolerance on the order of 1e-6 relative to voxel size is the usual practice.
  ```
  ERR_TOL = 1E-15
  ```
  Suggestion: Loosen ERR_TOL (e.g. 1e-6) or compare spacing/origin/direction with a tolerance scaled to voxel size.

### Module test has no assertions and passes regardless of output
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified, other lines) [`BackgroundNoiseSuppression/BackgroundNoiseSuppression.py:372`](https://github.com/harellab/SlicerUHFMRTools/blob/983606e1007c4f41d24f67c735ef75431fd0a017/BackgroundNoiseSuppression/BackgroundNoiseSuppression.py#L372): test_BackgroundNoiseSuppression1 only runs process() and never checks the result (no range, shape, or reference comparison), so a numerically wrong output still yields a green ctest. The commented-out invalid-input test (line 358-359) and the empty Testing/Python/CMakeLists.txt leave the alignment checks untested.
  ```
  logic.process(UNI_Img,INV1_Img,INV2_Img,outputVolume, 1000)
  ```
  Suggestion: Assert output shape/range and compare against a stored reference result; add a test for mismatched geometry.
- **haiku** (minor, high confidence, quote verified) [`BackgroundNoiseSuppression/BackgroundNoiseSuppression.py:377`](https://github.com/harellab/SlicerUHFMRTools/blob/983606e1007c4f41d24f67c735ef75431fd0a017/BackgroundNoiseSuppression/BackgroundNoiseSuppression.py#L377): The full contents of mp2rage_contrasts.py are pasted into BackgroundNoiseSuppression.py below the Test class, while the real import is commented out. Two copies can drift apart, and the pasted copy also means the module file is not a clean single source of truth. The duplicate also imports numpy a second time at module level.
  ```
  # TODO move back to a separate module
  
  """
  Generate and manipulate contrasts offline.
  """
  import numpy as np
  ```
  Suggestion: Remove the pasted block and resolve the module import (install mp2rage_contrasts.py alongside the module, then import it from the module's package path) so there is one implementation.

### None-check happens after GetName() calls, so invalid input raises AttributeError instead of the intended message
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`BackgroundNoiseSuppression/BackgroundNoiseSuppression.py:274`](https://github.com/harellab/SlicerUHFMRTools/blob/983606e1007c4f41d24f67c735ef75431fd0a017/BackgroundNoiseSuppression/BackgroundNoiseSuppression.py#L274): If a caller (e.g. scripted/batch use of the logic class) passes None, line 274 raises AttributeError before the friendly ValueError at line 279 is reached, so the user sees an opaque traceback instead of 'input or output argument volume is invalid'.
  ```
  logging.info(f'UNI_Image is {UNI_Image.GetName()}')
  ```
  Suggestion: Move the for-loop validity check above the logging.info calls.

### Output volume may be the same node as an input, silently overwriting the user's input data
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`BackgroundNoiseSuppression/BackgroundNoiseSuppression.py:300`](https://github.com/harellab/SlicerUHFMRTools/blob/983606e1007c4f41d24f67c735ef75431fd0a017/BackgroundNoiseSuppression/BackgroundNoiseSuppression.py#L300): The output selector allows any existing scalar volume node (noneEnabled false, addEnabled true in the .ui). Nothing prevents the user from choosing the loaded UNI/INV1/INV2 node as output; the module then replaces that node's voxel data in the scene with the filtered result, destroying the original acquisition data in the scene (and in any later save) without warning.
  ```
  slicer.util.updateVolumeFromArray(Output_Image, out_array.astype(np.short))
  ```
  Suggestion: Reject Output_Image equal to any input node, or warn/confirm before overwriting an existing node.

### Processing runs synchronously on the GUI thread with no progress reporting
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`BackgroundNoiseSuppression/BackgroundNoiseSuppression.py:197`](https://github.com/harellab/SlicerUHFMRTools/blob/983606e1007c4f41d24f67c735ef75431fd0a017/BackgroundNoiseSuppression/BackgroundNoiseSuppression.py#L197): onApplyButton calls logic.process directly; for full 7T MP2RAGE volumes (several float64 temporaries of the whole volume) Slicer's UI freezes with only a wait cursor and no progress or cancel, which looks like a hang to users.
  ```
  with slicer.util.tryWithErrorDisplay("Failed to compute results.", waitCursor=True):
  ```
  Suggestion: Run the computation via slicer.cli.runSync-style background processing or a qt.QTimer/thread with slicer.util.showStatusMessage progress, or at least report progress.
- **haiku** (minor, medium confidence, quote verified) [`BackgroundNoiseSuppression/BackgroundNoiseSuppression.py:200`](https://github.com/harellab/SlicerUHFMRTools/blob/983606e1007c4f41d24f67c735ef75431fd0a017/BackgroundNoiseSuppression/BackgroundNoiseSuppression.py#L200): The Strength argument is read from self.ui.DoubleSpinBox.value and not stored in BackgroundNoiseSuppressionParameterNode, so the suppression strength is not saved with the scene and is not in the parameter node as the Slicer convention expects. The docstring for the spin box also has a stray comment ('Default suppression strength = 1000') after the call.
  ```
  self.logic.process(self.ui.UNI_Image.currentNode(), self.ui.INV1_Image.currentNode(), self.ui.INV2_Image.currentNode(),
                                 self.ui.Output_Image.currentNode(), self.ui.DoubleSpinBox.value)
              # Default suppression strength = 1000
  ```
  Suggestion: Add a strength field to the parameter node and bind it in the .ui so it persists with the scene.

### Test does not assert any output and depends on network access
minor; soundness; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`BackgroundNoiseSuppression/BackgroundNoiseSuppression.py:370`](https://github.com/harellab/SlicerUHFMRTools/blob/983606e1007c4f41d24f67c735ef75431fd0a017/BackgroundNoiseSuppression/BackgroundNoiseSuppression.py#L370): test_BackgroundNoiseSuppression1 downloads three sample volumes from GitHub and calls process(), but makes no assertions about the result, so it would pass even if the output were wrong. The test also cannot run offline.
  ```
  outputVolume = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLScalarVolumeNode")
          outputVolume.SetName("Test_Output")
          logic.process(UNI_Img,INV1_Img,INV2_Img,outputVolume, 1000)
  ```
  Suggestion: Add assertions on output shape, value range, and a reference checksum. Consider a small synthetic-data test that runs offline.

### UNI is rescaled by its own data min/max, contradicting the documented [-0.5, 0.5] zero-point requirement
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`BackgroundNoiseSuppression/BackgroundNoiseSuppression.py:295`](https://github.com/harellab/SlicerUHFMRTools/blob/983606e1007c4f41d24f67c735ef75431fd0a017/BackgroundNoiseSuppression/BackgroundNoiseSuppression.py#L295): process() passes range_in=None, so rescale_array (lines 426-444) maps the observed min/max of the volume to [-0.5, 0.5]. The docstring of estimate_signed_inv1 states the UNI must be scaled to between -0.5 and 0.5 with a correct zero point; rescaling by the empirical min/max shifts the zero point whenever the true extremes are not hit exactly (typical for noisy data), which changes the sign estimate and hence the suppression result. rescale_array also divides by (range_in[1]-range_in[0]) without guarding a constant image (division by zero -> inf/nan).
  ```
  range_in = None,
  ```
  Suggestion: Use the known acquisition range [-0.5, 0.5] as range_in (or expose it as a parameter) and guard against a zero-width input range.

### Manual-install instructions reference a directory name that does not exist
info; utility; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`README.md:25`](https://github.com/harellab/SlicerUHFMRTools/blob/983606e1007c4f41d24f67c735ef75431fd0a017/README.md#L25): The repository directory is BackgroundNoiseSuppression, so users following the manual installation path will look for a non-existent folder. Documentation-only issue.
  ```
  3.	Copy the mp2rageBackgroundSuppression directory path into the Additional module paths and click ok
  ```
  Suggestion: Update the README to use BackgroundNoiseSuppression.
- **haiku** (info, high confidence, quote verified) [`README.md:25`](https://github.com/harellab/SlicerUHFMRTools/blob/983606e1007c4f41d24f67c735ef75431fd0a017/README.md#L25): The manual install section refers to the mp2rageBackgroundSuppression directory, but the module in the repo is BackgroundNoiseSuppression. Users following the instructions will point Slicer at a missing path.
  ```
  Copy the mp2rageBackgroundSuppression directory path into the Additional module paths and click ok
  ```
  Suggestion: Update the path name to BackgroundNoiseSuppression.

### ~2.3 MB of PNG assets committed (icon plus four doc screenshots)
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote no quote) [`doc/`](https://github.com/harellab/SlicerUHFMRTools/blob/983606e1007c4f41d24f67c735ef75431fd0a017/doc/): ExtensionIcon.png (494 KB) and four doc/*.png files (~1.8 MB total) are stored in the repository. This is acceptable for documentation but could be compressed; it does not affect loading.
  Suggestion: Optionally downscale/optimize the screenshots.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Small, readable extension with no network transmission of user data, no pip installs, and no global side effects; the algorithm is documented and cited. However the build is broken: BackgroundNoiseSuppression/CMakeLists.txt calls add_subdirectory(Modules) but the repository contains no Modules/CMakeLists.txt, so CMake configuration fails and the extension cannot be built from the catalog entry. Secondary issues: duplicated algorithm code, a None-check placed after GetName() calls, possible in-place overwrite of an input volume, an extremely tight geometry tolerance, and a test with no assertions. LICENSE.txt exists but could not be read with my tools, so distribution terms are unverified. Recommendation: 🔴 Do not merge yet (blocking packaging defect).
Not checked: LICENSE.txt contents (read_file reported it as binary; distribution terms unverified); The exact source revision: the catalog entry uses scm_revision 'trunk', so the commit 983606e1007c4f41d24f67c735ef75431fd0a017 named in the task could not be resolved or diffed against a previous review baseline; Whether BackgroundNoiseSuppression/Modules/CMakeLists.txt truly is absent (inferred from the repository file listing; no build was run); The sample-data repository https://github.com/harellab/SlicerDataRepository (license, file contents behind the SHA256 checksums); Binary assets: ExtensionIcon.png, Resources/Icons/BackgroundNoiseSuppression.png and the doc/*.png screenshots were not inspected; Repository history/maintenance activity and CI build results; Numerical correctness of the MP2RAGE background-suppression algorithm against reference implementations
Questions for the author: BackgroundNoiseSuppression/CMakeLists.txt line 33 calls add_subdirectory(Modules), but no Modules/CMakeLists.txt is present in the repository. Was that file omitted from the commit, and does the extension currently configure in the factory build?; Why is the UNI image rescaled using its own data min/max (range_in=None) rather than the documented [-0.5, 0.5] range with a fixed zero point?; Should the module prevent selecting one of the input volumes as the output volume, to avoid overwriting the loaded acquisition data in the scene?; What license is LICENSE.txt, and is the sample data in harellab/SlicerDataRepository redistributable under compatible terms?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
UHFMRTools is a well-structured 3D Slicer extension providing MP2RAGE background noise suppression for ultra-high field MRI. Inspection of the repository files, CMake setup, and Python source code confirms clean adherence to Slicer scripted module conventions, proper parameter node management, safe numpy/vtk usage, and correct catalog entry metadata. No security or packaging concerns were identified. 🟢 Recommend merge
Not checked: Full upstream package build testing (relying on automated CI index checks and repository files inspection)

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
The module code is short, has no network, install-time, or shell behaviour beyond sample-data downloads in the test, and processing logic is plausible. However, the module's CMakeLists.txt calls add_subdirectory(Modules) but the Modules folder has no CMakeLists.txt, which will likely break CMake configuration. The LICENSE.txt listed in the repo could not be read, so distribution terms are unverified. Several code-quality issues (duplicated code, a commented-out import, a single network-dependent test) are non-blocking. Overall this needs fixes before acceptance.
Not checked: LICENSE.txt contents (read failed; license terms unverified).; The .ui file beyond line 400 and the widget-to-node connections were not fully read.; No CMake configure or build was run; the CMake finding is from static reading of the listing and CMakeLists.txt.; Icon PNG and documentation images were not decoded.; The remote sample-data URLs and checksums were not fetched or verified.; Git revision 'trunk' and the commit 983606e were not resolved; the review is of the snapshot provided.; No Slicer runtime test was performed.

