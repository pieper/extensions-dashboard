# AI review: AutomatedDentalTools

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools.git at commit `ceebe4eaf7294428e2670edff84b9c18a4ee17d9`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-11T04:56:13Z; cost $0.19

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | ok | concern |
| environment | blocking | ok | concern |
| packaging | minor | ok | minor |
| license | unknown | ok | concern |
| soundness | minor | ok | minor |
| utility | ok | ok | ok |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: AutomatedDentalTools bundles a large set of orthodontic/dental research tools for 3D Slicer: CBCT and intra-oral-scan segmentation, landmark detection, registration, cropping, clinical-note extraction and anonymization, plus a "VISOR" set of panels that drive the same tools on a remote tool server. It targets orthodontists and cranio-maxillofacial researchers working with dental imaging.
- **flash-lite**: AutomatedDentalTools is a comprehensive 3D Slicer extension providing machine learning and automated tools for dental and maxillofacial clinical workflows, including CBCT segmentation, intraoral scan (IOS) analysis, landmark identification, registration, and clinical notes extraction.
- **haiku**: AutomatedDentalTools is a 3D Slicer extension bundling many scripted modules (CBCT/IOS landmark placement, segmentation, registration, CNE clinical-notes summarizer, Medical Data Anonymizer, and a SADT-VISOR client) for orthodontic/dental researchers and clinicians. It is installed via the Slicer Extensions Index using the catalog entry that pulls the main branch of the DCBIA-OrthoLab repository.

## Disagreements (start here)

