# AI review: StrokeSegmentator

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/parvezamu/SlicerStrokeSegmentator at commit `fe24232e16a0c2ae729ac9420e45655331d93a07`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-09T06:22:23Z; cost $0.05

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | ok |
| environment | minor | ok | minor |
| packaging | concern | ok | ok |
| license | concern | ok | concern |
| soundness | concern | ok | concern |
| utility | minor | ok | concern |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: A 3D Slicer scripted module that runs a user-supplied nnU-Net v2 five-fold ensemble (Dataset001_StrokeT1w, 3d_fullres) on a T1-weighted MRI already registered to MNI152 space and loads the predicted chronic ischemic stroke lesion as a segmentation node. It targets stroke researchers; model weights are not bundled and must be downloaded separately from Hugging Face.
- **flash-lite**: StrokeSegmentator is a 3D Slicer scripted module that provides automated chronic ischemic stroke lesion segmentation from T1-weighted MRI using local nnU-Net v2 inference.
- **haiku**: A thin 3D Slicer ScriptedLoadableModule that exports a selected T1w volume to a temporary folder and runs a locally installed nnU-Net v2 (nnUNetv2_predict, five-fold, CPU) with user-selected pretrained checkpoints, then loads the predicted lesion mask back into the scene. It is for researchers doing chronic ischemic stroke lesion segmentation in Slicer.

## Disagreements (start here)

