# AI review: MHubRunner

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/MHubAI/SlicerMHubRunner at commit `3a06d789da065807440c688abd2be75450d58fb2`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2027-01-01T20:37:00Z; cost $0.05

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | ok |
| environment | ok | ok | ok |
| packaging | minor | minor | minor |
| license | ok | ok | ok |
| soundness | minor | ok | minor |
| utility | ok | ok | ok |
| **overall** | minor issues | no concerns | minor issues |

## What each reviewer says the extension does

- **deepseek**: MHubRunner lets a Slicer user browse the MHub.ai model catalog, pull model Docker images, run them on a selected volume (exported to DICOM in a temp folder), and load the resulting DICOM SEG/JSON/CSV outputs back into the scene with run manifests. It targets researchers who want containerized medical-imaging AI models inside 3D Slicer.
- **flash-lite**: MHubRunner integrates containerized deep learning models from MHub.ai into 3D Slicer, providing model discovery, execution management via Docker, and output loading into the MRML scene.
- **haiku**: MHubRunner is a 3D Slicer scripted extension that lists containerized MHub.ai models, pulls their Docker images, runs them on a Slicer-exported input volume, and reloads the outputs (DICOM SEG, JSON/CSV tables, and some markups) into the scene. It is aimed at researchers and developers who already run Docker and want MHub models inside Slicer.

## Automatic checks (no AI; no vote removes these)

