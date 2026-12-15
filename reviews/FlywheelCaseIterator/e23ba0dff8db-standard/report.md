# AI review: FlywheelCaseIterator

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://gitlab.com/flywheel-io/scientific-solutions/app/Slicerflywheelcaseiterator.git at commit `e23ba0dff8db72a3283e38000c4d1130442aa31f`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2026-12-15T07:36:46Z; cost $0.10

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | blocking | concern | concern |
| environment | blocking | minor | concern |
| packaging | minor | ok | minor |
| license | ok | ok | ok |
| soundness | concern | ok | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | needs fixes | needs fixes |

## What each reviewer says the extension does

- **deepseek**: FlywheelCaseIterator lets a user iterate through NIfTI cases stored on a Flywheel instance (selected via a CSV export), load them into 3D Slicer, create/edit segmentations, and upload the resulting masks back to Flywheel. It is aimed at researchers and annotators who already use Flywheel for image data management.
- **flash-lite**: FlywheelCaseIterator is a 3D Slicer extension that allows users to iterate through NIfTI images stored in Flywheel, perform segmentations, and upload modified masks back into Flywheel.
- **haiku**: FlywheelCaseIterator is a scripted 3D Slicer module that iterates over NIfTI cases listed in a CSV table downloaded from a Flywheel instance, loads images and masks, and uploads edited or new masks back to the same Flywheel container. It is for imaging researchers who segment batches of data stored on Flywheel.

## Automatic checks (no AI; no vote removes these)

- **defect**: Does something when Slicer imports the module (installs packages), `FlywheelCaseIterator/FlywheelCaseIterator.py` line 42: `slicer.util.pip_install("fw-pyqt-management")`
- **check**: Runs code built at run time (exec/eval), `FlywheelCaseIterator/FlywheelCaseIteratorLib/CsvFWTableIterator.py` line 954: `caseData = eval(self.parameterNode.GetParameter("CaseData"))`

## Disagreements (start here)

### D1. Third-party package pip-installed at module import (Slicer startup) without asking
severity dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (blocking, high confidence, quote verified) `FlywheelCaseIterator/FlywheelCaseIterator.py` line 41: This code runs at module import, i.e. when Slicer loads the extension at startup, not when the user opens the module. Every user of the extension gets a package installed into Slicer's shared Python environment with no confirmation, and the install is unpinned (the pin in Resources/required_modules.json is only applied afterwards by check_requirements, and only if that helper honours it). This is exactly the 'package installation at module import or Slicer startup' case the policy asks to have changed; it also means a compromised or renamed PyPI package would be pulled in silently.
  ```
  if not importlib.util.find_spec("fw_pyqt_management"):
      slicer.util.pip_install("fw-pyqt-management")
  
  from fw_pyqt_management.utils import check_developer_mode, check_requirements
  
  check_requirements(REQUIRED_MODULES)
  ```
  Suggestion: Move the dependency check into the widget's setup()/on_connect_api_pushed() behind an explicit user prompt (slicer.util.confirmOkCancelDisplay) or ship the code inside the extension; pin the version and verify it.
- **flash-lite** (minor, high confidence, quote verified) `FlywheelCaseIterator/FlywheelCaseIterator.py` line 41: Installing packages via `slicer.util.pip_install` at module import time runs automatically whenever Slicer loads the module, violating Slicer environment guidelines which discourage package installation at import or startup without explicit user confirmation.
  ```
  if not importlib.util.find_spec("fw_pyqt_management"):
      slicer.util.pip_install("fw-pyqt-management")
  ```
  Suggestion: Move package check and installation into setup or explicit user action rather than performing it at module import time.
