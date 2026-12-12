# AI review: UKFTractography

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/pnlbwh/ukftractography.git at commit `2d2b661539700aa825c1949823119601e11e1823`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-07T00:51:49Z; cost $0.18

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | ok | ok | ok |
| packaging | concern | ok | minor |
| license | minor | ok | minor |
| soundness | minor | ok | concern |
| utility | ok | ok | minor |
| **overall** | needs fixes | no concerns | minor issues |

## What each reviewer says the extension does

- **deepseek**: UKFTractography provides a Slicer CLI module (plus an interactive seeding module) that traces white-matter fibers from diffusion-weighted NRRD volumes using multi-tensor unscented Kalman filter tractography, for diffusion MRI researchers.
- **flash-lite**: UKFTractography is a 3D Slicer extension providing algorithms and modules for multi-tensor Unscented Kalman Filter (UKF) fiber tractography, interactive tracking, and diffusion MRI processing.
- **haiku**: UKFTractography is a Slicer extension providing the Multiple-Tensor Unscented Kalman Filter tractography CLI (UKFTractography, ConvertVTK, vtk2mask, vtkFilter, fibertractdispersion) plus an InteractiveUKF scripted/Qt module, built via a CMake superbuild that fetches ITK, VTK, Boost, Eigen, teem, SlicerExecutionModel and pnlNipype. It targets neuroimaging researchers who run diffusion MRI tractography inside Slicer or from the command line.

## Disagreements (start here)

