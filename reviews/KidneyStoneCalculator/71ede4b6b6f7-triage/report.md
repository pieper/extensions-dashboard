# AI review: KidneyStoneCalculator

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/fredericpanthier/SlicerKidneyStoneCalculator.git at commit `71ede4b6b6f7d64ee7189200c77670a666adb77e`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-03T22:00:19Z; cost $0.07

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | concern |
| environment | ok | ok | ok |
| packaging | ok | ok | ok |
| license | minor | ok | concern |
| soundness | minor | ok | concern |
| utility | minor | ok | concern |
| **overall** | minor issues | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: A Slicer scripted module for urologists that segments kidney stones from a cropped CT volume by thresholding, splits islands into separate segments, reports stone volumes, and estimates laser lithotripsy time from a built-in table of laser/fiber/stone-type settings.
- **flash-lite**: KidneyStoneCalculator is a Slicer scripted module for volumetric evaluation of kidney stones and estimation of surgical duration/lithotripsy time from CT scan data.
- **haiku**: A scripted Slicer module that estimates kidney stone volume from a CT crop by thresholding and segment statistics, and estimates lithotripsy time from a hard-coded laser-settings table. It is aimed at urology clinicians and researchers using 3D Slicer.

## Disagreements (start here)

### D1. Clinical time estimates lack provenance and a disclaimer
partial; category utility; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (minor, medium confidence, quote verified) [`KidneyStoneCalculator/KidneyStoneCalculator.py:93`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L93): The module outputs a "Time of lithotripsy" per stone derived from hard-coded ablation-rate coefficients (vpp) with no cited source, no validation data, and no disclaimer that the estimate is not a clinical decision aid. A clinician could read the table as a validated operative-time prediction. README.md and the module helpText describe the feature without any limitation statement.
  ```
      self.TLS_per_min_2=\
      {"TFL (High Peak Power)": {"272": {"Hard Stone": {"0.15": {"vpp": 0.007655, "f":  [i for i in range(5,105,5)]},
  ```
  Suggestion: Document where the coefficients come from (publication/bench data), state the assumptions (fiber, energy, stone composition, irrigation), and add an explicit research/estimation-only disclaimer in the README and module helpText.
- **haiku** (major, medium confidence, quote verified) [`KidneyStoneCalculator/KidneyStoneCalculator.py:93`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L93): The lithotripsy time model depends on hard-coded vpp and frequency values with no citation, version, or validation reference. The output (operative time, stone volume) may be used in clinical planning, yet no intended-use or not-for-clinical-use statement appears in the module help or README.
  ```
  self.TLS_per_min_2=\
        {"TFL (High Peak Power)": {"272": {"Hard Stone": {"0.15": {"vpp": 0.007655, "f":  [i for i in range(5,105,5)]},
  ```
  Suggestion: Cite the source of the vpp values (publication or manufacturer data), add a research-use-only disclaimer to helpText, and state the validation status.