- **haiku** (major, high confidence, quote verified) `FlywheelCaseIterator/FlywheelCaseIterator.py` line 41: The package is installed as soon as Slicer loads the module, with no user confirmation. This changes the shared environment for every Slicer session, including users who never open the module. The AGENTS policy asks for changes when package installation happens at import without confirmation.
  ```
  if not importlib.util.find_spec("fw_pyqt_management"):
      slicer.util.pip_install("fw-pyqt-management")
  ```
  Suggestion: Move the install into the widget setup, ask the user for confirmation first, and pin the version from required_modules.json. Alternatively, declare the dependency in a documented way.
- haiku on re-check: **rating concern**: FlywheelCaseIterator/FlywheelCaseIterator.py:41-46 runs at module load, not on widget open: `if not importlib.util.find_spec("fw_pyqt_management"):` then `slicer.util.pip_install("fw-pyqt-management")`, followed by `check_requirements(REQUIRED_MODULES)`. The install is unpinned and happens with no confirmation, so it changes Slicer's shared Python environment for every user who loads the extension, including those who never open the module. The AGENTS policy asks for changes to package installation at import or startup without user confirmation. I did not inspect check_requirements (fw_pyqt_management is not in the repo) or the contents of Resources/required_modules.json, so I cannot say whether that helper installs anything further or honours the pin. deepseek's 'blocking' is stronger than the evidence supports for a non-malicious, known package, so I rate this major, not blocking.
- flash-lite on re-check: **rating blocking**: FlywheelCaseIterator/FlywheelCaseIterator.py lines 41-42: slicer.util.pip_install is called unconditionally at module import time outside any function.
- deepseek on re-check: **rating concern**: Verified in FlywheelCaseIterator/FlywheelCaseIterator.py:41-46: `if not importlib.util.find_spec("fw_pyqt_management"):` / `slicer.util.pip_install("fw-pyqt-management")` sits at module top level, before any class definition, so it runs when Slicer imports the module at startup, not when the user opens the module. The install is unpinned; the pin lives in FlywheelCaseIterator/Resources/required_modules.json (`"version": "0.0.4", "upgrade": false`) and is only applied afterwards by `check_requirements(REQUIRED_MODULES)` (line 46), whose implementation is in the external package and could not be inspected. This is exactly the 'package installation at module import or Slicer startup' case the index policy asks to have changed, and it mutates Slicer's shared Python environment for every user of the extension without confirmation. I rate it major rather than blocking: the package is the extension's own small pure-Python dependency, there is no evidence of harm beyond the environment change, and no user data is at risk. Fix: move the install/check into the widget's setup() or an explicit user-confirmed action.

### D2. Connecting to Flywheel clears the entire MRML scene without confirmation
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified) `FlywheelCaseIterator/FlywheelCaseIteratorLib/CsvFWTableIterator.py` line 377: Pressing 'Connect Flywheel' discards the whole current scene (all loaded volumes, segmentations, tables, markups) with no prompt and no save. A user who has unsaved work in Slicer and connects to Flywheel loses it immediately.
  ```
  # Clear out any other instance's data from Slicer before proceeding.
  slicer.mrmlScene.Clear(0)
  ```
  Suggestion: Ask for confirmation (slicer.util.confirmOkCancelDisplay) or only remove nodes created by this extension.
- **haiku** (minor, high confidence, quote verified) `FlywheelCaseIterator/FlywheelCaseIteratorLib/CsvFWTableIterator.py` line 377: Pressing 'Connect Flywheel' clears the entire Slicer scene without a prompt, which can discard unsaved user data. The comment shows the intent, but the user is not warned.
  ```
  # Clear out any other instance's data from Slicer before proceeding.
              slicer.mrmlScene.Clear(0)
  ```
  Suggestion: Ask for confirmation before clearing, or only remove nodes the module created.
