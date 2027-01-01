# AI review: GliomaAI

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/xristosand/SlicerGliomaAI.git at commit `6ce141578c5d4eebd0b97b9fa332500b3c8f1237`
- Context: pull request 2370 to the Extensions Index
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2027-01-01T03:55:01Z; cost $0.11

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | concern |
| environment | concern | ok | concern |
| packaging | minor | ok | minor |
| license | ok | ok | ok |
| soundness | concern | ok | minor |
| utility | minor | ok | ok |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: GliomaAI is a 3D Slicer scripted module (GliomaClassifier) that preprocesses brain MRI (RAS reorientation, SynthStrip skull stripping, N4 bias correction, z-score normalization), classifies gliomas as LGG vs HGG with bundled/downloaded 3D CNNs, and shows Grad-CAM heatmaps in 2D and 3D. It targets researchers and clinicians wanting a no-code, CPU-only glioma grading workflow.
- **flash-lite**: GliomaAI is a 3D Slicer extension for preprocessing brain MRI scans, classifying gliomas as low-grade or high-grade using convolutional neural networks, and visualizing model attention via Grad-CAM.
- **haiku**: GliomaAI is a 3D Slicer module that preprocesses preoperative brain MRI (T1-CE/FLAIR: RAS reorientation, SynthStrip skull stripping, N4 bias correction, z-score normalization) and runs bundled or checksum-verified CNNs to estimate LGG vs HGG glioma grade, with optional Grad-CAM. It is intended for researchers, and the README and module help state that it is research-only.

## Automatic checks (no AI; no vote removes these)

