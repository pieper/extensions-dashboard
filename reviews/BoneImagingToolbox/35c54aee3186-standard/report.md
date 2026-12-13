# AI review: BoneImagingToolbox

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/wallematthias/SlicerBoneImagingToolbox at commit `35c54aee31861ed52260fcb88f7ce8a8383f4faf`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2026-12-13T05:02:32Z; cost $0.58

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | minor |
| environment | blocking | ok | concern |
| packaging | minor | ok | ok |
| license | ok | ok | ok |
| soundness | concern | ok | minor |
| utility | ok | ok | ok |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: A large 3D Slicer extension for bone imaging (HR-pQCT and CT) that wraps Scanco AIM/ISQ I/O, dataset naming, batch processing, contouring and U-Net segmentation, longitudinal remodelling, microarchitecture, voidspace, plate/rod morphometry, FEA, mechanoregulation, motion scoring and CT spine segmentation. It targets bone-imaging researchers who process cohorts of HR-pQCT/CT scans in Slicer.
- **flash-lite**: Bone Imaging Toolbox provides comprehensive 3D Slicer workflows for HR-pQCT bone imaging, Scanco file I/O, motion scoring, segmentation, microarchitecture analysis, and finite element analysis (FEA).
- **haiku**: Bone Imaging Toolbox is a set of Slicer modules for HR-pQCT and CT bone imaging: Scanco AIM/ISQ import and export, contouring and segmentation, motion scoring, microarchitecture, plate/rod morphometry, voidspace, timelapsed remodelling, ParOSol FEA, and spine segmentation. It is aimed at bone-imaging researchers and clinical-research groups.

## Automatic checks (no AI; no vote removes these)

