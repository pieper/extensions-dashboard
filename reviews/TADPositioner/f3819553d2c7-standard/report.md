# AI review: TADPositioner

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/AlanCLins/SlicerTADPositioner.git at commit `f3819553d2c75f62b562d771f1d5f41482a1145d`
- Context: pull request 2464 to the Extensions Index
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2027-01-01T03:42:06Z; cost $0.04

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | minor | ok | ok |
| packaging | ok | ok | ok |
| license | ok | ok | ok |
| soundness | minor | ok | minor |
| utility | ok | ok | ok |
| **overall** | minor issues | no concerns | minor issues |

## What each reviewer says the extension does

- **deepseek**: TAD Positioner is a scripted Slicer module for orthodontic planning: it lets the clinician place, move and rotate mini-implants (TADs) and other STL/PLY/OBJ models over a CT scan with 3D and slice-view handles, measure distances, show a 0.75 mm safety margin, generate a parametric mini-implant mesh, and save/resume a planning folder without the CT.
- **flash-lite**: TADPositioner is a 3D Slicer scripted module for orthodontists to position mini-implants (TADs, temporary anchorage devices) and other 3D models (STL, PLY, OBJ) on CT scans, featuring 3D handles, slice view manipulation, safety margins, measurements, and planning save/resume capabilities.
- **haiku**: TAD Positioner is a 3D Slicer module that loads STL, PLY and OBJ models onto a CT scan, moves and rotates them with handles in the 3D and slice views, and can generate a mini-implant from user dimensions. It saves and reloads planning files without the CT scan, for orthodontic clinicians and planning users.

## Findings from some reviewers

