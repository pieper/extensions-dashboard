# AI review: DeformView

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/elisedl1/SlicerDeformView.git at commit `3d64373ffb30ed7432ec173f1fd69c8b9d03e353`
- Context: pull request 2371 to the Extensions Index
- Panel: full (Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`), GPT-6.1 Terra (`openai/gpt-6.1-terra`), Gemini 4 Argon (`google/gemini-4-argon`))
- Reviewed 2026-12-05T02:45:06Z; cost $1.10
- Could not read the submission of claude (a garbled tool call), so its ratings and findings are missing; its answers when re-checking disagreements are still used.

## Overall

| Criterion | claude | gemini | gpt |
|---|---|---|---|
| safety | unknown | ok | blocking |
| environment | unknown | concern | minor |
| packaging | unknown | ok | unknown |
| license | unknown | ok | ok |
| soundness | unknown | concern | concern |
| utility | unknown | ok | ok |
| **overall** | minor issues | minor issues | needs fixes |

## What each reviewer says the extension does

- **claude**: DeformView is a Slicer scripted module in the Registration category. It turns a transform node into dense displacement-magnitude (mm) and Jacobian-determinant (% volume change) volumes. It adds a live cursor readout and an "Increment Transform" slider that applies 0–100% of the transform. It is aimed at registration researchers and users in image-guided surgery.
- **gemini**: DeformView is a 3D Slicer scripted module for researchers and clinicians to quantitatively visualize non-linear registration deformation fields. It computes and displays dense voxel-wise displacement magnitude (mm) and Jacobian determinant (% volume change) maps as interactive colour overlays with real-time cursor value readouts and incremental transformation scaling.
- **gpt**: DeformView helps 3D Slicer users visualize and quantify deformation fields from registration transforms and image volumes. It generates displacement and local volume-change maps, interactive overlays, and incremental deformation views for research and registration analysis.

## Disagreements (start here)

### D1. Opening the module removes any scene node named JacobianMap
single; category safety; raised by gpt; outcome after cross-examination: **real, minor (3 of 3)**
- **gpt** (blocking, high confidence, quote verified, other lines) [`DeformView/DeformView.py:668`](https://github.com/elisedl1/SlicerDeformView/blob/3d64373ffb30ed7432ec173f1fd69c8b9d03e353/DeformView/DeformView.py#L668): Widget setup calls removeAllNamedNode("JacobianMap") at lines 237–238. The helper filters only by name, not type or ownership, so opening DeformView removes even an unrelated unsaved volume, transform, or custom color node with that name from the active scene.
  ```
          for i in range(allNodes.GetNumberOfItems()):
              node = allNodes.GetNextItemAsObject()
              nodes_to_remove.append(node)
              # print(f"Will remove duplicate {nodeName} (ID: {node.GetID()})")
          
          # Remove duplicates
  ```
  Suggestion: Do not remove existing user nodes; reuse only an identifiable module-owned color node or create a uniquely named one.
- claude on re-check: **real: yes, minor**: DeformView.py:238 calls removeAllNamedNode('JacobianMap'); lines 683-707 remove every node returned by GetNodesByName (exact name match, any type). Real, but 'JacobianMap' is the module's own color-node name (lines 715-730), so a collision with unrelated user data is unlikely. It is a soundness nit, not a blocking safety issue.
- gpt on re-check: **real: yes, blocking**: DeformView/DeformView.py:121-122 identifies setup as first-open initialization; lines 237-238 call `self.cleanupDuplicateColorNodes("JacobianMap")` and `self.removeAllNamedNode("JacobianMap")`. The latter obtains `allNodes = slicer.mrmlScene.GetNodesByName(nodeName)` (line 688) and calls `slicer.mrmlScene.RemoveNode(node)` on every result (lines 700-707), without type or ownership checks. A matching unrelated unsaved scene node can be removed on opening; this is a concrete unintended loss of scene data, not necessarily deletion of a saved file.
- gemini on re-check: **real: yes, minor**: Verified in DeformView/DeformView.py:238 and 683-707. In setup(), `self.removeAllNamedNode("JacobianMap")` calls `slicer.mrmlScene.GetNodesByName("JacobianMap")` and removes every matching node from the scene regardless of node class. However, under the review policy ("Do not label ordinary bugs as safety issues merely because the extension processes medical images"), removing scene nodes specifically named "JacobianMap" (the module's own custom colormap name) without checking `vtkMRMLColorTableNode` is an ordinary soundness/node-management bug, not a blocking safety issue.

### D2. Recomputing a map can overwrite an earlier scene volume
single; category safety; raised by gpt; outcome after cross-examination: **real, major (3 of 3)**
- **gpt** (blocking, high confidence, quote verified) [`DeformView/DeformView.py:2233`](https://github.com/elisedl1/SlicerDeformView/blob/3d64373ffb30ed7432ec173f1fd69c8b9d03e353/DeformView/DeformView.py#L2233): On each computation, the newly computed array is stored at lines 2087–2094 and the load routine is invoked at line 2145. Lines 2191–2197 select the first scene volume whose name contains the suffix, not necessarily the new output; consequently a second computation with the same voxel count silently replaces an earlier volume's data with the new array. If sizes differ, the assignment can fail instead. The Jacobian branch has the same issue.
  ```
          if flag == 0 and hasattr(self, '_fullDisplacementArray') and self._fullDisplacementArray is not None:
              # Restore full displacement array
              imageData = selectedVolume.GetImageData()
              if imageData:
                  scalars = imageData.GetPointData().GetScalars()
                  numpy_scalars = vtk_to_numpy(scalars)
  ```
  Suggestion: Keep explicit references to the current output nodes and never copy an array into another existing volume by name; add a repeated-computation test with two inputs.
- claude on re-check: **real: yes, minor**: onLoadDisplacementVolume (2184-2197) picks the first scalar volume whose name contains the suffix, and 2233-2255 writes the stored array into it. After a second compute, the first matching volume can be an older module-generated *_displacementMagnitude volume. It is a real logic bug, but it only affects the module's own derived volumes (created at 3246 and 3353), not user source data. Ordinary bug, not a safety blocker.
- gpt on re-check: **real: yes, blocking**: DeformView/DeformView.py:3246-3253 creates a new displacement node, but lines 2193-2197 select the first scalar volume containing the suffix: `if node.GetName() and suffix in node.GetName():` followed by `selectedVolume = node` and `break`. Lines 2087-2094 copy the newly computed arrays and line 2145 loads displacement; line 2239 writes `numpy_scalars[:] = self._fullDisplacementArray` into the selected node. Recomputing can silently overwrite an earlier map, or even an unrelated matching volume, when shapes permit; mismatched shapes can raise an error. Lines 2245-2251 apply the same pattern to Jacobian. This risks loss or corruption of unsaved user data.
- gemini on re-check: **real: yes, major**: Verified in DeformView/DeformView.py:2087-2094, 2145, 2191-2197, and 2233-2246. `onLoadDisplacementVolume` picks the first `vtkMRMLScalarVolumeNode` in the scene whose name contains `"_DisplacementMagnitude"` (or `"_JacobianDeterminant"`) rather than tracking the specific output volume node created in `onApplyButton`, and overwrites its scalar buffer in place with `self._fullDisplacementArray` (or `self._fullJacobianArray`). This is a real logic/soundness bug when computing maps for multiple volumes in one session, not a safety issue (it only affects volumes bearing the module's own output suffixes in the MRML scene).

### D3. Increment slider changes the user's shared transform in place
single; category safety; raised by gpt; outcome after cross-examination: **real, minor (3 of 3)**
- **gpt** (major, high confidence, quote verified) [`DeformView/DeformView.py:1262`](https://github.com/elisedl1/SlicerDeformView/blob/3d64373ffb30ed7432ec173f1fd69c8b9d03e353/DeformView/DeformView.py#L1262): The slider obtains the original selected transform at lines 1222–1224 and alters it directly. Any other scene nodes using this B-spline transform also change, and leaving or saving the scene can retain the intermediate transform rather than the original registration; the previous scale is not restored in exit().
  ```
          # Apply the scale to the transform (updates spatial positions)
          bsplineTransform.SetDisplacementScale(scale)
          transformNode.Modified()
  ```
  Suggestion: Use a module-owned copy or derived transform for visualization, or preserve and explicitly restore the original state.
- claude on re-check: **real: yes, minor**: DeformView.py:1263-1264 calls SetDisplacementScale(scale) on the user-selected transform in place. Lines 2110 and 2228 reset it to 1.0 on compute and on load, so the effect is a visible scale left at less than 100% if the user leaves the slider there. This is an ordinary design and state-management issue, not a path to harm.
- gpt on re-check: **real: yes, major**: DeformView/DeformView.py:1223-1224 obtains the selected node and its transform: `transformNode = self._parameterNode.transformNode` and `bsplineTransform = transformNode.GetTransformFromParent()`. Lines 1262-1264 execute `bsplineTransform.SetDisplacementScale(scale)` and `transformNode.Modified()`; exit at lines 1965-1971 only disconnects observers and does not restore it. Thus supported transforms shared with other scene nodes are changed when the slider moves, and the intermediate state remains on exit. README.md:76-78 describes visualizing 0–100% but does not explain mutation of the shared input; persistence on saving depends on transform serialization, which I did not test.
- gemini on re-check: **real: yes, minor**: Verified in DeformView/DeformView.py:1222-1264. `onIncrementalSliderChanged` calls `bsplineTransform.SetDisplacementScale(scale)` directly on `self._parameterNode.transformNode.GetTransformFromParent()`, mutating the user's selected B-spline transform in place so that its spatial effect changes in the scene, and does not reset it on module exit. While this is an intended interactive visualization mechanism of the module, mutating the input transform node in place without restoring it or operating on a copy is a minor soundness/UX issue, not a safety defect.

### D4. cleanup() calls RemoveAllObservers() on the shared Crosshair node
partial; category soundness; raised by gemini, gpt; outcome after cross-examination: **real, minor (3 of 3)**
- **gemini** (major, high confidence, quote quote not found) [`DeformView/DeformView.py:1934`](https://github.com/elisedl1/SlicerDeformView/blob/3d64373ffb30ed7432ec173f1fd69c8b9d03e353/DeformView/DeformView.py#L1934): In `DeformViewWidget.cleanup()`, calling `crosshairNode.RemoveAllObservers()` removes all observers on the singleton `vtkMRMLCrosshairNode`, not just the observer added by `DeformView` (which is already removed on lines 1929-1932). This breaks Slicer's built-in Data Probe and any other modules observing cursor movement.
  ```
   1934          crosshairNode = slicer.mrmlScene.GetFirstNodeByClass('vtkMRMLCrosshairNode')
   1935          if crosshairNode:
   1936              crosshairNode.RemoveAllObservers()
  ```
  Suggestion: Remove lines 1934-1936 (`crosshairNode.RemoveAllObservers()`) and rely solely on `self.crosshairNode.RemoveObserver(self.crosshairObserverTag)`.
- **gpt** (minor, high confidence, quote verified) [`DeformView/DeformView.py:1934`](https://github.com/elisedl1/SlicerDeformView/blob/3d64373ffb30ed7432ec173f1fd69c8b9d03e353/DeformView/DeformView.py#L1934): Cleanup removes observers belonging to other components, not just DeformView, potentially breaking crosshair-dependent functionality after module reload. Separately, setup calls enableVTKErrorTracking, which replaces the process-wide VTK output window at lines 454–456 without restoring it.
  ```
          crosshairNode = slicer.mrmlScene.GetFirstNodeByClass('vtkMRMLCrosshairNode')
          if crosshairNode:
              crosshairNode.RemoveAllObservers()
  ```
  Suggestion: Remove only observers registered by this module and avoid or restore the global VTK output handler.
- claude on re-check: **real: yes, minor**: DeformView.py:1934-1936 calls RemoveAllObservers() on the shared vtkMRMLCrosshairNode, although the module's own observer was already removed at 1929-1932. This can drop other components' crosshair observers, but cleanup() only runs on application close or widget destruction, which limits the impact. It is a real soundness bug of minor to moderate severity.
- gpt on re-check: **real: yes, minor**: DeformView/DeformView.py:1929-1932 removes the module's own tagged observer; lines 1934-1936 then get the first `vtkMRMLCrosshairNode` and invoke `crosshairNode.RemoveAllObservers()`. This can remove other components' VTK observers during cleanup, including reload, but the specific Data Probe effect was not verified and cleanup is not normal module exit. Separately, setup calls `self.enableVTKErrorTracking()` at line 235, and lines 455-456 execute `errorObserver = vtk.vtkFileOutputWindow()` and `vtk.vtkOutputWindow.SetInstance(errorObserver)`; the inspected cleanup at lines 1916-1941 does not restore the previous output window.
- gemini on re-check: **real: yes, major**: Verified in DeformView/DeformView.py:1934-1936. After already removing `self.crosshairObserverTag` at lines 1929-1932, `cleanup()` calls `crosshairNode.RemoveAllObservers()` on the singleton `vtkMRMLCrosshairNode`, stripping observers registered by Slicer's Data Probe or other modules. Also verified at lines 454-456 that `enableVTKErrorTracking()` replaces the global `vtk.vtkOutputWindow` instance without restoring it on cleanup.

### D5. Rating of safety
rating dispute; category safety; raised by claude, gemini, gpt; outcome after cross-examination: **settled by the findings: concern (blocking, ok)**
Ratings: claude unknown, gemini ok, gpt blocking
- claude on re-check: **real: no, info**: I searched DeformView/ for network, pip, subprocess, eval, exec and pickle usage. The only match was an exec(open(...)) in a usage comment of the DeformView_shift_check.py docstring. I found no data exfiltration, downloads, or code execution. The items raised (D1-D3) are ordinary soundness bugs on module-created nodes. My rating for safety is ok. I did not audit every line of the 3700-line file.
- gpt on re-check: **rating blocking**: Blocking safety concerns are verified in the inspected source: DeformView/DeformView.py:237-238 invokes `self.removeAllNamedNode("JacobianMap")`, whose lines 688 and 700-707 remove all nodes with that name; lines 2193-2197 and 2233-2239 select the first suffix-matching scalar volume and overwrite its voxel array. Both can destroy unrelated or earlier unsaved scene data. Inspected setup, map computation and loading, transform handling, cleanup, temporary-file use, build scripts, and repository search results for network and dangerous APIs. No runtime test, network access, independent revision resolution, or exhaustive audit of every source line was available; the supplied commit identity is not independently verified.
- gemini on re-check: **rating ok**: Checked DeformView/DeformView.py and repository files for safety criteria: there are no network calls, subprocesses, package installations, unsafe deserialization, or arbitrary file deletions (only temporary `.tfm` files created via `tempfile.NamedTemporaryFile` and removed in `finally` blocks at lines 3225, 3320, 3478). The issues cited by gpt under safety (D1, D2, D3) are ordinary in-scene MRML node management and soundness bugs, which the review policy explicitly instructs not to classify as safety issues.


## Findings from some reviewers

### Replaces global VTK output window instance in setup()
major; environment; raised by gemini; **quote not found in source**
- **gemini** (major, high confidence, quote quote not found) [`DeformView/DeformView.py:454`](https://github.com/elisedl1/SlicerDeformView/blob/3d64373ffb30ed7432ec173f1fd69c8b9d03e353/DeformView/DeformView.py#L454): When the user opens the DeformView module (`setup()`), `enableVTKErrorTracking()` replaces Slicer's global `vtk.vtkOutputWindow` singleton with a new `vtk.vtkFileOutputWindow()`. This redirects VTK error and warning messages away from Slicer's standard application error log for the rest of the Slicer session across all modules.
  ```
    454          # Add observer to VTK output window
    455          errorObserver = vtk.vtkFileOutputWindow()
    456          vtk.vtkOutputWindow.SetInstance(errorObserver)
  ```
  Suggestion: Remove `enableVTKErrorTracking()` and the call to `vtk.vtkOutputWindow.SetInstance(errorObserver)` so Slicer's global VTK output window and error log remain intact.

### Hover sampling ignores the displayed volume's parent transform
minor; soundness; raised by gpt
- **gpt** (minor, high confidence, quote verified) [`DeformView/DeformView.py:1644`](https://github.com/elisedl1/SlicerDeformView/blob/3d64373ffb30ed7432ec173f1fd69c8b9d03e353/DeformView/DeformView.py#L1644): The cursor position is in world RAS, but the volume's RAS-to-IJK matrix alone does not undo its parent transform. The computation path attaches the selected transform to the displacement volume at line 2105, so hovering over a transformed overlay can report a value from a different voxel or an out-of-bounds position.
  ```
          # convert RAS to IJK
          rasToIjk = vtk.vtkMatrix4x4()
          displacementVolume.GetRASToIJKMatrix(rasToIjk)
          ijk = [0.0, 0.0, 0.0, 1.0]
          ras_hom = list(ras) + [1.0]
          rasToIjk.MultiplyPoint(ras_hom, ijk)
  ```
  Suggestion: Transform world RAS into the volume's local RAS before converting to IJK, including non-linear parent transforms; test hover coordinates on a transformed volume.

### Jacobian default window/level uses level variable for window and hardcodes 1.0
minor; soundness; raised by gemini; **quote not found in source**
- **gemini** (minor, high confidence, quote quote not found) [`DeformView/DeformView.py:2763`](https://github.com/elisedl1/SlicerDeformView/blob/3d64373ffb30ed7432ec173f1fd69c8b9d03e353/DeformView/DeformView.py#L2763): In `windowLevelFlagUpdate`, when `flag == 1` (Jacobian), `window` is assigned `self.defaultLevel_Jacobian` instead of `self.defaultWindow_Jacobian`. Furthermore, in `initializeWindowLevelControls` (lines 2625-2628), `level_jacobian` and `window_jacobian` are hardcoded to `1.0` instead of `0.0` and `2.0 * maxAbsValue` (which is commented out), overriding the symmetric range around 0% set in `computeJacobianMagnitude`.
  ```
   2763          elif flag == 1: #Jacobian
   2764              window = self.defaultLevel_Jacobian
   2765              level = self.defaultLevel_Jacobian
  ```
  Suggestion: Use `self.defaultWindow_Jacobian` for `window`, and set `level_jacobian = 0.0` and `window_jacobian = 2.0 * maxAbsValue` in `initializeWindowLevelControls`.

### Landmark distance is calculated in voxels but labelled millimetres
minor; soundness; raised by gpt
- **gpt** (minor, high confidence, quote verified) [`DeformView/DeformView.py:2953`](https://github.com/elisedl1/SlicerDeformView/blob/3d64373ffb30ed7432ec173f1fd69c8b9d03e353/DeformView/DeformView.py#L2953): The function returns the Euclidean norm of IJK index differences at line 2961, while the display labels it mm at line 2969. With non-unit or anisotropic spacing this is not the physical landmark distance; the preceding world coordinates already provide a suitable common physical frame.
  ```
          dx = ijkA[0]-ijkB[0]
          dy = ijkA[1]-ijkB[1]
          dz = ijkA[2]-ijkB[2]
          activeLabel = activeNode.GetNthControlPointLabel(activeIndex) or f"{activeNode.GetName()}-{activeIndex+1}"
          pairLabel   = pairNode.GetNthControlPointLabel(pairIndex)   or f"{pairNode.GetName()}-{pairIndex+1}"
  ```
  Suggestion: Compute distance directly between the two world-RAS landmark coordinates and test with anisotropic spacing.

### Orphan display node created in scene on every volume load
minor; soundness; raised by gemini; **quote not found in source**
- **gemini** (minor, high confidence, quote quote not found) [`DeformView/DeformView.py:2274`](https://github.com/elisedl1/SlicerDeformView/blob/3d64373ffb30ed7432ec173f1fd69c8b9d03e353/DeformView/DeformView.py#L2274): Each time `onLoadDisplacementVolume` is called, line 2276 adds a new display node to `slicer.mrmlScene` and immediately overwrites the `internalDisplayNode` variable with `persistentDisplayNode` on line 2279, leaking an orphan display node in the MRML scene on every click.
  ```
   2274          persistentDisplayNode = selectedVolume.GetDisplayNode()
   2275  
   2276          internalDisplayNode = slicer.mrmlScene.AddNewNodeByClass(persistentDisplayNode.GetClassName())
   2277  
   2278          #internalDisplayNode.Copy(persistentDisplayNode)
   2279          internalDisplayNode = persistentDisplayNode
  ```
  Suggestion: Remove line 2276 (`slicer.mrmlScene.AddNewNodeByClass(...)`) and line 2280 (`AddAndObserveDisplayNodeID`) since `selectedVolume` already has `persistentDisplayNode`.

### Reset Window/Level button handler has mismatched signature and uninitialized attributes
minor; soundness; raised by gemini; **quote not found in source**
- **gemini** (minor, high confidence, quote quote not found) [`DeformView/DeformView.py:301`](https://github.com/elisedl1/SlicerDeformView/blob/3d64373ffb30ed7432ec173f1fd69c8b9d03e353/DeformView/DeformView.py#L301): `resetWindowLevelButton`'s `clicked(bool)` signal passes a boolean `checked` value as the first argument to `onResetWindowLevel(self, volumeNode)` (line 1348). Inside `onResetWindowLevel`, `self.defaultWindow` and `self.defaultLevel` are always `None` (because `initializeWindowLevelControls` sets `self.defaultWindow_DisplacementMag` and `self.defaultWindow_Jacobian`, never `self.defaultWindow`), so it always takes the early return branch; if `self.defaultWindow` were set, `volumeNode.GetDisplayNode()` on line 1359 would raise `AttributeError: 'bool' object has no attribute 'GetDisplayNode'`.
  ```
    301          self.ui.resetWindowLevelButton.connect('clicked(bool)', self.onResetWindowLevel)
  ```
  Suggestion: Update `onResetWindowLevel` to accept `checked=False` and retrieve `volumeNode = self.ui.loadedTransformVolume.currentNode()`, and check `self.defaultWindow_DisplacementMag` instead of `self.defaultWindow`.

### Resets and renames built-in Slicer color nodes on module setup
minor; environment; raised by gemini; **quote not found in source**
- **gemini** (minor, high confidence, quote quote not found) [`DeformView/DeformView.py:475`](https://github.com/elisedl1/SlicerDeformView/blob/3d64373ffb30ed7432ec173f1fd69c8b9d03e353/DeformView/DeformView.py#L475): During `setup()`, `resetBuiltInColorNodes()` removes and recreates all default color nodes in the scene, and `selectColourMap()` / `create_colour_node()` renames built-in color table nodes (e.g., renaming `vtkMRMLColorTableNodeFileColdToHotRainbow.txt` to `"Hot-To-Cold Rainbow"`). Removing and recreating default color nodes can disrupt other modules or non-scalar volume nodes (such as labelmaps, models, or segmentation displays) that reference built-in color node IDs or names.
  ```
    475          colorLogic = slicer.modules.colors.logic()
    476          colorLogic.RemoveDefaultColorNodes()
    477          colorLogic.AddDefaultColorNodes()
  ```
  Suggestion: Avoid calling `RemoveDefaultColorNodes()`/`AddDefaultColorNodes()` and avoid renaming built-in Slicer color nodes; instead, reference existing built-in color nodes as-is or create custom color nodes specific to DeformView.

### Repository size and unused generated UI script
info; packaging; raised by gemini; **quote not found in source**
- **gemini** (info, high confidence, quote quote not found) [`DeformView/CMakeLists.txt:5`](https://github.com/elisedl1/SlicerDeformView/blob/3d64373ffb30ed7432ec173f1fd69c8b9d03e353/DeformView/CMakeLists.txt#L5): The repository git history is 233 MB (exceeding the 100 MB recommendation in the Extensions Index checklist), and includes unused standalone/generated Python files (`DeformView/DeformView_shift_check.py` and `DeformView/Resources/UI/DeformView_ui.py` which imports `PyQt5`). Because `DeformView/CMakeLists.txt` only installs `DeformView.py` and `DeformViewTesting.py`, the unused files do not break loading, but cleaning up the repository history and removing the unused `DeformView_ui.py` file would keep the repository lean and avoid confusion.
  ```
      5  set(MODULE_PYTHON_SCRIPTS
      6    ${MODULE_NAME}.py
      7    ${MODULE_NAME}Testing.py
      8    )
  ```
  Suggestion: Remove unused `DeformView/Resources/UI/DeformView_ui.py` and consider pruning large historical blobs from the Git repository if practical.


## Reviewer summaries

### Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`): minor issues
I inspected the CMake files, the catalog entry, the test file, the helper scripts, and targeted searches of DeformView.py (3725 lines, not read in full). I found no network access, downloads, pip installs, subprocess or eval/exec use, or telemetry. The only file I/O is saving a transform to a temporary .h5 file, reading it with SimpleITK and deleting it. The license is MIT. The CMake installs the module, its testing file and the UI and icon resources. The unit tests use synthetic data and look thorough. Remaining points are non-blocking: the repository is reported as 233 MB, the entry pins the moving `main` branch, and the module has debug prints. PyQt5 appears only in a non-installed generated file.

