# AI review: ImageCompare

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/pzaffino/SlicerImageCompare.git at commit `fd4a7d1bac4b138fce9e2ff1c9f1dae3ae489b21`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2026-12-16T15:03:25Z; cost $0.02

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | minor |
| environment | ok | ok | ok |
| packaging | ok | ok | minor |
| license | ok | ok | ok |
| soundness | minor | concern | concern |
| utility | minor | ok | minor |
| **overall** | minor issues | needs fixes | needs fixes |

## What each reviewer says the extension does

- **deepseek**: SyntheticCTEvaluation (catalog name ImageCompare) is a Slicer scripted module that quantifies how close a synthetic CT is to the ground-truth CT: it computes MAE/ME inside a user-selected mask, writes an error map volume, and plots Dice coefficients for bone thresholds. It targets researchers evaluating synthetic-CT/MR-to-CT conversion algorithms.
- **flash-lite**: ImageCompare (SyntheticCTEvaluation) is a 3D Slicer extension that quantifies similarity between synthetic CT and ground truth CT volumes by computing Mean Absolute Error (MAE), Mean Error (ME), and bone threshold segmentation metrics.
- **haiku**: A Slicer scripted module ("Synthetic CT evaluation", packaged under the ImageCompare catalog name) that compares a synthetic CT against a ground-truth CT inside a mask, reporting MAE and ME in HU, writing a signed difference map to a user-chosen volume, and plotting a Dice-versus-threshold bone curve. It is aimed at medical physics and synthetic-CT researchers.

## Automatic checks (no AI; no vote removes these)

