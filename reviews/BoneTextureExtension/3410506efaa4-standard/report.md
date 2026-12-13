# AI review: BoneTextureExtension

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/Kitware/BoneTextureExtension.git at commit `3410506efaa404131f7b02aa70769f537b1f2b3d`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2026-12-13T05:07:01Z; cost $0.08

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | ok | ok | ok |
| packaging | ok | ok | minor |
| license | ok | ok | ok |
| soundness | concern | ok | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: BoneTextureExtension provides a "Bone Texture" Slicer module plus nine CLI modules that compute GLCM, GLRLM and bone-morphometry texture features (and feature maps) from scalar/label images, in single-image or batch ("serializer") mode, exporting results as CSV and NRRD. It targets researchers quantifying trabecular bone texture, e.g. in TMJ subchondral bone.
- **flash-lite**: BoneTextureExtension provides Slicer modules for texture analysis and bone morphometry feature computation (GLCM, GLRLM, and Bone Morphometry) using ITK filters and Slicer CLIs.
- **haiku**: BoneTextureExtension provides Slicer modules (Bone Texture, plus CLI modules) that compute GLCM, GLRLM and bone-morphometry texture features and feature maps from scalar volumes, optionally restricted to a label mask, with a batch 'serializer' mode over a folder of scans. It is intended for quantitative imaging researchers, mainly for bone/joint texture analysis.

## Automatic checks (no AI; no vote removes these)

