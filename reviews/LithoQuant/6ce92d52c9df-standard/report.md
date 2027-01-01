# AI review: LithoQuant

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/pb972/SlicerLithoQuant at commit `6ce92d52c9df354f07f43da523a18ed0517c6f81`
- Context: pull request 2484 to the Extensions Index
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2027-01-01T03:24:22Z; cost $0.09

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | minor | ok | minor |
| packaging | ok | ok | ok |
| license | ok | ok | minor |
| soundness | minor | ok | minor |
| utility | ok | ok | minor |
| **overall** | minor issues | no concerns | minor issues |

## What each reviewer says the extension does

- **deepseek**: LithoQuant is a research-only 3D Slicer module for urology that detects, measures and lets the user review kidney-stone candidates (volume, HU statistics, 3D Feret diameter) on noncontrast CT, with optional TotalSegmentator anatomy, manual contour correction and an experimental collecting-system (UKM) contrast filter. It is aimed at researchers measuring stone burden, not at clinical diagnosis.
- **flash-lite**: LithoQuant is a 3D Slicer scripted module for automated and manual kidney stone volumetry and attenuation analysis on non-contrast CT scans, utilizing TotalSegmentator and interactive 2D/3D review tools.
- **haiku**: LithoQuant is a research module for 3D Slicer that measures kidney stone volume and attenuation (HU) on noncontrast CT. It lets users review each candidate focus in 2D and 3D, edit masks, and export a CSV and segmentations. It is for researchers and is explicitly not for diagnosis or treatment.

## Automatic checks (no AI; no vote removes these)

