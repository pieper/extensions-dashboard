# AI review: ModalityConverter

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/ciroraggio/SlicerModalityConverter.git at commit `7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2027-01-02T02:07:47Z; cost $0.17

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | ok | concern |
| environment | concern | ok | blocking |
| packaging | minor | ok | ok |
| license | ok | ok | concern |
| soundness | concern | ok | minor |
| utility | ok | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: A 3D Slicer extension (two modules: ModalityConverter and Synthetic Image Quality Assurance) that runs bundled pre-trained deep-learning ONNX models to translate medical images between modalities (MRI→CT, CBCT→CT, CT→PET, T1→T2) and to predict per-slice conversion error; it supports local inference in a separate PythonSlicer process or on a user-configured remote inference server.
- **flash-lite**: SlicerModalityConverter is a 3D Slicer extension for medical image-to-image (I2I) translation (such as MRI-to-CT, CBCT-to-CT, and CT-to-PET) using deep learning models (ONNX Runtime, MONAI, PyTorch), with support for local execution, GPU acceleration, and optional secure remote server inference.
- **haiku**: ModalityConverter is a 3D Slicer module for medical image-to-image translation (MRI-to-CT, CBCT-to-CT, CT-to-PET) using downloaded ONNX models, run locally or on a user-configured remote inference server. A second module, SyntheticImageQualityAssurance, is bundled in the same repository, and it is aimed at researchers working with synthetic medical images.

## Automatic checks (no AI; no vote removes these)

- **note**: Code files no reviewer read (6 of 36 code files), [`ModalityConverter/ModalityConverterLib/ModelsImpl/FedSynthBrainFuModel.py`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/ModalityConverter/ModalityConverterLib/ModelsImpl/FedSynthBrainFuModel.py): `ModalityConverter/ModalityConverterLib/ModelsImpl/FedSynthBrainFuModel.py, ModalityConverter/ModalityConverterLib/ModelsImpl/FedSynthBrainLiModel.py, ModalityCo`

## Found only when comments and documentation were hidden

A reviewer that saw the code without comments, docstrings or documentation raised these; the others did not. Prose that contradicts the code is a warning sign.

- **haiku-code** (major, high confidence, quote verified) [`SyntheticImageQualityAssurance/SyntheticImageQualityAssuranceLib/Utils/modelLoadUtils.py:29`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/SyntheticImageQualityAssurance/SyntheticImageQualityAssuranceLib/Utils/modelLoadUtils.py#L29): Selecting a GPU device in a model run can trigger a large package install that replaces onnxruntime and forces a restart. The user is only shown an error, not asked to confirm. onnxruntime-gpu also conflicts with the CPU onnxruntime package that ModalityConverter installs.
  ```
  slicer.util.errorDisplay("A GPU device is selected, but ONNX Runtime is not built with GPU support. Installation of ONNX Runtime GPU is required. Slicer will restart after installation.")
              slicer.util.pip_install("onnxruntime-gpu")
              slicer.app.restart()
  ```
  Suggestion: Ask the user before installing, install through an explicit settings action, and do not restart automatically.
- **haiku-code** (major, medium confidence, quote partly verified) [`SyntheticImageQualityAssurance/SyntheticImageQualityAssurance.py:149`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/SyntheticImageQualityAssurance/SyntheticImageQualityAssurance.py#L149): The dependency installer installs onnxruntime-gpu on Linux and Windows even on CPU-only machines, then restarts Slicer. The package set therefore differs from what ModalityConverter installs for the same environment.
  ```
  if not sys.platform.startswith('darwin'):
  
                  slicer.util.pip_install("onnxruntime-gpu")
  ```
  Suggestion: Install the GPU runtime only when CUDA is present and the user has opted in, and keep the package set consistent across the two modules.

## Disagreements (start here)

### D1. Installs PyTorch and other core packages from PyPI into Slicer's shared environment instead of via the PyTorch extension
partial; category environment; raised by deepseek, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`ModalityConverter/ModalityConverter.py:241`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/ModalityConverter/ModalityConverter.py#L241): Clicking "Install dependencies" runs slicer.util.pip_install for a fixed list that includes torch, monai[itk], onnx, onnxruntime, nibabel, SimpleITK and requests_toolbelt, with no versions pinned and without PyTorchUtils. This modifies the shared Slicer Python environment for every user of that Slicer install (torch is a large download; monai and onnxruntime can pull/downgrade numpy and other libraries Slicer bundles), matching the policy's explicit prohibition on pip-installing torch outside the PyTorch extension and on unpinned installs of bundled packages. A confirmation dialog is shown, so the user does consent to the install as a whole, but the resulting environment changes affect other extensions and scenes too.
  ```
              for dep in self.requiredDeps:
                  print(f"{PRINT_MODULE_SUFFIX} Installing {dep}...")
                  if dep == "monai":
                      slicer.util.pip_install("monai[itk]")
                  elif dep == "onnxruntime":
  ```
  Suggestion: Declare PyTorchUtils in build_dependencies/EXTENSION_DEPENDS and install torch through it, pin or at least constrain the remaining packages, and document that GPU ONNX Runtime needs a matching runtime (the SQA module still pip-installs onnxruntime-gpu at runtime, SyntheticImageQualityAssurance.py:202).
- **haiku** (blocking, high confidence, quote verified) [`ModalityConverter/ModalityConverter.py:79`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/ModalityConverter/ModalityConverter.py#L79): Clicking 'Install dependencies' runs slicer.util.pip_install('torch') (line 250) plus 'monai[itk]' (line 244), which pulls in its own dependencies. This can replace Slicer's bundled SimpleITK, and it installs a generic torch wheel rather than the PyTorch extension build. Other Slicer extensions and modules are affected, including users who never open this module. The admission policy requires changes for this pattern.
  ```
  self.requiredDeps = ["monai", "onnx", "onnxruntime", "torch", "nibabel", "SimpleITK", "requests_toolbelt"]
  ```
  Suggestion: Depend on the PyTorch extension (PyTorchUtils) through build_dependencies and EXTENSION_DEPENDS, and use PyTorchUtils to install torch. Remove 'torch', 'SimpleITK', and the forced onnxruntime reinstall from the generic loop, or pin them to what Slicer already bundles.
- haiku on re-check: **rating concern**: ModalityConverter/ModalityConverter.py:79 sets requiredDeps to include "monai", "onnxruntime", "torch", "SimpleITK" and others. Lines 243-250 run slicer.util.pip_install("monai[itk]") for monai, slicer.util.pip_install("--force-reinstall onnxruntime") for onnxruntime, and slicer.util.pip_install(dep) for every other entry, including torch. Nothing is pinned, and the PyTorch extension is not used. CMakeLists.txt:13 sets EXTENSION_DEPENDS to "NA", and a search for PyTorchUtils finds nothing. The behavior is real and the admission policy requires changes for it, so I rate it major. It is not blocking because a confirmation dialog is shown (lines 229-233) and the install is user-initiated, not at import. Haiku's 'blocking' overstates this. The claim that SimpleITK is replaced is plausible but not shown by the code.
- flash-lite on re-check: **rating blocking**: ModalityConverter/ModalityConverter.py:79,241-250 installs torch, monai[itk], onnxruntime, etc. via pip_install without PyTorchUtils, which violates Slicer extension policies.
- deepseek on re-check: **real: yes, major**: ModalityConverter/ModalityConverter.py:79 `self.requiredDeps = ["monai", "onnx", "onnxruntime", "torch", "nibabel", "SimpleITK", "requests_toolbelt"]` and lines 240-250 loop `slicer.util.pip_install(dep)` with no version pins, `monai[itk]` for monai, and no PyTorchUtils/PyTorch extension involvement. A confirmOkCancelDisplay at lines 229-233 exists, but the policy explicitly requires changes for torch installed other than through the PyTorch extension and for unpinned installs of packages Slicer bundles (SimpleITK, numpy via monai/onnxruntime). This affects the shared Slicer environment for all users of that install, so it is a real environment defect; I rate it major rather than blocking because it is user-initiated, behind a confirmation dialog, and not a safety/harm path.

### D2. Force-reinstalls onnxruntime and installs onnxruntime-gpu in the SQA module
single; category environment; raised by haiku; outcome after cross-examination: **real, major (3 of 3)**
- **haiku** (major, high confidence, quote verified) [`ModalityConverter/ModalityConverter.py:245`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/ModalityConverter/ModalityConverter.py#L245): The forced reinstall replaces any existing onnxruntime build in Slicer's environment. The second module also installs onnxruntime-gpu (SyntheticImageQualityAssurance.py line 202; search hit at SyntheticImageQualityAssuranceLib/Utils/modelLoadUtils.py:30). Two ONNX Runtime packages can end up installed and conflict, and other extensions that use onnxruntime can break.
  ```
  elif dep == "onnxruntime":
                        # Keep the CPU distribution usable by default. GPU-enabled
                        # wheels require a matching CUDA runtime on the host.
                        slicer.util.pip_install("--force-reinstall onnxruntime")
  ```
  Suggestion: Avoid forced reinstalls in the shared environment. Check for an existing compatible onnxruntime and report conflicts instead. Use one shared install routine for both modules.
- haiku on re-check: **rating concern**: ModalityConverter/ModalityConverter.py:245-248 calls slicer.util.pip_install("--force-reinstall onnxruntime") for the onnxruntime entry, with the comment about keeping the CPU distribution. The SQA module installs a different ONNX Runtime build: SyntheticImageQualityAssurance/SyntheticImageQualityAssurance.py:202 has slicer.util.pip_install("onnxruntime-gpu"), and SyntheticImageQualityAssuranceLib/Utils/modelLoadUtils.py:30 has the same call. Both wheels provide the onnxruntime module in the shared environment, so the two can conflict and break other users of onnxruntime. The real risk is a shared-environment conflict, which is a concern under environment, not a safety issue.
- flash-lite on re-check: **rating minor**: ModalityConverter/ModalityConverter.py:248 forces reinstall of onnxruntime, but no onnxruntime-gpu is installed here (found in another module).
- deepseek on re-check: **real: yes, major**: ModalityConverter/ModalityConverter.py:245-248 `elif dep == "onnxruntime":` ... `slicer.util.pip_install("--force-reinstall onnxruntime")` force-reinstalls the CPU wheel; SyntheticImageQualityAssurance/SyntheticImageQualityAssurance.py:200-202 additionally runs `slicer.util.pip_install("onnxruntime-gpu")` on non-macOS, and SyntheticImageQualityAssurance/SyntheticImageQualityAssuranceLib/Utils/modelLoadUtils.py:29-31 does `slicer.util.pip_install("onnxruntime-gpu")` at inference time with only an errorDisplay (no confirmation) followed by `slicer.app.restart()`. Installing both onnxruntime and onnxruntime-gpu into one environment can conflict and break other extensions that use onnxruntime, so the finding is real; major.

### D3. Model binaries are downloaded over the network with no integrity verification and then executed
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, medium confidence, quote verified) [`ModalityConverter/ModalityConverterLib/ModelBase.py:76`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/ModalityConverter/ModalityConverterLib/ModelBase.py#L76): When a model file is absent, BaseModel.downloads it with requests.get from the URL in metadata.json and passes the file straight to onnxruntime.InferenceSession (or torch in custom models). There is no checksum/signature check, no pinning of a release digest, and the client offers no way for the user to confirm a hash. The metadata contains third-party URLs not controlled by this repository (github.com/AndreaMoschetto/... and github.com/WuLabMDA/...), so a compromised or re-uploaded release asset, or a change to those accounts, results in attacker-controlled ONNX graphs being loaded into the user's Slicer session (ONNX Runtime parses arbitrary model graphs) without any verification step. This is a concrete supply-chain path to code/data compromise in ordinary use (first run of any new model, and every run for a new user).
  ```
              response = requests.get(url, stream=True)
              response.raise_for_status()
  
              with open(self.modelPath, "wb") as modelFile:
                  for chunk in response.iter_content(chunk_size=1024 * 1024): # Download in chunks of 8KB
  ```
  Suggestion: Record a SHA-256 per model in metadata.json, verify it after download and delete the file on mismatch, download to a temporary file and rename only after verification, and prefer assets hosted under the maintainers' own release that pin a commit.
- **haiku** (major, medium confidence, quote verified) [`ModalityConverter/ModalityConverterLib/ModelBase.py:76`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/ModalityConverter/ModalityConverterLib/ModelBase.py#L76): Models are fetched from GitHub URLs in metadata.json and saved to the user cache with no hash check. A compromised release or MITM on a non-pinned path would install arbitrary ONNX content, which is then run by onnxruntime with the user's privileges. ONNX is a data format, so the direct code-execution risk is limited, but integrity is not verified. The request also has no timeout.
  ```
  response = requests.get(url, stream=True)
              response.raise_for_status()
  
              with open(self.modelPath, "wb") as modelFile:
  ```
  Suggestion: Add a pinned SHA-256 per model in metadata.json and verify before use. Add a timeout and write to a temp file, renaming only after the hash matches.
- haiku on re-check: **rating concern**: ModalityConverter/ModalityConverterLib/ModelBase.py:76-81 does response = requests.get(url, stream=True) with no timeout and no checksum, then writes the body to self.modelPath. Line 84 loads it with self._loadModelFromPath. URLs come from ModalityConverter/Resources/Models/metadata.json:31 and :39, which point to github.com/AndreaMoschetto/... and github.com/WuLabMDA/..., not to this repository. ONNX is a data format, so the direct execution risk is limited (custom loaders may use torch.load, which I did not verify). The missing integrity check is a real supply-chain gap, so I rate it major, not blocking, and it supports a safety concern. Deepseek's 'attacker-controlled graphs run with user privileges' overstates what ONNX loading does.
- flash-lite on re-check: **rating concern**: ModalityConverter/ModalityConverterLib/ModelBase.py:76-81 downloads model files from URLs in metadata without integrity/hash check.
- deepseek on re-check: **real: yes, major**: ModalityConverter/ModalityConverterLib/ModelBase.py:76-81 `response = requests.get(url, stream=True)` / `response.raise_for_status()` / `with open(self.modelPath, "wb") as modelFile:` with no checksum, signature, or timeout, and the URL comes from metadata.json (e.g. ModalityConverter/Resources/Models/metadata.json:31 `https://github.com/AndreaMoschetto/medical-I2I-benchmark/raw/refs/heads/main/models/onnx/Unet2PixT1T2.onnx` and line 39 `https://github.com/WuLabMDA/Synthetic-PET-from-CT/releases/download/v0.1.0/ct2pet_mori.onnx`), then the file is passed to onnxruntime/torch. Integrity is unverified and one URL tracks a moving branch. ONNX is a data format so direct code execution is limited, but the download-and-execute-without-verification path is a real supply-chain gap; major, not blocking.