- haiku on re-check: **rating unknown**: FlywheelCaseIterator/FlywheelCaseIteratorLib/CsvFWTableIterator.py:377-378: `# Clear out any other instance's data from Slicer before proceeding.` / `slicer.mrmlScene.Clear(0)`. This runs in the connect handler (inside the try block that starts around line 361) with no prompt and no save step, so any unsaved volumes, segmentations, tables, or markups in the scene are discarded when the user connects. This is in-memory user work, not a file deletion, so I rate it major (a concrete data-loss path) rather than blocking. Haiku's 'minor' understates it because the loss happens without any warning.
- flash-lite on re-check: **rating minor**: FlywheelCaseIterator/FlywheelCaseIteratorLib/CsvFWTableIterator.py line 378: slicer.mrmlScene.Clear(0) is executed without user confirmation upon connecting to Flywheel.
- deepseek on re-check: **real: yes, major**: Verified in FlywheelCaseIterator/FlywheelCaseIteratorLib/CsvFWTableIterator.py:377-378: `# Clear out any other instance's data from Slicer before proceeding.` followed by `slicer.mrmlScene.Clear(0)`. This runs inside `on_connect_api_pushed` (line 356) with no confirmation dialog and no save prompt, so any volumes, segmentations, markups or tables the user had open are discarded the moment they press Connect. The comment shows the intent is to drop a previous Flywheel instance's data, but the call clears the whole scene, including data the module never created. Major: concrete loss of unsaved in-memory work in ordinary use; a confirmation prompt (or clearing only module-created nodes) is needed. Not blocking because it is in-memory scene state, not files on disk, and it follows an explicit user action.

### D3. closeCase() deletes every scalar volume and segmentation node in the scene
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified, other lines) `FlywheelCaseIterator/FlywheelCaseIteratorLib/CsvFWTableIterator.py` line 392: The finally block removes all vtkMRMLScalarVolumeNode and vtkMRMLSegmentationNode objects in the scene, not just the ones this module loaded. Any volume or segmentation the user had open from another module (or loaded manually) is destroyed without warning whenever a case is closed, including on the error path. This is data loss of user-created work, not just of module outputs.
  ```
  finally:
      # clean up any dangling volume nodes
      deque(
          map(
              slicer.mrmlScene.RemoveNode,
              slicer.util.getNodesByClass("vtkMRMLScalarVolumeNode"),
  ```
  Suggestion: Remove only the node IDs recorded in CaseData (the code already does that at lines 913-918); drop the blanket cleanup or restrict it to nodes tagged by this module.
- **haiku** (major, high confidence, quote verified) `FlywheelCaseIterator/FlywheelCaseIteratorLib/CsvFWTableIterator.py` line 924: The finally block of closeCase removes all vtkMRMLScalarVolumeNode and vtkMRMLSegmentationNode instances in the scene, not only the ones the batch loaded. Any volume or segmentation the user created or loaded manually, and has not saved, is lost when the user moves to the next case. This is data loss of user work the module did not create.
  ```
  # clean up any dangling volume nodes
              deque(
                  map(
                      slicer.mrmlScene.RemoveNode,
                      slicer.util.getNodesByClass("vtkMRMLScalarVolumeNode"),
  ```
  Suggestion: Track the node IDs the module loaded or created (from CaseData) and remove only those. Do not clear the whole class.
