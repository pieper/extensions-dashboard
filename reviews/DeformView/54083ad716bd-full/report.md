# AI review: DeformView

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/elisedl1/SlicerDeformView.git at commit `54083ad716bd8f16163ce5799e06f3e570cb2e36`
- Context: pull request 2371 to the Extensions Index
- Panel: full (Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`), GPT-6.1 Terra (`openai/gpt-6.1-terra`), Gemini 4 Argon (`google/gemini-4-argon`))
- Reviewed 2026-12-08T08:40:49Z; cost $0.84
- Could not read the submission of claude (a garbled tool call), so its ratings and findings are missing; its answers when re-checking disagreements are still used.

## Overall

| Criterion | claude | gemini | gpt |
|---|---|---|---|
| safety | unknown | ok | blocking |
| environment | unknown | ok | concern |
| packaging | unknown | minor | unknown |
| license | unknown | ok | ok |
| soundness | unknown | concern | concern |
| utility | unknown | ok | minor |
| **overall** | minor issues | minor issues | needs fixes |

## What each reviewer says the extension does

- **claude**: DeformView is a Slicer scripted module in the Registration category. It computes dense displacement-magnitude and Jacobian-determinant (percent volume change) volumes from any Slicer transform, and it adds a hover readout and an incremental-transform visualization. It is meant for registration researchers and neurosurgical imaging users.
- **gemini**: DeformView is a 3D Slicer scripted module for researchers and clinicians to quantitatively visualize non-linear registration deformation fields. Given a moving image, fixed image, and transformation node, it computes and displays dense voxel-wise displacement magnitude (mm) and Jacobian determinant (% volume change) colour maps with an interactive hover cursor and incremental scaling.
- **gpt**: DeformView generates dense displacement-magnitude and local-volume-change maps from a transform and reference image. It helps researchers and registration users visualize and inspect deformation fields in 3D Slicer.

## Disagreements (start here)

### D1. Opening the module removes every scene node named JacobianMap
single; category safety; raised by gpt; outcome after cross-examination: **real, blocking (1 of 1)**
- **gpt** (blocking, high confidence, quote verified, other lines) [`DeformView/DeformView.py:668`](https://github.com/elisedl1/SlicerDeformView/blob/54083ad716bd8f16163ce5799e06f3e570cb2e36/DeformView/DeformView.py#L668): Widget setup calls removeAllNamedNode("JacobianMap") at lines 237–238. The deletion is based only on name, not type or ownership, so opening the module removes a user's unrelated volume, model, or color node with that name, including unsaved scene data and references.
  ```
          for i in range(allNodes.GetNumberOfItems()):
              node = allNodes.GetNextItemAsObject()
              nodes_to_remove.append(node)
              # print(f"Will remove duplicate {nodeName} (ID: {node.GetID()})")
          
          # Remove duplicates
  ```
  Suggestion: Only replace module-owned color nodes identified by type and a dedicated ownership attribute; never delete arbitrary same-named nodes.
- gpt on re-check: **real: yes, blocking**: DeformView/DeformView.py:121-123 says setup is called the first time the module is opened; lines 237-238 call `self.cleanupDuplicateColorNodes("JacobianMap")` and `self.removeAllNamedNode("JacobianMap")`. Lines 688-707 use `slicer.mrmlScene.GetNodesByName(nodeName)` then `slicer.mrmlScene.RemoveNode(node)` for every remaining match, without class or ownership checks. This can remove unrelated unsaved scene data and references.

### D2. Repeated computation can overwrite an earlier output volume
single; category safety; raised by gpt; outcome after cross-examination: **real, blocking (1 of 1)**
- **gpt** (blocking, high confidence, quote verified) [`DeformView/DeformView.py:2233`](https://github.com/elisedl1/SlicerDeformView/blob/54083ad716bd8f16163ce5799e06f3e570cb2e36/DeformView/DeformView.py#L2233): The compute handler replaces _fullDisplacementArray with the new result, then calls onLoadDisplacementVolume. That method selects the first scene volume whose name contains the output suffix (lines 2191–2197), which may be an earlier result or unrelated user volume, and copies the new values into it. Matching-sized arrays silently destroy the earlier data; incompatible sizes can raise an error. The analogous Jacobian path has the same problem.
  ```
          if flag == 0 and hasattr(self, '_fullDisplacementArray') and self._fullDisplacementArray is not None:
              # Restore full displacement array
              imageData = selectedVolume.GetImageData()
              if imageData:
                  scalars = imageData.GetPointData().GetScalars()
                  numpy_scalars = vtk_to_numpy(scalars)
  ```
  Suggestion: Track the exact output nodes for the current computation and never copy new arrays into a node selected by name; preserve previous results.
- gpt on re-check: **real: yes, blocking**: DeformView/DeformView.py:2072-2094 computes new volumes and stores their arrays; lines 2143-2145 call `self.onLoadDisplacementVolume(flag=0)`. Lines 2191-2197 select the first scalar volume whose name contains the suffix, and lines 2233-2239 write `numpy_scalars[:] = self._fullDisplacementArray`. Lines 2245-2251 do the same for Jacobians. The compute methods create fresh nodes at lines 3245-3255 and 3350-3358, so previous or unrelated matching volumes can be silently overwritten when shapes are compatible; mismatches can fail.

### D3. Global VTK output window is overwritten when the module widget is set up
partial; category soundness; raised by gemini, gpt; outcome after cross-examination: **real, major (1 of 1)**
- **gemini** (major, high confidence, quote verified) [`DeformView/DeformView.py:454`](https://github.com/elisedl1/SlicerDeformView/blob/54083ad716bd8f16163ce5799e06f3e570cb2e36/DeformView/DeformView.py#L454): When `DeformViewWidget.setup()` runs, `enableVTKErrorTracking()` replaces Slicer's global `vtkOutputWindow` singleton with a bare `vtk.vtkFileOutputWindow()` instance. This overrides Slicer's built-in error log routing for the entire Slicer session and redirects VTK output to a local file (`vtkMessageLog.log` in the working directory) instead of Slicer's error log.
  ```
          # Add observer to VTK output window
          errorObserver = vtk.vtkFileOutputWindow()
          vtk.vtkOutputWindow.SetInstance(errorObserver)
  ```
  Suggestion: Remove `enableVTKErrorTracking()` or do not replace the global `vtk.vtkOutputWindow` instance.
- **gpt** (major, high confidence, quote verified) [`DeformView/DeformView.py:454`](https://github.com/elisedl1/SlicerDeformView/blob/54083ad716bd8f16163ce5799e06f3e570cb2e36/DeformView/DeformView.py#L454): Widget setup calls this method at line 235. SetInstance changes VTK's global output destination for the entire Slicer process, not just DeformView, and the inspected cleanup does not restore it. Errors from other modules may therefore be redirected away from their normal reporting.
  ```
          # Add observer to VTK output window
          errorObserver = vtk.vtkFileOutputWindow()
          vtk.vtkOutputWindow.SetInstance(errorObserver)
  ```
  Suggestion: Do not replace VTK's global output window; use scoped error observers on relevant objects if diagnostics are needed.
- gpt on re-check: **real: yes, major**: DeformView/DeformView.py:235 calls `self.enableVTKErrorTracking()`, and lines 454-456 say `errorObserver = vtk.vtkFileOutputWindow()` followed by `vtk.vtkOutputWindow.SetInstance(errorObserver)`. This replaces the process-wide output window; cleanup at lines 1916-1941 does not restore it. VTK messages from other modules can be rerouted after opening DeformView. The exact log filename and behavior may depend on VTK defaults and were not verified.

### D4. Hover values ignore the displayed volume's parent transform
single; category soundness; raised by gpt; outcome after cross-examination: **real, major (1 of 1)**
- **gpt** (major, high confidence, quote verified) [`DeformView/DeformView.py:1644`](https://github.com/elisedl1/SlicerDeformView/blob/54083ad716bd8f16163ce5799e06f3e570cb2e36/DeformView/DeformView.py#L1644): The cursor position is in world RAS, but this conversion uses only the volume's local RAS-to-IJK matrix. The compute handler attaches the selected transform to the displacement volume at line 2105, so for a nonidentity parent transform the cursor can report a value from the wrong voxel or report out of bounds.
  ```
          # convert RAS to IJK
          rasToIjk = vtk.vtkMatrix4x4()
          displacementVolume.GetRASToIJKMatrix(rasToIjk)
          ijk = [0.0, 0.0, 0.0, 1.0]
          ras_hom = list(ras) + [1.0]
          rasToIjk.MultiplyPoint(ras_hom, ijk)
  ```
  Suggestion: Transform world RAS into the volume's local RAS before converting to IJK, including nonlinear parent transforms, and test hover sampling with transformed volumes.
- gpt on re-check: **real: yes, major**: DeformView/DeformView.py:1627-1628 gets crosshair cursor RAS, while lines 1644-1650 use only `displacementVolume.GetRASToIJKMatrix(rasToIjk)` and `rasToIjk.MultiplyPoint(ras_hom, ijk)`, without a world-to-volume parent-transform conversion. Lines 2098-2105 attach the selected transform to the displacement volume. With a nonidentity parent transform, the reported quantitative hover value can correspond to a different voxel or be blank.

### D5. Increment slider modifies the user's selected transform in place
single; category soundness; raised by gpt; outcome after cross-examination: **real, major (1 of 1)**
- **gpt** (major, high confidence, quote verified) [`DeformView/DeformView.py:1262`](https://github.com/elisedl1/SlicerDeformView/blob/54083ad716bd8f16163ce5799e06f3e570cb2e36/DeformView/DeformView.py#L1262): Changing the slider alters the input transform rather than a visualization-only copy. Any other scene nodes using that transform also change, and saving the scene or transform at an intermediate slider position can preserve the altered registration instead of the original.
  ```
          # Apply the scale to the transform (updates spatial positions)
          bsplineTransform.SetDisplacementScale(scale)
          transformNode.Modified()
  ```
  Suggestion: Scale a separate temporary transform or resampled copy, and keep the user's input transform unchanged.
- gpt on re-check: **real: yes, major**: DeformView/DeformView.py:370 connects slider changes to the handler. Lines 1222-1224 take `self._parameterNode.transformNode` and its `GetTransformFromParent()`, and lines 1262-1264 call `bsplineTransform.SetDisplacementScale(scale)` and `transformNode.Modified()` on that selected input. Other nodes using the same transform are affected. Intermediate persistence on saving is plausible but the exact serialization of displacement scale was not verified.

### D6. cleanup() removes all observers from the shared vtkMRMLCrosshairNode
single; category soundness; raised by gemini; outcome after cross-examination: **real, minor (1 of 1)**
- **gemini** (major, high confidence, quote verified) [`DeformView/DeformView.py:1934`](https://github.com/elisedl1/SlicerDeformView/blob/54083ad716bd8f16163ce5799e06f3e570cb2e36/DeformView/DeformView.py#L1934): In `DeformViewWidget.cleanup()`, calling `crosshairNode.RemoveAllObservers()` removes all observers on the scene's shared crosshair node, not just the observer added by `DeformView` (which is already removed via `self.crosshairNode.RemoveObserver(self.crosshairObserverTag)` right above). This can break Slicer's Data Probe or other modules that observe the crosshair node.
  ```
          crosshairNode = slicer.mrmlScene.GetFirstNodeByClass('vtkMRMLCrosshairNode')
          if crosshairNode:
              crosshairNode.RemoveAllObservers()
  ```
  Suggestion: Remove lines 1934-1936 and rely only on `self.crosshairNode.RemoveObserver(self.crosshairObserverTag)`.
- gpt on re-check: **real: yes, minor**: DeformView/DeformView.py:1916-1917 describes cleanup as occurring when the application closes and the widget is destroyed; lines 1929-1936 first remove the module's own observer, then call `crosshairNode.RemoveAllObservers()` on the first shared crosshair node. This can remove other components' observers if the widget is destroyed or reloaded during a running session. I rate it minor because normal cleanup is at shutdown; an actual Data Probe failure was not tested.

### D7. Rating of safety
rating dispute; category safety; raised by claude, gemini, gpt; outcome after cross-examination: **settled: blocking (blocking)**
Ratings: claude unknown, gemini ok, gpt blocking
- gpt on re-check: **rating blocking**: DeformView/DeformView.py:237-238 and 683-707 remove scene nodes solely by the name `JacobianMap`; lines 2191-2197 and 2233-2251 select scalar volumes by name substring and overwrite their arrays. Both provide concrete paths to unintended loss of unsaved user data. I inspected these paths, imports, CMake, and searched for network and execution APIs; no runtime testing or exact revision resolution was possible.

### D8. Rating of environment
rating dispute; category environment; raised by claude, gemini, gpt; outcome after cross-examination: **settled: concern (concern)**
Ratings: claude unknown, gemini ok, gpt concern
- gpt on re-check: **rating concern**: DeformView/DeformView.py:235 calls `self.enableVTKErrorTracking()` during widget setup, and lines 454-456 replace the process-global VTK output window with `vtk.vtkFileOutputWindow()`; cleanup at 1916-1941 does not restore it. This affects other modules after DeformView is opened. I found no pip installation in repository-wide searches, and imports at lines 1-31 use Slicer/bundled libraries; the global effect is triggered by widget setup, not established at startup or import.


## Findings from some reviewers

### Increment control is restricted to B-spline transforms
minor; utility; raised by gpt
- **gpt** (minor, high confidence, quote verified) [`DeformView/DeformView.py:1238`](https://github.com/elisedl1/SlicerDeformView/blob/54083ad716bd8f16163ce5799e06f3e570cb2e36/DeformView/DeformView.py#L1238): The README describes 0–100% visualization without this restriction. Users of other supported transform types find the increment control disabled even though map generation may work.
  ```
          # Check if it has SetDisplacementScale method
          if not hasattr(bsplineTransform, 'SetDisplacementScale'):
              transformType = bsplineTransform.GetClassName()
              
              slicer.util.warningDisplay(
                  f"Incremental Scaling Not Supported\n\n"
  ```
  Suggestion: Document the limitation or implement incremental visualization for other transform types.

### Jacobian window/level update uses defaultLevel_Jacobian for both window and level
minor; soundness; raised by gemini
- **gemini** (minor, high confidence, quote verified) [`DeformView/DeformView.py:2763`](https://github.com/elisedl1/SlicerDeformView/blob/54083ad716bd8f16163ce5799e06f3e570cb2e36/DeformView/DeformView.py#L2763): In `windowLevelFlagUpdate`, when `flag == 1` (Jacobian), `window` is assigned `self.defaultLevel_Jacobian` instead of `self.defaultWindow_Jacobian` (and in `initializeWindowLevelControls` at lines 2625-2628, both `window_jacobian` and `level_jacobian` are hardcoded to `1.0` instead of `0.0` level and `2.0 * maxAbsValue` window).
  ```
          elif flag == 1: #Jacobian
              window = self.defaultLevel_Jacobian
              level = self.defaultLevel_Jacobian
  ```
  Suggestion: Use `self.defaultWindow_Jacobian` for `window`, and center the diverging Jacobian colormap at `level = 0.0` with `window = 2.0 * maxAbsValue`.

### Orphaned display node added to MRML scene on every volume load
minor; soundness; raised by gemini
- **gemini** (minor, high confidence, quote verified) [`DeformView/DeformView.py:2274`](https://github.com/elisedl1/SlicerDeformView/blob/54083ad716bd8f16163ce5799e06f3e570cb2e36/DeformView/DeformView.py#L2274): Every call to `onLoadDisplacementVolume` creates a new display node in `slicer.mrmlScene` via `AddNewNodeByClass` and then immediately overwrites the `internalDisplayNode` variable with `persistentDisplayNode`, leaving an orphaned, unused display node in the MRML scene.
  ```
          persistentDisplayNode = selectedVolume.GetDisplayNode()
  
          internalDisplayNode = slicer.mrmlScene.AddNewNodeByClass(persistentDisplayNode.GetClassName())
  
          #internalDisplayNode.Copy(persistentDisplayNode)
          internalDisplayNode = persistentDisplayNode
  ```
  Suggestion: Remove the unused `slicer.mrmlScene.AddNewNodeByClass(persistentDisplayNode.GetClassName())` call.

### Reset Window/Level button handler has mismatched signature and checks unset attributes
minor; soundness; raised by gemini
- **gemini** (minor, high confidence, quote verified) [`DeformView/DeformView.py:300`](https://github.com/elisedl1/SlicerDeformView/blob/54083ad716bd8f16163ce5799e06f3e570cb2e36/DeformView/DeformView.py#L300): `resetWindowLevelButton`'s `clicked(bool)` signal passes a boolean (`False`) as the first argument to `onResetWindowLevel(self, volumeNode)`. Furthermore, `self.defaultWindow` and `self.defaultLevel` (checked at line 1352) are never assigned anywhere in the class (only `self.defaultWindow_DisplacementMag` and `self.defaultWindow_Jacobian` are assigned), so `onResetWindowLevel` always takes the early return branch at lines 1352-1357; if it ever reached line 1359, `volumeNode.GetDisplayNode()` would raise `AttributeError: 'bool' object has no attribute 'GetDisplayNode'`.
  ```
          # Connect reset button
          self.ui.resetWindowLevelButton.connect('clicked(bool)', self.onResetWindowLevel)
  ```
  Suggestion: Accept `checked=False` in `onResetWindowLevel`, retrieve `volumeNode = self.ui.loadedTransformVolume.currentNode()`, and check `self.defaultWindow_DisplacementMag` rather than `self.defaultWindow`.

### Unused PyQt5-generated UI file and large git history in repository
info; packaging; raised by gemini
- **gemini** (info, high confidence, quote verified) [`DeformView/Resources/UI/DeformView_ui.py:11`](https://github.com/elisedl1/SlicerDeformView/blob/54083ad716bd8f16163ce5799e06f3e570cb2e36/DeformView/Resources/UI/DeformView_ui.py#L11): `DeformView/Resources/UI/DeformView_ui.py` is a `pyuic5`-generated file that imports `PyQt5`, and `DeformView.json` is a copy of the catalog entry inside the source repository alongside unused files (`DeformView_shift_check.py`). Neither Python file is installed by `DeformView/CMakeLists.txt` or imported by `DeformView.py`, so they do not break loading, but removing unused files and keeping the repository lean (the git history is also reported as ~233 MB) will improve maintainability.
  ```
  from PyQt5 import QtCore, QtGui, QtWidgets
  ```
  Suggestion: Remove unused `DeformView/Resources/UI/DeformView_ui.py` and consider pruning large historical blobs from git history if present.


## Reviewer summaries

### Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`): minor issues
I found no malicious or unsafe behavior in the files I read. A search of DeformView.py found no network access, subprocess calls, pip installs, eval/exec or pickle use. Its only file operations are temporary .h5 transform files, which it saves and deletes. The license is MIT, and the catalog entry is mechanically valid, with scm_revision "main" and no dependencies. The CMake file installs both Python scripts and the resources the module loads. The weak points are minor. The repository is large (233 MB, with PNGs and a GIF). Two unused files are not installed, and one of them imports PyQt5. Temp-file handling is fragile. I read only the top of DeformView.py and a few searched regions of its roughly 3,700 lines.
Not checked: 
<parameter name="1">

### Gemini 4 Argon (`google/gemini-4-argon`): minor issues
DeformView is a safe, well-documented, MIT-licensed extension for quantitative visualization of non-linear deformation fields (displacement magnitude and Jacobian determinant maps) with an impressive analytic self-test suite. All three admission requirements (safety, license, and a mechanically usable catalog entry) are met, though the repository git history size (reported at 233 MB) should be checked. Non-blocking soundness issues in `DeformView.py` include overwriting the global `vtk.vtkOutputWindow` singleton in `enableVTKErrorTracking()`, calling `crosshairNode.RemoveAllObservers()` in `cleanup()`, a broken `onResetWindowLevel` callback, and creating an orphaned display node in `onLoadDisplacementVolume`.

🟢 Recommend merge
Not checked: Binary image files exampleImages/main_UI.png and paper/figures/UI_overview.png were not inspected directly.; Git history objects contributing to the reported 233 MB repository size were not directly inspectable through the file reader.
Questions for the author: Can you prune any large unreferenced binary blobs from the git history so the repository clone size stays well under 100 MB?

### GPT-6.1 Terra (`openai/gpt-6.1-terra`): needs fixes
The module provides documentation and synthetic analytic tests, but opening it can remove unrelated scene nodes, and recomputing can overwrite earlier output volumes. Its hover sampling also ignores parent transforms. The generated PyQt5 file is neither imported nor installed, so that scan hint does not establish a runtime dependency. Remote source/revision and repository size could not be verified. 🔴 Do not merge yet: fix the scene-data loss paths and verify the catalog’s remote source and revision.
Not checked: Remote access to the source repository and resolution of catalog revision main to the supplied commit 54083ad716bd8f16163ce5799e06f3e570cb2e36; the exact checkout revision is not independently verified.; Git history and actual repository size, including the automated 233 MB hint.; Running Slicer, builds, CI, or tests; the tools permit only listing, reading and searching.; Binary images and full third-party provenance of any material not available as text.
Questions for the author: Can the catalog build verify that main resolves to the supplied commit and confirm repository size after any history cleanup?

