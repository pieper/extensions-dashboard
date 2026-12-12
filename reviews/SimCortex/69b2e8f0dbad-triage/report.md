# AI review: SimCortex

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/Kaveh-Moradkhani/SlicerSimCortex.git at commit `69b2e8f0dbad74cd248eedfd5e13f45fd8378337`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-08T21:10:34Z; cost $0.04

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | concern |
| environment | ok | ok | ok |
| packaging | minor | ok | ok |
| license | minor | ok | minor |
| soundness | concern | ok | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | no concerns | minor issues |

## What each reviewer says the extension does

- **deepseek**: SimCortex is a Slicer frontend that runs the SimCortex deep-learning cortical surface reconstruction pipeline (in a Docker container pulled from Docker Hub, or an optional local Python environment) on a native T1w MRI and loads the four reconstructed white/pial surface PLY files back into the scene. It targets neuroimaging researchers who need subject-level cortical surface models without installing the full SimCortex stack.
- **flash-lite**: SimCortex is a Slicer scripted module extension that serves as a frontend for the SimCortex deep-learning cortical surface reconstruction pipeline (running via Docker or local Python).
- **haiku**: SimCortex is a Slicer frontend for cortical white and pial surface reconstruction from a native T1w MRI. It saves the selected volume, runs the SimCortex pipeline in a Docker container (or optionally a user-selected external Python), and loads the resulting PLY surfaces into the scene. Its target users are researchers who have Docker and a GPU.

## Disagreements (start here)

