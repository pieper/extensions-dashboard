# AI review: ExtraMarkups

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/chir-set/SlicerExtraMarkups.git at commit `f5c833befbd67d8e58f0103c1efffa594c66dc93`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2026-12-15T07:25:30Z; cost $0.09

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | ok | ok | ok |
| packaging | minor | ok | minor |
| license | ok | ok | ok |
| soundness | concern | ok | concern |
| utility | minor | ok | minor |
| **overall** | minor issues | no concerns | minor issues |

## What each reviewer says the extension does

- **deepseek**: ExtraMarkups adds two custom markups node types to 3D Slicer: a "Label" node that draws an arrow with an editable text label, and a "Shape" node that draws primitive and VTK parametric shapes (sphere, ring, disk, tube, cone, cylinder, arc, ellipsoid, toroid, etc.) from control points placed in slice/3D views, with measurements and JSON scene persistence. It targets Slicer users who want annotated, measurable geometric overlays in scenes.
- **flash-lite**: ExtraMarkups is a 3D Slicer loadable C++ extension providing two custom markups modules: 'Label' (drawing an arrow with a customizable text label) and 'Shape' (drawing parametric and primitive 3D shapes and curves controlled via markups control points).
- **haiku**: ExtraMarkups adds two custom markups node types to 3D Slicer: a 'Label' node that draws an arrow with a text label, and a 'Shape' node that draws parametric and primitive geometry (sphere, cone, tube, and others) from control points. It is for users annotating or measuring structures in slice and 3D views, and it saves and reloads these nodes through JSON storage nodes.

## Disagreements (start here)

