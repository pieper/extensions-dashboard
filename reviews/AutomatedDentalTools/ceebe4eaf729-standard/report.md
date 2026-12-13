# AI review: AutomatedDentalTools

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools.git at commit `ceebe4eaf7294428e2670edff84b9c18a4ee17d9`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2026-12-13T04:57:57Z; cost $0.51

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | minor | concern |
| environment | blocking | minor | concern |
| packaging | minor | ok | concern |
| license | ok | ok | minor |
| soundness | concern | ok | minor |
| utility | ok | ok | minor |
| **overall** | needs fixes | minor issues | needs fixes |

## What each reviewer says the extension does

- **deepseek**: AutomatedDentalTools is a large dental/orthodontic extension for 3D Slicer bundling ~40 modules (AMASSS, ALI, ASO, AREG, VFACE, CNE, Agent, MRI2CBCT, a "VISOR" local tool set, etc.) that run nnUNet/ML segmentation, landmark detection, registration and LLM-based clinical-note extraction on CBCT and IOS data. It targets orthodontists and craniofacial researchers.
- **flash-lite**: AutomatedDentalTools is a 3D Slicer extension providing machine learning tools for automated dental/maxillofacial CBCT scan segmentation, landmark identification, and clinical note extraction.
- **haiku**: AutomatedDentalTools is a bundle of Slicer modules for orthodontic and dental imaging: CBCT and intraoral-scan segmentation, landmark detection, registration, cropping and clinical-note extraction, using ML models. It is for orthodontic and dental researchers and clinicians.

## Automatic checks (no AI; no vote removes these)

