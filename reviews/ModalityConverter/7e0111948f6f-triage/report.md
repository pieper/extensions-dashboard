# AI review: ModalityConverter

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/ciroraggio/SlicerModalityConverter.git at commit `7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-08T08:41:53Z; cost $0.08

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | concern |
| environment | blocking | blocking | concern |
| packaging | minor | ok | ok |
| license | ok | ok | concern |
| soundness | concern | ok | minor |
| utility | minor | ok | minor |
| **overall** | needs fixes | needs fixes | needs fixes |

## What each reviewer says the extension does

- **deepseek**: SlicerModalityConverter adds two modules: ModalityConverter, which runs bundled/downloaded deep-learning image-to-image translation models (MRI→CT, CBCT→CT, CT→PET) locally or on a user-configured remote inference server, and SyntheticImageQualityAssurance, which scores synthetic images. It targets researchers doing medical image synthesis in 3D Slicer.
- **flash-lite**: SlicerModalityConverter is an open-source 3D Slicer extension for medical image-to-image (I2I) translation using deep learning models (ONNX/PyTorch) and remote inference servers.
- **haiku**: ModalityConverter is a 3D Slicer extension that runs ONNX-based medical image-to-image translation models (MRI-to-CT, CBCT-to-CT, CT-to-PET) locally or on a user-configured remote inference server. It is aimed at researchers using Slicer; a second module (SyntheticImageQualityAssurance) ships in the same extension.

## Disagreements (start here)

### D1. Remote site profiles are written into the extension installation directory
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified, other lines) [`ModalityConverter/ModalityConverter.py:530`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/ModalityConverter/ModalityConverter.py#L530): Installed extensions live in read-only locations (Program Files on Windows, the macOS application bundle, system-wide installs on Linux). Saving a site then raises PermissionError inside `onManageRemoteSites`, which has no try/except, so the user gets a traceback and loses the configuration; it also overwrites a file shipped by the extension, which is reverted on the next extension update.
  ```
          profilesPath = os.path.join(os.path.dirname(__file__), "Resources", "RemoteSites", "sites.json")
          with open(profilesPath, "w", encoding="utf-8") as profilesFile:
              json.dump(profiles, profilesFile, indent=2, ensure_ascii=False)
              profilesFile.write("\n")
  ```
  Suggestion: Persist site profiles in a user-writable location (QSettings, or `slicer.util.getUserResourceDirectory()`), keeping the packaged sites.json as a read-only default.
- **haiku** (minor, medium confidence, quote verified, other lines) [`ModalityConverter/ModalityConverter.py:530`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/ModalityConverter/ModalityConverter.py#L530): _saveRemoteSiteProfiles writes Resources/RemoteSites/sites.json inside the extension folder. On installs where that folder is read-only (for example, a system-wide Slicer install), the write raises and the exception propagates from onManageRemoteSites without a user-facing message. The file is also tracked in the repository, so user-saved host data can leak into commits.
  ```
  profilesPath = os.path.join(os.path.dirname(__file__), "Resources", "RemoteSites", "sites.json")
          with open(profilesPath, "w", encoding="utf-8") as profilesFile:
  ```
  Suggestion: Store profiles in Slicer application settings or in a per-user config directory. Wrap the write and show an error via slicer.util.errorDisplay on failure.

### D2. Sibling module installs onnxruntime-gpu at runtime and restarts Slicer
single; category environment; raised by haiku; outcome after cross-examination: **not re-checked**
- **haiku** (major, high confidence, quote verified) [`SyntheticImageQualityAssurance/SyntheticImageQualityAssuranceLib/Utils/modelLoadUtils.py:30`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/SyntheticImageQualityAssurance/SyntheticImageQualityAssuranceLib/Utils/modelLoadUtils.py#L30): SyntheticImageQualityAssurance installs onnxruntime-gpu on non-macOS platforms, and its modelLoadUtils installs onnxruntime-gpu and restarts Slicer when a GPU device is selected but not available. onnxruntime and onnxruntime-gpu provide the same module namespace, so installing one over the other can break the other module. This happens without the install being part of an explicit, scoped user action in that path.
  ```
  slicer.util.pip_install("onnxruntime-gpu")
  slicer.app.restart()
  ```
  Suggestion: Do not install packages or restart Slicer from inference code. Report the missing GPU runtime and provide an explicit, confirmed install action that uses the same onnxruntime variant as ModalityConverter.

### D3. Sibling module installs onnxruntime-gpu, conflicting with the CPU onnxruntime package
single; category environment; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified, other lines) [`SyntheticImageQualityAssurance/SyntheticImageQualityAssurance.py:149`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/SyntheticImageQualityAssurance/SyntheticImageQualityAssurance.py#L149): onnxruntime-gpu and onnxruntime both provide the `onnxruntime` module namespace; installing the GPU wheel on top of the CPU wheel (installed by the ModalityConverter module) overwrites files and can leave an inconsistent install. On machines without a matching CUDA runtime the import fails, so `checkDependencies` in both modules reports missing dependencies and the modules become unusable until the user repairs the environment by hand.
  ```
              if not sys.platform.startswith('darwin'):
                  # no need to install anything additional on macOS because onnxruntime already includes the CoreMLExecutionProvider in the standard package
                  slicer.util.pip_install("onnxruntime-gpu")
  ```
  Suggestion: Do not install onnxruntime-gpu from inside Slicer; document the GPU runtime as an optional, separately provisioned environment (as install_remote_server.sh already does for the server) or use the CPU provider only.

### D4. `--force-reinstall onnxruntime` can replace Slicer-bundled packages
single; category environment; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`ModalityConverter/ModalityConverter.py:245`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/ModalityConverter/ModalityConverter.py#L245): `--force-reinstall` reinstalls the package *and its dependencies*, so pip may upgrade or downgrade numpy (and other shared packages) inside Slicer's environment. That silently changes the runtime for Slicer core and other extensions, which the policy lists as a blocking-class environment change.
  ```
                  elif dep == "onnxruntime":
                      # Keep the CPU distribution usable by default. GPU-enabled
                      # wheels require a matching CUDA runtime on the host.
                      slicer.util.pip_install("--force-reinstall onnxruntime")
  ```
  Suggestion: Install onnxruntime without --force-reinstall (or into an isolated environment used by the worker process), and never let pip touch Slicer-bundled numpy/scipy/SimpleITK.

### D5. pip install of SimpleITK/monai can downgrade packages Slicer bundles
single; category environment; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`ModalityConverter/ModalityConverter.py:79`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/ModalityConverter/ModalityConverter.py#L79): SimpleITK is bundled with Slicer; installing it (and monai[itk], which depends on itk/SimpleITK and numpy) with pip can replace the bundled build with a different version, breaking Slicer core modules and other extensions. The policy explicitly lists exact pinning/downgrading of bundled packages such as SimpleITK and numpy as a change to request.
  ```
          self.requiredDeps = ["monai", "onnx", "onnxruntime", "torch", "nibabel", "SimpleITK", "requests_toolbelt"]
  ```
  Suggestion: Drop SimpleITK from requiredDeps (use Slicer's bundled build) and constrain monai installation so it cannot modify numpy/SimpleITK.

### D6. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: minor (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern

### D7. Rating of license
rating dispute; category license; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: ok (2 of 3)**
Ratings: deepseek ok, flash-lite ok, haiku concern

### D8. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (concern, ok, minor)**
Ratings: deepseek concern, flash-lite ok, haiku minor


## Findings all reviewers agree on

### PyTorch installed with pip into Slicer's shared Python environment
blocking; environment; raised by deepseek, flash-lite, haiku
- **deepseek** (blocking, high confidence, quote verified) [`ModalityConverter/ModalityConverter.py:241`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/ModalityConverter/ModalityConverter.py#L241): `self.requiredDeps` (line 79) contains "torch", so the loop calls `slicer.util.pip_install("torch")` into Slicer's bundled Python. The index policy requires PyTorch to be installed only through the Slicer PyTorch extension (PyTorchUtils in build_dependencies and EXTENSION_DEPENDS); here CMakeLists.txt line 13 declares `set(EXTENSION_DEPENDS "NA")`. A pip torch wheel can pull its own numpy/CUDA dependencies and change the interpreter used by Slicer and every other extension, for users who never open this module. `monai[itk]` also pulls torch and itk from PyPI.
  ```
              for dep in self.requiredDeps:
                  print(f"{PRINT_MODULE_SUFFIX} Installing {dep}...")
                  if dep == "monai":
                      slicer.util.pip_install("monai[itk]")
  ```
  Suggestion: Depend on the PyTorch extension (EXTENSION_DEPENDS/build_dependencies) and install torch via PyTorchUtils; install only the remaining pure-Python packages (onnxruntime, onnx, nibabel, requests_toolbelt) after explicit confirmation, and avoid monai[itk] pulling torch.
- **flash-lite** (blocking, high confidence, quote quote not found) [`ModalityConverter/ModalityConverter.py:241`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/ModalityConverter/ModalityConverter.py#L241): The extension installs PyTorch via `slicer.util.pip_install("torch")` in `ModalityConverter.py` (and similar in `SyntheticImageQualityAssurance.py`), rather than using Slicer's `PyTorchUtils` extension (declared in `build_dependencies` and `EXTENSION_DEPENDS`). According to Slicer Extensions Index policy, PyTorch must be installed through `PyTorchUtils` to ensure compatibility and avoid breaking Slicer's environment.
  ```
  slicer.util.pip_install("torch")
  ```
  Suggestion: Add PyTorchUtils to EXTENSION_DEPENDS / build_dependencies and use PyTorchUtils logic for PyTorch setup.
- **haiku** (major, high confidence, quote verified, other file) [`ModalityConverter/ModalityConverter.py:79`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/ModalityConverter/ModalityConverter.py#L79): onInstallRequirements iterates over requiredDeps, which includes 'torch', and calls slicer.util.pip_install(dep) for each. It also runs pip_install('--force-reinstall onnxruntime'). PyTorch is not installed through the PyTorchUtils extension, so the wheel selection and CUDA variant can conflict with Slicer and other extensions. Forced reinstall of onnxruntime can also replace a GPU build installed by the sibling module. Unpinned SimpleITK and monai[itk] can also change bundled packages. These changes affect every user of this Slicer install, including users who never open the module. The user is asked to confirm, but the scope of that confirmation is unclear.
  ```
  self.requiredDeps = ["monai", "onnx", "onnxruntime", "torch", "nibabel", "SimpleITK", "requests_toolbelt"]
  ```
  Suggestion: Remove 'torch' from pip installs and require the PyTorch extension (PyTorchUtils) as a build/runtime dependency. Avoid force-reinstalling onnxruntime, and do not reinstall packages Slicer bundles (SimpleITK, requests, numpy). Coordinate the onnxruntime variant between the two modules.


## Findings from some reviewers

### Bearer token passed to the worker process through an environment variable
minor; safety; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified, other lines) [`ModalityConverter/ModalityConverterLib/InferenceProcessManager.py:55`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/ModalityConverter/ModalityConverterLib/InferenceProcessManager.py#L55): On Linux, environment variables of a process are readable by other local users via /proc/<pid>/environ, so the remote-site bearer token can leak to other accounts on a shared workstation during a run. The token is otherwise handled well (session-only, not persisted).
  ```
          environment = qt.QProcessEnvironment.systemEnvironment()
          environment.insert("MODALITY_CONVERTER_BEARER_TOKEN", bearerToken)
          process.setProcessEnvironment(environment)
  ```
  Suggestion: Pass the token on stdin or via a 0600 temporary file instead of the environment.

### Cancelling the dependency-install dialog raises an exception from a Qt slot
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`ModalityConverter/ModalityConverter.py:229`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/ModalityConverter/ModalityConverter.py#L229): Declining the confirmation raises ValueError inside a clicked-signal handler; Slicer prints an unhandled-exception traceback to the console instead of simply doing nothing, which looks like a failure to the user. The same pattern exists in SyntheticImageQualityAssurance.py 184-188.
  ```
          if not slicer.util.confirmOkCancelDisplay(
              "The dependencies needed for the extension will be installed, the operation may take a few minutes. A Slicer restart will be necessary.",
              "Press OK to install and restart."
          ):
              raise ValueError("Missing dependencies.")
  ```
  Suggestion: Return early instead of raising when the user cancels.

### Help-dialog logo path points to a file that is not installed
minor; packaging; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`ModalityConverter/ModalityConverterLib/UI/utils.py:4`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/ModalityConverter/ModalityConverterLib/UI/utils.py#L4): The path resolves to the extension root, but the root CMakeLists.txt only uses ModalityConverter.png as EXTENSION_ICONURL and never installs it, so the help dialog shows a broken image for installed users.
  ```
  MODULE_ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
  LOGO_PATH = os.path.join(MODULE_ROOT_DIR, 'ModalityConverter.png')
  ```
  Suggestion: Ship the logo as a module resource (e.g. Resources/Icons) and reference it via `self.resourcePath`.

### Icons used by the widget are not installed by CMake
minor; packaging; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`ModalityConverter/ModalityConverter.py:336`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/ModalityConverter/ModalityConverter.py#L336): MODULE_PYTHON_RESOURCES (ModalityConverter/CMakeLists.txt 28-37) installs only ModalityConverter.png, book.png, settings.png, test-connection.png and trash.png, while the code loads download.png, play-button.png and pause.png. In an installed extension those paths do not exist, so the Run/Stop and sample-data buttons render without icons (QIcon silently returns a null icon).
  ```
          self.ui.sampleDataButton.setIcon(QIcon(os.path.join(iconDir, 'download.png')))
          self.ui.sampleDataButton.setIconSize(QSize(16, 16))
          self.ui.sampleDataButton.setLayoutDirection(Qt.LeftToRight)
          self.runIcon = QIcon(os.path.join(iconDir, 'play-button.png'))
          self.stopIcon = QIcon(os.path.join(iconDir, 'pause.png'))
  ```
  Suggestion: Add download.png, play-button.png and pause.png to MODULE_PYTHON_RESOURCES.

### Model weights downloaded and loaded without integrity verification
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`ModalityConverter/ModalityConverterLib/ModelBase.py:76`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/ModalityConverter/ModalityConverterLib/ModelBase.py#L76): The ONNX file is fetched from whatever URL metadata.json names (GitHub releases of this repo, plus a third-party repo for the deprecated unet2pix model) with no checksum, signature, size limit or timeout, then handed straight to onnxruntime. A compromised release asset or a redirected URL would be executed as a model without any detection; a stalled connection also hangs the worker indefinitely.
  ```
              response = requests.get(url, stream=True)
              response.raise_for_status()
  
              with open(self.modelPath, "wb") as modelFile:
                  for chunk in response.iter_content(chunk_size=1024 * 1024): # Download in chunks of 8KB
  ```
  Suggestion: Record a SHA-256 per model in metadata.json and verify it after download; add a timeout and a maximum size.
- **haiku** (minor, high confidence, quote verified) [`ModalityConverter/ModalityConverterLib/ModelBase.py:79`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/ModalityConverter/ModalityConverterLib/ModelBase.py#L79): loadModel opens the final model path for writing and streams chunks. If the connection drops, the partial file stays. On the next run, the lookup accepts any file whose name starts with the model key, so the truncated ONNX file is loaded and fails with an unclear error. The downloaded weights are also not verified against any digest, so a compromised release asset would be executed by the model loader without detection.
  ```
  with open(self.modelPath, "wb") as modelFile:
                  for chunk in response.iter_content(chunk_size=1024 * 1024): # Download in chunks of 8KB
  ```
  Suggestion: Download to a temporary file and rename on success. Verify a pinned SHA-256 from metadata.json. Set a request timeout. Remove partial files on failure. Fix the 'chunks of 8KB' comment, which does not match the 1 MiB chunk size.

### No automated tests are registered
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`ModalityConverter/Testing/Python/CMakeLists.txt:2`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/ModalityConverter/Testing/Python/CMakeLists.txt#L2): Both modules build with WITH_GENERIC_TESTS but the only test registration is commented out, so CI cannot catch regressions in the model registry, metadata parsing or the worker protocol.
  ```
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Add a lightweight test that instantiates the logic, parses metadata.json and runs the worker on a tiny synthetic volume with a stub model.

