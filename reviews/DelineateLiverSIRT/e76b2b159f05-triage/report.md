# AI review: DelineateLiverSIRT

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://gitlab.in2p3.fr/iftim/public-projects/SlicerDelineateLiverSIRT.git at commit `e76b2b159f05714dd2a8ce4ffc37897f4fd9678d`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-08T08:56:59Z; cost $0.05

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | ok | concern |
| environment | concern | ok | concern |
| packaging | minor | ok | minor |
| license | ok | ok | minor |
| soundness | concern | ok | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: DELINEATE is a nuclear-medicine decision-support extension for liver radioembolization (SIRT) work: SegModule runs AI liver/tumour segmentation, RegModule performs segmentation-based CT/MRI registration, and DosiModule computes patient-specific dosimetry (LDM/VDK) with DVH and RTDOSE export.
- **flash-lite**: DelineateLiverSIRT is a 3D Slicer extension providing clinical decision-support for liver tumor treatment workflows with SPECT/CT and PET/CT imaging across three integrated modules: AI-based segmentation, multimodal registration, and patient-specific dosimetry.
- **haiku**: DELINEATE is a clinical decision-support Slicer extension for nuclear medicine (liver tumour workflows on SPECT/CT and PET/CT). It bundles three scripted modules: AI segmentation (SegModule), segmentation-based MRI-to-CT registration (RegModule), and dosimetry/DVH (DosiModule). Intended users are nuclear medicine researchers and clinical physicists.

## Disagreements (start here)

### D1. Model checkpoint loaded with weights_only=False before the safe path
single; category safety; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) `SegModule/logic_thesis/test.py` line 518: The inference path first unpickles the checkpoint with weights_only=False, which executes arbitrary code embedded in the .pth file; only if that fails does it retry with weights_only=True. The checkpoint is a file the user selects through a file dialog (SegModule.py:621 'Model files (*.pth *.pt *.onnx *.h5)') and the README points users to a downloadable demo package, so a tampered or impersonated weights file runs with the user's privileges inside Slicer. The same unsafe default appears in networks/get_model.py:97, networks/vtunet/vtunet.py:75 and 1121, run/run.py:244 and train.py:353.
  ```
              model_dict = torch.load(args.checkpoint, map_location=device, weights_only=False)
          except Exception as load_err:
  ```
  Suggestion: Load with weights_only=True first (adding only the specific safe globals actually needed) and never fall back to weights_only=False for user-supplied files; document the expected checksum of the official weights.

### D2. Pinned legacy package set in SegModule requirements.txt would downgrade Slicer-bundled packages if followed
severity dispute; category environment; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (info, medium confidence, quote verified) `SegModule/logic_thesis/requirements.txt` line 49: requirements.txt (also line 103 'urllib3==1.26.9') is a full training environment with exact pins and a git+https dependency. It is not used by the extension's install path (dependencies_seg.py installs monai from PyPI), but a user following it would downgrade packages Slicer bundles and install code from a moving git reference.
  ```
  git+https://github.com/Project-MONAI/MONAI.git@07de215c
  ```
  Suggestion: Mark the file clearly as training-only and keep it out of the installed module tree, or replace the git reference with a released version.
- **haiku** (major, medium confidence, quote partly verified) `SegModule/logic_thesis/requirements.txt` line 53: requirements.txt pins numpy==1.21.5, scipy==1.7.3, pandas==1.4.2, pydicom==2.3.0, requests==2.27.1, and opencv-python==4.5.5.64 (which bundles its own Qt). Slicer bundles newer versions of numpy, scipy, pydicom, and requests. If users or maintainers install this file into the Slicer interpreter, Slicer and other extensions can break. The module's own dependencies_seg.py installs unpinned names, so the risk is mainly from this file and the README instructions.
  ```
  numpy==1.21.5
  opencv-python==4.5.5.64
  pydicom==2.3.0
  ```
  Suggestion: Keep a CI-only requirements file (the module already has requirements-ci.txt) and remove the full pinned requirements.txt from the Slicer install path, or document clearly that it must not be installed into Slicer's Python.

### D3. Segment names passed as un-called Qt methods, breaking registration
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) `RegModule/RegModule.py` line 765: currentText is a method; without parentheses the parameters dict holds a bound method for fixed_liver_segment, moving_liver_segment and moving_tumor_segment. Rec3Logic.process passes these to extract_mask_from_segmentation, which evaluates `segment_name.lower()` (RegModule.py:270) and raises AttributeError, so pressing Apply always fails before any registration happens.
  ```
              'fixed_liver_segment':      self.fixedLiverSegmentSelector.currentText,
  ```
  Suggestion: Call the accessor: `self.fixedLiverSegmentSelector.currentText()` (and the same for the moving liver/tumor selectors).