- haiku on re-check: **rating unknown**: FlywheelCaseIterator/FlywheelCaseIteratorLib/CsvFWTableIterator.py:923-937 (finally block of closeCase): `deque(map(slicer.mrmlScene.RemoveNode, slicer.util.getNodesByClass("vtkMRMLScalarVolumeNode"), ...))` and the same for "vtkMRMLSegmentationNode". getNodesByClass returns every node in the scene, not only those the batch loaded (the specific-ID removal at lines 913-918 is what the module created, and the finally block goes beyond it). The finally block also runs on the error path. A user's manually loaded or unsaved volume or segmentation is removed when a case closes. The module did not create those nodes, so this is more than a 'module output' cleanup. It is major, not blocking, because it removes in-memory scene nodes rather than files on disk, and the user can often recover by reloading.
- flash-lite on re-check: **rating concern**: FlywheelCaseIterator/FlywheelCaseIteratorLib/CsvFWTableIterator.py lines 923-937: closeCase() finally block removes all vtkMRMLScalarVolumeNode and vtkMRMLSegmentationNode instances in the scene.
- deepseek on re-check: **real: yes, major**: Verified in FlywheelCaseIterator/FlywheelCaseIteratorLib/CsvFWTableIterator.py:923-937: the `finally:` block of `closeCase()` runs `deque(map(slicer.mrmlScene.RemoveNode, slicer.util.getNodesByClass("vtkMRMLScalarVolumeNode")))` and the same for `vtkMRMLSegmentationNode`. These are scene-wide queries, not the IDs recorded in CaseData (which are already removed individually at lines 913-918), so every scalar volume and segmentation in the scene is destroyed, including ones the user loaded or drew manually. `closeCase()` is called from `loadCase()` (line 858-859) whenever the user advances to the next case, and the cleanup also runs on the exception path, so unsaved user work is lost silently during normal iteration. Major: real data loss of user-created work; the cleanup should be limited to nodes the module created (e.g. the IDs in CaseData). Not blocking because it affects in-memory nodes rather than files on disk.

### D4. load_success may be unbound when loading a segmentation mask
single; category soundness; raised by deepseek; outcome after cross-examination: **real, major (2 of 3)**
- **deepseek** (major, high confidence, quote verified) `FlywheelCaseIterator/FlywheelCaseIteratorLib/CsvFWTableIterator.py` line 1122: load_success is only assigned inside the else branch (lines 1148/1152). When the mask is a .seg.nrrd file, or when loadLabelVolume returns None, line 1169 `if not load_success:` raises UnboundLocalError, so loading a segmentation mask always fails and the exception propagates out of loadCase().
  ```
  if isSegmentation:
      self.logger.debug("Loading segmentation")
      ma_node = slicer.util.loadSegmentation(ma_path)
  ```
  Suggestion: Initialise load_success = ma_node is not None before the branch, or check ma_node directly.
- haiku on re-check: **rating unknown**: FlywheelCaseIterator/FlywheelCaseIteratorLib/CsvFWTableIterator.py:1122-1124: `if isSegmentation:` / `ma_node = slicer.util.loadSegmentation(ma_path)` never assigns load_success. load_success is assigned only at lines 1148 and 1152, inside the `else:` branch under `if ma_node:` (lines 1129-1154). At line 1169, `if not load_success:` therefore raises UnboundLocalError for any .seg.* mask, and for a labelmap that fails to load (ma_node falsy, so the branch is skipped). The search for load_success confirms only those three occurrences. Segmentation masks are broken, and the exception propagates out of the loader. This is a real correctness bug, and because it breaks a supported input type I rate it major for soundness. It is not a safety issue, since it causes no data loss or exposure.
- flash-lite on re-check: **rating blocking**: Did not fully trace all branches of loadCase/segmentation loading in CsvFWTableIterator.py to verify if load_success is unbound.
- deepseek on re-check: **real: yes, major**: Verified in FlywheelCaseIterator/FlywheelCaseIteratorLib/CsvFWTableIterator.py:1122-1169. `load_success` is assigned only at lines 1148 and 1152, both inside the `else:` branch and inside `if ma_node:`. When `isSegmentation` is true (line 1120: `os.path.splitext(ma_path)[0].endswith(".seg")`, which matches `foo.seg.nrrd`), or when `slicer.util.loadLabelVolume` returns None, line 1169 `if not load_success:` raises UnboundLocalError. This is reachable in normal use: the module itself writes masks as `*.seg.nrrd` (line 1550 `filename += ".seg.nrrd"`) and uploads them back to Flywheel, so a round-tripped mask hits this path. The exception propagates out of `_loadMaskNode` into `loadCase()` (line 896-898 re-raises), so the case fails to load. Major: a crash that breaks a core feature; fix by initialising `load_success = False` before the branch and setting it from the `loadSegmentation` result.

