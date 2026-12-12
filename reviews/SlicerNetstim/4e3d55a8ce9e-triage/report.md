# AI review: SlicerNetstim

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/netstim/SlicerNetstim.git at commit `4e3d55a8ce9eb999e991792269cec85e82b3ee4d`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-06T09:31:51Z; cost $0.09

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | concern | concern |
| environment | concern | concern | minor |
| packaging | minor | ok | concern |
| license | ok | ok | ok |
| soundness | minor | ok | concern |
| utility | ok | ok | minor |
| **overall** | needs fixes | needs fixes | needs fixes |

## What each reviewer says the extension does

- **deepseek**: SlicerNetstim is a collection of deep-brain-stimulation modules for 3D Slicer: Lead-OR (intra-operative micro-electrode/IGTLink monitoring), StereotacticPlan (trajectory planning plus Brainlab/ROSA report import), WarpDrive (manual correction of non-linear normalization fields, with Lead-DBS integration), ImportAtlas/ImportACPCAutodetect (Lead-DBS atlas and ACPC import), CurveToBundle, and two C++ CLI modules (FiducialRegistrationVariableRBF, CompositeToGridTransform). It targets DBS clinicians and researchers using Slicer together with Lead-DBS.
- **flash-lite**: SlicerNetstim is a collection of 3D Slicer modules for deep brain stimulation (DBS) surgery planning, micro-electrode recording visualization, alignment refinement, and trajectory management.
- **haiku**: SlicerNetstim is a collection of Slicer modules for deep brain stimulation work: Lead-OR for electrode trajectory visualisation, WarpDrive for manual correction of non-linear registration fields (with a Lead-DBS round trip), StereotacticPlan and ImportAtlas for importing plans and atlases, plus several CLI helpers. It is aimed at Netstim/Lead-DBS users and researchers, and is BSD-3 licensed.

## Disagreements (start here)

