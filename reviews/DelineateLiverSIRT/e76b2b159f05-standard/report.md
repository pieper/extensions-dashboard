# AI review: DelineateLiverSIRT

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://gitlab.in2p3.fr/iftim/public-projects/SlicerDelineateLiverSIRT.git at commit `e76b2b159f05714dd2a8ce4ffc37897f4fd9678d`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2026-12-14T09:32:10Z; cost $0.23

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | concern |
| environment | concern | ok | concern |
| packaging | minor | ok | minor |
| license | ok | ok | ok |
| soundness | concern | ok | minor |
| utility | ok | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: DELINEATE is a clinical decision-support extension for nuclear medicine: it bundles three Slicer modules (SegModule for AI liver/tumour segmentation, RegModule for segmentation-based MRI-to-CT registration, DosiModule for voxel-level LDM/VDK dosimetry and DVH/RTdose export) aimed at clinicians and medical physicists planning liver SIRT/radioembolisation with SPECT/CT or PET/CT.
- **flash-lite**: DelineateLiverSIRT is a 3D Slicer extension providing clinical decision-support for liver tumor SIRT (Selective Internal Radiation Therapy) workflows across three integrated modules: AI-based liver and tumor segmentation (SegModule), multimodal image registration (RegModule), and patient-specific dosimetry computation (DosiModule).
- **haiku**: DELINEATE is a Slicer extension for nuclear-medicine liver SIRT workflows. It provides AI liver and tumour segmentation (SegModule), segmentation-based CT/MRI registration (RegModule), and patient-specific dosimetry (DosiModule) with DICOM RTStruct and RTdose export. It is intended for researchers and clinical-physics users working with SPECT/CT and PET/CT.

## Automatic checks (no AI; no vote removes these)

- **defect**: Pins or caps a package that Slicer ships (certifi), `SegModule/logic_thesis/requirements.txt` line 9: `certifi==2021.10.8`
- **defect**: Pins or caps a package that Slicer ships (charset-normalizer), `SegModule/logic_thesis/requirements.txt` line 11: `charset-normalizer==2.0.4`
- **defect**: Pins or caps a package that Slicer ships (gitpython), `SegModule/logic_thesis/requirements.txt` line 23: `gitpython==3.1.27`
- **defect**: Installs a package that brings its own Qt (opencv-python), `SegModule/logic_thesis/requirements.txt` line 54: `opencv-python==4.5.5.64`
- **check**: Changes global state when imported (changes sys.path), `DosiModule/DosiModule.py` line 39: `sys.path.insert(0, _dosi_utils_dir)`
- **check**: Changes global state when imported (changes sys.path), `RegModule/RegModule.py` line 40: `sys.path.insert(0, _rec_utils_dir)`
- **check**: Changes global state when imported (changes sys.path), `SegModule/SegModule.py` line 16: `sys.path.insert(0, logic_thesis_dir)`
- **check**: Changes global state when imported (changes sys.path), `SegModule/SegModule.py` line 1268: `sys.path.insert(0, _testing_dir)`
- **check**: Changes global state when imported (changes environment variables), `SegModule/logic_thesis/preprocessing/preprocessing.py` line 10: `os.environ['LD_LIBRARY_PATH'] = "/home/felix/VTK-8.2.0/_install/lib:/home/felix/InsightToolkit-4.13.3/_install/lib"`
- **check**: Installs many packages (107 packages), `SegModule/logic_thesis/requirements.txt` line 1: `addict, ansible-cmdb, argparse, attrs, autocommand, batchgenerators, brotlipy, cached-property, certifi, cffi, charset-normalizer, cheroot, cherrypy, click, clo`
- **check**: Installs a package from a URL or git repository, `SegModule/logic_thesis/requirements.txt` line 49: `git+https://github.com/Project-MONAI/MONAI.git@07de215c`
- **note**: Git submodules, `.gitmodules`
- **note**: Code files no reviewer read (46 of 69 code files), `DosiModule/Testing/Python/DosiModuleTest.py`: `DosiModule/Testing/Python/DosiModuleTest.py, DosiModule/dosi_utils/delineate_logger.py, DosiModule/dosi_utils/dosimetry.py, DosiModule/dosi_utils/roi_masking.py`

## Found only when comments and documentation were hidden

A reviewer that saw the code without comments, docstrings or documentation raised these; the others did not. Prose that contradicts the code is a warning sign.