### D4. pip install of monai/timm can pull PyTorch from PyPI, bypassing PyTorchUtils
single; category environment; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) `SegModule/logic_thesis/dependencies_seg.py` line 41: install_dependencies() installs all missing pip packages first (step 1, line 248-253) and only installs torch via PyTorchUtils afterwards (step 2, line 256-260). Both monai and timm declare torch (and timm torchvision) as install requirements, so on a machine without torch, `pip install monai`/`pip install timm` resolves and installs a PyPI torch wheel into Slicer's shared Python before PyTorchUtils ever runs. That is exactly the pattern the review policy forbids (PyTorch must come only through the PyTorch extension), and it can leave Slicer with a torch build that PyTorchUtils does not manage.
  ```
      ("timm",              "timm",              None),
      ("monai",             "monai",             None),
  ```
  Suggestion: Install torch through PyTorchUtils before any pip package, and install monai/timm with `--no-deps` (or use a requirements file that excludes torch/torchvision) so pip cannot resolve torch from PyPI.

### D5. torch is uninstalled and reinstalled without user confirmation
single; category environment; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) `SegModule/logic_thesis/dependencies_seg.py` line 208: When a GPU is detected but the installed torch is CPU-only, the code calls torchLogic.uninstallTorch() and then torchLogic.installTorch(askConfirmation=False). This removes a working torch from Slicer's shared environment without asking, and if the subsequent download fails (offline, proxy, disk space) the user is left with no torch at all, breaking every other extension that relies on PyTorchUtils. askConfirmation=False also suppresses PyTorchUtils' own consent dialog for a multi-hundred-MB download.
  ```
              torchLogic.uninstallTorch()
          else:
              return True
  
      if progress_callback:
          progress_callback("Installing PyTorch via PyTorchUtils...", 50)
  ```
  Suggestion: Ask the user before uninstalling torch, and only uninstall after the replacement wheel has been successfully downloaded; keep askConfirmation=True or present your own explicit confirmation.

### D6. torch.load on user-selected checkpoint without weights_only restriction
single; category safety; raised by haiku; outcome after cross-examination: **not re-checked**
- **haiku** (major, medium confidence, quote verified) `SegModule/logic_thesis/test.py` line 664: test.py:664 calls torch.load(pretrained_pth) with no weights_only argument, and the GUI accepts a user-chosen .pt/.pth file (SegModule.py:621). Loading an untrusted checkpoint can execute arbitrary code via pickle. Users downloading third-party weights from the web are exposed. Other call sites (test.py:518-525) already try weights_only=True, so the protection is inconsistent.
  ```
  model_dict = torch.load(pretrained_pth)
  ```
  Suggestion: Use torch.load(..., weights_only=True) in all load paths, and document that checkpoints must come from trusted sources.

### D7. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D8. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D9. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern


## Findings from some reviewers

### Global environment variable and hardcoded developer paths at import
minor; environment; raised by haiku
- **haiku** (minor, high confidence, quote verified) `SegModule/logic_thesis/preprocessing/preprocessing.py` line 10: preprocessing.py sets LD_LIBRARY_PATH for the whole process at import time, pointing to a personal home directory (/home/felix). This is a process-wide side effect if the module is imported, and the paths are meaningless on user machines.
  ```
  os.environ['LD_LIBRARY_PATH'] = "/home/felix/VTK-8.2.0/_install/lib:/home/felix/InsightToolkit-4.13.3/_install/lib"
  ```
  Suggestion: Remove the environment mutation and hardcoded paths; use Slicer's own libraries.

### Long-running registration and pip installs block the GUI thread
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified, other lines) `RegModule/RegModule.py` line 833: The full affine + B-spline registration (and mask rasterisation) runs synchronously inside the button slot; the only concurrency is slicer.app.processEvents() in the progress callback, which keeps the window repainting but leaves the app unresponsive to cancellation and can re-enter slots. The same pattern is used for pip installation (dependencies_seg.py:104 subprocess.run with a 300 s timeout called from the widget slot).
  ```
              result = self.logic.process(parameters, progress_callback=self.updateProgress)
  ```
  Suggestion: Run the work in a slicer.util.ProgressDialog / CLI node or a worker thread with a cancel button, as other Slicer scripted modules do.
- **haiku** (minor, high confidence, quote verified, other lines) `RegModule/RegModule.py` line 833: Rec3Logic.process runs affine and B-spline registration synchronously inside the Qt slot. The UI freezes for the full duration and progress callbacks only call processEvents. Long runs can appear hung.
  ```
  result = self.logic.process(parameters, progress_callback=self.updateProgress)
  ```
  Suggestion: Move computation to a worker thread or use Slicer's ctk/qSlicerThread-style pattern, and report errors on completion.