### No clinical-use disclaimer in-app; automated tests disabled
minor; utility; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`ModalityConverter/ModalityConverterLib/UI/utils.py:13`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/ModalityConverter/ModalityConverterLib/UI/utils.py#L13): HELP_TEXT describes the tool as providing synthetic images, but it does not state that outputs are research-only and not for diagnosis or treatment planning. The README has such a disclaimer, but users of the Slicer GUI may not read it. The test registrations are commented out in ModalityConverter/Testing/Python/CMakeLists.txt, so there is no automated coverage for the logic.
  ```
  SlicerModalityConverter is an open-source 3D Slicer extension designed for medical image-to-image (I2I) translation.
  ```
  Suggestion: Add a research-use and not-for-clinical-decision disclaimer to HELP_TEXT and the model descriptions. Enable at least a smoke test (for example, the sample-data run or the worker on a synthetic volume).

### Remote plain-HTTP mode transmits bearer token and medical volumes in cleartext when bound to a network interface
minor; safety; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`start_remote_server.sh:62`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/start_remote_server.sh#L62): The remote server accepts plain HTTP, and the client sends the bearer token and full input volumes in the HTTP request. With BIND_HOST set to a non-loopback address, any on-path observer can read the token and patient data, and reuse the token to run jobs. The script warns the user, but the default is HTTP when USE_HTTPS is not set. This is an explicit opt-in by the operator, so the risk is limited to misconfigured deployments.
  ```
  elif [[ "$USE_HTTPS" != "1" ]]; then
    echo "Plain HTTP is enabled. Restrict port ${PORT} to trusted clients with the server firewall/VPN."
  ```
  Suggestion: Make HTTPS the default when binding to a non-loopback address. Refuse non-loopback HTTP unless an explicit insecure flag is given. Note the cleartext risk in the README and in the client UI.

