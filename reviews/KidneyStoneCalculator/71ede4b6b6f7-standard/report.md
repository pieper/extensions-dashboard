# AI review: KidneyStoneCalculator

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/fredericpanthier/SlicerKidneyStoneCalculator.git at commit `71ede4b6b6f7d64ee7189200c77670a666adb77e`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2027-01-01T12:07:48Z; cost $0.06

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | ok |
| environment | ok | ok | ok |
| packaging | ok | ok | minor |
| license | ok | ok | minor |
| soundness | concern | ok | concern |
| utility | concern | ok | concern |
| **overall** | needs fixes | no concerns | minor issues |

## What each reviewer says the extension does

- **deepseek**: A single-script Slicer module for urologists that thresholds a CT volume (typically a cropped kidney region) into stone segment(s), reports each segment's volume, and multiplies that volume by a hard-coded laser ablation-rate table to estimate lithotripsy/operative time. It runs entirely locally inside Slicer and uses the built-in Segment Editor and Segment Statistics modules.
- **flash-lite**: KidneyStoneCalculator is a 3D Slicer scripted module for volumetric evaluation of kidney stones from CT scans and estimation of lithotripsy / surgical duration.
- **haiku**: KidneyStoneCalculator is a Slicer scripted module that segments kidney stones from a cropped CT volume by thresholding, reports per-stone volumes, and estimates lithotripsy time from laser settings and a lookup table. It is intended for urologists and clinical researchers planning laser lithotripsy.

## Automatic checks (no AI; no vote removes these)

- **check**: Downloads over plain HTTP (slicer.kitware.com), [`KidneyStoneCalculator/KidneyStoneCalculator.py:553`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L553): `uris='http://slicer.kitware.com/midas3/download?items=5767')`

## Disagreements (start here)

### D1. Lithotripsy-time estimate rests on an uncited, unvalidated hard-coded table and no clinical disclaimer
partial; category utility; raised by deepseek, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`KidneyStoneCalculator/KidneyStoneCalculator.py:93`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L93): The module's headline feature, the estimated 'time of lithotripsy' (line 505) and therefore the operative-time prediction, is computed from these hard-coded ablation rates multiplied by frequency and energy (line 329). No source, publication, experimental setup or validation is given in the README, help text or wiki link, and no disclaimer states that the value is an estimate not to be used for clinical decisions. Users may act on a number with unknown provenance.
  ```
      self.TLS_per_min_2=\
      {"TFL (High Peak Power)": {"272": {"Hard Stone": {"0.15": {"vpp": 0.007655, "f":  [i for i in range(5,105,5)]},
  ```
  Suggestion: Cite the source of the rate table (paper/lab data) in the README and module helpText, state the assumptions and limits, and add a clear research/estimate-only disclaimer.
- **haiku** (major, medium confidence, quote verified) [`KidneyStoneCalculator/KidneyStoneCalculator.py:93`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L93): The operative-time estimates depend on hard-coded vpp constants (volume per pulse) for each laser, fiber, and stone type. Nothing in the repo cites their origin or validation. Surgeons could rely on these numbers for scheduling without knowing the uncertainty. There is no statement that the output is not for clinical decisions.
  ```
  self.TLS_per_min_2=\
        {"TFL (High Peak Power)": {"272": {"Hard Stone": {"0.15": {"vpp": 0.007655, "f":  [i for i in range(5,105,5)]},
  ```
  Suggestion: Document the source and validation of the vpp table, and add a research-use-only disclaimer in the module help and README.
