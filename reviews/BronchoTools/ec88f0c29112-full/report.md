# AI review: BronchoTools

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/SNRLab/SlicerBronchoTools.git at commit `ec88f0c29112c5bee16946f768c83a901b1923a2`
- Context: pull request 2455 to the Extensions Index
- Panel: full (Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`), GPT-6.1 Terra (`openai/gpt-6.1-terra`), Gemini 4 Argon (`google/gemini-4-argon`))
- Reviewed 2026-12-02T00:31:56Z; cost $1.44
- Could not read the submission of claude (a garbled tool call), so its ratings and findings are missing; its answers when re-checking disagreements are still used.

## Overall

| Criterion | claude | gemini | gpt |
|---|---|---|---|
| safety | unknown | ok | blocking |
| environment | unknown | ok | minor |
| packaging | unknown | minor | unknown |
| license | unknown | ok | ok |
| soundness | unknown | ok | concern |
| utility | unknown | ok | minor |
| **overall** | minor issues | no concerns | needs fixes |

## What each reviewer says the extension does

- **claude**: BronchoTools bundles three scripted modules for image-guided bronchoscopy. Video Input streams a webcam, video file or image sequence into a volume. Bronchoscopic Depth Map Generation estimates depth maps and point clouds with a 3cGAN PyTorch model. Endoluminal Phantom Builder builds a wall and casting mold from a lumen segmentation for 3D-printed phantoms.
- **gemini**: BronchoTools provides three modules for image-guided bronchoscopy research and phantom fabrication: streaming video or image sequences into Slicer volumes (VideoInput), estimating monoscopic depth maps and 3D point clouds from bronchoscopic images using a 3cGAN model (BronchoscopicDepthMapGeneration), and building 3D-printable airway walls and casting molds from lumen segmentations (EndoluminalPhantomBuilder).
- **gpt**: BronchoTools provides Slicer modules for video input, bronchoscopic depth and point-cloud estimation, and construction of endoluminal phantoms. It is intended for researchers and other users working on image-guided bronchoscopy and physical airway models.

## Disagreements (start here)

### D1. Creating a wall or mold deletes every segment in the selected output node
single; category safety; raised by gpt; outcome after cross-examination: **real, info (2 of 2)**
- **gpt** (blocking, high confidence, quote verified) [`EndoluminalPhantomBuilder/EndoluminalPhantomBuilder.py:863`](https://github.com/SNRLab/SlicerBronchoTools/blob/ec88f0c29112c5bee16946f768c83a901b1923a2/EndoluminalPhantomBuilder/EndoluminalPhantomBuilder.py#L863): If a user selects an existing segmentation containing unrelated work as the wall output, Create Wall removes all of its segments before copying the lumen; Create Mold calls the same helper on its selected output. The selector tooltip says segments are replaced, but there is no explicit confirmation naming the affected existing data, and a failed subsequent operation also leaves that data deleted.
  ```
    def getLumenLabelmap(self, wallSegmentationNode):
      """Copies the lumen segment into the wall segmentation and returns it as a labelmap that contains only the lumen.
      The copy is converted to a labelmap if the lumen segmentation stores closed surfaces."""
      parameterNode = self.getParameterNode()
      lumenSegmentation = parameterNode.lumenSegmentation.GetSegmentation()
      binaryLabelmapName = slicer.vtkSegmentationConverter.GetBinaryLabelmapRepresentationName()
  ```
  Suggestion: Create a separate output node by default and replace only a module-owned output segment, or explicitly confirm deletion of all named existing segments and preserve them until the new result succeeds.
- gpt on re-check: **real: yes, blocking**: EndoluminalPhantomBuilder/EndoluminalPhantomBuilder.py:869-874: `wallSegmentation.RemoveAllSegments()` runs before copying, and `raise RuntimeError("Could not copy the lumen segment.")` can follow the removal. Create Wall calls this at lines 1142-1148; Create Mold calls it on the selected mold node at lines 1279-1283. The GUI callbacks at lines 583-585 and 611-613 invoke the operations without a confirmation. The selectors' tooltips do say `Its segments are replaced` (lines 218-219 and 317-318), but a user choosing an existing output may lose unrelated unsaved segments, including on a subsequent failure. This is a concrete data-loss path, not deletion of files on disk. Preserve existing data or confirm destructive replacement and avoid partial changes on failure.
- gemini on re-check: **real: yes, info**: In EndoluminalPhantomBuilder/EndoluminalPhantomBuilder.py lines 863-883, `getLumenLabelmap` calls `wallSegmentation.RemoveAllSegments()` (lines 870 and 882) on the selected output segmentation node (for both `createHollowWall` at line 1145 and `createMold` at line 1283). However, the selector defaults to 'Create new segmentation' (lines 215, 314), explicitly rejects the input lumen/wall segmentations (lines 1214-1215, 1469-1470), and its tooltip states 'Its segments are replaced' (lines 218, 317). Standard Slicer output node replacement in a user-selected output node is an ordinary UX/soundness detail (info/minor), not a blocking safety issue.

### D2. Rating of safety
rating dispute; category safety; raised by claude, gemini, gpt; outcome after cross-examination: **settled by the findings: ok (blocking, ok)**
Ratings: claude unknown, gemini ok, gpt blocking
- gpt on re-check: **rating blocking**: The data-loss path in EndoluminalPhantomBuilder/EndoluminalPhantomBuilder.py:869-874 includes `wallSegmentation.RemoveAllSegments()` before a copy that may fail; both wall and mold use the helper (lines 1142-1148, 1279-1283), with no confirmation in the callbacks (lines 583-585, 611-613). This warrants a blocking safety rating despite the selector tooltips warning of replacement. I also inspected the dependency install path in VideoInput/VideoInput.py:1138-1155 and the model download and verification path in BronchoscopicDepthMapGeneration/BronchoscopicDepthMapGeneration.py:774-789, 838-849; they do not remove the demonstrated concern. Exact revision identity, external payloads, and runtime behavior could not be independently verified with the available tools.
- gemini on re-check: **rating ok**: Checked EndoluminalPhantomBuilder/EndoluminalPhantomBuilder.py, BronchoscopicDepthMapGeneration/BronchoscopicDepthMapGeneration.py, BronchoscopicDepthMapGeneration/Resources/Models.json, and VideoInput/VideoInput.py. Model download asks for user confirmation (BronchoscopicDepthMapGeneration.py:782-785) and verifies SHA-256 checksums (lines 788-789, 842-844). Overwriting segments in an explicitly selected output MRML segmentation node (where the default is 'Create new segmentation') is normal Slicer module behavior, not a safety defect.

### D3. Rating of soundness
rating dispute; category soundness; raised by claude, gemini, gpt; outcome after cross-examination: **settled by the findings: ok (concern, ok)**
Ratings: claude unknown, gemini ok, gpt concern
- gpt on re-check: **rating concern**: Inspected parameter validation, callbacks, wall/mold creation, extraction, and continuous inference. EndoluminalPhantomBuilder/EndoluminalPhantomBuilder.py:1142-1148 mutates the output before checking `if not geometry:` and raising `ValueError("The lumen segment is empty.")`, so a failed operation can destroy existing output. Its extraction tooltip claims `Nodes made by an earlier extraction are replaced, others are kept.` (lines 541-544), but extraction creates new nodes at lines 788-792 and reassigns the parameters at lines 815-818 without removing prior results. BronchoscopicDepthMapGeneration/BronchoscopicDepthMapGeneration.py:697-698 explicitly states `The model runs in the update timer on the main thread`; inference occurs at lines 1029-1034 and may make the UI unresponsive. These support concern rather than ok; actual performance and tests were not run.
- gemini on re-check: **rating ok**: Checked EndoluminalPhantomBuilder/EndoluminalPhantomBuilder.py, BronchoscopicDepthMapGeneration/BronchoscopicDepthMapGeneration.py, and VideoInput/VideoInput.py. The modules follow Slicer conventions well: parameterNodeWrapper is used for state, observers and timers are properly cleaned up on exit/cleanup/scene close, heavy imports (torch, SimpleITK, ExtractCenterline) are deferred to methods, errors are reported to the user, and comprehensive self-tests are included.


## Findings from some reviewers

### Continuous depth inference runs on the GUI timer thread
minor; soundness; raised by gpt
- **gpt** (minor, high confidence, quote verified) [`BronchoscopicDepthMapGeneration/BronchoscopicDepthMapGeneration.py:1029`](https://github.com/SNRLab/SlicerBronchoTools/blob/ec88f0c29112c5bee16946f768c83a901b1923a2/BronchoscopicDepthMapGeneration/BronchoscopicDepthMapGeneration.py#L1029): The Qt timer callback performs inference synchronously. On a slow CPU or large input, each frame can block interaction and video display until inference completes.
  ```
      self._lastInputKey = inputKey
      self._lastRunTime = now
      try:
        startTime = time.perf_counter()
        depthMap = self.estimator.predict(self.getInputImage(inputVolume))
        self.lastInferenceTimeS = time.perf_counter() - startTime
  ```
  Suggestion: Run inference on a worker with bounded frame buffering and marshal MRML updates back to the GUI thread.

### PyTorch extension is not listed in EXTENSION_DEPENDS or build_dependencies
minor; packaging; raised by gemini
- **gemini** (minor, high confidence, quote verified) [`CMakeLists.txt:13`](https://github.com/SNRLab/SlicerBronchoTools/blob/ec88f0c29112c5bee16946f768c83a901b1923a2/CMakeLists.txt#L13): BronchoscopicDepthMapGeneration requires PyTorch and checks for `PyTorchUtils` (`importlib.util.find_spec('PyTorchUtils')` in `BronchoscopicDepthMapGeneration.py` lines 813-818), and `README.md` line 20 states that it requires the Slicer PyTorch extension. However, neither `CMakeLists.txt` (`EXTENSION_DEPENDS`) nor the catalog entry (`build_dependencies`) declares `PyTorch`. While the other two modules in the extension do not need PyTorch, omitting `PyTorch` from `EXTENSION_DEPENDS` and `build_dependencies` means the Extensions Manager will not automatically install the PyTorch extension when a user installs BronchoTools.
  ```
    set(EXTENSION_DEPENDS "NA") # Specified as a list or "NA" if no dependencies
  ```
  Suggestion: Consider adding `PyTorch` to `EXTENSION_DEPENDS` in `CMakeLists.txt` and `build_dependencies` in the catalog entry `BronchoTools.json` so the Slicer Extensions Manager installs the PyTorch extension automatically.

### Sample video and 90 image frames (~4.1 MB) are committed to the repository and bundled in the package
info; packaging; raised by gemini
- **gemini** (info, high confidence, quote verified) [`BronchoscopicDepthMapGeneration/CMakeLists.txt:12`](https://github.com/SNRLab/SlicerBronchoTools/blob/ec88f0c29112c5bee16946f768c83a901b1923a2/BronchoscopicDepthMapGeneration/CMakeLists.txt#L12): `BronchoscopicDepthMapGeneration/Resources/SampleData` contains a 3 MB video (`porcine.mkv`) and 90 JPEG frames (~1.1 MB total) committed directly to the git repository and packaged into the extension archive via `MODULE_PYTHON_RESOURCES`, rather than being downloaded on demand through Slicer's `SampleData` module. At ~4.1 MB total this is small enough not to be a blocking issue, though registering sample data with the `SampleData` module is preferred in Slicer.
  ```
  # Sample data (a short porcine bronchoscopy video and its frames), included in the extension package so users
  # can try the module. Re-run CMake after adding or removing sample data files.
  file(GLOB_RECURSE MODULE_SAMPLE_DATA RELATIVE ${CMAKE_CURRENT_SOURCE_DIR} ${CMAKE_CURRENT_SOURCE_DIR}/Resources/SampleData/*)
  ```
  Suggestion: Consider registering the sample video and image sequence with Slicer's `SampleData` module and hosting them as release assets rather than bundling them in the source repository.


## Reviewer summaries

### Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`): minor issues
I read the CMake files, the full VideoInput module, the model download and PyTorch handling in the depth-map module, the Models.json file, and grepped the phantom builder. I found no malicious behavior, telemetry or open ports. The one network download is the depth model weights. The user must confirm it, it comes from a GitHub release URL, and it is checked against a SHA256 hash. Weights load with weights_only=True. VideoInput installs opencv-python-headless and cv2_enumerate_cameras only after a confirmation dialog. The extension does not install PyTorch itself, but it uses PyTorchUtils without declaring the PyTorch extension in EXTENSION_DEPENDS or build_dependencies (both empty), which the policy expects. The license is BSD-3. I did not read the phantom builder or the rest of the depth-map module in full.

### Gemini 4 Argon (`google/gemini-4-argon`): no concerns
BronchoTools is a well-engineered, well-tested 3D Slicer extension containing three modules (`VideoInput`, `BronchoscopicDepthMapGeneration`, and `EndoluminalPhantomBuilder`) for image-guided bronchoscopy. It is licensed under BSD 3-Clause (with CC BY 4.0 model weights), asks for user confirmation before installing `opencv-python-headless` or downloading model weights, verifies model SHA-256 checksums, uses `torch.load(..., weights_only=True)`, and requires PyTorch to be installed via Slicer's PyTorch extension rather than pip-installing `torch` directly. A minor non-blocking note is that `PyTorch` is not listed in `EXTENSION_DEPENDS` / `build_dependencies`.

🟢 Recommend merge
Not checked: Contents of the binary video file BronchoscopicDepthMapGeneration/Resources/SampleData/porcine.mkv (3 MB) and the 90 sample JPEG frames; External model weights file at https://github.com/SNRLab/Visually_Navigated_Bronchoscopy/releases/download/models-v1/6Level-ex-vivo-G_AB.pth (verified SHA-256 hash and safe weights_only=True loading in code); External Wiki documentation at https://github.com/SNRLab/SlicerBronchoTools/wiki
Questions for the author: Would you like `PyTorch` (and optionally `SlicerVMTK`) to be listed in `EXTENSION_DEPENDS` and `build_dependencies` so the Extensions Manager installs them automatically when a user installs BronchoTools, or did you intentionally keep them optional so `VideoInput` and `EndoluminalPhantomBuilder` can be installed standalone?

### GPT-6.1 Terra (`openai/gpt-6.1-terra`): needs fixes
The source includes parameter nodes, tests, sample data, and a checksum-verified model download. However, phantom generation can erase every segment in a user-selected output segmentation without a confirmation that identifies the data to be lost. The PyTorchUtils scan hint is misleading: the code checks for it but does not install torch, and tells users how to install it separately. 🔴 Do not merge yet: fix the unintended segmentation-data loss; review is also incomplete because the catalog revision and external payloads could not be verified.
Not checked: No code, build, or Slicer tests were run; no CI results were available.; The source checkout's exact commit and whether the catalog's main branch resolves to the supplied commit could not be independently verified.; The external model release, its checksum and license provenance, third-party pip dependency metadata, and the linked wiki were not accessible.; Binary sample media and image assets were not inspected, and their individual provenance was not independently verified.; No previous catalog entry, reviewed baseline, or submission checklist was available for comparison.