- **haiku-code** (major, medium confidence, quote verified) `SegModule/logic_thesis/dependencies_seg.py` line 42: The installer runs `python -m pip install <pkg>` into Slicer's shared Python for monai, timm, batchgenerators and others, with no version constraints. Some of these can declare torch as a dependency, which bypasses the PyTorch extension and can replace Slicer's torch. The index policy requires torch to come only through PyTorchUtils. The user is prompted, but the prompt does not warn about torch replacement.
  ```
  ("monai",             "monai",             None),
  ```
  Suggestion: Check the metadata of each package for torch requirements and install with --no-deps where needed, or exclude torch-pulling dependencies. Add version constraints, and never let pip change torch or other bundled packages. Document this in the dialog.

## Disagreements (start here)

### D1. Checkpoints loaded with pickle-capable torch.load, with an explicit weights_only=False first attempt
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (minor, medium confidence, quote verified) `SegModule/logic_thesis/test.py` line 518: 
  ```
  model_dict = torch.load(args.checkpoint, map_location=device, weights_only=False)
  except Exception as load_err:
      _log(f"[inference] Step 10b — weights_only=False failed ({load_err}), "
           "retrying with weights_only=True",
  ```
- **haiku** (major, medium confidence, quote partly verified) `SegModule/logic_thesis/test.py` line 518: The user chooses a model file through browseModelPath in SegModule.py, and that file is passed to torch.load. With weights_only=False, unpickling can run arbitrary code, so a checkpoint obtained from an untrusted source could execute code on the user's machine. The same unsafe pattern appears in logic_thesis/networks/get_model.py (torch.load(args.pretrained_weight)) and logic_thesis/networks/vtunet/vtunet.py (torch.load(pretrained_path, map_location=device)). This is a standard PyTorch pattern and the files are user-selected, so I do not rate it as blocking.
  ```
  model_dict = torch.load(args.checkpoint, map_location=device, weights_only=False)
  ...
  model_dict = torch.load(args.checkpoint, map_location=device, weights_only=True)
  ```
  Suggestion: Use weights_only=True by default. If a full pickle is required, warn the user and require explicit confirmation. Document that only trusted checkpoints should be loaded.
- haiku on re-check: **rating concern**: SegModule/logic_thesis/test.py:517-518 does try `torch.load(args.checkpoint, map_location=device, weights_only=False)` first. The `weights_only=True` retry at lines 519-525 runs only if that call raises, so the unpickling path is the default. The search also found the same pattern at test.py:664 (`torch.load(pretrained_pth)`), networks/get_model.py:97 and networks/vtunet/vtunet.py:75 and 1121, and run/run.py:244. I did not read those extra call sites. The checkpoint is user-selected, but checkpoints are often shared. Unpickling a malicious file can run code, and the rubric lists pickle on shared files as blocking. I rate it major rather than blocking because the file is a user-chosen model and the fix is a one-line change (`weights_only=True` first). deepseek's minor is too low given the explicit weights_only=False default. haiku's major is right on severity, though its non-blocking reasoning is weaker than the rubric's pickle criterion.
- flash-lite on re-check: **rating minor**: SegModule/logic_thesis/test.py lines 516-525 uses torch.load with weights_only=False first, falling back to weights_only=True. Verified in file.
- deepseek on re-check: **real: yes, major**: SegModule/logic_thesis/test.py:517-525 explicitly tries the unsafe path first: `model_dict = torch.load(args.checkpoint, map_location=device, weights_only=False)` and only falls back to `weights_only=True` after that fails. The checkpoint path comes from the user's browseModelPath field (SegModule/SegModule.py:677-694, passed as parameters['model_path'] into inference at SegModule.py:768-776), so a malicious .pt file would unpickle arbitrary code. Same pattern at logic_thesis/networks/get_model.py:97 and networks/vtunet/vtunet.py:75. I rate it major rather than blocking because loading a user-chosen checkpoint is the module's advertised function and the file is not fetched from the network by the extension; the fix is to try weights_only=True first and require explicit confirmation for the unsafe fallback.

### D2. README instructs users to install a frozen requirements file that downgrades Slicer-bundled packages and installs Qt-bundling OpenCV
partial; category environment; raised by flash-lite, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **flash-lite** (minor, high confidence, quote verified) `SegModule/logic_thesis/requirements.txt` line 54: SegModule/logic_thesis/requirements.txt pins and installs `opencv-python`, which bundles its own Qt libraries and can conflict with Slicer's bundled Qt/GUI framework. Slicer modules should rely on headless packages (`opencv-python-headless`) or Slicer's pre-installed packages when possible.
  ```
  opencv-python==4.5.5.64
  ```
  Suggestion: Use opencv-python-headless instead of opencv-python in requirements.txt.
