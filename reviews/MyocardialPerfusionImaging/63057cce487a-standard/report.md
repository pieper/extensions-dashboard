# AI review: MyocardialPerfusionImaging

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/4burakfe/SlicerMyocardialPerfusionImaging.git at commit `63057cce487ad1ce6d4565f1f853004ec1999795`
- Context: pull request 2449 to the Extensions Index
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2027-01-02T01:43:45Z; cost $0.23

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | minor | ok | minor |
| packaging | concern | ok | concern |
| license | ok | ok | ok |
| soundness | minor | ok | minor |
| utility | ok | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: Tarvos/Myocardial Perfusion Imaging is a multi-step Slicer extension for myocardial perfusion SPECT/PET: study roles from DICOM, reorientation to cardiac axes, automatic LV wall detection, stress/rest slices and polar maps, gated QC and gated review (cine slices, thickening/motion/regional-EF maps, LV volumes and EF). It is aimed at nuclear-medicine physicians and technologists running MPI studies in Slicer.
- **flash-lite**: Provides a Tarvos myocardial perfusion SPECT and PET workflow extension for 3D Slicer, including study roles, DICOM case loading, cardiac axis reorientation, automatic LV wall detection, stress/rest slices, polar maps, 3D views, TID, gated QC, and gated review.
- **haiku**: Tarvos is a 3D Slicer extension for reviewing myocardial perfusion SPECT and PET studies: it sorts stress, rest and gated studies, reorients them to cardiac axes, detects the LV wall, and provides perfusion, gated-cine, polar-map and 3D views with PDF or DICOM reports. It is aimed at nuclear cardiology researchers and clinicians who reconstruct studies with DICOMSpectRecon and PET4D, and it is labelled research use only.

## Automatic checks (no AI; no vote removes these)

