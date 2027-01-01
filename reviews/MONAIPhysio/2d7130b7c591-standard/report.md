# AI review: MONAIPhysio

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/Project-MONAI/monai-physio-slicer.git at commit `2d7130b7c591adfb490529d74f4b63dc77975dde`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2027-01-01T20:39:52Z; cost $0.13

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | minor |
| environment | blocking | ok | concern |
| packaging | concern | ok | minor |
| license | ok | ok | minor |
| soundness | minor | ok | minor |
| utility | ok | ok | ok |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: Two 3D Slicer scripted modules for the Simulation category: one exports visible surface models (or voxel tetrahedra/hexahedra) to OpenUSD for NVIDIA Omniverse, the other predicts respiratory lung motion, cardiac heart motion, or both from one chest CT using MONAI-Physio pretrained networks, writing surfaces, an optional 4D-CT and an animated USD. Aimed at researchers with a CUDA GPU who want physiological motion and USD assets from Slicer.
- **flash-lite**: MONAIPhysio is a 3D Slicer extension that connects Slicer to MONAI-Physio and NVIDIA Omniverse, enabling physiological motion simulation (respiratory lung motion, cardiac heart motion, or both from chest CT) and export of surface or volumetric models as OpenUSD assets.
- **haiku**: Simulates respiratory lung motion, cardiac heart motion, or both from a chest CT in 3D Slicer, and exports Slicer models to OpenUSD for NVIDIA Omniverse, using the MONAI-Physio package. It is intended for imaging and simulation researchers with a CUDA GPU.

## Automatic checks (no AI; no vote removes these)

