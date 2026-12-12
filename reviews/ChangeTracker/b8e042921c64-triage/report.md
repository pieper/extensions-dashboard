# AI review: ChangeTracker

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/fedorov/ChangeTrackerPy.git at commit `b8e042921c64efb3104d2afb6426898e77f6a499`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-12T12:07:31Z; cost $0.06

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | concern |
| environment | ok | ok | minor |
| packaging | minor | ok | minor |
| license | blocking | blocking | blocking |
| soundness | concern | ok | concern |
| utility | minor | ok | concern |
| **overall** | needs fixes | needs fixes | needs fixes |

## What each reviewer says the extension does

- **deepseek**: ChangeTracker is a Slicer wizard module for quantifying subtle changes (e.g. tumour growth/shrinkage) between a baseline and a follow-up scan: the user selects two volumes, defines an ROI, thresholds a segmentation, optionally registers the scans with BRAINSFit, and runs a change-detection CLI metric that produces a colour-coded change map and a growth/shrinkage report. It targets researchers doing longitudinal volumetric comparison, and is listed at tier 1 (experimental).
- **flash-lite**: ChangeTracker is a 3D Slicer scripted module and wizard designed to quantify subtle anatomical and pathological changes between baseline and follow-up medical image scans.
- **haiku**: ChangeTracker is a Slicer scripted wizard (ChangeTracker/ChangeTracker.py and ChangeTrackerWizard/) that guides a user through baseline/follow-up scan selection, ROI definition, thresholding, rigid/affine registration with BRAINSFit, and volume-change quantification. It is aimed at researchers who want to measure small tumor growth or shrinkage, with C++ CLI metrics under Metrics/.

## Disagreements (start here)