### D1. Undeclared SlicerDMRI runtime dependency while the CLI uses the SlicerDMRI-only fiberbundle type
partial; category packaging; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote verified) [`CMakeLists.txt:50`](https://github.com/pnlbwh/ukftractography/blob/2d2b661539700aa825c1949823119601e11e1823/CMakeLists.txt#L50): The catalog entry has `"build_dependencies": []` and the extension declares no dependency, but README.md line 88 says the local index must contain 'at least `UKFTractography.s4ext` and `SlicerDMRI.s4ext` (required runtime dependency)', and UKFTractography.xml line 37 declares `<geometry type="fiberbundle" fileExtensions=".vtp,.vtk">`. vtkMRMLFiberBundleNode and the fiberbundle CLI parameter type are provided by SlicerDMRI, not Slicer core; InteractiveUKF/Logic/vtkSlicerInteractiveUKFLogic.cxx line 191 asserts `fbNode->IsA("vtkMRMLFiberBundleNode")`. A user who installs only UKFTractography gets a module whose output parameter type cannot be resolved, so the CLI module fails to load or the interactive module aborts.
  ```
  set(EXTENSION_DEPENDS "NA")
  ```
  Suggestion: Set `EXTENSION_DEPENDS "SlicerDMRI"` in CMakeLists.txt and add SlicerDMRI to the catalog entry's `build_dependencies`, or make the fiberbundle output optional.
- **haiku** (minor, medium confidence, quote verified) [`CMakeLists.txt:50`](https://github.com/pnlbwh/ukftractography/blob/2d2b661539700aa825c1949823119601e11e1823/CMakeLists.txt#L50): CMakeLists.txt declares EXTENSION_DEPENDS "NA" and the catalog build_dependencies is empty, but the README states SlicerDMRI is a required runtime dependency (vtkMRMLFiberBundleNode). Users installing from the catalog may get a module that fails to find MRML diffusion nodes unless the dependency is declared.
  ```
  set(EXTENSION_DEPENDS "NA")
  ```
  Suggestion: Declare SlicerDMRI in EXTENSION_DEPENDS and confirm the catalog build settings match.

### D2. Rating of packaging
rating dispute; category packaging; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (concern, ok, minor)**
Ratings: deepseek concern, flash-lite ok, haiku minor

### D3. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern


## Findings from some reviewers

### 104 MB test volume committed to the source repository
minor; packaging; raised by deepseek
- **deepseek** (minor, medium confidence, quote no quote) [`UKFTractography/Data/Input/dwi.raw.gz`](https://github.com/pnlbwh/ukftractography/blob/2d2b661539700aa825c1949823119601e11e1823/UKFTractography/Data/Input/dwi.raw.gz): The file listing shows `UKFTractography/Data/Input/dwi.raw.gz (104 MB)` (plus a 6 MB `CompressedSensing/SphericalHarmonicsConst.h`). This data is only needed by ctest baselines and inflates every clone and every extension source checkout; the repository already contains CMake/ExternalData.cmake and CMake/NAMICExternalProjectsExternalData.cmake, which are the intended mechanism for large test data.
  Suggestion: Move the large test volumes to ExternalData/MIDAS or a release asset and reference them by hash.

### Bundled LGPLv3 QuadProg++ code ships without the LGPL license text
minor; license; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`ukf/QuadProg++_Eigen.cc:869`](https://github.com/pnlbwh/ukftractography/blob/2d2b661539700aa825c1949823119601e11e1823/ukf/QuadProg++_Eigen.cc#L869): ukf/QuadProg++_Eigen.cc/.h are adapted from QuadProg++ under LGPL-3.0-or-later. LGPL permits redistribution inside the extension, but requires that the license text and notices accompany the distribution; the repository only contains the BSD-style LICENSE.txt, and CMakeLists.txt line 54 describes the library as 'LGPL or GPL', which does not match the file header. Users and packagers therefore cannot see the actual terms of a bundled component.
  ```
   * QuadProg++ is free software: you can redistribute it and/or modify
   * it under the terms of the GNU Lesser General Public License as published by
   * the Free Software Foundation, either version 3 of the License, or
   * (at your option) any later version.
  ```
  Suggestion: Add the LGPL-3.0 text (e.g. LICENSE-QuadProg.txt) and reference it from LICENSE.txt and EXTENSION_LICENSE_SHORT_DESCRIPTION.

### Catalog entry pins a moving branch rather than a revision
minor; packaging; raised by haiku; **quote not found in source**
- **haiku** (minor, high confidence, quote file not found) [`UKFTractography.json:1`](https://github.com/pnlbwh/ukftractography/blob/2d2b661539700aa825c1949823119601e11e1823/UKFTractography.json#L1): scm_revision is "master", so the index does not fix the reviewed source. The extension built later may differ from the code reviewed here (2d2b6615...). For an update review this weakens reproducibility and the admission requirement for a verified revision.
  ```
  "scm_revision": "master",
  ```
  Suggestion: Pin scm_revision to the reviewed commit 2d2b661539700aa825c1949823119601e11e1823 (or a release tag) and update it deliberately.

### Custom license with research-only and Massachusetts-law clauses; clarify for distribution
minor; license; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`LICENSE.txt:143`](https://github.com/pnlbwh/ukftractography/blob/2d2b661539700aa825c1949823119601e11e1823/LICENSE.txt#L143): LICENSE.txt is a custom BSD-style agreement (Brigham and Women's Hospital). It allows redistribution with preserved terms, but Part B.4 says the software is research-only and not for clinical use, and the notice requirements in B.1(b) apply to every copy and sublicense. Users must be informed. The CMake short description says 'LGPL or GPL' for QuadProg++ only.
  ```
  4. The Software has been designed for research purposes only and has
     not been reviewed or approved by the Food and Drug Administration
     or by any other agency. YOU ACKNOWLEDGE AND AGREE THAT CLINICAL
  ```
  Suggestion: Keep the research-only disclaimer visible in the extension description; confirm the custom license is acceptable to the index maintainers.

### Global Tractography object is never deleted and is shared across logic instances
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`InteractiveUKF/Logic/vtkSlicerInteractiveUKFLogic.cxx:64`](https://github.com/pnlbwh/ukftractography/blob/2d2b661539700aa825c1949823119601e11e1823/InteractiveUKF/Logic/vtkSlicerInteractiveUKFLogic.cxx#L64): `CLILoader` does `g_tracto = new Tractography(ukf_settings);` (line 111) and nothing ever deletes it; re-entering the Interact tab calls `InitTractography` again and overwrites the pointer, leaking the previous object and its loaded DWI data. Because the pointer is file-static, two logic instances (or a reloaded scene) silently share the same tractography state.
  ```
  static Tractography* g_tracto;
  ```
  Suggestion: Own the Tractography instance as a member of vtkSlicerInteractiveUKFLogic and delete/replace it in InitTractography.

### Possible undefined observer tag in InteractiveUKF widget
minor; soundness; raised by haiku
- **haiku** (minor, low confidence, quote verified) [`InteractiveUKF/UI/InteractiveUKF.py:287`](https://github.com/pnlbwh/ukftractography/blob/2d2b661539700aa825c1949823119601e11e1823/InteractiveUKF/UI/InteractiveUKF.py#L287): disableInteraction checks HasObserver with self.tag, but self.tag is only set in enableInteraction. If disableInteraction runs first (e.g. via tab change or __del__ calling disableSeeding), RemoveObserver(self.tag) raises AttributeError. Not traced fully.
  ```
      markups = self.markupSelector.currentNode()
      if markups and (markups.HasObserver(slicer.vtkMRMLMarkupsNode.PointModifiedEvent)):
        markups.RemoveObserver(self.tag)
  ```
  Suggestion: Initialise self.tag = None in setup() and guard removal.

### Signal disconnects are unconditional and run before any connection exists
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`InteractiveUKF/UI/InteractiveUKF.py:262`](https://github.com/pnlbwh/ukftractography/blob/2d2b661539700aa825c1949823119601e11e1823/InteractiveUKF/UI/InteractiveUKF.py#L262): `disableSeeding()` is called from `__del__` (line 57-58) and from `onTabChanged` when index 0 is selected (line 301-303), i.e. also before `enableSeeding()` ever connected these signals. Qt raises a TypeError for disconnecting a non-existent connection, so switching back to the Setup tab or closing Slicer can produce Python errors; `disableInteraction()` also uses `self.tag`, which is only set in `enableInteraction()`.
  ```
      def disableSeeding(self):
        self.interactFrame.enabled = False
        self.optsFrame.enabled = False
  
        self.c_seedsPerVoxel.disconnect('valueChanged(double)', self.on_seedsPerVoxel)
  ```
  Suggestion: Guard each disconnect with a connected-flag or try/except, and initialize `self.tag = None` in setup().

### Step-length slider is wired to the stopping-threshold setter
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`InteractiveUKF/UI/InteractiveUKF.py:394`](https://github.com/pnlbwh/ukftractography/blob/2d2b661539700aa825c1949823119601e11e1823/InteractiveUKF/UI/InteractiveUKF.py#L394): Changing the step length in the Interact tab silently overwrites the terminating mean-signal threshold instead of the step length (vtkSlicerInteractiveUKFLogic.cxx has a `set_stepLength` that is never called from Python). Users adjusting step length get different stopping behavior than the UI shows, and the displayed stopping threshold no longer matches the value used for tracking.
  ```
      def on_stepLength(self, value):
        if not self.logic: return
        self.logic.set_stoppingThreshold(value)
        self.rerunSeeding()
  ```
  Suggestion: Call `self.logic.set_stepLength(value)` in `on_stepLength`.

### Superbuild fetches Eigen and other sources from the network without pinned hashes
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`Common.cmake:50`](https://github.com/pnlbwh/ukftractography/blob/2d2b661539700aa825c1949823119601e11e1823/Common.cmake#L50): Common.cmake sets Eigen_GIT_REPOSITORY to gitlab.com with tag 3.4.0 and the Boost/ITK externals download archives from sourceforge/github. Tags and URLs are mutable and no checksum verification was seen in the files reviewed, so a compromised or moved upstream would change the built code.
  ```
  set(Eigen_GIT_REPOSITORY "https://gitlab.com/libeigen/eigen.git")
  set(Eigen_GIT_TAG "3.4.0")
  ```
  Suggestion: Pin to commit hashes and verify archive checksums (e.g. Boost URL in SuperBuild/External_Boost.cmake) where possible.

### Tractography runs synchronously on the GUI thread
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`InteractiveUKF/UI/InteractiveUKF.py:246`](https://github.com/pnlbwh/ukftractography/blob/2d2b661539700aa825c1949823119601e11e1823/InteractiveUKF/UI/InteractiveUKF.py#L246): `RunFromSeedPoints` (called on every markup move and every option change via `rerunSeeding`) executes the full UKF tractography in the main thread with no progress reporting or cancellation. On real DWI volumes this freezes the Slicer UI for the duration of the run and gives the user no way to abort.
  ```
        self.logic.InitTractography(cliNode)
        # synchronous, slowish step
        self.logic.SetDataNodes(dwi, mask, None, fbnode)
  ```
  Suggestion: Run the tractography in a worker thread (e.g. cliNode with asynchronous CLI execution) and report progress.

### Unverified pnlNipype dependency in superbuild
minor; soundness; raised by haiku
- **haiku** (minor, low confidence, quote verified) [`SuperBuild/External_pnlNipype.cmake:5`](https://github.com/pnlbwh/ukftractography/blob/2d2b661539700aa825c1949823119601e11e1823/SuperBuild/External_pnlNipype.cmake#L5): SuperBuild/External_pnlNipype.cmake clones a third-party repository at a pinned hash and the superbuild builds it, but the Python package contents were not reviewed; pnlNipype runs scripts that the user may execute. This is a supply-chain dependency that is not part of the reviewed source.
  ```
  set(${proj}_DEPENDENCIES "")
  ```
  Suggestion: Review pnlNipype's license and contents at the pinned hash 7e0e1e1ac0a77d3013bb889ebe95aab901def3d8 before accepting.

### Bare `throw;` outside a catch block terminates the process
info; soundness; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`ukf/vtk_writer.h:100`](https://github.com/pnlbwh/ukftractography/blob/2d2b661539700aa825c1949823119601e11e1823/ukf/vtk_writer.h#L100): `throw;` with no active exception calls std::terminate, so a failed write (e.g. full disk or unwritable output path) aborts Slicer instead of reporting an error to the user.
  ```
        output.write(reinterpret_cast<const char *>(&tmp), sizeof(TOutput));
        if(output.fail())
          {
          throw;
          }
  ```
  Suggestion: Throw a real exception (e.g. `throw std::runtime_error("failed to write fiber file")`) or return an error code.

### Boost is fetched over plain HTTP in the standalone superbuild
info; safety; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`SuperBuild/External_Boost.cmake:49`](https://github.com/pnlbwh/ukftractography/blob/2d2b661539700aa825c1949823119601e11e1823/SuperBuild/External_Boost.cmake#L49): In the standalone superbuild (not the Slicer extension build, where the superbuild is off by default) Boost is downloaded over unencrypted HTTP, so a network attacker could substitute the archive. This affects only developers building the standalone superbuild, not Slicer users of the extension.
  ```
  set(Boost_url "http://sourceforge.net/projects/boost/files/boost/1.87.0/boost_1_87_0.tar.gz")
  ```
  Suggestion: Use https:// and verify a SHA256 hash of the downloaded archive.

### InteractiveUKF/Widgets is never added to the build
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`InteractiveUKF/CMakeLists.txt:9`](https://github.com/pnlbwh/ukftractography/blob/2d2b661539700aa825c1949823119601e11e1823/InteractiveUKF/CMakeLists.txt#L9): qSlicerInteractiveUKFQWidget.cxx/.h and its UI file are present but the Widgets subdirectory is not added, so this code is dead and untested; it also means the module ships only the scripted UI.
  ```
  add_subdirectory(Logic)
  add_subdirectory(UI)
  ```
  Suggestion: Remove the unused Widgets directory or add it to the build.

### Tensor reader writes t31 twice instead of t32
info; soundness; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`common/vtkReader.h:275`](https://github.com/pnlbwh/ukftractography/blob/2d2b661539700aa825c1949823119601e11e1823/common/vtkReader.h#L275): The third row of every tensor read from a VTK file is filled with `t31, t31, t33`, so `t32` is dropped. This affects the test/compare tooling (CompareFibers) rather than the tractography itself, but it makes tensor comparisons unreliable.
  ```
              (*_fibers)[i].Tensors[name][j] <<
                t11, t12, t13,
                t21, t22, t23,
                t31, t31, t33;
  ```
  Suggestion: Use `t31, t32, t33`.

### Test harness executes a Python file via exec()
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`UKFTractography/Testing/CMakeLists.txt:395`](https://github.com/pnlbwh/ukftractography/blob/2d2b661539700aa825c1949823119601e11e1823/UKFTractography/Testing/CMakeLists.txt#L395): The ctest entry runs a repository-local script through exec() inside Slicer. The file is part of the reviewed source and only runs during testing, so this is not a user-facing risk, but it is a pattern worth noting.
  ```
        --python-code "data_dir = '${INPUT}'; exec(open('${UKF_TEST_CLI_PYTHON}').read(), globals())"
  ```
  Suggestion: Use `--python-script` or `slicer.util.runpy` instead of exec().


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
No malicious or concealed behavior found: the extension is C++/CMake, performs no telemetry, no data upload, no pip installs and no import-time side effects; downloads happen only at build time in the standalone superbuild. Main issues are packaging and license hygiene: the catalog entry and CMake declare no dependency (`EXTENSION_DEPENDS "NA"`, `build_dependencies: []`) although the README states SlicerDMRI is a required runtime dependency and the CLI uses the SlicerDMRI-only `fiberbundle` node type; a 104 MB test data file is committed; the bundled LGPLv3 QuadProg++ code ships without its license text. The Python interactive module has several ordinary bugs (wrong setter wired to step length, unconditional signal disconnects, tractography on the GUI thread).
Not checked: Could not read the large binary/large files: UKFTractography/Data/Input/dwi.raw.gz (104 MB) and CompressedSensing/SphericalHarmonicsConst.h (6 MB); their content was not inspected.; Could not verify that the catalog `scm_revision: "master"` currently resolves to the stated commit 2d2b661539700aa825c1949823119601e11e1823 (no network access).; Did not read the bulk of the numerical C++ sources (ukf/tractography.cc, ukf/utilities.cc, ukf/NrrdData.cc, ukf/vtk_writer.cc, CompressedSensing/*, fibertractdispersion/*, vtkFilter/*, vtk2mask/*) beyond headers and the files quoted above.; Could not run any build or ctest, so it is unverified whether the extension configures and builds against current Slicer (Teem availability, ITK/VTK version compatibility, the Apple Silicon crash mentioned in README.md lines 150-154).; Could not confirm how the extension index resolves the SlicerDMRI dependency at build/package time, or whether Slicer core alone registers the `fiberbundle` CLI parameter type.; Did not inspect the CI workflow results (.github/workflows/build-test.yml) or the CDash dashboard status.
Questions for the author: Is SlicerDMRI a hard runtime dependency (the README says so, and the CLI uses the `fiberbundle` type)? If yes, why is `EXTENSION_DEPENDS` set to "NA" and `build_dependencies` empty?; Can the 104 MB `UKFTractography/Data/Input/dwi.raw.gz` test volume be moved to ExternalData or a release asset?; Can the LGPL-3.0 text for the bundled QuadProg++ code be added to the repository and referenced from LICENSE.txt?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
UKFTractography is a robust, mature 3D Slicer extension providing multi-tensor Unscented Kalman Filter tractography and interactive fiber tracking tools. Inspection of the source repository and catalog entry reveals clean packaging, proper CMake build integration, appropriate licensing, and adherence to Slicer development standards. No security, safety, or environment issues were found.
Not checked: Exact compilation and build within a live 3D Slicer CI/build environment.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
Reviewed the catalog entry, top-level CMake (UKFTractography.cmake, SuperBuild.cmake, Common.cmake), the pnlNipype and Eigen external-project files, the Dockerfile, CI workflow, README, LICENSE.txt and a sample of the C++ and Python sources. I found no malicious or concealed behavior and no obvious data exfiltration. Main concerns: the entry tracks a moving branch ("master") with no pinned revision, the superbuild clones pnlNipype at a pinned hash but Eigen and others are fetched from the network without integrity checks, the license is a custom BSD-style agreement with a Massachusetts clause and research-only language that should be confirmed as acceptable, and the bundled QuadProg++ is LGPL. Several large binary test inputs were not inspected.
Not checked: Did not read the full tractography core (ukf/tractography.cc, utilities.cc, vtk_writer.cc) or the CompressedSensing sources for memory or input-validation bugs.; Did not inspect the large binary test data (UKFTractography/Data/Input/dwi.raw.gz ~104 MB, CompressedSensing/SphericalHarmonicsConst.h ~6 MB) or the Baseline VTK files.; Did not verify that scm_revision 'master' resolves to the stated commit, and did not check the upstream repository beyond the provided file list.; Did not run the CMake build, CTest, or any Slicer session; CI evidence limited to the Ubuntu 20.04 workflow file.; Did not verify the SlicerDMRI runtime dependency or check the remaining InteractiveUKF/Logic code paths (lines 200-345 of vtkSlicerInteractiveUKFLogic.cxx).; Did not check the pnlNipype repository contents at the pinned commit.