### D4. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, concern, concern)**
Ratings: deepseek concern, flash-lite ok, haiku concern
- haiku on re-check: **rating concern**: Inspected ModalityConverter/ModalityConverter.py:226-256 and ModelBase.py:40-93. The unverified third-party model downloads (D3) are a real major safety finding, so a safety concern is supported. I found no telemetry, exfiltration or concealed behavior in what I read. I did not review the remote-server scripts (install_remote_server.sh, start_remote_server.sh) or the full 1270-line module, so a 'concern' rating is supported but not a full audit.
- flash-lite on re-check: **rating concern**: Safety criterion affected by unverified model downloads over HTTP/HTTPS and direct model loading.
- deepseek on re-check: **rating concern**: Based on D3 (unverified model downloads from third-party GitHub URLs loaded into onnxruntime, ModalityConverterLib/ModelBase.py:76-84) the safety criterion is not clean, but I found no data exfiltration, credential access, or bundled binaries in the files I read (ModalityConverter.py, ModelBase.py, metadata.json, SyntheticImageQualityAssurance.py, modelLoadUtils.py). I did not inspect remote_server.py / remote_client_worker.py / install_remote_server.sh, so network-server behavior is unassessed; hence concern rather than ok or blocking.

### D5. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, blocking, concern)**
Ratings: deepseek concern, flash-lite ok, haiku blocking
- haiku on re-check: **rating concern**: The environment findings (D1 torch and unpinned packages outside PyTorchUtils, D2 forced onnxruntime reinstall plus onnxruntime-gpu conflict) are real and rate as major. Major supports concern. Blocking is not supported: installation is user-initiated behind a confirmation dialog (ModalityConverter.py:229-233), not at import or startup, and I found no pin or downgrade of a Slicer-bundled package. Haiku's 'blocking' is too strong. Flash-lite's 'ok' ignores the PyTorch and onnxruntime issues the admission policy names.
- flash-lite on re-check: **rating blocking**: Environment criterion affected by pip installing torch and other core packages directly from PyPI.
- deepseek on re-check: **rating concern**: D1 and D2 are both real: unpinned pip installs of torch/monai/onnxruntime/SimpleITK into Slicer's shared Python (ModalityConverter.py:79, 240-250), forced onnxruntime reinstall (line 248), and onnxruntime-gpu installed both from the SQA widget (SyntheticImageQualityAssurance.py:202) and at inference time without confirmation (modelLoadUtils.py:30). These are the exact patterns the policy asks to change, so environment is a concern; I do not rate it blocking because the installs are user-initiated behind a dialog and no import-time/startup installation was found.

