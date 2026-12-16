# AI review: GeodesicSlicer

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/FredericBr/SlicerGeodesic at commit `9641c81e8fef5183594f53f40bffad01b1a0a0b8`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2026-12-16T03:36:21Z; cost $0.09

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | minor |
| environment | ok | ok | ok |
| packaging | minor | ok | minor |
| license | ok | ok | minor |
| soundness | concern | ok | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: GeodesicSlicer is a Slicer module for neuro-navigation research: it builds a scalp mesh from a T1 volume, computes geodesic (Dijkstra) paths on that mesh to measure distances, derives the EEG 10-20 electrode layout, projects a stimulation site onto the scalp, and computes rTMS motor-threshold correction factors. It targets researchers and clinicians doing MRI-guided TMS/EEG targeting.
- **flash-lite**: GeodesicSlicer is a 3D Slicer scripted module for calculating geodesic paths on 3D structures, drawing the 10-20 EEG electrode system, projecting scalp stimulation sites, and calculating rTMS motor threshold correction factors.
- **haiku**: GeodesicSlicer is a Slicer scripted module that computes geodesic (Dijkstra) paths over a scalp surface mesh. It places EEG 10-20 electrode fiducials, projects a stimulation site to the scalp, and gives a rTMS motor-threshold correction, for researchers doing non-invasive brain stimulation targeting.

## Disagreements (start here)

