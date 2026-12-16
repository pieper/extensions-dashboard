# AI review: GyroGuide

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/lpfang/GyroGuide.git at commit `14766ab3b012c28f5ef0657395256e15b9304073`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2026-12-16T03:39:10Z; cost $0.06

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | ok | minor |
| environment | ok | ok | ok |
| packaging | minor | ok | minor |
| license | blocking | minor | blocking |
| soundness | concern | ok | concern |
| utility | concern | ok | concern |
| **overall** | needs fixes | minor issues | needs fixes |

## What each reviewer says the extension does

- **deepseek**: GyroGuide is an IGT (image-guided therapy) scripted module for 3D Slicer that lets a surgeon pick five registration fiducials, a target point and an entry point, then computes the puncture depth and the angles between the puncture path and three reference planes, visualises the planes/path as model nodes, and optionally sends the resulting transform to an external gyroscope-based navigation probe over OpenIGTLink.
- **flash-lite**: GyroGuide is a 3D Slicer scripted module for calculating puncture trajectory angles and depths from fiducial points and transmitting the navigation information via OpenIGTLink.
- **haiku**: GyroGuide is a scripted 3D Slicer module that computes a puncture path from five fiducial registration markers (two perpendicular planes), a target point and an entry point. It reports the path's angles to the planes and its depth, draws the planes and path as models, and can send a transform over OpenIGTLink to a tracked device. It is aimed at IGT and neurosurgical navigation researchers.

## Disagreements (start here)