- **check**: Build downloads without a checksum or pinned version (branch, not a commit or release), [`SuperBuild/External_ITKBoneMorphometry.cmake:39`](https://github.com/Kitware/BoneTextureExtension/blob/3410506efaa404131f7b02aa70769f537b1f2b3d/SuperBuild/External_ITKBoneMorphometry.cmake#L39): `ExternalProject_Add(... GIT_TAG ${${SUPERBUILD_TOPLEVEL_PROJECT}_${proj}_GIT_TAG} ...)`
- **check**: Build downloads without a checksum or pinned version (branch, not a commit or release), [`SuperBuild/External_ITKTextureFeature.cmake:39`](https://github.com/Kitware/BoneTextureExtension/blob/3410506efaa404131f7b02aa70769f537b1f2b3d/SuperBuild/External_ITKTextureFeature.cmake#L39): `ExternalProject_Add(... GIT_TAG ${${SUPERBUILD_TOPLEVEL_PROJECT}_${proj}_GIT_TAG} ...)`

## Disagreements (start here)

### D1. Batch mode computes BM features with the GLRLM CLI, writing wrong values into the BM columns
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified, other lines) [`BoneTexture/BoneTexture.py:707`](https://github.com/Kitware/BoneTextureExtension/blob/3410506efaa404131f7b02aa70769f537b1f2b3d/BoneTexture/BoneTexture.py#L707): In ComputeFeaturesSerializerMode the BM branch passes FeatureType.GLRLM, so slicer.modules.computeglrlmfeatures runs with the BM parameter pack (threshold/neighborhoodRadius) instead of computebmfeatures. The resulting 10 GLRLM values are then written under the 5 BM headers ("Bone volume density" ... "Bone surface density"), so every batch CSV silently contains wrong bone-morphometry numbers and misaligned columns. Users processing cohorts would get corrupted quantitative results without any error.
  ```
                        BMFeaturesNode = self.logic.computeSingleFeature(
                            inputScan,
                            parameters,
                            FeatureType.GLRLM,
  ```
  Suggestion: Pass FeatureType.BM in the BM branch and add a batch-mode test that checks the CSV column count/values.
- **haiku** (major, high confidence, quote verified, other lines) [`BoneTexture/BoneTexture.py:707`](https://github.com/Kitware/BoneTextureExtension/blob/3410506efaa404131f7b02aa70769f537b1f2b3d/BoneTexture/BoneTexture.py#L707): In ComputeFeaturesSerializerMode the BM branch passes FeatureType.GLRLM, so computeglrlmfeatures runs with BM parameters (threshold, neighborhoodRadius). The BM columns in the output CSV then contain wrong or NaN values, with no error reported. This is a silent wrong-results bug in batch output.
  ```
  BMFeaturesNode = self.logic.computeSingleFeature(
                            inputScan,
                            parameters,
                            FeatureType.GLRLM,
  ```
  Suggestion: Pass FeatureType.BM in that call. Add a test that checks the serializer BM columns against the single-image BM result.
- haiku on re-check: **rating concern**: BoneTexture/BoneTexture.py:809-819 (ComputeFeaturesSerializerMode). The BM branch parameterizes the BM pack (line 810, BMFeaturesValue) but passes FeatureType.GLRLM at line 814, so the GLRLM CLI runs with BM parameters. Line 819 then parses the result into BMfeatures, and line 830 writes it under the BM headers. Batch CSVs therefore get GLRLM-derived values in the BM columns with no error raised. This is silent wrong quantitative output for cohort users, which is a correctness bug rather than a safety block (no data destruction or exposure), so major, not blocking. Soundness should be 'concern' because of this.
- flash-lite on re-check: **rating concern**: In BoneTexture/BoneTexture.py lines 811-817, FeatureType.GLRLM is passed when computing BM features in serializer mode. Verified by reading lines 809-817.
- deepseek on re-check: **real: yes, major**: BoneTexture/BoneTexture.py:809-819: the BM branch of ComputeFeaturesSerializerMode builds the BM parameter dict (line 810, BMFeaturesValue -> threshold/neighborhoodRadius) but passes FeatureType.GLRLM to computeSingleFeature (line 814). computeSingleFeature maps GLRLM to slicer.modules.computeglrlmfeatures (lines 1253-1254), whose XML declares 10 float outputs (ComputeGLRLMFeatures/ComputeGLRLMFeatures.xml:81-130) and whose C++ writes 10 comma-separated values to outputVector (ComputeGLRLMFeatures/ComputeGLRLMFeatures.cxx:95-103). Line 819 then splits that vector into BMfeatures, and lines 829-830 append it under the 5 BM headers defined at BoneTexture.py:164-166 ("Bone volume density" ... "Bone surface density"). The BM CLI (computebmfeatures, ComputeBMFeatures/ComputeBMFeatures.xml:40-64) is never invoked in batch mode, so the BM columns hold 10 GLRLM numbers under 5 BM headers with no error. Single-image mode does it correctly (lines 705-712 use FeatureType.BM), confirming this is a batch-only defect. Severity major: silently wrong quantitative cohort results, but no data loss, no data leaving the machine, no safety impact.

### D2. GLRLM-only serializer texture-map path uses an undefined 'parameters' variable
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (minor, high confidence, quote verified, other lines) [`BoneTexture/BoneTexture.py:696`](https://github.com/Kitware/BoneTextureExtension/blob/3410506efaa404131f7b02aa70769f537b1f2b3d/BoneTexture/BoneTexture.py#L696): The per-image min/max computed at lines 1010-1018 are written into the previous (GLCM) parameter dict and then overwritten by a fresh GLRLM dict, so GLRLM feature maps in batch mode always use the default 0/4000 range instead of the image range. Results differ from single-image mode and can be meaningless for images outside 0-4000.
  ```
                if self.ui.GLRLMFeaturesCheckBox.isChecked():
                    parameters['pixelIntensityMin'] = minIntensityValue
                    parameters['pixelIntensityMax'] = maxIntensityValue
                    parameters = self.logic.convertParameterPackToDict(self.logic.getParameterNode().GLRLMFeaturesValue)
  ```
  Suggestion: Move the two assignments after the convertParameterPackToDict call.
- **haiku** (major, high confidence, quote verified, other lines) [`BoneTexture/BoneTexture.py:696`](https://github.com/Kitware/BoneTextureExtension/blob/3410506efaa404131f7b02aa70769f537b1f2b3d/BoneTexture/BoneTexture.py#L696): If GLRLM is checked and GLCM is not, 'parameters' is not yet defined when line 1033 runs, so a NameError is raised in the middle of the batch. The intensity values are also written to the wrong dict before it is replaced on line 1035. In the GLCM+GLRLM case the GLRLM min/max are silently ignored.
  ```
  if self.ui.GLRLMFeaturesCheckBox.isChecked():
                  parameters['pixelIntensityMin'] = minIntensityValue
                  parameters['pixelIntensityMax'] = maxIntensityValue
                  parameters = self.logic.convertParameterPackToDict(self.logic.getParameterNode().GLRLMFeaturesValue)
  ```
  Suggestion: Build the GLRLM parameter dict first, then set pixelIntensityMin/Max on it.
- haiku on re-check: **rating concern**: BoneTexture/BoneTexture.py:1032-1035 (texture-map serializer path). Line 1033 writes pixelIntensityMin/Max into `parameters`. If GLCM is unchecked, `parameters` has not been assigned in this branch, so a NameError is raised (haiku's claim holds for the GLRLM-only case). If GLCM is checked, the min/max go into the GLCM dict, and line 1035 then replaces `parameters` with a fresh GLRLM dict that never receives the image range, so the GLRLM maps use the defaults (deepseek's claim holds for the GLCM+GLRLM case). The GLRLM-only crash is a real defect that aborts batch processing; the silently ignored range is a correctness issue. I rate it major overall. Deepseek's 'minor' understates the crash case.
- flash-lite on re-check: **rating concern**: In BoneTexture/BoneTexture.py lines 1032-1035, if GLCM checkbox is unchecked and GLRLM is checked, parameters is undefined causing a NameError. Verified by reading lines 1020-1036.
- deepseek on re-check: **real: yes, major**: BoneTexture/BoneTexture.py:1032-1035: inside ComputeTextureMapsSerializerMode, 'parameters' is only ever assigned in the GLCM block (line 1021), the GLRLM block (line 1035) and the BM block (line 1045); nothing earlier in the function (lines 964-1018) defines it. So with GLRLM checked and GLCM unchecked, line 1033 'parameters['pixelIntensityMin'] = minIntensityValue' raises NameError on the first case and aborts the batch (no try/except around the loop, lines 981-1057). In the GLCM+GLRLM case the two min/max assignments at 1033-1034 land in the GLCM dict and are then discarded by the reassignment at line 1035, so the GLRLM feature maps always run with the parameter-pack defaults pixelIntensityMin=0 / pixelIntensityMax=4000 (BoneTexture.py:105-106) instead of the per-image range computed at lines 1010-1018 - inconsistent with the GLCM path (lines 1020-1023) and with single-image mode. Both halves of the finding are real. Severity major: a supported configuration crashes mid-run and leaves a partially written CSV, and the other configuration silently produces maps over the wrong intensity range.

### D3. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, concern)**
Ratings: deepseek concern, flash-lite ok, haiku concern
- haiku on re-check: **rating concern**: Based on D1 (BoneTexture/BoneTexture.py:814, wrong FeatureType in the BM batch branch) and D2 (lines 1032-1035, undefined or overwritten `parameters`), both verified in the code. These are concrete soundness defects that produce wrong batch output or abort batch runs, so 'ok' (flash-lite) is not supported. 'concern' fits, with no blocking safety path found in these lines.
- flash-lite on re-check: **rating concern**: Soundness is rated concern due to these major bugs in batch/serializer feature and texture map computation.
- deepseek on re-check: **real: yes, major**: Rating soundness 'concern'. Verified two concrete defects in the batch/serializer paths of BoneTexture/BoneTexture.py: the BM branch runs the GLRLM CLI and writes 10 GLRLM values under 5 BM headers (lines 809-819, 829-830), and the GLRLM texture-map branch uses an undefined 'parameters' variable / discards the per-image intensity range (lines 1032-1035). Both are silent-wrong-result or crash bugs in a documented workflow, so 'ok' (flash-lite) is not supported; they are ordinary correctness bugs rather than safety issues, so 'concern' rather than 'blocking'. I did not audit the remainder of the module (lines 400-640, 890-930, 1367-end), the CMake install rules, or the license, so this rating covers only the code I read.


## Findings from some reviewers

### Batch input scan continues after 'no cases found' error
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`BoneTexture/BoneTexture.py:548`](https://github.com/Kitware/BoneTextureExtension/blob/3410506efaa404131f7b02aa70769f537b1f2b3d/BoneTexture/BoneTexture.py#L548): The error dialog is shown but the function does not return, so it proceeds with an empty list, sets serializer_input_data to [] and reports '0 input scan(s) were found' as if processing succeeded; the later compute step then silently does nothing.
  ```
          input_scans = glob.glob(inputDir + '/Scan_*.*')
          if not input_scans:
              slicer.util.errorDisplay("No cases were found in the selected input directory %s. "
  ```
  Suggestion: Return after the errorDisplay.

### Catalog pins the branch 'master' instead of a commit
minor; packaging; raised by haiku; **quote not found in source**
- **haiku** (minor, high confidence, quote file not found) [`BoneTextureExtension.json:1`](https://github.com/Kitware/BoneTextureExtension/blob/3410506efaa404131f7b02aa70769f537b1f2b3d/BoneTextureExtension.json#L1): The index builds whatever 'master' points to at build time, so the reviewed source (commit 3410506e...) is not the one the index will build. Results can change without a catalog update.
  ```
  "scm_revision": "master",
  ```
  Suggestion: Pin scm_revision to the reviewed commit SHA (3410506efaa404131f7b02aa70769f537b1f2b3d) or a release tag.

### CreateLabelMapFromCSV writes pixels at unvalidated indices from the CSV
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`CreateLabelMapFromCSV/CreateLabelMapFromCSV.cxx:83`](https://github.com/Kitware/BoneTextureExtension/blob/3410506efaa404131f7b02aa70769f537b1f2b3d/CreateLabelMapFromCSV/CreateLabelMapFromCSV.cxx#L83): Indices parsed with atoi from a user-supplied CSV are passed straight to output->SetPixel without checking them against the buffered region, and the label is taken as field.substr(0, field.size()-1) assuming a trailing comma. A malformed or hand-edited CSV can therefore crash the CLI or write outside the allocated buffer instead of reporting an error.
  ```
            pixelIndex[0] = std::atoi(field.c_str());
            getline(s, field,',');
            pixelIndex[1] = std::atoi(field.c_str());
            getline(s, field,',');
            pixelIndex[2] = std::atoi(field.c_str());
  ```
  Suggestion: Validate indices against output->GetLargestPossibleRegion() and report a clear error for malformed lines.

### Export path reaches the widget through a global slicer.modules attribute
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`BoneTexture/BoneTexture.py:1101`](https://github.com/Kitware/BoneTextureExtension/blob/3410506efaa404131f7b02aa70769f537b1f2b3d/BoneTexture/BoneTexture.py#L1101): onExportResults uses slicer.modules.BoneTextureWidget instead of self; if the attribute is absent (module reload, different widget instance) this raises AttributeError and export fails. It also ignores the parameter node's computedTextureFeatureMaps that the rest of the code uses.
  ```
          if slicer.modules.BoneTextureWidget.ui.featureSetComboBox.count:
              for i in range(slicer.modules.BoneTextureWidget.ui.featureSetComboBox.count):
                  outputDifussionWeightedVolumeNode = slicer.modules.BoneTextureWidget.ui.featureSetComboBox.itemData(i)
  ```
  Suggestion: Use self.ui.featureSetComboBox or self._parameterNode.computedTextureFeatureMaps.

### Feature parsing turns negative or scientific-notation values into NaN
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`BoneTexture/BoneTexture.py:794`](https://github.com/Kitware/BoneTextureExtension/blob/3410506efaa404131f7b02aa70769f537b1f2b3d/BoneTexture/BoneTexture.py#L794): str.isnumeric() is False for '-1.5' or '1e-05', so legitimate negative or small feature values (e.g. ClusterShade, Correlation) are exported as the string 'NaN' in batch CSVs, silently corrupting results.
  ```
                        GLCMfeatures = [float(value) if value.replace('.','',1).isnumeric() else 'NaN' for value in GLCMFeaturesNode.GetParameterValue(2, 0).split(",")]
  ```
  Suggestion: Use a try/except float(value) conversion.
- **haiku** (minor, medium confidence, quote verified) [`BoneTexture/BoneTexture.py:794`](https://github.com/Kitware/BoneTextureExtension/blob/3410506efaa404131f7b02aa70769f537b1f2b3d/BoneTexture/BoneTexture.py#L794): isnumeric() is False for negative numbers and exponent notation, so valid values become 'NaN' in the CSV without any warning. The same pattern is used on lines 807 and 819.
  ```
  GLCMfeatures = [float(value) if value.replace('.','',1).isnumeric() else 'NaN' for value in GLCMFeaturesNode.GetParameterValue(2, 0).split(",")]
  ```
  Suggestion: Parse with float() inside try/except, and report failures rather than writing NaN silently.

### Feature table populated with floats via setText
minor; soundness; raised by deepseek, flash-lite
- **deepseek** (minor, medium confidence, quote verified) [`BoneTexture/BoneTexture.py:880`](https://github.com/Kitware/BoneTextureExtension/blob/3410506efaa404131f7b02aa70769f537b1f2b3d/BoneTexture/BoneTexture.py#L880): computedFeatures values are floats (line 862 maps float over the CLI output), but QTableWidgetItem.setText expects a str; in PyQt/PythonQt this raises a TypeError, so the Feature Values table may stay empty or throw when features finish. Also assumes the table already has 10 rows/6 columns.
  ```
          if self.computedFeatures[FeatureType.GLCM.name] is not None:
              for i in range(8):
                  self.ui.displayFeaturesTableWidget.item(i,1).setText(self.computedFeatures[FeatureType.GLCM.name][i])
  ```
  Suggestion: Format values, e.g. setText(f"{value:.6g}").
- **flash-lite** (minor, high confidence, quote verified) [`BoneTexture/BoneTexture.py:879`](https://github.com/Kitware/BoneTextureExtension/blob/3410506efaa404131f7b02aa70769f537b1f2b3d/BoneTexture/BoneTexture.py#L879): In BoneTexture/BoneTexture.py, DisplayFeatures assigns float values directly to table items via item(i, ...).setText() without converting them to strings first (e.g., str(self.computedFeatures[...][i])), which will raise a TypeError in PyQt/Qt because .setText() expects a string argument.
  ```
    def DisplayFeatures(self):
        if self.computedFeatures[FeatureType.GLCM.name] is not None:
            for i in range(8):
                self.ui.displayFeaturesTableWidget.item(i,1).setText(self.computedFeatures[FeatureType.GLCM.name][i])
  
        if self.computedFeatures[FeatureType.GLRLM.name] is not None:
  ```
  Suggestion: Convert the numeric value to string before passing to setText(), e.g. str(self.computedFeatures[...][i]).

### Input volume is cast to Float in place, modifying the user's node
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`BoneTexture/BoneTexture.py:1223`](https://github.com/Kitware/BoneTextureExtension/blob/3410506efaa404131f7b02aa70769f537b1f2b3d/BoneTexture/BoneTexture.py#L1223): castVolumeToFloat runs CastScalarVolume with the same node as input and output, so the user's loaded volume is silently converted to float in the scene (and would be saved as float if the user later saves the scene). The module did not create this node; a copy would be safer and avoids surprising data-type changes.
  ```
          parameters["InputVolume"] = volume
          parameters["OutputVolume"] = volume
          parameters["Type"] = 'Float'
  ```
  Suggestion: Write the cast result to a new node and use that for the CLI, or document the in-place conversion.
- **haiku** (minor, medium confidence, quote verified) [`BoneTexture/BoneTexture.py:1223`](https://github.com/Kitware/BoneTextureExtension/blob/3410506efaa404131f7b02aa70769f537b1f2b3d/BoneTexture/BoneTexture.py#L1223): castVolumeToFloat casts the node to Float in place, so the user's loaded scan node in single-image mode is silently changed. This is not a disk overwrite, but the scene data is altered without notice.
  ```
  parameters["InputVolume"] = volume
          parameters["OutputVolume"] = volume
  ```
  Suggestion: Cast into a new temporary volume node and remove it afterward.

### Large PDF tutorial committed to the repository
minor; packaging; raised by haiku
- **haiku** (minor, medium confidence, quote no quote) [`Docs/BoneTextureExtensionTutorial_2017.pdf`](https://github.com/Kitware/BoneTextureExtension/blob/3410506efaa404131f7b02aa70769f537b1f2b3d/Docs/BoneTextureExtensionTutorial_2017.pdf): A 23 MB binary in git increases clone size. It was not inspected, so its content and license are unverified.
  Suggestion: Host the tutorial externally, or at least state its license.

### No functional tests
minor; utility; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`BoneTexture/Testing/Python/CMakeLists.txt:2`](https://github.com/Kitware/BoneTextureExtension/blob/3410506efaa404131f7b02aa70769f537b1f2b3d/BoneTexture/Testing/Python/CMakeLists.txt#L2): The unit test is commented out and test_BoneTexture1 (BoneTexture.py line 1366-1367) is an empty stub. Bugs like the serializer issues above would not be caught.
  ```
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Add a test with small sample data that checks single and serializer outputs against known values.

### Output-folder guard uses `and`, so an empty folder writes the CSV into the working directory
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`BoneTexture/BoneTexture.py:719`](https://github.com/Kitware/BoneTextureExtension/blob/3410506efaa404131f7b02aa70769f537b1f2b3d/BoneTexture/BoneTexture.py#L719): With a filename but no output folder the condition is False, so os.path.join('', filename) yields a relative path and the CSV is written into Slicer's current working directory instead of the folder the user chose; the file is also opened with "w+" (line 741), overwriting any existing file of that name without confirmation.
  ```
          if not self.ui.OutputFolderDirectoryPathLineEdit.currentPath and self.ui.outputCSVFileName.text:
              slicer.util.errorDisplay("Please specify an output directory and filename for saving results")
              return
  ```
  Suggestion: Use `or` and check os.path.exists before overwriting.

### Registered test is a stub; Cxx test directories are empty
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`BoneTexture/BoneTexture.py:1366`](https://github.com/Kitware/BoneTextureExtension/blob/3410506efaa404131f7b02aa70769f537b1f2b3d/BoneTexture/BoneTexture.py#L1366): BoneTexture/CMakeLists.txt:27 registers this unittest as a ctest, but it only shows a message and asserts nothing; BoneTexture/Testing/Python/CMakeLists.txt has its test line commented out and every */Testing/Cxx/CMakeLists.txt is empty. There is therefore no automated check that the CLIs run or that feature values are correct, which is how the BM/GLRLM mix-up went unnoticed.
  ```
      def test_BoneTexture1(self):
          self.delayDisplay("Starting the test")
  ```
  Suggestion: Add at least one end-to-end test on sample data that checks the number of features and a known value.

### SaveVectorImageAsCSV uses the first volume's component count for the second volume
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`SaveVectorImageAsCSV/SaveVectorImageAsCSV.cxx:234`](https://github.com/Kitware/BoneTextureExtension/blob/3410506efaa404131f7b02aa70769f537b1f2b3d/SaveVectorImageAsCSV/SaveVectorImageAsCSV.cxx#L234): In the no-mask branch the second volume's component count is read from the first reader, so if the two volumes have different numbers of components the loop reads past the end of the second pixel vector (or truncates it), producing wrong CSV columns.
  ```
                const unsigned int SecondVectorComponentDimension = reader->GetOutput()->GetNumberOfComponentsPerPixel();
  ```
  Suggestion: Use secondReader->GetOutput()->GetNumberOfComponentsPerPixel().

### Second cleanup() definition overrides the one that removes observers
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`BoneTexture/BoneTexture.py:1109`](https://github.com/Kitware/BoneTextureExtension/blob/3410506efaa404131f7b02aa70769f537b1f2b3d/BoneTexture/BoneTexture.py#L1109): BoneTextureWidget defines cleanup() twice; the later `pass` version (1109-1110) replaces the earlier one that calls self.removeObservers() (236-238). Observers on the MRML scene, the parameter node and CLI nodes are therefore never removed when the widget is destroyed, leaving stale callbacks that can fire on deleted Qt objects (e.g. onNodeRemoved touching self._parameterNode after scene close).
  ```
      def cleanup(self):
          pass
  ```
  Suggestion: Delete the duplicate definition so cleanup() calls self.removeObservers().

### 23 MB tutorial PDF committed to the repository
info; packaging; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`README.md:13`](https://github.com/Kitware/BoneTextureExtension/blob/3410506efaa404131f7b02aa70769f537b1f2b3d/README.md#L13): The automated scan reports Docs/BoneTextureExtensionTutorial_2017.pdf (23 MB) in the source repository. It is documentation, not code, and is not installed by CMake, so it does not affect loading; it only bloats the checkout and the extension build download.
  ```
  A tutorial of how to use this module can be found in [pdf](./Docs/BoneTextureExtensionTutorial_2017.pdf).
  ```
  Suggestion: Consider hosting the tutorial outside the repository or compressing it.

### Automated 'unpinned download' hints are false positives: both external projects are pinned to commit SHAs
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`SuperBuild/External_ITKBoneMorphometry.cmake:24`](https://github.com/Kitware/BoneTextureExtension/blob/3410506efaa404131f7b02aa70769f537b1f2b3d/SuperBuild/External_ITKBoneMorphometry.cmake#L24): The GIT_TAG passed to ExternalProject_Add is a variable, but its default is a full 40-character commit hash (ITKBoneMorphometry 7d4314f1..., ITKTextureFeature 7643fb34... at SuperBuild/External_ITKTextureFeature.cmake:30-34), so builds are reproducible and not tracking a branch. The heuristic only saw the variable indirection.
  ```
      ExternalProject_SetIfNotDefined(
        ${SUPERBUILD_TOPLEVEL_PROJECT}_${proj}_GIT_TAG
        "7d4314f12a4682b2d995a628610eb7986d2e55de"
  ```
  Suggestion: No change needed; optionally add a comment noting the SHA.

### No clinical-use or validation statement for a quantitative biomarker tool
info; utility; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`BoneTexture/BoneTexture.py:45`](https://github.com/Kitware/BoneTextureExtension/blob/3410506efaa404131f7b02aa70769f537b1f2b3d/BoneTexture/BoneTexture.py#L45): helpText and acknowledgementText describe the algorithms and funding but give no statement that outputs are research measurements not validated for diagnosis, and no reference values/validation study for the bone-morphometry features. Users may over-trust the numbers in a clinical-adjacent context.
  ```
          self.parent.helpText = """
          This module is based on two texture analysis filters that are used to compute
  ```
  Suggestion: Add a short disclaimer and a pointer to the Insight Journal validation papers in helpText.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
No safety, environment, license or packaging blockers found: the Python module makes no network calls, installs nothing, and writes only to user-chosen output folders; Apache-2.0 LICENSE.txt is present and the C++ sources carry Apache-2.0 headers; CMake installs BoneTexture.py and its resources and the catalog entry matches the build (EXTENSION_DEPENDS "NA" = empty build_dependencies, build_subdirectory inner-build). The two automated "unpinned download" hints are false positives — both external ITK projects are pinned to full commit SHAs. One major correctness bug: in batch mode the BM branch calls the GLRLM CLI, so bone-morphometry columns receive GLRLM values. Several minor bugs (GLRLM intensity range discarded, duplicate cleanup that never removes observers, output-folder check using `and`). Tests are stubs. Per index policy these correctness issues are non-blocking: 🟢 Recommend merge.
Not checked: The exact source revision: the catalog entry uses scm_revision "master" (a moving branch), so the code I read is the snapshot provided, not a resolved commit 3410506efaa404131f7b02aa70769f537b1f2b3d.; License and content of the two downloaded external projects (InsightSoftwareConsortium/ITKBoneMorphometry at 7d4314f1..., InsightSoftwareConsortium/ITKTextureFeatures at 7643fb34...) — no network access, so their license files and code were not inspected.; Docs/BoneTextureExtensionTutorial_2017.pdf (23 MB) could not be read.; BoneTexture/Resources/UI/BoneTexture.ui beyond lines 1-720 and 730-900 (remaining ~400 lines, including the feature-set/feature comboboxes and progress bars, were not read).; Whether the extension actually builds and loads against current Slicer (no build/CI results available; ITK 4.9+ components and ITK_NO_*_FACTORY_REGISTER_MANAGER handling were only read, not exercised).; Runtime behaviour of the CLI executables and the Qt table/observer code paths (cannot execute anything).
Questions for the author: In ComputeFeaturesSerializerMode the BM branch passes FeatureType.GLRLM (BoneTexture.py:814) — was that intentional, and can you confirm the batch CSV BM columns are meant to hold bone-morphometry values?; Why does BoneTextureWidget define cleanup() twice (lines 236 and 1109)? The second one drops self.removeObservers().; Are the GLRLM histogram min/max in batch mode (lines 1032-1035) intended to use the per-image range like the GLCM branch does?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
BoneTextureExtension is a well-implemented 3D Slicer extension providing quantification modules for texture analysis and bone morphometry (GLCM, GLRLM, BM). The code uses standard Slicer patterns (ScriptedLoadableModule, parameter node wrappers, SlicerExecutionModel CLIs) and Apache 2.0 licensing. An automated hint noted that ITK dependency GIT_TAG uses a commit hash in ITKBoneMorphometry and branch/tag in ITKTextureFeature, but inspection shows specific git tags/hashes are used or set properly. A minor issue in `DisplayFeatures` attempts to set table text with raw floats rather than strings, which is noted. Overall, the extension is sound and ready for merge.
Not checked: Execution of C++ CLI modules or interactive widget behavior inside 3D Slicer

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I found no malicious, concealed or data-exfiltrating behavior. The code makes no network calls, installs no Python packages, and has no eval/pickle/exec. The build pins ITK external modules to specific commit SHAs. The main problems are functional: in serializer mode the BM features are computed with the GLRLM CLI (line 814), and the GLRLM-only serializer path references an undefined variable (line 1033). The catalog pins the branch 'master' rather than a commit. Admission requirements look met from the files inspected, but the source revision and the 23 MB tutorial were not verified.
Not checked: The pinned ITK external sources (ITKBoneMorphometry at 7d4314f..., ITKTextureFeatures at 7643fb3...) and their licenses were not fetched.; The commit 3410506efaa404131f7b02aa70769f537b1f2b3d and the 'master' branch were not resolved, so I could not verify the reviewed revision.; The tutorial PDF (23 MB) was not read.; The UI file (BoneTexture/Resources/UI/*.ui) and the icon were not read, so widget-name bindings were not checked.; The GLCM/GLRLM/CLI index positions used in GetParameterValue(2,0) were not verified against the generated CLI parameter order.; The ComputeGLCMFeatureMaps, ComputeGLRLMFeatureMaps and CreateLabelMapFromCSV sources and XML were not read.; Nothing was built or run.
Questions for the author: Is the BM serializer call with FeatureType.GLRLM (line 814) intentional? It appears to be a copy-paste error.; Should the input scan be cast to float in a temporary node instead of in place (line 1224)?; Which commit or release is the intended catalog revision in place of 'master'?