### D1. Attribute reuse replaces the motor-threshold slider with an int and later crashes
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (minor, high confidence, quote verified) [`GeodesicSlicer/GeodesicSlicer.py:473`](https://github.com/FredericBr/SlicerGeodesic/blob/9641c81e8fef5183594f53f40bffad01b1a0a0b8/GeodesicSlicer/GeodesicSlicer.py#L473): After 'Correct the motor threshold' is clicked once, self.MTunadjusted is an int instead of the ctkSliderWidget. Any later call to onM1SiteOff (line 453, 'self.MTunadjusted.enabled = False') then raises AttributeError. In addition, self.skip only exists if the slider's valueChanged signal fired, so clicking the button without touching the slider can raise AttributeError immediately.
  ```
  def onApplyCorrect(self):
      logic = GeodesicSlicerLogic()
      self.MTunadjusted = self.skip
  ```
  Suggestion: Keep the widget in a separate attribute (e.g. self.MTunadjustedWidget) and read the value with self.MTunadjustedWidget.value; initialise self.skip in setup().
- **haiku** (major, high confidence, quote verified) [`GeodesicSlicer/GeodesicSlicer.py:475`](https://github.com/FredericBr/SlicerGeodesic/blob/9641c81e8fef5183594f53f40bffad01b1a0a0b8/GeodesicSlicer/GeodesicSlicer.py#L475): self.MTunadjusted is first set to a ctkSliderWidget (line 340). onApplyCorrect then overwrites it with an int (line 475). When the user toggles 'M1 Point placed' again, onM1SiteOff and onM1SiteOn set attributes on it (lines 453 and 463: self.MTunadjusted.enabled = ...). Attribute assignment on an int raises AttributeError, so the GUI stops responding to that control.
  ```
  self.MTunadjusted = self.skip
  ```
  Suggestion: Do not reuse the widget attribute name for a value. Pass self.skip (or the slider's value) to CorrectedPoint and keep the widget reference intact.
- haiku on re-check: **rating concern**: Real. GeodesicSlicer.py:340 creates the slider (`self.MTunadjusted = ctk.ctkSliderWidget()`). Line 475 then overwrites it with an int (`self.MTunadjusted = self.skip`). Line 478 passes that int onward, and lines 453 and 463 call `self.MTunadjusted.enabled = ...` in onM1SiteOff/onM1SiteOn, which raises AttributeError on the int. Because onM1SiteOff raises at line 453, lines 454-457 (applyButtonProject, MTadjusted, MTadjusted2 updates) are skipped, so the M1 toggle is left half-applied. This is a functional bug, not a safety issue, and it does not destroy data. Severity is major for the broken workflow. The deepseek claim that clicking the button without touching the slider raises immediately is doubtful. Line 344 connects valueChanged before line 345 sets `value = 100.0`, so onTubeUpdated (line 471) should set self.skip during construction.
- flash-lite on re-check: **rating minor**: GeodesicSlicer/GeodesicSlicer.py:475 assigns self.MTunadjusted = self.skip, overwriting the slider widget with an int. Subsequent calls to onM1SiteOff/On (lines 453, 463) call .enabled on it and raise AttributeError.
- deepseek on re-check: **real: yes, minor**: Verified in GeodesicSlicer/GeodesicSlicer.py: line 340 `self.MTunadjusted = ctk.ctkSliderWidget()` (widget), line 344 connects valueChanged to onTubeUpdated, line 471 `self.skip = int(newValue)`, and line 475 `self.MTunadjusted = self.skip` replaces the widget attribute with an int. Later onM1SiteOff line 453 `self.MTunadjusted.enabled = False` and onM1SiteOn line 463 `self.MTunadjusted.enabled = True` then raise AttributeError on an int, so the M1 radio buttons stop working after 'Correct the motor threshold' was clicked once. The secondary claim that self.skip may not exist is doubtful: line 345 `self.MTunadjusted.value = 100.0` runs after the connect at line 344, and ctkSliderWidget emits valueChanged when value is set, so skip is normally defined; also onM1SiteOff(True) at line 381 runs while MTunadjusted is still the widget. Impact is a broken GUI section in the module's own widget, recoverable by reloading the module, no data loss -> minor, not major.

### D2. Hardcoded MRML node names: hides the wrong segmentation and recolors an unrelated model
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`GeodesicSlicer/GeodesicSlicer.py:640`](https://github.com/FredericBr/SlicerGeodesic/blob/9641c81e8fef5183594f53f40bffad01b1a0a0b8/GeodesicSlicer/GeodesicSlicer.py#L640): mesh() and mesh2() (same pattern at lines 759 and 764) look up nodes by auto-generated ID instead of using the segmentationNode they just created and the node returned by loadModel(). In any scene that already contains a segmentation or model node, the newly created nodes get different IDs, so the module hides the user's own segmentation node and recolors an unrelated model node; if no node with that exact ID exists, slicer.util.getNode raises and the whole 'Create a mesh' action fails after the STL has already been written.
  ```
  SegNode_View = slicer.util.getNode('vtkMRMLSegmentationNode1')
      SegNode_View.SetDisplayVisibility(0)
  
      slicer.util.loadModel(name2)
  
      #Add skin color
  ```
  Suggestion: Use the local segmentationNode variable and the node returned by slicer.util.loadModel(name2) instead of getNode('vtkMRMLSegmentationNode1') / getNode('vtkMRMLModelNode4').
- **haiku** (minor, medium confidence, quote verified) [`GeodesicSlicer/GeodesicSlicer.py:640`](https://github.com/FredericBr/SlicerGeodesic/blob/9641c81e8fef5183594f53f40bffad01b1a0a0b8/GeodesicSlicer/GeodesicSlicer.py#L640): The code assumes the scene has nodes named 'vtkMRMLSegmentationNode1' and 'vtkMRMLModelNode4'. If the user's scene differs, the wrong node is hidden or recoloured, or the call raises. mesh2 also calls time.sleep(5) and time.sleep(3) (lines 707, 716, 740) on the GUI thread, which freezes the UI.
  ```
  SegNode_View = slicer.util.getNode('vtkMRMLSegmentationNode1')
        SegNode_View.SetDisplayVisibility(0)
  
        slicer.util.loadModel(name2)
  
        #Add skin color
  ```
  Suggestion: Use the node objects returned by the APIs (for example from loadModel's return value) rather than fixed names, and remove the sleeps.
- haiku on re-check: **rating concern**: Real. GeodesicSlicer.py:640 and 759 use `slicer.util.getNode('vtkMRMLSegmentationNode1')` and 646 and 764 use `slicer.util.getNode('vtkMRMLModelNode4')`. The nodes are not the ones created by the code. mesh2 creates its segmentation at line 688 via AddNewNodeByClass and loads the model at line 643/761 without keeping a reference. In a scene that already has segmentations or models, the wrong node is hidden or recolored (the user's own segmentation can be hidden), or getNode raises after the STL has already been written (lines 630-632, 748-750). The effects are reversible display changes with no data loss, so minor. The reference fix is to use the segmentationNode and the loadModel return value. Soundness rating: concern, from this plus D1, D3, D4.
- flash-lite on re-check: **rating minor**: GeodesicSlicer/GeodesicSlicer.py:640 and 759 look up hardcoded 'vtkMRMLSegmentationNode1' and 'vtkMRMLModelNode4' by name.
- deepseek on re-check: **real: yes, major**: Verified: mesh() at GeodesicSlicer/GeodesicSlicer.py:640-649 does `SegNode_View = slicer.util.getNode('vtkMRMLSegmentationNode1')` / `SegNode_View.SetDisplayVisibility(0)` and `ModelNode_color= slicer.util.getNode('vtkMRMLModelNode4')`, and mesh2() repeats the same pattern at lines 759-767, although the segmentation node was just created with slicer.mrmlScene.AddNewNodeByClass (line 688) and the model was returned by slicer.util.loadModel (line 761). In any scene that already contains a segmentation/model node the new nodes get different IDs, so the module hides the user's own segmentation and recolors an unrelated model node, or slicer.util.getNode raises after the STL was already written. This silently alters nodes the module did not create and can abort the workflow -> major. The time.sleep(5)/time.sleep(5)/time.sleep(3) calls at lines 707, 716, 740 on the GUI thread are also real and freeze the UI for ~13 s (minor part of the same finding).

### D3. Shortest-path and draw buttons use the EEG section's model selector, not the one shown
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (minor, high confidence, quote verified, other lines) [`GeodesicSlicer/GeodesicSlicer.py:171`](https://github.com/FredericBr/SlicerGeodesic/blob/9641c81e8fef5183594f53f40bffad01b1a0a0b8/GeodesicSlicer/GeodesicSlicer.py#L171): self.inputTargetModelSelector is created twice (lines 171 and 234) and self.applyButton twice (lines 184 and 247); the second assignment overwrites the attribute. 'Find the shortest path' and 'Draw the shortest path' therefore read the model selected in the 10-20 electrode section, not the one in their own section, which can silently produce measurements on the wrong mesh.
  ```
  self.inputTargetModelSelector = slicer.qMRMLNodeComboBox()
      self.inputTargetModelSelector.nodeTypes = ( ("vtkMRMLModelNode"), "" )
  ```
  Suggestion: Give each section its own attribute name (e.g. self.pathModelSelector, self.eegModelSelector, self.applyButtonPath, self.applyButtonEEG).
- **haiku** (major, high confidence, quote verified, other lines) [`GeodesicSlicer/GeodesicSlicer.py:171`](https://github.com/FredericBr/SlicerGeodesic/blob/9641c81e8fef5183594f53f40bffad01b1a0a0b8/GeodesicSlicer/GeodesicSlicer.py#L171): The shortest-path combo box is created at line 171 and added to parametersFormLayout at line 181. Line 234 creates a second combo box with the same attribute name, so the Python reference now points to the EEG-section widget. onApplyButton and onApplyButtonDraw (lines 414 and 419) call self.inputTargetModelSelector.currentNode(). The user's visible selection in the shortest-path section is ignored, and the computation runs on whatever model the hidden EEG combo selected.
  ```
  self.inputTargetModelSelector = slicer.qMRMLNodeComboBox()
  ```
  Suggestion: Rename the second selector (for example self.eegModelSelector) and keep a separate reference for each section.
- haiku on re-check: **rating concern**: Real. The shortest-path selector is created at GeodesicSlicer.py:171 and added at line 181. The EEG selector reuses the same attribute at line 234 (`self.inputTargetModelSelector = slicer.qMRMLNodeComboBox()`) and is added at line 244. The shortest-path handlers use the attribute: line 414 `logic.run_djikstra(self.SourceSelector, self.lengthLineEdit, self.inputTargetModelSelector.currentNode())` and line 419 `logic.draw(self.SourceSelector, self.inputTargetModelSelector.currentNode())`. So the visible selector in the shortest-path section is ignored and the computation uses the hidden EEG-section combo box. This can silently compute on a different mesh than the one shown. The applyButton overwrite (lines 184 and 247) is real too, but the signal connections survive because the widgets stay alive. Major, since it is a silent wrong-input problem for measurements.
- flash-lite on re-check: **rating minor**: GeodesicSlicer/GeodesicSlicer.py:234 redefines self.inputTargetModelSelector, overwriting the one from line 171.
- deepseek on re-check: **real: yes, major**: Verified: GeodesicSlicer/GeodesicSlicer.py:171 creates self.inputTargetModelSelector and line 181 adds it to parametersFormLayout (shortest-path section); line 234 creates a second combo box under the same attribute name and line 244 adds it to EEGFormLayout, so the attribute now refers to the EEG-section widget. onApplyButton line 414 `logic.run_djikstra(self.SourceSelector, self.lengthLineEdit, self.inputTargetModelSelector.currentNode())` and onApplyButtonDraw line 419 `logic.draw(self.SourceSelector, self.inputTargetModelSelector.currentNode())` therefore use the EEG combo, ignoring the model the user selected in the shortest-path section. The result is a silently wrong geodesic length on the wrong mesh -> major (wrong measurement presented to the user, no error shown).

### D4. Unbounded while loop can hang the Slicer GUI indefinitely
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`GeodesicSlicer/GeodesicSlicer.py:1036`](https://github.com/FredericBr/SlicerGeodesic/blob/9641c81e8fef5183594f53f40bffad01b1a0a0b8/GeodesicSlicer/GeodesicSlicer.py#L1036): The Cz search in EEG() iterates until the coronal and sagittal midpoints coincide, with no iteration cap and no cancellation check. Each iteration runs several full-mesh Dijkstra computations on the GUI thread. On a degenerate or noisy mesh where the two point IDs never converge, the loop never exits and Slicer becomes unresponsive with no way for the user to abort.
  ```
  while closestPointIdCz_tmp_cor !=closestPointIdCz_tmp_sag:
  ```
  Suggestion: Add a maximum iteration count (and/or a tolerance on the point positions) and report an error to the user when convergence fails.
- **haiku** (minor, medium confidence, quote verified) [`GeodesicSlicer/GeodesicSlicer.py:1036`](https://github.com/FredericBr/SlicerGeodesic/blob/9641c81e8fef5183594f53f40bffad01b1a0a0b8/GeodesicSlicer/GeodesicSlicer.py#L1036): The Cz search alternates between the coronal and sagittal midpoints. The loop exits only when they match (line 1141, then break at line 1147), and there is no iteration cap or timeout. On some meshes the two estimates may oscillate and never match, which freezes Slicer on the GUI thread. If the loop exits without the break, closestPointIdCz is never defined and line 1157 raises NameError.
  ```
  while closestPointIdCz_tmp_cor !=closestPointIdCz_tmp_sag:
  ```
  Suggestion: Add a maximum iteration count, report failure through errorDisplay, and run the computation with progress updates or in a worker.
- haiku on re-check: **rating minor**: Real. GeodesicSlicer.py:1036 `while closestPointIdCz_tmp_cor !=closestPointIdCz_tmp_sag:` has no iteration cap or cancellation. It is a fixed-point iteration on the GUI thread (each pass runs Dijkstra on the full mesh). Oscillation between two point IDs could in principle loop forever, so a freeze is possible, but I did not confirm that such meshes occur. The loop also exits via the break at line 1147 when the IDs match. Haiku's NameError is a narrower real path: `closestPointIdCz_tmp_sag=0` (line 1034) means that if `closestPointIdCz_tmp_cor` is initially 0, the loop body never runs and `closestPointIdCz` is undefined at line 1157. A freeze with no abort and no progress is a usability and soundness problem, not a safety one. Minor is my rating.
- flash-lite on re-check: **rating minor**: GeodesicSlicer/GeodesicSlicer.py:1036 has a while loop comparing point IDs without an iteration limit.
- deepseek on re-check: **real: yes, major**: Verified: GeodesicSlicer/GeodesicSlicer.py:1036 `while closestPointIdCz_tmp_cor !=closestPointIdCz_tmp_sag:` has no iteration cap and no cancellation check; the only exit is the break at line 1147 inside `if closestPointIdCz_tmp_cor == closestPointIdCz_tmp_sag:` (line 1141). Each iteration runs four full-mesh vtkDijkstraGraphGeodesicPath computations (lines 1051-1055, 1102-1106) on the GUI thread, so a non-converging/oscillating case hangs Slicer with no way to abort. The unbounded loop is real; haiku's extra claim that closestPointIdCz can be undefined (NameError at line 1157) is not correct, because the loop can only terminate through the break that assigns closestPointIdCz at line 1146. Conditional but potentially permanent GUI freeze -> major.

### D5. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, concern, concern)**
Ratings: deepseek concern, flash-lite ok, haiku concern
- haiku on re-check: **rating concern**: I rate soundness as concern. Verified soundness defects: D1 breaks the M1 toggle workflow (line 475 replaces the slider with an int, and line 453 then raises); D3 computes on the wrong model selector (line 234 overwrites line 171, and lines 414/419 read the attribute); D2 uses hardcoded node IDs (lines 640, 646, 759, 764); D4 has an unbounded GUI-thread loop (line 1036). There are also time.sleep calls on the GUI thread (lines 707, 716, 740) and long Dijkstra work run with processEvents only. None of these is a blocking safety issue, but together they support concern rather than ok. flash-lite's ok is too lenient given D1 and D3 are real.
- flash-lite on re-check: **rating concern**: Multiple soundness bugs (attribute overwrite, hardcoded node names, duplicate widget creation, unbounded loop) justify a concern rating for overall soundness.
- deepseek on re-check: **rating concern**: Soundness is not ok: besides D1-D4 I read GeodesicSlicer/GeodesicSlicer.py:408-409 where onSelect uses `self.outputSelector.currentNode()` although no outputSelector is ever created (dead code, not connected, so harmless but broken), heavy Dijkstra/segmentation work runs on the GUI thread with only a progress dialog (e.g. lines 786-883, 969-1147), cleanup() is `pass` (line 387-388), and mesh2 blocks with time.sleep (lines 707, 716, 740). Several real functional defects that silently produce wrong results or break the widget justify 'concern' rather than 'ok'.


## Findings from some reviewers

### Dead code references a non-existent attribute (self.outputSelector)
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`GeodesicSlicer/GeodesicSlicer.py:408`](https://github.com/FredericBr/SlicerGeodesic/blob/9641c81e8fef5183594f53f40bffad01b1a0a0b8/GeodesicSlicer/GeodesicSlicer.py#L408): onSelect() refers to self.outputSelector, which is never created; if it were ever connected it would raise AttributeError. It is currently not connected to any signal, so it is dead code that misleads maintainers.
  ```
  def onSelect(self):
      self.applyButton.enabled = self.inputTargetModelSelector.currentNode() and self.outputSelector.currentNode()
  ```
  Suggestion: Remove onSelect() or implement it against the widgets that actually exist.

### Electrode selection depends on fixed fiducial indices
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`GeodesicSlicer/GeodesicSlicer.py:1771`](https://github.com/FredericBr/SlicerGeodesic/blob/9641c81e8fef5183594f53f40bffad01b1a0a0b8/GeodesicSlicer/GeodesicSlicer.py#L1771): The electrode list is sliced by position, which assumes the exact fiducial order and count produced by EEG(). If the user edits, reorders, or adds fiducials, the nearest-electrode results and the Cz/M1 indexing (line 1884, GetNumberOfFiducials()-3) are wrong, and no error is raised.
  ```
  EEG_electrodes_real=EEG_electrodes[4:-3] #remove nasion,inion,tragus left & right, stim_point & T3P3
  ```
  Suggestion: Select electrodes by label name, and validate the fiducial count and labels before computing.

### Long computations on the GUI thread with time.sleep and progress dialogs never closed
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified, other lines) [`GeodesicSlicer/GeodesicSlicer.py:593`](https://github.com/FredericBr/SlicerGeodesic/blob/9641c81e8fef5183594f53f40bffad01b1a0a0b8/GeodesicSlicer/GeodesicSlicer.py#L593): mesh2() blocks the GUI with time.sleep(5)/sleep(5)/sleep(3) (lines 707, 716, 740) and all long operations (mesh, EEG, ProjectedPoint, CorrectedPoint) run in the button slot. The progress dialogs created with slicer.util.createProgressDialog() are set to 100 but never closed on success (only the error path at line 1679 calls progressBar.close()), so dialogs linger after the operation finishes.
  ```
  progressBar.value = 10
      time.sleep(5)
      # Smoothing 1
  ```
  Suggestion: Move the heavy work to a CLI or a worker thread (slicer.util.ProgressDialog / qSlicerCLIProgressDialog), remove the sleeps, and close the progress dialog in a finally block.

### Python unittest registered although the module script contains no test class
minor; packaging; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`GeodesicSlicer/CMakeLists.txt:22`](https://github.com/FredericBr/SlicerGeodesic/blob/9641c81e8fef5183594f53f40bffad01b1a0a0b8/GeodesicSlicer/CMakeLists.txt#L22): GeodesicSlicer.py imports unittest (line 57) but defines no unittest.TestCase subclass and has no __main__ block, while GeodesicSlicer/Testing/Python/CMakeLists.txt is entirely commented out. The registered test therefore exercises nothing, giving a false impression of test coverage.
  ```
  if(BUILD_TESTING)
  
      # Register the unittest subclass in the main script as a ctest.
      # Note that the test will also be available at runtime.
      slicer_add_python_unittest(SCRIPT ${MODULE_NAME}.py)
  ```
  Suggestion: Add a real module test (e.g. GeodesicSlicerModuleTest.py) or remove the unittest registration.
- **haiku** (minor, high confidence, quote verified) [`GeodesicSlicer/CMakeLists.txt:26`](https://github.com/FredericBr/SlicerGeodesic/blob/9641c81e8fef5183594f53f40bffad01b1a0a0b8/GeodesicSlicer/CMakeLists.txt#L26): The CTest entry runs GeodesicSlicer.py, but that file defines no ScriptedLoadableModuleTest class. The extension therefore has no automated check of the geodesic or EEG computations. GeodesicSlicer/Testing/Python/CMakeLists.txt has its only test line commented out.
  ```
  slicer_add_python_unittest(SCRIPT ${MODULE_NAME}.py)
  ```
  Suggestion: Add a ScriptedLoadableModuleTest with a small synthetic mesh, or with the bundled template data, to check path lengths and the 10-20 landmark placement.

### README points to a License.txt that does not exist; two CeCILL copies are included
minor; license; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`README.md:13`](https://github.com/FredericBr/SlicerGeodesic/blob/9641c81e8fef5183594f53f40bffad01b1a0a0b8/README.md#L13): The licence is CeCILL 2.1 (LICENSE, and a French duplicate in LICENCE), which permits distribution. The broken reference does not block distribution, but it leaves users unsure which file governs.
  ```
  - See License.txt for information on using and contributing.
  ```
  Suggestion: Point the README to LICENSE and keep one licence file.

### STL written next to the input volume without asking, silently overwriting
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`GeodesicSlicer/GeodesicSlicer.py:626`](https://github.com/FredericBr/SlicerGeodesic/blob/9641c81e8fef5183594f53f40bffad01b1a0a0b8/GeodesicSlicer/GeodesicSlicer.py#L626): The output path is derived from the input volume's file name, so the mesh is written into the user's data directory as '<volume>.nii.stl' with no confirmation and no overwrite check; an existing file with that name is replaced. It also fails (AttributeError) when the volume has no storage node or was not loaded from a file, and fails when the directory is read-only.
  ```
  volumeNode2 = slicer.util.getNode(nom)
      filename2 = volumeNode2.GetStorageNode().GetFileName()
      nom=filename2+'.stl'
      logging.info('Model is writing')
      writer.SetFileName(nom)
  ```
  Suggestion: Write to a user-chosen output path or a temporary directory, check for an existing file, and handle a missing storage node gracefully.
- **haiku** (minor, medium confidence, quote verified) [`GeodesicSlicer/GeodesicSlicer.py:628`](https://github.com/FredericBr/SlicerGeodesic/blob/9641c81e8fef5183594f53f40bffad01b1a0a0b8/GeodesicSlicer/GeodesicSlicer.py#L628): The output path is the input volume's storage file name plus '.stl', in the user's data folder. Any existing file with that name (for example a previous run's output or a user file) is overwritten without a prompt. The same pattern appears in mesh2. The write location is not stated in the UI.
  ```
  nom=filename2+'.stl'
        logging.info('Model is writing')
        writer.SetFileName(nom)
  ```
  Suggestion: Ask the user for an output path or write to a module-owned folder, and warn before overwriting.

### draw() reloads the model inside the loop and rewires its poly data connection
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`GeodesicSlicer/GeodesicSlicer.py:955`](https://github.com/FredericBr/SlicerGeodesic/blob/9641c81e8fef5183594f53f40bffad01b1a0a0b8/GeodesicSlicer/GeodesicSlicer.py#L955): For every pair of fiducials a new copy of the model is loaded into the scene and its poly data connection is replaced by the Dijkstra output, so the scene accumulates duplicate models and the displayed geometry is not the computed path. The 'Draw the shortest path' button therefore does not do what its tooltip claims.
  ```
  model2 = slicer.util.loadModel(filename)
          model2.GetDisplayNode().SetColor(1,0,0)
          dijkstra2 = vtk.vtkDijkstraGraphGeodesicPath()
          dijkstra2.SetInputConnection(model2.GetPolyDataConnection())
          model2.SetPolyDataConnection(dijkstra2.GetOutputPort())
  ```
  Suggestion: Load the model once, compute the path with vtkDijkstraGraphGeodesicPath, and add the resulting polyline as a separate model node.
- **haiku** (minor, medium confidence, quote verified) [`GeodesicSlicer/GeodesicSlicer.py:955`](https://github.com/FredericBr/SlicerGeodesic/blob/9641c81e8fef5183594f53f40bffad01b1a0a0b8/GeodesicSlicer/GeodesicSlicer.py#L955): Inside the loop over fiducial pairs, the code loads the model file from disk again each time. Each call adds a new model node to the scene, and the results are not cleaned up. Running the draw button repeatedly accumulates models.
  ```
  model2 = slicer.util.loadModel(filename)
            model2.GetDisplayNode().SetColor(1,0,0)
  ```
  Suggestion: Load the model once outside the loop, or work from the existing model node, and remove previous path outputs before drawing.

### ~95 MB of sample data committed to the source repository
minor; packaging; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`README.md:15`](https://github.com/FredericBr/SlicerGeodesic/blob/9641c81e8fef5183594f53f40bffad01b1a0a0b8/README.md#L15): The automated scan reports Example_template/Template.nii (25 MB) and Example_template/Template.stl (70 MB) in the repository. Every extension build clones this data, and the STL is a derived artefact of the NIfTI. This is not a build failure but is avoidable weight in the source repository.
  ```
  ### Template
  In Example_template folder
  ```
  Suggestion: Keep only the NIfTI (or a downsampled version) and generate the STL with the module, or host the sample data as a downloadable archive.
- **haiku** (minor, low confidence, quote verified) [`README.md:15`](https://github.com/FredericBr/SlicerGeodesic/blob/9641c81e8fef5183594f53f40bffad01b1a0a0b8/README.md#L15): The automated scan reports Example_template/Template.nii (25 MB) and Template.stl (70 MB) in the repository. Sample data of this size bloats the source checkout and is not part of the extension build. I could not open these files to confirm their contents or licence.
  ```
  ### Template
  In Example_template folder
  ```
  Suggestion: Host the template data on a download location or the Slicer sample-data store, and document how users fetch it.

### Catalog pins the branch 'master' rather than the reviewed commit
info; packaging; raised by haiku; **quote not found in source**
- **haiku** (info, medium confidence, quote file not found) [`GeodesicSlicer.json:1`](https://github.com/FredericBr/SlicerGeodesic/blob/9641c81e8fef5183594f53f40bffad01b1a0a0b8/GeodesicSlicer.json#L1): Branch references are allowed by policy, but the code that the index builds can change without a review. I did not resolve the branch to a commit, so I could not confirm that 9641c81 is the current tip.
  ```
  "scm_revision": "master",
  ```
  Suggestion: Pin scm_revision to the reviewed commit hash 9641c81e8fef5183594f53f40bffad01b1a0a0b8.

### License header and README contain unfilled template placeholders
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`GeodesicSlicer/GeodesicSlicer.py:37`](https://github.com/FredericBr/SlicerGeodesic/blob/9641c81e8fef5183594f53f40bffad01b1a0a0b8/GeodesicSlicer/GeodesicSlicer.py#L37): The CeCILL header still contains the placeholder text (also in French at line 11), and README.md:13 says 'See License.txt for information on using and contributing' while the files are named LICENSE and LICENCE. Cosmetic, but confusing for users looking for the terms.
  ```
  # This software is a computer program whose purpose is to [describe functionalities and technical features of your software].
  ```
  Suggestion: Fill in the purpose text and correct the license file name in README.md.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
No network access, no package installation, no eval/exec/pickle, no subprocess, no obfuscation; imports are limited to Slicer-bundled modules. Licensing is clear (CeCILL 2.1, French and English texts present) and the catalog entry is consistent with the CMake (EXTENSION_DEPENDS "NA" vs. empty build_dependencies). The main problems are ordinary correctness/robustness bugs: hardcoded node names ('vtkMRMLSegmentationNode1', 'vtkMRMLModelNode4'), an unbounded `while` loop that can hang the GUI, heavy work on the GUI thread with `time.sleep`, duplicated widget attributes, and an STL written next to the input volume without asking. Per the index admission policy the three requirements are met, so: 🟢 Recommend merge; the findings below are non-blocking suggestions.
Not checked: Example_template/Template.nii (25 MB) and Example_template/Template.stl (70 MB) could not be read; their content and any embedded metadata were not inspected.; The exact commit 9641c81e8fef5183594f53f40bffad01b1a0a0b8 could not be resolved from here; the catalog entry pins scm_revision to the branch 'master', so the reviewed source is the snapshot provided, not a verified commit.; No build or runtime test was performed (no Slicer installation or command execution available), so the CMake configuration and the module's runtime behaviour were assessed by reading only.; The Slicer wiki documentation page and the two cited publications were not fetched, so the accuracy of the described workflow and the validation claims were not verified.
Questions for the author: Why are the segmentation and model nodes looked up by hardcoded IDs ('vtkMRMLSegmentationNode1', 'vtkMRMLModelNode4') instead of the local variables? Does the 'Create a mesh' workflow work in a scene that already contains a segmentation node?; Is there a guaranteed bound on the Cz convergence loop in EEG(), or can it spin forever on a noisy mesh?; Should the generated STL really be written next to the input volume, overwriting any existing '<volume>.nii.stl' without asking?; Is the ~95 MB of sample data in Example_template intended to stay in the source repository?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
GeodesicSlicer is a valid, well-structured 3D Slicer extension for neuro-informatics and brain stimulation targeting. It follows Slicer module conventions, includes proper packaging instructions in CMake, distributes under the open-source CeCILL license, and presents no safety or environmental concerns. Recommend merge.
Not checked: Remote commits beyond the specified repository revision

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I found no network calls, data exfiltration, eval/pickle, subprocess use, or pip installs in the single module file I read, and the CMake packaging looks consistent. The main problems are soundness bugs. The 'Find the shortest path' and 'Draw' buttons read the model selector from the EEG section, not the one the user sees. Reusing the attribute name `self.MTunadjusted` replaces a widget with an int, which later raises AttributeError. An unbounded `while` loop can freeze Slicer. The module also silently writes an STL next to the user's input file. I could not check the repo's Example_template data or the cited revision. Overall: needs fixes.
Not checked: The Example_template/ data (Template.nii, Template.stl) and their licence were not visible. Only the scan hint about their size was available.; I did not resolve scm_revision 'master' or verify that it matches commit 9641c81; the external repository was not accessible.; No CI build or Slicer load test was available, so I could not confirm the module loads or the widget works at runtime.; Resources/Icons/GeodesicSlicer.png was listed but its contents were not inspected.; The text of the CeCILL licence was only skimmed. I did not check the duplicate LICENCE file for differences.
Questions for the author: Is the shortest-path model combo box intended to be the same widget as the EEG one (line 234)? If not, please rename the second one.; Should the STL output be written next to the input file, and is overwriting an existing .nii.stl intended?; Can the Cz-search loop at line 1036 be shown to terminate on the template mesh, and what happens on other meshes?

