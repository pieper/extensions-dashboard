# AI review: TomoSAM

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/fsemerar/SlicerTomoSAM.git at commit `e097695161da163f06d529192179bf6b63262c1e`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-07T00:47:53Z; cost $0.03

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | ok | concern |
| environment | concern | ok | concern |
| packaging | ok | ok | ok |
| license | minor | ok | ok |
| soundness | concern | ok | minor |
| utility | ok | ok | ok |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: TomoSAM is a 3D Slicer scripted module that lets a user segment 3D tomography (or other volumetric) images slice-by-slice using Meta's Segment Anything Model (SAM), with include/exclude point prompts, mask interpolation between slices, and a helper to precompute SAM image embeddings (.pkl) either locally or on Colab. It targets researchers segmenting porous/tomographic materials and other volumetric data.
- **flash-lite**: TomoSAM is a 3D Slicer extension that assists with segmenting 3D tomography and other imaging data using the Segment Anything Model (SAM) and precomputed image embeddings.
- **haiku**: TomoSAM is a 3D Slicer scripted module that uses Meta's Segment Anything Model to help segment tomography volumes, using precomputed image embeddings stored as .pkl files. It is for researchers doing segmentation in Slicer and depends on the PyTorch extension.

## Disagreements (start here)

### D1. Embeddings .pkl is unpickled and auto-loaded from the image's folder without confirmation
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`TomoSAM/tomosamLib/tomosamLogic.py:140`](https://github.com/fsemerar/SlicerTomoSAM/blob/e097695161da163f06d529192179bf6b63262c1e/TomoSAM/tomosamLib/tomosamLogic.py#L140): pickle.load executes arbitrary code from the file. The path is not only chosen manually: tomosam.py:562-568 (importPKL) builds `<image basename>.pkl` next to any newly added volume and, if it exists, calls setCurrentPath on the path widget, whose currentPathChanged signal is wired to pathEmbeddings -> read_img_embeddings (tomosam.py:101, 469-480). A user who drags in a shared dataset (e.g. the sample data linked in README.md:16-17) that ships a companion .pkl therefore runs attacker-controlled code inside Slicer with no prompt. The pickle format is inherent to storing torch tensors, but the silent auto-load is not.
  ```
          with open(embeddings_filepath, 'rb') as f:
              self.embeddings = pickle.load(f)
  ```
  Suggestion: Do not auto-load a .pkl found next to a volume; require an explicit user action, and warn before unpickling an untrusted file (or store embeddings in a non-executable format such as .npz/.pt with weights_only loading).
- **haiku** (major, high confidence, quote verified) [`TomoSAM/tomosamLib/tomosamLogic.py:140`](https://github.com/fsemerar/SlicerTomoSAM/blob/e097695161da163f06d529192179bf6b63262c1e/TomoSAM/tomosamLib/tomosamLogic.py#L140): importPKL sets the sibling .pkl path into the embeddings path widget whenever a volume is loaded (tomosam.py 566-568). That widget's currentPathChanged handler calls read_img_embeddings, which runs pickle.load on the file (tomosamLogic.py 140-141) with no integrity check. A user who opens a downloaded dataset with a tampered same-named .pkl runs arbitrary code in Slicer, and the user is not asked to confirm. The tool's own sample data is distributed as a .pkl, so users are likely to trust these files.
  ```
  with open(embeddings_filepath, 'rb') as f:
      self.embeddings = pickle.load(f)
  ```
  Suggestion: Replace pickle with a safe format (e.g. numpy .npz with allow_pickle=False, or safetensors), or at minimum warn the user before loading a .pkl and document the trust requirement. Do not auto-select a .pkl on volume load without confirmation.

### D2. Opening the module pip-installs segment-anything into Slicer's shared Python environment without asking
partial; category environment; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote verified, other lines) [`TomoSAM/tomosamLib/tomosamLogic.py:38`](https://github.com/fsemerar/SlicerTomoSAM/blob/e097695161da163f06d529192179bf6b63262c1e/TomoSAM/tomosamLib/tomosamLogic.py#L38): setupPythonRequirements() is reached from create_sam(), which tomosam.py:152-153 calls from initializeParameterNode() on every module enter, so merely opening TomoSAM installs a package into the Slicer environment with no confirmation dialog. segment-anything's declared install requirements (torch, torchvision, opencv-python, pycocotools, numpy) mean pip may pull opencv-python, which bundles its own Qt and is known to break Slicer, and may upgrade/downgrade the numpy Slicer bundles. I could not inspect the pinned commit's setup.py in this environment, so the exact dependency set is unverified.
  ```
          try:
              from segment_anything import sam_model_registry, SamPredictor
          except ModuleNotFoundError:
              slicer.util.pip_install("https://github.com/facebookresearch/segment-anything/archive/6fdee8f2727f4506cfbbe553e23b895e27956588.zip")
  ```
  Suggestion: Ask the user before installing, and install with constraints that avoid touching Slicer-bundled packages (e.g. `--no-deps` plus explicit, headless-only dependencies, or vendor the small SAM inference code), or document a manual install step.
- **haiku** (major, medium confidence, quote verified) [`TomoSAM/tomosamLib/tomosamLogic.py:66`](https://github.com/fsemerar/SlicerTomoSAM/blob/e097695161da163f06d529192179bf6b63262c1e/TomoSAM/tomosamLib/tomosamLogic.py#L66): When segment_anything is not importable, create_sam (called on module enter from initializeParameterNode) runs slicer.util.pip_install on a GitHub archive. The user is not asked first, and the install changes the shared Slicer Python environment. The URL is pinned to a commit, which limits the risk, but this still happens silently.
  ```
  slicer.util.pip_install("https://github.com/facebookresearch/segment-anything/archive/6fdee8f2727f4506cfbbe553e23b895e27956588.zip")
  ```
  Suggestion: Ask the user for confirmation before installing, or declare the package in the extension's install flow with explicit consent. Confirm that the package's install_requires does not pull packages Slicer bundles (not verified here).

### D3. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D4. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D5. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: minor (concern, ok, minor)**
Ratings: deepseek concern, flash-lite ok, haiku minor


## Findings from some reviewers

### 2.5 GB SAM weights download starts on button press with only a delay notice
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote partly verified) [`TomoSAM/tomosam.py:439`](https://github.com/fsemerar/SlicerTomoSAM/blob/e097695161da163f06d529192179bf6b63262c1e/TomoSAM/tomosam.py#L439): urlretrieve blocks the Qt event loop for the whole multi-minute download with no progress bar or cancel, and checkSAMdownload reads the entire 2.5 GB checkpoint into RAM to hash it (called on every checkSAM, i.e. on each point placement). On low-memory machines this can freeze or exhaust memory. MD5 also gives weak tamper detection compared with SHA-256.
  ```
              urllib.request.urlretrieve(url, self.sam_weights_path)
  ...
          return not os.path.exists(self.sam_weights_path) or not os.path.isfile(self.sam_weights_path) or \
              hashlib.md5(open(self.sam_weights_path, 'rb').read()).hexdigest() != "4b8939a88964f0f4ff5f5b2642c598a6"
  ```
  Suggestion: Download in a background thread/CLI node with progress and cancellation, hash the file in chunks, and prefer SHA-256.
- **haiku** (minor, high confidence, quote verified) [`TomoSAM/tomosam.py:439`](https://github.com/fsemerar/SlicerTomoSAM/blob/e097695161da163f06d529192179bf6b63262c1e/TomoSAM/tomosam.py#L439): onPushSAMweights downloads from a fixed HTTPS URL to the Downloads folder with urlretrieve. The hash is checked only after the full download, and there is no cancel, progress, or disk-space check. This is an explicit user action, so it is not a safety defect, but the file is large and the integrity check is weak.
  ```
  urllib.request.urlretrieve(url, self.sam_weights_path)
  ```
  Suggestion: Verify the hash on the downloaded file in a streaming manner, handle errors, and show progress. Consider SHA-256 instead of MD5.

### Embedding output path ignores the chosen download folder and can write next to a read-only source
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`TomoSAM/tomosam.py:494`](https://github.com/fsemerar/SlicerTomoSAM/blob/e097695161da163f06d529192179bf6b63262c1e/TomoSAM/tomosam.py#L494): os.path.splitext(filepath)[0] is an absolute path, so os.path.join discards self.download_location and the .pkl is written next to the source image — for DICOM-loaded volumes that is the DICOM database cache directory (filepath comes from slicer.dicomDatabase.fileForInstance at line 492), which may be read-only or later cleaned, and it silently pollutes the database folder.
  ```
          output_filepath = os.path.join(self.download_location, os.path.splitext(filepath)[0] + ".pkl")
  ```
  Suggestion: Use os.path.join(self.download_location, os.path.splitext(os.path.basename(filepath))[0] + ".pkl") or let the user pick the output file.
- **haiku** (minor, medium confidence, quote verified) [`TomoSAM/tomosam.py:494`](https://github.com/fsemerar/SlicerTomoSAM/blob/e097695161da163f06d529192179bf6b63262c1e/TomoSAM/tomosam.py#L494): If filepath is absolute, os.path.join discards self.download_location, so the .pkl is written next to the source image rather than in the download folder. The existence check then returns early if a file is already present, so this does not overwrite existing files, but it writes output into the input data folder unexpectedly.
  ```
  output_filepath = os.path.join(self.download_location, os.path.splitext(filepath)[0] + ".pkl")
  ```
  Suggestion: Use os.path.basename or a clearly chosen output folder, and let the user choose the output location.

### LICENSE.txt is the NOSA text for a different NASA project (OceanWATERS)
minor; license; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`LICENSE.txt:15`](https://github.com/fsemerar/SlicerTomoSAM/blob/e097695161da163f06d529192179bf6b63262c1e/LICENSE.txt#L15): The bundled agreement grants the needed rights (LICENSE.txt:72-108) and README.md:92-100 states TomoSAM is released under NOSA, so distribution permission is not in doubt; but the agreement's 'Original Software' designation and the 2020 NASA copyright notice (LICENSE.txt:131-133) refer to OceanWATERS, not TomoSAM, which is confusing for downstream redistributors who must reproduce this notice.
  ```
  Government Agency Original Software Title: Ocean Worlds Autonomy Testbed for
  Exploration Research and Simulation (OceanWATERS)
  ```
  Suggestion: Ship the NOSA text with the correct software title/designation for TomoSAM, or add a short header explaining the derivation from PuMA/OceanWATERS.
- **haiku** (info, medium confidence, quote verified) [`LICENSE.txt:15`](https://github.com/fsemerar/SlicerTomoSAM/blob/e097695161da163f06d529192179bf6b63262c1e/LICENSE.txt#L15): LICENSE.txt names Ocean Worlds Autonomy Testbed (OceanWATERS) as the Original Software and cites 2020, while README.md cites 2017, 2020, and 2021 under PuMA. The grant itself is permissive for distribution, so this is a clarity issue for the catalog, not a blocker.
  ```
  Government Agency Original Software Title: Ocean Worlds Autonomy Testbed for
  ```
  Suggestion: Clarify in the README which NASA software the NOSA text covers and add the correct copyright notice.

### Unguarded node and mask accesses can raise exceptions during normal use
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`TomoSAM/tomosam.py:404`](https://github.com/fsemerar/SlicerTomoSAM/blob/e097695161da163f06d529192179bf6b63262c1e/TomoSAM/tomosam.py#L404): logic.mask starts as np.zeros((1,1,1)) (tomosamLogic.py:19) and is only replaced by backup_mask() once a point is placed, so pressing Accept Mask before any mask exists, or on a slice index beyond the array, raises IndexError. Similarly tomosam.py:250 calls self.ui.markupsInclude.currentNode().GetID() without a None check, and tomosam.py:542 uses the private self.effect.self().onPreview() API, which is fragile across Slicer versions.
  ```
          if ((self.logic.slice_direction == 'Red' and self.logic.mask[self.logic.ind].max() != 0) or
                  (self.logic.slice_direction == 'Green' and self.logic.mask[:, self.logic.ind].max() != 0) or
                  (self.logic.slice_direction == 'Yellow' and self.logic.mask[:, :, self.logic.ind].max() != 0)):
  ```
  Suggestion: Guard mask indexing against the current mask shape and None node selections, and use the public segment-editor effect API instead of effect.self().

### Whole-file read for MD5 check
minor; soundness; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`TomoSAM/tomosam.py:446`](https://github.com/fsemerar/SlicerTomoSAM/blob/e097695161da163f06d529192179bf6b63262c1e/TomoSAM/tomosam.py#L446): checkSAMdownload reads the full ~2.5 GB weights file into memory to compute MD5, and does this on each check, including before every embeddings or point action. This can cause large memory spikes and UI stalls.
  ```
  hashlib.md5(open(self.sam_weights_path, 'rb').read()).hexdigest() != "4b8939a88964f0f4ff5f5b2642c598a6"
  ```
  Suggestion: Stream the file in chunks, cache the verified result, and close the file handle (the current open() is not closed explicitly).

### Multi-megabyte media PNGs are committed to the source repository
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote no quote) [`TomoSAM/Resources/Media/tomosam_workflow.png:1`](https://github.com/fsemerar/SlicerTomoSAM/blob/e097695161da163f06d529192179bf6b63262c1e/TomoSAM/Resources/Media/tomosam_workflow.png#L1): tomosam_workflow.png (~5 MB) and tomosam_diagram.png (~1.9 MB) are documentation images only and are not installed by TomoSAM/CMakeLists.txt, so they do not affect loading; they only bloat the checkout. Not a defect for admission.
  Suggestion: Optionally move large documentation images to a release asset or downscale them.

### No automated tests and no clinical-use disclaimer
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`TomoSAM/CMakeLists.txt:16`](https://github.com/fsemerar/SlicerTomoSAM/blob/e097695161da163f06d529192179bf6b63262c1e/TomoSAM/CMakeLists.txt#L16): Only Slicer's generic tests are enabled; there are no tests of the SAM inference, embedding round-trip, or interpolation logic. The README documents a research workflow and cites a peer-reviewed SoftwareX paper, but does not state that output must not be used for clinical decisions.
  ```
  slicerMacroBuildScriptedModule(
    NAME ${MODULE_NAME}
    SCRIPTS ${MODULE_PYTHON_SCRIPTS}
    RESOURCES ${MODULE_PYTHON_RESOURCES}
    WITH_GENERIC_TESTS
    )
  ```
  Suggestion: Add a small test that loads a tiny synthetic volume plus embeddings and checks mask round-tripping, and add a one-line research-use disclaimer.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
TomoSAM is a well-documented, published extension with a valid catalog entry (EXTENSION_DEPENDS "PyTorch" matches build_dependencies, all Python files installed by CMake, NOSA license present). Two issues should be fixed before offering it: (1) embeddings are loaded with `pickle.load` and the .pkl is auto-loaded from the same folder as any newly added volume, so opening a shared dataset executes arbitrary code with no confirmation; (2) opening the module triggers `slicer.util.pip_install` of segment-anything into Slicer's shared Python environment without asking, which per its declared requirements can pull opencv-python (bundles Qt) and a newer numpy. No telemetry, servers, or reviewer-manipulating text found.
Not checked: The exact source revision: the catalog pins scm_revision "main" (a moving branch), so the reviewed code is the snapshot provided here, not a fixed commit; the stated commit e097695161da163f06d529192179bf6b63262c1e could not be resolved or diffed.; The dependency metadata of the pinned segment-anything zip (https://github.com/facebookresearch/segment-anything/archive/6fdee8f2727f4506cfbbe553e23b895e27956588.zip) — no network access, so the claim that pip pulls opencv-python/numpy is inferred from the upstream project, not verified.; The SAM checkpoint at dl.fbaipublicfiles.com and its MD5 4b8939a88964f0f4ff5f5b2642c598a6 could not be downloaded or verified.; Binary resources (TomoSAM/Resources/Icons/tomosam.png, Resources/Media/*.png) were not inspected as images; only their sizes and CMake references were checked.; The full 3438-line tomosam.ui was only spot-checked (widget names, custom widgets, absence of embedded scripts); no exhaustive review of every widget property.; No build or runtime test was possible: the extension was not configured, built, or loaded in Slicer, so load-time behavior is assessed from source only.; The Colab notebook and the linked Box sample-data download were not executed or inspected beyond their source text.
Questions for the author: Can the automatic .pkl loading next to a dropped volume be removed or gated behind an explicit confirmation, given that the file is unpickled?; Would you accept installing segment-anything with --no-deps (or vendoring the inference code) so that opencv-python and numpy are not pulled into Slicer's environment, and asking the user before any pip install?; Could the SAM weight download and MD5 check be moved off the GUI thread and hashed in chunks (ideally SHA-256)?; Is the NOSA text in LICENSE.txt intended to name OceanWATERS, or can it be updated to reference TomoSAM/PuMA?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
TomoSAM is a well-structured 3D Slicer extension that integrates Segment Anything Model (SAM) predictions and embeddings for 3D tomography segmentation. It correctly uses `PyTorchUtils` for PyTorch management, packs scripts and UI elements cleanly via CMake, and provides clear licensing under the NASA Open Source Agreement. No safety or packaging concerns were identified. 🟢 Recommend merge
Not checked: Full execution of GUI features and PyTorch model prediction in 3D Slicer environment.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
The module is a plausible, legitimately scoped segmentation tool with a clean CMake layout and correct PyTorch dependency declaration. The main concern is that the .pkl embeddings file is unpickled automatically when a same-named file sits next to an opened volume, so a malicious or swapped .pkl executes code on load. Secondary concerns are unconfirmed runtime pip installs and a 2.5 GB weights download with no user consent step. Licensing is NOSA 1.3, which permits distribution. I reviewed only the main module, logic, CMake files, and README; the UI file, notebook, and environment YAMLs were not inspected.
Not checked: TomoSAM/Resources/UI/tomosam.ui (131 KB) and the icon, so widget wiring and the UI file's contents were not verified.; Embeddings/create_embeddings.ipynb and the environment YAMLs were not read in full; the notebook's pickle.dump was seen only through search.; The live repository at commit e097695161da163f06d529192179bf6b63262c1e was not fetched; the review is based on the file contents in the prompt. scm_revision is 'main', so the reviewed commit is unknown.; The segment-anything zip's install_requires, the PyTorchUtils behavior, and the weights URL were not checked against upstream.; Large PNGs (diagram, workflow) were not inspected; they are not code.; No tests were executed, and no Slicer runtime check was run.

