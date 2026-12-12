# AI review: MyocardialPerfusionImaging

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/4burakfe/SlicerMyocardialPerfusionImaging.git at commit `c44fe5baf87d1827cca3a9385c87fef3bb5f61ec`
- Context: pull request 2449 to the Extensions Index
- Panel: full (Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`), GPT-6.1 Terra (`openai/gpt-6.1-terra`), Gemini 4 Argon (`google/gemini-4-argon`))
- Reviewed 2026-12-02T00:34:27Z; cost $1.84

## Overall

| Criterion | claude | gemini | gpt |
|---|---|---|---|
| safety | ok | ok | blocking |
| environment | ok | ok | minor |
| packaging | concern | minor | blocking |
| license | ok | ok | ok |
| soundness | ok | ok | concern |
| utility | minor | ok | ok |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **claude**: Tarvos is a Slicer extension for myocardial perfusion SPECT and PET. It covers DICOM study roles, cardiac reorientation, LV wall detection, polar maps, 3D views, gated QC and review (thickening, motion, EF), and PDF/DICOM report export. It targets nuclear medicine users and depends on DICOMSpectRecon and PET4D.
- **gemini**: Tarvos (MyocardialPerfusionImaging) is a 3D Slicer extension for nuclear medicine clinicians and researchers to process and review myocardial perfusion SPECT and PET studies. It provides a 6-step guided workflow covering study role assignment, reorientation to cardiac axes (SA, HLA, VLA), automatic left ventricular wall segmentation, static stress/rest perfusion review with polar maps and TID, gated quality control, and cine gated review with wall thickening, motion, regional EF, and PDF/DICOM reporting.
- **gpt**: Tarvos provides a 3D Slicer workflow for reviewing myocardial perfusion SPECT and PET studies, including gated studies. It is intended for researchers working with cardiac imaging and provides reorientation, segmentation, visualizations, and reports.

## Disagreements (start here)

### D1. CMake references a banner with the wrong filename capitalization
severity dispute; category packaging; raised by claude, gemini, gpt; outcome after cross-examination: **real, blocking (3 of 3)**
- **claude** (major, medium confidence, quote verified) [`MyocardialPerfusionImaging/CMakeLists.txt:30`](https://github.com/4burakfe/SlicerMyocardialPerfusionImaging/blob/c44fe5baf87d1827cca3a9385c87fef3bb5f61ec/MyocardialPerfusionImaging/CMakeLists.txt#L30): CMakeLists.txt lists Resources/Images/banner.jpg, but the file in the repository is Banner.jpg. On case-sensitive filesystems (Linux build farm) the resource copy during configure or build can fail, which breaks the extension build. Even if the build passes, the intro banner is not found at runtime because of the os.path.exists check.
  ```
    Resources/Images/banner.jpg
  ```
  Suggestion: Rename the file to banner.jpg with git mv, or change the CMake list and the code references to match the actual case.
- **gemini** (minor, high confidence, quote verified) [`MyocardialPerfusionImaging/CMakeLists.txt:30`](https://github.com/4burakfe/SlicerMyocardialPerfusionImaging/blob/c44fe5baf87d1827cca3a9385c87fef3bb5f61ec/MyocardialPerfusionImaging/CMakeLists.txt#L30): `MyocardialPerfusionImaging/CMakeLists.txt` lists `Resources/Images/banner.jpg` in `MODULE_PYTHON_RESOURCES`, and `MyocardialPerfusionImaging/MyocardialPerfusionImaging.py` (line 50) looks up `Resources/Images/banner.jpg`. However, the file committed in the repository is named `MyocardialPerfusionImaging/Resources/Images/Banner.jpg` (capital `B`). On case-sensitive filesystems (such as Linux build agents and Linux user systems), CMake configuration/installation will fail to find `Resources/Images/banner.jpg` or `os.path.exists(BANNER_PATH)` will return False.
  ```
    Resources/Images/banner.jpg
    Resources/Images/logo.png
    Resources/Images/report_banner.png
  ```
  Suggestion: Rename `MyocardialPerfusionImaging/Resources/Images/Banner.jpg` to `MyocardialPerfusionImaging/Resources/Images/banner.jpg` (or update the references in `MyocardialPerfusionImaging/CMakeLists.txt` and `MyocardialPerfusionImaging.py` to match `Banner.jpg`).
- **gpt** (blocking, high confidence, quote verified) [`MyocardialPerfusionImaging/CMakeLists.txt:28`](https://github.com/4burakfe/SlicerMyocardialPerfusionImaging/blob/c44fe5baf87d1827cca3a9385c87fef3bb5f61ec/MyocardialPerfusionImaging/CMakeLists.txt#L28): The available resource is Resources/Images/Banner.jpg, not banner.jpg; reading the lowercase path returned no such file. On a case-sensitive filesystem the scripted-module resource copy cannot find the specified source, preventing the build. The hub also references the lowercase name, so a case-sensitive source installation will not show the banner.
  ```
  set(MODULE_PYTHON_RESOURCES
    Resources/Icons/${MODULE_NAME}.png
    Resources/Images/banner.jpg
    Resources/Images/logo.png
    Resources/Images/report_banner.png
  ```
  Suggestion: Rename the tracked file to banner.jpg or update every reference to the actual capitalization, then verify a clean Linux build.
- claude on re-check: **real: yes, blocking**: CMakeLists.txt:30 lists Resources/Images/banner.jpg, but the listing shows only Banner.jpg. MyocardialPerfusionImaging.py:50 also uses lowercase. Resources/Images/logo.png (CMakeLists.txt:31) does not exist under any capitalization; Resources/Images holds only Banner.jpg and report_banner.png. The missing resource files are listed in slicerMacroBuildScriptedModule RESOURCES, so configure or build should fail for this module. This is a concrete packaging break, not a minor casing nit.
- gpt on re-check: **real: yes, blocking**: MyocardialPerfusionImaging/CMakeLists.txt:28-32 lists `  Resources/Images/banner.jpg` and `  Resources/Images/logo.png`; the Resources/Images listing contains Banner.jpg and report_banner.png, but neither listed path exists with the specified spelling. Lines 36-40 pass these as RESOURCES to slicerMacroBuildScriptedModule, so a normal case-sensitive resource copy/install cannot find them. MyocardialPerfusionImaging/MyocardialPerfusionImaging.py:50 and 147-160 also check the lowercase banner path, falling back to text when absent. The Slicer macro and an actual build were not available to inspect or run.
- gemini on re-check: **real: yes, blocking**: Checked `MyocardialPerfusionImaging/CMakeLists.txt` lines 28-34 and the repository file list (`list_files`). `CMakeLists.txt` lists `Resources/Images/banner.jpg` (and `Resources/Images/logo.png`, which does not exist at all in the repository), whereas the committed file is `MyocardialPerfusionImaging/Resources/Images/Banner.jpg`. Also `MyocardialPerfusionImaging/MyocardialPerfusionImaging.py` line 50 looks up `Resources/Images/banner.jpg`. In Slicer's `ctkMacroCompilePythonScript` (called by `slicerMacroBuildScriptedModule`), missing resource files cause `CMAKE_E copy` build target dependencies to fail on case-sensitive filesystems (Linux build farm).

### D2. Saving a dual-monitor screenshot can silently overwrite another file
single; category safety; raised by gpt; outcome after cross-examination: **real, minor (3 of 3)**
- **gpt** (blocking, high confidence, quote verified) [`MyocardialPerfusionImaging/MyocardialPerfusionImagingLib/dicomexport.py:652`](https://github.com/4burakfe/SlicerMyocardialPerfusionImaging/blob/c44fe5baf87d1827cca3a9385c87fef3bb5f61ec/MyocardialPerfusionImaging/MyocardialPerfusionImagingLib/dicomexport.py#L652): When a second monitor window is captured, choosing a new filename such as exam.png also writes exam_2.png without checking whether that derived path already exists. The file dialog can only confirm replacement of the selected filename, so an unrelated existing exam_2.png can be destroyed without warning.
  ```
          root = path[:-4]
          paths = []
          for number, (_, image) in enumerate(grabs, start=1):
              target = path if number == 1 else f"{root}_{number}.png"
              if not image.save(target, "PNG"):
                  raise ExportError(f"Could not write {target}.")
  ```
  Suggestion: Check all derived paths and obtain explicit overwrite confirmation for each, or allocate unique filenames without replacing existing files.
- claude on re-check: **real: yes, minor**: dicomexport.py:652-657 writes f"{root}_{number}.png" without an exists check. This is real, but the user picked the folder and the base name in a save dialog. The extra file is a screenshot sibling of the chosen name, so the harm is only a possible overwrite of an unrelated *_2.png in that folder. That is an ordinary bug, not blocking safety.
- gpt on re-check: **real: yes, blocking**: MyocardialPerfusionImaging/MyocardialPerfusionImagingLib/dicomexport.py:603-607 asks for only one save path using `path = qt.QFileDialog.getSaveFileName(slicer.util.mainWindow(), title,`. Lines 652-657 then use `            target = path if number == 1 else f"{root}_{number}.png"` and `            if not image.save(target, "PNG"):` without checking that derived file. When another monitor window is captured (lines 362-373), an existing exam_2.png can be overwritten without its own confirmation: concrete unintended user-file destruction.
- gemini on re-check: **real: yes, minor**: Checked `MyocardialPerfusionImaging/MyocardialPerfusionImagingLib/dicomexport.py` lines 638-663. When `grabScreens()` returns more than one image (main viewport plus a Monitor 2 window), `saveScreenshot()` prompts for `path` via `QFileDialog.getSaveFileName` (with default timestamped name `Tarvos_{caseLabel()}_{stamp()}.png`) and writes the second screen to `f"{root}_{number}.png"` without a separate existence check. However, this only occurs when the user manually chooses a non-timestamped filename that happens to have a pre-existing `*_2.png` sibling while using dual-monitor mode; it is a minor usability edge case, not a blocking safety issue.

### D3. Castor handoff may forward DICOM exports without advance disclosure
single; category safety; raised by gpt; outcome after cross-examination: **real, minor (3 of 3)**
- **gpt** (major, medium confidence, quote verified) [`MyocardialPerfusionImaging/MyocardialPerfusionImagingLib/dicomexport.py:311`](https://github.com/4burakfe/SlicerMyocardialPerfusionImaging/blob/c44fe5baf87d1827cca3a9385c87fef3bb5f61ec/MyocardialPerfusionImaging/MyocardialPerfusionImagingLib/dicomexport.py#L311): Screen, scene and report exports contain patient information and call this handoff when Castor is installed. The save tooltip describes writing locally and adding to Slicer's DICOM database, whereas the forwarding notice appears only after the export. The destination, whether it can be remote, and Castor's consent mechanism could not be verified without its source.
  ```
  def addToCastor(paths):
      """Castor DICOM Browser installed and in use: the files go into Castor (copied; sent on to a paired Pollux when
      set there). False without Castor (or when it is switched off): the Slicer DICOM database is used as before."""
  ```
  Suggestion: Clarify and disclose any configured forwarding before saving, and obtain informed consent where data can leave the user's computer; document the destination and behavior.
- claude on re-check: **real: yes, info**: dicomexport.py:311-325 calls CastorDICOMBrowser.saveDicomFiles(paths, "Tarvos") only when the user chose to save or export. The docstring says the files are copied into Castor and sent on only when a pairing is set up there. No network code exists in this extension, and report.py:19 and :51 mention Castor. The export is user-initiated and the forwarding is Castor's own opt-in. Castor's behavior is outside this repo and I could not inspect it. At most this is a disclosure suggestion.
- gpt on re-check: **real: yes, major**: MyocardialPerfusionImaging/MyocardialPerfusionImagingLib/dicomexport.py:311-313 says `    """Castor DICOM Browser installed and in use: the files go into Castor (copied; sent on to a paired Pollux when` / `    set there). False without Castor (or when it is switched off): the Slicer DICOM database is used as before."""`; lines 318-322 call saveDicomFiles, and lines 421 and 481 hand it screen and scene exports. report.py:575-579 does likewise for reports. The screen/scene tooltips at dicomexport.py:54-65 describe a local folder and Slicer database; the Pollux notice at 524-525 is after saving. The risk is conditional: Castor's actual destination, forwarding behavior and any separate consent were not available to verify, so external transmission without consent is not established.
- gemini on re-check: **real: yes, minor**: Checked `MyocardialPerfusionImaging/MyocardialPerfusionImagingLib/dicomexport.py` lines 48-70, 311-340, 421, 481, 524-525 and `MyocardialPerfusionImaging/MyocardialPerfusionImagingLib/report.py` lines 49-52. When the user clicks Save screen/scene/report as DICOM, `addToCastor` calls `CastorDICOMBrowser.saveDicomFiles(list(paths), "Tarvos")` if the separate `CastorDICOMBrowser` extension is installed in Slicer. The report tooltip (report.py:50-51) mentions Castor, whereas the screen/scene tooltips (dicomexport.py:54-70) only mention Slicer's DICOM database and the post-save dialog (dicomexport.py:524-525) notes it was added to Castor. Calling a local Slicer extension API (`CastorDICOMBrowser`) when the user explicitly clicks a DICOM save button is normal inter-extension integration, not unauthorized external data transmission by this extension; the tooltip omission is minor.

### D4. Rating of safety
rating dispute; category safety; raised by claude, gemini, gpt; outcome after cross-examination: **settled by the findings: minor (blocking, ok)**
Ratings: claude ok, gemini ok, gpt blocking
- claude on re-check: **real: yes, minor**: I found no network code, downloads, eval or pickle in the files I inspected: CMakeLists.txt, the Castor handoff in dicomexport.py, the screenshot save, and handoff.json. The overwrite of a derived screenshot filename (D2) is minor. The Castor handoff is user-initiated and local. I did not audit all source files, so this rating is minor, not blocking.
- gpt on re-check: **rating blocking**: The screenshot overwrite is a concrete safety issue: MyocardialPerfusionImaging/MyocardialPerfusionImagingLib/dicomexport.py:654-656 says `            target = path if number == 1 else f"{root}_{number}.png"` / `            if not image.save(target, "PNG"):` without confirmation for the derived path. I also inspected the Castor handoff at lines 311-325 and export paths at 403-421, 454-481, and report.py:555-594; whether Castor sends externally and its consent remain unverified. No code was run.
- gemini on re-check: **rating ok**: Checked `MyocardialPerfusionImaging/MyocardialPerfusionImagingLib/dicomexport.py`, `report.py`, `MyocardialPerfusionImaging.py`, and searched across the codebase for network, subprocess, and deserialization calls. There is no malicious behavior, telemetry, or unsafe code execution. The two items raised under safety (D2 and D3) are minor UI/UX details during user-initiated local saves.

### D5. Rating of packaging
rating dispute; category packaging; raised by claude, gemini, gpt; outcome after cross-examination: **settled: blocking (blocking, blocking)**
Ratings: claude concern, gemini minor, gpt blocking
- claude on re-check: **real: yes, blocking**: CMakeLists.txt:30-31 references Resources/Images/banner.jpg, which exists only as Banner.jpg, and Resources/Images/logo.png, which does not exist at all. Missing RESOURCES entries break the scripted-module build. The Castor handoff.json also references ../Images/logo.png. This is a blocking packaging failure.
- gpt on re-check: **rating blocking**: MyocardialPerfusionImaging/CMakeLists.txt:28-32 includes `  Resources/Images/banner.jpg` and `  Resources/Images/logo.png`; the directory listing has Banner.jpg and report_banner.png only. Lines 36-40 pass the resources into the Slicer scripted-module build macro, making the specified source files unavailable on case-sensitive builds. The helper scripts listed at lines 6-25 were compared with the repository listing. An actual build, Slicer macro implementation, catalog entry, and revision resolution were not available.
- gemini on re-check: **rating blocking**: Checked `MyocardialPerfusionImaging/CMakeLists.txt` lines 28-34 against `list_files`. `MODULE_PYTHON_RESOURCES` lists `Resources/Images/banner.jpg` (actual file is `Banner.jpg`) and `Resources/Images/logo.png` (does not exist in the repository), which breaks `slicerMacroBuildScriptedModule` resource copying on Linux/case-sensitive builds.

### D6. Rating of soundness
rating dispute; category soundness; raised by claude, gemini, gpt; outcome after cross-examination: **settled by the findings: ok (concern, ok)**
Ratings: claude ok, gemini ok, gpt concern
- claude on re-check: **real: yes, minor**: Soundness problems are ordinary and minor. Runtime banner lookups (MyocardialPerfusionImaging.py:50) use a wrong-case path, and the screenshot save can overwrite a sibling _2.png (dicomexport.py:652-657). Exceptions are reported through ExportError and _run. I did not find a major soundness defect.
- gpt on re-check: **rating concern**: MyocardialPerfusionImaging/MyocardialPerfusionImaging.py:240-243 catches step enter/exit failures and only logs `                logging.warning(f"MPI hub: {method}() of step {key} failed", exc_info=True)`; lines 252-254 also fall back to the overview if a step fails to load. This can leave a user without an actionable error during a core workflow. The multi-monitor screenshot overwrite in dicomexport.py:638-657 is an additional concrete defect. I also inspected the hub's observer cleanup and tests at MyocardialPerfusionImaging.py:311-315 and 353-383, and gated QC error handling at MPIGatedQC.py:724-743. Runtime behavior and the full numerical workflow were not tested.
- gemini on re-check: **rating ok**: Checked `MyocardialPerfusionImaging/MyocardialPerfusionImaging.py`, `MyocardialPerfusionImagingLib/dicomexport.py`, `report.py`, `reportpdf.py`, and `toolbar.py`. The module follows Slicer scripted module conventions, manages observers and widget cleanup properly, and handles errors cleanly.


## Findings from some reviewers

### Import prepends the extension directory to the shared Python search path
minor; environment; raised by gpt
- **gpt** (minor, high confidence, quote verified) [`MyocardialPerfusionImaging/MyocardialPerfusionImaging.py:34`](https://github.com/4burakfe/SlicerMyocardialPerfusionImaging/blob/c44fe5baf87d1827cca3a9385c87fef3bb5f61ec/MyocardialPerfusionImaging/MyocardialPerfusionImaging.py#L34): Loading the extension changes module resolution for the whole Slicer process, including other extensions. A conflicting module in that directory could take precedence over another installed module.
  ```
  _MODULE_DIR = os.path.dirname(os.path.abspath(globals().get("__file__", "") or "."))
  if globals().get("__file__") and _MODULE_DIR not in sys.path:
      sys.path.insert(0, _MODULE_DIR)
  ```
  Suggestion: Prefer normal Slicer module packaging and imports without prepending a directory globally, if feasible.

### Tracking a moving branch
info; utility; raised by claude; **quote not found in source**
- **claude** (info, high confidence, quote quote not found) no file cited: The catalog entry uses scm_revision 'main', so the reviewed code can change after approval. The policy allows this, but the review covers only the commit examined.
  ```
  "scm_revision": "main",
  ```
  Suggestion: Consider pinning a commit or tag for releases.

### Uninstalled `colors/` CSV files and multi-megabyte PNG assets in repository
info; packaging; raised by gemini; **quote not found in source**
- **gemini** (info, medium confidence, quote quote not found) [`MyocardialPerfusionImaging/MyocardialPerfusionImagingLib/colortables.py:1`](https://github.com/4burakfe/SlicerMyocardialPerfusionImaging/blob/c44fe5baf87d1827cca3a9385c87fef3bb5f61ec/MyocardialPerfusionImaging/MyocardialPerfusionImagingLib/colortables.py#L1): The repository commits several large binary images (`Branding/Tarvos_logo.png` ~2 MB, `MyocardialPerfusionImaging/Resources/Images/logo.png` ~2 MB, `Screenshots/*.png` ~4.5 MB total) as well as a top-level `colors/` directory of CSV files that are already baked into `colortables.py` as hex strings and are not installed by CMake. While acceptable, optimizing PNG sizes and removing unused source CSVs if no longer needed would keep the repository and package footprint smaller.
  ```
  colors/InfernoCustom__vtkMRMLProceduralColorNode4.csv  (6912 bytes)
  colors/Jotun__vtkMRMLProceduralColorNode5.csv  (6912 bytes)
  colors/PET-DICOMCopy__vtkMRMLProceduralColorNode1.csv  (6912 bytes)
  ```
  Suggestion: Consider compressing the PNG assets (`logo.png` and screenshots) and removing the unused `colors/*.csv` files if they are no longer needed.

### Workflow toolbar and MRML scene observers are installed at Slicer startup
info; environment; raised by gemini
- **gemini** (info, high confidence, quote verified) [`MyocardialPerfusionImaging/MyocardialPerfusionImagingLib/toolbar.py:317`](https://github.com/4burakfe/SlicerMyocardialPerfusionImaging/blob/c44fe5baf87d1827cca3a9385c87fef3bb5f61ec/MyocardialPerfusionImaging/MyocardialPerfusionImagingLib/toolbar.py#L317): All seven modules connect `slicer.app.connect("startupCompleted()", _installToolbar)` at module initialization, which creates `WorkflowToolbar` at Slicer startup even if the user never opens the Myocardial Perfusion Imaging module. While `onSceneChanged` checks `if self.toolbar.visible:` before scheduling a refresh, `onSceneReset` unconditionally runs on `EndCloseEvent` and `EndImportEvent` and calls `session.resetToHub()` and `resetOwnLayout()`. Although those functions guard against acting when an MPI layout or step is not active, registering global scene observers and two hidden `QToolBar` instances on the main window at Slicer startup rather than when the module is first entered adds unnecessary startup overhead for users who are not using this extension.
  ```
          self.sceneObservations = [slicer.mrmlScene.AddObserver(event, self.onSceneChanged) for event in
                                    (slicer.mrmlScene.NodeAddedEvent, slicer.mrmlScene.NodeRemovedEvent,
                                     slicer.mrmlScene.EndCloseEvent, slicer.mrmlScene.EndImportEvent)]
          # a closed or loaded scene starts again on the overview, in Four-Up (the toolbar exists from startup,
          # also before the hub was opened)
          self.sceneObservations += [slicer.mrmlScene.AddObserver(event, self.onSceneReset) for event in
  ```
  Suggestion: Consider installing the `WorkflowToolbar` lazily when the user first enters the `MyocardialPerfusionImaging` hub (or a step module) rather than on `startupCompleted()`.


## Reviewer summaries

### Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`): needs fixes
I read the CMake files, the catalog entry, MPIGated.py, geometry.py, the LICENSE and the parts of dicomexport.py and parameters.py that my searches flagged. I found no network access, package installation, subprocess use, or eval/exec/pickle. The license is MIT. The README and report carry a research-use disclaimer. The scan hint about MPIGatedQC.py is a false positive: it is installed as its own module in the CMake foreach loop. The one concrete problem is a filename case mismatch: CMake lists Resources/Images/banner.jpg, but the repository file is Banner.jpg. That can break configuration on case-sensitive filesystems (Linux builds). I did not read most of the large module files.
Not checked: MPIReview.py, MPIGatedQC.py, MPIMyocardium.py, MPIProcessing.py, MPIDataRoles.py and most of MyocardialPerfusionImagingLib were not read in full (only targeted regex searches); The large logo.png files could not be read; Whether DICOMSpectRecon and PET4D exist in the index; A real build and load of the extension was not run; Report/DICOM export content (patient identifiers in files) was only skimmed
Questions for the author: Is the Resources/Images banner file named Banner.jpg or banner.jpg in the git index, and does the Linux build pass?

### Gemini 4 Argon (`google/gemini-4-argon`): no concerns
MyocardialPerfusionImaging (Tarvos) is a well-written, self-contained 3D Slicer extension for myocardial perfusion SPECT and PET analysis under the MIT license. It relies exclusively on Slicer's built-in libraries (`numpy`, `vtk`, `qt`, `ctk`, `pydicom`), makes no network or subprocess calls, and properly declares its `DICOMSpectRecon` and `PET4D` dependencies in both `CMakeLists.txt` and the catalog entry. Note that the automated scan warning about `MPIGatedQC.py` is a false positive because `MyocardialPerfusionImaging/CMakeLists.txt` installs all six step modules in a `foreach` loop. One minor packaging issue should be fixed: `Resources/Images/Banner.jpg` has a capital `B` on disk but is referenced as `banner.jpg` in `CMakeLists.txt` and `MyocardialPerfusionImaging.py`. 🟢 Recommend merge.
Not checked: Binary contents of Branding/Tarvos_logo.png and MyocardialPerfusionImaging/Resources/Images/logo.png (2 MB each); Runtime execution of the extension inside 3D Slicer
Questions for the author: On Linux (case-sensitive filesystems), `MyocardialPerfusionImaging/CMakeLists.txt` and `MyocardialPerfusionImaging.py` reference `Resources/Images/banner.jpg` while the file on disk is `Resources/Images/Banner.jpg`. Could you rename the file to lowercase `banner.jpg` so Linux builds and packaging succeed?

### GPT-6.1 Terra (`openai/gpt-6.1-terra`): needs fixes
The reviewed snapshot has a case-sensitive resource mismatch that prevents a normal Linux build, and dual-monitor screenshot saving can overwrite an unrelated existing file without confirmation. DICOM export also delegates to Castor, which may forward files to Pollux, without describing that behavior before saving; the external forwarding behavior needs clarification. The MPIGatedQC packaging hint is incorrect: CMake lists it as a separate scripted module. The catalog tracks main, and I could not verify which commit main currently resolves to or inspect the external dependencies. 🔴 Do not merge yet: fix the build resource mismatch and unintended overwrite, and clarify forwarding behavior.
Not checked: No code was executed; Slicer runtime, clean builds, automated tests, and CI results were not available.; The supplied source snapshot could not be independently tied to commit c44fe5baf87d1827cca3a9385c87fef3bb5f61ec, and the catalog's moving main branch could not be resolved.; DICOMSpectRecon, PET4D and the optional Castor/Pollux implementation, including their distribution terms and network behavior, were not accessible for inspection.; The large logo files were described as unavailable to read; their presence and contents could not be verified from the tool listing.; The full numerical algorithms and clinical accuracy were not comprehensively validated.
Questions for the author: When Castor forwards an export to Pollux, can the destination be on another computer, and where does the user opt in to forwarding Tarvos exports?

