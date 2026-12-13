# AI review: ChangeTracker

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/fedorov/ChangeTrackerPy.git at commit `b8e042921c64efb3104d2afb6426898e77f6a499`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2026-12-13T05:19:29Z; cost $0.10

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | minor |
| environment | ok | ok | ok |
| packaging | minor | ok | minor |
| license | blocking | ok | blocking |
| soundness | concern | ok | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: ChangeTracker is a Slicer wizard module for quantifying subtle interval change between a baseline and a follow-up scan: the user picks two volumes, defines an ROI, thresholds a segmentation, registers the scans with BRAINSFit, and runs change-detection CLI metrics that report growth/shrinkage in mL with a color-coded change map. It targets researchers and clinicians doing longitudinal tumor/lesion volumetry.
- **flash-lite**: ChangeTracker is a 3D Slicer scripted and CLI module extension that provides a workflow wizard for quantifying subtle changes (growth or shrinkage) in pathology between baseline and follow-up medical scans.
- **haiku**: ChangeTracker is a Slicer scripted wizard (ChangeTracker.py plus ChangeTrackerWizard/) that guides a user through comparing baseline and follow-up scans: rigid registration, ROI cropping, threshold segmentation, and change metrics. The metrics are C++ CLI modules, and the target users are imaging researchers working on tumour-volume change.

## Automatic checks (no AI; no vote removes these)

