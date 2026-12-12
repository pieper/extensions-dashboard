# AI review: SurfaceLearner

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/mturja-vf-ic-bd/SlicerSurfaceLearner at commit `49ee4e521beec8d74a5d0eed0d62044932ce23b2`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-06T09:44:23Z; cost $0.06

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | ok | concern |
| environment | blocking | blocking | blocking |
| packaging | minor | ok | concern |
| license | blocking | ok | blocking |
| soundness | concern | ok | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | needs fixes | needs fixes |

## What each reviewer says the extension does

- **deepseek**: SurfaceLearner lets Slicer users flatten 3D surfaces (e.g. cortical surfaces) into 2D geometry images, train CNN classifiers (SimpleCNN, DenseNet, ResNet, EfficientNet) on those images, and run inference with the trained models. It targets neuroimaging researchers working with surface-based morphometry data.
- **flash-lite**: SurfaceLearner is a 3D Slicer extension providing modules for mapping surface meshes to 2D geometry images and training/applying convolutional neural network classifiers on surfaces.
- **haiku**: SurfaceLearner is a set of three Slicer scripted modules (SurfacePlaneMapper, PlaneCNNTrainer, PlaneCNN) that map brain-like surfaces to 2D geometry images and train or run CNN classifiers on them, for researchers using Slicer/SlicerSALT. It targets users who want to train and apply deep-learning classifiers on surface meshes without coding.

## Disagreements (start here)