### D5. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, blocking, concern)**
Ratings: deepseek blocking, flash-lite minor, haiku concern
- haiku on re-check: **rating concern**: Environment rating. The module-import pip install (FlywheelCaseIterator.py:41-42) is confirmed (see D1), and it is unconfirmed and unpinned. The other environment items are unverified: I did not check whether check_requirements installs anything else or whether the pin is applied. Those gaps keep this at concern, not blocking. I do not find evidence of PyTorch, Qt/VTK-bundling packages, or sys.path/logging side effects in the files I read, but I did not do a full scan. Flash-lite's 'minor' understates the import-time install. Deepseek's 'blocking' overstates it without evidence of malicious or harmful packages.
- flash-lite on re-check: **rating blocking**: Environment rating follows blocking finding on D1 regarding pip_install at import.
- deepseek on re-check: **rating concern**: Environment rating based on D1: FlywheelCaseIterator/FlywheelCaseIterator.py:41-46 installs `fw-pyqt-management` via `slicer.util.pip_install` at module import (Slicer startup) with no user confirmation and no version pin at install time, changing Slicer's shared Python environment for every user of the extension. I found no other environment side effects in the files I read (no sys.path changes, no global logging/warning suppression, no PyTorch install, no bundled Qt/VTK). The finding is real and should be fixed, but it is a small pure-Python dependency of the extension itself, so I rate the criterion `concern` rather than `blocking`.

### D6. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, concern, concern)**
Ratings: deepseek concern, flash-lite ok, haiku concern
- haiku on re-check: **rating concern**: Soundness rating. The confirmed problems are the unbound load_success on segmentation masks (CsvFWTableIterator.py:1122-1169, see D4), the unconfirmed scene clear on connect (CsvFWTableIterator.py:377-378), and the broad node deletion in closeCase's finally block (CsvFWTableIterator.py:923-937). Together these are more than minor soundness points, so 'ok' (flash-lite) is not supported. 'Concern' fits. The deletion issue also has safety overtones, but I rate it as a soundness concern for this criterion because it removes in-memory nodes rather than files.
- flash-lite on re-check: **rating concern**: Soundness rating reflects major concerns on data handling/cleanup (D3).
- deepseek on re-check: **rating concern**: Soundness rating based on the verified defects: D4 (UnboundLocalError in `_loadMaskNode`, CsvFWTableIterator.py:1122-1169) breaks loading of `.seg.nrrd` masks including the module's own saved outputs; D3 (lines 923-937) destroys scene nodes the module did not create; D2 (line 378) clears the whole scene. Additional issues seen while reading: `_get_mask` calls `ma_node.SetAttribute(...)` at line 753 without checking that `_loadMaskNode` returned a node (it returns None on a missing file, lines 1113-1117), which would raise AttributeError; `getCaseData` uses `eval(self.parameterNode.GetParameter("CaseData"))` at line 954 while `closeCase` uses `ast.literal_eval` at line 910 (inconsistent, and `eval` on a parameter-node string is poor practice even though the string is module-written); `_loadMaskNode` has a mutable default `segment_names=[]` (line 1092). The module does follow ScriptedLoadableModule structure and reports errors via `slicer.util.errorDisplay` (line 390), so I rate `concern`, not `blocking`.


## Findings all reviewers agree on

### eval() on a string read back from an MRML parameter node
major; safety; raised by deepseek, flash-lite, haiku
- **deepseek** (major, high confidence, quote verified) `FlywheelCaseIterator/FlywheelCaseIteratorLib/CsvFWTableIterator.py` line 954: The value is written by setCaseData() as a Python dict repr (line 981-995) and stored in a vtkMRMLScriptedModuleNode, which is saved inside .mrb/.mrml scene files. Opening a scene file shared by a colleague and then navigating a case would execute arbitrary Python embedded in that parameter. The same file already uses the safe ast.literal_eval at line 910, so this looks like an oversight rather than a deliberate payload, but it is still an unsafe-deserialization path.
  ```
  caseData = eval(self.parameterNode.GetParameter("CaseData"))
  ```
  Suggestion: Use ast.literal_eval here as well (or store the IDs as separate parameter strings / JSON).
