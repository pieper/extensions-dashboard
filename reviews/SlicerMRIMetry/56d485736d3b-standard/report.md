# AI review: SlicerMRIMetry

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/DrAndrey75/SlicerMRIMetry.git at commit `56d485736d3b73edab993a92d88b1b8a6c39c632`
- Context: pull request 2486 to the Extensions Index
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2027-01-01T03:19:32Z; cost $0.12

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | minor |
| environment | concern | ok | minor |
| packaging | ok | ok | ok |
| license | ok | ok | ok |
| soundness | concern | ok | minor |
| utility | minor | ok | ok |
| **overall** | needs fixes | no concerns | minor issues |

## What each reviewer says the extension does

- **deepseek**: A 3D Slicer scripted module (Quantification category) that computes shoulder MRI morphometry — humeral head, glenoid version/inclination, subluxation, AHD, acromion shape, Y-view muscle metrics, Goutallier/GFDI proxies and volumes — from an existing multi-class segmentation (shoulder_master_v3, labels 0–37), optionally running segmentation through a user-supplied MONAI Label server or a local nnU-Net v2 model. It targets researchers and radiologists doing shoulder morphometry; it is explicitly research-use-only and ships no model weights.
- **flash-lite**: SlicerMRIMetry is a 3D Slicer scripted extension for automated shoulder MRI morphometry from multi-class segmentations (shoulder_master_v3), computing parameters such as humeral head dimensions, glenoid version and inclination, subluxation indices, AHD, acromion reformats, and bone/muscle volumes.
- **haiku**: SlicerMRIMetry computes shoulder MRI morphometry (humeral head size, glenoid version and inclination, subluxation, acromiohumeral distance, and related measures) from shoulder_master_v3 multi-class segmentations. It is aimed at researchers, and the README and UI state that it is research use only.

## Disagreements (start here)