### D1. Same uninitialized colour expression in Shape logic
single; category soundness; raised by haiku; outcome after cross-examination: **real, major (3 of 3)**
- **haiku** (major, high confidence, quote verified) [`Shape/Logic/vtkSlicerShapeLogic.cxx:126`](https://github.com/chir-set/SlicerExtraMarkups/blob/f5c833befbd67d8e58f0103c1efffa594c66dc93/Shape/Logic/vtkSlicerShapeLogic.cxx#L126): This is the same copy-paste defect as in the Label logic. The Shape node's unselected colour is indeterminate and undefined whenever an alternate colour table is in use.
  ```
  double colour[3] = { 1.0 - colour[0], 1.0 - colour[1], 1.0 - colour[2]};
  ```
  Suggestion: Derive the complement from selectedColour, as in the Label logic fix.
- haiku on re-check: **rating concern**: Shape/Logic/vtkSlicerShapeLogic.cxx:126 reads `double colour[3] = { 1.0 - colour[0], 1.0 - colour[1], 1.0 - colour[2]};`. In C++ the declarator's scope starts before its initializer, so each `colour[i]` reads the array being initialised, which is indeterminate. The value passed to `SetColor` on line 128 is therefore garbage, and the read is undefined behaviour. This is real and visible (the unselected colour when UseAlternateColors is set), but it is a correctness bug, not a safety issue. I rate it major as a soundness finding because the wrong colour is always shown in that mode, and it is a copy-paste of the Label bug. The intended value is presumably `1.0 - selectedColour[i]`.
- flash-lite on re-check: **rating blocking**: Shape/Logic/vtkSlicerShapeLogic.cxx:126 initializes colour array using colour[0] instead of selectedColour[0], referencing uninitialized memory.
- deepseek on re-check: **real: yes, minor**: Shape/Logic/vtkSlicerShapeLogic.cxx:124-128: `double selectedColour[3] = { 1.0, 0.5, 0.5};` then `this->GenerateUniqueColor(selectedColour, colourNodeID);` then line 126 `double colour[3] = { 1.0 - colour[0], 1.0 - colour[1], 1.0 - colour[2]};` — the array is read inside its own initializer, so the values are indeterminate (UB); the intended complement of selectedColour is never computed. The result is only passed to `SetColor(colour)` (line 128), i.e. the unselected/arrow colour, so the impact is a wrong/random display colour when UseAlternateColors is set. Real copy-paste bug, but cosmetic: no data loss, no crash, no safety impact. Severity minor rather than major.

### D2. Shape node type is unconditionally reset to Sphere whenever a Shape node is added to a scene
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **real, minor (3 of 3)**
- **deepseek** (major, medium confidence, quote verified) [`Shape/Logic/vtkSlicerShapeLogic.cxx:105`](https://github.com/chir-set/SlicerExtraMarkups/blob/f5c833befbd67d8e58f0103c1efffa594c66dc93/Shape/Logic/vtkSlicerShapeLogic.cxx#L105): OnMRMLSceneNodeAdded runs for every Shape node added to the scene and ends with `shapeNode->SetShapeName(vtkMRMLMarkupsShapeNode::Sphere);` (line 130). SetShapeName also calls ForceSphereMeasurements(), which calls RemoveAllMeasurements() and rebuilds the measurement list. For a normal file load the JSON storage node reads shapeName afterwards and overwrites it, but any path that adds an already-configured node to a scene (scene snapshot restore/undo, copy-paste of a node, import into another scene) silently converts the user's Cone/Tube/Ellipsoid into a Sphere and discards its measurements. The reset is unconditional and not guarded by a 'default value' check like the Label logic uses for its label text.
  ```
    if (!node->IsA("vtkMRMLMarkupsShapeNode"))
    {
      return;
    }
    vtkMRMLMarkupsShapeNode * shapeNode = vtkMRMLMarkupsShapeNode::SafeDownCast(node);
  ```
  Suggestion: Only apply the default when the node still has its constructor value (e.g. `if (shapeNode->GetShapeName() == vtkMRMLMarkupsShapeNode::ShapeName_Last) { shapeNode->SetShapeName(vtkMRMLMarkupsShapeNode::Sphere); }`), mirroring the pattern used in vtkSlicerLabelLogic::OnMRMLSceneNodeAdded for the label text.
- **haiku** (minor, low confidence, quote verified) [`Shape/Logic/vtkSlicerShapeLogic.cxx:130`](https://github.com/chir-set/SlicerExtraMarkups/blob/f5c833befbd67d8e58f0103c1efffa594c66dc93/Shape/Logic/vtkSlicerShapeLogic.cxx#L130): OnMRMLSceneNodeAdded runs for every shape node added to the scene. If the storage node reads the shape type after this event, it is fine. If any load path assigns the shape type before this event, the type is silently reset to Sphere. I did not verify the event ordering, so this is a question rather than a confirmed bug.
  ```
  shapeNode->SetShapeName(vtkMRMLMarkupsShapeNode::Sphere);
  ```
  Suggestion: Confirm the load order with a round-trip test of each shape type, or set the default only for nodes without a stored shape.
- haiku on re-check: **rating concern**: Shape/Logic/vtkSlicerShapeLogic.cxx:130 `shapeNode->SetShapeName(vtkMRMLMarkupsShapeNode::Sphere);` runs unconditionally for every vtkMRMLMarkupsShapeNode passed to OnMRMLSceneNodeAdded (lines 105-130). Per vtkMRMLMarkupsShapeNode.cxx:241-254, SetShapeName calls ForceSphereMeasurements when the value changes. The reset is real. On a normal file load it is harmless: Shape/MRML/vtkMRMLMarkupsShapeJsonStorageNode.cxx:88-90 reads `shapeName` after the node is created and overwrites it. Haiku's ordering concern is also plausible but I did not confirm the event order. Deepseek's scene-restore/copy paste scenario is plausible but I did not trace it end to end. The unconditional reset of user-configured type is a real defect, but its reach is limited, so I rate it minor, not major.
- flash-lite on re-check: **rating concern**: Shape/Logic/vtkSlicerShapeLogic.cxx:130 unconditionally sets shapeNode to Sphere on OnMRMLSceneNodeAdded.
- deepseek on re-check: **real: yes, minor**: Shape/Logic/vtkSlicerShapeLogic.cxx:105-130: after the alternate-colour block the handler ends with an unconditional `shapeNode->SetShapeName(vtkMRMLMarkupsShapeNode::Sphere);` (line 130) for every vtkMRMLMarkupsShapeNode added to the scene. SetShapeName (Shape/MRML/vtkMRMLMarkupsShapeNode.cxx:241-255) calls ForceSphereMeasurements() -> RemoveAllMeasurements() (lines 745-752), so a node that already had a non-Sphere type at add time is converted to Sphere and its measurement list rebuilt. However the main load path is safe: the JSON storage node sets the type afterwards at Shape/MRML/vtkMRMLMarkupsShapeJsonStorageNode.cxx:88-91 (`shapeNode->SetShapeName(shapeNode->GetShapeNameFromString(...))`), and copy/import paths call CopyContent (vtkMRMLMarkupsShapeNode.cxx:1951 `vtkMRMLCopyEnumMacro(ShapeName);`) after the node is added. So the defect is real but latent — it only bites paths that configure a node before adding it to a scene; I could not verify a concrete user-facing path (scene snapshot/undo ordering not inspected). Severity minor, not major.

### D3. Tube helpers dereference SplineWorld without a null check
single; category soundness; raised by deepseek; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, medium confidence, quote verified) [`Shape/MRML/vtkMRMLMarkupsShapeNode.cxx:1055`](https://github.com/chir-set/SlicerExtraMarkups/blob/f5c833befbd67d8e58f0103c1efffa594c66dc93/Shape/MRML/vtkMRMLMarkupsShapeNode.cxx#L1055): SplineWorld is a raw pointer initialised to nullptr in the header and only assigned by the 3D representation (SetSplineWorld). GetNthControlPointSplineIntersection, SnapNthControlPointToTubeSurface (line 1094), ResliceToTubeCrossSection (line 1317) and GetTrimmedSplineWorld (line 1366) all use it without checking. Clicking the widget's Reslice button on a Tube shape (qMRMLMarkupsShapeWidget::onResliceButtonClicked -> ResliceToControlPoints -> SnapNthControlPointToTubeSurface) in a session where no 3D view has rendered the shape yet, or with the 3D view closed, dereferences a null pointer and crashes Slicer. Additionally, FindPoint can return -1 for an empty spline and the returned id is passed straight to GetPoint.
  ```
    double splineMiddlePoint[3] = { 0.0 };
    vtkIdType id = this->SplineWorld->FindPoint(middlePoint);
    // Closest point on spline to calculated middle point.
    // NB : if the spline is a ball of wool, result is not predictable.
    this->SplineWorld->GetPoint(id, splineMiddlePoint);
  ```
  Suggestion: Add `if (!this->SplineWorld || this->SplineWorld->GetNumberOfPoints() == 0) { vtkErrorMacro(...); return false; }` guards at the start of each Tube helper, and validate the id returned by FindPoint before calling GetPoint.
- haiku on re-check: **rating concern**: Shape/MRML/vtkMRMLMarkupsShapeNode.cxx:1056-1059 calls `this->SplineWorld->FindPoint(middlePoint)` and `GetPoint(id, ...)` with no null check. Line 1094 and 1095 (SnapNthControlPointToTubeSurface), 1317-1318 (ResliceToTubeCrossSection) and 1366 (GetTrimmedSplineWorld) do the same. SplineWorld is initialised to nullptr at line 375 and in the header (vtkMRMLMarkupsShapeNode.h:386). It is only set in Shape/VTKWidgets/vtkSlicerShapeRepresentation3D.cxx:747. The null dereference is therefore reachable when no 3D representation has populated the spline. Reslice on a Tube goes through ResliceToControlPoints (line 628-629), which calls SnapNthControlPointToTubeSurface. I did not verify the widget button path. The fault is a crash, not data exposure or destruction, so it is a soundness issue. I rate it major because a user-triggerable crash is serious, though the trigger is conditional.
- flash-lite on re-check: **rating blocking**: Shape/MRML/vtkMRMLMarkupsShapeNode.cxx:1056 dereferences this->SplineWorld without checking if it is nullptr.
- deepseek on re-check: **real: yes, major**: Shape/MRML/vtkMRMLMarkupsShapeNode.cxx:375 initialises `this->SplineWorld = nullptr;` and the pointer is only assigned by the 3D representation; the Tube helpers dereference it with no null check: line 1056 `vtkIdType id = this->SplineWorld->FindPoint(middlePoint);`, line 1094 `vtkIdType id = this->SplineWorld->FindPoint(splineMiddlePoint);`, line 1317, and line 1366 `vtkPoints * splinePoints = this->SplineWorld->GetPoints();`. GetNthControlPointSplineIntersection is reached from SnapNthControlPointToTubeSurface (line 1091), which the widget's reslice action calls. If no 3D representation has populated SplineWorld yet (3D view closed / shape never rendered in 3D), this is a null-pointer dereference and Slicer crashes. Real robustness defect with a plausible user path; a crash is serious but not a safety/data-exposure issue, so major.

### D4. Uninitialized variable read in its own initializer (Label logic)
single; category soundness; raised by haiku; outcome after cross-examination: **real, major (3 of 3)**
- **haiku** (major, high confidence, quote verified) [`Label/Logic/vtkSlicerLabelLogic.cxx:133`](https://github.com/chir-set/SlicerExtraMarkups/blob/f5c833befbd67d8e58f0103c1efffa594c66dc93/Label/Logic/vtkSlicerLabelLogic.cxx#L133): The array `colour` is read while it is being initialized, so the values are indeterminate. The subsequent SetColor call then receives garbage for the unselected colour, and the behavior is undefined. The intent is presumably the complement of selectedColour. Users see random or inconsistent arrow colours when UseAlternateColors is set.
  ```
  double colour[3] = { 1.0 - colour[0], 1.0 - colour[1], 1.0 - colour[2]};
  ```
  Suggestion: Compute the complement from selectedColour after it is set, for example: double colour[3] = { 1.0 - selectedColour[0], 1.0 - selectedColour[1], 1.0 - selectedColour[2]};
- haiku on re-check: **rating concern**: Label/Logic/vtkSlicerLabelLogic.cxx:133 is `double colour[3] = { 1.0 - colour[0], 1.0 - colour[1], 1.0 - colour[2]};`, identical in form to the Shape defect in D1. It reads the uninitialised array within its own initializer, so the unselected colour is indeterminate and passed to SetColor on line 135. The defect is real. Severity is as in D1: a visible soundness bug with undefined behaviour and no safety consequence, so major for soundness.
- flash-lite on re-check: **rating blocking**: Label/Logic/vtkSlicerLabelLogic.cxx:133 initializes colour array using colour[0] instead of selectedColour[0].
- deepseek on re-check: **real: yes, minor**: Label/Logic/vtkSlicerLabelLogic.cxx:131-135: `double selectedColour[3] = { 1.0, 0.5, 0.5};` / `this->GenerateUniqueColor(selectedColour, colourNodeID);` / line 133 `double colour[3] = { 1.0 - colour[0], 1.0 - colour[1], 1.0 - colour[2]};` / `labelNode->GetDisplayNode()->SetColor(colour);`. The array is read in its own initializer, so the unselected colour is indeterminate (UB) instead of the complement of selectedColour. Real bug, but the only effect is a wrong/random display colour when UseAlternateColors is set — cosmetic, no crash or data impact. Minor, not major.

### D5. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, concern, concern)**
Ratings: deepseek concern, flash-lite ok, haiku concern
- haiku on re-check: **rating concern**: Soundness ratings: deepseek concern, haiku concern, flash-lite ok. The confirmed findings support a concern rating. D1 and D4 are real undefined-behaviour colour bugs (Shape/Logic/vtkSlicerShapeLogic.cxx:126, Label/Logic/vtkSlicerLabelLogic.cxx:133). D3 is a real null-pointer path (Shape/MRML/vtkMRMLMarkupsShapeNode.cxx:1056-1059, 1094). D2 is a real reset of shape type (vtkSlicerShapeLogic.cxx:130). Under the rubric, major-level soundness findings map to concern. Flash-lite's ok does not account for these. Deepseek's and haiku's concern is the supported rating. I did not check ordinary soundness aspects beyond these items, such as observer cleanup and threading, so this rating covers only the checked code.
- flash-lite on re-check: **rating concern**: Soundness has multiple major logic bugs and null pointer dereferences.
- deepseek on re-check: **rating concern**: Soundness of the inspected code (Shape/Logic/vtkSlicerShapeLogic.cxx, Label/Logic/vtkSlicerLabelLogic.cxx, Shape/MRML/vtkMRMLMarkupsShapeNode.cxx, Shape/MRML/vtkMRMLMarkupsShapeJsonStorageNode.cxx) has three confirmed defects: two uninitialized-array reads producing garbage display colours (Shape logic:126, Label logic:133) and unchecked SplineWorld dereferences that can crash Slicer (Shape node:1056, 1094, 1317, 1366), plus an unconditional SetShapeName(Sphere) on node-added (Shape logic:130). None is a safety or data-loss issue, but the null-dereference crash and the latent shape-type reset mean the module does not behave robustly in all paths, so 'concern' rather than 'ok'. I did not inspect the 2D/3D representation classes, the widget logic or the CMake install rules in detail, so this rating covers only the files listed.


## Findings from some reviewers

### Arc area measurement divides by the angle instead of multiplying
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified, other lines) [`Shape/MRML/vtkMRMLMeasurementShape.cxx:129`](https://github.com/chir-set/SlicerExtraMarkups/blob/f5c833befbd67d8e58f0103c1efffa594c66dc93/Shape/MRML/vtkMRMLMeasurementShape.cxx#L129): The sector area of an arc is pi*r^2*(angle/360), not pi*r^2/angle, so the reported 'area' value is wrong for every arc. When the two circumferential control points coincide the angle is 0 and the division yields inf, which is then displayed as the measurement value.
  ```
    if (this->GetName() == std::string("area"))
    {
      measurement = (vtkMath::Pi() * radius * radius) / angle;
    }
  ```
  Suggestion: Use `measurement = vtkMath::Pi() * radius * radius * angle / 360.0;` and guard against angle == 0.

### No automated tests and no sample data
minor; utility; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`README.md:3`](https://github.com/chir-set/SlicerExtraMarkups/blob/f5c833befbd67d8e58f0103c1efffa594c66dc93/README.md#L3): Nothing in the repository tests save/reload of the custom JSON storage nodes or the parametric measurements. Regressions in the storage or measurement code would go unnoticed.
  ```
  This 3D Slicer extension adds a *Label* markups node that draws an arrow with a text label
  ```
  Suggestion: Add a small scripted test that creates each node type, saves and reloads it, and checks that the control points and shape name are preserved.

### No tests, no sample data, and tutorial videos hosted off-site
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`Shape/README.md:31`](https://github.com/chir-set/SlicerExtraMarkups/blob/f5c833befbd67d8e58f0103c1efffa594c66dc93/Shape/README.md#L31): The extension ships no automated tests and no sample scene, so the JSON round-trip and the measurement code (which contains the arc-area bug above) are unverified. The only tutorial material for the Tube workflow is a link to a third-party file-sharing service that may disappear. The modules also report categories() as "Testing.TestCases" and are hidden, which makes them harder to discover for a tier-3 utility.
  ```
  These helper [videos](https://disk.yandex.com/d/1lRilHh997rksw) illustrate different ways of placing control points to the best estimate of an arterial wall.
  ```
  Suggestion: Add a small sample .mrk.json scene and a basic test, and consider hosting the tutorial videos in the repository or on a stable location.

### User-facing modules are registered under Testing.TestCases
minor; utility; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`Label/qSlicerLabelModule.cxx:109`](https://github.com/chir-set/SlicerExtraMarkups/blob/f5c833befbd67d8e58f0103c1efffa594c66dc93/Label/qSlicerLabelModule.cxx#L109): Both modules declare the Testing.TestCases category. This places them in a testing area of the Slicer UI rather than a discoverable category, which hurts usability. The Shape module's qSlicerShapeModule.cxx has the same line.
  ```
  return QStringList() << "Testing.TestCases";
  ```
  Suggestion: Use a regular category such as 'Utilities' or 'Markups' for the module categories, consistent with the catalog's 'Utilities' category.

### VTKWidgets kits are built with SlicerMacroBuildModuleLogic
minor; packaging; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`Label/VTKWidgets/CMakeLists.txt:28`](https://github.com/chir-set/SlicerExtraMarkups/blob/f5c833befbd67d8e58f0103c1efffa594c66dc93/Label/VTKWidgets/CMakeLists.txt#L28): Both Label/VTKWidgets/CMakeLists.txt and Shape/VTKWidgets/CMakeLists.txt use SlicerMacroBuildModuleLogic for the VTKWidgets kit instead of SlicerMacroBuildModuleVTKWidgets. The two macros are close enough that the export header name still matches the includes, so this probably builds, but it is a copy-paste error that will diverge from Slicer's expectations if the macros change. The same files also list ${vtkSlicerMarkupsModuleVTKWidgets_INCLUDE_DIRS} twice.
  ```
  #-----------------------------------------------------------------------------
  SlicerMacroBuildModuleLogic(
    NAME ${KIT}
    EXPORT_DIRECTIVE ${${KIT}_EXPORT_DIRECTIVE}
    INCLUDE_DIRECTORIES ${${KIT}_INCLUDE_DIRECTORIES}
    SRCS ${${KIT}_SRCS}
  ```
  Suggestion: Replace SlicerMacroBuildModuleLogic with SlicerMacroBuildModuleVTKWidgets in both VTKWidgets CMakeLists.txt files and drop the duplicated include directory line.

### scm_revision is a moving branch reference
minor; packaging; raised by haiku; **quote not found in source**
- **haiku** (minor, medium confidence, quote file not found) [`ExtraMarkups.json:1`](https://github.com/chir-set/SlicerExtraMarkups/blob/f5c833befbd67d8e58f0103c1efffa594c66dc93/ExtraMarkups.json#L1): The index will build whatever is on main at build time. The reviewed commit is therefore not fixed. The policy permits branch references, so this is only a note on reproducibility.
  ```
  "scm_revision": "main",
  ```
  Suggestion: Pin scm_revision to a reviewed commit hash, or record the commit the reviewers examined.

### Two .ui files are committed but never built
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`Label/Widgets/CMakeLists.txt:22`](https://github.com/chir-set/SlicerExtraMarkups/blob/f5c833befbd67d8e58f0103c1efffa594c66dc93/Label/Widgets/CMakeLists.txt#L22): Label/Widgets/Resources/UI also contains qMRMLMarkupsLabelOptionsWidget.ui and Shape/Widgets/Resources/UI contains qMRMLMarkupsShapeOptionsWidget.ui, neither of which is referenced by any CMakeLists.txt. They are dead files rather than a build failure.
  ```
  set(${KIT}_UI_SRCS
    Resources/UI/qMRMLMarkupsLabelWidget.ui
    )
  ```
  Suggestion: Remove the unused .ui files or wire them up if they are intended to be used.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): minor issues
C++-only Slicer extension (two loadable modules, Label and Shape) with no Python, no network access, no downloads, no file I/O beyond Slicer's own JSON markups storage nodes, and no obfuscated or reviewer-directed content. Licensing is clear (CeCILL-B, BSD-style, plus BSD-3 headers in sources). Build files are conventional Slicer module CMake; the only oddity is that both VTKWidgets kits are built with SlicerMacroBuildModuleLogic (a copy-paste slip that still produces the expected library/export header). Soundness issues are ordinary bugs: a Shape node's shape type is forced to Sphere on every node-added event, and several Tube helpers dereference SplineWorld without a null check. No blocking safety, environment or licensing problems found.
Not checked: Shape/VTKWidgets/vtkSlicerShapeRepresentation2D.cxx and vtkSlicerShapeRepresentation3D.cxx (64 KB and 54 KB) were only searched for network/file/loop patterns, not read line by line; the geometry-generation code there was not audited for correctness.; The remaining lines of Shape/Widgets/qMRMLMarkupsShapeWidget.cxx (lines 652-end) and Shape/MRML/vtkMRMLMarkupsShapeNode.cxx (lines 330-400 and 1130-1200) were not read.; The .ui files (qMRMLMarkupsLabelWidget.ui, qMRMLMarkupsShapeWidget.ui) were listed but not read, so widget-level signal/slot wiring in the XML was not verified.; Binary files (PNG icons and screenshots) were not inspected.; The exact commit f5c833befbd67d8e58f0103c1efffa594c66dc93 could not be resolved or diffed against a previous reviewed baseline; the catalog entry pins scm_revision to the moving branch 'main'.; No build or runtime test was possible, so whether the VTKWidgets kits built with SlicerMacroBuildModuleLogic actually compile and link is unverified.
Questions for the author: Why does vtkSlicerShapeLogic::OnMRMLSceneNodeAdded unconditionally call SetShapeName(Sphere)? Does it not reset the shape type when a Shape node is restored from a scene snapshot or copied between scenes?; Is SplineWorld guaranteed to be non-null when the Reslice button or SnapNthControlPointToTubeSurface is used without an open 3D view?; Is the Arc 'area' measurement intended to be a sector area? The current formula divides by the angle.

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
The ExtraMarkups extension is a well-crafted C++ loadable module for 3D Slicer that adds custom 'Label' and 'Shape' markups nodes, representations, and GUI widgets. Inspection of the source code, build configuration, and license shows no security issues, packaging flaws, or environment side-effects. The license (CeCILL-B) permits free distribution.

🟢 Recommend merge
Not checked: Remaining C++ implementation files for Shape module (such as vtkMRMLMarkupsShapeNode.cxx and qMRMLMarkupsShapeWidget.cxx) which were not fetched in full text, though headers and build files were inspected.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
I read the CMake files, the catalog entry, the license, the README files, and most of the Label and Shape module, logic, MRML, widget and storage C++ sources. I found no network access, no runtime package installation, no shared-environment changes, and no data exfiltration. The main defect is an uninitialized-variable read in both logic classes (`colour` is used in its own initializer), which is undefined behavior that makes the unselected colour garbage. Other items are minor: a moving `main` revision, a user-facing module placed in the Testing category, and no tests. The CeCILL-B license permits distribution. I could not build or run the extension, and I did not read the Shape representation sources or the .ui and icon resources.
Not checked: Shape/MRML/vtkMRMLMarkupsShapeNode.cxx, Shape/Widgets/qMRMLMarkupsShapeWidget.cxx, Shape/MRML/vtkMRMLMarkupsShapeJsonStorageNode.cxx and the Shape and Label VTKWidgets representation .cxx files were listed but not read, so I have not reviewed their logic.; The .ui files and the qrc resource files were not read. I could not confirm that every file referenced by CMake exists or is installed.; I did not resolve the scm_url or the main revision, and I did not build or load the extension in Slicer.; No CI build, test, or validation report was available to me.
Questions for the author: Is the colour complement intended to be the inverse of selectedColour? The current expression reads uninitialized values.; Why are modules in the Testing.TestCases category rather than a user-facing category?; Does a scene load of a saved Shape node preserve its shape type, given that OnMRMLSceneNodeAdded sets Sphere?