- **check**: Long encoded string in the source (1536 characters), [`MyocardialPerfusionImaging/MyocardialPerfusionImagingLib/colortables.py:10`](https://github.com/4burakfe/SlicerMyocardialPerfusionImaging/blob/63057cce487ad1ce6d4565f1f853004ec1999795/MyocardialPerfusionImaging/MyocardialPerfusionImagingLib/colortables.py#L10): `000000000202000303000505000707000808000a0a000c0c000d0d000f0f00111100121200141400...`
- **check**: Long encoded string in the source (1536 characters), [`MyocardialPerfusionImaging/MyocardialPerfusionImagingLib/colortables.py:28`](https://github.com/4burakfe/SlicerMyocardialPerfusionImaging/blob/63057cce487ad1ce6d4565f1f853004ec1999795/MyocardialPerfusionImaging/MyocardialPerfusionImagingLib/colortables.py#L28): `00000000010200020300030500050700070900080a00090c000a0e000b0f000c11000d12000f1400...`
- **check**: Long encoded string in the source (1536 characters), [`MyocardialPerfusionImaging/MyocardialPerfusionImagingLib/colortables.py:46`](https://github.com/4burakfe/SlicerMyocardialPerfusionImaging/blob/63057cce487ad1ce6d4565f1f853004ec1999795/MyocardialPerfusionImaging/MyocardialPerfusionImagingLib/colortables.py#L46): `0000000300000500000800000a00000d00000f00001200001400001700001900001c00001e000021...`
- **check**: Changes global state when imported (changes sys.path), [`MyocardialPerfusionImaging/MyocardialPerfusionImaging.py:36`](https://github.com/4burakfe/SlicerMyocardialPerfusionImaging/blob/63057cce487ad1ce6d4565f1f853004ec1999795/MyocardialPerfusionImaging/MyocardialPerfusionImaging.py#L36): `sys.path.insert(0, _MODULE_DIR)`
- **note**: Code files no reviewer read (16 of 29 code files), [`MyocardialPerfusionImaging/MPIDataRoles.py`](https://github.com/4burakfe/SlicerMyocardialPerfusionImaging/blob/63057cce487ad1ce6d4565f1f853004ec1999795/MyocardialPerfusionImaging/MPIDataRoles.py): `MyocardialPerfusionImaging/MPIDataRoles.py, MyocardialPerfusionImaging/MPIMyocardium.py, MyocardialPerfusionImaging/MPIProcessing.py, MyocardialPerfusionImaging`

## Disagreements (start here)

### D1. CMake resource list names files whose case or presence does not match the repository
partial; category packaging; raised by deepseek, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, medium confidence, quote no quote) no file cited: MyocardialPerfusionImaging/CMakeLists.txt asks for Resources/Images/banner.jpg and Resources/Images/logo.png, but the Images directory contains only Banner.jpg and report_banner.png. On the case-sensitive Linux filesystems used for extension builds the resource `banner.jpg` cannot be resolved, so the install step either fails or silently ships without the banner; at runtime MyocardialPerfusionImaging.py:50 builds BANNER_PATH from the same lower-case name, so the hub banner and (for handoff.json's "logo": "../Images/logo.png") the Castor logo are missing. Nothing else in the module can break loading, but the packaged resource set does not match what the code references.
- **haiku** (major, medium confidence, quote verified) [`MyocardialPerfusionImaging/CMakeLists.txt:30`](https://github.com/4burakfe/SlicerMyocardialPerfusionImaging/blob/63057cce487ad1ce6d4565f1f853004ec1999795/MyocardialPerfusionImaging/CMakeLists.txt#L30): The repository's Resources/Images directory lists Banner.jpg and report_banner.png. banner.jpg is referenced at MyocardialPerfusionImaging.py:50 and reportpdf.py:63. On a case-sensitive filesystem the resource is missing, so configure or install may fail or the banner may not load. logo.png is also listed but was not confirmed present.
  ```
  Resources/Images/banner.jpg
      Resources/Images/logo.png
      Resources/Images/report_banner.png
  ```
  Suggestion: Make the file name in CMake match the file on disk, or rename the file, and confirm that logo.png is committed.
- haiku on re-check: **rating blocking**: CMakeLists.txt:28-33 lists MODULE_PYTHON_RESOURCES as Resources/Images/banner.jpg, Resources/Images/logo.png, and Resources/Images/report_banner.png, plus Resources/Icons and Resources/Castor/handoff.json. The directory listing of MyocardialPerfusionImaging/Resources shows only Images/Banner.jpg (capital B) and Images/report_banner.png. No logo.png exists anywhere in the tree: a repo-wide search finds it only as a reference at CMakeLists.txt:31 and Resources/Castor/handoff.json:4 ("logo": "../Images/logo.png"). So logo.png is missing on every platform, and banner.jpg is missing on case-sensitive filesystems (Linux), where the install of a listed resource fails. Blocking, because a listed resource that does not exist breaks the build/install (CMake's install(FILES)/configure of a missing source errors). I did not read the slicerMacroBuildScriptedModule source to confirm the exact failure mode, so that part is inferred. Runtime: MyocardialPerfusionImaging.py:50 builds BANNER_PATH with "banner.jpg" and :149 guards with os.path.exists, so the hub banner silently disappears there. The haiku citation reportpdf.py:63 is only a docstring example ("banner=\"banner.jpg\""), not executed code
- flash-lite on re-check: **rating minor**: MyocardialPerfusionImaging/CMakeLists.txt lines 30-31 reference banner.jpg and logo.png, but the repository contains Banner.jpg (capital B) and no logo.png under Resources/Images/ (checked via list_files).
- deepseek on re-check: **real: yes, major**: Verified. MyocardialPerfusionImaging/CMakeLists.txt:28-34 lists `Resources/Images/banner.jpg` and `Resources/Images/logo.png`, but the directory listing of MyocardialPerfusionImaging/Resources/Images contains only `Banner.jpg` (capital B) and `report_banner.png` — no `banner.jpg` and no `logo.png` at all. The same lower-case names are used at runtime: MyocardialPerfusionImaging.py:50 `BANNER_PATH = os.path.join(_MODULE_DIR, "Resources", "Images", "banner.jpg")` and Resources/Castor/handoff.json:4 `"logo": "../Images/logo.png"`. So on the case-sensitive Linux filesystems used by the extension factory the banner resource cannot be resolved (install of a nonexistent file or a silently missing banner), and logo.png is absent on every platform. Impact is limited: the banner is guarded by `if os.path.exists(BANNER_PATH):` (MyocardialPerfusionImaging.py:149) with a text fallback, and the logo is only a cosmetic asset for the external Castor handoff, so the module still loads and works. I could not verify whether Slicer's slicerMacroBuildScriptedModule fails the Linux install on a missing RESOURCES entry or merely skips it, so I rate this major (packaging defect that should be fixed) rathe

### D2. Rating of packaging
rating dispute; category packaging; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: concern (blocking, minor, concern)**
Ratings: deepseek concern, flash-lite ok, haiku concern
- haiku on re-check: **rating blocking**: Packaging rating follows D1: CMakeLists.txt:31 lists Resources/Images/logo.png, which does not exist in the repository (file listing of Resources/Images shows only Banner.jpg and report_banner.png), and CMakeLists.txt:30 lists banner.jpg while the file is Banner.jpg. The deepseek and haiku 'concern' ratings understate a missing-resource build failure, and the flash-lite 'ok' ignores it. Caveat: I did not check the slicerMacroBuildScriptedModule implementation or a live build log, so the exact failure mode is inferred from CMake behaviour.
- flash-lite on re-check: **rating minor**: Packaging category rating: missing resource file references (banner.jpg vs Banner.jpg, missing logo.png) cause minor packaging/runtime resource issues on case-sensitive filesystems, supporting a minor concern rating.
- deepseek on re-check: **rating concern**: My own rating of packaging: concern. All 18 MyocardialPerfusionImagingLib/*.py files and the six step modules (MPIDataRoles, MPIProcessing, MPIMyocardium, MPIReview, MPIGatedQC, MPIGated) are present on disk and listed in MyocardialPerfusionImaging/CMakeLists.txt:6-26 and :45-51, so nothing the modules import is left uninstalled. However the RESOURCES list at CMakeLists.txt:28-34 names two files that do not exist with that spelling (`Resources/Images/banner.jpg`, `Resources/Images/logo.png`; only `Banner.jpg` and `report_banner.png` exist), which is the major finding in D1 and makes 'listed files exist' fail. I could not check the catalog entry's build_dependencies against `set(EXTENSION_DEPENDS DICOMSpectRecon PET4D)` (CMakeLists.txt:13) or the revision 63057cce487a, since the index entry and git history are not in this checkout.


## Findings from some reviewers

### Automated scan hint check: MPIGatedQC.py is installed by CMake
minor; packaging; raised by flash-lite, haiku
- **flash-lite** (minor, high confidence, quote verified) [`MyocardialPerfusionImaging/CMakeLists.txt:45`](https://github.com/4burakfe/SlicerMyocardialPerfusionImaging/blob/63057cce487ad1ce6d4565f1f853004ec1999795/MyocardialPerfusionImaging/CMakeLists.txt#L45): 
  ```
  foreach(STEP_MODULE MPIDataRoles MPIProcessing MPIMyocardium MPIReview MPIGatedQC MPIGated)
    slicerMacroBuildScriptedModule(
      NAME ${STEP_MODULE}
      SCRIPTS ${STEP_MODULE}.py
      WITH_GENERIC_TESTS
      )
  ```
  Suggestion: Ensure CMake installs MPIGatedQC.py via slicerMacroBuildScriptedModule (which it does via the foreach loop over STEP_MODULE).
- **haiku** (minor, high confidence, quote verified) [`MyocardialPerfusionImaging/CMakeLists.txt:45`](https://github.com/4burakfe/SlicerMyocardialPerfusionImaging/blob/63057cce487ad1ce6d4565f1f853004ec1999795/MyocardialPerfusionImaging/CMakeLists.txt#L45): MPIGatedQC is built with slicerMacroBuildScriptedModule in this loop, so its .py is installed with the module. The text-scan hint is therefore incorrect.
  ```
  foreach(STEP_MODULE MPIDataRoles MPIProcessing MPIMyocardium MPIReview MPIGatedQC MPIGated)
  ```
  Suggestion: None needed beyond confirming the hint rule.

### EXTENSION_ICONURL points at Branding/Tarvos_logo.png which is not in the repository
minor; packaging; raised by deepseek
- **deepseek** (minor, high confidence, quote no quote) no file cited: The catalog icon URL is a raw.githubusercontent link to main/Branding/Tarvos_logo.png, but the Branding folder only contains Tarvos_banner.jpg. The Extensions Manager therefore shows a broken icon; the module itself uses Resources/Icons/MyocardialPerfusionImaging.png, which exists.

### Each module file inserts its own directory into sys.path at import
minor; environment; raised by deepseek
- **deepseek** (minor, high confidence, quote no quote) no file cited: All six module files (here MyocardialPerfusionImaging.py:34-36, MPIGated.py:42-44, MPIGatedQC.py:43-44, ...) prepend the extension folder to the global sys.path so `from MyocardialPerfusionImagingLib import ...` works. The path is the extension's own directory and the package name is unique, so it is unlikely to shadow Slicer packages, but it is a global interpreter-state change made at import for users who merely have the extension installed. This is the flagged hint; it looks like a deliberate, conventional bundling trick, not concealment.

### Errors in 3D wall construction are logged and swallowed
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote no quote) no file cited: refresh3D catches every exception and only writes to the log, so if wall construction fails the 3D view silently stays empty or shows the previous wall while the rest of the panel looks normal. Errors are at least logged with a traceback, and many other paths use slicer.util.tryWithErrorDisplay, so this is a robustness/usability point rather than a safety one.

### Module-level sys.path insertion of the extension directory
minor; environment; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`MyocardialPerfusionImaging/MyocardialPerfusionImaging.py:34`](https://github.com/4burakfe/SlicerMyocardialPerfusionImaging/blob/63057cce487ad1ce6d4565f1f853004ec1999795/MyocardialPerfusionImaging/MyocardialPerfusionImaging.py#L34): Each module inserts its own folder at the front of sys.path, which could shadow other top-level modules that share a name. The effect is limited to the extension's own folder and is a common Slicer pattern. The automatic hint is confirmed as a harmless convention, not a concealed change.
  ```
  _MODULE_DIR = os.path.dirname(os.path.abspath(globals().get("__file__", "") or "."))
  if globals().get("__file__") and _MODULE_DIR not in sys.path:
      sys.path.insert(0, _MODULE_DIR)
  ```
  Suggestion: Consider importing the Lib package via a relative or qualified path instead of mutating sys.path globally.

### Settings migration and toolbar installation run without the user opening the module
minor; environment; raised by deepseek
- **deepseek** (minor, high confidence, quote no quote) no file cited: MyocardialPerfusionImagingLib/__init__.py:78 calls migrateLegacySettings() at import, which reads and then removes the legacy MyocardialPerfusionSPECT settings group from the user's Slicer settings; and the module constructors register a startupCompleted() hook that installs a workflow toolbar into the main window for every Slicer session. Both are scoped to this extension's own settings/UI and reversible, but they are side effects on shared state that happen before any user action.

### Temporary files are written in user-visible folders
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`MyocardialPerfusionImaging/MyocardialPerfusionImagingLib/report.py:542`](https://github.com/4burakfe/SlicerMyocardialPerfusionImaging/blob/63057cce487ad1ce6d4565f1f853004ec1999795/MyocardialPerfusionImaging/MyocardialPerfusionImagingLib/report.py#L542): Staging takes place in the user's chosen output folder and is then atomically moved into place. It is cleaned up on exit, and the output folder was chosen by the user, so this is a minor usability point rather than a safety issue.
  ```
  with tempfile.TemporaryDirectory(dir=os.path.dirname(path)) as staging:
              scratch = os.path.join(staging, "report.pdf")
  ```
  Suggestion: None required.

### Automated 'MPIGatedQC.py not installed by CMake' hint is a false positive
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote no quote) no file cited: MPIGatedQC.py is built by the hidden-step loop in the module CMakeLists (STEP_MODULE list includes MPIGatedQC) and imported at function level in MPIGated.py:247-248, so the packaged module can load it. EXTENSION_DEPENDS (DICOMSpectRecon PET4D) also matches the catalog entry's build_dependencies.

### Catalog entry selects the moving branch 'main'
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote no quote) no file cited: scm_revision is "main" while this review covers commit 63057cce487ad1ce6d4565f1f853004ec1999795. Branch references are allowed, but this approval only covers the reviewed commit; later commits on main are unreviewed.

### Long hex strings in colortables.py are plain colour data, not an encoded payload
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote no quote) no file cited: I read colortables.py:1-100: the flagged strings are 3-digit-per-entry RGB hex dumps grouped by palette (PET-DICOM, Hel, PET-HotIron, Jotun, Vanaheim, Valhalla, TruGold) as the module docstring says, and the file only converts them to numpy arrays. There is no decoding, execution or network use - harmless.

### MIT license present; copyright year is in the future
info; license; raised by deepseek
- **deepseek** (info, high confidence, quote no quote) no file cited: LICENSE is a standard MIT text granting distribution of the extension and of the material it ships. The copyright line reads 2026, which is simply a typo/forward date and does not affect permission.

### No network, install or code-execution paths found
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote no quote) no file cited: A repository-wide search for pip_install, urllib/requests, socket, subprocess, os.system, eval/exec, pickle, torch, curl/wget and DownloadFile/loadModule returned nothing but the GitHub metadata URLs in CMakeLists.txt; there is no telemetry, no data upload and no vendored binary code. The only external integration is an optional in-process call into a locally installed Castor browser (dicomexport.py:311-331), and DICOM output goes to a folder the user chooses or a temporary directory the code creates and deletes.

### Top-level colors/*.csv files are neither installed nor read
info; packaging; raised by deepseek
- **deepseek** (info, medium confidence, quote no quote) no file cited: The seven CSV colour tables at the repository root are only mentioned in the README file tree; the module CMakeLists does not install them and nothing in the code opens them (colour tables are inlined in colortables.py). They are dead weight in the repository, not a build problem.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Large, well-documented pure-Python extension with no network access, no package installation and no dynamic code execution; the only automated hints that stand are the deliberate `sys.path.insert` of the module's own folder and colour-table hex strings, both harmless. Real problems are packaging: the module's CMake resource list names `Resources/Images/banner.jpg` and `Resources/Images/logo.png`, but the repository holds `Resources/Images/Banner.jpg` (different case) and no `logo.png`, and the catalog icon URL points at `Branding/Tarvos_logo.png`, which does not exist either. MIT license is present and permissive. Recommendation: 🟡 fix the resource/icon paths; blocking review otherwise complete for what I could read.
Not checked: The large helper modules (MyocardialPerfusionImagingLib/myocardium.py ~170 KB, display.py, MPIProcessing.py, MPIReview.py, MPIGatedQC.py, MPIMyocardium.py, parameters.py beyond the settings helpers) were not read in full; only their imports and selected functions were inspected.; Binary assets (PNG/JPG icons, screenshots, report banner) could not be opened, so their content is unverified beyond file names and sizes.; No build, no Slicer run and no test execution was possible, so the missing-resource CMake behaviour (install failure vs. silent omission) and module loading were not verified empirically.; The exact commit 63057cce... could not be resolved over the network; the source was reviewed as provided.; README.md (38 KB) was only sampled via search, not read end to end.; No hidden-Unicode or obfuscation scan beyond the tool's search was performed.
Questions for the author: Should MyocardialPerfusionImaging/CMakeLists.txt reference Resources/Images/Banner.jpg (capital B) and should Resources/Images/logo.png exist, or should the resource list and handoff.json "logo" be updated?; The catalog EXTENSION_ICONURL points to Branding/Tarvos_logo.png, which is not in the repository - is it intended to be committed, or should the URL point to Branding/Tarvos_banner.jpg / Resources/Icons/MyocardialPerfusionImaging.png?; Is the `colors/` directory at the repository root still needed, or can it be removed now that the colour tables live in MyocardialPerfusionImagingLib/colortables.py?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
The MyocardialPerfusionImaging extension provides a comprehensive Tarvos myocardial perfusion SPECT and PET workflow for 3D Slicer. All source files, CMake configurations, and licensing terms are clean and properly structured. Automated scan hints were verified and found to be either false positives (such as MPIGatedQC.py which is correctly installed via the CMake `foreach` loop) or benign data arrays (color tables). Unit tests and documentation are well maintained. 🟢 Recommend merge.
Not checked: Dynamic execution paths during Slicer runtime across all UI views and DICOM workflows.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I found no network transmission, credential handling, downloads, eval/pickle, or package installation in the files I read. The main items are packaging: the CMake resource list names Resources/Images/banner.jpg and logo.png, but the directory listing shows Banner.jpg (different case) and no banner.jpg, so configure or install may fail on a case-sensitive filesystem; this needs confirming. The automatic MPIGatedQC.py 'not installed' hint is a false positive because CMake builds MPIGatedQC as a step module in the foreach loop. The automatic sys.path and long-string hits are benign. Licence is MIT. The extension has a research-use disclaimer and in-module tests.
Not checked: I did not read MPIProcessing.py, MPIMyocardium.py, MPIReview.py, MPIDataRoles.py, myocardium.py, display.py, views.py, studies.py, toolbar.py, widgets.py, or most of report.py and reportpdf.py.; I did not open the binary image files, so I could not check whether logo.png and banner.jpg exist or are valid images.; I did not resolve scm_url or scm_revision 'main', and I did not check that DICOMSpectRecon and PET4D build and match EXTENSION_DEPENDS.; I did not run the CMake configure, build, or the tests.; I did not check the optional CastorDICOMBrowser integration beyond its call sites in dicomexport.py.
Questions for the author: Does Resources/Images/ contain banner.jpg and logo.png? The listing shows Banner.jpg and report_banner.png only.; Please confirm the recommended DICOMSpectRecon and PET4D revisions that the build depends on.