- haiku on re-check: **rating concern**: The vpp table at KidneyStoneCalculator/KidneyStoneCalculator.py:93-136 is hard-coded with no source comment. tls_per_min = f*vpp*60 (line 329) feeds the lithotripsy-time column (lines 498-505), which is shown to users as an operative-time estimate. A search of all files for disclaimer, citation, doi, pubmed, validated, and clinical-decision wording found no matches. The README (line 35 area) and the helpText (lines 27-32) give no source and no 'not for clinical decisions' statement. The 'real' part holds. Severity is major rather than minor because the output is a clinical-facing planning number with no provenance or caveat, which the rubric's utility criterion covers. Nothing here is a safety defect, since the estimate is not used for actions outside the tool.
- flash-lite on re-check: **rating minor**: KidneyStoneCalculator/KidneyStoneCalculator.py lines 93-136 defines hard-coded ablation rates and parameters without explicit citations or formal clinical disclaimer, but utility/estimation tools without clinical approval are common research prototypes and rate minor rather than major under the Slicer review policy.
- deepseek on re-check: **real: yes, major**: Verified: the lithotripsy time is computed from a hard-coded per-pulse volume table with no provenance. KidneyStoneCalculator.py:93-136 defines self.TLS_per_min_2 with vpp constants (e.g. line 94 '{"TFL (High Peak Power)": {"272": {"Hard Stone": {"0.15": {"vpp": 0.007655, ...'), line 329 computes 'tls_per_min=f*vpp*60.', and line 505 writes the result into the table column 'Time of lithotripsy [min:sec:1/100s]'. I searched the whole repo for 'disclaim|not for clinical|research only|warning|caution|validat|doi|reference' and found no citation, no experimental setup and no clinical disclaimer: helpText (lines 27-32) only says 'provides the estimated time of lithotripsy and consequently the operative time', and README.md:4-27 gives usage steps and a wiki link but no source or caveat. So the headline number has unknown provenance and is presented without any statement that it is not for clinical decisions. Severity major (documentation/provenance for a clinical decision-support number), not blocking: no data leaves the machine and nothing is destroyed.

### D2. Manual UnRegister calls on nodes the code just created or fetched
single; category soundness; raised by haiku; outcome after cross-examination: **real, major (3 of 3)**
- **haiku** (major, medium confidence, quote verified) [`KidneyStoneCalculator/KidneyStoneCalculator.py:422`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L422): Calling UnRegister on objects owned by the scene and Python wrappers can drop a reference the scene still holds, causing crashes or use-after-free when the scene is later cleared or the node is accessed. The same pattern appears at lines 359, 411, and 460. It is a latent stability risk rather than data loss.
  ```
  SegmentationNode = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLSegmentationNode")
          SegmentationNode.UnRegister(slicer.mrmlScene)
  ```
  Suggestion: Remove the UnRegister calls. Use the returned node directly, and rely on the Python wrappers for reference counting.
- haiku on re-check: **rating concern**: Manual refcount calls exist at lines 359, 411, 423, and 460. Line 410-411 is: 'SegmentationNodeCol=slicer.mrmlScene.GetNodesByClass("vtkMRMLSegmentationNode")' then 'SegmentationNodeCol.UnRegister(slicer.mrmlScene)', and the collection is iterated at line 413. Line 422-423 is: 'SegmentationNode = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLSegmentationNode")' then 'SegmentationNode.UnRegister(slicer.mrmlScene)'. These calls release references the Python wrappers may not own, which is unsafe refcount handling with a possible use-after-free. I could not run it, so whether it crashes in practice is unverified. It does not cause data loss, and it is not a safety block. I agree with major for soundness, though a reviewer could argue minor if the wrappers in practice hold the extra reference.
- flash-lite on re-check: **rating minor**: KidneyStoneCalculator/KidneyStoneCalculator.py lines 359, 411, 423, 460 call .UnRegister(slicer.mrmlScene) on nodes added to the scene, which is non-idiomatic or redundant in Python/MRML wrapper usage, but Slicer python wrappers manage reference counts automatically so this is a minor robustness/tidiness issue rather than blocking/major crash bug.
- deepseek on re-check: **real: yes, minor**: The calls exist exactly as described: KidneyStoneCalculator.py:422-423 'SegmentationNode = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLSegmentationNode")' / 'SegmentationNode.UnRegister(slicer.mrmlScene)', plus line 460 'resultsTableNode.UnRegister(slicer.mrmlScene)' and lines 359/411 'SegmentationNodeCol.UnRegister(slicer.mrmlScene)'. However the claimed harm ('drop a reference the scene still holds, causing crashes or use-after-free') is not established: for nodes returned by AddNewNodeByClass the scene holds its own reference, so UnRegister only releases the extra Python-side reference (a known Slicer idiom to avoid leaks) and the node stays alive; the collection case (359/411) is a temporary vtkCollection not owned by the scene, so the call is pointless/odd but I found no concrete path to user-visible harm, and the module is used in practice. Real but minor: latent/untidy reference handling, not a demonstrated crash.