- **haiku** (major, high confidence, quote verified) `SegModule/logic_thesis/requirements.txt` line 53: The file is a full pip-freeze with exact pins for numpy, scipy, SimpleITK, requests, certifi, gitpython, pydicom, and others. Running `pip install -r requirements.txt` in Slicer's Python, as the README instructs, would downgrade packages Slicer ships. opencv-python bundles its own Qt, and the git URL for MONAI requires network access. Other extensions and Slicer itself can break for any user who follows the instruction.
  ```
  numpy==1.21.5
  opencv-python==4.5.5.64
  ```
  Suggestion: Remove or replace the frozen file with a minimal, unpinned list that uses opencv-python-headless and no pins of Slicer-bundled packages. Update SegModule/logic_thesis/README.md so it does not recommend a full pip install into Slicer.
- haiku on re-check: **rating concern**: SegModule/logic_thesis/requirements.txt:53-54 reads `numpy==1.21.5` and `opencv-python==4.5.5.64`. Other lines pin scipy==1.7.3 (line 80), simpleitk==2.1.1.2 (line 86), requests==2.27.1 (line 77) and pydicom==2.3.0 (line 68). SegModule/logic_thesis/README.md:33 says `Once your environment set up, run the command: pip install -r requirements.txt`. The README is the documented route, and it points at Slicer's Python. The module's own installer does not do this: dependencies_seg.py uses `_PIP_DEPS_STANDARD` (lines 34-43), which lists only unpinned packages, so the downgrade risk comes from following the README. That still makes the documented instruction a shared-environment hazard under the rubric, so I rate it major and environment concern. flash-lite's minor understates this. Its headless-OpenCV point is valid but secondary.
- flash-lite on re-check: **rating minor**: SegModule/logic_thesis/requirements.txt lines 53-54 lists numpy==1.21.5 and opencv-python==4.5.5.64, which is a full pip freeze. Verified in file.
- deepseek on re-check: **real: yes, minor**: SegModule/logic_thesis/requirements.txt:53-54 does pin `numpy==1.21.5` and `opencv-python==4.5.5.64` (plus scipy==1.7.3, simpleitk==2.1.1.2, requests==2.27.1, pydicom==2.3.0, and a git URL at line 49), and SegModule/logic_thesis/README.md:33 says `pip install -r requirements.txt`. However this is the upstream research-repo README (it describes Ubuntu 20.04 / Python 3.10 / PyTorch 1.11, not Slicer), the extension's own README.md:88-96 tells users to use the in-module 'Install / Check dependencies' button instead, and requirements.txt is not listed in SegModule/CMakeLists.txt MODULE_PYTHON_SCRIPTS so it is not even installed with the extension. The extension's actual installer (logic_thesis/dependencies_seg.py:34-43, 248-253) installs unpinned packages, not this file. So the hazard is real but only for a user who manually follows the bundled research README; minor.

### D3. Segmentation inference runs on the GUI thread, freezing Slicer
single; category soundness; raised by deepseek; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote partly verified) `SegModule/SegModule.py` line 749: The three-phase pipeline described in the comment at lines 703-711 promises a worker thread, but the implementation calls `inference(...)` directly on the main thread. For a 3D sliding-window nnFormer/SwinUNETR inference on a clinical CT/MRI this means minutes of a fully frozen application with no way to cancel and Windows 'not responding' behaviour, despite the module displaying a progress bar. The docstring/comment contradicts the code, so users and maintainers will expect responsiveness that does not exist.
  ```
  # Phase 2: inférence directe dans le thread principal.
              # Slicer est gelé pendant ce temps — c'est voulu et attendu.
              _log.info("Starting inference (direct, no thread)...")
              import torch
  ```
  Suggestion: Run `inference(...)` in a `qt.QThread`/`slicer.util.createProgressDialog` worker and marshal only the result back to the main thread (as the comment already describes), or at minimum state in the UI that Slicer is blocked during inference.
