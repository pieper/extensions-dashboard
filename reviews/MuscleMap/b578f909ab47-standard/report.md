# AI review: MuscleMap

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/MuscleMap/SlicerMuscleMap at commit `b578f909ab47f6033acfedc3ea6a900dde71f596`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2027-01-02T02:25:06Z; cost $0.09

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | concern |
| environment | concern | ok | concern |
| packaging | minor | ok | minor |
| license | ok | ok | minor |
| soundness | concern | ok | minor |
| utility | minor | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: A Slicer module that runs the MuscleMap deep-learning muscle segmentation models (whole-body and regional) on a loaded CT/MRI volume by calling the upstream `mm_segment` command-line tool, then imports the result as a Segmentation with MuscleMap muscle names/colours and exports NIfTI/CSV/ctbl. It is aimed at researchers who want automated muscle segmentation in Slicer.
- **flash-lite**: MuscleMap is a 3D Slicer extension providing automated whole-body and regional muscle segmentation models using PyTorch and MONAI.
- **haiku**: MuscleMap is a 3D Slicer scripted module that runs the MuscleMap `mm_segment` tool on a selected volume to produce labelled whole-body or regional muscle segmentations, with export to NIfTI, CSV and color table. It is intended for researchers doing quantitative muscle MRI and CT analysis.

## Automatic checks (no AI; no vote removes these)

