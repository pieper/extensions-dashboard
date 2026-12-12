# AI review: NNInteractive

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/coendevente/SlicerNNInteractive.git at commit `0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-08T21:04:22Z; cost $0.05

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | minor |
| environment | concern | ok | concern |
| packaging | minor | ok | concern |
| license | ok | ok | minor |
| soundness | minor | ok | minor |
| utility | ok | ok | ok |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: Brings nnInteractive (deep-learning promptable 3D segmentation) into 3D Slicer as two scripted modules: an interactive segmentation module (point/bbox/scribble/lasso prompts, local in-process inference or a remote GPU server) and an "nnInteractive Agent" module that drives an LLM agent server to place prompts from a text request. Intended for clinicians/researchers segmenting 3D medical images.
- **flash-lite**: NNInteractive is a 3D Slicer extension that provides deep learning-based interactive segmentation of 3D images using nnInteractive (prompts like points, scribbles, bounding boxes, and lasso) in both local and remote modes, alongside an AI-driven agent module (nnInteractive Agent).
- **haiku**: SlicerNNInteractive is a 3D Slicer extension that runs nnInteractive interactive 3D segmentation, either locally (Full install with PyTorch) or against a remote nninteractive-server (Client-only install). It also ships an nnInteractive Agent module that connects Slicer to an LLM-driven web server, which can be run internally and sends image renderings and data to third-party LLM providers.

## Disagreements (start here)

### D1. EXTENSION_DEPENDS lists PyTorch but catalog build_dependencies is empty
partial; category packaging; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (minor, medium confidence, quote verified) [`slicer_plugin/CMakeLists.txt:15`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/CMakeLists.txt#L15): The catalog entry lists `"build_dependencies": []` while the extension declares PyTorch as EXTENSION_DEPENDS. Because the module only touches PyTorchUtils at runtime through importlib (SlicerNNInteractive.py:5353), an empty build_dependencies is defensible, but the two must agree on what the index must build first; otherwise a dependency-driven build/install ordering cannot be relied on and the PyTorch extension may not be present when the Full install runs.
  ```
  set(EXTENSION_DEPENDS "PyTorch") # Specified as a list or "NA" if no dependencies
  ```
  Suggestion: Confirm with the index maintainers whether PyTorch should be in build_dependencies (as other extensions using PyTorchUtils do) and keep both files consistent.
- **haiku** (major, high confidence, quote verified) [`slicer_plugin/CMakeLists.txt:15`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/CMakeLists.txt#L15): The extension declares PyTorch as a dependency in CMake, but the catalog entry does not list it in build_dependencies. The index may build and package the extension without PyTorchUtils, so the PyTorch-matched install path is not guaranteed. The code falls back to plain pip, so the failure is a dependency mismatch and not a load failure.
  ```
  set(EXTENSION_DEPENDS "PyTorch") # Specified as a list or "NA" if no dependencies
  ```
  Suggestion: Set "build_dependencies": ["PyTorch"] in the catalog entry so it matches EXTENSION_DEPENDS, or remove the declaration if PyTorch is not required at build time.

### D2. PyTorch installed with plain pip and a PyTorch CUDA index URL when PyTorchUtils is unavailable
partial; category environment; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`slicer_plugin/SlicerNNInteractive/SlicerNNInteractive.py:5366`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/SlicerNNInteractive/SlicerNNInteractive.py#L5366): ensure_torch_installed() falls back to `slicer.util.pip_install("torch --index-url https://download.pytorch.org/whl/cu126")` whenever PyTorchUtils is not importable or light-the-torch fails (e.g. after a failed/declined PyTorch-extension install, or offline). This bypasses the Slicer PyTorch extension's GPU-matched selection and can install a wheel mismatched to the driver or an unvetted torch build into Slicer's shared Python, affecting every extension in that Slicer install. The review policy explicitly lists `pip_install("torch")` and PyTorch index URLs as changes to request.
  ```
          if os.name == "nt":
              command = f"torch --index-url {DEFAULT_WINDOWS_TORCH_INDEX_URL}"
          else:
              command = "torch"
          self._pip_install(
              command,
  ```
  Suggestion: Make the PyTorch extension a hard requirement for the Full flavor and stop after offering the restart, instead of silently continuing with a plain-pip torch; if a fallback must stay, route it through PyTorchUtils/light-the-torch only.
- **haiku** (major, high confidence, quote verified) [`slicer_plugin/SlicerNNInteractive/SlicerNNInteractive.py:5367`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/SlicerNNInteractive/SlicerNNInteractive.py#L5367): If PyTorchUtils is missing or its install fails, the module runs pip against the PyTorch CUDA index (Windows) or plain PyPI (Linux) for the torch package. The rubric and AGENTS policy treat torch installed outside PyTorchUtils as a change to Slicer's shared environment. It only runs after the user confirms the Full install, so the impact is limited to users who choose Full without the PyTorch extension.
  ```
  command = f"torch --index-url {DEFAULT_WINDOWS_TORCH_INDEX_URL}"
  ```
  Suggestion: Make PyTorchUtils a hard requirement for installing torch (fail with a clear message and direct the user to the PyTorch extension), or document and get explicit confirmation for the pip fallback. Remove the hardcoded cu126 index URL from the default path.

### D3. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D4. Rating of packaging
rating dispute; category packaging; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern


## Findings from some reviewers

### 'Latest' agent version installs and runs the current upstream master commit unpinned
minor; safety; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified, other lines) [`slicer_plugin/nnInteractiveAgent/nnInteractiveAgent.py:167`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/nnInteractiveAgent/nnInteractiveAgent.py#L167): The default path pins a tested commit (AGENT_COMMIT, line 70) and downloads a GitHub archive, which is good. The 'latest' option resolves the GitHub API for master and then pip-installs and runs that arbitrary head-of-branch code inside Slicer's Python with the user's privileges; a compromised upstream account yields code execution on users' machines. A confirmation dialog naming the package is shown, which limits the risk.
  ```
              try:
                  commit = latest_agent_commit()
              except Exception as e:  # noqa: BLE001 - shown to the user
                  slicer.util.errorDisplay(_("Could not get the latest version of nninteractive-agent: {error}").format(
                      error=e))
                  return
  ```
  Suggestion: Keep the pinned commit as the only automated path, or show the resolved commit hash and warn that master is unreviewed code.

### Agent installs unbounded nnInteractive and a commit-archive package
minor; environment; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`slicer_plugin/nnInteractiveAgent/nnInteractiveAgent.py:79`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/nnInteractiveAgent/nnInteractiveAgent.py#L79): The internal agent path installs nnInteractive>=2.6.0 with no upper bound, and installs nninteractive-agent from a GitHub commit archive with --force-reinstall and --no-deps during updates. These run only on user action, but they can change or downgrade shared packages in Slicer's Python.
  ```
  LOCAL_INFERENCE_PACKAGE = "nnInteractive>=2.6.0"  # the [local] extra of nninteractive-agent
  ```
  Suggestion: Add an upper bound consistent with the main module's <3.0.0 ceiling, and document which shared packages the agent may change.

### Uploaded volume written to a temp folder that is never removed
minor; safety; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`slicer_plugin/nnInteractiveAgent/nnInteractiveAgent.py:1708`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/nnInteractiveAgent/nnInteractiveAgent.py#L1708): Each 'Send to agent' writes a full copy of the medical volume as an NRRD into a new tempfile.mkdtemp directory. I found no deletion in the inspected upload/teardown code, so patient images accumulate in the user's temp tree after the session (and it is also disk-space growth on large volumes).
  ```
          path = os.path.join(tempfile.mkdtemp(prefix="nnInteractiveAgent_"), name + ".nrrd")
          self.setStatus(_("Preparing {name} ...").format(name=volume.GetName()))
          slicer.app.processEvents()
          # The NRRD keeps the voxel grid, so the server's arrays have the shape and order of arrayFromVolume.
          sitk.WriteImage(sitkUtils.PullVolumeFromSlicer(volume), path, True)
  ```
  Suggestion: Delete the file/directory when the upload completes (success or failure), as other Slicer extensions do with temp upload files.

### light-the-torch fallback pins numpy<2, a package Slicer bundles
minor; environment; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`slicer_plugin/SlicerNNInteractive/SlicerNNInteractive.py:5417`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/SlicerNNInteractive/SlicerNNInteractive.py#L5417): When PyTorchUtils' private `_getPipInstallArguments()` helper is missing, the hard-coded macOS argument list constrains numpy to <2 inside Slicer's shared Python. Downgrading a bundled package is exactly the kind of change that breaks other Slicer modules and extensions; it also depends on a private API of another extension, so the list can silently drift.
  ```
                      args = ["install", "torch>=2.1.2", "torchvision>=0.16.2", "numpy<2"]
                  else:
                      args = ["install", "torch", "torchvision"]
  ```
  Suggestion: Do not constrain numpy here; fail with a clear message (or defer to PyTorchUtils) rather than installing a numpy downgrade.

### scm_revision tracks the 'main' branch rather than a pinned commit
minor; packaging; raised by haiku; **quote not found in source**
- **haiku** (minor, high confidence, quote quote not found) no file cited: The catalog entry uses "scm_revision": "main", so the code the index builds can change without a catalog review. This review examined the repository at commit 0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf as stated in the request; I could not verify that the branch currently points there.
  ```
  "scm_revision": "main",
  ```
  Suggestion: Pin scm_revision to a reviewed commit hash, or accept branch tracking as an explicit maintainer choice.

### startupCompleted hook registered at module import
minor; environment; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`slicer_plugin/SlicerNNInteractive/SlicerNNInteractive.py:312`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/SlicerNNInteractive/SlicerNNInteractive.py#L312): Importing the module file registers an application-level startup callback and reads QSettings (get_pending_install_flavor -> slicer.util.settingsValue), so the plugin runs code at Slicer startup before the user opens it. Today the callback is a no-op unless a 'pending_install' setting is set, so impact is small, but it is a global side effect of merely loading the module and the setting is not cleared if the install never resumes.
  ```
  slicer.app.connect("startupCompleted()", reopen_module_for_pending_install)
  ```
  Suggestion: Register the hook from the module widget/logic when it is first opened, or clear the pending marker after a bounded time.

### urllib3 insecure-request warnings disabled process-wide
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`slicer_plugin/nnInteractiveAgent/nnInteractiveAgent.py:447`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/nnInteractiveAgent/nnInteractiveAgent.py#L447): When the user unchecks TLS verification for the agent server, the code disables InsecureRequestWarning globally for the whole Slicer process. Every other extension or script using urllib3/requests then loses warnings for unverified HTTPS, hiding a security-relevant signal. The 'insecure' mode itself is user-chosen and visible in the Configuration tab, so this is a side-effect issue, not a hidden one.
  ```
                  import urllib3
  
                  urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
  ```
  Suggestion: Silence the warning only around this request (e.g. `warnings.catch_warnings()` with the urllib3 message filtered) instead of a global urllib3.disable_warnings() call.
- **haiku** (minor, medium confidence, quote verified) [`slicer_plugin/nnInteractiveAgent/nnInteractiveAgent.py:446`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/nnInteractiveAgent/nnInteractiveAgent.py#L446): The agent's login path can turn off certificate verification and then globally silence urllib3 InsecureRequestWarning for the whole Slicer process. This is opt-in and limited to the user's chosen server, but it affects other code in the same process and weakens protection for the password and cookie sent to that server.
  ```
  if not verify:
      import urllib3
      urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
  ```
  Suggestion: Use a scoped warning filter or avoid the global call; show a clear warning in the UI when verification is disabled.

### Automatic startup network probes to PyPI and the extensions server
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`slicer_plugin/SlicerNNInteractive/SlicerNNInteractive.py:5949`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/SlicerNNInteractive/SlicerNNInteractive.py#L5949): Opening the module triggers an unannounced request to pypi.org plus an Extensions Manager metadata refresh (line 923 -> _check_plugin_update_async). This reveals the user's IP and that nnInteractive is in use to those servers; it uploads no image, identifiers or telemetry, and the README describes the update check (README.md:139-157), so this is informational rather than a defect.
  ```
              url = f"https://pypi.org/pypi/{pkg}/json"
              with urllib.request.urlopen(url, timeout=4) as resp:
  ```
  Suggestion: Consider a settings toggle or a first-run notice for the update check.

### Downloaded model weights are CC BY-NC-SA 4.0 (non-commercial) and that is disclosed
info; license; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`README.md:327`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/README.md#L327): The extension code is Apache-2.0 and the weights are downloaded on demand, not bundled, so distribution permission for the repository is fine. The non-commercial/shared-alike terms restrict commercial clinical use of the produced models, which is properly disclosed in README.md:328 and in the extension description (slicer_plugin/CMakeLists.txt:9); users should see the same note in-module.
  ```
  > [!IMPORTANT]
  > The model weights that are downloaded when running nnInteractive are available under a `Creative Commons Attribution Non Commercial Share Alike 4.0` license, as described in the original nnInteractive repository [here](https://github.com/MIC-DKFZ/nnInteractive/tree/master?tab=readme-ov-file#license).
  ```
  Suggestion: Repeat the CC BY-NC-SA notice in the module help/acknowledgement text, not only in the README.
- **haiku** (info, high confidence, quote verified, other file) [`README.md:328`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/README.md#L328): The extension code is Apache-2.0, but the nnInteractive weights it downloads from Hugging Face are CC BY-NC-SA 4.0. The README and CMake description disclose this, so users are informed, but commercial use of the model output is restricted.
  ```
  The model weights that are downloaded when running nnInteractive are available under a `Creative Commons Attribution Non Commercial Share Alike 4.0` license
  ```
  Suggestion: Keep the disclosure in the extension description and README; no change required for admission.

### No clinical-use disclaimer for a deep-learning segmentation tool
info; soundness; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`README.md:202`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/README.md#L202): The README documents usage, masking and troubleshooting thoroughly but never states that the segmentations are research output that must be reviewed by a clinician before use, unlike the LLM data notice which is explicit. This matters for a tool whose output drives segmentation of medical images.
  ```
  Once you have completed the installation above, you can use `SlicerNNInteractive` as follows:
  ```
  Suggestion: Add a short research-use-only / results must be reviewed statement to the README and the module help text.

### Volume is uploaded to the configured agent server before any explicit data-sharing notice
info; safety; raised by deepseek
- **deepseek** (info, medium confidence, quote verified, other lines) [`slicer_plugin/nnInteractiveAgent/nnInteractiveAgent.py:1905`](https://github.com/coendevente/SlicerNNInteractive/blob/0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf/slicer_plugin/nnInteractiveAgent/nnInteractiveAgent.py#L1905): The informed-consent dialog covers renderings/statistics sent to the LLM and can be permanently dismissed per provider ('Don't show this again'). The raw volume itself, however, is uploaded to the agent server by onUpload() with no dedicated notice; for a remote server the user typed the URL and pressed 'Send to agent', and the README/helpText describe it, so the consent is arguably implicit rather than absent.
  ```
          box.informativeText = _("Do not use this with patient data unless you are allowed to share it with this "
                                  "LLM provider. Click OK to continue.")
  ```
  Suggestion: Show a one-time confirmation on the first upload to a non-loopback server URL, stating that the whole image leaves the computer.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Well documented, actively developed extension with tests, Apache-2.0 terms, disclosed CC BY-NC-SA model weights, and explicit user confirmations before every pip install and before sending data to an LLM. Main policy problem: torch is installed outside the PyTorch extension on a fallback path (`slicer.util.pip_install("torch --index-url https://download.pytorch.org/whl/cu126")`, plus direct light-the-torch use and a `numpy<2` pin), which is exactly what the review policy asks to avoid. Further non-blocking concerns: urllib3 warnings disabled globally, uploaded volumes written to temp folders without visible cleanup, `EXTENSION_DEPENDS "PyTorch"` vs an empty `build_dependencies`, and an auto-run PyPI/extensions-server update probe.
Not checked: Internal agent server process construction (nnInteractiveAgent.py ~lines 620-710): I did not verify which interface/port the local uvicorn server binds to, nor whether the API key is enforced, so 'network server on localhost only' is unconfirmed.; I read only sampled regions of the two large modules (SlicerNNInteractive.py 6502 lines, nnInteractiveAgent.py 2533 lines); the local inference session, model weight download code, patch mirroring and observer cleanup paths were not reviewed line by line.; Sizes of the committed Testing/Data/*.nii.gz reference segmentations (14 files) could not be determined from the listing, so the 'nothing large committed' packaging criterion is unverified.; Whether the exact catalog revision (entry says scm_revision 'main', PR references commit 0d51d2e6) resolves and builds; no CI reports were available to me.; Upstream licenses of the pip packages installed at runtime (nnInteractive, nninteractive-client, nninteractive-agent, websocket-client) and of the Docker image ghcr.io/mic-dkfz/nninteractive-server.; Whether the six files under Resources/Logos are all needed (CMake installs four), and whether any other resource referenced from the .ui file is missing from the install list.
Questions for the author: Can the plain-pip torch fallback in ensure_torch_installed() be removed so PyTorch only ever comes from the Slicer PyTorch extension (PyTorchUtils/light-the-torch), as the review policy requires?; Is the temp NRRD written in onUpload() (tempfile.mkdtemp(prefix="nnInteractiveAgent_")) deleted after the upload, and if so where?; Should PyTorch be listed in the catalog entry's build_dependencies to match `set(EXTENSION_DEPENDS "PyTorch")` in slicer_plugin/CMakeLists.txt?; Which host/interface does the internal agent server bind to, and is the generated API key required for every request?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
The NNInteractive extension for 3D Slicer is well-structured, follows Slicer conventions, respects environment safety regarding PyTorch and package installation, and is provided under an open-source Apache-2.0 license with proper notices. All admission requirements and review criteria are fully met.
Not checked: Full execution of local model inference and CUDA setup on a live GPU machine; Manual UI workflow execution of nnInteractiveAgent in 3D Slicer

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
Reviewed the catalog entry, CMake files, README, and targeted searches/reads of both Python modules. No malicious or concealed behavior was found: installs are user-confirmed, the agent archive is pinned to a commit, and the LLM data-sharing is disclosed with a notice. Main issues are a catalog/CMake mismatch on the PyTorch dependency, a PyTorch fallback install via plain pip (not the PyTorch extension), and an unpinned branch revision. Licence is Apache-2.0 for code, with CC BY-NC-SA weights downloaded at runtime and disclosed. I did not read the full 6,500-line main module or run anything.
Not checked: Did not read the full SlicerNNInteractive.py (about 6,500 lines) or the full nnInteractiveAgent.py (about 2,500 lines); only targeted regions were read.; Did not fetch the source repository or verify that commit 0d51d2e68d8e9431a2b971fd20176a6f97e8cbaf exists or matches 'main'.; Did not inspect the Testing data binaries, the Resources folder, or the upstream nnInteractive and nninteractive-agent packages and their licences.; Did not verify the PyTorch extension behaviour or the NNUNet extension install logic that the modules call.; No CI or build results were available; nothing was executed.
Questions for the author: Should build_dependencies in the catalog entry list PyTorch to match EXTENSION_DEPENDS?; Can the plain-pip torch fallback be removed or gated behind explicit user confirmation, given that PyTorchUtils is the supported path?; Can scm_revision be pinned to a reviewed commit?