### D1. No license file or license statement anywhere in the repository
partial; category license; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (blocking, high confidence, quote verified) [`README.md:1`](https://github.com/mturja-vf-ic-bd/SlicerSurfaceLearner/blob/49ee4e521beec8d74a5d0eed0d62044932ce23b2/README.md#L1): The repository root contains no LICENSE, COPYING or NOTICE file, and neither README.md nor CMakeLists.txt declares any license. A case-insensitive search for license/copyright/GPL/MIT/Apache/BSD across all text files returned no license text. Without terms, the Extensions Index has no permission to redistribute the extension, its bundled sphere templates (SurfacePlaneMapper/geometry_image/Sphere_Template/*.vtk/.obj) or the committed pickle, so the extension cannot be offered to users.
  ```
  # SurfaceLearner
  ```
  Suggestion: Add a LICENSE file (any OSI-approved or otherwise permissive license) at the repository root and reference it from README.md and CMakeLists.txt; confirm the bundled sphere templates and testData are covered by the same terms.
- **haiku** (blocking, medium confidence, quote no quote) no file cited: The snapshot contains no LICENSE, COPYING, or equivalent file, and no license statement appears in the README or module help text. The extension includes third-party-derived code and mesh assets (Sphere_Template/*.obj/.vtk) and downloads torch/monai/pytorch_lightning. Without terms, the index cannot confirm that distribution is permitted.
  Suggestion: Add a LICENSE file to the source repository (any OSI license is acceptable), and state the license of the bundled sphere templates and any third-party code.

### D2. PyTorch and other packages pip-installed at module import, outside the PyTorch extension
partial; category environment; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (blocking, high confidence, quote verified) [`PlaneCNN/PlaneCNNUtil/__init__.py:38`](https://github.com/mturja-vf-ic-bd/SlicerSurfaceLearner/blob/49ee4e521beec8d74a5d0eed0d62044932ce23b2/PlaneCNN/PlaneCNNUtil/__init__.py#L38): `install_requirements()` calls `slicer.util.pip_install(args)` with the list at lines 1-10, which includes `torch>=2.0.0`, `pytorch_lightning>=2.1.0`, `monai>=0.8`, `torchmetrics>=1.2.1`, `scikit_learn`, `tensorboard`, `pandas`, `Pillow`. Because PlaneCNN.py:15 (`ensure_requirements()`), PlaneCNNTrainer.py:20 and SurfacePlaneMapper.py:11 execute this at module import, Slicer imports the module scripts at startup: every user who installs the extension, even without opening the module, gets a silent multi-hundred-MB pip install into Slicer's shared Python environment, with no confirmation dialog. Installing torch via pip instead of PyTorchUtils/the PyTorch extension is explicitly disallowed and can break other extensions and Slicer itself.
  ```
  try:
      ensure_requirements()
  except ImportError:
      install_requirements()
  ```
  Suggestion: Remove the import-time install. Declare PyTorchUtils in EXTENSION_DEPENDS/build_dependencies and use `PyTorchUtils.PyTorchUtilsLogic().installTorch()` (with user confirmation) for torch; for the remaining packages, prompt the user once (e.g. a 'Install dependencies' button or ctk dialog) and install only on explicit consent, or ship them as declared extension dependencies.
- **haiku** (blocking, high confidence, quote verified, other lines) [`PlaneCNN/PlaneCNNUtil/__init__.py:38`](https://github.com/mturja-vf-ic-bd/SlicerSurfaceLearner/blob/49ee4e521beec8d74a5d0eed0d62044932ce23b2/PlaneCNN/PlaneCNNUtil/__init__.py#L38): On import, the module tries ensure_requirements() and falls back to install_requirements(), which calls slicer.util.pip_install on a list that includes torch>=2.0.0, monai, pytorch_lightning, tensorboard, and others. This happens at Slicer startup for any module that imports PlaneCNNUtil, without user confirmation and outside the PyTorch extension. It can change or downgrade shared packages for users who never open the module. The same pattern appears in PlaneCNNTrainer.
  ```
  try:
      ensure_requirements()
  except ImportError:
      install_requirements()
  ```
  Suggestion: Remove the import-time install. Declare PyTorch through the PyTorch extension (build_dependencies/EXTENSION_DEPENDS with PyTorchUtils). Ask the user before installing other packages, and avoid torch>=2.0.0 from PyPI. Apply the same change in PlaneCNNTrainerUtil/__init__.py.

### D3. Same import-time pip install duplicated in the trainer module
single; category environment; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`PlaneCNNTrainer/PlaneCNNTrainerUtil/__init__.py:38`](https://github.com/mturja-vf-ic-bd/SlicerSurfaceLearner/blob/49ee4e521beec8d74a5d0eed0d62044932ce23b2/PlaneCNNTrainer/PlaneCNNTrainerUtil/__init__.py#L38): The identical requirements list and import-time `slicer.util.pip_install` fallback exist in the trainer module (requirements at lines 1-10, `slicer.util.pip_install(args)` at line 35), triggered by PlaneCNNTrainer.py:20. Both copies must be fixed; fixing only one leaves the startup side effect in place.
  ```
  try:
      ensure_requirements()
  except ImportError:
      install_requirements()
  ```
  Suggestion: Apply the same fix as for PlaneCNN/PlaneCNNUtil: no installation at import, torch via PyTorchUtils, other packages only after explicit user confirmation.

### D4. Training completion path raises AttributeError on the logic object
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`PlaneCNNTrainer/PlaneCNNTrainer.py:570`](https://github.com/mturja-vf-ic-bd/SlicerSurfaceLearner/blob/49ee4e521beec8d74a5d0eed0d62044932ce23b2/PlaneCNNTrainer/PlaneCNNTrainer.py#L570): `self` here is DeepLearnerLogic, which has no `InputDirPushButton` attribute (it lives on the widget). After every successful training run this line raises AttributeError inside the worker thread; combined with the missing finishCallback the user sees no error and the 'Load Training Data Directory' button stays disabled.
  ```
  cli_main(args)
  ui.trainingProgressBar.setValue(100)
  ui.StartTrain.enabled = True
  self.InputDirPushButton.enabled = True
  ```
  Suggestion: Use `ui.InputDirPushButton.enabled = True` (the ui object is already passed in) and report exceptions to the user.
- **haiku** (major, high confidence, quote verified) [`PlaneCNNTrainer/PlaneCNNTrainer.py:571`](https://github.com/mturja-vf-ic-bd/SlicerSurfaceLearner/blob/49ee4e521beec8d74a5d0eed0d62044932ce23b2/PlaneCNNTrainer/PlaneCNNTrainer.py#L571): DeepLearnerLogic.process ends by setting widgets that belong to the widget class. self is DeepLearnerLogic, which has no InputDirPushButton, so the call raises AttributeError after training has finished. The exception is then reported as a failure in _runFinished, and the input button is never re-enabled.
  ```
  ui.trainingProgressBar.setValue(100)
          ui.StartTrain.enabled = True
          self.InputDirPushButton.enabled = True
  ```
  Suggestion: Remove the self.InputDirPushButton line. Re-enable the button from the widget's finish callback (_runFinished), not from the logic class.

### D5. Worker-thread exceptions are silently swallowed; _runFinished is never called
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`PlaneCNN/PlaneCNN.py:298`](https://github.com/mturja-vf-ic-bd/SlicerSurfaceLearner/blob/49ee4e521beec8d74a5d0eed0d62044932ce23b2/PlaneCNN/PlaneCNN.py#L298): No finishCallback is passed, so `_runFinished` (line 315) is never invoked and `GetOutput()` is never called. Asynchrony stores the exception in `_Finish(exception=e)` (Asynchrony.py:177) and nobody reads it, so a failed inference (bad model file, missing DX_and_Dem.csv, empty selection) produces no error dialog and the progress bar simply stops. The same pattern is used in PlaneCNNTrainer.py:377-399.
  ```
  self._asynchrony = Asynchrony(
      lambda: self.logic.process(
          file_paths=file_paths,
          model_path=self.ui.ModelDirLineEdit.text,
          save_path=save_path)
  )
  ```
  Suggestion: Pass `finishCallback=self._runFinished` to Asynchrony (or call GetOutput from the callback) and surface the exception with slicer.util.errorDisplay.

### D6. pickle.load of a .p file located next to the user's sphere template
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`SurfacePlaneMapper/geometry_image/tools/perform_sgim_sampling.py:114`](https://github.com/mturja-vf-ic-bd/SlicerSurfaceLearner/blob/49ee4e521beec8d74a5d0eed0d62044932ce23b2/SurfacePlaneMapper/geometry_image/tools/perform_sgim_sampling.py#L114): The user picks a sphere template file; the module then unpickles `<template>_flat.p` from the same directory. Anyone who can place a file next to the template (shared dataset folder, downloaded template bundle) gets code execution in Slicer. Line 120 also writes that pickle into the user's template directory without asking, which fails on read-only locations and silently modifies the user's data folder.
  ```
  if os.path.exists(sphere_template.split(".")[0] + "_flat.p"):
      posw = pickle.load(open(sphere_template.split(".")[0] + "_flat.p", "rb"))
  ```
  Suggestion: Store the cached coordinates as .npy/.npz (numpy) instead of pickle, and write the cache to a temporary or user-chosen cache directory rather than beside the input template.
- **haiku** (minor, medium confidence, quote verified) [`SurfacePlaneMapper/geometry_image/tools/perform_sgim_sampling.py:114`](https://github.com/mturja-vf-ic-bd/SlicerSurfaceLearner/blob/49ee4e521beec8d74a5d0eed0d62044932ce23b2/SurfacePlaneMapper/geometry_image/tools/perform_sgim_sampling.py#L114): get_flat_coordinates loads a pickle from a path derived from the user-selected sphere template, and writes one next to it. A tampered _flat.p file in a shared template folder would execute code when loaded. The split('.')[0] path construction also breaks if a directory name contains a dot.
  ```
  if os.path.exists(sphere_template.split(".")[0] + "_flat.p"):
          posw = pickle.load(open(sphere_template.split(".")[0] + "_flat.p", "rb"))
  ```
  Suggestion: Store the cache as .npy (np.load with allow_pickle=False) or in a user-cache directory, and build the path with os.path.splitext.

### D7. torch.load on user-supplied model files allows arbitrary code execution
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`PlaneCNN/PlaneCNN.py:414`](https://github.com/mturja-vf-ic-bd/SlicerSurfaceLearner/blob/49ee4e521beec8d74a5d0eed0d62044932ce23b2/PlaneCNN/PlaneCNN.py#L414): The module's advertised workflow is 'Load Model' from an arbitrary .pt file or a directory of fold models (line 427 `model = torch.load(path)`; also PlaneCNN/InferenceLib/logic.py:5). torch.load deserializes a pickle, so a model file obtained from a colleague, a paper's supplement, or a download runs arbitrary Python in the user's Slicer process with the user's privileges. The trainer writes such pickles with `torch.save(model.backbone, saved_name)` (EfficientNetTrainer.py:135), so the format is expected to be shared.
  ```
  if os.path.isfile(model_path):
      self.n_fold = 1
      model = torch.load(model_path)
  ```
  Suggestion: Load with `torch.load(path, map_location='cpu', weights_only=True)` (or `torch.jit.load`/state_dict-only loading) and reconstruct the architecture explicitly; if full-object loading is unavoidable, warn the user that only trusted model files should be loaded.
- **haiku** (major, medium confidence, quote verified) [`PlaneCNN/PlaneCNN.py:414`](https://github.com/mturja-vf-ic-bd/SlicerSurfaceLearner/blob/49ee4e521beec8d74a5d0eed0d62044932ce23b2/PlaneCNN/PlaneCNN.py#L414): Models are loaded with torch.load, which unpickles arbitrary Python objects. A model .pt file obtained from another user or downloaded can run code when the user clicks Predict. The path comes from a user-chosen directory.
  ```
  if os.path.isfile(model_path):
              self.n_fold = 1
              model = torch.load(model_path)
  ```
  Suggestion: Use torch.load(path, weights_only=True) or save and load state_dicts, and document that model files must come from trusted sources.

### D8. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D9. Rating of packaging
rating dispute; category packaging; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: minor (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern

### D10. Rating of license
rating dispute; category license; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: blocking (2 of 3)**
Ratings: deepseek blocking, flash-lite ok, haiku blocking

### D11. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern


## Findings from some reviewers

### Automatic pip installation of PyTorch and deep learning packages at module load/import time
blocking; environment; raised by flash-lite; **quote not found in source**
- **flash-lite** (blocking, high confidence, quote quote not found) [`PlaneCNNTrainer/PlaneCNNTrainerUtil/__init__.py:28`](https://github.com/mturja-vf-ic-bd/SlicerSurfaceLearner/blob/49ee4e521beec8d74a5d0eed0d62044932ce23b2/PlaneCNNTrainer/PlaneCNNTrainerUtil/__init__.py#L28): The module automatically installs Python requirements via pip at module import/startup time without user consent (`install_requirements()` is called inside a `try...except ImportError` block when the module utilities are loaded). Furthermore, it attempts to install PyTorch, PyTorch Lightning, and MONAI directly via pip rather than depending on Slicer's PyTorch extension (`PyTorchUtils`), which violates Slicer policy regarding PyTorch and automated package installation at startup.
  ```
  PlaneCNNTrainer/PlaneCNNTrainerUtil/__init__.py:35: slicer.util.pip_install(args)
  ```
  Suggestion: Remove automated `pip_install` calls on import/startup, require user confirmation before installing packages, and declare `PyTorchUtils` in `build_dependencies` / `EXTENSION_DEPENDS` to manage PyTorch installations.

### Bundled sphere templates are not installed by CMake
minor; packaging; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`SurfacePlaneMapper/CMakeLists.txt:16`](https://github.com/mturja-vf-ic-bd/SlicerSurfaceLearner/blob/49ee4e521beec8d74a5d0eed0d62044932ce23b2/SurfacePlaneMapper/CMakeLists.txt#L16): The repository ships 12 sphere template meshes under SurfacePlaneMapper/geometry_image/Sphere_Template/ (sphere_f20_v12.vtk ... sphere_f20480_v10242.obj), but only the icon and .ui file are installed. After installation the templates are absent from the extension directory, so the documented 'Sphere Template' input cannot be taken from the extension itself and users must supply their own file.
  ```
  set(MODULE_PYTHON_RESOURCES
    Resources/Icons/${MODULE_NAME}.png
    Resources/UI/${MODULE_NAME}.ui
    )
  ```
  Suggestion: Either install the templates as module resources (and point the UI at them) or remove them from the repository and document that users must supply a template.

### Developer-only anonymization script with hardcoded personal paths and PHI-like columns
minor; safety; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`PlaneCNNTrainer/DeepLearnerLib/data_utils/utils.py:73`](https://github.com/mturja-vf-ic-bd/SlicerSurfaceLearner/blob/49ee4e521beec8d74a5d0eed0d62044932ce23b2/PlaneCNNTrainer/DeepLearnerLib/data_utils/utils.py#L73): This function (also duplicated at PlaneCNN/InferenceLib/data_utils/utils.py:66-91) copies subject trees with shutil.copytree and drops columns such as ASD_DX, Gender, MRI_Age. It only runs under `__main__`, so it is not executed on import, but it ships developer-specific absolute paths and a half-finished de-identification routine in a distributed extension, which invites users to run an unvalidated anonymizer on clinical data.
  ```
  def anonymize_dataset(FILE_PATHS):
      import shutil
      path = "/Users/mturja/Desktop/sample_dataset"
      output_path = "/Users/mturja/Desktop/sample_dataset_anonymous"
  ```
  Suggestion: Move this script out of the installed module (or delete it) and, if de-identification is a feature, implement it with user-chosen paths and documented guarantees.

### Inference writes predictions.csv into the user's model directory
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`PlaneCNN/PlaneCNN.py:429`](https://github.com/mturja-vf-ic-bd/SlicerSurfaceLearner/blob/49ee4e521beec8d74a5d0eed0d62044932ce23b2/PlaneCNN/PlaneCNN.py#L429): In the multi-fold branch, per-fold predictions are written next to each model.pt inside the model folder the user selected, overwriting any existing predictions.csv there without asking. Users typically treat the model folder as read-only input.
  ```
  np.savetxt(os.path.join(os.path.dirname(path),
                          "predictions.csv"),
             preds.unsqueeze(-1).cpu().numpy(), delimiter=",")
  ```
  Suggestion: Write all outputs under the user-chosen save_path (e.g. save_path/fold_<i>_predictions.csv).

### NameError when the input directory yields no files
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`SurfacePlaneMapper/geometry_image/tools/run.py:29`](https://github.com/mturja-vf-ic-bd/SlicerSurfaceLearner/blob/49ee4e521beec8d74a5d0eed0d62044932ce23b2/SurfacePlaneMapper/geometry_image/tools/run.py#L29): `val` is only assigned inside the loop; if `filenames` is empty (wrong directory layout, wrong file type selected) the trailing block at lines 33-34 raises NameError inside the worker thread, which is then swallowed. Also `total` is 0 in that case, so the division would fail first.
  ```
  c += 1
  val = (c + 1) * 100 // total
  if args["progressBar"] is not None:
      Asynchrony.RunOnMainThread(lambda: args["progressBar"].setValue(val))
  ```
  Suggestion: Guard for an empty file list and report 'no matching input files' to the user before starting the loop.

### No functioning tests
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`PlaneCNN/Testing/Python/CMakeLists.txt:2`](https://github.com/mturja-vf-ic-bd/SlicerSurfaceLearner/blob/49ee4e521beec8d74a5d0eed0d62044932ce23b2/PlaneCNN/Testing/Python/CMakeLists.txt#L2): All three modules register a unittest via slicer_add_python_unittest, but the test bodies are the untouched template stubs that only call delayDisplay('Test passed') (e.g. PlaneCNN/PlaneCNN.py:612, SurfacePlaneMapper/SurfacePlaneMapper.py:345), and the additional Testing/Python CMakeLists are commented out. CI therefore reports passing tests that exercise nothing, including none of the geometry-image projection or model-loading code.
  ```
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Add at least one test that runs run_geom_image on SurfacePlaneMapper/testData and one that loads a small saved model, so regressions are caught.

### Non-existent signal connected on QPushButton in setup()
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`PlaneCNN/PlaneCNN.py:127`](https://github.com/mturja-vf-ic-bd/SlicerSurfaceLearner/blob/49ee4e521beec8d74a5d0eed0d62044932ce23b2/PlaneCNN/PlaneCNN.py#L127): `currentNodeChanged(vtkMRMLNode*)` is a qMRMLNodeComboBox signal; QPushButton has no such signal. Depending on the PythonQt version this either returns False with a warning or raises during setup(), which would prevent the PlaneCNN widget from loading at all. Either way the connection is dead code.
  ```
  self.ui.predictPushButton.connect("currentNodeChanged(vtkMRMLNode*)", self.updateParameterNodeFromGUI)
  self.InputDirPushButton.connect("currentNodeChanged(vtkMRMLNode*)", self.updateParameterNodeFromGUI)
  ```
  Suggestion: Remove these two connections (the buttons already have clicked(bool) handlers at lines 133-135).

### Parameter node is never set in PlaneCNN, so exit() removes an observer from None
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`PlaneCNN/PlaneCNN.py:245`](https://github.com/mturja-vf-ic-bd/SlicerSurfaceLearner/blob/49ee4e521beec8d74a5d0eed0d62044932ce23b2/PlaneCNN/PlaneCNN.py#L245): initializeParameterNode() calls setParameterNode(self.logic.getParameterNode()), which does nothing, so `self._parameterNode` stays None. exit() then calls `self.removeObserver(self._parameterNode, vtk.vtkCommand.ModifiedEvent, ...)` with None, and no GUI state is persisted in the scene despite the docstrings claiming it is.
  ```
  def setParameterNode(self, inputParameterNode):
      """
      Set and observe parameter node.
      Observation is needed because when the parameter node is changed then the GUI must be updated immediately.
      """
      pass
  ```
  Suggestion: Implement setParameterNode as in the other modules (store, observe, call updateGUIFromParameterNode) or remove the parameter-node scaffolding entirely.

### Pretrained ImageNet weights downloaded during training without notice
minor; environment; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`PlaneCNNTrainer/DeepLearnerLib/training/EfficientNetTrainer.py:71`](https://github.com/mturja-vf-ic-bd/SlicerSurfaceLearner/blob/49ee4e521beec8d74a5d0eed0d62044932ce23b2/PlaneCNNTrainer/DeepLearnerLib/training/EfficientNetTrainer.py#L71): `pretrained=True` (also for SEResNet50 at line 89) makes MONAI download ImageNet weights from a remote URL the first time training starts, with no consent prompt and no checksum verification shown to the user. Users on clinical workstations may not expect outbound network access from a Slicer module.
  ```
  if args["model"] == "eff_bn":
      backbone = EfficientNetBN(
          model_name="efficientnet-b0",
          in_channels=args["in_channels"],
          pretrained=True,
          num_classes=2
  ```
  Suggestion: Expose a 'use pretrained weights' checkbox that is off by default, and tell the user when a download will occur.

### SurfacePlaneMapper imports a package installed by the PlaneCNN module
minor; packaging; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`SurfacePlaneMapper/SurfacePlaneMapper.py:9`](https://github.com/mturja-vf-ic-bd/SlicerSurfaceLearner/blob/49ee4e521beec8d74a5d0eed0d62044932ce23b2/SurfacePlaneMapper/SurfacePlaneMapper.py#L9): PlaneCNNUtil is installed by PlaneCNN/CMakeLists.txt, not by SurfacePlaneMapper/CMakeLists.txt. This works only because all three modules share one extension Python path; if PlaneCNN is ever split out or fails to install, SurfacePlaneMapper fails at import. It also means the surface-mapping module pulls in torch/pytorch_lightning/monai requirements it does not use.
  ```
  from PlaneCNNUtil import ensure_requirements
  
  ensure_requirements()
  ```
  Suggestion: Give SurfacePlaneMapper its own requirements helper (it only needs numpy, scipy, Pillow, vtk) or move the shared helper into a common package installed by the extension.
- **haiku** (minor, medium confidence, quote verified) [`SurfacePlaneMapper/SurfacePlaneMapper.py:9`](https://github.com/mturja-vf-ic-bd/SlicerSurfaceLearner/blob/49ee4e521beec8d74a5d0eed0d62044932ce23b2/SurfacePlaneMapper/SurfacePlaneMapper.py#L9): SurfacePlaneMapper.py imports PlaneCNNUtil, which lives in the PlaneCNN module directory and is not in SurfacePlaneMapper's CMake target. SurfacePlaneMapper therefore loads only if PlaneCNN is also installed and on the path.
  ```
  from PlaneCNNUtil import ensure_requirements
  
  ensure_requirements()
  ```
  Suggestion: Give each module its own dependency check, or declare the dependency on the PlaneCNN module explicitly.

### TensorBoard HTTP server started on a user-specified port
minor; safety; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`PlaneCNNTrainer/PlaneCNNTrainer.py:441`](https://github.com/mturja-vf-ic-bd/SlicerSurfaceLearner/blob/49ee4e521beec8d74a5d0eed0d62044932ce23b2/PlaneCNNTrainer/PlaneCNNTrainer.py#L441): No `--host` is passed, so the bind address is TensorBoard's default rather than the 'localhost' value in the address field (that field only builds the browser URL at line 466). Depending on the TensorBoard version this can expose training logs and metrics on all interfaces, and the port (default 6010) is opened without telling the user which interface is bound.
  ```
  tb = program.TensorBoard()
  tb.configure(argv=[None, '--logdir', tb_dirs, '--port', self.ui.tbPortLineEdit.text])
  ```
  Suggestion: Pass `--host 127.0.0.1` explicitly and state in the UI/README that a local web server is started on that port.

### TensorBoard launch is not actually asynchronous
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`PlaneCNNTrainer/PlaneCNNTrainer.py:461`](https://github.com/mturja-vf-ic-bd/SlicerSurfaceLearner/blob/49ee4e521beec8d74a5d0eed0d62044932ce23b2/PlaneCNNTrainer/PlaneCNNTrainer.py#L461): `self.startTBLog()` is evaluated immediately on the GUI thread (blocking while TensorBoard starts), and the resulting object is passed as the Asynchrony `func`; `Start()` is never called, so the Asynchrony is a no-op. The intent of running the server off the GUI thread is not achieved.
  ```
  Asynchrony(self.startTBLog())
  if not "http" in self.ui.tbAddressLineEdit.text:
  ```
  Suggestion: Use `Asynchrony(self.startTBLog).Start()` (pass the callable, then start it) or start the server in a plain background thread.
- **haiku** (minor, medium confidence, quote verified) [`PlaneCNNTrainer/PlaneCNNTrainer.py:461`](https://github.com/mturja-vf-ic-bd/SlicerSurfaceLearner/blob/49ee4e521beec8d74a5d0eed0d62044932ce23b2/PlaneCNNTrainer/PlaneCNNTrainer.py#L461): showTBLog passes the return value of startTBLog() (a TensorBoard object or None) to Asynchrony. The Asynchrony object is never Start()-ed, so the wrapper does nothing. The TensorBoard launch actually happens synchronously on the GUI thread, which can block the UI.
  ```
  Asynchrony(self.startTBLog())
          if not "http" in self.ui.tbAddressLineEdit.text:
  ```
  Suggestion: Call self.startTBLog() directly, or pass the callable to Asynchrony and call Start(). Report launch errors to the user.

### Hard-coded developer-specific paths in utility code
info; soundness; raised by haiku
- **haiku** (info, medium confidence, quote verified) [`PlaneCNN/InferenceLib/data_utils/utils.py:68`](https://github.com/mturja-vf-ic-bd/SlicerSurfaceLearner/blob/49ee4e521beec8d74a5d0eed0d62044932ce23b2/PlaneCNN/InferenceLib/data_utils/utils.py#L68): anonymize_dataset uses /Users/mturja/Desktop paths and removes .DS_Store, which raises ValueError on other systems. It is only reached from __main__, so the impact is low.
  ```
  path = "/Users/mturja/Desktop/sample_dataset"
      output_path = "/Users/mturja/Desktop/sample_dataset_anonymous"
  ```
  Suggestion: Take paths as arguments and handle missing files with discard().

### Large binary mesh and data assets committed to git
info; utility; raised by haiku
- **haiku** (info, low confidence, quote no quote) [`SurfacePlaneMapper/geometry_image/Sphere_Template`](https://github.com/mturja-vf-ic-bd/SlicerSurfaceLearner/blob/49ee4e521beec8d74a5d0eed0d62044932ce23b2/SurfacePlaneMapper/geometry_image/Sphere_Template): The repository contains several MB-scale .obj/.vtk sphere templates, a pickled template, and test data. These could be downloaded on demand or packaged separately, which would keep the source repository lighter.
  Suggestion: Consider hosting the large templates as release assets and downloading them on demand, with checksums.

### No clinical-use disclaimer or model provenance for the ASD classifier
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`PlaneCNNTrainer/README.md:1`](https://github.com/mturja-vf-ic-bd/SlicerSurfaceLearner/blob/49ee4e521beec8d74a5d0eed0d62044932ce23b2/PlaneCNNTrainer/README.md#L1): The extension is aimed at brain-surface classification (the training data format requires a DX_and_Dem.csv with a diagnostic `group` column, and the code drops ASD_DX columns), but no README, help text or acknowledgement states that outputs are research-only and not for diagnosis, nor which data/models were validated. The acknowledgementText fields are literally 'dummy' (PlaneCNN.py:51, PlaneCNNTrainer.py:42, SurfacePlaneMapper.py:41).
  ```
  # PlaneCNN-Training
  ```
  Suggestion: Add a research-use-only disclaimer, describe the training data and validation for any published model, and replace the 'dummy' acknowledgement text.

### Non-standard extension category
info; packaging; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`CMakeLists.txt:8`](https://github.com/mturja-vf-ic-bd/SlicerSurfaceLearner/blob/49ee4e521beec8d74a5d0eed0d62044932ce23b2/CMakeLists.txt#L8): The catalog entry uses category "SurfaceLearner", which is not one of Slicer's standard module categories, so the modules will appear under a new top-level category rather than an existing one. This is descriptive metadata only and does not affect buildability.
  ```
  set(EXTENSION_CATEGORY "SurfaceLearner")
  ```
  Suggestion: Consider a standard category (e.g. 'Surface Models' or 'Informatics') or confirm the custom category is intentional.
- **haiku** (info, low confidence, quote verified) [`CMakeLists.txt:12`](https://github.com/mturja-vf-ic-bd/SlicerSurfaceLearner/blob/49ee4e521beec8d74a5d0eed0d62044932ce23b2/CMakeLists.txt#L12): CMakeLists.txt references Screenshots/SurfaceLearnerWorkflow.png, but the Screenshots/ listing shows only PlaneCNNTrainingUI.png, SurfaceLearnerOverviewImage.png, and input_data_org.jpg. The scan hint lists the file at the repository root, so the link may be broken. This is cosmetic.
  ```
  set(EXTENSION_SCREENSHOTURLS "https://raw.githubusercontent.com/mturja-vf-ic-bd/SlicerSurfaceLearner/main/Screenshots/SurfaceLearnerWorkflow.png https://raw.githubusercontent.com/mturja-vf-ic-bd/SlicerSurfaceLearner/main/Screenshots/SurfaceLearnerOverviewImage.png")
  ```
  Suggestion: Check the screenshot URLs and fix the path.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Three-module surface deep-learning extension with real functionality, but two admission requirements fail. There is no license file anywhere in the repository, so distribution permission is not established (blocking). At module import — which happens for every user who installs the extension, whether or not they open it — `ensure_requirements()` falls back to `slicer.util.pip_install` with `torch>=2.0.0`, `pytorch_lightning`, `monai` and others, bypassing the PyTorch extension (blocking). Safety concerns: `torch.load` and `pickle.load` on user-supplied files, and a TensorBoard server started on a user-specified port. Soundness problems include a no-op parameter node, swallowed worker exceptions, and a non-existent signal connection.
Not checked: The exact commit 49ee4e521beec8d74a5d0eed0d62044932ce23b2 could not be resolved against the GitHub repository; I reviewed the file tree and contents provided for this revision only, and the catalog entry pins scm_revision to the moving branch 'main'.; The automated hint lists large binaries (sphere_f327680_v163842.obj/.vtk/_flat.p, tools/run.sh, Screenshots/SurfaceLearnerWorkflow.png) that do not appear in the file listing of this revision; I could not confirm whether they exist on 'main' or in another revision, so the 'large committed binary' qu; Binary files (PNG/JPG icons, screenshots, .vtk/.obj meshes, the committed .p pickle) were not opened or inspected for embedded content.; No build was run and no Slicer instance was available, so I could not verify that the extension configures, installs, or that the modules load; the PythonQt behaviour of connecting a non-existent signal on QPushButton (PlaneCNN.py:127) is inferred, not observed.; Whether the pip install at import actually succeeds or fails on a stock Slicer (and which torch version it would pull) was not tested.; The upstream license status of third-party code and weights referenced (MONAI EfficientNet/ResNet ImageNet weights, the SimpleITK/SlicerSimpleFilters-derived Asynchrony class) was not verified beyond noting the in-code attribution comment.; The contents of SurfacePlaneMapper/testData/*.txt feature files were not read, so I cannot confirm whether they contain any identifying information.
Questions for the author: Which license governs this extension and the bundled sphere templates/testData? There is currently no LICENSE file.; Can the import-time pip install be replaced with PyTorchUtils (declared in EXTENSION_DEPENDS) plus an explicit user-confirmed install for the remaining packages?; Can model loading use torch.load(..., weights_only=True) or a state_dict-based loader instead of full-object unpickling?; Can the _flat.p cache be stored as .npy in a temp/cache directory instead of a pickle next to the user's template?; Is the 'SurfaceLearner' category intentional, and should the shipped sphere templates be installed as module resources?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): needs fixes
SurfaceLearner is a feature-rich 3D Slicer extension for surface plane mapping and deep learning classification on surface meshes. However, it violates Slicer packaging and environment policies by automatically invoking `slicer.util.pip_install` for PyTorch and deep learning packages (`torch`, `pytorch_lightning`, `monai`, etc.) upon module import/startup without user confirmation, and does not use `PyTorchUtils`. This must be addressed before the extension can be accepted into the catalog.
Not checked: Complete execution of deep learning training loops on live data (not possible without a running Slicer/PyTorch environment).

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
The code is research-grade and mostly self-contained, but the submission is not admissible as-is. The repository snapshot has no LICENSE file, so distribution permission is unclear. PlaneCNNUtil/__init__.py installs PyPI packages including torch>=2.0.0 into Slicer's Python environment at import time, without the PyTorch extension or user consent. PlaneCNN loads models with unrestricted torch.load. Training completion has a bug that raises AttributeError. Several points were not verifiable from the snapshot: the source revision, the binary assets, and runtime behaviour.
Not checked: The source repository at scm_revision 'main' was not fetched, so the revision reviewed and the existence of the branch are unverified.; Binary assets (screenshots, .obj/.vtk templates, sphere_*_flat.p, geometry_image/tools/run.sh) were not read, as the tools only return text. The scan hint about run.sh (4 MB) was not confirmed; the listing shows no such file.; PlaneCNNTrainer/DeepLearnerLib/data_utils, models, pl_modules, prediction, and training files were only partially read. Model code, the full training loop, and the GeomCnnDataModuleKFold were not reviewed.; The vtk_tools.py file and remaining perform_sgim_sampling.py lines (126 onward) were not read.; No Slicer runtime, PyTorch extension version, or CI build results were available, so loading, install behaviour, and tests were not verified.; The .ui files and Testing directories were not inspected.