- **flash-lite** (major, high confidence, quote verified) `FlywheelCaseIterator/FlywheelCaseIteratorLib/CsvFWTableIterator.py` line 954: Using built-in `eval()` on data retrieved from a MRML parameter node (`CaseData`) allows arbitrary Python code execution if the parameter node state is modified or loaded from an untrusted scene file. `ast.literal_eval()` should be used instead (as correctly used elsewhere in the same file at line 910).
  ```
  caseData = eval(self.parameterNode.GetParameter("CaseData"))
  ```
  Suggestion: Replace `eval(self.parameterNode.GetParameter("CaseData"))` with `ast.literal_eval(self.parameterNode.GetParameter("CaseData"))`.
- **haiku** (major, medium confidence, quote verified) `FlywheelCaseIterator/FlywheelCaseIteratorLib/CsvFWTableIterator.py` line 954: The CaseData parameter is saved with the MRML scene. A crafted .mrb scene with a ScriptedModuleNode named FlywheelCaseIterator could place arbitrary Python in CaseData, which runs when getCaseData is called during batch navigation. closeCase on line 910 already uses ast.literal_eval, so the eval is inconsistent and unnecessary. Exploitation needs a user to open a malicious scene and run a batch. The string is normally generated by the module as a dict repr.
  ```
  caseData = eval(self.parameterNode.GetParameter("CaseData"))
  ```
  Suggestion: Replace eval with ast.literal_eval or store the IDs as separate parameters. Validate the structure before use.


## Findings from some reviewers

### API key read from CLI config and persisted in plaintext
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) `FlywheelCaseIterator/FlywheelCaseIteratorLib/CsvFWTableIterator.py` line 312: The module silently reads the Flywheel CLI credential file and, at line 352, writes the key into ~/.config/flywheel/fw_connect.json via the Config helper. This is documented in docs/installation_and_usage.md ('the API-key will be saved for future use'), so it is disclosed, but the key is stored in plaintext and the CLI file is consumed without telling the user. No key is sent anywhere except the Flywheel instance the user configured.
  ```
  user_json_path = Path.home() / ".config" / "flywheel" / "user.json"
  api_key = None
  if user_json_path.exists():
      with user_json_path.open() as f:
          user_json = json.load(f)
          api_key = user_json.get("key")
  ```
  Suggestion: Tell the user in the UI that the key is read from the CLI config and stored in fw_connect.json, and restrict file permissions on the written config.
- **haiku** (minor, medium confidence, quote partly verified) `FlywheelCaseIterator/FlywheelCaseIteratorLib/CsvFWTableIterator.py` line 336: The Flywheel API key is saved to ~/.config/flywheel/fw_connect.json for future sessions. The docs state this, so it is disclosed. The key is still stored unencrypted and can be read by any process running as the user.
  ```
  api_key = self.config.get("api_key")
   ...
              self.config["api_key"] = api_key
  ```
  Suggestion: Document the storage location and file permissions, or use the OS keyring.

### Bare except blocks and unbound-variable risk in mask loading
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified, other lines) `FlywheelCaseIterator/FlywheelCaseIterator.py` line 306: Bare except hides real errors, including KeyboardInterrupt. In CsvFWTableIterator.py, _loadMaskNode (lines 1148-1169) returns or references load_success even when the labelmap branch did not set it, so a failed load can raise UnboundLocalError.
  ```
  try:
              self._loadCase()
          except:
              self.nextCase()
  ```
  Suggestion: Catch Exception explicitly, log the traceback, and initialize load_success before use.

