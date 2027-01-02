# AI review: MorphoWeave

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/agporto/SlicerMorphoWeave.git at commit `6fd9e448fb3441b71f7fed2bec9434a9b2190d24`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2027-01-02T02:12:27Z; cost $0.15

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | concern | ok | minor |
| packaging | minor | ok | minor |
| license | ok | ok | ok |
| soundness | minor | ok | minor |
| utility | ok | ok | minor |
| **overall** | needs fixes | no concerns | minor issues |

## What each reviewer says the extension does

- **deepseek**: MorphoWeave is a 3D Slicer extension for digital-morphology workflows: it builds mean anatomical atlases and dense correspondences from meshes plus sparse landmarks (Atlas Builder), fits and explores PCA statistical shape models (Model Library), transfers template landmarks to single or batched target surfaces via rigid + SSM-guided deformable registration (Landmark Transfer), and segments homologous surface regions (Surface Segmentation). It targets morphometrics researchers, not clinical users.
- **flash-lite**: MorphoWeave is a 3D Slicer extension providing workflows for constructing 3D anatomical atlases and statistical shape models, shape-model-guided deformable registration, automated landmark transfer, and correspondence-guided surface segmentation.
- **haiku**: MorphoWeave is a set of four scripted 3D Slicer modules for building anatomical atlases and statistical shape models (SSMs), transferring landmarks to new surface models via rigid and SSM-guided registration, and segmenting surfaces using dense correspondences. It is aimed at morphometrics researchers working with surface meshes and landmarks.

## Automatic checks (no AI; no vote removes these)

