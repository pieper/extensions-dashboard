# AI review: 3DeepFL

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/cvherlasalle/Slicer3DeepFL.git at commit `9b6847db33d1f662d0e7dcf21b288436c77602ef`
- Context: pull request 2459 to the Extensions Index
- Panel: full (Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`), GPT-6.1 Terra (`openai/gpt-6.1-terra`), Gemini 4 Argon (`google/gemini-4-argon`))
- Reviewed 2026-12-01T05:23:02Z; cost $1.05
- Could not read the submission of claude (a garbled tool call), so its ratings and findings are missing; its answers when re-checking disagreements are still used.

## Overall

| Criterion | claude | gemini | gpt |
|---|---|---|---|
| safety | unknown | ok | blocking |
| environment | unknown | blocking | blocking |
| packaging | unknown | concern | unknown |
| license | unknown | ok | unknown |
| soundness | unknown | ok | concern |
| utility | unknown | ok | minor |
| **overall** | needs fixes | needs fixes | needs fixes |

## What each reviewer says the extension does

- **claude**: 3DeepFL is a Slicer extension with two modules. "Face standardization" aligns facial meshes to a reference space using 5 landmarks, with optional ICP. "Landmark generation" predicts 21 or more facial landmarks on surface meshes using MVCNN (Deep-MVLM-derived) PyTorch models, in single and batch modes. It targets craniofacial and anthropometry researchers.
- **gemini**: 3DeepFL is a 3D Slicer extension for researchers and clinicians working with 3D facial surface meshes to automatically predict anatomical 3D facial landmarks using multi-view convolutional neural networks (MVCNNs). It provides two modules: FaceStandardization to align facial meshes to the BioFace3D canonical reference space using 5 seed landmarks (and optional ICP), and AutomatedLandmarking to run single-mesh or batch MVCNN landmark prediction.
- **gpt**: 3DeepFL automatically predicts 3D facial landmarks on surface meshes and provides reference-space alignment. It is intended for Slicer users working with facial morphology and related research workflows.

## Disagreements (start here)

### D1. Batch standardization can silently overwrite the input meshes
single; category safety; raised by gpt; outcome after cross-examination: **real, minor (2 of 2)**
- **gpt** (blocking, high confidence, quote verified, other lines) [`FaceStandardization/FaceStandardization.py:135`](https://github.com/cvherlasalle/Slicer3DeepFL/blob/9b6847db33d1f662d0e7dcf21b288436c77602ef/FaceStandardization/FaceStandardization.py#L135): The input and output directories are accepted independently without a same-directory or collision check. If a user selects the input directory as output, saving to the original filename replaces each source mesh with transformed geometry; existing files with matching names in a different output directory can also be overwritten without an extension-level warning.
  ```
              try:
                  self.applyTransformToMesh(meshNode, transform)
                  if runICP and refMeshForICP:
                      report("ICP %s" % meshFile.name)
                      self.icpRefinement(meshNode, refMeshForICP)
  
  ```
  Suggestion: Reject paths that resolve to the input files and detect existing output files; ask for explicit overwrite confirmation or generate unique output names.
- gpt on re-check: **real: yes, blocking**: FaceStandardization/FaceStandardization.py:714-721: "                outPath = outputDir / meshFile.name" and "                slicer.util.saveNode(meshNode, str(outPath))". Lines 663-671 and 423-463 show no same-directory or collision check before saving; selecting the input directory can overwrite original meshes, or existing output files can be replaced. The ordinary GUI is additionally gated by a reference mesh that is absent from this checkout (lines 178-186), but the file-processing logic remains callable and the gate can be satisfied by existing scene nodes (lines 154-175).
- gemini on re-check: **real: yes, minor**: In FaceStandardization/FaceStandardization.py lines 423-463 and 663-721, inputDir and outputDir are accepted without checking whether inputDir.resolve() == outputDir.resolve() or whether outPath (outputDir / meshFile.name) already exists before calling slicer.util.saveNode(meshNode, str(outPath)) at line 721. If a user accidentally selects the same folder for input and output, the input meshes are overwritten in place without warning. However, because the user explicitly chooses outputDir in the Batch UI, this is a usability/soundness safeguard issue rather than malicious behavior; minor severity is appropriate.

### D2. GPU installer force-reinstalls shared PyTorch outside PyTorchUtils
single; category environment; raised by gpt; outcome after cross-examination: **real, blocking (2 of 2)**
- **gpt** (blocking, high confidence, quote verified, other lines) [`AutomatedLandmarking/AutomatedLandmarking.py:147`](https://github.com/cvherlasalle/Slicer3DeepFL/blob/9b6847db33d1f662d0e7dcf21b288436c77602ef/AutomatedLandmarking/AutomatedLandmarking.py#L147): Although the GPU action asks for confirmation, it force-reinstalls PyTorch and dependencies from the CUDA wheel index into the shared Slicer Python environment. This may replace versions other extensions require and bypasses the Slicer PyTorch extension's compatibility handling.
  ```
              slicer.util.pip_install(
                  [
                      "--upgrade",
                      "--force-reinstall",
                      "--no-cache-dir",
                      "--index-url",
  ```
  Suggestion: Use PyTorchUtils for CPU and GPU installation rather than an independent pip installer and update both dependency declarations.
- gpt on re-check: **real: yes, blocking**: AutomatedLandmarking/AutomatedLandmarking.py:279-286: "                    \"--upgrade\"," and "                    \"--force-reinstall\","; the following arguments select the CUDA index and torch spec. Lines 253-264 confirm the action requires user confirmation, but it still force-reinstalls torch and potentially dependencies in the shared environment outside PyTorchUtils. The admission policy explicitly requires PyTorchUtils.
- gemini on re-check: **real: yes, blocking**: In AutomatedLandmarking/AutomatedLandmarking.py lines 279-288, onInstallGpuTorchButtonClicked runs slicer.util.pip_install(["--upgrade", "--force-reinstall", "--no-cache-dir", "--index-url", _PYTORCH_CUDA_INDEX_URL, _TORCH_PIP_SPEC]) directly into Slicer's shared Python environment instead of using the Slicer PyTorch extension (PyTorchUtils). Under the review policy, installing PyTorch other than through PyTorchUtils (including direct pip_install of torch, PyTorch index URLs, and force-reinstalling shared torch) is an explicit blocking environment issue.

### D3. Predicted facial landmarks persist in a predictable shared temporary directory
single; category safety; raised by gpt; outcome after cross-examination: **real, minor (2 of 2)**
- **gpt** (blocking, high confidence, quote verified) [`AutomatedLandmarking/Resources/mvcnn/deepmvlm/api.py:163`](https://github.com/cvherlasalle/Slicer3DeepFL/blob/9b6847db33d1f662d0e7dcf21b288436c77602ef/AutomatedLandmarking/Resources/mvcnn/deepmvlm/api.py#L163): Even when prediction is requested as an in-memory result, lines 193–196 write the landmark coordinates to this path. The directory is the fixed tempfile.gettempdir()/3deepfl_mvcnn/temp (mvcnn/api.py:524–528), with no cleanup in the prediction path; on systems where the temporary directory and files are readable by other users, facial coordinates and batch input stems can remain exposed after use.
  ```
              name_lm_ascii = self.config.temp_dir / (basename + '_landmarks.landmarkAscii')
              name_lm_txt = self.config.temp_dir / (basename + '_landmarks.txt')
              name_lm_fcsv = self.config.temp_dir / (basename + '_landmarks.fcsv')
              name_lm_json = self.config.temp_dir / (basename + '_landmarks.json')
              name_re_txt = self.config.temp_dir / (basename + '_ransac.txt')
  ```
  Suggestion: Avoid writing results when output_path is None, or use a private per-run temporary directory with restrictive permissions and guaranteed cleanup.
- gpt on re-check: **real: yes, blocking**: AutomatedLandmarking/Resources/mvcnn/api.py:520-528: "        tmp = Path(tempfile.gettempdir()) / \"3deepfl_mvcnn\"" and "        self._temp_dir.mkdir(parents=True, exist_ok=True)". deepmvlm/api.py:163-167 and 193-196 write results there even with output_path=None; AutomatedLandmarking.py:1073-1081 uses that default on batch inputs. Files persist and may expose facial coordinates and input stems to other local users when permissions allow; no private mode or cleanup is specified.
- gemini on re-check: **real: yes, minor**: In AutomatedLandmarking/Resources/mvcnn/api.py lines 524-530, _MinimalConfig sets self._temp_dir = Path(tempfile.gettempdir()) / "3deepfl_mvcnn" / "temp" and creates it with mkdir(parents=True, exist_ok=True). In AutomatedLandmarking/Resources/mvcnn/deepmvlm/api.py lines 163-167 and 193-209, DeepMVLM.predict always writes landmark coordinate files (e.g. basename + '_landmarks.txt') into self.config.temp_dir even when output_path is None, and never deletes them. While real, for single-mesh predictions basename is a random NamedTemporaryFile stem (AutomatedLandmarking.py:954), and for batch predictions only 3D point coordinates and file stems are written locally; this is a minor cleanup/temp-directory hygiene issue rather than a blocking safety vulnerability.

### D4. PyTorch is installed directly via pip instead of through Slicer's PyTorch extension (PyTorchUtils)
single; category environment; raised by gemini; outcome after cross-examination: **real, blocking (2 of 2)**
- **gemini** (blocking, high confidence, quote verified) [`AutomatedLandmarking/AutomatedLandmarking.py:26`](https://github.com/cvherlasalle/Slicer3DeepFL/blob/9b6847db33d1f662d0e7dcf21b288436c77602ef/AutomatedLandmarking/AutomatedLandmarking.py#L26): The extension installs PyTorch directly via `slicer.util.pip_install` with a version range (`torch>=2.6.0,<2.11`) and a hardcoded CUDA `cu124` wheel index URL (`https://download.pytorch.org/whl/cu124`), rather than using the Slicer PyTorch extension (`PyTorchUtils`) and declaring `PyTorch` in `EXTENSION_DEPENDS` and `build_dependencies`. Directly installing or force-reinstalling PyTorch in Slicer's shared Python environment can overwrite or conflict with the PyTorch version used by other extensions (such as TotalSegmentator, MONAIAuto3DSeg, or NNUNet) and ignores hardware-appropriate CUDA detection managed by `PyTorchUtils`.
  ```
  # Pip specs. GPU torch: uses --index-url for cu124 
  _TORCH_PIP_SPEC = "torch>=2.6.0,<2.11"
  _SCIPY_PIP_SPEC = "scipy>=1.7.0"
  _PYTORCH_CUDA_INDEX_URL = "https://download.pytorch.org/whl/cu124"
  ```
  Suggestion: Depend on the `PyTorch` extension by adding `"PyTorch"` to `build_dependencies` in the catalog entry and `set(EXTENSION_DEPENDS "PyTorch")` in the top-level `CMakeLists.txt`, and use `PyTorchUtils.PyTorchUtilsLogic()` to check for and install PyTorch instead of calling `pip_install` directly with custom version bounds or index URLs.
- gpt on re-check: **real: yes, blocking**: AutomatedLandmarking/AutomatedLandmarking.py:26-29: "_TORCH_PIP_SPEC = \"torch>=2.6.0,<2.11\"" and "_PYTORCH_CUDA_INDEX_URL = \"https://download.pytorch.org/whl/cu124\"". Direct pip calls occur at lines 147 and 279-286; CMakeLists.txt:12 says "set(EXTENSION_DEPENDS \"NA\") ". This duplicates the shared-environment concern in D2 and D5. Catalog build_dependencies was not available to inspect.
- gemini on re-check: **real: yes, blocking**: In AutomatedLandmarking/AutomatedLandmarking.py lines 27-29, 147, and 279-288, PyTorch is installed directly via slicer.util.pip_install with _TORCH_PIP_SPEC = "torch>=2.6.0,<2.11" and _PYTORCH_CUDA_INDEX_URL = "https://download.pytorch.org/whl/cu124", and CMakeLists.txt line 12 sets set(EXTENSION_DEPENDS "NA") rather than depending on Slicer's PyTorch extension (PyTorchUtils). The review policy explicitly states to request changes (blocking) for PyTorch installed other than through PyTorchUtils.

### D5. Unprompted pip installation of PyTorch and bundled SciPy on module setup
partial; category environment; raised by gemini, gpt; outcome after cross-examination: **real, blocking (2 of 2)**
- **gemini** (blocking, high confidence, quote verified) [`AutomatedLandmarking/AutomatedLandmarking.py:139`](https://github.com/cvherlasalle/Slicer3DeepFL/blob/9b6847db33d1f662d0e7dcf21b288436c77602ef/AutomatedLandmarking/AutomatedLandmarking.py#L139): In `AutomatedLandmarkingWidget.setup()`, the module automatically runs `slicer.util.pip_install(["torch>=2.6.0,<2.11", "scipy>=1.7.0"])` as soon as the user opens the module for the first time, without asking the user for confirmation before downloading and installing PyTorch. Furthermore, `scipy` is already bundled with 3D Slicer, so passing `scipy>=1.7.0` to `pip_install` risks modifying Slicer's bundled SciPy/NumPy installation.
  ```
          if needInstall:
              progressDialog = slicer.util.createProgressDialog(
                  windowTitle="Installing...",
                  labelText="Installing 3DeepFL dependencies (torch, scipy). This may take some time...",
                  maximum=0,
              )
  ```
  Suggestion: Do not install large packages in `setup()` without explicit user confirmation, do not pip-install `scipy` (which Slicer already bundles), and delegate PyTorch installation to `PyTorchUtils` when the user initiates it or confirms a prompt.
- **gpt** (blocking, high confidence, quote verified) [`AutomatedLandmarking/AutomatedLandmarking.py:145`](https://github.com/cvherlasalle/Slicer3DeepFL/blob/9b6847db33d1f662d0e7dcf21b288436c77602ef/AutomatedLandmarking/AutomatedLandmarking.py#L145): If either torch or scipy cannot be imported, widget setup initiates a potentially large pip installation without asking the user and installs PyTorch directly into Slicer's shared environment. This can alter packages used by other extensions and bypasses the required Slicer PyTorch extension.
  ```
              slicer.app.processEvents()
              try:
                  slicer.util.pip_install([_TORCH_PIP_SPEC, _SCIPY_PIP_SPEC])
  ```
  Suggestion: Declare PyTorchUtils in both extension and catalog dependencies, use its installation logic with user confirmation, and avoid reinstalling bundled SciPy.
- gpt on re-check: **real: yes, blocking**: AutomatedLandmarking/AutomatedLandmarking.py:132-147: "        except ModuleNotFoundError:" then "            needInstall = True" and "                slicer.util.pip_install([_TORCH_PIP_SPEC, _SCIPY_PIP_SPEC])". Opening the widget installs both specs without prior confirmation if either import fails, not necessarily on every first opening. SciPy is a lower bound, not an exact pin; an already-satisfying SciPy is not necessarily changed. Direct torch installation and unconfirmed large downloads violate the stated policy.
- gemini on re-check: **real: yes, blocking**: In AutomatedLandmarking/AutomatedLandmarking.py lines 133-147, AutomatedLandmarkingWidget.setup() checks if torch and scipy can be imported, and if not, immediately runs slicer.util.pip_install([_TORCH_PIP_SPEC, _SCIPY_PIP_SPEC]) without asking the user for confirmation. Installing a large package like PyTorch without user confirmation when opening the module, bypassing PyTorchUtils, and passing scipy (which Slicer already bundles) to pip_install is a blocking environment issue under the review rubric and policy.

### D6. Inference permanently monkey-patches pathlib for the whole Slicer process
partial; category environment; raised by gemini, gpt; outcome after cross-examination: **real, minor (2 of 2)**
- **gemini** (minor, high confidence, quote verified) [`AutomatedLandmarking/Resources/mvcnn/deepmvlm/api.py:32`](https://github.com/cvherlasalle/Slicer3DeepFL/blob/9b6847db33d1f662d0e7dcf21b288436c77602ef/AutomatedLandmarking/Resources/mvcnn/deepmvlm/api.py#L32): `DeepMVLM.__init__` globally monkey-patches `pathlib.PosixPath` or `pathlib.WindowsPath` on the standard library `pathlib` module without restoring it. Because Slicer shares a single Python process across all modules and extensions, mutating `pathlib` classes globally can cause unexpected behavior in any code that inspects or instantiates `PosixPath` or `WindowsPath` after landmark prediction runs.
  ```
          # Update path depending on platform
          if platform.system() == 'Windows':
              pathlib.PosixPath = pathlib.WindowsPath
          else:
              pathlib.WindowsPath = pathlib.PosixPath
  ```
  Suggestion: If the `pathlib` patch is needed to unpickle legacy checkpoints saved on another OS, scope the monkey-patch narrowly around the `torch.load(...)` call using a `try ... finally` block (or `unittest.mock.patch`) so the original `pathlib` classes are immediately restored.
- **gpt** (major, high confidence, quote verified) [`AutomatedLandmarking/Resources/mvcnn/deepmvlm/api.py:32`](https://github.com/cvherlasalle/Slicer3DeepFL/blob/9b6847db33d1f662d0e7dcf21b288436c77602ef/AutomatedLandmarking/Resources/mvcnn/deepmvlm/api.py#L32): Every prediction changes a standard-library class globally and never restores it. Code in Slicer or other extensions that expects distinct WindowsPath and PosixPath classes can subsequently behave incorrectly for the rest of the session.
  ```
          # Update path depending on platform
          if platform.system() == 'Windows':
              pathlib.PosixPath = pathlib.WindowsPath
          else:
              pathlib.WindowsPath = pathlib.PosixPath
  ```
  Suggestion: Remove the global monkey-patch; convert legacy checkpoint paths offline or handle their decoding without changing pathlib process-wide.
- gpt on re-check: **real: yes, minor**: AutomatedLandmarking/Resources/mvcnn/deepmvlm/api.py:32-36: "            pathlib.PosixPath = pathlib.WindowsPath" and "            pathlib.WindowsPath = pathlib.PosixPath". Prediction constructs DeepMVLM (mvcnn/api.py:483-486), and the alias is not restored in the inspected initializer. This changes global class identity and type checks for subsequent process code, although actual breakage of another extension was not demonstrated.
- gemini on re-check: **real: yes, minor**: In AutomatedLandmarking/Resources/mvcnn/deepmvlm/api.py lines 33-36, DeepMVLM.__init__ executes `if platform.system() == 'Windows': pathlib.PosixPath = pathlib.WindowsPath else: pathlib.WindowsPath = pathlib.PosixPath` and never restores the original pathlib classes. This permanently mutates standard library pathlib classes in Slicer's shared Python process after inference runs. This is a minor/moderate environment and soundness issue (typically done to unpickle cross-platform pathlib objects in legacy PyTorch checkpoints, and easily scoped with a context manager).

### D7. file(GLOB_RECURSE ...) in AutomatedLandmarking/CMakeLists.txt uses absolute paths instead of relative paths
single; category packaging; raised by gemini; outcome after cross-examination: **still disputed**
- **gemini** (major, high confidence, quote verified) [`AutomatedLandmarking/CMakeLists.txt:21`](https://github.com/cvherlasalle/Slicer3DeepFL/blob/9b6847db33d1f662d0e7dcf21b288436c77602ef/AutomatedLandmarking/CMakeLists.txt#L21): In `AutomatedLandmarking/CMakeLists.txt`, `file(GLOB_RECURSE MVCNN_RESOURCE_FILES "${CMAKE_CURRENT_SOURCE_DIR}/Resources/mvcnn/*")` returns absolute paths and appends them to `MODULE_PYTHON_RESOURCES`. `slicerMacroBuildScriptedModule` expects paths in `RESOURCES` to be relative to the module source directory so it can preserve the directory hierarchy when copying resources into the build/install tree. Passing absolute paths or omitting `RELATIVE "${CMAKE_CURRENT_SOURCE_DIR}"` can break CMake configuration or install the `mvcnn` files into the wrong location.
  ```
  # Bundled mvcnn package - Python code + model configs
  file(GLOB_RECURSE MVCNN_RESOURCE_FILES
    "${CMAKE_CURRENT_SOURCE_DIR}/Resources/mvcnn/*"
  )
  list(APPEND MODULE_PYTHON_RESOURCES ${MVCNN_RESOURCE_FILES})
  ```
  Suggestion: Use `file(GLOB_RECURSE MVCNN_RESOURCE_FILES RELATIVE "${CMAKE_CURRENT_SOURCE_DIR}" "Resources/mvcnn/*")` so that all paths in `MODULE_PYTHON_RESOURCES` are relative to `AutomatedLandmarking/`.
- gpt on re-check: **real: unsure**: AutomatedLandmarking/CMakeLists.txt:22-25: "file(GLOB_RECURSE MVCNN_RESOURCE_FILES" and "  \"${CMAKE_CURRENT_SOURCE_DIR}/Resources/mvcnn/*\"". The glob does produce absolute paths and they are passed as resources at lines 28-32, but the Slicer macro implementation and a build are unavailable, so whether it rejects or mishandles them is not established. The independently missing reference_mesh.obj in FaceStandardization/CMakeLists.txt:13 should not be conflated with this claim.
- gemini on re-check: **real: no, minor**: In AutomatedLandmarking/CMakeLists.txt lines 22-25, `file(GLOB_RECURSE MVCNN_RESOURCE_FILES "${CMAKE_CURRENT_SOURCE_DIR}/Resources/mvcnn/*")` produces absolute paths inside `CMAKE_CURRENT_SOURCE_DIR`. In 3D Slicer's `slicerMacroBuildScriptedModule` (and `ctkMacroCompilePythonScript`), resource paths under `CMAKE_CURRENT_SOURCE_DIR` are converted to relative paths or handled by stripping `CMAKE_CURRENT_SOURCE_DIR` when copying to the build/install tree, though relative paths are more idiomatic in Slicer CMakeLists. Even if relative paths are cleaner practice, this is at most minor/info unless proven to fail in Slicer's macro.

### D8. Rating of safety
rating dispute; category safety; raised by claude, gemini, gpt; outcome after cross-examination: **settled by the findings: minor (blocking, minor)**
Ratings: claude unknown, gemini ok, gpt blocking
- gpt on re-check: **rating blocking**: FaceStandardization/FaceStandardization.py:720-721: "                outPath = outputDir / meshFile.name" and "                slicer.util.saveNode(meshNode, str(outPath))" support a conditional destructive overwrite; mvcnn/api.py:524-528 and deepmvlm/api.py:193-196 also establish persistent potentially readable facial landmarks. The reference-mesh gate limits the ordinary UI path; local permissions govern privacy exposure. Source revision, external payloads and catalog entry were not independently verified, and this is not a complete security audit.
- gemini on re-check: **rating minor**: Checked AutomatedLandmarking/AutomatedLandmarking.py, AutomatedLandmarking/Resources/mvcnn/api.py, AutomatedLandmarking/Resources/mvcnn/deepmvlm/api.py, and FaceStandardization/FaceStandardization.py. There is no malicious behavior, hidden telemetry, or arbitrary code execution from untrusted sources; model downloads require explicit user confirmation (AutomatedLandmarking.py:652-676) and verify SHA-256 hashes (mvcnn/api.py:158-169, 385-388). The only safety-adjacent issues are loading legacy pickle-based PyTorch checkpoints with `weights_only=False` (deepmvlm/api.py:111, mitigated by SHA-256 verification of known models), leaving landmark text files in a shared temp folder (mvcnn/api.py:524-528, deepmvlm/api.py:194-209), and allowing batch standardization to overwrite files if inputDir == outputDir (FaceStandardization.py:720-721). These warrant a `minor` safety rating, not `blocking`.

### D9. Rating of soundness
rating dispute; category soundness; raised by claude, gemini, gpt; outcome after cross-examination: **settled: minor (concern, minor)**
Ratings: claude unknown, gemini ok, gpt concern
- gpt on re-check: **rating concern**: FaceStandardization/FaceStandardization.py:178-186: "        meshPath = _RESOURCES_DIR / \"reference_mesh.obj\"" and "            meshPath = _RESOURCES_DIR / \"reference_face.ply\""; neither exists in the inspected Resources listing. Lines 286-302 and 433-435 require both reference nodes to enable or run batch, and the same missing landmarks prevent ordinary single-mode use. CMakeLists.txt:12-14 also lists the absent OBJ. This is a substantial functional issue, not by itself a safety claim; no build or Slicer runtime was available.
- gemini on re-check: **rating minor**: Checked AutomatedLandmarking/AutomatedLandmarking.py, FaceStandardization/FaceStandardization.py, and AutomatedLandmarking/Resources/mvcnn/. The modules follow Slicer's ScriptedLoadableModule conventions, clean up observers in exit/cleanup (AutomatedLandmarking.py:217-220, 313-320), validate model SHA-256 digests, and report errors via dialogs. Minor soundness issues exist: `sys.path.insert(0, str(_MVCNN_DIR))` exposes generic top-level module names like `model`, `utils`, `map`, and `logger` (mvcnn/api.py:31-33), `pathlib` is permanently monkey-patched during inference (deepmvlm/api.py:33-36), temp landmark files in `3deepfl_mvcnn/temp` are not cleaned up (deepmvlm/api.py:194-209), and synchronous model downloads or inference run on the main thread with `processEvents()`. Overall soundness is `minor`.


## Findings from some reviewers

### Adding Resources/mvcnn to sys.path exposes generic top-level module names (utils, model, base, logger)
minor; environment; raised by gemini
- **gemini** (minor, high confidence, quote verified) [`AutomatedLandmarking/Resources/mvcnn/api.py:31`](https://github.com/cvherlasalle/Slicer3DeepFL/blob/9b6847db33d1f662d0e7dcf21b288436c77602ef/AutomatedLandmarking/Resources/mvcnn/api.py#L31): Inserting `Resources/mvcnn` at the front of `sys.path` exposes generically named top-level packages and modules (`utils`, `model`, `base`, `logger`, `map`, `prediction`, `data_loader`, `utils3d`) to Slicer's global Python module search path. Other Slicer modules or Python packages attempting to import `utils`, `model`, `base`, or `logger` can collide with or be shadowed by `mvcnn`'s internal subpackages.
  ```
  _MVCNN_DIR = Path(__file__).resolve().parent
  if str(_MVCNN_DIR) not in sys.path:
      sys.path.insert(0, str(_MVCNN_DIR))
  ```
  Suggestion: Use package-relative imports inside `mvcnn` (e.g., `from ..model import model as module_arch`, `from ..utils import ...`) instead of adding `Resources/mvcnn` directly to `sys.path`.

### Batch output reports success without checking whether saving succeeded
minor; soundness; raised by gpt
- **gpt** (minor, high confidence, quote verified) [`FaceStandardization/FaceStandardization.py:720`](https://github.com/cvherlasalle/Slicer3DeepFL/blob/9b6847db33d1f662d0e7dcf21b288436c77602ef/FaceStandardization/FaceStandardization.py#L720): The return value of saveNode is ignored and processed is incremented even if the save operation returns false, so a batch completion message may claim a mesh was saved when no usable output was written.
  ```
                  outPath = outputDir / meshFile.name
                  slicer.util.saveNode(meshNode, str(outPath))
                  processed += 1
  ```
  Suggestion: Check the save result and report failed filenames rather than incrementing the successful count.

### Large demonstration videos and uncompressed OBJ reference mesh committed to the repository
minor; packaging; raised by gemini
- **gemini** (minor, medium confidence, quote verified) [`README.md:141`](https://github.com/cvherlasalle/Slicer3DeepFL/blob/9b6847db33d1f662d0e7dcf21b288436c77602ef/README.md#L141): The repository includes large binary files committed directly to git: two demonstration videos (`Demos/demo_3deepFL_single_tab.mp4` at ~94 MB and `Demos/demo_3deepFL_batch_tab.mp4` at ~22 MB) and `FaceStandardization/Resources/reference_mesh.obj` (~28 MB), pushing the repository size over 100 MB. Large media assets slow down extension index cloning and build machines.
  ```
  - [Single-mesh workflow](Demos/demo_3deepFL_single_tab.mp4)
  - [Batch workflow](Demos/demo_3deepFL_batch_tab.mp4)
  ```
  Suggestion: Host demonstration videos outside the source repository (for example, as GitHub release assets or external links) and consider compressing or decimating `reference_mesh.obj` (e.g., as a binary `.ply` or `.vtp` file).

### Model download relies exclusively on external curl subprocess
minor; soundness; raised by gemini
- **gemini** (minor, high confidence, quote verified) [`AutomatedLandmarking/Resources/mvcnn/api.py:376`](https://github.com/cvherlasalle/Slicer3DeepFL/blob/9b6847db33d1f662d0e7dcf21b288436c77602ef/AutomatedLandmarking/Resources/mvcnn/api.py#L376): `_download_model_weights` relies exclusively on an external `curl` executable via `subprocess.run`. While `curl` is commonly present on modern systems, Slicer's Python environment always bundles `requests` (and `slicer.util.downloadFile`), which works in-process without spawning external binaries and integrates with Slicer's network/certificate settings.
  ```
          curl_exe = shutil.which("curl.exe") or shutil.which("curl")
          if not curl_exe:
              raise RuntimeError(
                  "curl is required to download 3DeepFL model weights on this system, but it was not found on PATH."
              )
          _download_with_curl(curl_exe, url, partial_path)
  ```
  Suggestion: Use `requests.get(..., stream=True)` or `slicer.util.downloadFile` (or fall back to `requests`/`urllib` when `curl` is unavailable) rather than requiring an external `curl` binary.

### Unremoved temporary landmark files written to shared temp directory on every prediction
minor; soundness; raised by gemini
- **gemini** (minor, high confidence, quote verified) [`AutomatedLandmarking/Resources/mvcnn/deepmvlm/api.py:193`](https://github.com/cvherlasalle/Slicer3DeepFL/blob/9b6847db33d1f662d0e7dcf21b288436c77602ef/AutomatedLandmarking/Resources/mvcnn/deepmvlm/api.py#L193): During every prediction in `DeepMVLM.predict()`, even when `output_path` is `None` (as in single-mesh and batch modes from `AutomatedLandmarkingLogic`), `predict()` writes `<basename>_landmarks.txt` into `tempfile.gettempdir() / "3deepfl_mvcnn" / "temp"` and never cleans those files up. Over time, landmark files named after every processed subject/mesh accumulate in the shared system temporary folder.
  ```
          # Store results
          print('Storing ', file_name, ' results on ', str(self.config.temp_dir))
          if self.config.output_format == 'txt':
              write_landmarks_as_txt(landmarks, name_lm_txt)
  ```
  Suggestion: Skip writing landmark files to `self.config.temp_dir` when `output_path is None`, or clean up temporary files after prediction completes.


## Reviewer summaries

### Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`): needs fixes
The code shows no malicious behavior. Model weights are downloaded only after a user prompt, over HTTPS, and are checked against SHA-256 digests in the bundled configs. The license is MIT. The main problems are environmental. The module installs torch and scipy into Slicer's shared Python automatically when the widget opens, with no confirmation. It uses its own pip torch spec and CUDA index rather than the PyTorchUtils extension. The catalog entry has no PyTorchUtils build dependency. The bundled mvcnn code adds generic top-level names (model, utils, map, base, logger) to sys.path. The repository is about 105 MB, over the index limit, mostly from demo videos and a 28 MB OBJ file.

### Gemini 4 Argon (`google/gemini-4-argon`): needs fixes
3DeepFL provides a well-documented two-step workflow for 3D facial mesh standardization and MVCNN-based automatic landmarking. No malicious behavior or unconsented data transmission was found, and model downloads are gated behind user confirmation and verified with SHA-256 checksums.

🔴 Do not merge yet: Blocking environment issue — `AutomatedLandmarking` installs `torch` (including a custom `cu124` `--force-reinstall`) and Slicer-bundled `scipy` directly via `slicer.util.pip_install` on widget `setup()` without user confirmation, instead of using the Slicer `PyTorch` extension (`PyTorchUtils`) declared in `build_dependencies` and `EXTENSION_DEPENDS`. Also check `file(GLOB_RECURSE ...)` in `AutomatedLandmarking/CMakeLists.txt`, which passes absolute paths to `MODULE_PYTHON_RESOURCES`.
Not checked: Binary contents of FaceStandardization/Resources/reference_mesh.obj (28 MB), Demos/demo_3deepFL_single_tab.mp4 (94 MB), and Demos/demo_3deepFL_batch_tab.mp4 (22 MB) were not inspected directly.; Remote model weights hosted on bitbucket.org/cv_her_lasalle/bioface3d and shapeml.compute.dtu.dk/Deep-MVLM were not fetched or inspected, though SHA-256 checksums are pinned in the model config.json files.; UI layout files (FaceStandardization.ui and AutomatedLandmarking.ui) were not included in the readable file set.
Questions for the author: Can you switch PyTorch management to Slicer's `PyTorch` extension (`PyTorchUtils`) and add `"PyTorch"` to `build_dependencies` and `EXTENSION_DEPENDS`?; Can you update `AutomatedLandmarking/CMakeLists.txt` to pass `RELATIVE "${CMAKE_CURRENT_SOURCE_DIR}"` in `file(GLOB_RECURSE MVCNN_RESOURCE_FILES ...)` so resource subdirectories install properly?

### GPT-6.1 Terra (`openai/gpt-6.1-terra`): needs fixes
The extension has concrete risks of overwriting source meshes, retaining sensitive landmarks in a shared temporary location, and disrupting Slicer's shared Python environment. Model weights have pinned hashes, but their contents and distribution terms were not available for review. 🔴 Do not merge yet: fix these safety and environment issues and verify the source revision and third-party distribution permissions.
Not checked: The exact source commit and whether the catalog's moving main branch currently resolves to it; no network or git revision verification was available.; Build, module loading, runtime behavior, tests, automated CI results, and exact repository size could not be run or independently verified.; The large reference mesh and videos were not available to inspect; their presence in the actual source checkout and distribution package was not verified.; Downloaded checkpoint bytes, their safety and provenance, and distribution terms for third-party MVCNN code, reference mesh, BioFace3D weights, and DTU weights were not independently accessible.; Clinical validation and maintenance history were not verified.
Questions for the author: Can you provide the applicable licenses and provenance for the bundled reference mesh and MVCNN code, and for each downloadable BioFace3D and DTU model?; Can the checkpoints be converted to a safe weights-only format and loaded with weights_only=True, avoiding unrestricted pickle deserialization and the global pathlib patch?

