# AI review: T1_ECVMapping

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/RivettiLuciano/SlicerT1_ECVMapping.git at commit `bb4113152caf953ef18ef0ce31ae38dc0cdff2f1`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-06T09:47:59Z; cost $0.04

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | ok | ok | concern |
| packaging | minor | ok | ok |
| license | ok | minor | concern |
| soundness | concern | ok | concern |
| utility | minor | ok | minor |
| **overall** | minor issues | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: A 3D Slicer scripted module for cardiac quantitative MRI: it fits a Look-Locker signal model to multi-volume (multi-frame) Look-Locker acquisitions to produce Native and post-contrast T1 maps, then combines them with a haematocrit value and blood T1 values to compute an Extracellular Volume (ECV) map, with ROI statistics via Segment Statistics. It targets cardiac radiologists/physicists and researchers doing myocardial tissue characterisation.
- **flash-lite**: T1 & ECV Mapping is a 3D Slicer extension that computes Native and Post-contrast cardiac T1 mapping from Look Locker sequences and generates Extracellular Volume (ECV) maps.
- **haiku**: A 3D Slicer scripted module for cardiac Look-Locker T1 mapping (native and post-contrast), ECV map creation, and ROI statistics, aimed at cardiac imaging researchers. The catalog entry points to the master branch of the author's GitHub repository, with no build dependencies.

## Disagreements (start here)