### D1. Long-running morphometry and segmentation block the Slicer GUI thread with no progress or cancel
single; category soundness; raised by deepseek; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`MRIMetry/MRIMetry.py:394`](https://github.com/DrAndrey75/SlicerMRIMetry/blob/56d485736d3b73edab993a92d88b1b8a6c39c632/MRIMetry/MRIMetry.py#L394): `runMorphometry` and `runSegmentation` are called synchronously from the button handlers on the GUI thread, with only a single `processEvents()` before the call. The pipeline resamples masks to 1 mm isotropic grids, runs N4 bias correction, ICP, MPR reformats and matplotlib rendering, which can take minutes on multi-series studies; the Slicer UI freezes with no progress bar and no way to cancel.
  ```
          self.statusLabel.setText("Computing shoulder MRI morphometry...")
          slicer.app.processEvents()
  ```
  Suggestion: Run the pipeline in a `slicer.cli.run`-style background thread or `qt.QTimer`/worker with `slicer.util.progress` reporting and a cancel option, as other scripted modules do.
- haiku on re-check: **rating concern**: Real. MRIMetry/MRIMetry.py:394-410 calls `self.logic.runMorphometry(...)` synchronously in `onRunClicked`, after only `self.statusLabel.setText(...)` and `slicer.app.processEvents()` (lines 394-395). A search of MRIMetry/ found no QThread, threading, progress dialog, or cancel mechanism. The same pattern appears in `onOneStepClicked` (lines 314-337) and `onSegmentClicked` (lines 358-361). The only subprocess calls are at lines 544 and 594, each with a 600 s timeout, and they also run on the GUI thread. Long jobs will freeze the Slicer GUI with no progress indication or way to cancel. This is a real Slicer-convention gap (long work off the GUI thread or with progress). It is a usability and soundness defect, not a safety issue, so I would not rate it blocking. I'd treat major as defensible but not clearly required.
- flash-lite on re-check: **real: yes, major**: Verified in MRIMetry/MRIMetry.py lines 394-395 (and 314-315, 358-359): runSegmentation and runMorphometry are called synchronously on the GUI thread following a single processEvents(), freezing the UI during intensive processing without progress bars or cancel capability.
- deepseek on re-check: **real: yes, minor**: Verified: the button handlers call the pipeline synchronously on the GUI thread. MRIMetry/MRIMetry.py:394-395 sets the status text and calls a single `slicer.app.processEvents()` immediately before `out = self.logic.runMorphometry(...)` (lines 397-406); the same pattern is in `onOneStepClicked` (lines 314-337) and `onSegmentClicked` (lines 358-368). No qt.QProgressDialog, no CLI node, no worker thread, no cancel path anywhere in the file. The work is genuinely heavy: MRIMetryLib/shoulder_morpho/io.py:86-136 `resample_mask_iso` resamples masks to a 1 mm isotropic grid, MRIMetryLib/shoulder_morpho/fusion.py:28-81 runs trimmed ICP (35 iterations over up to 2500 surface points), and pipeline.py:92-207 adds metric computation plus matplotlib QC rendering (modules/qc_viz.py). So the UI freezes with only a static label. Severity: this is a Slicer-convention/usability defect (rubric: 'ordinary bugs are minor or concern'), not a safety issue - no data is lost, no harm beyond a frozen window and no way to cancel; a user may force-quit Slicer and lose unsaved scene state, but typical runtimes for a single study are seconds to a couple of minutes and errors are surfaced via slicer.util.errorDi

### D2. pip_install of Slicer-bundled packages with version constraints can upgrade numpy/scipy in Slicer's Python
partial; category environment; raised by deepseek, flash-lite; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`MRIMetry/MRIMetry.py:20`](https://github.com/DrAndrey75/SlicerMRIMetry/blob/56d485736d3b73edab993a92d88b1b8a6c39c632/MRIMetry/MRIMetry.py#L20): When a package is missing, `slicer.util.pip_install(" ".join(specs))` (line 79) runs pip inside Slicer's shared Python with lower-bound constraints on packages Slicer bundles (scipy, SimpleITK, requests, matplotlib). Installing `scikit-image>=0.20` pulls numpy/scipy wheels and can upgrade or replace the numpy/scipy that Slicer and other extensions rely on, breaking the user's Slicer installation for all modules, not just this one. The GUI confirmation mitigates but does not remove the risk.
  ```
  REQUIRED_PACKAGES = [
      ("nibabel", "nibabel>=5.0"),
      ("scipy", "scipy>=1.10"),
      ("skimage", "scikit-image>=0.20"),
  ```
  Suggestion: Drop version constraints for packages Slicer bundles (scipy, SimpleITK, requests, matplotlib) and install only genuinely missing pure-Python packages, ideally with `--no-deps` or by checking `importlib.metadata` versions first; document that scikit-image/nibabel are the only additions.
- **flash-lite** (minor, high confidence, quote verified) [`MRIMetry/MRIMetry.py:20`](https://github.com/DrAndrey75/SlicerMRIMetry/blob/56d485736d3b73edab993a92d88b1b8a6c39c632/MRIMetry/MRIMetry.py#L20): The extension installs pure-Python data analysis and I/O packages using slicer.util.pip_install only after explicit interactive user consent (or raises an error if run non-interactively without prompt), and does not attempt to install PyTorch or bundle custom VTK/Qt binaries.
  ```
  REQUIRED_PACKAGES = [
      ("nibabel", "nibabel>=5.0"),
      ("scipy", "scipy>=1.10"),
      ("skimage", "scikit-image>=0.20"),
      ("yaml", "pyyaml>=6.0"),
      ("matplotlib", "matplotlib>=3.7"),
  ```
  Suggestion: None
- haiku on re-check: **rating concern**: Real, with a mitigation. MRIMetry/MRIMetry.py:20-28 lists unpinned-upper-bound specs such as "scipy>=1.10", "scikit-image>=0.20", "SimpleITK>=2.2", "requests>=2.30", and "matplotlib>=3.7". Line 79 runs `slicer.util.pip_install(" ".join(specs))` into Slicer's shared Python. Those packages have binary wheels and depend on numpy, so pip can upgrade or replace numpy/scipy/SimpleITK that Slicer and other extensions use. The install is gated by a confirmation dialog at lines 64-72 (not when run non-interactively, where it raises at lines 73-77). The AGENTS guidance names numpy, scipy, SimpleITK, and requests as packages not to touch, so this is a real environment concern. Severity is major, not blocking, because the user must consent and the specs are lower bounds rather than downgrades or pins. flash-lite's claim that these are 'pure-Python' packages is inaccurate: scipy, SimpleITK, scikit-image, and matplotlib are compiled packages.
- flash-lite on re-check: **real: yes, minor**: Verified in MRIMetry/MRIMetry.py lines 20-28 and 79: slicer.util.pip_install installs packages with lower bounds (like scipy>=1.10, scikit-image>=0.20, requests>=2.30) into Slicer's shared Python environment, which can upgrade or conflict with packages bundled by Slicer.
- deepseek on re-check: **real: yes, major**: Verified: MRIMetry/MRIMetry.py:20-28 declares lower-bound specs for packages Slicer bundles (`("scipy", "scipy>=1.10")`, `("SimpleITK", "SimpleITK>=2.2")`, `("matplotlib", "matplotlib>=3.7")`, `("requests", "requests>=2.30")`), `get_missing_dependencies` (lines 45-52) only checks importability, and line 79 runs `slicer.util.pip_install(" ".join(specs))` inside Slicer's shared Python. If e.g. `skimage` is absent, pip resolves `scikit-image>=0.20`, whose requirements pull numpy/scipy/imageio and pip may upgrade or replace the numpy/scipy that Slicer and other extensions rely on; the same applies to `nibabel>=5.0`. There is a GUI confirmation (lines 64-72) and a non-interactive path that raises instead of installing (lines 73-77), and nothing here installs torch or a private Qt/VTK, so it is not a pip_install-at-import problem. But the rubric explicitly asks for changes when bundled packages such as numpy/scipy can be upgraded/downgraded through declared requirements of installed packages, so I rate it major (not blocking: it requires a missing package and explicit user consent).

### D3. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, concern, concern)**
Ratings: deepseek concern, flash-lite ok, haiku minor
- haiku on re-check: **rating concern**: My rating for environment is concern, driven by D2 (MRIMetry/MRIMetry.py:20-28 and line 79, consent-gated pip install into the shared Slicer Python). Secondary issue: lines 37-40 insert `MRIMetryLib` and `base` at the front of sys.path with no namespacing, which is a generic global side effect. flash-lite's 'ok' overlooks the compiled-package upgrade risk. haiku's 'minor' understates it given the AGENTS guidance on bundled packages like numpy and SimpleITK. I did not check whether the pip install is also triggered at import time; it is not, since calls are in button handlers (lines 283, 306, 355, 383) and in the test (line 719).
- flash-lite on re-check: **rating concern**: Environment rating: concern due to package installation into Slicer's shared Python environment with version constraints that can upgrade Slicer-bundled packages (scipy, requests, SimpleITK), matching deepseek's concern rating.
- deepseek on re-check: **rating concern**: Environment: the only real shared-environment risk is `slicer.util.pip_install(" ".join(specs))` at MRIMetry/MRIMetry.py:79 with lower-bound specs on Slicer-bundled packages (lines 20-28: scipy>=1.10, SimpleITK>=2.2, matplotlib>=3.7, requests>=2.30) which can pull upgraded numpy/scipy into Slicer's Python. Mitigations I verified: installation only runs when an import fails (lines 45-52), is behind an explicit confirmOkCancelDisplay (lines 64-72), and the non-interactive path raises instead of installing (lines 73-77); there is no install at import/startup, no torch install (`import torch` happens lazily inside MRIMetryLib/shoulder_morpho/inference.py:138 for the optional local nnU-Net backend), and no bundled Qt/VTK. There is a small sys.path insertion of the extension's own `MRIMetryLib`/module directory (MRIMetry.py:31-42), with extension-specific names, not generic ones. Given the major finding above, concern rather than ok.

### D4. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, concern, minor)**
Ratings: deepseek concern, flash-lite ok, haiku minor
- haiku on re-check: **rating concern**: My soundness rating is concern. The GUI-thread blocking in MRIMetry/MRIMetry.py:394-410 (also 314-337 and 358-361) is real (see D1), and it violates the Slicer convention for long work. The rest of the code I checked did not show a concrete correctness bug. flash-lite's 'ok' ignores the blocking behaviour. haiku's 'minor' is closer but understates a long-running pipeline that freezes the GUI with no cancel. The rubric says not to rate worse than findings support, and a major soundness finding supports concern.
- flash-lite on re-check: **rating concern**: Soundness rating: concern due to long-running synchronous GUI thread blocking without progress or cancel handling, matching deepseek's concern rating.
- deepseek on re-check: **rating minor**: Soundness: structure follows ScriptedLoadableModule conventions (module/widget/logic/test classes, MRIMetry.py:89-118, 478-704), heavy third-party imports are deferred into the logic methods (`_ensure_lib_on_path()` + `from shoulder_morpho...` at lines 500-501, 549, 599), errors are reported to the user with slicer.util.errorDisplay (lines 339-341, 372-374, 408-410) rather than swallowed, and there is a real synthetic-phantom self-test (lines 706-804). Verified defects are modest: the pipeline runs synchronously on the GUI thread with no progress bar or cancel (lines 394-407), each run leaks a temp directory (`Path(tempfile.mkdtemp(prefix="slicer_mrimetry_run_"))` at line 570 is never removed), and `displayMarkups` removes pre-existing nodes by name (lines 639-641) - all nodes it itself creates, so minor. Export writes only into a folder the user picks via QFileDialog (lines 452-475). No blocking soundness defect found; I rate minor, not ok, because of the unresponsive UI and the temp-dir leak.


## Findings from some reviewers

### Dependency install proceeds without confirmation in headless (no-main-window) sessions
minor; environment; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`MRIMetry/MRIMetry.py:64`](https://github.com/DrAndrey75/SlicerMRIMetry/blob/56d485736d3b73edab993a92d88b1b8a6c39c632/MRIMetry/MRIMetry.py#L64): If `interactive=True` and Slicer runs with `--no-main-window` (e.g. a batch/headless session), the first branch is skipped and the `elif not interactive` branch is also skipped, so execution falls through to `slicer.util.pip_install(...)` at line 79 with no user confirmation at all. Packages are then installed into Slicer's shared environment silently.
  ```
      if interactive and not slicer.app.commandOptions().noMainWindow:
          ok = slicer.util.confirmOkCancelDisplay(
              f"SlicerMRIMetry requires the following Python packages:\n\n"
  ```
  Suggestion: Treat the no-main-window case like the non-interactive case (raise with the pip command) or require an explicit opt-in flag before installing.
- **haiku** (minor, high confidence, quote verified) [`MRIMetry/MRIMetry.py:64`](https://github.com/DrAndrey75/SlicerMRIMetry/blob/56d485736d3b73edab993a92d88b1b8a6c39c632/MRIMetry/MRIMetry.py#L64): The confirmation dialog runs only when a main window exists. If interactive is True and noMainWindow is set, execution falls through to slicer.util.pip_install at line 79 with no prompt. This is a side effect in Slicer's shared Python environment for a headless user. The packages are pinned to lower bounds and are missing-only, so the risk is limited.
  ```
  if interactive and not slicer.app.commandOptions().noMainWindow:
          ok = slicer.util.confirmOkCancelDisplay(
  ```
  Suggestion: Ask for confirmation, or raise, in the no-main-window case too. Consider a --install-deps option instead.

### Installer/uninstaller edits Slicer settings and can remove unrelated module paths
minor; safety; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`install_mrimetry.py:66`](https://github.com/DrAndrey75/SlicerMRIMetry/blob/56d485736d3b73edab993a92d88b1b8a6c39c632/install_mrimetry.py#L66): The optional `install_mrimetry.py` helper rewrites the user's Slicer revision settings file (`Modules/AdditionalPaths`). The uninstall filter removes any path containing the substring "SlicerMRIMetry" or ending in "/MRIMetry", which can delete unrelated module paths the user added manually. It is not run automatically and a backup of the ini is made, so impact is limited.
  ```
          new_paths = [p for p in paths if "SlicerMRIMetry" not in p and not p.endswith("/MRIMetry")]
          settings.setValue("Modules/AdditionalPaths", new_paths)
  ```
  Suggestion: Match only the exact path this script added (store it in a dedicated settings key) instead of substring/endswith filtering.

### Patient image copies left behind in temp directories that are never cleaned up
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`MRIMetry/MRIMetry.py:529`](https://github.com/DrAndrey75/SlicerMRIMetry/blob/56d485736d3b73edab993a92d88b1b8a6c39c632/MRIMetry/MRIMetry.py#L529): Each segmentation and morphometry run creates a new `tempfile.mkdtemp` directory, exports the patient MRI volume and mask into it as NIfTI (`in_nii`, `mask_nii`), and never deletes it. Over time copies of patient images accumulate indefinitely in the user's temp folder, outside any folder the user chose, which is a data-hygiene/privacy problem on shared workstations.
  ```
          work_dir = Path(tempfile.mkdtemp(prefix="slicer_mrimetry_seg_"))
  ```
  Suggestion: Use `tempfile.TemporaryDirectory()` (or register cleanup) so exported copies of the volume are removed after the run, or keep only the small JSON/PNG outputs.
- **haiku** (minor, high confidence, quote verified) [`MRIMetry/MRIMetry.py:529`](https://github.com/DrAndrey75/SlicerMRIMetry/blob/56d485736d3b73edab993a92d88b1b8a6c39c632/MRIMetry/MRIMetry.py#L529): Each run exports the patient MRI to a new temp directory and never removes it. The same applies to runMorphometry at lines 570-574. Image data therefore accumulates on disk and may be left behind on shared machines. Nothing leaves the machine through this path.
  ```
  work_dir = Path(tempfile.mkdtemp(prefix="slicer_mrimetry_seg_"))
          safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in volumeNode.GetName()) or "volume"
          in_nii = work_dir / f"{safe_name}.nii.gz"
  ```
  Suggestion: Remove work_dir with shutil.rmtree in a finally block, or keep it only when the user asks for it.

### README parameter IDs and registry mapping do not match the IDs the code emits
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`README.md:32`](https://github.com/DrAndrey75/SlicerMRIMetry/blob/56d485736d3b73edab993a92d88b1b8a6c39c632/README.md#L32): The README parameter table lists IDs that the code never emits (`glenoid_inclination_maurer_beta_deg`, `rsa_angle_deg`, `subluxation_terrier_shsi_pct`, `superior_migration_mm`, `acromion_slope_deg`, `laa_banas_deg`, `csa_3d_deg`, `occupation_ratio_thomazeau`, `gfdi_proxy`, `bone_volumes_cm3`, `muscle_volumes_cm3`) while the code emits different IDs (`glenoid_beta_maurer_deg`, `glenoid_rsa_angle_deg`, `subluxation_shsi_pct`, `humeral_head_migration_si_mm`, `acromial_slope_deg`, `laa_deg`, `csa_3d_proj_deg`, `thomazeau_occupation_ratio`, `gfdi_3muscle`, `vol_*_cm3`). `chd_3d_mm` (coracohumeral distance) is documented and mapped in `registry_mapping_v1_1.yaml` but is not computed anywhere in the modules I read. Users matching exported JSON/CSV keys against the documentation will not find the documented names.
  ```
  | `glenoid_inclination_maurer_beta_deg`, `glenoid_inclination_3d_deg`, `rsa_angle_deg` | Glenoid inclination (Maurer β-angle against supraspinatus fossa floor, 3D inclination, Reverse Shoulder Arthroplasty angle) | deg |
  ```
  Suggestion: Regenerate the README parameter tables from the actual `param_id` values emitted by the modules, and either implement `chd_3d_mm` or remove it from the docs and registry mapping.

### Undefined type name ScapularCS used in annotations
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`MRIMetryLib/shoulder_morpho/modules/acromion.py:135`](https://github.com/DrAndrey75/SlicerMRIMetry/blob/56d485736d3b73edab993a92d88b1b8a6c39c632/MRIMetryLib/shoulder_morpho/modules/acromion.py#L135): `ScapularCS` is never imported or defined in `acromion.py` (the class is `ScapularCoordSystem`). It does not raise today only because `from __future__ import annotations` makes annotations lazy strings, but any tooling that evaluates annotations (`typing.get_type_hints`, some IDEs/validators) will fail, and it signals the module was not exercised with type checking.
  ```
  def _build_acromion_pca_frame(
      pts19: np.ndarray,
      cs_ref: ScapularCS | None,
  ```
  Suggestion: Import `ScapularCoordSystem` and use it in the annotations at lines 137 and 305.

### displayMarkups removes scene nodes by name, including user-modified ones
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`MRIMetry/MRIMetry.py:639`](https://github.com/DrAndrey75/SlicerMRIMetry/blob/56d485736d3b73edab993a92d88b1b8a6c39c632/MRIMetry/MRIMetry.py#L639): Before drawing new markups, `displayMarkups` deletes any scene node whose name matches the fixed `MRIMetry_*` names. If a user renamed or edited a previously generated markup node (or created their own node with that name), it is removed without warning. The names are extension-prefixed, so the practical risk is low.
  ```
              existing = slicer.mrmlScene.GetFirstNodeByName(name)
              if existing is not None:
                  slicer.mrmlScene.RemoveNode(existing)
  ```
  Suggestion: Track the node IDs created by this module (or store them in a parameter node) and only remove those.

### sys.path.insert(0, ...) of extension root and lib dir at run time
minor; environment; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`MRIMetry/MRIMetry.py:37`](https://github.com/DrAndrey75/SlicerMRIMetry/blob/56d485736d3b73edab993a92d88b1b8a6c39c632/MRIMetry/MRIMetry.py#L37): The extension inserts its own library directory and its parent directory at position 0 of the global `sys.path` on every run. In the installed layout `base` is Slicer's shared `qt-scripted-modules` directory, so any top-level module name there (or in the source checkout root, which contains `tests/`) can shadow standard-library or Slicer modules for the rest of the session.
  ```
              if str(lib_dir) not in sys.path:
                  sys.path.insert(0, str(lib_dir))
              if str(base) not in sys.path:
                  sys.path.insert(0, str(base))
  ```
  Suggestion: Append rather than prepend, and only add the specific `MRIMetryLib` directory (not its parent) to `sys.path`.
- **haiku** (minor, medium confidence, quote verified) [`MRIMetry/MRIMetry.py:37`](https://github.com/DrAndrey75/SlicerMRIMetry/blob/56d485736d3b73edab993a92d88b1b8a6c39c632/MRIMetry/MRIMetry.py#L37): Both the package parent and MRIMetryLib are inserted at the front of sys.path. Any other module named shoulder_morpho, or a top-level module that shadows one of these names, would be picked up by Slicer for all users of the process. The effect is limited, but it is a global side effect.
  ```
  if str(lib_dir) not in sys.path:
                  sys.path.insert(0, str(lib_dir))
  ```
  Suggestion: Import the package with a unique name or import it via importlib.util.spec_from_file_location, and avoid inserting the parent directory.

### torch is imported directly rather than through PyTorchUtils
minor; environment; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`MRIMetryLib/shoulder_morpho/inference.py:137`](https://github.com/DrAndrey75/SlicerMRIMetry/blob/56d485736d3b73edab993a92d88b1b8a6c39c632/MRIMetryLib/shoulder_morpho/inference.py#L137): The automated hint about torch is a false positive for the 'installs torch' rule: `torch` is imported lazily inside the local nnU-Net branch only, and the extension never pip-installs torch or nnunetv2. However, the local nnU-Net backend requires `torch` and `nnunetv2` to already exist in Slicer's Python; if a user follows the README and pip-installs `nnunetv2` into Slicer, that pulls torch from PyPI, which the policy forbids. The README should point users to the Slicer PyTorch extension instead.
  ```
      def _infer_local_nnunet(self, image_path: Path, model_key: str, out_path: Path) -> Path:
          import torch
  ```
  Suggestion: Document that torch must come from the Slicer PyTorch extension and that the local nnU-Net backend is unsupported otherwise; consider checking `slicer.util.pythonConsoleModule`/PyTorchUtils availability before offering the option.
- **haiku** (minor, medium confidence, quote verified) [`MRIMetryLib/shoulder_morpho/inference.py:138`](https://github.com/DrAndrey75/SlicerMRIMetry/blob/56d485736d3b73edab993a92d88b1b8a6c39c632/MRIMetryLib/shoulder_morpho/inference.py#L138): This automated hint is confirmed but not a pip install. torch is imported lazily, only in local_nnunet mode, and only to check CUDA. The extension expects torch and nnunetv2 to already exist in Slicer's Python (README.md:136). The index policy expects PyTorch to come from the PyTorch extension (PyTorchUtils). The code does not install torch, and the nnUNetv2_predict call is a subprocess.
  ```
          import torch
  
          loc = self.inf_cfg.get("local_nnunet", {})
  ```
  Suggestion: Declare PyTorchUtils in build_dependencies and use its install logic, or drop the torch import and test CUDA through the subprocess.

### CMake installation rules correctly package MRIMetryLib
info; soundness; raised by flash-lite
- **flash-lite** (info, high confidence, quote verified) [`CMakeLists.txt:25`](https://github.com/DrAndrey75/SlicerMRIMetry/blob/56d485736d3b73edab993a92d88b1b8a6c39c632/CMakeLists.txt#L25): CMake correctly installs MRIMetryLib and all required Python, JSON, and YAML files into Slicer's module library directory so the scripted module can be loaded and imported properly.
  ```
  install(
    DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR}/MRIMetryLib
    DESTINATION ${Slicer_INSTALL_QTSCRIPTEDMODULES_LIB_DIR}
    FILES_MATCHING
      PATTERN "*.py"
      PATTERN "*.json"
  ```
  Suggestion: None

### Catalog entry tracks the 'main' branch rather than a pinned commit
info; packaging; raised by haiku
- **haiku** (info, high confidence, quote verified) [`extensions-index/SlicerMRIMetry.json:6`](https://github.com/DrAndrey75/SlicerMRIMetry/blob/56d485736d3b73edab993a92d88b1b8a6c39c632/extensions-index/SlicerMRIMetry.json#L6): The index will build whatever main points to at build time, so the reviewed commit 56d48573 can drift. The policy allows branch references, so this is noted only.
  ```
  "scm_revision": "main",
  ```
  Suggestion: Optionally pin scm_revision to the reviewed commit.

### Network use is limited to the user-configured MONAI Label server (opt-in)
info; safety; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`MRIMetryLib/shoulder_morpho/inference.py:95`](https://github.com/DrAndrey75/SlicerMRIMetry/blob/56d485736d3b73edab993a92d88b1b8a6c39c632/MRIMetryLib/shoulder_morpho/inference.py#L95): The only outbound network traffic is the MONAI Label inference POST to a URL the user types into the module UI (default empty, `monailabel_urls.task11: ""`). No telemetry, no hard-coded endpoints, no auto-download of code or weights. This is explicit opt-in; note that the default example URL is plain HTTP, so users should be told the volume leaves the machine unencrypted.
  ```
          with open(image_path, "rb") as f:
              resp = requests.post(
                  url,
                  files={"file": (image_path.name, f, "application/octet-stream")},
  ```
  Suggestion: Add a one-line warning in the UI/README that selecting the MONAI Label backend uploads the MRI volume to the entered server, and recommend HTTPS for non-local servers.
- **haiku** (info, medium confidence, quote verified) [`MRIMetryLib/shoulder_morpho/inference.py:96`](https://github.com/DrAndrey75/SlicerMRIMetry/blob/56d485736d3b73edab993a92d88b1b8a6c39c632/MRIMetryLib/shoulder_morpho/inference.py#L96): Selecting the MONAI Label backend sends the full patient volume to the URL the user enters. The default URL is http://<host>:8111, so the transfer is unencrypted unless the user configures HTTPS. This is an opt-in backend, so it is not a defect. The UI should make clear that images leave the computer.
  ```
  resp = requests.post(
                  url,
                  files={"file": (image_path.name, f, "application/octet-stream")},
  ```
  Suggestion: State in the UI and README that images are sent to the entered server, and recommend HTTPS for non-local hosts.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
SlicerMRIMetry is a well-documented, Apache-2.0 research module with no malicious behavior: no telemetry, no bundled weights, network use limited to a user-entered MONAI Label URL, and subprocess calls without shell. The torch hint is a false positive (lazy import, never installed). Main issues: pip_install with version constraints on Slicer-bundled packages (scipy/SimpleITK/requests/matplotlib) plus scikit-image can upgrade numpy in Slicer's shared Python, and the confirmation dialog is skipped in --no-main-window sessions; long computations block the GUI thread with no progress or cancel; per-run temp directories containing exported patient volumes are never cleaned; README parameter IDs do not match emitted IDs. Packaging and license are fine.
Not checked: Could not resolve the source repository or the commit 56d485736d3b73edab993a92d88b1b8a6c39c632 (no network access); the catalog entry selects `scm_revision: "main"`, so the reviewed code is the snapshot supplied in the prompt, not a verified commit.; Could not verify the cited Jin et al. (JSES 2026, doi:10.1016/j.jse.2026.09.013) reference or the CHANGELOG dates (2026-12-29); the publication and dates are in the future relative to my knowledge and could not be checked online.; Did not verify whether `sanitize_no_phi` (io.py:327) is called anywhere; `visit_id` derived from the Slicer volume node name is written into morphometry.json/CSV and the draft report, so identifiers in node names would be exported locally.; Did not run the CMake build, the pytest suite, or the Slicer self-test; packaging correctness was assessed by reading CMakeLists.txt and the resource-path resolution logic only.; Did not inspect the binary PNG screenshots or the full contents of Resources/label_schemas/shoulder_master_v3.json.; Did not audit the numerical correctness of the morphometry algorithms against the cited literature; only structural/robustness aspects were reviewed.

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
SlicerMRIMetry is a well-structured 3D Slicer extension for automated shoulder MRI morphometry. It adheres to Slicer conventions, handles dependencies safely with user confirmation, packages all necessary Python libraries via CMake, provides comprehensive unit testing with a synthetic phantom, and includes clear Apache-2.0 licensing. 🟢 Recommend merge.
Not checked: MRIMetryLib/shoulder_morpho/modules/qc_viz.py; MRIMetryLib/shoulder_morpho/modules/report.py; MRIMetryLib/shoulder_morpho/modules/muscles.py; MRIMetryLib/shoulder_morpho/modules/acromion.py; MRIMetryLib/shoulder_morpho/modules/registry.py; MRIMetryLib/shoulder_morpho/modules/glenoid_jin2026.py

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
I found no malicious or concealed behavior, no telemetry, and no network listeners. The network path is a user-configured MONAI Label POST, and it runs only when the user picks that backend. Dependency installation is confirmed through a dialog in GUI mode. The main issues are minor: silent pip install when no main window is present, patient NIfTI copies left in temp folders, a lazy torch import outside PyTorchUtils, and generic sys.path insertion. Licensing is Apache-2.0 with no bundled weights. I did not read glenoid_jin2026.py, muscles.py, acromion.py, qc_viz.py, report.py, or registry.py in full, but searches over all text files found no network, subprocess, or eval use in them.
Not checked: Full contents of MRIMetryLib/shoulder_morpho/modules/glenoid_jin2026.py, muscles.py, acromion.py, qc_viz.py, report.py, and registry.py (only grep-level searches for network, subprocess, eval, and deletion calls, which were clean).; The source repository at commit 56d485736d3b73edab993a92d88b1b8a6c39c632 was not fetched. The review is based on the files supplied in the prompt.; README.md content beyond the lines surfaced by search (for example, whether the MONAI upload and data-transfer behavior is disclosed).; Whether extensions-index/SlicerMRIMetry.json matches the root catalog entry (the PR entry was supplied in the prompt).; CI build results, Slicer version compatibility, and the behavior of the synthetic test were not run.
Questions for the author: Should the torch import in local_nnunet mode go through PyTorchUtils, and should CUDA detection run in the nnUNet subprocess instead?; Can temp working directories with patient images be deleted after each run?; Can dependency installation require confirmation in headless mode too?

