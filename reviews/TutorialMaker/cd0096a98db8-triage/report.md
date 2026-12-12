# AI review: TutorialMaker

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/SoniaPujolLab/SlicerTutorialMaker.git at commit `cd0096a98db81a258ad1c06586624bb416962112`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-10T10:57:32Z; cost $0.06

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | ok | concern |
| environment | concern | ok | ok |
| packaging | minor | ok | minor |
| license | ok | ok | ok |
| soundness | concern | ok | concern |
| utility | ok | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: TutorialMaker is a 3D Slicer extension for tutorial authors: it runs a Python "tutorial script" that drives Slicer, automatically captures annotated screenshots of the Slicer GUI, lets the author add arrows/text boxes in a separate annotator window, and exports the result as HTML/Markdown tutorials (with multi-language text dictionaries). It targets Slicer documentation/training authors rather than clinical users.
- **flash-lite**: TutorialMaker provides a framework for generating 3D Slicer tutorials, capturing automated screenshots, and exporting annotated guides in multiple languages.
- **haiku**: TutorialMaker is a Slicer scripted module that lets researchers record, screenshot-annotate and export illustrated 3D Slicer tutorials, with optional fetching of tutorial scripts from a GitHub repository. It is aimed at Slicer users who write or present tutorials.

## Disagreements (start here)