- haiku on re-check: **rating concern**: SegModule/SegModule.py:705-707 says `Phase 2 - worker thread: PyTorch inference (NO Slicer / Qt calls).`, but lines 748-752 say `Phase 2: inférence directe dans le thread principal. Slicer est gelé pendant ce temps` and `_log.info("Starting inference (direct, no thread)...")`. Line 768 then calls `inference(...)` synchronously in `_run_process`. The code runs on the GUI thread with no cancel, so Slicer freezes for the full inference. The comment contradicts the code. The rubric asks for long work off the GUI thread or with progress, and this is soundness, not safety. I rate it major with soundness concern. deepseek's major severity is right. The 'no thread' design is deliberate, but the top-of-function comment still describes a worker thread.
- flash-lite on re-check: **rating concern**: SegModule/SegModule.py lines 752-768 runs inference synchronously on the main thread despite comments promising a worker thread. Verified in file.
- deepseek on re-check: **real: yes, major**: SegModule/SegModule.py:748-776: the comment block at lines 703-711 promises 'Phase 2 - worker thread: PyTorch inference (NO Slicer / Qt calls)' and 'A qt.QTimer polls a thread-safe queue every 300 ms', but the implementation says `# Phase 2: inférence directe dans le thread principal.` / `# Slicer est gelé pendant ce temps — c'est voulu et attendu.` and calls `result_info = inference(...)` directly on the GUI thread. There is no worker thread, no QTimer polling, and no cancellation path, so a multi-minute 3D sliding-window inference freezes Slicer while the progress bar (lines 719-723) is shown. Real and a clear Slicer-convention violation; major as a soundness defect, not a safety issue.

### D4. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, minor, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern
- haiku on re-check: **rating concern**: My safety rating follows D1, which is real and major. It rests on the pickle-capable torch.load default at SegModule/logic_thesis/test.py:518. I found no network exfiltration, and the install path in SegModule/SegModule.py:369-380 asks the user for confirmation before pip installs. I did not check that every caller respects this. deepseek's minor understates D1. flash-lite's ok misses the default-to-unpickle path. haiku's concern matches. Overall: concern.
- flash-lite on re-check: **rating minor**: Safety rating minor reflecting D1 pattern with user-selected model weights.
- deepseek on re-check: **rating concern**: Safety findings: the weights_only=False-first checkpoint load (SegModule/logic_thesis/test.py:517-525) is a major finding, which supports 'concern'. I found no data transmission, no network server, no telemetry, no credential handling, and no deletion of user files in the code I read (SegModule/SegModule.py, logic_thesis/dependencies_seg.py, logic_thesis/test.py, requirements.txt, README.md).

### D5. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, concern, concern)**
Ratings: deepseek concern, flash-lite ok, haiku concern
- haiku on re-check: **rating concern**: Environment concern follows D2: README.md:33 tells users to run `pip install -r requirements.txt` in Slicer's environment, and that file pins numpy==1.21.5 and opencv-python==4.5.5.64 (requirements.txt:53-54). The module's own auto-install (dependencies_seg.py:34-43, SegModule.py:369-380) installs unpinned packages with user confirmation. I did not check the torch path (_install_torch_via_pytorch_utils, dependencies_seg.py:258) or whether a MONAI git install runs from code. I rate environment concern. flash-lite's ok overlooks the documented downgrade instruction.
- flash-lite on re-check: **rating concern**: Environment rating concern reflecting the frozen requirements file referencing Slicer-bundled versions and Qt-bundling OpenCV.
- deepseek on re-check: **rating concern**: SegModule/logic_thesis/dependencies_seg.py:277-306 `ensure_dependencies_on_first_run` runs `install_dependencies` automatically on first launch (flag in QSettings), and line 215 calls `torchLogic.installTorch(askConfirmation=False)`. The pip step (lines 34-43, 248-253) installs unpinned `monai`, `timm`, `batchgenerators`, `pandas`, `matplotlib` into Slicer's Python before the torch step, and monai/timm declare torch as a dependency, so pip can pull torch from PyPI rather than through PyTorchUtils. That is a major environment finding, so 'concern'. The frozen requirements.txt (D2) is a secondary, minor contributor since the extension does not install it.

### D6. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, minor, concern)**
Ratings: deepseek concern, flash-lite ok, haiku minor
- haiku on re-check: **rating concern**: Soundness concern follows D3 (real, major): the inference runs synchronously on the GUI thread at SegModule/SegModule.py:752-776, and the comment at lines 705-707 says it runs on a worker thread. I did not read the rest of _apply_result (after line 830), create_temp_dataset_structure, or the inference internals, so I cannot confirm other soundness issues. haiku's minor understates the freeze and the contradicting comment. flash-lite's ok overlooks it. Overall: concern.
- flash-lite on re-check: **rating minor**: Soundness rating minor reflecting main-thread inference freezing GUI.
- deepseek on re-check: **rating concern**: Soundness: the GUI-thread inference with a comment/docstring that contradicts the code (SegModule/SegModule.py:703-711 vs 748-776) is a major finding, and the module shows a progress bar it cannot update during inference. I did not audit the numerical/registration/dosimetry code, so this rating is based on the SegModule pipeline only.