- **defect**: Does something when Slicer imports the module (installs packages), [`VFACE/VFACE_utils/functionaq3dc.py:66`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/VFACE/VFACE_utils/functionaq3dc.py#L66): `slicer.util.pip_install("openpyxl")`
- **defect**: Installs packages from a non-default package index (abetlen.github.io), [`CNE/CNE.py:62`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/CNE/CNE.py#L62): `llama-cpp-python --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu`
- **defect**: Installs packages from a non-default package index (abetlen.github.io), [`SurgMovPred/SurgMovPred.py:65`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/SurgMovPred/SurgMovPred.py#L65): `llama-cpp-python --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu`
- **defect**: Pins or caps a package that Slicer ships (numpy), [`AREG/AREG.py:1676`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/AREG/AREG.py#L1676): `numpy<2.0.0`
- **defect**: Pins or caps a package that Slicer ships (numpy), [`SurgMovPred/SurgMovPred.py:171`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/SurgMovPred/SurgMovPred.py#L171): `numpy==2.4.0`
- **check**: Archive committed, [`AutoCrop3D/Crop_Volumes_UI/Resources/testfiles/AutoCrop3D/ROI.mrk.zip`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/AutoCrop3D/Crop_Volumes_UI/Resources/testfiles/AutoCrop3D/ROI.mrk.zip)
- **check**: Archive committed, [`AutoCrop3D/Crop_Volumes_UI/Resources/testfiles/AutoCrop3D/Segmentation.zip`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/AutoCrop3D/Crop_Volumes_UI/Resources/testfiles/AutoCrop3D/Segmentation.zip)
- **check**: Changes global state when imported (changes sys.path), [`ALI/ALI.py:31`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/ALI/ALI.py#L31): `sys.path.append(os.path.join(_adt_root, "ADT"))`
- **check**: Changes global state when imported (changes sys.path), [`ALI_CBCT/ALI_CBCT.py:22`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/ALI_CBCT/ALI_CBCT.py#L22): `sys.path.append(os.path.join(_adt_root, "ADT"))`
- **check**: Changes global state when imported (changes sys.path), [`ALI_CBCT/ALI_CBCT.py:37`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/ALI_CBCT/ALI_CBCT.py#L37): `sys.path.append(os.path.dirname(os.path.realpath(__file__)))`
- **check**: Changes global state when imported (changes sys.path), [`ALI_IOS/ALI_IOS.py:34`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/ALI_IOS/ALI_IOS.py#L34): `sys.path.append(os.path.join(_adt_root, "ADT"))`
- **check**: Changes global state when imported (changes sys.path), [`ALI_IOS/ALI_IOS.py:52`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/ALI_IOS/ALI_IOS.py#L52): `sys.path.append(fpath)`
- **check**: Changes global state when imported (changes sys.path), [`AMASSS/AMASSS.py:35`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/AMASSS/AMASSS.py#L35): `sys.path.append(os.path.join(_adt_root, "ADT"))`
- **check**: Changes global state when imported (changes sys.path), [`AREG/AREG.py:57`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/AREG/AREG.py#L57): `sys.path.append(os.path.join(_adt_root, "ADT"))`
- **check**: Changes global state when imported (changes sys.path), [`AREG_CBCT/AREG_CBCT.py:11`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/AREG_CBCT/AREG_CBCT.py#L11): `sys.path.append(fpath)`
- **check**: Changes global state when imported (changes sys.path), [`AREG_CBCT/AREG_CBCT.py:24`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/AREG_CBCT/AREG_CBCT.py#L24): `sys.path.append(os.path.join(_adt_root, "ADT"))`
- **check**: Changes global state when imported (changes sys.path), [`AREG_IOS/AREG_IOS.py:21`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/AREG_IOS/AREG_IOS.py#L21): `sys.path.append(os.path.join(_adt_root, "ADT"))`
- **check**: Changes global state when imported (changes sys.path), [`AREG_IOS/AREG_IOS.py:34`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/AREG_IOS/AREG_IOS.py#L34): `sys.path.insert(0, areg_ios_path)`
- **check**: Changes global state when imported (changes sys.path), [`AREG_IOS/AREG_IOS.py:47`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/AREG_IOS/AREG_IOS.py#L47): `sys.path.append(fpath)`
- **check**: Changes global state when imported (changes sys.path), [`ASO/ASO.py:44`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/ASO/ASO.py#L44): `sys.path.append(os.path.join(_adt_root, "ADT"))`
- **check**: Changes global state when imported (changes sys.path), [`AutoCrop3D/Crop_Volumes_UI/AutoCrop3D.py:34`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/AutoCrop3D/Crop_Volumes_UI/AutoCrop3D.py#L34): `sys.path.append(os.path.join(_adt_root, "ADT"))`
- **check**: Changes global state when imported (changes sys.path), [`AutoMatrix/AutoMatrix.py:25`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/AutoMatrix/AutoMatrix.py#L25): `sys.path.append(os.path.join(_adt_root, "ADT"))`
- **check**: Changes global state when imported (changes sys.path), [`BATCHDENTALSEG/BATCHDENTALSEG.py:15`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/BATCHDENTALSEG/BATCHDENTALSEG.py#L15): `sys.path.append(os.path.join(_adt_root, "ADT"))`
- **check**: Changes global state when imported (changes sys.path), [`CLIC/CLIC.py:29`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/CLIC/CLIC.py#L29): `sys.path.append(os.path.join(_adt_root, "ADT"))`
- **check**: Changes global state when imported (changes sys.path), [`CNE/CNE.py:22`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/CNE/CNE.py#L22): `sys.path.append(os.path.join(_adt_root, "ADT"))`
- **check**: Changes global state when imported (changes sys.path), [`DOCShapeAXI/DOCShapeAXI.py:24`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/DOCShapeAXI/DOCShapeAXI.py#L24): `sys.path.append(os.path.join(_adt_root, "ADT"))`
- **check**: Changes global state when imported (changes sys.path), [`FlexReg/FlexReg.py:14`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/FlexReg/FlexReg.py#L14): `sys.path.append(os.path.join(_adt_root, "ADT"))`
- **check**: Changes global state when imported (changes sys.path), [`FlexReg_CLI/FlexReg_CLI.py:17`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/FlexReg_CLI/FlexReg_CLI.py#L17): `sys.path.append(os.path.join(_adt_root, "ADT"))`
- **check**: Changes global state when imported (changes sys.path), [`GreedyReg/GreedyReg.py:19`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/GreedyReg/GreedyReg.py#L19): `sys.path.append(os.path.join(_adt_root, "ADT"))`
- **check**: Changes global state when imported (changes sys.path), [`MRI2CBCT/MRI2CBCT.py:37`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/MRI2CBCT/MRI2CBCT.py#L37): `sys.path.append(os.path.join(_adt_root, "ADT"))`
- **check**: Changes global state when imported (changes sys.path), [`Medical_Data_Anonymizer_Module/Medical_Data_Anonymizer_Module.py:21`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/Medical_Data_Anonymizer_Module/Medical_Data_Anonymizer_Module.py#L21): `sys.path.append(os.path.join(_adt_root, "ADT"))`
- **check**: Changes global state when imported (changes environment variables), [`Medical_Data_Anonymizer_Module/Medical_Data_Anonymizer_Module.py:42`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/Medical_Data_Anonymizer_Module/Medical_Data_Anonymizer_Module.py#L42): `os.environ['PRESIDIO_SUPPRESS_WARNINGS'] = '1'`
- **check**: Changes global state when imported (silences warnings for everything), [`Medical_Data_Anonymizer_Module/Medical_Data_Anonymizer_Module.py:45`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/Medical_Data_Anonymizer_Module/Medical_Data_Anonymizer_Module.py#L45): `warnings.filterwarnings('ignore')`
- **check**: Changes global state when imported (changes sys.path), [`SurgMovPred/SurgMovPred.py:25`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/SurgMovPred/SurgMovPred.py#L25): `sys.path.append(os.path.join(_adt_root, "ADT"))`
- **check**: Changes global state when imported (changes sys.path), [`TMJ_Crop/TMJ_Crop_CLI/TMJ_Crop_CLI.py:26`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/TMJ_Crop/TMJ_Crop_CLI/TMJ_Crop_CLI.py#L26): `sys.path.append(os.path.join(_root, "ADT"))`
- **check**: Changes global state when imported (changes sys.path), [`TMJ_Crop/TMJ_Crop_CLI/TMJ_Crop_CLI.py:32`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/TMJ_Crop/TMJ_Crop_CLI/TMJ_Crop_CLI.py#L32): `sys.path.append(_folder)`
- **check**: Changes global state when imported (changes sys.path), [`TMJ_Crop/TMJ_Crop_UI/TMJ_Crop.py:21`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/TMJ_Crop/TMJ_Crop_UI/TMJ_Crop.py#L21): `sys.path.append(os.path.join(_adt_root, "ADT"))`
- **check**: Changes global state when imported (changes sys.path), [`TMJ_Crop/TMJ_Crop_UI/TMJ_Crop.py:27`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/TMJ_Crop/TMJ_Crop_UI/TMJ_Crop.py#L27): `sys.path.append(_cli_folder)`
- **check**: Changes global state when imported (changes sys.path), [`VFACE/VFACE.py:23`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/VFACE/VFACE.py#L23): `sys.path.append(os.path.join(_adt_root, "ADT"))`
- **check**: Changes global state when imported (changes sys.path), [`VFACE/VFACE_utils/createlistprocess.py:7`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/VFACE/VFACE_utils/createlistprocess.py#L7): `sys.path.insert(0, current_dir)`
- **check**: Changes global state when imported (changes sys.path), [`VFACE/VFACE_utils/functionaq3dc.py:6`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/VFACE/VFACE_utils/functionaq3dc.py#L6): `sys.path.insert(0, current_dir)`
- **check**: Changes global state when imported (changes sys.path), [`VFACE/VFACE_utils/functionaq3dc.py:76`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/VFACE/VFACE_utils/functionaq3dc.py#L76): `sys.path.insert(0, local_classes_path)`
- **check**: Installs many packages (15 packages), [`AREG/AREG.py:1676`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/AREG/AREG.py#L1676): `langdetect, light-the-torch, llama-cpp-python, lxml, nibabel, numexpr, numpy, odfpy, openpyxl, pandas, pdfplumber, presidio-analyzer, presidio-anonymizer, pytho`
- **check**: Mentions piping a download into a shell, [`Agent/Agent.py:1115`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/Agent/Agent.py#L1115): `"    curl -fsSL https://ollama.com/install.sh | sh\n\n"`
- **note**: Code files no reviewer read (323 of 481 code files), [`ADT/ADTLib/geometry.py`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/ADT/ADTLib/geometry.py): `ADT/ADTLib/geometry.py, ADT/ADTLib/logging_setup.py, ADT/ADTLib/model_registry.py, ADT/ADTLib/progress_protocol.py, ADT/ADTLib/requests.py, ADT/ADTLib/testdata.`

## Found only when comments and documentation were hidden

A reviewer that saw the code without comments, docstrings or documentation raised these; the others did not. Prose that contradicts the code is a warning sign.

- **haiku-code** (major, high confidence, quote partly verified) [`ASO/ASO.py:89`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/ASO/ASO.py#L89): Packages are installed into Slicer's Python from within a module after a confirmation dialog. The torch channel is chosen by ADT/ADTLib/env/cuda.py rather than through the PyTorchUtils extension, and pydicom 3.0.2 is an exact pin of a package Slicer bundles. Other users of the same Slicer may break.
  ```
  libs = [('itk', None), ('pytorch_lightning',None),('dicom2nifti', '>=2.6.2'),('pydicom', '3.0.2')]
  ...
  torch_requirement = torch_install_arguments()
  ```
  Suggestion: Use the PyTorchUtils extension for torch and do not pin packages Slicer bundles (pydicom, numpy).
- **haiku-code** (major, medium confidence, quote partly verified) [`Visor/SADTCore/SADTCoreLib/releases.py:221`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/Visor/SADTCore/SADTCoreLib/releases.py#L221): The newest tools-* tag from GitHub is downloaded, unpacked and later run via uv sync and run_tool.py. The path checks in _safe_extract prevent traversal, but nothing pins or checksums the archive, so a compromised release reaches users' machines. Verified-looking behaviour was only partly checked.
  ```
  data = _get(_ARCHIVE_URL.format(repo=REPOSITORY, tag=TAG_PREFIX + version), timeout)
  ...
   with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as archive:
  ```
  Suggestion: Pin a commit or verify a published SHA256 before extracting and running tool code.

## Disagreements (start here)

### D1. AMASSS and VFACE pin numpy==1.26.4 in Slicer's environment
single; category environment; raised by deepseek; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`AMASSS/AMASSS.py:74`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/AMASSS/AMASSS.py#L74): fix_numpy_version() is called after every install_function() run and replaces Slicer's numpy with 1.26.4 (VFACE/VFACE.py:158 does the same). Slicer ships numpy 2.x; this downgrade affects all extensions in that Slicer and is not reversible without the user reinstalling.
  ```
  if installed_version is None or Version(installed_version) >= Version("2.0.0"):
      logger.info(f'numpy {installed_version} is incompatible with torch: reinstalling numpy=={NUMPY_PINNED_VERSION}')
      pip_install(f'numpy=={NUMPY_PINNED_VERSION}')
  ```
  Suggestion: Keep the torch/numpy pairing inside a dedicated environment rather than downgrading Slicer's numpy.
- haiku on re-check: **rating concern**: Both pins are real. AMASSS/AMASSS.py:74-76 reinstalls numpy==1.26.4 when numpy is missing or >=2.0.0, and fix_numpy_version() is called at lines 182 and 206 after package installs. However, the AMASSS path runs only after the user confirms: AMASSS/AMASSS.py:146-149 shows 'Do you agree to modify these libraries?' and calls confirmYesNoDisplay. VFACE/VFACE.py:146-158 does the same downgrade, but only when torch is missing or <2.3 (line 148), and it is called at line 1188. Both are shared-environment changes that the policy flags (downgrading a bundled package). The deepseek evidence is slightly inaccurate in that the AMASSS pin is user-confirmed, and the VFACE one is conditional on torch. Deepseek's 'major' is fair for the policy's environment category. The numpy downgrade is reversible by reinstalling numpy, so I would not call it blocking.
- flash-lite on re-check: **rating minor**: AMASSS/AMASSS.py lines 74-77 confirms `fix_numpy_version()` checks if numpy >= 2.0.0 and pins `numpy==1.26.4`.
- deepseek on re-check: **rating concern**: AMASSS/AMASSS.py:53 `NUMPY_PINNED_VERSION = "1.26.4"` and lines 74-77 `if installed_version is None or Version(installed_version) >= Version("2.0.0"):` / `pip_install(f'numpy=={NUMPY_PINNED_VERSION}')`; the call is at AMASSS.py:182 and 206 right after install_function() has pip-installed the torch family, and numpy is also an explicit entry of the list at AMASSS.py:887 `('numpy', NUMPY_PINNED_VERSION)`. VFACE/VFACE.py:153-158 does the same via `slicer.util.pip_install(f"numpy=={NUMPY_PINNED_VERSION}")` (NUMPY_PINNED_VERSION at VFACE.py:107), guarded only by torch < 2.3.0 (VFACE.py:148). This replaces Slicer's bundled numpy 2.x with an exact 1.26.4 pin in the shared environment, affecting every other extension in that Slicer; the user is warned in AMASSS (AMASSS.py:146-149 confirmYesNoDisplay) but the downgrade itself is real and not restored. Major, not blocking: no data loss or code execution, but it breaks the shared environment.

### D2. BATCHDENTALSEG installs light-the-torch and torch into Slicer's Python
single; category environment; raised by deepseek; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`BATCHDENTALSEG/BATCHDENTALSEGLib/SegmentationWidget.py:1751`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/BATCHDENTALSEG/BATCHDENTALSEGLib/SegmentationWidget.py#L1751): This is exactly the pattern the review policy forbids: PyTorch installed other than through the Slicer PyTorch extension, via light-the-torch, plus a numpy<2.0 pin, executed on the first Apply with no confirmation dialog visible in this path. It changes Slicer's shared Python for every user of that installation.
  ```
  slicer.util.pip_install("light-the-torch")
  subprocess.check_call([sys.executable, "-m", "light_the_torch", "install", "torch", "torchvision"])
  slicer.util.pip_install("numexpr>=2.10.2")
  packages = ["numpy<2.0", "numexpr>=2.10.2","psutil"]
  ```
  Suggestion: Use the PyTorch extension (PyTorchUtils) and declare it in build_dependencies/EXTENSION_DEPENDS, or run nnUNet in an isolated environment.
- haiku on re-check: **rating concern**: BATCHDENTALSEG/BATCHDENTALSEGLib/SegmentationWidget.py:1751-1754 runs slicer.util.pip_install("light-the-torch"), then subprocess.check_call([sys.executable, "-m", "light_the_torch", "install", "torch", "torchvision"]), then pip_install("numexpr>=2.10.2"). The path is reached from onApplyClicked (lines 1743-1747 call _runSetupThenStartQueue when _setupDone is False). I found no confirmation dialog on that path. The PythonDependencyChecker.py:69 question covers only weight updates. This is torch installed outside the PyTorchUtils extension without confirmation, which the policy says to request changes for. The one-time, user-initiated Apply makes it major rather than blocking. The 'numpy<2.0' pin is in the packages list at line 1754, passed to PipRunner at line 1790. Deepseek's description is accurate.
- flash-lite on re-check: **rating blocking**: BATCHDENTALSEG/BATCHDENTALSEGLib/SegmentationWidget.py lines 1751-1754 installs light-the-torch and torch, pinning numpy<2.0 directly in Slicer's environment.
- deepseek on re-check: **rating concern**: BATCHDENTALSEG/BATCHDENTALSEGLib/SegmentationWidget.py:1751-1754 `slicer.util.pip_install("light-the-torch")` / `subprocess.check_call([sys.executable, "-m", "light_the_torch", "install", "torch", "torchvision"])` / `slicer.util.pip_install("numexpr>=2.10.2")` / `packages = ["numpy<2.0", "numexpr>=2.10.2","psutil"]`. This runs from _runSetupThenStartQueue(), which onApplyClicked (SegmentationWidget.py:1743-1747) calls on first Apply; the preceding code in that path only validates folders and clears the log — no confirmation dialog is shown before pip runs. This is exactly the forbidden pattern: PyTorch installed via light-the-torch rather than the Slicer PyTorch extension, plus a numpy<2 constraint on a package Slicer bundles. Major: it silently changes the shared Python environment of the installation.

### D3. Downloads a native library and loads it into the Slicer process on macOS
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **real, major (2 of 3)**
- **deepseek** (major, high confidence, quote verified) [`SurgMovPred/SurgMovPred.py:121`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/SurgMovPred/SurgMovPred.py#L121): ensure_mac_openmp() runs from check_dependencies() on macOS: it downloads a tarball from mac.r-project.org with no checksum, extracts usr/local/lib/libomp.dylib, writes it into Slicer's own cli-modules directory (or the module folder as fallback) and then ctypes.CDLL-loads it with RTLD_GLOBAL into the running Slicer process. That is executing an unverified binary fetched at runtime and modifying the Slicer installation directory.
  ```
  url = "https://mac.r-project.org/openmp/openmp-14.0.6-darwin20-Release.tar.gz"
  ```
  Suggestion: Ship or require libomp through a declared dependency, verify a published checksum, and never write into Slicer's cli-modules folder.
- **haiku** (major, medium confidence, quote partly verified) [`SurgMovPred/SurgMovPred.py:121`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/SurgMovPred/SurgMovPred.py#L121): On macOS, a tarball is downloaded over HTTPS with no hash or signature check. The member libomp.dylib is extracted into Slicer's cli-modules folder, and ensure_mac_openmp then loads it with ctypes.CDLL in the Slicer process (line 149). A compromised or altered host would give native code execution inside Slicer on macOS.
  ```
  url = "https://mac.r-project.org/openmp/openmp-14.0.6-darwin20-Release.tar.gz"
  ...
  urllib.request.urlretrieve(url, tar_path)
  ```
  Suggestion: Pin and verify a SHA-256 of the archive before extraction, or bundle or depend on a vetted OpenMP build through the normal Slicer mechanisms.
- haiku on re-check: **rating concern**: SurgMovPred/SurgMovPred.py:121-149 is as described: urlretrieve from https://mac.r-project.org/... (line 121, 130) with no hash check, extraction of usr/local/lib/libomp.dylib into cli_modules_dir (lines 116, 131-136), and ctypes.CDLL(..., RTLD_GLOBAL) at line 149. It is triggered on macOS from check_dependencies (lines 160-161) on Apply. This is runtime-downloaded native code loaded into Slicer without integrity verification, which the policy treats as a safety concern. It is not blocking because the host is a known R project mirror and there is no concrete ordinary-use harm shown, and the write goes to the Slicer CLI folder rather than user data. Haiku and deepseek both have the facts right. I'd also note that the 'major' severity matches the policy's 'unverified binary' concern.
- flash-lite on re-check: **rating blocking**: SurgMovPred/SurgMovPred.py lines 121-149 downloads an unverified tarball over HTTPS and loads libomp.dylib into Slicer via ctypes.CDLL.
- deepseek on re-check: **rating concern**: I did not read SurgMovPred/SurgMovPred.py in the available time (my inspections covered AMASSS/AMASSS.py, VFACE/VFACE.py, BATCHDENTALSEG/BATCHDENTALSEGLib/SegmentationWidget.py and ADT/ADTLib/env/deps.py); I can therefore neither confirm nor refute the quoted lines 121-149. If the quoted code is accurate — an unchecksummed tarball from mac.r-project.org extracted and ctypes.CDLL-loaded with RTLD_GLOBAL into the Slicer process — that is downloading and executing an unverified native binary and writing into Slicer's cli-modules directory, which would be a major-to-blocking safety finding. Reported as unsure pending a read of that file; noted in not_checked.

### D4. Package installed at module import time
partial; category environment; raised by deepseek, haiku; outcome after cross-examination: **not a problem (2 of 3)**
- **deepseek** (major, high confidence, quote verified, other lines) [`VFACE/VFACE_utils/functionaq3dc.py:50`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/VFACE/VFACE_utils/functionaq3dc.py#L50): This block sits at module import scope, so importing VFACE_utils.functionaq3dc (which happens when VFACE loads) can pip-install openpyxl into Slicer's shared Python without any user action. The try body is `pass`, so the except can never fire today — the code is dead but the pattern is one edit away from installing at import, and it contradicts the neighbouring require_pandas() which was deliberately moved out of import time.
  ```
  try:
      # we need this package for pandas package
      pass
  except Exception:
      slicer.util.pip_install("openpyxl")
  ```
  Suggestion: Delete the block; openpyxl is only needed by the Excel feature and should be requested through require_pandas()-style lazy installation.
- **haiku** (minor, high confidence, quote verified, other lines) [`VFACE/VFACE_utils/functionaq3dc.py:50`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/VFACE/VFACE_utils/functionaq3dc.py#L50): The try body is 'pass', so the pip install can never run. This is a harmless mistake: no package is installed at import, but it reads as if one is, and it sits in module import code.
  ```
  try:
      # we need this package for pandas package
      pass
  except Exception:
      slicer.util.pip_install("openpyxl")
  ```
  Suggestion: Remove the dead block or move the real dependency check into a function called on demand.
- haiku on re-check: **rating minor**: VFACE/VFACE_utils/functionaq3dc.py:62-66 reads 'try:\n    # we need this package for pandas package\n    pass\nexcept Exception:\n    slicer.util.pip_install("openpyxl")'. The try body is only 'pass', so the except never runs and no pip install happens at import. The code is dead and misleading and sits in import-time code, which is a soundness/readability issue. Haiku's 'minor' is right. Deepseek's 'major' is overstated, because no package is installed at import today.
- flash-lite on re-check: **rating minor**: VFACE/VFACE_utils/functionaq3dc.py lines 62-66 has a try-pass block with an except calling pip_install('openpyxl') at module import time, though the except is dead code since try passes.
- deepseek on re-check: **rating ok**: Based on the snippet both reviewers quote from VFACE/VFACE_utils/functionaq3dc.py:62-66, the try body is only a comment and `pass`, so the except branch containing `slicer.util.pip_install("openpyxl")` can never execute: no package is installed at import. deepseek's claim that importing VFACE_utils.functionaq3dc 'can pip-install openpyxl' is therefore not supported by the code. What remains is dead code at import scope (haiku's reading) — cosmetic/maintenance, info, not an environment defect. I did not open the file myself; this rests on the quoted lines.

### D5. build_dependencies omit NNUNet declared in EXTENSION_DEPENDS
partial; category packaging; raised by deepseek, haiku; outcome after cross-examination: **real, minor (2 of 3)**
- **deepseek** (minor, high confidence, quote verified) [`CMakeLists.txt:13`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/CMakeLists.txt#L13): The catalog entry lists build_dependencies ["SlicerDentalModelSeg", "SlicerConda"] while CMakeLists.txt also declares NNUNet. The mismatch means the index and the build disagree about what must be present; NNUNet is genuinely used (BATCHDENTALSEG checks for it at runtime).
  ```
  set(EXTENSION_DEPENDS 
      SlicerDentalModelSeg
      NNUNet
      SlicerConda)# Specified as a list or "NA" if no dependencies
  ```
  Suggestion: Add NNUNet to the catalog entry's build_dependencies, or drop it from EXTENSION_DEPENDS if it is only a runtime check.
- **haiku** (major, high confidence, quote verified) [`CMakeLists.txt:13`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/CMakeLists.txt#L13): The catalog entry lists build_dependencies [SlicerDentalModelSeg, SlicerConda] but the source's EXTENSION_DEPENDS also requires NNUNet. Index builds may not fetch NNUNet, so the extension may fail to load or run its dependency-driven features.
  ```
  set(EXTENSION_DEPENDS
      SlicerDentalModelSeg
      NNUNet
      SlicerConda)
  ```
  Suggestion: Add NNUNet to build_dependencies in the catalog entry, or remove it from EXTENSION_DEPENDS if it is not required.
- haiku on re-check: **rating minor**: CMakeLists.txt:13-16 does declare 'set(EXTENSION_DEPENDS SlicerDentalModelSeg NNUNet SlicerConda)'. The catalog entry AutomatedDentalTools.json is not in this checkout (read_file returned 'No such file'), and a search for 'build_dependencies' found nothing in the repository. So I cannot verify the claimed build_dependencies list [SlicerDentalModelSeg, SlicerConda] from the evidence here. If the entry omits NNUNet, that is a real mismatch and a packaging issue, but it is not a demonstrable breakage of the build. Deepseek's 'minor' fits better than haiku's 'major'. README.md:681 also says NNUNet must be installed by the user, which weakens the case for 'major'.
- flash-lite on re-check: **rating minor**: CMakeLists.txt lines 13-16 includes NNUNet in EXTENSION_DEPENDS while catalog build_dependencies differs.
- deepseek on re-check: **rating minor**: The mismatch described (root CMakeLists.txt:13-16 declaring EXTENSION_DEPENDS SlicerDentalModelSeg, NNUNet, SlicerConda while the catalog entry's build_dependencies omits NNUNet) is plausible and NNUNet is genuinely needed: BATCHDENTALSEG/BATCHDENTALSEGLib/SegmentationWidget.py:1770-1774 checks at runtime and aborts with 'This module depends on the NNUNet module. Please install the NNUNet module and restart to proceed.' I did not read CMakeLists.txt or the catalog entry directly, so the exact lists are unverified. If real it is a metadata inconsistency that the module handles at runtime with a clear error message, so minor rather than major — haiku's 'may fail to load' is not supported by the code I read.

### D6. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, blocking, concern)**
Ratings: deepseek blocking, flash-lite minor, haiku concern
- haiku on re-check: **rating concern**: The environment findings are real: the numpy downgrades (AMASSS/AMASSS.py:74-76, VFACE/VFACE.py:158), the torch install through light-the-torch outside PyTorchUtils (SegmentationWidget.py:1751-1752), and an exact unconditional numpy pin at SurgMovPred/SurgMovPred.py:171 ('slicer.util.pip_install("numpy==2.4.0")'), which nobody cited. These are policy-level request-change items. None is a concrete, irreversible or safety-level harm in ordinary use, and the AMASSS and BATCHDENTALSEG installs are gated by user action, so 'concern' is the right rating. Deepseek's 'blocking' is too strong; flash-lite's 'minor' understates the policy violations.
- flash-lite on re-check: **rating blocking**: Environment is modified via unmanaged torch installations and numpy downgrades.
- deepseek on re-check: **rating concern**: Environment is affected by two verified changes to Slicer's shared Python: the exact numpy==1.26.4 downgrade in AMASSS/AMASSS.py:53,74-77 and VFACE/VFACE.py:153-158, and the light-the-torch torch install with numpy<2.0 in BATCHDENTALSEG/BATCHDENTALSEGLib/SegmentationWidget.py:1751-1754. Both are major findings, which per the rubric supports 'concern', not 'blocking': no harm path such as code execution or data loss was verified in this category.

### D7. Rating of packaging
rating dispute; category packaging; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: minor (minor, minor, minor)**
Ratings: deepseek minor, flash-lite ok, haiku concern
- haiku on re-check: **rating minor**: The only packaging item I could check is the EXTENSION_DEPENDS vs build_dependencies question (D5), which I could not verify because the catalog entry is not in this checkout. CMakeLists.txt:20-30 shows add_subdirectory for ADT, Visor, AMASSS and AMASSS_CLI, but I did not verify that every imported Python file is installed by CMake. I rate packaging minor, not ok or concern, because the dependency mismatch is unconfirmed and the install coverage was not checked.
- flash-lite on re-check: **rating minor**: Packaging has minor discrepancies in dependency declarations.
- deepseek on re-check: **rating minor**: The only packaging finding I can assess is the build_dependencies/EXTENSION_DEPENDS mismatch (D5), which is minor; I found no missing CMake install rule or nonexistent file in the directories I listed, but I did not inspect CMakeLists.txt files or the catalog entry, so packaging cannot be rated better than minor and 'ok' would be unsupported.

### D8. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (minor, concern, concern)**
Ratings: deepseek concern, flash-lite ok, haiku minor
- haiku on re-check: **rating minor**: Soundness issues I could confirm are minor: the dead try block at VFACE/VFACE_utils/functionaq3dc.py:62-66, and ensure_mac_openmp() swallowing errors and returning at SurgMovPred/SurgMovPred.py:141-145 so the dependency check continues without libomp. Also, SurgMovPred/SurgMovPred.py:171 installs numpy==2.4.0 unconditionally on every check. I did not find a crash-level or data-loss bug, and I did not review the whole ~3,000-line module. Haiku's 'minor' is closest to what I verified. Deepseek's 'concern' is too high on these facts, and flash-lite's 'ok' is too low given the unconditional pip installs.
- flash-lite on re-check: **rating concern**: Soundness is affected by risky runtime environment modifications and binary downloads.
- deepseek on re-check: **rating concern**: Verified soundness issues: BATCHDENTALSEG/BATCHDENTALSEGLib/SegmentationWidget.py:1751-1752 runs `subprocess.check_call` for a multi-minute torch install directly in the Apply handler on the GUI thread (the PipRunner progress path below it is not used for these first calls), and there is no confirmation dialog on that path, unlike AMASSS (AMASSS.py:146-149) which asks before modifying libraries. VFACE/VFACE.py:1188 calls fix_numpy_version() unconditionally at the end of CheckDependency. On the other hand the module structure is conventional ScriptedLoadableModule and errors are surfaced via QMessageBox (SegmentationWidget.py:1761-1765). Concern rather than minor.


## Findings all reviewers agree on

### SurgMovPred unconditionally pip-installs numpy==2.4.0 into Slicer's Python
blocking; environment; raised by deepseek, flash-lite, haiku
- **deepseek** (blocking, high confidence, quote verified) [`SurgMovPred/SurgMovPred.py:171`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/SurgMovPred/SurgMovPred.py#L171): check_dependencies() runs this before any user confirmation and outside the confirmOkCancelDisplay branch, so merely pressing the module's dependency check replaces the numpy Slicer ships with an exact pin. Every other extension and Slicer's own modules that were built against the bundled numpy are then running against a different ABI, and the change persists in the shared environment for users who never open SurgMovPred.
  ```
  slicer.util.pip_install("numpy==2.4.0")
  ```
  Suggestion: Remove the unconditional pin; if a specific numpy is genuinely required, ask the user first and use a range, or run the tool in an isolated environment (as the VISOR/Conda paths do).
- **flash-lite** (major, high confidence, quote verified) [`SurgMovPred/SurgMovPred.py:171`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/SurgMovPred/SurgMovPred.py#L171): Strictly pinning Slicer-bundled packages like numpy can cause conflicts in Slicer's shared Python environment.
  ```
  slicer.util.pip_install("numpy==2.4.0")
  ```
  Suggestion: Remove strict version pins for core packages.
- **haiku** (major, high confidence, quote verified) [`SurgMovPred/SurgMovPred.py:171`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/SurgMovPred/SurgMovPred.py#L171): The exact pin of a package Slicer ships changes the shared interpreter for all modules and extensions, and can break other tools or Slicer components. It runs without a user confirmation step in check_dependencies.
  ```
  slicer.util.pip_install("numpy==2.4.0")
  ```
  Suggestion: Do not pin numpy in the shared environment. Use the minimum requirement compatible with the model, and confirm with the user before any install.

### AREG downgrades numpy below 2.0 in Slicer's shared environment
major; environment; raised by deepseek, flash-lite, haiku
- **deepseek** (major, high confidence, quote verified) [`AREG/AREG.py:1670`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/AREG/AREG.py#L1670): After installing nnunetv2 and monai into Slicer's Python, AREG re-pins numpy<2.0.0. Slicer bundles numpy 2.x; downgrading it breaks any Slicer module or extension built against numpy 2, for all users of that Slicer, not just AREG users.
  ```
  if torch_needs_numpy1() and (
          numpy_version is None or numpy_version > Version("2.0")):
      logger.info(
          f"numpy {numpy_version} is incompatible with this torch:"
          " pinning it below 2.0"
      )
  ```
  Suggestion: Do the CBCT pipeline in an isolated environment (the extension already has Conda/venv machinery) instead of downgrading Slicer's numpy.
- **flash-lite** (major, high confidence, quote verified) [`AREG/AREG.py:1676`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/AREG/AREG.py#L1676): Pinning or downgrading packages bundled by Slicer (such as numpy) can break other extensions and core Slicer modules expecting newer versions.
  ```
  pip_install("numpy<2.0.0")
  ```
  Suggestion: Avoid pinning or downgrading core Slicer packages globally.
- **haiku** (minor, medium confidence, quote verified) [`AREG/AREG.py:1676`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/AREG/AREG.py#L1676): A downgrade of numpy, which Slicer bundles, affects other modules in the same process. It is gated behind a torch compatibility check, so the impact is narrower but still real.
  ```
  pip_install("numpy<2.0.0")
  ```
  Suggestion: Scope this to a dedicated environment, such as the Conda environment, rather than Slicer's Python.

### llama-cpp-python installed from a third-party wheel index
major; environment; raised by deepseek, flash-lite, haiku
- **deepseek** (major, high confidence, quote verified) [`CNE/CNE.py:61`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/CNE/CNE.py#L61): The same code is duplicated in SurgMovPred/SurgMovPred.py:65. It installs a compiled binary wheel from a personal GitHub Pages index into Slicer's Python, after a user confirmation that only names the package, not the extra index. A compromised or mistyped index would put arbitrary native code into every Slicer session.
  ```
  if lib == "llama-cpp-python":
      slicer.util.pip_install("llama-cpp-python --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu")
  else:
      slicer.util.pip_install(lib)
  ```
  Suggestion: Install from PyPI (which builds from source) or pin a hash-verified wheel; if the extra index is unavoidable, name it in the confirmation dialog.
- **flash-lite** (major, high confidence, quote verified) [`CNE/CNE.py:62`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/CNE/CNE.py#L62): Installing packages from non-default, external binary package repositories via extra-index-url without strict hash verification or sandboxing introduces supply-chain security risks (arbitrary code execution/binary tampering).
  ```
  slicer.util.pip_install("llama-cpp-python --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu")
  ```
  Suggestion: Use standard PyPI indices or pre-bundle/verify binaries safely.
- **haiku** (minor, medium confidence, quote verified) [`CNE/CNE.py:61`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/CNE/CNE.py#L61): The package comes from a non-default index. The install is preceded by a user confirmation (check_dependencies, lines 126-128), so it is not silent. It is still a non-PyPI binary source in Slicer's shared environment. The same pattern is in SurgMovPred/SurgMovPred.py line 65.
  ```
  if lib == "llama-cpp-python":
      slicer.util.pip_install("llama-cpp-python --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu")
  ```
  Suggestion: Route this through the Slicer PyTorch/Conda mechanisms or document the index as a trusted source with a pinned version.


## Findings from some reviewers

### Background release poller and code download started at module load
minor; environment; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`Visor/SADTCore/SADTCore.py:58`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/Visor/SADTCore/SADTCore.py#L58): SADTCore's constructor runs when Slicer discovers the module, so every Slicer start begins a 15-minute poll of github.com/DCBIA-OrthoLab/SADT-VISOR and writes releases.json into the shared tools folder, without the user opening any module. releases.fetch_source() then downloads and unpacks a ~3 MB source archive that tools_store later executes via uv sync. The extraction is path-checked (_safe_extract) and nothing is installed without a click, so this is a privacy/behaviour concern rather than a compromise.
  ```
  # New SADT-VISOR releases, asked for every 15 minutes and offered as an
  # update; never installed without the user.
  try:
      from SADTCoreLib import release_watch
  
      release_watch.install()
  ```
  Suggestion: Make the release check opt-in or defer it until a VISOR panel is opened.

### CLIC cancel button does not cancel anything
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`CLIC/CLIC.py:296`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/CLIC/CLIC.py#L296): The Cancel button only writes a log line; the cancel_evt Event is local to _on_predict and never set by the button, so a running cohort cannot be stopped from the UI.
  ```
  def _on_cancel(self):
      self.sig.log.emit("[User] Cancel requested.")
  ```
  Suggestion: Store the event on the widget and set it in _on_cancel.

### Conflicting license statements: README says Apache-2.0, LICENSE is the 3D Slicer agreement
minor; license; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`README.md:918`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/README.md#L918): The README link points to LICENSE, whose first lines (LICENSE 1-8) are the 3D Slicer Contribution and Software License Agreement. Distribution is probably allowed under either, but the terms are unclear to users and reviewers.
  ```
  # License
  
  This software is licensed under the terms of the [Apache Licence Version 2.0](LICENSE).
  ```
  Suggestion: State one license clearly, and say which terms cover the bundled ML models and third-party code.

### Duplicate entry in AREG's script manifest
minor; packaging; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`AREG/CMakeLists.txt:14`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/AREG/CMakeLists.txt#L14): Review.py is listed twice in MODULE_PYTHON_SCRIPTS. Harmless for the install but suggests the manifest is maintained by hand and could hide a genuinely missing file elsewhere.
  ```
  AREG_Method/Review.py
  AREG_Method/Progress.py
  AREG_Method/Review.py
  ```
  Suggestion: Remove the duplicate.

### Global logging filter installed on Slicer's application log handler
minor; environment; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`Visor/SADTCore/SADTCoreLib/console.py:164`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/Visor/SADTCore/SADTCoreLib/console.py#L164): A filter is attached to Slicer's shared log handler and re-emits this extension's WARNING records at INFO. It is scoped to the extension's own files (is_ours) and documented, but it is still a global side effect on Slicer's logging that other extensions and users do not expect.
  ```
  handler = getattr(slicer, "pythonApplicationLogHandler", None)
  if handler is None:
      return False
  if not any(isinstance(f, OrangeWarnings) for f in handler.filters):
      handler.addFilter(OrangeWarnings(handler))
  ```
  Suggestion: Prefer a dedicated handler/logger for the extension over filtering Slicer's global handler.

### Long-running work driven on the GUI thread with processEvents
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`CLIC/CLIC.py:286`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/CLIC/CLIC.py#L286): The worker thread is fine, but the widget blocks in a busy loop calling processEvents for the whole cohort, and CNE.py:573 similarly runs urlretrieve with a processEvents reporthook. This is the pattern that makes Slicer re-entrant and can crash or freeze during long runs; Slicer convention is a QTimer/BackgroundJob or a CLI node.
  ```
  threading.Thread(target=worker, daemon=True).start()
  while not cancel_evt.wait(0.05):
      slicer.app.processEvents()
      self._flush_q()
      self.ui.TimerLabel.setText(f"{time.time()-t0:.1f}s")
  ```
  Suggestion: Drive the queue from a QTimer or use slicer.util.WaitCursor-free BackgroundJob, as SADTCoreLib/worker.py already does elsewhere in this extension.

### Offers to download and run an Ollama installer
minor; safety; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`Agent/Agent.py:1069`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/Agent/Agent.py#L1069): install_official_ollama() (Agent.py:111) is invoked after an explicit Yes/No dialog, so the user does consent, but the download source and any verification were not inspected in this review. Downloading and running an installer is a high-risk operation that should be checksum-verified and clearly attributed.
  ```
  choice = qt.QMessageBox.question(
      None,
      "Ollama is not installed",
      "The agent needs Ollama to run the AI model, and it is not installed on "
      "this computer.\n\n"
      "Download and install it automatically now? This fetches the official "
  ```
  Suggestion: Document the exact URL and verify a published checksum before executing the installer.

### Committed archive test files
info; utility; raised by flash-lite; **quote not found in source**
- **flash-lite** (info, high confidence, quote quote not found) [`AutoCrop3D/Crop_Volumes_UI/Resources/testfiles/AutoCrop3D/ROI.mrk.zip:1`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/AutoCrop3D/Crop_Volumes_UI/Resources/testfiles/AutoCrop3D/ROI.mrk.zip#L1): Commitment of test archive files inside the extension source tree.
  ```
  AutoCrop3D/Crop_Volumes_UI/Resources/testfiles/AutoCrop3D/ROI.mrk.zip
  ```
  Suggestion: Use standard test file distribution mechanisms if repository size is a concern.

### Large binary assets committed (Logos.psd, PDF, PNGs)
info; utility; raised by deepseek
- **deepseek** (info, medium confidence, quote no quote) [`VFACE/Resources/Janson module.pdf:1`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/VFACE/Resources/Janson module.pdf#L1): The scan reports Logos.psd (2 MB) and the tree carries a 200 KB PDF and several PNGs. These are small enough not to be a packaging problem, but a PSD source file is not needed at runtime.
  Suggestion: Keep design sources out of the extension repository.

### sys.path changes at import time in every module (benign, guarded)
info; safety; raised by haiku
- **haiku** (info, high confidence, quote verified) [`CNE/CNE.py:21`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/CNE/CNE.py#L21): The flagged sys.path appends add the ADT holder directory, which is the extension's own package. They are guarded against duplicates and point only at this extension, so they look like an ordinary packaging workaround rather than concealed behaviour.
  ```
  if os.path.join(_adt_root, "ADT") not in sys.path:
      sys.path.append(os.path.join(_adt_root, "ADT"))
  ```
  Suggestion: Keep as is, or rely on Slicer's qt-scripted-modules path once packaging is verified.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
A very large, actively maintained extension with unusually good in-code documentation and tests, but it repeatedly modifies Slicer's shared Python environment in ways the review policy explicitly forbids: unconditional `pip_install("numpy==2.4.0")` on every dependency check (SurgMovPred), `numpy<2.0.0` re-pinning (AREG), `light-the-torch` + torch install (BATCHDENTALSEG), `numpy==1.26.4` pins (AMASSS/VFACE), a non-default wheel index for llama-cpp-python (CNE, SurgMovPred), and a startup-time download-and-load of a dylib into Slicer's cli-modules (SurgMovPred on macOS). The VISOR set also starts a background release poller at module load and can download and execute SADT-VISOR code. Licensing (Slicer BSD) is fine. Needs fixes before offering to users.
Not checked: The exact commit ceebe4eaf7294428e2670edff84b9c18a4ee17d9 could not be resolved; the catalog entry selects scm_revision "main", so the reviewed source is the working tree provided, not a pinned commit.; Most of the ~40 modules were not read in full: ALI/ALI.py, ASO/ASO.py, FlexReg/FlexReg.py, VFACE/VFACE.py (beyond the numpy helper), AMASSS/AMASSS.py (beyond the install helpers), Agent/Agent.py (beyond the dependency section), and all Visor/*Visor modules.; Agent/Agent.py install_official_ollama() (line 111) and _bundled_ollama_binary() (line 54) were not read, so the download URL and any checksum verification for the Ollama installer are unverified.; The SADT-VISOR repository (DCBIA-OrthoLab/SADT-VISOR) whose releases are downloaded and executed by tools_store/releases was not inspected; the safety of that code is outside this review.; Licenses of the downloaded model weights (Hugging Face DCBIA-OrthoLab/Llama-3.1-8B-Instruct-Ortho, Qwen-2.5-7B-Instruct-TMJ, nnUNet Dataset111_453CT, CLIC final_model.pth) were not verified.; The committed zip archives (AutoCrop3D testfiles Segmentation.zip, ROI.mrk.zip) were not opened; their contents are unknown.; CI results (.github/workflows/ci.yml) and whether the extension builds on the factory were not verified.; Whether the catalog entry's build_dependencies omission of NNUNet actually breaks the build was not verified.
Questions for the author: Why does SurgMovPred call `slicer.util.pip_install("numpy==2.4.0")` unconditionally on every dependency check, before any confirmation? Can this be removed or moved into an isolated environment?; Why do AREG, AMASSS and VFACE downgrade Slicer's numpy (to <2.0 / ==1.26.4) in the shared environment instead of using the Conda/venv machinery the extension already has?; BATCHDENTALSEG installs torch via light-the-torch into Slicer's Python. Can it use the PyTorch extension (PyTorchUtils) instead, as the review policy requires?; What is the provenance and checksum of the llama-cpp-python wheel index at abetlen.github.io, and of the libomp.dylib tarball at mac.r-project.org that SurgMovPred writes into Slicer's cli-modules folder?; Should NNUNet be added to the catalog entry's build_dependencies to match EXTENSION_DEPENDS?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): minor issues
AutomatedDentalTools is a comprehensive 3D Slicer extension suite for automated dental/maxillofacial processing, segmentation, landmark detection, and clinical note extraction. The code is well-structured, modularized via ADTLib, and includes extensive tests. Minor concerns involve installing packages from external non-default indices (such as abetlen.github.io for llama-cpp-python) and pinning/downgrading core Slicer packages like numpy, which can impact Slicer's shared Python environment. Overall, the extension is well-maintained and technically sound.
Not checked: Full runtime execution of every individual neural network pipeline and third-party model inference script.
Questions for the author: Are external whl indices necessary for llama-cpp-python, or can pre-built wheels be integrated via standard extension mechanisms?

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I checked the flagged lines, the shared ADTLib torch and CUDA helpers, the CMake manifests and the catalog entry. The flagged pip installs and pins are real and sit in shared-environment code paths, though most are gated by user confirmation. The most serious item is the macOS SurgMovPred path, which downloads an unverified native library into Slicer's install and loads it into the process. The catalog's build_dependencies also omit NNUNet, which the CMake EXTENSION_DEPENDS lists. Neither is a concrete path to user data harm, but both need fixing before this is offered. The CNE and SurgMovPred pins and the abetlen index are environment concerns. Licensing is ambiguous: the README says Apache-2.0 while LICENSE is the 3D Slicer agreement. Overall this needs fixes, not rejection.
Not checked: Did not inspect the source revision 'main' against the catalog's scm_revision; the live repository was not accessible, so the exact commit is unverified.; Did not inspect ALI, ASO, AREG, VFACE or other large modules in full; I read only the flagged lines and the shared helpers.; Did not verify model weight licenses or download integrity for Hugging Face and GitHub release artefacts (CNE model download, CLIC model download, nnU-Net weights).; Did not verify the SlicerConda or SlicerDentalModelSeg dependencies.; Did not run any build, tests or CI; no CI report was provided.; Did not inspect the binary and large files (Logos.psd, PNG screenshots, PDF) beyond their listed sizes.; Did not check clinical-use disclaimers in the README in full.
Questions for the author: Should NNUNet be listed in build_dependencies to match EXTENSION_DEPENDS?; Is the numpy==2.4.0 pin in SurgMovPred required, and can it be removed from the shared Slicer environment?; Can the macOS libomp download in SurgMovPred be verified with a SHA-256 checksum?; Which license governs the extension: the README's Apache-2.0 or the LICENSE file's 3D Slicer agreement?