- **check**: Changes global state when imported (changes sys.path), [`LithoQuant/LithoQuant.py:14`](https://github.com/pb972/SlicerLithoQuant/blob/6ce92d52c9df354f07f43da523a18ed0517c6f81/LithoQuant/LithoQuant.py#L14): `sys.path.insert(0, str(HERE))`

## Findings from some reviewers

### Catalog pins a moving branch rather than a revision
minor; packaging; raised by haiku; **quote not found in source**
- **haiku** (minor, medium confidence, quote file not found) [`LithoQuant.json:1`](https://github.com/pb972/SlicerLithoQuant/blob/6ce92d52c9df354f07f43da523a18ed0517c6f81/LithoQuant.json#L1): The catalog entry tracks the `main` branch. The exact code built and reviewed can change without a catalog update. The policy says branch references are not security findings by themselves, so this is a reproducibility point only. I could not resolve the branch to a commit, so I did not verify that it exists.
  ```
  "scm_revision": "main",
  ```
  Suggestion: Pin scm_revision to the reviewed commit, or document the branch-tracking policy.

### Full CT export and segmentation loading run on the GUI thread
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`LithoQuant/LithoQuant.py:110`](https://github.com/pb972/SlicerLithoQuant/blob/6ce92d52c9df354f07f43da523a18ed0517c6f81/LithoQuant/LithoQuant.py#L110): Only run_lq and review.prepare are moved to a worker thread via activity.compute; the surrounding logic.process runs on the GUI thread and exports the full CT volume uncompressed to disk and loads the per-side segmentation nodes. On a large CT this blocks the Slicer UI for seconds while the progress dialog is already shown, so the window can appear frozen.
  ```
          with tempfile.TemporaryDirectory(prefix='ars_tk_') as tmp:
              ct=Path(tmp)/'CT.nrrd'; seg=out/'TotalSegmentator.seg.nrrd'
              log('Przygotowanie bieżącej TK i anatomii…')
              if not slicer.util.exportNode(vol,str(ct),{'useCompression':False}) or not slicer.util.exportNode(an,str(seg),{'useCompression':True}):
  ```
  Suggestion: Move the exportNode calls into the compute() worker or show an explicit busy state around them.

### Mutates and triggers another extension's Python setup
minor; environment; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`LithoQuant/LithoQuant.py:48`](https://github.com/pb972/SlicerLithoQuant/blob/6ce92d52c9df354f07f43da523a18ed0517c6f81/LithoQuant/LithoQuant.py#L48): LithoQuant writes a callback into the TotalSegmentator logic object, which persists in that object after the run. Lines 89-90 also call ts.setupPythonRequirements() when it exists. That can install packages for TotalSegmentator, which is a separate extension. This happens only when the user clicks the run button with auto-segmentation enabled, and TotalSegmentator's own installer controls what is installed. It is a side effect on another extension's state, not a silent install by LithoQuant.
  ```
  if pulse and hasattr(ts,"logCallback") and getattr(ts,"logCallback") is None:
      ts.logCallback=pulse
  ```
  Suggestion: Document that running LithoQuant may trigger TotalSegmentator's dependency setup. Restore the logCallback after the run, or pass the callback through TotalSegmentator's public API.

### Non-commercial license restricts redistribution to noncommercial use
minor; license; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`LICENSE.txt:1`](https://github.com/pb972/SlicerLithoQuant/blob/6ce92d52c9df354f07f43da523a18ed0517c6f81/LICENSE.txt#L1): The terms allow copying and distribution for noncommercial purposes only. That is a permitted distribution, but the index and downstream users must accept a non-OSI license. Commercial users cannot use the extension under these terms. The README explains this. The maintainers should decide whether it meets the index's distribution policy.
  ```
  # PolyForm Noncommercial License 1.0.0
  
  <https://polyformproject.org/licenses/noncommercial/1.0.0>
  ```
  Suggestion: Confirm that the index accepts a PolyForm Noncommercial license, and keep the README explanation.

### Startup hook registered for all Slicer users (gated on opt-in setting)
minor; environment; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`LithoQuant/LithoQuant.py:21`](https://github.com/pb972/SlicerLithoQuant/blob/6ce92d52c9df354f07f43da523a18ed0517c6f81/LithoQuant/LithoQuant.py#L21): The module class connects a startupCompleted() callback for every Slicer user, including those who never open LithoQuant. The callback is gated on the opt-in QSettings key 'LithoQuant/AutoOpen', so it does nothing unless the user ticked the checkbox, but the hook and the QSettings read still run at every startup.
  ```
  def openOnStartup():
      if slicer.util.mainWindow() and launchEnabled():
          qt.QTimer.singleShot(0,lambda:slicer.util.selectModule('LithoQuant'))
  ```
  Suggestion: Keep the opt-in gate; consider disconnecting the handler after the first startup or checking the setting only once.

### Temporary repointing of Slicer's global DICOM database can survive a crash
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`LithoQuant/lqcore/study_import.py:263`](https://github.com/pb972/SlicerLithoQuant/blob/6ce92d52c9df354f07f43da523a18ed0517c6f81/LithoQuant/lqcore/study_import.py#L263): Importing a DICOM folder temporarily repoints Slicer's global DICOM database directory to a private temp index and restores the previous value in a finally block and on aboutToQuit. If Slicer crashes or is killed during an import, the persisted QSettings key can be left pointing at a temp directory that is later deleted, so the user's DICOM browser opens an empty/missing database on the next start. The code never deletes the user's own database (discard() only unlinks ctkDICOM.sql* inside its own temp directory).
  ```
      def switch(self, directory):
          import qt, slicer
          settings = qt.QSettings()
          key = slicer.dicomDatabaseDirectorySettingsKey
          saved = settings.value(key)
  ```
  Suggestion: Persist the original database path in a separate QSettings key before switching and restore it on module load if the current key points into slicer.app.temporaryPath.

### Triggers TotalSegmentator dependency installation without its own confirmation
minor; environment; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`LithoQuant/LithoQuant.py:89`](https://github.com/pb972/SlicerLithoQuant/blob/6ce92d52c9df354f07f43da523a18ed0517c6f81/LithoQuant/LithoQuant.py#L89): When the user enables 'Run TotalSegmentator (total)' and starts a measurement, the module calls TotalSegmentator's setupPythonRequirements() itself. In the TotalSegmentator extension that routine installs the totalsegmentator package (and PyTorch via PyTorchUtils) into Slicer's shared Python environment. The user is not asked by LithoQuant whether to install anything; the README only says to install TotalSegmentator separately, so a user who has not done so will trigger a package installation from inside this module.
  ```
              if callable(getattr(ts,"setupPythonRequirements",None)):
                  ts.setupPythonRequirements()
  ```
  Suggestion: Ask the user before calling setupPythonRequirements(), or catch the ImportError and tell them to install/run the TotalSegmentator extension first.

### restoreShape() indexes the target list without a bounds check
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`LithoQuant/LithoQuant.py:1765`](https://github.com/pb972/SlicerLithoQuant/blob/6ce92d52c9df354f07f43da523a18ed0517c6f81/LithoQuant/LithoQuant.py#L1765): Unlike decide(), removeManual() and applyGrowth(), restoreShape() indexes self.targets[i] without checking 0 <= i < len(self.targets). With no row selected (currentRow == -1) it silently operates on the last focus. In practice the button is disabled by selectFocus() when nothing is selected, so this is a latent robustness issue rather than an observed failure.
  ```
      def restoreShape(self):
          if hasattr(self,'growthNode'):self.discardGrowth()
          from lqcore.review import change
          i=self.focusList.currentRow
          f=self.targets[i]
  ```
  Suggestion: Add the same bounds check used in the other handlers: if not 0 <= i < len(self.targets): return.

### sys.path.insert(0, ...) at import is a harmless but global process change
minor; environment; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`LithoQuant/LithoQuant.py:12`](https://github.com/pb972/SlicerLithoQuant/blob/6ce92d52c9df354f07f43da523a18ed0517c6f81/LithoQuant/LithoQuant.py#L12): The mechanical check is a harmless packaging workaround: the module directory is prepended to sys.path so that `from lqcore import ...` resolves. The directory contains only LithoQuant.py and the lqcore package, so nothing generic is shadowed. It is still a global process change at import time, and inserting at index 0 rather than appending gives the extension directory priority over Slicer's own paths.
  ```
  HERE = Path(__file__).resolve().parent
  if str(HERE) not in sys.path:
      sys.path.insert(0, str(HERE))
  ```
  Suggestion: Use sys.path.append(str(HERE)) (or import lqcore via importlib from HERE) so the extension directory cannot shadow modules on Slicer's path.
- **haiku** (minor, high confidence, quote verified) [`LithoQuant/LithoQuant.py:12`](https://github.com/pb972/SlicerLithoQuant/blob/6ce92d52c9df354f07f43da523a18ed0517c6f81/LithoQuant/LithoQuant.py#L12): This runs when Slicer loads the scripted module and changes global import resolution for the whole Slicer process. The name of the inserted path is the module's own directory, and the package it exposes is `lqcore`, so generic-name shadowing is unlikely. It looks like a harmless mistake used to import the lqcore subpackage, not a concealed behaviour. It could still be replaced by a relative import or a module-scoped import.
  ```
  HERE = Path(__file__).resolve().parent
  if str(HERE) not in sys.path:
      sys.path.insert(0, str(HERE))
  ```
  Suggestion: Import lqcore through Slicer's module path or a scoped importlib spec, and avoid mutating sys.path globally.

### LICENSE.txt contains template example notice rather than the author's copyright line
info; license; raised by haiku
- **haiku** (info, medium confidence, quote verified) [`LICENSE.txt:38`](https://github.com/pb972/SlicerLithoQuant/blob/6ce92d52c9df354f07f43da523a18ed0517c6f81/LICENSE.txt#L38): This is the PolyForm template example. It does not name the author. The README line 31 gives the real notice, so the actual copyright holder is stated elsewhere. This is a documentation defect, not a licensing defect.
  ```
  > Required Notice: Copyright Yoyodyne, Inc. (http://example.com)
  ```
  Suggestion: Replace the example line with the actual copyright notice in LICENSE.txt.

### No module-specific tests or sample data; documentation is thorough
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`LithoQuant/CMakeLists.txt:24`](https://github.com/pb972/SlicerLithoQuant/blob/6ce92d52c9df354f07f43da523a18ed0517c6f81/LithoQuant/CMakeLists.txt#L24): The extension ships extensive user documentation (README.md, QUICK_START_EN.txt, INSTRUKCJA_LQ.txt) with explicit research-only disclaimers and a synthetic-data screenshot, but there are no module-specific automated tests (only WITH_GENERIC_TESTS) and no sample dataset, so the measurement pipeline cannot be regression-checked by the index build.
  ```
    slicerMacroBuildScriptedModule(
      NAME ${MODULE_NAME}
      SCRIPTS ${MODULE_PYTHON_SCRIPTS}
      RESOURCES Resources/Icons/LithoQuant.png lqcore/english.json
      WITH_GENERIC_TESTS
    )
  ```
  Suggestion: Add a small synthetic NRRD/segmentation test case exercising run_files and review.prepare.

### Patient identifiers are written to CSV only after an explicit, value-showing confirmation
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote partly verified) [`LithoQuant/LithoQuant.py:646`](https://github.com/pb972/SlicerLithoQuant/blob/6ce92d52c9df354f07f43da523a18ed0517c6f81/LithoQuant/LithoQuant.py#L646): The only place identifiers leave the scene is the optional CSV column set. The module reads tags from the measured CT only, shows the exact values in a confirmation dialog, and writes them only after the user accepts; patient.safe() prefixes leading =,+,-,@ to prevent spreadsheet formula injection. No network, subprocess, eval/pickle, or download-and-execute code exists anywhere in the inspected sources.
  ```
              try:data=patient.read(vol,slicer.dicomDatabase)
              labels=patient.EN if lang.english else patient.HEADERS
              message='<br>'.join(html.escape(k)+': <b>'+html.escape(v or '—')+'</b>' for k,v in zip(labels,data))
              message+='<br><br>'+lang.tr('Sprawdź dane. Zapisać je w LithoQuant.csv?')
  ```
  Suggestion: No change needed; keep this confirmation path intact in future edits.

### PolyForm Noncommercial 1.0.0 permits distribution with notice but restricts use to noncommercial purposes
info; license; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`README.md:33`](https://github.com/pb972/SlicerLithoQuant/blob/6ce92d52c9df354f07f43da523a18ed0517c6f81/README.md#L33): LICENSE.txt is the full PolyForm Noncommercial 1.0.0 text, which grants a copyright and distribution license for permitted (noncommercial) purposes and requires recipients to receive the terms; NOTICE.txt carries the Required Notice and is installed by the top-level CMakeLists. Distribution through the extension index is therefore permitted with notice, but the terms are noncommercial-only: commercial users may not use it, and this should be visible to users (it is, in the catalog description and README).
  ```
  LithoQuant is distributed under the [PolyForm Noncommercial License 1.0.0](LICENSE.txt) to support free noncommercial research while reserving commercial licensing opportunities.
  ```
  Suggestion: Keep the noncommercial restriction prominent in the extension description; no change required for distribution.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): minor issues
LithoQuant is a large, carefully written research module for kidney-stone volumetry on noncontrast CT. I found no network access, no subprocess/eval/pickle, no package installation, and no writes outside the user-chosen output folder or temp directories; patient identifiers reach the CSV only after a confirmation dialog that shows the values. The flagged sys.path.insert is a harmless import workaround for the bundled lqcore package. Remaining issues are minor: a startup hook registered for all users, a call into TotalSegmentator's setupPythonRequirements() without its own prompt, temporary repointing of Slicer's global DICOM database, and some GUI-thread work. License (PolyForm Noncommercial 1.0.0) permits distribution with notice but restricts use to noncommercial purposes. Recommend merge; the minor items are non-blocking.
Not checked: Slicer's SlicerMacroBuildScriptedModule install layout for the lqcore/ subpackage and lqcore/english.json (language.py loads english.json relative to its own file, so the installed layout must preserve the lqcore directory); could not verify without Slicer's CMake macros.; The actual remote repository at commit 6ce92d52c9df354f07f43da523a18ed0517c6f81 (catalog entry uses scm_revision 'main'); review is based on the file contents supplied in the PR context.; INSTRUKCJA_LQ.txt (Polish instructions, 28 KB) was not read in full; only its pip_install mention was seen via search.; TotalSegmentator's own setupPythonRequirements behaviour in the version users will have installed.; No build, load, or runtime test was performed; no CI results were available.
Questions for the author: Does the extension-manager install layout preserve the lqcore/ subdirectory and lqcore/english.json? language.py loads english.json via Path(__file__).with_name('english.json') and LithoQuant.py imports lqcore from the module directory, so a flattened install would break module loading. Please confirm a packaged build was tested, not only the 'additional module paths' workflow described in the REA; Should the module ask the user before calling TotalSegmentator's setupPythonRequirements(), which can install packages into Slicer's shared Python environment?; Is the temporary DICOM database switch recoverable if Slicer crashes mid-import (the QSettings key may be left pointing at a deleted temp directory)?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
LithoQuant is a well-structured 3D Slicer extension for automated and interactive kidney stone volumetry and attenuation analysis. Inspection of the code, packaging configuration, and licensing terms reveals no safety or soundness issues. The extension correctly utilizes Slicer scripted module conventions and provides clear user guidance. Recommend merge.
Not checked: Files in LithoQuant/lqcore/frozen8/ and other lqcore helper modules beyond those read

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
I found no blocking safety, packaging or distribution defect. I grepped the whole tree for network, subprocess, pip, pickle, eval and exec calls and found none in the extension code. File deletion is limited to the module's own temporary files. All Python files the modules import are listed in LithoQuant/CMakeLists.txt. The main issues are minor: a module-level sys.path insert, a call into TotalSegmentator's installer path, and a non-OSI noncommercial license that the index maintainers must accept. The catalog points at a branch (`main`) rather than a pinned commit, and no tests were visible. Several files were not inspected, so the review is partial.
Not checked: The catalog entry was reviewed from the excerpt; I could not resolve scm_revision 'main' to a commit or confirm the source repository at that revision.; LithoQuant/lqcore/scene3d.py, dicom_flow.py, ukm_panel.py, diameter.py, frozen8/engine.py, frozen8/grid.py were not read. Their side effects, any Qt/VTK use and data handling are unverified.; LithoQuant/lqcore/study_import.py lines 291-383 (the StudySession load path and the DICOM retry) were not read.; No test files were visible, and CI or build results were not available.; The TotalSegmentator installer behaviour that setupPythonRequirements() triggers was not inspected, since it lives in another extension.; Icon binary and Docs/Phases.png were not inspected; the screenshot is described as synthetic.
Questions for the author: Does setupPythonRequirements() on the TotalSegmentator object prompt the user before installing anything? Is its behaviour documented for LithoQuant users?; Can the repository pin scm_revision to a tagged or reviewed commit rather than 'main'?; Is the PolyForm Noncommercial license intended to be the final terms, and what does 'qualifying organizations' in the README mean?

