# AI review: FilmDosimetryAnalysis

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/SlicerRt/FilmDosimetryAnalysis.git at commit `ba07fd4d99f4284f77609e184ac17179d6a85aa4`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2027-01-02T09:03:28Z; cost $0.03

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | ok |
| environment | minor | ok | ok |
| packaging | minor | ok | minor |
| license | blocking | ok | blocking |
| soundness | concern | ok | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: FilmDosimetryAnalysis is a 3D Slicer slicelet for 2D film-based radiotherapy dosimetry: it calibrates radiochromic film scans against known doses, applies the calibration to an experimental film, registers the film to a plan dose slice, and computes gamma dose comparison and line profiles. It targets medical-physics users commissioning and verifying radiotherapy treatments.
- **flash-lite**: FilmDosimetryAnalysis is a 3D Slicer extension containing a slicelet (Film Dosimetry Analysis) used as a 2D dosimetry tool in commissioning new radiation techniques and validating radiation treatment accuracy via visual and numerical comparison of planned versus delivered dose.
- **haiku**: FilmDosimetryAnalysis is a Slicer scripted module (a slicelet) for 2D film dosimetry: it calibrates optical density to dose from flood-field and calibration-film images, registers the film to a plan dose slice with BRAINSFit, computes gamma comparisons, and draws line profiles. It is aimed at medical physicists doing radiotherapy commissioning and QA, and depends on SlicerRT.

## Disagreements (start here)

