# AI review: DSIStudioALPS

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/niyaziacer/SlicerDSIStudioALPS.git at commit `02def66d38f3769c56a8826d190c348ed753a4e1`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-08T08:51:30Z; cost $0.03

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | minor | ok | minor |
| packaging | ok | ok | minor |
| license | ok | ok | ok |
| soundness | minor | ok | minor |
| utility | minor | ok | minor |
| **overall** | minor issues | no concerns | minor issues |

## What each reviewer says the extension does

- **deepseek**: A 3D Slicer scripted module that computes the DTI-ALPS index from DSI Studio QSDR exports (txx/tyy/tzz/FA/MD NIfTI maps) using four fixed MNI-coordinate spherical ROIs, with QC warnings, ROI markups, an approximate direction color map and CSV export. It targets diffusion-MRI researchers who already reconstructed data in DSI Studio.
- **flash-lite**: SlicerDSIStudioALPS is a 3D Slicer scripted module that computes the DTI-ALPS index directly from DSI Studio QSDR output files (tensor components and fractional anisotropy) using fixed MNI-coordinate ROIs, without requiring manual Slicer reconstruction or label maps.
- **haiku**: Computes the DTI-ALPS index from DSI Studio QSDR exports (txx/tyy/tzz, FA, optional MD NIfTI volumes) for Slicer users doing diffusion MRI research. It places four fixed-MNI spherical ROIs, shows QC warnings, a direction-colour QC map, and exports results to CSV.

## Findings from some reviewers

