# AI review: TissueSegmentation

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/MarinaSandonis/SlicerTissueSegmentation at commit `2da4acb749caf5c8e08382557cfc4b5b0e2fd015`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-09T06:24:03Z; cost $0.05

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | ok | concern |
| environment | concern | minor | concern |
| packaging | minor | ok | minor |
| license | minor | ok | ok |
| soundness | concern | ok | concern |
| utility | minor | ok | concern |
| **overall** | needs fixes | minor issues | needs fixes |

## What each reviewer says the extension does

- **deepseek**: TissueSegmentation (module Tis_Seg) segments thigh and abdomen tissues (fat/water MRI) into label maps and color segmentations inside 3D Slicer, for researchers doing body-composition analysis. The numerical work is delegated to a third-party PyPI package, TisSegLibrary, which the module installs at runtime.
- **flash-lite**: TissueSegmentation is a 3D Slicer extension providing 2D/3D segmentation tools for thigh and abdomen MR images.
- **haiku**: TissueSegmentation is a scripted 3D Slicer extension that computes 2D/3D tissue segmentation (thigh fat compartments and abdominal visceral fat) from water/fat MR images, using the TisSegLibrary Python package. It is aimed at researchers working with MRI body composition data.

## Disagreements (start here)

### D1. Core algorithm is unvetted third-party code downloaded from PyPI at runtime
single; category safety; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote verified) [`Tis_Seg/Tis_Seg.py:427`](https://github.com/MarinaSandonis/SlicerTissueSegmentation/blob/2da4acb749caf5c8e08382557cfc4b5b0e2fd015/Tis_Seg/Tis_Seg.py#L427): All segmentation logic (ThighSegmentation, AbdomenSegmentation, ColorSegmentation) lives in the PyPI package 'TisSegLibrary', which is fetched and executed with the user's privileges the first time the module is opened. Nothing in the repository pins a version, hash or source URL, so the code that actually runs is whatever PyPI serves at that moment; the package's publisher identity, license and contents could not be verified from this repository. A compromised or typosquatted package would run arbitrary code inside Slicer on every user's machine.
  ```
      try: 
        from tisseglibrary import tisseglibrary
      except: 
        slicer.util.pip_install('TisSegLibrary')
  ```
  Suggestion: Vendor the algorithm in the extension repository (or pin an exact version with a hash and document the source repository), and state the package's license and provenance in the README.

### D2. Installs into the shared Slicer Python environment on module enter, without pins
single; category environment; raised by haiku; outcome after cross-examination: **not re-checked**
- **haiku** (major, medium confidence, quote verified) [`Tis_Seg/Tis_Seg.py:143`](https://github.com/MarinaSandonis/SlicerTissueSegmentation/blob/2da4acb749caf5c8e08382557cfc4b5b0e2fd015/Tis_Seg/Tis_Seg.py#L143): The install step runs on each enter() (line 143), and the packages it installs (scikit-learn, scikit-image) pull their own numpy/scipy requirements from PyPI. This can downgrade or replace packages that Slicer bundles and affect other extensions, including for users who never use this module's functions.
  ```
        self.logic.installRequiredPythonPackages()
        self.initializeParameterNode()
  ```
  Suggestion: Move the install to an explicit, user-confirmed action, check the installed numpy/scipy/SimpleITK versions before installing, and use the Slicer-provided packages wherever possible.

### D3. Long segmentation runs on the GUI thread with no progress and no error handling
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`Tis_Seg/Tis_Seg.py:374`](https://github.com/MarinaSandonis/SlicerTissueSegmentation/blob/2da4acb749caf5c8e08382557cfc4b5b0e2fd015/Tis_Seg/Tis_Seg.py#L374): onApplyButton/onApplyButtonAbdo call logic.process/processAbdo synchronously; the only concession to responsiveness is a single processEvents(). Slicer freezes for the whole run with no progress bar or cancel. If tisseglibrary raises (bad input, missing package, ROI without visible segments), the exception propagates out of the slot and the lines that restore the button never run, leaving the Apply button permanently disabled and labelled 'Working...' until the module is reloaded.
  ```
      self.ui.applyButton.text = 'Working...'
      self.ui.applyButton.setEnabled(False)
      slicer.app.processEvents()
  
      logic = Tis_SegLogic()
  ```
  Suggestion: Wrap the call in try/except/finally that restores the button state and reports the error with slicer.util.errorDisplay, and run the computation in a CLI or worker thread with progress reporting.

### D4. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D5. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D6. Rating of utility
rating dispute; category utility; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: minor (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern


## Findings all reviewers agree on

### Packages pip-installed into Slicer's Python on every module entry, without asking the user
major; environment; raised by deepseek, flash-lite, haiku
- **deepseek** (major, high confidence, quote verified) [`Tis_Seg/Tis_Seg.py:426`](https://github.com/MarinaSandonis/SlicerTissueSegmentation/blob/2da4acb749caf5c8e08382557cfc4b5b0e2fd015/Tis_Seg/Tis_Seg.py#L426): enter() (line 143) calls installRequiredPythonPackages() every time the user opens the module, so scikit-image, scikit-learn and TisSegLibrary are installed into Slicer's shared Python environment with no confirmation dialog. scikit-image/scikit-learn declare numpy/scipy requirements, so pip can upgrade or downgrade the numpy/scipy that Slicer bundles, breaking Slicer or other extensions for that user. The bare `except:` also swallows genuine import errors (e.g. a broken install) and re-runs pip on every entry.
  ```
    def installRequiredPythonPackages(self):
      try: 
        import skimage as sk
      except: 
        slicer.util.pip_install('scikit-image')
  ```
  Suggestion: Ask the user before installing (slicer.util.pip_install with an explicit confirmation dialog, as other extensions do), install only what is missing, catch ImportError instead of bare except, and pin nothing that Slicer bundles.
- **flash-lite** (minor, high confidence, quote verified) [`Tis_Seg/Tis_Seg.py:426`](https://github.com/MarinaSandonis/SlicerTissueSegmentation/blob/2da4acb749caf5c8e08382557cfc4b5b0e2fd015/Tis_Seg/Tis_Seg.py#L426): The module automatically installs external Python packages (`scikit-image`, `scikit-learn`, and `TisSegLibrary`) via `slicer.util.pip_install()` when entering the module (line 143), without asking for user confirmation. Slicer policy discourages package installation at module entry/import without asking or prompting the user.
  ```
      def installRequiredPythonPackages(self):
        try: 
          import skimage as sk
        except: 
          slicer.util.pip_install('scikit-image')
        try:
  ```
  Suggestion: Prompt the user or check with `slicer.util.confirmOkCancelDisplay` before installing packages via pip, or rely on extension build dependencies/extensions index requirements.
- **haiku** (major, high confidence, quote verified) [`Tis_Seg/Tis_Seg.py:426`](https://github.com/MarinaSandonis/SlicerTissueSegmentation/blob/2da4acb749caf5c8e08382557cfc4b5b0e2fd015/Tis_Seg/Tis_Seg.py#L426): enter() calls installRequiredPythonPackages(), which runs slicer.util.pip_install for scikit-image, scikit-learn and TisSegLibrary whenever the import fails. This happens with no user prompt and no version pin, so the user runs code from an unvetted PyPI package (TisSegLibrary) that is imported later and executed on the user's data. The install also runs from a UI-entry path, not from an explicit user action. Under the policy, package installation without user confirmation is a request-changes item.
  ```
    def installRequiredPythonPackages(self):
      try: 
        import skimage as sk
      except: 
        slicer.util.pip_install('scikit-image')
  ```
  Suggestion: Ask the user for explicit consent (for example, a dialog listing the packages) before installing, pin versions that are compatible with Slicer's bundled numpy/scipy, and call the install only from the Apply path or a button. Document TisSegLibrary's provenance and license.


## Findings from some reviewers

### Abdomen processing rewrites the geometry of the user's input ROI segmentation node
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`Tis_Seg/Tis_Seg.py:476`](https://github.com/MarinaSandonis/SlicerTissueSegmentation/blob/2da4acb749caf5c8e08382557cfc4b5b0e2fd015/Tis_Seg/Tis_Seg.py#L476): The user's own ROI segmentation node is modified in place to take the fat volume's geometry before export. If the user drew the ROI on a different master volume, their segmentation node is silently re-referenced, which can change how it is displayed and saved. There is also no check that the ROI segmentation has any visible segment, so an empty ROI yields an empty label map with no message to the user.
  ```
          referenceVolumeNode = inputVolumeF_Abdo
          labelmapVolumeNode = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLLabelMapVolumeNode")
          inputVolumeROI.SetReferenceImageGeometryParameterFromVolumeNode(referenceVolumeNode)
  ```
  Suggestion: Export to a temporary segmentation node (or check geometry first and warn) instead of mutating the input node, and report when the ROI contains no visible segments.

### Compiled bytecode and large binary committed to the repository
minor; packaging; raised by haiku; **quote not found in source**
- **haiku** (minor, high confidence, quote quote not found) [`Tis_Seg/__pycache__/Tis_Seg.cpython-36.pyc:1`](https://github.com/MarinaSandonis/SlicerTissueSegmentation/blob/2da4acb749caf5c8e08382557cfc4b5b0e2fd015/Tis_Seg/__pycache__/Tis_Seg.cpython-36.pyc#L1): Tis_Seg/__pycache__ holds cpython-36 .pyc files, which are build artifacts that do not match current Slicer Python versions and add clutter. A 6 MB GIF is also referenced from the README. These should not be in the source tree.
  ```
  Tis_Seg/__pycache__/Tis_Seg.cpython-36.pyc  (20251 bytes, binary)
  ```
  Suggestion: Remove __pycache__ from the repository and add it to .gitignore; host large media outside the repo or reduce its size.

### Left thigh color segmentation uses the right-side suffix
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`Tis_Seg/Tis_Seg.py:558`](https://github.com/MarinaSandonis/SlicerTissueSegmentation/blob/2da4acb749caf5c8e08382557cfc4b5b0e2fd015/Tis_Seg/Tis_Seg.py#L558): In the branch where the left thigh is incomplete and processing is forced, the left output volume is color-segmented with the '_r' suffix, unlike the other branches which use '_l' for the left side (lines 545, 569). The resulting segment names/colors for the left thigh will be wrong in that case.
  ```
                tisseglibrary.ColorSegmentation(outputVolume_l, '_r', Segmentation_l)
  ```
  Suggestion: Pass '_l' for the left thigh.
- **haiku** (minor, medium confidence, quote verified, other lines) [`Tis_Seg/Tis_Seg.py:238`](https://github.com/MarinaSandonis/SlicerTissueSegmentation/blob/2da4acb749caf5c8e08382557cfc4b5b0e2fd015/Tis_Seg/Tis_Seg.py#L238): In the branch where the right thigh is complete and the left is incomplete, the left label map is colored with the '_r' suffix. This looks like a copy-paste error. Its effect (colour or label naming for the left output) could confuse users comparing left and right segments.
  ```
                else:
                  sitkUtils.PushVolumeToSlicer(out_l , outputVolume_l)
                  slicer.util.setSliceViewerLayers(background=outputVolume_l)
                  tisseglibrary.ColorSegmentation(outputVolume_l, '_r', Segmentation_l)
  ```
  Suggestion: Use '_l' for the left-thigh segmentation and verify against TisSegLibrary's ColorSegmentation suffix semantics.

### No clinical-use disclaimer or algorithm validation/provenance information
minor; utility; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`README.md:3`](https://github.com/MarinaSandonis/SlicerTissueSegmentation/blob/2da4acb749caf5c8e08382557cfc4b5b0e2fd015/README.md#L3): The README describes usage but gives no statement that the output is for research use and not for clinical decisions, and no reference to validation of the segmentation accuracy or to the data the algorithm was developed on. Users applying this to patient MRIs have no basis to judge its reliability.
  ```
  TissueSegmentation is a 3D Slicer extension designed to provide access to tools for segmenting different tissues of the thigh and abdomen
  ```
  Suggestion: Add a research-use-only disclaimer and a short validation/provenance section (training data, reported accuracy, publication).
- **haiku** (minor, medium confidence, quote verified) [`README.md:3`](https://github.com/MarinaSandonis/SlicerTissueSegmentation/blob/2da4acb749caf5c8e08382557cfc4b5b0e2fd015/README.md#L3): The extension produces body-composition segmentations of MR images and the README and module help do not state that results are for research only, nor report validation of the segmentation method or the TisSegLibrary models. Users may rely on the output clinically without knowing its limits.
  ```
  TissueSegmentation is a 3D Slicer extension designed to provide access to tools for segmenting different tissues of the thigh and abdomen
  ```
  Suggestion: Add a research-use disclaimer and a short description of the method, its validation and the TisSegLibrary reference.

### Placeholder documentation URL in module help
minor; utility; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`Tis_Seg/Tis_Seg.py:25`](https://github.com/MarinaSandonis/SlicerTissueSegmentation/blob/2da4acb749caf5c8e08382557cfc4b5b0e2fd015/Tis_Seg/Tis_Seg.py#L25): The module help text points to a template placeholder URL rather than the project's documentation, so users who open the module help are sent to an unrelated GitHub path.
  ```
  See more information in <a href="https://github.com/organization/projectname#Tis_Seg">module documentation</a>.
  ```
  Suggestion: Point the help link to https://github.com/MarinaSandonis/SlicerTissueSegmentation and remove the template TODO comments.

### Registered test does nothing and help text points to a placeholder URL
minor; utility; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified, other lines) [`Tis_Seg/Tis_Seg.py:685`](https://github.com/MarinaSandonis/SlicerTissueSegmentation/blob/2da4acb749caf5c8e08382557cfc4b5b0e2fd015/Tis_Seg/Tis_Seg.py#L685): Tis_Seg/CMakeLists.txt registers this unittest via slicer_add_python_unittest, but the test only shows two message boxes, so CI gives no signal about whether the module or the downloaded library still works. Separately, helpText (line 25) links to 'https://github.com/organization/projectname#Tis_Seg', which is a template placeholder, so users get no documentation from the module panel.
  ```
      self.delayDisplay("Starting the test", 10000)
      self.delayDisplay('Test passed', 10000)
  ```
  Suggestion: Add at least a smoke test that runs the logic on a small synthetic volume, and point helpText at the real README.
- **haiku** (minor, high confidence, quote verified, other lines) [`Tis_Seg/Tis_Seg.py:685`](https://github.com/MarinaSandonis/SlicerTissueSegmentation/blob/2da4acb749caf5c8e08382557cfc4b5b0e2fd015/Tis_Seg/Tis_Seg.py#L685): test_Tis_Seg1 only shows delayDisplay messages and asserts nothing. The Testing/Python CMake registration is commented out, so no meaningful regression test runs in CI. setUp also calls mrmlScene.Clear(0), which would wipe a user's open scene if the test is run inside the application.
  ```
      self.delayDisplay("Starting the test", 10000)
      self.delayDisplay('Test passed', 10000)
  ```
  Suggestion: Add a small test with bundled or sample data that checks the logic outputs, and enable the test registration. Do not clear the scene in setUp when running in an interactive session.

### Stale Python 3.6 __pycache__ binaries committed, including for sources that no longer exist
minor; packaging; raised by deepseek
- **deepseek** (minor, high confidence, quote no quote) [`Tis_Seg/__pycache__/TisSegLibrary.cpython-36.pyc`](https://github.com/MarinaSandonis/SlicerTissueSegmentation/blob/2da4acb749caf5c8e08382557cfc4b5b0e2fd015/Tis_Seg/__pycache__/TisSegLibrary.cpython-36.pyc): Tis_Seg/__pycache__/ contains TisSegLibrary.cpython-36.pyc, Tis_Seg.cpython-36.pyc and funciones.cpython-36.pyc. Two of these correspond to modules (funciones.py, TisSegLibrary.py) that are not in the repository, so the committed bytecode is orphaned build residue. They are not installed by CMake, so they do not break loading, but they bloat the repository and can confuse users or scanners about what code actually runs.
  Suggestion: Remove Tis_Seg/__pycache__ from the repository and add it to .gitignore.

### Whole volume pulled from Slicer on every GUI change
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`Tis_Seg/Tis_Seg.py:285`](https://github.com/MarinaSandonis/SlicerTissueSegmentation/blob/2da4acb749caf5c8e08382557cfc4b5b0e2fd015/Tis_Seg/Tis_Seg.py#L285): updateParameterNodeFromGUI is connected to every slider/selector change and calls changeRangeWidgetMaximum, which does sitkUtils.PullVolumeFromSlicer on the full fat volume just to read its size. On large MR volumes this makes the sliders sluggish. Setting RangeWidget.maximum inside this handler can also re-emit maximumValueChanged and re-enter the handler.
  ```
      if self.ui.inputSelectorFat.currentNodeID=="" or self.ui.inputSelectorWater.currentNodeID=="" :
       
        return
      
      else:
        self.changeRangeWidgetMaximum(self.ui.inputSelectorFat.currentNodeID, self.ui.RangeWidget)
  ```
  Suggestion: Read the size from the MRML node (GetImageData().GetDimensions()) and only update the range when the input node actually changes.

### README references an image that is not in the repository listing
info; packaging; raised by deepseek
- **deepseek** (info, low confidence, quote verified) [`README.md:25`](https://github.com/MarinaSandonis/SlicerTissueSegmentation/blob/2da4acb749caf5c8e08382557cfc4b5b0e2fd015/README.md#L25): The file listing of images/ contains Outputs.png, SegmentEditor.png, abdomen_segmenattion.png, inputs.png, module.png and thigh_segmenattion.png, but no SlicerCapture.gif, so this README image link is likely broken. Low impact, documentation only.
  ```
  ![alt text](https://github.com/MarinaSandonis/SlicerTissueSegmentation/blob/main/images/SlicerCapture.gif?raw=true)
  ```
  Suggestion: Commit the GIF or remove the reference.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
The extension is a thin Slicer GUI around the PyPI package TisSegLibrary. No data leaves the machine and no obfuscation was found, but the module silently pip-installs scikit-image, scikit-learn and TisSegLibrary every time it is opened, without asking the user, and the actual algorithm is unvetted third-party code fetched at runtime. The heavy segmentation runs on the GUI thread with no progress reporting and no exception handling, so a failure leaves the Apply button stuck at "Working…". Packaging is mostly fine (Apache-2.0 LICENSE, CMake installs the one imported script), but stale Python 3.6 __pycache__ binaries are committed and the test is a no-op. Needs fixes before offering to users.
Not checked: Contents, license, version history and dependency tree of the PyPI package TisSegLibrary (the actual algorithm) — no network access; could not confirm it does not pull torch or pin numpy/scipy.; Whether the PyPI name 'TisSegLibrary' is controlled by the extension authors (typosquat/supply-chain check).; The committed .pyc files could not be read (binary), so their contents were not compared with the Python sources.; images/SlicerCapture.gif (6 MB) was not readable and does not appear in the directory listing.; No build or runtime test was performed; the module was not loaded in Slicer, so the UI wiring and the sitkUtils calls were assessed by reading only.; The catalog entry's scm_revision is the branch 'main', not the commit 2da4acb; the reviewed source is the snapshot provided, and later commits on main are not covered.
Questions for the author: What is the source repository, license and version of the TisSegLibrary PyPI package, and can the algorithm be vendored into this extension instead of being pip-installed at runtime?; Can the package installation be moved behind an explicit user confirmation dialog, and limited to packages that do not upgrade numpy/scipy bundled with Slicer?; Is the segmentation output intended for research use only, and where is its validation documented?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): minor issues
TissueSegmentation is a 3D Slicer extension for automated/semi-automated 2D and 3D segmentation of thigh and abdomen MR images. The code is structured correctly as a ScriptedLoadableModule under the Apache 2.0 license. The only minor issue identified is that Python packages are installed via `pip_install()` automatically when entering the module without prompting the user. Overall, the extension meets all requirements with only minor concerns.
Not checked: Runtime execution of segmentation algorithms and underlying TisSegLibrary functionality.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
The extension is a small, locally-running scripted module with a clear Apache-2.0 license and proper observer cleanup. The main problem is that the module silently pip-installs three third-party PyPI packages (including TisSegLibrary, whose provenance is not established) every time the module is entered, without user confirmation, and may alter shared environment packages. There are also a suspicious suffix bug in the thigh logic, placeholder documentation links, and no working tests. These need fixes before the extension is offered to users. I did not inspect the TisSegLibrary package or the UI file.
Not checked: The TisSegLibrary PyPI package (its source, license, and whether it makes network calls) was not inspected; its license is unknown.; The exact source revision was not verified: the catalog entry uses scm_revision 'main', and the commit 2da4acb... cited in the request was not resolved.; Resources/UI/Tis_Seg.ui and Resources/Icons/Tis_Seg.png were not read; I did not confirm they exist under the names the CMake file expects.; The 6 MB images/SlicerCapture.gif and the binary images were not inspected.; No CI or build results were available, and I could not run anything, so loading in Slicer was not verified.; The actual behavior of the tisseglibrary functions called (ThighSegmentation, AbdomenSegmentation, ColorSegmentation) was not checked.
Questions for the author: Why are scikit-image, scikit-learn and TisSegLibrary installed automatically on every module entry rather than after user consent? Can you add a confirmation dialog and pin versions?; What is the license and provenance of the TisSegLibrary PyPI package, and does it need the same license terms as the extension?; Is '_r' on line 558 intentional, or should it be '_l'?; Can you add a real regression test and enable the Testing/Python registration?; Can you replace the placeholder help URL and add a research-use disclaimer and validation reference?