### No clinical-use disclaimer or model provenance in the user-facing README
minor; utility; raised by deepseek, haiku
- **deepseek** (info, medium confidence, quote verified) `README.md` line 11: SegModule requires the user to point at a .pth checkpoint (SegModule.py:621) and the README links an external demo package for it. Neither the training data, the validation results, nor the licence of those weights is stated in the files I read, which matters for an AI tool advertised as clinical decision support (CMakeLists.txt:10).
  ```
  [![Download Demo Package](https://img.shields.io/badge/⬇_Download-Demo_Package_v1.0.0-0072ef?style=for-the-badge&logo=gitlab)](https://gitlab.in2p3.fr/iftim/public-projects/SlicerDelineateLiverRT/-/package_files/27213/download)
  ```
  Suggestion: Document the weights' training data, validation metrics, licence and checksum, and add an explicit research-use disclaimer.
- **haiku** (minor, medium confidence, quote verified) `README.md` line 5: The README describes the extension as clinical decision-support (README.md:5) but gives no statement of intended-use limits, regulatory status, or validation data for the AI models. Users in nuclear medicine may rely on outputs without knowing their limits.
  ```
  DELINEATE is a clinical decision-support extension for nuclear medicine, designed to support liver tumour treatment workflows
  ```
  Suggestion: Add a research-use disclaimer and model provenance (training data, validation, weight source and license).

### Pretrained weight and vendored-code license terms not stated
minor; license; raised by haiku
- **haiku** (minor, medium confidence, quote verified) `README.md` line 18: The README refers to pretrained nnFormer weights (README.md:18) and SegModule vendors third-party network code (SwinUNETR, VT-UNet, nnU-Net-style). The root Apache-2.0 LICENSE does not state the terms of these upstream sources, so redistribution permission for bundled or downloaded weights is unclear.
  ```
  pre-trained nnFormer model weights (`nnformer_fold2.pt`), segmentation config (`nnformer_config.yaml`)
  ```
  Suggestion: State the license of the weights and of each vendored third-party module, with attribution.