### Apply has no exception handling, so bad inputs surface as a Python traceback
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`DSIStudioALPS/DSIStudioALPS.py:468`](https://github.com/niyaziacer/SlicerDSIStudioALPS/blob/02def66d38f3769c56a8826d190c348ed753a4e1/DSIStudioALPS/DSIStudioALPS.py#L468): onApplyClicked calls the logic directly with no try/except. If the five selected volumes have different array shapes (e.g. FA from another export), the boolean mask operation in _roiMean raises ValueError; if a node was removed from the scene after the button was enabled, an AttributeError is raised. Either way the user sees a console traceback and stale/blank results instead of an error dialog, unlike onShowColorMapClicked which does catch exceptions.
  ```
      def onApplyClicked(self, checked=False):
          nodes = {key: self.nodeSelectors[key].currentNode() for key in self.ALL_KEYS}
          result = self.logic.computeALPSFromNodes(
              nodes["txx"], nodes["tyy"], nodes["tzz"], nodes["fa"], nodes["md"],
              radiusMm=float(self.radiusSpinBox.value),
          )
  ```
  Suggestion: Wrap the call in try/except and report failures with slicer.util.errorDisplay, and disable Apply when a required node is None.

### CSV export writes without error handling
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`DSIStudioALPS/DSIStudioALPS.py:579`](https://github.com/niyaziacer/SlicerDSIStudioALPS/blob/02def66d38f3769c56a8826d190c348ed753a4e1/DSIStudioALPS/DSIStudioALPS.py#L579): onExportCsvClicked opens the user-chosen path directly; if the location is read-only, on a disconnected network share, or the file is locked, the exception propagates as a traceback and the user gets no dialog, after the 'Saved:' confirmation path was already assumed. The write itself targets a user-chosen path, so there is no risk of overwriting files the user did not select.
  ```
          with open(path, "w", newline="", encoding="utf-8") as f:
              writer = csv.writer(f)
  ```
  Suggestion: Wrap the write in try/except and report failures with slicer.util.errorDisplay.

### FA threshold is silently dropped when fewer than three voxels pass
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`DSIStudioALPS/DSIStudioALPS.py:728`](https://github.com/niyaziacer/SlicerDSIStudioALPS/blob/02def66d38f3769c56a8826d190c348ed753a4e1/DSIStudioALPS/DSIStudioALPS.py#L728): _roiMean falls back to averaging all non-zero voxels when fewer than 3 voxels satisfy FA >= 0.20, without recording that the fallback happened. The reported per-ROI means (and therefore ALPS) can then include CSF/low-FA voxels while the table still shows the standard FA threshold in the CSV, so a user cannot tell which voxels were averaged. Only the n<10 warning hints at a problem.
  ```
      def _roiMean(self, data, mask, fa, faThreshold):
          m = mask & (fa >= faThreshold) & (data > 1e-8)
          if m.sum() < 3:
              m = mask & (data > 1e-8)
          if not m.any():
              return float("nan"), 0
  ```
  Suggestion: Return a flag for the fallback and surface it as a QC warning (and in the CSV) instead of applying it silently.
- **haiku** (minor, medium confidence, quote verified) [`DSIStudioALPS/DSIStudioALPS.py:730`](https://github.com/niyaziacer/SlicerDSIStudioALPS/blob/02def66d38f3769c56a8826d190c348ed753a4e1/DSIStudioALPS/DSIStudioALPS.py#L730): _roiMean falls back to the mask without the FA threshold when fewer than 3 voxels pass. The ALPS value is then computed from low-FA voxels with no flag in the result. The QC check counts n only after this fallback (n is the fallback count), so the user may see a plausible number and no warning that the FA mask was bypassed.
  ```
          if m.sum() < 3:
              m = mask & (data > 1e-8)
  ```
  Suggestion: Record in the ROI result that the FA mask was relaxed, and add a warning in _buildWarnings, or drop the fallback and report NaN.

### Input volumes are never checked for matching geometry
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`DSIStudioALPS/DSIStudioALPS.py:884`](https://github.com/niyaziacer/SlicerDSIStudioALPS/blob/02def66d38f3769c56a8826d190c348ed753a4e1/DSIStudioALPS/DSIStudioALPS.py#L884): computeALPSFromNodes takes the affine from txx only and reads the other arrays without comparing shape, spacing or origin. Mixing maps from different exports with the same matrix size but different origin/orientation would silently produce a wrong ALPS value; the only cross-input check is the folder/mtime heuristic in inputSpreadWarnings, which cannot detect this. A shape mismatch instead crashes (see previous finding).
  ```
          Dxx, affine = self._arrayAndAffineFromNode(txxNode)
          Dyy, _ = self._arrayAndAffineFromNode(tyyNode)
          Dzz, _ = self._arrayAndAffineFromNode(tzzNode)
          fa, _ = self._arrayAndAffineFromNode(faNode)
          md, _ = self._arrayAndAffineFromNode(mdNode) if mdNode is not None else (None, None)
  ```
  Suggestion: Compare shape and IJKToRAS matrices of all inputs and refuse to compute (with a clear message) when they differ.

### MD QC thresholds assume a non-standard 1e-3 scale and may always warn
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`DSIStudioALPS/DSIStudioALPS.py:659`](https://github.com/niyaziacer/SlicerDSIStudioALPS/blob/02def66d38f3769c56a8826d190c348ed753a4e1/DSIStudioALPS/DSIStudioALPS.py#L659): MD_MIN/MD_MAX are 0.6/1.2 with a comment that this pipeline's md.nii.gz is stored in 1e-3 units. DSI Studio normally exports MD in mm^2/s (values around 0.0007), so for a standard export the check `logic.MD_MIN <= result['md_mean'] <= logic.MD_MAX` is always false and every user gets a spurious 'Mean MD ... outside the physiological range' warning, which undermines the QC signal the module advertises. This is a misleading-output issue, not a safety issue.
  ```
      # MD_MIN/MD_MAX x10^-3 mm^2/s cinsinden ama literal 0.6e-3/1.2e-3 DEGIL:
      # bu pipeline'in _md.nii.gz dosyalari zaten bu olcekte kaydediliyor (orn.
      # ACER'de roi MD~0.7 cikiyor, 0.0007 degil) - bkz. plan dosyasindaki not.
      MD_MIN, MD_MAX = 0.6, 1.2
  ```
  Suggestion: Detect the MD scale (e.g. if the median is < 0.01, multiply by 1000) or accept both scales before comparing against 0.6-1.2.

### Module test class is empty while generic tests are enabled
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`DSIStudioALPS/DSIStudioALPS.py:893`](https://github.com/niyaziacer/SlicerDSIStudioALPS/blob/02def66d38f3769c56a8826d190c348ed753a4e1/DSIStudioALPS/DSIStudioALPS.py#L893): DSIStudioALPSTest.runTest does nothing, so the Slicer test runner reports a passing module test that verifies nothing. The real assertions live in tests/test_core.py, which is not installed by CMake and is not run by any CI workflow in the repository, so regressions in the numeric core would not be caught by the extension build.
  ```
  class DSIStudioALPSTest(ScriptedLoadableModuleTest):
      """Gercek test senaryolari bir sonraki adimda eklenecek."""
  
      def setUp(self):
          pass
  
  ```
  Suggestion: Port a few of the pytest cases (formula, radius scaling, axis check) into runTest, and add a CI workflow running `python -m pytest -q`.
- **haiku** (minor, high confidence, quote verified) [`DSIStudioALPS/DSIStudioALPS.py:893`](https://github.com/niyaziacer/SlicerDSIStudioALPS/blob/02def66d38f3769c56a8826d190c348ed753a4e1/DSIStudioALPS/DSIStudioALPS.py#L893): DSIStudioALPSTest has no real test cases. Tests exist only in the tests/ directory for plain Python and were not part of the Slicer test run, so the scripted test (WITH_GENERIC_TESTS) provides no coverage of the module.
  ```
  class DSIStudioALPSTest(ScriptedLoadableModuleTest):
      """Gercek test senaryolari bir sonraki adimda eklenecek."""
  ```
  Suggestion: Add at least one in-Slicer test that loads a small synthetic volume set and checks the ALPS output, or document the plain-Python test command in the README (it is already in the Development section).

### No research-use / clinical-use disclaimer
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`README.md:173`](https://github.com/niyaziacer/SlicerDSIStudioALPS/blob/02def66d38f3769c56a8826d190c348ed753a4e1/README.md#L173): The module produces a quantitative imaging biomarker that the README itself says is not validated ('for orientation, not validation targets'), yet neither README.md nor the module helpText states that the output is for research use and not for clinical diagnosis. Users could reasonably treat the ALPS number as a diagnostic measurement.
  ```
  ## Example results
  
  *(for orientation, not validation targets — every dataset should still be
  judged on its own QC output)*
  ```
  Suggestion: Add an explicit 'Research use only — not a medical device, not for clinical decision making' statement to README.md and to parent.helpText.

### Return type of slicer.util.loadVolume assumed without check
minor; soundness; raised by haiku
- **haiku** (minor, low confidence, quote verified) [`DSIStudioALPS/DSIStudioALPS.py:338`](https://github.com/niyaziacer/SlicerDSIStudioALPS/blob/02def66d38f3769c56a8826d190c348ed753a4e1/DSIStudioALPS/DSIStudioALPS.py#L338): The code treats the return of slicer.util.loadVolume(path) as either a node or a list of nodes. If the installed Slicer version returns a (success, node) tuple, node becomes a tuple and _nodeMatchesPath raises AttributeError outside the try block, so the error is not reported to the user. I have not verified this against the targeted Slicer version, so confidence is low.
  ```
                  node = slicer.util.loadVolume(path)
  ```
  Suggestion: Check the loadVolume signature in the targeted Slicer release (returnNode=True) and handle the tuple explicitly. Move the post-load node check inside the try block.

### Sphere radius uses only the affine diagonal, ignoring rotation/shear
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`DSIStudioALPS/DSIStudioALPS.py:741`](https://github.com/niyaziacer/SlicerDSIStudioALPS/blob/02def66d38f3769c56a8826d190c348ed753a4e1/DSIStudioALPS/DSIStudioALPS.py#L741): voxSize is taken as abs(diag(affine)[:3]), so for volumes whose IJK-to-RAS matrix has off-diagonal terms (oblique acquisitions, resampled data) the 'mm' radius is computed with wrong voxel sizes and the ROI is not a sphere in physical space. For the intended QSDR 2 mm template output the affine is diagonal, so this only affects users who deviate from the documented pipeline.
  ```
          shape = Dxx.shape
          voxSize = np.abs(np.diag(affine)[:3])
  ```
  Suggestion: Derive voxel sizes from the column norms of affine[:3, :3] and warn when the matrix is not axis-aligned.

### Unpinned pip_install of nibabel into Slicer's shared Python environment
minor; environment; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`DSIStudioALPS/DSIStudioALPS.py:66`](https://github.com/niyaziacer/SlicerDSIStudioALPS/blob/02def66d38f3769c56a8826d190c348ed753a4e1/DSIStudioALPS/DSIStudioALPS.py#L66): nibabel is not bundled with Slicer, so installing it modifies the shared environment for all extensions. It is done lazily and with user consent, which the policy allows, but the install is unpinned: pip resolves the newest nibabel, whose numpy requirement could in principle trigger a numpy upgrade/downgrade of the numpy Slicer bundles. In practice the GUI never reaches this code (the widget uses computeALPSFromNodes), so the risk is limited to API users.
  ```
      slicer.util.pip_install("nibabel")
      import nibabel
  ```
  Suggestion: Consider `slicer.util.pip_install("nibabel", "--no-deps")` or a version range, and mention in the dialog that a package will be added to Slicer's Python environment.
- **haiku** (minor, medium confidence, quote verified) [`DSIStudioALPS/DSIStudioALPS.py:66`](https://github.com/niyaziacer/SlicerDSIStudioALPS/blob/02def66d38f3769c56a8826d190c348ed753a4e1/DSIStudioALPS/DSIStudioALPS.py#L66): On first use of the file-path computeALPS route, _importNibabel asks for confirmation and then runs slicer.util.pip_install("nibabel") with no version constraint. pip may upgrade or alter numpy, which Slicer bundles, affecting the shared environment for the rest of the session. The confirmation gate mitigates the concern but does not constrain the install. Note: the interactive path (computeALPSFromNodes) does not need nibabel.
  ```
      slicer.util.pip_install("nibabel")
  ```
  Suggestion: Install nibabel with a constraint that does not upgrade numpy or other Slicer-bundled packages, or avoid the dependency: the GUI path already works on arrays and the file route could use slicer.util.loadVolume.

### ALPS is a pooled ratio rather than the mean of the two per-ROI ratios
info; soundness; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`DSIStudioALPS/DSIStudioALPS.py:795`](https://github.com/niyaziacer/SlicerDSIStudioALPS/blob/02def66d38f3769c56a8826d190c348ed753a4e1/DSIStudioALPS/DSIStudioALPS.py#L795): alpsForSide averages the numerators and denominators separately (mean(Dxx_proj, Dxx_assoc) / mean(Dyy_proj, Dzz_assoc)) instead of averaging Dxx_proj/Dyy_proj and Dxx_assoc/Dzz_assoc as in Taoka et al. Both variants appear in the literature, but the module's help text and README do not state which one is used, so values are not directly comparable with studies using the other definition.
  ```
          def alpsForSide(side):
              proj, assoc = rois[f"proj_{side}"], rois[f"assoc_{side}"]
              numerator = np.nanmean([proj["Dxx"], assoc["Dxx"]])
              denominator = np.nanmean([proj["Dyy"], assoc["Dzz"]])
              return float(numerator / denominator) if denominator > 1e-10 else float("nan")
  ```
  Suggestion: Document the exact formula in README/helpText, or offer both definitions.

### Catalog entry tracks the moving 'main' branch
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`CMakeLists.txt:12`](https://github.com/niyaziacer/SlicerDSIStudioALPS/blob/02def66d38f3769c56a8826d190c348ed753a4e1/CMakeLists.txt#L12): The catalog entry uses scm_revision "main", so the code built by the index can change after this review; the review covers commit 02def66d38f3769c56a8826d190c348ed753a4e1 only. Branch references are permitted by policy, but a tag or commit would make the reviewed source reproducible.
  ```
  set(EXTENSION_DEPENDS "NA")
  ```
  Suggestion: Consider pinning scm_revision to a tag or commit for reproducible builds.

### No network, telemetry or code-execution paths; only a confirmed nibabel install
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`DSIStudioALPS/DSIStudioALPS.py:61`](https://github.com/niyaziacer/SlicerDSIStudioALPS/blob/02def66d38f3769c56a8826d190c348ed753a4e1/DSIStudioALPS/DSIStudioALPS.py#L61): A repository-wide search for urllib/requests/socket/subprocess/eval/exec/pickle/torch/os.system/rmtree returned only the extension's own GitHub and YouTube URLs plus one pip_install call. The module reads local NIfTI files, writes only to a user-chosen CSV path, and never transmits images or identifiers. The single package install is guarded by an explicit confirmation dialog, so no data leaves the machine and nothing is installed silently.
  ```
      if not slicer.util.confirmOkCancelDisplay(
          "This function requires the 'nibabel' Python package, which is not "
          "installed. Install it now?"
      ):
          raise ImportError("nibabel is required to load NIfTI files from disk.")
      slicer.util.pip_install("nibabel")
  ```
  Suggestion: No change required; keep the confirmation dialog if the file-path API is ever exposed in the GUI.

### No research-use-only disclaimer
info; utility; raised by haiku
- **haiku** (info, medium confidence, quote verified, other lines) [`README.md:18`](https://github.com/niyaziacer/SlicerDSIStudioALPS/blob/02def66d38f3769c56a8826d190c348ed753a4e1/README.md#L18): The ALPS index is a research measure, and the README and module help describe it as a QC tool, but neither says it is not for clinical diagnosis. Users may treat the output as clinical.
  ```
  License: MIT.
  ```
  Suggestion: Add a short 'research use only, not for clinical decisions' statement to the README and the parent.helpText.

### scm_revision tracks branch 'main' rather than a pinned commit
info; packaging; raised by haiku
- **haiku** (info, high confidence, quote no quote) no file cited: The catalog entry points to a moving branch. The reviewed content is whatever main points to at build time, so the built extension may differ from what was reviewed. Branch references are allowed by policy, and this is noted only as a limitation.
  Suggestion: Consider pinning scm_revision to the reviewed commit (02def66...) for reproducibility, or accept the branch reference with this limitation noted.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): minor issues
No safety, license or packaging blockers found: MIT license present, CMake installs the single module script and icon, no network/telemetry/eval/downloads, and the only package install (nibabel) is lazy and behind an explicit confirmation dialog. Soundness has several minor issues: Apply has no exception handling, input geometry consistency is never checked, the MD QC thresholds assume a non-standard 1e-3 scale, the sphere radius ignores affine rotation, and the module's own Slicer test class is empty. Documentation is unusually thorough (data-prep steps, ROI rationale, QC thresholds, video tutorial). 🟢 Recommend merge; the listed items are non-blocking suggestions.
Not checked: Could not resolve the repository or verify that commit 02def66d38f3769c56a8826d190c348ed753a4e1 exists (no network access); the review is based on the file contents supplied for that revision.; Could not run the module or the pytest suite inside Slicer, so GUI behaviour (node selector timing workarounds, markup display, color-map volume creation) is unverified.; Could not inspect Screenshot1.png or the icon binary content.; Could not verify the actual numeric scale of DSI Studio's exported md.nii.gz, which determines whether the MD QC threshold is correct.; No CI configuration or build results were available in the repository to confirm the extension builds on the supported platforms.; Could not verify the cited literature values (Taoka 2017, Barisano/Liu MNI coordinates) against the original publications.
Questions for the author: Is the exported md.nii.gz really in 1e-3 mm^2/s units, or in mm^2/s as DSI Studio normally writes? If the latter, the MD QC warning will fire for every user.; Which ALPS definition do you intend: pooled ratio of means, or mean of the two per-ROI ratios? Please state it in the README.; Would you consider adding a short research-use-only disclaimer and wiring tests/test_core.py into CI?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
SlicerDSIStudioALPS is cleanly designed, robustly implemented, and thoroughly tested. Its separation of the pure NumPy computational core allows robust unit testing outside Slicer, while its Slicer integration provides convenient volume selectors, visual quality control (direction color maps and ROI markups), and detailed QA warnings and CSV logging. All extension index requirements and safety/packaging checks pass without issues. 🟢 Recommend merge
Not checked: Execution of the extension inside 3D Slicer on live medical datasets (requires interactive 3D Slicer GUI session)

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
I read the full module code, CMake files, README, LICENSE and requirements-dev.txt at the catalog-referenced source (branch main, reviewed content as provided; exact commit 02def66 not independently resolved). No network calls, data egress, obfuscation, or unsafe deserialization were found. Startup is clean: heavy imports are lazy, and nibabel is installed only after user confirmation. Remaining issues are minor: an unpinned branch ref, a placeholder test class, a silent FA-threshold fallback, an unverified loadVolume return type, and no research-use disclaimer. Overall: minor issues.
Not checked: Did not resolve the source repository or verify that commit 02def66d38f3769c56a8826d190c348ed753a4e1 matches the content provided; relied on the file contents in the prompt.; Did not confirm that DSIStudioALPS/Resources/Icons/DSIStudioALPS.png exists (only '(1 files)' was listed), so the CMake resource line may fail if it is missing.; Did not read tests/conftest.py or tests/test_core.py, and did not run any tests or the Slicer build.; Did not verify the Slicer-version behaviour of slicer.util.loadVolume or the nibabel/numpy dependency interaction in a live Slicer install.; Did not inspect the README's linked YouTube tutorial or the Screenshot1.png image.; Did not check the ExtensionsIndex JSON against the current schema beyond what was shown in the prompt.