### D1. No license or terms anywhere in the repository
partial; category license; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (blocking, high confidence, quote verified) [`README.md:1`](https://github.com/SlicerRt/FilmDosimetryAnalysis/blob/ba07fd4d99f4284f77609e184ac17179d6a85aa4/README.md#L1): The repository listing has no LICENSE/COPYING file, README.md has no license section, and the Python and CMake files carry no license header (FilmDosimetryAnalysis.py:1-13, FilmDosimetryAnalysisLogic.py:1-13, LineProfileLogic.py:1-7, CMakeLists.txt:1-31). Without terms, neither the extension nor the bundled logo/flowchart images may be redistributed through the extension catalog, which is one of the three admission requirements.
  ```
  # FilmDosimetryAnalysis
  3D Slicer extension containing a slicelet called Film Dosimetry Analysis. It is a 2D dosimetry tool used in commissioning new radiation techniques and to validate the accuracy of radiation treatment by enabling visual comparison of the planned dose to the delivered dose
  
  Documentation is available on [this page](https://www.slicer.org/wiki/Documentation/Nightly/Modules/FilmDosimetry) of the 3D Slicer user documentation.
  ```
  Suggestion: Add a LICENSE file (any OSI-approved or otherwise permissive license is acceptable) and reference it from README.md and the module acknowledgementText.
- **haiku** (blocking, medium confidence, quote verified) [`README.md:1`](https://github.com/SlicerRt/FilmDosimetryAnalysis/blob/ba07fd4d99f4284f77609e184ac17179d6a85aa4/README.md#L1): The repository root listing has no LICENSE/COPYING file, and neither README.md nor CMakeLists.txt states terms. Without explicit terms, the index cannot confirm that redistribution of the extension is permitted, which the admission policy requires.
  ```
  # FilmDosimetryAnalysis
  3D Slicer extension containing a slicelet called Film Dosimetry Analysis.
  ```
  Suggestion: Add a LICENSE file (any OSI-style license is acceptable) to the source repository and state the license in README.md.

### D2. Registration loop gives up after ~2 s and applies the transform anyway
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`FilmDosimetryAnalysis/FilmDosimetryAnalysisLogic/FilmDosimetryAnalysisLogic.py:841`](https://github.com/SlicerRt/FilmDosimetryAnalysis/blob/ba07fd4d99f4284f77609e184ac17179d6a85aa4/FilmDosimetryAnalysis/FilmDosimetryAnalysisLogic/FilmDosimetryAnalysisLogic.py#L841): delayDisplay defaults to a very short delay, so the loop exits after roughly two seconds whether or not BRAINSFit finished. The code then logs the status and immediately attaches the (possibly still identity/partial) output transform to the calibrated film (line 851) and continues to gamma comparison. The user gets a gamma result computed from an unregistered film without any error, which is exactly the kind of silent wrong answer that matters for a dosimetry tool.
  ```
      cliBrainsFitRigidNode = slicer.cli.run(slicer.modules.brainsfit, None, parametersRigid)
      waitCount = 0
      while cliBrainsFitRigidNode.GetStatusString() != 'Completed' and waitCount < 20:
        self.delayDisplay( "Register experimental film to dose using rigid registration... %d" % waitCount )
        waitCount += 1
  ```
  Suggestion: Use slicer.cli.runSync or observe the CLI node's StatusModifiedEvent, and abort with a user-visible error if the status is not Completed.
- **haiku** (minor, medium confidence, quote verified) [`FilmDosimetryAnalysis/FilmDosimetryAnalysisLogic/FilmDosimetryAnalysisLogic.py:841`](https://github.com/SlicerRt/FilmDosimetryAnalysis/blob/ba07fd4d99f4284f77609e184ac17179d6a85aa4/FilmDosimetryAnalysis/FilmDosimetryAnalysisLogic/FilmDosimetryAnalysisLogic.py#L841): The loop runs at most 20 iterations of delayDisplay (which is a fixed-duration pause), so if BRAINSFit takes longer, the code reads the transform before registration has finished. The result is a silently wrong alignment, with only a status log line.
  ```
  cliBrainsFitRigidNode = slicer.cli.run(slicer.modules.brainsfit, None, parametersRigid)
        waitCount = 0
        while cliBrainsFitRigidNode.GetStatusString() != 'Completed' and waitCount < 20:
          self.delayDisplay( "Register experimental film to dose using rigid registration... %d" % waitCount )
  ```
  Suggestion: Wait on the CLI node's completion, for example via a ModifiedEvent observer or slicer.cli.runSync, and report failure to the user.

### D3. Uses removed vtkMRMLAnnotationROINode API (Annotations module)
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote verified) [`FilmDosimetryAnalysis/FilmDosimetryAnalysisLogic/FilmDosimetryAnalysisLogic.py:523`](https://github.com/SlicerRt/FilmDosimetryAnalysis/blob/ba07fd4d99f4284f77609e184ac17179d6a85aa4/FilmDosimetryAnalysis/FilmDosimetryAnalysisLogic/FilmDosimetryAnalysisLogic.py#L523): The Annotations module and its vtkMRMLAnnotation* node classes were removed from Slicer in 5.0 (replaced by Markups). On a current Slicer this raises AttributeError inside cropPlanDoseVolumeToSlice, so step 4 (registration) and therefore steps 5 and T1 cannot run at all. The module also still declares "Annotations" in parent.dependencies (FilmDosimetryAnalysis.py:1933). I could not run Slicer to confirm the exact version, so this is based on the known Slicer 5.x API removal.
  ```
      roiNode = slicer.vtkMRMLAnnotationROINode()
      roiNode.SetName("CropPlanDoseVolumeROI")
      slicer.mrmlScene.AddNode(roiNode)
  ```
  Suggestion: Replace the annotation ROI with vtkMRMLMarkupsROINode (and the ruler with vtkMRMLMarkupsLineNode), and update parent.dependencies accordingly.

### D4. logging used without import in LineProfileLogic.py
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (minor, high confidence, quote verified) [`FilmDosimetryAnalysis/FilmDosimetryAnalysisLogic/LineProfileLogic.py:58`](https://github.com/SlicerRt/FilmDosimetryAnalysis/blob/ba07fd4d99f4284f77609e184ac17179d6a85aa4/FilmDosimetryAnalysis/FilmDosimetryAnalysisLogic/LineProfileLogic.py#L58): LineProfileLogic.py imports only math and the __main__ names (lines 1-2); `logging` is never imported, so this branch raises NameError instead of warning whenever the ruler is under a non-linear transform, aborting the line-profile update.
  ```
        if rulerTransformNode.IsTransformToWorldLinear():
          rulerToRAS.DeepCopy(rulerTransformNode.GetMatrixTransformToParent())
        else:
          logging.warning("Cannot handle non-linear transforms - ignoring transform of the input ruler")
  ```
  Suggestion: Add `import logging` at the top of LineProfileLogic.py.
- **haiku** (major, high confidence, quote verified) [`FilmDosimetryAnalysis/FilmDosimetryAnalysisLogic/LineProfileLogic.py:61`](https://github.com/SlicerRt/FilmDosimetryAnalysis/blob/ba07fd4d99f4284f77609e184ac17179d6a85aa4/FilmDosimetryAnalysis/FilmDosimetryAnalysisLogic/LineProfileLogic.py#L61): The file's imports are `from __main__ import vtk, qt, ctk, slicer` and `import math` (lines 1-2); `logging` is never imported. The non-linear-transform branch therefore raises NameError in computeRulerLength, which is called from the GUI handler onCreateLineProfileButton, so the line-profile feature fails exactly where it should warn.
  ```
  logging.warning("Cannot handle non-linear transforms - ignoring transform of the input ruler")
  ```
  Suggestion: Add `import logging` at the top of LineProfileLogic.py.

### D5. Rating of license
rating dispute; category license; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: blocking (2 of 3)**
Ratings: deepseek blocking, flash-lite ok, haiku blocking

### D6. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern


## Findings from some reviewers

### Calibration file opened with write access and parsed without error handling
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`FilmDosimetryAnalysis/FilmDosimetryAnalysisLogic/FilmDosimetryAnalysisLogic.py:375`](https://github.com/SlicerRt/FilmDosimetryAnalysis/blob/ba07fd4d99f4284f77609e184ac17179d6a85aa4/FilmDosimetryAnalysis/FilmDosimetryAnalysisLogic/FilmDosimetryAnalysisLogic.py#L375): The file is opened read-write, so loading a calibration file from a read-only location fails with an unhandled PermissionError. The subsequent float() conversions (lines 385-388) are also unguarded, so a malformed file raises ValueError instead of the intended 'Invalid calibration coefficients file!' message.
  ```
    def loadCalibrationFunctionFromFile(self, filePath):
      file = open(filePath, 'r+')
      lines = file.readlines()
      if len(lines) != 6:
  ```
  Suggestion: Open with 'r', wrap the parse in try/except and report errors via qt.QMessageBox.
- **haiku** (info, medium confidence, quote verified) [`FilmDosimetryAnalysis/FilmDosimetryAnalysisLogic/FilmDosimetryAnalysisLogic.py:376`](https://github.com/SlicerRt/FilmDosimetryAnalysis/blob/ba07fd4d99f4284f77609e184ac17179d6a85aa4/FilmDosimetryAnalysis/FilmDosimetryAnalysisLogic/FilmDosimetryAnalysisLogic.py#L376): The file opens in 'r+' (a write-capable mode it does not need) and returns early without closing it on the invalid-file path. Line 339 also divides by a measured mean with no zero check. These are robustness issues, not safety issues.
  ```
  file = open(filePath, 'r+')
        lines = file.readlines()
        if len(lines) != 6:
  ```
  Suggestion: Open with 'r' inside a `with` block, and guard the division against zero.

### Developer self-test uses hardcoded local paths and loads data
minor; soundness; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`FilmDosimetryAnalysis/FilmDosimetryAnalysis.py:1853`](https://github.com/SlicerRt/FilmDosimetryAnalysis/blob/ba07fd4d99f4284f77609e184ac17179d6a85aa4/FilmDosimetryAnalysis/FilmDosimetryAnalysis.py#L1853): The only end-to-end exercise of the workflow depends on a private dataset on the author's D: drive, so it cannot serve as a regression test or as sample data for new users.
  ```
      calibrationBatchMrmlSceneFilePath = "d:/data/RT_Dosimetry/20160624_FilmDosimetry_TestDataset/Batch/20161108_153010_CalibrationBatchScene.mrml"
      experimentalFilmFilePath = 'd:/data/RT_Dosimetry/20160624_FilmDosimetry_TestDataset/20160624_FSRTFilms/experiment.png'
      experimentalFilmSpacing = 0.426
      planDoseVolumeFilePath = "d:/data/RT_Dosimetry/20160624_FilmDosimetry_TestDataset/RD.PYPHANTOMTEST_.dcm"
  ```
  Suggestion: Publish a small anonymized test dataset (or generate synthetic data) and point the self-test at it.
- **haiku** (minor, high confidence, quote verified) [`FilmDosimetryAnalysis/FilmDosimetryAnalysis.py:1853`](https://github.com/SlicerRt/FilmDosimetryAnalysis/blob/ba07fd4d99f4284f77609e184ac17179d6a85aa4/FilmDosimetryAnalysis/FilmDosimetryAnalysis.py#L1853): The self-test is hidden unless developerMode is set, and it is the only test. It cannot run on any other machine, so it provides no regression coverage for users.
  ```
  calibrationBatchMrmlSceneFilePath = "d:/data/RT_Dosimetry/20160624_FilmDosimetry_TestDataset/Batch/20161108_153010_CalibrationBatchScene.mrml"
        experimentalFilmFilePath = 'd:/data/RT_Dosimetry/20160624_FilmDosimetry_TestDataset/20160624_FSRTFilms/experiment.png'
  ```
  Suggestion: Replace it with a unittest that uses bundled or downloadable small sample data, and register it with slicer_add_python_unittest (the Testing CMake file is currently commented out).

### Flip action dereferences a possibly missing transform node
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`FilmDosimetryAnalysis/FilmDosimetryAnalysisLogic/FilmDosimetryAnalysisLogic.py:777`](https://github.com/SlicerRt/FilmDosimetryAnalysis/blob/ba07fd4d99f4284f77609e184ac17179d6a85aa4/FilmDosimetryAnalysis/FilmDosimetryAnalysisLogic/FilmDosimetryAnalysisLogic.py#L777): Unlike rotateCalibratedExperimentalFilm (lines 754-756), the flip path has no None check on experimentalFilmScanSetupAligmentTransformNode, so pressing Flip before step 4 initialization raises AttributeError from a GUI callback.
  ```
    def flipCalibratedExperimentalFilm(self, horizontal):
      experimentalFilmScanSetupAligmentTransform = self.experimentalFilmScanSetupAligmentTransformNode.GetTransformToParent()
      experimentalFilmScanSetupAligmentTransform.PostMultiply()
  ```
  Suggestion: Add the same guard used in rotateCalibratedExperimentalFilm.

### Global attributes written onto the slicer module
minor; environment; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`FilmDosimetryAnalysis/FilmDosimetryAnalysis.py:1951`](https://github.com/SlicerRt/FilmDosimetryAnalysis/blob/ba07fd4d99f4284f77609e184ac17179d6a85aa4/FilmDosimetryAnalysis/FilmDosimetryAnalysis.py#L1951): `slicer.test` is a generic name set on the shared slicer module namespace whenever the module widget is created, and `slicer.filmDosimetrySliceletInstance` (line 1978) is set/cleared on slicelet open/close. These are process-wide side effects visible to every other module and to the Python console; `slicer.test` in particular can collide with other code.
  ```
      def setup(self):
        ScriptedLoadableModuleWidget.setup(self)
        slicer.test = self
  ```
  Suggestion: Keep the reference on the widget/slicelet object (or a module-private name) instead of assigning generic attributes on `slicer`.

### Large binary assets committed to the source repository
minor; packaging; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`CMakeLists.txt:17`](https://github.com/SlicerRt/FilmDosimetryAnalysis/blob/ba07fd4d99f4284f77609e184ac17179d6a85aa4/CMakeLists.txt#L17): The repository commits FilmDosimetry_Logo.png (370 KB), FilmDosimetryFlowchart.png (260 KB) and, per the scan hint, an 8 MB GIMP source FilmDosimetry_Logo.xcf, none of which are needed at build or run time (the icon actually installed is the 1 KB Resources/Icons/FilmDosimetryAnalysis.png). This bloats every clone and the extension package.
  ```
  set(EXTENSION_ICONURL "https://www.slicer.org/slicerWiki/images/1/16/FilmDosimetry_Logo_128x128.png")
  set(EXTENSION_SCREENSHOTURLS "https://www.slicer.org/slicerWiki/images/8/8c/FilmDosimetry_1.0_Gamma.png https://www.slicer.org/slicerWiki/images/7/72/FilmDosimetry_1.0_Registration.png https://www.slicer.org/slicerWiki/images/4/4c/FilmDosimetry_1.0_CalibrationFunction.png https://www.slicer.org/slicerWiki/images/d/d8/FilmDosimetry_1.0_CalibrationBatch.png")
  ```
  Suggestion: Remove the .xcf source and the unused large PNGs, or move them to the wiki/documentation repository.
- **haiku** (info, high confidence, quote verified) [`CMakeLists.txt:19`](https://github.com/SlicerRt/FilmDosimetryAnalysis/blob/ba07fd4d99f4284f77609e184ac17179d6a85aa4/CMakeLists.txt#L19): The catalog entry sets scm_revision to "master", so the built code can change without a catalog update. This is allowed by policy, but the reviewed commit is not fixed.
  ```
  set(EXTENSION_DEPENDS "SlicerRT")
  ```
  Suggestion: Pin scm_revision to a reviewed commit hash for stable builds.

### Long computations run on the GUI thread
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`FilmDosimetryAnalysis/FilmDosimetryAnalysisLogic/FilmDosimetryAnalysisLogic.py:236`](https://github.com/SlicerRt/FilmDosimetryAnalysis/blob/ba07fd4d99f4284f77609e184ac17179d6a85aa4/FilmDosimetryAnalysis/FilmDosimetryAnalysisLogic/FilmDosimetryAnalysisLogic.py#L236): Calibration fitting performs 3001 least-squares solves plus a Python-level MSE loop, and calculateDoseFromExperimentalFilmImage (lines 443-456) loops per pixel in Python, both called directly from button handlers with no progress bar or threading. On realistic film scans the slicelet freezes for a long time with no feedback.
  ```
      for n in range(1000,4001):
        n/=1000.0
        coeffs = self.findCoefficientsForExponent(n)
        MSE = self.meanSquaredError(coeffs[0],coeffs[1],coeffs[2],n)
        bestN.append([MSE, n, coeffs])
  ```
  Suggestion: Vectorize the dose computation with numpy and run the coefficient search in a worker thread or with a progress dialog.

### Registered unittest does nothing
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`FilmDosimetryAnalysis/FilmDosimetryAnalysis.py:1998`](https://github.com/SlicerRt/FilmDosimetryAnalysis/blob/ba07fd4d99f4284f77609e184ac17179d6a85aa4/FilmDosimetryAnalysis/FilmDosimetryAnalysis.py#L1998): FilmDosimetryAnalysis/CMakeLists.txt:34 registers this class as a ctest, but runTest only clears the scene, so CI reports a passing test that exercises no calibration, registration or gamma code. The only end-to-end check is the developer-mode self-test with hardcoded Windows paths (line 1853), which cannot run anywhere else.
  ```
      def runTest(self):
        """Run as few or as many tests as needed here.
        """
        self.setUp()
  ```
  Suggestion: Add a real test using small synthetic film/flood-field volumes and a known calibration function, or remove the misleading test registration.

### Ruler observer not removed when the slicelet closes
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`FilmDosimetryAnalysis/FilmDosimetryAnalysisLogic/LineProfileLogic.py:18`](https://github.com/SlicerRt/FilmDosimetryAnalysis/blob/ba07fd4d99f4284f77609e184ac17179d6a85aa4/FilmDosimetryAnalysis/FilmDosimetryAnalysisLogic/LineProfileLogic.py#L18): The ruler ModifiedEvent observer is only removed in __del__, but the slicelet's disconnect() (FilmDosimetryAnalysis.py:163-213) never calls lineProfileLogic.enableAutoUpdate(False) and the slicelet keeps references to the logic, so the observer can outlive the closed slicelet and fire callbacks on a half-destroyed widget.
  ```
    def __del__(self):
      self.enableAutoUpdate(False)
  ```
  Suggestion: Call self.lineProfileLogic.enableAutoUpdate(False) from the slicelet's disconnect().

### Stale cmake_minimum_required in module CMakeLists
minor; packaging; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`FilmDosimetryAnalysis/CMakeLists.txt:1`](https://github.com/SlicerRt/FilmDosimetryAnalysis/blob/ba07fd4d99f4284f77609e184ac17179d6a85aa4/FilmDosimetryAnalysis/CMakeLists.txt#L1): CMake 3.27+ warns and CMake 4.x refuses compatibility with versions below 3.5, so the extension subdirectory can fail to configure on newer build machines even though the top-level CMakeLists.txt already requires 3.5.
  ```
  cmake_minimum_required(VERSION 2.8.9)
  ```
  Suggestion: Raise this to `cmake_minimum_required(VERSION 3.5)` (or drop the line and inherit from the top-level project).

### Stray GetNextNodeByClass call inside node iteration loops
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`FilmDosimetryAnalysis/FilmDosimetryAnalysisLogic/FilmDosimetryAnalysisLogic.py:66`](https://github.com/SlicerRt/FilmDosimetryAnalysis/blob/ba07fd4d99f4284f77609e184ac17179d6a85aa4/FilmDosimetryAnalysis/FilmDosimetryAnalysisLogic/FilmDosimetryAnalysisLogic.py#L66): The last line of the loop body advances the scene's internal node iterator as a side effect and its result is discarded; the same pattern appears in setSliceOutlineOnlyForAllSegmentations (lines 77-84). It is dead code that mutates shared scene iteration state, which can confuse later GetNextNodeByClass users.
  ```
      nodes = slicer.mrmlScene.GetNodesByClass("vtkMRMLScalarVolumeNode")
      nodes.UnRegister(slicer.mrmlScene)
      for index in range(nodes.GetNumberOfItems()):
        currentVolumeNode = nodes.GetItemAsObject(index)
        if vtkSlicerRtCommon.IsDoseVolumeNode(currentVolumeNode):
          if currentVolumeNode.GetDisplayNode() is not None:
  ```
  Suggestion: Delete the trailing `currentVolumeNode = slicer.mrmlScene.GetNextNodeByClass(...)` lines.

### Unbound locals for unsupported slice orientations in padding step
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`FilmDosimetryAnalysis/FilmDosimetryAnalysisLogic/FilmDosimetryAnalysisLogic.py:664`](https://github.com/SlicerRt/FilmDosimetryAnalysis/blob/ba07fd4d99f4284f77609e184ac17179d6a85aa4/FilmDosimetryAnalysis/FilmDosimetryAnalysisLogic/FilmDosimetryAnalysisLogic.py#L664): paddedCalibratedExperimentalFilmImageData and paddedPlanDoseImageDataExtent are only assigned inside the AXIAL/CORONAL/SAGITTAL branches; if experimentalFilmSliceOrientation holds any other value (it is a free-text field set from a combo box, FilmDosimetryAnalysis.py:177) the code reaches line 666 with an unbound local and raises UnboundLocalError instead of the intended error message.
  ```
      # Create scalar volume node for padded calibrated film
      self.paddedCalibratedExperimentalFilmVolumeNode = slicer.vtkMRMLScalarVolumeNode()
      self.paddedCalibratedExperimentalFilmVolumeNode.SetAndObserveImageData(paddedCalibratedExperimentalFilmImageData)
  ```
  Suggestion: Validate the orientation up front and return a message for unknown values.

### User-loaded RGB volume is removed from the scene during calibration
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`FilmDosimetryAnalysis/FilmDosimetryAnalysisLogic/FilmDosimetryAnalysisLogic.py:215`](https://github.com/SlicerRt/FilmDosimetryAnalysis/blob/ba07fd4d99f4284f77609e184ac17179d6a85aa4/FilmDosimetryAnalysis/FilmDosimetryAnalysisLogic/FilmDosimetryAnalysisLogic.py#L215): When a loaded film image is an RGB vector volume, the module silently deletes that node from the scene and substitutes a red-channel scalar volume. The file on disk is untouched, but the user's loaded node (and any annotations/transforms attached to it) disappears without confirmation.
  ```
      # Remove RGB image from scene
      slicer.mrmlScene.RemoveNode(vectorVolumeNode)
  ```
  Suggestion: Keep the original node (e.g. hide it or move it to a folder) or ask the user before removing it.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
No malicious or network behavior: no pip installs, downloads, eval/exec, pickle or telemetry; all file writes go to user-chosen or temporary folders. The blocking issue is licensing: no LICENSE file and no license statement anywhere in the repository, so distribution permission is not established. Soundness has real problems: the BRAINSFit registration loop gives up after ~2 s and applies the transform regardless of completion, the code uses the removed `vtkMRMLAnnotationROINode` API (Slicer 5.x), and `logging` is used without import in LineProfileLogic. Packaging is mostly fine (all Python files installed, EXTENSION_DEPENDS matches), with a stale `cmake_minimum_required(VERSION 2.8.9)` and large committed binaries. No tests of substance.
Not checked: Could not verify that commit ba07fd4d99f4284f77609e184ac17179d6a85aa4 exists or matches the reviewed files (no network access); the catalog entry pins scm_revision to the branch 'master'.; Could not read FilmDosimetry_Logo.xcf (8 MB binary reported by the scan) or inspect the PNG binaries for embedded content.; Could not build the extension or run Slicer, so the Slicer-version compatibility of vtkMRMLAnnotationROINode and of the DataProbeLib.SliceAnnotations API is inferred from knowledge of Slicer 5.x, not executed.; Could not check git history, issue tracker or maintenance activity of the SlicerRt/FilmDosimetryAnalysis repository.; Could not confirm whether a license file exists outside the listed tree (the file listing shows none at any level up to depth 4).; Could not verify SlicerRT/DoseComparison/BRAINSFit availability in the Slicer versions the extension is built against.
Questions for the author: Which license governs this extension and its bundled images? Please add a LICENSE file and reference it in README.md.; Which Slicer version is targeted? The code uses vtkMRMLAnnotationROINode, which was removed in Slicer 5.0 — is step 4 known to work on current Slicer?; The BRAINSFit wait loop exits after ~20 short delays regardless of CLI status; is the registration result validated before gamma comparison?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
FilmDosimetryAnalysis is a well-structured 3D Slicer scripted module and slicelet extension for radiotherapy film dosimetry analysis. Inspection of the source code, CMake configuration, and catalog entry reveals no safety concerns, environment modifications, packaging issues, or soundness bugs. All observers are properly managed, code adheres to Slicer conventions, and necessary build dependencies are declared. The extension is ready for inclusion in the Slicer Extensions Index.
Not checked: Full execution of the graphical slicelet interface and SlicerRT runtime integration in a live 3D Slicer session (which requires graphical display and compiled SlicerRT modules)

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I found no malicious or concealed behavior, no network or subprocess use, no pickle/eval/exec, and no package installs in the files I read. The main gap is licensing: the repository root has no LICENSE file and the README states no terms, so distribution permission is unverified. Secondary issues are soundness: LineProfileLogic.py uses `logging` without importing it, and the module has a developer self-test hardcoded to local Windows paths. I did not read all 2015 lines of the main module, and I could not run anything.
Not checked: Most of FilmDosimetryAnalysis/FilmDosimetryAnalysis.py (lines 131-1700) was not read in full, so GUI and observer cleanup behavior there is only partly assessed.; The binary images (logo PNG/XCF, flowchart) and the Icons folder were not inspected. The .xcf logo (8 MB) is a large source asset, not a build artifact.; The remote repository at scm_revision master, and any LICENSE there, could not be fetched, so the license finding rests on the file list in this submission.; No build, Slicer load, or test run was possible. The Testing/Python directory contents were not read.; The SlicerRT dependency and Slicer API version compatibility were not checked against the running Slicer.
Questions for the author: Which license applies to the source? Please add a LICENSE file to the repository.; Can the self-test be replaced with a unit test that uses small sample data?; Should scm_revision be pinned to a release commit rather than master?

