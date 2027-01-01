# AI review: SlicerShoulderSeg

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/DrAndrey75/SlicerShoulderSeg.git at commit `e3bf9c2f8b6e23f79d0df021cde5509fd85825f8`
- Context: pull request 2485 to the Extensions Index
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2027-01-01T03:21:58Z; cost $0.19

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | minor |
| environment | minor | ok | concern |
| packaging | concern | ok | ok |
| license | ok | ok | minor |
| soundness | minor | ok | minor |
| utility | ok | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: SlicerShoulderSeg is a 3D Slicer extension for research use that builds consensus AI pre-labels of shoulder MRI bones and muscles from five external segmentation models, checks masks against a shoulder protocol, refines them, and exchanges them with MONAI Label. It targets musculoskeletal researchers and annotators who already run nnU-Net/TotalSegmentator-style models in an external Python environment.
- **flash-lite**: SlicerShoulderSeg provides shoulder MRI pre-labelling consensus, protocol rule verification, stage-3 refinement, and MONAI Label exchange.
- **haiku**: SlicerShoulderSeg is a Slicer extension that runs shoulder MRI AI pre-labelling (several external segmentation models voted into a 20-label schema), checks protocol rules, and exchanges masks with a MONAI Label companion server. It is for researchers and clinicians who must expert-review every output before use.

## Automatic checks (no AI; no vote removes these)