## Findings all reviewers agree on

### Committed requirements.txt pins/downgrades packages Slicer bundles and pulls MONAI from a git commit
major; environment; raised by deepseek, flash-lite, haiku
- **deepseek** (major, high confidence, quote partly verified) `SegModule/logic_thesis/requirements.txt` line 9: This file is the pinned environment of the original thesis code (107 packages, including a `git+https://github.com/Project-MONAI/MONAI.git@​07de215c` line at :49). It is not referenced by any module code (only by SegModule/logic_thesis/README.md:33), but it sits in the installed source tree next to a documented workflow and pins numpy==1.21.5, scipy==1.7.3, simpleitk==2.1.1.2, certifi, charset-normalizer and opencv-python (which bundles its own Qt). Anyone following that README inside a Slicer environment would downgrade Slicer's bundled numpy/scipy/SimpleITK and break other extensions. The runtime installer in dependencies_seg.py:34-43 does not use this file and installs only nibabel/medpy/pandas/batchgenerators/matplotlib/pyyaml/timm/monai, so the concrete harm today is limited to users who run the documented pip command.
  ```
  certifi==2021.10.8
  charset-normalizer==2.0.4
  gitpython==3.1.27
  opencv-python==4.5.5.64
  numpy==1.21.5
  ```
  Suggestion: Delete SegModule/logic_thesis/requirements.txt (or convert it to an unpinned, training-only environment file outside the installed tree) and remove the `pip install -r requirements.txt` instruction from SegModule/logic_thesis/README.md, or clearly label it as not for use inside Slicer.
- **flash-lite** (minor, high confidence, quote partly verified) `SegModule/logic_thesis/requirements.txt` line 9: SegModule/logic_thesis/requirements.txt strictly pins several packages that Slicer bundles or manages (such as certifi, charset-normalizer, gitpython), which can cause conflicts or downgrade packages in Slicer's shared Python environment if installed via pip without care.
  ```
  certifi==2021.10.8
  charset-normalizer==2.0.4
  gitpython==3.1.27
  ```
  Suggestion: Relax or remove strict version pins for packages bundled by Slicer.
- **haiku** (minor, high confidence, quote partly verified) `SegModule/logic_thesis/requirements.txt` line 9: These are the mechanical flags. The lines are part of the same stale freeze file described above. The installer in dependencies_seg.py does not read this file, so the pins are not applied automatically. Their risk is through the documented manual install. This looks like a careless pip-freeze dump rather than deliberate behaviour.
  ```
  certifi==2021.10.8
  charset-normalizer==2.0.4
  gitpython==3.1.27
  ```
  Suggestion: Delete the freeze file or prune it to the few packages not already bundled.

### LD_LIBRARY_PATH overwritten with hard-coded developer paths at module import
minor; environment; raised by deepseek, flash-lite, haiku
- **deepseek** (minor, high confidence, quote verified) `SegModule/logic_thesis/preprocessing/preprocessing.py` line 10: Importing this file replaces the whole LD_LIBRARY_PATH with paths that exist only on the original developer's machine, which would break library resolution for Slicer and any extension spawned afterwards in the same process. In practice the file is not imported by the Slicer modules (SegModule.py uses preprocessing_sitk instead), so the practical impact is low, but it is left-over thesis code inside the installed package and would take effect for anyone who imports logic_thesis.preprocessing.preprocessing or runs its subprocess-based helpers.
  ```
  os.environ['LD_LIBRARY_PATH'] = "/home/felix/VTK-8.2.0/_install/lib:/home/felix/InsightToolkit-4.13.3/_install/lib"
  clitk_tools = "/home/felix/clitk_private/_install/bin"
  ```
  Suggestion: Remove the hard-coded os.environ assignment and clitk_tools path, or move this script out of the installed package tree.
- **flash-lite** (minor, high confidence, quote verified) `SegModule/logic_thesis/preprocessing/preprocessing.py` line 10: SegModule/logic_thesis/preprocessing/preprocessing.py modifies `os.environ['LD_LIBRARY_PATH']` upon import pointing to a hardcoded local developer path (`/home/felix/...`). While this script is part of standalone offline thesis scripts rather than the Slicer module runtime, mutating global environment variables with developer-specific paths is poor practice.
  ```
  os.environ['LD_LIBRARY_PATH'] = "/home/felix/VTK-8.2.0/_install/lib:/home/felix/InsightToolkit-4.13.3/_install/lib"
  ```
  Suggestion: Remove or guard hardcoded local paths in standalone preprocessing scripts.