- **check**: Runs code built at run time (exec/eval), [`Testing/Python/ChangeTrackerSelfTest.py:112`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/Testing/Python/ChangeTrackerSelfTest.py#L112): `filePath = eval('slicer.modules.%s.path' % moduleName.lower())`
- **check**: Runs code built at run time (exec/eval), [`Testing/Python/ChangeTrackerSelfTest.py:136`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/Testing/Python/ChangeTrackerSelfTest.py#L136): `globals()[widgetName.lower()] = eval(`
- **check**: Runs code built at run time (exec/eval), [`Testing/Python/ChangeTrackerSelfTest.py:143`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/Testing/Python/ChangeTrackerSelfTest.py#L143): `tester = eval(evalString)`

## Disagreements (start here)

### D1. No license terms anywhere in the repository
partial; category license; raised by deepseek, haiku; outcome after cross-examination: **real, blocking (3 of 3)**
- **deepseek** (blocking, high confidence, quote verified) [`Metrics/IntensityDifference/IntensityDifferenceMetric.xml:14`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/Metrics/IntensityDifference/IntensityDifferenceMetric.xml#L14): The repository root contains no LICENSE/COPYING file (root listing shows only CMakeLists.txt, README, ChangeTracker/, Metrics/, Misc/, Testing/), the README only says the project is a work-in-progress migration, and all four CLI XML files declare an empty <license> element. Without any terms, neither users nor the catalog have permission to redistribute the extension, which is one of the three admission requirements.
  ```
      <license></license>
  ```
  Suggestion: Add a LICENSE file at the repository root (any permissive/OSI-approved license is acceptable) and fill in the <license> fields of the CLI XML files.
- **haiku** (blocking, high confidence, quote verified) [`Metrics/IntensityDifference/IntensityDifferenceMetric.xml:14`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/Metrics/IntensityDifference/IntensityDifferenceMetric.xml#L14): The repository contains no LICENSE file, and the CLI metric descriptors declare an empty license. Without explicit terms, the index cannot confirm that users may receive and redistribute the code, including the SurfaceTracking code that carries an ITK copyright header.
  ```
      <license></license>
      <contributor>Andrey Fedorov</contributor>
  ```
  Suggestion: Add a LICENSE file at the repository root and fill in the <license> fields in the metric XMLs, matching the terms that apply to any ITK-derived code.
- haiku on re-check: **rating blocking**: Metrics/IntensityDifference/IntensityDifferenceMetric.xml:14 reads `<license></license>`, and the same empty element appears in DemonsJacobian, DemonsSegmentation and SurfaceTracking XMLs (line 14 in each, per search). The list_files and search results show no LICENSE/COPYING file anywhere in the repository. The README and Misc/README were not read in full. SurfaceTracking/ChangeTrackerSurfaceTrackingMetric.cxx:9-10 carries an ITK copyright header that refers to ITKCopyright.txt, which is not present in the repo. That header is not a license grant for the extension's own code. Under admission requirement 2, missing distribution terms block approval. The 'blocking' rating for the license criterion follows from this.
- flash-lite on re-check: **real: yes, blocking**: No LICENSE or COPYING file exists in the repository root or subfolders, and all XML CLI descriptors have an empty <license></license> tag (e.g., Metrics/IntensityDifference/IntensityDifferenceMetric.xml:14).
- deepseek on re-check: **real: yes, blocking**: Root listing contains only CMakeLists.txt, README, ChangeTracker/, Metrics/, Misc/, Testing/ — no LICENSE or COPYING file. README (lines 1-2) says only "This is work in progress to migrate ChangeTracker module from Slicer3 to" / "Slicer4, with the help of Python and Slicer community :)" and states no terms. All four CLI descriptors declare an empty license element, e.g. Metrics/IntensityDifference/IntensityDifferenceMetric.xml:14 `    <license></license>` (same at Metrics/DemonsJacobian/ChangeTrackerDemonsRegistrationJacobianMetric.xml:14, Metrics/DemonsSegmentation/DemonsSegmentationMetric.xml:14, Metrics/SurfaceTracking/ChangeTrackerSurfaceTrackingMetric.xml:14). Metrics/SurfaceTracking/ChangeTrackerSurfaceTrackingMetric.cxx:9-10 carries only an ITK copyright notice ("Copyright (c) Insight Software Consortium. All rights reserved." / "See ITKCopyright.txt or http://www.itk.org/HTML/Copyright.htm for details."), which covers that one file, not the extension. No distribution permission for the extension as a whole is stated anywhere I could read.

### D2. Module uses Slicer 4 API removed in Slicer 5 (slicer.util.getModuleGui)
single; category soundness; raised by deepseek; outcome after cross-examination: **real, major (2 of 3)**
- **deepseek** (major, high confidence, quote verified) [`ChangeTracker/ChangeTrackerWizard/ChangeTrackerAnalyzeROIStep.py:91`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/ChangeTracker/ChangeTrackerWizard/ChangeTrackerAnalyzeROIStep.py#L91): slicer.util.getModuleGui() was removed in Slicer 5. In the AnalyzeROI step's createUserInterface() this raises AttributeError as soon as the module widget is built, so the whole wizard cannot be used on current Slicer. The same file also relies on other Slicer-4-era API such as dir(slicer.moduleNames) for metric discovery.
  ```
          metricGui = slicer.util.getModuleGui(pluginName)
  ```
  Suggestion: Use module.widgetRepresentation() (or slicer.util.getModule(...).widgetRepresentation()) and test the module against the Slicer version the catalog builds.
- haiku on re-check: **rating minor**: ChangeTracker/ChangeTrackerWizard/ChangeTrackerAnalyzeROIStep.py:91 does call `slicer.util.getModuleGui(pluginName)`, and the search confirms it is the only occurrence. I could not check the Slicer 5 util source with my tools. My recollection is that slicer.util.getModuleGui still exists in Slicer 5, so the claim that it was 'removed in Slicer 5' is probably wrong. The code is clearly Slicer-4-era (for example `dir(slicer.moduleNames)` and the legacy Qt patterns), so a porting issue exists. But the specific claim that the wizard always raises AttributeError is unverified. I would not rate it above minor without a runtime check.
- flash-lite on re-check: **real: yes, major**: ChangeTracker/ChangeTrackerWizard/ChangeTrackerAnalyzeROIStep.py:91 uses slicer.util.getModuleGui(pluginName), which was removed in Slicer 5 (raising AttributeError).
- deepseek on re-check: **real: yes, major**: ChangeTracker/ChangeTrackerWizard/ChangeTrackerAnalyzeROIStep.py:91 `        metricGui = slicer.util.getModuleGui(pluginName)` inside createUserInterface(); slicer.util.getModuleGui was removed in Slicer 5 (replaced by getModuleWidget), so building the step 4 widget raises AttributeError on current Slicer. Line 38 `    allModules = dir(slicer.moduleNames)` is also Slicer-4-era usage. This is a real breakage of the wizard on Slicer 5, though it is an ordinary API-migration bug, not a safety issue.

### D3. Python-2-only urllib.urlretrieve in the 'Load test data' button
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`ChangeTracker/ChangeTrackerWizard/ChangeTrackerSelectScansStep.py:60`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/ChangeTracker/ChangeTrackerWizard/ChangeTrackerSelectScansStep.py#L60): Slicer 5 ships Python 3, where urllib.urlretrieve does not exist (it is urllib.request.urlretrieve). Clicking the 'Load test data' button in step 1 raises AttributeError, so the advertised sample-data path is dead. The same function also sets the follow-up selector to vol1 instead of vol2 (line 69), which then fails validation with 'Please select distinctive baseline and followup volumes'.
  ```
        if not urllib.urlretrieve(url, filePath):
  ```
  Suggestion: Use six.moves.urllib.request.urlretrieve (as the self-test already does) or slicer.util.downloadFile, and set the follow-up selector to vol2.
- **haiku** (major, high confidence, quote verified) [`ChangeTracker/ChangeTrackerWizard/ChangeTrackerSelectScansStep.py:58`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/ChangeTracker/ChangeTrackerWizard/ChangeTrackerSelectScansStep.py#L58): urllib.urlretrieve exists only in Python 2. On Slicer 5 (Python 3) the 'Load test data' button raises AttributeError. The truthiness check is also wrong, because urlretrieve returns a tuple that is always truthy, so a failed download is never reported. Users would see a broken button rather than an error message.
  ```
          import os, urllib
          filePath = os.path.join(slicer.app.temporaryPath, item+'.nrrd')
          if not urllib.urlretrieve(url, filePath):
  ```
  Suggestion: Use urllib.request.urlretrieve (or the Slicer download helper) and check for exceptions instead of the return value. Verify the module on the Slicer version it targets.
- haiku on re-check: **real: yes, major**: ChangeTracker/ChangeTrackerWizard/ChangeTrackerSelectScansStep.py:58-60 reads `import os, urllib` and `if not urllib.urlretrieve(url, filePath):`. urlretrieve is not an attribute of urllib in Python 3, so on Slicer 5 this raises AttributeError and the 'Load test data' path is dead. The truthiness check is also wrong: urlretrieve returns a (filename, headers) tuple, which is always truthy, so a failed download is never reported. Line 69 `self.__followupVolumeSelector.setCurrentNode(vol1)` also sets the follow-up selector to vol1, which matches the deepseek claim. This is a functional soundness bug and not a safety issue. Major is a fair severity because the advertised sample-data path is broken.
- flash-lite on re-check: **real: yes, major**: ChangeTracker/ChangeTrackerWizard/ChangeTrackerSelectScansStep.py:60 uses urllib.urlretrieve, which does not exist in Python 3 (Slicer 5), raising AttributeError. Also line 69 sets follow-up selector to vol1 instead of vol2.
- deepseek on re-check: **real: yes, major**: ChangeTracker/ChangeTrackerWizard/ChangeTrackerSelectScansStep.py:58-60: `        import os, urllib` / `        filePath = os.path.join(slicer.app.temporaryPath, item+'.nrrd')` / `        if not urllib.urlretrieve(url, filePath):`. In Python 3 (Slicer 5) urllib has no urlretrieve attribute, so the 'Load test data' button raises AttributeError; additionally urlretrieve returns a tuple, so the truthiness check can never report failure. Line 69 `        self.__followupVolumeSelector.setCurrentNode(vol1)` sets the follow-up selector to the baseline volume, which then fails the check at line 84 (`baselineID != followupID`) with the message at line 92. Real, and it makes the advertised sample-data path unusable.

### D4. Shrink-region iterator is initialised from the growth mask
single; category soundness; raised by haiku; outcome after cross-examination: **real, major (3 of 3)**
- **haiku** (major, high confidence, quote partly verified) [`Metrics/IntensityDifference/IntensityDifferenceMetric.cxx:257`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/Metrics/IntensityDifference/IntensityDifferenceMetric.cxx#L257): itShrinkMask is built on growthMask, not shrinkMask. In the loop at line 281, the shrink decision reads growthMask, so shrink labels are assigned from the wrong band. This produces incorrect shrink volumes in the reported Shrinkage and Total values, and it is a plain copy-paste mistake rather than deliberate concealment.
  ```
  IterType itShrinkMask(growthMask, growthMask->GetBufferedRegion());
    ...
    itGrowthMask.GoToBegin();itShrinkMask.GoToBegin();
  ```
  Suggestion: Change the constructor to IterType itShrinkMask(shrinkMask, shrinkMask->GetBufferedRegion()) and add a regression test with known shrink and growth volumes.
- haiku on re-check: **rating concern**: Metrics/IntensityDifference/IntensityDifferenceMetric.cxx:257 reads `IterType itShrinkMask(growthMask, growthMask->GetBufferedRegion());`, while shrinkMask is the image built at line 132 (`shrinkMask = thresh->GetOutput();`). The loop at lines 265-284 then tests `itShrinkMask.Get()` (line 281) to label shrink pixels in cdSeg. Shrink labels are therefore taken from the growth mask, so the Shrinkage and Total outputs are wrong. The code also reads `shrinkMask` at line 200 for histograms, so this is an inconsistency, not an intended design. It is a plain correctness bug, not a safety issue, so major is a reasonable severity and it supports a soundness 'concern'.
- flash-lite on re-check: **real: yes, major**: Metrics/IntensityDifference/IntensityDifferenceMetric.cxx:257 initializes itShrinkMask using growthMask instead of shrinkMask: IterType itShrinkMask(growthMask, growthMask->GetBufferedRegion());
- deepseek on re-check: **real: yes, major**: Metrics/IntensityDifference/IntensityDifferenceMetric.cxx:256-257: `  IterType itGrowthMask(growthMask, growthMask->GetBufferedRegion());` / `  IterType itShrinkMask(growthMask, growthMask->GetBufferedRegion());` — the shrink iterator is constructed on growthMask. In the loop at line 281 `    if(itShrinkMask.Get()){` the shrink branch therefore tests the growth band, so shrink pixels are assigned from the wrong mask and the Shrinkage/Total values written at lines 321-322 are wrong. A plain copy-paste bug, not concealment, but it corrupts the quantitative output the module exists to produce.

### D5. Rating of license
rating dispute; category license; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: blocking (blocking, blocking, blocking)**
Ratings: deepseek blocking, flash-lite ok, haiku blocking
- haiku on re-check: **rating blocking**: Same evidence as D1: empty <license> elements in the metric XML files and no LICENSE file in the repository (search results). Without any distribution terms, the extension cannot be shown to be redistributable. flash-lite's 'ok' is not supported by the repository contents. Rating: blocking.
- flash-lite on re-check: **rating blocking**: D1 is a blocking licensing defect (missing distribution permission / license terms), so the license criterion is blocking.
- deepseek on re-check: **rating blocking**: Verified absence of any license file at the repository root and empty <license> elements in all four metric XML descriptors (e.g. Metrics/IntensityDifference/IntensityDifferenceMetric.xml:14 `    <license></license>`); README (lines 1-2) states no terms. Clear distribution permission is one of the three admission requirements, and it is not met by anything I could read.

### D6. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, concern, concern)**
Ratings: deepseek concern, flash-lite ok, haiku concern
- haiku on re-check: **rating concern**: The soundness findings that are verified are D3 (urllib.urlretrieve on Python 3, with a wrong truthiness check and a wrong follow-up selection at SelectScansStep.py:58-69) and D4 (wrong iterator at IntensityDifferenceMetric.cxx:257). Both are real, and at least major. They support a 'concern' rating. The D2 claim is unverified and I would not rely on it. Rating: concern. flash-lite's 'ok' is not consistent with these verified defects.
- flash-lite on re-check: **rating concern**: Multiple major soundness bugs (removed slicer API, Python 3 incompatibility in sample data download, incorrect mask iterator in C++ metric) make the extension non-functional on Slicer 5, supporting concern.
- deepseek on re-check: **rating concern**: Multiple verified correctness/robustness defects: Slicer-5-removed API at ChangeTracker/ChangeTrackerWizard/ChangeTrackerAnalyzeROIStep.py:91 (`metricGui = slicer.util.getModuleGui(pluginName)`), Python-2-only download at ChangeTracker/ChangeTrackerWizard/ChangeTrackerSelectScansStep.py:60 (`if not urllib.urlretrieve(url, filePath):`) plus the wrong follow-up selection at line 69, and the wrong mask iterator at Metrics/IntensityDifference/IntensityDifferenceMetric.cxx:257 (`IterType itShrinkMask(growthMask, growthMask->GetBufferedRegion());`). These are ordinary bugs (no safety path), so concern rather than blocking, but they mean the module does not work as advertised on current Slicer.


## Findings from some reviewers

### Bundled third-party ITK filter file has no license header
minor; license; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`Metrics/DemonsJacobian/itkWarpJacobianDeterminantFilter.h:70`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/Metrics/DemonsJacobian/itkWarpJacobianDeterminantFilter.h#L70): itkWarpJacobianDeterminantFilter.h/.txx are copied ITK/Vercauteren code (the header says it is based on itkVectorGradientMagnitudeImageFilter) but carry no copyright or license header, unlike ChangeTrackerSurfaceTrackingMetric.cxx which keeps the Insight Software Consortium notice. If these files are re-enabled in Metrics/CMakeLists.txt they are bundled third-party code with unclear terms.
  ```
   * \author Tom Vercauteren, INRIA & Mauna Kea Technologies
  ```
  Suggestion: Restore the upstream ITK/Apache-2.0 header in both files, or drop the unused copies.

### Developer-specific SlicerRC file and hard-coded personal paths are committed
minor; packaging; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`Misc/.slicerrc.py:6`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/Misc/.slicerrc.py#L6): Misc/.slicerrc.py is a developer's personal Slicer resource file committed into the extension: hardcoded /home/pieper paths, Python 2 print statements, sys.path.insert of arbitrary directories, imp.load_module and execfile of files outside the extension. It is not listed in MODULE_PYTHON_RESOURCES in ChangeTracker/CMakeLists.txt, so it is never installed and Slicer never loads it from the extension directory; it is dead weight that would be dangerous if a user copied it into their home directory.
  ```
    p = '/home/pieper/hacks/itrack'
  ```
  Suggestion: Remove Misc/.slicerrc.py from the repository, or move it to a clearly named developer-notes location with a warning that it is not part of the extension.
- **haiku** (minor, high confidence, quote verified) [`Misc/.slicerrc.py:6`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/Misc/.slicerrc.py#L6): This file is a personal developer startup script, with hard-coded paths and Python 2 print syntax. It is not installed by CMake, so it does not affect users. It could mislead a user who copies it into ~/.slicerrc.py. The same applies to the DemonsJacobian metric, which hard-codes /Users/fedorov/... paths.
  ```
      p = '/home/pieper/hacks/itrack'
  ```
  Suggestion: Remove Misc/ and the unused metric directories from the repository, or move them to an archive folder.

### Hardcoded camera node ID dereferenced in an observer callback
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`ChangeTracker/ChangeTrackerWizard/ChangeTrackerDefineROIStep.py:158`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/ChangeTracker/ChangeTrackerWizard/ChangeTrackerDefineROIStep.py#L158): The ROI-modified observer hardcodes the camera node ID 'vtkMRMLCameraNode1' and calls SetFocalPoint on it without a None check; if the scene has no such node (e.g. after loading a scene with different node IDs) this raises AttributeError inside an MRML observer callback, which can leave the scene in an inconsistent state. The comment right above even says this breaks volume rendering.
  ```
      camera = slicer.mrmlScene.GetNodeByID('vtkMRMLCameraNode1')
  ```
  Suggestion: Look the camera up via the layout manager / view node and guard against None, or drop the focal-point update as the comment suggests.

### Long-running registration and metrics block the GUI thread without cancel
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`ChangeTracker/ChangeTrackerWizard/ChangeTrackerAnalyzeROIStep.py:258`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/ChangeTracker/ChangeTrackerWizard/ChangeTrackerAnalyzeROIStep.py#L258): Registration (BRAINSFit), resampling and every change-detection metric are run synchronously on the GUI thread with wait_for_completion=True, behind a modal progress dialog that has no cancel button (setCancelButton(0)). On real patient volumes this freezes Slicer for minutes with no way to abort, and the progress bar is never advanced (setMaximum(0) busy indicator only).
  ```
      cliNode = slicer.cli.run(slicer.modules.brainsfit, cliNode, parameters, wait_for_completion = True)
  ```
  Suggestion: Run the CLI chain asynchronously with an observer, or at least provide a cancellable progress dialog and update it from the CLI status.

### Minimal documentation and no clinical-use disclaimer for a quantitative change-measurement tool
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`README:1`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/README#L1): The only documentation is a two-line README plus a helpText URL pointing at the Slicer 4.0 wiki page; there is no tutorial, no sample-data description beyond the broken 'Load test data' button, and the module is self-described as work in progress (tier 1). The self-test downloads a scene from SlicerTestingData and drives the wizard, which is good, but it cannot pass while the Slicer 5 API issues above remain.
  ```
  This is work in progress to migrate ChangeTracker module from Slicer3 to
  Slicer4, with the help of Python and Slicer community :)
  ```
  Suggestion: Add a short usage section (workflow steps, expected inputs, metric meaning) and note the module's experimental status and lack of clinical validation in the module helpText.

### Repeated step entry creates duplicate nodes in the scene
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`ChangeTracker/ChangeTrackerWizard/ChangeTrackerDefineROIStep.py:245`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/ChangeTracker/ChangeTrackerWizard/ChangeTrackerDefineROIStep.py#L245): Every time the user leaves the DefineROI step a new vtkMRMLCropVolumeParametersNode and a new 'baselineROI_segmentation' label volume are added to the scene (lines 245-278), and ChangeTrackerReportROIStep.showChangeMapVolumeRendering creates a fresh volume-rendering display node on every tab change (line 210). Going back and forth through the wizard accumulates orphan nodes in the user's scene.
  ```
      cropVolumeNode = slicer.vtkMRMLCropVolumeParametersNode()
  ```
  Suggestion: Reuse the parameter node / output volume stored in the parameter node instead of creating new ones on each entry.

### Shell command built from file paths and passed to system() in unbuilt Demons metrics
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`Metrics/DemonsSegmentation/DemonsSegmentationMetric.cxx:46`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/Metrics/DemonsSegmentation/DemonsSegmentationMetric.cxx#L46): The Demons metrics build a shell command line by concatenating CLI parameters (baselineVolume, followupVolume, tmpDirectory, baselineSegmentationVolume) without quoting and pass it to system(). A file path containing spaces or shell metacharacters (e.g. ';') would be interpreted by the shell. This is currently not reachable because Metrics/CMakeLists.txt only builds IntensityDifference and comments out DemonsJacobian/DemonsSegmentation, so it is a latent issue rather than an active one.
  ```
    ret = system(cmdLine.str().c_str());
  ```
  Suggestion: Use ITK's own filters or an argv-based process launcher instead of system() with concatenated strings, and quote/validate paths.
- **haiku** (minor, high confidence, quote partly verified) [`Metrics/DemonsSegmentation/DemonsSegmentationMetric.cxx:46`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/Metrics/DemonsSegmentation/DemonsSegmentationMetric.cxx#L46): File paths from the Slicer GUI are concatenated into a shell command, so paths containing shell metacharacters can run extra commands. The second system() result is also never assigned to ret, so resampling failures are missed. The metric is commented out in Metrics/CMakeLists.txt (line 4 in the DemonsSegmentation case), so it does not ship in the built extension.
  ```
      ret = system(cmdLine.str().c_str());
    ...
    system(cmdLine.str().c_str());
    if(ret){
  ```
  Suggestion: Use an argument vector without a shell, check every return code, and remove the dead metrics from the repository or document them as unused.

### Stale return value checked after the second system() call
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified, other lines) [`Metrics/DemonsSegmentation/DemonsSegmentationMetric.cxx:46`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/Metrics/DemonsSegmentation/DemonsSegmentationMetric.cxx#L46): The return value of the second system() call is discarded, so 'if(ret)' re-tests the status of the previous (registration) call. A failed resample is reported as success and the code proceeds to read a missing warped segmentation file, which then throws an ITK exception.
  ```
    system(cmdLine.str().c_str());
    if(ret){
  ```
  Suggestion: Assign ret = system(...) before checking it.

### Test-data download over plain HTTP with no integrity check
minor; safety; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`ChangeTracker/ChangeTrackerWizard/ChangeTrackerSelectScansStep.py:55`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/ChangeTracker/ChangeTrackerWizard/ChangeTrackerSelectScansStep.py#L55): The button downloads two volumes over HTTP and loads them without a checksum. This happens only after an explicit user click, so it is not a hidden transmission, but a network-positioned attacker could substitute the file. The file is written to the temporary directory under a predictable name.
  ```
      vols = (('Timepoint1','http://www.slicer.org/slicerWiki/images/5/59/RegLib_C01_1.nrrd'),
  ```
  Suggestion: Use HTTPS and verify a checksum, or bundle the test data via the Slicer sample-data mechanism.

### Unbound vrColorMap / None opacity map when thresholds are disabled
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`ChangeTracker/ChangeTrackerWizard/ChangeTrackerSegmentROIStep.py:163`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/ChangeTracker/ChangeTrackerWizard/ChangeTrackerSegmentROIStep.py#L163): vrColorMap and self.__vrOpacityMap are only assigned inside the 'if self.__useThresholds:' block, but they are used unconditionally a few lines later (vrColorMap.RemoveAllPoints() at line 175, self.__vrOpacityMap.RemoveAllPoints() at line 185). If a saved scene has useSegmentationThresholds != 'True' (updateWidgetFromParameters sets __useThresholds = False), onEntry raises UnboundLocalError/AttributeError and the step cannot be entered.
  ```
      if self.__useThresholds:
  
        self.__vrDisplayNode = Helper.InitVRDisplayNode(roiVolume.GetID())
  ```
  Suggestion: Move the transfer-function/opacity-map setup out of the conditional, or return early when thresholds are not used.

### Unchecked [0] index on findChildren result
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`ChangeTracker/ChangeTrackerWizard/ChangeTrackerAnalyzeROIStep.py:92`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/ChangeTracker/ChangeTrackerWizard/ChangeTrackerAnalyzeROIStep.py#L92): The metric GUI is searched for a widget whose text contains 'Parameters' and index [0] is taken without checking the list length. Any metric CLI whose GUI does not contain such a widget (or a future Slicer version that renames it) raises IndexError while building the AnalyzeROI step, breaking the whole module UI.
  ```
          parametersWidget = Helper.findChildren(metricGui, text='Parameters')[0]
  ```
  Suggestion: Check the returned list before indexing and skip metrics without a parameters widget.

### Undefined name vtkMRMLScriptedModuleNode in widget constructor
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`ChangeTracker/ChangeTracker.py:43`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/ChangeTracker/ChangeTracker.py#L43): vtkMRMLScriptedModuleNode is not imported in this file (only vtk, qt, ctk and slicer come from __main__). If the tag check fails, the constructor raises NameError and the module does not open. The path is probably rarely taken, but it is a latent crash.
  ```
        if slicer.mrmlScene.GetTagByClassName( "vtkMRMLScriptedModuleNode" ) != 'ScriptedModule':
          slicer.mrmlScene.RegisterNodeClass(vtkMRMLScriptedModuleNode())
  ```
  Suggestion: Use slicer.vtkMRMLScriptedModuleNode() or drop the registration, which is redundant in current Slicer.

### Use of eval for module reloading in test helper
minor; soundness; raised by deepseek, flash-lite
- **deepseek** (info, high confidence, quote verified) [`Testing/Python/ChangeTrackerSelfTest.py:112`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/Testing/Python/ChangeTrackerSelfTest.py#L112): The three eval() calls flagged by the automatic check are the stock Slicer scripted-module-wizard reload boilerplate (onReload/onReloadAndTest). moduleName is a hardcoded default argument ('ChangeTrackerSelfTest') and the evaluated strings are built from that constant, not from user input or file contents, so there is no injection path. This looks like harmless legacy boilerplate, not concealed behavior.
  ```
      filePath = eval('slicer.modules.%s.path' % moduleName.lower())
  ```
  Suggestion: Optionally replace with getattr(slicer.modules, moduleName.lower()).path and getattr(globals()[moduleName], widgetName) to silence the pattern.
- **flash-lite** (minor, high confidence, quote verified) [`Testing/Python/ChangeTrackerSelfTest.py:112`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/Testing/Python/ChangeTrackerSelfTest.py#L112): Dynamic code execution via eval is used in the test module's reload routine, which is standard boilerplate for older Slicer scripted modules but represents minor soundness / robustness issues.
  ```
  filePath = eval('slicer.modules.%s.path' % moduleName.lower())
  ```
  Suggestion: Replace dynamic eval calls with direct attribute access or fixed string mapping where possible.

### cmake_minimum_required(VERSION 2.8.9) is rejected by CMake 4
minor; packaging; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`CMakeLists.txt:1`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/CMakeLists.txt#L1): CMake 4.x refuses to configure projects that require less than 3.5, and current Slicer builds use CMake 3.2x/4.x. This line can make the extension fail to configure on a modern build machine even though the rest of the CMake logic is fine.
  ```
  cmake_minimum_required(VERSION 2.8.9)
  ```
  Suggestion: Raise the minimum to at least 3.5 (e.g. cmake_minimum_required(VERSION 3.16...3.31)).

### validate() reports failure and then always succeeds
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified, other lines) [`ChangeTracker/ChangeTrackerWizard/ChangeTrackerDefineROIStep.py:66`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/ChangeTracker/ChangeTrackerWizard/ChangeTrackerDefineROIStep.py#L66): validationFailed() is followed unconditionally by validationSucceeded(), so the step always validates. The user can advance with no ROI; onExit then calls self.__roiSelector.currentNode().GetID() (line 219) and later steps dereference None, producing AttributeError tracebacks instead of a clear message. The same pattern appears in ChangeTrackerRegistrationStep.validate (lines 39-41) and ChangeTrackerReportROIStep.validate.
  ```
      roi = self.__roiSelector.currentNode()
      if roi == None:
        self.__parent.validationFailed(desiredBranchId, 'Error', 'Please define ROI!')
  
      self.__parent.validationSucceeded(desiredBranchId)
  ```
  Suggestion: Return after validationFailed(), or use else-branches so exactly one of validationSucceeded/validationFailed is called.

### validationSucceeded calls super().validate with the wrong arity
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`ChangeTracker/ChangeTrackerWizard/ChangeTrackerStep.py:52`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/ChangeTracker/ChangeTrackerWizard/ChangeTrackerStep.py#L52): ctkWorkflowWidgetStep.validate takes a single desiredBranchId argument; passing (True, desiredBranchId) does not match that signature, so every successful validation path can raise TypeError instead of advancing the workflow. This affects all five wizard steps because they all call validationSucceeded().
  ```
      super( ChangeTrackerStep, self ).validate( True, desiredBranchId )
  ```
  Suggestion: Call super(ChangeTrackerStep, self).validate(desiredBranchId) and signal success through the ctk API used by the target Slicer version.

### Catalog pins a moving branch rather than a commit
info; packaging; raised by haiku; **quote not found in source**
- **haiku** (info, medium confidence, quote file not found) [`ChangeTracker.json:1`](https://github.com/fedorov/ChangeTrackerPy/blob/b8e042921c64efb3104d2afb6426898e77f6a499/ChangeTracker.json#L1): A branch is allowed by policy, but the source reviewed here (commit b8e042921c64efb3104d2afb6426898e77f6a499) may not match the revision the index later builds. I could not resolve the revision from this review.
  ```
  "scm_revision": "master",
  ```
  Suggestion: Pin scm_revision to a reviewed commit hash.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
ChangeTracker is a legacy Slicer 4 wizard for longitudinal change quantification. Safety is acceptable: no telemetry, no data leaving the machine, and the flagged eval() calls are standard module-wizard reload boilerplate with constant inputs; the system() command construction in the Demons metrics is not built. The blocking issue is licensing: there is no LICENSE file and every CLI XML has an empty <license> element, so distribution permission is absent. Soundness is a concern: the module calls slicer.util.getModuleGui() and urllib.urlretrieve (both gone in Slicer 5), validate() always succeeds after failing, and the segment step can hit unbound variables. Recommend fixing the license and the Slicer 5 API breakage before merge.
Not checked: Could not build or run the extension, so the CMake configure result and the actual Slicer 5 behaviour of the wizard were not verified empirically.; Could not verify the catalog entry's scm_revision: the entry pins 'master' (a moving branch), so the exact reviewed commit is the one supplied in the prompt (b8e0429), not a resolved revision.; Could not check the upstream repository for a LICENSE file outside the files provided; the conclusion is based on the file listing and contents shown.; Did not audit the full ITK-derived .txx numerics or the 32 KB SurfaceTracking metric beyond a read-through; that metric is not built (commented out in Metrics/CMakeLists.txt).; Could not verify whether the SlicerTestingData download URL in the self-test still resolves, or the license of that test dataset.
Questions for the author: Which license do you want to distribute ChangeTracker under, and can you add a LICENSE file plus fill the <license> fields in the four CLI XML files?; Has the module been tested against a current Slicer 5 build? slicer.util.getModuleGui() and urllib.urlretrieve no longer exist there, so the wizard and the 'Load test data' button appear broken.; Is Misc/.slicerrc.py intended to ship? It contains personal /home/pieper paths and execfile of files outside the extension and is not installed by CMake.; Should the Demons metrics (which call system() with concatenated paths) be re-enabled? If so they need argv-based process launching.

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
ChangeTracker is a mature and well-structured Slicer extension providing a guided workflow wizard for quantifying anatomical changes between baseline and follow-up scans using various registration, surface tracking, and intensity difference metrics. All automated checks and source inspection confirm standard Slicer extension patterns with no blocking safety or environment concerns. The mechanical eval flags correspond to standard Slicer development reload boilerplate in test/helper scripts. 🟢 Recommend merge
Not checked: Runtime execution of C++ CLI executables (BRAINSDemonWarp, BRAINSResample, BRAINSFit) as they are external binaries invoked through Slicer CLI infrastructure.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I found no malicious or concealed behaviour, no startup side effects, and no package installs. The main blocker is that the repository has no license file and the metric XML license fields are empty, so distribution permission is missing under the index policy. Soundness is also weak: the shrink-region iterator in IntensityDifferenceMetric.cxx is initialised from the growth mask, and the wizard uses Python 2 APIs (urllib.urlretrieve, print statements in Misc) that will not run on current Slicer. The entry is pinned to the branch 'master'. Overall: needs fixes, mainly the license and the Python 3 and soundness issues.
Not checked: Could not resolve the source repository or verify the reviewed commit; I reviewed only the file contents supplied in the submission.; Did not build the extension or run the CLI metrics, the self-test or the wizard against any Slicer version.; Did not read Testing/Python/ChangeTrackerSelfTest.py beyond lines 95-160, or the rest of the wizard logic in ChangeTrackerAnalyzeROIStep and ChangeTrackerReportROIStep beyond what was included.; Did not examine the Slicer-side behaviour of brainsfit, resamplescalarvectordwivolume or cropvolume on the target Slicer version.; The Demons and SurfaceTracking metrics are not in the build path, so their code was reviewed for safety but not as shipped code.
Questions for the author: Which license applies to ChangeTracker, and will a LICENSE file be added? The ITK-derived metric sources carry the ITK copyright notice.; Which Slicer version is this targeted at? The code uses Python 2 APIs and Slicer 4 module names (for example slicer.modules.volumerendering and cropvolume).; Should the unused Metrics directories (SurfaceTracking, DemonsJacobian, DemonsSegmentation) and Misc/ be removed from the repository?

