# AI review: BreastImplantAnalyzer

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/lassoan/SlicerBreastImplantAnalyzer.git at commit `c769a07ee33b00cbbbed657cd28bb641accf1c82`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2026-12-13T05:12:17Z; cost $0.06

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | ok | ok | ok |
| packaging | minor | ok | minor |
| license | ok | ok | concern |
| soundness | minor | ok | minor |
| utility | ok | ok | ok |
| **overall** | minor issues | no concerns | minor issues |

## What each reviewer says the extension does

- **deepseek**: A 3D Slicer module that estimates breast implant volume from breast MRI by having the user click one seed inside the implant and a series of seeds outside it, then running the Segment Editor 'Grow from seeds' effect and reporting the segment volume in cc. It targets clinicians/researchers measuring implant volume (e.g. for rupture/leak assessment).
- **flash-lite**: BreastImplantAnalyzer is a 3D Slicer scripted module extension that calculates the volume of a breast implant from breast MRI data with minimal user input using seed-based segmentation and region growing.
- **haiku**: BreastImplantAnalyzer is a Slicer module that estimates breast implant volume from breast MRI. The user clicks seed points inside and outside the implant, and the module runs Grow-from-seeds segmentation and reports the volume in cc, for radiology and plastic-surgery researchers.

## Disagreements (start here)

### D1. Rating of license
rating dispute; category license; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: ok (minor, ok, ok)**
Ratings: deepseek ok, flash-lite ok, haiku concern
- haiku on re-check: **rating minor**: The repo has no LICENSE or COPYING file. A search for 'LICENSE|COPYING|Slicer license' returns only README.md:70: "This extension uses the Slicer license (https://github.com/Slicer/Slicer/blob/master/License.txt)". The module's own header (BreastImplantAnalyzer/BreastImplantAnalyzer.py lines 1-20) has no license notice, and CMakeLists.txt has no license field. The README therefore states a license by reference, which is a stated term, not a missing one. But the extension's own code has no explicit grant, and it is not clear whether 'the Slicer license' covers the extension's code or only Slicer itself. That is a documentation gap that should be fixed, not a distribution block, because the Slicer license is permissive and the extension is distributed inside Slicer's own extension catalog. The deepseek and flash-lite 'ok' ratings are a bit generous, since the terms are only pointed to, not stated. Haiku's 'concern' overstates the problem: no term prohibits distribution and none is missing outright. My rating is minor.
- flash-lite on re-check: **rating ok**: README.md lines 69-70 state: 'This extension uses the Slicer license (https://github.com/Slicer/Slicer/blob/master/License.txt)'. Under the rubric and policy, referencing or adopting standard terms like the Slicer license is acceptable.
- deepseek on re-check: **rating ok**: License terms are declared (README.md:69-70, Slicer/BSD-style license) and permit distribution of everything the extension ships; no bundled third-party material with separate or prohibiting terms was found (BreastImplantAnalyzer/CMakeLists.txt:5-13, BreastImplantAnalyzer.py:39-47). The absence of a separate LICENSE file is at most an info-level packaging nicety, so 'ok' rather than 'concern'. Not verified: the license/provenance of the downloaded sample dataset SampleData/MRBreastImplant.nrrd (not present in this checkout) and the catalog entry JSON, which is not part of this repository listing.


## Findings from some reviewers