### Remote server never cleans up job directories or job records
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`ModalityConverter/ModalityConverterLib/remote_server.py:195`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/ModalityConverter/ModalityConverterLib/remote_server.py#L195): Each inference creates a tempfile.mkdtemp directory (input, output, previews) and a JOBS entry that are never removed, so a long-running server accumulates uploaded medical volumes and results on disk indefinitely; JOBS also grows without bound in memory.
  ```
          with LOCK: JOBS[job_id] = {"directory": directory, "process": process, "progress": 0,
                                      "message": "Queued", "finished": False, "error": "", "log_tail": []}
          threading.Thread(target=_watch, args=(job_id,), daemon=True).start()
  ```
  Suggestion: Delete the job directory and JOBS entry after the result is downloaded, or expire jobs after a timeout.

### Remote server never removes job directories; disk use grows without bound
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`ModalityConverter/ModalityConverterLib/remote_server.py:172`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/ModalityConverter/ModalityConverterLib/remote_server.py#L172): Each inference upload creates a temp directory holding the input (up to 2 GiB) and output, and the JOBS dictionary keeps the directory path. Nothing deletes these directories after a result is fetched or after a timeout, so a server that runs for a long time will fill its disk.
  ```
  directory = tempfile.mkdtemp(prefix="modality-converter-")
      input_path, output_path = os.path.join(directory, "input.npy"), os.path.join(directory, "output.npy")
  ```
  Suggestion: Add a job-retention policy: delete the job directory and JOBS entry after the result or previews are downloaded, or after a TTL. Do the same for failed jobs.

