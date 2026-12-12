# AI review: Stereotaxia

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/JBeninca/SlicerStereotaxia at commit `4cb5d19136b8b1debddc7c8ef96a2604f274d4ec`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-06T09:38:10Z; cost $0.05

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | blocking | ok | minor |
| environment | concern | minor | minor |
| packaging | concern | ok | concern |
| license | minor | ok | ok |
| soundness | concern | ok | concern |
| utility | concern | ok | concern |
| **overall** | needs fixes | minor issues | needs fixes |

## What each reviewer says the extension does

- **deepseek**: Stereotaxia bundles five scripted modules (Stereotaxia, StereotaxiaLite, find_zFrame, stereo_points, probeView) for stereotactic neurosurgery planning: registering a Micromar/Leksell head frame from CT/MR fiducials, computing frame settings (X/Y/Z, ring, arc, depth) and angles, and reorienting slice views along a trajectory. Its users are neurosurgeons and IGT researchers planning stereotactic procedures in 3D Slicer.
- **flash-lite**: Stereotaxia is a 3D Slicer extension providing modules for stereotactic neurosurgery planning, coordinate computation, and frame localization (such as Leksell frame and Micromar frame).
- **haiku**: Stereotaxia is a bundle of five scripted Slicer modules (Stereotaxia, StereotaxiaLite, find_zFrame, probeView, stereo_points) for planning stereotactic neurosurgery with Micromar and Leksell frames. It is intended for neurosurgery research and planning users who load CT volumes with a stereotactic frame.

## Disagreements (start here)