### Deprecated `imp` module used for reload
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) `FlywheelCaseIterator/FlywheelCaseIteratorLib/IteratorFactory.py` line 86: imp was removed in Python 3.12, so on newer Slicer builds the module's Reload button will raise ImportError. It is only triggered by onReload, so impact is limited to reloading.
  ```
  import imp
  
  f, filename, description = imp.find_module(packageName)
  package = imp.load_module(packageName, f, filename, description)
  ```
  Suggestion: Use importlib.reload on the submodules.

### Documentation is stale relative to the code
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) `docs/installation_and_usage.md` line 53: The install guide still points users at a personal Google Drive folder for extension packages and README.md (lines 133-138) describes a fw_case_management folder that no longer exists (the code now depends on the pip package fw_pyqt_management). Users following the docs will look for files that are not there.
  ```
  1. Download the latest version of the extension package from the
  [Releases](https://drive.google.com/drive/folders/13MZ5DUShqhP9nc0hGGihKcKEBLiOBqTk?usp=sharing)
  page. Choose the one that matches your operating system and architecture:
  
      - `31734-linux-amd64-FlywheelCaseIterator-gitbe568e4-2023-05-01.tar.gz`
  ```
  Suggestion: Update the docs to the Extension Manager workflow and the current module layout.

### Network downloads and uploads run synchronously on the GUI thread
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified, other lines) `FlywheelCaseIterator/FlywheelCaseIteratorLib/CsvFWTableIterator.py` line 358: loadCase() downloads NIfTI files from Flywheel and save_mask_to_container() uploads them (line 1484) while only a wait cursor is shown; the GUI is frozen for the duration of each transfer and there is no progress reporting or cancellation. For large images this makes Slicer look hung.
  ```
  try:
      qt.QApplication.setOverrideCursor(qt.Qt.WaitCursor)
      if self.currentIdx is not None:
          self.closeCase()
  ```
  Suggestion: Run the transfers in a CLI module or a worker thread with progress, or at least call slicer.app.processEvents() between cases.

### Registered unittest script contains no tests
minor; packaging; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) `FlywheelCaseIterator/CMakeLists.txt` line 32: FlywheelCaseIterator.py defines no unittest.TestCase subclass, so the registered ctest does nothing and gives a false impression of test coverage; Testing/Python/CMakeLists.txt has its test line commented out.
  ```
  slicer_add_python_unittest(SCRIPT ${MODULE_NAME}.py)
  ```
  Suggestion: Add a real test class or remove the registration.

### Undeclared runtime dependency on the flywheel SDK
minor; packaging; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) `FlywheelCaseIterator/FlywheelCaseIteratorLib/CsvFWTableIterator.py` line 34: The module imports the flywheel SDK at import time, but nothing in CMakeLists.txt, the catalog entry or required_modules.json declares or installs it. If the SDK is not already present in Slicer's Python environment, the module fails to load with ModuleNotFoundError.
  ```
  import flywheel
  ```
  Suggestion: Declare the dependency (e.g. in required_modules.json with a pinned version) and install it on demand with user confirmation, or document it as a prerequisite.
- **haiku** (minor, medium confidence, quote verified) `FlywheelCaseIterator.s4ext` line 10: The revision is the moving branch 'main', so the built code can change without a catalog update. The module also imports flywheel (CsvFWTableIterator.py line 34) with no declared requirement. It works only if fw-pyqt-management pulls it in.
  ```
  scmrevision main
  ```
  Suggestion: Pin scm_revision to a reviewed commit and declare the flywheel-sdk requirement explicitly.