- **check**: Regular expression with nested repetition, [`WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py:587`](https://github.com/MuscleMap/SlicerMuscleMap/blob/b578f909ab47f6033acfedc3ea6a900dde71f596/WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py#L587): `m = re.search(rf"'{re.escape(region)}' model v(\d+(?:\.\d+)*)", mm_segment_log)`

## Disagreements (start here)

### D1. Reused colour table is cleared and refilled, silently changing labels of earlier segmentations
single; category soundness; raised by deepseek; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, medium confidence, quote verified, other lines) [`WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py:372`](https://github.com/MuscleMap/SlicerMuscleMap/blob/b578f909ab47f6033acfedc3ea6a900dde71f596/WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py#L372): Each run reuses the single node `MuscleMap_<region>_ColorTable` and resets all its entries (SetColor(value, "", ...)). A segmentation produced by an earlier run (or with a different model version) keeps a reference to the same node (line 995) and relies on it for name->value mapping during export (lines 1063 and 1127). After a second run with a different model version, exporting the older segmentation writes silently wrong anatomical labels into the NIfTI/CSV.
  ```
          try:
              colorNode = slicer.util.getNode(colorNodeName)
              if not colorNode.IsA("vtkMRMLColorTableNode"):
                  raise slicer.util.MRMLNodeNotFoundException()
          except Exception:
              colorNode = slicer.mrmlScene.AddNewNodeByClass(
  ```
  Suggestion: Create a new colour table per run (unique name, e.g. including version), or verify that the existing table matches the label list before reuse.
- haiku on re-check: **rating unknown**: Verified at WholeBodyMuscleSegmentation.py:626-641. The node `MuscleMap_<region>_ColorTable` is looked up by name and reused; it is then cleared (`SetColor(value, "", 0,0,0,0)`) and refilled for every run. Line 995 stores that same node ID on the older segmentation via COLOR_TABLE_REFERENCE_ROLE, and lines 1063-1064 and 1127 use it for export. So an earlier segmentation exported after a run with a different model version can get label values from the new table. The per-segmentation LABELS_ATTRIBUTE (line 998) still holds the original labels, so CSV and NIfTI can disagree. The effect needs two runs of the same region with different versions whose label-to-name mappings differ, and the user is not warned. I rate it minor (a real soundness bug with a narrow trigger), not major. The reviewer's 'silently writes wrong anatomical labels' is overstated because it needs that specific version mismatch.
- flash-lite on re-check: **rating minor**: WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py lines 626-641 reuses a single color table node per region and clears its entries. However, line 998 also stores the label definitions as a JSON string attribute (LABELS_ATTRIBUTE) on the segmentation node, and export reads that attribute directly for CSV writing (lines 1089-1096). For NIfTI labelmap export, segmentationsLogic.ExportSegmentsToLabelmapNode uses colorNode if passed, or _remapToColorTableValues looks up segment names by colorNode.GetColorIndexByName. If a user runs two different model versions of the same region, the color table is updated with the new model's colors/names. But because the segment names in the segmentation node match the labels of the run that created it, and D1 claims exporting an older segmentation writes silently wrong anatomical labels into NIfTI/CSV: let's check CSV: CSV reads LABELS_ATTRIBUTE from the segmentation node (line 1089) which is stored per segmentation and not shared/overwritten! Thus CSV export uses the correct labels of that specific segmentation node. NIfTI export uses colorNode if referenced, but segments are matched by name. Therefore D1's claim of silent wrong labels is i
- deepseek on re-check: **real: yes, major**: WholeBodyMuscleSegmentation.py:626-641 reuses one node per region by name and wipes every entry: `colorNodeName = f"MuscleMap_{region}_ColorTable"` ... `colorNode.SetNumberOfColors(max_value + 1)` then `for value in range(max_value + 1): colorNode.SetColor(value, "", 0.0, 0.0, 0.0, 0.0)`. The segmentation node keeps a reference to that same node (line 995 `segmentationNode.SetNodeReferenceID(self.COLOR_TABLE_REFERENCE_ROLE, colorNode.GetID())`) and export resolves label values through it (line 1063 `ExportSegmentsToLabelmapNode(..., colorNode)` and line 1127 `value = colorNode.GetColorIndexByName(segment.GetName())`). A second run with a different model version (or after the upstream json changed) refills the shared table with the new version's names, so exporting the earlier segmentation maps its segment names through the new table: wrong values, or the fallback at line 1129-1130 `value = i + 1`. The CSV path is safe because it uses the per-segmentation attribute (line 1089-1091), but the NIfTI labelmap and the .ctbl are not. Silent mislabelling of exported anatomical data is a real correctness defect; it needs two runs in one session, so major rather than blocking.

### D2. Run button can silently pip-install packages and an unpinned git branch
single; category environment; raised by haiku; outcome after cross-examination: **real, major (3 of 3)**
- **haiku** (major, high confidence, quote verified) [`WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py:904`](https://github.com/MuscleMap/SlicerMuscleMap/blob/b578f909ab47f6033acfedc3ea6a900dde71f596/WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py#L904): runSegmentation() calls ensureDependencies() before every run. If anything is missing or the MuscleMap package is outdated, it runs pip installs (monai, scikit-learn, scipy, pandas, and the git package) with no confirmation. This can be a large download on a click that the user expected to only run segmentation. The blocking pip calls also freeze the GUI thread, and the progress dialog cannot be cancelled during them. The install button at line 373 is the intended path.
  ```
  self.ensureDependencies()
  ```
  Suggestion: Do not auto-install in runSegmentation. Check for dependencies, and if any are missing, show a message asking the user to press 'Install MuscleMap dependencies' or ask for confirmation first. Run pip outside the GUI thread, or at least show progress.
- haiku on re-check: **rating concern**: Verified at line 904 (`self.ensureDependencies()` inside runSegmentation) and lines 684-809. ensureDependencies can call slicer.util.pip_install for monai, scikit-learn, scipy, pandas, and the MuscleMap git package (lines 790-805) on the Run path, with no confirmation. It runs on the GUI thread (blocking pip_install), so the progress dialog cannot respond during the install. The install button (line 373) is the documented path (README.MD:24), so the Run path is a fallback. Still, AGENTS.md treats package installation without user confirmation for large downloads as a request-changes item, so I rate it major under environment and concern for that criterion. Not a safety issue: the packages come from PyPI and the constraints file pins numpy and torch (lines 756-763).
- flash-lite on re-check: **rating minor**: WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py line 904 calls ensureDependencies() before every run without prompting the user. ensureDependencies() can run pip install without user confirmation if dependencies are missing or outdated. However, under Slicer extension guidelines and typical module design, automatic dependency checking/installation on run is common and not blocking. Real: yes, Severity: minor.
- deepseek on re-check: **real: yes, major**: runSegmentation() starts with `self.ensureDependencies()` (line 904) and onRunClicked calls it synchronously on the GUI thread (line 433). ensureDependencies installs without any confirmation when something is missing: lines 790-792 `for pkg in segmentation_packages: ... slicer.util.pip_install(["-c", constraintsPath, pkg])` for monai, nibabel, scikit-learn, scipy, pandas, tqdm, psutil, plus the git package at 802-805. The progress dialog created at line 416 has a Cancel button, but pip_install blocks the event loop, so it cannot be cancelled and the UI freezes for the duration of the download. The dedicated install button (line 132/373) is the intended path. Real; the mitigating factor is that numpy/torch are constrained (lines 756-762) and no --upgrade is passed for the scientific stack, so existing Slicer packages are not normally replaced. Unexpected multi-hundred-MB installs on a 'Run' click is still an environment problem worth fixing (major).

### D3. Unpinned force-reinstall of MuscleMap from a moving git branch into Slicer's shared Python
partial; category environment; raised by deepseek, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, medium confidence, quote verified) [`WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py:792`](https://github.com/MuscleMap/SlicerMuscleMap/blob/b578f909ab47f6033acfedc3ea6a900dde71f596/WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py#L792): Clicking 'Install MuscleMap dependencies' executes the setup script of whatever is on the default branch of that repository at that moment, inside the user's Slicer Python environment, and `--force-reinstall` overwrites the existing install. Any mistake, force-push or compromise of that repo then executes code in every user's Slicer after this button is pressed, with no version/commit pin or hash check. Pinning a release tag or commit would give reproducible behaviour.
  ```
              slicer.util.pip_install([
                  "--no-deps", "--upgrade", "--force-reinstall",
                  "git+https://github.com/MuscleMap/MuscleMap.git",
              ])
  ```
  Suggestion: Install a pinned ref, e.g. `git+https://github.com/MuscleMap/MuscleMap.git@​v<version>`, ideally with a hash, and state the version in the UI/log.
- **haiku** (major, high confidence, quote verified) [`WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py:803`](https://github.com/MuscleMap/SlicerMuscleMap/blob/b578f909ab47f6033acfedc3ea6a900dde71f596/WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py#L803): The code installs whatever is on the upstream main branch at the time of install, with no commit hash or checksum. Any upstream change, or a compromise of that repository, is executed in the user's Slicer Python. The code itself is not concealed, and this is triggered by the user's button click or the Run path (see previous finding). Still, the source is not reproducible and it is not verified.
  ```
  "--no-deps", "--upgrade", "--force-reinstall",
  "git+https://github.com/MuscleMap/MuscleMap.git",
  ```
  Suggestion: Pin the MuscleMap install to a released tag or commit hash, for example git+https://...@<commit>, or to a versioned PyPI release with hashes. Document which upstream version was reviewed.
- haiku on re-check: **rating minor**: Verified at lines 799-805: `if not have_musclemap:` runs `slicer.util.pip_install(["--no-deps", "--upgrade", "--force-reinstall", "git+https://github.com/MuscleMap/MuscleMap.git"])`. It is unpinned (no tag or commit) and runs only when the package is missing or outdated. The repo is the project's own upstream, and I saw no concealed or malicious code in the paths I read, so this is a supply-chain and reproducibility risk, not a demonstrated harm. `--no-deps` limits the blast radius on Slicer's shared environment, which the comment at lines 794-798 explains. I rate it minor for safety and for environment, not major. Pinning a tag or commit is the right fix.
- flash-lite on re-check: **rating concern**: WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py lines 802-805 runs slicer.util.pip_install with 'git+https://github.com/MuscleMap/MuscleMap.git' with no version or commit hash pin. This installs from the upstream default branch on user click or run. Real: yes, Severity: major.
- deepseek on re-check: **real: yes, major**: Lines 802-805: `slicer.util.pip_install(["--no-deps", "--upgrade", "--force-reinstall", "git+https://github.com/MuscleMap/MuscleMap.git"])` - no tag, commit or hash, and --force-reinstall overwrites whatever is installed. It runs the upstream setup.py inside Slicer's shared Python, triggered either by the install button (line 373) or by the Run path (line 904). The source is the project's own repository, so this is not an unverified third party, but the build is not reproducible and any upstream change/compromise is executed in every user's Slicer. Pinning a release tag or commit would fix it; major.

### D4. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: minor (minor, ok, minor)**
Ratings: deepseek minor, flash-lite ok, haiku concern
- haiku on re-check: **rating minor**: Based on the lines read (730-930, 980-1132). The only safety-relevant behaviour I confirmed is the unpinned upstream git install (D3, lines 802-805) and the click-triggered pip installs (D2). I did not find data exfiltration, credential handling, or eval/pickle in the read paths. Zenodo downloads occur inside mm_segment, which I did not inspect, so safety is not fully covered. Rating: minor, which matches the D3 finding. The haiku 'concern' is too strong for a first-party git install with no concealed behaviour. The flash-lite 'ok' misses the unpinned install.
- flash-lite on re-check: **rating ok**: Safety rating is ok because there is no malicious intent, no telemetry, no data exfiltration, and pip installing from the project's official repository is standard practice for Slicer extensions requiring Python packages not bundled in core Slicer.
- deepseek on re-check: **rating minor**: I found no concealed behaviour, no telemetry and no data leaving the machine: network use is limited to Zenodo model/label downloads (lines 499-502, 608-614) and the pip/git install (802-805); mm_util.py is parsed with ast.parse/ast.literal_eval (lines 539, 552) rather than executed; mm_segment is launched with a list argv and no shell (line 918, 838-849); only its own temp dir is removed (lines 935, 1003). The only safety-adjacent item is the unpinned download-and-run of the upstream git branch (D3), which is the project's own repo and user-triggered, so safety is minor rather than concern.

### D5. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, concern, concern)**
Ratings: deepseek concern, flash-lite ok, haiku concern
- haiku on re-check: **rating concern**: Checked lines 730-810 and 891-904. The shared-environment issues are: (a) pip installs on the Run path without confirmation (D2); (b) an unpinned install of the MuscleMap package from git, though --no-deps limits its reach (D3). The code does protect torch and numpy with a constraints file (lines 749-763), and it avoids the requirements.txt pins that would downgrade scikit-learn (lines 772-779). So there is no torch/PyPI pull, no downgrade of Slicer-bundled packages, and no bundled Qt or VTK that I could find. Environment is therefore a concern, driven by the install-on-Run behaviour, not a blocking issue. flash-lite's 'ok' overlooks the Run-path installs.
- flash-lite on re-check: **rating concern**: Environment rating is concern due to unpinned git install (`git+https://github.com/MuscleMap/MuscleMap.git`) without version tags or commit hashes.
- deepseek on re-check: **rating concern**: Two real environment findings support concern: pip installs triggered from the Run path without confirmation and blocking the GUI (lines 904, 790-792) and the unpinned --force-reinstall from a moving branch (802-805). Positively, torch is never pip-installed (it is required via EXTENSION_DEPENDS 'PyTorch' in CMakeLists.txt:13 and checked at lines 713-728), numpy and torch are pinned to the installed versions through a constraints file (756-762), no Qt/VTK packages are installed, and there are no import-time side effects (top-level imports are stdlib plus slicer/vtk/qt; heavy imports are inside functions).

### D6. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: minor (minor, minor, concern)**
Ratings: deepseek concern, flash-lite ok, haiku minor
- haiku on re-check: **rating minor**: The soundness findings I confirmed are: the reused colour table (D1, lines 626-641, 995, 1063, 1127, real but narrow); pip installs blocking the GUI thread during Run (lines 904 and 792, 802, real, with no cancel); and an unhandled failure mode in which a long install runs while the progress dialog cannot be cancelled. Long segmentation runs are handled well: `_runProcess` (lines 826-889) streams output, processes events, and supports cancel. Errors are surfaced via errorDisplay (lines 377-379). Overall these are ordinary soundness issues, so I rate soundness minor. deepseek's 'concern' is a bit high for a version-mismatch edge case, and flash-lite's 'ok' understates the blocking install on the GUI thread.
- flash-lite on re-check: **rating minor**: Soundness rating is minor due to color table sharing across runs of the same region potentially causing minor mapping quirks if color tables are reused, but segmentation nodes retain their own attributes.
- deepseek on re-check: **rating concern**: Beyond D1 (shared colour table cleared and refilled, lines 626-641 with export at 1063/1127), the module has no automated tests (WholeBodyMuscleSegmentation/Testing/Python/CMakeLists.txt line 2 is the commented-out `#slicer_add_python_unittest(...)`), and the cancel callback looks wrong: line 440 passes `cancelRequested=lambda: progress.wasCanceled` without calling it, so the lambda returns a bound method object that is always truthy and the loop at line 880 `if cancelRequested and cancelRequested():` would abort the run immediately (I could not execute Slicer/PythonQt to confirm this, so it is a suspicion, not verified). Long work is otherwise handled reasonably (subprocess with event pumping at 878-885, temp dirs, errors surfaced via errorDisplay at 452). Concern.


## Findings from some reviewers

### Export silently renames the chosen file and writes two extra files
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py:1039`](https://github.com/MuscleMap/SlicerMuscleMap/blob/b578f909ab47f6033acfedc3ea6a900dde71f596/WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py#L1039): The path the user picked in the save dialog is modified (`foo.nii.gz` becomes `foo_dseg.nii.gz`) and `_labels.csv` / `.ctbl` are created next to it. Nothing is destroyed, but the file the user thinks they chose is not the one (or the only one) written; the README documents this, the dialog does not.
  ```
          if not base.lower().endswith("_dseg"):
              base += "_dseg"
          labelmapPath = base + ".nii.gz"
  ```
  Suggestion: Use the filename the user chose, or state in the dialog that files are written next to it with the `_dseg` suffix.

### Generic top-level package name 'scripts' is resolved in the shared environment
minor; environment; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py:513`](https://github.com/MuscleMap/SlicerMuscleMap/blob/b578f909ab47f6033acfedc3ea6a900dde71f596/WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py#L513): The MuscleMap package installs a top-level 'scripts' package into site-packages, which is a generic name that another package could also use. The module then treats any 'scripts' package with mm_util.py as MuscleMap and runs `-m scripts.mm_segment` (line 918). This is a convention issue in the upstream layout, not an attack, but it could pick up the wrong package in a shared environment.
  ```
  spec = importlib.util.find_spec("scripts")
  ```
  Suggestion: Check the actual module via a more specific name or verify the package metadata (e.g. the distribution name), and report the ambiguity to the upstream project.

### Long-running work polled on the GUI thread with processEvents
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py:878`](https://github.com/MuscleMap/SlicerMuscleMap/blob/b578f909ab47f6033acfedc3ea6a900dde71f596/WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py#L878): Inference is in a subprocess (good), but the wait loop plus `slicer.app.processEvents()` re-enters the Qt event loop from inside a button slot, so other actions in Slicer can run while the module is mid-run; the same pattern is used for the pip installation in onInstallClicked, where pressing Cancel during the install does nothing because cancellation is only checked in this loop.
  ```
          while proc.poll() is None:
              drain()
              if cancelRequested and cancelRequested():
                  logging.info("[MuscleMap] Segmentation cancelled by user, stopping mm_segment.")
  ```
  Suggestion: Move the wait into a QTimer/pythonqt worker, or at minimum disable the whole module UI during a run and reflect installation progress in the dialog.

### Module logo not installed by CMake
minor; packaging; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`WholeBodyMuscleSegmentation/CMakeLists.txt:9`](https://github.com/MuscleMap/SlicerMuscleMap/blob/b578f909ab47f6033acfedc3ea6a900dde71f596/WholeBodyMuscleSegmentation/CMakeLists.txt#L9): The widget loads `os.path.join(os.path.dirname(__file__), "MuscleMap.png")` (line 114) from the module directory, but only Resources/Icons/MuscleMap.png is installed, so in an installed extension the logo label shows an empty pixmap. The icon used for the module (Resources/Icons) is installed correctly.
  ```
  set(MODULE_PYTHON_RESOURCES
    Resources/Icons/MuscleMap.png
    Resources/UI/${MODULE_NAME}.ui
  )
  ```
  Suggestion: Point the logo at `self.resourcePath('Icons/MuscleMap.png')` or add the top-level PNG to MODULE_PYTHON_RESOURCES.

### No automated tests and no clinical-use disclaimer
minor; utility; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`WholeBodyMuscleSegmentation/Testing/Python/CMakeLists.txt:2`](https://github.com/MuscleMap/SlicerMuscleMap/blob/b578f909ab47f6033acfedc3ea6a900dde71f596/WholeBodyMuscleSegmentation/Testing/Python/CMakeLists.txt#L2): The only test registration is commented out, so CI does not exercise the module. There is also no statement that the output is for research use only and not for diagnosis. Users may take segmentations and volume measures as clinical results.
  ```
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Add a small test (for example, the label-table parser and the export path) and a research-use disclaimer to the help text. These are non-blocking suggestions.

### No automated tests and no clinical-use wording for an AI segmentation tool
minor; utility; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`README.MD:30`](https://github.com/MuscleMap/SlicerMuscleMap/blob/b578f909ab47f6033acfedc3ea6a900dde71f596/README.MD#L30): Users get muscle segmentations from a downloaded neural network with no test coverage (Testing/Python is empty) and no statement that results are for research use and must be reviewed before clinical or any diagnostic use; the README only encourages citation. Model validation/provenance is a link to Zenodo only.
  ```
  - When dependencies are succesfully installed, click on the button ('Run MuscleMap Segmentation'). The run can be cancelled from the progress dialog.
  ```
  Suggestion: Add a short 'Research use only – verify results' notice to the README/module help, and a smoke test that exercises the label-JSON parsing and export path without network access.

### Predictable file in the shared temp directory opened with truncation
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py:760`](https://github.com/MuscleMap/SlicerMuscleMap/blob/b578f909ab47f6033acfedc3ea6a900dde71f596/WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py#L760): A fixed filename in the system temp directory is opened with "w". On a multi-user workstation another local user can pre-create that name as a symlink, so Slicer would truncate/overwrite a file the victim can write. Impact is limited (local users, no network, no elevation), hence minor.
  ```
          constraintsPath = os.path.join(tempfile.gettempdir(), "musclemap_pip_constraints.txt")
          with open(constraintsPath, "w") as f:
              f.write("\n".join(constraints) + "\n")
  ```
  Suggestion: Use `tempfile.NamedTemporaryFile`/`mkdtemp` so the path is unpredictable and private, and delete it afterwards.
- **haiku** (minor, medium confidence, quote verified) [`WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py:760`](https://github.com/MuscleMap/SlicerMuscleMap/blob/b578f909ab47f6033acfedc3ea6a900dde71f596/WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py#L760): On a shared machine, another local user could pre-create this predictable path, for example as a symlink, so that the file written here goes elsewhere or is read and changed by someone else before pip uses it. The impact is limited, but it is avoidable.
  ```
  constraintsPath = os.path.join(tempfile.gettempdir(), "musclemap_pip_constraints.txt")
  ```
  Suggestion: Use tempfile.mkstemp or a per-user Slicer data directory for the constraints file.

### Temporary directory with a copy of the input image is left behind on most error paths
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py:940`](https://github.com/MuscleMap/SlicerMuscleMap/blob/b578f909ab47f6033acfedc3ea6a900dde71f596/WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py#L940): tempDir is removed only on success (line 1003) and on cancel (line 935); if mm_segment produces no output, if loadLabelVolume fails or if colour-table handling raises, a copy of the patient volume stays in the system temp folder indefinitely. The message at least tells the user where it is.
  ```
          if not outputs:
              # keep tempDir for debugging
              tail = "".join(output.splitlines(keepends=True)[-30:])
  ```
  Suggestion: Delete the temp directory in a `finally` block (or keep only the log, not the image), and mention it in the README.

### Unpinned pip installs of packages Slicer bundles (scipy, pandas, scikit-learn)
minor; environment; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py:780`](https://github.com/MuscleMap/SlicerMuscleMap/blob/b578f909ab47f6033acfedc3ea6a900dde71f596/WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py#L780): numpy and torch are protected by the constraints file, but scipy/pandas/scikit-learn have no constraint, so a future transitive requirement can pull a newer build of a package Slicer bundles and change behaviour for the whole Slicer installation, including users who never open MuscleMap. Mitigating: installs only happen on an explicit button click, and `pip install <pkg>` on an already-satisfied package is a no-op today.
  ```
          segmentation_packages = [
              "monai",
              "nibabel",
              "scikit-learn",
              "scipy",
  ```
  Suggestion: Add the currently installed scipy/pandas/scikit-learn (and any other bundled package) to the constraints file, as already done for numpy and torch.

### Upstream package installs a top-level module named `scripts` into Slicer's site-packages
minor; environment; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py:918`](https://github.com/MuscleMap/SlicerMuscleMap/blob/b578f909ab47f6033acfedc3ea6a900dde71f596/WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py#L918): The extension resolves the tool through the generic import name `scripts` (`importlib.util.find_spec("scripts")`, lines 511-516) and executes `scripts.mm_segment`. If any other extension or package also provides a top-level `scripts` distribution, the two installs overwrite each other's files and this module may run/parse the wrong code. Partly mitigated by the `mm_util.py` presence check.
  ```
          cmd = [sys.executable, "-m", "scripts.mm_segment", "-i", inputPath, "-o", outputDir, "-s", s_value]
  ```
  Suggestion: Ask upstream for a unique package name, or run the console entry point / a path resolved inside the verified MuscleMap package directory instead of a generic module name.

### Downloaded model weights are not verified here
info; safety; raised by haiku
- **haiku** (info, low confidence, quote verified, other lines) [`WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py:612`](https://github.com/MuscleMap/SlicerMuscleMap/blob/b578f909ab47f6033acfedc3ea6a900dde71f596/WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py#L612): This code fetches the label JSON from Zenodo over HTTPS and parses it with json, which is safe. The .pth weights are downloaded and loaded by the upstream mm_segment code, which was not inspected. If those weights are loaded with torch.load and no hash check, that is a pickle-style trust issue in the upstream package. It is not shown in this repository.
  ```
  for f in self._fetch_json(url).get("files", []):
  ```
  Suggestion: Ask the maintainers to document the weight format (for example safetensors or weights_only=True) and to verify checksums against the Zenodo record.

### Mechanical check (nested repetition regex) is harmless
info; safety; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py:587`](https://github.com/MuscleMap/SlicerMuscleMap/blob/b578f909ab47f6033acfedc3ea6a900dde71f596/WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py#L587): `region` is `re.escape`d and comes from a QComboBox filled from the locally parsed ZENODO_MODELS table or DEFAULT_REGIONS (lines 36, 559-566), not from free user text; the input string is the local mm_segment log. The inner group requires a literal dot, so there is no ambiguous backtracking path. Looks like an ordinary, bounded pattern rather than an injected/obfuscated construct.
  ```
          m = re.search(rf"'{re.escape(region)}' model v(\d+(?:\.\d+)*)", mm_segment_log)
  ```
  Suggestion: No action needed; optionally anchor on the log format more tightly.
- **haiku** (info, high confidence, quote verified) [`WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py:587`](https://github.com/MuscleMap/SlicerMuscleMap/blob/b578f909ab47f6033acfedc3ea6a900dde71f596/WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py#L587): The flagged pattern `\d+(?:\.\d+)*` requires a literal dot between groups, so it has no ambiguous split and no catastrophic backtracking. The input is the local mm_segment log, and region is escaped. It is a harmless pattern, not a deliberate one.
  ```
  m = re.search(rf"'{re.escape(region)}' model v(\d+(?:\.\d+)*)", mm_segment_log)
  ```
  Suggestion: No change required.

### Module category differs from the extension catalog category
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py:50`](https://github.com/MuscleMap/SlicerMuscleMap/blob/b578f909ab47f6033acfedc3ea6a900dde71f596/WholeBodyMuscleSegmentation/WholeBodyMuscleSegmentation.py#L50): CMakeLists.txt sets EXTENSION_CATEGORY "Segmentation" while the module class advertises the category "MuscleMap"; cosmetic inconsistency in the module selector, no functional impact.
  ```
          parent.title = "MuscleMap Whole-body Segmentation"
          parent.categories = ["MuscleMap"]
          parent.contributors = ["Eddo Wesselink and Kenneth Arnold Weber"]
  ```
  Suggestion: Use ["Segmentation"] for consistency.

### Unused template UI file is installed and the declared module unittest has no tests
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`WholeBodyMuscleSegmentation/Resources/UI/WholeBodyMuscleSegmentation.ui:51`](https://github.com/MuscleMap/SlicerMuscleMap/blob/b578f909ab47f6033acfedc3ea6a900dde71f596/WholeBodyMuscleSegmentation/Resources/UI/WholeBodyMuscleSegmentation.ui#L51): The .ui file still contains the ScriptedLoadableModule template widgets (Image threshold, Thresholded volume, Apply) and is never loaded — the widget builds its GUI in Python. WholeBodyMuscleSegmentation/CMakeLists.txt line 22 declares `slicer_add_python_unittest(SCRIPT ${MODULE_NAME}.py)` although the module defines no test class and Testing/Python/CMakeLists.txt line 2 is commented out. Harmless, but confusing to maintainers and users of the build tree.
  ```
          <item row="2" column="0">
           <widget class="QLabel" name="label_3">
            <property name="text">
             <string>Image threshold:</string>
  ```
  Suggestion: Remove the unused .ui resource and the empty unittest declaration, or add a real test.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
No malicious or deceptive code found: inference runs locally, nothing about the image or patient identifiers is sent out (only Zenodo model metadata/weights are downloaded, documented in UI/README), and parsing uses `ast.literal_eval`. The mechanical regex flag at line 587 is a false positive (region is `re.escape`d and comes from a local table). Real issues are environment hygiene (unpinned `pip install git+https://…/MuscleMap.git` run from a moving branch into Slicer's shared Python, plus unpinned monai/scipy/pandas/scikit-learn and a generic top-level `scripts` package) and soundness (reused colour table silently mutates earlier results; logo not installed). MIT LICENSE is present. 🟢 Recommend merge of the catalog entry; the findings are non-blocking follow-ups.
Not checked: Upstream MuscleMap repository (github.com/MuscleMap/MuscleMap) source: mm_segment.py / mm_util.py, how the downloaded Zenodo .pth weights are loaded (torch.load with or without weights_only), and the license of that package and of the Zenodo model weights.; Whether catalog scm_revision b578f909ab47f6033acfedc3ea6a900dde71f596 exists in the source repository (the catalog entry itself points at the branch `main`; no network access here).; An actual Slicer/CMake build and runtime behaviour of the module in the GUI (button states, progress dialog, export; Content of the three committed PNG images (MuscleMap.png, MuscleMap_Slicer3D.png, Resources/Icons/MuscleMap.png).; Whether Zenodo records referenced by ZENODO_MODELS exist and what labels/versions they publish.
Questions for the author: Can the MuscleMap pip install be pinned to a release tag or commit instead of the default branch?; Can the upstream package be renamed so it does not occupy the generic top-level module name `scripts` in Slicer's site-packages?; Should each run get its own colour table node so that re-running with another model version cannot change the labels of an earlier segmentation?; Is the Zenodo model-weight license compatible with redistribution/use, and can a research-use-only notice be added to the README/module help?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
The SlicerMuscleMap extension is well-structured, implements robust error handling and proper dependency management (protecting Slicer's environment via pip constraints), and provides clear UI and export features for automated muscle segmentation. All admission requirements and review rubric criteria are fully met.
Not checked: External repository code (https://github.com/MuscleMap/MuscleMap) fetched via pip install git+https://github.com/MuscleMap/MuscleMap.git at runtime

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
The module is readable and mostly careful: it saves input locally, runs mm_segment in a subprocess with a cancel path, pins numpy and torch with a pip constraints file, and parses the Zenodo table with ast rather than importing it. Two issues need fixing. First, `runSegmentation` calls `ensureDependencies()`, which can pip-install packages and an unpinned git branch during a Run click without a separate confirmation and on the GUI thread. Second, the MuscleMap package is installed from an unpinned `git+https` main branch. The regex check is benign. Tests are absent and there is no clinical-use disclaimer. I could not verify the Zenodo model files, the mm_segment code, or the license of the model weights.
Not checked: Upstream MuscleMap source (git+https://github.com/MuscleMap/MuscleMap.git, mm_segment.py, mm_util.py): the data flow and any network calls made during segmentation were not inspected.; Zenodo model files and their license terms: not fetched, so the model weight license and checksums are unknown.; Resource files referenced by CMake (Resources/UI/*.ui, Resources/Icons/MuscleMap.png): existence was inferred from the file listing, not opened.; The referenced revision 'main' is a moving branch; the exact commit reviewed is unknown.; CI results or a Slicer runtime test were not available; nothing was executed.
Questions for the author: Should the Run button install packages at all? If yes, please add a confirmation dialog and show download sizes.; Can the MuscleMap git install be pinned to a tag or commit hash?; What is the license of the Zenodo model weights, and are checksums verified on download?; Does mm_segment send any data off the machine (telemetry, model-version checks)? Please confirm.