### D1. Opening the Stereotaxia module clears the whole MRML scene without confirmation
single; category safety; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (blocking, high confidence, quote verified) [`Stereotaxia/Stereotaxia.py:321`](https://github.com/JBeninca/SlicerStereotaxia/blob/4cb5d19136b8b1debddc7c8ef96a2604f274d4ec/Stereotaxia/Stereotaxia.py#L321): setup() ends with self.selectora_botones("Inicializa") (line 278), which reaches this branch and calls slicer.mrmlScene.Clear(0). Any user who merely selects the Stereotaxia module in the module selector loses the current scene (loaded volumes, segmentations, annotations, unsaved planning work) with no prompt and no undo.
  ```
          if modo == "Inicializa":
              slicer.mrmlScene.Clear(0)
  ```
  Suggestion: Do not clear the scene from setup(). Ask for confirmation (slicer.util.confirmOkCancelDisplay) or only clear when the user explicitly presses 'Inicializa'.

### D2. All fiducial and line markup nodes in the scene are deleted without confirmation
single; category safety; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`Stereotaxia/Recursos/utilitarios.py:56`](https://github.com/JBeninca/SlicerStereotaxia/blob/4cb5d19136b8b1debddc7c8ef96a2604f274d4ec/Stereotaxia/Recursos/utilitarios.py#L56): Inicializa_Escena() calls this for vtkMRMLMarkupsFiducialNode and vtkMRMLMarkupsLineNode (Stereotaxia/Stereotaxia.py:560-561, StereotaxiaLite/StereotaxiaLite.py:225-226). Every markup node in the scene, including ones the user created for other purposes, is removed without warning whenever 'Registración' or 'Inicializa' is pressed.
  ```
      def Borra_nodos_por_clase(self, clase):
          nodos = slicer.util.getNodesByClass(clase)
          for nodo in nodos:   # borra nodos antiguos
              print("ha borrado nodo =", nodo.GetName())
              slicer.mrmlScene.RemoveNode(nodo)
  ```
  Suggestion: Only remove nodes this module created (track their IDs), or ask for confirmation before deleting user markups.

### D3. No clinical-use disclaimer or validation statement for a neurosurgical targeting tool
partial; category utility; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`README.md:3`](https://github.com/JBeninca/SlicerStereotaxia/blob/4cb5d19136b8b1debddc7c8ef96a2604f274d4ec/README.md#L3): The extension computes coordinates and angles that a surgeon would dial into a physical stereotactic frame, yet neither README.md nor the module help texts state that it is not a medical device, that results must be verified, or how the method was validated. Users have no basis to judge whether the output is safe to use clinically.
  ```
  [3DSlicer](https://www.slicer.org/) extension for computing stereotactic frame coordinates for neurosurgery planning allowing to work with stereotactic arc settings using a Micromar or Leksell Stereotactic device.
  ```
  Suggestion: Add a clear research-use/not-a-medical-device disclaimer and a short validation summary (phantom and/or clinical) to README.md and the module help texts.
- **haiku** (major, high confidence, quote verified) [`README.md:3`](https://github.com/JBeninca/SlicerStereotaxia/blob/4cb5d19136b8b1debddc7c8ef96a2604f274d4ec/README.md#L3): The README and module help text describe the tool as computing stereotactic coordinates and entry and target angles for surgery planning, but include no statement that it is for research only, that output must be verified against the device, or how accuracy was validated. Users could rely on unverified coordinates for a real procedure.
  ```
  [3DSlicer](https://www.slicer.org/) extension for computing stereotactic frame coordinates for neurosurgery planning allowing to work with stereotactic arc settings using a Micromar or Leksell Stereotactic device.
  ```
  Suggestion: Add a prominent not-for-clinical-use disclaimer, state the validation status and the frame geometry assumptions, and document what users must verify before surgery.

### D4. Saved sessions (including patient images) are written into the extension installation directory
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`Stereotaxia/Stereotaxia.py:785`](https://github.com/JBeninca/SlicerStereotaxia/blob/4cb5d19136b8b1debddc7c8ef96a2604f274d4ec/Stereotaxia/Stereotaxia.py#L785): guarda() (and StereotaxiaLite/StereotaxiaLite.py:397-400) calls SaveSceneToSlicerDataBundleDirectory into <extension install dir>/Archivo/... . On a read-only or system-wide Slicer installation this raises an uncaught exception; otherwise patient data is silently stored inside the application's extension folder, invisible to the user and lost on extension update/reinstall. The JSON is opened with mode 'a' (line 803), so a second save appends invalid JSON.
  ```
          ref_time = time.strftime("%Y%m%d-%H%M%S")
          sceneSaveDirectory = self.moduloPath + "/Archivo/Escena_" + ref_time
          if not os.access(sceneSaveDirectory, os.F_OK):
              os.makedirs(sceneSaveDirectory)
  ```
  Suggestion: Use a user-chosen directory (qt.QFileDialog or slicer.app.defaultScenePath) or a temporary folder, create it with os.makedirs(..., exist_ok=True), write JSON with mode 'w', and report failures with slicer.util.errorDisplay.
- **haiku** (minor, high confidence, quote partly verified) [`Stereotaxia/Stereotaxia.py:786`](https://github.com/JBeninca/SlicerStereotaxia/blob/4cb5d19136b8b1debddc7c8ef96a2604f274d4ec/Stereotaxia/Stereotaxia.py#L786): Save paths are built from the module's install location, not a user-chosen folder. Stereotaxia.py guarda() creates Archivo/Escena_<time> under the install directory, which can be read-only (for example under Program Files on Windows), so saving fails. Users also end up with their patient-related session data in the application folder, where it may be lost when the extension is updated or removed.
  ```
  sceneSaveDirectory = self.moduloPath + "/Archivo/Escena_" + ref_time
  ...
  fp = open(sceneSaveDirectory + "/parametros.json", 'a')
  ```
  Suggestion: Ask the user for an output folder, or write to a user-writable directory such as slicer.app.temporaryPath or a documents folder. Use a context manager and report errors to the user.

### D5. StereotaxiaLite also clears the scene on module open
single; category safety; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`StereotaxiaLite/StereotaxiaLite.py:116`](https://github.com/JBeninca/SlicerStereotaxia/blob/4cb5d19136b8b1debddc7c8ef96a2604f274d4ec/StereotaxiaLite/StereotaxiaLite.py#L116): setup() calls self.selectora_botones("Inicializa") at line 105, so opening StereotaxiaLite wipes the current scene exactly like Stereotaxia. A user following the README tutorial (load CT, then open the module) loses the volume just loaded.
  ```
          if modo == "Inicializa":
              slicer.mrmlScene.Clear(0)
  ```
  Suggestion: Remove the automatic call from setup() and require an explicit, confirmed user action before clearing.

### D6. StereotaxiaLite imports a Recursos package that its CMake does not install
single; category packaging; raised by haiku; outcome after cross-examination: **not re-checked**
- **haiku** (major, medium confidence, quote verified) [`StereotaxiaLite/CMakeLists.txt:5`](https://github.com/JBeninca/SlicerStereotaxia/blob/4cb5d19136b8b1debddc7c8ef96a2604f274d4ec/StereotaxiaLite/CMakeLists.txt#L5): StereotaxiaLite.py imports Recursos (utilitarios, gestion_Fiduciarios, Maquina_Russell_Brown) at module top level. Its CMake installs only StereotaxiaLite.py and an icon. The module loads only if another extension directory happens to provide Recursos on sys.path, so it may fail to load in a clean install.
  ```
  set(MODULE_PYTHON_SCRIPTS
    ${MODULE_NAME}.py
    )
  ```
  Suggestion: Install the Recursos files from the Stereotaxia module into StereotaxiaLite, or make it depend on a shared package. Then test loading StereotaxiaLite in a clean Slicer with only this extension installed.

### D7. find_zFrame does not install the Python module and STL models it imports
partial; category packaging; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`find_zFrame/CMakeLists.txt:5`](https://github.com/JBeninca/SlicerStereotaxia/blob/4cb5d19136b8b1debddc7c8ef96a2604f274d4ec/find_zFrame/CMakeLists.txt#L5): find_zFrame.py:396 does 'from Resources.segmentZframe import segment_zFrame_slicer' and find_zFrame.py:448 reads 'Resources/Leksell_Frame/ZFrame_<X>.stl', but neither Resources/segmentZframe.py, Resources/__init__.py nor the seven Leksell_Frame STL files are listed in MODULE_PYTHON_SCRIPTS/MODULE_PYTHON_RESOURCES. In an installed extension the segmentation and 'Generate Model' buttons fail with ImportError / missing-file errors even though the files exist in the source repository.
  ```
  set(MODULE_PYTHON_SCRIPTS
    ${MODULE_NAME}.py
    )
  
  set(MODULE_PYTHON_RESOURCES
    Resources/Icons/${MODULE_NAME}.png
  ```
  Suggestion: Add Resources/__init__.py and Resources/segmentZframe.py to MODULE_PYTHON_SCRIPTS and the Leksell_Frame STL files to MODULE_PYTHON_RESOURCES.
- **haiku** (major, high confidence, quote verified) [`find_zFrame/CMakeLists.txt:9`](https://github.com/JBeninca/SlicerStereotaxia/blob/4cb5d19136b8b1debddc7c8ef96a2604f274d4ec/find_zFrame/CMakeLists.txt#L9): find_zFrame.py imports `from Resources.segmentZframe import segment_zFrame_slicer` at call time and reads `Resources/Leksell_Frame/ZFrame_*.stl` for 'Generate Model'. The module's CMake lists only the main script and an icon, so the installed extension will raise ImportError or a file-not-found error when the user clicks Segment or Generate Model, which breaks the core find_zFrame feature.
  ```
  set(MODULE_PYTHON_RESOURCES
    Resources/Icons/${MODULE_NAME}.png
    )
  ```
  Suggestion: Add Resources/segmentZframe.py, Resources/__init__.py and Resources/Leksell_Frame/* (or the STL files needed) to MODULE_PYTHON_SCRIPTS / MODULE_PYTHON_RESOURCES, then verify on a built package.

### D8. probeView looks up slice nodes by view name and crashes on Apply
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`probeView/probeView.py:208`](https://github.com/JBeninca/SlicerStereotaxia/blob/4cb5d19136b8b1debddc7c8ef96a2604f274d4ec/probeView/probeView.py#L208): 'Red', 'Yellow' and 'Green' are slice view names, not MRML node names, so GetNodesByName returns an empty collection and GetItemAsObject(0) returns None; setSlicePoseFromSliceNormalAndPosition then dereferences None (sliceNormal[1]) and raises. The module's only function (reorienting slices along the trajectory) therefore does not work.
  ```
      if en_Red:
        sliceNode = slicer.mrmlScene.GetNodesByName("Red").GetItemAsObject(0)
        setSlicePoseFromSliceNormalAndPosition(sliceNode, R[:,2].tolist(), start)
  ```
  Suggestion: Use slicer.app.layoutManager().sliceWidget('Red').mrmlSliceNode() (or slicer.mrmlScene.GetNodeByID('vtkMRMLSliceNodeRed')) and guard against None.

### D9. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (blocking, ok, minor)**
Ratings: deepseek blocking, flash-lite ok, haiku minor

### D10. Rating of packaging
rating dispute; category packaging; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D11. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D12. Rating of utility
rating dispute; category utility; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern


## Findings all reviewers agree on

### scipy is pip-installed into Slicer's shared Python without asking the user
major; environment; raised by deepseek, flash-lite, haiku
- **deepseek** (major, high confidence, quote verified, other lines) [`find_zFrame/Resources/segmentZframe.py:8`](https://github.com/JBeninca/SlicerStereotaxia/blob/4cb5d19136b8b1debddc7c8ef96a2604f274d4ec/find_zFrame/Resources/segmentZframe.py#L8): Pressing 'Segment' in find_zFrame can silently install scipy from PyPI into Slicer's Python environment. scipy is bundled with Slicer, so this can replace or shadow the bundled version for all extensions and for users who never open this module, and it happens without any confirmation dialog.
  ```
      try:
          import scipy
      except ImportError as e:
          slicer.util.pip_install('scipy')
  ```
  Suggestion: Remove the pip_install fallback and report a clear error if scipy is unavailable, or ask the user for explicit confirmation before installing anything.
- **flash-lite** (major, high confidence, quote verified, other lines) [`find_zFrame/Resources/segmentZframe.py:8`](https://github.com/JBeninca/SlicerStereotaxia/blob/4cb5d19136b8b1debddc7c8ef96a2604f274d4ec/find_zFrame/Resources/segmentZframe.py#L8): Installing packages (`scipy`) dynamically at module execution / runtime via `slicer.util.pip_install` without explicit user confirmation violates Slicer environment rules and can cause unpredictable environment changes or conflicts.
  ```
      try:
          import scipy
      except ImportError as e:
          slicer.util.pip_install('scipy')
  ```
  Suggestion: Declare scipy as a build/extension dependency or prompt/inform the user before installation.
- **haiku** (minor, medium confidence, quote verified, other lines) [`find_zFrame/Resources/segmentZframe.py:8`](https://github.com/JBeninca/SlicerStereotaxia/blob/4cb5d19136b8b1debddc7c8ef96a2604f274d4ec/find_zFrame/Resources/segmentZframe.py#L8): segment_zFrame_slicer calls slicer.util.pip_install('scipy') when scipy import fails. This happens silently on the first segmentation and modifies the shared Python environment. Slicer normally bundles scipy, so the fallback is rarely needed, but it is still an install without consent.
  ```
  try:
          import scipy
      except ImportError as e:
          slicer.util.pip_install('scipy')
  ```
  Suggestion: Show a confirmation dialog before installing, or declare scipy as a requirement checked by the user. Remove the unused 'import pdb' at the top of the same file.


## Findings from some reviewers

### Bundled binary assets and adapted third-party code have no stated terms
minor; license; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`find_zFrame/find_zFrame.py:468`](https://github.com/JBeninca/SlicerStereotaxia/blob/4cb5d19136b8b1debddc7c8ef96a2604f274d4ec/find_zFrame/find_zFrame.py#L468): The ICP routine is described as based on CMFreg code, but no license notice for that project is included, and the bundled Leksell_Frame STL models, Resources/Espacio_Marco/*.vtk/*.h5 assets and the two Micromar .xlsx tables have no provenance or terms. Redistribution permission for these files is therefore unverified.
  ```
      ## Iterative Closest Point surface to suface registration, based on https://github.com/DCBIA-OrthoLab/CMFreg/blob/b5898deaf8e2017cefcaf03d61aba78e625fc924/SurfaceRegistration/SurfaceRegistration.py#L707
  ```
  Suggestion: State the origin and license of the STL/VTK/H5/XLSX assets and add the CMFreg license notice (or confirm compatibility) for the adapted ICP code.

### Generic top-level package names could collide with other extensions
minor; environment; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`Stereotaxia/Stereotaxia.py:13`](https://github.com/JBeninca/SlicerStereotaxia/blob/4cb5d19136b8b1debddc7c8ef96a2604f274d4ec/Stereotaxia/Stereotaxia.py#L13): The modules import top-level packages named 'Recursos' and 'Resources' (Stereotaxia.py:13-15, find_zFrame.py:396). Slicer's shared sys.path can resolve these to another extension's package with the same name, which causes an ImportError or wrong code to load. Stereotaxia.py also calls reload() on these modules at import time.
  ```
  from Recursos import Maquina_Russell_Brown
  from Recursos import utilitarios
  from Recursos import gestion_Fiduciarios 
  
  reload(Maquina_Russell_Brown)
  ```
  Suggestion: Rename the packages with a unique prefix (for example stereotaxia_recursos), use relative imports, and remove the reload() calls.

### Large binaries are committed to the source repository
minor; packaging; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`Stereotaxia/Stereotaxia.py:52`](https://github.com/JBeninca/SlicerStereotaxia/blob/4cb5d19136b8b1debddc7c8ef96a2604f274d4ec/Stereotaxia/Stereotaxia.py#L52): The repository root contains a 21 MB CTHeadFrame.nrrd, a 4 MB demo mp4 and a 4 MB Fantasma_Modelo.vtk, which the sample-data registration fetches from GitHub raw. Committing large data inflates clones and history. I did not inspect these files because they were not provided in the text.
  ```
  uris='https://github.com/JBeninca/SlicerStereotaxia/raw/main/CTHeadFrame.nrrd',
            fileNames='CTHeadFrame.nrrd',
  ```
  Suggestion: Host large sample data as a release asset or in the Slicer sample-data storage, and keep the repository small.

### Leftover debugger import in the segmentation helper
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`find_zFrame/Resources/segmentZframe.py:1`](https://github.com/JBeninca/SlicerStereotaxia/blob/4cb5d19136b8b1debddc7c8ef96a2604f274d4ec/find_zFrame/Resources/segmentZframe.py#L1): pdb is imported at module level in shipped code; combined with the unguarded array indexing and histogram assumptions in segment_zFrame (e.g. line 25 indexing an empty array), an unexpected image can raise an unhandled exception inside the GUI thread.
  ```
  import pdb
  ```
  Suggestion: Remove the pdb import and wrap the segmentation call in try/except with slicer.util.errorDisplay.

### Loaded patient volume geometry is modified in place
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`Stereotaxia/Stereotaxia.py:586`](https://github.com/JBeninca/SlicerStereotaxia/blob/4cb5d19136b8b1debddc7c8ef96a2604f274d4ec/Stereotaxia/Stereotaxia.py#L586): During registration the origin of the user's loaded CT volume is overwritten (utilitarios.py:39-40 calls SetOrigin). Any other module or measurement using that volume in the same scene afterwards works with altered geometry, and the change is not visible to the user.
  ```
          self.utiles.modifica_origen_de_volumen(nodo_volu, [100,100,-100])
  ```
  Suggestion: Work on a copy of the volume node, or apply the offset through a transform node instead of changing the source volume's origin.

### Module help texts are unedited template text
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`probeView/probeView.py:22`](https://github.com/JBeninca/SlicerStereotaxia/blob/4cb5d19136b8b1debddc7c8ef96a2604f274d4ec/probeView/probeView.py#L22): The help panel tells users the module performs thresholding and screenshots, which is unrelated to probe-view slice reorientation; similar template text remains in the logic docstrings. Users cannot learn what the module does from Slicer's own help.
  ```
      self.parent.helpText = """
  This is an example of scripted loadable module bundled in an extension.
  It performs a simple thresholding on the input volume and optionally captures a screenshot.
  """
  ```
  Suggestion: Replace with a short description of the probe-view workflow and a link to the README tutorial.

### Observers accumulate and are not removed on widget cleanup
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified, other lines) [`Stereotaxia/Stereotaxia.py:292`](https://github.com/JBeninca/SlicerStereotaxia/blob/4cb5d19136b8b1debddc7c8ef96a2604f274d4ec/Stereotaxia/Stereotaxia.py#L292): Each press of 'Registración' creates a new observation mixin and overwrites the previous reference without removing its observers, so callbacks fire repeatedly and the widget keeps references to a possibly deleted node. StereotaxiaWidget has no cleanup() override at all, unlike the Slicer convention.
  ```
              param = slicer.util.getNode("Param_data")
              self.mixObservador_4 = slicer.util.VTKObservationMixin()
              self.mixObservador_4.addObserver(param, vtk.vtkCommand.AnyEvent, self.actualiza_widget)
  ```
  Suggestion: Remove existing observers before adding new ones and implement cleanup() to remove all observers.

### Patient-identifying names are saved to a plain JSON file
minor; safety; raised by haiku
- **haiku** (minor, medium confidence, quote verified, other lines) [`Stereotaxia/Stereotaxia.py:566`](https://github.com/JBeninca/SlicerStereotaxia/blob/4cb5d19136b8b1debddc7c8ef96a2604f274d4ec/Stereotaxia/Stereotaxia.py#L566): guarda() dumps every Param_data parameter to JSON. Param_data includes ' Nombre_del_Paciente', set from the volume node name (Stereotaxia.py:579). DICOM-derived volume names often include the patient name, so the file stores identifiers in clear text next to the scene. Nothing is transmitted. This is a local privacy risk only.
  ```
  param.SetParameter(" Nombre_del_Paciente", nodo_volu.GetName())
  ```
  Suggestion: Document that session files may contain patient-identifying data, or de-identify exported parameters, and let the user choose the destination.

### Registered tests do not exercise the modules
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`probeView/probeView.py:271`](https://github.com/JBeninca/SlicerStereotaxia/blob/4cb5d19136b8b1debddc7c8ef96a2604f274d4ec/probeView/probeView.py#L271): The only test registered by CMake downloads a sample volume over plain HTTP from a legacy midas3 URL and asserts hasImageData; it never touches the registration, angle computation or trajectory code. The Testing/Python/CMakeLists.txt files are entirely commented out, so regressions in the core math go unnoticed.
  ```
    SampleData.downloadFromURL(
      nodeNames='FA',
      fileNames='FA.nrrd',
      uris='http://slicer.kitware.com/midas3/download?items=5767')
  ```
  Suggestion: Add tests that load the bundled CTHeadFrame sample data, place the nine fiducials programmatically and check the resulting transform/angles.

### StereotaxiaLite imports a package installed only by the Stereotaxia module
minor; packaging; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`StereotaxiaLite/StereotaxiaLite.py:12`](https://github.com/JBeninca/SlicerStereotaxia/blob/4cb5d19136b8b1debddc7c8ef96a2604f274d4ec/StereotaxiaLite/StereotaxiaLite.py#L12): StereotaxiaLite/CMakeLists.txt:5-7 installs only StereotaxiaLite.py, so the Recursos package comes from the Stereotaxia module directory. Loading StereotaxiaLite depends on that sibling directory being importable, and registracionLogic.__init__ (line 194) additionally calls slicer.util.modulePath("Stereotaxia") while self.parent.dependencies is empty.
  ```
  from Recursos import Maquina_Russell_Brown
  from Recursos import utilitarios 
  from Recursos import gestion_Fiduciarios
  ```
  Suggestion: Install the shared Recursos package with StereotaxiaLite as well (or move it to a shared location) and declare the dependency in self.parent.dependencies.

### Tests are stubs and reference a legacy external download
minor; utility; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`find_zFrame/Testing/Python/CMakeLists.txt:2`](https://github.com/JBeninca/SlicerStereotaxia/blob/4cb5d19136b8b1debddc7c8ef96a2604f274d4ec/find_zFrame/Testing/Python/CMakeLists.txt#L2): The generated tests in find_zFrame and probeView download data from slicer.kitware.com/midas3 items=5767, and the Testing/Python CMake registrations are commented out. The extension therefore has no working automated test coverage of the registration or angle math.
  ```
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Add unit tests for the Russell-Brown and angle computations using small synthetic data, and remove or update the legacy Midas download.

### Transform helper returns after the first point
minor; soundness; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`Stereotaxia/Recursos/Maquina_Russell_Brown.py:299`](https://github.com/JBeninca/SlicerStereotaxia/blob/4cb5d19136b8b1debddc7c8ef96a2604f274d4ec/Stereotaxia/Recursos/Maquina_Russell_Brown.py#L299): Transforma_lista_de_puntos has its return statement inside the loop, so it transforms only the first point. Callers would silently get truncated results. The function may be unused, but it is a correctness bug.
  ```
  for f in lista:
              f_out = self.Transforma_punto(f, Transfo)
              lista_out.append(f_out)
              return lista_out
  ```
  Suggestion: Move the return statement out of the loop, or remove the unused function.

### Undefined **kwargs in StereotaxiaLite error path
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`StereotaxiaLite/StereotaxiaLite.py:293`](https://github.com/JBeninca/SlicerStereotaxia/blob/4cb5d19136b8b1debddc7c8ef96a2604f274d4ec/StereotaxiaLite/StereotaxiaLite.py#L293): kwargs is not defined in main(), so if the callback is invoked with an unexpected event the error handler itself raises NameError and the user sees a traceback instead of the intended message.
  ```
              slicer.util.warningDisplay(texto, windowTitle="Error", parent=None, standardButtons=None, **kwargs)
  ```
  Suggestion: Remove **kwargs.

### Catalog pins the moving branch 'main' rather than a commit
info; utility; raised by haiku; **quote not found in source**
- **haiku** (info, high confidence, quote file not found) [`Stereotaxia.json:1`](https://github.com/JBeninca/SlicerStereotaxia/blob/4cb5d19136b8b1debddc7c8ef96a2604f274d4ec/Stereotaxia.json#L1): scm_revision is 'main', so the built extension can change without a catalog update. This does not itself indicate a security problem, but it means the reviewed source (commit 4cb5d19) may not match what is later built. The catalog tier 3 is also not justified in the submission.
  ```
  "scm_revision": "main",
  ```
  Suggestion: Pin scm_revision to the reviewed commit, or document why a branch reference is used.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Functionally ambitious but not ready. Opening the Stereotaxia or StereotaxiaLite module immediately calls slicer.mrmlScene.Clear(0), and pressing Registración deletes every fiducial/line node in the scene, so unsaved user work is destroyed without a prompt (blocking). Saved sessions, including patient images, are written into the extension's own installation directory. find_zFrame installs neither Resources/segmentZframe.py nor the Leksell STL models it imports, so two of its features break after installation, and scipy is pip-installed into Slicer's environment without asking. probeView's only function crashes. MIT license is present; bundled binary assets and CMFreg-derived code lack stated terms. Recommendation: 🔴 Do not merge yet.
Not checked: Binary assets were not inspected: CTHeadFrame.nrrd (21 MB), Fantasma_Modelo.vtk (4 MB), the Leksell_Frame STL files, the .h5 transform files, the two Micromar .xlsx tables, and the demo video 3dSLICER_STEREOTAXIA.mp4.; The remainder of stereo_points/stereo_points.py after line 564 (RAStoXYZ, XYZ2Leksell, RASpatToIJK helpers) was not read.; The .mrml scene file Stereotaxia/Resources/Espacio_Marco/_Marco_Scene.mrml was not read, so its contents (embedded paths, scripts) are unverified.; The catalog entry uses scm_revision 'main' rather than the commit given in the review request; I could not verify which commit the index will build, nor run any build or CI check.; No Slicer instance was available, so runtime behaviour (e.g. whether the Recursos import resolves for StereotaxiaLite) is inferred from code, not observed.
Questions for the author: Why does opening the Stereotaxia/StereotaxiaLite module clear the MRML scene, and can that be replaced by an explicit, confirmed user action?; Should saved sessions go to a user-chosen folder instead of the extension installation directory?; Are the Leksell_Frame STL models, Espacio_Marco assets and Micromar .xlsx tables original work, and under what license may they be redistributed?; Is the scipy pip_install fallback necessary given that Slicer bundles scipy?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): minor issues
Stereotaxia is a well-structured 3D Slicer extension for stereotactic neurosurgery planning and frame localization. It includes a valid MIT license, proper CMake packaging for its scripted modules, and appropriate use of Slicer MRML/VTK APIs. A minor environment issue was noted: `find_zFrame/Resources/segmentZframe.py` performs a runtime `pip_install('scipy')` check upon execution. Overall, the extension meets utility and safety standards. 🟢 Recommend merge.
Not checked: Detailed testing of all execution paths of StereotaxiaLite and stereo_points modules in a live 3D Slicer session (which requires runtime environment access).

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I found no malicious, networked, or deceptive behavior in the files I read. The main problems are packaging: find_zFrame's CMakeLists omits the Python helper and Leksell STL files it needs at runtime, and StereotaxiaLite imports a Recursos package its CMakeLists never installs. Secondary issues are writes into the extension install folder, generic top-level package names, missing clinical-use disclaimers, and no working tests. Review is partial: the stereo_points and StereotaxiaLite bodies were only grep-scanned, and the large binaries were not inspected.
Not checked: stereo_points/stereo_points.py and StereotaxiaLite/StereotaxiaLite.py were only grep-scanned, not read in full.; Binary and large files were not inspected: CTHeadFrame.nrrd, the Micromar .vtk and .h5 transforms, the .mrml scene, the .mp4, and the Leksell STL files, including whether any embed unexpected content.; The Slicer slicerMacroBuildScriptedModule install behavior was assumed from usual conventions, not checked against the macro source.; The live catalog entry, the revision 4cb5d19 and CI build results were not fetched, so the packaging findings are not confirmed by a build.; Runtime behavior, including the Slicer sys.path resolution for Recursos, was not executed.

