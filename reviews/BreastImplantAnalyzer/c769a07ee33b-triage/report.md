# AI review: BreastImplantAnalyzer

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/lassoan/SlicerBreastImplantAnalyzer.git at commit `c769a07ee33b00cbbbed657cd28bb641accf1c82`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-12T12:05:35Z; cost $0.03

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | ok | ok | ok |
| packaging | minor | ok | ok |
| license | minor | ok | concern |
| soundness | concern | ok | minor |
| utility | ok | ok | ok |
| **overall** | needs fixes | no concerns | minor issues |

## What each reviewer says the extension does

- **deepseek**: A 3D Slicer module that estimates breast implant volume from breast MRI: the user clicks one seed inside the implant and 13 seeds outside it, and the module runs the Segment Editor "Grow from seeds" effect and reports the implant volume in cc. It targets plastic/reconstructive surgeons and researchers doing implant volume quantification.
- **flash-lite**: The BreastImplantAnalyzer extension calculates the volume of breast implants from breast MRI data with minimal user input using a grow-from-seeds segmentation approach.
- **haiku**: BreastImplantAnalyzer is a Slicer scripted module that estimates breast implant volume from breast MRI. The user clicks seed points on a volume, and the module grows a segmentation with the Grow from seeds effect and reports the volume with Segment Statistics. It is for clinical researchers and plastic surgeons who work with MRI in Slicer.

## Disagreements (start here)