### No automated tests; stale module structure in README
info; utility; raised by haiku
- **haiku** (info, high confidence, quote verified) `FlywheelCaseIterator/Testing/Python/CMakeLists.txt` line 2: The unit test registration is commented out, so there is no test coverage. The README (lines 133-138) lists a fw_case_management package that is not in the repo.
  ```
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Add tests for the CSV parsing and the save/no-save logic, and update the README structure.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
A legitimate Flywheel-adapted fork of SlicerCaseIterator with BSD-3 licensing and a complete CMake install list, but with two blocking problems: it pip-installs a third-party package at module import (i.e. at Slicer startup, for every user, without asking), and it calls eval() on a value read back from an MRML parameter node that is persisted in scene files. It also silently deletes all scalar-volume and segmentation nodes when a case closes, and clears the whole scene on "Connect Flywheel". Both automatic-check hits look careless rather than concealed. Ordinary bugs (unbound load_success, deprecated imp, GUI-thread downloads) and stale docs remain.
Not checked: The fw-pyqt-management package (installed via pip at import) was not inspected: its contents, license and check_requirements() behaviour are unknown, so I could not verify what it installs or whether it pins/downgrades Slicer-bundled packages.; The flywheel SDK and its transitive dependencies were not inspected.; The exact source revision e23ba0dff8db72a3283e38000c4d1130442aa31f could not be resolved from this environment; the catalog entry uses scm_revision 'main', so the reviewed code is the snapshot provided, not a verified commit.; No build or runtime test was performed; findings about load_success and imp are from reading the code.
Questions for the author: Why is fw-pyqt-management installed at module import rather than on demand with user confirmation, and what does check_requirements() do to Slicer's bundled packages?; Is the eval() at CsvFWTableIterator.py:954 intentional, given ast.literal_eval is already used at line 910?; Should closeCase() really remove every scalar volume and segmentation node in the scene, and should 'Connect Flywheel' clear the whole scene without a prompt?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): needs fixes
FlywheelCaseIterator is a well-structured 3D Slicer extension designed for iterating through case data and segmentations connected to a Flywheel instance. The extension provides thorough documentation, clean UI integration, and adheres well to Slicer scripted module conventions. However, it contains two notable issues:
1. It executes `slicer.util.pip_install("fw-pyqt-management")` at module import time in `FlywheelCaseIterator.py`, which modifies the Python environment upon loading Slicer without user confirmation.
2. It uses built-in `eval()` on parameter node data (`CaseData`) in `CsvFWTableIterator.py`, creating a code execution risk if loaded scene data is untrusted. Replacing this with `ast.literal_eval()` will resolve the issue.
With these fixes, the extension will be fully ready for adoption.
Not checked: Runtime execution against a live Flywheel server instance (requires API key and server access)

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I found no evidence of malicious or concealed behavior. Data leaves the machine only to the user's own Flywheel instance with the user's API key, which is the advertised function. The main problems are: (1) a pip install of fw-pyqt-management at module import, without confirmation; (2) eval() on a scene-stored parameter string; (3) closeCase deletes every scalar volume and segmentation node in the scene, not just the module's own, which can destroy the user's unsaved work; (4) scene clear on connect. There are no tests, and the license is a 3-clause BSD file present in the repo. The catalog entry is structurally fine, and CMake installs every imported Python file. Overall this needs fixes before it is offered to users. I did not run anything.
Not checked: Source at scm_url and commit e23ba0dff8db72a3283e38000c4d1130442aa31f was not fetched. The review uses the file contents provided, so the scm_revision 'main' could not be resolved.; fw_pyqt_management 0.0.4 was not inspected, so I could not check what check_requirements installs, pins or downgrades, or what it pulls in from PyPI.; The Flywheel SDK and the file-cache path logic in fw_container_items were not inspected.; The Slicer Developer Toolbox dependency was not inspected.; No tests or CI results were available. I did not run any code.
Questions for the author: Why is fw-pyqt-management installed at import time instead of after user confirmation, and what versions of other packages does it install?; Why does closeCase remove all scalar volume and segmentation nodes in the scene instead of only the batch's nodes?; Can the CaseData parameter be replaced by a structured parameter so that eval is not needed?

