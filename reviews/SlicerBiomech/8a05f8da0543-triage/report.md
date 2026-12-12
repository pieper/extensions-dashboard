# AI review: SlicerBiomech

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/jmhuie/SlicerBiomech.git at commit `8a05f8da0543685658ba626a44e58b833b3b0621`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-06T01:22:46Z; cost $0.05

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | ok | concern |
| environment | minor | ok | ok |
| packaging | ok | ok | minor |
| license | ok | ok | ok |
| soundness | concern | ok | concern |
| utility | ok | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: SlicerBiomech bundles four research modules for comparative-biomechanics work on 3D specimen data: SegmentGeometry (second moment of area / cross-sectional properties), DentalDynamics (lever-mechanics tooth stress and bite force), FractalDimension (3D box-counting fractal dimension of a segment) and SaveImageStack (export a volume as an image stack). Its users are morphologists and paleontologists, not clinicians.
- **flash-lite**: SlicerBiomech is a 3D Slicer extension that provides tools for calculating biomechanical traits and properties from 3D specimen data, including cross-sectional geometry properties (SegmentGeometry), vertebrate jaw function and tooth stress (Dental Dynamics), fractal dimension analysis, and volume stack exporting.
- **haiku**: SlicerBiomech is a Slicer extension bundling four scripted modules (SegmentGeometry, DentalDynamics, FractalDimension, SaveImageStack) for biomechanical and morphometric measurements on 3D specimen segmentations and volumes. It is intended for morphologists and biomechanics researchers who install it through the Extensions Manager.

## Disagreements (start here)