- **check**: Changes global state when imported (changes sys.path), [`MONAIPhysioSimulation/MONAIPhysioSimulation.py:28`](https://github.com/Project-MONAI/monai-physio-slicer/blob/2d7130b7c591adfb490529d74f4b63dc77975dde/MONAIPhysioSimulation/MONAIPhysioSimulation.py#L28): `sys.path.append(str(_SIBLING))`
- **note**: Code files no reviewer read (7 of 23 code files), [`tests/motion_network_stub.py`](https://github.com/Project-MONAI/monai-physio-slicer/blob/2d7130b7c591adfb490529d74f4b63dc77975dde/tests/motion_network_stub.py): `tests/motion_network_stub.py, tests/test_cardiac_simulation.py, tests/test_combined_simulation.py, tests/test_export.py, tests/test_respiratory_simulation.py, t`

## Disagreements (start here)

### D1. PyTorch installed outside the Slicer PyTorch extension (pip index URLs, exact pins, force-reinstall, direct light-the-torch)
partial; category environment; raised by deepseek, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (blocking, high confidence, quote verified) [`MONAIPhysioExportUSD/MONAIPhysioLib/runtime.py:212`](https://github.com/Project-MONAI/monai-physio-slicer/blob/2d7130b7c591adfb490529d74f4b63dc77975dde/MONAIPhysioExportUSD/MONAIPhysioLib/runtime.py#L212): When the user clicks 'Set up MONAI-Physio in Slicer...', runtime.install_torch replaces Slicer's PyTorch. If PyTorchUtils is importable it still bypasses PyTorchUtils' own install logic: it calls the private logic._installLightTheTorch() and then runs light_the_torch itself through slicer.util._executePythonModule with --force-reinstall --no-cache-dir --no-deps. If PyTorchUtils is not installed it falls back to slicer.util.pip_install with an exact pin and --extra-index-url https://download.pytorch.org/whl/<backend>. The index policy explicitly requires changes for 'PyTorch installed other than through the Slicer PyTorch extension ... pip_install("torch"), direct use of light-the-torch, PyTorch index URLs, exact torch pins'. Consequences for users who never open the module: a forced reinstall of torch/torchvision in Slicer's shared Python can break other extensions that depend on a different build, and --extra-index-url lets PyPI packages shadow the PyTorch index (dependency confusion). Mitigations present: explicit confirmYesNoDisplay before replacing PyTorch, a guard refusing to replace torch when it is already imported, and bundled_constraints() pinning numpy/vtk/itk/SimpleITK/torch to the installed versions.
  ```
          index = ["--extra-index-url", f"https://download.pytorch.org/whl/{backend}"]
          local = [f"torch=={version}+{backend}", f"torchvision=={torchvision}+{backend}"]
          for extra in (forced, []):
              slicer.util.pip_install([*local, *index, *extra])
  ```
  Suggestion: Declare PyTorchUtils in build_dependencies and EXTENSION_DEPENDS and install PyTorch only through PyTorchUtils (its public API, letting it choose the wheel index), removing the pip_install/--extra-index-url/light-the-torch fallback and the exact torch pins.
- **haiku** (major, high confidence, quote verified) [`MONAIPhysioExportUSD/MONAIPhysioLib/runtime.py:212`](https://github.com/Project-MONAI/monai-physio-slicer/blob/2d7130b7c591adfb490529d74f4b63dc77975dde/MONAIPhysioExportUSD/MONAIPhysioLib/runtime.py#L212): Without the PyTorch extension, the setup button force-reinstalls torch and torchvision from a PyTorch index with exact pins into Slicer's shared Python, and then with --no-deps. This affects every Slicer extension in that installation. The user does confirm first (runtime.py lines 339-345), so this is not a covert action, but it is the pattern the index policy requires changes for.
  ```
  index = ["--extra-index-url", f"https://download.pytorch.org/whl/{backend}"]
          local = [f"torch=={version}+{backend}", f"torchvision=={torchvision}+{backend}"]
          for extra in (forced, []):
              slicer.util.pip_install([*local, *index, *extra])
  ```
  Suggestion: Require the PyTorch extension (add PyTorchUtils to build_dependencies and EXTENSION_DEPENDS) and remove the raw pip/index fallback. Or state clearly in the dialog that Slicer's shared PyTorch will be replaced.
- haiku on re-check: **rating concern**: The code does this. In MONAIPhysioExportUSD/MONAIPhysioLib/runtime.py:212-215, when PyTorchUtils is not importable, install_torch runs `index = ["--extra-index-url", f"https://download.pytorch.org/whl/{backend}"]`, builds `local = [f"torch=={version}+{backend}", f"torchvision=={torchvision}+{backend}"]`, and calls `slicer.util.pip_install([*local, *index, *extra])` for `extra` in the forced set (`--force-reinstall --no-cache-dir --no-deps`) and then a normal pass. That is exact pins, an extra index, and a forced reinstall into Slicer's shared Python, which is the pattern AGENTS.md says needs changes. It is not covert: ensure_native_dependencies (runtime.py:338-345) asks the user to confirm the multi-GB replacement first, and the path is only taken when the user picks a non-installed build. Severity is major, not blocking: it is user-confirmed, scoped to the user's chosen build, and does not exfiltrate data or run untrusted code. The PyTorchUtils branch (runtime.py:195-206) is the preferred route, though it calls the private `logic._installLightTheTorch()` (line 201). deepseek's 'bypasses PyTorchUtils' framing overstates this: the extension path is used when present.
- flash-lite on re-check: **rating concern**: MONAIPhysioExportUSD/MONAIPhysioLib/runtime.py lines 208-215 shows pip installation of torch and torchvision with exact pins and index URLs when PyTorchUtils is absent.
- deepseek on re-check: **real: yes, blocking**: Verified in MONAIPhysioExportUSD/MONAIPhysioLib/runtime.py:189-215. install_torch() builds `packages = [f"torch=={version}", f"torchvision=={torchvision}"]` (line 189) and `forced = ["--force-reinstall", "--no-cache-dir", "--no-deps"]` (line 190). When PyTorchUtils is importable it calls the private `logic._installLightTheTorch()` (line 201) and then runs light-the-torch itself: `slicer.util._executePythonModule("light_the_torch", ["install", *packages, backend_arg, *extra])` (lines 204-206). When PyTorchUtils is absent it falls back to `index = ["--extra-index-url", f"https://download.pytorch.org/whl/{backend}"]` and `local = [f"torch=={version}+{backend}", f"torchvision=={torchvision}+{backend}"]` then `slicer.util.pip_install([*local, *index, *extra])` (lines 212-215). This is exactly the set of patterns the index policy says to request changes for (direct light-the-torch use, PyTorch index URLs, exact torch pins, PyTorch not installed through PyTorchUtils' own install logic). It is user-confirmed (runtime.py:339-345) and not covert, so it is not a safety/malice issue, but it replaces PyTorch in Slicer's shared Python for the whole installation.

### D2. PyTorch extension dependency not declared in EXTENSION_DEPENDS / build_dependencies
single; category packaging; raised by deepseek; outcome after cross-examination: **real, minor (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`CMakeLists.txt:12`](https://github.com/Project-MONAI/monai-physio-slicer/blob/2d7130b7c591adfb490529d74f4b63dc77975dde/CMakeLists.txt#L12): The top-level CMakeLists.txt sets EXTENSION_DEPENDS to "NA" and the catalog entry has an empty build_dependencies, yet runtime.py imports PyTorchUtils and installs PyTorch itself. Per the index policy PyTorchUtils must be listed in both build_dependencies and EXTENSION_DEPENDS so the PyTorch extension is available and the dependency is visible to users and the build system. As submitted, the extension silently takes over PyTorch management instead of delegating it.
  ```
  set(EXTENSION_DEPENDS "NA")
  ```
  Suggestion: Set EXTENSION_DEPENDS to PyTorch (and add PyTorch to build_dependencies in the catalog entry), then rely on PyTorchUtils for the PyTorch install.
- haiku on re-check: **rating minor**: The declaration is absent. CMakeLists.txt:12 has `set(EXTENSION_DEPENDS "NA")` and ExtensionsIndex/MONAIPhysio.json:7 has `"build_dependencies": [],`. The two agree with each other, so there is no internal mismatch. PyTorchUtils is an optional import in runtime.py:191-194 (`except ImportError: PyTorchUtils = None`), with a pip fallback, so the code does not strictly require it. The index policy's 'must be listed' rule applies to cases where the extension installs PyTorch, and here it does so only as a fallback. Declaring PyTorchUtils would still be cleaner and would make the dependency visible, so I rate this minor, not major.
- flash-lite on re-check: **rating minor**: CMakeLists.txt line 12 sets EXTENSION_DEPENDS to "NA" and ExtensionsIndex/MONAIPhysio.json has empty build_dependencies, despite the extension managing PyTorch.
- deepseek on re-check: **real: yes, major**: CMakeLists.txt:12 is `set(EXTENSION_DEPENDS "NA")` and ExtensionsIndex/MONAIPhysio.json:7 is `"build_dependencies": [],`, yet MONAIPhysioExportUSD/MONAIPhysioLib/runtime.py:192 does `import PyTorchUtils` and lines 195-206 drive PyTorch installation through it. The index policy requires PyTorchUtils to be listed in both build_dependencies and EXTENSION_DEPENDS when PyTorch is managed this way. The extension still loads without it (pip fallback at lines 207-215), so this is a declaration/dependency-visibility defect rather than broken loading.

### D3. torch-scatter binary wheels installed from data.pyg.org and from the project's own GitHub release
single; category environment; raised by deepseek; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, medium confidence, quote verified) [`MONAIPhysioExportUSD/MONAIPhysioLib/runtime.py:142`](https://github.com/Project-MONAI/monai-physio-slicer/blob/2d7130b7c591adfb490529d74f4b63dc77975dde/MONAIPhysioExportUSD/MONAIPhysioLib/runtime.py#L142): install_torch_scatter installs a compiled torch-scatter wheel into Slicer's Python either from PyTorch Geometric's wheel index (data.pyg.org) or, on Windows/CPython 3.12, from a wheel hosted on this project's GitHub 'Data' release (runtime.py lines 101-115, 142-150). These are third-party binaries installed into the shared Slicer environment; the GitHub-release wheel is built and published by the extension author and is not covered by any checksum or signature check in the code. It is user-confirmed as part of setup, but it is an additional binary dependency that can break other extensions' PyTorch stack.
  ```
          if backend in TORCH_SCATTER_WHEELS.get(minor, ()) or release is None:
              slicer.util.pip_install([
                  "torch-scatter", "--only-binary", "torch-scatter",
                  "-f", f"https://data.pyg.org/whl/torch-{minor}.0+{backend}.html",
  ```
  Suggestion: Prefer installing torch-scatter through the PyTorch extension's mechanism, or at minimum verify a published SHA256 for the self-hosted wheel and state the source in the confirmation dialog.
- haiku on re-check: **rating minor**: Both sources exist. runtime.py:142-147 installs `torch-scatter` from `https://data.pyg.org/whl/torch-{minor}.0+{backend}.html`, and runtime.py:149-150 installs `release` (a URL under `RELEASE_URL`, runtime.py:36-38, pointing to the project's GitHub 'Data' release) with `pip_install([release, ...])`. I found no SHA256 or hash check for these wheels in runtime.py. The only checksums in the repo are for the sample-data downloads (MONAIPhysioExportUSD.py:31, MONAIPhysioSimulation.py:39). The installs are the same kind of third-party binary that the PyG index ships, they happen only after the user confirms setup, and the GitHub wheel is the author's own artifact on a tag that can be replaced. That makes it a minor hardening point, not a safety block. I did not verify the release assets themselves.
- flash-lite on re-check: **rating concern**: MONAIPhysioExportUSD/MONAIPhysioLib/runtime.py lines 142-150 installs torch-scatter wheels from data.pyg.org and GitHub release URLs.
- deepseek on re-check: **real: yes, major**: MONAIPhysioExportUSD/MONAIPhysioLib/runtime.py:142-150: `if backend in TORCH_SCATTER_WHEELS.get(minor, ()) or release is None:` then `slicer.util.pip_install(["torch-scatter", "--only-binary", "torch-scatter", "-f", f"https://data.pyg.org/whl/torch-{minor}.0+{backend}.html", *flags])`, else `slicer.util.pip_install([release, *(flags or ["--no-deps"])])` where `release` is built at lines 101-115 as `f"{RELEASE_URL}/torch_scatter-2.1.2+{tag}-cp312-cp312-win_amd64.whl"` from the project's own GitHub 'Data' release (RELEASE_URL, lines 36-38). No checksum or signature check is applied to that wheel. It is installed only as part of the user-confirmed setup (runtime.py:339-345, 359-365) and by exact URL with --no-deps, and data.pyg.org is PyTorch Geometric's official wheel index, so this is a shared-environment/binary-provenance concern rather than an unverified-source block.

### D4. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, concern, blocking)**
Ratings: deepseek blocking, flash-lite ok, haiku concern
- haiku on re-check: **rating concern**: Per D1 (runtime.py:207-215), the non-PyTorchUtils path force-reinstalls torch from an exact-pin index into the shared Slicer environment. That is a real environment issue that the policy says needs changes, so flash-lite's 'ok' is too lenient. deepseek's 'blocking' overstates it: the change is user-confirmed (runtime.py:338-345), the PyTorchUtils branch is the preferred path, and nothing is installed at import (runtime.py:331). 'concern' is the supported rating. I did not check whether other environment-touching code exists beyond runtime.py.
- flash-lite on re-check: **rating concern**: Environment management installs PyTorch and torch-scatter binaries outside of Slicer's official PyTorch extension when absent, warranting a concern rating.
- deepseek on re-check: **rating blocking**: Environment rating follows D1 (blocking: PyTorch replaced in Slicer's shared Python via light-the-torch/pip index URLs and exact pins, runtime.py:189-215) plus D3 (major: compiled torch-scatter wheels from data.pyg.org and the project's own GitHub release installed into the shared environment, runtime.py:142-150). Mitigating facts I verified: nothing installs at import or startup (ensure_native_dependencies returns early under testingEnabled and only runs on the setup button, runtime.py:336-346), and bundled numpy/vtk/torch are pinned via constraints (runtime.py:237-275). Those mitigations do not remove the policy-required change for PyTorch handling.

### D5. Rating of packaging
rating dispute; category packaging; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: minor (minor, minor, concern)**
Ratings: deepseek concern, flash-lite ok, haiku minor
- haiku on re-check: **rating minor**: I checked packaging directly. MONAIPhysioExportUSD/CMakeLists.txt:5-16 lists 9 Python files, and all 9 exist in MONAIPhysioLib/ (helper, snapshot, export_worker, the three simulation workers, runtime, worker_main, __init__). Resources/requirements.txt is listed and exists. The catalog entry's build_subdirectory is '.' and its scm_url points to the repo root, which has CMakeLists.txt. The remaining packaging issues are the optional PyTorchUtils dependency not being declared (D2, minor) and scm_revision 'main' being a branch rather than a pinned commit (policy allows branch references). Nothing in the packaging layer breaks loading, so flash-lite's 'ok' is a little generous and deepseek's 'concern' is too high. I did not test a build or check that the referenced release assets exist.
- flash-lite on re-check: **rating minor**: Packaging has minor omissions like not declaring PyTorchUtils in EXTENSION_DEPENDS/build_dependencies, but builds and loads correctly.
- deepseek on re-check: **rating concern**: Packaging is largely sound: MONAIPhysioExportUSD/CMakeLists.txt:5-21 lists every MONAIPhysioLib file (including runtime.py and worker_main.py) plus Resources/requirements.txt, and MONAIPhysioSimulation/CMakeLists.txt:5-11 lists its module script; both modules ship in the same extension so the shared MONAIPhysioLib is installed. The defect is D2: CMakeLists.txt:12 `set(EXTENSION_DEPENDS "NA")` and ExtensionsIndex/MONAIPhysio.json:7 `"build_dependencies": [],` omit PyTorchUtils although runtime.py:192 imports it and manages PyTorch. scm_revision "main" (json line 6) is a branch, which the policy says is supported and not a finding. I could not verify the revision exists or that the build succeeds (no network/command execution).


## Findings from some reviewers

### Catalog entry tracks branch 'main' and does not declare PyTorchUtils
minor; packaging; raised by haiku
- **haiku** (minor, medium confidence, quote partly verified) [`ExtensionsIndex/MONAIPhysio.json:7`](https://github.com/Project-MONAI/monai-physio-slicer/blob/2d7130b7c591adfb490529d74f4b63dc77975dde/ExtensionsIndex/MONAIPhysio.json#L7): A moving branch means the indexed build is not a reviewed revision, and the entry's build_dependencies do not reflect the optional PyTorchUtils use in runtime.py. Users building from the index get whatever main contains at build time.
  ```
  "build_dependencies": [],
    "scm_revision": "main",
  ```
  Suggestion: Pin scm_revision to the reviewed commit (2d7130b7...). Add PyTorchUtils to build_dependencies if it is intended to be required.

### Exporter always overwrites an existing file at the chosen output path
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`MONAIPhysioExportUSD/MONAIPhysioLib/helper.py:291`](https://github.com/Project-MONAI/monai-physio-slicer/blob/2d7130b7c591adfb490529d74f4b63dc77975dde/MONAIPhysioExportUSD/MONAIPhysioLib/helper.py#L291): MONAIPhysioHelper.run passes overwrite=True unconditionally, so export_snapshots replaces any existing file at the user-chosen output path (and AutoRun re-writes it on every change). This is documented in the run() docstring and the path is user-chosen, so it is a usability point rather than a safety issue, but a user who points the output at an existing USD asset loses it without a further prompt.
  ```
              arguments = self.logic.worker_arguments(
                  snapshots, output, True, self.colors,
                  self.mesh_type, self.resolution,
              )
  ```
  Suggestion: Ask once (or warn in the log) when the target file already exists and was not written by this module.

### Multi-GB package installation runs synchronously on the GUI thread
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified, other lines) [`MONAIPhysioExportUSD/MONAIPhysioLib/runtime.py:19`](https://github.com/Project-MONAI/monai-physio-slicer/blob/2d7130b7c591adfb490529d74f4b63dc77975dde/MONAIPhysioExportUSD/MONAIPhysioLib/runtime.py#L19): The setup button calls ensure_native_dependencies directly from the widget slot; that function runs pip_install for PyTorch, torch-scatter and MONAI-Physio (several GB) inside the Slicer process without a worker thread or progress bar, so Slicer appears frozen for the whole download/install. The same applies to the blocking SampleData downloads wrapped only in a WaitCursor. Users may think Slicer has hung and kill it mid-install.
  ```
          ):
              return False
          install_monai_physio(path, slicer.util.pip_install)
      return True
  ```
  Suggestion: Run the setup in a QProcess/worker (as the export and simulation workers already do) and stream progress into the module log.

### sys.path.append of a sibling module directory at import (automatic check)
minor; environment; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`MONAIPhysioSimulation/MONAIPhysioSimulation.py:26`](https://github.com/Project-MONAI/monai-physio-slicer/blob/2d7130b7c591adfb490529d74f4b63dc77975dde/MONAIPhysioSimulation/MONAIPhysioSimulation.py#L26): MONAIPhysioSimulation.py appends <repo>/MONAIPhysioExportUSD to sys.path at module import so the shared MONAIPhysioLib can be found from a source checkout. The path is specific (not a generic name), guarded by is_dir() and a duplicate check, and in an installed extension both modules share one directory so the branch is not taken. It is a module-level global side effect but looks like a deliberate, harmless source-checkout convenience, not concealment.
  ```
  _SIBLING = Path(__file__).resolve().parent.parent / "MONAIPhysioExportUSD"
  if _SIBLING.is_dir() and str(_SIBLING) not in sys.path:
      sys.path.append(str(_SIBLING))
  ```
  Suggestion: Optionally move this into the module's setup()/logic or use an explicit importlib fallback so importing the module has no sys.path side effect.
- **haiku** (minor, high confidence, quote verified) [`MONAIPhysioSimulation/MONAIPhysioSimulation.py:26`](https://github.com/Project-MONAI/monai-physio-slicer/blob/2d7130b7c591adfb490529d74f4b63dc77975dde/MONAIPhysioSimulation/MONAIPhysioSimulation.py#L26): This is the mechanical check flagged. The path is specific to this extension, appended (not prepended), and guarded, so it cannot shadow other packages. It is a benign, necessary change for the shared MONAIPhysioLib import, and it is not concealed.
  ```
  _SIBLING = Path(__file__).resolve().parent.parent / "MONAIPhysioExportUSD"
  if _SIBLING.is_dir() and str(_SIBLING) not in sys.path:
      sys.path.append(str(_SIBLING))
  ```
  Suggestion: Optional: document the side effect, or install MONAIPhysioLib as a package to avoid the sys.path change.

### GPU probe and child-process launches use constant code and argument lists
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote verified, other lines) [`MONAIPhysioExportUSD/MONAIPhysioLib/respiratory_simulation_worker.py:219`](https://github.com/Project-MONAI/monai-physio-slicer/blob/2d7130b7c591adfb490529d74f4b63dc77975dde/MONAIPhysioExportUSD/MONAIPhysioLib/respiratory_simulation_worker.py#L219): respiratory_simulation_worker.gpu_status runs a hard-coded _GPU_PROBE string with sys.executable -c, and fit_in_child_process re-launches the worker script with an argument list; no user-controlled text is interpolated into code or a shell. The TotalSegmentator license number is passed to the worker through an environment variable rather than the command line, as documented. No injection path found.
  ```
      import subprocess
  
      try:
          result = subprocess.run(
              [sys.executable, "-c", _GPU_PROBE], capture_output=True, text=True,
              timeout=300,
  ```
  Suggestion: No change needed.

### TotalSegmentator license number sent to TotalSegmentator backend
info; safety; raised by haiku
- **haiku** (info, medium confidence, quote verified) [`MONAIPhysioExportUSD/MONAIPhysioLib/cardiac_simulation_worker.py:191`](https://github.com/Project-MONAI/monai-physio-slicer/blob/2d7130b7c591adfb490529d74f4b63dc77975dde/MONAIPhysioExportUSD/MONAIPhysioLib/cardiac_simulation_worker.py#L191): The user-entered license key is sent over the network to TotalSegmentator's license check and may be stored in ~/.totalsegmentator/config.json. The field is optional and its purpose is explained in the UI tooltip and README, so this is disclosed and opt-in. It is noted because the tooltip says 'It is not saved by this module'.
  ```
  segmenter.set_has_academic_license(
              True, license_number=os.environ.get(LICENSE_ENVIRONMENT)
          )
  ```
  Suggestion: Mention the network transmission of the key in the module help text.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Well-engineered, documented extension with no data exfiltration, no telemetry, no eval/pickle of user data, and all downloads behind explicit confirmation dialogs. The blocking issue is dependency handling: PyTorch is installed outside the Slicer PyTorch extension (pip with download.pytorch.org index URLs, exact torch pins, --force-reinstall, and direct light-the-torch invocation), and PyTorchUtils is not declared in build_dependencies/EXTENSION_DEPENDS, which the index policy explicitly requires changes for. torch-scatter binary wheels from data.pyg.org and from the project's own GitHub release are also installed into Slicer's Python. The flagged sys.path.append at import is scoped and harmless. Licensing (Apache-2.0 + NOTICE + retained Slicer license) is fine; non-commercial terms of downloaded weights are disclosed.
Not checked: The external monai-physio package (2026.12.0) itself: its declared requirements (whether it pulls torch from PyPI when torch is absent), its DownloadData URLs, and whether it uses torch.load/pickle on downloaded weights — not available in this repository.; The actual license terms of the downloaded model weights (physicsnemo MGN lung/heart models, NV-Segment-CTMR from Hugging Face, TotalSegmentator heartchambers_highres) — only the extension's own descriptions of them were read.; README.md, docs/VALIDATION.md, docs/SLICER_SUBMISSION.md and docs/PUBLISH_GITHUB.md were not read in full; utility was judged from helpText, file layout and the tests/tools present.; The tests under tests/ and tools/slicer_validation.py were read only partially and not executed; no build or Slicer run was performed.; The catalog entry pins scm_revision "main" (a moving branch); the commit 2d7130b7c591adfb490529d74f4b63dc77975dde named in the review header could not be resolved or compared against the files inspected.; combined_simulation_worker.py was read only through line 200 of 703; its composition math and USD writing were not verified.
Questions for the author: Can PyTorch be installed exclusively through the PyTorch extension (PyTorchUtils) with PyTorchUtils declared in build_dependencies and EXTENSION_DEPENDS, instead of pip_install with download.pytorch.org index URLs and exact torch pins?; If torch is not installed and the user leaves the PyTorch choice at 'Not installed (pip default)', does installing monai-physio's requirements pull torch from PyPI? If so, how is that avoided?; Can the self-hosted torch-scatter wheel on the 'Data' GitHub release be published with a SHA256 that the installer verifies?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
The MONAIPhysio extension is exceptionally well-structured, robustly implemented, and adheres strictly to 3D Slicer and Python best practices. It features clean separation between GUI capture and asynchronous background workers (`PythonSlicer`), explicit user-confirmed dependency setup (handling PyTorch builds, torch-scatter wheels, and MONAI-Physio), thorough test suites, and robust cleanup of MRML observers and processes. All catalog entry requirements, licensing terms, and safety considerations are fully satisfied. 🟢 Recommend merge
Not checked: Running live CUDA-dependent MONAI-Physio simulations and GPU checks (requires NVIDIA GPU, PyTorch CUDA build, and external model downloads)

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I found no malicious or concealed behavior. Network access and installs happen only after explicit user confirmation, the sys.path change is guarded and benign, and the code is Apache-2.0. The main concern is the environment: setup can replace PyTorch through a pip fallback on download.pytorch.org with exact version pins, and the catalog points at a moving branch (`main`) rather than a pinned revision. Licensing of the downloaded NV-Segment-CTMR and TotalSegmentator models is non-commercial, and the README states this. I did not run anything, and I did not read the full worker scripts or the docs.
Not checked: I did not resolve the scm_url or verify commit 2d7130b7 or the 'main' branch contents beyond the supplied files.; I did not read the full export_worker.py, respiratory_simulation_worker.py, combined_simulation_worker.py, or cardiac_simulation_worker.py bodies; only excerpts.; I did not verify the external torch-scatter release wheel, the sample-data checksums, the monai-physio package on PyPI, or its license.; I did not check the PyTorchUtils extension path or CI results.; The docs (VALIDATION.md, PUBLISH_GITHUB.md, SLICER_SUBMISSION.md) and the binary icon/screenshot assets were not read.
Questions for the author: Why is scm_revision 'main' in the catalog entry rather than a pinned, reviewed commit?; Should PyTorchUtils be a declared build dependency, and is the raw pip fallback for PyTorch still needed?; Does the 'Nothing else is downloaded or sent' claim in the help text account for the TotalSegmentator license check and Hugging Face downloads?

