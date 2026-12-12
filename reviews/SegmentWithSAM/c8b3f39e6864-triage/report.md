# AI review: SegmentWithSAM

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/mazurowski-lab/SlicerSegmentWithSAM at commit `c8b3f39e6864a466bb7519aa453c723a95b51b85`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-05T02:48:34Z; cost $0.06

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | ok | concern |
| environment | blocking | concern | blocking |
| packaging | concern | ok | concern |
| license | unknown | ok | ok |
| soundness | concern | concern | concern |
| utility | minor | ok | ok |
| **overall** | needs fixes | needs fixes | needs fixes |

## What each reviewer says the extension does

- **deepseek**: SegmentWithSAM lets a 3D Slicer user interactively segment medical images slice-by-slice by clicking positive/negative prompt points or boxes, using Meta's SAM and SAM 2 models, and can propagate a mask through the rest of the volume with SAM 2's video predictor. It targets researchers who want fast, prompt-driven annotation inside Slicer.
- **flash-lite**: SegmentWithSAM integrates the Segment Anything Model (SAM) and Segment Anything Model 2 (SAM 2) into 3D Slicer for interactive medical image segmentation.
- **haiku**: SegmentWithSAM is a 3D Slicer scripted module that runs Meta's Segment Anything (SAM v1) and SAM 2 models to produce 2D/3D segmentation masks from point and box prompts, for medical image annotation research. It is intended for researchers using Slicer's Segment Editor; the module downloads model checkpoints and installs Python dependencies on first use.

## Disagreements (start here)

