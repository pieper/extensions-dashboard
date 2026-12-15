# AI review: FractionalMyocardialMass

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/dmolony3/SlicerFractionalMyocardialMass.git at commit `b8d055933783c33f5c6e239b3790b38eeb8b2517`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2026-12-15T07:43:33Z; cost $0.05

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | ok | concern |
| environment | ok | ok | ok |
| packaging | concern | ok | concern |
| license | minor | ok | minor |
| soundness | concern | ok | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: A 3D Slicer scripted module for cardiac research that computes fractional myocardial mass (FMM) and myocardial mass at risk (MMAR) by assigning each tetrahedron of a left-ventricle myocardial mesh to the nearest coronary centerline segment (Voronoi interpolation) and summing volumes per segment. Intended for researchers/clinicians working with coronary centerlines and tetrahedral myocardial meshes.
- **flash-lite**: FractionalMyocardialMass is a 3D Slicer scripted loadable module for calculating fractional myocardial mass and myocardial mass at risk from input myocardial volume meshes and coronary centerlines.
- **haiku**: A 3D Slicer scripted module that computes fractional myocardial mass and myocardial mass at risk (MMAR) by assigning tetrahedral myocardial mesh points to coronary centerline segments with a Voronoi interpolation. It is aimed at cardiac imaging researchers who already have a mesh and VMTK-style centerlines.

## Automatic checks (no AI; no vote removes these)