### D3. Threshold range defaults to the full scalar range of the input volume
severity dispute; category soundness; raised by deepseek, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`KidneyStoneCalculator/KidneyStoneCalculator.py:305`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L305): When a volume is selected, the threshold slider is set to the volume's entire scalar range, so the default Apply uses the whole cropped volume as 'stone'. The module then reports the volume of the whole crop and a lithotripsy time derived from it, which is presented to the user as a stone measurement without any warning. A clinician who clicks Apply before narrowing the threshold gets a plausible-looking but meaningless volume and operative-time estimate.
  ```
            self.thresholdSlider.enabled=True
            self.thresholdSlider.minimum = range[0]
            self.thresholdSlider.maximum = range[1]
            self.thresholdSlider.minimumValue = range[0]
            self.thresholdSlider.maximumValue = range[1]
  ```
  Suggestion: Start with a narrow default band (for example a HU range typical of stones, clamped to the data range) or refuse to run until the user narrows the slider and show a hint that the whole crop is selected.
- **haiku** (info, high confidence, quote verified) [`KidneyStoneCalculator/KidneyStoneCalculator.py:297`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L297): Node objects are assigned to a boolean property and the code has leftover print statements (lines 303, 330, 417, 425). These are harmless but untidy, and they write to the Python console during normal use.
  ```
  self.applyButton.enabled = self.inputSelector.currentNode() #and self.outputSelector.currentNode()
  
        if self.inputSelector.currentNode():
  ```
  Suggestion: Use bool(...) and replace print with logging.