### D6. Rating of license
rating dispute; category license; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: ok (minor, ok)**
Ratings: deepseek ok, flash-lite ok, haiku concern
- haiku on re-check: **rating minor**: LICENSE is Apache-2.0 (lines 1-3). MODEL_LICENSE is the AI Pubs RAIL-M license, which is use-restricted but does not prohibit distribution. README.md:58 states the models are 'licensed for research purposes only' and are not for commercial or clinical use. Nothing in the repo prohibits distribution of the extension. The models are fetched from URLs in metadata.json (lines 3-39) rather than bundled, and the third-party models at lines 31 and 39 carry their own licenses, which I did not check. I rate this minor: research-only terms must be noted for users, and that note is present.
- flash-lite on re-check: **rating ok**: License terms allow distribution.
- deepseek on re-check: **rating unknown**: I did not read LICENSE or MODEL_LICENSE (root) or the model provenance terms in this pass, so I cannot confirm whether distribution permission and model-weight terms are adequate. The metadata descriptions do contain research-only disclaimers (ModalityConverter/Resources/Models/metadata.json:41 'This model is intended for research purposes only.'), but that is not a license assessment. Reporting unknown rather than inventing a finding.

### D7. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: minor (minor, concern, minor)**
Ratings: deepseek concern, flash-lite ok, haiku minor
- haiku on re-check: **rating minor**: ModelBase.py:76-81 has no timeout on requests.get, and the file is written directly to self.modelPath. If iter_content fails partway, a truncated file stays on disk. On the next load, ModelBase.py:49-53 accepts any existing file with the model key prefix, so the truncated model is reused without a re-download or an error. This is a real robustness bug, but it is ordinary and recoverable (the user can delete the cache), so it is minor. The rest of the soundness concern is the onnxruntime install flow, which is minor too.
- flash-lite on re-check: **rating concern**: Soundness affected by dependency installation pattern and model download handling without checksums.
- deepseek on re-check: **rating minor**: Ordinary robustness issues are visible: no timeout on the model download (ModalityConverterLib/ModelBase.py:76), a comment that contradicts the code (`chunk_size=1024 * 1024` with '# Download in chunks of 8KB', line 80), and a package install plus `slicer.app.restart()` triggered from inside inference (SyntheticImageQualityAssuranceLib/Utils/modelLoadUtils.py:29-31). The module otherwise follows ScriptedLoadableModule structure with a parameter node and a separate inference process (InferenceProcessManager). I only read part of ModalityConverter.py (lines 1-330) and SyntheticImageQualityAssurance.py (1-240), so this is a partial assessment; minor.


