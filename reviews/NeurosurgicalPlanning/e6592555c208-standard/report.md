# AI review: NeurosurgicalPlanning

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/giakoum/SlicerNeurosurgicalPlanning.git at commit `e6592555c208e4a7eff545008263c1ad95edc4c8`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2027-01-02T08:57:49Z; cost $0.04

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | ok | ok | ok |
| packaging | ok | ok | minor |
| license | ok | ok | ok |
| soundness | minor | ok | minor |
| utility | minor | ok | minor |
| **overall** | minor issues | no concerns | minor issues |

## What each reviewer says the extension does

- **deepseek**: NeurosurgicalPlanning (internal module SurgicalPlanning) is a 3D Slicer scripted module for preoperative neurosurgical planning: MRI/CT registration, brain and skull preparation, tumor/edema and ventricular segmentation, vessel and cranial-nerve visualization, craniotomy planning, and interactive 3D review. It targets neurosurgeons and researchers using Slicer, with optional integrations into SlicerANTs, SlicerElastix, SlicerVMTK, HDBrainExtraction and SurfaceWrapSolidify.
- **flash-lite**: NeurosurgicalPlanning is a 3D Slicer extension providing multimodal preoperative neurosurgical planning tools including MRI/CT registration, brain surface preparation, tumor/edema segmentation, vascular reconstruction, and 3D visualization.
- **haiku**: NeurosurgicalPlanning is a scripted 3D Slicer extension (internal module SurgicalPlanning) for MRI/CT registration, skull and brain preparation, tumor and vascular segmentation, and 3D planning views. It is aimed at neurosurgical planning researchers and clinicians, with a research-use disclaimer in the README.

## Findings from some reviewers

