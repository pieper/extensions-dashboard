# AI review: MHubRunner

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/MHubAI/SlicerMHubRunner at commit `3a06d789da065807440c688abd2be75450d58fb2`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-03T22:00:58Z; cost $0.06

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | ok | minor |
| environment | ok | ok | ok |
| packaging | minor | ok | minor |
| license | ok | ok | ok |
| soundness | concern | ok | concern |
| utility | ok | ok | ok |
| **overall** | needs fixes | no concerns | minor issues |

## What each reviewer says the extension does

- **deepseek**: MHubRunner lets 3D Slicer users browse the MHub.ai model catalog, pull the corresponding Docker images, run them on a loaded volume, and load the resulting DICOM SEG, JSON/CSV tables and annotations back into the scene. It targets researchers who want containerized medical-imaging AI models inside Slicer without leaving the application.
- **flash-lite**: MHubRunner is a 3D Slicer scripted module that integrates containerized medical-imaging AI models from the Medical Hub (MHub) repository into 3D Slicer, managing container execution, input export, run manifests, and loading segmentation and analysis results.
- **haiku**: MHubRunner is a 3D Slicer scripted extension that lists containerized MHub.ai models, pulls and runs their Docker images on the user's own machine, and loads the resulting DICOM SEG, JSON/CSV tables and annotations back into the scene. It is aimed at researchers and developers who already use Docker with Slicer.

## Disagreements (start here)

