# AI review: SurfaceFragmentsRegistration

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/sebastianandress/Slicer-SurfaceFragmentsRegistration.git at commit `a60957093b67416522b84cbde19832f657142df0`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-06T09:41:33Z; cost $0.04

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | ok | ok | ok |
| packaging | minor | ok | ok |
| license | ok | ok | ok |
| soundness | concern | ok | concern |
| utility | minor | ok | minor |
| **overall** | minor issues | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: A 3D Slicer scripted module that performs fragment-wise rigid registration of a source surface model onto a target model, iteratively finding contiguous high-accuracy zones ("fragments") below a deviation threshold and producing per-fragment transforms and deviation scalars. It targets researchers validating 3D-printed bone models (e.g. detecting displaced fracture fragments).
- **flash-lite**: An extension for 3D Slicer providing a surface fragments registration and validation method that finds multiple high-accuracy similarity zones on a source model deviating less than a definable threshold from a target model.
- **haiku**: Provides a Slicer scripted module that registers a source surface model to a target model by iteratively finding high-accuracy surface fragments, each registered separately with ICP, and maps per-fragment deviations onto the source model. It is aimed at researchers validating 3D-printed bone models (for example, detecting displaced fracture fragments).

## Disagreements (start here)

### D1. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern


## Findings all reviewers agree on