### D1. Docker image referenced by mutable tag and pulled without digest pinning or confirmation
single; category safety; raised by haiku; outcome after cross-examination: **not re-checked**
- **haiku** (major, high confidence, quote verified) [`SimCortex/SimCortex.py:1296`](https://github.com/Kaveh-Moradkhani/SlicerSimCortex/blob/69b2e8f0dbad74cd248eedfd5e13f45fd8378337/SimCortex/SimCortex.py#L1296): The module pulls and runs kavehmoradkhani/simcortex:0.2.4 from Docker Hub with the GPU and a read-write mount of the user's output folder. A tag can be re-pushed, and a compromised account would run arbitrary code on users' machines with their file access. Running the image is the advertised function, but the pull happens automatically from the Run button (startDockerImagePull) with no explicit confirmation of the size or source.
  ```
  "-v", inputRoot + ":/input:ro",
  "-v", outputRoot + ":/work",
  "-v", assetsRoot + ":/assets:ro",
  dockerImage,
  ```
  Suggestion: Pin the image by sha256 digest in the default and in validation, and show a confirmation dialog with the image name and approximate size before pulling and before downloading assets.

### D2. The code that actually processes the MRI runs in an unpinned, unreviewable third-party Docker image
single; category safety; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote verified) [`SimCortex/SimCortex.py:136`](https://github.com/Kaveh-Moradkhani/SlicerSimCortex/blob/69b2e8f0dbad74cd248eedfd5e13f45fd8378337/SimCortex/SimCortex.py#L136): The Slicer module is only a frontend; all image processing happens inside `kavehmoradkhani/simcortex:0.2.4` (pulled at line 820, run at 1278-1315) whose contents are not part of this repository and cannot be audited here. The reference is a mutable tag, not a digest, so the image author (or a compromised Docker Hub account/token) can change what executes on users' machines after review, and `docker run` there gets default network access plus a read-write mount of the user's whole chosen output folder (`-v
  ```
          self.dockerImageLineEdit.text = "kavehmoradkhani/simcortex:0.2.4"
  ```

### D3. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern

### D4. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern


## Findings from some reviewers

### Cancel terminates the docker client process, not the container
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`SimCortex/SimCortex.py:685`](https://github.com/Kaveh-Moradkhani/SlicerSimCortex/blob/69b2e8f0dbad74cd248eedfd5e13f45fd8378337/SimCortex/SimCortex.py#L685): onCancelButton calls terminate() or kill() on the QProcess that runs 'docker run --rm'. Killing the docker CLI does not always stop the container, so the GPU job may keep running after the user cancels.
  ```
  self.log("Cancel requested. Terminating backend process...")
          self.pipelineProcess.terminate()
  ```
  Suggestion: Name the container with --name and run 'docker kill <name>' on cancel.

### Duplicate method definition for onBrowseInputVolume
minor; soundness; raised by flash-lite, haiku
- **flash-lite** (minor, high confidence, quote verified) [`SimCortex/SimCortex.py:257`](https://github.com/Kaveh-Moradkhani/SlicerSimCortex/blob/69b2e8f0dbad74cd248eedfd5e13f45fd8378337/SimCortex/SimCortex.py#L257): 
  ```
      def onBrowseInputVolume(self, checked=False):
          filePath = qt.QFileDialog.getOpenFileName(
              slicer.util.mainWindow(),
              "Select native T1w MRI volume",
              "",
              "Volume files (*.nii *.nii.gz *.nrrd *.nhdr *.mha *.mhd *.mgz *.mgh);;All files (*)",
  ```
  Suggestion: Remove the duplicate definition of onBrowseInputVolume or merge them.
- **haiku** (minor, high confidence, quote verified) [`SimCortex/SimCortex.py:257`](https://github.com/Kaveh-Moradkhani/SlicerSimCortex/blob/69b2e8f0dbad74cd248eedfd5e13f45fd8378337/SimCortex/SimCortex.py#L257): The method is defined twice in the same class. The second definition (line 289) silently replaces the first, which has no subject/session update. This is a maintenance hazard and makes the behavior depend on which copy is kept.
  ```
  def onBrowseInputVolume(self, checked=False):
          filePath = qt.QFileDialog.getOpenFileName(
  ```
  Suggestion: Delete the first definition (lines 257-287).

### Integrity check uses a hard-coded MD5 with no independent verification
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`SimCortex/SimCortex.py:1471`](https://github.com/Kaveh-Moradkhani/SlicerSimCortex/blob/69b2e8f0dbad74cd248eedfd5e13f45fd8378337/SimCortex/SimCortex.py#L1471): The archive is verified only against an MD5 hash stored in the same source file. MD5 does not resist deliberate substitution, and the check only guards against corruption or an unexpected change on the Zenodo side. Transport is HTTPS, which limits the risk.
  ```
  expectedMd5 = "8a512091d39299ab3ec36f8b0013673d"
  filename = "SimCortexV2_pretrained_weights_v0.1.6.zip"
  ```
  Suggestion: Use SHA-256 for the check, or verify against a signed or published digest.

### Large Zenodo download (~1 GB) starts from Run without an explicit confirmation
minor; safety; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`SimCortex/SimCortex.py:709`](https://github.com/Kaveh-Moradkhani/SlicerSimCortex/blob/69b2e8f0dbad74cd248eedfd5e13f45fd8378337/SimCortex/SimCortex.py#L709): When the assets are missing, onApplyButton calls downloadPretrainedAssetsForRun, which fetches the Zenodo zip and extracts it under ~/.slicersimcortex without asking the user. The log says it is required only once, but the user is not asked for consent to the network transfer or disk use.
  ```
  if params["backendMode"] == "Docker" and not self.logic.assetsAreValid(params["assetsRoot"]):
      ok = self.downloadPretrainedAssetsForRun()
  ```
  Suggestion: Ask the user to confirm the download size and destination before fetching, and report the destination in the dialog.

### No functional tests; test class is a placeholder
minor; utility; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`SimCortex/Testing/Python/CMakeLists.txt:2`](https://github.com/Kaveh-Moradkhani/SlicerSimCortex/blob/69b2e8f0dbad74cd248eedfd5e13f45fd8378337/SimCortex/Testing/Python/CMakeLists.txt#L2): SimCortexTest only calls delayDisplay and does not exercise the pipeline, asset resolution, or the command builder. The Testing/Python CMake registration is commented out, so ctest does not run it.
  ```
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Add unit tests for getAssetsPaths, getExpectedSurfaceFiles and the zip-member check, and enable them in CMake.

### Stray character in helpText and catalog revision is a branch
minor; soundness; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`SimCortex/SimCortex.py:18`](https://github.com/Kaveh-Moradkhani/SlicerSimCortex/blob/69b2e8f0dbad74cd248eedfd5e13f45fd8378337/SimCortex/SimCortex.py#L18): The module help text contains a stray 'f' line, which shows up in the Slicer module documentation. The catalog entry scm_revision is 'main', so the built extension can change without review. This is a branch reference, not a security finding by itself, but it means the reviewed source may not match what users receive.
  ```
  SimCortex performs cortical surface reconstruction from native T1w MRI.
  f
  
  This Slicer module is a frontend.
  ```
  Suggestion: Remove the stray 'f'. Pin scm_revision to a reviewed commit SHA in the catalog entry.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
No malicious or concealed behavior, no telemetry, and no data leaves the machine beyond downloading the Docker image and the Zenodo weight archive (both HTTPS, zip extraction is path-traversal guarded and MD5-verified). The extension is Apache-2.0, but the license of the downloaded weights and of the Docker image contents is not stated. Main problems are ordinary engineering ones: the actual processing code lives in an unpinned third-party Docker image whose contents cannot be reviewed here; a large Zenodo download runs synchronously on the GUI thread with events pumped, allowing re-entrant runs; a duplicated method, silent coordinate-system fallback, and POSIX-only Docker mount handling. Recommend fixes before offering to users.
Not checked: Contents of the Docker image kavehmoradkhani/simcortex:0.2.4 (torch/MONAI/PyTorch3D/ANTsPy stack, run_pipeline.py) - not accessible from this repository; License terms of the Zenodo record 20767921 pretrained weights and of the SimCortex upstream project; Whether the referenced commit 69b2e8f0dbad74cd248eedfd5e13f45fd8378337 exists; the catalog entry selects the moving branch "main", so this review covers the file contents supplied for review, not a verified commit; No successful build/CI result for this extension was available to me; Actual numerical accuracy/validation of the reconstructed surfaces (no metrics in repo or README)
Questions for the author: Can the Docker image be pinned by digest (e.g. kavehmoradkhani/simcortex@​sha256:...) instead of a mutable tag, and where is the source used to build it?; What license applies to the pretrained weights on Zenodo record 20767921 and to the third-party packages inside the Docker image?; Should the pretrained-asset download be moved off the GUI thread (background thread / QProcess) with an explicit confirmation showing the archive size and destination?; Is Windows/macOS support intended? The Docker volume mounts are built from raw POSIX paths.; Are the installed Resources/UI/SimCortex.ui and the committed Screenshot.png still needed?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
SimCortex is a well-implemented 3D Slicer extension that provides a clean frontend for running the SimCortex cortical surface reconstruction pipeline via Docker or local Python. It downloads necessary pretrained assets from Zenodo securely with MD5 verification, manages inputs/outputs robustly, and automatically loads generated surface models into Slicer. All inspection criteria pass cleanly, with only a minor duplicate method definition in the UI code. 🟢 Recommend merge

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
I found no malicious or concealed behavior, no telemetry, no pip installs or Slicer-environment changes, and no blocking admission issue. The main concerns are supply-chain and consent: the Docker image is referenced by a mutable tag, and large Docker pulls and a ~1 GB Zenodo download start from the Run button without an explicit confirmation. The duplicated browse method and placeholder tests are minor. The catalog pins scm_revision to the branch "main", not a commit. I could not inspect the backend pipeline, Docker image contents, or upstream model licenses.
Not checked: The SimCortex backend (scripts/run_pipeline.py, the simcortex package) and the Docker image contents were not available, so the effect of --overwrite on existing outputs and the container's behavior could not be checked.; The Zenodo record (20767921) licenses and terms of the pretrained weights and of the bundled MNI152 template were not verified.; The Docker Hub repository, its tag history and any digest were not inspected.; The source repository at the commit in the catalog entry was not fetched. Only the files supplied in the review bundle were read, and the revision is the branch 'main'.; The .ui file beyond line 40, the icon and screenshot images, and whether the extension builds or loads in Slicer were not checked.
Questions for the author: Can you pin the Docker image by digest, and add a confirmation before the Docker pull and the ~1 GB asset download?; What does run_pipeline.py --overwrite delete under the output root for an existing subject/session? Please document this.; Can you pin scm_revision to a commit SHA?; What are the license terms for the Zenodo pretrained weights and the MNI152 template?