### D2. No license file; only an informal 'Slicer License' claim
single; category license; raised by haiku; outcome after cross-examination: **not re-checked**
- **haiku** (major, high confidence, quote verified) [`KidneyStoneCalculator/KidneyStoneCalculator.py:31`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L31): The repository has no LICENSE/COPYING file. The only terms are text statements ('It's Licensed under the Slicer License.') pointing to Slicer's License.txt. Distribution through the Extensions Index needs an explicit, checkable license in the source repository for users and redistributors.
  ```
  It's Licensed under the Slicer License.
  ```
  Suggestion: Add a LICENSE file (e.g., the Slicer BSD-style text) at the repository root and reference it in README and module help.

### D3. Silently clears any user segmentation named 'rc_seg'
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (minor, high confidence, quote verified, other lines) [`KidneyStoneCalculator/KidneyStoneCalculator.py:361`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L361): The module identifies its output node by a hard-coded name. If the user has a segmentation node called "rc_seg" (for example the module's own output from a previous session, which the user then edited or extended manually, or a node loaded from a saved scene), pressing Apply deletes all of its segments without any confirmation or warning. The user's segmentation work is lost from the scene; only Slicer's undo history may recover it.
  ```
      for SegmentationNode in SegmentationNodeCol:
          if SegmentationNode.GetName() == "rc_seg":
              SegmentationNode.GetSegmentation().RemoveAllSegments()
              SegmentationNode.GetDisplayNode().ClearSegmentDisplayProperties()
  ```
  Suggestion: Store the output node's MRML node ID in a module parameter node (or create a uniquely named node) instead of matching on the display name, and ask for confirmation before clearing an existing segmentation.
- **haiku** (major, high confidence, quote verified, other lines) [`KidneyStoneCalculator/KidneyStoneCalculator.py:362`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L362): run() searches for any segmentation node named 'rc_seg' and calls RemoveAllSegments() on it, then reuses it. A user who has their own segmentation with that name loses all segments without confirmation, and the node is not saved elsewhere first. This is unintended data overwriting.
  ```
  if SegmentationNode.GetName() == "rc_seg":
                SegmentationNode.GetSegmentation().RemoveAllSegments()
  ```
  Suggestion: Create uniquely named nodes (e.g., via slicer.mrmlScene.GenerateUniqueName) or ask before clearing; never clear nodes the module did not create.

### D4. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern

### D5. Rating of license
rating dispute; category license; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern

### D6. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: minor (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern

### D7. Rating of utility
rating dispute; category utility; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: minor (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern


## Findings from some reviewers

### Assertion used for a user-facing failure condition
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`KidneyStoneCalculator/KidneyStoneCalculator.py:491`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L491): If the SegmentStatistics column naming differs from the two hard-coded strings (it has changed across Slicer versions), the module aborts with a bare AssertionError instead of telling the user what went wrong; with `python -O` the assert is skipped and the code proceeds with index -1, producing wrong or crashing behaviour.
  ```
      id_colone_vmm3=resultsTableNode.GetColumnIndex("Volume [mm3]")
      if id_colone_vmm3 == -1: id_colone_vmm3=resultsTableNode.GetColumnIndex("Volume mm3")
      assert id_colone_vmm3 != -1
  ```
  Suggestion: Replace the assert with an explicit check that reports the problem via slicer.util.errorDisplay and returns False.

### Bundled test asserts nothing meaningful
minor; utility; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`KidneyStoneCalculator/KidneyStoneCalculator.py:556`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L556): hasImageData() returns True or False and never None, so assertIsNotNone always passes; the test never calls run() and would not detect a broken threshold/statistics pipeline. It also downloads FA.nrrd over plain http from midas3, which is the stock template code and may fail in CI.
  ```
      volumeNode = slicer.util.getNode(pattern="FA")
      logic = KidneyStoneCalculatorLogic()
      self.assertIsNotNone( logic.hasImageData(volumeNode) )
  ```
  Suggestion: Call logic.run() on the sample volume and assert on the produced segmentation/table contents (e.g. non-zero volume, expected segment count).
- **haiku** (minor, high confidence, quote verified) [`KidneyStoneCalculator/KidneyStoneCalculator.py:553`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L553): The unit test fetches FA.nrrd from an old plain-HTTP Kitware Midas link (likely dead), so the test fails or is non-hermetic. The build-time test registration is commented out, and the in-module test only asserts that a value is not None, which is almost always true.
  ```
  uris='http://slicer.kitware.com/midas3/download?items=5767')
  ```
  Suggestion: Use SampleData registered sample data over HTTPS and test the actual volume/time computations with known inputs.

### Crash if the reused "rc_seg" node has no display node
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified, other lines) [`KidneyStoneCalculator/KidneyStoneCalculator.py:362`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L362): GetDisplayNode() returns None for a segmentation node created without display nodes (e.g. loaded from a scene or created by another module). Calling ClearSegmentDisplayProperties() on None raises AttributeError, so Apply fails with a Python traceback in the console and no user-facing error, after the segments have already been deleted.
  ```
          if SegmentationNode.GetName() == "rc_seg":
              SegmentationNode.GetSegmentation().RemoveAllSegments()
              SegmentationNode.GetDisplayNode().ClearSegmentDisplayProperties()
  ```
  Suggestion: Guard with `displayNode = SegmentationNode.GetDisplayNode()` and only clear properties if it is not None; wrap run() in try/except and report failures with slicer.util.errorDisplay.
- **haiku** (minor, medium confidence, quote verified, other lines) [`KidneyStoneCalculator/KidneyStoneCalculator.py:358`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L358): GetNodesByClass returns a new vtkCollection; calling UnRegister on it and on nodes returned by AddNewNodeByClass without a matching Register is a fragile pattern that can cause premature deletion or leaks depending on the VTK/MRML version. It is unnecessary for the logic.
  ```
  SegmentationNodeCol=slicer.mrmlScene.GetNodesByClass("vtkMRMLSegmentationNode")
        SegmentationNodeCol.UnRegister(slicer.mrmlScene)
  ```
  Suggestion: Remove the UnRegister calls and use Python-wrapped returns directly, as typical Slicer scripts do.

### Empty dependency list despite using SegmentStatistics and Segment Editor
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`KidneyStoneCalculator/KidneyStoneCalculator.py:21`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L21): parent.dependencies is empty, but the logic imports SegmentStatistics and uses the Threshold and Islands segment editor effects. Loading the module without those modules enabled can fail at runtime with an unhelpful error.
  ```
  self.parent.dependencies = []
  ```
  Suggestion: Set dependencies to ['SegmentEditor', 'SegmentStatistics'] (or the correct module names).

