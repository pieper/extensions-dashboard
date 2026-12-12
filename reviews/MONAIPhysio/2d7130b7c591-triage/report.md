# AI review: MONAIPhysio

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/Project-MONAI/monai-physio-slicer.git at commit `2d7130b7c591adfb490529d74f4b63dc77975dde`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-09T06:26:34Z; cost $0.07

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | minor |
| environment | blocking | ok | concern |
| packaging | ok | ok | minor |
| license | ok | ok | concern |
| soundness | minor | ok | minor |
| utility | ok | ok | ok |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: A 3D Slicer extension that exports Slicer surface models to OpenUSD for NVIDIA Omniverse, and simulates respiratory and/or cardiac motion from a chest CT (surfaces, 4D-CT and animated USD) using MONAI-Physio pretrained networks. It targets researchers who want physiological motion phantoms and USD assets, and needs a CUDA GPU plus a multi-GB dependency setup.
- **flash-lite**: MONAIPhysio is a 3D Slicer extension that connects Slicer to MONAI-Physio and NVIDIA Omniverse, enabling physiological motion simulation (respiratory, cardiac, or combined from chest CT) and export of surface/volumetric models as OpenUSD assets.
- **haiku**: MONAIPhysio is a pair of scripted Slicer modules (USD export of surface models and respiratory/cardiac/combined physiological motion simulation of a chest CT) that drive the external monai-physio package in Slicer's Python. Intended for Slicer users with CUDA GPUs (simulations) or anyone exporting models to Omniverse via OpenUSD.

## Disagreements (start here)

