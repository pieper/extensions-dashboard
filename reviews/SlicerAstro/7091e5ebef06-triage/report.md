# AI review: SlicerAstro

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/Punzo/SlicerAstro.git at commit `7091e5ebef063f22ec986698eff441f9524d6ca4`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-13T05:29:06Z; cost $0.11

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | minor | ok | concern |
| packaging | minor | ok | minor |
| license | ok | ok | concern |
| soundness | ok | ok | minor |
| utility | ok | ok | ok |
| **overall** | minor issues | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: SlicerAstro is a 3D Slicer extension for interactive visualisation and analysis of astronomical FITS data cubes and images (HI and other spectral-line observations): WCS-aware 2D/3D views, smoothing, masking, statistics, moment maps, PV slices/diagrams, 3DBarolo kinematic modelling, reprojection/mosaicking, Virtual Observatory sky search, and a VR-capable AstroWorkbench. It targets radio-astronomy researchers rather than clinicians.
- **flash-lite**: SlicerAstro is a 3D Slicer extension for interactive 3D visualization and analysis of astronomical data cubes and images (FITS), spectral-line observations, volume rendering, masks, moment maps, position-velocity diagrams, kinematic models, reprojection, and Virtual Observatory searches.
- **haiku**: SlicerAstro is a set of 3D Slicer extensions for interactive visualisation and analysis of astronomical FITS data cubes, mainly HI spectral-line data, covering moment maps, masks, PV diagrams, reprojection, 3DBarolo kinematic modelling, a VR workbench, and Virtual Observatory sky search. It is for radio and optical astronomers working in Slicer.

## Automatic checks (no AI; no vote removes these)