### Heavy segmentation work runs on the GUI thread without progress
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`KidneyStoneCalculator/KidneyStoneCalculator.py:441`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L441): Thresholding and island splitting on a full CT volume are executed synchronously from the button callback, so the Slicer UI freezes with no progress indication for the duration; on large volumes the user may think the application has hung. Slicer convention is to run long work off the GUI thread or at least show a progress dialog.
  ```
      segmentEditorWidget.setActiveEffectByName("Threshold")
      effect = segmentEditorWidget.activeEffect()
  ```
  Suggestion: Wrap the computation in slicer.util.ProgressDialog / run the logic in a CLI or a background thread, and disable the Apply button while it runs.

### Lithotripsy time formatting can print 100 centiseconds
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`KidneyStoneCalculator/KidneyStoneCalculator.py:502`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L502): The fractional part is rounded with {:.0f} without carrying into seconds, so a value such as 29.7 centiseconds is displayed as "0:30:100" instead of "0:31:00". The reported operative time is therefore occasionally malformed in the results table the clinician reads.
  ```
          tli_1=math.modf(60.*tl_i[0])
          tli_sec=int(tli_1[1])
          tli_cent=100*tli_1[0]
          resultsTableNode.SetCellText(i,id_colone_Tl,"{:d}:{:d}:{:.0f}".format(tl_i_min,tli_sec,tli_cent))
  ```
  Suggestion: Compute total centiseconds as an integer and derive minutes/seconds/centiseconds with divmod, or use a timedelta-style formatting.

### No LICENSE file in the repository
minor; license; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`README.md:5`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/README.md#L5): Distribution permission is asserted only by reference to Slicer's License.txt; the repository contains no LICENSE/COPYING file, so a user or downstream packager inspecting the source alone cannot see the terms. The stated license (BSD-style Slicer License) does permit redistribution, so this is a documentation gap rather than a prohibition.
  ```
  It's Licensed under the [Slicer License](https://github.com/Slicer/Slicer/blob/master/License.txt).
  ```
  Suggestion: Add the Slicer License text as a LICENSE file at the repository root and reference it from README.md.

### Segment editor node and widget leak into the scene on every Apply
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`KidneyStoneCalculator/KidneyStoneCalculator.py:432`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L432): Each Apply adds a new vtkMRMLSegmentEditorNode to the MRML scene and creates a new qMRMLSegmentEditorWidget that is never deleted. Repeated runs accumulate hidden nodes that are saved into the user's .mrml scene file, and the widget is never cleaned up in cleanup() (which is `pass`, line 238-239).
  ```
      segmentEditorNode = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLSegmentEditorNode")
      segmentEditorNode.SetSelectedSegmentID(addedSegmentID)
  
      segmentEditorWidget = slicer.qMRMLSegmentEditorWidget()
  ```
  Suggestion: Create the segment editor node and widget once in the widget class (or remove the node at the end of run()) and delete the widget in cleanup().

### Stale and inconsistent metadata between catalog, s4ext and code
minor; soundness; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`KidneyStoneCalculator/KidneyStoneCalculator.py:19`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L19): The s4ext pins an old commit (84e64241...) with git:// URL, while the catalog uses branch 'master'. Contributor affiliations differ between the CMake, module, and s4ext files. The module still has TODO placeholders in its metadata. These are descriptive inconsistencies, not blockers.
  ```
  self.parent.title = "KidneyStoneCalculator" # TODO make this more human readable by adding spaces
  ```
  Suggestion: Clean up the TODOs, align the affiliations, and remove the legacy .s4ext file if it is no longer used.

### enableScreenshots flag is accepted but never used
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`KidneyStoneCalculator/KidneyStoneCalculator.py:396`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L396): The "Enable Screenshots" checkbox (line 203-206) is passed through onApplyButton (line 332) but run() never reads the parameter, so the UI control does nothing. Users who tick it expecting tutorial screenshots to be saved get no feedback and no files.
  ```
    def run(self, inputVolume, imageThreshold_min,imageThreshold_max,minimumVoxelsize,tls_per_min,enableScreenshots=0):
  ```
  Suggestion: Either implement the screenshot capture (slicer.util.mainWindow().grab().save(...)) or remove the checkbox and the parameter.

### setpreviewShow3D reports an error but continues
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`KidneyStoneCalculator/KidneyStoneCalculator.py:351`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L351): After showing the error dialog the function keeps going and assigns the invalid node to masterVolumeNode, so the user sees an error and then a second, less clear failure (or silent no-op) instead of a clean abort.
  ```
      def setpreviewShow3D(self,inputVolume,previewShow3D):
        if not self.isValidInputData(inputVolume):
          slicer.util.errorDisplay('Input volume error.')
        
        masterVolumeNode=inputVolume
  ```
  Suggestion: Return False immediately after errorDisplay, as run() does at lines 401-403.