### D1. PyTorch is installed by pip/light-the-torch with exact pins and PyTorch index URLs, and PyTorchUtils is not declared
single; category environment; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (blocking, high confidence, quote verified) [`MONAIPhysioExportUSD/MONAIPhysioLib/runtime.py:212`](https://github.com/Project-MONAI/monai-physio-slicer/blob/2d7130b7c591adfb490529d74f4b63dc77975dde/MONAIPhysioExportUSD/MONAIPhysioLib/runtime.py#L212): The extension's setup button installs PyTorch itself: exact pins (`torch==2.14.1+cu132`), a PyTorch wheel index URL, `--force-reinstall`, and light-the-torch when PyTorchUtils happens to be importable. The Extensions Index policy requires PyTorch to be installed only through the Slicer PyTorch extension, with PyTorchUtils declared in `build_dependencies` and `EXTENSION_DEPENDS`; here the catalog entry has `build_dependencies: []` and CMakeLists.txt line 12 says `set(EXTENSION_DEPENDS "NA")`, so PyTorchUtils is not guaranteed to be present and the pip fallback is the normal path. A user who clicks setup replaces the torch/torchvision in Slicer's shared Python with a pinned build, which can break other extensions that rely on the installed torch, and the fallback path is exactly the pattern the policy asks reviewers to block.
  ```
          index = ["--extra-index-url", f"https://download.pytorch.org/whl/{backend}"]
          local = [f"torch=={version}+{backend}", f"torchvision=={torchvision}+{backend}"]
          for extra in (forced, []):
              slicer.util.pip_install([*local, *index, *extra])
  ```
  Suggestion: Depend on the PyTorch extension (add `PyTorchUtils` to `build_dependencies` and `EXTENSION_DEPENDS`) and install PyTorch only through `PyTorchUtils.PyTorchUtilsLogic().installTorch(...)`; drop the pip/`--extra-index-url`/`--force-reinstall` fallback and the exact `torch==` pins, or make the extension refuse to run without the PyTorch extension.

### D2. Non-commercial research-only model weights downloaded by the extension are not covered by its Apache-2.0 license
single; category license; raised by haiku; outcome after cross-examination: **not re-checked**
- **haiku** (major, high confidence, quote verified) [`README.md:24`](https://github.com/Project-MONAI/monai-physio-slicer/blob/2d7130b7c591adfb490529d74f4b63dc77975dde/README.md#L24): The extension downloads NV-Segment-CTMR weights (README.md line 231-233 says they are licensed for non-commercial academic research use only) and TotalSegmentator heartchambers_highres, which requires a non-commercial academic license (MONAIPhysioSimulation.py lines 596-598). The repository's Apache-2.0 LICENSE.txt does not grant rights to these, and the catalog entry does not surface this restriction. Users in commercial settings could use these models in violation of their terms, and the Slicer catalog presents the extension as Apache-2.0.
  ```
  NV-Segment-CTMR, which the simulations download, has its own non-commercial
  research license, and TotalSegmentator's `heartchambers_highres` model needs a
  TotalSegmentator academic license (see below).
  ```
  Suggestion: State the third-party model terms prominently in the module help text and catalog description, and confirm the Slicer catalog's license expectations are met for distribution of an extension that triggers those downloads.

### D3. Torch install's second pass resolves dependencies without constraints, so Slicer-bundled packages can be changed
single; category environment; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote verified) [`MONAIPhysioExportUSD/MONAIPhysioLib/runtime.py:203`](https://github.com/Project-MONAI/monai-physio-slicer/blob/2d7130b7c591adfb490529d74f4b63dc77975dde/MONAIPhysioExportUSD/MONAIPhysioLib/runtime.py#L203): The second pass deliberately drops `--no-deps` and passes no constraints file, so pip resolves torch's own requirements (numpy, sympy, networkx, jinja2, filelock, ...) against Slicer's bundled packages. If any of those requirements is unsatisfied by the bundled version, pip will upgrade or downgrade a package Slicer ships, affecting every extension in that Slicer installation, not just users of this module. The same applies to the pip fallback at lines 214-215.
  ```
          for extra in (forced, []):
              slicer.util._executePythonModule(
                  "light_the_torch", ["install", *packages, backend_arg, *extra]
              )
  ```
  Suggestion: Pass the same constraints file used for MONAI-Physio (see `bundled_constraints()`) to the torch install, or keep `--no-deps` for both passes and install only the specific missing dependencies explicitly.

### D4. scipy is not constrained, so installing antspyx's requirements can replace Slicer's bundled scipy
single; category environment; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote verified) [`MONAIPhysioExportUSD/MONAIPhysioLib/runtime.py:320`](https://github.com/Project-MONAI/monai-physio-slicer/blob/2d7130b7c591adfb490529d74f4b63dc77975dde/MONAIPhysioExportUSD/MONAIPhysioLib/runtime.py#L320): `bundled_constraints()` only constrains numpy, vtk, itk, SimpleITK and torch (line 254), while antspyx's scipy requirement is deliberately reduced to the bare name `scipy`. Slicer bundles scipy, so pip is free to install a different scipy version into Slicer's Python during setup, which can break Slicer modules and other extensions that were built against the bundled scipy. The docstring itself notes antspyx declares `scipy<1.16`, so a downgrade is a realistic outcome.
  ```
      install([*base, ants, "--no-deps"])
      install([*base, *requirements_of("antspyx", unpin=("numpy", "scipy"))])
  ```
  Suggestion: Add `scipy` (and any other package Slicer bundles that the dependency tree touches) to the constraint list in `bundled_constraints()` so the installed version is pinned rather than re-resolved.

### D5. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: minor (blocking, ok, concern)**
Ratings: deepseek blocking, flash-lite ok, haiku concern

### D6. Rating of license
rating dispute; category license; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: ok (2 of 3)**
Ratings: deepseek ok, flash-lite ok, haiku concern


## Findings from some reviewers

### AutoRun silently overwrites an existing output USD file
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`MONAIPhysioExportUSD/MONAIPhysioLib/helper.py:291`](https://github.com/Project-MONAI/monai-physio-slicer/blob/2d7130b7c591adfb490529d74f4b63dc77975dde/MONAIPhysioExportUSD/MONAIPhysioLib/helper.py#L291): `run()` always passes `overwrite=True`, so the worker replaces the target USD file without any confirmation. With AutoRun enabled (the module's headline feature, re-running on every model/display/transform change), a file the user previously saved at that path is silently rewritten. The behaviour is documented in the docstring, but there is no guard such as a one-time confirmation or a distinct AutoRun output path.
  ```
              arguments = self.logic.worker_arguments(
                  snapshots, output, True, self.colors,
                  self.mesh_type, self.resolution,
              )
  ```
  Suggestion: Ask once before the first overwrite of an existing file (or write to a temporary file and replace atomically), and mention the overwrite in the AutoRun tooltip.

### Cancelling a run kills the worker and leaves partially written output files in the user's folder
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`MONAIPhysioExportUSD/MONAIPhysioLib/helper.py:426`](https://github.com/Project-MONAI/monai-physio-slicer/blob/2d7130b7c591adfb490529d74f4b63dc77975dde/MONAIPhysioExportUSD/MONAIPhysioLib/helper.py#L426): Cancel (and `cleanup()`, which also calls `kill()`) terminates the worker with SIGKILL. The worker writes the USD file, the 4D-CT frames and the VTP surfaces directly into the user-chosen output folder, so a cancelled run leaves a truncated `.usd`/`.mha`/`.vtp` and a stale `result.json` in that folder. The module then reports 'Run failed or was cancelled', but the partially written files remain and can be mistaken for valid output or be loaded by a later run.
  ```
      def cancel(self) -> None:
          """Stop the running worker; finished/on_finished still fire."""
          if self.process is not None:
              self.process.kill()
  ```
  Suggestion: Have the worker write to a temporary file/folder and rename on success, or delete the partial outputs (and `result.json`) when the process is killed.

### Catalog entry tracks moving branch 'main' rather than a reviewed revision
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`ExtensionsIndex/MONAIPhysio.json:6`](https://github.com/Project-MONAI/monai-physio-slicer/blob/2d7130b7c591adfb490529d74f4b63dc77975dde/ExtensionsIndex/MONAIPhysio.json#L6): scm_revision is 'main', so the source built by the index can change without review. Policy allows branch references, but the reviewed source is only the snapshot at commit 2d7130b, which this review did not resolve.
  ```
  "scm_revision": "main",
  ```
  Suggestion: Pin scm_revision to a tested commit or release tag for stable builds, or document why main is intended for the Preview catalog.

### Result loading indexes result["images"] directly and reports a spurious error if the key is absent
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified, other lines) [`MONAIPhysioSimulation/MONAIPhysioSimulation.py:1002`](https://github.com/Project-MONAI/monai-physio-slicer/blob/2d7130b7c591adfb490529d74f4b63dc77975dde/MONAIPhysioSimulation/MONAIPhysioSimulation.py#L1002): `result["images"]` is indexed directly, unlike the guarded `result.get("heart_surfaces")` on the previous lines. If a worker writes a `result.json` without an `images` key (e.g. a run with the 4D-CT disabled, or a future/older worker), the sequences are already loaded but the user gets a 'Could not load results' error dialog and the success message is lost.
  ```
              self.helper.log.appendPlainText(
                  f"Loaded {surfaces} surfaces"
                  + (f" and {len(result['images'])} CT volumes" if result["images"] else "")
  ```
  Suggestion: Use `result.get("images") or []` consistently, as done for `heart_surfaces`.

### sys.path is modified at module import
minor; environment; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`MONAIPhysioSimulation/MONAIPhysioSimulation.py:26`](https://github.com/Project-MONAI/monai-physio-slicer/blob/2d7130b7c591adfb490529d74f4b63dc77975dde/MONAIPhysioSimulation/MONAIPhysioSimulation.py#L26): Importing the simulation module mutates the global `sys.path` of Slicer's Python at module load time, for every user who has the extension installed and the module discovered. The path is specific rather than generic, so the risk is low, but it is a process-wide side effect performed at import rather than inside the function that needs it.
  ```
  _SIBLING = Path(__file__).resolve().parent.parent / "MONAIPhysioExportUSD"
  if _SIBLING.is_dir() and str(_SIBLING) not in sys.path:
      sys.path.append(str(_SIBLING))
  ```
  Suggestion: Move the sibling-directory lookup into `worker_arguments()` (which already has a `MONAIPhysioLib.__file__` fallback) or use `importlib` with an explicit path instead of appending to `sys.path` at import.
- **haiku** (minor, medium confidence, quote verified) [`MONAIPhysioSimulation/MONAIPhysioSimulation.py:27`](https://github.com/Project-MONAI/monai-physio-slicer/blob/2d7130b7c591adfb490529d74f4b63dc77975dde/MONAIPhysioSimulation/MONAIPhysioSimulation.py#L27): The simulation module appends a sibling directory to sys.path at import time with a generic name lookup. This is global process state; it is scoped to the sibling folder and guarded, so the impact is small, but it affects any module that imports MONAIPhysioLib.
  ```
  if _SIBLING.is_dir() and str(_SIBLING) not in sys.path:
      sys.path.append(str(_SIBLING))
  ```
  Suggestion: Use a uniquely named package import or install the shared library in a namespaced path.

### torch-scatter wheel is installed from a GitHub release asset without hash verification
minor; environment; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`MONAIPhysioExportUSD/MONAIPhysioLib/runtime.py:114`](https://github.com/Project-MONAI/monai-physio-slicer/blob/2d7130b7c591adfb490529d74f4b63dc77975dde/MONAIPhysioExportUSD/MONAIPhysioLib/runtime.py#L114): On Windows/CPython 3.12 the setup installs a compiled wheel downloaded from the project's own GitHub release asset, with no hash or signature check (`slicer.util.pip_install([release, ...])` at line 150). A replaced or tampered release asset would execute arbitrary native code inside Slicer's Python. The sample-data downloads in the modules do use SHA256 checksums, so the omission here is inconsistent with the project's own practice.
  ```
      tag = f"pt{minor.replace('.', '')}{backend}"
      return f"{RELEASE_URL}/torch_scatter-2.1.2+{tag}-cp312-cp312-win_amd64.whl"
  ```
  Suggestion: Pin the wheel by hash (e.g. `torch_scatter @ https://...whl#sha256=...`) or verify the SHA256 before installing, as is already done for the sample data.

### Catalog entry tracks the moving `main` branch, so the reviewed commit is not what the index builds
info; packaging; raised by deepseek
- **deepseek** (info, medium confidence, quote no quote) no file cited: The catalog entry as supplied in this review request uses `"scm_revision": "main"`, a moving branch, while the review was performed against commit 2d7130b7c591adfb490529d74f4b63dc77975dde. Branch references are supported by the index, but the approval covers only the source actually reviewed; later commits on `main` will be built without a new review.
  Suggestion: Consider pinning `scm_revision` to a tag or commit for the catalog entry so the built source matches the reviewed source.

### The tests/ suite is not wired into the CMake test step
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`MONAIPhysioExportUSD/CMakeLists.txt:30`](https://github.com/Project-MONAI/monai-physio-slicer/blob/2d7130b7c591adfb490529d74f4b63dc77975dde/MONAIPhysioExportUSD/CMakeLists.txt#L30): The repository ships a substantial `tests/` suite (test_export.py, test_runtime.py, test_*_simulation.py, motion_network_stub.py) but the CMake files only register the in-module `ScriptedLoadableModuleTest` classes. The `tests/` files are not installed and not run by the extension build, so regressions in the workers and runtime helpers are not caught by the extension's own test step.
  ```
  if(BUILD_TESTING)
    slicer_add_python_unittest(SCRIPT ${MODULE_NAME}.py)
  endif()
  ```
  Suggestion: Add the `tests/` modules to `slicer_add_python_unittest` (or a `ctest` target) so the existing suite runs in the extension build.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Well-engineered, honest extension: no data leaves the machine, every download is confirmed, sample data is checksummed, the TotalSegmentator license is kept out of logs and command lines, and licensing (Apache-2.0 plus retained Slicer template license) is clear. The blocking problem is environment management: setup installs PyTorch itself with exact pins, a PyTorch index URL and --force-reinstall while PyTorchUtils is not declared in build_dependencies/EXTENSION_DEPENDS, and the torch/antspyx installs can change Slicer-bundled numpy/scipy. Smaller issues: unverified torch-scatter wheel, sys.path mutation at import, partial outputs on cancel, silent AutoRun overwrite. Recommendation: 🔴 Do not merge yet.
Not checked: README.md, docs/VALIDATION.md and docs/SLICER_SUBMISSION.md were not read, so documentation completeness, tutorial/sample-data instructions and any clinical-use disclaimer were not verified.; MONAIPhysioExportUSD/MONAIPhysioLib/respiratory_simulation_worker.py and combined_simulation_worker.py were not read; only the first ~280 lines of cardiac_simulation_worker.py and the first ~400 lines of export_worker.py were inspected.; The tests/ suite and tools/slicer_validation.py were only skimmed; I did not verify that the tests pass or that the validation script's expectations match the workers.; The content of ExtensionsIndex/MONAIPhysio.json inside the extension repository and LICENSES/Slicer.txt were not read.; monai-physio's own dependency list (and whether it pulls torch or nnunetv2 from PyPI), the licenses of the downloaded network weights, NV-Segment-CTMR weights and TotalSegmentator models could not be checked without network access.; No network access: I could not confirm that commit 2d7130b7c591adfb490529d74f4b63dc77975dde exists, that the GitHub 'Data' release assets (sample .mrb/.mha, torch-scatter wheels) exist, or that the SHA256 checksums match.; No CI results or build logs were available, so I could not confirm the extension builds or that both modules load from an installed package.

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
MONAIPhysio is a well-structured, robust, and cleanly implemented 3D Slicer extension. It properly implements user-triggered setup without side effects at import or startup, follows Slicer conventions for scripted modules and background workers, and includes comprehensive tests and documentation. 🟢 Recommend merge
Not checked: Dynamic behavior of external MONAI-Physio Python package execution and downloaded PyTorch binaries in an offline sandbox

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
Reviewed the catalog entry, CMake files, USD export module and helper/runtime code, the simulation module's setup, download and license handling, and the README download table. Setup is user-initiated behind confirmation dialogs, nothing runs at import, and TotalSegmentator/NV-Segment-CTMR licensing is documented. Concerns: NV-Segment-CTMR and TotalSegmentator heartchambers_highres are non-commercial research-only weights, which the Apache-2.0 extension license does not cover, and the sample data (Chest-CT, sample models) has no stated provenance license. The catalog entry uses scm_revision "main", a moving branch. Not a safety defect in itself, but the extension is not ready without clearer license/distribution notes. Recommendation: needs fixes on licensing and provenance; no code-level blocking issue found in what I read.
Not checked: Did not read the full bodies of export_worker.py, cardiac_simulation_worker.py (beyond lines 1-240), combined_simulation_worker.py, respiratory_simulation_worker.py (beyond the fit-child and gpu_status sections), or most of MONAIPhysioSimulation.py (lines 240-960 and 1080-1195), so worker-side data; Did not inspect tests/*.py or tools/*.py in depth, and did not execute any tests.; Did not verify the pinned commit 2d7130b or the scm_revision 'main' against the live repository; did not check the Data release assets or their checksums beyond the strings in code.; Did not read LICENSES/Slicer.txt, docs/VALIDATION.md, or docs/SLICER_SUBMISSION.md; did not verify the license text of monai-physio, TotalSegmentator or NV-Segment-CTMR upstream.; Did not check whether CI reports exist for this submission or build the extension in Slicer.