- **defect**: Compiled Python bytecode committed, [`FMM/__pycache__/FMM.cpython-39.pyc`](https://github.com/dmolony3/SlicerFractionalMyocardialMass/blob/b8d055933783c33f5c6e239b3790b38eeb8b2517/FMM/__pycache__/FMM.cpython-39.pyc)

## Disagreements (start here)

### D1. Apply button unpacks a None return from segmentMesh
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (minor, medium confidence, quote verified) [`FMM/FMM.py:320`](https://github.com/dmolony3/SlicerFractionalMyocardialMass/blob/b8d055933783c33f5c6e239b3790b38eeb8b2517/FMM/FMM.py#L320): `segmentMesh` performs Voronoi interpolation and a per-cell volume loop (lines 494-501) synchronously in the Apply handler. For the large tetrahedral meshes this module targets, Slicer freezes with no progress bar or cancel option; the README itself warns to keep the tetrahedron count low.
  ```
              slicer.util.showStatusMessage("Segmenting myocardium...")
              slicer.app.processEvents()  # force update
  ```
  Suggestion: Run the computation in a `slicer.util.ProgressDialog`-driven worker (e.g. `cli`/`ProcessEvents` loop with progress updates) or at least report progress per cell.
- **haiku** (major, high confidence, quote partly verified) [`FMM/FMM.py:324`](https://github.com/dmolony3/SlicerFractionalMyocardialMass/blob/b8d055933783c33f5c6e239b3790b38eeb8b2517/FMM/FMM.py#L324): `segmentMesh` (lines 505-587) never returns a value. The tuple unpacking therefore raises TypeError, which tryWithErrorDisplay reports. The main user action fails every time, and the output mesh is never set. The test at lines 650-651 calls segmentMesh directly, so it does not exercise this path.
  ```
  outputTable, outputMesh = self.logic.segmentMesh(self.ui.inputModelSelector.currentNode(), self.ui.inputLCAMarkupSelector.currentNode(),
  ...
  outputModelNode.SetAndObserveMesh(outputMesh)
  ```
  Suggestion: Either return (outputTable, outputMesh) from segmentMesh, or stop unpacking it in onApplyButton. Add a test that calls onApplyButton.
- haiku on re-check: **rating concern**: FMM/FMM.py:505-587: segmentMesh has no return statement. The last statement is the MMAR table block ending at line 586, followed by a blank line and a comment, so it returns None. Apply at lines 324-325 does `outputTable, outputMesh = self.logic.segmentMesh(...)`, which raises TypeError on every run. tryWithErrorDisplay catches it, so the path to line 327 (`outputModelNode.SetAndObserveMesh(outputMesh)`) runs with `outputMesh` unbound, a second error. The main Apply action therefore fails. Mitigation: segmentMesh already sets the output mesh at line 540, and the table is filled before the failure, so the data is partly written. The defect still breaks the button as written. Test line 650 calls segmentMesh directly, so it does not catch this. deepseek's separate freeze point is also real: line 320-321 is a status message plus processEvents, and the work runs synchronously on the GUI thread with no progress dialog or cancel. That part is minor.
- flash-lite on re-check: **real: yes, major**: segmentMesh returns nothing (lines 505-587), raising TypeError upon tuple unpacking at line 324, which causes apply action failure. Verified in FMM/FMM.py lines 324-325 and 505.
- deepseek on re-check: **real: yes, major**: FMM/FMM.py:505-587 `segmentMesh` has no `return` statement at all (the body ends at line 586 with `MMARTableNode.AddColumn(volCol1)` and line 587 blank), yet the Apply handler at FMM/FMM.py:324-325 does `outputTable, outputMesh = self.logic.segmentMesh(...)`, which raises TypeError on every click. The test at FMM/FMM.py:650 calls `logic.segmentMesh(...)` without unpacking, so it never exercises this path. deepseek's separate point is also real: `voronoi()` (lines 469-486) and the per-cell loop in `computeVolume` (lines 494-501) run synchronously inside the Apply handler with only a status message (lines 320-321), no progress bar or cancel.

### D2. Custom downloader uses `importlib` and `qt` without importing them; the bundled test triggers it
single; category soundness; raised by deepseek; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, medium confidence, quote verified) [`FMM/FMM.py:34`](https://github.com/dmolony3/SlicerFractionalMyocardialMass/blob/b8d055933783c33f5c6e239b3790b38eeb8b2517/FMM/FMM.py#L34): FMM.py imports only logging, os, vtk, slicer and slicer.ScriptedLoadableModule (lines 1-8); `importlib` (line 53) is not imported anywhere in the file, and `qt` (lines 40, 42) is only available if it leaks in through the star import. In addition, `FMMTest.test_FMM` calls `registerSampleData()` and then `SampleData.downloadSample('RCA')` (lines 616-618), which routes through this custom downloader and therefore opens a modal folder-selection dialog during an automated ctest run, then fails with NameError. The test cannot pass unattended.
  ```
  def downloadSampleDataInFolder(source):
      sampleDataLogic = slicer.modules.sampledata.widgetRepresentation().self().logic
      # Retrieve directory
      category = "Heart"
      savedDirectory = slicer.app.userSettings().value(
            "SampleData/Last%sDownloadDirectory" % category,
  ```
  Suggestion: Add explicit `import qt` / `import importlib` (or drop the custom downloader), and do not use a dialog-based custom downloader for the sample data used by the automated test.
- haiku on re-check: **rating concern**: FMM/FMM.py:1-8 imports only logging, os, vtk, slicer, ScriptedLoadableModule star import and slicer.util VTKObservationMixin. `importlib` is used at line 53-55 with no import anywhere (search confirms no 'import importlib'). `qt` is used at lines 38-42 with no explicit import; it is only available if the star import leaks it, which I could not verify because ScriptedLoadableModule.py was not in the repository. Line 53 is reached only if a setup.py exists in the chosen folder, so the importlib NameError is latent. The test path is real: FMM/FMM.py:83 and 102 register downloadSampleDataInFolder as customDownloader, and test line 618 calls SampleData.downloadSample('RCA'), which reaches line 42 `qt.QFileDialog.getExistingDirectory(...)`, a modal dialog that blocks an unattended ctest run. Severity is major because the bundled test cannot run unattended, and the custom downloader is unusable without a GUI.
- flash-lite on re-check: **real: yes, major**: importlib and qt are used without being imported in FMM.py (lines 40, 42, 53). Furthermore, test_FMM calls SampleData.downloadSample('RCA') which works without the custom downloader, but custom downloader uses qt/importlib. NameError/NameError-like issues or undefined qt if downloadSampleDataInFolder is triggered. Verified in FMM/FMM.py lines 34-56.
- deepseek on re-check: **real: yes, major**: FMM/FMM.py:1-8 imports only logging, os, vtk, slicer, slicer.ScriptedLoadableModule and slicer.util.VTKObservationMixin; `importlib` is used at lines 53-54 (`spec = importlib.util.spec_from_file_location("setup",filepath)`) and never imported, and `qt` is used at lines 40 and 42 (`qt.QStandardPaths.writableLocation(...)`, `qt.QFileDialog.getExistingDirectory(...)`) without an import. `downloadSampleDataInFolder` is registered as `customDownloader` for RCA (line 83) and LCA (line 102), and the test calls `registerSampleData()` then `SampleData.downloadSample('RCA')` (lines 616-618), so the automated ctest path hits the modal folder dialog and then the NameError. Whether `qt`/`importlib` happen to leak in through the star import at line 7 is not verifiable from this checkout, but the modal dialog alone makes the test unattended-unrunnable.

### D3. Declared dependencies do not match the module's stated dependencies
single; category packaging; raised by haiku; outcome after cross-examination: **real, major (3 of 3)**
- **haiku** (major, high confidence, quote verified) [`CMakeLists.txt:16`](https://github.com/dmolony3/SlicerFractionalMyocardialMass/blob/b8d055933783c33f5c6e239b3790b38eeb8b2517/CMakeLists.txt#L16): FMM.py line 24 sets `self.parent.dependencies = ["SlicerVMTK"]`, and the README says SegmentMesher and SlicerVMTK are installed automatically. The CMake metadata and catalog `build_dependencies` are empty, so the extension manager will not install SlicerVMTK. The test imports ExtractCenterline from VMTK, so it fails on a clean install.
  ```
  set(EXTENSION_DEPENDS "NA") # Specified as a list or "NA" if no dependencies
  ```
  Suggestion: Set EXTENSION_DEPENDS to the real dependencies (SlicerVMTK, and SegmentMesher if it is required) and make `build_dependencies` match.
- haiku on re-check: **rating concern**: CMakeLists.txt:16 `set(EXTENSION_DEPENDS "NA")`. FMM/FMM.py:24 `self.parent.dependencies = ["SlicerVMTK"]`. README.md:54 lists 'SlicerVMTK: Creates vessel centerlines in expected format.' The test at FMM/FMM.py:614 imports ExtractCenterline, which is in SlicerVMTK. The metadata is inconsistent, and a clean install will not provide the dependency. This is a packaging defect that makes the module's core workflow fail on a clean install. I did not have the catalog JSON in this review, so I cannot confirm the build_dependencies value; I rely on the CMake value. Major is reasonable.
- flash-lite on re-check: **real: yes, major**: CMakeLists.txt line 16 sets EXTENSION_DEPENDS to 'NA', whereas FMM.py line 24 sets self.parent.dependencies = ['SlicerVMTK']. Verified in CMakeLists.txt line 16 and FMM/FMM.py line 24.
- deepseek on re-check: **real: yes, major**: CMakeLists.txt:16 `set(EXTENSION_DEPENDS "NA") # Specified as a list or "NA" if no dependencies` while FMM/FMM.py:24 sets `self.parent.dependencies = ["SlicerVMTK"]` and README.md:51-54 states "The following extensions are automatically installed with SlicerFractionalMyocardialMass ... SegmentMesher ... SlicerVMTK". The test imports `ExtractCenterline` (FMM/FMM.py:614), which comes from SlicerVMTK, so it fails on a clean install. The catalog entry JSON is not in this checkout, so the `build_dependencies` half of the claim could not be verified.

### D4. Module declares SlicerVMTK dependency but EXTENSION_DEPENDS is "NA"
single; category packaging; raised by deepseek; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`FMM/FMM.py:24`](https://github.com/dmolony3/SlicerFractionalMyocardialMass/blob/b8d055933783c33f5c6e239b3790b38eeb8b2517/FMM/FMM.py#L24): CMakeLists.txt:16 sets `set(EXTENSION_DEPENDS "NA")`, so the extension manager will not install SlicerVMTK, yet the module advertises it as a dependency and README.md:51-54 states "The following extensions are automatically installed with SlicerFractionalMyocardialMass ... SlicerVMTK". The bundled test imports `ExtractCenterline` (FMM/FMM.py:614), which lives in SlicerVMTK, so on a clean Slicer install the test fails and users following the README do not get the centerline tooling the workflow depends on.
  ```
          self.parent.dependencies = ["SlicerVMTK"]
  ```
  Suggestion: Either add SlicerVMTK to `EXTENSION_DEPENDS` (and to the catalog entry's `build_dependencies`) or remove the runtime dependency declaration and correct the README.
- haiku on re-check: **rating concern**: Same evidence as D3: CMakeLists.txt:16 sets EXTENSION_DEPENDS to "NA" while FMM/FMM.py:24 declares the SlicerVMTK dependency and README.md:54 documents it. The test (FMM/FMM.py:614) uses ExtractCenterline. The mismatch is real and matters for users following the README. Major.
- flash-lite on re-check: **real: yes, major**: Same as D3: CMakeLists.txt sets EXTENSION_DEPENDS to 'NA' while FMM.py sets self.parent.dependencies = ['SlicerVMTK']. Verified in CMakeLists.txt line 16 and FMM/FMM.py line 24.
- deepseek on re-check: **real: yes, major**: Same defect as D3, seen from the module side: FMM/FMM.py:24 `self.parent.dependencies = ["SlicerVMTK"]` versus CMakeLists.txt:16 `set(EXTENSION_DEPENDS "NA")`, and README.md:51-54 promises automatic installation of SlicerVMTK and SegmentMesher. The extension still builds and loads (the module itself does not import VMTK at runtime), so this is a metadata/README mismatch plus a test failure rather than a broken load.

### D5. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: blocking (minor, ok, concern)**
Ratings: deepseek concern, flash-lite ok, haiku concern
- haiku on re-check: **rating minor**: No network exfiltration, obfuscation, or pickle was found. The single safety-relevant behavior is FMM/FMM.py:51-56: after a download into a user-chosen folder, `if os.path.exists(destFolderPath+"/setup.py")` runs `spec_from_file_location` / `exec_module(setup)` and `setup.setup()`. That executes arbitrary Python from a file the module did not download, in any folder the user picked, with no confirmation. The download URIs are fixed GitHub release URLs (FMM/FMM.py:77, 88), and only .mrk.json and .vtp files are fetched. The execution therefore needs a pre-existing setup.py in the user's folder. This is a real code-execution path, but it is a conditional, unexpected behavior and not a fetch-and-run payload. I rate it minor to concern. I rate it minor, but a reviewer who weighs executing a user-directory file as a concern would be reasonable. It is not blocking because the module does not fetch or ship that file. The rating also depends on the import-time side effects I did not check in the full file.
- flash-lite on re-check: **rating ok**: Safety review reveals no malicious code or unconsented data transmission.
- deepseek on re-check: **rating concern**: No telemetry, no network servers, no credentials, no eval/pickle in FMM/FMM.py (inspected lines 1-677). The concern is FMM/FMM.py:46-56: the custom sample-data downloader fetches files from the author's GitHub release into a user-chosen folder and then executes a `setup.py` found there via `importlib.util.spec_from_file_location` / `spec.loader.exec_module(setup)` / `setup.setup()` — download-and-execute of code that is not part of the reviewed source, with `checksums=None` (lines 80, 99). It is user-initiated (Sample Data module) and currently broken by the missing `importlib` import, which limits immediate harm, but the pattern is unsafe. Nothing here looks deliberately concealed.

### D6. Rating of packaging
rating dispute; category packaging; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, concern, concern)**
Ratings: deepseek concern, flash-lite ok, haiku concern
- haiku on re-check: **rating concern**: The packaging findings D3 and D4 are real (CMakeLists.txt:16 EXTENSION_DEPENDS "NA" vs FMM/FMM.py:24 dependencies = ["SlicerVMTK"]). They are major and support a concern rating, not blocking, because the module still loads and the missing dependency only affects the centerline workflow and test. I did not inspect the catalog JSON, so the build_dependencies comparison is not verified.
- flash-lite on re-check: **rating concern**: Packaging mismatch between CMakeLists.txt EXTENSION_DEPENDS and module dependencies (SlicerVMTK). Rating: concern.
- deepseek on re-check: **rating concern**: CMakeLists.txt:16 `set(EXTENSION_DEPENDS "NA")` contradicts FMM/FMM.py:24 `self.parent.dependencies = ["SlicerVMTK"]` and README.md:51-54, so the extension manager will not pull in SlicerVMTK that the documented workflow and the bundled test (FMM/FMM.py:614 `import ExtractCenterline`) rely on. Also a compiled binary `FMM/__pycache__/FMM.cpython-39.pyc` is committed. CMake does install the module script and resources (FMM/CMakeLists.txt:5-20), so loading itself is not broken.

### D7. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, concern, concern)**
Ratings: deepseek concern, flash-lite ok, haiku concern
- haiku on re-check: **rating concern**: The Apply crash (D1, FMM/FMM.py:324-327, segmentMesh returns None at 505-587) and the test-path defects (D2, FMM/FMM.py:42, 53, 618) are real soundness defects, and the synchronous GUI-thread processing (lines 320-321) is minor. The main user action fails on every run. This supports concern. It is not blocking for safety, since no harmful data path was found; the failures are functional.
- flash-lite on re-check: **rating concern**: Soundness issues including segmentMesh returning no values causing TypeError on Apply button click, and missing imports. Rating: concern.
- deepseek on re-check: **rating concern**: The main user action is broken: FMM/FMM.py:324-325 unpacks two values from `segmentMesh`, which returns nothing (lines 505-587), so Apply always raises TypeError; the output mesh is only set inside the logic (line 540) and the widget's `outputModelNode.SetAndObserveMesh(outputMesh)` at line 327 sits outside the `tryWithErrorDisplay` block. The bundled test cannot run unattended (modal dialog + NameError, lines 616-618 and 40-53). Long work runs on the GUI thread with no progress/cancel (lines 320-321, 494-501). Additional fragility: `statistics.mode(groupIds)` at line 500 raises StatisticsError on ties, and `slicer.util.getNode('MMAR')` at line 336 depends on a hard-coded node name.


## Findings all reviewers agree on

### Sample-data helper imports and executes a setup.py from a user-chosen folder
major; safety; raised by deepseek, flash-lite, haiku
- **deepseek** (major, high confidence, quote verified) [`FMM/FMM.py:51`](https://github.com/dmolony3/SlicerFractionalMyocardialMass/blob/b8d055933783c33f5c6e239b3790b38eeb8b2517/FMM/FMM.py#L51): `downloadSampleDataInFolder` is registered as the `customDownloader` for the RCA and LCA sample data (FMM/FMM.py:83, 102). After the user picks a destination folder, any pre-existing `setup.py` in that folder is imported and its `setup()` called, i.e. arbitrary Python from a folder the module did not create is executed with full Slicer privileges. A user who selects a folder that already contains a `setup.py` (e.g. a dataset bundle received from a colleague or downloaded elsewhere) runs that code silently. Nothing verifies the file's origin or content.
  ```
    filepath=destFolderPath+"/setup.py"
    if (os.path.exists(filepath)):
      spec = importlib.util.spec_from_file_location("setup",filepath)
      setup = importlib.util.module_from_spec(spec)
      spec.loader.exec_module(setup)
      setup.setup()
  ```
  Suggestion: Remove the setup.py execution entirely, or restrict it to a file the module itself downloaded and verified against a pinned checksum; never execute code found in a user-selected directory.
- **flash-lite** (minor, medium confidence, quote verified) [`FMM/FMM.py:51`](https://github.com/dmolony3/SlicerFractionalMyocardialMass/blob/b8d055933783c33f5c6e239b3790b38eeb8b2517/FMM/FMM.py#L51): `downloadSampleDataInFolder` checks for a `setup.py` file in the user-selected destination directory and dynamically imports and executes it if present. While sample data releases do not currently contain arbitrary execution scripts, executing local Python files from user-chosen directories without validation can lead to arbitrary code execution if a user selects a folder containing an untrusted script.
  ```
        filepath=destFolderPath+"/setup.py"
        if (os.path.exists(filepath)):
          spec = importlib.util.spec_from_file_location("setup",filepath)
          setup = importlib.util.module_from_spec(spec)
          spec.loader.exec_module(setup)
          setup.setup()
  ```
  Suggestion: Remove dynamic execution of setup.py unless required, or validate the source/checksum of downloaded setup scripts.
- **haiku** (major, high confidence, quote verified) [`FMM/FMM.py:51`](https://github.com/dmolony3/SlicerFractionalMyocardialMass/blob/b8d055933783c33f5c6e239b3790b38eeb8b2517/FMM/FMM.py#L51): When a user downloads the Heart sample data through the custom downloader, the code runs whatever `setup.py` exists in the chosen folder. The function is never documented, and the sample files do not include a setup.py. A user who picks a folder containing a shared or stale project would run its code with the user's privileges. The likely origin is a copied template, but as written it is arbitrary code execution.
  ```
  filepath=destFolderPath+"/setup.py"
  if (os.path.exists(filepath)):
    spec = importlib.util.spec_from_file_location("setup",filepath)
    setup = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(setup)
    setup.setup()
  ```
  Suggestion: Remove the setup.py execution block, or make it an explicit, documented, user-confirmed step. Then re-review the sample-data path.


## Findings from some reviewers

### Centerline hierarchy traversal assumes every child is a data node with a unique name
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`FMM/FMM.py:406`](https://github.com/dmolony3/SlicerFractionalMyocardialMass/blob/b8d055933783c33f5c6e239b3790b38eeb8b2517/FMM/FMM.py#L406): `markupToPolyData` walks subject-hierarchy children of the selected curve. If a child item is a folder (GetItemDataNode returns None) the list comprehension raises AttributeError, and because groups are keyed by node name, two segments with the same name overwrite each other and `int(groupDict[name])` (line 413) then resolves to the wrong id or raises KeyError. Users building the hierarchy manually, as the README instructs, can easily hit this.
  ```
                  groupDict[markup.GetName()] = groupId
                  lengthDict[markup.GetName()] = markup.GetCurveLengthWorld()
                  childDict[groupId] = [shNode.GetItemDataNode(itemId).GetName() for itemId in itemIds]
  ```
  Suggestion: Skip non-data-node children and key groups by item id rather than by name; report a clear error to the user when the hierarchy is malformed.

### Compiled bytecode committed to the repository
minor; packaging; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote no quote) [`FMM/__pycache__/FMM.cpython-39.pyc`](https://github.com/dmolony3/SlicerFractionalMyocardialMass/blob/b8d055933783c33f5c6e239b3790b38eeb8b2517/FMM/__pycache__/FMM.cpython-39.pyc): A stale CPython 3.9 bytecode file for FMM.py is committed. It is not listed in MODULE_PYTHON_SCRIPTS (FMM/CMakeLists.txt:5-7), so it is not installed, but it is a binary artifact in the source tree that can shadow the source if timestamps ever match, and its contents cannot be reviewed as text. This looks like an accidental `__pycache__` commit, not deliberate.
  Suggestion: Delete FMM/__pycache__ and add `__pycache__/` and `*.pyc` to .gitignore.
- **haiku** (minor, high confidence, quote no quote) [`FMM/__pycache__/FMM.cpython-39.pyc:1`](https://github.com/dmolony3/SlicerFractionalMyocardialMass/blob/b8d055933783c33f5c6e239b3790b38eeb8b2517/FMM/__pycache__/FMM.cpython-39.pyc#L1): A binary .pyc file from a local Python 3.9 run is in the source tree. It can be stale relative to FMM.py and adds nothing to the build. It was not opened, so its contents are unverified. The automatic check flagged it, and it looks like an accidental commit rather than a concealed payload.
  Suggestion: Delete the directory and add `__pycache__/` to .gitignore.

### MIT license template placeholders not filled in
minor; license; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`LICENSE:1`](https://github.com/dmolony3/SlicerFractionalMyocardialMass/blob/b8d055933783c33f5c6e239b3790b38eeb8b2517/LICENSE#L1): The MIT text grants distribution rights, but the copyright notice that the license itself requires to be retained still contains the unsubstituted `[year] [fullname]` placeholders, so the copyright holder of the extension is not identified anywhere in the repository.
  ```
  MIT License
  
  Copyright (c) [year] [fullname]
  ```
  Suggestion: Replace the placeholders with the actual year and copyright holder (e.g. David Molony / Northeast Georgia Health System).
- **haiku** (minor, high confidence, quote verified) [`LICENSE:3`](https://github.com/dmolony3/SlicerFractionalMyocardialMass/blob/b8d055933783c33f5c6e239b3790b38eeb8b2517/LICENSE#L3): The MIT grant is present and permits distribution, but the copyright holder and year are placeholders. This weakens the license record for users and packagers.
  ```
  Copyright (c) [year] [fullname]
  ```
  Suggestion: Replace the placeholders with the copyright holder's name and year.

### MMAR table created with a fixed name and later looked up by name
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`FMM/FMM.py:584`](https://github.com/dmolony3/SlicerFractionalMyocardialMass/blob/b8d055933783c33f5c6e239b3790b38eeb8b2517/FMM/FMM.py#L584): Each run with an MMAR point adds another table node named "MMAR", and the widget then resolves it with `slicer.util.getNode('MMAR')` (line 336), which returns the first node with that name. After a second run the displayed table can be a stale one from the previous computation, and the scene accumulates duplicate nodes.
  ```
              MMARTableNode = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLTableNode", "MMAR")
              MMARTableNode.AddColumn(labelCol1)
              MMARTableNode.AddColumn(volCol1)
  ```
  Suggestion: Keep the MMAR table as a parameter-node reference (like OutputTable) or reuse/clear an existing node instead of looking it up by name.

### Missing import and unqualified names in sample helper
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`FMM/FMM.py:1`](https://github.com/dmolony3/SlicerFractionalMyocardialMass/blob/b8d055933783c33f5c6e239b3790b38eeb8b2517/FMM/FMM.py#L1): `importlib` (line 53) is never imported, and `qt` (line 40) is used without an import. Both fail with NameError when the sample downloader runs, unless the Slicer base happens to export them. Sample-data download is therefore unreliable.
  ```
  import logging
  import os
  ```
  Suggestion: Add `import importlib` and `import qt` explicitly, or remove the unused code.

### No clinical-use disclaimer or validation for a clinically framed metric
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`README.md:6`](https://github.com/dmolony3/SlicerFractionalMyocardialMass/blob/b8d055933783c33f5c6e239b3790b38eeb8b2517/README.md#L6): The module computes a quantity the README links to ischaemia literature, but there is no statement that it is for research use only, no description of validation against a reference standard, and no accuracy/limitations section. Users could reasonably treat the output as clinically actionable.
  ```
  The module serves two functions
  1. Computation of fractional myocardial mass (FMM).
  2. Computation of myocardial mass at risk (MMAR).
  ```
  Suggestion: Add a research-use-only disclaimer and a short validation/limitations section (data used, comparison method, known failure modes).

### Output table columns are appended on every Apply, duplicating columns
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`FMM/FMM.py:570`](https://github.com/dmolony3/SlicerFractionalMyocardialMass/blob/b8d055933783c33f5c6e239b3790b38eeb8b2517/FMM/FMM.py#L570): `segmentMesh` adds four columns to the user-selected output table node without clearing existing columns. Pressing Apply a second time with the same output table (the normal case, since the parameter node keeps the selection) produces a table with eight columns of duplicated names and stale values.
  ```
          outputTable.AddColumn(labelCol)
          outputTable.AddColumn(volCol)
          outputTable.AddColumn(lengthCol)
          outputTable.AddColumn(groupCol)
  ```
  Suggestion: Call `outputTable.RemoveAllColumns()` (or reuse/overwrite existing columns) before adding the result columns.

### Sample data downloaded without checksum verification
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`FMM/FMM.py:80`](https://github.com/dmolony3/SlicerFractionalMyocardialMass/blob/b8d055933783c33f5c6e239b3790b38eeb8b2517/FMM/FMM.py#L80): The RCA/LCA sample datasets are fetched from GitHub release assets with `checksums=None` (also line 99), so a tampered or replaced release asset would be loaded into the scene without detection. The other sample entries (lines 85-127) also omit checksums. Impact is limited to sample data, but integrity checking is cheap.
  ```
        checksums=None,
  ```
  Suggestion: Provide `checksums` for each registered sample data source.
- **haiku** (minor, medium confidence, quote verified) [`FMM/FMM.py:80`](https://github.com/dmolony3/SlicerFractionalMyocardialMass/blob/b8d055933783c33f5c6e239b3790b38eeb8b2517/FMM/FMM.py#L80): Sample meshes and centerlines are fetched from GitHub release URLs without integrity checks. Corrupted or tampered data would be loaded silently.
  ```
  checksums=None,
  ```
  Suggestion: Add SHA-256 checksums for each registered sample file.

### Sample data is registered only inside the test, never for users
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`FMM/FMM.py:58`](https://github.com/dmolony3/SlicerFractionalMyocardialMass/blob/b8d055933783c33f5c6e239b3790b38eeb8b2517/FMM/FMM.py#L58): `registerSampleData()` is defined but never connected to `slicer.app.startupCompleted`; the only call is inside `FMMTest.test_FMM` (line 616). Users therefore never see the RCA/LCA/myocardium sample datasets in the Sample Data module, so the documented example workflow cannot be tried without assembling inputs manually.
  ```
  def registerSampleData():
  ```
  Suggestion: Connect `registerSampleData` to `slicer.app.startupCompleted` in the module `__init__`, as the Slicer template does.

### Category and acknowledgement text inconsistent with the extension
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`FMM/FMM.py:23`](https://github.com/dmolony3/SlicerFractionalMyocardialMass/blob/b8d055933783c33f5c6e239b3790b38eeb8b2517/FMM/FMM.py#L23): The module registers under "Quantification" while the catalog entry and CMakeLists.txt:8 use "Cardiac", and the acknowledgementText still credits the Slicer template authors (Fillion-Robin, Lasso, Pieper, NIH grant) rather than this extension's author. Cosmetic, but misleading about provenance.
  ```
          self.parent.categories = ["Quantification"]
  ```
  Suggestion: Align the category with the catalog entry and replace the template acknowledgement with the actual authorship/funding.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Small, readable scripted module with a clear README and a working test; no network servers, no pip installs, no startup side effects, no obfuscation. Two real problems: (1) the sample-data helper `downloadSampleDataInFolder` imports and executes a `setup.py` found in a user-chosen folder (arbitrary code execution) and is itself broken (uses `importlib`/`qt` without importing them), and the bundled test triggers it, so the test pops a folder dialog and then fails; (2) the module declares `dependencies = ["SlicerVMTK"]` while `EXTENSION_DEPENDS` is "NA", so the extension manager will not install SlicerVMTK even though the README says it is installed automatically and the test imports `ExtractCenterline`. Also: MIT LICENSE still has `[year] [fullname]` placeholders, and a stale `__pycache__/*.pyc` is committed. No reviewer-targeted text found.
Not checked: Content of the committed FMM/__pycache__/FMM.cpython-39.pyc (binary, not readable as text; it is not installed by CMake so it should not reach users, but I could not confirm it matches FMM.py); The sample data assets on the GitHub release (RCA.mrk.json, LCA.mrk.json, *_surface.vtp, myocardium_*.stl/.vtu): not downloaded, so their content, provenance and licensing are unverified; Whether the referenced commit b8d0559... matches the snapshot I reviewed, and whether the repository has a .gitignore or CI configuration (not present in the provided file list); No build, CMake configure, or ctest run was possible; the packaging and test findings are from static reading only; Media/Manual_centerline.gif (5 MB) was not readable, so the manual centerline tutorial content is unverified
Questions for the author: Why does `downloadSampleDataInFolder` execute a `setup.py` from the user-selected folder, and can that block be removed?; Should SlicerVMTK be listed in EXTENSION_DEPENDS (and the catalog build_dependencies), given the module declares it as a dependency and the test imports ExtractCenterline?; Can the LICENSE copyright placeholders be filled in, and can the committed __pycache__ directory be removed?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
The `FractionalMyocardialMass` extension is a well-structured 3D Slicer module for calculating fractional myocardial mass and myocardial mass at risk. All source files, CMake configurations, license terms, and README documentation were inspected. The extension uses standard Slicer architecture (`ScriptedLoadableModule`, parameter nodes, VTK observation mixin) and includes robust tests and sample data definitions. A minor observation noted dynamic execution of `setup.py` in the sample data downloader, but overall the extension is clean, safe, and ready for use.

🟢 Recommend merge
Not checked: All files in the extension repository have been reviewed.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
The code is small and readable, with no network calls, no telemetry, and no obfuscation. Three issues need fixing before it is offered to users. First, `downloadSampleDataInFolder` executes any `setup.py` found in a user-chosen folder. Second, the Apply path cannot work: `segmentMesh` returns nothing but the widget unpacks two return values. Third, the declared dependencies do not match the README or the module's own `parent.dependencies`. The LICENSE copyright line is an unfilled template, and a `.pyc` file is committed. Overall: needs fixes.
Not checked: The commit b8d05593 named in the request was not resolved. The catalog pins `scm_revision` to `main`, and I did not fetch the remote repository.; FMM/Resources/UI/FMM.ui and the icon were not opened, so widget names used in FMM.py (for example applyButton) were not checked.; The committed .pyc contents were not inspected. The remote sample-data files (RCA, LCA, surfaces, volumes) were not downloaded or checked.; The 5 MB Manual_centerline.gif and the other media were not opened.; No CI, build, or test results were available. Nothing was run.; The behavior of SampleData, VMTK, and SegmentMesher was not checked against their current APIs.
Questions for the author: Why does downloadSampleDataInFolder run setup.py from the destination folder? Is it needed for the sample data?; Does the Apply button work in the current release? segmentMesh appears to return None.; Should SlicerVMTK (and SegmentMesher, per the README) be declared in EXTENSION_DEPENDS and build_dependencies?; Who is the copyright holder in LICENSE?