### Catalog entry tracks a moving branch (main) rather than a fixed revision
minor; packaging; raised by deepseek, haiku
- **deepseek** (info, medium confidence, quote verified) [`docs/ExtensionsIndex/NeurosurgicalPlanning.json:5`](https://github.com/giakoum/SlicerNeurosurgicalPlanning/blob/e6592555c208e4a7eff545008263c1ad95edc4c8/docs/ExtensionsIndex/NeurosurgicalPlanning.json#L5): The catalog entry tracks the moving `main` branch, so the code that will be built is not the commit reviewed here (e6592555c208e4a7eff545008263c1ad95edc4c8). This is permitted by the index policy, but any later push to `main` ships unreviewed code to users.
  ```
  "scm_revision": "main",
  ```
  Suggestion: Consider pinning a release tag or commit in the catalog entry for reproducible, reviewed builds.
- **haiku** (minor, high confidence, quote verified) [`docs/ExtensionsIndex/NeurosurgicalPlanning.json:5`](https://github.com/giakoum/SlicerNeurosurgicalPlanning/blob/e6592555c208e4a7eff545008263c1ad95edc4c8/docs/ExtensionsIndex/NeurosurgicalPlanning.json#L5): Each build fetches whatever is on main at build time, so the reviewed code (v0.6.84 per README and the checklist) may not be what gets packaged. This is a reproducibility concern rather than a defect.
  ```
  "scm_revision": "main",
  ```
  Suggestion: Pin scm_revision to the reviewed v0.6.84 commit or tag when it is submitted to the index.

### Long-running HD-BET, Wrap Solidify and CLI runs block the GUI thread
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`SurgicalPlanning/SurgicalPlanning.py:13437`](https://github.com/giakoum/SlicerNeurosurgicalPlanning/blob/e6592555c208e4a7eff545008263c1ad95edc4c8/SurgicalPlanning/SurgicalPlanning.py#L13437): HD-BET inference (which can take minutes on CPU, the default when CUDA is unavailable) runs synchronously on the GUI thread with only a wait cursor and a single processEvents() call beforehand; there is no progress bar, no cancel button, and the UI is unresponsive for the duration. The same pattern applies to Wrap Solidify (line 13753) and to `slicer.cli.run(..., wait_for_completion=True)` at lines 24106 and 24340.
  ```
  self.hdBetStatusLabel.text = f"Running {modeLabel}..."
  slicer.app.processEvents()
  run_hd_bet(
  ```
  Suggestion: Run long operations in a CLI node with a progress dialog or in a worker thread, and expose a cancel path.

### Module silently changes shared Slicer UI state (DataProbe collapse, dock resize) on enter
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`SurgicalPlanning/SurgicalPlanning.py:4920`](https://github.com/giakoum/SlicerNeurosurgicalPlanning/blob/e6592555c208e4a7eff545008263c1ad95edc4c8/SurgicalPlanning/SurgicalPlanning.py#L4920): On first entry to the module, the widget collapses Slicer's shared DataProbe panel and (lines 4600-4613) resizes the module dock. This mutates application-wide UI state that other modules and the user rely on, without asking; it is one-time and reversible by the user, so it is a usability surprise rather than a safety issue.
  ```
  probe = mainWindow.findChild(qt.QWidget, "DataProbeCollapsibleWidget")
  if probe is not None and hasattr(probe, "collapsed"):
      probe.collapsed = True
  ```
  Suggestion: Leave the DataProbe state alone, or make the collapse an explicit user option.

### No tests or sample data; validation is a single manual run
minor; utility; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`README.md:20`](https://github.com/giakoum/SlicerNeurosurgicalPlanning/blob/e6592555c208e4a7eff545008263c1ad95edc4c8/README.md#L20): The repository ships no automated tests and no sample/example dataset; the only validation evidence is a narrative description of one manual end-to-end run on Windows with a Slicer Preview build. For a planning tool that produces measurements and 3D reconstructions, a small synthetic test scene would make regressions detectable.
  ```
  The current functionally tested baseline is **v0.6.84**.
  ```
  Suggestion: Add a minimal self-test using Slicer's built-in sample data (or a synthetic volume) that exercises registration, segmentation and 3D output.
- **haiku** (minor, medium confidence, quote verified) [`README.md:22`](https://github.com/giakoum/SlicerNeurosurgicalPlanning/blob/e6592555c208e4a7eff545008263c1ad95edc4c8/README.md#L22): The README says the PR was merged, but docs/EXTENSION_SUBMISSION.md (line 27) says "Submitted as Draft PR #​2413" and is awaiting maintainer authorization. Users and maintainers cannot tell from the repository which state is current.
  ```
  The extension was accepted into the official [3D Slicer Extensions Index](https://github.com/Slicer/ExtensionsIndex/blob/main/NeurosurgicalPlanning.json) when [PR #2413]
  ```
  Suggestion: Update whichever document is stale so the index status is stated once and consistently.

### Single 24k-line module with no automated tests
minor; soundness; raised by deepseek, haiku
- **deepseek** (info, medium confidence, quote verified) [`SurgicalPlanning/SurgicalPlanning.py:106`](https://github.com/giakoum/SlicerNeurosurgicalPlanning/blob/e6592555c208e4a7eff545008263c1ad95edc4c8/SurgicalPlanning/SurgicalPlanning.py#L106): The entire module - UI construction, layout management, segmentation, registration, vessel and craniotomy logic - lives in one 24,357-line, ~1 MB Python file. This is not a functional defect, but it makes review, testing and maintenance of a clinically oriented tool substantially harder.
  ```
  class SurgicalPlanningWidget(
      ScriptedLoadableModuleWidget,
      VTKObservationMixin,
  ):
  ```
  Suggestion: Split the widget and logic into per-workflow modules under a package directory installed by CMake.
- **haiku** (minor, medium confidence, quote no quote) [`SurgicalPlanning/SurgicalPlanning.py:1`](https://github.com/giakoum/SlicerNeurosurgicalPlanning/blob/e6592555c208e4a7eff545008263c1ad95edc4c8/SurgicalPlanning/SurgicalPlanning.py#L1): The module is about 1 MB, with many broad try/except blocks that log and continue. Without tests, regressions are hard to catch, and I could not audit the whole file.
  Suggestion: Consider splitting the module and adding unit tests for the pure-numpy parts, such as parcellation and threshold logic.

### Submission checklist contradicts the README's claim of completed index acceptance
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`docs/EXTENSION_SUBMISSION.md:19`](https://github.com/giakoum/SlicerNeurosurgicalPlanning/blob/e6592555c208e4a7eff545008263c1ad95edc4c8/docs/EXTENSION_SUBMISSION.md#L19): The submission checklist still lists a real CMake build/CPack as outstanding, while the README states the extension was already accepted into the Extensions Index via PR #​2413 and installed from Extension Manager. The two documents contradict each other, which makes it hard for a user or maintainer to tell what has actually been verified.
  ```
  ## Still required before submitting the Extensions Index PR
  
  1. Perform a **real** CMake extension configuration, build and CPack packaging using an installed matching Slicer SDK/build tree or the Slicer extension build infrastructure. The mock configuration does **not** prove that Slicer can build and package this extension.
  ```
  Suggestion: Update the checklist to reflect the current state, or mark the outstanding items as done with evidence.

### CMake installs every Python file and resource the module imports
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`SurgicalPlanning/CMakeLists.txt:3`](https://github.com/giakoum/SlicerNeurosurgicalPlanning/blob/e6592555c208e4a7eff545008263c1ad95edc4c8/SurgicalPlanning/CMakeLists.txt#L3): The module's only Python file and its .ui resource are both installed by CMake, and the top-level imports (lines 1-20) are limited to json/logging/os/typing/vtk/qt/ctk/slicer, so the module loads without extra packages. `EXTENSION_DEPENDS "NA"` matches the entry's empty `build_dependencies`, and the optional extensions used (SlicerANTs, SlicerElastix, SlicerVMTK, HDBrainExtraction, SurfaceWrapSolidify) are guarded at runtime.
  ```
  set(MODULE_PYTHON_SCRIPTS
    ${MODULE_NAME}.py
    )
  
  set(MODULE_PYTHON_RESOURCES
    Resources/UI/${MODULE_NAME}.ui
  ```
  Suggestion: No change needed.

### Only file deletion is of the module's own temporary HD-BET files
info; safety; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`SurgicalPlanning/SurgicalPlanning.py:13511`](https://github.com/giakoum/SlicerNeurosurgicalPlanning/blob/e6592555c208e4a7eff545008263c1ad95edc4c8/SurgicalPlanning/SurgicalPlanning.py#L13511): The only filesystem deletion in the module targets the three temporary files the module itself wrote into slicer.util.tempDirectory() for the HD-BET run (lines 13421-13424). No user-chosen or pre-existing files are removed, and no network, subprocess, eval/exec, pickle or pip code exists anywhere in the 24k-line module (verified by full-file search).
  ```
  for path in (inputFile, outputFile, maskFile):
      try:
          if path and os.path.exists(path):
              os.remove(path)
  ```
  Suggestion: No change needed.
- **haiku** (info, high confidence, quote verified) [`SurgicalPlanning/SurgicalPlanning.py:13511`](https://github.com/giakoum/SlicerNeurosurgicalPlanning/blob/e6592555c208e4a7eff545008263c1ad95edc4c8/SurgicalPlanning/SurgicalPlanning.py#L13511): The three paths are fixed names inside a slicer.util.tempDirectory() created for this run (lines 13421-13424). They cannot point at user data, so this is not a safety concern. Noted because the automated scan flagged os.remove.
  ```
  for path in (inputFile, outputFile, maskFile):
                  try:
                      if path and os.path.exists(path):
                          os.remove(path)
  ```
  Suggestion: None required.

### Optional dependencies documented
info; utility; raised by flash-lite
- **flash-lite** (info, high confidence, quote verified) [`DEPENDENCIES.md:7`](https://github.com/giakoum/SlicerNeurosurgicalPlanning/blob/e6592555c208e4a7eff545008263c1ad95edc4c8/DEPENDENCIES.md#L7): DEPENDENCIES.md lists optional extensions and external modules required for specific advanced workflows (such as SlicerANTs, SlicerElastix, SlicerVMTK, HDBrainExtraction, SurfaceWrapSolidify). These are guarded at runtime and not bundled or installed without user action.
  ```
  - SlicerANTs: ANTs registration
  - SlicerElastix: Elastix registration
  - SlicerVMTK: Vesselness Filtering
  - HDBrainExtraction / HD-BET: MRI brain extraction (with its model dependencies)
  - SurfaceWrapSolidify: CT-assisted intracranial mask workflow
  - AAL3 parcellation: an externally supplied segmentation/atlas; not bundled
  ```
  Suggestion: None

### PyTorch and HD-BET dependencies are delegated to the HDBrainExtraction extension
info; environment; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`SurgicalPlanning/SurgicalPlanning.py:13379`](https://github.com/giakoum/SlicerNeurosurgicalPlanning/blob/e6592555c208e4a7eff545008263c1ad95edc4c8/SurgicalPlanning/SurgicalPlanning.py#L13379): PyTorch is never installed by this extension: `import torch` appears only inside functions (lines 13389, 13587) and the HD-BET workflow delegates dependency setup to the HDBrainExtraction extension's own setupPythonRequirements(). No pip_install, no index URLs, no pins of Slicer-bundled packages, and no sys.path/environment mutation were found.
  ```
  from HDBrainExtractionTool import HDBrainExtractionToolLogic
  dependencyLogic = HDBrainExtractionToolLogic()
  dependencyLogic.setupPythonRequirements()
  ```
  Suggestion: No change needed.

### Several multi-megabyte PNGs committed to the repository
info; utility; raised by deepseek; **quote not found in source**
- **deepseek** (info, high confidence, quote quote not found) [`Documentation/Images/NeurosurgicalPlanning_3D.png:1`](https://github.com/giakoum/SlicerNeurosurgicalPlanning/blob/e6592555c208e4a7eff545008263c1ad95edc4c8/Documentation/Images/NeurosurgicalPlanning_3D.png#L1): Three PNGs totalling roughly 3.6 MB are committed to the repository and are also referenced by raw.githubusercontent URLs in CMakeLists.txt. They are documentation images rather than build inputs, so they inflate every clone and extension package download.
  ```
  Documentation/Images/NeurosurgicalPlanning_3D.png  (1573172 bytes, binary)
  ```
  Suggestion: Downscale the screenshots or keep only the icon in the repository and host the rest externally.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): minor issues
A large but self-contained scripted module (24k lines, one file) for neurosurgical planning. I found no network access, no subprocess/eval/pickle, no pip installs, and no telemetry; PyTorch is only imported inside functions and HD-BET setup is delegated to the HDBrainExtraction extension. The only file deletion removes the module's own temp files. Apache-2.0 license and NOTICE are present, and CMake installs the single .py and .ui. Non-blocking issues: long HD-BET/Wrap Solidify/CLI runs block the GUI thread with no progress or cancel, the module silently collapses Slicer's DataProbe panel and resizes the dock, there are no tests or sample data, and the submission checklist contradicts the README's claim of index acceptance.
Not checked: The three PNG files in Documentation/Images (binary, not readable) - could not verify that the screenshots contain no patient identifiers or embedded DICOM metadata, as the README and Documentation/Images/README.md claim.; Most of the 24,357-line SurgicalPlanning.py was not read line by line; I searched the whole file for network, subprocess, pip, eval/exec, pickle, sys.path, environment and telemetry patterns and read the HD-BET, Wrap Solidify, registration, cleanup/enter/exit and dock-layout sections, but the ~40 `s; The exact source revision: the catalog entry points at branch `main`; the review covers the snapshot at commit e6592555c208e4a7eff545008263c1ad95edc4c8 provided to me, and I could not verify that this commit is the current tip of `main` or that it matches the published extension package.; No build, CMake configure, CPack or Slicer load was performed (no execution available), so packaging correctness is assessed from the CMake files only.; The claims in README.md about acceptance into the Extensions Index (PR #​2413) and about installation testing on 2026-dated Slicer Preview builds could not be verified against the index repository or CI.
Questions for the author: docs/EXTENSION_SUBMISSION.md still lists a real CMake build/CPack and clean-install verification as outstanding, while README.md says the extension was accepted into the Extensions Index and installed from Extension Manager. Which is current?; Can you confirm that the three committed screenshots contain no patient identifiers or embedded DICOM metadata, and that the de-identification/publication permission is documented?; Would you consider pinning a release tag or commit in the catalog entry instead of the moving `main` branch?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
NeurosurgicalPlanning is a 3D Slicer extension providing multimodal preoperative neurosurgical planning workflows. Inspection of the repository structure, CMake configuration, license, dependency documentation, and Python source code confirms that it adheres to Slicer extension guidelines. It properly licenses its contents under the Apache License 2.0, correctly packages its scripted module and UI resources, relies on Slicer-bundled and standard optional extension dependencies without side-effect environment changes, and includes appropriate disclaimers.

🟢 Recommend merge
Not checked: Deep runtime execution of every neurosurgical planning workflow across multiple imaging modalities.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
I found no malicious or concealed behavior in the parts I inspected. The module has no network calls, no subprocess or pip installs, and no telemetry. Its HD-BET path delegates dependency setup to the separate HDBrainExtraction extension, and its only deletions are three fixed-name temp files it created. The catalog entry is minimal and valid, and the Apache-2.0 license permits distribution. Remaining concerns are a 24k-line single module that I could not fully audit, the unpinned `main` branch reference, no tests, and README/checklist contradictions about the index status. The 2 MB banner is the only large binary I found, and I did not inspect it.
Not checked: I did not read the full SurgicalPlanning.py (about 24,357 lines). I used targeted searches for risky calls and read only the HD-BET and Wrap Solidify regions.; Documentation/Images/NeurosurgicalPlanning_Banner_Final.png (2 MB) and the other binary images were not inspected.; I did not resolve scm_url or the revision at github.com/giakoum/SlicerNeurosurgicalPlanning, so I could not confirm that the source matches the committed files.; The HDBrainExtraction, SurfaceWrapSolidify, SlicerElastix, SlicerANTs, and SlicerVMTK extensions were not inspected, and their dependency installers could not be reviewed.; No CI or build results were available. I did not run anything.; The UI file SurgicalPlanning/Resources/UI/SurgicalPlanning.ui was not read.
Questions for the author: Which commit or tag is v0.6.84, and can scm_revision be pinned to it?; Is PR #​2413 merged or still a draft? Please align README.md with docs/EXTENSION_SUBMISSION.md.; Is there a plan for automated tests or a sample dataset for the planning workflows?