### D1. All outputs are written into the installed extension directory, not a user or temporary folder
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`TutorialMaker/Lib/TutorialUtils.py:385`](https://github.com/SoniaPujolLab/SlicerTutorialMaker/blob/cd0096a98db81a258ad1c06586624bb416962112/TutorialMaker/Lib/TutorialUtils.py#L385): Screenshots, annotations, generated HTML/Markdown and newly created tutorial scripts (CreateTutorial.py:60 writes into <module>/Testing/) all go under the extension's own installation folder. On macOS/Linux the extension directory is frequently not writable by the user, so capture/save fails with a raw exception; and on every extension update the folder is replaced, silently destroying the author's annotations and generated tutorials. Slicer convention is to write to a user-selected or temporary directory.
  ```
  basePath = get_module_basepath("TutorialMaker") + "/Outputs/"
          if not os.path.exists(basePath):
              os.mkdir(basePath)
              os.mkdir(basePath + "Raw")
              os.mkdir(basePath + "Annotations")
              os.mkdir(basePath + "Translation")
  ```
  Suggestion: Store outputs under a user-writable location (e.g. slicer.app.defaultScenePath / a folder chosen with qt.QFileDialog, or a subfolder of the user settings directory) and keep only read-only resources in the module directory.

### D2. Developer-mode button downloads Python files from GitHub and then imports/executes them, unpinned
single; category safety; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`TutorialMaker/TutorialMaker.py:585`](https://github.com/SoniaPujolLab/SlicerTutorialMaker/blob/cd0096a98db81a258ad1c06586624bb416962112/TutorialMaker/TutorialMaker.py#L585): loadTutorialsFromRepos() fetches raw .py files from https://api.github.com/repos/SoniaPujolLab/SlicerTestTutorial (GitTools.py:39-79) and writes them into the installed module's Testing/ folder. Those files are later executed: runTutorialTestCases() writes Outputs/CurrentParsedTutorial.py and calls importlib.import_module("Outputs.CurrentParsedTutorial") (TutorialMaker.py:627), and the tutorial code itself runs arbitrary Slicer/Python calls. There is no revision pin, no hash/signature check, and no review of the fetched content, so anyone who can push to that repository (or compromise it) gets code execution on every user's machine that clicks "Fetch from GitHub". Mitigations present: the button is hidden unless Developer/DeveloperMode is on (TutorialMaker.py:137-140) and the user must confirm a dialog. Still, download-and-execute of unpinned remote code is a concrete path to harm.
  ```
  for TutorialRoot in files.dir("Tutorials"):
                      for TutorialFile in files.dir(f"Tutorials/{TutorialRoot}"):
                          if TutorialFile.endswith(".py"):
                              try:
                                  with slicer.util.tryWithErrorDisplay(_("Failed to fetch {TutorialFile} from {repo}".format(TutorialFile=TutorialFile, repo=repo))):
                                      pyRaw = files.getRaw(f"Tutorials/{TutorialRoot}/{TutorialFile}")
  ```
  Suggestion: Pin the tutorial repository to a specific commit (or a signed release asset), verify a checksum before writing, and show the user the list of files/commit being fetched. Better: ship tutorials as extension data and drop the runtime fetch, or make the fetched scripts data-only (no import/exec).

### D3. Fetches and executes remote tutorial Python from GitHub without pinning or confirmation
single; category safety; raised by haiku; outcome after cross-examination: **not re-checked**
- **haiku** (major, high confidence, quote verified, other lines) [`TutorialMaker/TutorialMaker.py:272`](https://github.com/SoniaPujolLab/SlicerTutorialMaker/blob/cd0096a98db81a258ad1c06586624bb416962112/TutorialMaker/TutorialMaker.py#L272): TutorialMakerLogic.loadTutorialsFromRepos downloads every .py under Tutorials/ of SoniaPujolLab/SlicerTestTutorial (default branch, unpinned) into the module Testing folder. runTutorialTestCases later imports the rewritten file via importlib and runs it inside Slicer. A compromise or change in that repository gives arbitrary code execution for users who press the button. The user is only shown an info dialog.
  ```
  self.TutorialRepos = [
              "SoniaPujolLab/SlicerTestTutorial"
          ]
  ```
  Suggestion: Require explicit user confirmation that names the repo and commit, pin to a commit SHA, verify checksums, or run the downloaded code only after the user has reviewed it. Document the trust model in the README.

### D4. Module test silently installs another extension (MONAIAuto3DSeg) into the user's Slicer
single; category environment; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`TutorialMaker/TutorialMaker.py:660`](https://github.com/SoniaPujolLab/SlicerTutorialMaker/blob/cd0096a98db81a258ad1c06586624bb416962112/TutorialMaker/TutorialMaker.py#L660): TutorialMakerTest.setUp() downloads and installs the MONAIAuto3DSeg extension with no confirmation, and the test is registered both as a build-time ctest (TutorialMaker/CMakeLists.txt:92) and as a user-runnable module test (Testing menu). Consequences: (a) any user who runs the TutorialMaker self-test gets a large third-party extension installed into their Slicer without being asked; (b) the extension build/CI can fail or hang on platforms where MONAIAuto3DSeg is unavailable, because EXTENSION_DEPENDS is "NA" (CMakeLists.txt:21) and build_dependencies is empty; (c) the test also permanently changes the application font and main-window size for the session.
  ```
  slicer.util.mainWindow().resize(1920, 1080)
  
          appFont = slicer.app.font()
          appFont.setPointSize(14)
          slicer.app.setFont(appFont)
          extensionsManager = slicer.app.extensionsManagerModel()
  ```
  Suggestion: Remove the install call from setUp and skip the AI-based tutorial when MONAIAuto3DSeg is not installed (or declare it in EXTENSION_DEPENDS/build_dependencies and let the extension manager handle it). Restore the font/window size in tearDown.

### D5. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D6. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: ok (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku ok

### D7. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern


## Findings from some reviewers

### Capture unconditionally clears the user's MRML scene
minor; safety; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`TutorialMaker/TutorialMaker.py:333`](https://github.com/SoniaPujolLab/SlicerTutorialMaker/blob/cd0096a98db81a258ad1c06586624bb416962112/TutorialMaker/TutorialMaker.py#L333): Clicking "Capture Screenshots" destroys the current scene. The preparation dialog (TutorialUtils.py:429-431) and README warn about this and offer an optional "Save current scene data" checkbox, so the user is informed; but the save is opt-in (default off) and the cancel-detection heuristic at TutorialMaker.py:314-327 only asks again if the scene was modified, so an unmodified-but-loaded scene is discarded without a second prompt. Impact is limited to unsaved scene state, not files on disk.
  ```
  def _applyPreCaptureSettings(self, options):
          """Apply preparation settings: clear scene, maximize window, close console."""
          # Always clear the scene before tutorial capture
          slicer.mrmlScene.Clear()
  ```
  Suggestion: Default the "Save current scene data" option to on, or require an explicit confirmation when the scene is non-empty.

### Network fetching runs synchronously on the GUI thread
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`TutorialMaker/TutorialMaker.py:238`](https://github.com/SoniaPujolLab/SlicerTutorialMaker/blob/cd0096a98db81a258ad1c06586624bb416962112/TutorialMaker/TutorialMaker.py#L238): loadTutorialsFromRepos() performs recursive GitHub API requests (GitTools.py:39-79, one request per directory, no timeout) directly in the button handler, so Slicer freezes for minutes and the message claiming the process runs "in the background" is inaccurate. There is no timeout on requests.get, so a stalled connection blocks the UI indefinitely.
  ```
  slicer.util.infoDisplay(_("Fetching tutorials from GitHub.\n" 
          "The window may appear unresponsive but the process is running in the background.\n" 
          "This process will take some minutes.\n" 
          "Click on \"OK\" to continue."), _("Please wait"))
          self.logic.loadTutorialsFromRepos()
  ```
  Suggestion: Move the fetch to a worker thread (or use a CLI node / qt.QTimer-driven loop) with progress reporting, and pass a timeout to requests.get.

### Parameter-node API is stubbed out; state lives in os.environ instead
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`TutorialMaker/TutorialMaker.py:174`](https://github.com/SoniaPujolLab/SlicerTutorialMaker/blob/cd0096a98db81a258ad1c06586624bb416962112/TutorialMaker/TutorialMaker.py#L174): initializeParameterNode/setParameterNode/updateGUIFromParameterNode are empty, and the current tutorial is instead passed through the process-wide environment variable TUTORIAL_CURRENT_SELFTEST (TutorialMaker.py:227, 449, 512, 621; TutorialUtils.py:882, 996, 1078). This leaks state across module reloads and other code, and means the module does not follow the Slicer parameter-node convention it advertises in its own docstrings.
  ```
  def initializeParameterNode(self):
          """
          Ensure parameter node exists and observed.
          """
          return
  ```
  Suggestion: Store the selected tutorial in a parameter node (or a plain logic attribute) and pass it explicitly to the helpers instead of os.environ.

### Shipped test depends on an extension that is not declared
minor; packaging; raised by deepseek, flash-lite
- **deepseek** (minor, high confidence, quote verified) [`CMakeLists.txt:21`](https://github.com/SoniaPujolLab/SlicerTutorialMaker/blob/cd0096a98db81a258ad1c06586624bb416962112/CMakeLists.txt#L21): The catalog entry has build_dependencies [] and EXTENSION_DEPENDS is "NA", which is consistent with each other, but TutorialMakerTest.runTest runs AIBasedSegmentationIn3DSlicer.py, which needs MONAIAuto3DSeg (imported at AIBasedSegmentationIn3DSlicer.py:245 and installed at TutorialMaker.py:666). The build-time ctest registered at TutorialMaker/CMakeLists.txt:92 therefore depends on an undeclared extension and on network access.
  ```
  set(EXTENSION_DEPENDS "NA") # Specified as a list or "NA" if no dependencies
  ```
  Suggestion: Either declare MONAIAuto3DSeg in EXTENSION_DEPENDS/build_dependencies, or make the test skip gracefully when it is absent.
- **flash-lite** (minor, high confidence, quote verified) [`CMakeLists.txt:21`](https://github.com/SoniaPujolLab/SlicerTutorialMaker/blob/cd0096a98db81a258ad1c06586624bb416962112/CMakeLists.txt#L21): The extension's tests and setup install and use MONAIAuto3DSeg, but EXTENSION_DEPENDS is set to "NA". Listing MONAIAuto3DSeg in EXTENSION_DEPENDS ensures it is pulled in correctly when installed from the Extensions Index catalog.
  ```
  set(EXTENSION_DEPENDS "NA")
  ```
  Suggestion: Update EXTENSION_DEPENDS to "MONAIAuto3DSeg" in CMakeLists.txt.

### Tutorial datasets are downloaded from unverified third-party Dropbox links and extracted
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`TutorialMaker/Testing/AIBasedSegmentationIn3DSlicer.py:202`](https://github.com/SoniaPujolLab/SlicerTutorialMaker/blob/cd0096a98db81a258ad1c06586624bb416962112/TutorialMaker/Testing/AIBasedSegmentationIn3DSlicer.py#L202): The shipped tutorials pull medical-image archives from personal Dropbox share links (also VisualizationTutorial.py:61) with no checksum or size verification, then extract them with zipfile.extractall into the Slicer temporary path (AIBasedSegmentationIn3DSlicer.py:217-218, VisualizationTutorial.py:103-104). Modern Python sanitizes '..' and absolute member names, so zip-slip is largely mitigated, but the content is unauthenticated and its provenance/licence is undocumented; a changed or replaced archive silently changes what users load.
  ```
  zip_url = "https://www.dropbox.com/scl/fi/6wblo2a3gmxngbd0h4ums/SlicerData.zip?rlkey=bkp7g1pofcyd2zo7v3erihsl0&st=kxwp96l9&dl=1"
          zip_path = os.path.join(slicer.app.temporaryPath, "SlicerData.zip")
          extract_path = os.path.join(slicer.app.temporaryPath, "SlicerData")
  ```
  Suggestion: Host the datasets on SlicerTestingData/MIDAS-style infrastructure with a published SHA256, verify the hash before extraction, and document the dataset licence.
- **haiku** (minor, medium confidence, quote verified) [`TutorialMaker/Testing/AIBasedSegmentationIn3DSlicer.py:202`](https://github.com/SoniaPujolLab/SlicerTutorialMaker/blob/cd0096a98db81a258ad1c06586624bb416962112/TutorialMaker/Testing/AIBasedSegmentationIn3DSlicer.py#L202): AIBasedSegmentationIn3DSlicer.py and VisualizationTutorial.py fetch archives from Dropbox and extract them into slicer.app.temporaryPath. There is no hash check, and the zip is only checked for existence in one path. A tampered download would be extracted and loaded.
  ```
  zip_url = "https://www.dropbox.com/scl/fi/6wblo2a3gmxngbd0h4ums/SlicerData.zip?rlkey=bkp7g1pofcyd2zo7v3erihsl0&st=kxwp96l9&dl=1"
          zip_path = os.path.join(slicer.app.temporaryPath, "SlicerData.zip")
  ```
  Suggestion: Add a SHA-256 check and use a verified extraction path. Prefer SampleData or the Slicer testing data host.

### Tutorial name written into generated Python source without escaping
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`TutorialMaker/Lib/CreateTutorial.py:65`](https://github.com/SoniaPujolLab/SlicerTutorialMaker/blob/cd0096a98db81a258ad1c06586624bb416962112/TutorialMaker/Lib/CreateTutorial.py#L65): CreateTutorial interpolates the user-entered author and title into a generated Python file. Quotes or backslashes in the author field produce syntax errors in the new tutorial script, and the title is not validated as a safe identifier.
  ```
  Tutorial = utils.Tutorial("{title_text}", "{author_text}", "{formatted_date}", "{description}")
  ```
  Suggestion: Escape the values with repr() or validate them before writing.

### Tutorial output cleanup deletes files with a self-acknowledged unsafe pattern
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`TutorialMaker/Lib/TutorialUtils.py:993`](https://github.com/SoniaPujolLab/SlicerTutorialMaker/blob/cd0096a98db81a258ad1c06586624bb416962112/TutorialMaker/Lib/TutorialUtils.py#L993): clearTutorial() recursively removes everything under Outputs/Raw/<TUTORIAL_CURRENT_SELFTEST>/. The path segment comes from an environment variable that is set from the selected tutorial name (TutorialMaker.py:227, 449) and can be empty, in which case the path collapses to Outputs/Raw// and the whole Raw tree is deleted. The blast radius is the extension's own output folder, so no user documents are at risk, but the author's own comment flags it as unsafe.
  ```
  # TODO:Unsafe, there should be a better method to do this, at least add some conditions
      def clearTutorial(self):
          outputPath = get_module_basepath(
              "TutorialMaker") + f"/Outputs/Raw/{os.environ['TUTORIAL_CURRENT_SELFTEST']}/"
  ```
  Suggestion: Validate that the tutorial name is a plain identifier and that the resolved path is inside Outputs/Raw before deleting; use shutil.rmtree on a checked path.
- **haiku** (minor, high confidence, quote verified) [`TutorialMaker/Lib/TutorialUtils.py:993`](https://github.com/SoniaPujolLab/SlicerTutorialMaker/blob/cd0096a98db81a258ad1c06586624bb416962112/TutorialMaker/Lib/TutorialUtils.py#L993): clearTutorial removes every file and subdirectory under Outputs/Raw/<tutorial> without a prompt. It is called when a capture starts, so earlier screenshots and metadata for that tutorial are lost. The code itself says it is unsafe.
  ```
  # TODO:Unsafe, there should be a better method to do this, at least add some conditions
      def clearTutorial(self):
  ```
  Suggestion: Limit deletion to known file types, or move old outputs aside, and confirm with the user before deleting.

### `except e:` is not a valid exception handler and will raise NameError
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified, other lines) [`TutorialMaker/TutorialMaker.py:80`](https://github.com/SoniaPujolLab/SlicerTutorialMaker/blob/cd0096a98db81a258ad1c06586624bb416962112/TutorialMaker/TutorialMaker.py#L80): `except e:` evaluates the name `e`, which is undefined, so if the environment variable is missing the handler itself raises NameError instead of being skipped. In practice the variable is usually set, so this is latent, but it is a real bug in the Generate() path.
  ```
  try:
              currentTutorial = os.environ["TUTORIAL_CURRENT_SELFTEST"]
          except e:
              pass
  ```
  Suggestion: Use `except KeyError:` (or `os.environ.get(...)`).
- **haiku** (minor, high confidence, quote verified, other lines) [`TutorialMaker/TutorialMaker.py:80`](https://github.com/SoniaPujolLab/SlicerTutorialMaker/blob/cd0096a98db81a258ad1c06586624bb416962112/TutorialMaker/TutorialMaker.py#L80): The handler references an undefined name 'e'. Any path that reaches the except clause will raise NameError instead of continuing, which breaks the TUTORIAL_CURRENT_SELFTEST restore logic.
  ```
  try:
              currentTutorial = os.environ["TUTORIAL_CURRENT_SELFTEST"]
          except e:
              pass
  ```
  Suggestion: Change to 'except KeyError:'.

### Bundled Slicer logo and third-party tutorial data are not attributed
info; license; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`LICENSE.txt:1`](https://github.com/SoniaPujolLab/SlicerTutorialMaker/blob/cd0096a98db81a258ad1c06586624bb416962112/LICENSE.txt#L1): The MIT license covers the extension code, but TutorialMaker/Resources/Icons/3DSlicer.png (168 KB) and the datasets downloaded by the sample tutorials come from third parties whose terms are not stated in the repository. This is a documentation gap rather than a distribution blocker.
  ```
  MIT License
  
  Copyright (c) 2024 SoniaPujolLab
  ```
  Suggestion: Add a short NOTICE/third-party section listing the origin and licence of bundled images and downloaded datasets.

### Catalog pins a moving branch
info; packaging; raised by haiku; **quote not found in source**
- **haiku** (info, high confidence, quote file not found) [`TutorialMaker/../TutorialMaker.json`](https://github.com/SoniaPujolLab/SlicerTutorialMaker/blob/cd0096a98db81a258ad1c06586624bb416962112/TutorialMaker/../TutorialMaker.json): scm_revision is 'main', so the index builds whatever is on main at build time, and the reviewed source is not fixed. This is allowed but means the approved code can change without a new review.
  ```
  "scm_revision": "main",
  ```
  Suggestion: Pin to the reviewed commit SHA cd0096a98db81a258ad1c06586624bb416962112 or document the decision.

### ~10 MB of documentation media committed to the repository
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`README.md:91`](https://github.com/SoniaPujolLab/SlicerTutorialMaker/blob/cd0096a98db81a258ad1c06586624bb416962112/README.md#L91): DOCS/ contains large GIFs (e.g. DOCS/Img_es/InstalarMac.gif 21 MB, DOCS/Img_es/Anotaciones.gif 8 MB) referenced from the READMEs. This bloats every clone and the extension source archive; it does not affect the installed extension because DOCS is not installed by CMake.
  ```
  <p align="center"><img src="DOCS/README_18_02_2026/1.gif" alt="Capture Screenshots: preparation dialog"></p>
  ```
  Suggestion: Move the large GIFs to the GitHub wiki or a release asset and link them, or compress them.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
A substantial, well-documented tutorial-authoring tool (README in 3 languages, sample tutorials, CI workflows, MIT license, no telemetry, no pip installs, no PyTorch). The main problems are not malice but risky mechanics: the module test silently downloads and installs another extension (MONAIAuto3DSeg) into the user's Slicer, a developer-mode button downloads Python files from GitHub and then imports/executes them with no revision pinning or integrity check, and all outputs (screenshots, annotations, generated tutorials) are written into the installed extension directory instead of a user or temporary folder. Also `slicer.mrmlScene.Clear()` before capture destroys the user's scene (warned, with an optional save). Needs fixes before offering to users.
Not checked: Could not verify the exact source revision: the catalog entry pins scm_revision "main" (a moving branch), so the reviewed code is the snapshot provided at commit cd0096a98db81a258ad1c06586624bb416962112, not necessarily the current tip.; Did not read TutorialMaker/Lib/TutorialPainter.py (37 KB), TutorialMaker/Lib/TutorialExporter.py (51 KB) or the remaining ~840 lines of TutorialMaker/Lib/TutorialAnnotator.py; a targeted search of TutorialExporter.py for requests/urllib/socket/http/telemetry/upload/post found no matches, but the res; Did not read the remaining ~380 lines of TutorialMaker/Lib/TutorialUtils.py (lines 545-600) or the full Testing/*.py tutorials (WelcomeTutorial.py, FourMinuteTutorial.py, the rest of AIBasedSegmentationIn3DSlicer.py and VisualizationTutorial.py).; Did not inspect the binary resources (PNG/UI .ui files were listed but not opened) or the large DOCS media flagged by the text scan.; Did not verify that the extension actually builds or that CI passes; no build logs or CI results were available.; Did not verify the licence or availability of the Dropbox-hosted datasets, nor the terms of the SoniaPujolLab/SlicerTestTutorial repository used by the fetch feature.
Questions for the author: Why does the module self-test install MONAIAuto3DSeg into the user's Slicer instead of declaring it as a dependency or skipping when absent?; Can the GitHub tutorial fetch be pinned to a specific commit and checksum-verified, or replaced with tutorials shipped in the extension?; Would you consider writing Outputs/ (screenshots, annotations, generated tutorials) to a user-writable folder instead of the installed extension directory, which is replaced on every extension update?; Where do the Dropbox-hosted tutorial datasets come from and under what licence are they distributed?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
TutorialMaker is a comprehensive 3D Slicer utility extension designed to automate tutorial generation, screenshot capture, and annotation. The repository is clean, uses proper Slicer APIs (including correct usage of PyTorchUtils), and includes an MIT license. The catalog entry and CMake files are valid and structurally sound. 🟢 Recommend merge.
Not checked: Detailed inspection of all binary UI resources and large test GIFs.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I read the catalog entry, the top-level and module CMakeLists, TutorialMaker.py, GitTools.py, parts of TutorialUtils.py, CreateTutorial.py, TutorialEditor.py, Annotations.py and the Testing scripts. I found no malicious or concealed behaviour. Concerns are: tutorial sources fetched from GitHub are written into the module's Testing folder and then executed via importlib after AST-free regex rewriting; tests download data from Dropbox with no checksum; and the catalog pins "main" rather than a commit. Entry packaging looks plausible but I did not build it. Recommend fixes before wider release, not rejection.
Not checked: Did not read Lib/TutorialAnnotator.py, Lib/TutorialPainter.py, Lib/TutorialExporter.py or most of Lib/TutorialUtils.py beyond lines 1-200, 380-400, 600-730 and 990-1010.; Did not read the .ui files or confirm that every resource and python file referenced in CMakeLists exists and is installed.; Did not inspect the external SlicerTestTutorial repo, the Dropbox datasets, or any upstream build results. Did not run or build the extension.; Did not check the three bundled 'Large files' GIFs (8 MB, 21 MB, 3 MB) or the binary icons and presentations for licensing.; The catalog entry's own file (TutorialMaker.json) was not in the provided file list; the path I cited in the info finding is inferred from the catalog snippet, not read.