### D1. No license file or license terms anywhere in the repository
partial; category license; raised by deepseek, haiku; outcome after cross-examination: **real, blocking (3 of 3)**
- **deepseek** (blocking, high confidence, quote verified) [`README.md:1`](https://github.com/lpfang/GyroGuide/blob/14766ab3b012c28f5ef0657395256e15b9304073/README.md#L1): The repository contains only CMakeLists.txt, README.md, two PNGs and GyroGuide.py. There is no LICENSE/COPYING file, no license header in any source file, and no license statement in the README or in the catalog entry. Without distribution terms the extension cannot be redistributed through the Extensions Index (admission requirement 2). The README is the entire documentation and says nothing about terms.
  ```
  GyroGuide
  =========
  
  An python extension of 3D Slicer which helps surgeons determine the puncture trajectory.
  ```
  Suggestion: Add a LICENSE file (any OSI-approved license, e.g. BSD-3-Clause or MIT) at the repository root and reference it from README.md and the catalog entry.
- **haiku** (blocking, high confidence, quote verified) [`README.md:1`](https://github.com/lpfang/GyroGuide/blob/14766ab3b012c28f5ef0657395256e15b9304073/README.md#L1): The repository has no LICENSE file and no license statement in the README, CMake, or Python sources. Without stated terms, redistribution of the extension through the Slicer catalog is not clearly permitted.
  ```
  GyroGuide
  =========
  
  An python extension of 3D Slicer which helps surgeons determine the puncture trajectory.
  ```
  Suggestion: Add a LICENSE file (any open-source license is acceptable) and state the license in the README and in the module header.
- haiku on re-check: **rating blocking**: A repository-wide listing (list_files, depth 3) shows only CMakeLists.txt, README.md, GyroGuide.png, GyroGuide/CMakeLists.txt, GyroGuide/GyroGuide.py, an icon, and a Testing file. There is no LICENSE/COPYING file. A search for 'license|LICENSE|COPYING' returns no license text in any source file. README.md:1-4 is only the title and one sentence ('An python extension of 3D Slicer which helps surgeons determine the puncture trajectory.'). Admission requirement 2 treats missing distribution terms as blocking. The deepseek and haiku quotes are accurate.
- flash-lite on re-check: **rating blocking**: README.md has no license info and no LICENSE file exists in the repository. Checked via list_files and read_file.
- deepseek on re-check: **rating blocking**: Directory listing of the repository root shows only CMakeLists.txt, README.md, GyroGuide.png, GyroGuide/CMakeLists.txt, GyroGuide/GyroGuide.py, GyroGuide/Resources/Icons/GyroGuide.png and two Testing CMakeLists.txt files — no LICENSE/COPYING file. README.md:1-4 is the whole README and contains no terms: 'GyroGuide / ========= / An python extension of 3D Slicer which helps surgeons determine the puncture trajectory.' GyroGuide.py:1-3 has no license header ('from __main__ import vtk, qt, ctk, slicer' / 'import numpy, time'), and CMakeLists.txt:1-21 only sets homepage/category/contributors/description/icon URLs, no license. Missing distribution terms block admission requirement 2.

### D2. Angles in degrees are passed to numpy.cos/sin, which expect radians
single; category soundness; raised by deepseek; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`GyroGuide/GyroGuide.py:467`](https://github.com/lpfang/GyroGuide/blob/14766ab3b012c28f5ef0657395256e15b9304073/GyroGuide/GyroGuide.py#L467): `angleRed/angleGreen/angleBlue` are computed in degrees (`... / numpy.pi * 180.0`), but onSendButtonClicked feeds them straight into `numpy.cos`/`numpy.sin`, which take radians. The 4x4 matrix transmitted to the gyroscope device therefore encodes a completely wrong orientation (e.g. 30 degrees is treated as 30 rad). Since the whole purpose of the module is to send the trajectory to the navigation probe, the device receives incorrect guidance data.
  ```
          theta = self.result.angleRed
  
          omega = self.result.angleGreen
  
          phi = self.result.angleBlue
  
  ```
  Suggestion: Convert to radians (numpy.deg2rad) before the trigonometric calls, or keep the calculator's angles in radians and convert only for display.
- haiku on re-check: **rating concern**: GyroGuide/GyroGuide.py:647-651 computes angles in degrees: `angleRed = round(numpy.arcsin(sinAngleRed) / numpy.pi * 180.0, 1)`. GyroGuide/GyroGuide.py:467-493 then passes these values directly to numpy.cos/numpy.sin (e.g. `e1 = numpy.cos(phi)*numpy.cos(omega)`, `e9 = numpy.sin(omega)`) with no degree-to-radian conversion. The matrix sent through the IGTL connector (lines 505-509) is therefore wrong. This is a real correctness bug in guidance data sent to a navigation device, so I rate it major, not a safety block. It is a soundness defect.
- flash-lite on re-check: **rating concern**: GyroGuide/GyroGuide.py lines 467-477 computes angles in degrees and passes them directly to numpy.cos/sin.
- deepseek on re-check: **real: yes, major**: GyroGuide.py:647-651 computes the angles in degrees: 'angleRed = round(numpy.arcsin(sinAngleRed) / numpy.pi * 180.0, 1)'. GyroGuide.py:467-473 then feeds them directly into radian-expecting trig: 'theta = self.result.angleRed' ... 'e1 = numpy.cos(phi)*numpy.cos(omega)'. The 4x4 matrix built at line 505 ('matrix.DeepCopy((e1,e2,e3,e4,...))') and sent over OpenIGTLink therefore encodes a wrong orientation (e.g. 30 deg treated as 30 rad). Real correctness bug on the module's main output path; a soundness defect, not a safety/security one.

### D3. Missing license file
single; category license; raised by flash-lite; outcome after cross-examination: **real, blocking (3 of 3)**
- **flash-lite** (major, high confidence, quote no quote) no file cited: The repository does not contain any LICENSE file or licensing terms specifying how the extension may be used or distributed.
  Suggestion: Add a standard open-source license file (e.g., MIT, Apache 2.0) to the repository.
- haiku on re-check: **rating blocking**: This duplicates D1. The repository has no LICENSE file and no license terms anywhere (list_files and search results). Under admission requirement 2, missing terms block approval, so the severity should match D1 (blocking), not major. The flash-lite reviewer cited no file, which is consistent with the absence.
- flash-lite on re-check: **rating blocking**: No LICENSE file exists in the repository.
- deepseek on re-check: **rating blocking**: Same evidence as D1: no LICENSE/COPYING file anywhere in the tree (root listing shows only CMakeLists.txt, README.md, PNGs and GyroGuide.py plus CMake files), README.md:1-4 has no terms, and no license header in GyroGuide.py:1-3 or CMakeLists.txt:1-21. Absence of distribution permission is a blocking admission issue, so flash-lite's 'major' understates it.

### D4. No documentation, tutorial, sample data or clinical-use disclaimer for a surgical navigation tool
single; category utility; raised by deepseek; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`README.md:1`](https://github.com/lpfang/GyroGuide/blob/14766ab3b012c28f5ef0657395256e15b9304073/README.md#L1): The README is two lines and the only usage guidance is the module helpText. There is no tutorial, no sample fiducial data, no description of the required five-marker geometry beyond one sentence, and no statement of validation or of the intended non-clinical/research status. The module computes puncture depth and angles and transmits them to a navigation probe during surgery, so the absence of any disclaimer or validation information is a meaningful omission for users.
  ```
  GyroGuide
  =========
  
  An python extension of 3D Slicer which helps surgeons determine the puncture trajectory.
  ```
  Suggestion: Expand the README with usage steps, a sample dataset, the marker geometry convention, and an explicit statement that the tool is for research use and has not been clinically validated.
- haiku on re-check: **rating minor**: README.md:1-4 is a title plus one sentence. GyroGuide/GyroGuide.py:23 has a parent.helpText that describes the workflow (five markers, target, entry, Calculate). There is no tutorial, no sample data, and no clinical-use or research-only disclaimer, though the module sends data to a surgical probe. Documentation completeness is non-blocking under the policy, so this is a minor utility point. The 'no disclaimer' part is a fair concern for a surgical tool, but it does not rise to major.
- flash-lite on re-check: **rating minor**: README.md only has two lines and lacks tutorial/disclaimer, though standard for simple extensions.
- deepseek on re-check: **real: yes, major**: README.md:1-4 is the entire README ('An python extension of 3D Slicer which helps surgeons determine the puncture trajectory.'). The only usage guidance is parent.helpText at GyroGuide.py:23 ('First, it is required to select five fiducial points to define two mutually-perpendicular planes...'), which does not specify the required marker ordering that the code assumes (GyroGuide.py:611-621 uses position[0][0..4]). There is no tutorial, no sample data, no validation statement and no clinical/research-use disclaimer, and GyroGuide/Testing/Python/CMakeLists.txt:2 has the test registration commented out ('#slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)'). Real omission; per the index policy documentation completeness is non-blocking, but for a surgical navigation tool the missing disclaimer/validation is a meaningful utility gap.

### D5. Python 2-only code: `xrange` raises NameError in current Slicer
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`GyroGuide/GyroGuide.py:547`](https://github.com/lpfang/GyroGuide/blob/14766ab3b012c28f5ef0657395256e15b9304073/GyroGuide/GyroGuide.py#L547): Slicer 5 ships Python 3, where `xrange` does not exist. The three `xrange` loops are on the code path executed by the Calculate button (PuncturePlannerCalculator.__init__), so pressing Calculate on any fiducial node raises NameError and the module produces no result. The module also uses the legacy `from __main__ import vtk, qt, ctk, slicer` template and the deprecated `GetNumberOfFiducials`/`GetNthFiducialPosition` API, which is consistent with code that has not been updated since Slicer 4.
  ```
                  self.p = numpy.zeros((self.n,3))
  
                  for j in xrange(self.n):
  ```
  Suggestion: Replace `xrange` with `range`, migrate to the ScriptedLoadableModule template, and use `GetNumberOfControlPoints`/`GetNthControlPointPosition`.
- **haiku** (major, high confidence, quote verified) [`GyroGuide/GyroGuide.py:549`](https://github.com/lpfang/GyroGuide/blob/14766ab3b012c28f5ef0657395256e15b9304073/GyroGuide/GyroGuide.py#L549): `xrange` is undefined in Python 3, so when the Markers or Target/Entry node is an annotation hierarchy or a markups fiducial node, Calculate raises NameError. This is the normal path in current Slicer, so the 'Calculate' button fails for users. The same problem appears at line 577 (`for j in xrange(n):`).
  ```
  for j in xrange(self.n):
  ```
  Suggestion: Replace `xrange` with `range` at lines 549 and 577. Also check that `from __main__ import vtk, qt, ctk, slicer` still works on the targeted Slicer version, or import these explicitly.
- haiku on re-check: **rating concern**: xrange is used at GyroGuide/GyroGuide.py:549 (`for j in xrange(self.n):`), :577 (`for j in xrange(n):`) and :601 (`for j in xrange(n):`), and is not defined anywhere in the file. Slicer 5 runs Python 3, so these raise NameError. The path at :577 is the normal one for a vtkMRMLMarkupsFiducialNode, which is what current Slicer uses. Calculate (PuncturePlannerCalculator, called at :367) therefore fails for typical inputs. This breaks the core function, which makes it a major soundness defect, not a safety or loading block.
- flash-lite on re-check: **rating blocking**: GyroGuide/GyroGuide.py lines 549, 577, 601 use xrange which is undefined in Python 3.
- deepseek on re-check: **real: yes, major**: GyroGuide.py:549 'for j in xrange(self.n):', GyroGuide.py:577 'for j in xrange(n):' and GyroGuide.py:601 'for j in xrange(n):' — xrange does not exist in Python 3, which Slicer 5 ships. All three are inside PuncturePlannerCalculator.__init__ (GyroGuide.py:519-605), which is constructed by onCalculateButtonClicked at GyroGuide.py:367 ('result = PuncturePlannerCalculator(markersFiducialsNode, targetFiducialNode, entryFiducialNode)'), so pressing Calculate raises NameError and no result is produced. The code also uses the legacy template (GyroGuide.py:1 'from __main__ import vtk, qt, ctk, slicer') and deprecated APIs (GyroGuide.py:563 'GetNumberOfFiducials()', GyroGuide.py:581 'GetNthFiducialPosition(j, coord)'). Real and major: the module's core function is broken in current Slicer.

### D6. Removes user model nodes by name prefix, not only the ones the module created
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`GyroGuide/GyroGuide.py:715`](https://github.com/lpfang/GyroGuide/blob/14766ab3b012c28f5ef0657395256e15b9304073/GyroGuide/GyroGuide.py#L715): Before creating its own planes/lines, PlaneLineModel deletes every vtkMRMLModelNode whose name starts with 'Plane', 'Puncture', 'Project' or 'Line'. These are generic prefixes: any model a user (or another module) named 'Line', 'Plane-1', 'Projection', etc. is silently removed from the scene with no confirmation and no undo. The module does not track the IDs of the nodes it created, so it cannot distinguish its own outputs from the user's data.
  ```
          for i in range(len(model)):
  
              if modelName[i][0:5] == 'Plane' or modelName[i][0:8] == 'Puncture' or modelName[i][0:7] == 'Project' or modelName[i][0:4] == 'Line':
  
                  scene.RemoveNode(model[i])
  ```
  Suggestion: Record the IDs of the nodes the module creates (e.g. in a dedicated subject hierarchy folder or a stored ID list) and remove only those.
- **haiku** (minor, high confidence, quote verified) [`GyroGuide/GyroGuide.py:717`](https://github.com/lpfang/GyroGuide/blob/14766ab3b012c28f5ef0657395256e15b9304073/GyroGuide/GyroGuide.py#L717): Every model node in the scene whose name begins with 'Plane', 'Puncture', 'Project' or 'Line' is removed, including models the user created or loaded. The deletion is by name prefix only, with no record of which nodes the module created. This can silently remove user data.
  ```
  if modelName[i][0:5] == 'Plane' or modelName[i][0:8] == 'Puncture' or modelName[i][0:7] == 'Project' or modelName[i][0:4] == 'Line':
  
                    scene.RemoveNode(model[i])
  ```
  Suggestion: Track the module's own model node IDs in a parameter node and remove only those, or use a distinctive prefix or attribute.
- haiku on re-check: **real: yes, major**: GyroGuide/GyroGuide.py:715-719: `if modelName[i][0:5] == 'Plane' or modelName[i][0:8] == 'Puncture' or modelName[i][0:7] == 'Project' or modelName[i][0:4] == 'Line': scene.RemoveNode(model[i])`. This removes every model node in the scene whose name starts with these generic prefixes, with no confirmation and no record of which nodes the module created. User-created or loaded models can be lost unsaved. It is not a blocking exfiltration or malware issue, and the damage is limited to in-scene nodes. It is still a real user-data deletion defect, so I rate it major rather than minor.
- flash-lite on re-check: **rating concern**: GyroGuide/GyroGuide.py lines 715-719 deletes model nodes by generic name prefix ('Plane', 'Puncture', 'Project', 'Line').
- deepseek on re-check: **rating concern**: GyroGuide.py:715-719: 'if modelName[i][0:5] == 'Plane' or modelName[i][0:8] == 'Puncture' or modelName[i][0:7] == 'Project' or modelName[i][0:4] == 'Line':' then 'scene.RemoveNode(model[i])'. The prefixes are generic and the module keeps no record of the nodes it created (it names its own outputs 'Plane-Red', 'Puncture-Path', 'Project-Target-Point-...' and plain 'Line' at GyroGuide.py:725-785), so any user or other-module model node named e.g. 'Line' or 'Plane-1' is silently removed from the scene on every Calculate click. Real. I rate it major rather than blocking: it removes scene nodes, not files on disk, and the module's own outputs are among the targets; but it is unannounced destruction of data the module did not create, so safety is 'concern'.

### D7. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: minor (minor, minor, concern)**
Ratings: deepseek concern, flash-lite ok, haiku minor
- haiku on re-check: **rating minor**: I checked the network and data flows. The only outbound path is the user-configured IGTL connector (GyroGuide/GyroGuide.py:427-433, hostname and port from user input, sending the transform on lines 463-509). No telemetry, no image upload, no credentials, no dynamic code execution, and no startup installs were found. The safety concerns that remain are the name-based model deletion (D6) and the wrong-angle transmission (D2). Both are soundness and correctness defects with real but bounded impact, so I rate safety minor, not concern or ok. If D6 is counted as a safety finding at major severity, the criterion would become concern, so this rating is a judgment call.
- flash-lite on re-check: **rating minor**: Safety rating accounts for the generic model deletion.
- deepseek on re-check: **rating concern**: No malicious or concealed behavior found: no downloads, no eval/exec/pickle, no telemetry. The only network use is a user-initiated OpenIGTLink client to a host/port the user types in (GyroGuide.py:271-275 defaults 'localhost'/'18944', GyroGuide.py:431 'connectorNode.SetTypeClient(hostname, port)'), which is the advertised function. The safety concern comes from D6 (GyroGuide.py:715-719 removing user model nodes by generic name prefix) plus the module overwriting any existing 'Result-Data' transform node (GyroGuide.py:449-459). Hence 'concern', not 'ok' and not 'blocking'.

### D8. Rating of license
rating dispute; category license; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: blocking (blocking, blocking, blocking)**
Ratings: deepseek blocking, flash-lite minor, haiku blocking
- haiku on re-check: **rating blocking**: This follows D1. No LICENSE, COPYING or license header exists in the repository (list_files and search), and the README (README.md:1-4) states no terms. Admission requirement 2 requires distribution terms, so the license criterion is blocking until a license is added.
- flash-lite on re-check: **rating blocking**: Missing license file and terms blocks distribution.
- deepseek on re-check: **rating blocking**: Verified absence of any license file or terms (root listing; README.md:1-4; GyroGuide.py:1-3; CMakeLists.txt:1-21). Under admission requirement 2, missing terms block approval, so license is 'blocking'; flash-lite's 'minor' is too lenient.

### D9. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, blocking, concern)**
Ratings: deepseek concern, flash-lite ok, haiku concern
- haiku on re-check: **rating concern**: Soundness has real defects: xrange NameError on the Calculate path (GyroGuide/GyroGuide.py:549, 577, 601), degree/radian mismatch sent to the device (:467-493 with :647-651), and the name-prefix deletion of scene nodes (:715-719). These are major soundness issues, so the criterion is concern. None of them is a load-breaking or exfiltration blocker.
- flash-lite on re-check: **rating blocking**: Soundness affected by Python 3 compatibility breakage (xrange) and angle unit mismatch.
- deepseek on re-check: **rating concern**: Multiple verified defects on the main path: xrange NameError in Python 3 (GyroGuide.py:549, 577, 601) reached from the Calculate button (GyroGuide.py:367); degrees fed to numpy.cos/sin (GyroGuide.py:467-473 vs 647-651); two blocking time.sleep(1) calls on the GUI thread (GyroGuide.py:503, 507); no error handling if a fiducial node has fewer than 5 markers (GyroGuide.py:611-621 indexes position[0][3]/[4] directly); no ScriptedLoadableModule structure and no parameter node; tests commented out (GyroGuide/Testing/Python/CMakeLists.txt:2). Soundness is 'concern'.

### D10. Rating of utility
rating dispute; category utility; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: minor (minor, minor, concern)**
Ratings: deepseek concern, flash-lite ok, haiku concern
- haiku on re-check: **rating minor**: The README is four lines (README.md:1-4). There is no tutorial or sample data, and the only test file is a placeholder under GyroGuide/Testing (not checked in detail). The module's helpText is present (GyroGuide/GyroGuide.py:23). The gaps are documentation, sample data and a clinical-use disclaimer. The policy treats documentation as non-blocking, so utility is minor. The 'concern' ratings from deepseek and haiku are too strong for documentation gaps alone, though the missing disclaimer for a surgical probe is worth noting.
- flash-lite on re-check: **rating minor**: Utility is limited by sparse documentation and lack of sample data.
- deepseek on re-check: **rating concern**: README.md:1-4 is two lines; the only guidance is helpText (GyroGuide.py:23); no tutorial, sample data, validation or clinical-use disclaimer; no working tests (GyroGuide/Testing/Python/CMakeLists.txt:2 commented out); the module does not work on current Slicer (xrange). Utility is 'concern' — the purpose is clear and it overlaps with existing Slicer IGT/OpenIGTLink tooling, but a user cannot follow it end-to-end and there is no statement of validation for a surgical navigation aid.


## Findings from some reviewers

### A Python unittest is registered but no test class exists
minor; packaging; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`GyroGuide/CMakeLists.txt:23`](https://github.com/lpfang/GyroGuide/blob/14766ab3b012c28f5ef0657395256e15b9304073/GyroGuide/CMakeLists.txt#L23): GyroGuide/CMakeLists.txt registers `slicer_add_python_unittest(SCRIPT GyroGuide.py)`, but GyroGuide.py contains no unittest.TestCase subclass and no `if __name__ == "__main__"` test block, and GyroGuide/Testing/Python/CMakeLists.txt is entirely commented out. The registered ctest therefore runs zero tests and gives a false impression of test coverage.
  ```
    # Register the unittest subclass in the main script as a ctest.
    # Note that the test will also be available at runtime.
    slicer_add_python_unittest(SCRIPT ${MODULE_NAME}.py)
  ```
  Suggestion: Add a real unittest class (or a Testing/Python/GyroGuideModuleTest.py) that exercises the angle/distance calculation, or remove the registration.

### Blocking sleeps on the GUI thread and connector node duplication in Send
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`GyroGuide/GyroGuide.py:405`](https://github.com/lpfang/GyroGuide/blob/14766ab3b012c28f5ef0657395256e15b9304073/GyroGuide/GyroGuide.py#L405): When some connector nodes exist and none is named 'Send-Data', the else branch creates a new connector on each iteration, so several connectors accumulate in the scene. Separately, `time.sleep(1)` at lines 503 and 507 freezes the GUI for two seconds on each Send.
  ```
  if slicer.mrmlScene.GetNthNodeByClass(i, 'vtkMRMLIGTLConnectorNode').GetName() == 'Send-Data':
  
                        connectorNode = slicer.mrmlScene.GetNthNodeByClass(i, 'vtkMRMLIGTLConnectorNode')
  
                    else:
  
  ```
  Suggestion: Look up or create a single 'Send-Data' connector, and replace the sleeps with a non-blocking update or a single pass.

### Bundled icon resource is not installed by CMake and is unused
minor; packaging; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`GyroGuide/CMakeLists.txt:9`](https://github.com/lpfang/GyroGuide/blob/14766ab3b012c28f5ef0657395256e15b9304073/GyroGuide/CMakeLists.txt#L9): GyroGuide/Resources/Icons/GyroGuide.png is committed but MODULE_PYTHON_RESOURCES is empty, so the file is never installed into the extension package. The module also never references it (no iconPath), so this does not break loading, but the committed file is dead weight and would be missing if the code later tried to use it.
  ```
  set(MODULE_PYTHON_RESOURCES
    )
  ```
  Suggestion: Either list the icon in MODULE_PYTHON_RESOURCES and reference it from the widget, or remove the unused file.

### Calculation assumes five markers and has no input validation
minor; soundness; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`GyroGuide/GyroGuide.py:611`](https://github.com/lpfang/GyroGuide/blob/14766ab3b012c28f5ef0657395256e15b9304073/GyroGuide/GyroGuide.py#L611): The code indexes the markers as if at least five points exist, and returns early with an incomplete object when a list is empty (lines 543-545, 567-569, 593-595). Fewer markers or empty lists raise an uncaught IndexError or AttributeError in the GUI slot, with no message to the user.
  ```
  vector1 = self.position[0][0] - self.position[0][1] #a vector in the plane red
          vector2 = self.position[0][0] - self.position[0][2] #a vector in the plane red
          normalRed = numpy.cross(vector1,vector2)
  ```
  Suggestion: Validate the number of markers, targets and entries before computing, and show a status message instead of failing.

### Catalog entry tracks moving branch 'master'
minor; packaging; raised by haiku; **quote not found in source**
- **haiku** (minor, high confidence, quote file not found) [`GyroGuide.json:1`](https://github.com/lpfang/GyroGuide/blob/14766ab3b012c28f5ef0657395256e15b9304073/GyroGuide.json#L1): The entry does not pin a commit, so the code the index builds can change without a review. The review input names a specific commit, 14766ab3b012c28f5ef0657395256e15b9304073, which does not match the entry.
  ```
  "scm_revision": "master",
  ```
  Suggestion: Pin scm_revision to the reviewed commit hash.

### No clinical-use disclaimer, documentation, or tests
minor; utility; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`GyroGuide/Testing/Python/CMakeLists.txt:2`](https://github.com/lpfang/GyroGuide/blob/14766ab3b012c28f5ef0657395256e15b9304073/GyroGuide/Testing/Python/CMakeLists.txt#L2): The only test registration is commented out, so there are no automated tests for the angle and distance math. The module is described as helping surgeons with puncture trajectories, but no disclaimer says it is not validated for clinical use. The README is one sentence long.
  ```
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Add a test case with known geometry, a research-use disclaimer, and usage documentation with sample data.

### Two one-second sleeps block the GUI thread during Send
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`GyroGuide/GyroGuide.py:503`](https://github.com/lpfang/GyroGuide/blob/14766ab3b012c28f5ef0657395256e15b9304073/GyroGuide/GyroGuide.py#L503): onSendButtonClicked calls `time.sleep(1)` twice on the main Qt thread, freezing the Slicer UI for two seconds on every send. The sleeps appear to be a workaround for the asynchronous OpenIGTLink connection rather than a proper wait for the connection state.
  ```
          time.sleep(1)
  
          matrix.DeepCopy((e1,e2,e3,e4,e5,e6,e7,e8,e9,e10,e11,e12,0,0,0,1))
  
          time.sleep(1)
  
  ```
  Suggestion: Wait for the connector's Connected event (or poll its state with a QTimer) instead of sleeping on the GUI thread.

### Uncaught exceptions and no user-visible error reporting
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`GyroGuide/GyroGuide.py:427`](https://github.com/lpfang/GyroGuide/blob/14766ab3b012c28f5ef0657395256e15b9304073/GyroGuide/GyroGuide.py#L427): `int(self.portLineEdit.text)` raises ValueError on non-numeric input; `self.position[0][3]`/`[4]` raise IndexError if fewer than five markers are selected; and PuncturePlannerCalculator returns early (leaving `self.position` partially filled) when a node has zero fiducials, which then fails later with IndexError/AttributeError. None of these are caught or shown to the user, and the return value of `connectorNode.Start()` is stored in an unused `checker` variable, so a failed connection is silently ignored.
  ```
          hostname = self.hostnameLineEdit.text
  
          port = int(self.portLineEdit.text)
  
          connectorNode.SetTypeClient(hostname, port)
  
  ```
  Suggestion: Validate the port and the number of fiducial points, check the Start() result, and report failures with slicer.util.errorDisplay.

### OpenIGTLink client connection is user-initiated and destination is user-entered
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`GyroGuide/GyroGuide.py:295`](https://github.com/lpfang/GyroGuide/blob/14766ab3b012c28f5ef0657395256e15b9304073/GyroGuide/GyroGuide.py#L295): The only network activity is the Send button, which opens an OpenIGTLink client connection to the hostname/port typed by the user (default localhost:18944) and sends a single linear transform containing the computed angles and distance. No images, patient identifiers or telemetry are transmitted, and nothing is sent without the user pressing Send. This matches the module's advertised function and is not a finding beyond noting it.
  ```
          sendButton.toolTip = "Send the calculated parameters to external device which supports OpenIGTLink protocol"
  ```
  Suggestion: Consider documenting the default port and the fact that the connection is a plaintext OpenIGTLink client in the module help text.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
GyroGuide is a legacy Slicer 3/4-style scripted module that computes puncture depth/angles from five fiducials and sends a transform over OpenIGTLink. No malicious behaviour, no downloads, no environment changes. However: there is no license file or terms anywhere (blocking for distribution); the code is Python 2-only (`xrange`) and will fail on Calculate in current Slicer; the angles are in degrees but are fed to numpy.cos/sin as radians, so the transform sent to the navigation device is wrong; and the module deletes any model node whose name starts with 'Plane', 'Puncture', 'Project' or 'Line', including user-created ones. Documentation, tests and a clinical disclaimer are absent. 🔴 Do not merge yet: missing license terms.
Not checked: The Extensions Index catalog entry itself (schemas/ directory, build_dependencies vs EXTENSION_DEPENDS consistency, whether schema v1.0.1 is supported) is not present in the files I was given, so I could not validate the entry against the index repository.; I could not verify that commit 14766ab3b012c28f5ef0657395256e15b9304073 exists or that the catalog's scm_revision 'master' resolves to it; the file listing I received is the only source I had.; I could not check whether vtkMRMLMarkupsFiducialNode still exposes GetNumberOfFiducials/GetNthFiducialPosition in the targeted Slicer version, or whether the legacy `from __main__ import vtk, qt, ctk, slicer` import still works there.; No build or test run was possible, so I could not confirm the extension compiles or loads.
Questions for the author: What license do you intend to distribute GyroGuide under? A LICENSE file at the repository root is required before the extension can be offered through the Extensions Index.; Has the module been tested on Slicer 5 (Python 3)? The `xrange` calls and the deprecated fiducial API suggest it was last run on Slicer 4.; Are the angles passed to numpy.cos/sin in onSendButtonClicked intended to be degrees or radians? As written, degrees are used as radians, so the transform sent to the device is wrong.; Is the name-prefix deletion of model nodes ('Plane', 'Puncture', 'Project', 'Line') intended to also remove models the user created outside this module?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): minor issues
GyroGuide is a clean 3D Slicer scripted module extension for calculating puncture trajectory angles and depths and transmitting them via OpenIGTLink. The code follows standard Slicer conventions and presents no safety, environment, or soundness concerns. However, the repository lacks a license file, which should be added. The catalog entry and packaging are correct.
Not checked: Execution of tests in Slicer runtime environment (not possible without Slicer installation)

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I found no malicious or concealed behavior, no package installation, and no startup side effects. The main problems are a missing license file, which blocks distribution, and Python 2 code (`xrange`) on the main calculation path, which likely raises NameError under Slicer's Python 3. The module also deletes existing scene models by name prefix and has no tests, documentation beyond helpText, or clinical-use disclaimer. Packaging is simple and correct, but the entry tracks the moving branch `master`. Overall the submission needs fixes before it can be accepted.
Not checked: I could not fetch the source repository or verify commit 14766ab3b012c28f5ef0657395256e15b9304073. Review was limited to the files shown in the submission.; I could not run the module or confirm the Python version and `from __main__` import behavior in the target Slicer release.; I could not check the OpenIGTLink connector behavior or the referenced external icon and screenshot URLs.; I did not check the CI or build reports.
Questions for the author: Which license applies to GyroGuide, and will you add a LICENSE file?; Has the Calculate path been tested under Slicer 5 (Python 3), given the `xrange` calls?; Is the module intended for research use only? If so, please add a disclaimer.