### Gemini 4 Argon (`google/gemini-4-argon`): minor issues
DeformView is a safe, well-documented, and well-tested extension for quantitative visualization of non-linear deformation fields (displacement magnitude and Jacobian determinant maps). It meets all three admission requirements for the Slicer Extensions Index (safety, MIT license, and valid packaging). There are a few non-blocking bugs in the widget code that should be addressed to avoid interfering with Slicer's global state when the module is opened or closed—most notably replacing `vtk.vtkOutputWindow` in `setup()` and calling `crosshairNode.RemoveAllObservers()` in `cleanup()`.

🟢 Recommend merge
Not checked: exampleImages/main_UI.png and paper/figures/UI_overview.png (binary images not inspected); Runtime execution in 3D Slicer
Questions for the author: In `DeformView.py` lines 1239-1260, `onIncrementalChanged` restricts the incremental slider to transforms with `SetDisplacementScale` (B-spline transforms), whereas `createIncrementalSequence` / `createIncrementalTransform` supports general transforms via SimpleITK displacement field scaling. Is `createIncrementalSequence` intended to be wired up for non-B-spline transforms?

### GPT-6.1 Terra (`openai/gpt-6.1-terra`): needs fixes
Opening the module can remove unrelated scene nodes named JacobianMap, and recomputing maps can overwrite an earlier result. The code also modifies the selected shared transform and has coordinate-handling problems in measurements. The MIT license and listed runtime files were inspected; the PyQt5 import occurs only in an unused generated UI file. The supplied source commit, moving catalog branch and repository-size hint could not be independently verified. 🔴 Do not merge yet: prevent unintended scene-data loss and verify the catalog source and revision.
Not checked: No code, Slicer tests, build, CI, or remote network checks were run.; The exact commit of the provided checkout and the resolution of the catalog's moving main branch were not independently verified.; The 233 MB repository-size scan hint and any Git history or large-file storage were not independently verified.; Binary image contents and their third-party provenance were not inspected.; The entire 3,725-line module was not read line by line; targeted searches and relevant implementation paths were inspected.