- haiku on re-check: **rating concern**: onSelect (lines 305-309) sets the threshold slider to the full scalar range ('self.thresholdSlider.minimumValue = range[0]' / 'self.thresholdSlider.maximumValue = range[1]'). onApplyButton (lines 314-315) then uses those values for the threshold, so Apply with no adjustment segments the whole volume. The slider values are visible in the GUI, so the user can see them, and nothing warns them. This is a real usability and soundness gap, but it is not a hidden defect, so minor is the right severity. Deepseek's major overstates it. The soundness rating stays at concern because of the D2 refcount issue and the other soundness gaps, not because of this item alone.
- flash-lite on re-check: **rating minor**: KidneyStoneCalculator/KidneyStoneCalculator.py lines 305-309 sets threshold range to the entire scalar range of the input volume on select, which is standard behavior for threshold sliders in Slicer thresholding modules, leaving threshold adjustment to the user.
- deepseek on re-check: **real: yes, major**: Verified at KidneyStoneCalculator.py:305-309: on every input-node change onSelect() sets 'self.thresholdSlider.minimum = range[0]', 'maximum = range[1]', 'minimumValue = range[0]', 'maximumValue = range[1]', where range comes from logic.get_min_max_data() -> GetScalarRange() (lines 347-349). onApplyButton (314-315) passes those values straight to the Threshold effect (446-448), so a default Apply thresholds the entire cropped volume as 'stone', and lines 489-505 then report its volume and a lithotripsy time with no warning. A clinician who clicks Apply before narrowing the range gets a plausible-looking but meaningless measurement. Real and major (misleading default output of the module's core measurement), but not a safety block: no data loss or exposure.

### D4. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern
- haiku on re-check: **rating concern**: The soundness concern is supported by D2 (manual UnRegister calls on collections and nodes, lines 359, 411, 423, 460) and by D3 (default threshold set to the full scalar range). The code also has an assert (line 493) that can abort Apply, and setpreviewShow3D (lines 351-373) logs an error via errorDisplay but does not return early on invalid input. Ordinary bugs like these fit 'concern' under the rubric, not 'blocking' and not 'ok'. Flash-lite's ok overlooks the refcount misuse.
- flash-lite on re-check: **rating ok**: Soundness of the module is generally acceptable for a scripted module, with standard ScriptedLoadableModule structure and logic. Minor stylistic/coding eccentricities do not make soundness concern or major/blocking.
- deepseek on re-check: **rating concern**: Soundness has one major defect (D3: threshold defaults to the full scalar range, lines 305-309, so the default result is the whole crop) plus several smaller ones I read: no parameter node for state, the module identifies its own output by a hard-coded name and wipes any node called 'rc_seg' (lines 413-419 'SegmentationNode.GetSegmentation().RemoveAllSegments()'), GetDisplayNode() is dereferenced without a None check (line 416), setpreviewShow3D shows an error but continues (352-353), cleanup() is 'pass' (238-239), leftover print statements (303, 330, 417, 425), and the only test (533-559) is the template stub that downloads FA.nrrd and merely asserts hasImageData. Hence concern, not ok.

### D5. Rating of utility
rating dispute; category utility; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern
- haiku on re-check: **rating concern**: Utility gaps confirmed: the hard-coded lithotripsy rates have no citation or validation (lines 93-136). There is no clinical-use disclaimer anywhere (search found none). The only test, test_KidneyStoneCalculator1 (lines 533-558), downloads FA.nrrd and checks only that hasImageData returns non-None. It does not check any volume or time calculation. The help text (lines 27-32) is brief. The README exists, but I found no tutorial or sample workflow for the estimates. A 'concern' rating fits. Flash-lite's 'ok' does not account for the clinical-facing estimate with no provenance or caveat.
- flash-lite on re-check: **rating ok**: Utility of the module is adequate (calculates stone volume and estimated lithotripsy times based on user-selected laser parameters), and while clinical disclaimers or citations could be added, utility is ok.
- deepseek on re-check: **rating concern**: The module does something useful and is documented (README.md:10-27 step-by-step instructions, wiki link line 27, screenshot/icon present, helpText lines 27-32), so it is not useless. But its headline feature, the lithotripsy/operative-time estimate, rests on the uncited hard-coded vpp table (KidneyStoneCalculator.py:93-136, used at 329 and reported at 505) with no validation, no provenance and no clinical-use disclaimer anywhere in README.md or the module help, and there is no sample data and only a stub test (533-559). That matches the major D1 finding, so utility is concern rather than ok.


## Findings all reviewers agree on

### Test downloads sample data over plain HTTP
minor; safety; raised by deepseek, flash-lite, haiku
- **deepseek** (minor, high confidence, quote verified) [`KidneyStoneCalculator/KidneyStoneCalculator.py:550`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L550): This is the unmodified Slicer module template test. It fetches an unrelated sample volume over unencrypted HTTP from slicer.kitware.com, which in principle allows tampering in transit; the file is loaded as a volume only, not executed. It runs only when the module's test is executed, not during normal use, so impact is low, but the URL is obsolete and the test is meaningless for this module.
  ```
      SampleData.downloadFromURL(
        nodeNames='FA',
        fileNames='FA.nrrd',
        uris='http://slicer.kitware.com/midas3/download?items=5767')
  ```
  Suggestion: Use an https URL (or slicer.util.downloadAndExtractArchive / SampleData.downloadSample) and replace the template test with one that exercises the stone-volume logic on synthetic data.
- **flash-lite** (info, high confidence, quote verified) [`KidneyStoneCalculator/KidneyStoneCalculator.py:550`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L550): The test downloads sample data over an unencrypted plain HTTP URL (`http://slicer.kitware.com/midas3/download?items=5767`), which triggers an automatic check for plain HTTP downloads. While this is in a unit test and poses no malicious threat, switching to HTTPS (if supported) is recommended.
  ```
      SampleData.downloadFromURL(
        nodeNames='FA',
        fileNames='FA.nrrd',
        uris='http://slicer.kitware.com/midas3/download?items=5767')
  ```
  Suggestion: Use HTTPS for sample data download if available.
- **haiku** (minor, high confidence, quote verified) [`KidneyStoneCalculator/KidneyStoneCalculator.py:550`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L550): The data comes over unencrypted HTTP, so the downloaded file could be tampered with. This only runs in the unit test, not in normal module use, and the impact is limited to the test environment. It looks like a careless legacy URL, not a deliberate act.
  ```
  SampleData.downloadFromURL(
          nodeNames='FA',
          fileNames='FA.nrrd',
          uris='http://slicer.kitware.com/midas3/download?items=5767')
  ```
  Suggestion: Use the https URL, or a SampleData registration with https and checksum.


## Findings from some reviewers

### Existing node cleared by name, not by identity, and nodes leak on each Apply
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified, other lines) [`KidneyStoneCalculator/KidneyStoneCalculator.py:361`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L361): Any segmentation in the scene that happens to be called 'rc_seg' has all its segments removed, including one the user created or renamed themselves; the module cannot distinguish its own output from the user's. In addition, each Apply adds a new vtkMRMLSegmentEditorNode (line 432) and vtkMRMLTableNode (line 459) to the scene without removing the previous ones, so repeated runs accumulate hidden nodes.
  ```
        for SegmentationNode in SegmentationNodeCol:
            if SegmentationNode.GetName() == "rc_seg":
                SegmentationNode.GetSegmentation().RemoveAllSegments()
  ```
  Suggestion: Store the created node IDs in the module's parameter node and reuse/remove only those; also remove the temporary segmentEditorNode and previous results table before adding new ones.

