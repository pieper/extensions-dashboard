# AI review: EVARSim

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/rwic/SlicerEVARSim at commit `0568d174ab552f3ff41e42d380e2cfaf80a35e8e`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2026-12-14T09:43:58Z; cost $0.06

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | ok | ok | ok |
| packaging | minor | ok | minor |
| license | ok | ok | minor |
| soundness | concern | ok | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: EVARSim is a 3D Slicer scripted module for simulating endovascular stent (EVAR) placement: it builds tube/cylinder geometry along a markup centerline curve or along polylines extracted from a VTK model, with per-tube radius, length, position, resolution and smoothing controls. It targets clinicians and researchers doing pre-procedural planning/simulation, and is submitted at tier 1.
- **flash-lite**: EVARSim is a 3D Slicer scripted loadable extension for simulating endovascular stent placement along vessel centerlines for Endovascular Aneurysm Repair (EVAR) procedures.
- **haiku**: EVARSim is a 3D Slicer scripted module that generates cylindrical endovascular device (stent-like) meshes along a centerline curve or a branched polyline model, for EVAR simulation. It is aimed at researchers and educators working with vessel centerlines.

## Automatic checks (no AI; no vote removes these)

- **defect**: Compiled Python bytecode committed, [`EVARSim/__pycache__/EVARSim.cpython-39.pyc`](https://github.com/rwic/SlicerEVARSim/blob/0568d174ab552f3ff41e42d380e2cfaf80a35e8e/EVARSim/__pycache__/EVARSim.cpython-39.pyc)

## Disagreements (start here)

### D1. Apply button ignores the smoothing slider (hardcoded 0.3)
single; category soundness; raised by deepseek; outcome after cross-examination: **real, minor (3 of 3)**
- **deepseek** (major, high confidence, quote verified, other lines) [`EVARSim/EVARSim.py:383`](https://github.com/rwic/SlicerEVARSim/blob/0568d174ab552f3ff41e42d380e2cfaf80a35e8e/EVARSim/EVARSim.py#L383): onApplyButton (EVARSim.py:598-611) never passes the smoothingFactorSliderWidget value to process(), and process() overwrites it with a constant 0.3. A user who sets smoothing to 0.0 (to keep the stent exactly on the centerline) or to 1.0 still gets 0.3 when pressing Apply, while the live preview path _updateSelectedTube does honour the slider (EVARSim.py:384-386) - so preview and final result disagree.
  ```
          # Apply smoothing to the centerline
          smoothingFactor = 0.3  # Default smoothing factor for the process method
          if smoothingFactor > 0:
              curvePoints = self._smoothCenterline(curvePoints, smoothingFactor)
  ```
  Suggestion: Add a smoothingFactor parameter to process() and pass self.ui.smoothingFactorSliderWidget.value from onApplyButton.
- haiku on re-check: **rating minor**: Verified. EVARSim/EVARSim.py:598-611 (onApplyButton) never passes the smoothing slider to process(). EVARSim.py:1469-1470 hardcodes `smoothingFactor = 0.3  # Default smoothing factor for the process method`, so the final output ignores the user's setting. The live preview at EVARSim.py:384 uses `params.get('smoothing', 0.3)`, so preview and final output can differ. This is a real soundness inconsistency, but it is a silent wrong-parameter bug with no data loss or harm, so I rate it minor, not major. The deepseek quote is accurate.
- flash-lite on re-check: **rating minor**: EVARSim/EVARSim.py:1470 hardcodes smoothingFactor = 0.3 in process(), ignoring the slider value from the UI.
- deepseek on re-check: **real: yes, minor**: Verified. onApplyButton (EVARSim/EVARSim.py:598-611) passes only centerline, inputModel, outputModel, radius, length, position, numberOfTubes, resolution to self.logic.process(...); the smoothing slider value is never passed. process() then hardcodes it at EVARSim.py:1469-1472: 'smoothingFactor = 0.3  # Default smoothing factor for the process method' / 'if smoothingFactor > 0:' / 'curvePoints = self._smoothCenterline(curvePoints, smoothingFactor)'. The live preview path does honour the slider: EVARSim.py:384-386 'smoothingFactor = params.get('smoothing', 0.3)' where params['smoothing'] comes from self.ui.smoothingFactorSliderWidget.value (EVARSim.py:354). So a user who sets 0.0 or 1.0 sees a preview at that value but gets 0.3 after Apply. Real, but it is an ordinary correctness/usability bug with no path to harm: the default slider value is also 0.3 (EVARSim.py:86, 314, 325), so only non-default settings are affected, and the result is still a valid tube. I rate it minor rather than major.

### D2. Registered unittest calls process() with the wrong signature and will fail
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`EVARSim/EVARSim.py:1567`](https://github.com/rwic/SlicerEVARSim/blob/0568d174ab552f3ff41e42d380e2cfaf80a35e8e/EVARSim/EVARSim.py#L1567): process() is declared as process(self, centerlineCurve, inputModel, outputModel, radius, length, position, numberOfTubes, resolution, showResult=True) (EVARSim.py:1403-1412). The test passes only five positional arguments, so outputModel lands in the inputModel slot and position/numberOfTubes/resolution are missing: the call raises TypeError. EVARSim/CMakeLists.txt:27 registers this test with slicer_add_python_unittest, so the extension's ctest fails on every build and the test provides no coverage of the module.
  ```
          logic.process(centerlineCurve, outputModel, radius, length, resolution)
  ```
  Suggestion: Call logic.process(centerlineCurve, None, outputModel, radius, length, 0.0, 1, resolution) and assert on the resulting geometry.
- **haiku** (major, high confidence, quote verified) [`EVARSim/EVARSim.py:1567`](https://github.com/rwic/SlicerEVARSim/blob/0568d174ab552f3ff41e42d380e2cfaf80a35e8e/EVARSim/EVARSim.py#L1567): process() is defined as process(self, centerlineCurve, inputModel, outputModel, radius, length, position, numberOfTubes, resolution, showResult=True). The test passes 5 positional arguments, so outputModel is bound to inputModel, radius to outputModel, and the call raises TypeError on missing arguments. Because slicer_add_python_unittest(SCRIPT EVARSim.py) in EVARSim/CMakeLists.txt registers this test, the CTest run is broken.
  ```
  logic.process(centerlineCurve, outputModel, radius, length, resolution)
  ```
  Suggestion: Update the call to pass inputModel=None, position, and numberOfTubes, or rewrite the test against the current API, and enable a real test.
- haiku on re-check: **real: yes, major**: Verified. EVARSim/EVARSim.py:1403-1412 declares process(self, centerlineCurve, inputModel, outputModel, radius, length, position, numberOfTubes, resolution, showResult=True), with position, numberOfTubes and resolution required. The test at EVARSim.py:1567 calls `logic.process(centerlineCurve, outputModel, radius, length, resolution)` with five positional arguments, so the call raises TypeError for missing arguments. EVARSim/CMakeLists.txt:27 registers this file with slicer_add_python_unittest, so the registered ctest fails and gives no coverage of process(). A broken registered test is a real defect that should be fixed soon, but it does not affect users at runtime, so major fits without being blocking.
- flash-lite on re-check: **rating blocking**: EVARSim/EVARSim.py:1567 calls logic.process with 5 arguments instead of the required 9, causing TypeError on every test run.
- deepseek on re-check: **real: yes, major**: Verified. process() signature at EVARSim/EVARSim.py:1403-1412 requires (centerlineCurve, inputModel, outputModel, radius, length, position, numberOfTubes, resolution, showResult=True). The test at EVARSim.py:1567 calls 'logic.process(centerlineCurve, outputModel, radius, length, resolution)' - five positional args, so outputModel binds to inputModel, radius to outputModel, length to radius, resolution to length, and position/numberOfTubes/resolution are missing -> TypeError. EVARSim/CMakeLists.txt:27 registers it: 'slicer_add_python_unittest(SCRIPT ${MODULE_NAME}.py)', so the ctest for this extension fails on every build and the test gives no coverage. Real; I agree with major (broken registered test, no user harm).

### D3. Tubes 2..N are positioned along the already-truncated first-tube segment
single; category soundness; raised by deepseek; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`EVARSim/EVARSim.py:1481`](https://github.com/rwic/SlicerEVARSim/blob/0568d174ab552f3ff41e42d380e2cfaf80a35e8e/EVARSim/EVARSim.py#L1481): reducedPoints is the output of _positionTubeAlongCenterline(curvePoints, length, position) (EVARSim.py:1475-1478), i.e. only the segment covered by tube 1, already cut to `length`. _createAdditionalTubes then re-positions tubes at 0.2..0.8 of that short segment (EVARSim.py:1130), so all additional stents pile up inside the first stent instead of being distributed along the vessel centerline as the README promises ('Distribute tubes evenly along the centerline'). The multi-stent feature therefore does not do what it claims.
  ```
          # If multiple tubes requested, create additional separate models
          if numberOfTubes > 1:
              self._createAdditionalTubes(reducedPoints, radius, length, numberOfTubes, resolution)
  ```
  Suggestion: Pass the full smoothed centerline (curvePoints) to _createAdditionalTubes and let it compute positions along the whole length.
- haiku on re-check: **real: yes, major**: Verified from the code paths. EVARSim/EVARSim.py:1474-1478 computes reducedPoints from _positionTubeAlongCenterline(curvePoints, length, position) and then _reduceCenterlinePoints, so reducedPoints is only the tube-1 segment (reduced to a few points). EVARSim.py:1483 passes that to _createAdditionalTubes. EVARSim.py:1130 and 1138 then re-position each additional tube at 0.2-0.8 of that already-truncated segment (`positionedPoints = self._positionTubeAlongCenterline(curvePoints, length, position)`), instead of along the full centerline. The multi-tube feature therefore does not distribute tubes as claimed. I did not read the helper bodies (_positionTubeAlongCenterline, _reduceCenterlinePoints), so the exact geometry is inferred from the call chain, but the input passed is the truncated segment. Major is reasonable: the feature misbehaves, but no harm to data or safety.
- flash-lite on re-check: **rating minor**: EVARSim/EVARSim.py:1483 passes reducedPoints (which is already truncated/positioned for tube 1) to _createAdditionalTubes, causing additional tubes to be positioned relative to that shortened segment.
- deepseek on re-check: **real: yes, major**: Verified. EVARSim.py:1475-1483: positionedPoints = self._positionTubeAlongCenterline(curvePoints, length, position); reducedPoints = self._reduceCenterlinePoints(positionedPoints); then 'if numberOfTubes > 1:' / 'self._createAdditionalTubes(reducedPoints, radius, length, numberOfTubes, resolution)'. reducedPoints spans only the tube-1 segment (already cut to `length` by _positionTubeAlongCenterline, EVARSim.py:766-778). _createAdditionalTubes (EVARSim.py:1119-1140) then calls _positionTubeAlongCenterline(curvePoints=reducedPoints, length, position) with 'position = 0.2 + (i * 0.6 / (numberOfTubes - 1))' (EVARSim.py:1130). Since the total length of reducedPoints is ~= length, e.g. position 0.2 gives startDistance=max(0, 0.2L-L/2)=0 and endDistance=L, and position 0.8 gives 0.3L..L - all additional tubes lie inside tube 1's span instead of being distributed along the vessel. Real. I note the README text I read does not contain the exact phrase 'Distribute tubes evenly along the centerline' (README.md:49-52 only says 'Use "Number of Tubes" slider to create multiple stents'), so that part of the quote is unverified, but the underlying behavior is confirmed. Severity major: the advertis

### D4. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, concern, concern)**
Ratings: deepseek concern, flash-lite ok, haiku concern
- haiku on re-check: **rating concern**: The soundness rating should be concern. Confirmed findings D2 and D3 are major, and D1 is minor. Under the rubric, a major finding supports concern. This is not blocking: none of these items is a safety issue or causes data loss or exposure. deepseek and haiku's concern is supported. flash-lite's ok does not account for the broken registered test (D2) or the multi-tube logic (D3).
- flash-lite on re-check: **rating concern**: Multiple soundness issues including a broken unit test and parameter mismatches between GUI/logic warrant a concern rating for soundness.
- deepseek on re-check: **rating concern**: Soundness rating: concern. I read EVARSim/EVARSim.py lines 60-270, 270-420, 560-660, 738-830, 1080-1240, 1293-1330, 1390-1574 and EVARSim/CMakeLists.txt. Confirmed defects: Apply ignores the smoothing slider (D1), the registered unittest calls process() with the wrong signature and always raises TypeError (D2), and additional tubes are positioned inside the first tube's truncated segment (D3). Also present: heavy debug print() output throughout the logic (e.g. EVARSim.py:1486-1488, 1140, 1167), and _clearExistingTubes (EVARSim.py:1171-1181) removes scene nodes by name prefix 'EVARSim_Tube_' which the module itself created (acceptable, minor). The module does follow the ScriptedLoadableModule structure with a parameter node and observers removed in cleanup (EVARSim.py:165-167). Not checked: license terms (README.md:157 says 'See License.txt' while the repo has LICENSE), packaging/CMake install of CL_model.vtk and the committed EVARSim/__pycache__/EVARSim.cpython-39.pyc binary, and any network behavior (none seen in the code I read).


## Findings all reviewers agree on

### Compiled Python bytecode committed to the repository
minor; packaging; raised by deepseek, flash-lite, haiku
- **deepseek** (minor, high confidence, quote verified, other file) [`.gitignore:1`](https://github.com/rwic/SlicerEVARSim/blob/0568d174ab552f3ff41e42d380e2cfaf80a35e8e/.gitignore#L1): EVARSim/__pycache__/EVARSim.cpython-39.pyc (36 KB) is committed and __pycache__ is not ignored. It is not installed by CMake (MODULE_PYTHON_SCRIPTS lists only EVARSim.py, EVARSim/CMakeLists.txt:5-7), so it does not affect loading, but it is a stale binary artifact that cannot be diffed against the source and could be picked up by a local Python 3.9 run if timestamps match. This looks like an ordinary 'git add .' mistake, not deliberate concealment.
  ```
  .DS_Store
  .git
  ```
  Suggestion: Delete the file and add __pycache__/ and *.pyc to .gitignore.
- **flash-lite** (info, high confidence, quote quote not found) [`EVARSim/__pycache__/EVARSim.cpython-39.pyc:1`](https://github.com/rwic/SlicerEVARSim/blob/0568d174ab552f3ff41e42d380e2cfaf80a35e8e/EVARSim/__pycache__/EVARSim.cpython-39.pyc#L1): Compiled Python bytecode (__pycache__ file) is committed to the repository. While harmless, it is unnecessary packaging clutter.
  ```
  EVARSim/__pycache__/EVARSim.cpython-39.pyc  (36536 bytes, binary)
  ```
  Suggestion: Remove __pycache__ from the source repository and add it to .gitignore.
- **haiku** (minor, high confidence, quote quote not found) [`EVARSim/__pycache__/EVARSim.cpython-39.pyc:1`](https://github.com/rwic/SlicerEVARSim/blob/0568d174ab552f3ff41e42d380e2cfaf80a35e8e/EVARSim/__pycache__/EVARSim.cpython-39.pyc#L1): A binary build artifact in the source tree can go stale relative to EVARSim.py and adds noise to the repository. .gitignore (lines 1-2: ".DS_Store", ".git") does not exclude __pycache__. The automatic check flagged it. I read it as a careless artifact, not concealed content; the content was not decompiled or inspected.
  ```
  EVARSim/__pycache__/EVARSim.cpython-39.pyc  (36536 bytes, binary)
  ```
  Suggestion: Remove the .pyc from git and add __pycache__/ and *.pyc to .gitignore.


## Findings from some reviewers

### Bundled sample centerline is neither installed nor registered as sample data
minor; packaging; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`EVARSim/CMakeLists.txt:9`](https://github.com/rwic/SlicerEVARSim/blob/0568d174ab552f3ff41e42d380e2cfaf80a35e8e/EVARSim/CMakeLists.txt#L9): EVARSim/CL_model.vtk (290 KB) is committed and README.md:122 advertises it as included example data, but it is not in MODULE_PYTHON_RESOURCES and registerSampleData() is an empty pass (EVARSim.py:52-56). Users who install the extension from the catalog therefore never receive the sample data, and the module has no one-click example.
  ```
  set(MODULE_PYTHON_RESOURCES
    Resources/Icons/${MODULE_NAME}.png
    Resources/UI/${MODULE_NAME}.ui
    )
  ```
  Suggestion: Install CL_model.vtk as a module resource and register it with slicer.util.loadVolume/loadModel in registerSampleData, or drop the file and the README claim.

### Errors during preview are swallowed with print() instead of shown to the user
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`EVARSim/EVARSim.py:437`](https://github.com/rwic/SlicerEVARSim/blob/0568d174ab552f3ff41e42d380e2cfaf80a35e8e/EVARSim/EVARSim.py#L437): The real-time update path (_updateSelectedTube) and the branch analysis/label helpers (EVARSim.py:521-524, 583-584, 595-596, 1227-1229, 1288-1291, 1332-1335, 1398-1401) catch every exception and only print to stdout. When a slider change fails, the user sees a stale or missing stent with no error message; only the Apply path uses tryWithErrorDisplay (EVARSim.py:600).
  ```
          except Exception as e:
              print(f"Error updating selected tube: {e}")
  ```
  Suggestion: Report failures through slicer.util.errorDisplay or the Python console with a visible message, at least for the interactive update path.
- **haiku** (minor, medium confidence, quote verified) [`EVARSim/EVARSim.py:437`](https://github.com/rwic/SlicerEVARSim/blob/0568d174ab552f3ff41e42d380e2cfaf80a35e8e/EVARSim/EVARSim.py#L437): Failures while updating tube geometry during slider changes are only printed to the console, so the user sees a stale or missing model with no error dialog. The same pattern appears in _analyzeBranches, _createBranchLabels, and _smoothCenterline.
  ```
  except Exception as e:
              print(f"Error updating selected tube: {e}")
  ```
  Suggestion: Log through logging and surface user-facing errors with slicer.util.errorDisplay where appropriate.

### Full geometry regeneration runs on the GUI thread for every slider step
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote partly verified) [`EVARSim/EVARSim.py:260`](https://github.com/rwic/SlicerEVARSim/blob/0568d174ab552f3ff41e42d380e2cfaf80a35e8e/EVARSim/EVARSim.py#L260): Every valueChanged(double) of six sliders triggers _updateSelectedTube, which re-extracts/smooths the centerline, rebuilds the tube and re-runs vtkTubeFilter/vtkCleanPolyData/vtkPolyDataNormals synchronously in the GUI thread (EVARSim.py:339-393). With a dense centerline (the bundled CL_model.vtk has thousands of points) dragging a slider can freeze the UI; there is no progress reporting or throttling.
  ```
      def _onParameterChanged(self) -> None:
          """Called when any parameter slider changes - provides real-time preview."""
          # Only update if we have valid inputs
          if (self.ui.centerlineCurve.currentNode() or self.ui.inputModelSelector.currentNode()) and self.ui.outputSelector.currentNode():
  ```
  Suggestion: Throttle updates (e.g. QTimer debounce) or move the geometry generation to a background thread with progress, and use a coarse preview during dragging.

### README contradicts the implemented UI and module metadata
minor; utility; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`README.md:30`](https://github.com/rwic/SlicerEVARSim/blob/0568d174ab552f3ff41e42d380e2cfaf80a35e8e/README.md#L30): The module registers itself under 'Modeling' (EVARSim.py:33), not 'Examples'. README also states radius 0.1-10.0 and resolution 4-32 (README.md:44,47) while the UI allows 0.1-50 and 6-64 (EVARSim/Resources/UI/EVARSim.ui:66-71, 309-314), and refers to 'License.txt' (README.md:157) while the file is LICENSE. Installation instructions describe manual module-path setup rather than the extension manager. These are documentation defects that make first use harder.
  ```
  4. **Access Module**: Find "EVARSim" in the module dropdown under the "Examples" category
  ```
  Suggestion: Align README ranges, category and license filename with the code, and document installation via the Extensions Manager.
- **haiku** (minor, medium confidence, quote verified) [`README.md:30`](https://github.com/rwic/SlicerEVARSim/blob/0568d174ab552f3ff41e42d380e2cfaf80a35e8e/README.md#L30): The module declares the Modeling category (EVARSim.py line 33 and catalog entry), so the README's Examples instruction will mislead users. The extension simulates devices for EVAR, but there is no statement that outputs are not validated for clinical decisions.
  ```
  Find "EVARSim" in the module dropdown under the "Examples" category
  ```
  Suggestion: Correct the category in the README and add a research-use-only disclaimer.

### README points to a non-existent License.txt
minor; license; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`README.md:155`](https://github.com/rwic/SlicerEVARSim/blob/0568d174ab552f3ff41e42d380e2cfaf80a35e8e/README.md#L155): The module is aimed at EVAR procedure simulation but the README gives no statement that the generated stent geometry is not validated for clinical decision-making, no accuracy/limitations section, and no reference for the centerline-extraction heuristic (a crude bounding-box slicing approach in _extractCenterlineFromModel, EVARSim.py:636-736). Tier 1 is appropriate, but a short 'research use only, not for clinical decisions' note would help users.
  ```
  ## License
  
  See License.txt. This extension is developed for medical research and educational purposes. Please ensure compliance with your institution's software usage policies.
  ```
  Suggestion: Add an explicit research-use-only disclaimer and a limitations section describing the centerline heuristic and the 4-point spline reduction.
- **haiku** (minor, high confidence, quote verified) [`README.md:157`](https://github.com/rwic/SlicerEVARSim/blob/0568d174ab552f3ff41e42d380e2cfaf80a35e8e/README.md#L157): The repository has LICENSE (Apache-2.0), not License.txt. Permission is still clear from LICENSE, so this is a documentation defect and does not block distribution.
  ```
  See License.txt. This extension is developed for medical research and educational purposes.
  ```
  Suggestion: Change the reference to LICENSE, and state the Apache-2.0 terms in the README.

### Scene nodes are deleted by name, and a dead helper calls _clearExistingTubes with an argument it does not accept
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`EVARSim/EVARSim.py:1176`](https://github.com/rwic/SlicerEVARSim/blob/0568d174ab552f3ff41e42d380e2cfaf80a35e8e/EVARSim/EVARSim.py#L1176): _clearExistingTubes removes any scene node whose name matches EVARSim_Tube_2..10, including a node the user created or renamed themselves, without confirmation. Additionally _createSeparateTubes (dead code, EVARSim.py:1076) calls self._clearExistingTubes(numberOfTubes) although the method takes no arguments, so it would raise TypeError if ever invoked.
  ```
          for i in range(2, 11):  # Start from 2 since tube 1 is the main output
              tubeName = f"EVARSim_Tube_{i}"
              existingNode = slicer.mrmlScene.GetFirstNodeByName(tubeName)
              if existingNode:
                  slicer.mrmlScene.RemoveNode(existingNode)
  ```
  Suggestion: Track the tube nodes the module created (e.g. in a member list or by attribute) and remove only those; fix or delete the unused _createSeparateTubes/_createMultipleTubes helpers.

### Apply resets the user's slice and 3D views
info; soundness; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`EVARSim/EVARSim.py:1505`](https://github.com/rwic/SlicerEVARSim/blob/0568d174ab552f3ff41e42d380e2cfaf80a35e8e/EVARSim/EVARSim.py#L1505): process() calls threeDView.resetFocalPoint() and slicer.util.resetSliceViews(), which discards the camera/slice positions the user set up. It is a usability annoyance rather than a defect, but it happens on every Apply and every slider-driven regeneration.
  ```
          if showResult:
              # Center the view on the created model
              layoutManager = slicer.app.layoutManager()
              threeDWidget = layoutManager.threeDWidget(0)
              threeDView = threeDWidget.threeDView()
  ```
  Suggestion: Only reset views on explicit user request, or use slicer.util.lookupTopVolumeNode/ResetCameraClippingRange on the new model instead.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
No safety or environment problems: the module only manipulates MRML nodes, has no network, subprocess, eval/pickle, file writes or pip installs, and imports numpy lazily. Apache-2.0 LICENSE is present and permits distribution; the catalog entry is consistent (EXTENSION_DEPENDS "NA" vs empty build_dependencies, build_subdirectory "."). The committed __pycache__/*.pyc is a careless artifact, not installed by CMake. Soundness is the weak point: the shipped unittest calls process() with the wrong signature and will fail, the Apply path hardcodes smoothing and ignores the slider, and tubes 2..N are positioned along the already-truncated first-tube segment instead of the full centerline. Recommend fixes before merge.
Not checked: The exact commit 0568d174ab552f3ff41e42d380e2cfaf80a35e8e could not be resolved or diffed against the catalog's scm_revision "main"; I reviewed the file contents provided for that snapshot only.; EVARSim/CL_model.vtk and EVARSim/__pycache__/EVARSim.cpython-39.pyc are binary and could not be read as text; I could not verify that the committed bytecode matches EVARSim.py, nor inspect the VTK file's contents beyond its size.; EVARSim/Resources/Icons/1.jpeg and EVARSim.png were not inspected (binary images).; No build, ctest run, or Slicer load was performed, so the reported test failure and UI behaviour are derived from reading the code, not from execution.; Whether the extension currently builds on the Slicer build farm (CI status) was not available.
Questions for the author: Was the committed EVARSim/__pycache__/EVARSim.cpython-39.pyc added by accident, and can it be removed with __pycache__/ added to .gitignore?; Should the smoothing slider affect the Apply button, and should multiple tubes be distributed along the full centerline rather than within the first tube's segment?; Is CL_model.vtk intended to be shipped as sample data (installed and registered in the Sample Data module), or is it only a development file?; Do you have a validation or accuracy statement for the simulated stent geometry, and can the README note that the module is for research/educational use only?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
EVARSim is a well-implemented 3D Slicer scripted loadable module for simulating endovascular stent placement along vessel centerlines. The extension follows Slicer development standards and conventions, uses parameter nodes correctly, relies on standard built-in libraries (VTK, NumPy, slicer), includes an Apache 2.0 license, and has no safety or security concerns. A minor packaging note is the presence of a committed Python bytecode cache file (__pycache__), which does not affect functionality or safety. Overall, the extension is high quality and ready for the catalog.
Not checked: External Slicer build runtime execution (fully verified via static code analysis of the scripted loadable module).

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
No safety, network, or environment red flags in the Python code: there are no subprocess, eval/exec, pickle, network calls, pip installs, or import-time side effects beyond a startupCompleted hook. Packaging is consistent (the CMake-listed script and UI/icon files exist, and EXTENSION_DEPENDS "NA" matches build_dependencies []). The main problems are soundness and utility: the only unit test calls process() with the wrong arguments and would fail, there is no working test, the committed .pyc is a build artifact, and the license pointer in the README is stale. Pinning scm_revision to a branch is noted but is not a defect under policy. Overall the extension needs fixes before it is offered to users.
Not checked: The full EVARSim/Resources/UI/EVARSim.ui file was only read through line 400 of about 430; the remainder was not inspected.; The binary contents of CL_model.vtk, EVARSim.png, 1.jpeg, and the .pyc were not decoded. The .pyc was not decompiled to confirm it matches the source.; The source repository at the catalog scm_revision was not resolved. The catalog pins scm_revision to the branch name "main", so the exact commit reviewed is unknown beyond the one given in the prompt.; No CI build, ctest run, or Slicer launch was performed. Behavior under a live Slicer session and the claimed test failure are inferred from code reading only.; Mechanical check on __pycache__ was assessed from the file listing, not by inspecting the bytecode.
Questions for the author: Should the test in EVARSimTest be rewritten for the current process() signature, and should the commented-out Testing/Python CMake entry be re-enabled?; Is __pycache__ intended to be tracked, or was it committed by accident?; Is the module intended as a research-only tool? If so, please add that statement and a disclaimer to the module help text.