### D1. Five-fold CPU inference runs on the GUI thread with no progress or cancel
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`SlicerStrokeSegmentator/SlicerStrokeSegmentator.py:184`](https://github.com/parvezamu/SlicerStrokeSegmentator/blob/fe24232e16a0c2ae729ac9420e45655331d93a07/SlicerStrokeSegmentator/SlicerStrokeSegmentator.py#L184): onApply calls self.logic.runSegmentation(node) directly, which blocks in subprocess.run for the whole five-fold ensemble on CPU (line 351 forces '-device cpu'). Slicer's UI is frozen for the entire run (likely tens of minutes to hours), the user cannot cancel, and there is no progress reporting, so users may force-quit Slicer and lose scene state.
  ```
          self.applyBtn.enabled = False
          self.statusLabel.setText(
              "Running five-fold stroke lesion segmentation..."
          )
  
          slicer.app.processEvents()
  ```
  Suggestion: Run inference in a worker thread (e.g. a slicer.util.ProgressDialog with a CLI-style worker or a QThread) and offer cancellation; consider exposing GPU device selection.

### D2. Hard-coded trainer name does not match the documented model directory, so the model is never found
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`SlicerStrokeSegmentator/SlicerStrokeSegmentator.py:20`](https://github.com/parvezamu/SlicerStrokeSegmentator/blob/fe24232e16a0c2ae729ac9420e45655331d93a07/SlicerStrokeSegmentator/SlicerStrokeSegmentator.py#L20): MODEL_SUBDIR is built from TRAINER, so missingModelFiles() looks for Dataset001_StrokeT1w/nnUNetTrainerImprovedLossCheckpoints__nnUNetPlans__3d_fullres. README lines 27 and 114 tell users the trainer is nnUNetTrainerBCEDice and to name the folder nnUNetTrainerBCEDice__nnUNetPlans__3d_fullres. Following the README exactly, modelAvailable() is always False, the user gets 'Model not found or incomplete' and the module can never segment anything; even with a matching folder, `-tr nnUNetTrainerImprovedLossCheckpoints` would fail because no such trainer class is provided.
  ```
  DATASET = "Dataset001_StrokeT1w"
  TRAINER = "nnUNetTrainerImprovedLossCheckpoints"
  ```
  Suggestion: Use one trainer name consistently in code, README and the published checkpoint directory (and verify it against the actual checkpoint metadata).
- **haiku** (major, high confidence, quote verified) [`SlicerStrokeSegmentator/SlicerStrokeSegmentator.py:21`](https://github.com/parvezamu/SlicerStrokeSegmentator/blob/fe24232e16a0c2ae729ac9420e45655331d93a07/SlicerStrokeSegmentator/SlicerStrokeSegmentator.py#L21): The code requires a folder named after TRAINER = nnUNetTrainerImprovedLossCheckpoints (MODEL_SUBDIR), and inference passes -tr with that name. README instructs users to rename the checkpoint folder to nnUNetTrainerBCEDice__nnUNetPlans__3d_fullres and to install nnUNetTrainerBCEDice.py. With that layout, missingModelFiles() reports the model as incomplete. Even if the user forces the path, nnUNetv2_predict -tr nnUNetTrainerImprovedLossCheckpoints would fail because that trainer class is not the one documented. Users following the README cannot run segmentation.
  ```
  TRAINER = "nnUNetTrainerImprovedLossCheckpoints"
  PLANS = "nnUNetPlans"
  CONFIGURATION = "3d_fullres"
  ```

### D3. License for the required model weights is not stated
partial; category license; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`README.md:230`](https://github.com/parvezamu/SlicerStrokeSegmentator/blob/fe24232e16a0c2ae729ac9420e45655331d93a07/README.md#L230): The extension cannot do anything without the five checkpoints, yet no license or terms of use are given for them (the Hugging Face model card is not described here). Users and downstream packagers therefore have no stated permission to use or redistribute the weights, and the README explicitly disclaims the Apache-2.0 terms for them.
  ```
  The separate SlicerStrokeSegmentator extension source code is released under the Apache License, Version 2.0, as specified in its source repository. That license should not automatically be assumed to apply to the pretrained model weights.
  ```
  Suggestion: State the license/terms of the published weights explicitly (in the README and on the model card), or clarify that they are research-use-only with the exact conditions.
- **haiku** (major, high confidence, quote verified) [`README.md:230`](https://github.com/parvezamu/SlicerStrokeSegmentator/blob/fe24232e16a0c2ae729ac9420e45655331d93a07/README.md#L230): The catalog-facing JSON says the weights are 'available upon request', and helpText says they are 'distributed separately to authorised users'. README says they are publicly available on Hugging Face and that Apache-2.0 should not be assumed for them. No license for the weights is given. Users cannot tell whether they may download or use the weights, and the extension's description implies a restricted access model that the README contradicts.
  ```
  The separate SlicerStrokeSegmentator extension source code is released under the Apache License, Version 2.0, as specified in its source repository. That license should not automatically be assumed to apply to the pretrained model weights.
  ```

### D4. Long CPU inference runs synchronously on the GUI thread
single; category soundness; raised by haiku; outcome after cross-examination: **not re-checked**
- **haiku** (major, high confidence, quote verified) [`SlicerStrokeSegmentator/SlicerStrokeSegmentator.py:362`](https://github.com/parvezamu/SlicerStrokeSegmentator/blob/fe24232e16a0c2ae729ac9420e45655331d93a07/SlicerStrokeSegmentator/SlicerStrokeSegmentator.py#L362): subprocess.run blocks until nnUNetv2_predict finishes five folds on CPU (-device cpu, line 351). Only one processEvents() call precedes it, so Slicer's UI will freeze for the entire run, with no progress, no cancel option, and possibly a 'not responding' prompt from the OS. Running it with QProcess or a worker thread with progress reporting would avoid this.
  ```
  result = subprocess.run(
                  cmd,
                  env=env,
                  capture_output=True,
                  text=True
              )
  ```

### D5. Required NNUNet/nnunetv2 dependency is not declared
single; category packaging; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`CMakeLists.txt:11`](https://github.com/parvezamu/SlicerStrokeSegmentator/blob/fe24232e16a0c2ae729ac9420e45655331d93a07/CMakeLists.txt#L11): The module only works if nnunetv2 (and PyTorch) are present in Slicer's Python, which the README obtains by installing the NNUNet extension (README lines 40-56). With EXTENSION_DEPENDS 'NA' and empty build_dependencies, a user who installs only StrokeSegmentator gets the runtime error 'nnUNetv2_predict was not found in Slicer's Python environment' (module lines 321-326) and the catalog does not pull in the dependency.
  ```
  set(EXTENSION_DEPENDS "NA")
  ```
  Suggestion: Declare the NNUNet extension in EXTENSION_DEPENDS and build_dependencies (and in the module's parent.dependencies) so the dependency is installed and built in the right order.

### D6. Rating of packaging
rating dispute; category packaging; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: ok (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku ok

### D7. Rating of license
rating dispute; category license; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D8. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D9. Rating of utility
rating dispute; category utility; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: minor (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern


## Findings from some reviewers

### ATLAS test data redistributed via a Google Drive link with unclear terms
minor; license; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`README.md:173`](https://github.com/parvezamu/SlicerStrokeSegmentator/blob/fe24232e16a0c2ae729ac9420e45655331d93a07/README.md#L173): README lines 160-173 point to a Google Drive folder containing 629 ATLAS cases. ATLAS is distributed under its own data-use terms; the README itself tells users to verify redistribution conditions, which suggests the author is not certain the collection may be redistributed. This is not bundled with the extension, so it does not block the extension itself, but it should be clarified.
  ```
  The testing collection contains T1-weighted MRI images and corresponding reference lesion masks. Users should verify image geometry, preprocessing, case correspondence, and applicable dataset access and redistribution conditions before use.
  ```
  Suggestion: State the ATLAS data-use terms and confirm redistribution is permitted, or link only to the official ATLAS portal.

### Apache-2.0 file has no copyright holder
minor; license; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`LICENSE.txt:190`](https://github.com/parvezamu/SlicerStrokeSegmentator/blob/fe24232e16a0c2ae729ac9420e45655331d93a07/LICENSE.txt#L190): The license text is the unmodified Apache-2.0 template with the appendix placeholder left in place, so the file does not identify the copyright owner or the year; attribution required by Apache-2.0 section 4 is therefore not established by the repository itself.
  ```
     Copyright [yyyy] [name of copyright owner]
  ```
  Suggestion: Add a NOTICE/copyright line naming the author and year (e.g. in LICENSE.txt or a NOTICE file).

### Catalog revision is a moving branch and the source repo has a stale legacy metadata file
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote partly verified) [`SlicerStrokeSegmentator.json:4`](https://github.com/parvezamu/SlicerStrokeSegmentator/blob/fe24232e16a0c2ae729ac9420e45655331d93a07/SlicerStrokeSegmentator.json#L4): scm_revision is 'main', so the reviewed content can change without review. The source repo also has SlicerStrokeSegmentator.json in a legacy format (scmurl, depends, status), with a different description ('weights available upon request') from the README. This makes the metadata harder to maintain and can confuse index tooling that reads a file with the same name.
  ```
  "scmrevision": "main",
    "depends": "",
    "description": "Automated chronic ischemic stroke lesion segmentation on T1-weighted MRI registered to MNI152 1 mm isotropic space. Model weights are available upon request."
  ```

### Functionality depends on code and checkpoints downloaded from a third-party host that are not in the reviewed source
minor; safety; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`README.md:84`](https://github.com/parvezamu/SlicerStrokeSegmentator/blob/fe24232e16a0c2ae729ac9420e45655331d93a07/README.md#L84): The custom trainer and the five .pth checkpoints come from a Hugging Face repository (README lines 58-84) and are loaded by nnU-Net, which deserializes checkpoints with torch.load. Nothing here is concealed and the user chooses the source, but the code that actually executes during inference is outside this repository and cannot be reviewed, and a tampered checkpoint or trainer file would run with the user's privileges.
  ```
  [custom_trainer/nnUNetTrainerBCEDice.py](https://huggingface.co/parvezamu/stroke-lesion-segmentation/blob/main/custom_trainer/nnUNetTrainerBCEDice.py)
  ```
  Suggestion: Publish the trainer source in the extension repository (or pin and document a checksum for the weights) so the executed code is reviewable.

### Linux-only hard-coded paths for the Python interpreter and nnUNetv2_predict
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`SlicerStrokeSegmentator/SlicerStrokeSegmentator.py:308`](https://github.com/parvezamu/SlicerStrokeSegmentator/blob/fe24232e16a0c2ae729ac9420e45655331d93a07/SlicerStrokeSegmentator/SlicerStrokeSegmentator.py#L308): The interpreter is assumed to be <bin>/PythonSlicer (no .exe on Windows) and the console script is assumed to be <root>/lib/Python/bin/nnUNetv2_predict, which does not match Windows (lib/Python/Scripts/*.exe) or macOS layouts. On those platforms the module always reports that nnUNetv2_predict is missing, even when nnunetv2 is installed; README line 48 confirms only Linux was verified.
  ```
              pythonPath = os.path.join(
                  slicerBinDir,
                  "PythonSlicer"
              )
  
              predictScript = os.path.join(
  ```
  Suggestion: Use slicer.util.pythonExecutable / sys.executable and locate the console script via importlib.metadata or the Python bin/Scripts directory of the running interpreter.
- **haiku** (minor, medium confidence, quote verified) [`SlicerStrokeSegmentator/SlicerStrokeSegmentator.py:313`](https://github.com/parvezamu/SlicerStrokeSegmentator/blob/fe24232e16a0c2ae729ac9420e45655331d93a07/SlicerStrokeSegmentator/SlicerStrokeSegmentator.py#L313): predictScript is built as <Slicer root>/lib/Python/bin/nnUNetv2_predict. This layout is typical of Linux; on Windows, pip console scripts live under lib/Python/Scripts, and the bin directory may not exist. On those platforms the module will show the 'not found' error even when nnunetv2 is installed. The README says Windows and macOS are not verified (line 48), but the code does not handle the case.
  ```
  predictScript = os.path.join(
                  os.path.dirname(slicerBinDir),
                  "lib",
                  "Python",
                  "bin",
                  "nnUNetv2_predict"
  ```

### Model acquisition instructions are inconsistent and the setup is fragile
minor; utility; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`SlicerStrokeSegmentator/SlicerStrokeSegmentator.py:50`](https://github.com/parvezamu/SlicerStrokeSegmentator/blob/fe24232e16a0c2ae729ac9420e45655331d93a07/SlicerStrokeSegmentator/SlicerStrokeSegmentator.py#L50): The module help text (and the catalog description 'Model weights are available upon request') says weights go only to authorised users, while README lines 191-195 say they are publicly available on Hugging Face. Users cannot tell how to obtain the weights, and even with them the documented setup requires renaming the trainer directory and copying a file into site-packages before anything works.
  ```
          self.parent.helpText = (
              "Automated chronic ischemic stroke lesion segmentation "
              "on T1-weighted MRI registered to MNI152 1 mm space. "
              "Model weights are distributed separately to authorised users."
          )
  ```
  Suggestion: Make the help text, catalog description and README agree on how weights are obtained, and reduce the manual setup steps.
- **haiku** (minor, high confidence, quote verified) [`SlicerStrokeSegmentator/SlicerStrokeSegmentator.py:53`](https://github.com/parvezamu/SlicerStrokeSegmentator/blob/fe24232e16a0c2ae729ac9420e45655331d93a07/SlicerStrokeSegmentator/SlicerStrokeSegmentator.py#L53): SlicerStrokeSegmentator.json says 'Model weights are available upon request', and self.parent.helpText says they are 'distributed separately to authorised users'. README says the weights are publicly available on Hugging Face. Users reading the module help will be misled about whether they can obtain the model.
  ```
  "Model weights are distributed separately to authorised users."
  ```

### Module state kept in QSettings instead of a parameter node; no automated tests
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`SlicerStrokeSegmentator/SlicerStrokeSegmentator.py:118`](https://github.com/parvezamu/SlicerStrokeSegmentator/blob/fe24232e16a0c2ae729ac9420e45655331d93a07/SlicerStrokeSegmentator/SlicerStrokeSegmentator.py#L118): The only state (model directory) is stored in application settings rather than a vtkMRMLScriptedModuleNode, so it is not saved with the scene and cannot be scripted or reproduced; the module also ships no SlicerStrokeSegmentatorTest class, so nothing verifies the model-layout logic that is currently broken.
  ```
          saved = slicer.app.settings().value(
              "SlicerStrokeSegmentator/modelDir",
              ""
          )
  ```
  Suggestion: Add a parameter node for the model directory and a basic test that exercises missingModelFiles()/modelFolder() with a synthetic directory tree.

### README instructs modifying Slicer's shared site-packages to add a custom trainer
minor; environment; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`README.md:86`](https://github.com/parvezamu/SlicerStrokeSegmentator/blob/fe24232e16a0c2ae729ac9420e45655331d93a07/README.md#L86): Users are told to hand-copy a Python file into Slicer's shared Python installation (README lines 90-97 give the exact site-packages path). This modifies the environment used by every module and by the NNUNet extension, is lost on Slicer upgrade, and can break other extensions; it is also code that reviewers of this repository cannot inspect.
  ```
  Copy the trainer into the `nnunetv2/training/nnUNetTrainer/` directory of the Python environment used by the Slicer NNUNet extension.
  ```
  Suggestion: Ship the trainer inside the extension and register it on sys.path at run time, or contribute it upstream, instead of asking users to patch site-packages.
- **haiku** (minor, medium confidence, quote verified) [`README.md:86`](https://github.com/parvezamu/SlicerStrokeSegmentator/blob/fe24232e16a0c2ae729ac9420e45655331d93a07/README.md#L86): README steps 3 direct users to copy nnUNetTrainerBCEDice.py into the nnunetv2 package inside Slicer's bundled Python site-packages. This edits Slicer's shared environment by hand, and it can be overwritten by NNUNet extension updates or reinstalls. The module itself does not check for or install the trainer, so a missing trainer only fails late during inference.
  ```
  Copy the trainer into the `nnunetv2/training/nnUNetTrainer/` directory of the Python environment used by the Slicer NNUNet extension.
  ```

### README model table and step 4 disagree with the code on the trainer
minor; soundness; raised by haiku
- **haiku** (minor, high confidence, quote partly verified) [`README.md:103`](https://github.com/parvezamu/SlicerStrokeSegmentator/blob/fe24232e16a0c2ae729ac9420e45655331d93a07/README.md#L103): The README configuration table and step 4 name nnUNetTrainerBCEDice, while the module and its UI logic use nnUNetTrainerImprovedLossCheckpoints. The documentation and code describe different models, so users cannot tell which trainer and folder are correct.
  ```
  The checkpoint metadata identifies the trainer as `nnUNetTrainerBCEDice`.
  
  After downloading the model, rename the local trainer directory only from:
  nnUNetTrainer__nnUNetPlans__3d_fullres
  
  to:
  ```


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Small, readable scripted module with no network access, no telemetry, no pip installs and no shell execution; the only subprocess call uses an argument list. Blocking-quality problems are functional rather than malicious: the hard-coded trainer name (`nnUNetTrainerImprovedLossCheckpoints`) does not match the documented model layout (`nnUNetTrainerBCEDice__nnUNetPlans__3d_fullres`), so the model check can never pass and the module cannot run as documented; inference runs synchronously on the GUI thread with no progress or cancel; the required NNUNet/nnunetv2 dependency is undeclared; and the model-weight license is explicitly left unspecified. Apache-2.0 covers the source code.
Not checked: Could not verify that the catalog revision fe24232e16a0c2ae729ac9420e45655331d93a07 exists or that scm_url is reachable (no network access).; Could not inspect the Hugging Face model repository, the custom trainer nnUNetTrainerBCEDice.py, the checkpoint metadata, or the weights' license.; Could not inspect the ATLAS Google Drive collection or ATLAS data-use terms.; Could not run the extension, build it, or execute any Slicer/nnU-Net inference to confirm the trainer-name mismatch empirically.; Could not verify the binary icon and screenshot contents (only file sizes were listed).
Questions for the author: Which trainer name is correct for the published checkpoints: nnUNetTrainerImprovedLossCheckpoints (code) or nnUNetTrainerBCEDice (README)?; What license or terms of use apply to the published model weights, and may they be redistributed?; Why is the NNUNet extension not declared in EXTENSION_DEPENDS/build_dependencies when nnunetv2 is required at run time?; Can the custom trainer be shipped inside the extension instead of being copied into Slicer's site-packages by the user?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
StrokeSegmentator is a clean, well-structured 3D Slicer extension that integrates nnU-Net v2 for automated chronic ischemic stroke lesion segmentation. The codebase correctly adheres to Slicer scripted module conventions, handles temporary working directories safely, properly cleans up resources, and avoids unsafe environment modifications. The repository is properly packaged with CMake and includes an Apache 2.0 license. 🟢 Recommend merge.
Not checked: Testing live execution of inference against actual trained model weights (external download)

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I found no malicious or network behavior: inference is local, uses subprocess without a shell, and cleans up its temp folder. The main problems are functional and documentation-level. The module expects trainer folder nnUNetTrainerImprovedLossCheckpoints, but the README tells users to create nnUNetTrainerBCEDice, so the documented setup fails the model check. The predict script path is Linux-specific, inference blocks the GUI thread, and the model's availability and licensing are described inconsistently. I'd call this needs fixes, not a safety rejection.
Not checked: The live scm_url revision 'main' was not resolved; the exact commit reviewed is unknown beyond the given fe24232 reference.; I did not build or load the extension in Slicer, and I did not run inference or test the model.; The Hugging Face model repository, its checkpoints, the custom trainer file, and its license were not accessible or inspected.; The nnunetv2 package and the NNUNet extension's install logic were not inspected.; The screenshot and icon binaries were not examined.; Whether the predict-script path works on macOS or Windows was not verified.