- **check**: Runs code built at run time (exec/eval), [`tests/test_contouring_scanner_profile_switch.py:19`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/tests/test_contouring_scanner_profile_switch.py#L19): `exec(compile(ast.Module(body=[node for node in methods`
- **check**: Runs code built at run time (exec/eval), [`tests/test_dataset_naming_helper_module.py:124`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/tests/test_dataset_naming_helper_module.py#L124): `exec(compile(ast.Module(body=[refresh], type_ignores=[]), str(MODULE), "exec"), namespace)`
- **check**: Runs code built at run time (exec/eval), [`tests/test_scanco_io_module.py:31`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/tests/test_scanco_io_module.py#L31): `exec(compile(ast.Module(body=[method], type_ignores=[]), str(MODULE), "exec"), namespace)`
- **check**: Runs code built at run time (exec/eval), [`tests/test_scanco_io_module.py:213`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/tests/test_scanco_io_module.py#L213): `exec(compile(ast.Module(body=[reader_class], type_ignores=[]), str(MODULE), "exec"), namespace)`
- **check**: Runs code built at run time (exec/eval), [`tests/test_scanco_io_module.py:223`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/tests/test_scanco_io_module.py#L223): `exec(compile(ast.Module(body=[method], type_ignores=[]), str(MODULE), "exec"), namespace)`
- **check**: Runs code built at run time (exec/eval), [`tests/test_slicer_pip.py:102`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/tests/test_slicer_pip.py#L102): `exec(compile(ast.Module(body=[method], type_ignores=[]), str(path), "exec"), namespace)`
- **check**: Runs code built at run time (exec/eval), [`tests/test_slicer_pip.py:136`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/tests/test_slicer_pip.py#L136): `exec(compile(ast.Module(body=[method], type_ignores=[]), str(path), "exec"), namespace)`
- **check**: Runs code built at run time (exec/eval), [`tests/test_standard_contour_defaults.py:29`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/tests/test_standard_contour_defaults.py#L29): `exec(compile(ast.Module(body=nodes, type_ignores=[]), str(SOURCE), 'exec'), ns)`
- **check**: Runs code built at run time (exec/eval), [`tests/test_timelapsed_scene_mode.py:29`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/tests/test_timelapsed_scene_mode.py#L29): `exec(f"def {method_name}" + textwrap.dedent(method_source), namespace)`
- **check**: Runs code built at run time (exec/eval), [`tests/test_unified_contouring.py:20`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/tests/test_unified_contouring.py#L20): `exec(compile(ast.Module(body=[method], type_ignores=[]), str(SOURCE), "exec"), namespace)`
- **check**: Changes global state when imported (changes sys.path), [`CTTools/SpineSegmentationCT/SpineSegmentationCT.py:29`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/CTTools/SpineSegmentationCT/SpineSegmentationCT.py#L29): `sys.path.insert(0, str(TOOLBOX_ROOT))`
- **check**: Changes global state when imported (changes sys.path), [`HRpQCTTools/BoneMicroarchitecture/BoneMicroarchitecture.py:23`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/HRpQCTTools/BoneMicroarchitecture/BoneMicroarchitecture.py#L23): `sys.path.insert(0, str(TOOLBOX_ROOT))`
- **check**: Changes global state when imported (changes sys.path), [`HRpQCTTools/BoneMicroarchitecture/BoneMicroarchitecture.py:27`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/HRpQCTTools/BoneMicroarchitecture/BoneMicroarchitecture.py#L27): `sys.path.insert(0, str(MICROARCHITECTURE_LOCAL_SRC))`
- **check**: Changes global state when imported (changes sys.path), [`HRpQCTTools/BoneMicroarchitecture/BoneMicroarchitecture.py:30`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/HRpQCTTools/BoneMicroarchitecture/BoneMicroarchitecture.py#L30): `sys.path.insert(0, str(TIMELAPSED_LOCAL_SRC))`
- **check**: Changes global state when imported (changes sys.path), [`HRpQCTTools/MechanoregulationHRpQCT/MechanoregulationHRpQCT.py:37`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/HRpQCTTools/MechanoregulationHRpQCT/MechanoregulationHRpQCT.py#L37): `sys.path.insert(0, str(TOOLBOX_ROOT))`
- **check**: Changes global state when imported (changes sys.path), [`HRpQCTTools/MotionScoreHRpQCT/MotionScoreHRpQCT.py:30`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/HRpQCTTools/MotionScoreHRpQCT/MotionScoreHRpQCT.py#L30): `sys.path.insert(0, str(_TOOLBOX_ROOT))`
- **check**: Changes global state when imported (changes sys.path), [`HRpQCTTools/ParOSolFEA/ParOSolFEA.py:175`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/HRpQCTTools/ParOSolFEA/ParOSolFEA.py#L175): `sys.path.insert(0, str(TOOLBOX_ROOT))`
- **check**: Changes global state when imported (changes sys.path), [`HRpQCTTools/PlateRodMorphometryHRpQCT/PlateRodMorphometryHRpQCT.py:21`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/HRpQCTTools/PlateRodMorphometryHRpQCT/PlateRodMorphometryHRpQCT.py#L21): `sys.path.insert(0, str(TOOLBOX_ROOT))`
- **check**: Changes global state when imported (changes sys.path), [`HRpQCTTools/SegmentationHRpQCT/SegmentationHRpQCT.py:22`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/HRpQCTTools/SegmentationHRpQCT/SegmentationHRpQCT.py#L22): `sys.path.insert(0, str(_TOOLBOX_ROOT))`
- **check**: Changes global state when imported (changes sys.path), [`HRpQCTTools/SegmentationHRpQCT/SegmentationHRpQCT.py:39`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/HRpQCTTools/SegmentationHRpQCT/SegmentationHRpQCT.py#L39): `sys.path.insert(0, str(_GEODESIC_CONTOUR_LOCAL_SRC))`
- **check**: Changes global state when imported (changes sys.path), [`HRpQCTTools/SegmentationHRpQCT/SegmentationHRpQCT.py:43`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/HRpQCTTools/SegmentationHRpQCT/SegmentationHRpQCT.py#L43): `sys.path.insert(0, str(_BONE_CONTOURING_LOCAL_SRC))`
- **check**: Changes global state when imported (changes sys.path), [`HRpQCTTools/TimelapsedHRpQCT/TimelapsedHRpQCT.py:99`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/HRpQCTTools/TimelapsedHRpQCT/TimelapsedHRpQCT.py#L99): `sys.path.insert(0, str(_TOOLBOX_ROOT))`
- **check**: Changes global state when imported (changes sys.path), [`HRpQCTTools/TimelapsedHRpQCT/TimelapsedHRpQCT.py:103`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/HRpQCTTools/TimelapsedHRpQCT/TimelapsedHRpQCT.py#L103): `sys.path.insert(0, str(_PIPELINE_LOCAL_SRC))`
- **check**: Changes global state when imported (changes sys.path), [`HRpQCTTools/VoidspaceHRpQCT/VoidspaceHRpQCT.py:16`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/HRpQCTTools/VoidspaceHRpQCT/VoidspaceHRpQCT.py#L16): `sys.path.insert(0, str(TOOLBOX_ROOT))`
- **check**: Changes global state when imported (changes sys.path), [`HRpQCTTools/VoidspaceHRpQCT/VoidspaceHRpQCT.py:19`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/HRpQCTTools/VoidspaceHRpQCT/VoidspaceHRpQCT.py#L19): `sys.path.insert(0, str(VOIDSPACE_LOCAL_SRC))`
- **check**: Changes global state when imported (changes sys.path), [`IOTools/BatchProcessor/BatchProcessor.py:27`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/IOTools/BatchProcessor/BatchProcessor.py#L27): `sys.path.insert(0, str(TOOLBOX_ROOT))`
- **check**: Changes global state when imported (changes sys.path), [`IOTools/BatchProcessor/BatchProcessor.py:41`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/IOTools/BatchProcessor/BatchProcessor.py#L41): `sys.path.insert(0, str(DERIVATIVES_LOCAL_SRC))`
- **check**: Changes global state when imported (changes sys.path), [`IOTools/BatchProcessor/BatchProcessor.py:45`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/IOTools/BatchProcessor/BatchProcessor.py#L45): `sys.path.insert(0, str(SCANCO_IO_MODULE_DIR))`
- **check**: Changes global state when imported (changes sys.path), [`IOTools/DatasetNamingHelper/DatasetNamingHelper.py:25`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/IOTools/DatasetNamingHelper/DatasetNamingHelper.py#L25): `sys.path.insert(0, str(TOOLBOX_ROOT))`
- **check**: Changes global state when imported (changes sys.path), [`IOTools/ScancoIO/ScancoIO.py:24`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/IOTools/ScancoIO/ScancoIO.py#L24): `sys.path.insert(0, str(MODULE_DIR))`
- **check**: Changes global state when imported (changes sys.path), [`IOTools/ScancoIO/ScancoIO.py:27`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/IOTools/ScancoIO/ScancoIO.py#L27): `sys.path.insert(0, str(TOOLBOX_ROOT))`
- **check**: Changes global state when imported (changes sys.path), [`Setup/BoneImagingToolboxSetup/BoneImagingToolboxSetup.py:20`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/Setup/BoneImagingToolboxSetup/BoneImagingToolboxSetup.py#L20): `sys.path.insert(0, str(TOOLBOX_ROOT))`
- **note**: Code files no reviewer read (75 of 127 code files), [`HRpQCTTools/DeriveLabelsHRpQCT/DeriveLabelsHRpQCT.py`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/HRpQCTTools/DeriveLabelsHRpQCT/DeriveLabelsHRpQCT.py): `HRpQCTTools/DeriveLabelsHRpQCT/DeriveLabelsHRpQCT.py, HRpQCTTools/MechanoregulationHRpQCT/MechanoregulationHRpQCT.py, HRpQCTTools/ParOSolFEA/ParOSolFEA.py, HRpQ`

## Disagreements (start here)

### D1. Toolbox Setup installs PyTorch from PyPI into Slicer's Python via bone-contouring[unet] constraints
partial; category environment; raised by deepseek, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (blocking, high confidence, quote verified) [`SlicerBoneImagingToolboxLib/package_status.py:52`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/SlicerBoneImagingToolboxLib/package_status.py#L52): The Setup module's "Install / update needed" button and the per-row Install/Update buttons run `install_commands(spec)`, which appends `runtime_constraints(spec)` to the pip requirement (package_status.py:323-329). For bone-contouring the constraint list explicitly contains `torch>=2.2`, so pip resolves and installs PyTorch from PyPI into Slicer's own Python, not through the Slicer PyTorch extension / PyTorchUtils. This affects every user who clicks install in Toolbox Setup, and a PyPI torch wheel can conflict with Slicer's bundled numpy/Qt stack. The extension also declares `EXTENSION_DEPENDS ""` and `build_dependencies: []`, so nothing records the PyTorch dependency.
  ```
          constraints=("numpy>=1.26,<3.0", "SimpleITK>=2.3", "bone-imaging-derivatives>=0.1.7",
                       "torch>=2.2", "scikit-image>=0.24,<0.26", "aimio-py>=0.1.8"),
  ```
  Suggestion: Remove `torch>=2.2` from the pip constraints and require the Slicer PyTorch extension (add PyTorchUtils to EXTENSION_DEPENDS/build_dependencies and check `PyTorchUtils.PyTorchUtilsLogic().torch` before installing bone-contouring[unet]); or install the unet extra without torch and let the PyTorch extension provide it.
- **haiku** (major, medium confidence, quote partly verified) [`SlicerBoneImagingToolboxLib/package_status.py:48`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/SlicerBoneImagingToolboxLib/package_status.py#L48): The `unet` extra installs PyTorch through pip into Slicer Python. The policy asks for PyTorch to come only through the PyTorch extension (PyTorchUtils). Pip can also replace a torch build the user already has, which may leave CPU-only or mismatched wheels in the shared environment.
  ```
  package_name="bone-contouring",
          extras=("unet",),
          constraints=("numpy>=1.26,<3.0", "SimpleITK>=2.3", "bone-imaging-derivatives>=0.1.7",
                         "torch>=2.2",
  ```
  Suggestion: Require Slicer's PyTorch extension for the U-Net path, or install with `--no-deps` and document the torch requirement. Remove the torch constraint from the pip path.
- haiku on re-check: **rating concern**: package_status.py:52-53 lists "torch>=2.2" in bone-contouring's constraints. install_command (lines 323-329) appends runtime_constraints(spec) as positional pip arguments, not as a --constraint file. slicer_pip.py:32-50 writes a constraints file containing only SimpleITK, so torch is a real requirement and pip installs it from PyPI when it is missing or below 2.2. install_commands (lines 393-398) adds a separate command with these constraints for bone-contouring. This runs when the user clicks Install/Update in Setup, not at startup, and the module never routes PyTorch through PyTorchUtils, which the policy requires. That is a real environment change the policy asks to be fixed, so I rate it major rather than blocking. haiku's claim that pip replaces a user's existing CPU/CUDA torch build is plausible, since pip would upgrade a torch that is below 2.2 but I did not verify the exact resolver behaviour.
- flash-lite on re-check: **rating blocking**: SlicerBoneImagingToolboxLib/package_status.py lines 52-53 show torch>=2.2 in constraints, and install_commands appends constraints to pip install, installing PyTorch from PyPI into Slicer Python rather than via PyTorchUtils.
- deepseek on re-check: **real: yes, major**: package_status.py:46-56 defines bone-contouring with extras=("unet",) and constraints including "torch>=2.2"; install_command() (package_status.py:323-329) joins requirement + runtime_constraints into one pip requirement string, and BoneImagingToolboxSetup.py:116-123 feeds those commands to slicer_pip_install(), which runs `pip install` in Slicer's own interpreter (slicer_pip.py:60-69). So clicking Install/Update for Bone Contouring pulls a PyPI torch wheel into Slicer's Python. CMakeLists.txt:11 `set(EXTENSION_DEPENDS "")` confirms the PyTorch extension is not a declared dependency, and no PyTorchUtils use exists anywhere (grep for torch/PyTorchUtils only finds gpu_runtime.py status checks). This is exactly the pattern the index policy asks to change. It is user-initiated behind a confirmation dialog (BoneImagingToolboxSetup.py:338), not at import, so I rate it major rather than blocking.

### D2. Repair action is broken for most runtime packages: --force-reinstall without --no-deps is rejected by slicer_pip_install
single; category soundness; raised by deepseek; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`SlicerBoneImagingToolboxLib/package_status.py:409`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/SlicerBoneImagingToolboxLib/package_status.py#L409): repair_commands() prepends `--force-reinstall` to the last install command for every spec that does not already carry it. slicer_pip_install() rejects exactly that combination: `if "--force-reinstall" in install_args and "--no-deps" not in install_args: raise ValueError(...)` (slicer_pip.py:55-59). Only plate-rod-thinning declares `--no-deps`, so the Repair action shown for bone-contouring, timelapsed-hrpqct, voidspace, bone-microarchitecture, motionscorehrpqct, aimio-py, spine-segment, parosol-py and bone-mechanoregulation always raises and the user sees "Package repair failed" instead of a repair.
  ```
      commands = list(install_commands(spec, installed=True))
      command = commands[-1]
      if "--force-reinstall" not in command:
          command = f"--force-reinstall {command}"
      commands[-1] = command
  ```
  Suggestion: Add `--no-deps` when injecting `--force-reinstall` (or route repairs through a dedicated helper that keeps the SimpleITK constraint and uses --no-deps), and cover the repair path with a test.
- haiku on re-check: **rating concern**: package_status.py:409-413 prepends "--force-reinstall" to the last install command, and slicer_pip.py:55-59 raises ValueError when "--force-reinstall" is present without "--no-deps". For bone-contouring, timelapsed-hrpqct, voidspace and most other specs, the last command is the package command from install_command (line 328), which has no --no-deps unless a local editable repo is found (line 388). Repair therefore fails with an exception for the PyPI install case. Only plate-rod-thinning (package_status.py:118-124) includes --no-deps. This is a functional soundness bug (the repair button fails), not a safety issue, and it is not a data-loss path.
- flash-lite on re-check: **rating minor**: SlicerBoneImagingToolboxLib/package_status.py lines 409-413 prepends --force-reinstall without --no-deps for specs other than plate-rod-thinning, which triggers ValueError in slicer_pip.py.
- deepseek on re-check: **real: yes, major**: repair_commands() (package_status.py:409-413) prepends "--force-reinstall" to the last install command; slicer_pip_install() (slicer_pip.py:55-59) raises ValueError when "--force-reinstall" is present without "--no-deps". Only plate-rod-thinning carries --no-deps in install_options (package_status.py:118-124), and bone-microarchitecture only gets --no-deps when a local editable checkout is found (package_status.py:386-388). For bone-contouring, timelapsed-hrpqct, voidspace, aimio-py, spine-segment, parosol-py, bone-mechanoregulation etc. the last command is install_command() output with no --no-deps, so Repair always raises and the user sees "Package repair failed" (BoneImagingToolboxSetup.py:342-345). Real functional defect in the only in-UI recovery path; no data harm, so major not blocking.

### D3. Unpinned `pip install numpy scipy` into Slicer's Python
partial; category environment; raised by deepseek, haiku; outcome after cross-examination: **real, minor (2 of 3)**
- **deepseek** (major, medium confidence, quote verified) [`HRpQCTTools/PlateRodMorphometryHRpQCT/PlateRodMorphometryHRpQCT.py:293`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/HRpQCTTools/PlateRodMorphometryHRpQCT/PlateRodMorphometryHRpQCT.py#L293): The Plate/Rod module's install path runs an unpinned `pip install numpy scipy` in Slicer's Python. With no version bounds pip may upgrade (or downgrade) Slicer's bundled numpy/scipy, changing the shared environment for all extensions. The same file also calls slicer_pip_install for plate-rod-thinning (line 295).
  ```
  slicer_pip_install("numpy scipy")
  ```
  Suggestion: Drop the bare numpy/scipy install or constrain it to the versions already present in Slicer (reuse slicer_pip_constraints / metadata.version).
- **haiku** (major, high confidence, quote verified) [`HRpQCTTools/PlateRodMorphometryHRpQCT/PlateRodMorphometryHRpQCT.py:293`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/HRpQCTTools/PlateRodMorphometryHRpQCT/PlateRodMorphometryHRpQCT.py#L293): Running Plate/Rod setup upgrades numpy and scipy in Slicer's shared Python, and `--force-reinstall` is applied to plate-rod-thinning. The `--no-deps` flag limits the forced reinstall, but the first call has no version floor. This can change the NumPy/SciPy that other Slicer extensions depend on, for users who never open the module.
  ```
  slicer_pip_install("numpy scipy")
          _remove_local_core_repo_from_sys_path()
          slicer_pip_install(
              "--upgrade --force-reinstall --prefer-binary "
  ```
  Suggestion: Pin numpy/scipy to ranges compatible with Slicer's bundled versions, or make the install conditional on those packages being absent or too old, and document the effect.
- haiku on re-check: **rating minor**: PlateRodMorphometryHRpQCT.py:293 calls slicer_pip_install("numpy scipy") with no --upgrade flag, so pip normally leaves already-satisfied numpy and scipy alone. The unpinned install is sloppy, and it may install a missing package, but it does not force-upgrade them. The claim that it "upgrades (or downgrades)" them is not supported by the code. Lines 295-298 use "--upgrade --force-reinstall ... --no-deps plate-rod-thinning>=0.1.7", so the force-reinstall is limited to that package and does not touch numpy or scipy. Both reviewers' 'major' ratings overstate this.
- flash-lite on re-check: **rating concern**: HRpQCTTools/PlateRodMorphometryHRpQCT/PlateRodMorphometryHRpQCT.py line 293 calls slicer_pip_install('numpy scipy') with no version constraints.
- deepseek on re-check: **real: yes, minor**: PlateRodMorphometryHRpQCT.py:293 does run `slicer_pip_install("numpy scipy")` unpinned in Slicer's Python, so the code does what the finding says. However the harm claim is overstated: there is no --upgrade flag, so pip reports "Requirement already satisfied" for the numpy/scipy Slicer already bundles and does not replace them; only a missing package would be installed at latest. The following call (lines 295-298) is correctly guarded with --no-deps, which slicer_pip.py:55-59 permits. Minor environment hygiene issue, not a shared-environment break.

### D4. bone-microarchitecture install forces numpy>=2.0 upgrade of Slicer's bundled numpy
single; category environment; raised by deepseek; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`SlicerBoneImagingToolboxLib/package_status.py:102`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/SlicerBoneImagingToolboxLib/package_status.py#L102): Installing/updating bone-microarchitecture passes `numpy>=2.0,<3.0` and `scipy>=1.18,<2.0` to pip in Slicer's interpreter (package_status.py:102, used by install_command at 323-329 and by BoneMicroarchitecture.py:288). Slicer bundles numpy/scipy; forcing numpy>=2.0 upgrades the bundled numpy for the whole application, which is a known way to break Slicer core and other extensions for users who never open this module. The SimpleITK constraint helper in slicer_pip.py protects only SimpleITK.
  ```
          constraints=("numpy>=2.0,<3.0", "scipy>=1.18,<2.0"),
  ```
  Suggestion: Do not force numpy>=2.0; accept the numpy version Slicer ships (e.g. `numpy>=1.26`) and add a constraint pinning numpy/scipy to the installed versions, as is already done for SimpleITK in slicer_pip_constraints().
- haiku on re-check: **rating concern**: package_status.py:102 gives bone-microarchitecture constraints ("numpy>=2.0,<3.0", "scipy>=1.18,<2.0"). install_commands includes bone-microarchitecture in the set at lines 375-382, so it emits a pip command with these as positional requirements (lines 393-396). The only --constraint file (slicer_pip.py:47-50) pins SimpleITK. If Slicer's bundled numpy is below 2.0 or its scipy is below 1.18, pip upgrades the shared numpy/scipy. This is a real change to Slicer's shared environment, triggered by a user action. It is the same class of issue as D1, so major is appropriate, though not blocking given it is user-initiated and the package itself may need these versions.
- flash-lite on re-check: **rating concern**: SlicerBoneImagingToolboxLib/package_status.py line 102 specifies numpy>=2.0,<3.0 for bone-microarchitecture, which gets installed into Slicer Python.
- deepseek on re-check: **real: yes, major**: package_status.py:102 sets constraints=("numpy>=2.0,<3.0", "scipy>=1.18,<2.0") for bone-microarchitecture, and install_command() appends them to the requirement (package_status.py:323-329) with --upgrade when installed, so pip is asked to raise Slicer's bundled numpy to >=2.0 in Slicer's interpreter. BoneMicroarchitecture.py:288 does the same explicitly: `slicer_pip_install("--upgrade --prefer-binary numpy>=2.0,<3.0 scipy>=1.18,<2.0")`. slicer_pip_constraints() (slicer_pip.py:31-50) only pins SimpleITK, so nothing protects numpy/scipy. Replacing Slicer's bundled numpy affects every extension and Slicer core for users who never open this module; the policy lists pinning/upgrading bundled numpy and scipy as a request-changes item. Major.

### D5. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, blocking, concern)**
Ratings: deepseek blocking, flash-lite ok, haiku concern
- haiku on re-check: **rating concern**: The real environment issues are D1 (PyTorch installed from PyPI via positional requirements, package_status.py:52-53 and 328) and D4 (numpy/scipy lower bounds that force upgrades, package_status.py:102). Both are triggered only by a user clicking Install/Update, and the code does not install anything at import or startup, so I did not check that part. D3 is minor. Taken together the criterion is concern, not blocking. The policy requires changes, but the harm is not the 'serious harm in ordinary use' that the blocking calibration describes. flash-lite's 'ok' ignores D1 and D4.
- flash-lite on re-check: **rating blocking**: Environment violations like installing PyTorch from PyPI and numpy>=2.0 force upgrades in Slicer's shared Python.
- deepseek on re-check: **rating concern**: Environment findings are real but all user-initiated and confirmed by dialog, none at import/startup: PyPI torch via bone-contouring[unet] (package_status.py:46-56, 323-329), numpy>=2.0/scipy>=1.18 upgrade (package_status.py:102; BoneMicroarchitecture.py:288), unpinned `pip install numpy scipy` (PlateRodMorphometryHRpQCT.py:293). No import-time installs, no sys.path/env monkey-patching beyond the module's own TOOLBOX_ROOT insert (BoneImagingToolboxSetup.py:18-20), no bundled Qt/VTK. Two major findings => concern, not blocking.

### D6. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, concern, concern)**
Ratings: deepseek concern, flash-lite ok, haiku minor
- haiku on re-check: **rating concern**: D2 is verified: the Repair action in package_status.py:409-413 always produces a command that slicer_pip.py:55-59 rejects for most packages, so repair fails with a ValueError. That is a real defect in a user-facing function. It is major and not safety-related, which supports a soundness concern. The other soundness points were not checked in depth, so I do not rate this blocking. haiku's 'minor' understates the broken repair path, and flash-lite's 'ok' misses it.
- flash-lite on re-check: **rating concern**: Soundness issues like broken repair actions for multiple packages due to force-reinstall / --no-deps validation rules.
- deepseek on re-check: **rating concern**: Besides the broken Repair path (package_status.py:409-413 vs slicer_pip.py:55-59), the module does long blocking work on the GUI thread: _refresh_packages runs on a QTimer at widget setup (BoneImagingToolboxSetup.py:198) and calls collect_latest_versions with timeout=3 per package (package_status.py:237-247, 194-205) for 11 packages, and pip installs run synchronously under a wait cursor (BoneImagingToolboxSetup.py:341, 365) with no progress reporting. Errors are surfaced via errorDisplay, and the ScriptedLoadableModule structure is conventional, so this is concern rather than worse.


## Findings from some reviewers

### Auto-update replaces the installed folder with unpinned GitHub main code
minor; safety; raised by haiku
- **haiku** (minor, medium confidence, quote partly verified) [`SlicerBoneImagingToolboxLib/updater.py:17`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/SlicerBoneImagingToolboxLib/updater.py#L17): The manual-download updater pulls the current `main` zip and moves it into place, with no hash or signature check. It is user-confirmed and the old folder is kept as a backup, so harm needs a compromised repository or a MITM on HTTPS. Still, the install runs code from an unpinned branch.
  ```
  GITHUB_BRANCH = "main"
  GITHUB_ZIP_URL = f"https://github.com/{GITHUB_REPO}/archive/refs/heads/{GITHUB_BRANCH}.zip"
  ```
  Suggestion: Pin to a release tag or verify the commit SHA against the GitHub API result before replacing files.

### Dependency pins for numpy/scipy in BoneMicroarchitecture setup
minor; environment; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`HRpQCTTools/BoneMicroarchitecture/BoneMicroarchitecture.py:287`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/HRpQCTTools/BoneMicroarchitecture/BoneMicroarchitecture.py#L287): The install requires numpy>=2.0 and scipy>=1.18. Those bounds can conflict with the NumPy build bundled in Slicer, and they change shared packages for every extension on that Python.
  ```
  def install_or_update_core(self):
          slicer_pip_install("--upgrade --prefer-binary numpy>=2.0,<3.0 scipy>=1.18,<2.0")
  ```
  Suggestion: Document the change, and use the lowest bounds the module actually needs.

### ScancoIO install button is dead code, so aimio-py cannot be installed from the module
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`IOTools/ScancoIO/ScancoIO.py:788`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/IOTools/ScancoIO/ScancoIO.py#L788): ScancoIO defines an install helper but never connects it to a widget in _build_import_section/_build_export_section, so a user who opens Scanco I/O without aimio-py installed gets an import error from py_aimio with no in-module way to install it (the error text points at "the module install button").
  ```
      def _install_core(self):
          try:
              self._log("Installing aimio-py...")
              self.logic.install_or_update_core()
  ```
  Suggestion: Either wire _install_core to a button (with a confirmation dialog) or change the error message to point at Bone Imaging > Setup.

### Self-updater extracts a downloaded zip without path validation and can rmtree the toolbox folder
minor; safety; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`SlicerBoneImagingToolboxLib/updater.py:245`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/SlicerBoneImagingToolboxLib/updater.py#L245): The self-updater downloads the GitHub main archive and calls extractall() without validating member paths, then moves the current toolbox folder aside and, on any failure, runs `shutil.rmtree(context.toolbox_root, ignore_errors=True)` before restoring the backup (updater.py:262-265). The download is HTTPS from the author's own repository and the user must confirm a dialog, and a backup is created first, so the practical risk is low; but a crafted archive member (`../`) would be written outside the temp directory, and a failure between the two moves deletes the toolbox folder.
  ```
          with ZipFile(zip_path) as archive:
              archive.extractall(extract_dir)
          extracted_root = _find_extracted_toolbox_root(extract_dir)
          shutil.move(str(context.toolbox_root), str(backup))
  ```
  Suggestion: Validate archive members (reject absolute paths and `..`) before extraction, and avoid rmtree of the toolbox root: move the failed tree to a temp name instead of deleting it.

### Setup module performs blocking network calls on the GUI thread as soon as it is opened
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`Setup/BoneImagingToolboxSetup/BoneImagingToolboxSetup.py:198`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/Setup/BoneImagingToolboxSetup/BoneImagingToolboxSetup.py#L198): Opening the Toolbox Setup module immediately calls package_rows(check_latest=True), which performs one blocking HTTPS request to pypi.org per package (12 packages, timeout=3 each, package_status.py:114/194-205) on the GUI thread under a wait cursor, plus a GitHub API call for the toolbox check. On a slow or firewalled network this freezes Slicer for tens of seconds right after the module is opened, and it contacts pypi.org without the user asking.
  ```
          qt.QTimer.singleShot(0, self._refresh_packages)
  ```
  Suggestion: Run the version checks in a worker thread (or a QProcess) and populate the table when results arrive; make the PyPI query opt-in via the existing "Check package updates" button.

### sys.path mutated at import in every module
minor; environment; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`IOTools/ScancoIO/ScancoIO.py:22`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/IOTools/ScancoIO/ScancoIO.py#L22): Every module (ScancoIO, BatchProcessor, all HRpQCT tools, SpineSegmentationCT, Setup) mutates the shared interpreter's sys.path at import time, and deep_learning_contouring.py additionally rewrites `SlicerBoneImagingToolboxLib.__path__` (lines 18-23). The inserted paths are the extension's own directories, so this is the usual Slicer scripted-module pattern rather than a hostile change, but it does alter global process state for all extensions and can shadow same-named packages.
  ```
  MODULE_DIR = Path(__file__).resolve().parent
  if str(MODULE_DIR) not in sys.path:
      sys.path.insert(0, str(MODULE_DIR))
  TOOLBOX_ROOT = MODULE_DIR.parents[1]
  if str(TOOLBOX_ROOT) not in sys.path:
      sys.path.insert(0, str(TOOLBOX_ROOT))
  ```
  Suggestion: Prefer relative imports inside the installed package or a single guarded bootstrap in SlicerBoneImagingToolboxLib instead of per-module sys.path inserts.
- **haiku** (minor, medium confidence, quote verified) [`IOTools/ScancoIO/ScancoIO.py:22`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/IOTools/ScancoIO/ScancoIO.py#L22): Every module inserts its own directory and the toolbox root at the front of sys.path on import. This can shadow other packages whose names match files in the toolbox, such as `registry`, `masks`, `image_io`, or `derivatives`, for the whole Slicer session. It also adds a path that stays after the module is disabled.
  ```
  MODULE_DIR = Path(__file__).resolve().parent
  if str(MODULE_DIR) not in sys.path:
      sys.path.insert(0, str(MODULE_DIR))
  TOOLBOX_ROOT = MODULE_DIR.parents[1]
  ```
  Suggestion: Use the relative-import or package-qualified imports the extension already uses, or limit sys.path changes to the duration of the import.

### ~10 MB of duplicated PNG assets committed to the repository
minor; packaging; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`CMakeLists.txt:10`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/CMakeLists.txt#L10): The repository commits several multi-megabyte PNGs (resources/icon.png and docs/assets/icon.png are identical 836 KB files; resources/SlicerBoneImagingToolbox.png, docs/assets/SlicerBoneImagingToolbox.png and HRpQCTTools/MotionScoreHRpQCT/Resources/Icons/MotionScoreHRpQCT.png are ~2 MB each; resources/screenshot-slicer-TimelapsedHRpQCT.png is 1.8 MB). This bloats every extension build and download; it does not break loading.
  ```
  set(EXTENSION_SCREENSHOTURLS "https://raw.githubusercontent.com/wallematthias/SlicerBoneImagingToolbox/main/resources/SlicerBoneImagingToolbox.png")
  ```
  Suggestion: Downscale the screenshots/icons and drop the duplicated copies (docs/assets/icon.png duplicates resources/icon.png).

### Batch backend registry imports modules named by an environment variable
info; environment; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`SlicerBoneImagingToolboxLib/batch_backends.py:95`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/SlicerBoneImagingToolboxLib/batch_backends.py#L95): batch_backends.py imports whatever module names are listed in the SLICER_BONE_BATCH_BACKEND_MODULES environment variable and calls their register_private_batch_backends(). This only happens when the user sets that variable (or when one of four hard-coded private package names happens to be installed), so it is opt-in, but it is an import-by-environment-variable path worth documenting.
  ```
  def _private_backend_module_names() -> tuple[str, ...]:
      configured = os.environ.get(PRIVATE_BACKEND_MODULES_ENV_VAR, "")
  ```
  Suggestion: Document the environment variable in docs/tools/batch-processor.md and validate that the imported module lives in an expected package.

### Large binary images committed to the repository
info; utility; raised by haiku; **quote not found in source**
- **haiku** (info, high confidence, quote quote not found) [`resources/icon.png:1`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/resources/icon.png#L1): Multi-megabyte PNGs are tracked, which inflates the clone. This is not a defect.
  ```
  resources/icon.png  (836102 bytes, binary)
  ```
  Suggestion: Optimise or downscale the images.

### No explicit research-use/clinical disclaimer found
info; utility; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`README.md:177`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/README.md#L177): The README documents the MIT license, the GPL-3.0 status of the bone-contouring backend and weights (docs/tools/deep-learning-segmentation.md:146-147), and citations for every method, but I found no explicit research-use / not-for-clinical-use statement in README.md or docs/index.md. For a tool that reports bone density and FEA-derived strength measures this is worth stating explicitly.
  ```
  This extension is distributed under the MIT License. Core packages installed from PyPI or separate repositories are governed by their own license terms.
  ```
  Suggestion: Add a short "Research use only; not a medical device" statement to README.md and docs/index.md.

### Unused machine-fingerprint helper (hostname + MAC) left in MotionScore module
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`HRpQCTTools/MotionScoreHRpQCT/MotionScoreHRpQCT.py:1033`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/HRpQCTTools/MotionScoreHRpQCT/MotionScoreHRpQCT.py#L1033): This helper builds a stable fingerprint from the machine architecture, hostname and MAC address. A repository-wide search finds no caller, so nothing is transmitted today; it is leftover from the removed hosted license service (docs/tools/motion-scoring.md: "The module no longer depends on a hosted license request service"). It is not concealed, but it is exactly the kind of identifier that must not be sent anywhere without opt-in if it is ever wired up again.
  ```
      def _default_device_hash(self):
          machine = platform.machine()
          node = platform.node()
          mac = f"{uuid.getnode():012x}"
          raw = f"{machine}|{node}|{mac}".encode("utf-8")
  ```
  Suggestion: Delete the unused device-hash helper (and the unused _http_json/LICENSE_HTTP_USER_AGENT pair) so no machine identifier can be sent by accident.

### exec() hits are AST-based test harnesses only
info; safety; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`tests/test_scanco_io_module.py:31`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/tests/test_scanco_io_module.py#L31): All exec/eval hits are in tests/, which parse the extension's own source with ast and re-execute a single extracted method into a namespace for unit testing. No user-supplied or downloaded code is executed, so these are harmless test harnesses rather than a concealed payload.
  ```
  exec(compile(ast.Module(body=[method], type_ignores=[]), str(MODULE), "exec"), namespace)
  ```
  Suggestion: No change required; optionally note in the test module docstring why exec is used.
- **haiku** (info, high confidence, quote verified) [`tests/test_slicer_pip.py:102`](https://github.com/wallematthias/SlicerBoneImagingToolbox/blob/35c54aee31861ed52260fcb88f7ce8a8383f4faf/tests/test_slicer_pip.py#L102): These exec calls compile AST nodes extracted from the module's own source inside unit tests, to exercise private helpers. They do not run at runtime. The same pattern appears in several test files. I see no harm, and this matches the mechanical hint.
  ```
  exec(compile(ast.Module(body=[method], type_ignores=[]), str(path), "exec"), namespace)
  ```
  Suggestion: None required.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Well-documented, well-tested bone-imaging extension with MIT licensing and no concealed or exfiltrating behavior; network use is limited to PyPI/GitHub/Zenodo and is documented. The blocking problem is environment: Toolbox Setup installs PyTorch from PyPI into Slicer's Python via the bone-contouring[unet] constraints instead of the PyTorch extension, and forces numpy>=2.0 / unpinned numpy+scipy into the shared interpreter. Also major: the Repair action always fails (--force-reinstall without --no-deps). Minor: unvalidated zip extraction in the self-updater, GUI-thread PyPI queries on module open, dead ScancoIO install button, ~10 MB duplicated PNGs.
Not checked: Did not read the large module sources in full: HRpQCTTools/ParOSolFEA/ParOSolFEA.py (801 KB), IOTools/BatchProcessor/BatchProcessor.py (274 KB), HRpQCTTools/TimelapsedHRpQCT/TimelapsedHRpQCT.py (448 KB), HRpQCTTools/BoneMicroarchitecture/BoneMicroarchitecture.py, HRpQCTTools/SegmentationHRpQCT/Segme; Did not inspect the binary PNG assets (2 MB icons/screenshots) or verify their contents.; Did not verify the PyPI packages the extension installs (aimio-py, bone-contouring, timelapsed-hrpqct, motionscorehrpqct, spine-segment, parosol-py, plate-rod-thinning, bone-microarchitecture, voidspace, bone-mechanoregulation) or their transitive dependency sets, licenses, or whether they pull torc; Did not verify the Zenodo U-Net weights record (14755838) or the MotionScore model catalog release assets, their licenses, or the SHA256 values used for verification.; Did not build the extension or run its tests; CMake install completeness was checked by comparing CMakeLists.txt file lists against the repository file listing only.; Did not verify that the catalog revision (branch 'main') resolves to the stated commit 35c54aee31861ed52260fcb88f7ce8a8383f4faf, or that the GitHub repository is reachable.

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
The BoneImagingToolbox extension is well-structured, thoroughly documented, and properly packaged for 3D Slicer. All source files, CMake configurations, and licenses are correct, and no safety or security issues were identified. 🟢 Recommend merge
Not checked: Dynamic test files executing compiled AST snippets (part of unit test suites validating module parsers and runner setups)

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I found no malicious or concealed behaviour and no blocking issue in the files I read. The MIT license permits distribution. The main concerns are environment-related: several setup paths install or reinstall packages into Slicer's shared Python (numpy/scipy are reinstalled without pins, and a bone-contouring install path may pull PyTorch from PyPI instead of the PyTorch extension). The update path downloads unpinned `main` code from GitHub, and generic sys.path insertion happens at import. Most of these are user-triggered from the Setup module, so they are fixable rather than blocking. I could not inspect the largest modules in full, so coverage is partial.
Not checked: The GitHub source at commit 35c54ae was not fetched; I reviewed only the copies in the provided file contents and tool reads.; Most of the large modules were not read in full: TimelapsedHRpQCT.py (448 KB), ParOSolFEA.py (801 KB), BatchProcessor.py, MotionScoreHRpQCT.py (beyond the license/HTTP helper), and SegmentationHRpQCT.py.; MotionScore's device-fingerprint helper (_default_device_hash, MotionScoreHRpQCT.py:1033) and its HTTP helper (_http_json, line 1040) have no call site I could find; the endpoint they would contact was not identified.; Model download sources and checksums (bone-contouring weights, MotionScore model_catalog.json from GitHub releases) were not verified.; Licenses of bundled or downloaded third-party code and weights (Zenodo record, parosol-py, spine-segment, and others) were not checked.; No build, test run, or Slicer launch was performed. Installed-layout sys.path behaviour (lib/Slicer-*/qt-scripted-modules) was not verified.; Catalog scm_revision is `main`, a branch reference. The reviewed commit is 35c54ae as given in the prompt.
Questions for the author: Why does the Plate/Rod setup install numpy and scipy without version bounds, and can that be limited to what Slicer's bundled versions allow?; Can the bone-contouring U-Net path use Slicer's PyTorch extension instead of pip-installing torch through the `unet` extra?; Is the MotionScore `_default_device_hash` / `_http_json` licence-check code still in use? If so, which endpoint receives the hashed hostname and MAC, and is it opt-in?; Should the catalog entry pin a tag or commit instead of `main` for reproducible catalog builds?