- **check**: Build downloads without a checksum or pinned version (branch, not a commit or release), [`SuperBuild/External_bbarolo.cmake:42`](https://github.com/Punzo/SlicerAstro/blob/7091e5ebef063f22ec986698eff441f9524d6ca4/SuperBuild/External_bbarolo.cmake#L42): `ExternalProject_Add(... GIT_TAG ${${SUPERBUILD_TOPLEVEL_PROJECT}_${proj}_GIT_TAG} ...)`
- **check**: Build downloads without a checksum or pinned version (branch, not a commit or release), [`SuperBuild/External_cfitsio.cmake:48`](https://github.com/Punzo/SlicerAstro/blob/7091e5ebef063f22ec986698eff441f9524d6ca4/SuperBuild/External_cfitsio.cmake#L48): `ExternalProject_Add(... GIT_TAG ${${SUPERBUILD_TOPLEVEL_PROJECT}_${proj}_GIT_TAG} ...)`
- **check**: Build downloads without a checksum or pinned version (branch, not a commit or release), [`SuperBuild/External_erfa.cmake:43`](https://github.com/Punzo/SlicerAstro/blob/7091e5ebef063f22ec986698eff441f9524d6ca4/SuperBuild/External_erfa.cmake#L43): `ExternalProject_Add(... GIT_TAG ${${SUPERBUILD_TOPLEVEL_PROJECT}_${proj}_GIT_TAG} ...)`
- **check**: Build downloads without a checksum or pinned version (branch, not a commit or release), [`SuperBuild/External_wcslib.cmake:39`](https://github.com/Punzo/SlicerAstro/blob/7091e5ebef063f22ec986698eff441f9524d6ca4/SuperBuild/External_wcslib.cmake#L39): `ExternalProject_Add(... GIT_TAG ${${SUPERBUILD_TOPLEVEL_PROJECT}_${proj}_GIT_TAG} ...)`
- **check**: Runs code built at run time (exec/eval), [`.github/ci/coverage/slicerrc_coverage.py:22`](https://github.com/Punzo/SlicerAstro/blob/7091e5ebef063f22ec986698eff441f9524d6ca4/.github/ci/coverage/slicerrc_coverage.py#L22): `exec(compile(_source.read(), _file, "exec"), {"__name__": "_coverage_" + os.path.basename(_file)[:-3], "__file__": _file})`
- **check**: Runs code built at run time (exec/eval), [`AstroVolume/Testing/Python/AstroVolumeSelfTest.py:91`](https://github.com/Punzo/SlicerAstro/blob/7091e5ebef063f22ec986698eff441f9524d6ca4/AstroVolume/Testing/Python/AstroVolumeSelfTest.py#L91): `tester = eval(evalString)`
- **note**: Code files no reviewer read (93 of 152 code files), [`SuperBuild.cmake`](https://github.com/Punzo/SlicerAstro/blob/7091e5ebef063f22ec986698eff441f9524d6ca4/SuperBuild.cmake): `SuperBuild.cmake, .github/ci/annotate-errors.sh, .github/ci/build-extension.sh, .github/ci/install-system-packages.sh, .github/ci/coverage/coverage.sh, .github/`

## Disagreements (start here)

### D1. Sky-search install upgrades astropy, a Slicer-bundled package, in the shared Python
partial; category environment; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (minor, medium confidence, quote verified) [`AstroVO/Widgets/qSlicerAstroVOBrowser.cxx:5187`](https://github.com/Punzo/SlicerAstro/blob/7091e5ebef063f22ec986698eff441f9524d6ca4/AstroVO/Widgets/qSlicerAstroVOBrowser.cxx#L5187): When the user asks for the sky search, the browser starts `PythonSlicer -m pip install pyvo>=1.6 astropy>=7` in a child process. This writes into the same Python environment Slicer and every other extension use; the requirements are lower-bound only, so pip may resolve and upgrade shared dependencies (e.g. numpy) that Slicer bundles. It is user-initiated rather than at import, which limits the blast radius, but the effect outlives the module.
  ```
      pip->start(this->Jobs->pythonExecutable(), QStringList() << "-m" << "pip" << "install" << "pyvo>=1.6" << "astropy>=7");
  ```
  Suggestion: Show an explicit confirmation naming the packages and the target environment before running pip, and pass `--no-deps`/constraints or `--upgrade-strategy only-if-needed` so Slicer-bundled packages such as numpy are not replaced.
- **haiku** (major, medium confidence, quote verified) [`AstroVO/Widgets/qSlicerAstroVOBrowser.cxx:5187`](https://github.com/Punzo/SlicerAstro/blob/7091e5ebef063f22ec986698eff441f9524d6ca4/AstroVO/Widgets/qSlicerAstroVOBrowser.cxx#L5187): The install goes into the shared PythonSlicer environment. Slicer bundles Astropy (docs/user_guide/scripting.md:31), so requiring astropy>=7 can upgrade it for every user and extension, which may break other tools. The user is asked first (lines 5156-5158), so this is not a safety block.
  ```
  pip->start(this->Jobs->pythonExecutable(), QStringList() << "-m" << "pip" << "install" << "pyvo>=1.6" << "astropy>=7");
  ```
  Suggestion: Install into an isolated per-user location, or pin the exact bundled astropy version when it already satisfies requirements. Document the effect on the shared environment, or check the installed version before running pip.

### D2. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern

### D3. Rating of license
rating dispute; category license; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: ok (2 of 3)**
Ratings: deepseek ok, flash-lite ok, haiku concern


## Findings from some reviewers

### Bundled GPL/LGPL third-party libraries need a license-compatibility note
minor; license; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`CMakeLists.txt:247`](https://github.com/Punzo/SlicerAstro/blob/7091e5ebef063f22ec986698eff441f9524d6ca4/CMakeLists.txt#L247): These third-party runtime libraries are installed with the extension. FFTW is GPL and WCSLIB is LGPL/GPL, while the extension is BSD-3 (LICENSE). The distribution terms for these bundled libraries are not stated in the repository.
  ```
  foreach(library IN ITEMS ${CFITSIO_LIBRARY} ${WCSLIB_LIBRARY} ${FFTW3_LIBRARY} ${ERFA_LIBRARY} ${BBAROLO_LIBRARY})
  ```
  Suggestion: Add a third-party notices file listing each bundled library, its license, and the source revision. Confirm that the GPL-licensed components are compatible with how they are distributed.

### Multi-megabyte media and test data committed to the source repository
minor; packaging; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`AstroWorkbench/CMakeLists.txt:30`](https://github.com/Punzo/SlicerAstro/blob/7091e5ebef063f22ec986698eff441f9524d6ca4/AstroWorkbench/CMakeLists.txt#L30): A 7 MB Ogg Vorbis music file used by the VR workbench and a 3 MB FITS test cube are stored in the repository and installed with the extension, inflating every clone and every extension package. They are not executable payloads, so this is a packaging/size issue rather than a safety one.
  ```
  set(MODULE_PYTHON_RESOURCES
    Resources/Icons/${MODULE_NAME}.png
    Resources/VR/Holst-Venus-MuseScore.ogg
  ```
  Suggestion: Download the music and the large test cube on demand (as the sample data already are, with SHA256 checksums) instead of committing them.

### Automated 'branch, not a commit' hints are refuted: all superbuild GIT_TAGs are full commit hashes
info; safety; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`SuperBuild/External_bbarolo.cmake:23`](https://github.com/Punzo/SlicerAstro/blob/7091e5ebef063f22ec986698eff441f9524d6ca4/SuperBuild/External_bbarolo.cmake#L23): The mechanical check flagged the ExternalProject_Add GIT_TAG lines as unpinned branches. In the files, each GIT_TAG is a 40-character commit SHA, so builds are reproducible; the comment text mentioning a branch is only descriptive.
  ```
    ExternalProject_SetIfNotDefined(
      ${SUPERBUILD_TOPLEVEL_PROJECT}_${proj}_GIT_TAG
      "61483aebba11bae5ed30c9b4b42c47216095e53b" # branch slicerastro-1.8 (BBarolo 1.8 + master fixes)
      QUIET
      )
  ```
  Suggestion: No change required; optionally note in the comment that the tag is a commit, not a branch.
- **haiku** (info, high confidence, quote verified) [`SuperBuild/External_bbarolo.cmake:31`](https://github.com/Punzo/SlicerAstro/blob/7091e5ebef063f22ec986698eff441f9524d6ca4/SuperBuild/External_bbarolo.cmake#L31): The automated checks flagged `GIT_TAG` on branches. The values are commit hashes, so the source is pinned, but the source is a personal fork (github.com/Punzo/Bbarolo). The pin is real, so this is not a concealed download.
  ```
  "61483aebba11bae5ed30c9b4b42c47216095e53b" # branch slicerastro-1.8 (BBarolo 1.8 + master fixes)
  ```
  Suggestion: Consider noting the fork's upstream relationship in the documentation.

### Large binary sample data committed to the repository
info; packaging; raised by haiku
- **haiku** (info, medium confidence, quote no quote) [`AstroVolume/Testing/WEIN069.fits`](https://github.com/Punzo/SlicerAstro/blob/7091e5ebef063f22ec986698eff441f9524d6ca4/AstroVolume/Testing/WEIN069.fits): The automated scan lists about 3 MB of FITS test data and about 7 MB of OGG audio in AstroWorkbench/Resources/VR. Both are sizeable committed binaries. The sample data is normally downloaded on demand.
  Suggestion: Move large test data and audio to the sample-data mechanism (AstroSampleData) or a release asset where feasible.

### Third-party libraries are built from the author's personal forks (pinned commits)
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`SuperBuild/External_cfitsio.cmake:25`](https://github.com/Punzo/SlicerAstro/blob/7091e5ebef063f22ec986698eff441f9524d6ca4/SuperBuild/External_cfitsio.cmake#L25): cfitsio, wcslib, erfa and BBarolo are fetched from github.com/Punzo/* forks rather than upstream projects. Because each is pinned to a specific commit, a later force-push or fork compromise cannot silently change what is built, but the build still trusts the author's forks for code that is compiled into the extension. This is a supply-chain observation, not a demonstrated defect.
  ```
    ExternalProject_SetIfNotDefined(
      ${SUPERBUILD_TOPLEVEL_PROJECT}_${proj}_GIT_REPOSITORY
      "${EP_GIT_PROTOCOL}://github.com/Punzo/cfitsio.git"
      QUIET
      )
  ```
  Suggestion: Where the fork changes are small (e.g. a CMake build), consider upstreaming them or documenting the diff against upstream in the repository.

### VO account passwords are opt-in keyring entries and are stripped from job records
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote partly verified) [`AstroVO/Widgets/qSlicerAstroVOJobManager.cxx:84`](https://github.com/Punzo/SlicerAstro/blob/7091e5ebef063f22ec986698eff441f9524d6ca4/AstroVO/Widgets/qSlicerAstroVOJobManager.cxx#L84): Credentials for archives that need an account are only stored when the user ticks 'Remember the password (keyring of the system)', and the job manager removes the password from the parameters it keeps, so secrets are not written into the job database or logs. This is the expected handling and worth noting as a positive.
  ```
  /// The parameters of a job without the secrets (e.g. the password of an
  copy.remove("password");
  ```
  Suggestion: No change required.

### bzip2 build patches the downloaded source tree in place
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`SuperBuild/bzip2/CMakeLists.txt:11`](https://github.com/Punzo/SlicerAstro/blob/7091e5ebef063f22ec986698eff441f9524d6ca4/SuperBuild/bzip2/CMakeLists.txt#L11): The superbuild's bzip2 CMakeLists rewrites bzlib.h inside the extracted bzip2 source directory to disable the Windows DLL declarations. The write targets the downloaded third-party source, not any user file, so it is a build-time patch rather than data modification; it does make the build non-hermetic if the same source dir is reused.
  ```
  file(READ ${CMAKE_CURRENT_SOURCE_DIR}/bzlib.h _bzlib_original)
  string(REPLACE "#ifdef _WIN32\n#   include <windows.h>"
    "#if 0 /* SlicerAstro: static library */\n#   include <windows.h>" _bzlib "${_bzlib_original}")
  if(NOT _bzlib STREQUAL _bzlib_original)
    file(WRITE ${CMAKE_CURRENT_SOURCE_DIR}/bzlib.h "${_bzlib}")
  ```
  Suggestion: Use a PATCH_COMMAND or a generated header in the build directory instead of editing the source tree.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): minor issues
Reviewed the catalog entry, top-level CMake, superbuild pins, license, README, and the AstroVO network/credential code. The entry is mechanically consistent (build_subdirectory inner-build matches EXTENSION_BUILD_SUBDIRECTORY, EXTENSION_DEPENDS SlicerVirtualReality matches build_dependencies). The automated 'branch, not a commit' hints are refuted: all four GIT_TAGs are full 40-character commit hashes, though they point at the author's personal forks. Network access is the advertised VO sky-search function; credentials are opt-in via the system keyring and stripped from job parameters. The one real environment point is a user-triggered `pip install pyvo>=1.6 astropy>=7` into Slicer's shared Python. BSD-3 license permits distribution. Non-blocking issues only. 🟢 Recommend merge.
Not checked: The two exec/eval hints (.github/ci/coverage/slicerrc_coverage.py:22 and AstroVolume/Testing/Python/AstroVolumeSelfTest.py:91) were not opened; both paths are CI/test-only, but I did not confirm their content.; docs/about/license.md and the bundled third-party license files (vtkAstroReproject/ThirdParty/overlap/LICENSE.*.txt, AstroWorkbench/Resources/VR/Hands/LICENSE.txt) were not read, so the completeness of third-party attribution is unverified.; Whether the sky browser shows an explicit confirmation dialog before the pip install (AstroVO/Widgets/qSlicerAstroVOBrowser.cxx around line 5168) — I saw only the pip invocation itself.; The bulk of the C++ module logic (~1M lines: AstroVolume logic, AstroModeling, AstroReproject, AstroVO widgets) was not audited line by line; findings are based on build files, the AstroVO Python layer, and targeted searches.; I could not verify that commit 7091e5ebef063f22ec986698eff441f9524d6ca4 exists or that the extension builds; the catalog entry uses scm_revision "main", so the reviewed source is the tip of main, not a fixed commit.; The 3 MB WEIN069.fits and 7 MB .ogg binaries were not inspected (not readable as text).
Questions for the author: Does the sky browser ask the user to confirm before running `pip install pyvo astropy` into Slicer's Python, and can the install be constrained so it cannot upgrade Slicer-bundled packages such as numpy?; Would you consider moving the VR music file and the large FITS test cube to on-demand downloads with checksums, as the sample data already are?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
SlicerAstro is a well-structured and comprehensive 3D Slicer extension for astronomical data analysis. Inspection of its CMake build system, C++ modules, Python scripted modules, and UI components reveals adherence to Slicer conventions, robust management of third-party libraries via SuperBuild, proper testing infrastructure, and clear licensing. There are no blocking security, packaging, or environmental concerns.
Not checked: Complete execution of the C++ and Python test suite in a live 3D Slicer environment; Full build verification of all external SuperBuild dependencies on every platform

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I found no malicious or concealed behaviour in the parts I read. The Python package install in the sky-search widget runs only after the user clicks an Install button, but it upgrades astropy, which Slicer bundles, into the shared Slicer Python environment. That is a needs-fix environment issue, not a safety block. Several items could not be verified from the repository alone: the license terms of the bundled third-party libraries (FFTW and WCSLIB are GPL/LGPL-family), the BBarolo fork's license, and the build itself. The two build-time exec/eval hits are CI-only or harmless.
Not checked: Upstream license terms of FFTW3, WCSLIB, BBarolo (fork), CFITSIO, and ERFA; only the extension's own LICENSE was read.; The extension source was not fetched; the review is based only on the provided file excerpts and searches, and the revision 7091e5eb was not resolved.; The CMake install rules for all Python files, and the contents of the SuperBuild files other than bbarolo and bzip2.; The sky-search widget and the AstroWorkbench VR code paths, beyond the pip call and the OpenXR probe.; The Python scripts run inside the Slicer GUI, and the coverage path beyond the CI-only startup script.; CI results and build logs were not available.
Questions for the author: Can the sky-search dependency installation avoid upgrading astropy in the shared Slicer Python, or is the upgrade required?; What are the license terms of the bundled FFTW3, WCSLIB, and BBarolo libraries, and how are they distributed?; Should the large test data (WEIN069.fits) and the OGG audio be moved to on-demand downloads?

