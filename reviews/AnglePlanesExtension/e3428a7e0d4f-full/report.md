# AI review: AnglePlanesExtension

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension.git at commit `e3428a7e0d4f86c43e39ffa4c679759cb79f6783`
- Context: Extensions Index catalog entry
- Panel: full (Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`), GPT-6.1 Terra (`openai/gpt-6.1-terra`), Gemini 4 Argon (`google/gemini-4-argon`))
- Reviewed 2026-12-12T12:02:46Z; cost $0.99
- Could not read the submission of claude (a garbled tool call), so its ratings and findings are missing; its answers when re-checking disagreements are still used.

## Overall

| Criterion | claude | gemini | gpt |
|---|---|---|---|
| safety | unknown | minor | blocking |
| environment | unknown | ok | ok |
| packaging | unknown | ok | unknown |
| license | unknown | ok | ok |
| soundness | unknown | concern | concern |
| utility | unknown | minor | concern |
| **overall** | minor issues | needs fixes | needs fixes |

## What each reviewer says the extension does

- **claude**: Scripted Slicer module that computes angles between two planes (the Red/Yellow/Green slice planes or planes defined by three landmarks on a model). It reports R-L, S-I and A-P angles and can save and load slice-plane matrices. It is aimed at orthodontic and craniofacial shape analysis.
- **gemini**: AnglePlanesExtension provides the Angle Planes module for 3D Slicer to compute angles (Pitch/Roll/Yaw and their complements) between two planes defined either by existing Slicer slice views or by 3D surface landmarks on mesh models. It is intended for dental and craniofacial shape analysis workflows.
- **gpt**: AnglePlanes lets Slicer users construct planes from landmarks or slice views and inspect angles between them. It also provides plane-position saving and loading for reuse across models.

## Disagreements (start here)

### D1. Landmark edits can destroy existing model point data
single; category safety; raised by gpt; outcome after cross-examination: **real, minor (2 of 2)**
- **gpt** (blocking, high confidence, quote verified) [`AnglePlanes/AnglePlanes.py:1511`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/AnglePlanes.py#L1511): The module sets arrayName to the model name plus '_ROI' and calls this on landmark modification. If an input model already contains an unrelated point-data array with that name, it is silently removed and replaced, potentially destroying user data when the modified model is saved.
  ```
          inputModelNodePolydata = inputModelNode.GetPolyData()
          pointData = inputModelNodePolydata.GetPointData()
          numberofIds = connectedIdList.GetNumberOfIds()
          hasArrayInt = pointData.HasArray(arrayName)
          if hasArrayInt == 1:  # ROI Array found
              pointData.RemoveArray(arrayName)
  ```
  Suggestion: Keep the visualization data separate from the input model, or track an extension-owned uniquely named array and never replace an unrelated pre-existing array.
- gpt on re-check: **real: yes, blocking**: AnglePlanes/AnglePlanes.py:929 sets `landmarks.SetAttribute("arrayName",model.GetName() + "_ROI")`; lines 1047-1065 call `self.findROI(obj)` on modification when a landmark is selected. Lines 1514-1516 contain `if hasArrayInt == 1:  # ROI Array found` and `    pointData.RemoveArray(arrayName)`; lines 1561-1563 apply this to the connected input model. A pre-existing same-named array is lost from the model and may be lost on saving; this is a concrete unintended data-destruction path.
- gemini on re-check: **real: yes, minor**: In AnglePlanes/AnglePlanes.py:929, arrayName is set to `model.GetName() + "_ROI"`, and in AnglePlanes/AnglePlanes.py:1514-1518, `addArrayFromIdList` removes any existing point-data array with `arrayName` on the in-memory `inputModelNode` polydata and adds a new `vtkDoubleArray` with that name. However, this is normal management of the module's own in-memory visualization scalar array (`<ModelName>_ROI`) and does not overwrite files on disk without user action.

### D2. Opening a plane file executes untrusted pickle content
severity dispute; category safety; raised by gemini, gpt; outcome after cross-examination: **real, minor (2 of 2)**
- **gemini** (minor, high confidence, quote verified) [`AnglePlanes/AnglePlanes.py:1578`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/AnglePlanes.py#L1578): `readPlanes` uses `pickle.load` to deserialize a user-selected file (and the UI label at `AnglePlanes.ui:493` calls this a "txt file"). If a user loads a plane file shared by an untrusted party, `pickle.load` can execute arbitrary Python code. Since `tempDictionary` only stores a dictionary mapping slice names to 4x4 float lists, JSON is sufficient and safe.
  ```
      def readPlanes(self, filename=None):
          if filename is None:
              filename = qt.QFileDialog.getOpenFileName(self.interface.parent, "Open file")
          if filename != "":
              fileObj = open(filename, "rb")
              tempDictionary = pickle.load(fileObj)
  ```
  Suggestion: Use `json.dump` and `json.load` (with UTF-8 text mode `"w"` / `"r"`) instead of `pickle.dump` and `pickle.load` for saving and loading plane matrices.
- **gpt** (blocking, high confidence, quote verified) [`AnglePlanes/AnglePlanes.py:1578`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/AnglePlanes.py#L1578): A user opening a plane file received from someone else can execute arbitrary code with Slicer's privileges during deserialization, before its content is validated.
  ```
      def readPlanes(self, filename=None):
          if filename is None:
              filename = qt.QFileDialog.getOpenFileName(self.interface.parent, "Open file")
          if filename != "":
              fileObj = open(filename, "rb")
              tempDictionary = pickle.load(fileObj)
  ```
  Suggestion: Use a non-executable format such as JSON and validate matrix names, dimensions and numeric values; do not automatically unpickle legacy files.
- gpt on re-check: **real: yes, blocking**: AnglePlanes/AnglePlanes.py:1578-1583 opens the selected path and executes `tempDictionary = pickle.load(fileObj)` before examining its contents. The UI at AnglePlanes/Resources/UI/AnglePlanes.ui:493 calls it `Save the positions of the red/green/yelow planes as a txt file:`. A malicious shared file can execute code with Slicer's privileges; use a non-executable format and validate its structure.
- gemini on re-check: **real: yes, minor**: In AnglePlanes/AnglePlanes.py:1578-1583, `readPlanes` opens a user-selected file and calls `pickle.load(fileObj)`. Furthermore, AnglePlanes/Resources/UI/AnglePlanes.ui:493 describes this feature as "Save the positions of the red/green/yelow planes as a txt file:". While `pickle.load` can execute code if a user manually selects a malicious file, this only occurs via an explicit file-open dialog for plane files rather than automatic or hidden execution, making it a concern/minor issue rather than a blocking admission defect.

### D3. Self-test overwrites a fixed file in the current working directory
severity dispute; category safety; raised by gemini, gpt; outcome after cross-examination: **real, minor (2 of 2)**
- **gemini** (minor, high confidence, quote verified) [`AnglePlanes/AnglePlanes.py:1653`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/AnglePlanes.py#L1653): `test_AnglePlanes` writes `"test.p"` to the current working directory instead of `slicer.app.temporaryPath`, which can fail if the working directory is read-only or leave stray files behind. Furthermore, lines 1714-1716 contain a leading-zero float literal `03.55`, which is valid in Python 3 for floats, though the test relies on HTTP downloads from `http://slicer.kitware.com/midas3/download` which has been decommissioned.
  ```
          self.delayDisplay('Saving planes')
          widget.logic.savePlanes("test.p")
  
          self.delayDisplay('Loading planes')
          widget.logic.readPlanes("test.p")
  ```
  Suggestion: Write temporary test files into `os.path.join(slicer.app.temporaryPath, "test.p")` and update the sample data URLs from the defunct Midas server to current GitHub release or Girder URLs.
- **gpt** (blocking, high confidence, quote verified) [`AnglePlanes/AnglePlanes.py:1651`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/AnglePlanes.py#L1651): Running the registered self-test writes test.p through savePlanes, which opens it with 'wb'. If that file already exists in Slicer's working directory, its contents are silently truncated and replaced.
  ```
          widget = slicer.modules.AnglePlanesWidget
  
          self.delayDisplay('Saving planes')
          widget.logic.savePlanes("test.p")
  
          self.delayDisplay('Loading planes')
  ```
  Suggestion: Use a unique temporary directory and clean up the test file afterwards.
- gpt on re-check: **real: yes, blocking**: AnglePlanes/AnglePlanes.py:1653-1657 calls `widget.logic.savePlanes("test.p")` and then `widget.logic.readPlanes("test.p")`. Lines 1573-1575 use `fileObj = open(filename, "wb")` and `pickle.dump(tempDictionary, fileObj)`, so a pre-existing file in the process working directory is silently truncated if the test reaches this step. AnglePlanes/CMakeLists.txt:26-28 says the test is available at runtime. This is an unintended file-destruction path, although it requires running the test and reaching the save step; the remote test-download service availability was not checked.
- gemini on re-check: **real: yes, minor**: In AnglePlanes/AnglePlanes.py:1654-1657, `test_AnglePlanes` calls `widget.logic.savePlanes("test.p")` and `widget.logic.readPlanes("test.p")`, which writes `"test.p"` in the current working directory (via `open(filename, "wb")` at lines 1574-1575) instead of `slicer.app.temporaryPath`. Because this only happens when a developer/user explicitly runs the self-test and writes a fixed test filename `"test.p"`, it is a minor self-test hygiene bug, not a blocking safety issue.

### D4. Midpoints lose sub-millimeter precision
single; category soundness; raised by gpt; outcome after cross-examination: **real, major (2 of 2)**
- **gpt** (major, high confidence, quote verified) [`AnglePlanes/AnglePlanes.py:1180`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/AnglePlanes.py#L1180): Each computed coordinate is truncated toward zero to a whole millimeter. A midpoint subsequently used to define a plane can therefore shift by nearly 1 mm per axis and alter the resulting angle.
  ```
          fidList.GetNthFiducialPosition(landmark1Index, coord1)
          fidList.GetNthFiducialPosition(landmark2Index, coord2)
          midCoord = [-1, -1, -1]
          midCoord[0] = int((coord1[0] + coord2[0]) / 2)
          midCoord[1] = int((coord1[1] + coord2[1]) / 2)
          midCoord[2] = int((coord1[2] + coord2[2]) / 2)
  ```
  Suggestion: Keep floating-point midpoint coordinates and add fractional and negative-coordinate test cases.
- gpt on re-check: **real: yes, major**: AnglePlanes/AnglePlanes.py:1183-1185 uses `midCoord[0] = int((coord1[0] + coord2[0]) / 2)` and the equivalent for the other coordinates. Lines 481-484 create a landmark from that result, and lines 1337-1369 use landmark coordinates to define a plane. Truncation toward zero can shift each midpoint coordinate by almost one coordinate unit, commonly mm, and bias subsequent angle measurements.
- gemini on re-check: **real: yes, major**: In AnglePlanes/AnglePlanes.py:1180-1186, `calculateMidPointCoord` computes `midCoord[i] = int((coord1[i] + coord2[i]) / 2)` for each axis, truncating floating-point RAS coordinates to integers and losing sub-millimeter precision in midpoint placement and any plane derived from that midpoint.

### D5. Saving planes omits landmark-defined planes
single; category soundness; raised by gpt; outcome after cross-examination: **still disputed**
- **gpt** (major, high confidence, quote verified) [`AnglePlanes/AnglePlanes.py:1566`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/AnglePlanes.py#L1566): The saved dictionary contains only the three slice matrices, not the manual planes, landmarks, or plane definitions. A user expecting to reuse landmark-defined planes cannot restore them from the saved file.
  ```
      def savePlanes(self, filename=None):
          tempDictionary = {}
          for key in self.ColorNodeCorrespondence:
              slice = slicer.util.getNode(self.ColorNodeCorrespondence[key])
              tempDictionary[key] = self.getMatrix(slice).tolist()
  ```
  Suggestion: Serialize and restore manual plane definitions and required landmark references, or clearly restrict the save feature to slice orientations.
- gpt on re-check: **real: yes, minor**: AnglePlanes/AnglePlanes.py:1566-1570 saves only `for key in self.ColorNodeCorrespondence:` and `tempDictionary[key] = self.getMatrix(slice).tolist()`; lines 1584-1590 restore only those slice matrices. Manual planes and their definitions are not restored. The broad claim in README.md:9, `Plane can also be saved to be reused for other models.`, can mislead, but AnglePlanes/Resources/UI/AnglePlanes.ui:493 explicitly limits the UI to red/green/yellow planes; this is a non-blocking functional limitation.
- gemini on re-check: **real: no**: In AnglePlanes/AnglePlanes.py:1566-1570, `savePlanes` saves only the Red, Yellow, and Green slice matrices (`self.ColorNodeCorrespondence`), which matches what the UI explicitly claims in AnglePlanes/Resources/UI/AnglePlanes.ui:493 ("Save the positions of the red/green/yelow planes as a txt file:"). It does not claim to save manual landmark-defined planes.

### D6. Unrelated fiducial lists cause landmark-view updates to fail
partial; category soundness; raised by gemini, gpt; outcome after cross-examination: **real, major (2 of 2)**
- **gemini** (major, high confidence, quote partly verified) [`AnglePlanes/AnglePlanes.py:185`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/AnglePlanes.py#L185): In `UpdateThreeDView`, `GetNodesByClass("vtkMRMLMarkupsFiducialNode")` iterates over every markups fiducial node in the scene. Any fiducial node that was not initialized by this module will have no `"landmarkDescription"` attribute, so `self.decodeJSON(...)` returns `None` and `landmarkDescription.keys()` raises `AttributeError: 'NoneType' object has no attribute 'keys'`. (Note: line 786 has `self.decodeJSON` without space.)
  ```
          for i in range(0,end):
              fidList = list.GetItemAsObject(i)
              landmarkDescription = self. decodeJSON(fidList.GetAttribute("landmarkDescription"))
              for key in landmarkDescription.keys():
                  markupsIndex = fidList.GetNthControlPointIndexByID(key)
  ```
  Suggestion: Check `if landmarkDescription:` before iterating over `landmarkDescription.keys()`, as is already done in `enter()` at line 188.
- **gpt** (major, high confidence, quote verified, other lines) [`AnglePlanes/AnglePlanes.py:183`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/AnglePlanes.py#L183): Every fiducial list in the scene is processed, including lists not initialized by this module. Their missing landmarkDescription decodes to None, so accessing keys raises an exception when the view is updated.
  ```
          list = slicer.mrmlScene.GetNodesByClass("vtkMRMLMarkupsFiducialNode")
          end = list.GetNumberOfItems()
          selectedFidReflID = self.findIDFromLabel(active,landmarkLabel)
          for i in range(0,end):
              fidList = list.GetItemAsObject(i)
              landmarkDescription = self.decodeJSON(fidList.GetAttribute("landmarkDescription"))
  ```
  Suggestion: Limit processing to managed fiducial lists and handle missing or invalid metadata.
- gpt on re-check: **real: yes, major**: AnglePlanes/AnglePlanes.py:781-787 iterates `slicer.mrmlScene.GetNodesByClass("vtkMRMLMarkupsFiducialNode")`, then runs `landmarkDescription = self.decodeJSON(fidList.GetAttribute("landmarkDescription"))` and `for key in landmarkDescription.keys():`. The decoder returns None for missing attributes at lines 1606-1610. With an active model and selected fiducial list, an unrelated list without this attribute triggers an exception; lines 772-777 show the prerequisites.
- gemini on re-check: **real: yes, major**: In AnglePlanes/AnglePlanes.py:781-787, `UpdateThreeDView` iterates over all `vtkMRMLMarkupsFiducialNode` nodes in `slicer.mrmlScene`. For any fiducial node not initialized by this module, `fidList.GetAttribute("landmarkDescription")` is `None`, `self.decodeJSON(...)` (lines 1606-1610) returns `None`, and `landmarkDescription.keys()` at line 787 raises `AttributeError`. (In contrast, `enter()` at lines 187-188 checks `if landmarkDescription:` first.)

### D7. Uses removed Slicer 4 `vtkMRMLMarkupsFiducialNode` APIs that fail in Slicer 5
single; category soundness; raised by gemini; outcome after cross-examination: **still disputed**
- **gemini** (major, high confidence, quote verified, other lines) [`AnglePlanes/AnglePlanes.py:672`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/AnglePlanes.py#L672): Throughout `AnglePlanes.py`, legacy `vtkMRMLMarkupsFiducialNode` methods that were removed in Slicer 5 (`GetNumberOfMarkups`, `GetNthMarkupID`, `GetNthMarkupLabel`, `SetNthMarkupLocked`, `AddFiducial`, `SetNthFiducialSelected`, `GetNthFiducialPosition`, `SetNthFiducialPositionFromArray`, `PointAddedEvent`, `PointModifiedEvent`, `PointRemovedEvent`) are used. In Slicer 5+, these raise `AttributeError`, breaking landmark and plane creation.
  ```
              landmark1 = self.logic.findIDFromLabel(self.fidlist, self.landmark1ComboBox.currentText)
              landmark2 = self.logic.findIDFromLabel(self.fidlist, self.landmark2ComboBox.currentText)
              landmark3 = self.logic.findIDFromLabel(self.fidlist, self.landmark3ComboBox.currentText)
  ```
  Suggestion: Migrate to the Slicer 5 Markups control point API (`GetNumberOfControlPoints`, `GetNthControlPointID`, `GetNthControlPointLabel`, `SetNthControlPointLocked`, `AddControlPoint`, `SetNthControlPointSelected`, `GetNthControlPointPosition`, `SetNthControlPointPositionFromArray`, `PointPositionDefinedEvent`, `PointModifiedEvent`, `PointRemovedEvent`).
- gpt on re-check: **real: unsure**: AnglePlanes/AnglePlanes.py:900-907 does use `landmarks.GetNumberOfMarkups()`, `landmarks.GetNthMarkupID(n)`, and `landmarks.GetNthMarkupLabel(n)`; lines 999-1003 use the listed point events. However, the Slicer API implementation or compatibility wrappers for the target version are not in this repository, and execution is unavailable. Thus the claim that all these methods and events were removed and necessarily raise AttributeError cannot be verified from the inspected code.
- gemini on re-check: **real: yes, major**: In AnglePlanes/AnglePlanes.py (e.g., lines 189-191, 690-696, 790-792, 832-833, 904-907, 1180-1181, 1669-1673), the module calls removed Slicer 4 `vtkMRMLMarkupsFiducialNode` methods (`GetNumberOfMarkups`, `GetNthMarkupID`, `GetNthMarkupLabel`, `SetNthMarkupLocked`, `GetNthFiducialPosition`, `SetNthFiducialPositionFromArray`, `AddFiducial`), which raise `AttributeError` in Slicer 5.

### D8. `angleValue` passes numeric/matrix values (or uninitialized attributes) to `QLabel.setText`
single; category soundness; raised by gemini; outcome after cross-examination: **real, major (2 of 2)**
- **gemini** (major, high confidence, quote verified) [`AnglePlanes/AnglePlanes.py:533`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/AnglePlanes.py#L533): In `getAngle()`, `self.angle_degre_RL`, `self.angle_degre_SI`, `self.angle_degre_AP`, and their `_comp` counterparts are computed as numeric `float` or `int` values (or `numpy` 1x1 matrix elements because `normalVect1` is a `numpy.matrix`), and `angleValue()` passes them directly to `qt.QLabel.setText(...)`, which expects a `str` (or if `defineAngle` returned early because a plane was `"None"`, those attributes do not exist on `self.logic` at all).
  ```
          self.getAngle_RL.setText(self.logic.angle_degre_RL)
          self.getAngle_RL_comp.setText(self.logic.angle_degre_RL_comp)
          self.getAngle_SI.setText(self.logic.angle_degre_SI)
          self.getAngle_SI_comp.setText(self.logic.angle_degre_SI_comp)
          self.getAngle_AP.setText(self.logic.angle_degre_AP)
  ```
  Suggestion: Initialize `angle_degre_*` attributes in `AnglePlanesLogic.__init__`, convert numpy scalars to Python floats in `getAngle`, and wrap values with `str(...)` when calling `QLabel.setText()`.
- gpt on re-check: **real: yes, major**: AnglePlanes/AnglePlanes.py:531-538 calls `self.valueComboBox()` then `self.getAngle_RL.setText(self.logic.angle_degre_RL)`. Lines 577-604 return early when a plane is `"None"`, while the logic initializer at 764-770 does not initialize the angle fields; before a successful calculation the subsequent access can raise AttributeError. Lines 1250-1265 also assign numerical values, but whether Slicer's PythonQt automatically converts those to strings was not established without its runtime; do not treat that particular conversion failure as verified.
- gemini on re-check: **real: yes, major**: In AnglePlanes/AnglePlanes.py:531-538, `angleValue()` passes `self.logic.angle_degre_RL` (and its `_comp`, `SI`, `AP` counterparts) directly to `QLabel.setText(...)`. In `getAngle()` (lines 1249-1316), these attributes are set to numeric `int` (`0`) or `float` (`round(..., 2)`), whereas `QLabel.setText` requires a `str` (as done in `onCloseScene` at lines 523-528 with `"0"`). Additionally, if either plane in `defineAngle` (lines 580-604) is `"None"`, `getAngle` is not called and the attributes may not even exist on `self.logic`.

### D9. Rating of safety
rating dispute; category safety; raised by claude, gemini, gpt; outcome after cross-examination: **settled by the findings: minor (blocking, minor)**
Ratings: claude unknown, gemini minor, gpt blocking
- gpt on re-check: **rating blocking**: Safety is blocking: AnglePlanes/AnglePlanes.py:1582-1583 has `fileObj = open(filename, "rb")` followed by `tempDictionary = pickle.load(fileObj)`, enabling arbitrary code execution from a malicious plane file. Lines 1514-1516 also remove a colliding point-data array and lines 1573-1575 plus 1653-1654 can overwrite an existing working-directory file during testing. Inspected module code, UI and CMake; no runtime execution, external Slicer API source, exact revision verification, or remote test-download availability was possible.
- gemini on re-check: **rating minor**: Inspecting AnglePlanes/AnglePlanes.py shows no malicious behavior, hidden network transmission, or unsafe startup execution. The only safety-related issues are the use of `pickle.load` on user-selected plane files in `readPlanes` (AnglePlanes/AnglePlanes.py:1578-1583) and writing `"test.p"` to the current working directory during the self-test (AnglePlanes/AnglePlanes.py:1654-1657), which warrant a `minor` rating on safety.


## Findings from some reviewers

### `findROI` calls undefined method `self.defineNeighbor`
minor; soundness; raised by gemini
- **gemini** (minor, high confidence, quote verified) [`AnglePlanes/AnglePlanes.py:1554`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/AnglePlanes.py#L1554): `findROI` calls `self.defineNeighbor(...)`, which is not defined anywhere in `AnglePlanesLogic` or the repository. (Currently `"ROIradius"` is always initialized to `0`, so this branch is dead code unless modified externally, where it would raise `AttributeError`.)
  ```
              if activeLandmarkState["ROIradius"] != 0:
                  self.defineNeighbor(tempROIPointListID,
                                      hardenModel.GetPolyData(),
                                      activeLandmarkState["projection"]["closestPointIndex"],
                                      activeLandmarkState["ROIradius"])
  ```
  Suggestion: Implement `defineNeighbor` or remove the unused ROI calculation code if it was copied from another module.

### `onCloseScene` removes the original model node instead of the hardened copy
minor; soundness; raised by gemini
- **gemini** (minor, high confidence, quote verified) [`AnglePlanes/AnglePlanes.py:512`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/AnglePlanes.py#L512): In `onCloseScene`, the code looks up `model.GetName()` instead of the intermediate hardened copy name (`"SurfaceRegistration_" + model.GetName() + "_hardenCopy_" + str(slicer.app.applicationPid())`) and removes that node while iterating over `models`. Additionally, `GetNodesByClass` returns a `vtkCollection` that is not unregistered (`models.UnRegister(None)`), leaking VTK references.
  ```
          models = slicer.mrmlScene.GetNodesByClass("vtkMRMLModelNode")
          end = models.GetNumberOfItems()
          for i in range(0,end):
              model = models.GetItemAsObject(i)
              hardenModel = slicer.mrmlScene.GetNodesByName(model.GetName()).GetItemAsObject(0)
              slicer.mrmlScene.RemoveNode(hardenModel)
  ```
  Suggestion: Look up the hardened model using its `"hardenModelID"` attribute or `"SurfaceRegistration_" + model.GetName() + "_hardenCopy_" + str(slicer.app.applicationPid())`, check for `None` before calling `RemoveNode`, and unregister or use `slicer.util.getNodesByClass`.

### Committed `.DS_Store` files in repository
info; packaging; raised by gemini; **quote not found in source**
- **gemini** (info, high confidence, quote quote not found) [`AnglePlanes/.DS_Store:1`](https://github.com/DCBIA-OrthoLab/AnglePlanes-Extension/blob/e3428a7e0d4f86c43e39ffa4c679759cb79f6783/AnglePlanes/.DS_Store#L1): Two macOS Finder metadata files (`.DS_Store`) are committed in the repository (`AnglePlanes/.DS_Store` and `AnglePlanes/Resources/.DS_Store`), and two duplicate icon files (`AnglePlanes.png` and `AnglePlanesExtension.png`) exist both at the repository root and under `AnglePlanes/Resources/Icons/`.
  ```
  AnglePlanes/.DS_Store  (6148 bytes, binary)
  AnglePlanes/Resources/.DS_Store  (6148 bytes, binary)
  ```
  Suggestion: Remove the `.DS_Store` files from git tracking and add `.DS_Store` to `.gitignore`.


## Reviewer summaries

### Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`): minor issues
I read the whole of AnglePlanes.py, the CMake files and the license. The extension is small and local-only. It makes no network calls in the module itself, installs no packages, and has no import-time side effects. Apache-2.0 license, and the CMake installs the files the module needs. The main concern is that "Read planes" uses pickle.load on a user-chosen file, which is unsafe deserialization. Smaller issues: the help text says the module "can't be used", the unit test depends on a dead download URL and writes to the working directory, and the catalog entry tracks the moving branch "master". Nothing concealed or malicious found.

### Gemini 4 Argon (`google/gemini-4-argon`): needs fixes
AnglePlanesExtension is a scripted loadable module for computing angles between slice planes or landmark-defined planes on 3D surface models. The extension meets the three admission requirements for the Slicer Extensions Index: it has a valid Apache-2.0 license (`LICENSE.txt`), a mechanically sound catalog entry and CMake build configuration, and no malicious or environment-polluting behavior. A minor safety note is the use of `pickle.load` to load saved plane matrices (`AnglePlanes.py:1583`), which should be replaced with JSON. On soundness, the code relies on removed Slicer 4 `vtkMRMLMarkupsFiducialNode` methods and has several runtime bugs in Slicer 5.

🟢 Recommend merge
Not checked: Runtime behavior in 3D Slicer (no code execution in review environment); Availability of external Midas URLs referenced in AnglePlanesTest.downloaddata
Questions for the author: Has this module been updated for Slicer 5's `vtkMRMLMarkupsFiducialNode` control-point API?

### GPT-6.1 Terra (`openai/gpt-6.1-terra`): needs fixes
Opening a shared plane file can execute arbitrary code, and both landmark editing and the self-test can overwrite user data. These safety issues require changes; the supplied catalog branch and source revision could not be independently resolved. 🔴 Do not merge yet: replace unsafe deserialization and prevent unintended data overwrites.
Not checked: Could not independently access the Git repository or resolve master to verify that the available source is commit e3428a7e0d4f86c43e39ffa4c679759cb79f6783.; Could not run Slicer, build the extension, execute tests, or inspect CI results.; Could not inspect the remotely downloaded test datasets or establish their availability and provenance.; No previous catalog entry or reviewed source baseline was available for comparison.

