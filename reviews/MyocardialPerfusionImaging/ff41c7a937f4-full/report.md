# AI review: MyocardialPerfusionImaging

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/4burakfe/SlicerMyocardialPerfusionImaging.git at commit `ff41c7a937f4546be0fa3bf0040dd43ed25031b4`
- Context: pull request 2449 to the Extensions Index
- Panel: full (Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`), GPT-6.1 Terra (`openai/gpt-6.1-terra`), Gemini 4 Argon (`google/gemini-4-argon`))
- Reviewed 2026-12-05T02:42:59Z; cost $1.52

## Overall

| Criterion | claude | gemini | gpt |
|---|---|---|---|
| safety | ok | ok | blocking |
| environment | ok | minor | minor |
| packaging | concern | blocking | blocking |
| license | ok | ok | ok |
| soundness | minor | ok | minor |
| utility | ok | ok | ok |
| **overall** | needs fixes | needs fixes | needs fixes |

## What each reviewer says the extension does

- **claude**: Tarvos is a workflow extension for myocardial perfusion SPECT/PET. It covers study roles, reorientation to cardiac axes, automatic LV wall detection, stress/rest slices, polar maps, 3D views, gated QC and review (thickening, motion, LV volumes, EF), DICOM export and PDF reports. It is meant for nuclear medicine users and researchers.
- **gemini**: Tarvos (MyocardialPerfusionImaging) provides an end-to-end 3D Slicer workflow for nuclear medicine physicians and researchers to process and review myocardial perfusion SPECT and PET studies (stress, rest, redistribution, viability, and ECG-gated sequences). It includes cardiac axis reorientation (SA, HLA, VLA), automatic left ventricular wall segmentation, slice and 17-segment/vessel polar map displays, gated cine review with wall thickening/motion and ejection fraction calculation, and PDF/DICOM report generation.
- **gpt**: Tarvos provides a workflow for reviewing reconstructed myocardial perfusion SPECT and PET studies, including gated function and perfusion maps. It is intended for nuclear medicine researchers using 3D Slicer.

## Disagreements (start here)

### D1. DICOM exports can be forwarded through Castor without disclosure at export
single; category safety; raised by gpt; outcome after cross-examination: **real, info (3 of 3)**
- **gpt** (blocking, high confidence, quote verified) [`MyocardialPerfusionImaging/MyocardialPerfusionImagingLib/dicomexport.py:311`](https://github.com/4burakfe/SlicerMyocardialPerfusionImaging/blob/ff41c7a937f4546be0fa3bf0040dd43ed25031b4/MyocardialPerfusionImaging/MyocardialPerfusionImagingLib/dicomexport.py#L311): Screen, report, and whole-scene DICOM exports call this handoff when Castor is installed. The implementation says configured Castor can send them to paired Pollux, potentially transmitting patient images and identifiers, while the save tooltip describes writing to a chosen folder and adding to the local DICOM database for later PACS sending; the forwarding notice appears only after the export. Castor's actual configuration and whether it already obtains informed consent could not be inspected.
  ```
  def addToCastor(paths):
      """Castor DICOM Browser installed and in use: the files go into Castor (copied; sent on to a paired Pollux when
      set there). False without Castor (or when it is switched off): the Slicer DICOM database is used as before."""
      try:
          import CastorDICOMBrowser
  ```
  Suggestion: Disclose the destination and contents and obtain informed consent before the first forwarding action, or demonstrate that Castor's existing opt-in explicitly covers these exports and their destination.
- claude on re-check: **real: yes, info**: dicomexport.py:311-326 calls CastorDICOMBrowser.saveDicomFiles only if that separate extension is installed. This extension opens no network connection itself. Forwarding to Pollux is Castor's own configuration, which the user set there. The export is an explicit user save action that already asks for a series name (lines 12-14). The result text at line 525 tells the user about the forwarding. Castor replaces the local DICOM database as the destination, and that is the intended workflow. The wording could be clearer, but no concrete path to harm exists in this code.
- gpt on re-check: **real: yes, blocking**: The Tarvos handoff is real and lacks advance forwarding disclosure in the inspected Tarvos export dialogs: dicomexport.py:318-322 calls `return save(list(paths), "Tarvos") is not None`; its documentation at :311-313 says `sent on to a paired Pollux when` / `set there`. The screen and scene tooltips at :54-65 instead say the files are added to Slicer's DICOM database. The series-name dialog at :553-565 and export flow at :568-579 do not mention Pollux; the message at :524-525 is displayed after the export. Screen and scene reach this handoff at :421 and :481, :328-331; report.py:579 and :583-594 does likewise. The report tooltip does mention Castor but not automatic forwarding (report.py:49-51). The exported datasets can contain patient identifiers (dicomexport.py:44-46, :122-124) and the scene can contain all studies (:60-63). Unexpected forwarding of these data is potentially blocking; Castor's implementation, configuration, any separate consent dialog, and actual network transmission were not available to verify. Require advance informed consent or verify that Castor reliably provides it.
- gemini on re-check: **real: yes, info**: In MyocardialPerfusionImaging/MyocardialPerfusionImagingLib/dicomexport.py:311-331, addToCastor(paths) imports CastorDICOMBrowser if installed and calls CastorDICOMBrowser.saveDicomFiles(list(paths), "Tarvos"). In dicomexport.py:54-70, the "screen" and "scene" tooltips only mention Slicer's DICOM database (whereas report.py:50-51 mentions "added to the DICOM database or Castor"), and dicomexport.py:524-525 shows the "Added to Castor (sent on to Pollux when Castor is set to...)" notice after export. However, this is an optional local Python integration with another user-installed Slicer DICOM browser extension (CastorDICOMBrowser), triggered only when the user explicitly initiates a DICOM export and when Castor is installed and enabled by the user. This extension itself performs no network transmission; any Pollux pairing is a user-configured feature of CastorDICOMBrowser. Updating the screen/scene tooltips in dicomexport.py:54-70 to match report.py:50-51 is at most a minor documentation/UI clarity detail, not a safety defect.

### D2. Rating of safety
rating dispute; category safety; raised by claude, gemini, gpt; outcome after cross-examination: **settled by the findings: ok (blocking, ok)**
Ratings: claude ok, gemini ok, gpt blocking
- claude on re-check: **real: no, info**: I found no hidden network use, credentials, downloads, or unsafe execution in the code I read. The Castor handoff in dicomexport.py:311-326 is an optional local API call to another installed extension. It is triggered by a user export and reported afterwards. Rating: ok. gpt's blocking rating is not supported.
- gpt on re-check: **rating blocking**: Based on the inspected export and UI paths, the conditional Castor handoff is a potentially blocking safety concern: dicomexport.py:311-313 documents `sent on to a paired Pollux when` / `set there`, while :318-322 invokes Castor's save function and :524-525 reports forwarding only afterwards. dicomexport.py:54-65 describes a local database instead, and :60-63 identifies the whole-scene payload. I also searched repository text for network, process execution, downloads, deserialization, deletion, and reviewer-manipulation terms; that search is not a complete audit. The separate Castor implementation and its consent/configuration behavior were not available, so transmission without independently obtained consent cannot be asserted as verified; the admission review remains incomplete pending that evidence or an explicit pre-export consent safeguard.
- gemini on re-check: **rating ok**: The extension performs no network calls or unauthorized data transmission. The Castor integration in MyocardialPerfusionImaging/MyocardialPerfusionImagingLib/dicomexport.py:311-331 only passes user-exported DICOM files to the locally installed CastorDICOMBrowser extension if the user has installed and enabled it. There are no safety issues in the repository.


## Findings all reviewers agree on

### Missing `Resources/Images/logo.png` and case mismatch for `Resources/Images/banner.jpg` break CMake build
blocking; packaging; raised by claude, gemini, gpt
- **claude** (major, medium confidence, quote verified) [`MyocardialPerfusionImaging/CMakeLists.txt:30`](https://github.com/4burakfe/SlicerMyocardialPerfusionImaging/blob/ff41c7a937f4546be0fa3bf0040dd43ed25031b4/MyocardialPerfusionImaging/CMakeLists.txt#L30): CMakeLists.txt lists Resources/Images/banner.jpg. The repository file is Resources/Images/Banner.jpg. On case-sensitive filesystems (Linux builders, macOS case-sensitive volumes) the resource copy or install will fail. Either the build breaks or the package ships without the hub banner. The runtime code checks os.path.exists(BANNER_PATH) for the same lowercase name, so the banner would silently be missing.
  ```
    Resources/Images/banner.jpg
  ```
  Suggestion: Rename the file to banner.jpg with git mv, or change the CMake entry and BANNER_PATH to Banner.jpg, so the two match exactly.
- **gemini** (blocking, high confidence, quote verified) [`MyocardialPerfusionImaging/CMakeLists.txt:28`](https://github.com/4burakfe/SlicerMyocardialPerfusionImaging/blob/ff41c7a937f4546be0fa3bf0040dd43ed25031b4/MyocardialPerfusionImaging/CMakeLists.txt#L28): `MyocardialPerfusionImaging/CMakeLists.txt` lists `Resources/Images/banner.jpg` and `Resources/Images/logo.png` in `MODULE_PYTHON_RESOURCES`, and `MyocardialPerfusionImaging.py` (line 50) and `Resources/Castor/handoff.json` (line 4) reference those paths. However, on disk `MyocardialPerfusionImaging/Resources/Images/` contains `Banner.jpg` (capital B) and `report_banner.png`, and `logo.png` is missing (a logo exists at `Branding/Tarvos_logo.png`). On case-sensitive filesystems (Linux) and on all platforms for `logo.png`, `slicerMacroBuildScriptedModule` will fail during CMake configuration/build because the listed resource files do not exist at those paths.
  ```
  set(MODULE_PYTHON_RESOURCES
    Resources/Icons/${MODULE_NAME}.png
    Resources/Images/banner.jpg
    Resources/Images/logo.png
    Resources/Images/report_banner.png
    Resources/Castor/handoff.json
  ```
  Suggestion: Rename `MyocardialPerfusionImaging/Resources/Images/Banner.jpg` to `banner.jpg` (or update CMakeLists.txt and Python references to `Banner.jpg`), and add `MyocardialPerfusionImaging/Resources/Images/logo.png` or remove it from `MODULE_PYTHON_RESOURCES` and `handoff.json`.
- **gpt** (blocking, high confidence, quote verified) [`MyocardialPerfusionImaging/CMakeLists.txt:28`](https://github.com/4burakfe/SlicerMyocardialPerfusionImaging/blob/ff41c7a937f4546be0fa3bf0040dd43ed25031b4/MyocardialPerfusionImaging/CMakeLists.txt#L28): The inspected Resources/Images directory contains Banner.jpg, not banner.jpg. CMake passes the nonexistent lowercase path as a scripted module resource, so builds on case-sensitive filesystems cannot copy the required input; the hub's lowercase runtime path also misses the banner in a source checkout.
  ```
  set(MODULE_PYTHON_RESOURCES
    Resources/Icons/${MODULE_NAME}.png
    Resources/Images/banner.jpg
    Resources/Images/logo.png
    Resources/Images/report_banner.png
    Resources/Castor/handoff.json
  ```
  Suggestion: Rename the file to banner.jpg or update both CMake and the Python runtime path to match its actual case, then verify a clean Linux extension build.


## Findings from some reviewers

### Module import prepends a directory to the shared Python path
minor; environment; raised by gpt
- **gpt** (minor, high confidence, quote verified) [`MyocardialPerfusionImaging/MyocardialPerfusionImaging.py:34`](https://github.com/4burakfe/SlicerMyocardialPerfusionImaging/blob/ff41c7a937f4546be0fa3bf0040dd43ed25031b4/MyocardialPerfusionImaging/MyocardialPerfusionImaging.py#L34): Loading the module changes Python import precedence for the entire Slicer process, even before users open the workflow. Other extensions using matching top-level module names could resolve imports from this directory instead.
  ```
  _MODULE_DIR = os.path.dirname(os.path.abspath(globals().get("__file__", "") or "."))
  if globals().get("__file__") and _MODULE_DIR not in sys.path:
      sys.path.insert(0, _MODULE_DIR)
  ```
  Suggestion: Use Slicer's module import paths or a uniquely named package without prepending a directory globally.

### Toolbar widgets and MRML scene observers are installed at Slicer startup before module use
minor; environment; raised by gemini
- **gemini** (minor, high confidence, quote verified) [`MyocardialPerfusionImaging/MyocardialPerfusionImaging.py:78`](https://github.com/4burakfe/SlicerMyocardialPerfusionImaging/blob/ff41c7a937f4546be0fa3bf0040dd43ed25031b4/MyocardialPerfusionImaging/MyocardialPerfusionImaging.py#L78): At Slicer startup (`startupCompleted()`), `_installToolbar` creates two `QToolBar` instances on Slicer's main window (though initially hidden until the module is selected) and registers four MRML scene observers (`NodeAddedEvent`, `NodeRemovedEvent`, `EndCloseEvent`, `EndImportEvent`), even if the user never opens the `MyocardialPerfusionImaging` module. In particular, `onSceneReset` runs on every `EndCloseEvent` and `EndImportEvent` across the entire Slicer session. While `resetOwnLayout()` checks `isOwnLayout(layoutManager.layout)` before changing layouts, creating toolbars and scene observers on startup rather than when the module is first entered adds slight global overhead to Slicer for all users.
  ```
          if not slicer.app.commandOptions().noMainWindow:
              slicer.app.connect("startupCompleted()", _installToolbar)
  ```
  Suggestion: Consider installing the workflow toolbar and attaching scene observers lazily when the `MyocardialPerfusionImaging` hub (or one of its step modules) is first entered, rather than on `startupCompleted()`.

### Catalog entry tracks moving branch 'main'
info; packaging; raised by claude
- **claude** (info, high confidence, quote no quote) no file cited: scm_revision is 'main', not a commit hash. The reviewed commit is ff41c7a, and later pushes change what users get. This is permitted by the policy but means the review covers only this commit.
  Suggestion: Consider pinning a commit or tag for the catalog entry.

### Large PNG assets in repository
info; packaging; raised by gemini
- **gemini** (info, high confidence, quote verified) [`CMakeLists.txt:11`](https://github.com/4burakfe/SlicerMyocardialPerfusionImaging/blob/ff41c7a937f4546be0fa3bf0040dd43ed25031b4/CMakeLists.txt#L11): The repository commits several multi-megabyte image assets (`Branding/Tarvos_logo.png` ~2 MB, `Screenshots/*.png` ~4.5 MB total) and unused `colors/*.csv` files in the root repository. While acceptable for documentation and extension metadata URLs, keeping icon/logo PNGs compact reduces repository clone size during extension builds.
  ```
  set(EXTENSION_ICONURL "https://raw.githubusercontent.com/4burakfe/SlicerMyocardialPerfusionImaging/main/Branding/Tarvos_logo.png")
  set(EXTENSION_SCREENSHOTURLS "https://raw.githubusercontent.com/4burakfe/SlicerMyocardialPerfusionImaging/main/Screenshots/perfusion-slices.png https://raw.githubusercontent.com/4burakfe/SlicerMyocardialPerfusionImaging/main/Screenshots/gated-review.png")
  ```
  Suggestion: Consider optimizing PNG sizes (e.g., `Branding/Tarvos_logo.png` does not need to be 2 MB for an extension icon).

### Scanner hint about MPIGatedQC.py not installed appears to be a false positive
info; safety; raised by claude, gemini
- **claude** (info, medium confidence, quote verified) [`MyocardialPerfusionImaging/CMakeLists.txt:45`](https://github.com/4burakfe/SlicerMyocardialPerfusionImaging/blob/ff41c7a937f4546be0fa3bf0040dd43ed25031b4/MyocardialPerfusionImaging/CMakeLists.txt#L45): MPIGatedQC is built as its own scripted module in the STEP_MODULE foreach loop, so MPIGatedQC.py is installed next to the other step modules. 'import MPIGatedQC' should therefore resolve.
  ```
  foreach(STEP_MODULE MPIDataRoles MPIProcessing MPIMyocardium MPIReview MPIGatedQC MPIGated)
  ```
  Suggestion: None needed.
- **gemini** (info, high confidence, quote verified) [`MyocardialPerfusionImaging/CMakeLists.txt:45`](https://github.com/4burakfe/SlicerMyocardialPerfusionImaging/blob/ff41c7a937f4546be0fa3bf0040dd43ed25031b4/MyocardialPerfusionImaging/CMakeLists.txt#L45): Note on the automated scan hint: `MPIGatedQC.py` IS installed by CMake via the `foreach(STEP_MODULE ...)` loop in `MyocardialPerfusionImaging/CMakeLists.txt` (lines 45-51). However, in a built/packaged Slicer extension, each `slicerMacroBuildScriptedModule` installs its scripts into `lib/Slicer-X.Y/qt-scripted-modules/`. Because `MyocardialPerfusionImaging` and the step modules are built as separate scripted modules in the same install destination, they all share the `qt-scripted-modules` directory at runtime, so `import MPIGatedQC` works when packaged. (The automated heuristic did not expand the CMake `foreach` loop variable `${STEP_MODULE}.py`.)
  ```
    foreach(STEP_MODULE MPIDataRoles MPIProcessing MPIMyocardium MPIReview MPIGatedQC MPIGated)
      slicerMacroBuildScriptedModule(
        NAME ${STEP_MODULE}
        SCRIPTS ${STEP_MODULE}.py
        WITH_GENERIC_TESTS
        )
  ```
  Suggestion: No change required for `MPIGatedQC.py`, though listing `MODULE_PYTHON_SCRIPTS` explicitly or keeping them in `MyocardialPerfusionImagingLib` would help static CMake analyzers.


## Reviewer summaries

### Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`): needs fixes
I read the CMake files, MPIGated.py, geometry.py, dicomexport.py (the DICOM export and Castor handoff parts), the Castor handoff.json and the LICENSE. Searches across the module found no network access, subprocess calls, pip installs, eval/exec, pickle, or download-and-run behaviour. The license is MIT. I found no safety or environment concerns. One real packaging problem exists. CMake lists Resources/Images/banner.jpg, but the repository file is Banner.jpg, so a case-sensitive Linux build will likely fail or ship without the banner. The scanner's MPIGatedQC.py warning looks like a false positive: it is installed as its own scripted module. The entry tracks the branch 'main'. I did not check that the PET4D and DICOMSpectRecon catalog entries exist, and I could not read every file.
Not checked: Contents of most files in MyocardialPerfusionImagingLib and the other MPI*.py modules; I only searched them by pattern; Whether logo.png exists (the file is too large to read) and the licensing of the binary images; Whether the catalog entries DICOMSpectRecon and PET4D exist and can be built; Runtime behaviour in Slicer; nothing was executed; Third-party pydicom usage beyond the export code
Questions for the author: Is Resources/Images/Banner.jpg meant to be banner.jpg? Does the build succeed on Linux?; Are the logo and banner artwork original to the author, and can they be distributed under the MIT license?

### Gemini 4 Argon (`google/gemini-4-argon`): needs fixes
MyocardialPerfusionImaging (Tarvos) is a comprehensive, well-written 3D Slicer extension for myocardial perfusion SPECT and PET analysis under the MIT license. It has no security concerns and uses only Slicer's built-in Python packages (numpy, VTK, Qt, pydicom). However, there is a blocking packaging defect in `MyocardialPerfusionImaging/CMakeLists.txt`: `MODULE_PYTHON_RESOURCES` lists `Resources/Images/logo.png` (which is missing from the repository tree; only `Branding/Tarvos_logo.png` exists) and `Resources/Images/banner.jpg` (which is committed as `Banner.jpg` with an uppercase B, breaking case-sensitive Linux builds). Note that the automated heuristic warning about `MPIGatedQC.py` is a false positive, as it is installed via a CMake `foreach` loop. 🔴 Do not merge yet (until the missing/misnamed CMake resource files are fixed).
Not checked: Binary image contents of Branding/Tarvos_logo.png, Branding/Tarvos_banner.jpg, MyocardialPerfusionImaging/Resources/Images/Banner.jpg, report_banner.png, and Screenshots/*.png; Runtime execution of the extension inside 3D Slicer with DICOMSpectRecon and PET4D sample datasets
Questions for the author: `MyocardialPerfusionImaging/CMakeLists.txt` lists `Resources/Images/banner.jpg` and `Resources/Images/logo.png`, whereas the repository contains `MyocardialPerfusionImaging/Resources/Images/Banner.jpg` (capital B) and no `Resources/Images/logo.png`. Can you add/rename those files so CMake configuration succeeds on all platforms?

### GPT-6.1 Terra (`openai/gpt-6.1-terra`): needs fixes
The module build lists a banner with the wrong filename case, preventing a normal case-sensitive build. DICOM exports can also be handed to Castor for automatic forwarding, although the export tooltip describes only a local database and later PACS sending. The reported MPIGatedQC packaging issue is not supported: CMake includes it in the workflow-module loop. Source revision and dependency behavior could not be independently verified. 🔴 Do not merge yet: fix the build resource path and establish informed consent for forwarding patient data.
Not checked: The repository snapshot was supplied as commit ff41c7a937f4546be0fa3bf0040dd43ed25031b4; the Git revision and the current catalog branch main could not be independently resolved.; No build, Slicer runtime, tests, automated checks, or clinical validation were run.; Castor/Pollux implementation, configuration and consent handling, and the source and licenses of DICOMSpectRecon and PET4D were not available.; Large binary resources and images were not inspected; the supplied file inventory identifies logo.png as present even though it was not listed by the resource directory tool.
Questions for the author: Does Castor require an explicit prior opt-in that identifies Pollux and covers forwarding full scene bundles and reports?

