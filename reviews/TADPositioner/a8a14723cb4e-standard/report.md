# AI review: TADPositioner

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/AlanCLins/SlicerTADPositioner.git at commit `a8a14723cb4ea639bb3a1959faf70ba7829e2d7d`
- Context: pull request 2464 to the Extensions Index
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2026-12-13T20:24:42Z; cost $0.06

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

- **deepseek**: TAD Positioner is a 3D Slicer scripted module for orthodontic planning: it loads STL/PLY/OBJ models (or generates a parametric mini-implant) and lets the clinician move, rotate, measure and save their positions over a CT scan, with handles in the 3D and slice views. It targets orthodontists and surgeons planning temporary anchorage devices.
- **flash-lite**: TADPositioner is a 3D Slicer scripted loadable module for positioning orthodontic temporary anchorage devices (TADs) and 3D models on CT scans with interactive 3D and slice views.
- **haiku**: TAD Positioner is a 3D Slicer scripted module that loads STL, PLY and OBJ models onto CT scans, lets the user position and rotate them (including generated mini-implants) in the 3D and slice views, measures distances, and saves or resumes a planning folder without the CT. It is aimed at orthodontic and oral surgery planning by clinicians and researchers.

## Findings from some reviewers

### Long mesh generation blocks the GUI thread
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified, other lines) [`TADPositioner/TADPositioner.py:3051`](https://github.com/AlanCLins/SlicerTADPositioner/blob/a8a14723cb4ea639bb3a1959faf70ba7829e2d7d/TADPositioner/TADPositioner.py#L3051): The README states generation takes 15 seconds to 1 minute (README.md:43). makeMiniImplant() builds a dense numpy field and runs FlyingEdges/smoothing/decimation synchronously on the main thread; only a wait cursor and a status message are shown, so Slicer is unresponsive for that period and the user cannot cancel. The same applies to resizeMiniImplant (lines 3050-3060).
  ```
          slicer.util.showStatusMessage(_("Generating the mini-implant..."))
          slicer.app.setOverrideCursor(qt.Qt.WaitCursor)
          slicer.app.processEvents()
          try:
              sceneObject = self.logic.createMiniImplant(length, transmucosal, diameter, voxel=voxel)
  ```
  Suggestion: Run the generation in a worker thread (or slicer.util.runInBackground / a CLI) with a progress dialog and a cancel button, then update the scene on the main thread.

### Planning save silently overwrites same-named .stl/.h5 files in the chosen folder
minor; soundness; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`TADPositioner/TADPositioner.py:1473`](https://github.com/AlanCLins/SlicerTADPositioner/blob/a8a14723cb4ea639bb3a1959faf70ba7829e2d7d/TADPositioner/TADPositioner.py#L1473): The file names come from object names, deduplicated only within one save. If the user saves a second planning into a folder that already holds a planning, files with the same names are overwritten without a warning. This affects only files the module itself writes, in a folder the user chose, so it is a usability issue and not a safety block.
  ```
  modelStorage.SetFileName(os.path.join(folder, fileBase + ".stl"))
              if not modelStorage.WriteData(model):
  ```
  Suggestion: Check for existing files before writing, or ask for confirmation, or write into a fresh subfolder.

### QTranslator installed application-wide at module construction
minor; environment; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`TADPositioner/TADPositioner.py:155`](https://github.com/AlanCLins/SlicerTADPositioner/blob/a8a14723cb4ea639bb3a1959faf70ba7829e2d7d/TADPositioner/TADPositioner.py#L155): installTranslation() calls qt.QCoreApplication.installTranslator() (lines 116-133) from the module constructor, which runs when Slicer registers modules at startup. This changes translation state for the whole application, not only for this module's panel, for every user who never opens the module. The bundled .qm only contains the "TADPositioner" context, so the practical impact is small, but it is still a global side effect at load time rather than something done in the widget's setup/enter.
  ```
      def __init__(self, parent):
          ScriptedLoadableModule.__init__(self, parent)
          installTranslation()
          self.parent.title = _("TAD Positioner")
  ```
  Suggestion: Install the translator from TADPositionerWidget.setup()/enter() and remove it in exit()/cleanup(), instead of from the module constructor.

### Slicer's Edit-menu undo/redo shortcuts are disabled while the module is open
minor; environment; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`TADPositioner/TADPositioner.py:2559`](https://github.com/AlanCLins/SlicerTADPositioner/blob/a8a14723cb4ea639bb3a1959faf70ba7829e2d7d/TADPositioner/TADPositioner.py#L2559): On enter() the widget walks the main window's QActions and clears the Ctrl+Z / Ctrl+Shift+Z / Ctrl+Y shortcuts of Slicer itself, so the application-wide undo/redo (scene undo, markups undo) stops responding while this module is open. They are restored in _releaseShortcuts() on exit() and cleanup(), so the effect is scoped, but it is a monkey-patch of Slicer's UI that other modules do not expect.
  ```
          taken = [shortcut.key.toString() for shortcut in self.shortcuts]
          for action in slicer.util.mainWindow().findChildren(qt.QAction):
              if action.shortcut.toString() in taken:
                  self.slicerShortcuts.append((action, action.shortcut.toString()))
                  action.setShortcut(qt.QKeySequence())
  ```
  Suggestion: Prefer a shortcut context that only fires when the module panel has focus (e.g. Qt.WidgetWithChildrenShortcut on the module widget) instead of clearing Slicer's own QAction shortcuts.

### Copyright year in LICENSE.txt is in the future
info; license; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`LICENSE.txt:3`](https://github.com/AlanCLins/SlicerTADPositioner/blob/a8a14723cb4ea639bb3a1959faf70ba7829e2d7d/LICENSE.txt#L3): The MIT text is otherwise standard and permits distribution; the 2026 year is presumably a typo. It does not affect the permission granted, but a wrong year in a copyright notice is worth correcting.
  ```
  Copyright (c) 2026 Alan Camara Lins
  ```
  Suggestion: Set the copyright year to the year of first publication.

### Tests delete folders under the Slicer temporary path
info; soundness; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`TADPositioner/TADPositioner.py:3877`](https://github.com/AlanCLins/SlicerTADPositioner/blob/a8a14723cb4ea639bb3a1959faf70ba7829e2d7d/TADPositioner/TADPositioner.py#L3877): The module test removes and recreates fixed-name folders ("exame_teste", "Planejamento teste") inside slicer.app.temporaryPath. These are folders the test itself creates, so no user data is at risk, but a fixed name in a shared temporary directory could collide with another process' folder of the same name.
  ```
          examFolder = os.path.join(slicer.app.temporaryPath, "exame_teste")
          shutil.rmtree(examFolder, ignore_errors=True)
          os.makedirs(examFolder)
  ```
  Suggestion: Use tempfile.mkdtemp() for the test folders instead of fixed names.

### Very large single module file
info; soundness; raised by haiku
- **haiku** (info, high confidence, quote no quote) [`TADPositioner/TADPositioner.py:1`](https://github.com/AlanCLins/SlicerTADPositioner/blob/a8a14723cb4ea639bb3a1959faf70ba7829e2d7d/TADPositioner/TADPositioner.py#L1): The module is about 207 KB and 4,556 lines in one file, which makes review and maintenance harder. It is not a functional defect.
  Suggestion: Consider splitting geometry, UI, and tests into separate modules over time.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): minor issues
No network access, no package installation, no eval/exec/pickle, no downloads; all imports are Slicer-bundled (numpy, vtk, qt, ctk, slicer). Files are written only to a user-chosen planning folder, with confirmation before overwriting a non-empty folder. MIT license, CMake installs the module script and both resources, EXTENSION_DEPENDS "NA" matches an empty build_dependencies. Minor points: a QTranslator is installed application-wide at module construction, Slicer's Edit-menu Ctrl+Z shortcuts are temporarily taken over while the module is open, and the 15 s–1 min mesh generation runs on the GUI thread. Documentation, tests and a clinical disclaimer are present.
Not checked: Only about 1500 of the 4556 lines of TADPositioner/TADPositioner.py were read (lines 1-200, 240-540, 534-860, 907-1380, 1380-1520, 1930-2000, 2490-2680, 3020-3145, 3150-3300, 3800-4000); the mouse-interaction, overlay and remaining test code were not read line by line.; The binary resources (TADPositioner.png, Screenshots/1.png, TADPositioner_pt_BR.qm) and the .ts file were not inspected.; No network access: the existence of commit a8a14723cb4ea639bb3a1959faf70ba7829e2d7d, of the branch "main", and of the EXTENSION_ICONURL/EXTENSION_SCREENSHOTURLS URLs could not be verified.; The extension was not built or loaded in Slicer, so CMake install correctness and runtime behaviour are assessed from the files only.
Questions for the author: Could the translation be installed from the widget's setup/enter instead of the module constructor, so it does not affect the whole application at startup?; Could the mini-implant generation run in a background thread with a progress/cancel dialog, since it can take up to a minute?; Is the 2026 copyright year in LICENSE.txt intentional?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
TADPositioner is a well-structured and documented 3D Slicer extension for orthodontics. It adheres to Slicer conventions, includes comprehensive tests, uses a permissive MIT license, and presents no safety, environment, or packaging concerns. Recommend merge.
Not checked: Dynamic execution of module under full Slicer GUI lifecycle outside test suite

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
I found no malicious, networked, or environment-altering behavior in the parts I read. The module only uses bundled libraries (ctk, numpy, qt, vtk, slicer), installs no packages, and makes no network calls. File writes go to a folder the user picks or to a suggested subfolder that the user confirms. The main gaps are that savePlanning overwrites same-named files in the chosen folder without asking, and that I read only about 15% of the 4,556-line module, so the rating is based on targeted searches plus reads of the key I/O, removal, and translation paths. The packaging is minimal but consistent with the catalog entry. The MIT license is present.
Not checked: Most of TADPositioner/TADPositioner.py (about 4,000 of 4,556 lines) was not read in full. Checks were targeted searches for dangerous APIs, network calls, environment changes, file I/O and removal. The UI, geometry and undo logic were not reviewed line by line.; The source commit a8a14723... and the branch 'main' were not resolved, so I could not confirm that the reviewed code matches the commit.; Resources/Translations/*.ts and .qm, and the icon, were not inspected for content; only their existence was confirmed from the file listing.; The screenshot (1.8 MB) and TADPositioner.png were not checked for licensing of the image content.; Clinical validity of the mini-implant geometry and the 0.75 mm margin logic were not assessed.; The extension was not built or loaded in Slicer, and no CI reports were available.
Questions for the author: Should savePlanning warn before overwriting an existing planning in the chosen folder?; Is a tagged release or commit SHA planned for scm_revision, instead of the 'main' branch, for reproducible catalog builds?