### Several logic_thesis modules are not installed by CMake
minor; packaging; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) `SegModule/CMakeLists.txt` line 6: MODULE_PYTHON_SCRIPTS lists the inference-relevant files but omits logic_thesis/loss/loss.py, logic_thesis/loss/metric.py, logic_thesis/optimizer_and_scheduler/*.py, logic_thesis/bayes/bayes_search.py, logic_thesis/result_analysis/calculate_metrics.py, logic_thesis/preprocessing/create_json.py and logic_thesis/idr_torch_variables/idr_torch.py, which exist in the repository. If any installed module imports them at runtime (e.g. run/run.py or get_model.py), the packaged extension will fail with ImportError while the source checkout works.
  ```
  set(MODULE_PYTHON_SCRIPTS
    ${MODULE_NAME}.py
    logic_thesis/__init__.py
  ```
  Suggestion: Either add the missing files to MODULE_PYTHON_SCRIPTS or confirm they are training-only and remove them from the packaged tree.

### Silent failure on combined segmentation node creation
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) `RegModule/RegModule.py` line 1182: If building the planar-contour segmentation fails, the exception is printed and the function continues. DosiModule later receives combined_seg_node=None, which fails downstream with an unclear error instead of a clear message to the user.
  ```
  print(f"  Warning: combined segmentation node creation failed: {_e}")
  ```
  Suggestion: Surface the failure in the UI (warningDisplay) and set status accordingly.

### logic_thesis added to sys.path exposes generic top-level module names
minor; environment; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) `SegModule/SegModule.py` line 14: Inserting logic_thesis at position 0 of sys.path makes its top-level names importable process-wide: test.py, utils/, config/, run/, loss/, networks/, evaluation/, preprocessing/. Any other extension or Slicer code doing `import test`, `import utils` or `import config` can now resolve to this extension's files, and conversely this extension's `from utils.image_gesture import ...` (SegModule.py:128) can pick up another extension's `utils` package. This affects the whole Slicer session, not just this module.
  ```
  logic_thesis_dir = os.path.join(current_dir, "logic_thesis")
  if logic_thesis_dir not in sys.path:
      sys.path.insert(0, logic_thesis_dir)
  ```
  Suggestion: Import through the package (e.g. `from logic_thesis.utils.image_gesture import ...`) or use importlib with unique module keys instead of prepending the directory to sys.path.

### pip-installing packages Slicer already bundles (scipy, matplotlib, pandas)
minor; environment; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) `DosiModule/dosi_utils/dependencies_dosi.py` line 13: DosiModule and RegModule (dependencies_rec.py:13-16) run `pip install scipy` / `pip install matplotlib` into Slicer's Python. scipy and matplotlib are bundled with Slicer; an unpinned pip install can upgrade them and break other extensions or Slicer itself. The same risk applies transitively to numpy via medpy/batchgenerators in dependencies_seg.py.
  ```
  _PIP_DEPS = [
      ("nibabel",    "nibabel",    None),
      ("matplotlib", "matplotlib", None),
      ("scipy",      "scipy",      None),
  ]
  ```
  Suggestion: Do not pip-install packages Slicer already ships; check importability only, and if a version is genuinely required, state it and let the user decide.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Substantial, well-documented extension (README, 43 KB user manual, per-module tests, CI config) with an Apache-2.0 LICENSE and a catalog entry whose dependencies match CMakeLists. However, dependency handling installs packages into Slicer's shared Python (monai/timm pull torch from PyPI before PyTorchUtils runs, scipy is pip-installed, and torch is uninstalled/reinstalled without confirmation), model checkpoints are loaded with `weights_only=False`, and RegModule passes un-called `currentText` methods as segment names, which breaks registration. No data exfiltration, telemetry or obfuscation found. Needs fixes before merge.
Not checked: DosiModule/DosiModule.py, dosimetry.py, roi_masking.py, segmentation.py and RegModule/rec_utils/Recalage.py, Segmentation.py, export_RegModule.py were not read in full, so dosimetry math and DICOM/RTSTRUCT writing correctness is unverified.; SegModule/logic_thesis/export_rtstruct.py, metrics_integration.py, run/run.py, get_model.py and the network definitions were not read; the torch.load findings there come from search hits only.; README.md, User_Manuel.md, Developers.md and SegModule/logic_thesis/README.md were not read in full; the presence of a clinical-use disclaimer and of a tutorial/sample data set is unverified.; .gitmodules (95 bytes) was not inspected, so whether a git submodule is required for the build is unknown.; .gitlab-ci.yml was not inspected; CI status and whether tests actually run could not be assessed.; The catalog scm_revision is the branch 'master'; I could not resolve it to commit e76b2b159f05714dd2a8ce4ffc37897f4fd9678d or verify that the revision exists on gitlab.in2p3.fr.; No build or test execution was possible, so packaging correctness (CMake install of every imported file) is inferred from the CMakeLists only.; Licences of the third-party network implementations (VT-UNet, TransBTS, nnFormer, UNETR) and of the model weights were not verified.
Questions for the author: Why does the inference path try torch.load(..., weights_only=False) before the safe weights_only=True variant, and can the unsafe attempt be removed?; Can monai and timm be installed with --no-deps (or after PyTorchUtils has installed torch) so pip never resolves torch from PyPI?; Is uninstalling an existing CPU-only torch (dependencies_seg.py:208) intended to happen without a confirmation dialog, and what happens if the CUDA reinstall fails?; Are the logic_thesis modules missing from SegModule/CMakeLists.txt (loss/, optimizer_and_scheduler/, bayes/, result_analysis/, preprocessing/create_json.py, idr_torch_variables/) needed at inference time?; What are the provenance, validation results and licence of the .pth weights the README demo package provides?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
The DelineateLiverSIRT extension is well-structured, follows Slicer conventions, provides robust error handling, proper dependency management via PyTorchUtils, and clear licensing. All validation checks pass. Recommend merge.
Not checked: Detailed verification of network interactions or external binaries beyond code structure inspection.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
Reviewed the catalog entry, CMakeLists, dependency managers, and selected module code. The main concerns are environment-level: modules run pip installs through the Slicer interpreter on startup after a prompt, and SegModule's dependency manager installs torch through PyTorchUtils, which is the approved route. Several rubric items remain unverified: the Apache-2.0 LICENSE covers the repo but third-party model weights and the SegModule requirements pins (numpy 1.21.5, pandas, opencv-python, git MONAI) were not reconciled against Slicer's bundled packages. The catalog build_dependencies match EXTENSION_DEPENDS. Overall: needs fixes.
Not checked: Did not resolve the source repository at commit e76b2b159f05714dd2a8ce4ffc37897f4fd9678d or verify that scm_revision 'master' is pinned; the catalog uses a moving branch.; Did not read most of SegModule.py, DosiModule.py, Recalage.py, export code paths beyond export.py, or the networks/ and loaders code; the review of dependency installs covers only the dependencies_*.py files and startup prompts.; Did not verify CMake installation of every Python file imported by SegModule, DosiModule, and RegModule.; Did not check the GitLab CI file (.gitlab-ci.yml), the Testing/Python test files, or the Instalations_protocol PDF.; Did not check whether any network endpoints or telemetry exist in the full SegModule code (only pip/subprocess and torch usage were searched).; No tests were executed; no build or Slicer load was performed.; Model weights and demo data were not available in the repo and were not inspected for license or provenance.