### D1. Hacky reference-count manipulation on a MRML node collection
single; category soundness; raised by haiku; outcome after cross-examination: **not re-checked**
- **haiku** (major, medium confidence, quote verified) [`T1_ECVMapping/T1_ECVMapping.py:515`](https://github.com/RivettiLuciano/SlicerT1_ECVMapping/blob/bb4113152caf953ef18ef0ce31ae38dc0cdff2f1/T1_ECVMapping/T1_ECVMapping.py#L515): setupVolumeNodeViewLayout decrements the reference count of a collection returned by GetNodesByClass, then takes the first item as the layout node. This is undocumented VTK memory handling and can free or leak objects. It also runs on every view refresh and on construction, and it forces the layout to two-over-two for the user.
  ```
        layoutNodes = slicer.mrmlScene.GetNodesByClass('vtkMRMLLayoutNode')
        layoutNodes.SetReferenceCount(layoutNodes.GetReferenceCount()-1)
        layoutNodes.InitTraversal()
        layoutNode = layoutNodes.GetNextItemAsObject()
        layoutNode.SetViewArrangement(slicer.vtkMRMLLayoutNode.SlicerLayoutTwoOverTwoView)
  ```
  Suggestion: Use slicer.app.layoutManager().setLayout(slicer.vtkMRMLLayoutNode.SlicerLayoutTwoOverTwoView) instead, and only change the layout on explicit user action.

### D2. No explicit license file or distribution grant for the extension code
severity dispute; category license; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (info, medium confidence, quote verified) [`README.md:60`](https://github.com/RivettiLuciano/SlicerT1_ECVMapping/blob/bb4113152caf953ef18ef0ce31ae38dc0cdff2f1/README.md#L60): T1 and ECV values are used clinically for myocardial tissue characterisation, but the README contains no statement that the module is for research use and not a validated medical device, and no reference validation of the produced values against a reference standard.
  ```
  # License
  
  This Module is in agreement with the [Slicer License](https://github.com/Slicer/Slicer/blob/master/License.txt)
  ```
  Suggestion: Add a short research-use-only disclaimer and, if available, a validation note (phantom or comparison study) for the T1/ECV values.
- **flash-lite** (minor, high confidence, quote verified) [`README.md:62`](https://github.com/RivettiLuciano/SlicerT1_ECVMapping/blob/bb4113152caf953ef18ef0ce31ae38dc0cdff2f1/README.md#L62): The repository does not contain a dedicated LICENSE file, instead referencing the Slicer License in the README. While Slicer extensions are often dual-licensed or under similar terms, lacking an explicit LICENSE file in the source repository can make distribution terms ambiguous.
  ```
  This Module is in agreement with the [Slicer License](https://github.com/Slicer/Slicer/blob/master/License.txt)
  ```
  Suggestion: Add a standard LICENSE file (e.g. MIT or Apache 2.0 or Slicer License text) to the source repository.
- **haiku** (major, high confidence, quote verified) [`README.md:60`](https://github.com/RivettiLuciano/SlicerT1_ECVMapping/blob/bb4113152caf953ef18ef0ce31ae38dc0cdff2f1/README.md#L60): The repository listing contains no LICENSE file. The only statement is README.md line 62 saying the module is 'in agreement with the Slicer License', which does not clearly state the terms under which third parties may use or redistribute this author's code. The index policy requires explicit distribution permission, so this needs clarification before listing.
  ```
  # License
  
  This Module is in agreement with the [Slicer License](https://github.com/Slicer/Slicer/blob/master/License.txt)
  ```
  Suggestion: Add a LICENSE file in the repository root with an explicit open-source license (for example BSD or Apache, matching Slicer's) and reference it in the README.

### D3. Slice-index bugs when returning mismatched volumes
single; category soundness; raised by haiku; outcome after cross-examination: **not re-checked**
- **haiku** (major, medium confidence, quote verified) [`T1_ECVMapping/T1_ECVMapping.py:624`](https://github.com/RivettiLuciano/SlicerT1_ECVMapping/blob/bb4113152caf953ef18ef0ce31ae38dc0cdff2f1/T1_ECVMapping/T1_ECVMapping.py#L624): In MatchMatrixs, the returned arrays use the loop variable k left over from an earlier loop instead of the intended count, and the first-axis slice is cut using an in-plane dimension. Line 627 cuts axis 0 using DimE[1]/DimN[1] (row count). Lines 638 and 646 use k from the previous for loop, which equals DimN[0]-1 or DimE[0]-1 rather than a matched slice count. Results can have mismatched slice counts or wrong rows, silently producing an incorrect ECV map.
  ```
        if (DimE[1:3] == DimN[1:3]):
          k = min([DimE[1],DimN[1]])
          T1_ECVMappingLogic.setupNodeFromNode(self,self.ECVMapNode , self.NativeT1_Selector.currentNode())
          return [T1Native_Matrix[:k,:,:],T1Enhanced_Matrix[:k,:,:]]
  ```
  Suggestion: Compute the common slice count explicitly (min of DimN[0], DimE[0]) and slice both arrays on that axis; avoid reusing loop variables across branches. Add a unit test with mismatched shapes.

### D4. scipy.interpolate.interp2d is removed in recent SciPy, breaking the mismatched-geometry path
single; category soundness; raised by haiku; outcome after cross-examination: **not re-checked**
- **haiku** (major, medium confidence, quote verified) [`T1_ECVMapping/T1_ECVMapping.py:633`](https://github.com/RivettiLuciano/SlicerT1_ECVMapping/blob/bb4113152caf953ef18ef0ce31ae38dc0cdff2f1/T1_ECVMapping/T1_ECVMapping.py#L633): MatchMatrixs calls interpolate.interp2d when the in-plane dimensions differ. interp2d was deprecated and removed in SciPy 1.14, so with a Slicer build that ships newer SciPy, ECV creation fails with AttributeError on this path. Users with matched geometry are not affected.
  ```
        if DimE[1] > DimN[1]:  ## I concidered a square image
          T1Nreshaped = np.zeros(DimE)
          for k in range(DimN[0]):
            f = interpolate.interp2d(iN, jN, np.nan_to_num(T1Native_Matrix[k,:,:]), fill_value = 0)
  ```
  Suggestion: Replace interp2d with scipy.interpolate.RegularGridInterpolator or map_coordinates, and test the path with mismatched geometries.

### D5. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: ok (2 of 3)**
Ratings: deepseek ok, flash-lite ok, haiku concern

### D6. Rating of license
rating dispute; category license; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (ok, minor, concern)**
Ratings: deepseek ok, flash-lite minor, haiku concern

### D7. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern


## Findings from some reviewers

### Automated test is a stub that always passes
minor; utility; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`T1_ECVMapping/T1_ECVMapping.py:1046`](https://github.com/RivettiLuciano/SlicerT1_ECVMapping/blob/bb4113152caf953ef18ef0ce31ae38dc0cdff2f1/T1_ECVMapping/T1_ECVMapping.py#L1046): The registered unittest (T1_ECVMapping/CMakeLists.txt line 27) only displays 'Test passed!' and exercises no code, so the extension's CI gives no signal about whether the T1 fitting or ECV math still works. T1_ECVMapping/Testing/Python/CMakeLists.txt also has its test registration commented out.
  ```
  def runTest(self):
      """Currently no testing functionality.
      """
      self.setUp()
      self.test_SegmentEditor1()
  ```
  Suggestion: Add a test that loads a small synthetic multi-volume with known T1 and checks the recovered T1 within tolerance, plus an ECV check with known inputs.
- **haiku** (minor, high confidence, quote verified) [`T1_ECVMapping/T1_ECVMapping.py:1052`](https://github.com/RivettiLuciano/SlicerT1_ECVMapping/blob/bb4113152caf953ef18ef0ce31ae38dc0cdff2f1/T1_ECVMapping/T1_ECVMapping.py#L1052): The Python test is a stub that calls delayDisplay and asserts nothing, and the CMake test registration is commented out. The module has no regression check for the T1 fit or the ECV formula, so regressions in the numerical code would not be caught.
  ```
      def test_SegmentEditor1(self):
        """Add test here later.
        """
        self.delayDisplay("Starting the test")
        self.delayDisplay('Test passed!')
  ```
  Suggestion: Add a unit test with a synthetic Look-Locker signal of known T1, check the fitted value, and enable the ctest registration.

### Bare except blocks silently swallow errors, including fit failures
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified, other lines) [`T1_ECVMapping/T1_ECVMapping.py:75`](https://github.com/RivettiLuciano/SlicerT1_ECVMapping/blob/bb4113152caf953ef18ef0ce31ae38dc0cdff2f1/T1_ECVMapping/T1_ECVMapping.py#L75): Any exception (bad seed, singular covariance, wrong array length) is caught and retried with the next seed; after the last seed the function returns None, which is written into the T1 map as NaN and later replaced by a neighbour median (FilterNoneValues). The user is never told that fitting failed for a region, so a poor-quality T1/ECV map looks like a valid one. Similar bare excepts at lines 320, 349, 472, 1002 and 1025 hide node-lookup and DICOM-tag failures.
  ```
  try:
          [A,B,Ts,c],cov = curve_fit(self.Signal,TT,S_ij,Seed)
        T1 = self.TsToT1(A,B*np.exp(DeltaT/Ts),Ts)
      # dT1 = self.SigmaT1(A,B,Ts,DeltaT,cov)
          if  Min<T1<Max:
              return T1
  ```
  Suggestion: Catch specific exceptions, count failures, and report the number of unfitted voxels to the user (e.g. via slicer.util.warningDisplay or the status bar) instead of silently substituting values.

### Catalog revision is a moving branch name
minor; packaging; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`CMakeLists.txt:11`](https://github.com/RivettiLuciano/SlicerT1_ECVMapping/blob/bb4113152caf953ef18ef0ce31ae38dc0cdff2f1/CMakeLists.txt#L11): scm_revision is 'master', so the installed build is whatever master holds when built. The reviewed source is not pinned, and later commits can change code without a new index review.
  ```
  set(EXTENSION_ICONURL "https://raw.github.com/RivettiLuciano/SlicerT1_ECVMapping/master/T1_ECVMapping.png")
  ```
  Suggestion: Pin scm_revision in the catalog entry to a tagged release or commit hash (the README already references release v1.0).

### ECV computation divides by user-entered values without validation
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`T1_ECVMapping/T1_ECVMapping.py:570`](https://github.com/RivettiLuciano/SlicerT1_ECVMapping/blob/bb4113152caf953ef18ef0ce31ae38dc0cdff2f1/T1_ECVMapping/T1_ECVMapping.py#L570): The spin boxes default to 0 (setRange(0,...) at lines 198-200), so if the user presses 'Create ECV Map' without entering blood T1 values, NT1B-ET1B is 0 and Factor becomes inf/nan; the resulting ECV map is then silently zeroed by the clipping at line 580, producing an all-zero map with no error message. A haematocrit of 100% likewise yields a zero factor.
  ```
  Haematocrit = self.SB_Haematocrit.value
      NT1B = self.SB_NBlodd.value
      ET1B = self.SB_EBlodd.value
      Factor = (100-Haematocrit)*(NT1B*ET1B/(NT1B-ET1B))
      epsilon = 0.1
  ```
  Suggestion: Validate that haematocrit is in a plausible range (e.g. 20-60%) and that NT1B != ET1B and both are > 0 before computing, and show an explicit error otherwise.

### Global Slicer view state altered on widget construction
minor; environment; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`T1_ECVMapping/T1_ECVMapping.py:64`](https://github.com/RivettiLuciano/SlicerT1_ECVMapping/blob/bb4113152caf953ef18ef0ce31ae38dc0cdff2f1/T1_ECVMapping/T1_ECVMapping.py#L64): Constructing the widget clears background and foreground volumes on every slice composite node, links all slice views, and turns on scalar bars for all slice annotations. These changes affect the user's other work in the same session, even when the user only opened the module to look at it.
  ```
        self.ResetSliceViews()
        self.LinkSlices()
        self.ColorBarEnabled()
  ```
  Suggestion: Move these side effects into explicit user actions (for example the Refresh views button), and restore the prior state when possible.

### Heavy computation on GUI thread with no progress feedback; ECV values silently clipped
minor; soundness; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`T1_ECVMapping/T1_ECVMapping.py:579`](https://github.com/RivettiLuciano/SlicerT1_ECVMapping/blob/bb4113152caf953ef18ef0ce31ae38dc0cdff2f1/T1_ECVMapping/T1_ECVMapping.py#L579): Per-voxel curve_fit runs in a nested Python loop on the GUI thread (lines 1008-1013), so Slicer appears frozen for minutes. ECV values outside 0-100 are silently set to 0 (line 580), which hides fit failures and can bias the mean in statistics.
  ```
        self.ECV_Matrix = np.nan_to_num(self.ECV_Matrix)
        self.ECV_Matrix[ np.logical_or(self.ECV_Matrix<0 , self.ECV_Matrix>100) ] = 0
  ```
  Suggestion: Report the fraction of clipped voxels to the user, use NaN instead of 0 for invalid values, and consider a progress dialog or worker thread.

### Heavy third-party imports at module import time
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`T1_ECVMapping/T1_ECVMapping.py:7`](https://github.com/RivettiLuciano/SlicerT1_ECVMapping/blob/bb4113152caf953ef18ef0ce31ae38dc0cdff2f1/T1_ECVMapping/T1_ECVMapping.py#L7): scipy.optimize, pydicom, DataProbeLib and SegmentStatistics are imported when the module is loaded rather than inside the functions that use them. This slows module startup and makes the module fail to load entirely if any of these (e.g. pydicom) is unavailable, instead of failing only when the feature is used. Slicer convention is to keep heavy imports inside functions.
  ```
  import numpy as np
  from scipy.optimize import curve_fit
  import pydicom
  import slicer
  import DataProbeLib
  import SegmentStatistics
  ```
  Suggestion: Move `from scipy.optimize import curve_fit`, `from scipy import interpolate`, `import pydicom`, `import DataProbeLib` and `import SegmentStatistics` into the methods that use them (FitSignal/run, MatchMatrixs, GetDicomFromNode, ColorBarEnabled, statistics.onApplySButton).
- **haiku** (info, low confidence, quote verified) [`T1_ECVMapping/T1_ECVMapping.py:8`](https://github.com/RivettiLuciano/SlicerT1_ECVMapping/blob/bb4113152caf953ef18ef0ce31ae38dc0cdff2f1/T1_ECVMapping/T1_ECVMapping.py#L8): The module imports DataProbeLib, SegmentStatistics, and pydicom at top level, but parent.dependencies is empty. Slicer usually ships these, but the dependency on pydicom is not declared, and loading the module at startup pays the import cost for all of them.
  ```
  from scipy.optimize import curve_fit
  import pydicom
  import slicer
  import DataProbeLib
  import SegmentStatistics
  ```
  Suggestion: Declare SegmentStatistics in parent.dependencies, and consider moving the scipy and pydicom imports into the functions that use them.

### No clinical-use disclaimer or validation information
minor; utility; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`README.md:6`](https://github.com/RivettiLuciano/SlicerT1_ECVMapping/blob/bb4113152caf953ef18ef0ce31ae38dc0cdff2f1/README.md#L6): The module computes T1 and ECV values used for clinical fibrosis assessment, but the README and help text give no disclaimer that it is for research use only and no validation data or accuracy figures are provided. Users could rely on the numbers clinically without understanding the limits.
  ```
  T1 & ECV Mapping can be used to monitor fibrotic tissue since it provides four views in which the user can simultaneously see the Native and late contrast-enhanced T1 mapping, the ECV map and the viability sequence.
  ```
  Suggestion: Add a research-use-only disclaimer, the method reference and its limits, and a validation or sample-data description.

### Per-voxel curve fitting runs on the GUI thread with no progress or cancellation
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`T1_ECVMapping/T1_ECVMapping.py:1008`](https://github.com/RivettiLuciano/SlicerT1_ECVMapping/blob/bb4113152caf953ef18ef0ce31ae38dc0cdff2f1/T1_ECVMapping/T1_ECVMapping.py#L1008): onApplyButton (line 434) calls this loop synchronously from the Qt slot, so Slicer's UI is frozen for the whole fit (the code itself warns 'It could take a few minutes', line 440). There is no progress bar, no way to cancel, and no qSlicerApplication.processEvents, so users may think Slicer has hung and force-quit, losing their scene.
  ```
  for k in range(MvImg.shape[0]):
        mx = np.max(MvImg[k,:,:,:])/10
        I,J = np.where(MvImg[k,:,:,-1]>mx)
        for i in range (len(I)):
            S_ij=MvImg[k,I[i],J[i],:]
            self.T1_Mapping[k,I[i],J[i]] = self.FitSignal(TT,S_ij,DeltaT,0)
  ```
  Suggestion: Run the fitting in a background thread (e.g. a ctk.ctkWorkflow/cli-style worker or slicer.util.createProgressDialog with processEvents) and report progress per slice with a cancel option.

### Unused template .ui file is installed as a module resource
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`T1_ECVMapping/Resources/UI/T1_ECVMapping.ui:15`](https://github.com/RivettiLuciano/SlicerT1_ECVMapping/blob/bb4113152caf953ef18ef0ce31ae38dc0cdff2f1/T1_ECVMapping/Resources/UI/T1_ECVMapping.ui#L15): The committed UI file is the untouched ScriptedLoadableModule template (Apply button, Thresholding/Advanced collapsible buttons, parameter node selector) and is registered in T1_ECVMapping/CMakeLists.txt lines 9-12, but the widget builds its whole interface in code (setup(), lines 70-128) and never loads this .ui. It is dead weight that misleads anyone reading the module and could confuse future maintenance.
  ```
  <widget class="QPushButton" name="applyButton">
       <property name="enabled">
        <bool>false</bool>
       </property>
       <property name="toolTip">
        <string>Run the algorithm.</string>
  ```
  Suggestion: Either remove the .ui from MODULE_PYTHON_RESOURCES and delete the file, or actually build the panel from it.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): minor issues
No security or environment problems: the module is pure local computation (numpy/scipy curve fitting, pydicom tag reading), no network, no pip installs, no subprocess, no file deletion, no obfuscation, and no text aimed at reviewers. Packaging is essentially fine (CMake installs the single .py plus icon/UI; EXTENSION_DEPENDS "NA" matches empty build_dependencies), though the committed UI file is the unused template and the test is a stub. License is stated in the README as the Slicer (BSD-style) license, which permits distribution. The main weaknesses are soundness/utility: heavy imports at module import, long fitting loops on the GUI thread with no progress or cancellation, several bare `except:` blocks that silently swallow errors, and no validation of the T1/ECV output. Non-blocking.
Not checked: The exact source revision: the catalog entry pins scm_revision "master" (a moving branch), so the code reviewed here is the snapshot provided at commit bb4113152caf953ef18ef0ce31ae38dc0cdff2f1; I could not verify that this commit is the current tip of master or that it exists in the remote repositor; No LICENSE file is present in the repository tree; the license is asserted only in README.md line 62, so I could not verify the full license text shipped with the extension.; The sample data archive (Sample1.zip) and the YouTube tutorial linked from README.md were not inspected.; I could not run the module or its tests, so runtime behaviour (fitting accuracy, ECV values, UI layout) is assessed by reading code only.; The binary PNG assets (icon and screenshots) were not inspected beyond their presence and size.
Questions for the author: The catalog entry uses scm_revision "master" rather than a fixed commit; would you pin a tag or commit so that the reviewed code is what users get?; Could you add a LICENSE file to the repository root so the distribution terms are unambiguous, rather than only a README sentence?; Should the unused Resources/UI/T1_ECVMapping.ui template be removed, or is the panel intended to be built from it?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
The T1_ECVMapping extension is a well-structured 3D Slicer scripted module for cardiac T1 and ECV mapping. Code inspection reveals clean usage of Slicer APIs, NumPy, SciPy, and pydicom without any security, environment, or packaging concerns. The only minor issue is the lack of a standalone LICENSE file in the source repository (the README refers to the Slicer License). 🟢 Recommend merge.
Not checked: Runtime execution of curve fitting on complex DICOM multi-volume cardiac sequences

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
No malicious or network behavior found: the module only reads local DICOM/volume data and creates MRML nodes. Main issues are licensing (no LICENSE file; README only says it is "in agreement with the Slicer License"), a SciPy API that is removed in recent releases (interp2d), slice-index bugs in the resampling path, and invasive global view changes on widget construction. The test is a placeholder, and the catalog revision is the moving branch "master". Packaging and CMake structure look consistent. Recommend fixes before listing.
Not checked: Did not resolve the GitHub repository or the master revision; the commit examined is unknown and the source is limited to the file contents provided.; Did not check the .ui file (T1_ECVMapping/Resources/UI/T1_ECVMapping.ui) or the icon contents.; Did not verify the sample data (Sample1.zip) or the YouTube tutorial linked from the README.; Did not verify the numerical behavior of the fit or the SciPy version bundled with the target Slicer release.; Did not check CI or build results for the extension.

