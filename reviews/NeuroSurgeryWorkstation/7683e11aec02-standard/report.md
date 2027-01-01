# AI review: NeuroSurgeryWorkstation

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/BuiKent/SlicerNeuroSurgeryWorkstation.git at commit `7683e11aec02835a434322dd5b7c075754f6caa7`
- Context: pull request 2481 to the Extensions Index
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2027-01-01T03:28:47Z; cost $0.18

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | minor |
| environment | concern | ok | minor |
| packaging | ok | ok | ok |
| license | minor | ok | ok |
| soundness | concern | ok | minor |
| utility | ok | ok | ok |
| **overall** | needs fixes | no concerns | minor issues |

## What each reviewer says the extension does

- **deepseek**: A bilingual (Vietnamese/English) 9-step brain-tumour surgery planning workstation for 3D Slicer: DICOM case loading with series role tagging, AI tumour segmentation (MONAIAuto3DSeg BraTS models), RANO-style measurements, DTI/UKF tractography with HCP842 bundle extraction, virtual craniotomy, SEEG trajectory planning and 3D/STL export. Aimed at neurosurgeons and researchers preparing brain-tumour cases.
- **flash-lite**: Bilingual (EN/VI) brain tumor surgery planning workstation for 3D Slicer featuring a 9-step workflow, AI tumor segmentation, RANO measurements, DTI tractography, and 3D surgical planning.
- **haiku**: A bilingual (EN/VI) brain-tumour surgery planning workstation for Slicer. It chains DWI/DTI tractography, AI tumour and skull-stripping steps, 3D scalp/skull/craniotomy modelling, SEEG trajectory planning and a Vietnamese UI, for neurosurgery research and education in Vietnam.

## Automatic checks (no AI; no vote removes these)