- **check**: Downloads over plain HTTP (slicer.kitware.com), [`SyntheticCTEvaluation/SyntheticCTEvaluation.py:320`](https://github.com/pzaffino/SlicerImageCompare/blob/fd4a7d1bac4b138fce9e2ff1c9f1dae3ae489b21/SyntheticCTEvaluation/SyntheticCTEvaluation.py#L320): `uris='http://slicer.kitware.com/midas3/download?items=5767',`

## Findings all reviewers agree on

### Undefined method hasImageData in unit test
major; soundness; raised by deepseek, flash-lite, haiku
- **deepseek** (minor, high confidence, quote verified) [`SyntheticCTEvaluation/SyntheticCTEvaluation.py:324`](https://github.com/pzaffino/SlicerImageCompare/blob/fd4a7d1bac4b138fce9e2ff1c9f1dae3ae489b21/SyntheticCTEvaluation/SyntheticCTEvaluation.py#L324): SyntheticCTEvaluationLogic (lines 165-280) defines only binarizeNumpyMask and run; ScriptedLoadableModuleLogic provides no hasImageData. The registered ctest (SyntheticCTEvaluation/CMakeLists.txt line 26) therefore raises AttributeError and always fails, so the module has no working automated test and the test never exercises run().
  ```
      volumeNode = slicer.util.getNode(pattern="FA")
      logic = SyntheticCTEvaluationLogic()
      self.assertIsNotNone( logic.hasImageData(volumeNode) )
  ```
  Suggestion: Replace the assertion with a real check, e.g. call logic.run() on the downloaded volume plus a mask and assert the returned MAE/ME are finite.
- **flash-lite** (major, high confidence, quote verified) [`SyntheticCTEvaluation/SyntheticCTEvaluation.py:326`](https://github.com/pzaffino/SlicerImageCompare/blob/fd4a7d1bac4b138fce9e2ff1c9f1dae3ae489b21/SyntheticCTEvaluation/SyntheticCTEvaluation.py#L326): 
  ```
        self.assertIsNotNone( logic.hasImageData(volumeNode) )
  ```
  Suggestion: Implement hasImageData on SyntheticCTEvaluationLogic or call an existing method like slicer.vtkMRMLScalarVolumeNode.GetImageData() to prevent test failure.
- **haiku** (major, high confidence, quote verified) [`SyntheticCTEvaluation/SyntheticCTEvaluation.py:324`](https://github.com/pzaffino/SlicerImageCompare/blob/fd4a7d1bac4b138fce9e2ff1c9f1dae3ae489b21/SyntheticCTEvaluation/SyntheticCTEvaluation.py#L324): SyntheticCTEvaluationLogic defines no hasImageData method (only binarizeNumpyMask and run). Running the test in Slicer raises AttributeError, so the test gives no coverage. It is also not a meaningful test of run(), which is the real computation.
  ```
  volumeNode = slicer.util.getNode(pattern="FA")
        logic = SyntheticCTEvaluationLogic()
        self.assertIsNotNone( logic.hasImageData(volumeNode) )
  ```
  Suggestion: Replace it with a test that builds small synthetic volumes and asserts known MAE/ME values from run(). Remove the call to the nonexistent method.


## Findings from some reviewers

### Cached table/plot node state is not reset when the scene is cleared
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`SyntheticCTEvaluation/SyntheticCTEvaluation.py:214`](https://github.com/pzaffino/SlicerImageCompare/blob/fd4a7d1bac4b138fce9e2ff1c9f1dae3ae489b21/SyntheticCTEvaluation/SyntheticCTEvaluation.py#L214): hasTable/tableNode/plotChartNode are cached on the logic object for the widget's lifetime. After File > Close scene or a scene import, the nodes are deleted but hasTable stays True, so the next Apply writes into a dangling vtkMRMLTableNode (line 249/261) and line 272 dereferences a deleted plot chart node — the module errors out until the module widget is recreated.
  ```
      # If the table does not exist, create it
      if self.hasTable == False:
  
        self.hasTable = True
  
        # Create table
  ```
  Suggestion: Check node validity (e.g. self.tableNode and slicer.mrmlScene.IsNodePresent(self.tableNode)) or recreate the table/plot nodes on every run.

### Catalog name, CMake project and module title are inconsistent
minor; packaging; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`CMakeLists.txt:3`](https://github.com/pzaffino/SlicerImageCompare/blob/fd4a7d1bac4b138fce9e2ff1c9f1dae3ae489b21/CMakeLists.txt#L3): The catalog entry and CMake project use ImageCompare, the module is SyntheticCTEvaluation, and the module title is "Synthetic CT evaluation". The repository is named SlicerImageCompare, and README.md calls it SlicerSyntheticCTEvaluation. Users may find the extension hard to identify, but loading is not affected.
  ```
  project(ImageCompare)
  ```
  Suggestion: Use one consistent name across the catalog entry, project, module and README.

### Mask binarization divides by zero for a constant mask
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`SyntheticCTEvaluation/SyntheticCTEvaluation.py:181`](https://github.com/pzaffino/SlicerImageCompare/blob/fd4a7d1bac4b138fce9e2ff1c9f1dae3ae489b21/SyntheticCTEvaluation/SyntheticCTEvaluation.py#L181): If the labelmap yields a constant array, max() after min-subtraction is 0 and the division produces NaN/inf. The mask then becomes unreliable, and the MAE/ME results and the Dice curve can be wrong without an error message.
  ```
  img_np -= img_np.min()
       img_np /= img_np.max()
  ```
  Suggestion: Guard the case where max() is 0 and report a clear error to the user. Consider a direct threshold on the labelmap values instead of the min-max normalization.

### Minimal documentation, no tutorial or sample data, no research-use disclaimer
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`README.md:1`](https://github.com/pzaffino/SlicerImageCompare/blob/fd4a7d1bac4b138fce9e2ff1c9f1dae3ae489b21/README.md#L1): A user gets no instructions on which volumes/mask to load, what the mask should contain, or how to interpret the bone-threshold DSC plot; the only pointer is a journal citation. For a tool used to judge synthetic-CT accuracy in a radiotherapy context there is also no statement that results are for research use and not for clinical decisions.
  ```
  # SlicerSyntheticCTEvaluation
  This extension assesses synthetic CT conversion accuracy.
  Mean Absolute Error (MAE) and Mean Error (ME) are computed bewteen genearated image and ground truth.
  Spatial error distrubution map and evaluation based on automatic bone segmentation are available as well.
  ```
  Suggestion: Add a short usage section (inputs, expected mask, outputs) and a research-use-only note to README.md and the module helpText.

### No error handling for mismatched or empty inputs
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`SyntheticCTEvaluation/SyntheticCTEvaluation.py:199`](https://github.com/pzaffino/SlicerImageCompare/blob/fd4a7d1bac4b138fce9e2ff1c9f1dae3ae489b21/SyntheticCTEvaluation/SyntheticCTEvaluation.py#L199): If the ground-truth and synthetic CT differ in size/spacing (a normal user mistake), numpy raises a broadcast error that is only printed to the Python console; the user sees nothing in the GUI. Likewise binarizeNumpyMask (lines 179-185) divides by img_np.max(), producing NaN and an all-zero mask for an empty mask, and the MAE/ME then become NaN silently.
  ```
      gtCT = sitk.GetArrayFromImage(gtCT_sitk).astype(np.float32)
      sCT = sitk.GetArrayFromImage(sCT_sitk).astype(np.float32)
      mask = self.binarizeNumpyMask(sitk.GetArrayFromImage(mask_sitk))
  
      # Compute MAE and ME
      img_difference = gtCT - sCT
  ```
  Suggestion: Validate geometry before subtracting and show a qt.QMessageBox / slicer.util.errorDisplay on failure; guard the division in binarizeNumpyMask.

### Volumes are fetched by node name instead of node ID
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`SyntheticCTEvaluation/SyntheticCTEvaluation.py:157`](https://github.com/pzaffino/SlicerImageCompare/blob/fd4a7d1bac4b138fce9e2ff1c9f1dae3ae489b21/SyntheticCTEvaluation/SyntheticCTEvaluation.py#L157): sitkUtils.PullVolumeFromSlicer(name) resolves the node by name, so two volumes with the same name (common after loading several studies) make the module silently evaluate the wrong image, and renaming a node between selection and Apply breaks the run.
  ```
      def onApplyButton(self):
        mae, me = self.logic.run(self.gtCTSelector.currentNode().GetName(), self.sCTSelector.currentNode().GetName(), self.maskSelector.currentNode().GetName(), self.outputSelector.currentNode())
  ```
  Suggestion: Pass node IDs (GetID()) and use PullVolumeFromSlicer with the ID, or pass the node objects directly.
- **haiku** (minor, medium confidence, quote verified) [`SyntheticCTEvaluation/SyntheticCTEvaluation.py:158`](https://github.com/pzaffino/SlicerImageCompare/blob/fd4a7d1bac4b138fce9e2ff1c9f1dae3ae489b21/SyntheticCTEvaluation/SyntheticCTEvaluation.py#L158): run() pulls volumes by name through sitkUtils.PullVolumeFromSlicer. If two selected nodes share a name, the wrong volume can be used silently. The output is still written to the node the user chose, so this is a correctness issue, not a data-destruction path.
  ```
  mae, me = self.logic.run(self.gtCTSelector.currentNode().GetName(), self.sCTSelector.currentNode().GetName(), self.maskSelector.currentNode().GetName(), self.outputSelector.currentNode())
  ```
  Suggestion: Pass node objects or IDs and use sitkUtils.PullVolumeFromSlicer with the node reference.

### Self-test downloads sample volume over plain HTTP (checksum-verified)
info; safety; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`SyntheticCTEvaluation/SyntheticCTEvaluation.py:317`](https://github.com/pzaffino/SlicerImageCompare/blob/fd4a7d1bac4b138fce9e2ff1c9f1dae3ae489b21/SyntheticCTEvaluation/SyntheticCTEvaluation.py#L317): This is the mechanically flagged plain-HTTP download. It is the standard Slicer SampleData pattern, runs only inside the module's unittest (not at import or startup), fetches a public sample volume from Slicer's own midas server, and the SHA256 checksum is verified by SampleData, so a tampered payload would be rejected. No user data is sent. Looks like a harmless legacy URL, not deliberate.
  ```
    SampleData.downloadFromURL(
      nodeNames='FA',
      fileNames='FA.nrrd',
      uris='http://slicer.kitware.com/midas3/download?items=5767',
      checksums='SHA256:12d17fba4f2e1f1a843f0757366f28c3f3e1a8bb38836f0de2a32bb1cd476560')
  ```
  Suggestion: Switch the URI to https://slicer.kitware.com/midas3/download?items=5767 for consistency with current Slicer sample-data conventions.
- **haiku** (info, high confidence, quote verified) [`SyntheticCTEvaluation/SyntheticCTEvaluation.py:320`](https://github.com/pzaffino/SlicerImageCompare/blob/fd4a7d1bac4b138fce9e2ff1c9f1dae3ae489b21/SyntheticCTEvaluation/SyntheticCTEvaluation.py#L320): The sample download uses HTTP rather than HTTPS, which allows in-transit tampering. The SHA256 checksum makes a tampered file fail to load, and the code runs only in the test. It looks like an ordinary copy-paste choice, not deliberate concealment.
  ```
  uris='http://slicer.kitware.com/midas3/download?items=5767',
          checksums='SHA256:12d17fba4f2e1f1a843f0757366f28c3f3e1a8bb38836f0de2a32bb1cd476560')
  ```
  Suggestion: Use https:// for the URI.

### Typos and placeholders in user-facing text
info; utility; raised by haiku
- **haiku** (info, high confidence, quote verified) [`SyntheticCTEvaluation/SyntheticCTEvaluation.py:28`](https://github.com/pzaffino/SlicerImageCompare/blob/fd4a7d1bac4b138fce9e2ff1c9f1dae3ae489b21/SyntheticCTEvaluation/SyntheticCTEvaluation.py#L28): The help text has a typo, and the acknowledgement is an empty placeholder. These are cosmetic and do not block use.
  ```
  This module quatifies conversion accuracy of a synthetic CT algorithm.
  ```
  Suggestion: Fix the spelling and fill in the acknowledgements. The README and CMake description also contain typos ("bewteen", "genearated", "extenson").


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): minor issues
Small, self-contained scripted module; no network transmission of user data, no package installation, no global side effects. Apache-2.0 LICENSE present and stated in README; CMake installs the single module script and icon; EXTENSION_DEPENDS "NA" matches empty build_dependencies. The only network access is a checksum-verified SampleData download in the module's self-test (plain HTTP, standard Slicer midas URL) — harmless, test-only. Soundness issues are ordinary: the self-test calls a non-existent `hasImageData`, cached table/plot node state survives scene clears, volumes are looked up by node name, and there is no error handling. Documentation is minimal. Non-blocking.
Not checked: Could not verify the git revision fd4a7d1bac4b138fce9e2ff1c9f1dae3ae489b21 against the remote repository (no network access); the catalog entry pins scm_revision 'master', so the reviewed snapshot is the one provided here.; Could not run the module or its ctest in Slicer, so the runtime behavior of sitk.LabelMapToBinary on a scalar uint8 image (line 196) and of the plot layout switch (lines 264-272) is inferred from reading, not observed.; No CI/build logs were available to confirm the extension builds on the catalog platforms.
Questions for the author: The self-test asserts logic.hasImageData(volumeNode), but SyntheticCTEvaluationLogic has no such method — was the test ever run? Could it be replaced with a real run() call on sample data?; Should the module be renamed from ImageCompare/SyntheticCTEvaluation to a single consistent name, and the EXTENSION_HOMEPAGE URL (which points to .../ImageCompare/SyntheticCTEvaluation) fixed?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): needs fixes
The ImageCompare extension (specifically SyntheticCTEvaluation) is well-structured and implements useful quantification tools for synthetic CT comparison. It is licensed under Apache 2.0 and has no security or environmental concerns. However, there is a soundness issue in its unit test: `SyntheticCTEvaluationTest` calls `logic.hasImageData(volumeNode)`, but `SyntheticCTEvaluationLogic` does not define `hasImageData`, leading to an AttributeError during test execution.
Not checked: Runtime execution of the module inside Slicer UI and execution of unit tests against active Slicer datasets.
Questions for the author: Does SyntheticCTEvaluationLogic inherit or implement hasImageData(), or was this method intended to be a check on volumeNode?

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I found no malicious or concealed behavior and no environment changes: the module only imports Slicer's bundled packages, and the only network access is a checksum-verified test-data download. The main defects are soundness and packaging-metadata problems. The self-test calls a method that does not exist (`logic.hasImageData`), so the test cannot pass. The `binarizeNumpyMask` division can produce NaNs on a constant mask. The catalog name, CMake project name, and module title disagree. Documentation and tests are thin. The Apache-2.0 license is present and is not a blocker. The entry looks mechanically usable, so the admission requirements look met, but the soundness issues should be fixed.
Not checked: I did not run Slicer, the CTest suite, or the build, and I did not download the test dataset.; The scm_revision "master" is a moving branch, so I could not verify which commit is built. I did not fetch the upstream repository beyond the files provided.; The icon and screenshot PNGs were listed but not inspected.; Slicer API behavior (sitkUtils, setSliceViewerLayers, plot nodes) was not verified against a specific Slicer version.; No maintenance history, issue tracker, or model/validation evidence was available.
Questions for the author: Was the self-test meant to call run() on the FA volume? If so, which expected MAE/ME values should it assert?; Which name is the extension meant to use: ImageCompare or SyntheticCTEvaluation?; Can the test download URI be changed to https://?