### Invalid input reported but processing continues
minor; soundness; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`KidneyStoneCalculator/KidneyStoneCalculator.py:352`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L352): setpreviewShow3D shows an error but does not return, so execution continues with a None node and raises an exception later. The run() method at line 401-403 returns correctly, so the two paths behave differently.
  ```
  if not self.isValidInputData(inputVolume):
          slicer.util.errorDisplay('Input volume error.')
  ```
  Suggestion: Add return False after errorDisplay.

### Long computation runs synchronously on the GUI thread without progress
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`KidneyStoneCalculator/KidneyStoneCalculator.py:441`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L441): Threshold, Islands splitting and Segment Statistics computation (lines 441-507) all run inside the button handler, so Slicer freezes with no progress feedback on large CT volumes. A user may think the module crashed and force-quit, losing the session.
  ```
        segmentEditorWidget.setActiveEffectByName("Threshold")
        effect = segmentEditorWidget.activeEffect()
  
        # Fill by thresholding
  
        effect.setParameter("MinimumThreshold",str(imageThreshold_min))
  ```
  Suggestion: Wrap the run in slicer.util.showStatusMessage/progress feedback and consider running the logic in a CLI or worker thread, disabling the Apply button while it runs.

### No LICENSE file; license stated only in prose
minor; license; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`README.md:5`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/README.md#L5): The Slicer License is permissive and allows distribution. However, the repository has no LICENSE file, so the terms are stated only in documentation and a reviewer cannot confirm them from the repo itself.
  ```
  It's Licensed under the [Slicer License](https://github.com/Slicer/Slicer/blob/master/License.txt).
  ```
  Suggestion: Add a LICENSE file containing the Slicer License text.

### Presets and the 'Enable Screenshots' option are broken or unused
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`KidneyStoneCalculator/KidneyStoneCalculator.py:273`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L273): Preset entries are added with the list index as item data (line 258) but `currentData` is read on line 273, and ctkComboBox exposes `currentUserData`; combined with the missing `int()` conversion the index is likely wrong or a string, so the Dusting/Fragmentation presets may select the wrong rate or raise. Separately, the screenshot flag is passed into run() (line 332) and never used, so the checkbox does nothing while implying it takes screenshots.
  ```
          i=self.ManualPreset_combobox.currentData
          self.EnergyJ_combobox.addItem(self.lpreset[i]["e"])
          self.Frequence_combobox.addItem(self.lpreset[i]["f"])
  ```
  Suggestion: Read `currentUserData` and cast with int(), and either implement the screenshot flag or remove the checkbox.

### Tests are the template stub and assert almost nothing
minor; utility; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`KidneyStoneCalculator/KidneyStoneCalculator.py:556`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L556): The only registered test loads an unrelated sample volume and checks that it has image data; the segmentation, statistics and time computation in run() are never exercised, so regressions in the module's actual function would go unnoticed. Testing/Python/CMakeLists.txt also registers no test.
  ```
      volumeNode = slicer.util.getNode(pattern="FA")
      logic = KidneyStoneCalculatorLogic()
      self.assertIsNotNone( logic.hasImageData(volumeNode) )
      self.delayDisplay('Test passed!')
  ```
  Suggestion: Add a test that builds a small synthetic volume with a known high-intensity blob and asserts the reported volume and lithotripsy time.
- **haiku** (minor, high confidence, quote verified) [`KidneyStoneCalculator/KidneyStoneCalculator.py:556`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L556): hasImageData returns a bool, and False is not None, so the assertion passes regardless of the result. The test exercises no segmentation, threshold, or time calculation.
  ```
  volumeNode = slicer.util.getNode(pattern="FA")
        logic = KidneyStoneCalculatorLogic()
        self.assertIsNotNone( logic.hasImageData(volumeNode) )
  ```
  Suggestion: Assert True on hasImageData, and add tests of run() with a synthetic volume and known volumes and times. Enable the Testing/Python CMake registration.

### Leftover template code and debug prints
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`KidneyStoneCalculator/KidneyStoneCalculator.py:303`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/KidneyStoneCalculator/KidneyStoneCalculator.py#L303): Debug prints remain at lines 303, 330, 417 and 425, and the module has no parameter node, so thresholds, laser settings and output selection are not saved in the scene. This is cosmetic but makes the module feel unfinished and prevents reproducible reload of settings.
  ```
            print (range)
  ```
  Suggestion: Remove the debug prints and persist widget state in a vtkMRMLScriptedModuleNode.

