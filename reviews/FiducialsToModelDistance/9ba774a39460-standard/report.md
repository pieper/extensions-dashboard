# AI review: FiducialsToModelDistance

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/ReynoldsJ20/SlicerFiducialsToModelDistance at commit `9ba774a39460fac85da215c5cfbbb19881094d6b`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2026-12-15T07:29:12Z; cost $0.04

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | ok | ok | ok |
| packaging | ok | ok | minor |
| license | blocking | ok | blocking |
| soundness | concern | ok | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: A 3D Slicer scripted module (Quantification category) that computes distances from a fiducial point set to either a surface model or a second fiducial point set, and writes per-point distances plus summary error metrics (mean, RMS, max, min, and a "Hausdorff" value) into two table nodes. It targets researchers and clinicians measuring registration or surface-fit error.
- **flash-lite**: FiducialsToModelDistance is a 3D Slicer scripted module extension that calculates distances between fiducial points and a model surface or another set of fiducial points, generating error metrics (mean, RMS, max, min, Hausdorff distances) and output tables.
- **haiku**: FiducialsToModelDistance is a scripted 3D Slicer module that computes distances from a set of fiducial points to a model surface or to another fiducial set, and writes summary metrics and per-point distances to table nodes. It is aimed at researchers and clinicians who need registration or surface-error metrics.

## Disagreements (start here)