### D1. Commercial-use license check uses substring matching and misclassifies restrictive licenses
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`MHubRunner/MHubRunner.py:3390`](https://github.com/MHubAI/SlicerMHubRunner/blob/3a06d789da065807440c688abd2be75450d58fb2/MHubRunner/MHubRunner.py#L3390): Any license string containing the letters 'mit' (e.g. 'Use is not permitted for commercial purposes', 'submit', 'limit') is reported as commercial-use allowed, and any string containing 'cc' (e.g. 'according to the terms, commercial use is prohibited') is treated as a Creative Commons license without 'nc'. The resulting commercial_use flag is shown to users in the model table and license summary, so a user can be told a research-only model is cleared for commercial use.
  ```
          text = license_text.lower()
          if "mit" in text:
              return True
          if "apache" in text:
              return True
          if "cc" in text or "creative commons" in text:
  ```
  Suggestion: Match on normalized license identifiers/names (exact tokens such as 'MIT', 'Apache-2.0', 'CC-BY-NC-4.0') or, better, display the raw license text from the API and let the user judge, rather than deriving a boolean from substrings.

### D2. Windows file-open uses shell=True, allowing command injection from output filenames
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote verified) [`MHubRunner/MHubRunner.py:4491`](https://github.com/MHubAI/SlicerMHubRunner/blob/3a06d789da065807440c688abd2be75450d58fb2/MHubRunner/MHubRunner.py#L4491): On Windows, shell=True routes the argument list through cmd.exe; list2cmdline does not quote a path without spaces, so a file named e.g. 'report&calc.txt' in the run output directory becomes two commands. Output filenames are written by the pulled model container (mhubai/<model>:latest), so a compromised or malicious image can plant such a name; when the user opens that output from the module, arbitrary commands run with the user's privileges. Requires Windows plus a user click, hence major rather than blocking.
  ```
          if sys.platform.startswith('win'):
              subprocess.run(['start', '', file_path], shell=True)
          elif sys.platform.startswith('darwin'):
              subprocess.run(['open', file_path])
          else:  # Assume Linux or other Unix-like systems
              subprocess.run(['xdg-open', file_path])
  ```
  Suggestion: Use os.startfile(file_path) on Windows (or subprocess.run(['cmd','/c','start','',file_path]) without shell=True) and keep the list form on macOS/Linux.
- **haiku** (minor, medium confidence, quote verified) [`MHubRunner/MHubRunner.py:4492`](https://github.com/MHubAI/SlicerMHubRunner/blob/3a06d789da065807440c688abd2be75450d58fb2/MHubRunner/MHubRunner.py#L4492): openFile passes the file path to cmd via shell=True. A path containing cmd metacharacters (&, |, ^) would be interpreted by the shell. The path comes from run outputs or a user-chosen directory, so exposure is low, but a crafted filename in a shared results folder could trigger unintended command execution when the user clicks to open it.
  ```
  subprocess.run(['start', '', file_path], shell=True)
  ```
  Suggestion: Use os.startfile(file_path) on Windows, or call subprocess without shell=True and pass the path as a single argument.

### D3. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (concern, ok, minor)**
Ratings: deepseek concern, flash-lite ok, haiku minor

### D4. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern


## Findings from some reviewers

### Committed build artifacts and OS metadata files
minor; packaging; raised by deepseek, haiku; **quote not found in source**
- **deepseek** (minor, high confidence, quote no quote) [`MHubRunner/__pycache__/MRunner2.cpython-39.pyc`](https://github.com/MHubAI/SlicerMHubRunner/blob/3a06d789da065807440c688abd2be75450d58fb2/MHubRunner/__pycache__/MRunner2.cpython-39.pyc): A stale compiled module (MHubRunner/__pycache__/MRunner2.cpython-39.pyc, 54 KB, from a module name that no longer exists) plus .DS_Store files at the repository root and in MHubRunner/ are committed. They are not installed by CMake, so they do not break loading, but they bloat the repository and the .pyc is a stale binary of unknown provenance.
  Suggestion: Remove the committed .pyc and .DS_Store files and add __pycache__/ and .DS_Store to .gitignore.
- **haiku** (info, high confidence, quote quote not found) [`MHubRunner/__pycache__/MRunner2.cpython-39.pyc:1`](https://github.com/MHubAI/SlicerMHubRunner/blob/3a06d789da065807440c688abd2be75450d58fb2/MHubRunner/__pycache__/MRunner2.cpython-39.pyc#L1): A compiled __pycache__ file and .DS_Store files are in the repository. They add noise and may ship stale bytecode. The catalog revision is the branch 'main', so the reviewed revision can change.
  ```
  MHubRunner/__pycache__/MRunner2.cpython-39.pyc  (54101 bytes, binary)
  ```
  Suggestion: Remove committed __pycache__ and .DS_Store files and add them to .gitignore. Consider pinning scm_revision to a tag or commit.

### Fixed predictable temp directory is recursively deleted
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote partly verified) [`MHubRunner/MHubRunner.py:2756`](https://github.com/MHubAI/SlicerMHubRunner/blob/3a06d789da065807440c688abd2be75450d58fb2/MHubRunner/MHubRunner.py#L2756): The input staging directory is always tempfile.gettempdir()/mhub_slicer_extension/input, and it is removed with shutil.rmtree before each run. On a shared machine another user could pre-create that path, so the deletion would act on an attacker-chosen location, and any leftover content in it is deleted silently. This is a multi-user hygiene issue rather than a remote risk.
  ```
  tmp_dir = os.path.join(tempfile.gettempdir(), "mhub_slicer_extension")
  ...
  if os.path.exists(input_dir):
      shutil.rmtree(input_dir)
  ```
  Suggestion: Create the staging directory with tempfile.mkdtemp(prefix='mhub_') and remove only that unique directory.

### Runs execute the unpinned mhubai/<model>:latest tag
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`MHubRunner/MHubRunner.py:4668`](https://github.com/MHubAI/SlicerMHubRunner/blob/3a06d789da065807440c688abd2be75450d58fb2/MHubRunner/MHubRunner.py#L4668): The manifest records an image digest, but execution always uses ':latest', so the code that actually runs can change between the pull the user reviewed and the run. Combined with the fact that the container gets a read-write mount of the output directory, an upstream tag change silently changes what executes on user data.
  ```
              "-v", f"{input_dir}:/app/data/input_data:ro",
              "-v", f"{output_dir}:/app/data/output_data:rw",
              f"mhubai/{model.name}:latest",
  ```
  Suggestion: Run the digest recorded at pull time (docker run <image>@​sha256:...) or at least warn when the local digest differs from the one recorded for the model.
- **haiku** (minor, low confidence, quote verified) [`MHubRunner/MHubRunner.py:4670`](https://github.com/MHubAI/SlicerMHubRunner/blob/3a06d789da065807440c688abd2be75450d58fb2/MHubRunner/MHubRunner.py#L4670): The container image name is built from the model name returned by the API and the mutable 'latest' tag. The image run may differ from the image that was pulled or validated, and the image contents are not verified. The manifest records an imageDigest, but I did not confirm that the run uses the digest it records.
  ```
  f"mhubai/{model.name}:latest",
  ```
  Suggestion: Pin the run to the digest that was pulled and recorded in the manifest, and state the trust model for MHub images in the documentation.

### Large blocks of commented-out SSH/SCP code remain in the logic class
info; soundness; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`MHubRunner/MHubRunner.py:3065`](https://github.com/MHubAI/SlicerMHubRunner/blob/3a06d789da065807440c688abd2be75450d58fb2/MHubRunner/MHubRunner.py#L3065): Dead remote-host code (ssh/scp helpers, host discovery) is left commented out in MHubRunner.py and in the logic class around lines 4513-4557. It is inert, but it makes the security review of the subprocess surface harder and suggests unfinished remote-execution features.
  ```
  #                 subprocess.run(["ssh", hostid, "exit"], timeout=5, check=True)
  ```
  Suggestion: Delete the commented-out SSH/SCP code paths.

### Model catalog is fetched from mhub.ai when the model list loads
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`MHubRunner/MHubRunner.py:3458`](https://github.com/MHubAI/SlicerMHubRunner/blob/3a06d789da065807440c688abd2be75450d58fb2/MHubRunner/MHubRunner.py#L3458): Opening the module contacts mhub.ai to download the public model catalog. The request is a plain GET with no image data, identifiers or telemetry, and failures fall back to the cache, so this is not a data-leak finding; it is worth documenting in the README so offline users know a network call happens.
  ```
              MHUBAI_API_ENDPOINT_MODELS = "https://mhub.ai/api/v2/models/detailed"
  
              try:
                  response = requests.get(MHUBAI_API_ENDPOINT_MODELS, timeout=10)
                  response.raise_for_status()
  ```
  Suggestion: Mention the catalog download in the README/help text and consider an explicit 'refresh catalog' action instead of fetching on first use.

### README badges still point to the previous AIM-Harvard repository
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`README.md:6`](https://github.com/MHubAI/SlicerMHubRunner/blob/3a06d789da065807440c688abd2be75450d58fb2/README.md#L6): The catalog entry points to MHubAI/SlicerMHubRunner while the README badges reference AIM-Harvard/SlicerMHubRunner, so the lint status badge may show stale or missing results for users checking build health.
  ```
      <a href="https://github.com/AIM-Harvard/SlicerMHubRunner/actions/workflows/lint.yml">
        <img src="https://github.com/AIM-Harvard/SlicerMHubRunner/actions/workflows/lint.yml/badge.svg?branch=main" alt="Lint status">
  ```
  Suggestion: Update the badge URLs to the MHubAI organization.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Well-structured extension: MIT licensed, CMake installs every Python file the modules import, no pip installs or PyTorch, `requests` imported lazily, containers run with `--network=none` and a read-only input mount, and run manifests deliberately omit patient identifiers. Two real defects: a Windows `shell=True` file-open path that allows command injection from a crafted output filename, and a substring-based commercial-use license heuristic that misclassifies restrictive licenses (e.g. "not permitted" contains "mit"). Also committed `.pyc`/`.DS_Store` artifacts and unpinned `:latest` images. Large parts of the 5,274-line module were not inspected, so this review is partial.
Not checked: Most of MHubRunner/MHubRunner.py was not read: lines ~200-3140 (parameter node, widget, model table, settings UI, run orchestration), 3560-4400 (Docker detection, GPU listing, output loading), and 5000-5274 (segmentation import, tests).; The two .ui files (Resources/UI/MHubRunner.ui, MHubRunnerSettings.ui) and the 27 icon files were not inspected.; MHubRunner/MHubRunnerLib/build_info.py.in, .pre-commit-config.yaml, .github/workflows/lint.yml, .vscode/*, and five of the six test files were not read.; I could not verify the upstream repository, the exact commit 3a06d789da065807440c688abd2be75450d58fb2, the mhub.ai API response schema, or the licenses of the individual mhubai/* Docker images.; I could not build the extension, run the unit tests, or check CI/CDash results; no network or execution tools were available.; Callers of openFile(), addFilesToDatabase(operation='move') and the output-loading path were not traced, so the reachability of the shell=True path and of file deletion was not confirmed.
Questions for the author: What calls MHubRunnerLogic.openFile(), and can the opened path come from a filename produced by the model container rather than from a user-chosen directory?; How is the commercial_use flag used besides display — does it gate any run or download action?; Would you consider running images by the digest recorded in the run manifest instead of the ':latest' tag?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
MHubRunner is cleanly structured, follows Slicer extension packaging and coding best practices, contains robust input/output and manifest handling for containerized AI models, and includes proper unit tests and licensing.
Not checked: Live Docker container execution and MHub API connectivity

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
I found no malicious or concealed behavior in the parts I read. Model containers run with --network=none, the input mount is read-only, and the only network call is a catalog GET to mhub.ai. The MIT license and the QuantitativeReporting dependency match the catalog entry. Remaining concerns are minor: a fixed temp directory that is rmtree'd, a shell=True open call on Windows, an unpinned :latest image tag, and committed binary/cache files. Most of the 221 KB main module was not read.
Not checked: Most of MHubRunner/MHubRunner.py (about 5,200 of 5,274 lines) was not read; only targeted searches and the Docker run, pull, subprocess-env, API-fetch and openFile sections were inspected.; Source at scm_revision 'main' was not resolved to a commit; the reviewed content is the snapshot provided in the prompt.; The MHub model Docker images were not inspected, and the image provenance and signing were not verified.; The test modules (ContainerLifecycleTest.py and others) were not read; the CMake Testing file list was.; No CI or CDash results were available, so build status on Windows, macOS and Linux is unknown.; The model-specific handlers were reviewed only for the GRT123 handler shown; the other model licenses shown in the UI were not checked.

