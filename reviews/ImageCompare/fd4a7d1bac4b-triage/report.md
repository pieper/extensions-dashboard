# AI review: ImageCompare

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/pzaffino/SlicerImageCompare.git at commit `fd4a7d1bac4b138fce9e2ff1c9f1dae3ae489b21`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-03T21:58:18Z; cost $0.02

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | ok | ok | ok |
| packaging | ok | ok | minor |
| license | ok | ok | ok |
| soundness | concern | ok | concern |
| utility | minor | ok | concern |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: ImageCompare (single module "SyntheticCTEvaluation") is a 3D Slicer quantification module that evaluates synthetic-CT conversion accuracy: it computes mean absolute error and mean error between a synthetic CT and a ground-truth CT inside a user-selected label map, displays a spatial difference map, and plots Dice overlap of bone-thresholded masks. It targets researchers validating MR-to-CT pipelines, e.g. for radiotherapy planning.
- **flash-lite**: ImageCompare is a 3D Slicer extension (containing the SyntheticCTEvaluation module) that quantifies similarity and conversion accuracy between synthetic CT images and ground truth CT images using metrics such as Mean Absolute Error (MAE), Mean Error (ME), and bone segmentation evaluation.
- **haiku**: A Slicer scripted module (SyntheticCTEvaluation, packaged as the ImageCompare extension) that computes MAE and ME between a synthetic CT and a ground-truth CT inside a labelmap mask, plus an error-map volume and a Dice-versus-HU threshold plot. It is intended for medical physics and synthetic-CT researchers.

## Disagreements (start here)