- **check**: Runs code built at run time (exec/eval), [`02_slicer_pro_views_and_tract_dock.py:403`](https://github.com/BuiKent/SlicerNeuroSurgeryWorkstation/blob/7683e11aec02835a434322dd5b7c075754f6caa7/02_slicer_pro_views_and_tract_dock.py#L403): `exec(code, {"__name__": "__main__", "__file__": path})`
- **check**: Runs code built at run time (exec/eval), [`TramUNao/TramUNao.py:1608`](https://github.com/BuiKent/SlicerNeuroSurgeryWorkstation/blob/7683e11aec02835a434322dd5b7c075754f6caa7/TramUNao/TramUNao.py#L1608): `exec(code, {"__name__": "__main__", "__file__": path})`
- **check**: Runs code built at run time (exec/eval), [`slicerrc.py:97`](https://github.com/BuiKent/SlicerNeuroSurgeryWorkstation/blob/7683e11aec02835a434322dd5b7c075754f6caa7/slicerrc.py#L97): `exec(open(script_02, encoding="utf-8").read(), {"__name__": "__main__", "__file__": script_02})`
- **check**: Changes global state when imported (changes sys.path), [`TramUNao/TramUNao.py:34`](https://github.com/BuiKent/SlicerNeuroSurgeryWorkstation/blob/7683e11aec02835a434322dd5b7c075754f6caa7/TramUNao/TramUNao.py#L34): `sys.path.insert(0, _HERE)`
- **note**: Code files no reviewer read (15 of 35 code files), [`cai_tieng_viet.bat`](https://github.com/BuiKent/SlicerNeuroSurgeryWorkstation/blob/7683e11aec02835a434322dd5b7c075754f6caa7/cai_tieng_viet.bat): `cai_tieng_viet.bat, install_workstation.sh, TramUNao/TramUNaoLib/measurements.py, TramUNao/TramUNaoLib/series_roles.py, TramUNao/TramUNaoLib/surgery_3d.py, Tram`

## Disagreements (start here)

### D1. DTI discovery falls back to scanning the whole DICOM database and can pick another patient's series
single; category soundness; raised by deepseek; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`01_tractography_pipeline.py:287`](https://github.com/BuiKent/SlicerNeuroSurgeryWorkstation/blob/7683e11aec02835a434322dd5b7c075754f6caa7/01_tractography_pipeline.py#L287): get_study_cache_dir (lines 181-211) returns study_uid=None whenever the T1C node has no DICOM instance UIDs or the database is closed. load_or_build_dwi then calls _discover_dti_dicom_files_from_db(target_study_uid=None), which iterates every patient in the database and returns the highest-scoring DTI series from any of them. The resulting tractography, distances and surgical plan would then be computed from a different patient's diffusion data while displayed on the current patient's T1C.
  ```
      for pat in db.patients():
          for stu in db.studiesForPatient(pat):
              if target_study_uid and stu != target_study_uid:
  ```
  Suggestion: Refuse to run (or ask the user to pick the DTI series explicitly) when the study UID cannot be resolved, instead of falling back to a database-wide search.
- haiku on re-check: **rating concern**: The code does what the finding says. In 01_tractography_pipeline.py:187-200, study_uid stays None when SLICER_STUDY_UID is unset and the T1C node has no DICOM.instanceUIDs attribute or the DB is closed. Line 1074 then calls load_or_build_dwi(study_cache, log, target_study_uid=study_uid). Line 326 passes that None into _discover_dti_dicom_files_from_db. Lines 287-289 read `for pat in db.patients(): ... if target_study_uid and stu != target_study_uid: continue`. With a None target, the filter is skipped, so the scan covers every patient in the DICOM DB. Lines 303-307 then return the highest-scoring series (DTI +10000) from any patient. Nothing checks that this series belongs to the current patient. The DWI therefore feeds tractography and the surgical plan on a T1C from another patient, with no warning. Severity is major rather than blocking: it is a silent wrong-patient data mix-up with clinical consequences, but it does not exfiltrate data or delete files. It only happens when the T1C lacks DICOM UIDs, and the module does not check that the chosen DWI matches the patient.
- flash-lite on re-check: **rating minor**: 01_tractography_pipeline.py lines 282-307: _discover_dti_dicom_files_from_db searches all patients when target_study_uid is None, but under the rubric this is a soundness/correctness fallback or bug rather than a safety issue or major harm.
- deepseek on re-check: **rating concern**: Verified in 01_tractography_pipeline.py. get_study_cache_dir (lines 181-211) sets study_uid from env or from the T1C node's DICOM.instanceUIDs only; line 192 requires `if first_uid and db and db.isOpen:`, otherwise study_uid stays None (line 187 `study_uid = os.environ.get("SLICER_STUDY_UID", "").strip() or None`). run_pipeline passes it straight through (line 1074 `dwi = load_or_build_dwi(study_cache, log, target_study_uid=study_uid)`), and load_or_build_dwi (line 326 `dcm_files = _discover_dti_dicom_files_from_db(target_study_uid=target_study_uid)`) reaches _discover_dti_dicom_files_from_db, whose filter is `if target_study_uid and stu != target_study_uid:` (line 289) inside `for pat in db.patients():` (line 287) — with None it accepts series from every patient in the database and returns the top-scored one (lines 304-307). Impact: with a T1C volume that has no DICOM instanceUIDs (e.g. loaded from NRRD, or DB closed) the tractography/plan is silently built from another patient's DWI. Clinical correctness hazard, not data exfiltration -> major soundness, not a safety block.

### D2. Module registration silently and permanently disables a Slicer DICOM plugin in global settings
single; category environment; raised by deepseek; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`TramUNao/TramUNao.py:748`](https://github.com/BuiKent/SlicerNeuroSurgeryWorkstation/blob/7683e11aec02835a434322dd5b7c075754f6caa7/TramUNao/TramUNao.py#L748): TramUNao.__init__ runs whenever Slicer registers the module, i.e. on every start for every user who has the extension installed, whether or not they ever open it. disable_dicom_plugin (lines 716-742) rewrites the persistent QSettings array 'DICOM/disabledPlugins', so the user's DICOM browser permanently stops offering the diffusion-volume plugin for all cases, including non-neurosurgical ones. The change is not announced and is not reverted on uninstall.
  ```
          # Structural GE/Siemens MR must load as scalar volumes, also without .slicerrc.py.
          try:
              disable_dicom_plugin("DICOMDiffusionVolumePlugin")
  ```
  Suggestion: Ask the user once (a checkbox in the module panel or a confirmation dialog) before changing the DICOM plugin state, or scope the workaround to the module's own loading path instead of a global setting.
- haiku on re-check: **rating concern**: TramUNao/TramUNao.py:745-752 runs disable_dicom_plugin('DICOMDiffusionVolumePlugin') inside TramUNao.__init__. The quoted lines are `# Structural GE/Siemens MR must load as scalar volumes, also without .slicerrc.py.` and `try: disable_dicom_plugin("DICOMDiffusionVolumePlugin")`. Slicer instantiates the module on startup, so this runs for every user who has the extension, whether or not they open it. Lines 735-741 then rewrite the persistent QSettings array 'DICOM/disabledPlugins' with beginWriteArray/setValue/endArray. The change is written to the user's global settings and is not reverted on uninstall. It removes the diffusion-volume plugin for all DICOM loading, including non-neurosurgical cases, and the module does not tell the user. Existing disabled entries are preserved (lines 726-733, 738-740), and the change can be undone in the DICOM settings. The effect is a silent, persistent change to Slicer's shared configuration, which fits the environment rubric's 'global side effects' concern and is more than minor. It is not blocking because it is reversible, does not leak data, and does not run code. slicerrc.py:216 repeats the same call, and QUY_TAC_VA_CAI_DAT.md:40 and README.md
- flash-lite on re-check: **rating concern**: TramUNao/TramUNao.py lines 745-752: TramUNao.__init__ modifies persistent QSettings to disable DICOMDiffusionVolumePlugin globally upon module registration.
- deepseek on re-check: **rating concern**: Verified in TramUNao/TramUNao.py: `class TramUNao(ScriptedLoadableModule)` `__init__` (lines 745-752) calls `disable_dicom_plugin("DICOMDiffusionVolumePlugin")` unconditionally inside try/except with only a logging.warning fallback, and disable_dicom_plugin (lines 716-742) permanently rewrites the persistent QSettings array `DICOM/disabledPlugins` (lines 726-741: reads the array, appends the plugin, `settings.beginWriteArray("DICOM/disabledPlugins")`, removes all existing keys, writes back). Scripted module __init__ runs at module registration on Slicer startup for every install, so the DICOM browser's diffusion-volume plugin is disabled for all users and all cases without user action or consent, and is never reverted; also duplicated from slicerrc.py lines 215-216. This is a persistent global change to Slicer's behavior for users who never open the module -> major environment finding.

### D3. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, concern, concern)**
Ratings: deepseek concern, flash-lite ok, haiku minor
- haiku on re-check: **rating concern**: Rating for environment. The D2 behavior is real (TramUNao/TramUNao.py:745-752 and 716-742), and it is a persistent, silent change to Slicer's shared DICOM settings that affects users who never open the module. That supports concern, not ok. Flash-lite's 'ok' does not account for it. Haiku's 'minor' understates it because the change is global and not announced. I did not find PyTorch installs, pip installs at startup, package pins, or bundled Qt/VTK in the files I read. Those were not exhaustively checked, so the rating rests on the QSettings finding alone.
- flash-lite on re-check: **rating concern**: Environment rating set to concern based on the global modification of user QSettings on module load without opt-in or revert on uninstall.
- deepseek on re-check: **rating concern**: My environment rating is concern, driven by the verified unconditional QSettings mutation in TramUNao.py lines 745-752 / 716-742 (persistent global disable of DICOMDiffusionVolumePlugin at module registration, no opt-in, no revert) and the same call in slicerrc.py lines 215-216. That is exactly the 'affects users who never open the module' pattern the environment criterion targets, so 'ok' (flash-lite) is too lenient. I did not find or exhaustively search for pip/torch installs at import; packaging/install scripts (cai_dat/install_extensions.py, cai_dat/install_vietnamese.py, TramUNao/TramUNaoLib/ai_tumor.py) were only partially inspected, which is a limitation, not a mitigating fact.

### D4. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, minor, concern)**
Ratings: deepseek concern, flash-lite ok, haiku minor
- haiku on re-check: **rating concern**: Rating for soundness. The D1 defect is confirmed (01_tractography_pipeline.py:287-289, 326, 1074, and the study_uid fallback at 187-200). It is a major soundness problem: the module can build the diffusion data from another patient without warning. A major finding supports concern. Flash-lite's 'ok' does not fit that, and haiku's 'minor' understates it, because the wrong-patient path reaches the surgical plan. I did not exhaustively review the rest of the soundness criterion (GUI-thread handling, observer cleanup, error reporting), so this rating is limited to the verified D1 issue.
- flash-lite on re-check: **rating minor**: Soundness rating set to minor for the fallback database scan behavior when study UID is missing.
- deepseek on re-check: **rating concern**: My soundness rating is concern, driven by verified D1: with target_study_uid=None the DTI search in 01_tractography_pipeline.py lines 287-307 walks all patients and returns the best-scoring series, so pipeline output (tractography, distances, plan) can be computed from a different patient's DWI while displayed on the current T1C. Correctness/clinically consequential bug -> major under the rubric -> concern, not 'ok'. Note the code does contain study isolation on the happy path (lines 187-201) and uses the env var SLICER_STUDY_UID, but it is bypassed whenever the T1C node has no DICOM instanceUIDs or the database is closed.


## Findings from some reviewers

### Catalog ref is a moving branch, not a pinned revision
minor; packaging; raised by haiku
- **haiku** (minor, high confidence, quote verified, other lines) [`NeuroSurgeryWorkstation.json:18`](https://github.com/BuiKent/SlicerNeuroSurgeryWorkstation/blob/7683e11aec02835a434322dd5b7c075754f6caa7/NeuroSurgeryWorkstation.json#L18): The index will build whatever main contains at build time, so the reviewed commit (7683e11a) is not locked in. Reproducibility and review coverage suffer as a result.
  ```
  "scm_revision": "main",
  ```
  Suggestion: Pin scm_revision to the reviewed commit hash.

### License of the auto-downloaded MNI template is not stated
minor; license; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`THIRD_PARTY_LICENSES.md:22`](https://github.com/BuiKent/SlicerNeuroSurgeryWorkstation/blob/7683e11aec02835a434322dd5b7c075754f6caa7/THIRD_PARTY_LICENSES.md#L22): The tool downloads this template automatically on first tractography run (01_tractography_pipeline.py:689-701) but the third-party notice names no license for it, unlike the HCP842 atlas which is marked CC BY 4.0. MNI templates are commonly distributed under non-commercial terms, which users of a surgical planning tool should be told about.
  ```
  6. **MNI152NLin2009aAsym template** — downloaded on demand from TemplateFlow (<https://www.templateflow.org/>)
  ```
  Suggestion: State the template's license (and any non-commercial restriction) next to the entry, as is done for the HCP842 atlas.

### Long pipelines run synchronously on the GUI thread
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`TramUNao/TramUNao.py:1563`](https://github.com/BuiKent/SlicerNeuroSurgeryWorkstation/blob/7683e11aec02835a434322dd5b7c075754f6caa7/TramUNao/TramUNao.py#L1563): _run_legacy execs scripts 00-03 (registration, UKF tractography, MNI BSpline, craniotomy meshing) inside a wait-cursor block on the main thread; the status text itself says it 'may take a few minutes'. Slicer appears frozen, cannot be cancelled, and on Windows may be reported as not responding. The AI step and HD-BET do run in background processes, so the pattern exists in the codebase.
  ```
          qt.QApplication.setOverrideCursor(qt.Qt.WaitCursor)
          try:
              return action()
  ```
  Suggestion: Run the 00-03 pipelines in a worker (slicer.util.createProgressDialog plus a CLI or a PythonSlicer subprocess) and report progress.

### Output subfolder is deleted recursively on every tractography run
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`01_tractography_pipeline.py:1135`](https://github.com/BuiKent/SlicerNeuroSurgeryWorkstation/blob/7683e11aec02835a434322dd5b7c075754f6caa7/01_tractography_pipeline.py#L1135): The folder is inside the module's own output directory (SLICER_OUTPUT_DIR, default ~/SlicerBrainTumor3D_out), so this is the module cleaning up its own artefacts rather than user data; still, anything a user saved there by hand is removed without warning.
  ```
      bundles_dir = os.path.join(OUT_DIR, "tractography_bundles")
      if os.path.exists(bundles_dir):
          shutil.rmtree(bundles_dir, ignore_errors=True)
  ```
  Suggestion: Write into a per-run subfolder or only remove the .vtp files the pipeline itself wrote.

### Startup script rewrites shared Slicer settings and mounts UI on every launch
minor; environment; raised by haiku
- **haiku** (minor, medium confidence, quote verified, other lines) [`slicerrc.py:127`](https://github.com/BuiKent/SlicerNeuroSurgeryWorkstation/blob/7683e11aec02835a434322dd5b7c075754f6caa7/slicerrc.py#L127): Once the user has installed this .slicerrc.py, every Slicer start edits the revision settings and also removes Modules/AdditionalPaths entries from the shared Slicer.ini. It also disables the DICOMDiffusionVolumePlugin via TramUNao.disable_dicom_plugin. These changes affect Slicer for every user of that profile, including users who never open this module. The file is opt-in through cai_dat_slicerrc.bat, which was not read.
  ```
  rev_settings.setValue("Modules/AdditionalPaths", paths + [TRAM_U_NAO_DIR])
      rev_settings.sync()
  ```
  Suggestion: Document these global settings changes in the README. Offer a revert and a clear opt-out, and do not remove other extensions' AdditionalPaths entries.

### pip_install of pynrrd without asking the user
minor; environment; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`TramUNao/TramUNao.py:1038`](https://github.com/BuiKent/SlicerNeuroSurgeryWorkstation/blob/7683e11aec02835a434322dd5b7c075754f6caa7/TramUNao/TramUNao.py#L1038): Pressing the AI step installs pynrrd into Slicer's shared Python environment with no confirmation. It is a small pure-Python package and is not installed at import or startup, so the impact is limited, but it is still an unannounced modification of the shared environment; the same function also triggers MONAIAuto3DSeg's setupPythonRequirements() (a large MONAI download) without a prompt.
  ```
          if importlib.util.find_spec("nrrd") is None:
              slicer.util.pip_install("pynrrd")
  ```
  Suggestion: Show a confirmation dialog naming the packages and their size before installing, as other Slicer extensions do.
- **haiku** (minor, medium confidence, quote verified) [`TramUNao/TramUNao.py:1038`](https://github.com/BuiKent/SlicerNeuroSurgeryWorkstation/blob/7683e11aec02835a434322dd5b7c075754f6caa7/TramUNao/TramUNao.py#L1038): The AI step installs a PyPI package into Slicer's shared Python environment without asking. The package is small and is triggered only by the AI step, so the impact is limited. It still runs without the confirmation the rubric asks for.
  ```
  if importlib.util.find_spec("nrrd") is None:
                  slicer.util.pip_install("pynrrd")
  ```
  Suggestion: Ask the user before pip_install, or pin the version and mention it in the AI-step dialog.

### sys.path.insert of the module folder at import time
minor; environment; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`TramUNao/TramUNao.py:32`](https://github.com/BuiKent/SlicerNeuroSurgeryWorkstation/blob/7683e11aec02835a434322dd5b7c075754f6caa7/TramUNao/TramUNao.py#L32): The module prepends its own directory to sys.path at import, which is the usual pattern for scripted modules with a helper package and is scoped to the extension folder, but it does make any file in that folder importable under a generic name for the rest of the session. 02_slicer_pro_views_and_tract_dock.py:74-78 does the same for the parent folder.
  ```
  _HERE = os.path.dirname(os.path.abspath(__file__))
  if _HERE not in sys.path:
      sys.path.insert(0, _HERE)
  ```
  Suggestion: Prefer a package-relative import (or append rather than insert) so the extension folder cannot shadow other modules.
- **haiku** (info, high confidence, quote verified) [`TramUNao/TramUNao.py:33`](https://github.com/BuiKent/SlicerNeuroSurgeryWorkstation/blob/7683e11aec02835a434322dd5b7c075754f6caa7/TramUNao/TramUNao.py#L33): This prepends the module's own folder to sys.path so TramUNaoLib imports. The folder is specific to this module, so collisions are unlikely. It is a harmless global side effect, but it is not required to be generic.
  ```
  if _HERE not in sys.path:
      sys.path.insert(0, _HERE)
  ```
  Suggestion: Use a relative import or a narrower import mechanism.

### Extension depends on standard Slicer modules and PyTorch
info; utility; raised by flash-lite
- **flash-lite** (info, high confidence, quote verified) [`CMakeLists.txt:13`](https://github.com/BuiKent/SlicerNeuroSurgeryWorkstation/blob/7683e11aec02835a434322dd5b7c075754f6caa7/CMakeLists.txt#L13): The extension's dependencies are declared in CMakeLists.txt and the catalog entry, matching Slicer extension requirements.
  ```
  set(EXTENSION_DEPENDS "SlicerDMRI UKFTractography MONAIAuto3DSeg HDBrainExtraction SegmentEditorExtraEffects SurfaceWrapSolidify SlicerVMTK SlicerIGT MarkupsToModel ModelToModelDistance PyTorch")
  ```
  Suggestion: None

### Large binaries and generated translation files are committed
info; utility; raised by haiku; **quote not found in source**
- **haiku** (info, high confidence, quote quote not found) [`viet_hoa/dau_ra/Slicer_vi.ts:1`](https://github.com/BuiKent/SlicerNeuroSurgeryWorkstation/blob/7683e11aec02835a434322dd5b7c075754f6caa7/viet_hoa/dau_ra/Slicer_vi.ts#L1): About 2 MB of screenshots and roughly 3.8 MB of .ts translation files are in the repository. These do not affect the extension build, but they add clone weight.
  ```
  viet_hoa/dau_ra/Slicer_vi.ts  (1808079 bytes)
  ```
  Suggestion: Consider release artifacts or Git LFS for large assets.

### Large text assets committed (Vietnamese translation .ts files)
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote no quote) [`viet_hoa/goc/Slicer_vi_upstream.ts:1`](https://github.com/BuiKent/SlicerNeuroSurgeryWorkstation/blob/7683e11aec02835a434322dd5b7c075754f6caa7/viet_hoa/goc/Slicer_vi_upstream.ts#L1): viet_hoa/goc/Slicer_vi_upstream.ts (1.9 MB) and viet_hoa/dau_ra/Slicer_vi.ts (1.8 MB) are committed text files, plus ~2 MB of screenshots. They are not installed by CMake and do not affect the build, so this is only a repository-size note.
  Suggestion: Consider fetching the upstream .ts at build time or moving the translation work to its own repository.

### Model and template downloads occur without a dialog
info; safety; raised by haiku
- **haiku** (info, medium confidence, quote verified) [`00_segment_tumor_vessels_skull.py:346`](https://github.com/BuiKent/SlicerNeuroSurgeryWorkstation/blob/7683e11aec02835a434322dd5b7c075754f6caa7/00_segment_tumor_vessels_skull.py#L346): The MNI template is fetched from templateflow on first use. Only public atlas files are requested, and no patient identifiers are sent. The download is not announced, and the download result is not checked against a checksum.
  ```
  with urllib.request.urlopen(req, timeout=60) as r, open(p, "wb") as f:
  ```
  Suggestion: Announce the download in the UI and verify a checksum.

### exec() of bundled scripts: harmless, not a hidden payload
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`TramUNao/TramUNao.py:1606`](https://github.com/BuiKent/SlicerNeuroSurgeryWorkstation/blob/7683e11aec02835a434322dd5b7c075754f6caa7/TramUNao/TramUNao.py#L1606): The three flagged exec sites (TramUNao.py:1608, 02_slicer_pro_views_and_tract_dock.py:403, slicerrc.py:97) all read a fixed file name from the extension's own install folder and run it as __main__; no user data, downloaded content or network input reaches exec. The pattern is a code smell (importlib would be cleaner) but not concealed behaviour.
  ```
              with open(path, encoding="utf-8") as fh:
                  code = compile(fh.read(), path, "exec")
              exec(code, {"__name__": "__main__", "__file__": path})
  ```
  Suggestion: Use importlib.util.spec_from_file_location, as 02_slicer_pro_views_and_tract_dock.py:456 already does for script 03.

### exec() of sibling workstation scripts chosen by env var or home marker (automatic check)
info; safety; raised by haiku
- **haiku** (info, high confidence, quote verified) [`02_slicer_pro_views_and_tract_dock.py:403`](https://github.com/BuiKent/SlicerNeuroSurgeryWorkstation/blob/7683e11aec02835a434322dd5b7c075754f6caa7/02_slicer_pro_views_and_tract_dock.py#L403): The same pattern appears in TramUNao/TramUNao.py:1608 and slicerrc.py:97. Each runs the workstation's own 00-03 scripts, read from the install folder or a path given by SLICER_TRACTO_DIR or ~/.slicer_tram3d_dir. These are local user-controlled paths and no remote input reaches them. It looks like a deliberate design to reload scripts, not concealment. The risk would only arise if an attacker already has write access to the user's home or environment.
  ```
  exec(code, {"__name__": "__main__", "__file__": path})
  ```
  Suggestion: Prefer importlib over raw exec, and validate that the path lies inside the workstation folder.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Well-documented, MIT-licensed extension with tests, CI and a paper; no telemetry, no data exfiltration, and all downloads (MNI template, HCP842 atlas, HD-BET/MONAI weights) go to documented upstream sources. PyTorch is installed through PyTorchUtils as required. Two issues need fixing: the module silently and permanently disables Slicer's DICOMDiffusionVolumePlugin in the user's global settings at module registration, and the tractography pipeline can fall back to scanning the whole DICOM database and pick another patient's DTI series when the study UID cannot be resolved. The exec() sites run the extension's own bundled scripts from disk, not untrusted input.
Not checked: TramUNao/TramUNao.py beyond lines 1-120, 700-760, 1000-1120, 1320-1420 and 1540-1700 (about 3,600 lines total) — the AI job, measurement and export steps were not read line by line; 02_slicer_pro_views_and_tract_dock.py beyond lines 1-160, 340-460 (about 4,460 lines total); 00_segment_tumor_vessels_skull.py (60 KB) was only searched for network and file-deletion calls, not read; TramUNao/TramUNaoLib/surgery_3d.py, measurements.py, series_roles.py, ui_text.py, ui_text_en.py were not read; The 1.9 MB Vietnamese .ts files and the JSON translation chunks were not reviewed for content; The binary assets (screenshots, PayPal/VietQR images, module icon) were not inspected; The CI workflow, tests and the paper were not executed or read in full; The exact commit 7683e11aec02835a434322dd5b7c075754f6caa7 could not be resolved or diffed against a previous review baseline; the catalog entry pins the moving branch 'main'; Whether the referenced upstream model weights (MONAI BraTS, HD-BET) and the MNI template carry non-commercial terms was not verified against their upstream license pages
Questions for the author: Why must DICOMDiffusionVolumePlugin be disabled globally at module registration rather than only while this module loads a case?; What should happen when the T1C volume has no DICOM study UID — should the tractography pipeline refuse to run rather than search the whole DICOM database?; Which license applies to the MNI152NLin2009aAsym template downloaded from TemplateFlow, and is it compatible with the intended clinical/research distribution?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
The NeuroSurgeryWorkstation extension is a well-designed, bilingual (English/Vietnamese) brain tumor surgery planning workstation for 3D Slicer. It provides robust workflows for AI tumor segmentation, DTI tractography, virtual craniotomy, and SEEG/biopsy trajectory planning. Code inspection reveals adherence to Slicer conventions, proper packaging via CMake, and safe local execution without unprompted data transmission or shared environment pollution. The extension is licensed under the MIT License and meets all review requirements.
Not checked: All 100+ translation JSON files under viet_hoa/ were not fully read line by line due to size and quantity, but build scripts and core modules were inspected.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
I found no concealed behaviour, no data transmission to third parties, and no blocking issue. The MIT licence permits distribution, and the CMake dependency list matches EXTENSION_DEPENDS. The main concerns are environment-level: a startup script (slicerrc.py) that rewrites the user's Slicer settings and mounts UI on every launch, runtime pip installs without confirmation, and a generic sys.path insert. The exec() calls run the workstation's own bundled scripts, and the directory they load from is controlled by a local env var or home-folder marker. Both are by design. Large committed assets and the unpinned `main` ref are minor. Several subsystems were not read in full.
Not checked: Did not read TramUNao/TramUNao.py in full (about 3600 lines), the TramUNaoLib modules (ai_tumor, surgery_3d, scene_media, measurements, ui_text), or 02 beyond the exec site.; Did not read cai_dat_slicerrc.bat, install_workstation.sh, or the disable_dicom_plugin implementation, so the startup-file install path is unverified.; Did not verify the licences of the downloaded MNI templates, the HCP842 atlas (via DIPY), or HD-BET weights; THIRD_PARTY_LICENSES.md was not read.; Could not resolve the 'main' branch to a commit, nor fetch the extension's CI or build logs.; Did not run the tests or the Slicer build; no dynamic analysis was done.; Did not read README, CHANGELOG, or paper in full to check clinical disclaimers and validation claims.
Questions for the author: Does the .slicerrc.py installation by cai_dat_slicerrc.bat ask for consent before it edits the user's Slicer settings and startup behaviour?; Would you pin scm_revision to the reviewed commit 7683e11a?; Should pynrrd be asked for and version-pinned rather than installed silently?