### D1. EXTENSION_DEPENDS is empty but the catalog declares build_dependencies (SlicerRT, MarkupsToModel)
partial; category packaging; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (minor, medium confidence, quote verified) [`CMakeLists.txt:13`](https://github.com/netstim/SlicerNetstim/blob/4e3d55a8ce9eb999e991792269cec85e82b3ee4d/CMakeLists.txt#L13): The catalog entry lists build_dependencies ["SlicerRT", "MarkupsToModel"] but the extension's CMakeLists declares no dependencies, so the two disagree. In the code I inspected I found no use of SlicerRT or MarkupsToModel (WarpDrive uses the in-extension FiducialRegistrationVariableRBF CLI and slicer.modules.antsregistrationcli; LeadOR optionally uses OpenIGTLinkIF/SlicerIGT/SlicerDMRI). Either the entry is stale or a real dependency is undeclared; both make the build configuration inconsistent with the index.
  ```
  set(EXTENSION_DEPENDS "") # Specified as a list or "NA" if no dependencies
  ```
  Suggestion: Reconcile the two: set EXTENSION_DEPENDS to the dependencies actually needed (and keep the catalog build_dependencies in sync), or drop SlicerRT/MarkupsToModel from the entry if unused.
- **haiku** (major, high confidence, quote verified) [`CMakeLists.txt:13`](https://github.com/netstim/SlicerNetstim/blob/4e3d55a8ce9eb999e991792269cec85e82b3ee4d/CMakeLists.txt#L13): The catalog entry lists build_dependencies SlicerRT and MarkupsToModel, but the top-level CMakeLists.txt sets EXTENSION_DEPENDS to an empty string, so the extension's own metadata declares no dependencies. The index and the packaged extension metadata can then disagree about what must be installed. The task asks that EXTENSION_DEPENDS match build_dependencies. Whether the code actually uses SlicerRT or MarkupsToModel was not checked.
  ```
  set(EXTENSION_DEPENDS "") # Specified as a list or "NA" if no dependencies
  ```
  Suggestion: Set EXTENSION_DEPENDS to the runtime dependencies (for example "SlicerRT MarkupsToModel" if they are needed) or justify why they are build-only and keep the two consistent.

### D2. Lead-DBS handoff overwrites the user's normalization transform files in place, with no backup
single; category safety; raised by haiku; outcome after cross-examination: **not re-checked**
- **haiku** (major, high confidence, quote partly verified) [`WarpDrive/WarpDriveLib/Helpers/LeadDBSCall.py:23`](https://github.com/netstim/SlicerNetstim/blob/4e3d55a8ce9eb999e991792269cec85e82b3ee4d/WarpDrive/WarpDriveLib/Helpers/LeadDBSCall.py#L23): applyChanges sends the forward warp path as both the input and the output of CompositeToGridTransform. Clicking Save with the harden option therefore replaces the user's Lead-DBS forward_transform and inverse_transform files. If the CLI fails midway, or the user's correction is wrong, the original normalization is lost. The overwrite is the intended feature, but nothing backs up the original or warns the user before it is replaced.
  ```
  "inputTransform1File": forwardWarpPath,
    "inputReferenceVolumeFile" : templateReferencePath,
    "outputFileName" : forwardWarpPath
  ```
  Suggestion: Write to a new file (or keep a timestamped backup of the original transform) and only replace the Lead-DBS file after the CLI reports success. Show a clear confirmation dialog before overwriting.

### D3. Runtime pip_install of fury/dipy can install a second VTK into Slicer's Python environment
partial; category environment; raised by deepseek, flash-lite; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote verified) [`CurveToBundle/CurveToBundle.py:788`](https://github.com/netstim/SlicerNetstim/blob/4e3d55a8ce9eb999e991792269cec85e82b3ee4d/CurveToBundle/CurveToBundle.py#L788): saveBundleAsTrk() installs fury and dipy into Slicer's shared Python environment on first use, without asking the user. fury declares a dependency on the PyPI `vtk` package, so pip can install a standalone VTK wheel next to Slicer's bundled VTK bindings, which is the pattern the review policy calls out (packages that bring their own VTK) and can break Slicer and other extensions for users who never open this module. dipy additionally pulls nibabel/h5py and may upgrade numpy/scipy. (Dependency metadata is from knowledge of those packages, not verified in this repository.)
  ```
  slicer.util.pip_install('fury')
                slicer.util.pip_install('dipy')
  ```
  Suggestion: Do not pip-install fury/dipy; implement the .trk writer with VTK/numpy, or ship it as a separate optional module with an explicit user-confirmed install that pins nothing Slicer bundles and never installs PyPI vtk.
- **flash-lite** (major, medium confidence, quote verified) [`CurveToBundle/CurveToBundle.py:788`](https://github.com/netstim/SlicerNetstim/blob/4e3d55a8ce9eb999e991792269cec85e82b3ee4d/CurveToBundle/CurveToBundle.py#L788): Installing Python packages at runtime via pip_install inside module logic can modify Slicer's Python environment without user confirmation or explicit opt-in.
  ```
  slicer.util.pip_install('fury')
  slicer.util.pip_install('dipy')
  ```
  Suggestion: Declare required python dependencies in the extension metadata/build dependencies or prompt the user before installing packages.

### D4. Rating of packaging
rating dispute; category packaging; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern

### D5. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern


## Findings all reviewers agree on

### Lead-DBS helper builds Python source by string concatenation from user paths and executes it (exec / second Slicer instance)
major; safety; raised by deepseek, flash-lite, haiku
- **deepseek** (major, high confidence, quote verified, other lines) [`WarpDrive/WarpDriveLib/Helpers/LeadDBSCall.py:106`](https://github.com/netstim/SlicerNetstim/blob/4e3d55a8ce9eb999e991792269cec85e82b3ee4d/WarpDrive/WarpDriveLib/Helpers/LeadDBSCall.py#L106): applyChanges() assembles a Python program in `python_commands` (lines 43-60) by concatenating `subName` (a directory name taken from the user's Lead-DBS subject path) into a single-quoted string literal and `tmpScenePath` into `r'...'` literals (lines 54, 59, 78-83). It then either exec()s that string in Slicer's own interpreter (line 106) or writes it to tmpScript.py and launches a second Slicer with --python-script (lines 93-103). A subject folder containing an apostrophe or backslash (e.g. "O'Brien") breaks the generated script: the external instance fails after the forward warp has already been written to the user's Lead-DBS normalization file, leaving forward/inverse transforms inconsistent. A crafted folder name would be executed as Python in the user's session. The code is self-generated, so this is not remote injection, but it is fragile code generation with a concrete corruption path.
  ```
  exec(python_commands)
  ```
  Suggestion: Pass values as arguments/environment or a JSON file instead of interpolating them into source; use repr()/json.dumps for any embedded literal; validate the generated script before launching and only overwrite the Lead-DBS transform files after both directions succeed.
- **flash-lite** (major, high confidence, quote verified) [`WarpDrive/WarpDriveLib/Helpers/LeadDBSCall.py:106`](https://github.com/netstim/SlicerNetstim/blob/4e3d55a8ce9eb999e991792269cec85e82b3ee4d/WarpDrive/WarpDriveLib/Helpers/LeadDBSCall.py#L106): Using exec() on dynamically constructed commands is an unsafe practice and presents potential code execution risks if the input is influenced by external or untrusted sources.
  ```
  exec(python_commands)
  ```
  Suggestion: Replace exec() with structured function calls or direct method invocation rather than evaluating arbitrary strings as code.
- **haiku** (minor, medium confidence, quote verified) [`WarpDrive/WarpDriveLib/Helpers/LeadDBSCall.py:103`](https://github.com/netstim/SlicerNetstim/blob/4e3d55a8ce9eb999e991792269cec85e82b3ee4d/WarpDrive/WarpDriveLib/Helpers/LeadDBSCall.py#L103): The non-external path builds a script string that embeds subName (from a directory name) and tmpScenePath into a string, then runs it with exec(). The external path writes the same string to tmpScript.py and launches Slicer on it. A directory name containing a quote or backslash would break the script or inject code into the running Slicer process. The input comes from the Lead-DBS JSON, so the trust boundary is local and this is not a remote vulnerability.
  ```
  subprocess.Popen(commands, env=slicer.util.startupEnvironment())
    
    else:
      exec(python_commands)
  ```
  Suggestion: Pass the paths as arguments or environment variables rather than embedding them in code strings, and avoid exec() for the in-process branch by calling the functions directly.

### Unsafe use of eval()
minor; safety; raised by deepseek, flash-lite, haiku
- **deepseek** (info, high confidence, quote verified) [`WarpDrive/WarpDriveLib/Widgets/Tables.py:125`](https://github.com/netstim/SlicerNetstim/blob/4e3d55a8ce9eb999e991792269cec85e82b3ee4d/WarpDrive/WarpDriveLib/Widgets/Tables.py#L125): eval is applied to a fixed literal list of keys ('idColumn', 'transformColumn', 'descriptionColumn'), so no user input reaches it; it is a style/robustness issue rather than an injection risk.
  ```
  self.view.setColumnHidden(eval('self.view.model().'+key), True)
  ```
  Suggestion: Use getattr(self.view.model(), key) instead of eval.
- **flash-lite** (minor, high confidence, quote verified) [`WarpDrive/WarpDriveLib/Widgets/Tables.py:125`](https://github.com/netstim/SlicerNetstim/blob/4e3d55a8ce9eb999e991792269cec85e82b3ee4d/WarpDrive/WarpDriveLib/Widgets/Tables.py#L125): Using eval() to evaluate dynamic string expressions poses security risks and can lead to arbitrary code execution if the key is untrusted.
  ```
  eval('self.view.model().'+key)
  ```
  Suggestion: Avoid eval(); use getattr() or explicit attribute access instead.
- **haiku** (minor, high confidence, quote verified) [`WarpDrive/WarpDriveLib/Widgets/Tables.py:124`](https://github.com/netstim/SlicerNetstim/blob/4e3d55a8ce9eb999e991792269cec85e82b3ee4d/WarpDrive/WarpDriveLib/Widgets/Tables.py#L124): eval is used on a string built from a fixed list of attribute names. The current inputs are constants, so this is not exploitable today, but it is an unnecessary eval that would become a risk if the keys ever came from data.
  ```
  for key in ['idColumn', 'transformColumn', 'descriptionColumn']:
          self.view.setColumnHidden(eval('self.view.model().'+key), True)
  ```
  Suggestion: Use getattr(self.view.model(), key).


## Findings from some reviewers

### Exact pin pdfplumber==0.10.3 installed at runtime without confirmation
minor; environment; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`StereotacticPlan/StereotacticPlanLib/ImportFrom/Import_From_Brainlab.py:133`](https://github.com/netstim/SlicerNetstim/blob/4e3d55a8ce9eb999e991792269cec85e82b3ee4d/StereotacticPlan/StereotacticPlanLib/ImportFrom/Import_From_Brainlab.py#L133): Constructing StereotaxyReport installs an exactly pinned pdfplumber into Slicer's shared environment. pdfplumber depends on pdfminer.six, Pillow and pypdfium2; pip may install or shadow Pillow in Slicer's environment, and the exact pin prevents future compatibility fixes. The install happens silently the first time a Brainlab PDF is imported.
  ```
  slicer.util.pip_install('pdfplumber==0.10.3')
  ```
  Suggestion: Ask the user before installing, avoid the exact pin, and prefer a dependency set that cannot shadow Slicer-bundled packages.
- **haiku** (minor, medium confidence, quote verified) [`StereotacticPlan/StereotacticPlanLib/ImportFrom/Import_From_Brainlab.py:133`](https://github.com/netstim/SlicerNetstim/blob/4e3d55a8ce9eb999e991792269cec85e82b3ee4d/StereotacticPlan/StereotacticPlanLib/ImportFrom/Import_From_Brainlab.py#L133): Feature code calls slicer.util.pip_install for pandas, pdfplumber (pinned), fury and dipy when the user uses those features. These run without a confirmation prompt, and dipy may change numpy/scipy that Slicer bundles. Nothing runs at import or startup, so the impact is limited to users who use these features.
  ```
  slicer.util.pip_install('pdfplumber==0.10.3')
  ```
  Suggestion: Ask the user for confirmation before installing, and document the packages being installed. Check whether dipy's requirements conflict with Slicer's bundled numpy/scipy.

### Module test sends HTTP commands to localhost:37497 that quit a running Open-Ephys instance
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified, other lines) [`LeadOR/LeadOR.py:681`](https://github.com/netstim/SlicerNetstim/blob/4e3d55a8ce9eb999e991792269cec85e82b3ee4d/LeadOR/LeadOR.py#L681): LeadORTest.setUp() probes 127.0.0.1:37497 and, if something listens there, PUTs status/processor commands and a quit command. LeadOR/CMakeLists.txt:33 registers this test with slicer_add_python_unittest, so running the module's tests (locally or in CI on a machine with Open-Ephys running) terminates the user's Open-Ephys session and its acquisition state. Only localhost is contacted, so no data leaves the machine.
  ```
  requests.put(url + "window", json={"command" : "quit"})
  ```
  Suggestion: Move the Open-Ephys interaction out of setUp into the already-disabled test_LeadORWithOpenEphys, or gate it behind an explicit opt-in environment variable.
- **haiku** (minor, medium confidence, quote partly verified) [`LeadOR/LeadOR.py:675`](https://github.com/netstim/SlicerNetstim/blob/4e3d55a8ce9eb999e991792269cec85e82b3ee4d/LeadOR/LeadOR.py#L675): LeadORTest.setUp connects to 127.0.0.1:37497 and, if something is listening, sends a quit command to it. It also clears the whole Slicer scene. Running the test suite on a machine running another application on that port would close it. The Open-Ephys test hardcodes the author's home-directory paths.
  ```
  result = sock.connect_ex(('127.0.0.1',37497))
        if result == 0:
          import requests
          url = "http://localhost:37497/api/"
          requests.put(url + "window", json={"command" : "quit"})
  ```
  Suggestion: Guard the Open-Ephys shutdown behind an explicit opt-in or remove it from setUp, and replace the hardcoded user paths with skip conditions or sample data.

### Silent pip_install of pandas and h5py in several modules
minor; environment; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`LeadOR/LeadORLib/util.py:47`](https://github.com/netstim/SlicerNetstim/blob/4e3d55a8ce9eb999e991792269cec85e82b3ee4d/LeadOR/LeadORLib/util.py#L47): pandas is installed on demand in LeadORLib/util.py:47 and :84, and h5py in ImportACPCAutodetect/ImportACPCAutodetect.py:96 and ImportAtlas/ImportAtlas.py:379, all inside bare `except:` blocks with no user prompt. These are small installs and pandas/h5py are commonly present, but the pattern installs into the shared environment silently and can pull numpy/scipy versions that differ from Slicer's.
  ```
  slicer.util.pip_install('pandas')
  ```
  Suggestion: Prompt the user (or use slicer.util.pip_install only after a confirmation dialog) and catch ImportError rather than bare except.

### Tests are stubs and contain hardcoded personal paths
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`LeadOR/LeadOR.py:794`](https://github.com/netstim/SlicerNetstim/blob/4e3d55a8ce9eb999e991792269cec85e82b3ee4d/LeadOR/LeadOR.py#L794): Most module tests only call delayDisplay (e.g. CurveToBundle.py:851-853, ImportACPCAutodetect.py:180-182), so slicer_add_python_unittest registers tests that assert nothing. WarpDrive.py:792-804 and LeadOR.py:792-816 embed the author's local paths and a hardcoded subject JSON, so the tests cannot exercise real behaviour on other machines.
  ```
  test_dir = "C:\\Users\\simon\\Desktop\\143UA53-test"
  ```
  Suggestion: Add at least one assertion-based test per module using generated synthetic data, and remove machine-specific paths.

### Unguarded glob()[0] can raise IndexError when locating cli-modules
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`WarpDrive/WarpDriveLib/Helpers/LeadDBSCall.py:99`](https://github.com/netstim/SlicerNetstim/blob/4e3d55a8ce9eb999e991792269cec85e82b3ee4d/WarpDrive/WarpDriveLib/Helpers/LeadDBSCall.py#L99): The external-instance path searches the whole Slicer install tree recursively and takes the first match. If the directory is missing or the layout differs, the code raises IndexError and the Save flow fails partway through, after the scene has been written to disk.
  ```
  slicerNetstimModule = glob.glob(os.path.join(slicerInstallPath,'**','SlicerNetstim','**','cli-modules'),recursive=True)[0]
  ```
  Suggestion: Check the result list is non-empty and report a clear error to the user; avoid a recursive scan of the whole install tree.

### WarpDrive globally reconfigures the Slicer UI when a Lead-DBS subject is loaded
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified, other lines) [`WarpDrive/WarpDrive.py:181`](https://github.com/netstim/SlicerNetstim/blob/4e3d55a8ce9eb999e991792269cec85e82b3ee4d/WarpDrive/WarpDrive.py#L181): initializeCustomUI() is triggered from updateGUIFromParameterNode whenever the parameter node has a non-empty 'LeadSubjects' value; it hides menu bars, toolbars and the Python console, renames the main window to 'Warp Drive' and maximizes it, and removes layout actions. These changes persist for the whole session and are not restored on exit/cleanup, which surprises users who then cannot reach the menu bar.
  ```
  slicer.util.setMenuBarsVisible(False)
  ```
  Suggestion: Restore the previous UI state in cleanup()/exit(), or scope the custom UI to a dedicated layout instead of mutating global window state.

### shutil.rmtree on a path inside the user's subject directory
minor; safety; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`WarpDrive/WarpDriveLib/Helpers/LeadDBSCall.py:59`](https://github.com/netstim/SlicerNetstim/blob/4e3d55a8ce9eb999e991792269cec85e82b3ee4d/WarpDrive/WarpDriveLib/Helpers/LeadDBSCall.py#L59): tmpScenePath is os.path.join(subjectWarpDrivePath, 'tmpScene') (line 42) and is unconditionally removed recursively both before use (lines 64-66) and from the generated script (line 59). If a user already has a folder named 'tmpScene' in that subject directory, its contents are deleted without confirmation.
  ```
  shutil.rmtree(r\''+tmpScenePath+'\') if os.path.isdir(r\''+tmpScenePath+'\') else None
  ```
  Suggestion: Use a uniquely named temporary directory (tempfile.mkdtemp) and remove only that, or ask before deleting an existing directory.

### Sample-data scenes are downloaded from GitHub releases with unstated provenance
info; license; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`LeadOR/LeadOR.py:56`](https://github.com/netstim/SlicerNetstim/blob/4e3d55a8ce9eb999e991792269cec85e82b3ee4d/LeadOR/LeadOR.py#L56): LeadOR and WarpDrive register Sample Data entries that download .mrb scenes from the project's GitHub releases (LeadOR.py:56, WarpDrive.py:52). The repository does not state the licence of the atlas/model content bundled in those scenes, so redistribution terms for that material cannot be verified from the source tree.
  ```
  uris="https://github.com/netstim/SlicerNetstim/releases/download/SampleData/Lead-OR_STN.mrb",
  ```
  Suggestion: Document the origin and licence of the content inside the sample scenes (e.g. in README or a data README).

### Several megabytes of screenshots committed to the repository
info; packaging; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`README.md:36`](https://github.com/netstim/SlicerNetstim/blob/4e3d55a8ce9eb999e991792269cec85e82b3ee4d/README.md#L36): LeadOR/Screenshots and WarpDrive/Screenshots contain ~8 MB of PNGs (Lead-OR_Scene.png 1.9 MB, WarpDrive WD_aux_*.png ~1.5 MB each). They are documentation assets, not build inputs, but they bloat every clone and the extension package.
  ```
  ![](LeadOR/Screenshots/Lead-OR_Scene.png?raw=true)
  ```
  Suggestion: Downscale the screenshots or host them outside the source tree.
- **haiku** (info, high confidence, quote quote not found) [`WarpDrive/Screenshots/WD_aux_1_edit.png:1`](https://github.com/netstim/SlicerNetstim/blob/4e3d55a8ce9eb999e991792269cec85e82b3ee4d/WarpDrive/Screenshots/WD_aux_1_edit.png#L1): Screenshots (including WarpDrive/Screenshots/WD_aux_3.png at 2 MB and LeadOR screenshots of 0.3 to 1.9 MB each) are stored in the repository. This adds clone size but does not block installation. The scan flagged WD_aux_3.png as unavailable to read, so its contents were not inspected.
  ```
  WarpDrive/Screenshots/WD_aux_1_edit.png  (1512796 bytes, binary)
  ```
  Suggestion: Consider hosting large images externally or downsizing them.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Well-structured, BSD-3-Clause extension with real documentation, sample data and published validation. Main problems are environmental and code-generation related: runtime `pip_install` of `fury`/`dipy` (fury depends on PyPI `vtk`) and an exact `pdfplumber==0.10.3` pin, plus a Lead-DBS helper that builds Python source by string concatenation from user paths and runs it via `exec`/a second Slicer instance, with `shutil.rmtree` on a user-directory path. The catalog's `build_dependencies` (SlicerRT, MarkupsToModel) do not match `EXTENSION_DEPENDS ""`. Tests are mostly stubs. No data exfiltration, telemetry or reviewer-directed text found.
Not checked: C++ CLI sources not read: CompositeToGridTransform/CompositeToGridTransform.cxx, FiducialRegistrationVariableRBF/FiducialRegistrationVariableRBF.cxx and their .xml parameter files; UI files not read: LeadOR/Resources/UI/LeadOR.ui, WarpDrive/Resources/UI/WarpDrive.ui, StereotacticPlan/Resources/UI/StereotacticPlan.ui, NetstimPreferences/Resources/UI/NetstimPreferences.ui; Large Python files only partially read: ImportAtlas/ImportAtlas.py, StereotacticPlan/StereotacticPlan.py, CurveToBundle/CurveToBundle.py, LeadOR/LeadORLib/util.py (lines 121+), LeadOR/LeadORLib/Widgets/tables.py, WarpDriveLib Effects/Tools/Widgets modules; Whether SlicerRT and MarkupsToModel are actually used anywhere in the extension (only searched for pip/network/exec patterns); Whether slicer.modules.antsregistrationcli is provided by Slicer core or by an extension (WarpDrive.py:656); Contents and licences of the downloaded sample-data .mrb scenes; The exact commit 4e3d55a8ce9eb999e991792269cec85e82b3ee4d: the catalog entry selects branch 'master', so the reviewed snapshot may not equal that commit; Build/CI results and whether the extension compiles on all platforms
Questions for the author: Are SlicerRT and MarkupsToModel still required? The catalog entry lists them as build_dependencies but CMakeLists.txt sets EXTENSION_DEPENDS to "".; Can the fury/dipy install in CurveToBundle be replaced so that no PyPI vtk is pulled into Slicer's environment?; Can LeadDBSCall.applyChanges avoid generating and exec'ing Python source from user paths (e.g. pass values as arguments or a JSON file)?; What is the licence/provenance of the atlas content inside the Lead-OR_STN.mrb and WarpDrive_STN.mrb sample scenes?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): needs fixes
The SlicerNetstim extension provides a comprehensive set of modules for deep brain stimulation surgery planning and visualization. However, it has security and environment concerns due to the use of `exec()` and `eval()`, as well as runtime package installations (`pip_install`) inside module methods without user confirmation. These issues should be addressed before offering the extension more broadly.
Not checked: Binary files and screenshots such as WarpDrive/Screenshots/WD_aux_3.png; Complete execution of C++ unit tests without a live Slicer build environment

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I read the top-level and per-module CMake files, the LICENSE, README, and the key WarpDrive/LeadOR code paths. I found no malicious or concealed behaviour and no telemetry. The main issues are: EXTENSION_DEPENDS is empty while the catalog lists build_dependencies; WarpDrive's Lead-DBS handoff overwrites the user's normalization transform files in place and runs generated code through exec/Popen; and several on-demand pip installs happen without confirmation. The branch-based scm_revision and the unverified commit are limits on this review. The rating is minor-to-major, not blocking.
Not checked: The exact source commit 4e3d55a8ce9eb999e991792269cec85e82b3ee4d was not resolved; I reviewed the repository as provided, and the catalog points at the 'master' branch.; Most module code was not read in full: LeadOR/LeadORLib/util.py beyond lines 40-90, ImportAtlas.py, CurveToBundle.py beyond the pip call, StereotacticPlan.py, NetstimPreferences.py, the WarpDrive Tools, Effects, Widgets and Helpers besides LeadDBSCall.py, and the C++ CLI sources.; The sample-data archives hosted on GitHub releases were not downloaded or inspected.; The screenshot WD_aux_3.png (2 MB) could not be read.; No build, CTest run, or Slicer launch was performed; the packaging and loading claims rest on reading CMake files only.; The license of Lead-DBS data or atlases used at runtime was not checked.
Questions for the author: Does the extension actually use SlicerRT or MarkupsToModel at runtime? If so, should EXTENSION_DEPENDS list them?; Is there a backup or confirmation before applyChanges overwrites the Lead-DBS normalization transform files?; Which exact commit was reviewed? The catalog uses scm_revision 'master', which is a moving branch.