### Research-only RAIL-M model terms are not surfaced to users in the extension
minor; license; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`MODEL_LICENSE:38`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/MODEL_LICENSE#L38): The models are downloaded from third-party release URLs and governed by MODEL_LICENSE (RAIL-M, 'academic or research purposes only', with Attachment A use restrictions). Section 4(a) requires those restrictions to be passed to downstream users. The in-app help and the metadata descriptions do not show the license or the restriction. Distribution is permitted, so this is a disclosure gap rather than a blocking defect. The licenses of the external model hosts (WuLab GitHub release, AndreaMoschetto repository) were not verified.
  ```
  (l) “Permitted Purpose” means for academic or research purposes only.
  ```
  Suggestion: Show the research-only notice and link to MODEL_LICENSE in the model description and help text. Confirm the upstream model licenses for CT2PET and Unet2Pix (the latter is deprecated).

### Resource label formatting can raise TypeError when the server omits CPU data
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`ModalityConverter/ModalityConverter.py:751`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/ModalityConverter/ModalityConverter.py#L751): If `active_jobs` is non-zero but `worker_cpu_percent` is absent (older/other server build), `cpu` is None and `"{:.0f}".format(None)` raises TypeError inside the 2-second resource timer callback, which is not caught and can spam the console or abort the timer callback.
  ```
              activeJobs = data.get("active_jobs", 0)
              cpu = data.get("worker_cpu_percent") if activeJobs else data.get("cpu_percent")
              cpuLabel = ("Remote inference CPU: {:.0f}% ({} job{})".format(
  ```
  Suggestion: Guard the formatting with `cpu is not None` before building the label.