- **haiku** (minor, high confidence, quote verified) `SegModule/logic_thesis/preprocessing/preprocessing.py` line 10: Importing this module overwrites LD_LIBRARY_PATH for the whole Slicer process with paths that exist only on the author's machine. This can break native library loading for Slicer and other extensions. I checked the import graph: SegModule.py imports preprocessing_sitk, not preprocessing.py, so the effect is limited to code that imports this file, and I did not trace every such path. The line looks like a leftover from a development script, not concealed behaviour.
  ```
  os.environ['LD_LIBRARY_PATH'] = "/home/felix/VTK-8.2.0/_install/lib:/home/felix/InsightToolkit-4.13.3/_install/lib"
  clitk_tools = "/home/felix/clitk_private/_install/bin"
  ```
  Suggestion: Delete the environment assignment and the clitk path. Move any needed library configuration into the user's environment or a documented setup step.


## Findings from some reviewers

### Catalog entry pins a moving branch while review names a fixed commit
minor; packaging; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) `DelineateLiverSIRT.json` line 11: The catalog entry uses `"scm_revision": "master"`, so the code built by the index is whatever the branch tip is at build time, while this review covers the state described in the submission (commit e76b2b159f05714dd2a8ce4ffc37897f4fd9678d). Future changes to that branch are not covered by this review; I could not verify from the repository contents that the named commit is the current tip.
  ```
  "scm_url": "https://gitlab.in2p3.fr/iftim/public-projects/SlicerDelineateLiverSIRT.git",
    "tier": 1
  ```
  Suggestion: Optionally use a tag or commit for reproducibility; branch tracking is allowed by policy but reviewers should note what was actually inspected.
- **haiku** (minor, high confidence, quote verified) `DelineateLiverSIRT.json` line 10: The index will build whatever is on master at build time. The reviewed commit (e76b2b1) is not what the catalog builds. This is allowed by policy but means the approved source can change without review.
  ```
  "scm_revision": "master",
  ```
  Suggestion: Pin scm_revision to the reviewed commit, or accept that the entry tracks master.

### Clinical decision-support tool without an explicit not-for-clinical-use statement
minor; utility; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) `README.md` line 5: The extension performs AI segmentation and dose calculation that could influence patient treatment, but the README gives no regulatory status, no statement that it is not a medical device / not for clinical use, and no validation metrics for the shipped model (only a pointer to a published paper). Users in a clinical setting have no basis to judge the appropriate level of supervision. This is a documentation/maturity point, not a code defect.
  ```
  DELINEATE is a clinical decision-support extension for nuclear medicine, designed to support liver tumour treatment workflows using SPECT/CT or PET/CT imaging. It provides three tightly integrated modules covering AI-based segmentation, image registration, and patient-specific dosimetry — all accessible from a single 3D Slicer interface.
  ```
  Suggestion: Add a short 'Research use only / not a medical device' disclaimer and reference the validation study and its limitations for the model weights distributed in the demo package.

### Dependency check fired by a 500 ms timer on every widget instantiation, errors silently swallowed
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) `DosiModule/DosiModule.py` line 281: DosiModule (and SegModule.py:309) schedule a dependency check/install prompt half a second after the widget is constructed, i.e. every time the module panel is opened. The check re-runs find_spec on all packages and, if anything is missing, pops a modal confirmation dialog; the exception handler then hides the progress bar and re-enables the button, so a failed install is reported only in the log. Combined with the bare `except: pass` around the logic_thesis imports in SegModule.py:116-117, users can end up with a module that loads but cannot run, without a clear diagnostic.
  ```
  qt.QTimer.singleShot(500, self._auto_install_deps)
  ```
  Suggestion: Run the check once per session (the QSettings flag already exists), and replace the bare except at SegModule.py:116 with logging of the failing import so the UI can report which dependency is missing.

### Dependency installer runs unpinned pip installs into Slicer's environment
minor; safety; raised by haiku
- **haiku** (minor, medium confidence, quote partly verified) `SegModule/logic_thesis/dependencies_seg.py` line 99: Installs run only after the user confirms (confirmYesNoDisplay in SegModule.py). Torch is handled through PyTorchUtils, which is the correct path. Still, pip installs are unpinned and go into the shared Slicer environment, so they can downgrade or upgrade shared packages. The same pattern is in dependencies_dosi.py and dependencies_rec.py.
  ```
  cmd = [python_exe, "-m", "pip", "install", package, "--quiet"]
  ...
  result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
  ```
  Suggestion: Install into a dedicated environment or pin the versions that are verified to work with Slicer's bundled packages.