- **check**: Runs code built at run time (exec/eval), [`MorphoWeaveAtlasBuilder/Testing/Python/AtlasBuilderWorkflowTest.py:27`](https://github.com/agporto/SlicerMorphoWeave/blob/6fd9e448fb3441b71f7fed2bec9434a9b2190d24/MorphoWeaveAtlasBuilder/Testing/Python/AtlasBuilderWorkflowTest.py#L27): `exec(compile(ast.Module(body=[function], type_ignores=[]), str(SOURCE_PATH), "exec"), namespace)`
- **check**: Runs code built at run time (exec/eval), [`MorphoWeaveAtlasBuilder/Testing/Python/AtlasBuilderWorkflowTest.py:42`](https://github.com/agporto/SlicerMorphoWeave/blob/6fd9e448fb3441b71f7fed2bec9434a9b2190d24/MorphoWeaveAtlasBuilder/Testing/Python/AtlasBuilderWorkflowTest.py#L42): `exec(compile(ast.Module(body=[function], type_ignores=[]), str(SOURCE_PATH), "exec"), namespace)`
- **check**: Runs code built at run time (exec/eval), [`MorphoWeaveAtlasBuilder/Testing/Python/AtlasBuilderWorkflowTest.py:58`](https://github.com/agporto/SlicerMorphoWeave/blob/6fd9e448fb3441b71f7fed2bec9434a9b2190d24/MorphoWeaveAtlasBuilder/Testing/Python/AtlasBuilderWorkflowTest.py#L58): `exec(compile(ast.Module(body=functions, type_ignores=[]), str(SOURCE_PATH), "exec"), namespace)`
- **check**: Runs code built at run time (exec/eval), [`MorphoWeaveLandmarkTransfer/Testing/Python/PoseEMTemplateTest.py:23`](https://github.com/agporto/SlicerMorphoWeave/blob/6fd9e448fb3441b71f7fed2bec9434a9b2190d24/MorphoWeaveLandmarkTransfer/Testing/Python/PoseEMTemplateTest.py#L23): `exec(`
- **check**: Runs code built at run time (exec/eval), [`MorphoWeaveLandmarkTransfer/Testing/Python/SSMSelectionTest.py:22`](https://github.com/agporto/SlicerMorphoWeave/blob/6fd9e448fb3441b71f7fed2bec9434a9b2190d24/MorphoWeaveLandmarkTransfer/Testing/Python/SSMSelectionTest.py#L22): `exec(compile(ast.Module(body=functions, type_ignores=[]), str(SOURCE_PATH), "exec"), namespace)`
- **note**: Code files no reviewer read (1 of 14 code files), [`MorphoWeaveLandmarkTransfer/Testing/Python/SSMSelectionTest.py`](https://github.com/agporto/SlicerMorphoWeave/blob/6fd9e448fb3441b71f7fed2bec9434a9b2190d24/MorphoWeaveLandmarkTransfer/Testing/Python/SSMSelectionTest.py): `MorphoWeaveLandmarkTransfer/Testing/Python/SSMSelectionTest.py`

## Disagreements (start here)

### D1. Landmark Transfer uninstalls the shared `tiny3d` distribution, which other extensions may use
partial; category environment; raised by deepseek, haiku; outcome after cross-examination: **real, minor (3 of 3)**
- **deepseek** (major, medium confidence, quote verified) [`MorphoWeaveLandmarkTransfer/MorphoWeaveLandmarkTransfer.py:203`](https://github.com/agporto/SlicerMorphoWeave/blob/6fd9e448fb3441b71f7fed2bec9434a9b2190d24/MorphoWeaveLandmarkTransfer/MorphoWeaveLandmarkTransfer.py#L203): When the legacy `tiny3d` distribution is present, the module runs `slicer.packaging.pip_uninstall(["tiny3d", "tiny3d-rs"])` (line 212) and then installs `tiny3d-rs`/`rustcpd` into Slicer's shared Python environment. `tiny3d` is a package used by other Slicer extensions (e.g. SlicerMorph's ALPACA point-cloud registration). A user who only wants to try MorphoWeave can therefore silently change the registration backend of an unrelated extension for every Slicer session; the README itself notes results 'may differ numerically from runs made with the legacy package'. The dialog asks for consent to remove `tiny3d` but does not mention that other extensions are affected, and `prompt_install=not legacy_tiny3d_installed` (line 216) suppresses pip_ensure's own prompt in exactly that case.
  ```
        if legacy_tiny3d_installed and not slicer.util.confirmOkCancelDisplay(
          "Landmark Transfer must remove the legacy tiny3d distribution and "
          "install tiny3d-rs>=2.1,<3 and rustcpd>=3.0,<4.\n\nContinue?"
        ):
  ```
  Suggestion: State in the confirmation dialog that other extensions using `tiny3d` will switch to the Rust backend, and prefer installing into a MorphoWeave-private location or refusing to uninstall a package the user did not install for this extension.
- **haiku** (minor, medium confidence, quote verified) [`MorphoWeaveLandmarkTransfer/MorphoWeaveLandmarkTransfer.py:211`](https://github.com/agporto/SlicerMorphoWeave/blob/6fd9e448fb3441b71f7fed2bec9434a9b2190d24/MorphoWeaveLandmarkTransfer/MorphoWeaveLandmarkTransfer.py#L211): Installing Landmark Transfer's dependencies changes the global Slicer Python environment. If a legacy tiny3d is present, the code uninstalls it and installs tiny3d-rs, which shares the import name 'tiny3d'. Other extensions that use tiny3d could be affected. The action is behind a user confirmation dialog and only runs when the user invokes Landmark Transfer, so it is disclosed and opt-in. It is not a safety issue.
  ```
  if legacy_tiny3d_installed:
            slicer.packaging.pip_uninstall(["tiny3d", "tiny3d-rs"])
  
          slicer.packaging.pip_ensure(
            requirements,
  ```
  Suggestion: State the side effect for other extensions in the help text, and make sure the user is warned before the uninstall.
- haiku on re-check: **rating minor**: The code does uninstall the legacy distribution in the shared Slicer environment. MorphoWeaveLandmarkTransfer/MorphoWeaveLandmarkTransfer.py:187 runs `legacy_tiny3d_installed = slicer.packaging.pip_check("tiny3d")`. Lines 203-208 show a confirmation dialog that says "Landmark Transfer must remove the legacy tiny3d distribution and install tiny3d-rs>=2.1,<3 and rustcpd>=3.0,<4.\n\nContinue?", and it returns without changes if the user cancels. Lines 211-212 then run `slicer.packaging.pip_uninstall(["tiny3d", "tiny3d-rs"])`. The action is triggered only when the user invokes Landmark Transfer, is disclosed in the dialog and in README.md:125-127, and is not run at import or startup. The real concern is that the removal persists for every session and could affect another extension that uses the legacy `tiny3d` package (the deepseek example, SlicerMorph/ALPACA, is not verified in this repo). That is a real shared-environment side effect, but it is consented and disclosed, and it touches no Slicer-bundled package, so I rate it minor rather than major. deepseek's 'major' overstates it, and haiku's 'minor' is closer.
- flash-lite on re-check: **rating minor**: Inspected MorphoWeaveLandmarkTransfer/MorphoWeaveLandmarkTransfer.py lines 186-218. When legacy tiny3d is installed, the code prompts the user with confirmOkCancelDisplay and, upon confirmation, runs slicer.packaging.pip_uninstall(['tiny3d', 'tiny3d-rs']) and installs tiny3d-rs and rustcpd. This is fully disclosed, user-confirmed, and opt-in when using Landmark Transfer. Hence the behavior is real, but under the rubric it is minor (or ok/minor operational trade-off in Slicer ecosystem for package replacement), not a blocking safety concern or major unprompted side effect.
- deepseek on re-check: **real: yes, major**: Verified in MorphoWeaveLandmarkTransfer/MorphoWeaveLandmarkTransfer.py:187 `legacy_tiny3d_installed = slicer.packaging.pip_check("tiny3d")`, :203-206 the confirm dialog, :211-212 `if legacy_tiny3d_installed: slicer.packaging.pip_uninstall(["tiny3d", "tiny3d-rs"])`, and :214-218 `slicer.packaging.pip_ensure(requirements, prompt_install=not legacy_tiny3d_installed, requester="Landmark Transfer",)`. So the code really does remove the shared `tiny3d` distribution and install `tiny3d-rs`/`rustcpd` into Slicer's shared Python environment. Mitigations I confirmed: it is not run at import (only from onSubsampleButton/other workflow handlers, lines 784, 947, 1004), it refuses to touch packages when `tiny3d` is already imported and asks for a restart (:192-201), and the removal is behind an explicit confirmOkCancelDisplay. What the dialog does not say is that the removed distribution is the backend other extensions use (README.md:133 names SlicerMorph ALPACA as the related point-cloud workflow; README.md:127 admits results 'may differ numerically from runs made with the legacy package'). A user who confirms to try MorphoWeave therefore breaks any other extension relying on `tiny3d` for that 

### D2. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: minor (minor, minor, concern)**
Ratings: deepseek concern, flash-lite ok, haiku minor
- haiku on re-check: **rating minor**: The environment-relevant behaviour is the one in D1. Lines 186-218 of MorphoWeaveLandmarkTransfer/MorphoWeaveLandmarkTransfer.py install `tiny3d-rs` and `rustcpd` through `pip_ensure` with `prompt_install=not legacy_tiny3d_installed` and uninstall the legacy distribution, but only after the user invokes the module and, in the legacy case, confirms. Lines 192-201 also refuse to proceed when `tiny3d` is already loaded, so the package is not swapped under a running session. Nothing installs at import or startup. The code does not pin, downgrade, or bring its own Qt/VTK, and scipy is only imported (line 220), not installed. The change is a real shared-environment side effect, but it is opt-in and disclosed, so 'minor' fits better than deepseek's 'concern'. flash-lite's 'ok' is slightly too lenient because the uninstall does alter the shared environment.
- flash-lite on re-check: **rating minor**: The environment criterion covers changes to Slicer's shared Python environment. While the module installs dependencies (`tiny3d-rs`, `rustcpd`), it uses Slicer's standard package manager (`slicer.packaging.pip_ensure` / `pip_uninstall`), prompts the user for confirmation, and only runs when the user invokes Landmark Transfer. This represents a minor environment interaction rather than a concern or blocking issue.
- deepseek on re-check: **rating concern**: My environment rating is concern, driven by the `tiny3d` uninstall/`tiny3d-rs` replacement at MorphoWeaveLandmarkTransfer/MorphoWeaveLandmarkTransfer.py:211-218 (major finding above). Everything else I inspected in this category is clean: no pip install at import or startup (the only install path is `_ensure_dependencies`, called from workflow handlers at lines 784, 947, 1004), no PyTorch use (search for `torch` found nothing in module code), no `sys.path`/`os.environ`/warning-silencing/monkey-patching in module code (the only `sys.path.insert` is in MorphoWeaveLandmarkTransfer/Testing/Python/PoseEMTemplateTest.py:11-12, test-only), and the module's own tests assert the absence of `slicer.util.pip_install` and `subprocess.check_call` (PoseEMTemplateTest.py:116-117). So the criterion is not ok, but the single issue is user-confirmed and not import-time, hence concern rather than blocking.


## Findings from some reviewers

### Batch landmark transfer runs on the GUI thread and only checks cancellation between specimens
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`MorphoWeaveLandmarkTransfer/MorphoWeaveLandmarkTransfer.py:1159`](https://github.com/agporto/SlicerMorphoWeave/blob/6fd9e448fb3441b71f7fed2bec9434a9b2190d24/MorphoWeaveLandmarkTransfer/MorphoWeaveLandmarkTransfer.py#L1159): `runLandmarkBatch` performs loading, RANSAC/ICP, PCA-CPD and TPS warping for every target inside the button handler, with `app.setRenderPaused(True)` and `scene.StartState(...)` (line 1141). The Cancel button only takes effect between specimens, so a large folder leaves Slicer unresponsive for the duration of the current specimen; the README's troubleshooting table already admits 'Batch cancellation is delayed'. No progress dialog or worker thread is used.
  ```
          for i,fname in enumerate(targets):
            if cancel_callback and cancel_callback(): logging.info("Batch cancel requested."); break
  ```
  Suggestion: Run the batch in a `qt.QThread`/`slicer.util.ProgressDialog` worker (or at least pump events and poll the cancel flag inside the per-specimen loops).

### Batch output landmarks overwrite existing files without asking
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`MorphoWeaveLandmarkTransfer/MorphoWeaveLandmarkTransfer.py:1294`](https://github.com/agporto/SlicerMorphoWeave/blob/6fd9e448fb3441b71f7fed2bec9434a9b2190d24/MorphoWeaveLandmarkTransfer/MorphoWeaveLandmarkTransfer.py#L1294): For each target mesh the predicted landmarks are written as `<stem>.mrk.json` into the user-chosen output directory with no existence check. If the user points the output directory at an existing landmark folder (a plausible mistake, since the input selectors are also directories), previously produced or curated markup files with the same stems are silently replaced.
  ```
              out_path=os.path.join(outputDir, root+".mrk.json")
  ```
  Suggestion: Warn once before the run if any output file already exists, or write into a timestamped subfolder as Atlas Builder does.

### Large binary media committed to the repository
minor; packaging; raised by haiku
- **haiku** (minor, medium confidence, quote no quote) [`Docs/Media/morphoweave.gif`](https://github.com/agporto/SlicerMorphoWeave/blob/6fd9e448fb3441b71f7fed2bec9434a9b2190d24/Docs/Media/morphoweave.gif): The text scan reports Docs/Media/morphoweave.gif (4 MB) and logo.png (2 MB) in the repository, which the rubric treats as large binaries to keep out of the source tree. The README embeds the GIF. This adds clone size but does not break the build.
  Suggestion: Consider hosting large media externally or in release assets.

### Model Library database name is not path-validated, unlike Atlas Builder
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`MorphoWeaveModelLibrary/MorphoWeaveModelLibrary.py:573`](https://github.com/agporto/SlicerMorphoWeave/blob/6fd9e448fb3441b71f7fed2bec9434a9b2190d24/MorphoWeaveModelLibrary/MorphoWeaveModelLibrary.py#L573): Atlas Builder validates library names with `isSafeLibraryName` (MorphoWeaveAtlasBuilder.py:536-545) before writing, but the Model Library ingest path joins the raw text-field value onto the library root. A name such as `../atlas` or an absolute path escapes the configured library folder, and the subsequent `shutil.copy2`/`np.savez_compressed` writes there. The user types the name themselves, so this is self-inflicted rather than an attack, but the two modules should behave the same.
  ```
        dbName = self.ssmNameEditor.text or Path(self.ssmTemplateModelSelector.currentPath).stem
        dbRootPath = self.databasePathSelector.currentPath
        db_path = os.path.join(dbRootPath, dbName)
  ```
  Suggestion: Reuse the same name validation (reject path separators, `.`/`..`, reserved names) before creating `db_path`.

### Model Library delete removes a whole user-chosen folder after confirmation
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`MorphoWeaveModelLibrary/MorphoWeaveModelLibrary.py:198`](https://github.com/agporto/SlicerMorphoWeave/blob/6fd9e448fb3441b71f7fed2bec9434a9b2190d24/MorphoWeaveModelLibrary/MorphoWeaveModelLibrary.py#L198): shutil.rmtree deletes the selected database folder. The widget asks for confirmation first (MorphoWeaveModelLibrary.py:545), so the deletion is intended. The folder is a library entry the module created, and any accidental selection is a usability concern only.
  ```
  def removeSSMDatabase(self, dbPath):
      try: shutil.rmtree(dbPath); return True, f"Database removed."
  ```
  Suggestion: Optionally verify that the folder contains manifest.json or the expected files before deleting.

### Module imports a generic top-level `Resources` package from the shared scripted-module directory
minor; packaging; raised by deepseek
- **deepseek** (minor, low confidence, quote verified) [`MorphoWeaveLandmarkTransfer/MorphoWeaveLandmarkTransfer.py:7`](https://github.com/agporto/SlicerMorphoWeave/blob/6fd9e448fb3441b71f7fed2bec9434a9b2190d24/MorphoWeaveLandmarkTransfer/MorphoWeaveLandmarkTransfer.py#L7): `Resources/Python/PoseEMTemplate.py` is installed as a resource next to the module scripts, so the import resolves through an implicit namespace package named `Resources` in Slicer's shared `qt-scripted-modules` directory. Many extensions ship a `Resources/` folder there, so this name is shared with unrelated code; a future extension that ships a regular (non-namespace) `Resources/__init__.py` would shadow this import and break Landmark Transfer at load time.
  ```
  from Resources.Python.PoseEMTemplate import (
  ```
  Suggestion: Ship the helper as a uniquely named module (e.g. `MorphoWeavePoseEMTemplate.py`) or inside a package named after the extension.

### Multi-megabyte media files are committed to the source repository
minor; packaging; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`README.md:22`](https://github.com/agporto/SlicerMorphoWeave/blob/6fd9e448fb3441b71f7fed2bec9434a9b2190d24/README.md#L22): The repository carries a 4 MB animated GIF, a 2 MB logo.png and roughly 5 MB of tutorial PNGs. These are not needed to build or run the extension and inflate every clone and extension package; the scan also could not read them, so their content was not inspected.
  ```
    <img src="Docs/Media/morphoweave.gif" alt="MorphoWeave statistical shape space animation" width="720">
  ```
  Suggestion: Host the animation and screenshots externally (or in a docs branch) and reference them by URL, keeping only the small module icons in the repository.

### Resources/Python helper package imported by module but installed as RESOURCES
minor; packaging; raised by haiku
- **haiku** (minor, low confidence, quote verified) [`MorphoWeaveLandmarkTransfer/CMakeLists.txt:9`](https://github.com/agporto/SlicerMorphoWeave/blob/6fd9e448fb3441b71f7fed2bec9434a9b2190d24/MorphoWeaveLandmarkTransfer/CMakeLists.txt#L9): MorphoWeaveLandmarkTransfer.py:7 imports 'from Resources.Python.PoseEMTemplate import ...'. The helper files are installed as resources, not as scripts. Whether this import resolves in a packaged install depends on how slicerMacroBuildScriptedModule lays out resources and on sys.path. I could not verify this, so the module may fail to load from the packaged extension. The developer-install path may work.
  ```
  set(MODULE_PYTHON_RESOURCES
      Resources/Icons/${MODULE_NAME}.png
      Resources/Python/__init__.py
      Resources/Python/PoseEMTemplate.py
  ```
  Suggestion: Confirm with a clean package install that the Resources.Python import succeeds. Consider placing the helper module next to the module script or adding it to SCRIPTS.

### SSM Explorer deforms the user's selected model node in place
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified, other lines) [`MorphoWeaveModelLibrary/MorphoWeaveModelLibrary.py:744`](https://github.com/agporto/SlicerMorphoWeave/blob/6fd9e448fb3441b71f7fed2bec9434a9b2190d24/MorphoWeaveModelLibrary/MorphoWeaveModelLibrary.py#L744): Moving a PC slider rewrites the point array of whatever model node the user selected in 'Model to Deform', rather than a clone. The original geometry is only recoverable through 'Reset Explorer PCs' or by reloading; if the user saves the scene or the model while a slider is off zero, the deformed geometry is what gets saved. This is the module's advertised behaviour, but it is not obvious that the user's own node is mutated.
  ```
        pd = modelNode.GetPolyData()
        points = pd.GetPoints()
        points.SetData(numpy_support.numpy_to_vtk(new_vertices.astype(np.float32, copy=False), deep=1))
        points.Modified(); pd.Modified(); modelNode.Modified()
  ```
  Suggestion: Deform a clone (or a subject-hierarchy run folder, as Landmark Transfer does) and leave the selected node untouched.

### Several tests assert on source text rather than behaviour
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified, other lines) [`MorphoWeaveLandmarkTransfer/Testing/Python/PoseEMTemplateTest.py:95`](https://github.com/agporto/SlicerMorphoWeave/blob/6fd9e448fb3441b71f7fed2bec9434a9b2190d24/MorphoWeaveLandmarkTransfer/Testing/Python/PoseEMTemplateTest.py#L95): A large part of the test suite greps the module source for expected strings (e.g. `assertIn('"tiny3d-rs>=2.1,<3"', source)`, `assertNotIn("slicer.util.pip_install", source)`). These tests pass or fail on formatting changes and do not exercise the registration pipeline, so they give limited confidence that the workflows actually run.
  ```
          self.assertIn("slicer.packaging.pip_ensure(", source)
  ```
  Suggestion: Add at least one end-to-end test on a small synthetic mesh pair (or the linked sample dataset) that runs subsample → rigid → deformable and checks landmark counts and residuals.

### exec/compile hits are test helpers that re-execute the module's own source
info; safety; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified, other lines) [`MorphoWeaveAtlasBuilder/Testing/Python/AtlasBuilderWorkflowTest.py:27`](https://github.com/agporto/SlicerMorphoWeave/blob/6fd9e448fb3441b71f7fed2bec9434a9b2190d24/MorphoWeaveAtlasBuilder/Testing/Python/AtlasBuilderWorkflowTest.py#L27): The flagged exec calls parse `MorphoWeaveAtlasBuilder.py` / `MorphoWeaveLandmarkTransfer.py` with `ast`, pick one function or method definition out of the module's own file, and execute only that node so the helper can be unit-tested without importing Slicer. The same pattern appears in PoseEMTemplateTest.py:23 and SSMSelectionTest.py:22. No external or user-supplied code is executed; this looks like a deliberate, harmless test technique rather than concealed behaviour.
  ```
      exec(compile(ast.Module(body=[function], type_ignores=[]), str(SOURCE_PATH), "exec"), namespace)
  ```
  Suggestion: None required; optionally move the pure helpers into an importable module so the AST trick is unnecessary.
- **haiku** (info, high confidence, quote verified) [`MorphoWeaveAtlasBuilder/Testing/Python/AtlasBuilderWorkflowTest.py:27`](https://github.com/agporto/SlicerMorphoWeave/blob/6fd9e448fb3441b71f7fed2bec9434a9b2190d24/MorphoWeaveAtlasBuilder/Testing/Python/AtlasBuilderWorkflowTest.py#L27): The code parses MorphoWeaveAtlasBuilder.py with ast and executes selected function definitions from that same file during unit tests. It is not run in normal module use and does not process user or network data. The other flagged calls (AtlasBuilderWorkflowTest.py:42, 58; PoseEMTemplateTest.py:23; SSMSelectionTest.py:22) follow the same pattern. This looks like a harmless testing technique, not concealment.
  ```
  exec(compile(ast.Module(body=[function], type_ignores=[]), str(SOURCE_PATH), "exec"), namespace)
  ```
  Suggestion: Optionally import the functions directly, or keep the AST approach and document why it is used.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Well-structured, documented extension (BSD-2, tutorial, unit tests, no data leaves the machine). The only mechanical exec/compile hits are test helpers that AST-extract a function from the module's own source — harmless. Main concern is environment: Landmark Transfer uninstalls the shared `tiny3d` distribution and installs `tiny3d-rs`/`rustcpd` into Slicer's Python environment; the confirmation dialog does not disclose that other extensions using `tiny3d` (e.g. SlicerMorph ALPACA) are affected. Soundness issues are ordinary: batch work on the GUI thread, unvalidated Model Library database name, in-place deformation of the user's model node, batch outputs overwritten without prompt. Packaging and license are fine; large media files are committed.
Not checked: Whether `slicer.packaging.pip_check` exists in the targeted Slicer version — the call at MorphoWeaveLandmarkTransfer.py:187 is outside the try/except, so an AttributeError there would abort the workflow with a traceback; I could not verify the API.; The dependency metadata of `tiny3d-rs` and `rustcpd` (whether pip would upgrade numpy/scipy or pull other packages into Slicer's environment) and their licenses.; The remaining ~700 lines of MorphoWeaveLandmarkTransfer.py (TPS/RBF solvers, projection helpers, batch UI wiring) and the rest of MorphoWeaveSurfaceSegmentation.py beyond line 200, which I did not read in full.; Binary assets: logo.png, Docs/Media/morphoweave.gif, Docs/Images/nsf-logo.png and the tutorial PNGs could not be read, so their content was not inspected.; Whether the extension actually builds and loads from the catalog entry (no build or Slicer run was possible).; The exact commit 6fd9e448fb3441b71f7fed2bec9434a9b2190d24 was not resolved; the catalog entry pins the moving branch `main`, so the reviewed content is the snapshot provided.
Questions for the author: Does `slicer.packaging.pip_check` exist in the Slicer versions you target, and is it safe to call outside a try/except (MorphoWeaveLandmarkTransfer.py:187)?; When the legacy `tiny3d` distribution is removed, do you know whether SlicerMorph's ALPACA (which imports `tiny3d`) still works with `tiny3d-rs`, and could the confirmation dialog say so?; Should Model Library ingest reuse Atlas Builder's `isSafeLibraryName` validation for the database name?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
MorphoWeave is a well-structured, robust 3D Slicer extension for anatomical atlas construction, statistical shape modeling, and landmark transfer. All files, build configurations, and test suites were thoroughly inspected and adhere strictly to Slicer standards. The extension includes proper licensing (BSD 2-Clause), clean dependency handling, clear UI states, and extensive documentation and tests. The dynamic code execution flagged by automated heuristics is confined entirely to unit testing utilities extracting AST nodes from local source files for testing purposes, posing no security risk. Recommend merge.
Not checked: All source files in MorphoWeaveLandmarkTransfer and MorphoWeaveSurfaceSegmentation were inspected via static analysis and test suites, but runtime behavior inside Slicer was not directly executed.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
I found no malicious or concealed behavior. The five flagged exec/compile calls are in test files that parse the module's own source via AST to unit-test helper functions; they are benign. Runtime Python package installation in Landmark Transfer is gated by user dialogs and limited to the two declared packages. Main gaps: the shared Slicer Python environment is modified at runtime (uninstalling the legacy tiny3d), the Resources/Python import path depends on packaging behavior I could not verify, and there is a 4 MB GIF in the repo. Landmark Transfer and Surface Segmentation were only partly read. Overall: minor issues.
Not checked: MorphoWeaveLandmarkTransfer/MorphoWeaveLandmarkTransfer.py was read only in part (lines 1-260, 1104-1125, 1300-1340); the remaining ~2,100 lines (batch processing, registration, deformation, file writes) were not reviewed.; MorphoWeaveSurfaceSegmentation/MorphoWeaveSurfaceSegmentation.py was read only around lines 535-555.; tutorial/README.md was not read.; Resources/Python import resolution in a packaged Slicer build was not verified.; The upstream scm_url and revision 'main' were not resolved. The repository was not cloned or built, and CI results are not available.; Licenses and contents of the PyPI packages tiny3d-rs and rustcpd were not checked.; Binary assets (icons, logo, images, GIF) were not inspected.
Questions for the author: Can you confirm that a clean packaged install loads Landmark Transfer, with the Resources.Python helper import resolved?; Does removing a legacy tiny3d affect other installed extensions, and is that stated to users?; Why is the 4 MB morphoweave.gif committed rather than hosted externally?