### Model weights are research-only; users must be told
info; license; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`README.md:58`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/README.md#L58): The code is Apache-2.0 but the downloaded model weights carry non-commercial/research-only terms (MODEL_LICENSE, AI Pubs RAIL-M). This does not block distribution of the extension, but users must not treat the synthetic outputs as clinical products; the README and the per-model descriptions state this, which is adequate.
  ```
  ⚠️ Check the [LICENSE](LICENSE) file for the code and [MODEL_LICENSE](MODEL_LICENSE) for the models before using or distributing them. The models included in this repository are licensed **for research purposes only**.
  ```
  Suggestion: Also surface the research-only notice in the module UI (e.g. next to the Run button) so it is visible without opening the README.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Functionally ambitious and mostly well-structured (subprocess inference, token-authenticated optional remote server bound to loopback by default, no telemetry). However the dependency installer writes PyTorch, ONNX Runtime and SimpleITK into Slicer's shared Python environment with pip, including a `--force-reinstall onnxruntime` and an `onnxruntime-gpu` install from the sibling module, which the index policy explicitly forbids and which can break Slicer and other extensions for users who never open the module. Smaller issues: model weights downloaded without integrity checks, remote-site profiles written into the read-only extension install directory, icons/logo referenced but not installed by CMake, and no automated tests. Licensing (Apache-2.0 code, research-only model terms) is documented.