### D1. No license for the extension or its bundled metric code
single; category license; raised by haiku; outcome after cross-examination: **not re-checked**
- **haiku** (blocking, high confidence, quote verified) [`Metrics/IntensityDifference/IntensityDifferenceMetric.xml:14`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/Metrics/IntensityDifference/IntensityDifferenceMetric.xml#L14): The repository has no LICENSE or COPYING file and the metric descriptors leave the license field empty. Without stated terms, redistribution through the Extensions Index is not clearly permitted. The ITK-derived SurfaceTracking source cites only ITK's copyright.
  ```
  <license></license>
  ```
  Suggestion: Add a LICENSE file at the repository root with explicit open-source terms, fill in the <license> fields, and state the license for the ITK-derived code it includes.

### D2. No license terms anywhere in the repository
severity dispute; category license; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (blocking, high confidence, quote verified) [`README:1`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/README#L1): The repository contains no LICENSE/COPYING file (the complete file list is CMakeLists.txt, README, ChangeTracker/, Metrics/, Misc/, Testing/ — no license text anywhere), and the README states only that the code is a work in progress. The CLI XML descriptors also leave the license field empty (`<license></license>` in Metrics/IntensityDifference/IntensityDifferenceMetric.xml:14, Metrics/DemonsSegmentation/DemonsSegmentationMetric.xml:14, Metrics/DemonsJacobian/ChangeTrackerDemonsRegistrationJacobianMetric.xml:14, Metrics/SurfaceTracking/ChangeTrackerSurfaceTrackingMetric.xml:14). Without terms granting redistribution, the index cannot lawfully package and distribute this extension to users. Only Metrics/SurfaceTracking/ChangeTrackerSurfaceTrackingMetric.cxx:9-10 carries a copyright notice (ITK/Insight Software Consortium), which covers that one file, not the extension.
  ```
  This is work in progress to migrate ChangeTracker module from Slicer3 to
  Slicer4, with the help of Python and Slicer community :)
  ```
  Suggestion: Add a LICENSE file at the repository root granting redistribution (any OSI-approved or otherwise permissive license is acceptable), and fill in the <license> element of the CLI XML descriptors.
- **flash-lite** (blocking, medium confidence, quote quote not found) [`README:1`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/README#L1): The extension repository lacks a LICENSE file or explicit licensing terms allowing distribution, which is required for catalog distribution.
  ```
  README (lines 1-2)
  ```
  Suggestion: Add a clear open-source license file (e.g., MIT, Apache 2.0, or similar) to the repository root.
- **haiku** (minor, high confidence, quote verified) [`README:1`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/README#L1): README and the module's helpText describe the module as a work in progress migrated from Slicer3. The help text points to an old wiki and has no disclaimer that results are not for clinical use. Users may treat volumes from a research tool as clinical measurements.
  ```
  This is work in progress to migrate ChangeTracker module from Slicer3 to
  Slicer4, with the help of Python and Slicer community :)
  ```
  Suggestion: Add a research-use disclaimer, update the documentation links, and describe the validation status of the metrics.

### D3. Helper.ErrorPopup uses qt without importing it, so error reporting raises NameError
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`ChangeTracker/ChangeTrackerWizard/Helper.py:2`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/ChangeTracker/ChangeTrackerWizard/Helper.py#L2): Helper.py imports only `vtk` and `slicer` from __main__, but Helper.ErrorPopup (line 45-46) uses `qt.QMessageBox()` and Helper.findChildren (line 121) calls `mainWindow()`. When registration fails, ChangeTrackerAnalyzeROIStep.py:275 calls Helper.ErrorPopup('Registration step failed...'), which raises NameError instead of telling the user what went wrong; the failure is then only visible as a Python traceback. The same applies to findChildren, used by ChangeTrackerAnalyzeROIStep.py:92.
  ```
    from __main__ import vtk, slicer
  ```
  Suggestion: Import qt (and slicer.util.mainWindow) in Helper.py, e.g. `from __main__ import vtk, qt, slicer`, and use slicer.util.mainWindow() in findChildren.

### D4. Module widget construction calls a nonexistent scene API and an undefined name
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote verified) [`ChangeTracker/ChangeTracker.py:43`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/ChangeTracker/ChangeTracker.py#L43): These two lines run unconditionally in ChangeTrackerWidget.__init__ (they are outside the `if not parent:` block), i.e. every time the module panel is opened. `vtkMRMLScene` has no `GetTagByClassName` method in current Slicer, and `vtkMRMLScriptedModuleNode` is not imported at the top of the file (`from __main__ import vtk, qt, ctk, slicer`), so this raises AttributeError/NameError and the module widget fails to build. The module therefore cannot be used as shipped.
  ```
    if slicer.mrmlScene.GetTagByClassName( "vtkMRMLScriptedModuleNode" ) != 'ScriptedModule':
      slicer.mrmlScene.RegisterNodeClass(vtkMRMLScriptedModuleNode())
  ```
  Suggestion: Delete these lines (node class registration is not needed for scripted module nodes) or guard them with hasattr and import vtkMRMLScriptedModuleNode explicitly.
- **haiku** (minor, medium confidence, quote verified) [`ChangeTracker/ChangeTracker.py:43`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/ChangeTracker/ChangeTracker.py#L43): vtkMRMLScriptedModuleNode is not defined in ChangeTracker.py. The branch runs only when the tag check fails, so it can raise NameError on widget construction.
  ```
  if slicer.mrmlScene.GetTagByClassName( "vtkMRMLScriptedModuleNode" ) != 'ScriptedModule':
          slicer.mrmlScene.RegisterNodeClass(vtkMRMLScriptedModuleNode())
  ```
  Suggestion: Use slicer.vtkMRMLScriptedModuleNode() or remove the call, as the parameter node is created later in setup().

### D5. Python 2 API in the test-data loader; failure check is always false
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (minor, high confidence, quote verified) [`ChangeTracker/ChangeTrackerWizard/ChangeTrackerSelectScansStep.py:67`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/ChangeTracker/ChangeTrackerWizard/ChangeTrackerSelectScansStep.py#L67): The 'Load test data' button sets both selectors to the baseline volume (vol1) instead of baseline=vol1, followup=vol2. The next validate() then rejects the selection with 'Please select distinctive baseline and followup volumes!', so the built-in sample-data path cannot be completed by a user.
  ```
      if vol1 != None and vol2 != None:
        self.__baselineVolumeSelector.setCurrentNode(vol1)
        self.__followupVolumeSelector.setCurrentNode(vol1)
        Helper.SetBgFgVolumes(vol1.GetID(), vol2.GetID())
  ```
  Suggestion: Set the follow-up selector to vol2: `self.__followupVolumeSelector.setCurrentNode(vol2)`.
- **haiku** (major, high confidence, quote verified) [`ChangeTracker/ChangeTrackerWizard/ChangeTrackerSelectScansStep.py:60`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/ChangeTracker/ChangeTrackerWizard/ChangeTrackerSelectScansStep.py#L60): urllib.urlretrieve is Python 2 only in this form and fails under Python 3 Slicer. urlretrieve returns a (filename, headers) tuple, which is always truthy, so the failure message never prints. The URL is plain http.
  ```
  if not urllib.urlretrieve(url, filePath):
            print("ERROR: failed to download test dataset "+item)
  ```
  Suggestion: Use urllib.request.urlretrieve (or six), catch exceptions, and use https URLs.

### D6. Return code of BRAINSResample ignored
single; category soundness; raised by haiku; outcome after cross-examination: **not re-checked**
- **haiku** (major, high confidence, quote verified, other lines) [`Metrics/DemonsSegmentation/DemonsSegmentationMetric.cxx:46`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/Metrics/DemonsSegmentation/DemonsSegmentationMetric.cxx#L46): The resample call's status is discarded, so a failed resample still goes on to read a missing warped segmentation and produces a misleading error or an empty change map with no user-visible error.
  ```
  system(cmdLine.str().c_str());
    if(ret){
  ```
  Suggestion: Assign the return value to ret before checking it.

### D7. Shell command built by string concatenation of file paths in Demons metric
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (minor, high confidence, quote verified) [`Metrics/DemonsSegmentation/DemonsSegmentationMetric.cxx:38`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/Metrics/DemonsSegmentation/DemonsSegmentationMetric.cxx#L38): This CLI builds a shell command string from user-supplied file paths (baselineVolume, followupVolume, tmpDirectory, reportFileName) and passes it to system() without quoting, so a path containing shell metacharacters (e.g. `;`, backticks, `$()`) would execute arbitrary commands with the user's privileges. Mitigating factor: Metrics/CMakeLists.txt lines 2-4 comment out DemonsSegmentation and DemonsJacobian, so this code is not built or shipped today. It becomes a real vulnerability if those subdirectories are re-enabled. A second bug: line 64 calls system() again but line 65 tests the stale `ret` from the first call.
  ```
    cmdLine << PLUGINS_PATH << "BRAINSDemonWarp " <<
      "--registrationFilterType Demons -n 3 -i 20,20,20 " << // 3 levels, with 20 iterations each
      " --minimumFixedPyramid 2,2,2 --minimumMovingPyramid 2,2,2 " <<
      " --movingVolume " << baselineVolume <<
      " --fixedVolume " << followupVolume <<
  ```
  Suggestion: Do not shell out: use itk/BRAINSDemonWarp as a library, or at minimum quote/validate every path and check the return value of each system() call. Keep these subdirectories disabled until fixed.
- **haiku** (major, medium confidence, quote verified) [`Metrics/DemonsSegmentation/DemonsSegmentationMetric.cxx:46`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/Metrics/DemonsSegmentation/DemonsSegmentationMetric.cxx#L46): Paths from the user-chosen baseline/followup volumes and temporary directory are concatenated into a command line and run via system(). A path containing shell metacharacters could run arbitrary commands with the user's privileges. Exploitability is low because paths are mostly user-chosen, but the pattern is unsafe.
  ```
  ret = system(cmdLine.str().c_str());
  ```
  Suggestion: Invoke the BRAINS tools with an argument vector (execv/posix_spawn or the Slicer CLI API) instead of system() on a concatenated string.

### D8. Shrink-mask iterator is bound to the growth mask, corrupting change quantification
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`Metrics/IntensityDifference/IntensityDifferenceMetric.cxx:256`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/Metrics/IntensityDifference/IntensityDifferenceMetric.cxx#L256): The iterator intended to walk the shrink mask is constructed over `growthMask`, so in the main loop (lines 265-284) `itShrinkMask.Get()` returns growth-mask values. Shrinkage voxels are therefore labelled using the growth region, producing wrong growth/shrinkage volumes and percentages in the report that clinicians would read. This is the only metric actually built (Metrics/CMakeLists.txt:1).
  ```
    IterType itGrowthMask(growthMask, growthMask->GetBufferedRegion());
    IterType itShrinkMask(growthMask, growthMask->GetBufferedRegion());
  ```
  Suggestion: Construct itShrinkMask over shrinkMask: `IterType itShrinkMask(shrinkMask, shrinkMask->GetBufferedRegion());`.

### D9. validationSucceeded calls super().validate with the wrong number of arguments
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote verified) [`ChangeTracker/ChangeTrackerWizard/ChangeTrackerStep.py:49`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/ChangeTracker/ChangeTrackerWizard/ChangeTrackerStep.py#L49): ctkWorkflowWidgetStep.validate takes a single argument (desiredBranchId); passing two arguments (True, desiredBranchId) raises TypeError. Every step's validate() calls validationSucceeded, so workflow navigation (goForward) would fail with a Python exception instead of advancing. I could not run Slicer to confirm the exact PythonQt binding signature, hence medium confidence.
  ```
    def validationSucceeded( self, desiredBranchId ):
      '''
      '''
      super( ChangeTrackerStep, self ).validate( True, desiredBranchId )
  ```
  Suggestion: Call `super(ChangeTrackerStep, self).validate(desiredBranchId)` after setting the branch result, following the ctkWorkflowWidgetStep API.

### D10. vrColorMap may be unbound when thresholds are not used
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`ChangeTracker/ChangeTrackerWizard/ChangeTrackerSegmentROIStep.py:163`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/ChangeTracker/ChangeTrackerWizard/ChangeTrackerSegmentROIStep.py#L163): `vrColorMap` is only assigned inside `if self.__useThresholds:` (line 168) but is used unconditionally at line 175 (`vrColorMap.RemoveAllPoints()`). When the user unchecks 'Use thresholds for segmentation' (the advanced path, which sets __useThresholds = False at line 224), entering the Segment ROI step raises UnboundLocalError and the step's UI/visualization breaks.
  ```
      if self.__useThresholds:
  
        self.__vrDisplayNode = Helper.InitVRDisplayNode(roiVolume.GetID())
  
        self.__vrOpacityMap = self.__vrDisplayNode.GetVolumePropertyNode().GetVolumeProperty().GetScalarOpacity()
        vrColorMap = self.__vrDisplayNode.GetVolumePropertyNode().GetVolumeProperty().GetRGBTransferFunction()
  ```
  Suggestion: Initialize vrColorMap (and __vrDisplayNode/__vrOpacityMap) unconditionally before the `if self.__useThresholds:` block, and guard the later uses with None checks.

### D11. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: minor (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern

### D12. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D13. Rating of utility
rating dispute; category utility; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern


## Findings from some reviewers

### CLI longflags include leading dashes
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`Metrics/IntensityDifference/IntensityDifferenceMetric.xml:24`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/Metrics/IntensityDifference/IntensityDifferenceMetric.xml#L24): Slicer CLI prepends '--' to the longflag when building the command line, so this declaration produces '----sensitivityThreshold' and the parameter is not parsed as intended when the metric is invoked from the GUI or from ChangeTrackerAnalyzeROIStep's parameters dict. The same pattern appears for changingBandSize (line 33).
  ```
        <name>sensitivityThreshold</name>
        <longflag>--sensitivityThreshold</longflag>
  ```
  Suggestion: Drop the leading dashes: `<longflag>sensitivityThreshold</longflag>` and `<longflag>changingBandSize</longflag>`.

### Catalog revision is a moving branch and build dependencies are empty
minor; packaging; raised by haiku; **quote not found in source**
- **haiku** (minor, medium confidence, quote file not found) [`ChangeTracker.json:1`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/ChangeTracker.json#L1): scm_revision 'master' is a branch, so the built code can change without a catalog update. build_dependencies is empty although the code calls brainsfit, resamplescalarvectordwivolume, cropvolume and volumerendering CLI/logic modules, which may not exist in a stock Slicer build.
  ```
  "build_dependencies": [],
    "scm_revision": "master",
  ```
  Suggestion: Pin scm_revision to a commit and declare the required extension dependencies (for example, the Registration or SlicerElastix extension if BRAINSFit is not core).

### DefineROI validate reports failure and success in the same call
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`ChangeTracker/ChangeTrackerWizard/ChangeTrackerDefineROIStep.py:166`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/ChangeTracker/ChangeTrackerWizard/ChangeTrackerDefineROIStep.py#L166): validationSucceeded is called unconditionally right after validationFailed, so the workflow advances even when no ROI exists. The subsequent onExit then executes `self.__roiSelector.currentNode().GetID()` (line 219) on a None node, raising AttributeError, and doStepProcessing crops with an empty ROI ID.
  ```
    if roi == None:
      self.__parent.validationFailed(desiredBranchId, 'Error', 'Please define ROI!')
  
    self.__parent.validationSucceeded(desiredBranchId)
  ```
  Suggestion: Return after validationFailed, e.g. `if roi is None: self.__parent.validationFailed(...); return`.

### Developer .slicerrc.py with hardcoded personal paths and exec() committed to the repo
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`Misc/.slicerrc.py:5`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/Misc/.slicerrc.py#L5): Misc/.slicerrc.py is a developer startup file committed to the repository. It hardcodes personal absolute paths (/home/pieper/...), manipulates sys.path, and uses imp.load_module plus exec()/execfile() on dynamically built strings (lines 32, 91, 120). It is not installed by any CMakeLists (root CMakeLists.txt only adds Metrics, ChangeTracker, Testing), so it does not run for users automatically; the risk is that a user copies it to their Slicer RC file, where it would execute code from those paths at every Slicer start. It is also Python 2 syntax (`print "..."`) and would fail on current Slicer.
  ```
    import imp, sys
    p = '/home/pieper/hacks/itrack'
    if not sys.path.__contains__(p):
      sys.path.insert(0,p)
  ```
  Suggestion: Remove Misc/.slicerrc.py from the extension repository (it is personal developer tooling), or move it to a clearly non-installed developer folder with a warning and no hardcoded personal paths.
- **haiku** (minor, high confidence, quote verified) [`Misc/.slicerrc.py:4`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/Misc/.slicerrc.py#L4): Misc/.slicerrc.py is a personal Python 2 developer file with references to /home/pieper paths and print statements. It is not installed, but it adds confusion and would not run under Python 3 Slicer.
  ```
  print "SlicerRC - tracker setup..."
  ```
  Suggestion: Remove Misc/ from the extension or move the file to a developer-notes location.

### Hard-coded developer paths in metric source
minor; safety; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`Metrics/DemonsJacobian/ChangeTrackerDemonsRegistrationJacobianMetric.cxx:28`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/Metrics/DemonsJacobian/ChangeTrackerDemonsRegistrationJacobianMetric.cxx#L28): The Demons-Jacobian metric hardcodes a developer's absolute macOS build path for locating BRAINSDemonWarp. The subdirectory is currently commented out in Metrics/CMakeLists.txt:3, so it is not built; if re-enabled it would fail on every machine except the author's. The sibling DemonsSegmentation metric uses an empty PLUGINS_PATH (line 23), which relies on PATH lookup.
  ```
  #define PLUGINS_PATH "/Users/fedorov/Slicer/Slicer4-Superbuild/Slicer-build/lib/Slicer-4.0/cli-modules/"
  ```
  Suggestion: Resolve the BRAINSDemonWarp executable via Slicer's CLI module path at runtime instead of a hardcoded absolute path.
- **haiku** (minor, high confidence, quote verified) [`Metrics/DemonsJacobian/ChangeTrackerDemonsRegistrationJacobianMetric.cxx:28`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/Metrics/DemonsJacobian/ChangeTrackerDemonsRegistrationJacobianMetric.cxx#L28): A developer's home-directory path is hard-coded as the BRAINSDemonWarp location. On other machines the registration silently fails or executes a binary from an unexpected location.
  ```
  #define PLUGINS_PATH "/Users/fedorov/Slicer/Slicer4-Superbuild/Slicer-build/lib/Slicer-4.0/cli-modules/"
  ```
  Suggestion: Remove the hard-coded path and locate the CLI executable through Slicer's module path.

### Helper.ErrorPopup uses qt without importing it
minor; soundness; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`ChangeTracker/ChangeTrackerWizard/Helper.py:45`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/ChangeTracker/ChangeTrackerWizard/Helper.py#L45): Helper.py imports only vtk and slicer, so calling ErrorPopup (used on registration failure) raises NameError instead of showing the message.
  ```
  messageBox = qt.QMessageBox()
        messageBox.critical(None,'',message)
  ```
  Suggestion: Add 'qt' to the import from __main__ at the top of Helper.py.

### Long registration/metric processing runs synchronously on the GUI thread without cancellation
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`ChangeTracker/ChangeTrackerWizard/ChangeTrackerAnalyzeROIStep.py:258`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/ChangeTracker/ChangeTrackerWizard/ChangeTrackerAnalyzeROIStep.py#L258): Registration (BRAINSFit, affine, potentially minutes) and the subsequent resampling and metric CLIs are run synchronously with wait_for_completion=True from the workflow's onExit, i.e. on the GUI thread. The progress dialog created at lines 213-219 has no cancel button and only repaints via processEvents, so Slicer appears frozen for the duration and the user cannot abort. Errors from the metric CLIs are explicitly not checked ('TODO: error checking for CLI!' at line 355), and line 364 then reads the report file, which raises IOError if the CLI failed to write it.
  ```
        cliNode = slicer.cli.run(slicer.modules.brainsfit, cliNode, parameters, wait_for_completion = True)
  ```
  Suggestion: Run the CLIs asynchronously with an observer and a cancellable progress dialog (or slicer.cli.runSync with proper status handling), check each CLI's status, and only read the report file when it exists.

### Minimal documentation and no clinical-use disclaimer
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`README:1`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/README#L1): The only in-repository documentation is a two-line README; user guidance is a link to a wiki page in ChangeTracker.py:12 that is not maintained in this repository. There is no tutorial, no sample-data description beyond the two hardcoded URLs, and no clinical-use disclaimer for a tool that reports tumour growth/shrinkage volumes. A self-test exists (Testing/Python/ChangeTrackerSelfTest.py) and downloads checksum-named test data from SlicerTestingData, which is good practice.
  ```
  This is work in progress to migrate ChangeTracker module from Slicer3 to
  Slicer4, with the help of Python and Slicer community :)
  ```
  Suggestion: Add a README with usage steps, the sample-data source, the meaning of the reported growth/shrinkage numbers, and a research-use-only disclaimer.

### Report step reads a parameter that is never set
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`ChangeTracker/ChangeTrackerWizard/ChangeTrackerReportROIStep.py:65`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/ChangeTracker/ChangeTrackerWizard/ChangeTrackerReportROIStep.py#L65): The parameter 'resultReports' is never written anywhere in the extension (only 'resultVolumes' is set, ChangeTrackerAnalyzeROIStep.py:366), so GetParameter returns '' and the split yields [''] — the length check at line 72 always reports 'Missing metric processing results!' and the unused variable is dead code. Also, if 'resultVolumes' is empty, line 82 `currentVolume.GetDescription()` raises AttributeError on None.
  ```
      metricsReports = pNode.GetParameter('resultReports').split(',')
      metricsVolumesIDs = pNode.GetParameter('resultVolumes').split(',')
  ```
  Suggestion: Remove the unused 'resultReports' lookup and guard against missing/empty result volume IDs before dereferencing nodes.

### Sample data downloaded over plain HTTP without integrity check
minor; safety; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`ChangeTracker/ChangeTrackerWizard/ChangeTrackerSelectScansStep.py:55`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/ChangeTracker/ChangeTrackerWizard/ChangeTrackerSelectScansStep.py#L55): The 'Load test data' button downloads two NRRD volumes over plain HTTP (no TLS, no checksum verification) and loads them into the scene. A network attacker or a compromised wiki could substitute arbitrary image content that the user then analyses as if it were the sample data. The download is user-initiated (a button), so this is not covert exfiltration, but integrity is unverified. Additionally `urllib.urlretrieve` does not exist in Python 3 (Slicer 5 uses Python 3), so the button raises AttributeError, and the `if not ...` test is meaningless because urlretrieve returns a tuple.
  ```
      vols = (('Timepoint1','http://www.slicer.org/slicerWiki/images/5/59/RegLib_C01_1.nrrd'),
              ('Timepoint2','http://www.slicer.org/slicerWiki/images/e/e3/RegLib_C01_2.nrrd'))
      for item, url in vols:
        import os, urllib
        filePath = os.path.join(slicer.app.temporaryPath, item+'.nrrd')
        if not urllib.urlretrieve(url, filePath):
  ```
  Suggestion: Use https URLs with a known SHA256 check (as Testing/Python/ChangeTrackerSelfTest.py already does via SlicerTestingData), and use `slicer.util.downloadFile` / `urllib.request.urlretrieve` for Python 3 compatibility.

### cmake_minimum_required(VERSION 2.8.9) is rejected by CMake 4.x
minor; packaging; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`CMakeLists.txt:1`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/CMakeLists.txt#L1): The extension declares CMake compatibility with 2.8.9. CMake 4.x (used by current Slicer builds) removes compatibility with versions below 3.5 and errors out at configure time, which would make the extension unbuildable from the catalog entry. I could not run the build to confirm which CMake the index uses for this extension, hence medium confidence.
  ```
  cmake_minimum_required(VERSION 2.8.9)
  ```
  Suggestion: Raise the minimum to a supported version (e.g. `cmake_minimum_required(VERSION 3.16...3.28)`).


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Blocking: the repository has no license file and all CLI descriptors have empty <license> fields, so there is no permission to redistribute the extension. Beyond that, the code has serious correctness problems: ChangeTracker.py:43-44 calls a nonexistent scene API with an unimported class (module widget likely fails to open), Helper.py uses qt without importing it, the shipped IntensityDifference metric iterates the growth mask as the shrink mask (wrong shrinkage numbers), and ChangeTrackerStep.py:52 calls super().validate with the wrong arity. Safety is otherwise unremarkable: no telemetry, no pip installs, no torch; the only network access is a user-initiated plain-HTTP sample-data download, and the unquoted system() calls live in a subdirectory that is not built.
Not checked: Could not run Slicer, so the runtime failures I report (GetTagByClassName, super().validate arity, urllib.urlretrieve) are inferred from the code and Slicer/Python APIs, not observed.; Could not verify the exact upstream commit b8e0429 or repository history/maintenance activity; I reviewed the file contents supplied for this review.; Did not read the truncated remainder of Metrics/SurfaceTracking/ChangeTrackerSurfaceTrackingMetric.cxx (after line 302) or Metrics/DemonsJacobian/itkWarpJacobianDeterminantFilter.txx; both belong to subdirectories that are commented out in Metrics/CMakeLists.txt and are not built.; Did not run the index validation scripts (check_description_files.py, pre-commit) or a build, so catalog schema validity and build success on any platform are unverified.; Did not inspect the SlicerTestingData archive contents referenced by the self-test, nor the wiki pages linked from the module help text.

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): needs fixes
ChangeTracker is a well-structured 3D Slicer extension providing a multi-step wizard for quantifying anatomical changes between scans. Inspection of the codebase reveals robust Slicer conventions, proper scripted module packaging, and no safety or environment concerns. However, the repository lacks a LICENSE file, which violates the requirement for clear distribution permission. Adding a standard open-source license will resolve this blocking issue.
Not checked: Complete source code of IntensityDifferenceMetric.cxx and ChangeTrackerSurfaceTrackingMetric.cxx (only partially reviewed via other files and headers); Execution of tests in a live 3D Slicer environment

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I read the catalog entry, the CMake files, the wizard Python code, the metric CLI sources (DemonsSegmentation, DemonsJacobian, partial IntensityDifference), Misc/.slicerrc.py and the self-test header. I found no telemetry, no hidden network calls beyond a user-clicked test-data download, and no package installs at import. The main blocker is that no license is provided anywhere in the repository. Further issues are Python 2-era code, hard-coded developer paths, shell-string construction in the Demons metrics, and an unpinned branch reference. I did not build or run anything.
Not checked: Did not read Metrics/IntensityDifference/IntensityDifferenceMetric.cxx past line 60 or Metrics/SurfaceTracking/ChangeTrackerSurfaceTrackingMetric.cxx.; Did not read the rest of Testing/Python/ChangeTrackerSelfTest.py (lines 61-360), which includes a download at line 266.; Did not read ChangeTrackerSegmentROIStep/AnalyzeROIStep fully for shared-state bugs beyond what is shown.; Did not resolve the scm_url or check revision b8e042921c64 or the current master tip; did not build or run anything.; Did not verify whether BRAINSFit and the other CLI modules are bundled in current Slicer releases.; Did not check the ExtensionsIndex schema or the presence of a tutorial or sample data outside this repository.