### D1. Advanced "Seed Locality" slider is reset to 0 and never saved (parameter name mismatch)
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`BreastImplantAnalyzer/BreastImplantAnalyzer.py:245`](https://github.com/lassoan/SlicerBreastImplantAnalyzer/blob/c769a07ee33b00cbbbed657cd28bb641accf1c82/BreastImplantAnalyzer/BreastImplantAnalyzer.py#L245): The GUI writes the slider value into a parameter named "Threshold", but updateGUIFromParameterNode reads "SeedLocality" (lines 217-220) and setDefaultParameters always sets "SeedLocality" to "0.0" (lines 416-417). Writing "Threshold" modifies the parameter node, which fires ModifiedEvent and calls updateGUIFromParameterNode, which sets the slider back to the stored "SeedLocality" value (0.0). The user therefore cannot change Seed Locality at all, even though the module help text (line 29) and the UI tooltip tell users to increase it when the segmentation leaks. The setting is also never persisted in the scene.
  ```
      self._parameterNode.SetNodeReferenceID("InputVolume", self.ui.inputSelector.currentNodeID)
      self._parameterNode.SetParameter("Threshold", str(self.ui.seedLocalitySliderWidget.value))
  ```
  Suggestion: Use the same parameter name in both directions (e.g. SetParameter("SeedLocality", ...) at line 246) and verify the slider keeps its value after moving it.
- **haiku** (minor, high confidence, quote verified) [`BreastImplantAnalyzer/BreastImplantAnalyzer.py:246`](https://github.com/lassoan/SlicerBreastImplantAnalyzer/blob/c769a07ee33b00cbbbed657cd28bb641accf1c82/BreastImplantAnalyzer/BreastImplantAnalyzer.py#L246): updateParameterNodeFromGUI writes the slider value to parameter 'Threshold', but updateGUIFromParameterNode reads 'SeedLocality' and setDefaultParameters initialises 'SeedLocality'. The user's chosen seed locality is therefore never restored after the scene is saved and reloaded, and the 'Threshold' key is unused.
  ```
  self._parameterNode.SetParameter("Threshold", str(self.ui.seedLocalitySliderWidget.value))
  ```
  Suggestion: Use SetParameter("SeedLocality", ...) so that the value written matches the one read at line 217.

### D2. No license file for the extension; README only references the Slicer license
partial; category license; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (minor, medium confidence, quote verified) [`README.md:63`](https://github.com/lassoan/SlicerBreastImplantAnalyzer/blob/c769a07ee33b00cbbbed657cd28bb641accf1c82/README.md#L63): The extension distributes a patient breast MRI as sample data, but neither the README nor the module states where it came from, that it is de-identified, or under which terms it may be redistributed. Users and the index cannot verify that distribution of this image is permitted.
  ```
  ## Sample Data
  A sample breast MRI has been included for testing purposes. The implants are 350cc bilaterally, although the left implant has a leak.
  ```
  Suggestion: Add a short provenance/de-identification statement and the license under which the sample image is distributed.
- **haiku** (major, medium confidence, quote verified) [`README.md:69`](https://github.com/lassoan/SlicerBreastImplantAnalyzer/blob/c769a07ee33b00cbbbed657cd28bb641accf1c82/README.md#L69): The repository contents shown include no LICENSE file. README.md lines 69-70 say the extension 'uses the Slicer license' through a link, which does not clearly grant redistribution terms for the extension's own code. The reviewer cannot confirm the license from the files provided. This should be confirmed before the extension is distributed through the index.
  ```
  ## License
  This extension uses the Slicer license (https://github.com/Slicer/Slicer/blob/master/License.txt)
  ```
  Suggestion: Add a LICENSE file to the source repository with explicit terms (for example the Slicer/BSD-style text), and state the license of the bundled sample MRI data.

### D3. Rating of license
rating dispute; category license; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern

### D4. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: minor (concern, ok, minor)**
Ratings: deepseek concern, flash-lite ok, haiku minor


## Findings from some reviewers

### Contrast handling assumes a display node and a boolean return value
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`BreastImplantAnalyzer/BreastImplantAnalyzer.py:385`](https://github.com/lassoan/SlicerBreastImplantAnalyzer/blob/c769a07ee33b00cbbbed657cd28bb641accf1c82/BreastImplantAnalyzer/BreastImplantAnalyzer.py#L385): isOriginalContrastAvailable returns None or "" instead of a bool when the attributes are absent, and that value is passed to self.ui.contrastButton.setChecked(...) at line 233, which can raise a TypeError in PyQt depending on version. setAutoContrast (line 390) calls volumeNode.GetDisplayNode() without checking for None, so toggling the button for a volume without a display node (or programmatically with no input volume) raises AttributeError instead of reporting a clear error.
  ```
        originalWindow = volumeNode.GetAttribute("BreastImplantAnalyzer.OriginalWindow")
        originalLevel = volumeNode.GetAttribute("BreastImplantAnalyzer.OriginalLevel")
        return originalWindow and originalLevel
  ```
  Suggestion: Return bool(originalWindow and originalLevel) and guard GetDisplayNode() for None.

### Each run leaves an extra segmentation node in the scene
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`BreastImplantAnalyzer/BreastImplantAnalyzer.py:436`](https://github.com/lassoan/SlicerBreastImplantAnalyzer/blob/c769a07ee33b00cbbbed657cd28bb641accf1c82/BreastImplantAnalyzer/BreastImplantAnalyzer.py#L436): computeImplantVolumeCc creates and adds a new segmentation node on every call and only removes the temporary segment editor node (line 485); the previous run's segmentation stays in the scene. Repeated measurements accumulate nodes named "Segmentation", making it unclear which result belongs to the displayed volume and cluttering saved scenes.
  ```
      segmentationNode = slicer.vtkMRMLSegmentationNode()
      slicer.mrmlScene.AddNode(segmentationNode)
  ```
  Suggestion: Remove the previous self.segmentationNode before creating a new one, or reuse it.
- **haiku** (minor, medium confidence, quote verified) [`BreastImplantAnalyzer/BreastImplantAnalyzer.py:436`](https://github.com/lassoan/SlicerBreastImplantAnalyzer/blob/c769a07ee33b00cbbbed657cd28bb641accf1c82/BreastImplantAnalyzer/BreastImplantAnalyzer.py#L436): computeImplantVolumeCc adds a segmentation node to the scene and keeps it (self.segmentationNode) after computing the result. The segmentation editor widget is also created and never deleted. Repeated runs accumulate nodes in the user's scene, which can affect saved scenes.
  ```
  segmentationNode = slicer.vtkMRMLSegmentationNode()
        slicer.mrmlScene.AddNode(segmentationNode)
        segmentationNode.CreateDefaultDisplayNodes() # only needed for display
  ```
  Suggestion: Document the retained node, remove the previous one on each run, or have the caller control its lifetime.

### Module test is disabled and dependencies are not declared
minor; utility; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`BreastImplantAnalyzer/Testing/Python/CMakeLists.txt:2`](https://github.com/lassoan/SlicerBreastImplantAnalyzer/blob/c769a07ee33b00cbbbed657cd28bb641accf1c82/BreastImplantAnalyzer/Testing/Python/CMakeLists.txt#L2): Testing/Python/CMakeLists.txt has the only test registration commented out. The module code uses SampleData and SegmentStatistics but parent.dependencies is empty, so a user or test runner may not load these modules first.
  ```
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Enable a test that runs without the network, or document why it is disabled. Declare SegmentStatistics and SampleData dependencies in parent.dependencies.

### Observers removed in exit() are never re-added on re-entering the module
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`BreastImplantAnalyzer/BreastImplantAnalyzer.py:138`](https://github.com/lassoan/SlicerBreastImplantAnalyzer/blob/c769a07ee33b00cbbbed657cd28bb641accf1c82/BreastImplantAnalyzer/BreastImplantAnalyzer.py#L138): exit() calls removeObservers(), which drops the scene observers added in setup() (StartCloseEvent, EndCloseEvent, EndImportEvent, lines 115-117) and the parameter-node observer. enter() only calls selectParameterNode(), and setParameterNode returns early when the node is unchanged (lines 179-181), so after the user leaves and re-enters the module the GUI no longer follows parameter-node changes and scene close/import is no longer handled (stale self._parameterNode pointing at a closed scene).
  ```
    def enter(self):
      self.selectParameterNode()
  
    def exit(self):
      self.stopFiducialPlacement()
      self.removeObservers()
  ```
  Suggestion: Re-add the scene and parameter-node observers in enter(), or move removeObservers() to cleanup() only.

### Sample data, icon and screenshot URLs point to a different GitHub account than the catalog source
minor; packaging; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`BreastImplantAnalyzer/BreastImplantAnalyzer.py:42`](https://github.com/lassoan/SlicerBreastImplantAnalyzer/blob/c769a07ee33b00cbbbed657cd28bb641accf1c82/BreastImplantAnalyzer/BreastImplantAnalyzer.py#L42): The catalog entry points to github.com/lassoan/SlicerBreastImplantAnalyzer, but the sample data (line 42), the module documentation link (line 30) and EXTENSION_ICONURL/EXTENSION_SCREENSHOTURLS (CMakeLists.txt lines 11-12) point to github.com/lancelevine. The sample data registration and the automated test (SampleData.downloadSample('MRBreastImplant'), line 547) therefore depend on that other repository staying available; if it is renamed or removed, the sample data and the test break. The SHA256 checksum at line 46 does protect against tampered content.
  ```
          uris='https://github.com/lancelevine/SlicerBreastImplantAnalyzer/raw/master/SampleData/MRBreastImplant.nrrd',
  ```
  Suggestion: Host the sample data and images in the catalog source repository (or a release asset) and update the URLs.

### Segmentation runs on the GUI thread with processEvents and no progress reporting
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`BreastImplantAnalyzer/BreastImplantAnalyzer.py:285`](https://github.com/lassoan/SlicerBreastImplantAnalyzer/blob/c769a07ee33b00cbbbed657cd28bb641accf1c82/BreastImplantAnalyzer/BreastImplantAnalyzer.py#L285): The "Grow from seeds" preview and apply (lines 481-482) plus SegmentStatistics run synchronously in the markup callback on the main thread. On a full breast MRI this freezes the UI for the duration of the computation, and processEvents() re-enters the Qt event loop from inside a VTK observer callback, which can allow the user to start another run or close the scene mid-computation.
  ```
          self.ui.resultLabel.text = "Calculating implant volume..."
          slicer.app.processEvents()
  ```
  Suggestion: Run the computation in a CLI or a worker thread with a progress dialog, or at minimum disable the Start button while computing.

### No clinical-use disclaimer
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`README.md:2`](https://github.com/lassoan/SlicerBreastImplantAnalyzer/blob/c769a07ee33b00cbbbed657cd28bb641accf1c82/README.md#L2): The tool produces a measurement used for surgical planning, and the README cites a validation paper, but there is no statement that it is a research tool and not a certified medical device. This is a documentation gap, not a defect.
  ```
  A 3D Slicer extension for analyzing breast implants. Current functionality includes volume calculation.
  ```
  Suggestion: Add a short research-use-only disclaimer to the README and the module help text.

### Source revision is a moving branch
info; packaging; raised by haiku
- **haiku** (info, high confidence, quote no quote) no file cited: The catalog entry pins scm_revision to 'master', so the reviewed code can change without a catalog update. This is allowed by policy but means this review covers only the state of the repo at the time reviewed.
  Suggestion: Pin scm_revision to a specific commit on the next update.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Small, self-contained scripted module with no network transmission of user data, no package installation, no eval/exec and no bundled binaries beyond documentation images. Sample data is downloaded only on user request and is checksum-verified. License terms are stated in the README (Slicer BSD). The three admission requirements are met, so 🟢 Recommend merge. Non-blocking defects: the Advanced "Seed Locality" slider is effectively unusable because the GUI writes parameter "Threshold" while the GUI update reads "SeedLocality" and resets the slider to 0; observers are removed in exit() and never re-added in enter(); contrast handling assumes a display node and a boolean return value.
Not checked: The exact source revision: the catalog entry uses scm_revision "master" (a moving branch), so the snapshot I reviewed may not equal commit c769a07ee33b00cbbbed657cd28bb641accf1c82.; SampleData/MRBreastImplant.nrrd: the file was reported as a 3 MB binary I could not read, and it did not appear in the repository listing I could access, so I could not confirm it is present or inspect its header/metadata.; Binary files (BreastImplantAnalyzer.png, Screenshot01.PNG, img/*.PNG, Resources/Icons/*.png) were not inspected.; Upstream repository history, issue tracker and maintenance activity; only the single snapshot was available.; CI/build results for this extension on the Slicer build farm.; The standalone installer distributed at breastimplantanalyzer.com, which is outside this repository.
Questions for the author: Is SampleData/MRBreastImplant.nrrd committed to the repository, and is the sample MRI de-identified and redistributable?; Why do the sample-data, icon and screenshot URLs point to the lancelevine account while the catalog source is lassoan?; Was the Seed Locality slider intended to be stored under "SeedLocality" rather than "Threshold"?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
The BreastImplantAnalyzer extension is a well-structured and sound quantification module for 3D Slicer. All code adheres to Slicer standards, including proper observer management, parameter node usage, unit testing, and sample data registration. Packaging and build configuration are correct, and no safety or environment concerns were identified. 🟢 Recommend merge.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
I read the CMake files, the full module code through line 574, and the README. I found no network, telemetry, subprocess, pickle/eval, or pip install behaviour. The sample-data download is registered with a SHA256 checksum. The main gaps are the lack of a LICENSE file in the source repo (the README only links to the Slicer license), a parameter-node key mismatch that stops the seed-locality setting from being restored, and the entry pinning to the "master" branch. No blocking safety issue was found. The overall verdict is minor issues, pending confirmation of the license file.
Not checked: The exact scm_revision commit was not resolved; the review used the repository files supplied with the entry.; SampleData/MRBreastImplant.nrrd (3 MB) was not readable and its checksum was not verified.; Icon and UI file contents (Resources/Icons, Resources/UI/BreastImplantAnalyzer.ui) were not read.; No Slicer runtime or build was run, so the module's loading and the test's expected volume (352.6 cc) were not checked.; External URLs (the lancelevine GitHub repo and breastimplantanalyzer.com) were not accessed; the publication link was not verified.