### D1. FractalDimension.enter() references an undefined attribute and raises
single; category soundness; raised by haiku; outcome after cross-examination: **not re-checked**
- **haiku** (major, high confidence, quote verified) [`FractalDimension/FractalDimension.py:165`](https://github.com/jmhuie/SlicerBiomech/blob/8a05f8da0543685658ba626a44e58b833b3b0621/FractalDimension/FractalDimension.py#L165): enter() is called every time the module is opened. It accesses self.segmentationSelector, which is never defined on the widget; the selector is stored as self.ui.segmentationSelector. This raises AttributeError on every module entry, so the default segmentation selection never works.
  ```
  if self.segmentationSelector.currentNode() is None:
  ```
  Suggestion: Use self.ui.segmentationSelector in enter() and guard for a missing widget.

### D2. eval() of a scene-persisted parameter string allows code execution from a shared .mrml file
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`DentalDynamics/DentalDynamics.py:374`](https://github.com/jmhuie/SlicerBiomech/blob/8a05f8da0543685658ba626a44e58b833b3b0621/DentalDynamics/DentalDynamics.py#L374): The "Segments" and "FlipSegments" parameters are written as str() of a tuple (lines 552 and 581) and stored in the module's vtkMRMLScriptedModuleNode, which is saved inside the .mrml scene. When a user opens a scene received from a colleague or downloaded from a data repository and then opens the DentalDynamics module, updateGUIFromParameterNode() eval()s whatever string that node contains, so a crafted scene can execute arbitrary Python in the user's Slicer process. This is an unsafe-deserialization path from untrusted data, not just a style issue.
  ```
  self.ui.SegmentSelectorWidget.setSelectedSegmentIDs(eval(self._parameterNode.GetParameter("Segments")))
  ```
  Suggestion: Store the segment IDs as a JSON list (json.dumps/json.loads) or as a comma-separated string and parse it, and wrap the parse in try/except so a malformed value cannot break the GUI.
- **haiku** (major, high confidence, quote verified) [`DentalDynamics/DentalDynamics.py:374`](https://github.com/jmhuie/SlicerBiomech/blob/8a05f8da0543685658ba626a44e58b833b3b0621/DentalDynamics/DentalDynamics.py#L374): DentalDynamics reads the 'Segments' and 'FlipSegments' parameter strings from the parameter node and passes them to eval(). Parameter nodes are restored from saved .mrb scene files, which users share. A crafted scene with a malicious parameter value would execute arbitrary Python when the module GUI updates. The value is only written by the module as str() of a list, so ast.literal_eval or parsing would be sufficient.
  ```
  self.ui.SegmentSelectorWidget.setSelectedSegmentIDs(eval(self._parameterNode.GetParameter("Segments")))
  ```
  Suggestion: Replace eval with ast.literal_eval (or store the list as JSON) for both 'Segments' and 'FlipSegments' (lines 374 and 402).

### D3. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D4. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern


## Findings from some reviewers

### FractalDimension runs a long box-counting loop on the GUI thread with no progress or cancellation
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`FractalDimension/FractalDimension.py:141`](https://github.com/jmhuie/SlicerBiomech/blob/8a05f8da0543685658ba626a44e58b833b3b0621/FractalDimension/FractalDimension.py#L141): onFD() (lines 279-515) exports a labelmap, then loops 20 subdivisions over the full volume with nested np.dsplit/hsplit/vsplit and np.any per cube, twice, all inside the button-click slot. For a large CT segment this blocks the Slicer UI for a long time with no progress bar and no way to cancel, and the user may think Slicer has hung. It also assumes a segmentation node is selected (line 303-307 dereferences currentNode() without a None check) and that the segment name equals the segmentation node name.
  ```
  self.ui.Volume.connect("clicked(bool)", self.onFD)
  ```
  Suggestion: Move the computation into the logic class, run it with a progress dialog (or a CLI/worker), add a None check on the segmentation selector, and use the selected segment ID instead of matching by name.

### Log file silently overwritten and output directory not validated
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`SaveImageStack/SaveImageStack.py:336`](https://github.com/jmhuie/SlicerBiomech/blob/8a05f8da0543685658ba626a44e58b833b3b0621/SaveImageStack/SaveImageStack.py#L336): process() opens '<exportPath>/<filename>_log.txt' in write mode without checking for an existing file, so any prior log with that name is overwritten. The image stack is written to a directory that may already contain files with the same prefix, with no confirmation.
  ```
  with open(meta_path, "w") as file:
  ```
  Suggestion: Warn or refuse when the log or stack directory already exists, or append a timestamp.

### Module tests call a registerSampleData() that does not exist and download samples that are not registered
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`SaveImageStack/SaveImageStack.py:423`](https://github.com/jmhuie/SlicerBiomech/blob/8a05f8da0543685658ba626a44e58b833b3b0621/SaveImageStack/SaveImageStack.py#L423): SaveImageStack.py has no registerSampleData function (the startupCompleted connection is commented out at line 48) and no "SaveImageStack1" sample is registered anywhere, so the built-in unittest raises NameError. FractalDimension.py:623 has the same call with its registerSampleData body commented out, and its test then calls logic.process(inputVolume, outputVolume, threshold, True) with a signature that does not match. The ctest entries therefore cannot pass, so CI gives no signal about these modules.
  ```
  import SampleData
  
  registerSampleData()
  inputVolume = SampleData.downloadSample("SaveImageStack1")
  ```
  Suggestion: Either register real sample data and write a test that exercises the actual process() signature, or remove the placeholder test bodies so the registered unittest is meaningful.

### Research-only, not-for-clinical-use terms are not stated to users
minor; utility; raised by haiku
- **haiku** (minor, low confidence, quote verified) [`README.md:6`](https://github.com/jmhuie/SlicerBiomech/blob/8a05f8da0543685658ba626a44e58b833b3b0621/README.md#L6): The license states the software is for research purposes only and clinical applications are not recommended. The README and module help text do not include this disclaimer, which matters for the DentalDynamics bite-force and tooth-stress outputs that some users may interpret clinically.
  ```
  This is the repository for the SlicerBiomech extension for <a href="https://slicer.org/" target ="_blank">3D Slicer</a>.
  ```
  Suggestion: Add a short research-use disclaimer to README and the module helpText.

### SaveImageStack crashes when the volume selector is cleared
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`SaveImageStack/SaveImageStack.py:189`](https://github.com/jmhuie/SlicerBiomech/blob/8a05f8da0543685658ba626a44e58b833b3b0621/SaveImageStack/SaveImageStack.py#L189): BitChanger is connected to currentNodeChanged, which also fires when the user clears the selector; currentNode() is then None and arrayFromVolume(None) raises, producing a traceback in the console. Also, nslice is only assigned for the three recognised axis strings, so an unexpected axis value would raise UnboundLocalError later in process().
  ```
  inputVolume = self.ui.inputSelector.currentNode()
  VolumeArray = slicer.util.arrayFromVolume(inputVolume)
  ```
  Suggestion: Return early when inputVolume is None, and initialise nslice (or raise a clear ValueError) for unknown axis values.

### SaveImageStack test calls process() with a wrong signature
minor; soundness; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`SaveImageStack/SaveImageStack.py:441`](https://github.com/jmhuie/SlicerBiomech/blob/8a05f8da0543685658ba626a44e58b833b3b0621/SaveImageStack/SaveImageStack.py#L441): The test calls logic.process(inputVolume, outputVolume, threshold, True), but process() takes (inputVolume, axisIndex, exportPath, filename, fileformat, progressCallback). The test also references a SampleData dataset and threshold assertions copied from another module, so it would fail if run.
  ```
  logic.process(inputVolume, outputVolume, threshold, True)
  ```
  Suggestion: Rewrite the test for the real SaveImageStack API, or remove it and enable a working test.

### SaveImageStack.process() fails with UnboundLocalError when no progressCallback is given
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`SaveImageStack/SaveImageStack.py:369`](https://github.com/jmhuie/SlicerBiomech/blob/8a05f8da0543685658ba626a44e58b833b3b0621/SaveImageStack/SaveImageStack.py#L369): toContinue is only assigned inside the `if progressCallback:` branch, so any call without a callback (batch/scripted use, which the logic class is explicitly meant to support) raises UnboundLocalError on the first slice instead of exporting. The GUI path happens to pass a callback, so this only bites scripted users.
  ```
  for i in range(nslice):
    if progressCallback:
      toContinue = progressCallback(i/nslice)
    if not toContinue:
      raise ValueError("User requested cancel")
  ```
  Suggestion: Initialise `toContinue = True` before the loop or guard the check with `if progressCallback and not toContinue:`.

### Unfinished and leftover code in FractalDimension
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`FractalDimension/FractalDimension.py:579`](https://github.com/jmhuie/SlicerBiomech/blob/8a05f8da0543685658ba626a44e58b833b3b0621/FractalDimension/FractalDimension.py#L579): The module has an empty run() method that references tableNode and an undefined registerSampleData in tests. onFD() prints full label arrays and includes duplicated padArray and fractal-dimension calculations, which are debug artifacts that slow down large volumes and clutter the console.
  ```
  def run(self,tableNode):
  ```
  Suggestion: Remove dead code and debug prints, and make the test functional or disable it explicitly.

### imageio installed into Slicer's shared Python environment without user confirmation
minor; environment; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified, other lines) [`SaveImageStack/SaveImageStack.py:226`](https://github.com/jmhuie/SlicerBiomech/blob/8a05f8da0543685658ba626a44e58b833b3b0621/SaveImageStack/SaveImageStack.py#L226): Clicking Apply in SaveImageStack silently pip-installs imageio into the Slicer Python environment shared by all extensions. imageio declares numpy and pillow dependencies, so pip may upgrade or otherwise modify packages Slicer bundles, affecting users who never open this module. There is no confirmation dialog and no version pin.
  ```
  try:
      import imageio
  except ModuleNotFoundError:
    slicer.util.pip_install("imageio")
    import imageio
  ```
  Suggestion: Ask the user before installing (e.g. slicer.util.confirmOkCancelDisplay) or avoid the dependency entirely by writing slices with vtkMRMLVolumeNode save / slicer.util.saveNode or Slicer's own image writers.
- **haiku** (minor, medium confidence, quote verified, other lines) [`SaveImageStack/SaveImageStack.py:226`](https://github.com/jmhuie/SlicerBiomech/blob/8a05f8da0543685658ba626a44e58b833b3b0621/SaveImageStack/SaveImageStack.py#L226): SaveImageStack installs the imageio package into Slicer's Python environment when Save is pressed and the import fails. The install is not confirmed with the user and imageio is not declared as a dependency. This is not at import or startup, so the impact is limited.
  ```
  try:
    import imageio
  except ModuleNotFoundError:
    slicer.util.pip_install("imageio")
  ```
  Suggestion: Ask the user for consent (or use a Slicer-provided dependency) before pip install.

### FractalDimension and SaveImageStack are undocumented and unlisted in the README
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`README.md:22`](https://github.com/jmhuie/SlicerBiomech/blob/8a05f8da0543685658ba626a44e58b833b3b0621/README.md#L22): The extension ships four modules but the README, Docs/ and Tutorials/ only describe SegmentGeometry and DentalDynamics. FractalDimension (category "SlicerBiomech.Alpha") and SaveImageStack have no documentation, no tutorial and no sample data, so users cannot tell what they do or how to use them.
  ```
  * [**SegmentGeometry:**](https://github.com/jmhuie/SlicerBiomech/tree/main/Docs/SegmentGeometry) Iterates slice-by-slice through a segment to calculate the second moment of area and other cross-sectional properties. Results are exported to a table and plotted for quick visualizations. Inputs are a segmentation node and volume node, but the module can be used to analyze 3D models imported from outside 3D Slicer. Formerly included in the SegmentGeometry extension.
  * [**Dental Dynamics:**](https://github.com/jmhuie/SlicerBiomech/tree/main/Docs/DentalDynamics) Uses simple lever mechanics to automate tooth stress calculations for modeling tooth function. Results can be exported and analyzed with the functional homodonty framework.
  ```
  Suggestion: Add short README/Docs entries for FractalDimension and SaveImageStack, or mark them clearly as experimental.

### Hard-coded layout IDs 166 and 666 registered at startup
info; soundness; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`SegmentGeometry/SegmentGeometry.py:86`](https://github.com/jmhuie/SlicerBiomech/blob/8a05f8da0543685658ba626a44e58b833b3b0621/SegmentGeometry/SegmentGeometry.py#L86): SegmentGeometry registers layout 666 and DentalDynamics registers layout 166 (DentalDynamics.py:60) from startupCompleted handlers. Fixed numeric IDs can collide with other extensions that pick the same number, silently replacing their layout. Slicer's convention is to allocate IDs from the extension's own range or use the layout manager's next free ID.
  ```
  layoutManager.layoutLogic().GetLayoutNode().AddLayoutDescription(666, customLayout)
  ```
  Suggestion: Use a documented free ID range for the extension or query the layout node for an unused ID before adding.

### README claims SegmentEditorExtraEffects is installed automatically but it is not a dependency
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`README.md:42`](https://github.com/jmhuie/SlicerBiomech/blob/8a05f8da0543685658ba626a44e58b833b3b0621/README.md#L42): CMakeLists.txt:13 declares only `set(EXTENSION_DEPENDS "SlicerMorph")`, matching the catalog entry, so SegmentEditorExtraEffects is not installed automatically as the README states. Users following the tutorial may look for effects that are absent.
  ```
  The following extensions are automatically installed with SlicerBiomech. Although SlicerBiomech does not directly rely on these extensions, they provide a suite a of tools for importing, visualizing, and segmenting 3D specimen data that are useful for users of SlicerBiomech.
  * [**SlicerMorph:**](https://github.com/SlicerMorph/SlicerMorph) Streamlines digital morphology research by enabling effortless data import, visualization, measurement, annotation, and geometric morphometric analysis on 3D data
  * [**SegmentEditorExtraEffects:**](https://github.com/lassoan/SlicerSegmentEditorExtraEffects) Provides additional segmentation effects and utilities.
  ```
  Suggestion: Either add SegmentEditorExtraEffects to EXTENSION_DEPENDS and the catalog build_dependencies, or correct the README to list it under recommended manual installs.

### Sample data downloaded from GitHub releases without checksums
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`DentalDynamics/DentalDynamics.py:87`](https://github.com/jmhuie/SlicerBiomech/blob/8a05f8da0543685658ba626a44e58b833b3b0621/DentalDynamics/DentalDynamics.py#L87): All five registered sample datasets (DentalDynamics.py:87,104,119 and SegmentGeometry.py:107,116) are fetched from the author's GitHub releases with the checksum lines commented out, so a replaced or corrupted release asset would be loaded silently. The data is not executable, so the risk is limited to wrong/corrupted input, but checksums are cheap to add.
  ```
  uris="https://github.com/jmhuie/SlicerBiomech/releases/download/SampleData/USNM279384_Aneides_lugubris_skull.nrrd",
  fileNames="USNM279384_Aneides_lugubris_skull.nrrd",
  # Checksum to ensure file integrity. Can be computed by this command:
  #  import hashlib; print(hashlib.sha256(open(filename, "rb").read()).hexdigest())
  #checksums="SHA256:998cb522173839c78657f4bc0ea907cea09fd04e44601f17c82ea27927937b95",
  ```
  Suggestion: Fill in the SHA256 checksums for each sample dataset.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Well-documented research extension (docs, tutorials, sample data, a published citation for SegmentGeometry) with a permissive Slicer-style license and a catalog entry that matches the CMake dependency. Two things should be fixed before merge: `eval()` of a parameter-node string in DentalDynamics (a scene file can carry arbitrary Python that runs when the module is opened), and an unconfirmed `pip_install("imageio")` into Slicer's shared Python environment. Several ordinary bugs (unbound `toContinue` in SaveImageStack, tests calling a nonexistent `registerSampleData`, heavy work on the GUI thread in FractalDimension) are non-blocking but worth fixing. 🔴 Do not merge yet: fix the `eval()` deserialization path.
Not checked: The exact source revision: the catalog entry pins scm_revision "main" (a moving branch), so the code I read is the current tip of main, not a fixed commit; I could not resolve commit 8a05f8da0543685658ba626a44e58b833b3b0621.; Contents of the .ui files and the exact resource file names referenced by the module CMakeLists.txt (I only saw folder listings, not the file names inside Resources/UI and Resources/Icons).; Whether the extension actually builds and loads in Slicer; no build or CI result was available to me.; The sample-data release assets on GitHub (existence, size, integrity) and the licensing/usage terms of the MorphoSource specimen scans used as demo data.; The full bodies of SegmentGeometry.py (2736 lines) and DentalDynamics.py (2169 lines): I read the module/widget setup, sample-data registration, parameter-node handling and the Apply paths, and searched both files for eval/exec/pickle/subprocess/os.system/file writes, but did not review every numeri; Whether the numerical results (second moment of area, tooth stress, fractal dimension) are correct; I did not validate the algorithms against reference values.
Questions for the author: Can the "Segments"/"FlipSegments" parameter-node values be stored as JSON instead of a Python tuple literal so eval() can be removed?; Is imageio strictly needed in SaveImageStack, or can the slices be written with Slicer's own volume writers to avoid installing into the shared Python environment?; Should SegmentEditorExtraEffects be added to EXTENSION_DEPENDS, or should the README be corrected?; Are FractalDimension and SaveImageStack intended for release, and can they get at least a short documentation page and a working test?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
SlicerBiomech is a well-structured and documented 3D Slicer extension offering specialized tools for biomechanical analysis (SegmentGeometry, Dental Dynamics, FractalDimension, and SaveImageStack). The code adheres to Slicer conventions, uses correct licensing, packages its modules properly via CMake, and handles optional dependencies safely. All inspection criteria are satisfied.
Not checked: DentalDynamics/DentalDynamics.py; SegmentGeometry/SegmentGeometry.py

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I reviewed the catalog entry, CMake files, the s4ext, LICENSE, README/docs, and the SaveImageStack and FractalDimension modules in full, plus targeted searches of DentalDynamics.py and SegmentGeometry.py. I found no malicious or network-exfiltrating code and no import-time installs. The main concern is an eval() of scene-stored parameter strings in DentalDynamics, plus several soundness bugs (a broken attribute reference in FractalDimension.enter, a broken SaveImageStack test). The license is the 3D Slicer BSD-style agreement, which permits distribution. I could not run the modules or read the two large DentalDynamics/SegmentGeometry files in full, so the verdict is provisional.
Not checked: DentalDynamics/DentalDynamics.py (about 2,169 lines) and SegmentGeometry/SegmentGeometry.py (about 2,700 lines) were only searched for risky patterns, not read in full.; The large binary PNGs and the referenced screenshot URLs were not inspected.; The SlicerMorph dependency and the SurfaceWrapSolidify recommendation were not verified against upstream.; No modules were run; the eval() exploit path and the FractalDimension enter() failure are inferred from code reading, not reproduced.; The pinned scm_revision is 'main'; the exact commit reviewed was not confirmed as the catalog revision.