### Modules modify sys.path at import with generic names, and SegModule imports a module named 'test'
minor; environment; raised by haiku
- **haiku** (minor, medium confidence, quote verified) `SegModule/SegModule.py` line 14: Inserting directories at the front of sys.path makes top-level names such as 'test', 'utils' and 'config' resolve to this extension's files for the rest of the Slicer process. The name 'test' can shadow the standard-library package. The same pattern is in DosiModule/DosiModule.py:38-39 and RegModule/RegModule.py:39-40. Line 767 (`from test import inference`) depends on this shadowing.
  ```
  logic_thesis_dir = os.path.join(current_dir, "logic_thesis")
  if logic_thesis_dir not in sys.path:
      sys.path.insert(0, logic_thesis_dir)
  ```
  Suggestion: Use package-qualified imports (for example `from DELINEATE.logic_thesis.test import inference`) and avoid inserting generic names into sys.path.

### Package pins in requirements-ci and the frozen file are inconsistent with the runtime dependency list
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) `SegModule/requirements-ci.txt` line 2: The CI file requires numpy>=1.24 and SimpleITK>=2.3, while the frozen logic_thesis/requirements.txt pins numpy==1.21.5 and simpleitk==2.1.1.2. Neither the CI nor the installer validates the combination. This makes it unclear which environment was tested.
  ```
  numpy>=1.24
  SimpleITK>=2.3
  pydicom>=2.4
  ```
  Suggestion: Maintain a single, tested dependency specification and state the Slicer version it targets.

### PyTorch CUDA reinstall/uninstall logic in the Seg dependency manager
minor; environment; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) `SegModule/logic_thesis/dependencies_seg.py` line 204: Torch is correctly installed via PyTorchUtils (no pip_install("torch"), consistent with EXTENSION_DEPENDS PyTorch), but when a GPU is present and the installed torch is CPU-only, the code uninstalls the user's torch and reinstalls without any additional confirmation (installTorch(askConfirmation=False) at :215). The user has confirmed a generic dependency install beforehand, yet this replaces an existing working torch installation, potentially re-downloading several GB and disturbing other extensions' environment.
  ```
  if _has_nvidia_gpu() and not _torch_has_cuda():
              _log.info("GPU detected but PyTorch is CPU-only — reinstalling with CUDA support...")
              if progress_callback:
                  progress_callback("Reinstalling PyTorch with CUDA support...", 50)
              torchLogic.uninstallTorch()
  ```
  Suggestion: Ask the user explicitly before uninstalling/reinstalling torch, and let PyTorchUtils decide (it already selects CUDA when a GPU is available).

### Training-only code imported by inference path is not installed by CMake
minor; packaging; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) `SegModule/CMakeLists.txt` line 33: logic_thesis/test.py imports logic_thesis.run.run (:69), which imports evaluation.evaluator, loaders_and_transforms, networks.get_model, utils.custom_sliding_window_inference and utils.utils (run/run.py:32-36), and run/run.py:174/267 import optimizer_and_scheduler.optimizer and loss.loss. The CMake install list covers none of loss/, optimizer_and_scheduler/, result_analysis/, bayes/, idr_torch_variables/, preprocessing/create_json.py or logic_thesis/train.py. It works only because SegModule.py:14-16 puts logic_thesis/ on sys.path so those files are reachable on disk; any packaging that installs only the declared SCRIPTS (or a wheel/zip distribution) breaks inference with ImportError. Conversely, committing code that is never installed means the tested set of files differs from the shipped set.
  ```
  logic_thesis/preprocessing/preprocessing_sitk.py
      logic_thesis/run/run.py
      logic_thesis/utils/__init__.py
      logic_thesis/utils/utils.py
      logic_thesis/utils/image_gesture.py
  ```
  Suggestion: Either add every imported sub-package (loss/, optimizer_and_scheduler/, and their __init__.py) to MODULE_PYTHON_SCRIPTS, or remove the unused training/evaluation imports from the inference path.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Extension is honest in intent — no hidden network activity, no obfuscation, Apache-2.0 license present, CMake/EXTENSION_DEPENDS consistent with the catalog entry (SlicerRT, PETDICOMExtension, PyTorch), and PyTorch is installed through PyTorchUtils as the policy requires. But several real problems: a committed requirements.txt pins/downgrades packages Slicer bundles (numpy 1.21.5, scipy 1.7.3, SimpleITK 2.1.1.2, opencv-python, certifi, charset-normalizer) and pulls MONAI from a git commit, and preprocessing.py overwrites LD_LIBRARY_PATH at import with hard-coded /home/felix paths. SegModule runs inference on the GUI thread (explicitly acknowledged in comments) and loads user checkpoint files with weights_only=False. Review incomplete on two points: the catalog's scm_revision "master" vs. the commit given, and network/data-transmission behaviour of training-only code (wandb/sentry in requirements).