### Bundled self-test clears the current MRML scene and deletes temp folders
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`TADPositioner/TADPositioner.py:3387`](https://github.com/AlanCLins/SlicerTADPositioner/blob/f3819553d2c75f62b562d771f1d5f41482a1145d/TADPositioner/TADPositioner.py#L3387): setUp() calls slicer.mrmlScene.Clear() with no prompt, and helper newFolder()/testPlanningRoundTrip call shutil.rmtree(folder, ignore_errors=True). A user in Developer mode who clicks 'Reload and Test' with a patient case open loses all in-memory nodes (unsaved work) and any nodes whose storage nodes point into the removed test folders. The removed folders are under slicer.app.temporaryPath, so ordinary user data is not at risk, but the scene clear is a real data-loss path for that developer action.
  ```
  def setUp(self):
          slicer.mrmlScene.Clear()
          self.setMouseMode("ViewTransform")
  ```
  Suggestion: Use slicer.mrmlScene.Clear(0) after warning, or run the tests in a separate scene.

### Catalog scm_revision is the moving branch `main`, not the reviewed commit
minor; packaging; raised by haiku; **quote not found in source**
- **haiku** (minor, medium confidence, quote file not found) [`TADPositioner.json`](https://github.com/AlanCLins/SlicerTADPositioner/blob/f3819553d2c75f62b562d771f1d5f41482a1145d/TADPositioner.json): The PR is described as pinned to commit f3819553d2c75f62b562d771f1d5f41482a1145d, but the entry tracks `main`. Later commits to the branch would reach users without review. Branch references are supported by policy, so this is not a blocker, but it should be confirmed.
  ```
  "scm_revision": "main",
  ```
  Suggestion: Pin scm_revision to the reviewed commit SHA, or confirm that the maintainer intends to track main.

### Module alters display properties of models it did not create
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`TADPositioner/TADPositioner.py:1147`](https://github.com/AlanCLins/SlicerTADPositioner/blob/f3819553d2c75f62b562d771f1d5f41482a1145d/TADPositioner/TADPositioner.py#L1147): syncWithScene() registers every visible vtkMRMLModelNode in the scene, and _register()/setLocked() call _hideInSlices()/_showContour(), which set Visibility2D and the slice-intersection thickness on the existing display node (states backed up in originalVisibility2D/originalContour). A model loaded by another module or by Add Data therefore changes appearance as soon as the TAD Positioner panel is opened, and duplicated models are given a new palette colour (duplicate(), lines 1287-1288). It is reversible but undocumented in the README except for the contour statement.
  ```
  if modelNode.GetDisplayNode() is None:
              modelNode.CreateDefaultDisplayNodes()
          if showContour:  # o Slicer carrega modelos sem o contorno nos cortes
              modelNode.GetDisplayNode().SetVisibility2D(True)
          self.objects.append(sceneObject)
  ```
  Suggestion: Only touch display nodes of models the user selected in this module, or state the change in the help text.

### Module installs a process-wide translator and temporarily removes Slicer's Ctrl+Z shortcuts
minor; environment; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`TADPositioner/TADPositioner.py:2637`](https://github.com/AlanCLins/SlicerTADPositioner/blob/f3819553d2c75f62b562d771f1d5f41482a1145d/TADPositioner/TADPositioner.py#L2637): setup() calls installTranslation(), which does qt.QCoreApplication.installTranslator(translator) for the whole Slicer process; the translator is only removed on a later language change, not on cleanup(). _takeShortcuts() additionally iterates over every QAction of the main window and clears shortcuts equal to Ctrl+Z / Ctrl+Shift+Z / Ctrl+Y while the module is open. The translator context is limited to 'TADPositioner' and the shortcuts are restored in exit()/cleanup(), so impact is small, but both are global process side effects.
  ```
  taken = [shortcut.key.toString() for shortcut in self.shortcuts]
          for action in slicer.util.mainWindow().findChildren(qt.QAction):
              if action.shortcut.toString() in taken:
                  self.slicerShortcuts.append((action, action.shortcut.toString()))
                  action.setShortcut(qt.QKeySequence())
  ```
  Suggestion: Remove the installed translator in cleanup(); consider only intercepting the undo shortcut while a widget of this module has focus.

### Planning save overwrites existing files in the chosen folder after one confirmation
minor; safety; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`TADPositioner/TADPositioner.py:1486`](https://github.com/AlanCLins/SlicerTADPositioner/blob/f3819553d2c75f62b562d771f1d5f41482a1145d/TADPositioner/TADPositioner.py#L1486): savePlanning() writes <name>.stl, <name> (position).h5 and planning.mrml into the folder, creating it if needed (os.makedirs(folder, exist_ok=True), line 1486). If the folder already holds files with those names, _onSavePlanning shows a single yes/no prompt ('replacing files with the same name?', lines 3296-3303) and then overwrites them. The user does choose the folder and does confirm, so this is consent-based, but a repeated save of two different objects that happen to share a name would silently replace an earlier object's .stl inside the planning folder instead of reporting a collision.
  ```
  os.makedirs(folder, exist_ok=True)
          scene = slicer.vtkMRMLScene()
          scene.SetRootDirectory(folder)
  ```
  Suggestion: Warn per colliding file, or refuse to overwrite .stl/.h5 files that were not written by this module.

### Global translator install at module level
info; soundness; raised by haiku
- **haiku** (info, medium confidence, quote verified, other lines) [`TADPositioner/TADPositioner.py:129`](https://github.com/AlanCLins/SlicerTADPositioner/blob/f3819553d2c75f62b562d771f1d5f41482a1145d/TADPositioner/TADPositioner.py#L129): Installing a QTranslator application-wide affects other Slicer strings only if the .qm file contains matching contexts. The module uses the context TADPositioner, so the effect is scoped. This is an ordinary pattern and is noted for awareness only.
  ```
  qt.QCoreApplication.installTranslator(translator)
              _translator = translator
  ```
  Suggestion: No change needed; optionally confirm that the translation context name is unique.

### No network, telemetry, download or code-execution paths found
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`TADPositioner/TADPositioner.py:1466`](https://github.com/AlanCLins/SlicerTADPositioner/blob/f3819553d2c75f62b562d771f1d5f41482a1145d/TADPositioner/TADPositioner.py#L1466): Regex searches of TADPositioner.py for http/urllib/requests/socket/subprocess/pip_install/urlopen/torch/eval/exec/__import__/base64/pickle/ctypes returned only local imports (os, re, shutil) and getattr(slicer, "dicomDatabase"). The DICOM database is used only to resolve a local file path of the opened volume (line 1466-1469) to suggest a save folder, so no image or identifier leaves the computer. Nothing is deliberately concealed; behaviour matches the documentation.
  ```
  uids = (volume.GetAttribute("DICOM.instanceUIDs") or "").split()
              database = getattr(slicer, "dicomDatabase", None)
              if uids and database is not None:
                  path = database.fileForInstance(uids[0])
  ```

### Screenshots/1.png (1.8 MB) is committed; catalog revision is a moving branch
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`CMakeLists.txt:10`](https://github.com/AlanCLins/SlicerTADPositioner/blob/f3819553d2c75f62b562d771f1d5f41482a1145d/CMakeLists.txt#L10): Screenshots/1.png is 1.8 MB and is served from the repository through EXTENSION_SCREENSHOTURLS; this is acceptable but larger than needed. The catalog entry uses scm_revision "main" while the PR text names commit f3819553d2c75f62b562d771f1d5f41482a1145d; branch references are supported, but the exact build content will move with the branch.
  ```
  set(EXTENSION_SCREENSHOTURLS "https://raw.githubusercontent.com/AlanCLins/SlicerTADPositioner/main/Screenshots/1.png")
  set(EXTENSION_DEPENDS "NA")
  ```
  Suggestion: Optionally compress the screenshot and pin a tag or commit as scm_revision.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): minor issues
Source is a single 4.7k-line scripted module with no network access, no downloads, no subprocess/pip, no eval/pickle, and no telemetry; it reads user-selected model files and writes only into a folder chosen in a save dialog, with confirmation before overwriting a non-empty folder. MIT license, CMake installs the .py and the .qm resource, and catalog dependency fields match (`EXTENSION_DEPENDS "NA"`, empty `build_dependencies`). Remaining issues are minor: the bundled self-test clears the current MRML scene, the module installs a process-wide QTranslator and temporarily steals Ctrl+Z, and it changes display properties of models it did not create. 🟢 Recommend merge — no blocking findings.
Not checked: Could not verify that commit f3819553d2c75f62b562d771f1d5f41482a1145d exists in the source repository or that the reviewed files equal that commit (files were supplied as a snapshot; no network/git access).; No CI/build logs were available: the extension was not built, and neither the Qt .qm resource nor runtime behaviour in 3D Slicer 5.12.3 could be executed.; The bundled TADPositionerTest suite (lines ~3384-4755) was inspected only partially; I did not read every test, and no test results are available.; The binary Resources/Translations/TADPositioner_pt_BR.qm (18 KB) could not be inspected; its .ts source looks consistent with the Python strings.; Third-party licensing of the Slicer icons/presets reused at runtime (Paths/Volume Rendering presets) was not verified beyond Slicer's own BSD-style license.; Clinical validity of the generated mini-implant geometry (GENERATOR_VOXEL/GENERATOR_TRIANGLES, thread profile) was not assessed.
Questions for the author: Should the self-test call slicer.mrmlScene.Clear() without warning when a user has an open case in Developer mode?; Could the QTranslator installed on QCoreApplication be removed in cleanup() so it does not stay installed after the module is left?; Is the change of Visibility2D/colour on models that were in the scene before the module opened intended, and is that documented for users?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
TADPositioner is a well-implemented and fully packaged 3D Slicer extension for orthodontics that facilitates planning mini-implants (TADs) and 3D surface models on CT scans. The source code adheres to Slicer's ScriptedLoadableModule standards, correctly uses VTK observation mixins, includes thorough internationalization (English and Portuguese), provides an MIT license, and contains no security or environment concerns. All admission requirements are fully met.
Not checked: Complete manual clinical validation of the generated TAD 3D models against commercial titanium mini-implants (the documentation explicitly states they are estimated shapes, not commercial products, and intended as a planning support tool).

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
I found no safety, environment, or packaging blockers in what I inspected. The module makes no network calls, runs no subprocesses, and has no eval, exec, pickle, or pip installs. Files are read only from user-chosen paths. Saving writes only to a user-chosen folder, and overwrites require a confirmation dialog. Remove deletes scene nodes, not source files. CMake installs the module's .py, icon, and .qm files, and the license is MIT. The catalog points at the branch `main` rather than a pinned commit, and I read only part of the 4,755-line module file, so the review is incomplete in places.
Not checked: Only about 400 of the 4,755 lines of TADPositioner/TADPositioner.py were read directly. The rest was covered by targeted searches, so the reading is partial.; Several combined regex searches returned 'No matches' even though the pattern should have matched imports, so those results were not fully trusted. Single-term searches were used instead.; The upstream source at scm_url was not fetched. The commit f3819553... was not resolved, and the current state of `main` was not compared against it.; The .qm and .ts translation files were not inspected beyond their presence in the file listing.; Utilities/update_translations.py was only read from the file contents provided and was not run.; The CT-in-3D feature's effect on the shared Volume Rendering preset state was not traced.; The full ExtensionsIndex JSON entry schema validation and CI results were not available to this review.
Questions for the author: Should scm_revision be pinned to f3819553d2c75f62b562d771f1d5f41482a1145d rather than tracking main?; Does the module's CT-in-3D feature change the global Volume Rendering preset or the user's display settings when it is enabled?

