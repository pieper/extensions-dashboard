# AI review: Pictologics

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/martonkolossvary/SlicerPictologics at commit `b7da78c49527f987996fbe96c003088da77b9c2b`
- Context: pull request 2435 to the Extensions Index
- Panel: full (Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`), GPT-6.1 Terra (`openai/gpt-6.1-terra`), Gemini 4 Argon (`google/gemini-4-argon`))
- Reviewed 2026-12-09T06:12:35Z; cost $2.50
- Could not read the submission of claude (a garbled tool call), so its ratings and findings are missing; its answers when re-checking disagreements are still used.

## Overall

| Criterion | claude | gemini | gpt |
|---|---|---|---|
| safety | unknown | ok | blocking |
| environment | unknown | minor | ok |
| packaging | unknown | ok | unknown |
| license | unknown | ok | unknown |
| soundness | unknown | ok | minor |
| utility | unknown | ok | ok |
| **overall** | minor issues | no concerns | needs fixes |

## What each reviewer says the extension does

- **claude**: Pictologics is a Slicer extension that runs radiomics feature extraction on volumes and segmentations using the PyPI Pictologics package. It gives a GUI module plus a scripted CLI worker, batch mode, result tables and export with provenance, for researchers.
- **gemini**: Pictologics is a 3D Slicer extension for researchers to extract IBSI-compliant radiomic features (intensity, morphology, and texture) from 3D scalar volumes and segmentations using the Pictologics Python library. It provides interactive configuration, batch study processing, provenance tracking, and CSV/JSON export while running computations in an isolated background CLI worker.
- **gpt**: Pictologics extracts radiomic image-intensity, shape, and texture features from 3D images and segmented regions. It lets researchers configure extraction, review results and provenance, and export them from 3D Slicer.

## Disagreements (start here)

### D1. CSV exports silently overwrite unselected companion files
single; category safety; raised by gpt; outcome after cross-examination: **real, minor (3 of 3)**
- **gpt** (blocking, high confidence, quote verified) [`PictologicsSlicer/PictologicsSlicer.py:3862`](https://github.com/martonkolossvary/SlicerPictologics/blob/b7da78c49527f987996fbe96c003088da77b9c2b/PictologicsSlicer/PictologicsSlicer.py#L3862): When a user exports a new features.csv, the export also publishes features_catalog.csv and features.provenance.json. The save dialog only selects the main file, while export_file_set replaces any existing companion files without asking; unrelated existing files with those names can therefore be destroyed even if the selected CSV did not previously exist.
  ```
              # eigenradiomics finds features_catalog.csv next to features.csv. Always
              # write it, so that an empty catalog replaces the one of an older export.
              dictionaryPath = stagedPath.with_name(f"{stagedPath.stem}_catalog.csv")
              self._atomicWriteCSV(
                  dictionaryPath,
  ```
  Suggestion: Determine every output path before publication, show all existing files that would be replaced, and require explicit confirmation or choose nonconflicting names.
- claude on re-check: **real: yes, minor**: The behavior is real. PictologicsSlicer.py:3849-3873 writes `<stem>.provenance.json` and `<stem>_catalog.csv` beside the chosen CSV. exports.py:44-57 replaces existing targets with `os.replace` and only keeps a temporary backup that is deleted on success. onExport (PictologicsSlicer.py:2700-2715) only confirms the main file. The Qt save dialog confirms overwrite of the chosen file only. It is not blocking. The companion names derive predictably from the chosen name and are the extension's own outputs. The final status label lists every written path (2733-2738). Only a file that happens to have the same name would be lost. The fix is cheap: confirm overwrite of the companion files, or tell the user about them in the dialog. That makes it a minor UX and data-loss edge case, not a concrete path to harm.
- gpt on re-check: **real: yes, blocking**: PictologicsSlicer/PictologicsSlicer.py:2700-2705 selects only the main path: `selected = qt.QFileDialog.getSaveFileName(` and `"CSV (*.csv);;JSON (*.json)",`; lines 2712-2715 only check the main path when appending a suffix. Lines 3852 and 3864 create `provenancePath = stagedPath.with_name(f"{stagedPath.stem}.provenance.json")` and `dictionaryPath = stagedPath.with_name(f"{stagedPath.stem}_catalog.csv")`. PictologicsSlicer/PictologicsLib/exports.py:44-57 backs up existing targets and then unconditionally publishes with `os.replace(source, target)`; lines 78-81 delete the staging directory on successful publication. Thus a new features.csv can silently replace unrelated existing companion files, with no permanent backup. The documentation (docs/user-guide.md:55-57) mentions companion files but does not ask for permission to replace them. This is a concrete unintended data-loss path, blocking under the safety rubric. Confirm each existing destination before publishing or avoid overwriting.
- gemini on re-check: **real: yes, minor**: Verified in PictologicsSlicer/PictologicsSlicer.py:2700-2731 and 3849-3873, and PictologicsSlicer/PictologicsLib/exports.py:44-58. When exporting a CSV (e.g., features.csv), qt.QFileDialog.getSaveFileName only prompts for the main CSV path, while writeSet and export_file_set also write and os.replace `<stem>.provenance.json` and `<stem>_catalog.csv` in the same folder without a separate overwrite prompt if those companion files already exist. However, writing predictable, suffix-qualified sidecar files (`<stem>.provenance.json` and `<stem>_catalog.csv`) alongside a user-chosen export path is intentional, documented behavior (explicitly noted at line 3862-3863 so old catalogs do not go stale alongside new exports) and is at most a minor UX/soundness detail, not a blocking safety issue.

### D2. Rating of safety
rating dispute; category safety; raised by claude, gemini, gpt; outcome after cross-examination: **settled by the findings: minor (blocking, ok)**
Ratings: claude unknown, gemini ok, gpt blocking
- claude on re-check: **real: yes, minor**: I did not audit the whole repository for network use, downloads or dependency installs, so I am not certain the rest is clean. The part I did inspect is the export path. The only issue I found there is the companion-file overwrite in PictologicsSlicer.py:3862-3873 and exports.py:44-57. It is a minor issue, not blocking. My rating for safety is `minor`: nothing malicious or concealed was seen, and the export overwrite is a narrow data-loss edge case. Rating it `blocking` (gpt) is too strong. Rating it `unknown` (claude) is too weak, since I could read the code.
- gpt on re-check: **rating blocking**: Safety is blocking because of the verified unintended overwrite in D1: PictologicsSlicer/PictologicsSlicer.py:3852 and 3864 generate two companion paths, and PictologicsSlicer/PictologicsLib/exports.py:56-57 publishes them with `for source, target in zip(files, destinations, strict=True):` followed by `    os.replace(source, target)`, without a companion-file overwrite confirmation in the UI at PictologicsSlicer/PictologicsSlicer.py:2691-2731. I also inspected the safety-related search results and the dependency installation flow: PictologicsSlicer/PictologicsSlicer.py:2886-2889 asks `slicer.util.confirmOkCancelDisplay` before installation. The external pictologics==1.0.1 payload was not available for inspection (PictologicsSlicer/requirements-pictologics.txt:3), and the exact checkout revision could not be independently verified; Pictologics.json:6 specifies `"scm_revision": "main",`. These are review limitations, not additional established defects.
- gemini on re-check: **rating ok**: Inspected PictologicsSlicer/PictologicsSlicer.py, PictologicsSlicer/PictologicsLib/exports.py, PictologicsSlicer/PictologicsLib/dependencies.py, PictologicsSlicer/requirements-pictologics.txt, and PictologicsSlicer/constraints-pictologics.txt. Dependencies are installed into an isolated target directory with strict PEP 508 validation, wheel-only constraints, and user consent; file exports use atomic writes and safe staging without symlink traversal. The sidecar overwrite behavior in D1 is minor and does not compromise safety.


## Findings from some reviewers

### Global MRML scene and table observers registered at Slicer startup
minor; environment; raised by gemini
- **gemini** (minor, high confidence, quote verified) [`PictologicsSlicer/PictologicsSlicer.py:422`](https://github.com/martonkolossvary/SlicerPictologics/blob/b7da78c49527f987996fbe96c003088da77b9c2b/PictologicsSlicer/PictologicsSlicer.py#L422): `PictologicsSlicer.__init__` is called by Slicer at startup during module discovery, even if the user never opens the Pictologics module. It invokes `_resultPersistence()`, which attaches `NodeAddedEvent`, `NodeRemovedEvent`, `StartImportEvent`, and `EndImportEvent` observers to `slicer.mrmlScene` and attaches `ModifiedEvent` observers to every `vtkMRMLTableNode` added to the scene throughout the session. While the callback checks `_isResult(node)` before mutating attributes, registering global scene and table observers at module discovery adds overhead to all scene and table operations for users who never open the module.
  ```
  class PictologicsSlicer(ScriptedLoadableModule):
      """Module metadata shown by Slicer."""
  
      def __init__(self, parent):
          super().__init__(parent)
          _resultPersistence()
  ```
  Suggestion: Consider initializing `_resultPersistence()` lazily when the module widget or logic is first used (as `PictologicsSlicerLogic.__init__` already does), or registering only a lightweight `EndImportEvent` observer at startup rather than watching every `vtkMRMLTableNode` added to the scene.

### Multiple large redundant branding asset derivatives committed to the repository
info; packaging; raised by gemini; **quote not found in source**
- **gemini** (info, high confidence, quote quote not found) [`scripts/export_branding_assets.py:64`](https://github.com/martonkolossvary/SlicerPictologics/blob/b7da78c49527f987996fbe96c003088da77b9c2b/scripts/export_branding_assets.py#L64): The repository commits over 20 derivative branding files under `assets/branding/pictologics/` (including multi-megabyte `.icns`, `.tiff`, `.png`, `.webp`, `.svg`, and `.eps` files) totaling roughly 11 MB. Although CMake does not install `assets/` into the runtime extension package, every git checkout by the Slicer Extension Factory and contributors downloads these redundant binary derivatives.
  ```
  assets/branding/pictologics/raster/pictologics-master-1254.png  (1675535 bytes, binary)
  assets/branding/pictologics/raster/pictologics-master-1254.webp  (1144018 bytes, binary)
  assets/branding/pictologics/raster/pictologics-vector-render-4096.png  (1223228 bytes, binary)
  ```
  Suggestion: Keep only the required Slicer icon (`Pictologics-128.png` / `PictologicsSlicer.png`) and master source in the repository, and generate platform/print derivatives on demand or attach them to GitHub releases.


## Reviewer summaries

### Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`): minor issues
I read the catalog entry, CMake files, the dependency-install code, the worker's import isolation, and the dev scripts. I did not read the whole 179 KB GUI file or the 73 KB CLI worker. Pictologics and its dependencies are installed only after an OK/Cancel dialog, into an extension-private folder, with wheel-only installs and tested constraints. The worker process isolates sys.path, so Slicer's shared numpy and other packages are not touched. I found no network use apart from pip, no telemetry and no unsafe deserialization. The CMake file lists match the files, the license is Apache-2.0, and `EXTENSION_DEPENDS` matches `build_dependencies`. Remaining points are minor: a moving `main` revision, ambient pip index, and large committed assets. 🟢 Recommend merge
Not checked: 
<parameter name="0">Full contents of PictologicsSlicer.py (179 KB) and PictologicsCLI.py (73 KB), apart from the dependency-install and isolation sections

### Gemini 4 Argon (`google/gemini-4-argon`): no concerns
Pictologics is a well-engineered radiomics extension that wraps the Pictologics library in a background scripted CLI worker. It isolates its Python dependencies (`pictologics==1.0.1`, `numba`, `numpy`, `scipy`, etc.) into a per-user private `--target` directory after explicit user consent, protecting Slicer's shared Python environment. Security and data integrity practices are strong: no telemetry or hidden network calls, atomic file writes, strict JSON manifest validation, plain-text UI labels, and allowlisted diagnostics. Licensing is Apache-2.0, and CMake packaging lists all required scripts and resources. One minor note is that `PictologicsSlicer.__init__` attaches MRML scene observers at Slicer startup to support scene-load table precision restoration. 🟢 Recommend merge.
Not checked: External PyPI wheel contents for pictologics==1.0.1 and its transitive dependencies (inspected requirements/constraints and wrapper API checks only).; Large binary image files not readable in text scan: assets/branding/pictologics/platform/pictologics.icns, assets/branding/pictologics/raster/pictologics-master-1254.tiff, docs/screenshots/pictologics-workflow.png, docs/screenshots/pictologics-results.png.; Lines 1500-2100 and 3150-3977 of PictologicsSlicer/PictologicsSlicer.py and lines 700-1500 of PictologicsCLI/PictologicsCLI.py (spot-checked via targeted searches).

### GPT-6.1 Terra (`openai/gpt-6.1-terra`): needs fixes
CSV export can silently overwrite existing companion files that the user did not select, creating a concrete data-loss risk. The wrapper installs dependencies into a private target after confirmation, but the downloaded Pictologics wheel and its dependencies were unavailable for independent inspection, and the catalog branch and revision could not be resolved here. 🔴 Do not merge yet: fix the companion-file overwrite and complete the external dependency and catalog validation.
Not checked: No code, Slicer builds, tests, or CI jobs were run.; Could not independently resolve the catalog's main branch or verify that the supplied checkout corresponds to commit b7da78c49527f987996fbe96c003088da77b9c2b.; Could not inspect the separately downloaded Pictologics 1.0.1 wheel, its transitive dependency artifacts, or their distribution notices; its runtime behavior and licensing need independent verification.; No Extension Factory package or installed-package acceptance test was available.