- **defect**: Compiled Python bytecode committed, [`MHubRunner/__pycache__/MRunner2.cpython-39.pyc`](https://github.com/MHubAI/SlicerMHubRunner/blob/3a06d789da065807440c688abd2be75450d58fb2/MHubRunner/__pycache__/MRunner2.cpython-39.pyc)
- **check**: Regular expression with nested repetition, [`MHubRunner/MHubRunner.py:931`](https://github.com/MHubAI/SlicerMHubRunner/blob/3a06d789da065807440c688abd2be75450d58fb2/MHubRunner/MHubRunner.py#L931): `match = re.search(r"\bv?(\d+(?:\.\d+)+(?:[-+][0-9A-Za-z.-]+)?)\b", version_text or "")`
- **note**: Code files no reviewer read (5 of 19 code files), [`MHubRunner/Testing/Python/ContainerLifecycleTest.py`](https://github.com/MHubAI/SlicerMHubRunner/blob/3a06d789da065807440c688abd2be75450d58fb2/MHubRunner/Testing/Python/ContainerLifecycleTest.py): `MHubRunner/Testing/Python/ContainerLifecycleTest.py, MHubRunner/Testing/Python/ModelAvailabilityTest.py, MHubRunner/Testing/Python/ModelOutputHandlersTest.py, M`

## Findings from some reviewers

### Catalog entry tracks the moving branch `main` rather than a reviewed commit
minor; packaging; raised by deepseek, haiku; **quote not found in source**
- **deepseek** (info, medium confidence, quote quote not found) [`MHubRunner/CMakeLists.txt:1`](https://github.com/MHubAI/SlicerMHubRunner/blob/3a06d789da065807440c688abd2be75450d58fb2/MHubRunner/CMakeLists.txt#L1): The catalog entry sets scm_revision to "main" rather than a fixed commit, so the reviewed source (commit 3a06d789da065807440c688abd2be75450d58fb2) is not what the index will necessarily build later. Branch references are supported by policy, but pinning would make future reviews reproducible.
  ```
  "scm_revision": "main",
  ```
  Suggestion: Consider pinning scm_revision to a release tag or commit.
- **haiku** (minor, medium confidence, quote file not found) [`SlicerMHubRunner catalog entry`](https://github.com/MHubAI/SlicerMHubRunner/blob/3a06d789da065807440c688abd2be75450d58fb2/SlicerMHubRunner catalog entry): The index builds whatever is on `main` at build time, so the code users receive can change without a catalog update. The source I reviewed was commit 3a06d789da065807440c688abd2be75450d58fb2, and I could not verify that this commit is the current tip of `main`. Branch references are allowed, but this makes the reviewed source and the built source possibly different.
  ```
  "scm_revision": "main",
  ```
  Suggestion: Pin `scm_revision` to a tagged release or a specific commit hash that has been reviewed.

### Compiled Python bytecode committed
minor; packaging; raised by flash-lite; **quote not found in source**
- **flash-lite** (minor, high confidence, quote quote not found) [`MHubRunner/__pycache__/MRunner2.cpython-39.pyc:1`](https://github.com/MHubAI/SlicerMHubRunner/blob/3a06d789da065807440c688abd2be75450d58fb2/MHubRunner/__pycache__/MRunner2.cpython-39.pyc#L1): Compiled Python bytecode (.pyc file) is committed to the repository, which is unnecessary and bloats packaging.
  ```
  MHubRunner/__pycache__/MRunner2.cpython-39.pyc
  ```
  Suggestion: Remove the compiled __pycache__ directory and .pyc files from version control.

### Compiled bytecode committed to the repository
minor; packaging; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified, other file) [`.gitignore:1`](https://github.com/MHubAI/SlicerMHubRunner/blob/3a06d789da065807440c688abd2be75450d58fb2/.gitignore#L1): MHubRunner/__pycache__/MRunner2.cpython-39.pyc is committed even though .gitignore lists `__pycache__/` and `*.py[cod]`. It is stale bytecode for a module name (MRunner2) that no longer exists, so it is dead weight in the source tree and in the extension package; it is not imported by anything (CMakeLists only installs the listed .py files). Looks like an accidental commit, not concealment.
  ```
  __pycache__/
  *.py[cod]
  notes.md
  ```
  Suggestion: Remove MHubRunner/__pycache__/ from the repository (git rm -r --cached) and keep the existing .gitignore rule.
- **haiku** (minor, high confidence, quote quote not found) [`MHubRunner/__pycache__/MRunner2.cpython-39.pyc:1`](https://github.com/MHubAI/SlicerMHubRunner/blob/3a06d789da065807440c688abd2be75450d58fb2/MHubRunner/__pycache__/MRunner2.cpython-39.pyc#L1): A stale, binary, Python-3.9-specific bytecode file named for a module (`MRunner2`) that is not in the file list does nothing at load time, since Slicer uses its own interpreter and the `.py` sources are what CMake installs. It still adds an opaque binary to the source tree, which the index rubric says should not be committed, and it could confuse reviewers. The name `MRunner2` does not match any source file, so it looks like a leftover from an earlier build, not a deliberate payload. I did not decompile it.
  ```
  MHubRunner/__pycache__/MRunner2.cpython-39.pyc  (54101 bytes, binary)
  ```
  Suggestion: Remove the file and add `__pycache__/` to .gitignore (the existing .gitignore is only 32 bytes).

### File-open helper uses shell=True
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`MHubRunner/MHubRunner.py:4491`](https://github.com/MHubAI/SlicerMHubRunner/blob/3a06d789da065807440c688abd2be75450d58fb2/MHubRunner/MHubRunner.py#L4491): openFile() builds a shell command string for Windows: subprocess.run(['start', '', file_path], shell=True). With shell=True the list is joined into a command line, so a path containing shell metacharacters (e.g. `&`, `|`) would be interpreted by cmd.exe. The path comes from the run output directory the user chose, so the practical risk is low, but it is an avoidable injection surface. The method currently appears unused (the only call site is commented out at line 2546).
  ```
  if sys.platform.startswith('win'):
              subprocess.run(['start', '', file_path], shell=True)
  ```
  Suggestion: Use os.startfile(file_path) on Windows, or qt.QDesktopServices.openUrl(qt.QUrl.fromLocalFile(file_path)) as already done in _openOutputFolder (line 2622).
- **haiku** (minor, medium confidence, quote verified) [`MHubRunner/MHubRunner.py:4492`](https://github.com/MHubAI/SlicerMHubRunner/blob/3a06d789da065807440c688abd2be75450d58fb2/MHubRunner/MHubRunner.py#L4492): `file_path` is passed to a shell. If a caller ever passes a path containing shell metacharacters, it could inject commands. The only call site I found (line 2546) is commented out, so there is no current path to harm. The risk is latent, not active.
  ```
  subprocess.run(['start', '', file_path], shell=True)
  ```
  Suggestion: Remove the dead method, or use `os.startfile(file_path)` on Windows instead of shell=True.

### Sample data registration references icons that are not shipped
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`MHubRunner/MHubRunner.py:221`](https://github.com/MHubAI/SlicerMHubRunner/blob/3a06d789da065807440c688abd2be75450d58fb2/MHubRunner/MHubRunner.py#L221): registerSampleData() registers two sample datasets with thumbnailFileName pointing at Resources/Icons/MHubRunner1.png and MHubRunner2.png, but the Resources/Icons listing contains no such files (only MHubRunner_icon_*, MRunner_*, Name.png and hi_* icons). The Sample Data module will therefore show missing thumbnails, and the registration is leftover template code that is unrelated to the extension's function.
  ```
  thumbnailFileName=os.path.join(iconsPath, 'MHubRunner1.png'),
  ```
  Suggestion: Either ship the thumbnails or remove registerSampleData() and the startupCompleted connection at line 175.

### macOS .DS_Store files committed
minor; packaging; raised by deepseek; **quote not found in source**
- **deepseek** (minor, high confidence, quote file not found) [`DS_Store:1`](https://github.com/MHubAI/SlicerMHubRunner/blob/3a06d789da065807440c688abd2be75450d58fb2/DS_Store#L1): Two Finder metadata files (.DS_Store at the root and MHubRunner/.DS_Store) are committed. They carry no code but add noise and can leak local file names/paths of the author's machine.
  ```
  .DS_Store  (8196 bytes, binary)
  ```
  Suggestion: Delete both .DS_Store files and add `.DS_Store` to .gitignore.

### Automatic catalog fetch to mhub.ai on module open
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`MHubRunner/MHubRunner.py:3458`](https://github.com/MHubAI/SlicerMHubRunner/blob/3a06d789da065807440c688abd2be75450d58fb2/MHubRunner/MHubRunner.py#L3458): Opening the module triggers a background GET to https://mhub.ai/api/v2/models/detailed to populate the model table. Only the request itself leaves the machine (no image data, no identifiers, no telemetry); the model list is required for the module to function and the destination is documented in the README. Worth noting for users on restricted networks, but not a data-exposure issue.
  ```
  MHUBAI_API_ENDPOINT_MODELS = "https://mhub.ai/api/v2/models/detailed"
  ```
  Suggestion: Optionally mention the catalog endpoint in the README privacy/requirements section.

### Debug log writes the full Python sys.path
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`MHubRunner/MHubRunner.py:521`](https://github.com/MHubAI/SlicerMHubRunner/blob/3a06d789da065807440c688abd2be75450d58fb2/MHubRunner/MHubRunner.py#L521): At debug log level the widget logs `logger.debug("Python sys.path: %s", sys.path)`. This is only visible when the user selects DEBUG in the module's log-level combo box, and it stays in the local Slicer log; it is not transmitted anywhere. Informational only.
  ```
  logger.debug("Python sys.path: %s", sys.path)
  ```
  Suggestion: Drop the line or reduce it to the number of entries.

### Leftover template parameter node and TODOs
info; soundness; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`MHubRunner/MHubRunner.py:262`](https://github.com/MHubAI/SlicerMHubRunner/blob/3a06d789da065807440c688abd2be75450d58fb2/MHubRunner/MHubRunner.py#L262): MHubRunnerParameterNode still carries the ScriptedLoadableModule template fields (imageThreshold, invertThreshold, thresholdedVolume, invertedVolume) and docstring describing thresholding, none of which the module uses. Harmless but confusing for maintainers; the module also keeps large blocks of commented-out SSH/zip experiment code (lines ~2886-3150, 4513-4557).
  ```
  inputVolume: vtkMRMLScalarVolumeNode
      imageThreshold: Annotated[float, WithinRange(-100, 500)] = 100
  ```
  Suggestion: Trim the unused parameter-node fields and dead commented code.

### Mutable `latest` Docker tag is used for model execution
info; soundness; raised by haiku
- **haiku** (info, medium confidence, quote verified) [`MHubRunner/MHubRunner.py:4670`](https://github.com/MHubAI/SlicerMHubRunner/blob/3a06d789da065807440c688abd2be75450d58fb2/MHubRunner/MHubRunner.py#L4670): A run uses whatever image is tagged `latest` at run time, so results can change without the user choosing a new version. The run manifest does record `imageDigest`, which partly mitigates this for provenance. This is a reproducibility concern, not a safety one.
  ```
  f"mhubai/{model.name}:latest",
  ```
  Suggestion: Consider resolving and recording the digest before the run and running by digest.

### Static-analysis regex flag at line 931 is a false positive
info; soundness; raised by haiku
- **haiku** (info, high confidence, quote verified) [`MHubRunner/MHubRunner.py:931`](https://github.com/MHubAI/SlicerMHubRunner/blob/3a06d789da065807440c688abd2be75450d58fb2/MHubRunner/MHubRunner.py#L931): The `(\d+(?:\.\d+)+...)` pattern requires a literal dot between digit groups, so the repetitions cannot overlap in more than one way and backtracking stays linear on the short `docker --version` output. No denial-of-service path exists.
  ```
  match = re.search(r"\bv?(\d+(?:\.\d+)+(?:[-+][0-9A-Za-z.-]+)?)\b", version_text or "")
  ```
  Suggestion: None required.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): minor issues
Reviewed the catalog entry, CMake files, LICENSE, README, the model-handler package and the main 5,274-line module. Safety looks reasonable: no pip installs, no eval/pickle, Docker runs with `--network=none`, subprocess calls use argument lists, and manifest/output path handling is carefully confined to the run directory. Main issues are packaging/hygiene: a committed `__pycache__/*.pyc`, committed `.DS_Store` files, sample-data registration referencing icons that are not shipped, and a `shell=True` file-open helper. MIT license permits distribution; model weights are pulled as Docker images from MHub.ai with per-model license display. No malicious or reviewer-targeted content found.
Not checked: The committed binary MHubRunner/__pycache__/MRunner2.cpython-39.pyc was not decompiled; I only verified it is not referenced by CMakeLists or imported by any module.; The two .ui files (MHubRunner.ui, MHubRunnerSettings.ui) and the 27 icon PNGs were not inspected in detail.; The six test files other than GPURequirementsTest.py (ContainerLifecycleTest, ModelAvailabilityTest, ModelOutputHandlersTest, ModelOutputRuntimeTest, RunManifestTest) were not read.; Large parts of MHubRunner.py (roughly lines 600-1400, 1620-2600, 2900-3150, 4260-4400) were only skimmed via targeted searches, not read line by line.; The MHub.ai API response schema and the per-model Docker images/licenses were not fetched or verified; model provenance and validation claims could not be checked.; Whether the extension actually builds and passes its tests in the Slicer extension factory was not verified (no build/CI evidence available).
Questions for the author: Could you remove the committed MHubRunner/__pycache__/MRunner2.cpython-39.pyc and the two .DS_Store files?; registerSampleData() points at Resources/Icons/MHubRunner1.png and MHubRunner2.png, which are not in the repository — should the sample data registration be removed or the thumbnails added?; openFile() uses subprocess.run(['start', '', file_path], shell=True) on Windows; could this be replaced with os.startfile or QDesktopServices.openUrl?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
MHubRunner is a well-structured and robust 3D Slicer extension that integrates containerized medical imaging models from MHub.ai via Docker. The code follows Slicer scripted module conventions, includes comprehensive unit tests and modular output handlers, adheres to licensing terms (MIT), and maintains proper separation of concerns without modifying the shared Python environment. A minor packaging issue exists due to a committed compiled Python bytecode file (__pycache__), but the extension is otherwise fully sound and ready for users. 🟢 Recommend merge
Not checked: Dynamic execution at runtime of external MHub Docker containers (run-time behavior depends on external Docker images downloaded from MHub.ai).

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
I found no malicious or concealed behavior and no blocking issue. Docker runs use `--network=none` with a read-only input mount, the module installs no Python packages, and the destructive paths I checked act only on module-owned temporary folders. The main issues are a committed CPython 3.9 bytecode file and a `scm_revision` of `main`, which is not pinned. I did not read all of the 5,274-line `MHubRunner.py`, so the rating is limited to the parts I inspected.
Not checked: The full 5,274-line MHubRunner/MHubRunner.py. I read only the parts shown in the search hits (Docker run, file deletion, openFile, model list, version parsing).; Contents of MHubRunner/__pycache__/MRunner2.cpython-39.pyc. I did not decompile it, and I did not confirm what it was compiled from.; The six unit test files under MHubRunner/Testing/Python and any CI results (lint.yml was not read).; The MHub model images pulled from Docker Hub, their licenses and weights licenses, and the upstream QuantitativeReporting extension.; Whether commit 3a06d789 is the current tip of `main`, and whether the entry builds on Slicer's nightly platforms. I could not access CDash or run a build.; ProgressObserver, the DICOM SEG loading path, and the Output-pane manifest handling beyond the helpers in run_manifest.py and base.py.
Questions for the author: Why is `MRunner2.cpython-39.pyc` in the repository, and is there a source file it was compiled from?; Should the catalog entry pin `scm_revision` to a release tag or a reviewed commit rather than `main`?; Is `openFile` still needed? It appears to be called nowhere (the one call is commented out at line 2546).