Not checked: Contents of LICENSE and MODEL_LICENSE (only file sizes and the README description were available); I did not verify the exact license texts or whether the third-party model URLs (WuLabMDA/Synthetic-PET-from-CT, AndreaMoschetto/medical-I2I-benchmark) permit redistribution.; The exact revision 7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826 was not resolved; the catalog entry pins scm_revision "main", so the reviewed source is the snapshot provided, not a verified commit.; Remaining unread files: ModalityConverterLib/UI/RemoteConnectionWidget.py, ModelsImpl/FedSynthCBCTPix2PixModel.py, ModelsImpl/Unet2PixT1T2Model.py, Utils/customTransformsUtils.py, SyntheticImageQualityAssuranceLib/* (ModelBase, MAESlicesCTQAModel, UI/utils, HelpDialog, Utils/*), Resources/UI/*.ui, R; Binary assets (ModalityConverter.png, assets/*.png, assets/*.mp4, ~16 MB of screenshots and videos committed to the repository) could not be inspected; they are documentation media but are large binaries stored in the source tree.; No build, install or runtime test was performed; the CMake install completeness and the missing-icon finding are based on reading CMakeLists.txt and the Python sources only.; Whether the extension actually builds on the three platforms and whether the model download URLs are reachable could not be verified (no network access).
Questions for the author: Can you install PyTorch through the Slicer PyTorch extension (PyTorchUtils) and declare it in EXTENSION_DEPENDS/build_dependencies instead of `slicer.util.pip_install("torch")`?; Why is `--force-reinstall onnxruntime` needed, and can the ONNX runtime be kept out of Slicer's shared environment (e.g. in the worker's own environment)?; Can the SyntheticImageQualityAssurance module avoid installing onnxruntime-gpu into Slicer's environment, given it conflicts with the CPU onnxruntime package used by ModalityConverter?; Can remote-site profiles be stored in a user-writable location instead of `ModalityConverter/Resources/RemoteSites/sites.json` inside the installed extension?; Can model downloads be verified with a SHA-256 checksum recorded in metadata.json?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): needs fixes
The ModalityConverter extension provides advanced deep learning image-to-image translation and quality assurance for 3D Slicer. However, it violates Slicer packaging policy regarding PyTorch installation by invoking `slicer.util.pip_install("torch")` directly instead of depending on `PyTorchUtils`.
Not checked: Execution of inference worker code against untrusted remote servers or external model downloads.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
The code is mostly careful: npy I/O uses allow_pickle=False, the remote server uses hmac token checks and binds to loopback by default, and dependency installs require user confirmation. Main concerns are environment-level: the module pip-installs torch and force-reinstalls onnxruntime into Slicer's shared Python, and the sibling module installs onnxruntime-gpu. Model weights are downloaded at runtime without checksum verification or partial-download cleanup. The model license is RAIL-M, research-only, with use restrictions that must be passed on to users. I did not inspect the model files, the remote model hosts, or the CI state, so the review is partial. Overall: needs fixes.
Not checked: The external model weights (GitHub release assets and the WuLab and AndreaMoschetto hosts) were not downloaded or inspected, and their hashes and licenses were not verified.; The SyntheticImageQualityAssurance UI module and its MAESlicesCTQAModel were only partly read (lines 170-230 of the main file, and modelLoadUtils); the rest of that module was not reviewed.; RemoteSitesDialog.py, RemoteConnectionWidget.py, customTransformsUtils.py, the model implementations (FedSynthCBCTPix2Pix, Unet2PixT1T2, CT2PETMori is partly read) and the .ui files were not fully read.; The remote commit at scm_url main was not resolved, so the reviewed source is taken from the catalog's provided file contents, not a verified revision. CI results and build/load results were not available.; Binary assets (mp4 videos, large PNGs) were not inspected. The README was not fully read, beyond the disclaimer lines seen through search.; The Slicer runtime behavior (dependency conflicts, module loading) was not tested; nothing was executed.