### D1. No check that the three selected volumes share geometry or that inputs are in HU
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`SyntheticCTEvaluation/SyntheticCTEvaluation.py:193`](https://github.com/pzaffino/SlicerImageCompare/blob/fd4a7d1bac4b138fce9e2ff1c9f1dae3ae489b21/SyntheticCTEvaluation/SyntheticCTEvaluation.py#L193): The selectors accept any scalar volume and label map; nothing verifies identical size, spacing, origin or direction, and nothing checks that inputs are CT in HU. Mismatched shapes raise a numpy broadcast error shown as a traceback; equal shapes on different grids produce a silently wrong element-wise 'difference', so MAE/ME reported by the module can be wrong without warning. The sitkLabelUInt8 cast also truncates label values above 255.
  ```
      gtCT_sitk = sitk.Cast(sitkUtils.PullVolumeFromSlicer(gtCTVolumeName), sitk.sitkFloat32)
      sCT_sitk = sitk.Cast(sitkUtils.PullVolumeFromSlicer(sCTVolumeName), sitk.sitkFloat32)
      mask_sitk = sitk.Cast(sitkUtils.PullVolumeFromSlicer(maskVolumeName), sitk.sitkLabelUInt8)
      mask_sitk = sitk.LabelMapToBinary(mask_sitk)
  ```
  Suggestion: Refuse to run or resample when geometry differs (compare size/spacing/origin/direction), warn when inputs are not CT, and avoid the uint8 label cast.

### D2. Registered unittest is a non-functional stub that always errors
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`SyntheticCTEvaluation/SyntheticCTEvaluation.py:324`](https://github.com/pzaffino/SlicerImageCompare/blob/fd4a7d1bac4b138fce9e2ff1c9f1dae3ae489b21/SyntheticCTEvaluation/SyntheticCTEvaluation.py#L324): SyntheticCTEvaluationLogic defines no `hasImageData` method (the only occurrence in the repo is this call), so `logic.hasImageData(volumeNode)` raises AttributeError. Since SyntheticCTEvaluation/CMakeLists.txt line 26 registers this file with `slicer_add_python_unittest(SCRIPT ${MODULE_NAME}.py)`, the module's ctest always fails and the actual metrics (MAE/ME, Dice plot, difference map) are never verified; the downloaded FA volume is also unrelated to the workflow.
  ```
      volumeNode = slicer.util.getNode(pattern="FA")
      logic = SyntheticCTEvaluationLogic()
      self.assertIsNotNone( logic.hasImageData(volumeNode) )
  ```
  Suggestion: Build a small synthetic pair of volumes plus a mask in the scene, call logic.run(...) and assert MAE/ME values; remove or repurpose the FA download.
- **haiku** (major, high confidence, quote verified) [`SyntheticCTEvaluation/SyntheticCTEvaluation.py:324`](https://github.com/pzaffino/SlicerImageCompare/blob/fd4a7d1bac4b138fce9e2ff1c9f1dae3ae489b21/SyntheticCTEvaluation/SyntheticCTEvaluation.py#L324): test_SyntheticCTEvaluation1 calls logic.hasImageData(volumeNode), but SyntheticCTEvaluationLogic defines no such method (only binarizeNumpyMask and run). The test raises AttributeError, and the module's only test cannot pass in CI or at runtime. The test also downloads data from an old slicer.kitware.com midas URL, which may be unreachable.
  ```
  volumeNode = slicer.util.getNode(pattern="FA")
        logic = SyntheticCTEvaluationLogic()
        self.assertIsNotNone( logic.hasImageData(volumeNode) )
  ```
  Suggestion: Replace the assertion with a real check, for example calling logic.run() on the FA data with a constructed mask, and assert on the returned MAE/ME. Consider a more stable data source.

### D3. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D4. Rating of utility
rating dispute; category utility; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: minor (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern


## Findings from some reviewers

### Catalog tracks the moving 'master' branch instead of a fixed revision
minor; packaging; raised by haiku; **quote not found in source**
- **haiku** (minor, high confidence, quote file not found) [`ImageCompare.json:1`](https://github.com/pzaffino/SlicerImageCompare/blob/fd4a7d1bac4b138fce9e2ff1c9f1dae3ae489b21/ImageCompare.json#L1): scm_revision is 'master', so the built extension can change without a catalog update. The review covers commit fd4a7d1 specifically; later master commits are not covered by this review.
  ```
  "scm_revision": "master",
  ```
  Suggestion: Pin scm_revision to a specific commit hash that has been reviewed.

### Extension name, module name and help URL are inconsistent; no tutorial, sample data or disclaimer
minor; utility; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`README.md:1`](https://github.com/pzaffino/SlicerImageCompare/blob/fd4a7d1bac4b138fce9e2ff1c9f1dae3ae489b21/README.md#L1): The catalog extension is 'ImageCompare' while the only module is 'SyntheticCTEvaluation' and the help text links to an 'ImageCompare/SyntheticCTEvaluation' wiki subpage (CMakeLists.txt line 7) that is unlikely to exist. Users searching for 'Image Compare' will not find the module, and there is no workflow tutorial, no sample data for the real use case, and no statement that results are for research evaluation rather than clinical decisions.
  ```
  # SlicerSyntheticCTEvaluation
  This extension assesses synthetic CT conversion accuracy.
  Mean Absolute Error (MAE) and Mean Error (ME) are computed bewteen genearated image and ground truth.
  Spatial error distrubution map and evaluation based on automatic bone segmentation are available as well.
  ```
  Suggestion: Align extension/module naming, point EXTENSION_HOMEPAGE at a real page, and add a short tutorial plus a research-use disclaimer. Non-blocking for the catalog.
- **haiku** (minor, high confidence, quote verified) [`README.md:1`](https://github.com/pzaffino/SlicerImageCompare/blob/fd4a7d1bac4b138fce9e2ff1c9f1dae3ae489b21/README.md#L1): The catalog and extension are called ImageCompare, the CMake project is ImageCompare, the module is SyntheticCTEvaluation, and the README title is SlicerSyntheticCTEvaluation. The module description has typos ('quatifies', 'extenson', 'bewteen', 'genearated'). The README has no usage steps or sample data, and the homepage link points to a wiki page that may not exist.
  ```
  # SlicerSyntheticCTEvaluation
  This extension assesses synthetic CT conversion accuracy.
  Mean Absolute Error (MAE) and Mean Error (ME) are computed bewteen genearated image and ground truth.
  ```
  Suggestion: Harmonize names and fix typos. Add usage instructions and a sample-data reference. These are non-blocking suggestions.

### Logic does not call the base-class constructor
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`SyntheticCTEvaluation/SyntheticCTEvaluation.py:175`](https://github.com/pzaffino/SlicerImageCompare/blob/fd4a7d1bac4b138fce9e2ff1c9f1dae3ae489b21/SyntheticCTEvaluation/SyntheticCTEvaluation.py#L175): SyntheticCTEvaluationLogic.__init__ overrides ScriptedLoadableModuleLogic.__init__ without calling super(), so base attributes (such as `parent`) are never set, breaking the documented base-class contract and any base-class method that relies on them.
  ```
    def __init__(self):
  
      self.hasTable = False
  ```
  Suggestion: Use `def __init__(self, parent=None): super().__init__(parent); self.hasTable = False`.
- **haiku** (minor, medium confidence, quote verified) [`SyntheticCTEvaluation/SyntheticCTEvaluation.py:181`](https://github.com/pzaffino/SlicerImageCompare/blob/fd4a7d1bac4b138fce9e2ff1c9f1dae3ae489b21/SyntheticCTEvaluation/SyntheticCTEvaluation.py#L181): binarizeNumpyMask subtracts the minimum then divides by the maximum. If the mask is constant (for example an empty labelmap), img_np.max() is 0 after subtraction and the division yields NaN or warnings, which then propagate to the mask comparisons. The code does not report this to the user.
  ```
  img_np -= img_np.min()
       img_np /= img_np.max()
       img_np[img_np>0.5]=1
  ```
  Suggestion: Check for an empty mask or a zero range and raise a user-visible error (slicer.util.errorDisplay) before computing.

### Long computation and layout switch run on the GUI thread without progress or error reporting
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`SyntheticCTEvaluation/SyntheticCTEvaluation.py:253`](https://github.com/pzaffino/SlicerImageCompare/blob/fd4a7d1bac4b138fce9e2ff1c9f1dae3ae489b21/SyntheticCTEvaluation/SyntheticCTEvaluation.py#L253): Ten Mask+BinaryThreshold iterations plus full-volume numpy differences and two unnecessary flatten() copies (lines 211-212) run synchronously in onApplyButton, with no progress dialog, processEvents or try/except. On large CT volumes Slicer appears frozen, and failures (shape mismatch, empty mask) surface only as a console traceback; an empty mask yields NaN, printed as 'nan' in the MAE/ME labels.
  ```
      for i, thr in enumerate(thrs):
        gtCT_bin = sitk.BinaryThreshold(sitk.Mask(gtCT_sitk, mask_sitk, outsideValue=-1000), lowerThreshold=thr, upperThreshold=1500.0, insideValue=1, outsideValue=0)
        sCT_bin = sitk.BinaryThreshold(sitk.Mask(sCT_sitk, mask_sitk, outsideValue=-1000), lowerThreshold=thr, upperThreshold=1500.0, insideValue=1, outsideValue=0)
  ```
  Suggestion: Wrap the run in a wait cursor/progress dialog with explicit error dialogs for invalid input and empty masks, and drop the flatten() copies.

### Module state kept in Python attributes instead of a parameter node; stale references after node deletion
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`SyntheticCTEvaluation/SyntheticCTEvaluation.py:214`](https://github.com/pzaffino/SlicerImageCompare/blob/fd4a7d1bac4b138fce9e2ff1c9f1dae3ae489b21/SyntheticCTEvaluation/SyntheticCTEvaluation.py#L214): hasTable/table/tableNode/plotChartNode are plain Python attributes, not scene state. If the user deletes the auto-created table or plot chart node, hasTable stays True and the next Apply writes into a detached vtkTable and calls plotChartNode.SetPlotChartNodeID on a removed node, so the plot silently stops updating or the run fails (also after slicer.mrmlScene.Clear()). The author's own `# TODO: empty table before each run?` (line 260) shows this path is unhandled.
  ```
      # If the table does not exist, create it
      if self.hasTable == False:
  
        self.hasTable = True
  
        # Create table
  ```
  Suggestion: Store results in a vtkMRMLScriptedModuleNode parameter node, and recreate table/plot nodes when their referenced nodes left the scene.
- **haiku** (minor, medium confidence, quote verified) [`SyntheticCTEvaluation/SyntheticCTEvaluation.py:215`](https://github.com/pzaffino/SlicerImageCompare/blob/fd4a7d1bac4b138fce9e2ff1c9f1dae3ae489b21/SyntheticCTEvaluation/SyntheticCTEvaluation.py#L215): On the first run hasTable is set and the table and plot nodes are created. Later runs overwrite rows but never empty the table, and the TODO notes this. Node creation also uses the default names, so repeated uses across a session can produce stale or confusing plot state. Logic state is held on the instance rather than in a parameter node.
  ```
  if self.hasTable == False:
  
          self.hasTable = True
  
          # Create table
  ```
  Suggestion: Use a parameter node and reset or reuse the table and plot nodes explicitly. Address the TODO on line 260.

### Output selector allows overwriting one of the input volumes
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`SyntheticCTEvaluation/SyntheticCTEvaluation.py:108`](https://github.com/pzaffino/SlicerImageCompare/blob/fd4a7d1bac4b138fce9e2ff1c9f1dae3ae489b21/SyntheticCTEvaluation/SyntheticCTEvaluation.py#L108): The output combo box lists all scalar volumes, including the ground-truth and synthetic CT just chosen as inputs, and run() pushes the difference map into whichever node is selected (line 275). Selecting an input by mistake replaces that node's in-scene image data - i.e. the data being evaluated - and can then be saved over the original file.
  ```
    self.outputSelector = slicer.qMRMLNodeComboBox()
    self.outputSelector.nodeTypes = ["vtkMRMLScalarVolumeNode"]
    self.outputSelector.selectNodeUponCreation = True
    self.outputSelector.addEnabled = True
  ```
  Suggestion: Default to creating a new output node and reject/warn when the output node is one of the inputs.

### Layout is changed and the 'Bone threshold' plot is hard-coded
info; soundness; raised by haiku
- **haiku** (info, medium confidence, quote verified) [`SyntheticCTEvaluation/SyntheticCTEvaluation.py:267`](https://github.com/pzaffino/SlicerImageCompare/blob/fd4a7d1bac4b138fce9e2ff1c9f1dae3ae489b21/SyntheticCTEvaluation/SyntheticCTEvaluation.py#L267): run() switches the user's layout to one with a plot view and sets slice viewer backgrounds without asking. The threshold list is fixed at 100 to 1000 HU, and the title says 'Bone threshold' even though the metric applies to any mask. These are behavior choices a user may find surprising.
  ```
  layoutManager.setLayout(layoutWithPlot)
  ```
  Suggestion: Document these side effects, or make the layout switch and thresholds optional.

### Outside-mask pixels in the displayed difference map use a plausible HU value
info; soundness; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`SyntheticCTEvaluation/SyntheticCTEvaluation.py:206`](https://github.com/pzaffino/SlicerImageCompare/blob/fd4a7d1bac4b138fce9e2ff1c9f1dae3ae489b21/SyntheticCTEvaluation/SyntheticCTEvaluation.py#L206): Pixels excluded by the mask are displayed as -1000, indistinguishable on the rainbow colour scale from a genuine -1000 HU difference inside the mask, so users can misread which regions were actually evaluated.
  ```
      img_difference[mask==0]=-1000
      img_difference_sitk = sitk.GetImageFromArray(img_difference)
      img_difference_sitk.CopyInformation(gtCT_sitk)
  
      img_difference[mask==0]=np.nan
  ```
  Suggestion: Use a distinct sentinel with an explicit colour range, or mask the display node.

### Test downloads Slicer sample data over plain HTTP (checksum verified, no user data sent)
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`SyntheticCTEvaluation/SyntheticCTEvaluation.py:316`](https://github.com/pzaffino/SlicerImageCompare/blob/fd4a7d1bac4b138fce9e2ff1c9f1dae3ae489b21/SyntheticCTEvaluation/SyntheticCTEvaluation.py#L316): The only network access in the extension happens when the unittest runs, fetching FA.nrrd from Slicer's Kitware Midas server over plain HTTP. The SHA256 checksum mitigates tampering, no user data is transmitted and nothing is downloaded at import or during normal use, so this is not a safety issue; only the unused sample image and the broken test it feeds are flagged elsewhere.
  ```
      import SampleData
      SampleData.downloadFromURL(
        nodeNames='FA',
        fileNames='FA.nrrd',
        uris='http://slicer.kitware.com/midas3/download?items=5767',
        checksums='SHA256:12d17fba4f2e1f1a843f0757366f28c3f3e1a8bb38836f0de2a32bb1cd476560')
  ```
  Suggestion: Use an https URL, or remove the download once the test exercises the module's own logic.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
No security, licensing or packaging problems: the module does local SimpleITK/numpy arithmetic only, installs nothing, contacts no server (the only download is Slicer sample data inside the test), is Apache-2.0, and installs every Python file via CMake; the entry's empty build_dependencies matches EXTENSION_DEPENDS "NA". Soundness is the weak point: the registered unittest calls a method that does not exist (logic.hasImageData) and never exercises the module, and run() never checks that the three selected volumes share geometry or are in HU, so silently wrong MAE/ME can be produced. These are ordinary code-quality defects, not admission blockers.
Not checked: The catalog entry uses scm_revision 'master'; I could not resolve the current branch tip or inspect any commit other than the snapshot supplied for this review, so the exact reviewed commit cannot be recorded.; I could not run the module or its test, nor inspect Slicer's sitkUtils.PushVolumeToSlicer / setSliceViewerLayers implementations to confirm accepted argument types and whether outputVolume always has a display node (line 277).; CI / Slicer factory build results for this extension on each platform were not available.; The PNG files (ImageCompare.png, ImageCompare_screenshot.png, Resources/Icons/SyntheticCTEvaluation.png) were not inspected for embedded metadata.; Existence of the Slicer wiki documentation page referenced at CMakeLists.txt line 7 was not verified (no network access).
Questions for the author: Should the module refuse to run (or resample) when the ground-truth CT, synthetic CT and mask do not share the same geometry, and should it check that inputs are CT in HU?; Can the test build synthetic volumes in the scene and assert the computed MAE/ME/Dice instead of calling the nonexistent logic.hasImageData?; Is overwriting a user-selected existing volume node with the difference map intended, and should input volumes be excluded from the output selector?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
The ImageCompare extension (module SyntheticCTEvaluation) is well-structured, follows Slicer's ScriptedLoadableModule architecture, and implements image similarity quantification between synthetic and ground truth CTs safely and correctly under the Apache 2.0 license. 🟢 Recommend merge.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
The extension is small, has no network, install-time, or shared-environment side effects, and is Apache 2.0 licensed. The main defect is the unit test, which calls logic.hasImageData(), a method that does not exist, so the only test cannot pass. The catalog also tracks the "master" branch rather than a fixed revision. There are also soundness gaps: mask normalization divides by a possibly zero max, and the table and plot state is not reset between runs. I did not run anything; the review is from the files listed.
Not checked: Did not run CMake, the extension build, the Slicer test suite, or any code; the review is from reading files only.; Did not check the live scm_url or confirm that commit fd4a7d1 matches the files listed.; Did not verify the SampleData URL or checksum, or whether the Slicer API calls (sitkUtils, setSliceViewerLayers, plots logic) behave as used against the targeted Slicer version.; Did not inspect the icon PNG contents or the screenshot.
Questions for the author: Is hasImageData intended to be a method on the logic class? If so, it is missing; if not, what should the test check?; Will you pin scm_revision to a reviewed commit rather than master?; Which module name is intended for users: ImageCompare or SyntheticCTEvaluation?