## Findings from some reviewers

### Medical images leave the computer when a remote site is connected, without a per-run explicit notice of what is sent
minor; safety; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`ModalityConverter/ModalityConverterLib/remote_client_worker.py:62`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/ModalityConverter/ModalityConverterLib/remote_client_worker.py#L62): Once a user adds a site and clicks Connect, every subsequent Run uploads the input volume (and mask, and derived arrays) as .npy to that URL using the bearer token. This is the module's advertised feature and requires explicit configuration, and README warns to use HTTP only on trusted networks, but the Run button does not restate that patient data will be sent off-machine, and the destination is silently reused across sessions (site profile is persisted).
  ```
          report(0, "Uploading volume to remote site")
          try:
              response = requests.post(url, headers=headers, data=monitor, timeout=None, verify=verify)
  ```
  Suggestion: Add a confirmation prompt or persistent banner naming the destination when a remote site is active, and mention in the module help that volumes are transmitted.

### Model classes call Slicer GUI/scene APIs inside the headless inference worker via a stub
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`ModalityConverter/ModalityConverterLib/inference_worker.py:57`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/ModalityConverter/ModalityConverterLib/inference_worker.py#L57): The worker replaces sys.modules['slicer'] with a minimal fake whose util.setSliceViewerLayers/resetSliceViews are no-ops, yet the model code still calls them plus slicer.app.processEvents() and slicer.mrmlScene.AddNewNodeByClass on every run (e.g. CT2PETMoriModel, FedSynthBrainBaseModel, FedSynthCBCTPix2PixModel). It works only because the stubs swallow the calls; any added model code touching a real Slicer API will fail at runtime, and the preprocessed volumes are read back from the fake scene by name ('PreprocessedInputVolume') in the local path.
  ```
      util.setSliceViewerLayers = lambda **kwargs: None
      util.resetSliceViews = lambda: None
      util.getNode = lambda name: fake.mrmlScene.nodes[name]
      util.errorDisplay = lambda message: (_ for _ in ()).throw(RuntimeError(message))
  ```
  Suggestion: Move the view/scene interactions out of model classes into the widget, and make the worker compat layer raise on unexpected attributes instead of silently no-op'ing.