Not checked: Could not resolve the GitLab repository or the commit e76b2b159f05714dd2a8ce4ffc37897f4fd9678d (no network access); all findings are from the file contents provided/read in this snapshot.; Did not read the remaining module sources in depth: DosiModule/dosi_utils/dosimetry.py, roi_masking.py, segmentation.py, RegModule/rec_utils/Recalage.py, export_RegModule.py, export_rtstruct.py, metrics_integration.py, and most network/loader files; a hidden issue there cannot be excluded.; Did not verify that all files listed in SegModule/CMakeLists.txt (e.g. Resources/UI/SegModule.ui, Resources/Icons/Screenshot_SegModule.png) exist, since binary/resource listings were only partially visible.; Training-only code (train.py, optimisation.py, bayes/bayes_search.py) uses wandb and requirements.txt lists sentry-sdk; I did not verify whether any of that runs during normal inference, so possible outbound telemetry from those scripts is unassessed.; Did not check the .gitlab-ci.yml, .gitmodules or Developers.md/User_Manuel.md in detail, nor the demo package contents (model weights licensing/provenance).; Did not verify runtime behaviour of the dependency installers (pip subprocess calls) on any platform.
Questions for the author: Is SegModule/logic_thesis/requirements.txt used by any code path in the extension? If not, can it and the README instruction to run `pip install -r requirements.txt` be removed or clearly marked as not for Slicer?; Can the checkpoint loading in SegModule/logic_thesis/test.py use weights_only=True first (with an explicit user prompt before falling back to weights_only=False)?; Can inference be moved off the GUI thread as the module's own comments describe, so Slicer stays responsive and the run can be cancelled?; Why does the dependency manager uninstall and reinstall torch without an explicit confirmation when a GPU is detected?; Does the catalog entry need to stay on `master`, and which commit was actually reviewed/tested?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
DelineateLiverSIRT is a comprehensive 3D Slicer extension for liver SIRT clinical workflows, integrating AI-based segmentation, segmentation-based multimodal image registration, and LDM/VDK dosimetry. The code is well-structured, follows Slicer conventions, provides extensive unit tests and documentation, and handles optional dependencies cleanly. Minor packaging points (such as strict version pins and opencv-python in requirements.txt) do not block usage, as dependency installation is user-prompted. 🟢 Recommend merge
Not checked: Execution of PyTorch training/inference workflows and full DICOM dataset roundtrips in an active Slicer instance with GPU hardware.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I found no concealed or malicious behaviour, no telemetry, and no data transmission. The main problems are environmental and packaging-related. SegModule/logic_thesis/README.md tells users to run `pip install -r requirements.txt`, and that frozen file pins numpy 1.21.5, scipy 1.7.3, opencv-python (a Qt-bundling wheel) and a MONAI git URL, which would damage a Slicer environment. A hardcoded developer path sets LD_LIBRARY_PATH at import. Checkpoints are loaded with torch.load, including a weights_only=False path. The Apache-2.0 license is present. Overall this needs fixes before it is offered to users. I could not run anything, so the packaging assessment rests on file reading only.
Not checked: I did not run the extension, its CI, or any installer. The findings come from reading the files only.; I did not verify that every Python file imported at runtime is listed in the CMake MODULE_PYTHON_SCRIPTS lists, or that the files exist.; I did not read the full SegModule.py inference flow, Recalage.py, Segmentation.py, export modules, or the dosimetry code in detail. These were listed as not included.; I did not check the licences of the bundled network code under logic_thesis/networks or of any pretrained weights, which are not in the repository.; I did not fetch the remote git source at e76b2b1 or verify that the revision exists.; I did not check the clinical-use disclaimer or the validation data for the segmentation network beyond the README.
Questions for the author: Should SegModule/logic_thesis/requirements.txt be removed, or is it meant for a standalone research environment? If the latter, please say so in the README and keep it out of Slicer.; Why does preprocessing.py set LD_LIBRARY_PATH to /home/felix paths at import? Is this module needed in the shipped extension?; Is a fallback to weights_only=False needed for the shipped checkpoints? If so, which checkpoints require it?; Can you pin scm_revision to the reviewed commit and confirm which Slicer version the extension targets?