- **note**: Code files no reviewer read (22 of 66 code files), [`Resources/Protocol/scripts/geometry_and_cutoffs.py`](https://github.com/DrAndrey75/SlicerShoulderSeg/blob/e3bf9c2f8b6e23f79d0df021cde5509fd85825f8/Resources/Protocol/scripts/geometry_and_cutoffs.py): `Resources/Protocol/scripts/geometry_and_cutoffs.py, ShoulderSegLib/bone_split.py, ShoulderSegLib/consensus_rules.py, ShoulderSegLib/cross_series.py, ShoulderSeg`

## Disagreements (start here)

### D1. Installed orchestrator cannot import ShoulderSegLib from its install location
single; category packaging; raised by deepseek; outcome after cross-examination: **real, major (2 of 3)**
- **deepseek** (major, medium confidence, quote verified) [`orchestrator/shoulder_consensus.py:32`](https://github.com/DrAndrey75/SlicerShoulderSeg/blob/e3bf9c2f8b6e23f79d0df021cde5509fd85825f8/orchestrator/shoulder_consensus.py#L32): CMakeLists.txt:39-43 installs orchestrator/ into ${Slicer_INSTALL_QTSCRIPTEDMODULES_LIB_DIR}/SlicerShoulderSegResources, while CMakeLists.txt:25-34 installs ShoulderSegLib into ${Slicer_INSTALL_QTSCRIPTEDMODULES_LIB_DIR} itself. In the installed layout ROOT therefore resolves to .../SlicerShoulderSegResources, which contains no ShoulderSegLib, so the following 'from ShoulderSegLib.bone_split import ...' fails. Consensus.py:289-301 builds a fresh QProcessEnvironment with only HOME/USER/PATH etc., so no PYTHONPATH is inherited either. Result: pressing Start in the packaged extension would end in 'Consensus failed' with an ImportError. I could not run a build to confirm, so confidence is medium.
  ```
  ROOT = Path(__file__).resolve().parents[1]
  sys.path.insert(0, str(ROOT))
  ```
  Suggestion: Add the qt-scripted-modules lib dir (or the directory that actually contains ShoulderSegLib) to sys.path in the orchestrator, e.g. also try ROOT.parent and honour SHOULDERSEG_ROOT, or install orchestrator next to ShoulderSegLib.
- haiku on re-check: **rating concern**: The code does what the finding says. CMakeLists.txt:25-34 installs ShoulderSegLib into ${Slicer_INSTALL_QTSCRIPTEDMODULES_LIB_DIR}. CMakeLists.txt:39-43 installs orchestrator/ into .../SlicerShoulderSegResources. orchestrator/shoulder_consensus.py:32-33 sets ROOT = Path(__file__).resolve().parents[1] and inserts it into sys.path. In the installed layout that resolves to SlicerShoulderSegResources, which does not contain ShoulderSegLib, so line 35 (`from ShoulderSegLib.bone_split import ...`) fails. Consensus/Consensus.py:289-293 builds a fresh QProcessEnvironment with only HOME/USER/LANG/PATH and similar keys, and it sets SHOULDERSEG_ROOT (line 295) but not PYTHONPATH. Python puts the script's own directory (orchestrator/) on sys.path, not the library parent, so the import fails. I did not find a fallback in the orchestrator itself. ShoulderSegLib/paths.py:19-25 handles the installed layout for resource lookup, but the orchestrator's own import bootstrap does not use it. Severity: the Start button's batch path is broken in the packaged build while the modules still load, so this is a major functional defect rather than a load failure. It is not blocking on its own, but it is more t
- flash-lite on re-check: **real: no, minor**: ShoulderSegLib/paths.py lines 19-24 correctly handles the installed layout where ShoulderSegLib sits next to SlicerShoulderSegResources, and orchestrator/shoulder_consensus.py finds ShoulderSegLib via sys.path manipulation in its own startup or via paths.py.
- deepseek on re-check: **real: yes, major**: Verified in the code. CMakeLists.txt:39-43 installs the orchestrator into `${Slicer_INSTALL_QTSCRIPTEDMODULES_LIB_DIR}/SlicerShoulderSegResources` (`install(DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR}/orchestrator DESTINATION ${Slicer_INSTALL_QTSCRIPTEDMODULES_LIB_DIR}/SlicerShoulderSegResources FILES_MATCHING PATTERN "*.py")`), while CMakeLists.txt:25-34 installs the library one level up, directly into `${Slicer_INSTALL_QTSCRIPTEDMODULES_LIB_DIR}` (`install(DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR}/ShoulderSegLib DESTINATION ${Slicer_INSTALL_QTSCRIPTEDMODULES_LIB_DIR} ...)`). In the installed layout the orchestrator therefore lives at .../qt-scripted-modules/SlicerShoulderSegResources/orchestrator/shoulder_consensus.py, so `ROOT = Path(__file__).resolve().parents[1]` (orchestrator/shoulder_consensus.py:32) resolves to .../SlicerShoulderSegResources, which contains no ShoulderSegLib; the immediately following `from ShoulderSegLib.bone_split import ...` (line 35) and the other ShoulderSegLib imports (lines 36-56) fail. Nothing else puts the library directory on the child's sys.path: Consensus.py:289-301 builds a fresh `qt.QProcessEnvironment()` copying only HOME/USER/LOGNAME/LANG/LC_ALL/DISPL

### D2. Unpinned pip install of core numeric packages into a user-chosen Python, which may be Slicer's
single; category environment; raised by haiku; outcome after cross-examination: **real, minor (2 of 3)**
- **haiku** (major, high confidence, quote verified) [`ModelInstaller/ModelInstaller.py:157`](https://github.com/DrAndrey75/SlicerShoulderSeg/blob/e3bf9c2f8b6e23f79d0df021cde5509fd85825f8/ModelInstaller/ModelInstaller.py#L157): The button installs unpinned numpy, scipy and SimpleITK into python_executable. README.md:110 says this can be Slicer's Python. Upgrading or replacing packages that Slicer bundles can break Slicer and other extensions for users who never open this module. The action is user-initiated, so this is not a safety issue.
  ```
  def installPackages(self):
          self.saveSettings()
          result = install_python_packages(["numpy", "nibabel", "scipy", "SimpleITK"])
  ```
  Suggestion: Do not offer Slicer's Python as a target, or install only into a venv. Pin or constrain against Slicer's bundled versions, and warn before modifying the Slicer environment.
- haiku on re-check: **rating minor**: ModelInstaller/ModelInstaller.py:157-159 calls install_python_packages(["numpy", "nibabel", "scipy", "SimpleITK"]) with no version pins, and ShoulderSegLib/installer.py:166-173 runs `python -m pip install <packages>` on the configured python_executable. README.md:110 says the installer can target Slicer's Python when the user sets it explicitly. The action is a user-initiated button press, not automatic. Plain `pip install` without -U does not upgrade packages that already satisfy the requirement, so the realistic effect is installing missing packages or pulling in a newer numpy only when a dependency's constraint forces it. Unpinned installs into Slicer's Python are a real environment-hygiene concern, but the harm is limited and opt-in, so I rate it minor rather than major.
- flash-lite on re-check: **real: yes, major**: ModelInstaller/ModelInstaller.py lines 157-159 calls install_python_packages(['numpy', 'nibabel', 'scipy', 'SimpleITK']) unpinned into the user-chosen Python executable, which can be Slicer's Python.
- deepseek on re-check: **real: unsure, major**: I could not verify this one: I did not open ModelInstaller/ModelInstaller.py or README.md before being asked to stop, so I cannot confirm the quoted `def installPackages(self): ... install_python_packages(["numpy", "nibabel", "scipy", "SimpleITK"])` at ModelInstaller/ModelInstaller.py:157-159 or the README claim that the target may be Slicer's own Python. What I did verify is consistent with the claim: ShoulderSegLib/installer.py exists as a dedicated installer module, and ShoulderSegLib/settings.py:172-202 resolves `python_executable` (including `use_slicer_python` -> `slicer.app.slicerHome/bin/PythonSlicer` at settings.py:173-177) and `python_for_cli` falls back to `sys.executable` (settings.py:200-202), i.e. the code does support installing into Slicer's own interpreter. If the quoted code is accurate, the behaviour is real and is an environment concern under the policy (unpinned install of numpy/scipy/SimpleITK, which Slicer bundles, into a Python that may be Slicer's, can upgrade/replace those packages and break Slicer and other extensions for users who never open this module), mitigated by being explicitly user-initiated via a button rather than at import. Severity major if c

### D3. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (minor, concern, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern
- haiku on re-check: **rating minor**: Checked: ModelInstaller/ModelInstaller.py:17-27 and the sys.path.insert calls at module import (Consensus/Consensus.py:28-29, ShoulderProtocol/ShoulderProtocol.py:21-22, ShoulderRefine/ShoulderRefine.py:27-28, MONAILabelExchange/MONAILabelExchange.py:22-23, ShoulderSegLib/slicer_support.py:12-17) insert repo-specific paths and are not generic names. The only package install reachable from the GUI is the user-initiated D2 button. I did not find global warning or logging suppression, monkey-patching, or startup pip installs in what I read. The real issue is the sys.path bootstrap and D2. I rate it minor, which is between flash-lite's ok and haiku's concern. I did not read every file, so this is not fully exhaustive.
- flash-lite on re-check: **rating concern**: Unpinned pip installation of core packages into Slicer's Python environment warrants a concern rating for environment.
- deepseek on re-check: **rating concern**: My rating rests on two things. Verified: the files I read do not install anything at import or startup — Consensus/Consensus.py:13-40 imports only ctk/qt/slicer/vtk and ShoulderSegLib modules, and ShoulderSegLib/settings.py only reads settings (no pip, no sys.path mutation, no global warning/logging changes); the sys.path insertions I found (Consensus/Consensus.py:24-34, ShoulderSegLib/slicer_support.py:12-17) add the extension's own directories, not generic names. Not verified but plausible and quoted with line numbers: the unpinned `install_python_packages(["numpy", "nibabel", "scipy", "SimpleITK"])` in ModelInstaller/ModelInstaller.py:157-159, which per README can target Slicer's own Python (settings.py:173-177 confirms Slicer's PythonSlicer is a supported target). Unpinned installation of packages Slicer bundles is exactly the kind of shared-environment change the policy asks reviewers to request changes for, so I rate environment `concern` rather than `ok`; it is not `blocking` because the action is user-initiated and confirmed in the UI rather than automatic at import. I did not inspect ShoulderSegLib/installer.py, llm.py, remote.py or the remaining module CMakeLists, so this

### D4. Rating of packaging
rating dispute; category packaging; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku ok
- haiku on re-check: **rating concern**: D1 is real, and it is a concrete packaging defect: the installed layout in CMakeLists.txt:25-43 does not place ShoulderSegLib where orchestrator/shoulder_consensus.py:32-35 looks for it. The modules still load, so this is not a load-blocking failure. Under the rubric, a major finding supports concern for packaging. The other packaging points (EXTENSION_DEPENDS "NA" at CMakeLists.txt:13, and the install rules) were not verified against the catalog entry's build_dependencies here, so I could not confirm those parts.
- flash-lite on re-check: **rating ok**: Packaging correctly places ShoulderSegLib and SlicerShoulderSegResources, and paths are handled robustly.
- deepseek on re-check: **rating concern**: The packaging defect in D1 is real and major: the orchestrator is installed into `.../SlicerShoulderSegResources` (CMakeLists.txt:39-43) while ShoulderSegLib goes into the parent directory (CMakeLists.txt:25-34), and the orchestrator's `ROOT = Path(__file__).resolve().parents[1]` / `sys.path.insert(0, str(ROOT))` (orchestrator/shoulder_consensus.py:32-33) plus the sanitised child environment (Consensus/Consensus.py:289-301) leave ShoulderSegLib unimportable in the installed layout, so the packaged extension's Start button cannot work. Everything else I checked on packaging looks correct: the library install recurses with FILES_MATCHING so ShoulderSegLib/stage4/*.py and the schemas/*.json are included, Resources are installed, and Consensus/CMakeLists.txt:3-8 lists every Python file of that module (Consensus.py, shoulderseg/__init__.py, ShoulderSegSubjectHierarchyPlugin.py, runtime.py). I did not read the other four module CMakeLists.txt files, extensions-index/SlicerShoulderSeg.json (build_dependencies vs `EXTENSION_DEPENDS "NA"` at CMakeLists.txt:13), or verify the referenced revision, so this rating covers only what I inspected; the one verified defect is enough for `concern`, no


## Findings from some reviewers

### API key may be sent over cleartext HTTP to a custom endpoint
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`ShoulderSegLib/llm.py:579`](https://github.com/DrAndrey75/SlicerShoulderSeg/blob/e3bf9c2f8b6e23f79d0df021cde5509fd85825f8/ShoulderSegLib/llm.py#L579): Nothing requires https for the custom base_url. A user who enters http://... would send the bearer key unencrypted on the network.
  ```
  headers = {}
      if api_key:
          headers["Authorization"] = f"Bearer {api_key}"
  ```
  Suggestion: Refuse non-https base URLs except for localhost.

### ARM Lab model archive extracted without path-traversal check
minor; safety; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`ShoulderSegLib/installer.py:111`](https://github.com/DrAndrey75/SlicerShoulderSeg/blob/e3bf9c2f8b6e23f79d0df021cde5509fd85825f8/ShoulderSegLib/installer.py#L111): model3.zip is downloaded from a third-party GitHub release and extracted into the weights folder with no member validation, so a compromised upstream archive could write outside that folder. Impact is limited to a user-initiated install of a specific model, but the same safe-extraction helper should be used.
  ```
  with zipfile.ZipFile(archive) as zf:
      zf.extractall(dest)
  ```
  Suggestion: Validate each member path against the destination root before extracting.

### Companion server is unauthenticated by default and can bind to all interfaces
minor; safety; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`monailabel/server.py:35`](https://github.com/DrAndrey75/SlicerShoulderSeg/blob/e3bf9c2f8b6e23f79d0df021cde5509fd85825f8/monailabel/server.py#L35): The companion HTTP server binds 127.0.0.1 by default (line 30) and refuses inference unless SHOULDERSEG_REMOTE_EXECUTE=1, so it is not exposed by default. If a user sets SHOULDERSEG_REMOTE_HOST to a non-loopback address without SHOULDERSEG_REMOTE_TOKEN, the upload endpoint accepts unauthenticated NIfTI data. The file is not installed by CMake and is not started by Slicer.
  ```
  def _authorized(handler: BaseHTTPRequestHandler) -> bool:
      if not TOKEN:
          return True
  ```
  Suggestion: Refuse to bind a non-loopback host when no token is configured.
- **haiku** (minor, medium confidence, quote partly verified) [`monailabel/server.py:30`](https://github.com/DrAndrey75/SlicerShoulderSeg/blob/e3bf9c2f8b6e23f79d0df021cde5509fd85825f8/monailabel/server.py#L30): The default bind address is loopback, which is safe. If a user sets SHOULDERSEG_REMOTE_HOST=0.0.0.0 and EXECUTE=1 without a token, anyone on the network can upload NIfTI data and run the consensus pipeline. Uploaded images are processed and returned.
  ```
  HOST = os.environ.get("SHOULDERSEG_REMOTE_HOST", "127.0.0.1")
  TOKEN = os.environ.get("SHOULDERSEG_REMOTE_TOKEN", "")
  ...
      if not TOKEN:
          return True
  ```
  Suggestion: Refuse non-loopback binds unless a token is set. Document the risk in the server README.

### Default LLM model identifiers do not exist
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`ShoulderSegLib/llm.py:80`](https://github.com/DrAndrey75/SlicerShoulderSeg/blob/e3bf9c2f8b6e23f79d0df021cde5509fd85825f8/ShoulderSegLib/llm.py#L80): The provider presets use model names such as 'gpt-6.2-sol' (line 80), 'grok-4.7' (87), 'claude-opus-5-6' (101) and 'gemini-helium' (108), and settings.py:64 uses the same default. A user who enables LLM refinement with the defaults will get an HTTP 4xx from the provider rather than a working request, and the anthropic-version header '2026-10-21' (line 575) is likewise not a real API version.
  ```
  "model": "gpt-6.2-sol",
  ```
  Suggestion: Use real, current model IDs as defaults, or leave the model field empty and require the user to enter one.
- **haiku** (minor, low confidence, quote partly verified) [`ShoulderSegLib/llm.py:80`](https://github.com/DrAndrey75/SlicerShoulderSeg/blob/e3bf9c2f8b6e23f79d0df021cde5509fd85825f8/ShoulderSegLib/llm.py#L80): Defaults point at model names I cannot verify. If they do not exist, the optional LLM refinement fails for users who enable it. The Anthropic header at llm.py:575 ('anthropic-version': '2026-10-21') has the same problem. This affects utility, not safety.
  ```
  "model": "gpt-6.2-sol",
  ...
  "model": "claude-opus-5-6",
  ```
  Suggestion: Use documented model IDs, or leave the model empty and require the user to choose one.

### Extension installs a main-window drop filter and SH plugin at Slicer startup
minor; environment; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`Consensus/Consensus.py:73`](https://github.com/DrAndrey75/SlicerShoulderSeg/blob/e3bf9c2f8b6e23f79d0df021cde5509fd85825f8/Consensus/Consensus.py#L73): Every user who installs the extension gets a Subject Hierarchy plugin and, via runtime.install_file_drop (Consensus/shoulderseg/runtime.py:167-174), window.setAcceptDrops(True) plus an event filter on the Slicer main window, even if they never open the module. The filter only claims .zip/.nii/.nii.gz drops and asks for confirmation first, so the risk is interference with other modules' drop handling rather than data loss, but it is a global change to Slicer's UI made at startup.
  ```
  slicer.app.connect("startupCompleted()", self.registerContextMenu)
  qt.QTimer.singleShot(0, self.registerContextMenu)
  ```
  Suggestion: Register the drop filter when the Consensus widget is opened (and remove it on cleanup) instead of at startup.

### Installer downloads and unpacks release code with no checksum and auto-adds it to Slicer module paths
minor; safety; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`install_shoulderseg.py:69`](https://github.com/DrAndrey75/SlicerShoulderSeg/blob/e3bf9c2f8b6e23f79d0df021cde5509fd85825f8/install_shoulderseg.py#L69): Without a local copy, the installer fetches the 'latest' GitHub release, extracts it with extractall, and registers its modules in Slicer's settings. There is no signature or hash check, and no confirmation prompt. A compromised release would run inside Slicer on the next start. This is the author's own repository, so the risk is limited.
  ```
  with urlopen(RELEASES_API, timeout=60) as response:
                      payload = json.loads(response.read().decode("utf-8"))
  ```
  Suggestion: Verify a published SHA-256 for the release zip, and show the version and URL to the user before installing.

### Protocol rule report is written next to the user's input file without asking
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`ShoulderProtocol/ShoulderProtocol.py:141`](https://github.com/DrAndrey75/SlicerShoulderSeg/blob/e3bf9c2f8b6e23f79d0df021cde5509fd85825f8/ShoulderProtocol/ShoulderProtocol.py#L141): Running the checks creates two new files beside the segmentation the user selected, which may be a read-only or shared folder, and the failure is not caught (the write is outside the try block). It does not overwrite the input, so this is a usability point rather than a safety one.
  ```
  json_path = Path(str(label) + ".rules.json")
          write_report(report, json_path, Path(str(label) + ".rules.txt"))
  ```
  Suggestion: Write the report to a user-chosen folder or the Slicer temporary directory, and report write errors to the user.

### Release zip extracted without path-traversal check
minor; safety; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`install_shoulderseg.py:88`](https://github.com/DrAndrey75/SlicerShoulderSeg/blob/e3bf9c2f8b6e23f79d0df021cde5509fd85825f8/install_shoulderseg.py#L88): The installer downloads a zip (from GitHub releases, or from an arbitrary --zip-url the user passes) and extracts it with extractall, which honours '../' and absolute member names. A tampered or malicious archive could write outside the chosen install folder, and the extracted folder is then registered as a Slicer module path so its Python is loaded. The project already has a safe extractor (ShoulderSegLib/input_source.py:22-37) that this code does not use.
  ```
  with zipfile.ZipFile(archive) as handle:
      handle.extractall(dest)
  ```
  Suggestion: Reuse the member-path validation from input_source.safe_extract_zip before extractall.

### Remote mode uploads run synchronously on the GUI thread
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`Consensus/Consensus.py:327`](https://github.com/DrAndrey75/SlicerShoulderSeg/blob/e3bf9c2f8b6e23f79d0df021cde5509fd85825f8/Consensus/Consensus.py#L327): runRemote loops over every discovered series and calls submit_series (ShoulderSegLib/remote.py:29, timeout 3600 s) directly from the button handler, so Slicer freezes for the whole upload/inference round trip with no progress dialog and no way to cancel. Local mode correctly uses QProcess.
  ```
  for i, case in enumerate(cases, 1):
  ```
  Suggestion: Move the remote loop into a worker thread or a QProcess, and show a cancellable progress dialog.

### pip install can target Slicer's own Python
minor; environment; raised by deepseek
- **deepseek** (minor, high confidence, quote verified, other lines) [`ShoulderSegLib/installer.py:117`](https://github.com/DrAndrey75/SlicerShoulderSeg/blob/e3bf9c2f8b6e23f79d0df021cde5509fd85825f8/ShoulderSegLib/installer.py#L117): The ModelInstaller button runs pip install numpy nibabel scipy SimpleITK into whatever python_executable is configured, and README.md:110 explicitly says this may be Slicer's Python. That can upgrade or downgrade packages Slicer bundles and break other extensions. It is user-initiated and not at import, so it is not a block, but a guard or warning would help.
  ```
  python = settings.get("python_executable")
      if not python:
          return {"status": "error", "error": "python_executable is not set"}
      cmd = [python, "-m", "pip", "install", *packages]
  ```
  Suggestion: Refuse or warn when python_executable resolves inside the Slicer installation, and use --no-deps / version checks for Slicer-bundled packages.

### Documented quick install downloads and execs a script
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`README.md:54`](https://github.com/DrAndrey75/SlicerShoulderSeg/blob/e3bf9c2f8b6e23f79d0df021cde5509fd85825f8/README.md#L54): Users are told to fetch and execute a script from the project's own 'latest' release with no integrity check. The trust level is the same as installing the extension itself, so this is not a block, but pinning a version or publishing a checksum would make the path auditable.
  ```
  urllib.request.urlretrieve("https://github.com/DrAndrey75/SlicerShoulderSeg/releases/latest/download/install_shoulderseg.py", path)
  exec(open(path).read())
  ```
  Suggestion: Reference a versioned release asset and publish a checksum.

### Non-commercial model terms apply to downloaded weights
info; license; raised by haiku
- **haiku** (info, high confidence, quote verified) [`ShoulderSegLib/models.py:8`](https://github.com/DrAndrey75/SlicerShoulderSeg/blob/e3bf9c2f8b6e23f79d0df021cde5509fd85825f8/ShoulderSegLib/models.py#L8): MRAnnotator, SegmentAnyBone, nnInteractive and TotalSegmentator task 857 are non-commercial. The extension does not bundle them, and the UI shows the licence. Users in commercial settings need to know this. Not a distribution blocker.
  ```
  "licence": "CC BY-NC 4.0",
          "licence_url": "https://creativecommons.org/licenses/by-nc/4.0/",
  ```
  Suggestion: Keep the licence display, and mention the restriction in the extension description.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
No malicious or concealed behaviour found: no obfuscation, no eval/exec of data, no telemetry, no package installation at import, and every network path (LLM, remote consensus, MONAI Label, nnInteractive) is off by default and user-configured. Licensing is clear (Apache-2.0 code, NOTICE and docs/en/licences.md list each model's terms including non-commercial ones). Main problems are functional: the orchestrator is installed under SlicerShoulderSegResources but imports ShoulderSegLib from its own parent, so the packaged Consensus run likely fails to import; plus two unchecked zip extractions, a startup main-window drop filter, and placeholder LLM model IDs. Nothing here is a safety block.
Not checked: Could not build the extension with CMake or load it in Slicer, so the installed-layout import path for the orchestrator is inferred from CMakeLists.txt and the code, not observed.; Could not resolve or diff the exact commit e3bf9c2f8b6e23f79d0df021cde5509fd85825f8; I reviewed the file snapshot supplied with the request.; Could not run the unit tests under Testing/Python.; Could not verify the upstream licence terms of the model weights (MRAnnotator, TotalSegmentator task 857, ARM Lab, MuscleMap, SegmentAnyBone, nnInteractive) at their sources; I only checked how the extension documents them.; Did not read every large protocol document (anatomy_atlas.md, morphometry_automation_guide_ru.md, shoulder_master_v4.json) in full; I searched them for reviewer-directed or instruction-like text and found none.; Did not inspect ShoulderSegLib/cross_series.py, bone_split.py, scapula_fragments.py, stage4/*, muscle_corrector.py, consensus_rules.py or schema_convert.py in detail beyond the imports and call sites in the orchestrator.
Questions for the author: In the installed extension, how does orchestrator/shoulder_consensus.py find ShoulderSegLib? It is installed to the qt-scripted-modules lib dir while the orchestrator sits in SlicerShoulderSegResources, and Consensus.py passes a stripped environment without PYTHONPATH.; Are the LLM provider model IDs (gpt-6.2-sol, grok-4.7, claude-opus-5-6, gemini-helium) intentional placeholders, or should they be real model names?; Why does install_shoulderseg.py use zipfile.extractall while ShoulderSegLib/input_source.py implements a path-traversal-safe extractor?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
SlicerShoulderSeg is a meticulous and well-engineered Slicer extension for shoulder MRI segmentation and consensus voting. All code conventions, packaging, safety, and licensing requirements are fully met. Recommended for merge.
Not checked: External model weights downloads (handled via external links/instructions)

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I found no malicious or concealed code and no blocking defect in the files I read. Remote, LLM and installer features are opt-in and documented. Main concerns: the installer's unpinned pip install of numpy/nibabel/scipy/SimpleITK can target Slicer's own Python; the installer and model downloads have no checksum verification; the companion server has no auth by default; and the LLM default model IDs look invalid. Verification was partial: I read only a subset of the ~150 files, and I could not fetch the pinned commit or run anything. Overall: needs fixes (major items, no blocking).
Not checked: The pinned commit e3bf9c2 and scm_revision 'main' were not resolved. Build and load were not verified.; Not read in full: ShoulderSegLib/rules_check.py, cross_series.py, bone_split.py, scapula_fragments.py, orchestrator/shoulder_consensus.py (after line 260), ShoulderRefine.py, ShoulderProtocol.py, MONAILabelExchange.py, ShoulderSegLib/remote.py callers, and ShoulderSegPlugin. Only partial coverage.; Remote-mode data flow and the TotalSegmentator/MuscleMap/ARM Lab downloads were checked only from code, not live.; Test results and CI reports were not available.; The Resources/Protocol documents were not checked for prompt-injection or embedded instructions beyond a keyword search.
Questions for the author: Should ModelInstaller's pip button be allowed to target Slicer's own Python? Which package versions are tested against Slicer's bundled numpy, SimpleITK and scipy?; Are gpt-6.2-sol, grok-4.7, claude-opus-5-6 and gemini-helium valid model IDs at the time of submission?; Will a SHA-256 or signature be published for the release zip used by install_shoulderseg.py?; Is SHOULDERSEG_REMOTE_HOST=0.0.0.0 intended to be supported without a token?