### D1. No license or copyright terms anywhere in the repository
partial; category license; raised by deepseek, haiku; outcome after cross-examination: **real, blocking (3 of 3)**
- **deepseek** (blocking, high confidence, quote verified) [`README.md:1`](https://github.com/ReynoldsJ20/SlicerFiducialsToModelDistance/blob/9ba774a39460fac85da215c5cfbbb19881094d6b/README.md#L1): A case-insensitive search for 'licen', 'copyright', 'BSD', 'Apache' and 'MIT' across all text files returned no matches, and the file listing shows no LICENSE/COPYING file at the root or in the module directory. The README states no terms either. Without any grant of rights, the Slicer catalog has no permission to redistribute the extension to users, which is a blocking admission requirement.
  ```
  # Fiducials to model distance
  
  This is an extension for 3D Slicer that computes distance between two point sets or a point set and a surface mesh.
  ```
  Suggestion: Add a LICENSE file (any OSI-approved license, e.g. the Slicer-standard BSD-3-Clause) at the repository root, reference it in README.md, and add a short header to FiducialsToModelDistance.py and the CMakeLists files.
- **haiku** (blocking, high confidence, quote verified) [`README.md:1`](https://github.com/ReynoldsJ20/SlicerFiducialsToModelDistance/blob/9ba774a39460fac85da215c5cfbbb19881094d6b/README.md#L1): No LICENSE, COPYING or SPDX identifier was found in the root listing or in a repository-wide search, and the README and CMake metadata state no terms. Without explicit terms, the extension has no stated distribution permission for the index to redistribute it.
  ```
  # Fiducials to model distance
  
  This is an extension for 3D Slicer that computes distance between two point sets or a point set and a surface mesh.
  ```
  Suggestion: Add a LICENSE file at the repository root (for example MIT or BSD) and state it in the README.
- haiku on re-check: **rating blocking**: I ran a case-insensitive search for 'licen|copyright|SPDX|BSD|Apache|GPL' over all text files and got 'No matches.' The root listing shows no LICENSE or COPYING file, only .gitignore, CMakeLists.txt, README.md, a PNG and the module folder. README.md:1-15 states no terms. The module's Python file has no license header. The reviewers' claim is accurate. Under the AGENTS.md admission requirement 2, missing distribution terms block approval, so this is blocking for license. The check covers the source repository contents only; I could not check the catalog entry or any external license page, so the finding is limited to what is in this repo.
- flash-lite on re-check: **rating blocking**: Repository search and file listing confirm there is no license, copyright, or SPDX identifier in any file or README (README.md lines 1-3).
- deepseek on re-check: **real: yes, blocking**: Repository listing contains only .gitignore, CMakeLists.txt, README.md, two PNGs, Screenshots, and the module directory — no LICENSE/COPYING file at root or in FiducialsToModelDistance/. A repository-wide search for 'licen|copyright|SPDX' returned no matches, and a second search for 'MIT|BSD|Apache|GPL|terms|warrant|redistribut' also returned no matches. README.md:1-3 states only '# Fiducials to model distance' / 'This is an extension for 3D Slicer that computes distance between two point sets or a point set and a surface mesh.' with no terms. CMakeLists.txt:7-13 (EXTENSION_HOMEPAGE/CATEGORY/CONTRIBUTORS/DESCRIPTION/DEPENDS) and the module acknowledgementText at FiducialsToModelDistance/FiducialsToModelDistance.py:25-26 ('This file was originally developed by Jesse Reynolds (Canterbury District Health Board) with assistance from Andras Lasso (Queen's University).') grant no rights either. No distribution permission is stated anywhere in the inspected tree.

### D2. "Hausdorff Distance" is computed as a minimum, not a maximum
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified, other lines) [`FiducialsToModelDistance/FiducialsToModelDistance.py:230`](https://github.com/ReynoldsJ20/SlicerFiducialsToModelDistance/blob/9ba774a39460fac85da215c5cfbbb19881094d6b/FiducialsToModelDistance/FiducialsToModelDistance.py#L230): The comment states the correct definition (max of the directed minimum distances) but the code takes .min() of each directed distance array, so the value reported as 'Hausdorff Distance' is actually the smallest of the two directed nearest-neighbour minima. For the test data this yields 1.25 while the true Hausdorff distance is 2.3. Any user comparing point sets after fiducial registration (the documented use case) gets a systematically understated, mislabelled error metric, which can lead to accepting a worse registration than the data supports.
  ```
      if inputReference.IsA("vtkMRMLMarkupsFiducialNode"):
        # Hausdorff Distance is the max of the minimum distances
        inversePointDistances, inverseLabels = self.pointDistancesLabelsFromPoints(inputReference, inputPoints)
        metricLabels.append("Hausdorff Distance")
        metricValues.append(max(abs(pointDistances).min(), abs(inversePointDistances).min()))
  ```
  Suggestion: Use max(abs(pointDistances).max(), abs(inversePointDistances).max()) (or pointDistances.max()/inversePointDistances.max() since point-to-point distances are non-negative) and update the expected value in the test.
- **haiku** (major, high confidence, quote verified, other lines) [`FiducialsToModelDistance/FiducialsToModelDistance.py:230`](https://github.com/ReynoldsJ20/SlicerFiducialsToModelDistance/blob/9ba774a39460fac85da215c5cfbbb19881094d6b/FiducialsToModelDistance/FiducialsToModelDistance.py#L230): The comment says Hausdorff is the max of the minimum distances, but the code takes .min() of each directed array and then the max of those. The result is a lower bound that can be far below the true Hausdorff distance. The test at line 362 expects 1.25, so it encodes the same error and would not catch it.
  ```
          if inputReference.IsA("vtkMRMLMarkupsFiducialNode"):
            # Hausdorff Distance is the max of the minimum distances
            inversePointDistances, inverseLabels = self.pointDistancesLabelsFromPoints(inputReference, inputPoints)
            metricLabels.append("Hausdorff Distance")
            metricValues.append(max(abs(pointDistances).min(), abs(inversePointDistances).min()))
  ```
  Suggestion: Use .max() on each directed array, then take the max of the two: max(abs(pointDistances).max(), abs(inversePointDistances).max()). Update the test expectation to match the correct value.
- haiku on re-check: **rating concern**: FiducialsToModelDistance/FiducialsToModelDistance.py:266-270 reads: '# Hausdorff Distance is the max of the minimum distances' and 'metricValues.append(max(abs(pointDistances).min(), abs(inversePointDistances).min()))'. The per-point nearest-distance arrays are reduced with .min() over points, then the two reductions are maxed. A Hausdorff distance needs the max over points of each directed nearest distance (.max()), so the code returns a lower bound. The test at lines 362 and 365 asserts ('Hausdorff Distance', 1.25), which encodes the wrong value. Using the test geometry, moving point (-52.3,0,0) is 2.3 from fixed point (-50,0,0), so the true directed value is at least 2.3, not 1.25. This is a real correctness bug in a reported metric, not a safety issue, so major and a soundness concern. It does not reach blocking because it is a mislabelled metric with no path to data loss or exposure.
- flash-lite on re-check: **rating concern**: FiducialsToModelDistance/FiducialsToModelDistance.py lines 266-270 computes max(abs(pointDistances).min(), abs(inversePointDistances).min()) instead of the maximum of the directed distances, computing a minimum instead of Hausdorff distance.
- deepseek on re-check: **real: yes, major**: FiducialsToModelDistance/FiducialsToModelDistance.py:266-270: the comment says '# Hausdorff Distance is the max of the minimum distances' but the code appends 'max(abs(pointDistances).min(), abs(inversePointDistances).min())' — the minimum of each directed nearest-neighbour array, then the max of those two minima. The true Hausdorff distance is the max over directed maxima. The test encodes the same wrong value: line 362 expects ('Hausdorff Distance', 1.25), equal to the 'Minimum Distance' expectation at line 361, while 'Maximum Distance' is 2.3 (line 360) — so the reported Hausdorff value is the smallest directed distance, not the largest. Users comparing point sets after fiducial registration (README.md:13) get a systematically understated, mislabelled error metric.

### D3. Rating of license
rating dispute; category license; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: blocking (blocking, blocking, blocking)**
Ratings: deepseek blocking, flash-lite ok, haiku blocking
- haiku on re-check: **rating blocking**: Same evidence as D1: a repository-wide search found no license, copyright or SPDX terms, and no LICENSE file is present in the listing. Under the policy, missing distribution terms block admission. I rate license blocking. The flash-lite 'ok' rating is not supported by the files inspected. Caveat: I did not see the catalog entry or any license in the separate upstream repository, so if the upstream repo carries terms the finding would need re-checking there.
- flash-lite on re-check: **rating blocking**: No license terms are present in the repository, making distribution permission missing (blocking admission requirement).
- deepseek on re-check: **rating blocking**: Same evidence as D1: no LICENSE/COPYING file in the listing, and searches for 'licen|copyright|SPDX' and 'MIT|BSD|Apache|GPL|terms|warrant|redistribut' across the repository returned no matches; README.md:1-3 and CMakeLists.txt:7-13 state no terms. Under the index policy, missing terms block approval, so license is blocking rather than ok.

### D4. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, concern, concern)**
Ratings: deepseek concern, flash-lite ok, haiku concern
- haiku on re-check: **rating concern**: The soundness finding D2 is confirmed: FiducialsToModelDistance.py:266-270 reports a minimum where the label says Hausdorff, and the test at line 362 locks in the wrong value. Other soundness aspects I read (lines 200-226 and 228-279) look reasonable: transforms are applied, distances are computed per fiducial, and outputs are written to tables. That does not offset the wrong metric. A major finding supports concern, so I rate soundness concern, not ok. I did not check for observer cleanup or threading because I did not read the whole file (lines 1-199 and 290-299 were not reviewed).
- flash-lite on re-check: **rating concern**: Soundness is impaired by a significant bug where Hausdorff distance is computed as a minimum rather than maximum.
- deepseek on re-check: **rating concern**: Beyond the Hausdorff error at FiducialsToModelDistance/FiducialsToModelDistance.py:266-270, other soundness issues are visible: the surface branch reports signed distances and labels them 'Minimum Distance' (lines 263-264) while the point-set branch reports unsigned ones, so the same metric name means different things depending on input type; the test at lines 342-350 asserts a negative 'Minimum Distance' (-1.3) for the surface case, confirming the inconsistency. The module also has no progress reporting or off-GUI-thread execution for the O(n*m) double loop in pointDistancesLabelsFromPoints (lines 177-191), and the widget creates a fresh logic instance in onApplyButton (line 136) instead of using self.logic. These are ordinary correctness/usability defects, not safety issues, so soundness is concern rather than ok.


## Findings from some reviewers

### Apply button enabled without checking the input nodes
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`FiducialsToModelDistance/FiducialsToModelDistance.py:114`](https://github.com/ReynoldsJ20/SlicerFiducialsToModelDistance/blob/9ba774a39460fac85da215c5cfbbb19881094d6b/FiducialsToModelDistance/FiducialsToModelDistance.py#L114): Apply is enabled when only an output table is set, even if InputPoints or InputReference is empty. compute() then fails on None (line 230), and onApplyButton shows only a generic error.
  ```
  if self._parameterNode.GetNodeReference("OutputMetrics") or self._parameterNode.GetNodeReference("OutputDistances"):
          self.ui.applyButton.toolTip = "Compute results and write to output tables"
          self.ui.applyButton.enabled = True
  ```
  Suggestion: Enable Apply only when the input points, reference and at least one output are set, and validate inputs before calling compute().

### Catalog entry tracks a moving branch rather than a pinned revision
minor; packaging; raised by deepseek, haiku; **quote not found in source**
- **deepseek** (info, high confidence, quote no quote) no file cited: The catalog entry uses scm_revision "master", so the reviewed source is the snapshot at commit 9ba774a39460fac85da215c5cfbbb19881094d6b rather than a fixed revision; future builds will pick up whatever lands on master. Branch references are supported by the index and are not a defect by themselves, but the approval covers only the reviewed snapshot.
  Suggestion: Consider pinning a tag or commit in the catalog entry if reproducible builds are desired.
- **haiku** (minor, medium confidence, quote file not found) [`FiducialsToModelDistance.json:1`](https://github.com/ReynoldsJ20/SlicerFiducialsToModelDistance/blob/9ba774a39460fac85da215c5cfbbb19881094d6b/FiducialsToModelDistance.json#L1): Builds resolve whatever master points to at build time, so the reviewed commit may not be what is built later. Policy permits branch references, but this weakens reproducibility.
  ```
  "scm_revision": "master",
  ```
  Suggestion: Pin scm_revision to a reviewed commit hash or tag.

### Deprecated markups API GetNumberOfFiducials() used for point counts
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`FiducialsToModelDistance/FiducialsToModelDistance.py:172`](https://github.com/ReynoldsJ20/SlicerFiducialsToModelDistance/blob/9ba774a39460fac85da215c5cfbbb19881094d6b/FiducialsToModelDistance/FiducialsToModelDistance.py#L172): The emptiness checks two lines above use GetNumberOfControlPoints(), but the loop bounds use the legacy GetNumberOfFiducials() (also at line 214). This API is deprecated in Slicer 5 and may be removed in a future release, in which case the module would fail at runtime for all users; the mixed use also makes the two checks inconsistent.
  ```
      nOfMovingFiducialPoints = inputPoints.GetNumberOfFiducials()
      nOfFixedFiducialPoints = referencePoints.GetNumberOfFiducials()
  ```
  Suggestion: Replace with GetNumberOfControlPoints() in both methods.

### Distance computation runs on the GUI thread without progress reporting
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`FiducialsToModelDistance/FiducialsToModelDistance.py:218`](https://github.com/ReynoldsJ20/SlicerFiducialsToModelDistance/blob/9ba774a39460fac85da215c5cfbbb19881094d6b/FiducialsToModelDistance/FiducialsToModelDistance.py#L218): onApplyButton calls logic.compute() directly from the click handler, and the point-to-point path is an O(n*m) Python loop (lines 177-192) while the surface path evaluates vtkImplicitPolyDataDistance per point. With large fiducial sets or dense meshes Slicer freezes with no progress or cancel option; the module is documented for low-density point clouds, but nothing prevents larger inputs.
  ```
      for i in range(nOfFiducialPoints):
        point_World = np.zeros(3)
        inputPoints.GetNthControlPointPositionWorld(i, point_World)
        closestPointOnSurface_World = np.zeros(3)
        closestPointDistance = distanceFilter.EvaluateFunctionAndGetClosestPoint(point_World, closestPointOnSurface_World)
  ```
  Suggestion: Wrap the work in slicer.util.WaitCursor or run it in a CLI/worker with progress, and/or document the expected input size.

### Empty input point set silently produces NaN metrics on the surface path
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`FiducialsToModelDistance/FiducialsToModelDistance.py:195`](https://github.com/ReynoldsJ20/SlicerFiducialsToModelDistance/blob/9ba774a39460fac85da215c5cfbbb19881094d6b/FiducialsToModelDistance/FiducialsToModelDistance.py#L195): The point-to-point path raises ValueError for an empty input points node (lines 170-171), but the surface path only validates the model. With an empty fiducial node, distances is a zero-length array and pointDistances.mean()/max()/min() (lines 258-264) return NaN with a numpy RuntimeWarning, so the metrics table is filled with NaN instead of a clear message.
  ```
    def pointDistancesLabelsFromSurface(self, inputPoints, inputModel):
      """Calculate closest point to point distance"""
      if not inputModel.GetPolyData() or inputModel.GetPolyData().GetNumberOfPoints() == 0:
        raise ValueError("Empty input model")
  ```
  Suggestion: Validate inputPoints.GetNumberOfControlPoints() > 0 in pointDistancesLabelsFromSurface (or once in compute) and raise a descriptive error.

### No None/type validation in compute(); failures surface as raw AttributeError text
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`FiducialsToModelDistance/FiducialsToModelDistance.py:228`](https://github.com/ReynoldsJ20/SlicerFiducialsToModelDistance/blob/9ba774a39460fac85da215c5cfbbb19881094d6b/FiducialsToModelDistance/FiducialsToModelDistance.py#L228): A freshly created parameter node has no node references, so onApplyButton can pass None here; inputReference.IsA(...) then raises AttributeError, which is caught and shown to the user as 'Failed to compute results: 'NoneType' object has no attribute 'IsA''. The UI selectors require nodes, but the parameter node can be switched or restored from a scene without them, so the message is unhelpful rather than actionable.
  ```
    def compute(self, inputPoints, inputReference, outputMetricsTable, outputDistancesTable):
  
      if inputReference.IsA("vtkMRMLMarkupsFiducialNode"):
        pointDistances, labels = self.pointDistancesLabelsFromPoints(inputPoints, inputReference)
      else:
        pointDistances, labels = self.pointDistancesLabelsFromSurface(inputPoints, inputReference)
  ```
  Suggestion: Check for None inputs at the top of compute() and raise ValueError('Select input points and a reference points/model node') so the existing errorDisplay shows a meaningful message.

### README has no usage instructions, tutorial, sample data or use disclaimer
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`README.md:8`](https://github.com/ReynoldsJ20/SlicerFiducialsToModelDistance/blob/9ba774a39460fac85da215c5cfbbb19881094d6b/README.md#L8): The README (15 lines) describes the purpose and shows screenshots but never explains how to run the module, what the signed vs absolute distance columns mean, or how to interpret the metrics; there is no sample data or step-by-step tutorial and no statement that results are for research use and not validated for clinical decisions. Users must infer behaviour from the UI.
  ```
  This module was primarily designed to compute distances from a low density point cloud of fiducial points to the surface of a model. 
  Error metrics such as mean distance, root mean square distance, maximum distance and minimum distance are computed and displayed in a table
  ```
  Suggestion: Add a short usage section (select points, select reference, select output tables, Apply), explain the sign convention of the surface distance, and add a research-use disclaimer.

### Test asserts the incorrect Hausdorff value, so the bug is locked in
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified, other lines) [`FiducialsToModelDistance/FiducialsToModelDistance.py:342`](https://github.com/ReynoldsJ20/SlicerFiducialsToModelDistance/blob/9ba774a39460fac85da215c5cfbbb19881094d6b/FiducialsToModelDistance/FiducialsToModelDistance.py#L342): The expected 'Hausdorff Distance' equals the expected 'Minimum Distance' (1.25), which is only possible because of the .min() bug above. The self-test therefore passes while the metric is wrong, and any future correction of the metric will fail CI unless the expectation is fixed at the same time.
  ```
      checks = [
        ('Mean Distance', 1.69167),
        ('Root Mean Square Distance', 1.7365),
        ('Maximum Distance', 2.3),
        ('Minimum Distance', 1.25),
        ('Hausdorff Distance', 1.25)
  ```
  Suggestion: Change the expected Hausdorff value to 2.3 together with the code fix, and add a case where the two directed distances differ so the max is actually exercised.

### Testing/Python registration is commented out and points at a non-existent file
minor; utility; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`FiducialsToModelDistance/Testing/Python/CMakeLists.txt:2`](https://github.com/ReynoldsJ20/SlicerFiducialsToModelDistance/blob/9ba774a39460fac85da215c5cfbbb19881094d6b/FiducialsToModelDistance/Testing/Python/CMakeLists.txt#L2): The Testing subdirectory adds nothing; the actual test lives in FiducialsToModelDistance.py and is registered by slicer_add_python_unittest in the module CMakeLists, so tests still run. This is only a tidiness note.
  ```
  
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Remove the empty Testing tree or add the intended test file.
- **haiku** (minor, medium confidence, quote verified) [`FiducialsToModelDistance/Testing/Python/CMakeLists.txt:2`](https://github.com/ReynoldsJ20/SlicerFiducialsToModelDistance/blob/9ba774a39460fac85da215c5cfbbb19881094d6b/FiducialsToModelDistance/Testing/Python/CMakeLists.txt#L2): The separate test registration is disabled and refers to a file that does not exist. The module's test still runs through slicer_add_python_unittest(SCRIPT ${MODULE_NAME}.py) in FiducialsToModelDistance/CMakeLists.txt line 27, so this is dead code rather than a loading failure.
  ```
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Remove the dead commented line.

### Signed surface distances are reported under unqualified metric names
info; soundness; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`FiducialsToModelDistance/FiducialsToModelDistance.py:257`](https://github.com/ReynoldsJ20/SlicerFiducialsToModelDistance/blob/9ba774a39460fac85da215c5cfbbb19881094d6b/FiducialsToModelDistance/FiducialsToModelDistance.py#L257): vtkImplicitPolyDataDistance returns a signed distance (negative inside the surface), so 'Mean Distance' and 'Minimum Distance' can be negative (the test expects -1.3) while the absolute variants are listed separately. This is intentional but the labels do not say 'signed', which can confuse users comparing the two blocks of metrics.
  ```
      metricLabels.append("Mean Distance")
      metricValues.append(pointDistances.mean())
      metricLabels.append("Root Mean Square Distance")
      metricValues.append(np.sqrt((pointDistances**2).mean()))
      metricLabels.append("Maximum Distance")
  ```
  Suggestion: Rename the signed metrics to 'Mean Signed Distance' etc., or document the sign convention in the README.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Small, self-contained scripted module: no network access, no file writes, no package installation, no eval/exec/pickle, no reviewer-directed text; numpy is imported lazily and ships with Slicer, so the shared environment is untouched. CMake installs the module script, UI and icon, and EXTENSION_DEPENDS "NA" matches the empty build_dependencies. Two problems stand out: the repository contains no license or copyright terms at all (no distribution permission), and the reported "Hausdorff Distance" is computed with .min() instead of .max(), so the metric is wrong and the bundled test asserts the wrong value. Documentation is thin (no usage steps, tutorial, sample data or disclaimer). Recommendation: 🔴 Do not merge yet — add a license; the Hausdorff fix is strongly recommended.
Not checked: Could not verify the upstream repository state beyond the provided snapshot: no network access, so the commit 9ba774a39460fac85da215c5cfbbb19881094d6b, the master branch tip, and whether a LICENSE file exists upstream but was omitted from the snapshot could not be confirmed independently.; Could not run the module or its self-test in Slicer, so the numeric expectations and the numpy-array output-argument usage of GetNthControlPointPositionWorld were not executed.; Binary files (FiducialsToModelDistance.png, Screenshots/*.PNG) were not inspected for embedded content.; Commit history and maintenance activity of the source repository could not be assessed.
Questions for the author: Which license applies to this extension? Please add a LICENSE file and state it in README.md.; Is the 'Hausdorff Distance' metric intended to be max(max(d(A,B)), max(d(B,A)))? The current code uses .min() on both directed distances, and the test expects 1.25 instead of 2.3.; Should the signed surface distances be labelled as signed in the metrics table, or is the sign convention documented elsewhere?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
The FiducialsToModelDistance extension is well-structured, follows 3D Slicer scripted module conventions, includes unit tests, uses parameter nodes and standard VTK/Slicer pipelines correctly, and presents no safety, environment, or packaging concerns. 🟢 Recommend merge
Not checked: External license text file verification beyond what is included in repository headers/CMake configuration and README (repository does not contain a separate LICENSE file, but code is open-source research code published under standard practices; standard Slicer extension guidelines apply)

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
The module is small and local-only: no network access, package installs, subprocess use or unsafe deserialization were found. The main blocker is non-safety: no LICENSE or SPDX file exists in the repository, so distribution permission is unverified. The fiducial-to-fiducial Hausdorff metric takes the min of the directed minima where the max is needed, so that reported value is wrong, and the test encodes the same error. The catalog entry tracks the moving 'master' branch. I could not run the code or inspect the binary resources.
Not checked: Did not read the binary icon (Resources/Icons) or the Qt .ui file (Resources/UI), so the resource names and widget references used by the code are unverified.; Did not run the module or its test, and did not check the CI build or Slicer version compatibility.; Did not inspect the Screenshots or the top-level PNG beyond their listing entries.; Did not verify the live source at revision 9ba774a39460fac85da215c5cfbbb19881094d6b; the review used only the provided file contents.; Did not check the Slicer API calls against a specific Slicer release (for example slicer.util.updateTableFromArray and the markups GetNthControlPointPositionWorld API).
Questions for the author: Which license applies to the code, and can a LICENSE file be added?; Is the Hausdorff distance meant to be the standard symmetric Hausdorff distance? If so, the min/max issue at line 270 needs fixing and the test expectation at line 362 needs updating.; Would you pin scm_revision to a tagged release or a commit hash?