### D1. AMASSS force-downgrades numpy in Slicer's shared Python to 1.26.4
single; category environment; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (blocking, high confidence, quote verified) [`AMASSS/AMASSS.py:75`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/AMASSS/AMASSS.py#L75): fix_numpy_version() runs after the AMASSS install step and calls slicer.util.pip_install('numpy==1.26.4') whenever numpy >= 2.0 is present. Slicer bundles numpy; replacing it with an exact pin affects every user of that Slicer, including users who never open AMASSS, and can break other extensions and Slicer's own modules. This is the exact pattern the review policy asks to block (exact pin/downgrade of a Slicer-bundled package).
  ```
          logger.info(f'numpy {installed_version} is incompatible with torch: reinstalling numpy=={NUMPY_PINNED_VERSION}')
          pip_install(f'numpy=={NUMPY_PINNED_VERSION}')
  ```
  Suggestion: Do not pin numpy in Slicer's Python. Install the ML stack in a separate environment (as the SlicerConda path already does) or use the NNUNet/PyTorch extensions, and let them own the numpy/torch compatibility.

### D2. torch/torchvision/torchaudio installed into Slicer's Python with pip, not via PyTorchUtils
single; category environment; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (blocking, high confidence, quote verified) [`AMASSS/AMASSS.py:170`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/AMASSS/AMASSS.py#L170): install_function() calls slicer.util.pip_install with CUDA-index arguments for torch, torchvision and torchaudio in Slicer's own interpreter (both the Windows and the non-Windows branch, lines 158-206). The policy requires PyTorch to be installed through the Slicer PyTorch extension (PyTorchUtils, listed in build_dependencies and EXTENSION_DEPENDS); direct pip installs of torch with index URLs and exact CUDA builds can leave Slicer's Python with a torch that other extensions cannot use.
  ```
                          arguments = torch_install_arguments()
                          if arguments is None:
                            logger.info("the installed torch already serves this GPU")
                          else:
                            pip_install(arguments)
  ```
  Suggestion: Declare PyTorch as a build dependency and install through PyTorchUtils, or keep torch entirely inside the SlicerConda environment.

### D3. Exact torch pins and an unofficial pytorch3d wheel index used by the Conda environment setup
partial; category environment; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`ADT/ADTLib/env/install_pytorch.py:66`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/ADT/ADTLib/env/install_pytorch.py#L66): install_torch() runs pip with exact torch/torchvision pins from download.pytorch.org and installs pytorch3d wheels from a personal GitHub Pages index (WHEEL_INDEX = "https://ImageMindAnalytics.github.io/pytorch3d-wheels/simple/", line 35). Mitigating: per ADT/ADTLib/env/conda.py this module is imported inside the SlicerConda environment, not Slicer's Python, so it does not touch Slicer's shared interpreter. Remaining risk is supply chain: wheels built by an individual account are installed and imported into an environment that processes patient scans, with no hash pinning.
  ```
  TORCH_PINS = {
      "manylinux": ("2.11.0+cu128", "0.26.0+cu128",
                    "https://download.pytorch.org/whl/cu128"),
  ```
  Suggestion: Document the provenance of the pytorch3d wheel index, pin wheel hashes, or build pytorch3d from source in the environment; state clearly in the README that this affects only the Conda environment.
- **haiku** (major, high confidence, quote verified) [`ADT/ADTLib/env/install_pytorch.py:68`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/ADT/ADTLib/env/install_pytorch.py#L68): ADT/ADTLib/env/install_pytorch.py:266 and cuda.py:79-80 run pip with --index-url https://download.pytorch.org/whl/cu128 to pin torch==2.11.0+cu128 into the Conda environment. The AGENTS.md policy requires torch to come through PyTorchUtils/NNUNet install logic. A torch pin in a shared environment can also break other extensions.
  ```
  "https://download.pytorch.org/whl/cu128"),
      "win_amd64": ("2.11.0+cu128", "0.26.0+cu128",
  ```

### D4. Packages installed at user action into Slicer's shared Python without a size or consent gate
single; category environment; raised by haiku; outcome after cross-examination: **not re-checked**
- **haiku** (major, high confidence, quote verified) [`Medical_Data_Anonymizer_Module/Medical_Data_Anonymizer_Module.py:420`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/Medical_Data_Anonymizer_Module/Medical_Data_Anonymizer_Module.py#L420): Medical_Data_Anonymizer_Module.py:420-428 pip-installs presidio, pandas, python-docx, lxml and others into Slicer's own interpreter. CNE.py:61-62 installs llama-cpp-python from an external index. These affect all extensions and the wider Slicer session. SurgMovPred.py:171 forces numpy==2.4.0, which can downgrade or change the numpy Slicer bundles.
  ```
  slicer.util.pip_install('presidio-analyzer')
              slicer.util.pip_install('presidio-anonymizer')
              slicer.util.pip_install('pandas')
  ```

### D5. nnunetv2 installed into Slicer's Python, pulling torch from PyPI
single; category environment; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`AMASSS/AMASSS.py:886`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/AMASSS/AMASSS.py#L886): nnunetv2 is in the AMASSS requirement list and is installed with pip_install into Slicer's Python. nnunetv2 declares an unbounded torch dependency, so pip resolves torch from PyPI's default build, which is exactly the case the policy names ('for example nnunetv2; use the NNUNet extension's install logic instead'). The extension already declares NNUNet in EXTENSION_DEPENDS, so the extension's own install logic is available.
  ```
  ('pydicom', '3.0.2'),('einops',None),('nibabel',None),('nnunetv2', '>=2.8.0'),
  ```
  Suggestion: Use the NNUNet extension's installation path instead of pip-installing nnunetv2 into Slicer's Python.

### D6. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D7. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (blocking, ok, concern)**
Ratings: deepseek blocking, flash-lite ok, haiku concern

### D8. Rating of license
rating dispute; category license; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (ok, concern)**
Ratings: deepseek unknown, flash-lite ok, haiku concern


## Findings from some reviewers

### Background GitHub release poll starts at module load without user opt-in
minor; safety; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`Visor/SADTCore/SADTCoreLib/release_watch.py:27`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/Visor/SADTCore/SADTCoreLib/release_watch.py#L27): install() starts a 60 s QTimer that calls releases.check() (GitHub info/refs and codeload URLs in releases.py) every 15 minutes, beginning 5 s after Slicer settles. No patient data is sent, but the extension contacts GitHub in the background for every user who merely loads SADTCore, without asking. Users on restricted networks or with privacy requirements get unsolicited outbound traffic.
  ```
  def install() -> None:
      """Start the watch (idempotent: a module reload does not start a second)."""
      if _state["timer"] is not None:
          return
      timer = qt.QTimer()
      timer.setInterval(_TICK_MS)
  ```
  Suggestion: Make the update check opt-in (a setting, default off) or trigger it only from the explicit 'check' button.

### CNE overrides CC/CXX process-wide and installs from a third-party wheel index
minor; environment; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`CNE/CNE.py:50`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/CNE/CNE.py#L50): install_function() sets CC/CXX in os.environ for the whole Slicer process (restored afterwards, but any concurrent build or subprocess sees them), and installs llama-cpp-python with '--extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu' (line 62), a third-party index, into Slicer's Python. The user is asked for confirmation first, which limits the impact.
  ```
      original_cc = os.environ.get("CC")
      original_cxx = os.environ.get("CXX")
  
      os.environ["CC"] = "gcc"
      os.environ["CXX"] = "g++"
  ```
  Suggestion: Pass the compiler settings only to the pip subprocess environment, and prefer a pinned, hash-verified wheel source.

### EXTENSION_DEPENDS lists NNUNet but the catalog build_dependencies does not
minor; packaging; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`CMakeLists.txt:13`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/CMakeLists.txt#L13): The catalog entry declares build_dependencies ["SlicerDentalModelSeg", "SlicerConda"], while the extension source declares NNUNet as well. The build system uses the catalog list to build dependencies first, so NNUNet will not be built before this extension even though the extension says it depends on it (AMASSS_CLI imports nnunetv2, README asks users to install the NNUNet extension).
  ```
  set(EXTENSION_DEPENDS 
      SlicerDentalModelSeg
      NNUNet
      SlicerConda)# Specified as a list or "NA" if no dependencies
  ```
  Suggestion: Add "NNUNet" to build_dependencies in the catalog entry, or drop it from EXTENSION_DEPENDS if it is only a runtime dependency.
- **haiku** (minor, medium confidence, quote verified) [`CMakeLists.txt:13`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/CMakeLists.txt#L13): The top-level CMakeLists.txt declares NNUNet as an extension dependency, but the catalog entry lists only SlicerDentalModelSeg and SlicerConda. The policy requires these to match, so the index build could miss NNUNet.
  ```
  set(EXTENSION_DEPENDS 
      SlicerDentalModelSeg
      NNUNet
      SlicerConda)
  ```

### Every module entry point appends the extension's ADT directory to sys.path at import
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`CNE/CNE.py:17`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/CNE/CNE.py#L17): The same block is repeated in AMASSS.py (lines 30-35) and other entry points. It walks up from the module file until it finds ADT/ADTLib and appends that directory to the global sys.path, so a directory named ADT anywhere on the path could shadow the package, and the walk can reach the filesystem root in an unexpected layout. It is contained to the extension's own folder, hence minor.
  ```
  _adt_root = os.path.dirname(os.path.realpath(__file__))
  while not os.path.isdir(os.path.join(_adt_root, "ADT", "ADTLib")) \
          and _adt_root != os.path.dirname(_adt_root):
      _adt_root = os.path.dirname(_adt_root)
  if os.path.join(_adt_root, "ADT") not in sys.path:
      sys.path.append(os.path.join(_adt_root, "ADT"))
  ```
  Suggestion: Install ADTLib as a proper package (or use a single shared bootstrap module) instead of repeating a sys.path walk in every entry point.

### Licence of downloaded model weights not verified
minor; license; raised by haiku
- **haiku** (minor, low confidence, quote verified) [`CNE/CNE.py:518`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/CNE/CNE.py#L518): CNE downloads Llama-3.1 and Qwen-2.5 derived fine-tunes from HuggingFace. Their licences (Llama community licence, Qwen licence) may restrict distribution or use, and I did not check the model cards. The repository itself has no model-licence statement.
  ```
  repo_id = "DCBIA-OrthoLab/Llama-3.1-8B-Instruct-Ortho"
  ```

### Model weights downloaded over HTTPS without integrity check
minor; safety; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`CNE/CNE.py:531`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/CNE/CNE.py#L531): CNE.py:531 and getModelPath (lines 517-531) fetch several GB GGUF files from HuggingFace with urlretrieve and no checksum verification. A tampered or replaced file would be loaded and run. Impact is limited, but integrity is unchecked.
  ```
  model_url = f"https://huggingface.co/{repo_id}/resolve/main/{file_name}"
  ```

### Multi-gigabyte model download runs on the GUI thread
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`CNE/CNE.py:552`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/CNE/CNE.py#L552): getModelPath() calls urllib.request.urlretrieve with a reporthook that calls slicer.app.processEvents() (line 568) for a ~4.4-4.9 GB download. The download runs on the main thread and only stays responsive because events are pumped from the callback, which is fragile and can re-enter the UI; a failure leaves a partially written file that is removed only on exception.
  ```
              progress_dialog = qt.QProgressDialog(dialog_text, "Cancel", 0, 100)
              progress_dialog.setWindowTitle(f"CNE - Preparing AI Model")
              progress_dialog.setWindowModality(qt.Qt.WindowModal)
              progress_dialog.setMinimumDuration(0)
              progress_dialog.show()
  ```
  Suggestion: Move the download to a background thread or a CLI node with a progress bar, and download to a temporary file renamed on success.

### Numpy pin in SurgMovPred forces a version Slicer may not bundle
minor; environment; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`SurgMovPred/SurgMovPred.py:171`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/SurgMovPred/SurgMovPred.py#L171): SurgMovPred.py:171 calls pip_install("numpy==2.4.0") unconditionally before dependency checks. This can replace the numpy Slicer ships and affect other modules, which is the kind of pin the rubric flags.
  ```
  slicer.util.pip_install("numpy==2.4.0")
  ```

### Runtime download of a uv binary and of GitHub tarballs
minor; safety; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`Visor/SADTCore/SADTCoreLib/tools_store.py:73`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/Visor/SADTCore/SADTCoreLib/tools_store.py#L73): tools_store.py fetches the uv executable from GitHub releases, and releases.py builds archive URLs from codeload.github.com (_ARCHIVE_URL, line 48) and reads scripts/run_tool.py from raw.githubusercontent.com (line 47). Downloading and then executing a binary or tool code at run time is a supply-chain path: whoever controls the release/tag controls code that runs on the clinician's machine. I did not read the verification (hash/signature) step, so this is reported as a concern to confirm rather than a proven defect.
  ```
  UV_URL = "https://github.com/astral-sh/uv/releases/download/{version}/uv-{asset}"
  ```
  Suggestion: Verify a pinned hash or signature before executing the downloaded binary, and document the trust model in the README.

### torch.load on downloaded model checkpoints
minor; safety; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`ALI_CBCT/ALI_CBCT_utils/brain.py:168`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/ALI_CBCT/ALI_CBCT_utils/brain.py#L168): Model weights are downloaded from the project's hosting and loaded with torch.load (also ALI_IOS/ALI_IOS.py:714). torch.load unpickles, so a tampered checkpoint is arbitrary code execution. The source is the project's own release archive, so this is a moderate risk, not a demonstrated attack.
  ```
  net.load_state_dict(torch.load(model_lst[self.network_scales[n]],map_location=self.device))
  ```
  Suggestion: Use torch.load(..., weights_only=True) where the checkpoint allows it, and verify a checksum of the downloaded archive.

### Duplicate entry in AREG module manifest
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`AREG/CMakeLists.txt:14`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/AREG/CMakeLists.txt#L14): AREG_Method/Review.py is listed twice in MODULE_PYTHON_SCRIPTS. Harmless for the install, but it suggests the manifest is maintained by hand and could hide a genuinely missing file elsewhere.
  ```
      AREG_Method/Review.py
      AREG_Method/Progress.py
      AREG_Method/Review.py
  ```
  Suggestion: Remove the duplicate line.

### Remote tool-server client can upload scans off the machine (opt-in, inert by default)
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`Visor/SADTCore/SADTCoreLib/config.py:20`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/Visor/SADTCore/SADTCoreLib/config.py#L20): SADTCoreLib/client.py uploads inputs to a tool server and downloads results. The default URL is a non-resolving .invalid placeholder and tls.py enforces https with certificate verification, so nothing leaves the machine until a user configures a server in Server Tools Settings. The token constant is a documented placeholder, not a committed secret. Worth stating explicitly in the README that scans are sent to the configured server.
  ```
  SERVER_URL = "https://set-your-server.invalid"
  API_TOKEN = "dev-token"
  ```
  Suggestion: Add a short README section on what is uploaded, to where, and that the server must be trusted by the user.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Large, actively developed research extension with good documentation and real tests, but it installs PyTorch and nnunetv2 into Slicer's shared Python outside the PyTorch/NNUNet extensions and pins numpy 1.26.4, which can break Slicer and other extensions for every user. The new VISOR/SADTCore layer adds a remote tool-server client (inert by default, opt-in URL), a background GitHub release poll, and runtime downloads of wheels, tarballs and a `uv` binary from third-party sources. Catalog entry omits NNUNet from build_dependencies although EXTENSION_DEPENDS lists it. License file present but not read; downloaded GGUF model licenses are unaddressed.
Not checked: LICENSE terms (file exists, 10,488 bytes, not read); Licenses of the downloaded GGUF models (DCBIA-OrthoLab/Llama-3.1-8B-Instruct-Ortho, DCBIA-OrthoLab/Qwen-2.5-7B-Instruct-TMJ) and of the nnUNet model archives; Most module bodies: ALI/ALI.py, ASO/ASO.py, AREG/AREG.py, VFACE/VFACE.py, FlexReg/FlexReg.py, GreedyReg/GreedyReg.py, Agent/Agent.py, MRI2CBCT, Medical_Data_Anonymizer_Module, BATCHDENTALSEG, AutoCrop3D, TMJ_Crop, CLIC, DOCShapeAXI, SurgMovPred; Visor/SADTCore/SADTCoreLib/{transfer,tls,worker,tools_store,releases,local_client,local_replay,digest,settings_qt,mode_switch}.py beyond the lines quoted; in particular whether downloaded uv binaries and GitHub tarballs are hash-verified before execution; Whether every Python file imported by every module is listed in its CMakeLists (Visor/SADTCore has 113 files, its manifest lists 24 scripts); Whether the referenced commit ceebe4eaf7294428e2670edff84b9c18a4ee17d9 exists and builds (no network/command execution available); CI results for this revision; The 2 MB Logos.psd mentioned by the text scan (not present in the file listing I received)
Questions for the author: Why does AMASSS pin numpy==1.26.4 and pip-install torch/torchvision/torchaudio into Slicer's Python instead of using the PyTorch and NNUNet extensions that are already declared as dependencies?; Is the pytorch3d wheel index at ImageMindAnalytics.github.io an official, maintained source, and are the wheels hash-verified before installation?; Is the 15-minute GitHub release check in SADTCoreLib/release_watch.py intended to run without user opt-in?; Are the downloaded uv binary and the SADT-VISOR release tarballs verified (hash or signature) before being executed?; Should NNUNet be added to build_dependencies in the catalog entry to match EXTENSION_DEPENDS?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
AutomatedDentalTools is a well-structured, robustly tested, and complete 3D Slicer extension for automated dental and maxillofacial segmentation, landmarking, and analysis. All catalog metadata, CMake build declarations, environment dependencies (SlicerDentalModelSeg, NNUNet, SlicerConda), and code implementations comply with Slicer community standards.
Not checked: Dynamic execution of all 100+ modules and CLIs inside a live Slicer session

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I inspected the top-level CMakeLists, the ADT shared-library CMake manifest, several module CMake files, and selected code: ADTLib env helpers (conda.py, install_pytorch.py, cuda.py), CNE/CNE.py dependency installer and model downloader, the Medical Data Anonymizer pip installs, and the SADT-VISOR client's config, releases and tools_store modules. Findings are mostly environment-level: many modules pip-install packages into Slicer's shared Python (including numpy pins and llama-cpp from a custom index, and a pinned torch index URL), and the SADT-VISOR client fetches and runs code from GitHub. I did not find malicious behaviour. The scope was too large to review fully, so this is an incomplete review with unresolved items.
Not checked: Most module code (ALI.py, ASO.py, AREG.py, VFACE.py, MRI2CBCT, etc.) was not read beyond grep hits, so their logic, pickle/torch.load use, and subprocess behaviour were not verified.; The source revision 'main' was not resolved to a commit; the catalog entry uses scm_revision 'main', a moving branch.; SADT-VISOR client (SADTCoreLib) fetches and runs tool code from GitHub (releases.py, tools_store.py) and uv binaries; I only saw part of tools_store.py and did not verify the sha256 check or the run path.; Model weights, their licences and provenance were not inspected; no HuggingFace model cards were read.; No CI results, build logs, or the catalog schema were available; the Slicer build and load were not tested.; Medical_Data_Anonymizer_Module internals (anonymization correctness and where data goes) were not reviewed beyond the install function.; Large binary assets (Logos.psd, screenshots) were not inspected.
Questions for the author: Why is torch installed from download.pytorch.org through ADT/ADTLib/env/install_pytorch.py instead of via the SlicerPyTorch extension, as the index policy requires?; Should NNUNet be added to build_dependencies so it matches EXTENSION_DEPENDS?; Can the numpy==2.4.0 pin in SurgMovPred.py:171 be dropped or limited to a check instead of an unconditional install?; Can model downloads in CNE be checked against a published SHA256?; Which licence terms apply to the HuggingFace model weights, and is there a redistribution statement?