### Debug print() calls left in the module
info; soundness; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`KidneyStoneCalculator/KidneyStoneCalculator.py:303`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L303): Several print() calls (lines 303, 330, 417, 425) write to the Python console on every selection and Apply; they are harmless but noisy and inconsistent with the logging module used elsewhere.
  ```
          print (range)
  ```
  Suggestion: Replace with logging.debug/info or remove.

### Legacy .s4ext file is stale and inconsistent with the catalog entry
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`SlicerKidneyStoneCalculator.s4ext:9`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/SlicerKidneyStoneCalculator.s4ext#L9): The .s4ext pins an old commit (84e6424, not the reviewed 71ede4b) and uses the deprecated git:// protocol that GitHub no longer serves. The index uses the JSON catalog entry, so this does not break the build, but the file is misleading for anyone reading the repository.
  ```
  scmurl git://github.com/fredericpanthier/SlicerKidneyStoneCalculator.git
  scmrevision 84e64241212f00e400b680a70d5ded64daf037cb
  ```
  Suggestion: Update or remove the .s4ext file so it does not contradict the catalog entry.

### No parameter node: module state is not saved with the scene
info; soundness; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`KidneyStoneCalculator/KidneyStoneCalculator.py:311`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L311): Threshold, laser settings and minimum size are read directly from widgets, so reopening a saved scene loses the settings used to produce the segmentation, contrary to the Slicer convention of storing module state in a vtkMRMLScriptedModuleNode.
  ```
    def onApplyButton(self):
      logic = KidneyStoneCalculatorLogic()
      enableScreenshotsFlag = self.enableScreenshotsFlagCheckBox.checked
  ```
  Suggestion: Introduce a parameter node (getParameterNode/setParameterNode) and bind the widgets to it.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): minor issues
Small, self-contained scripted module: no network use, no pip installs, no torch, no file writes, no obfuscation, and no reviewer-directed text. The catalog entry is mechanically usable (scm_url resolves to the reviewed repo, branch revision is supported, `build_dependencies: []` matches `EXTENSION_DEPENDS "NA"`, CMake installs the module .py and icon). Distribution terms are stated as the Slicer License but no LICENSE file is committed. Main non-blocking issues: the logic silently wipes all segments of any segmentation node named "rc_seg", an `assert` and a possible `None` display node can abort the run, the screenshot checkbox is dead, the test is vacuous, and the lithotripsy-time coefficients have no provenance or clinical disclaimer. No blocking safety or packaging defect found.
Not checked: Could not verify the exact source revision 71ede4b6b6f7d64ee7189200c77670a666adb77e against the remote repository; the review is based on the file contents provided for that commit.; Could not run the module in Slicer, so runtime behaviour of the ctkComboBox userData handling (e.g. addItem with an int frequency at line 283) and of the SegmentStatistics column names in the targeted Slicer version is unverified.; Could not check CI/build results for this extension on any platform.; Could not verify whether the lithotripsy-time coefficients correspond to published measurements.
Questions for the author: Where do the vpp ablation-rate coefficients in TLS_per_min_2 come from, and has the resulting lithotripsy-time estimate been validated against measured operative times?; Is the hard-coded output node name "rc_seg" intentional? Would you be willing to store the output node ID in a parameter node so that a user's own segmentation named "rc_seg" is never cleared?; Is the "Enable Screenshots" checkbox meant to do something, or can it be removed?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
KidneyStoneCalculator is a clean 3D Slicer scripted module that calculates kidney stone volumes and estimates lithotripsy time based on user-selected laser and stone parameters. The extension adheres to Slicer conventions, contains no security concerns or environment modifications, and is packaged correctly. 🟢 Recommend merge
Not checked: External source repository license file (not included in index repository; README and source files state it is licensed under the Slicer License).

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
No malicious code, network exfiltration, or package installation was found in the single Python module. Main concerns are licensing clarity (no LICENSE file, only a text claim of "Slicer License"), an unsafe-looking clearing of any user segmentation named "rc_seg", a live test that downloads data from a legacy HTTP URL, and undocumented provenance and no clinical disclaimer for the time-estimate tables. Packaging is simple (no dependencies, CMake installs the one script and icon). Overall: needs fixes before listing, mainly for licensing and data-overwrite behaviour.
Not checked: Did not confirm the icon file Resources/Icons/KidneyStoneCalculator.png exists beyond the directory listing, or that the screenshot and icon URLs resolve.; Did not access the upstream repository, so the 'master' branch tip could not be resolved or compared with the s4ext commit.; Did not verify the Slicer API behaviour of the segment editor effects or SegmentStatistics against a live Slicer, and did not run the module or tests.; Did not check whether the Midas sample URL is still reachable.; Did not verify the clinical accuracy or source of the vpp/frequency tables.