- **check**: Pickle-based data file committed, [`GliomaClassifier/Resources/Models/synthstrip.1.pt`](https://github.com/xristosand/SlicerGliomaAI/blob/6ce141578c5d4eebd0b97b9fa332500b3c8f1237/GliomaClassifier/Resources/Models/synthstrip.1.pt)

## Disagreements (start here)

### D1. All preprocessing and CNN inference run synchronously on the GUI thread
single; category soundness; raised by deepseek; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`GliomaClassifier/GliomaClassifier.py:596`](https://github.com/xristosand/SlicerGliomaAI/blob/6ce141578c5d4eebd0b97b9fa332500b3c8f1237/GliomaClassifier/GliomaClassifier.py#L596): onApplyButton loops over up to four volumes calling logic.process(), which performs 1 mm resampling, SynthStrip inference, a two-stage N4 correction and normalization; onApplyButton_1 (line 617) then runs TensorFlow/PyTorch 3D CNN inference and Grad-CAM. None of this is moved off the GUI thread and no progress dialog is shown, so Slicer appears frozen for many minutes per volume and users may force-quit, losing the scene. The same applies to the first-run pip installs triggered from these handlers.
  ```
          with slicer.util.tryWithErrorDisplay(_("Failed to compute results."), waitCursor=True):
  
              for row in range(volumeList.count):
  ```
  Suggestion: Run the work in a slicer.util.ProgressDialog with processEvents, or in a worker thread (e.g. a CLI-style logic with a progress callback), and report progress per volume and per stage.
- haiku on re-check: **rating concern**: GliomaClassifier/GliomaClassifier.py:596-612: onApplyButton wraps a loop in `with slicer.util.tryWithErrorDisplay(_("Failed to compute results."), waitCursor=True):` and calls `self.logic.process(...)` for each listed volume. Nothing runs on a worker thread. The only progress dialog in the package is in PreProcessing/model_manager.py:60, which is not on this path. onApplyButton_1 (lines 617-682) runs classify_volume and ensure_model synchronously too. The handlers therefore block the GUI for the full processing time, and the wait cursor is the only feedback. This is a real soundness issue. I rate it major under the rubric's soundness convention (long work off the GUI thread or with progress), not as a safety issue, since no data is lost by the code itself. Deepseek's claim of forced quits is speculation about user behavior.
- flash-lite on re-check: **rating ok**: GliomaClassifier/GliomaClassifier.py lines 591-612 shows onApplyButton processing synchronously on GUI thread with tryWithErrorDisplay and waitCursor=True, but ordinary synchronous processing is standard in 3D Slicer scripted modules and not a safety/blocking issue.
- deepseek on re-check: **real: yes, major**: GliomaClassifier/GliomaClassifier.py:591-612: onApplyButton wraps the loop in `with slicer.util.tryWithErrorDisplay(_("Failed to compute results."), waitCursor=True):` and calls `self.logic.process(...)` for each listed volume (max 4) directly on the GUI thread; onApplyButton_1 (lines 615-617) likewise runs prepare_volume, classify_volume and generate_xai_heatmap inline. No progress dialog, no qt.QTimer/cli.runSync off-thread, no cancellation. logic.process (lines 971-1021+) does resampling/SynthStrip/N4/normalization. Real GUI freeze; a soundness/usability defect, not a safety block.

### D2. Exact pin tensorflow==2.19.1 installed into Slicer's shared environment can change bundled numpy/protobuf
partial; category environment; raised by deepseek, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, medium confidence, quote verified) [`GliomaClassifier/PreProcessing/apply_classification.py:40`](https://github.com/xristosand/SlicerGliomaAI/blob/6ce141578c5d4eebd0b97b9fa332500b3c8f1237/GliomaClassifier/PreProcessing/apply_classification.py#L40): The default model (GliomaAI-CNN, checked by default in the UI) requires TensorFlow, so most first-time users will hit this path. tensorflow==2.19.1 declares numpy and protobuf version ranges; installing it into Slicer's environment can upgrade or downgrade numpy/protobuf that Slicer and other extensions rely on, breaking them for the rest of the session. The prompt is generic and does not say which packages will change or how large the download is.
  ```
          if not slicer.util.confirmYesNoDisplay(
              "GliomaAI-CNN requires TensorFlow. Download and install tensorflow==2.19.1 "
              "and its dependencies in Slicer's shared Python environment? "
              "This may update other packages and require a restart.",
  ```
  Suggestion: Avoid installing TensorFlow into Slicer's environment (e.g. ship the default model as TorchScript and run it through PyTorchUtils), or at minimum list the affected packages and sizes in the confirmation and check the resolved versions before installing.
- **haiku** (minor, medium confidence, quote verified, other lines) [`GliomaClassifier/PreProcessing/apply_classification.py:53`](https://github.com/xristosand/SlicerGliomaAI/blob/6ce141578c5d4eebd0b97b9fa332500b3c8f1237/GliomaClassifier/PreProcessing/apply_classification.py#L53): The install is gated by a user prompt, which is good. However, an exact TensorFlow pin brings its own dependency constraints and may conflict with Slicer-bundled packages. The README acknowledges that shared dependencies may change.
  ```
  slicer.util.pip_install("tensorflow==2.19.1")
  ```
  Suggestion: Check the resolved dependency changes on a clean Slicer install, and consider a version range.
- haiku on re-check: **rating concern**: GliomaClassifier/PreProcessing/apply_classification.py:40-53: the TensorFlow path asks via slicer.util.confirmYesNoDisplay, whose text says "This may update other packages and require a restart." Then line 53 runs `slicer.util.pip_install("tensorflow==2.19.1")` into Slicer's shared environment. An exact pin of a large dependency tree can change numpy or protobuf, which Slicer bundles or other extensions use. The consent prompt is a real mitigation, and the prompt discloses the effect. Because the change still lands in the shared environment, I rate it major rather than minor. Haiku's minor is defensible given the prompt.
- flash-lite on re-check: **rating ok**: GliomaClassifier/PreProcessing/apply_classification.py lines 40-46 confirms pip install of tensorflow==2.19.1 is gated by slicer.util.confirmYesNoDisplay.
- deepseek on re-check: **real: yes, major**: GliomaClassifier/PreProcessing/apply_classification.py:40-53: after `slicer.util.confirmYesNoDisplay(...)` the code runs `slicer.util.pip_install("tensorflow==2.19.1")` into Slicer's shared environment. The exact pin drags numpy/protobuf/absl constraints into the environment Slicer bundles; the prompt text only says 'This may update other packages and require a restart' without naming packages or download size. Mitigated by explicit opt-in, so major rather than blocking.

### D3. T1C, FLAIR and preprocessing selectors all bound to the same parameter node field `inputVolume`
single; category soundness; raised by deepseek; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, medium confidence, quote verified, other lines) [`GliomaClassifier/Resources/UI/GliomaClassifier.ui:77`](https://github.com/xristosand/SlicerGliomaAI/blob/6ce141578c5d4eebd0b97b9fa332500b3c8f1237/GliomaClassifier/Resources/UI/GliomaClassifier.ui#L77): inputSelector (line 77-79), inputSelector_1 (line 307-309) and inputSelector_2 (line 348-350) all declare SlicerParameterName `inputVolume`, while GliomaClassifierParameterNode has a single `inputVolume` field (GliomaClassifier.py:118). parameterNodeWrapper.connectGui() therefore binds all three widgets to the same value: choosing a T1C volume writes the parameter and the parameter-changed signal pushes the same node into the FLAIR selector (and into the preprocessing selector), so a user cannot keep different T1C and FLAIR volumes selected. onApplyButton_1 then reads both selectors (GliomaClassifier.py:618-619) and classifies the same volume twice as two modalities, silently producing a wrong two-channel input.
  ```
                <property name="SlicerParameterName" stdset="0">
                 <string>inputVolume</string>
                </property>
  ```
  Suggestion: Give each selector its own parameter (e.g. inputVolume, t1cVolume, flairVolume) in GliomaClassifierParameterNode and the .ui file, or remove SlicerParameterName from the classification selectors.
- haiku on re-check: **rating concern**: GliomaClassifier/Resources/UI/GliomaClassifier.ui:77-78 (`inputVolume`), :307-308 (`inputVolume`) and :348-349 (`inputVolume`) all carry `<property name="SlicerParameterName" stdset="0"> <string>inputVolume</string>`. GliomaClassifier.py:109-118 defines a single `inputVolume` field on the parameter node, and line 311 calls `self._parameterNode.connectGui(self.ui)`, which binds every widget with that parameter name. So the preprocessing, T1C and FLAIR selectors share one value. I could not run Slicer to see the exact sync behavior, but the bindings are in the .ui file. The classification handler (lines 618-619) reads inputSelector_1 and inputSelector_2 directly, so a shared value would make T1C and FLAIR selection interfere with each other. That is a functional defect, and I rate it major.
- flash-lite on re-check: **rating concern**: GliomaClassifier/Resources/UI/GliomaClassifier.ui lines 78, 308, 349 show multiple widgets sharing SlicerParameterName 'inputVolume', binding them to the same parameter node field.
- deepseek on re-check: **real: yes, major**: GliomaClassifier/Resources/UI/GliomaClassifier.ui:77-79 (inputSelector), 307-309 (inputSelector_1) and 348-350 (inputSelector_2) all set `<string>inputVolume</string>` for SlicerParameterName, while GliomaClassifierParameterNode declares a single field `inputVolume: vtkMRMLScalarVolumeNode` (GliomaClassifier.py:118) and the widget calls `self._parameterNode.connectGui(self.ui)` (GliomaClassifier.py:311). All three selectors therefore share one value, so T1C and FLAIR cannot be set independently; onApplyButton_1 reads inputSelector_1/inputSelector_2 (lines 618-619) and would get the same node twice. Core-functionality bug, major.

### D4. nipreps-synthstrip is pip-installed into Slicer's shared Python environment without any confirmation
partial; category environment; raised by deepseek, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`GliomaClassifier/PreProcessing/apply_skull.py:29`](https://github.com/xristosand/SlicerGliomaAI/blob/6ce141578c5d4eebd0b97b9fa332500b3c8f1237/GliomaClassifier/PreProcessing/apply_skull.py#L29): When the user ticks "Skull Stripping" and presses Apply, ensure_synthstrip_installed() silently runs pip into Slicer's shared environment. README line 65 confirms this is automatic ("Selecting skull stripping and clicking Apply automatically installs `nipreps-synthstrip` if missing"). Unlike the TensorFlow path there is no confirmYesNoDisplay, so a user who never intended to modify Slicer's Python environment gets new packages (and possibly changed numpy/scipy/torch versions) that affect every other extension. The package is also a large download and, per its PyPI metadata (which I could not verify here), declares torch as a dependency, so pip could resolve torch from PyPI instead of PyTorchUtils.
  ```
          slicer.util.pip_install("nipreps-synthstrip")
  ```
  Suggestion: Ask the user with slicer.util.confirmYesNoDisplay before installing, state the download size and that shared packages may change, and install with a constraint that keeps the PyTorchUtils-provided torch (or vendor the SynthStrip inference code and reuse the bundled weights).
- **haiku** (major, high confidence, quote verified) [`GliomaClassifier/PreProcessing/apply_skull.py:25`](https://github.com/xristosand/SlicerGliomaAI/blob/6ce141578c5d4eebd0b97b9fa332500b3c8f1237/GliomaClassifier/PreProcessing/apply_skull.py#L25): When a user clicks Apply with skull stripping enabled and the package is missing, Slicer's shared environment is modified with no confirmation. This affects users who never open the module. The TensorFlow path at apply_classification.py:40-46 asks first, so the two paths are inconsistent.
  ```
  from PreProcessing.apply_classification import ensure_torch_installed
  
          ensure_torch_installed()
  
          slicer.util.pip_install("nipreps-synthstrip")
  ```
  Suggestion: Ask for confirmation before installing (as ensure_tensorflow_installed does), and document the packages added. Verify that the resolved dependencies do not pull torch from PyPI or downgrade bundled numpy/scipy.
- haiku on re-check: **rating concern**: GliomaClassifier/PreProcessing/apply_skull.py:25-29: `from PreProcessing.apply_classification import ensure_torch_installed` then `ensure_torch_installed()` then `slicer.util.pip_install("nipreps-synthstrip")`. There is no confirmYesNoDisplay here, unlike apply_classification.py:40. The README (root README.md:65) says "Selecting skull stripping and clicking **Apply** automatically installs `nipreps-synthstrip` if missing." So a user who only ticks skull stripping gets an unprompted change to the shared Python environment, and it can pull in dependencies I did not verify (for example torch or scipy). The inconsistency with the TensorFlow prompt is real. I rate it major under the rubric's rule against package installation without user confirmation. I did not check the package's PyPI metadata, so the size and dependency effects are unverified.
- flash-lite on re-check: **rating concern**: GliomaClassifier/PreProcessing/apply_skull.py lines 25-35 shows slicer.util.pip_install('nipreps-synthstrip') running without user confirmation dialog.
- deepseek on re-check: **real: yes, major**: GliomaClassifier/PreProcessing/apply_skull.py:25-29: on a missing import the code calls `ensure_torch_installed()` then `slicer.util.pip_install("nipreps-synthstrip")` with no confirmYesNoDisplay, unlike the TensorFlow path at apply_classification.py:40-46. Triggered by pressing Apply with 'Skull Stripping' checked; it modifies Slicer's shared Python environment (and can change numpy/scipy versions) for all extensions without the user being asked. Major environment finding.

### D5. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: minor (minor, ok, minor)**
Ratings: deepseek minor, flash-lite ok, haiku concern
- haiku on re-check: **rating minor**: I found no concealed, malicious, or network-exfiltration behavior in the files I read (GliomaClassifier.py:591-682, apply_classification.py:1-130, apply_skull.py:1-60). The real concerns are environment ones: unprompted pip installs (D4) and a TensorFlow pin in the shared environment (D2). Those are not safety blocks. I did not search the whole repo for eval/exec/pickle or review model_manager.py downloads in depth, so I rate this minor rather than ok. Flash-lite's ok is reasonable on the evidence I saw. Haiku's concern overstates it, since the installs are disclosed or user-visible.
- flash-lite on re-check: **rating ok**: Safety review shows no malicious behavior, unauthorized data transmission, or code injection.
- deepseek on re-check: **rating minor**: No network servers, no eval/exec, no telemetry, no deletion of user files found in the files I read (GliomaClassifier.py, apply_classification.py, apply_skull.py, .ui). The only environment-modifying actions are the two pip installs, which belong to the environment criterion; the TensorFlow one is gated by a prompt. I did not read model_manager.py, so the model download source is unverified. Safety: minor.

### D6. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, concern, concern)**
Ratings: deepseek concern, flash-lite ok, haiku concern
- haiku on re-check: **rating concern**: D2 and D4 are both real (apply_classification.py:40-53; apply_skull.py:25-29; root README.md:65). Shared-environment changes happen without prompt on the skull-stripping path, and the TensorFlow pin can change bundled numpy or protobuf after a consent prompt. I rate environment as concern, which matches the rubric's treatment of unprompted installs and exact pins. Flash-lite's ok does not account for the unprompted synthstrip install.
- flash-lite on re-check: **rating concern**: Environment review shows automatic pip install of nipreps-synthstrip without confirmation and exact pins in shared Python environment.
- deepseek on re-check: **rating concern**: Two shared-environment modifications: unconfirmed `slicer.util.pip_install("nipreps-synthstrip")` (apply_skull.py:29) and `slicer.util.pip_install("tensorflow==2.19.1")` (apply_classification.py:53) with an exact pin that can move Slicer-bundled numpy/protobuf. PyTorch itself is correctly routed through PyTorchUtils (apply_classification.py:82-136), which is good. Two major findings -> concern.

### D7. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, minor, concern)**
Ratings: deepseek concern, flash-lite ok, haiku minor
- haiku on re-check: **rating concern**: Soundness has confirmed problems: the synchronous GUI-thread processing (GliomaClassifier.py:596-617, D1) and the shared `inputVolume` binding of three selectors (GliomaClassifier.ui:77-78, 307-308, 348-349, D3). Both are ordinary correctness and UX defects, not safety blocks. I rate soundness as concern. Haiku's minor understates the selector defect, and flash-lite's ok does not reflect either one.
- flash-lite on re-check: **rating minor**: Soundness review shows UI binding bugs and synchronous execution, but no fundamental soundness failure.
- deepseek on re-check: **rating concern**: Soundness defects verified: all long-running work on the GUI thread with no progress (GliomaClassifier.py:591-612, 615-617) and the three selectors bound to one parameter field (GliomaClassifier.ui:77-79/307-309/348-350 vs GliomaClassifier.py:118, 311), which breaks independent T1C/FLAIR selection. Structure otherwise follows ScriptedLoadableModule conventions with observers removed in cleanup (line 251-253). Two major findings -> concern.


## Findings all reviewers agree on

### Registered sample data is generic Slicer testing data with nonexistent thumbnails
minor; utility; raised by deepseek, flash-lite, haiku
- **deepseek** (minor, high confidence, quote verified) [`GliomaClassifier/GliomaClassifier.py:78`](https://github.com/xristosand/SlicerGliomaAI/blob/6ce141578c5d4eebd0b97b9fa332500b3c8f1237/GliomaClassifier/GliomaClassifier.py#L78): registerSampleData() registers "GliomaAI1"/"GliomaClassifier2" pointing at Slicer's generic SlicerTestingData releases (the SHA-256 998cb522... is Slicer's standard MRHead), not glioma MRI, and the thumbnails GliomaClassifier1.png/GliomaClassifier2.png do not exist in Resources/Icons (only GliomaClassifier.png is present). Users trying the module from Sample Data get an unrelated head MR and a missing thumbnail, and the second entry is filed under a different category name.
  ```
          thumbnailFileName=os.path.join(iconsPath, "GliomaClassifier1.png"),
  ```
  Suggestion: Either register a real, license-compatible glioma example (e.g. a public TCIA/BraTS case) with a proper thumbnail, or remove registerSampleData and the startupCompleted connection.
- **flash-lite** (minor, high confidence, quote partly verified) [`GliomaClassifier/GliomaClassifier.py:72`](https://github.com/xristosand/SlicerGliomaAI/blob/6ce141578c5d4eebd0b97b9fa332500b3c8f1237/GliomaClassifier/GliomaClassifier.py#L72): GliomaClassifier.py references sample data thumbnails (GliomaClassifier1.png, GliomaClassifier2.png) and sample data sources, but the corresponding files do not exist in GliomaClassifier/Resources/Icons/ or anywhere in the repository. While non-blocking for extension submission, this causes runtime errors if a user tries to load sample data from the Sample Data module.
  ```
      SampleData.SampleDataLogic.registerCustomSampleDataSource(
          # Category and sample name displayed in Sample Data module
          category="GliomaAI",
          sampleName="GliomaAI1",
          thumbnailFileName=os.path.join(iconsPath, "GliomaClassifier1.png"),
  ...
  ```
  Suggestion: Add the missing sample thumbnail image files or remove the sample data registration if sample data is not bundled or hosted.
- **haiku** (minor, high confidence, quote verified) [`GliomaClassifier/GliomaClassifier.py:78`](https://github.com/xristosand/SlicerGliomaAI/blob/6ce141578c5d4eebd0b97b9fa332500b3c8f1237/GliomaClassifier/GliomaClassifier.py#L78): The repository contains only Resources/Icons/GliomaClassifier.png. The sample-data entries for GliomaAI1 and GliomaClassifier2 will have missing thumbnails. The two entries also use different categories ('GliomaAI' and 'GliomaClassifier'), so they will be listed separately.
  ```
  thumbnailFileName=os.path.join(iconsPath, "GliomaClassifier1.png"),
  ```
  Suggestion: Add the missing thumbnails or reference the existing icon, and use one category name.


## Findings from some reviewers

### CI does not run tests or build the extension
minor; utility; raised by haiku
- **haiku** (minor, high confidence, quote verified, other file) [`.github/workflows/build.yml:12`](https://github.com/xristosand/SlicerGliomaAI/blob/6ce141578c5d4eebd0b97b9fa332500b3c8f1237/.github/workflows/build.yml#L12): The workflow only checks syntax and that the two model files are listed and non-empty. The Slicer unit test (GliomaClassifier.py:1222-1239) is not run in CI, so regressions in preprocessing or loading would not be caught.
  ```
  - name: Check Python syntax
          run: python3 -m compileall -q GliomaClassifier
  ```
  Suggestion: Add a CI job that runs the Slicer extension build and the module test, or at least the preprocessing test with a small sample.

### Catalog scm_revision tracks the floating main branch
minor; packaging; raised by haiku; **quote not found in source**
- **haiku** (minor, high confidence, quote file not found) [`GliomaAI.json (catalog entry, as submitted in the PR):1`](https://github.com/xristosand/SlicerGliomaAI/blob/6ce141578c5d4eebd0b97b9fa332500b3c8f1237/GliomaAI.json (catalog entry, as submitted in the PR)#L1): The index builds whatever is on main at build time, so users may not get the reviewed commit 6ce141578c5d4eebd0b97b9fa332500b3c8f1237. Branch references are allowed by policy, but a pinned commit would make the review reproducible. The catalog file name is inferred from the PR, not read.
  ```
  "scm_revision": "main",
  ```
  Suggestion: Pin scm_revision to the reviewed commit, or document that the branch is tracked.

### Keras HDF5 model loaded with load_model; deserialization of custom layers not verified
minor; safety; raised by haiku
- **haiku** (minor, low confidence, quote verified) [`GliomaClassifier/PreProcessing/apply_classification.py:217`](https://github.com/xristosand/SlicerGliomaAI/blob/6ce141578c5d4eebd0b97b9fa332500b3c8f1237/GliomaClassifier/PreProcessing/apply_classification.py#L217): Loading the bundled proposed_model_final.h5 through Keras can reconstruct layers from the file's config, and legacy HDF5 models may execute code in Lambda layers. The file is the author's and is bundled, so the risk is low. I could not open the binary to check for Lambda layers or custom objects.
  ```
  model = tf.keras.models.load_model(
          model_path,
          compile=False
      )
  ```
  Suggestion: Confirm the model contains no Lambda or custom layers, or load with safe_mode enabled. Publish the file's SHA-256 so users can verify it.

### heatmap_kji / xaiNode referenced outside the block that defines them
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`GliomaClassifier/GliomaClassifier.py:817`](https://github.com/xristosand/SlicerGliomaAI/blob/6ce141578c5d4eebd0b97b9fa332500b3c8f1237/GliomaClassifier/GliomaClassifier.py#L817): heatmap_kji and xaiNode are only assigned inside the `if ... provideXAIcheckBox.checked:` block (lines 754, 751). If the 3D-render branch is reached without that block having run (e.g. the provideXAIcheckBox attribute is absent, so the guard at line 729 is False while renderXAIin3DcheckBox exists), the user gets a NameError instead of the intended message. The normal UI flow disables 3D Render unless XAI is checked, so this is an edge case, but the guard is written as if it handled it.
  ```
              if heatmap_kji is None or xaiNode is None:
  ```
  Suggestion: Initialise heatmap_kji = None and xaiNode = None before the XAI block and keep the guard.

### torch.load without weights_only on model files
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified, other lines) [`GliomaClassifier/PreProcessing/apply_classification.py:247`](https://github.com/xristosand/SlicerGliomaAI/blob/6ce141578c5d4eebd0b97b9fa332500b3c8f1237/GliomaClassifier/PreProcessing/apply_classification.py#L247): _load_pytorch_model first tries torch.jit.load and then falls back to a full pickle-based torch.load. In practice model_path only comes from model_manager.ensure_model() (SHA-256 pinned GitHub release assets) or the bundled .h5, so the content is fixed and this is not a concrete path to harm today; but the fallback executes arbitrary pickle if a model file is ever replaced or a user-supplied path is passed in, and PyTorch now recommends weights_only=True.
  ```
      loaded = torch.load(model_path, 
                          map_location="cpu"
                          )
  ```
  Suggestion: Use torch.load(model_path, map_location="cpu", weights_only=True) for the state-dict/dict case and keep torch.jit.load for TorchScript.
- **haiku** (minor, medium confidence, quote verified) [`GliomaClassifier/PreProcessing/apply_classification.py:247`](https://github.com/xristosand/SlicerGliomaAI/blob/6ce141578c5d4eebd0b97b9fa332500b3c8f1237/GliomaClassifier/PreProcessing/apply_classification.py#L247): If torch.jit.load fails, the code unpickles arbitrary content with torch.load and no weights_only=True. The risk is limited because the downloads are checked against pinned SHA-256 values (model_manager.py:11-34) and the bundled weights are the author's. It would matter if a release were tampered with or a user pointed the model path at an untrusted .pt file.
  ```
  loaded = torch.load(model_path, 
                            map_location="cpu"
                            )
  ```
  Suggestion: Use torch.load(..., weights_only=True), or remove the fallback if only TorchScript models are supported.

### ~45 MB of model weights committed to the source repository
minor; packaging; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`GliomaClassifier/CMakeLists.txt:23`](https://github.com/xristosand/SlicerGliomaAI/blob/6ce141578c5d4eebd0b97b9fa332500b3c8f1237/GliomaClassifier/CMakeLists.txt#L23): The 15 MB Keras model and the 30 MB SynthStrip weights are committed and packaged with every build, while the three optional TorchScript models are correctly excluded via .gitignore and downloaded on demand. The SynthStrip weights are also obtainable from the nipreps-synthstrip package, so committing them duplicates a large binary in the extension package and in the index build cache.
  ```
      Resources/Models/proposed_model_final.h5
      Resources/Models/synthstrip.1.pt
  ```
  Suggestion: Consider downloading the SynthStrip weights on demand (with the existing SHA-256 verification) or documenting why they must be bundled for offline use.

### Committed pickle-based synthstrip.1.pt is the documented upstream SynthStrip weight file
info; safety; raised by deepseek, haiku
- **deepseek** (info, medium confidence, quote verified) [`THIRD_PARTY_NOTICES.md:21`](https://github.com/xristosand/SlicerGliomaAI/blob/6ce141578c5d4eebd0b97b9fa332500b3c8f1237/THIRD_PARTY_NOTICES.md#L21): The automatic check flags a pickle-based data file in the repository. Context indicates a harmless, documented redistribution: THIRD_PARTY_NOTICES.md names the upstream source (FreeSurfer mri_synthstrip), states it is redistributed unmodified under the MIT option, and gives a SHA-256; licenses/SynthStrip-MIT.txt is included. The file is loaded by the nipreps-synthstrip CLI, not by extension code directly. I could not read the binary to verify the checksum.
  ```
  **Bundled file:**
  `GliomaClassifier/Resources/Models/synthstrip.1.pt`
  ```
  Suggestion: Optionally verify the documented SHA-256 in CI so the committed weights stay pinned to the documented upstream file.
- **haiku** (info, medium confidence, quote verified, other file) [`THIRD_PARTY_NOTICES.md:22`](https://github.com/xristosand/SlicerGliomaAI/blob/6ce141578c5d4eebd0b97b9fa332500b3c8f1237/THIRD_PARTY_NOTICES.md#L22): PyTorch .pt files are pickle-based. THIRD_PARTY_NOTICES.md (lines 7-25) describes this file as the unmodified upstream SynthStrip v1 weight with SHA-256 37417f80... I did not read the binary or verify its hash. It looks like an ordinary redistributed weight, not deliberate concealment. Loading is done by the nipreps-synthstrip CLI, which I did not inspect.
  ```
  Resources/Models/synthstrip.1.pt
  ```
  Suggestion: Verify the hash in CMake or CI. Confirm the upstream loader uses weights_only-safe loading.

### No quantitative validation of the shipped models in the README
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`README.md:136`](https://github.com/xristosand/SlicerGliomaAI/blob/6ce141578c5d4eebd0b97b9fa332500b3c8f1237/README.md#L136): The README cites two peer-reviewed papers and clearly states research-only use, which is good practice, but it does not report the accuracy/AUC of the exact weights shipped in Resources/Models or downloaded from the v1.0.0 release, so users cannot judge model performance from the extension itself.
  ```
  - Research use only; clinical safety and diagnostic effectiveness have not been established.
  ```
  Suggestion: Add a short validation table (dataset, cohort size, AUC/accuracy, external test set) for the shipped weights.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
No malicious or concealed behavior found: no telemetry, no image upload, downloads are limited to the project's own GitHub release assets verified by SHA-256, and the bundled SynthStrip weights are documented with license and checksum. The main problems are environment and soundness: `nipreps-synthstrip` is pip-installed into Slicer's shared Python environment with no confirmation dialog, `tensorflow==2.19.1` is exactly pinned and installed into the same environment (pulling numpy/protobuf constraints), all heavy preprocessing and inference run on the GUI thread, and three UI selectors share the same `SlicerParameterName` (`inputVolume`), which makes the T1C and FLAIR selectors mirror each other. Licensing is clear (MIT plus SynthStrip MIT) and the catalog entry/CMake are consistent. Recommend merge only after the environment and parameter-binding issues are addressed.
Not checked: The binary model files (proposed_model_final.h5, synthstrip.1.pt) could not be read, so their contents and the documented SHA-256 values could not be verified.; The GitHub release assets referenced in model_manager.py (resnet10/resnet50/densenet121 TorchScript files) and their checksums could not be downloaded or verified.; PyPI metadata for nipreps-synthstrip (whether it declares torch as a dependency and which numpy/scipy versions it requires) could not be inspected.; The exact source revision: the catalog entry uses scm_revision "main"; I reviewed the snapshot at commit 6ce141578c5d4eebd0b97b9fa332500b3c8f1237 provided in the prompt, not the current tip of main.; No build or runtime testing was possible; the CMake configure/package result and the module's behaviour in Slicer were not executed.; The .ui file was only partially read (lines 40-625); widget names referenced by the Python code were confirmed by search, but the full widget tree was not exhaustively reviewed.
Questions for the author: Why do inputSelector, inputSelector_1 and inputSelector_2 all use SlicerParameterName `inputVolume`? Can T1C and FLAIR be selected independently in practice?; Can the SynthStrip dependency be installed only after an explicit confirmation dialog, and can it be prevented from resolving torch from PyPI instead of PyTorchUtils?; Is TensorFlow 2.19.1 strictly required, or could the default GliomaAI-CNN model be shipped as TorchScript so no TensorFlow install into Slicer's shared environment is needed?; What accuracy/AUC do the shipped weights achieve, and on which datasets were they validated?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
GliomaAI is a well-structured 3D Slicer extension providing MRI preprocessing, glioma grade classification (LGG vs. HGG) using TensorFlow and PyTorch CNN models, and Grad-CAM explainability visualizations. The codebase follows Slicer's scripted module conventions, handles optional package installations safely with user consent, verifies downloaded model weights using SHA-256 checksums, and includes proper licensing and documentation. All admission requirements are met.

🟢 Recommend merge
Not checked: Binary model files (proposed_model_final.h5 and synthstrip.1.pt) and their inner tensor weights / architecture implementation specifics beyond what is visible in Python code.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I found no malicious or concealed behavior and no data transmission. MRI processing is local, and the only network use is SHA-256-verified model downloads from the author's GitHub release. The main concerns are environmental: skull stripping runs pip_install('nipreps-synthstrip') in Slicer's shared Python environment without asking (apply_skull.py:25-29). Model loading falls back to an unrestricted torch.load. The sample-data thumbnails point to missing icon files. scm_revision is the floating 'main' branch. CI only checks syntax and file sizes, with no tests. Overall: needs fixes, none blocking. The binary weights and dependency trees were not inspected.
Not checked: Binary weights were not readable: GliomaClassifier/Resources/Models/proposed_model_final.h5 (15 MB) and synthstrip.1.pt (30 MB). Neither was hash-checked, and the .h5 was not checked for Lambda layers or custom objects.; Remote model URLs and checksums for ResNet10, ResNet50, and DenseNet121 (model_manager.py) were not fetched or compared with the release assets.; The nipreps-synthstrip and tensorflow==2.19.1 dependency trees were not resolved, so whether they pull torch from PyPI or change numpy/scipy is unverified.; The upstream repository at scm_url was not accessed. The commit 6ce141578c5d4eebd0b97b9fa332500b3c8f1237 was not verified, and the catalog entry was taken from the PR description.; The UI file GliomaClassifier/Resources/UI/GliomaClassifier.ui was not read. I did not build or load the extension in Slicer, and no tests were run.
Questions for the author: Why does the skull-stripping path install nipreps-synthstrip without the confirmation used for TensorFlow? Could you add one?; Could you pin scm_revision to a commit and confirm that the bundled synthstrip.1.pt matches SHA-256 37417f80...?; Are GliomaClassifier1.png and GliomaClassifier2.png present in the repository? The listing shows only GliomaClassifier.png.; Could the torch.load fallback use weights_only=True, or be removed now that the shipped models are TorchScript?; Does proposed_model_final.h5 contain any Lambda layers or custom objects? If so, could you document the loading risk?