### Models are research-only (RAIL-M) and one model's license is unverified
minor; license; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`MODEL_LICENSE:38`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/MODEL_LICENSE#L38): The extension downloads models under RAIL-M, which restricts use to research and academic purposes. The Unet2Pix model in metadata.json (line 31) comes from a third-party repo with no stated license. Users of the extension need to know these limits before any clinical or commercial use. Distribution through runtime download is allowed, but the terms must pass to recipients.
  ```
  (l) “Permitted Purpose” means for academic or research purposes only.
  ```
  Suggestion: Show the model license in the model description and in the Help dialog. Confirm the upstream license for the Unet2Pix weights.

### Plain-HTTP remote mode transmits medical volumes and bearer token in cleartext
minor; safety; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`ModalityConverter/ModalityConverter.py:588`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/ModalityConverter/ModalityConverter.py#L588): Users may pick HTTP, and then the bearer token and patient image volumes cross the network unencrypted. The user opts in and the start script warns about this (start_remote_server.sh line 63), but the client UI does not warn about it.
  ```
  scheme = site.get("scheme", "http").lower()
                if scheme not in ("http", "https"):
                    raise ValueError("Choose HTTP or HTTPS")
  ```
  Suggestion: Show a warning when HTTP is selected for a non-loopback host, and recommend HTTPS in the UI.