### D1. Unpinned PyTorch installed via pip outside the PyTorch extension
partial; category environment; raised by flash-lite, haiku; outcome after cross-examination: **not re-checked**
- **flash-lite** (major, high confidence, quote verified) [`SegmentWithSAM/SegmentWithSAM.py:251`](https://github.com/mazurowski-lab/SlicerSegmentWithSAM/blob/c8b3f39e6864a466bb7519aa453c723a95b51b85/SegmentWithSAM/SegmentWithSAM.py#L251): 
  ```
                  torch = torchLogic.installTorch(
                      askConfirmation=True,
                      forceComputationBackend="cu117",
                      torchVersionRequirement=f">={minimumTorchVersion}",
                      torchvisionVersionRequirement=f">={minimumTorchVisionVersion}",
                  )
  ```
  Suggestion: Use torchLogic.installTorch() without forceComputationBackend="cu117" or let PyTorchUtils handle backend selection to avoid forcing a specific CUDA version or breaking compatibility.
- **haiku** (blocking, high confidence, quote verified) [`SegmentWithSAM/SegmentWithSAM.py:259`](https://github.com/mazurowski-lab/SlicerSegmentWithSAM/blob/c8b3f39e6864a466bb7519aa453c723a95b51b85/SegmentWithSAM/SegmentWithSAM.py#L259): On platforms other than Windows/Linux (i.e. macOS), the module calls pip_install directly for torch, bypassing the PyTorch extension's install logic. This is the pattern the index policy requires be rejected: it changes the shared Slicer Python environment for every user of the Slicer install, and the unpinned install can replace or conflict with the torch that the PyTorch extension manages.
  ```
  else:
                  slicer.util.delayDisplay("PyTorch Python package is required. Installing... (it may take several minutes)")
                  slicer.util.pip_install("torch torchvision torchaudio")
  ```
  Suggestion: Remove the direct pip torch install and use PyTorchUtilsLogic.installTorch (with version requirements) for all platforms, or fail with a clear message if torch is missing.

### D2. Cloning repository and moving folders at runtime in module setup
partial; category soundness; raised by flash-lite, haiku; outcome after cross-examination: **not re-checked**
- **flash-lite** (major, high confidence, quote verified) [`SegmentWithSAM/SegmentWithSAM.py:224`](https://github.com/mazurowski-lab/SlicerSegmentWithSAM/blob/c8b3f39e6864a466bb7519aa453c723a95b51b85/SegmentWithSAM/SegmentWithSAM.py#L224): 
  ```
          if not os.path.exists(self.resourcePath("UI") + "/../../../sam2_configs"):
              copyFolder = self.resourcePath("UI") + "/../../../repo_copy"
              os.makedirs(copyFolder)
              git.Repo.clone_from("https://github.com/mazurowski-lab/SlicerSegmentWithSAM.git", copyFolder)
              shutil.move(copyFolder + "/sam2", self.resourcePath("UI") + "/../../../sam2")
              shutil.move(copyFolder + "/sam2_configs", self.resourcePath("UI") + "/../../../sam2_configs")
  ```
  Suggestion: Package python code and configuration files properly inside the extension directory during build/packaging rather than cloning the GitHub repository dynamically at runtime.
- **haiku** (major, high confidence, quote verified) [`SegmentWithSAM/SegmentWithSAM.py:224`](https://github.com/mazurowski-lab/SlicerSegmentWithSAM/blob/c8b3f39e6864a466bb7519aa453c723a95b51b85/SegmentWithSAM/SegmentWithSAM.py#L224): The sam2 code is not installed by CMake. On first widget creation the module clones the GitHub repo's default branch (not a pinned revision) into a temp folder and moves sam2/ and sam2_configs/ into the extension tree. The code that gets loaded is therefore whatever is on 'main' at that moment, not the reviewed commit, and the clone runs without user confirmation. Failure of the clone or move leaves a partial install.
  ```
  if not os.path.exists(self.resourcePath("UI") + "/../../../sam2_configs"):
              copyFolder = self.resourcePath("UI") + "/../../../repo_copy"
              os.makedirs(copyFolder)
              git.Repo.clone_from("https://github.com/mazurowski-lab/SlicerSegmentWithSAM.git", copyFolder)
  ```
  Suggestion: Package sam2/ and sam2_configs/ through CMake (install them as Python files of the module), so the code shipped is the code reviewed; drop the runtime clone. If a runtime fetch is kept, pin a commit SHA and ask for confirmation first.

### D3. opencv-python installed instead of opencv-python-headless
single; category environment; raised by haiku; outcome after cross-examination: **not re-checked**
- **haiku** (major, high confidence, quote verified, other lines) [`SegmentWithSAM/SegmentWithSAM.py:214`](https://github.com/mazurowski-lab/SlicerSegmentWithSAM/blob/c8b3f39e6864a466bb7519aa453c723a95b51b85/SegmentWithSAM/SegmentWithSAM.py#L214): opencv-python ships its own Qt libraries, which can conflict with Slicer's bundled Qt when imported in the same process. The package is installed into Slicer's shared environment for all users once the module is opened.
  ```
  try:
                  import cv2
              except ModuleNotFoundError:
                  slicer.util.pip_install("opencv-python")
  ```
  Suggestion: Use opencv-python-headless, or avoid cv2 entirely (cv2.cvtColor and connectedComponents are easily replaced with numpy/SimpleITK/skimage).

### D4. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D5. Rating of packaging
rating dispute; category packaging; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern


## Findings from some reviewers

### Global VTK warning display disabled
minor; environment; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`SegmentWithSAM/SegmentWithSAM.py:90`](https://github.com/mazurowski-lab/SlicerSegmentWithSAM/blob/c8b3f39e6864a466bb7519aa453c723a95b51b85/SegmentWithSAM/SegmentWithSAM.py#L90): vtk.vtkObject.GlobalWarningDisplayOff() silences VTK warnings process-wide, including for other Slicer modules and extensions, for as long as this module's widget has been constructed.
  ```
  vtk.vtkObject.GlobalWarningDisplayOff()
  ```
  Suggestion: Remove this call, or scope it to the operations that need it, and restore the previous state afterward.

### Heavy setup and network work performed in widget constructor
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`SegmentWithSAM/SegmentWithSAM.py:92`](https://github.com/mazurowski-lab/SlicerSegmentWithSAM/blob/c8b3f39e6864a466bb7519aa453c723a95b51b85/SegmentWithSAM/SegmentWithSAM.py#L92): SegmentWithSAMWidget.__init__ shows dialogs, downloads gigabytes of checkpoints, clones a repo, and installs packages. Errors raised here, including network failures, surface as widget-construction failures rather than user-facing messages, and the operations block the GUI thread.
  ```
  slicer.util.warningDisplay(
              "Please note that this software is developed for research purposes and is not intended for clinical use yet. Users should exercise caution and are advised against employing it immediately in clinical or medical settings."
          )
  ```
  Suggestion: Move dependency and checkpoint setup out of __init__ into an explicit setup step (e.g. on first segmentation request) with progress reporting and error handling.

### Package installs without user confirmation
minor; environment; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`SegmentWithSAM/SegmentWithSAM.py:214`](https://github.com/mazurowski-lab/SlicerSegmentWithSAM/blob/c8b3f39e6864a466bb7519aa453c723a95b51b85/SegmentWithSAM/SegmentWithSAM.py#L214): matplotlib, tqdm, and opencv-python are installed into Slicer's Python environment with no prompt, and gitpython (line 217) is installed the same way. Users who never intend to run segmentation still get these packages installed globally when the module widget is first created.
  ```
  try:
              import git
          except ModuleNotFoundError:
              slicer.util.pip_install("gitpython")
  ```
  Suggestion: Ask the user before installing any package (as is done for segment-anything, hydra, and ninja) and check installation only when the user starts segmenting.

### Unsafe pickle deserialization of cached features
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`SegmentWithSAM/SegmentWithSAM.py:1248`](https://github.com/mazurowski-lab/SlicerSegmentWithSAM/blob/c8b3f39e6864a466bb7519aa453c723a95b51b85/SegmentWithSAM/SegmentWithSAM.py#L1248): Feature caches are written with pickle.dump and read back with pickle.load. The files live in the extension's own folders, so an attacker needs local write access to exploit this, but a planted or corrupted .pkl file will execute arbitrary code when the user starts segmentation.
  ```
  with open(self.featuresFolder + "/" + f"slice_{currentSliceIndex}_features.pkl", "rb") as f:
                    if "SAM-2" in self.modelName:
                        self.sam._features = pickle.load(f)
                    else:
                        self.sam.features = pickle.load(f)
  ```
  Suggestion: Store the features as .npy/.npz (torch.save with weights_only=True, or numpy) and load them without pickle.

### np.ptp is removed in NumPy 2.x
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`SegmentWithSAM/SegmentWithSAM.py:1032`](https://github.com/mazurowski-lab/SlicerSegmentWithSAM/blob/c8b3f39e6864a466bb7519aa453c723a95b51b85/SegmentWithSAM/SegmentWithSAM.py#L1032): np.ptp as a free function was removed in NumPy 2.0. The slice normalization breaks on newer NumPy builds, which Slicer versions may ship, and fails only when segmentation features are computed.
  ```
  image = (255 * (image - np.min(image)) / np.ptp(image)).astype(np.uint8)
  ```
  Suggestion: Use (image.max() - image.min()) and guard against division by zero for constant slices.

### Checkpoint downloads are checksum-verified and confirmation-gated
info; safety; raised by haiku
- **haiku** (info, high confidence, quote verified) [`SegmentWithSAM/SegmentWithSAM.py:102`](https://github.com/mazurowski-lab/SlicerSegmentWithSAM/blob/c8b3f39e6864a466bb7519aa453c723a95b51b85/SegmentWithSAM/SegmentWithSAM.py#L102): Model weights come from dl.fbaipublicfiles.com (Meta's official host) with SHA256 values embedded, and each download is preceded by a user confirmation. This is the expected pattern and does not exfiltrate data.
  ```
  if not os.path.exists(self.checkpointFolder + "sam_vit_h_4b8939.pth"):
              if slicer.util.confirmOkCancelDisplay(
                  "Would you like to use SAM (ViT-H) checkpoint (2.38 GB)? Click OK to install it now!"
              ):
  ```
  Suggestion: None required.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
The extension is a genuine, documented SAM/SAM 2 integration with checksum-verified model downloads and a clinical-use disclaimer. However, it installs packages into Slicer's shared Python environment without asking (including `opencv-python`, which bundles its own Qt, and `torch` via plain pip on macOS instead of PyTorchUtils), and it clones its own GitHub repository at runtime and executes the fetched `sam2` package, so the code that runs is not the reviewed revision. The `sam2` package is also not installed by CMake, so the runtime clone is load-bearing. I could not read LICENSE, so distribution permission is unverified.

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): needs fixes
SegmentWithSAM is a 3D Slicer extension that integrates the Segment Anything Model (SAM and SAM 2) for interactive medical image segmentation. While the metadata, catalog entry, and CMake configuration are well-structured, the module has major soundness and environment concerns: it attempts to clone its own repository from GitHub at runtime (`git.Repo.clone_from`) if certain folders are missing, installs several third-party Python packages via `pip_install` at runtime, and forces `forceComputationBackend="cu117"` when installing PyTorch via PyTorchUtils. These runtime dependencies and dynamic git cloning should be cleaned up by bundling the required python modules properly through CMake and avoiding hardcoded CUDA backend overrides.
Not checked: Full execution of GUI logic and interactive segmentation workflows in 3D Slicer.
Questions for the author: Why are sam2 source files and setup.py cloned from GitHub at runtime instead of being packaged in the extension?

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
No malicious behavior found. Model checkpoints are fetched from Meta's public servers with SHA256 checks and user confirmation. The main problems are environment and packaging: the module pip-installs an unpinned torch on non-Windows/Linux, installs non-headless opencv-python (bundles Qt), and clones the GitHub 'main' branch at runtime to obtain the sam2 package, which CMake does not install. Also, pip installs of matplotlib/tqdm/opencv run without confirmation, and pickle.load is used on local cache files. Needs fixes before it is offered to users.
Not checked: The sam2 model code (sam2_image_predictor.py, sam2_video_predictor.py, automatic_mask_generator.py, modeling/sam/*, backbones/hieradet.py, image_encoder.py) was not read; only the listed sam2 utility and base modules were inspected.; The full LICENSE text beyond lines 1-30 and the licensing of the downloaded SAM/SAM2 checkpoints were not verified in detail.; The SampleData.downloadFileIntoCache checksum enforcement was assumed from its use, not verified against Slicer source.; Remote source at the catalog scm_revision 'main' was not resolved to a commit; this review relies on the files provided in the submission.; Runtime behavior was not executed; no Slicer instance, network access, or GPU was used.; Runtime cleanup via os.remove on the frames, slices, and features folders (lines 353, 999, 1019) was only noted, not traced to confirm it stays inside the extension directory.
Questions for the author: Why is torch installed with a direct pip call on non-Windows/Linux platforms instead of through PyTorchUtils.installTorch?; Can sam2/ and sam2_configs/ be installed by CMake so that the code loaded is the reviewed commit, instead of being cloned from 'main' at runtime?; Can the catalog scm_revision be pinned to a specific commit rather than 'main'?; Would opencv-python-headless be acceptable in place of opencv-python?