### Legacy .s4ext pins an older revision than the catalog entry
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`SlicerKidneyStoneCalculator.s4ext:9`](https://github.com/fredericpanthier/SlicerKidneyStoneCalculator/blob/71ede4b6b6f7d64ee7189200c77670a666adb77e/SlicerKidneyStoneCalculator.s4ext#L9): The .s4ext is the legacy build file and refers to commit 84e6424 over the unencrypted git:// protocol, while the catalog entry uses https scm_url with scm_revision 'master'. It is not used by the current catalog build, but the two files disagree and the legacy file could mislead users who build from it.
  ```
  scmurl git://github.com/fredericpanthier/SlicerKidneyStoneCalculator.git
  scmrevision 84e64241212f00e400b680a70d5ded64daf037cb
  ```
  Suggestion: Update or remove the legacy .s4ext so it matches the catalog entry.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Small, offline, template-derived scripted module. No network use at runtime, no pip/torch installs, no eval/pickle/subprocess, no telemetry; the only network call is a leftover template test that fetches the FA sample volume over plain HTTP (test-only, low risk). Licensing (declared Slicer License) and the catalog entry are adequate. Main issues are quality: the threshold slider defaults to the volume's full scalar range so a naive Apply segments everything and yields meaningless volumes/times, the GUI thread is blocked, and the ablation-rate table behind the "time of lithotripsy" output has no citation or clinical disclaimer. None of these block admission; recommend merge, with the source fixes suggested below.
Not checked: Did not resolve the upstream repository or the exact commit 71ede4b6b6f7d64ee7189200c77670a666adb77e; review is based on the files provided in the task, which are stated to correspond to that revision.; Did not inspect icon.png or screenshot.jpg contents (binary).; Could not verify the clinical validity of the laser ablation-rate table (lines 93-136); no source publication was available.; Did not check the wiki documentation page linked in README.md for consistency with the code.; Could not run the module or its tests inside Slicer, so behavior of ctkComboBox currentData (line 273) is inferred, not observed.
Questions for the author: What publication or experimental data is the TLS_per_min_2 ablation-rate table (lines 93-136) based on, and how was it validated?; Should the default threshold start at the full volume range, or would a stone-typical HU band avoid reporting the whole crop as a stone?; Is the 'Enable Screenshots' checkbox still needed, and do the Dusting/Fragmentation presets behave as intended given `currentData` usage on line 273?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
The KidneyStoneCalculator extension is cleanly structured as a standard 3D Slicer scripted module. It computes kidney stone volumes from CT segmentations and calculates estimated lithotripsy times based on surgical laser parameters. Code review reveals no safety, packaging, licensing, or environment concerns. The plain HTTP download flagged in the test is a standard sample data fetch URL. The extension is well-documented and ready for use. 🟢 Recommend merge
Not checked: External execution of the CMake build system in Slicer build environment (verified files structure and configuration matches standard scripted module layout).

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
I found no malicious or concealed behavior. The code makes no network calls outside a test-only data download, executes no downloaded code, and does not touch the shared Python environment. The main concerns are soundness and documentation. The code has risky reference handling (UnRegister calls on nodes it just created), the unit test asserts a trivially true condition, and the clinical time estimates have no cited source or validation. The repository also has no LICENSE file and no clinical-use disclaimer, and the Slicer License claim appears only in prose. None of these blocks use, but they should be fixed before broad clinical distribution.
Not checked: The remote repository at scm_revision master was not fetched; the reviewed content is the file listing and contents provided.; The Resources/Icons/KidneyStoneCalculator.png file and the Testing/Python file were listed but not opened.; The test data (FA.nrrd from Midas item 5767) was not downloaded or inspected.; Slicer API behavior (UnRegister semantics, ctkRangeWidget, ctkComboBox addItem with int data) was not verified against a running Slicer.; The screenshot and icon binaries were not inspected.; No CI or build reports were available, so the build and load status is unverified.
Questions for the author: Where do the vpp and frequency values in TLS_per_min_2 come from, and have they been validated against clinical data?; Will you add a LICENSE file and a research-use-only disclaimer?; Can the unit test be changed to assert a real segmentation and time result on a fixed dataset?