### Remote site profiles are written into the extension's installation directory
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified, other lines) [`ModalityConverter/ModalityConverter.py:530`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/ModalityConverter/ModalityConverter.py#L530): onManageRemoteSites persists profiles by writing JSON into <module>/Resources/RemoteSites/sites.json, i.e. inside the installed extension (often under the read-only Slicer extension path on macOS/Linux or system installs), and the write is not wrapped in error handling, so on a read-only install saving sites raises an unhandled exception and no profile can be kept. Site entries also silently probe /api/v1/resources on a timer.
  ```
          profilesPath = os.path.join(os.path.dirname(__file__), "Resources", "RemoteSites", "sites.json")
          with open(profilesPath, "w", encoding="utf-8") as profilesFile:
              json.dump(profiles, profilesFile, indent=2, ensure_ascii=False)
              profilesFile.write("\n")
  ```
  Suggestion: Store profiles with slicer.util.settingsValue/QSettings (the legacy migration code already reads QSettings) or under os.path.join(os.path.expanduser('~'), '.SlicerModalityConverter').
- **haiku** (minor, medium confidence, quote verified, other lines) [`ModalityConverter/ModalityConverter.py:530`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/ModalityConverter/ModalityConverter.py#L530): Writing into the module's own install directory fails for read-only installs (for example Program Files on Windows or a shared install). The error is not handled, so saving site profiles fails in the UI.
  ```
  profilesPath = os.path.join(os.path.dirname(__file__), "Resources", "RemoteSites", "sites.json")
          with open(profilesPath, "w", encoding="utf-8") as profilesFile:
  ```
  Suggestion: Store profiles in QSettings or a user config directory such as slicer.app.userSettingsPath, and keep the packaged sites.json read-only.

### SQA module imports code from the sibling ModalityConverter module
minor; packaging; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`SyntheticImageQualityAssurance/SyntheticImageQualityAssuranceLib/Utils/modelLoadUtils.py:1`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/SyntheticImageQualityAssurance/SyntheticImageQualityAssuranceLib/Utils/modelLoadUtils.py#L1): SyntheticImageQualityAssuranceLib/Utils/modelLoadUtils.py imports PRINT_MODULE_SUFFIX from ModalityConverterLib, so the two module packages are coupled; nothing in CMake or EXTENSION_DEPENDS records that dependency. It works because both modules are installed by this extension, but a per-module packaging change or the PyTorch-extension-style dependency ordering could break SQA loading.
  ```
  import os
  import slicer
  from ModalityConverterLib.UI.utils import PRINT_MODULE_SUFFIX
  ```
  Suggestion: Define PRINT_MODULE_SUFFIX in the SQA library (as the SQA UI/utils does) instead of importing it from the other module's package.

### Synthetic Image Quality Assurance runs inference synchronously on the GUI thread
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified, other lines) [`SyntheticImageQualityAssurance/SyntheticImageQualityAssurance.py:195`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/SyntheticImageQualityAssurance/SyntheticImageQualityAssurance.py#L195): Unlike ModalityConverter, the SQA module calls self.logic.process(...) directly from onApplyButton, loading MONAI/torch/onnxruntime and looping over every slice of the volume. Slicer's UI freezes for the duration, there is no progress beyond a static label, and no cancel path; inconsistent with the asynchronous QProcess design used by the sibling module.
  ```
          try:
              self.logic.process(
                  inputVolume=self.ui.inputSelector.currentNode(),
                  outputVolume=self.ui.outputSelector.currentNode(),
                  maskVolume=self.ui.maskSelector.currentNode(),
  ```
  Suggestion: Reuse ModalityConverter's InferenceProcessManager/filtering approach so the heavy work runs off the GUI thread with progress and cancel support.

### Tests are declared but disabled
info; utility; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`ModalityConverter/Testing/Python/CMakeLists.txt:2`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/ModalityConverter/Testing/Python/CMakeLists.txt#L2): Both Testing/Python/CMakeLists.txt files only contain a commented-out slicer_add_python_unittest, so WITH_GENERIC_TESTS is the only regression coverage; the models, remote server endpoints and preprocessing pipeline are untested in CI.
  ```
  
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Enable at least a CLI-free smoke test (widget creation, prepareInference on a synthetic volume, remote_server job lifecycle with a tmp dir).
- **haiku** (info, high confidence, quote verified) [`ModalityConverter/Testing/Python/CMakeLists.txt:2`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/ModalityConverter/Testing/Python/CMakeLists.txt#L2): Test registration is commented out in both modules, so there is no automated coverage of the inference pipeline, the remote protocol, or the dependency logic.
  ```
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Add a small test with synthetic volumes and a mocked model, and enable it in CTest.

### Tutorial video link points to a different branch
info; utility; raised by deepseek
- **deepseek** (info, low confidence, quote verified) [`README.md:416`](https://github.com/ciroraggio/SlicerModalityConverter/blob/7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826/README.md#L416): The README's tutorial link resolves to blob/develop/.../MRItoCT-skull.mp4 while the catalog revision is main; the assets list also shows the tutorial file (9 MB) whose existence at main is unverified from this environment, so users may hit a 404.
  ```
  ### [Skull Extraction from T1w MRI via Deep Learning-based Image-to-Image Translation in 3D Slicer](https://github.com/ciroraggio/SlicerModalityConverter/blob/develop/ModalityConverter/assets/tutorials/MRItoCT-skull.mp4)
  ```
  Suggestion: Point the link at the main branch or a release asset.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Well-structured extension: heavy work runs in child PythonSlicer processes, no network activity unless the user explicitly adds and connects a remote site, benign deserialization (numpy with allow_pickle=False), and clear Apache-2.0 code license plus a documented research-only RAIL-M model license. Two blocking-grade features: (1) "Install dependencies" runs pip in Slicer's bundled Python on a list including torch/monai, with torch not installed via the PyTorch extension and no pinned versions; (2) model executables are downloaded from the network with no integrity verification and then executed by ONNX Runtime/torch. Also a minor write into the extension's install directory for site profiles, and out-of-thread GUI/model calls. Recommend merge only if dependency installation and model provenance are addressed or the reviewer policy treats them as non-blocking for this tier.
Not checked: Could not verify the source repository at commit 7e0111948f6f0bc93bf3eaf16cf4e2ffe9d63826 against GitHub: the catalog entry pins scm_revision "main", so the exact tree reviewed cannot be confirmed to be that commit.; Could not fetch or hash the downloaded model artifacts at github.com/ciroraggio/SlicerModalityConverter/releases, github.com/AndreaMoschetto/medical-I2I-benchmark and github.com/WuLabMab/Synthetic-PET-from-CT; their integrity and licensing beyond the local MODEL_LICENSE are unverified.; Could not inspect the binary assets (ModalityConverter/assets/*.png, ModalityConverter/Resources/Icons/*.png, UI .ui XML beyond widget names) or the large tutorial/server example videos that the automated scan reported as unreadable.; Did not run Slicer, the CMake build, or the remote server; behavior of the FastAPI server, QProcess worker and TLS client was assessed by reading only.; Could not verify Slicer packaging behavior of every dependency listed in requiredDeps (whether monai[itk]/onnxruntime pull downgraded numpy or other Slicer-bundled packages), since that depends on the PyPI resolution state at install time.

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
ModalityConverter is a well-structured and robust 3D Slicer extension for deep learning-based image-to-image translation and image quality assurance. It adheres closely to Slicer architectural conventions, utilizes parameter nodes correctly, manages subprocesses and cleanups reliably, and implements secure remote inference capabilities with token authentication. Licensing terms for both code and models are clearly articulated, and all python modules and resources are properly packaged by CMake. Recommend merge.
Not checked: Execution of model inference in Slicer due to missing GPU/CUDA environment and external download requirements.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
The repository is a real, substantive project, and I found no malicious or concealed behavior. The remote server binds to 127.0.0.1 by default, inference data is handled as .npy with allow_pickle=False, and the server and client use bearer-token auth with hmac. The main problems are environment and admission issues: the dependency installer runs `pip_install("torch")` and `monai[itk]` outside the PyTorch extension, and it force-reinstalls onnxruntime. Model weights are fetched from GitHub with no checksum. Plain-HTTP remote mode sends medical volumes and bearer tokens in cleartext, although the user opts in. Models are RAIL-M research-only. I could not run the code or fetch the remote sources, so the review rests on the files provided.
Not checked: Contents of the catalog revision 'main' at https://github.com/ciroraggio/SlicerModalityConverter.git. I did not resolve it, and the review is based on the files supplied.; ModelsImpl files (FedSynthBrain*, FedSynthCBCT*, Unet2Pix*), Utils/customTransformsUtils.py, and the SQA module's model, utility, and UI files were not read in full.; The .ui files, the sites.json contents beyond the empty array, the model files on GitHub (hashes and licenses), and the binary assets.; The README.md remote-setup instructions and clinical disclaimers were only partly checked.; No code was run and no dependencies were installed. CI results were not available.
Questions for the author: Why is 'torch' installed via pip_install instead of depending on the PyTorch extension (PyTorchUtils)?; Are the model ONNX files versioned with SHA-256 hashes? Can they be pinned in metadata.json?; What is the license for the Unet2PixT1T2.onnx weights from the AndreaMoschetto repository?