### Each run leaves a new segmentation node and an unparented Segment Editor widget in the scene
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`BreastImplantAnalyzer/BreastImplantAnalyzer.py:436`](https://github.com/lassoan/SlicerBreastImplantAnalyzer/blob/c769a07ee33b00cbbbed657cd28bb641accf1c82/BreastImplantAnalyzer/BreastImplantAnalyzer.py#L436): computeImplantVolumeCc adds a new vtkMRMLSegmentationNode to the scene on every invocation and keeps it in self.segmentationNode, and creates a slicer.qMRMLSegmentEditorWidget that is never deleted. Repeated measurements accumulate nodes and widgets in the scene/session.
  ```
      segmentationNode = slicer.vtkMRMLSegmentationNode()
      slicer.mrmlScene.AddNode(segmentationNode)
  ```
  Suggestion: Reuse or remove the previous segmentation node before creating a new one, and delete the temporary segment editor widget.
- **haiku** (minor, medium confidence, quote verified) [`BreastImplantAnalyzer/BreastImplantAnalyzer.py:436`](https://github.com/lassoan/SlicerBreastImplantAnalyzer/blob/c769a07ee33b00cbbbed657cd28bb641accf1c82/BreastImplantAnalyzer/BreastImplantAnalyzer.py#L436): Repeated runs add a new segmentation node to the scene, and only the most recent is kept in self.segmentationNode. The old ones remain and are saved with the scene. The segment editor widget is also created and never deleted.
  ```
  segmentationNode = slicer.vtkMRMLSegmentationNode()
        slicer.mrmlScene.AddNode(segmentationNode)
  ```
  Suggestion: Remove the previous segmentation node before creating a new one, or mark the temporary node so it is not saved. Clean up the segment editor widget.

### No LICENSE file; license stated only by reference to Slicer's license
minor; license; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`README.md:69`](https://github.com/lassoan/SlicerBreastImplantAnalyzer/blob/c769a07ee33b00cbbbed657cd28bb641accf1c82/README.md#L69): README.md declares the Slicer license by reference, which permits redistribution, but the repository contains no LICENSE/LICENSE.txt file, so the grant is only discoverable through the README link.
  ```
  ## License
  This extension uses the Slicer license (https://github.com/Slicer/Slicer/blob/master/License.txt)
  ```
  Suggestion: Add the Slicer license text as a LICENSE file at the repository root.
- **haiku** (minor, medium confidence, quote verified) [`README.md:69`](https://github.com/lassoan/SlicerBreastImplantAnalyzer/blob/c769a07ee33b00cbbbed657cd28bb641accf1c82/README.md#L69): The repository contains no license file for the extension's own code, and the README statement is indirect. Users and redistributors cannot see explicit terms for the code or the bundled sample data.
  ```
  ## License
  This extension uses the Slicer license (https://github.com/Slicer/Slicer/blob/master/License.txt)
  ```
  Suggestion: Add a LICENSE file to the source repo (for example, the same permissive license as Slicer) and state it explicitly in the README.

### Referenced sample data file could not be found in the reviewed tree
minor; packaging; raised by deepseek
- **deepseek** (minor, low confidence, quote verified) [`BreastImplantAnalyzer/BreastImplantAnalyzer.py:42`](https://github.com/lassoan/SlicerBreastImplantAnalyzer/blob/c769a07ee33b00cbbbed657cd28bb641accf1c82/BreastImplantAnalyzer/BreastImplantAnalyzer.py#L42): The module downloads SampleData/MRBreastImplant.nrrd, but no SampleData directory appears in the repository listing at this revision (only the icon MRBreastImplant.png is present). If the file is genuinely absent from the canonical repository, the sample-data download and the module's own unit test will fail; I could not verify the remote URL.
  ```
        uris='https://github.com/lancelevine/SlicerBreastImplantAnalyzer/raw/master/SampleData/MRBreastImplant.nrrd',
        fileNames='MRBreastImplant.nrrd',
  ```
  Suggestion: Confirm the .nrrd exists at the URL used and, ideally, host it in the same repository the catalog entry selects.

### Sample data, icon and screenshot URLs point at a personal fork, not the reviewed repository
minor; packaging; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`BreastImplantAnalyzer/BreastImplantAnalyzer.py:42`](https://github.com/lassoan/SlicerBreastImplantAnalyzer/blob/c769a07ee33b00cbbbed657cd28bb641accf1c82/BreastImplantAnalyzer/BreastImplantAnalyzer.py#L42): The catalog entry and CMakeLists homepage point at lassoan/SlicerBreastImplantAnalyzer, but the sample-data download, module help link, icon URL and screenshot URL all reference lancelevine/SlicerBreastImplantAnalyzer. If that fork is renamed, deleted or diverges, the sample data download fails (checksum mismatch or 404) and the module's own test cannot run; the reviewed source and the downloaded payload come from different repositories. The SHA256 checksum at line 46 does prevent silent content substitution.
  ```
        uris='https://github.com/lancelevine/SlicerBreastImplantAnalyzer/raw/master/SampleData/MRBreastImplant.nrrd',
        fileNames='MRBreastImplant.nrrd',
        nodeNames='MRBreastImplant',
        thumbnailFileName=os.path.join(iconsPath, 'MRBreastImplant.png'),
        checksums = 'SHA256:4bbad3e4034005ddb06ac819bfae2ded2175838f733dfd6ee12f81787450258a'
  ```
  Suggestion: Point the sample-data URI, help link, EXTENSION_ICONURL and EXTENSION_SCREENSHOTURLS at the canonical repository that the catalog entry selects.

### Seed locality is saved under the wrong parameter name, so the setting is never restored
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`BreastImplantAnalyzer/BreastImplantAnalyzer.py:245`](https://github.com/lassoan/SlicerBreastImplantAnalyzer/blob/c769a07ee33b00cbbbed657cd28bb641accf1c82/BreastImplantAnalyzer/BreastImplantAnalyzer.py#L245): updateParameterNodeFromGUI writes the slider value to the parameter 'Threshold', while updateGUIFromParameterNode and setDefaultParameters read/write 'SeedLocality'. The user's advanced setting is therefore never persisted in the parameter node or restored when the scene is reloaded, and the GUI always shows the default 0.0.
  ```
      self._parameterNode.SetNodeReferenceID("InputVolume", self.ui.inputSelector.currentNodeID)
      self._parameterNode.SetParameter("Threshold", str(self.ui.seedLocalitySliderWidget.value))
  ```
  Suggestion: Use the same key, e.g. SetParameter("SeedLocality", ...).
- **haiku** (minor, high confidence, quote verified, other lines) [`BreastImplantAnalyzer/BreastImplantAnalyzer.py:246`](https://github.com/lassoan/SlicerBreastImplantAnalyzer/blob/c769a07ee33b00cbbbed657cd28bb641accf1c82/BreastImplantAnalyzer/BreastImplantAnalyzer.py#L246): The GUI writes the slider value to parameter 'Threshold', but the GUI reads 'SeedLocality' (line 217). The setting is therefore not restored after a scene save and reload, and the parameter 'SeedLocality' keeps its default 0.0.
  ```
  self._parameterNode.SetParameter("Threshold", str(self.ui.seedLocalitySliderWidget.value))
  ```
  Suggestion: Use the same key ('SeedLocality') for both the write in updateParameterNodeFromGUI and the read in updateGUIFromParameterNode.

### Unguarded display node and slice-widget access can raise exceptions
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`BreastImplantAnalyzer/BreastImplantAnalyzer.py:389`](https://github.com/lassoan/SlicerBreastImplantAnalyzer/blob/c769a07ee33b00cbbbed657cd28bb641accf1c82/BreastImplantAnalyzer/BreastImplantAnalyzer.py#L389): setAutoContrast calls volumeNode.GetDisplayNode() without a None check (a volume without a display node raises AttributeError inside the button slot), and onPointAddedEvent assumes the 'Red' slice widget exists; if the user changes the layout during seed placement, sliceWidget('Red') returns None and the callback fails. The ValueError raised at line 402 when original window/level are missing is also not caught by onContrastButton.
  ```
    def setAutoContrast(self, enable, volumeNode):
      displayNode = volumeNode.GetDisplayNode()
  ```
  Suggestion: Guard against missing display node / slice widget and report the error with slicer.util.errorDisplay instead of raising from a Qt slot.

### exit() removes all observers and they are never re-added on re-entering the module
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`BreastImplantAnalyzer/BreastImplantAnalyzer.py:141`](https://github.com/lassoan/SlicerBreastImplantAnalyzer/blob/c769a07ee33b00cbbbed657cd28bb641accf1c82/BreastImplantAnalyzer/BreastImplantAnalyzer.py#L141): exit() calls self.removeObservers(), which also drops the scene observers added in setup() (StartCloseEvent/EndCloseEvent/EndImportEvent) and the parameter-node observer. setup() is only called once, so after the user leaves and re-enters the module, onSceneStartClose no longer runs and self._parameterNode can keep pointing at a node deleted by a scene close, leading to exceptions or stale GUI state.
  ```
    def exit(self):
      self.stopFiducialPlacement()
      self.removeObservers()
  ```
  Suggestion: Only remove the fiducial observer in exit(), or re-add the scene/parameter-node observers in enter().

### Metadata and sample-data URLs point to a different GitHub account than scm_url
info; packaging; raised by haiku
- **haiku** (info, medium confidence, quote verified) [`CMakeLists.txt:11`](https://github.com/lassoan/SlicerBreastImplantAnalyzer/blob/c769a07ee33b00cbbbed657cd28bb641accf1c82/CMakeLists.txt#L11): The icon, screenshot, and sample-data URIs (line 42 of the .py) use lancelevine/..., while scm_url is lassoan/SlicerBreastImplantAnalyzer. If the lancelevine repo is moved or removed, the store listing and sample download break.
  ```
  set(EXTENSION_ICONURL "https://raw.githubusercontent.com/lancelevine/SlicerBreastImplantAnalyzer/master/BreastImplantAnalyzer.png")
  ```
  Suggestion: Confirm that the lancelevine repo is maintained, or host the assets under the source repo.

### Module self-test is not registered with CTest; no clinical-use disclaimer
info; utility; raised by haiku
- **haiku** (info, medium confidence, quote verified) [`BreastImplantAnalyzer/Testing/Python/CMakeLists.txt:2`](https://github.com/lassoan/SlicerBreastImplantAnalyzer/blob/c769a07ee33b00cbbbed657cd28bb641accf1c82/BreastImplantAnalyzer/Testing/Python/CMakeLists.txt#L2): The only automated test is the runtime unittest in BreastImplantAnalyzer.py. The CTest registration is commented out. The helpText and README do not say whether the output is validated for clinical use.
  ```
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Enable the test registration and add a research-use-only note.

### No research-use/clinical disclaimer
info; utility; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`README.md:59`](https://github.com/lassoan/SlicerBreastImplantAnalyzer/blob/c769a07ee33b00cbbbed657cd28bb641accf1c82/README.md#L59): The module produces a quantitative measurement from clinical MRI that could be used for implant sizing or rupture assessment, but neither the README nor the module help text states that results must be verified and are not a substitute for clinical judgement.
  ```
  12. The final volume calculation is then presented. Examine the implant in the viewports to ensure it looks right and the algorithm ran properly.
  ```
  Suggestion: Add a short disclaimer that the tool is for research/assistive use and results should be verified by a clinician.

### Segmentation runs synchronously on the GUI thread
info; soundness; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`BreastImplantAnalyzer/BreastImplantAnalyzer.py:480`](https://github.com/lassoan/SlicerBreastImplantAnalyzer/blob/c769a07ee33b00cbbbed657cd28bb641accf1c82/BreastImplantAnalyzer/BreastImplantAnalyzer.py#L480): 'Grow from seeds' preview/apply is executed inside the fiducial callback after slicer.app.processEvents(); on large MRI volumes the UI will freeze with no progress bar or cancel option.
  ```
      effect.setParameter("Seed locality", seedLocality)
      effect.self().onPreview()
      effect.self().onApply()
  ```
  Suggestion: Run the computation with a progress dialog or in a CLI/worker thread.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): minor issues
Small, self-contained scripted module. No network transmission of user data, no package installation, no eval/exec, no file deletion; the only download is the sample MRI, fetched with a pinned SHA256 checksum. Licensing is stated in the README by reference to the Slicer (BSD-style) license, though no LICENSE file is committed. Main issues are ordinary correctness/robustness bugs (seed-locality value saved under the wrong parameter name, observers removed in exit() and never re-added, unguarded display-node/slice-widget access) and stale URLs pointing at a personal fork (lancelevine) rather than the reviewed repository. Nothing blocking.
Not checked: Could not verify the remote sample-data URL or its SHA256 checksum (no network access); the SampleData/MRBreastImplant.nrrd file was not readable in the provided tree.; Could not verify that commit c769a07ee33b00cbbbed657cd28bb641accf1c82 exists or that the catalog entry's scm_revision 'master' resolves to it.; Could not run the module's unit test or the extension build; behaviour of 'Grow from seeds' with the given seed locality parameter was not executed.; Binary files (icons, screenshots, PNG images) were not inspected beyond their presence and size.; The published validation paper (JPRAS 2021) was not accessible, so the claimed accuracy was not independently checked.
Questions for the author: Why do the sample-data, icon and screenshot URLs point at lancelevine/SlicerBreastImplantAnalyzer while the catalog entry selects lassoan/SlicerBreastImplantAnalyzer?; Is SampleData/MRBreastImplant.nrrd present in the canonical repository at the URL used by registerSampleData?; Was the 'Threshold' parameter name in updateParameterNodeFromGUI intended to be 'SeedLocality'?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
BreastImplantAnalyzer is a well-structured 3D Slicer extension for quantifying breast implant volume from MRI data. All files, build configurations, and source code adhere to Slicer extension standards. The catalog entry is valid, dependencies are properly managed, licensing is clearly specified, and no safety or environment concerns were identified.
Not checked: Runtime execution of Slicer module UI in live Slicer environment

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
I found no safety or packaging blockers in the Python module. Code is local-only, with no network calls beyond the sample-data registration and no pip installs, and the sample data has a SHA256 checksum. Soundness issues are minor: the seed-locality parameter is saved under the key "Threshold" but read back from "SeedLocality" (line 246 vs 217), and each run leaves a segmentation node in the scene. The repo has no LICENSE file; the README only points to the Slicer license. The upstream-URL and license-file gaps should be confirmed by a maintainer. The .ui file, icons, and sample data were not inspected.
Not checked: BreastImplantAnalyzer/Resources/UI/BreastImplantAnalyzer.ui and the icon files were not read, so widget wiring and the seedLocalitySliderWidget setup are unverified.; The sample data file SampleData/MRBreastImplant.nrrd (3 MB) was not available, so the SHA256 checksum at line 46 could not be verified against the file.; The external source at scm_url and the scm_revision 'master' were not resolved; the exact commit reviewed is unknown.; CI results, the Slicer version targeted, and whether the Slicer segment-editor API used in lines 476-482 works on current Slicer were not verified.; The ZIP/binary screenshots and img/ assets were not inspected.
Questions for the author: Is the 'Threshold' key at line 246 a typo for 'SeedLocality', or is a separate parameter intended?; Should the repo include a LICENSE file, and will the lancelevine GitHub assets remain available?; Is the segmentation node from each run meant to stay in the scene for the user to inspect?