### Default target model is assigned to the source model parameter
major; soundness; raised by deepseek, flash-lite, haiku
- **deepseek** (minor, high confidence, quote verified) [`SurfaceFragmentsRegistration/SurfaceFragmentsRegistration.py:179`](https://github.com/sebastianandress/Slicer-SurfaceFragmentsRegistration/blob/a60957093b67416522b84cbde19832f657142df0/SurfaceFragmentsRegistration/SurfaceFragmentsRegistration.py#L179): Both the model and the fiducial default-selection blocks test PARAMETER_TARGETMODEL but then write PARAMETER_SOURCEMODEL, so the target model is never auto-selected and the source reference can be overwritten with a vtkMRMLMarkupsFiducialNode (lines 184-187). If that happens, process() calls GetPolyData() on a markups node (line 416) and the run fails with an AttributeError shown as 'Registration failed'.
  ```
        if not self._parameterNode.GetNodeReference(PARAMETER_TARGETMODEL):
          self._parameterNode.SetNodeReferenceID(PARAMETER_SOURCEMODEL, firstModelNode.GetID())
  ```
  Suggestion: Write PARAMETER_TARGETMODEL in the second branch of each block and do not assign fiducial nodes to the model references.
- **flash-lite** (minor, high confidence, quote verified) [`SurfaceFragmentsRegistration/SurfaceFragmentsRegistration.py:177`](https://github.com/sebastianandress/Slicer-SurfaceFragmentsRegistration/blob/a60957093b67416522b84cbde19832f657142df0/SurfaceFragmentsRegistration/SurfaceFragmentsRegistration.py#L177): In initializeParameterNode(), when setting the default target model reference ID, it mistakenly sets PARAMETER_SOURCEMODEL instead of PARAMETER_TARGETMODEL for both model and fiducial nodes. This is a minor copy-paste bug in auto-selecting default input nodes.
  ```
          if not self._parameterNode.GetNodeReference(PARAMETER_SOURCEMODEL):
            self._parameterNode.SetNodeReferenceID(PARAMETER_SOURCEMODEL, firstModelNode.GetID())
          if not self._parameterNode.GetNodeReference(PARAMETER_TARGETMODEL):
            self._parameterNode.SetNodeReferenceID(PARAMETER_SOURCEMODEL, firstModelNode.GetID())
  ```
  Suggestion: Correct PARAMETER_SOURCEMODEL to PARAMETER_TARGETMODEL on lines 180 and 187.
- **haiku** (major, high confidence, quote verified) [`SurfaceFragmentsRegistration/SurfaceFragmentsRegistration.py:179`](https://github.com/sebastianandress/Slicer-SurfaceFragmentsRegistration/blob/a60957093b67416522b84cbde19832f657142df0/SurfaceFragmentsRegistration/SurfaceFragmentsRegistration.py#L179): In initializeParameterNode, the second branch for the target model writes PARAMETER_SOURCEMODEL instead of PARAMETER_TARGETMODEL. When no target is set, the source model is written into both slots, so the target can be silently wrong and the Apply button is enabled with source==target. The same copy/paste error happens for landmarks: lines 184-187 write the first fiducial node into PARAMETER_SOURCEMODEL for both sides, so the pre-registration default is wrong too.
  ```
  if not self._parameterNode.GetNodeReference(PARAMETER_TARGETMODEL):
            self._parameterNode.SetNodeReferenceID(PARAMETER_SOURCEMODEL, firstModelNode.GetID())
  ```
  Suggestion: Use PARAMETER_TARGETMODEL, PARAMETER_TARGETLANDMARKS and the matching source/target constants on the second branch of each pair.


## Findings from some reviewers

### Only enabled test depends on network downloads and its assertion does not match the configured threshold
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`SurfaceFragmentsRegistration/SurfaceFragmentsRegistration.py:1027`](https://github.com/sebastianandress/Slicer-SurfaceFragmentsRegistration/blob/a60957093b67416522b84cbde19832f657142df0/SurfaceFragmentsRegistration/SurfaceFragmentsRegistration.py#L1027): runTest() disables the self-contained sphere test (line 926) and runs only the pelvis test, which downloads a CT volume plus the sample models, so the registered ctest (SurfaceFragmentsRegistration/CMakeLists.txt line 27) fails without network access. It also asserts meanMinDev <= 0.5 (line 1056) while the cutoff threshold is set to 1.0 (line 1040), making the test fragile.
  ```
        SampleData.downloadSamples('CTAAbdomenPanoramix')
        nodes = SampleData.downloadSamples('Surface Fragments Registration Models')
  ```
  Suggestion: Enable the offline sphere test by default and align the assertion with the configured cutoff.

### Processing mutates the user's source model and deletes scene nodes
minor; soundness; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`SurfaceFragmentsRegistration/SurfaceFragmentsRegistration.py:418`](https://github.com/sebastianandress/Slicer-SurfaceFragmentsRegistration/blob/a60957093b67416522b84cbde19832f657142df0/SurfaceFragmentsRegistration/SurfaceFragmentsRegistration.py#L418): process() removes existing point arrays from the user's source model in place and then writes many new arrays to it. It also removes every linear transform node whose name starts with 'sf_trf-' from the scene, with no confirmation. Running the algorithm again overwrites earlier results, and the data is not preserved elsewhere, so earlier results are lost. Nothing is destroyed outside the module's own namespace, but it is an unannounced side effect.
  ```
  for a in reversed(ar_names):
          if a == None: continue
          elif a.startswith(PREFIX_DEVIATION) or a.startswith(PREFIX_FRAGMENT) or a in [LET_INTERMEDIATEDISTANCES, LET_INTERMEDIATEIDS, LET_INTERMEDIATEREGISTERED]:
            parameterNode.GetNodeReference(PARAMETER_SOURCEMODEL).GetPolyData().GetPointData().RemoveArray(a)
  ```
  Suggestion: Document the in-place behaviour in the README, or work on a copy and write results to a new model node. Tell users that rerunning replaces earlier results.

### Registration runs synchronously on the GUI thread with only coarse cancellation
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`SurfaceFragmentsRegistration/SurfaceFragmentsRegistration.py:293`](https://github.com/sebastianandress/Slicer-SurfaceFragmentsRegistration/blob/a60957093b67416522b84cbde19832f657142df0/SurfaceFragmentsRegistration/SurfaceFragmentsRegistration.py#L293): logic.process() is called directly from the button slot, so Slicer is frozen for the whole run (ICP plus repeated erosion/dilation over thousands of vertices, up to Maximal Iterations). cancelRequested is only checked once per outer iteration (line 446) and the Cancel button can only be clicked when _log() calls processEvents (line 348), so the UI appears hung and cancellation is unreliable.
  ```
      self.ui.applyButton.text = 'Cancel'
      errorMessage = None
      qt.QApplication.setOverrideCursor(qt.Qt.WaitCursor)
  ```
  Suggestion: Run the computation in a CLI or a worker thread (or at least call processEvents and check cancellation inside the inner loops) and show progress.

### Sample-data URLs point at the mutable master branch and sourceModel.vtk is not in the reviewed tree
minor; packaging; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`SurfaceFragmentsRegistration/SurfaceFragmentsRegistration.py:51`](https://github.com/sebastianandress/Slicer-SurfaceFragmentsRegistration/blob/a60957093b67416522b84cbde19832f657142df0/SurfaceFragmentsRegistration/SurfaceFragmentsRegistration.py#L51): The sample data is fetched from raw master URLs rather than a pinned revision, so the content can change without review; additionally, only targetModel.vtk exists under Testing/Assets at this commit (sourceModel.vtk is absent from the file listing), so the first URI may 404 and the sample data / test_SurfaceFragmentsRegistration2 would fail.
  ```
          uris=['https://raw.githubusercontent.com/sebastianandress/Slicer-SurfaceFragmentsRegistration/master/SurfaceFragmentsRegistration/Testing/Assets/sourceModel.vtk', 'https://raw.githubusercontent.com/sebastianandress/Slicer-SurfaceFragmentsRegistration/master/SurfaceFragmentsRegistration/Testing/Assets/targetModel.vtk'],
  ```
  Suggestion: Publish both models as release assets and reference a pinned tag/commit URL.
- **haiku** (minor, low confidence, quote quote not found) [`SurfaceFragmentsRegistration/SurfaceFragmentsRegistration.py:48`](https://github.com/sebastianandress/Slicer-SurfaceFragmentsRegistration/blob/a60957093b67416522b84cbde19832f657142df0/SurfaceFragmentsRegistration/SurfaceFragmentsRegistration.py#L48): The sample-data URI points to Testing/Assets/sourceModel.vtk. In the tree listing I checked, Testing/Assets contains only targetModel.vtk. The automated scan reports a sourceModel.vtk of about 3 MB. The two sources disagree, so I could not confirm whether the sample download works. If the file is missing, the registered sample-data entry fails and the test that depends on it cannot run.
  ```
  uris=['https://raw.githubusercontent.com/sebastianandress/Slicer-SurfaceFragmentsRegistration/master/SurfaceFragmentsRegistration/Testing/Assets/sourceModel.vtk', ...
  ```
  Suggestion: Confirm the sourceModel.vtk file is committed and downloadable. Sample data over about 3 MB is better served from a GitHub release, as the template comment at lines 45-46 says.

### Tests are disabled and the test code is inconsistent
minor; utility; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`SurfaceFragmentsRegistration/SurfaceFragmentsRegistration.py:926`](https://github.com/sebastianandress/Slicer-SurfaceFragmentsRegistration/blob/a60957093b67416522b84cbde19832f657142df0/SurfaceFragmentsRegistration/SurfaceFragmentsRegistration.py#L926): The only standalone test (test_SurfaceFragmentsRegistration1) is commented out at line 926. Testing/Python/CMakeLists.txt has its registration commented out (line 2). test_SurfaceFragmentsRegistration2 downloads an unrelated CT dataset ('CTAAbdomenPanoramix') and depends on the network. Neither test runs in CI, so the algorithm's regression behaviour is not checked.
  ```
  #self.test_SurfaceFragmentsRegistration1()
        self.test_SurfaceFragmentsRegistration2()
  ```
  Suggestion: Enable a small offline test with synthetic spheres and register it in Testing/Python/CMakeLists.txt.

### _dilateExtractPD can raise KeyError when the seed region is exhausted on the first pass
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`SurfaceFragmentsRegistration/SurfaceFragmentsRegistration.py:685`](https://github.com/sebastianandress/Slicer-SurfaceFragmentsRegistration/blob/a60957093b67416522b84cbde19832f657142df0/SurfaceFragmentsRegistration/SurfaceFragmentsRegistration.py#L685): cleanFilter is only bound at the end of the loop body; if the seed vertex has no neighbours (isolated point, or all neighbours already added) the first iteration reaches this branch and l['cleanFilter'] raises KeyError, aborting the whole registration with a confusing message. The locals() lookup is also fragile.
  ```
        if len(verticesToCheck) == 0:
          l = locals()
          if l['cleanFilter']:
  ```
  Suggestion: Initialise cleanFilter = None before the loop and test it directly.
- **haiku** (minor, medium confidence, quote verified) [`SurfaceFragmentsRegistration/SurfaceFragmentsRegistration.py:685`](https://github.com/sebastianandress/Slicer-SurfaceFragmentsRegistration/blob/a60957093b67416522b84cbde19832f657142df0/SurfaceFragmentsRegistration/SurfaceFragmentsRegistration.py#L685): _dilateExtractPD tests l['cleanFilter'] through locals(). On the first pass through the loop the local cleanFilter is never assigned, so if the vertex set is exhausted before any cleanFilter is created, the lookup raises KeyError instead of returning an empty polydata.
  ```
  if len(verticesToCheck) == 0:
            l = locals()
            if l['cleanFilter']:
  ```
  Suggestion: Initialise cleanFilter = None before the loop and test `if cleanFilter is not None`.

### _regionMostCommonIds returns the last intersecting region instead of the one with most common ids
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`SurfaceFragmentsRegistration/SurfaceFragmentsRegistration.py:846`](https://github.com/sebastianandress/Slicer-SurfaceFragmentsRegistration/blob/a60957093b67416522b84cbde19832f657142df0/SurfaceFragmentsRegistration/SurfaceFragmentsRegistration.py#L846): maxIntersects is assigned but never compared, so every region with any overlap replaces the previous choice; the fragment that is finally registered (line 506) is therefore the last overlapping region, not the one sharing the most vertices with the initialization piece. This silently degrades the fragment selection the algorithm is built around.
  ```
        if len(np.intersect1d(ar,ids)) > 0 and len(ar) >= minSize:
          maxIntersects = len(np.intersect1d(ar,ids))
          r = p
  ```
  Suggestion: Compare the intersection size against maxIntersects before updating r.

### process() deletes scene nodes by name prefix, including nodes the user may have created
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified, other lines) [`SurfaceFragmentsRegistration/SurfaceFragmentsRegistration.py:321`](https://github.com/sebastianandress/Slicer-SurfaceFragmentsRegistration/blob/a60957093b67416522b84cbde19832f657142df0/SurfaceFragmentsRegistration/SurfaceFragmentsRegistration.py#L321): Every linear transform whose name starts with 'sf_trf-' is removed from the scene on each Apply, without confirmation and without checking that the module created it. A user who renamed or duplicated a transform with that prefix loses it (and any node referencing it) silently. The same pattern is used for point-data arrays on the source model (lines 414-421).
  ```
      trfNodes = slicer.util.getNodesByClass("vtkMRMLLinearTransformNode")
      for node in reversed(trfNodes):
          if node.GetName().startswith(PREFIX_TRANSFORMATION):
            slicer.mrmlScene.RemoveNode(node)
  ```
  Suggestion: Track the nodes created by the module (e.g. in the parameter node or a dedicated subject hierarchy folder) and remove only those, or ask the user before deleting.

### Copyright year and clinical-use disclaimer should be made explicit
info; license; raised by haiku
- **haiku** (info, medium confidence, quote verified) [`README.md:1`](https://github.com/sebastianandress/Slicer-SurfaceFragmentsRegistration/blob/a60957093b67416522b84cbde19832f657142df0/README.md#L1): LICENSE.md says Copyright (c) 2019 and README.md says 2021. The Slicer license (Part B, para 4) states the software is for research only and not for clinical use. README.md does not mention that restriction, so users may treat the tool as clinically validated.
  ```
  **Copyright &copy; 2021, Sebastian Andreß**\
  ```
  Suggestion: Align the copyright year and add a research-use-only notice to the README.

### In-module help text is empty and README still says the extension is not yet available
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`SurfaceFragmentsRegistration/SurfaceFragmentsRegistration.py:24`](https://github.com/sebastianandress/Slicer-SurfaceFragmentsRegistration/blob/a60957093b67416522b84cbde19832f657142df0/SurfaceFragmentsRegistration/SurfaceFragmentsRegistration.py#L24): Users opening the module see no help in Slicer, and README.md line 65 still states the extension 'will be available in the Extension Manager ... soon', which is stale now that it is catalogued. Documentation exists in README.md, so this is cosmetic.
  ```
      self.parent.helpText = ""
  ```
  Suggestion: Fill helpText with a short description and link, and update the README installation section.

### Multi-megabyte binary VTK test assets are committed to the repository
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`SurfaceFragmentsRegistration/SurfaceFragmentsRegistration.py:45`](https://github.com/sebastianandress/Slicer-SurfaceFragmentsRegistration/blob/a60957093b67416522b84cbde19832f657142df0/SurfaceFragmentsRegistration/SurfaceFragmentsRegistration.py#L45): Testing/Assets/targetModel.vtk is ~1.9 MB and the referenced sourceModel.vtk ~3 MB; the module's own comment recommends keeping such data out of the repository. This slows clones and extension packaging but does not break loading.
  ```
      # To ensure that the source code repository remains small (can be downloaded and installed quickly)
      # it is recommended to store data sets that are larger than a few MB in a Github release.
  ```
  Suggestion: Move the models to a GitHub release and download them on demand.

### Provenance and license of the bundled pelvis model data are not stated
info; license; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`README.md:57`](https://github.com/sebastianandress/Slicer-SurfaceFragmentsRegistration/blob/a60957093b67416522b84cbde19832f657142df0/README.md#L57): The extension ships and downloads patient-derived surface models (Testing/Assets/*.vtk) without stating their source, de-identification or redistribution terms. The code license covers the software, not necessarily the data.
  ```
  Two segmentations of a pelvis (e.g. one before and one after 3D printing) are compared. One shows a fracture with a displaced fragment (screenshot above, red, Source Model), the other is a correct match to the CT (screenshot above, green, Target Model).
  ```
  Suggestion: State the origin and license of the sample models in the README (or confirm they are synthetic/de-identified and freely redistributable).


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): minor issues
No malicious or concealed behavior: no telemetry, no uploads, no eval/pickle, no pip installs, no sys.path or global side effects; imports are only numpy/vtk/qt/slicer. The license is the Slicer BSD-style agreement, which permits distribution. The catalog entry is consistent (EXTENSION_DEPENDS "NA" matches empty build_dependencies; CMake installs the module script and resources). Soundness has several real but non-blocking bugs: wrong parameter written in initializeParameterNode, a "most common region" helper that never compares counts, a KeyError path in _dilateExtractPD, prefix-based deletion of scene nodes, and long computation on the GUI thread. Sample-data URLs point at the mutable master branch. Recommend merge with non-blocking fixes.
Not checked: The exact upstream commit a60957093b67416522b84cbde19832f657142df0 could not be resolved or diffed; the catalog entry uses scm_revision 'master', so the reviewed source is the snapshot provided, not a verified commit.; Binary assets (SurfaceFragmentsRegistration.png, Resources/*.png, exampleOutput.gif, Testing/Assets/targetModel.vtk) could not be read as text; their content was not inspected beyond file size.; sourceModel.vtk (~3 MB) was not available in the provided tree, so the sample-data download and test_SurfaceFragmentsRegistration2 could not be verified end to end.; No build, CMake configure, or test run was possible; packaging was assessed by reading CMakeLists.txt files only.; Runtime behaviour of the VTK filters (vtkThreshold/vtkSelection index handling in _openingPD, numpy_to_vtk on range objects) was not executed and is not verified.

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
SurfaceFragmentsRegistration is a 3D Slicer extension that implements an iterative surface fragment registration and validation algorithm. Code inspection reveals a clean implementation following Slicer's ScriptedLoadableModule conventions, correct CMake packaging, proper licensing, and no security or environment concerns. A minor copy-paste bug in default node initialization was noted, but overall the extension is well-crafted and ready for inclusion. 🟢 Recommend merge
Not checked: Execution of the iterative registration algorithm on large real-world 3D models (tested via code inspection only).

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I read the catalog entry, the top-level and module CMake files, the full Python module, the README and the license. I found no malicious code, no network or subprocess use beyond user-triggered sample-data download, and no package installs. The main issues are soundness bugs in the parameter defaults (the target model is set to the source model), a sample-data entry that may point to a missing file, and in-place mutation of the user's source model and scene transform nodes. The license is the Slicer BSD-style license, which permits distribution and states the software is not for clinical use. I rate the entry as needs fixes for the soundness items, not blocking.
Not checked: Did not resolve scm_url or scm_revision 'master' to a commit; the exact reviewed revision is unknown.; Did not run the module, CMake build, or tests; no Slicer install was available.; Did not read the .ui file, the icon, the .gitignore, or the binary images and the large Testing/Assets/targetModel.vtk.; Could not confirm whether Testing/Assets/sourceModel.vtk (about 3 MB, per the scan hint) exists in the repository.; Did not check the upstream paper or its reported validation of the algorithm.

