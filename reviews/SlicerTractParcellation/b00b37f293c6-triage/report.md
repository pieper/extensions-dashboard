# AI review: SlicerTractParcellation

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/SlicerDMRI/SlicerTractParcellation at commit `b00b37f293c698e028a0b399d82f4eec9b1eb9c3`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-10T11:03:45Z; cost $0.06

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | concern | concern |
| environment | concern | ok | concern |
| packaging | blocking | ok | blocking |
| license | minor | ok | minor |
| soundness | concern | minor | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | needs fixes | needs fixes |

## What each reviewer says the extension does

- **deepseek**: A Slicer module that parcellates subject diffusion-MRI tractography into anatomical white-matter tracts by driving the external `whitematteranalysis` (WMA) command-line tools and the ORG-800FC-100HCP atlas, then loads the resulting tracts back into Slicer. It is aimed at diffusion-MRI researchers doing automated tract parcellation.
- **flash-lite**: Slicer extension providing automated white matter tractography parcellation using the whitematteranalysis package and the ORG atlas.
- **haiku**: Provides a 3D Slicer module that runs the whitematteranalysis (WMA) tractography parcellation pipeline with the ORG atlas, for diffusion researchers. It installs WMA via pip, downloads a large atlas, and runs external WMA scripts on user-selected fiber bundles.

## Disagreements (start here)

### D1. MODULE_NAME typo makes the build reference a nonexistent Python file
partial; category packaging; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (blocking, high confidence, quote verified) [`AnatomicalTractParcellation/CMakeLists.txt:2`](https://github.com/SlicerDMRI/SlicerTractParcellation/blob/b00b37f293c698e028a0b399d82f4eec9b1eb9c3/AnatomicalTractParcellation/CMakeLists.txt#L2): The module directory contains `AnatomicalTractParcellation.py`, but CMake sets `MODULE_NAME` to `AnatomcalTractParcellation` (missing 'i'). `MODULE_PYTHON_SCRIPTS` therefore resolves to `AnatomcalTractParcellation.py`, which does not exist, so CMake configuration of the extension fails (cannot find source file) and no module is produced. The catalog entry is therefore not mechanically usable.
  ```
  set(MODULE_NAME AnatomcalTractParcellation)
  
  #-----------------------------------------------------------------------------
  set(MODULE_PYTHON_SCRIPTS
    ${MODULE_NAME}.py
    )
  ```
  Suggestion: Set `MODULE_NAME` to `AnatomicalTractParcellation` (and rename the icon/UI resources accordingly, or keep the resource names consistent with the module name).
- **haiku** (blocking, high confidence, quote partly verified) [`AnatomicalTractParcellation/CMakeLists.txt:2`](https://github.com/SlicerDMRI/SlicerTractParcellation/blob/b00b37f293c698e028a0b399d82f4eec9b1eb9c3/AnatomicalTractParcellation/CMakeLists.txt#L2): MODULE_NAME is misspelled 'AnatomcalTractParcellation', and the script list is built from it. The actual file is AnatomicalTractParcellation.py, so slicerMacroBuildScriptedModule will fail at configure time (and the resource list references the misspelled UI/icon names, which do exist). The extension cannot be built or loaded as submitted.
  ```
  set(MODULE_NAME AnatomcalTractParcellation)
  
  set(MODULE_PYTHON_SCRIPTS
    ${MODULE_NAME}.py
    )
  ```
  Suggestion: Rename the script to match MODULE_NAME, or set MODULE_NAME to AnatomicalTractParcellation and make the UI/icon names consistent. Re-check slicer_add_python_unittest on line 27.

### D2. Atlas download references undefined variable and always fails
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (minor, medium confidence, quote verified) [`AnatomicalTractParcellation/AnatomicalTractParcellation.py:542`](https://github.com/SlicerDMRI/SlicerTractParcellation/blob/b00b37f293c698e028a0b399d82f4eec9b1eb9c3/AnatomicalTractParcellation/AnatomicalTractParcellation.py#L542): `downloadAtlas()` passes the extension's own `Resources` folder as the destination, i.e. inside the Slicer installation. For system-wide or read-only installs the download fails, and the data is not in a user-chosen or per-user location; the atlas is also not cleaned up or versioned by the extension.
  ```
      atlasBasepath = os.path.join(os.path.abspath(os.path.dirname(__file__)), "Resources")
      commandLine = [pythonSlicerExecutablePath, wm_download_anatomically_curated_atlas, atlasBasepath, '-atlas', 'ORG-800FC-100HCP']
  ```
  Suggestion: Download into a user-writable location (e.g. `slicer.app.cachePath` or a user-selected folder) and let the user choose it.
- **haiku** (major, high confidence, quote verified) [`AnatomicalTractParcellation/AnatomicalTractParcellation.py:537`](https://github.com/SlicerDMRI/SlicerTractParcellation/blob/b00b37f293c698e028a0b399d82f4eec9b1eb9c3/AnatomicalTractParcellation/AnatomicalTractParcellation.py#L537): In downloadAtlas, 'location' is only defined inside Mainoperation, not in this function. The os.path.join call raises NameError, which the except block only logs. The next line then uses the undefined name, so the download cannot start and the user is told the download failed or sees a traceback.
  ```
  wm_download_anatomically_curated_atlas = os.path.join(os.path.dirname(pythonSlicerExecutablePath), '..', 'lib', 'Python', location, 'wm_download_anatomically_curated_atlas.py')
  ```
  Suggestion: Define location (os.name == 'nt' -> 'Scripts', else 'bin') inside downloadAtlas, and handle the missing-script case by stopping instead of continuing.

### D3. CPU-count probe raises during widget setup on Linux and recent Windows
partial; category soundness; raised by deepseek, flash-lite; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`AnatomicalTractParcellation/AnatomicalTractParcellation.py:338`](https://github.com/SlicerDMRI/SlicerTractParcellation/blob/b00b37f293c698e028a0b399d82f4eec9b1eb9c3/AnatomicalTractParcellation/AnatomicalTractParcellation.py#L338): `setup()` runs `sysctl -n hw.ncpu` for every posix system; on Linux that key does not exist, so `subprocess.check_output` raises `CalledProcessError` and the module widget fails to build. On Windows, `wmic` is deprecated/removed in recent Windows 11 builds, giving the same failure, and `available_cores` is left unbound if neither branch matches. The module is therefore unusable on Linux out of the box.
  ```
        if os.name == 'posix':
          command = "sysctl -n hw.ncpu"
          output = subprocess.check_output(command, shell=True)
          # Decode the bytes output to string and get the available CPU core count
          available_cores = int(output.decode().strip())
  ```
  Suggestion: Use `os.cpu_count()` (or `qt.QThread.idealThreadCount()`) with a fallback default, and wrap the probe in try/except.
- **flash-lite** (minor, high confidence, quote verified) [`AnatomicalTractParcellation/AnatomicalTractParcellation.py:340`](https://github.com/SlicerDMRI/SlicerTractParcellation/blob/b00b37f293c698e028a0b399d82f4eec9b1eb9c3/AnatomicalTractParcellation/AnatomicalTractParcellation.py#L340): Running `subprocess.check_output(command, shell=True)` with hardcoded system queries (`sysctl` or `wmic`) is fragile across different OS configurations, and shell=True should be avoided when possible. Furthermore, `available_cores` might be referenced before assignment if neither posix nor nt branch matches (or if parsing fails).
  ```
      output = subprocess.check_output(command, shell=True)
  ```
  Suggestion: Use `os.cpu_count()` to reliably and safely obtain the number of available CPU cores across platforms without spawning shell processes.

### D4. Deletes unrelated scene nodes whose name starts with 'cluster'
single; category safety; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified, other lines) [`AnatomicalTractParcellation/AnatomicalTractParcellation.py:817`](https://github.com/SlicerDMRI/SlicerTractParcellation/blob/b00b37f293c698e028a0b399d82f4eec9b1eb9c3/AnatomicalTractParcellation/AnatomicalTractParcellation.py#L817): After processing, the code iterates all MRML nodes and removes every node whose name starts with `cluster`, regardless of whether the extension created it. A user who has loaded their own node named e.g. 'cluster_tracts' loses it from the scene without confirmation; the node is also removed while iterating the scene's node collection.
  ```
      scene = slicer.mrmlScene
      for node in scene.GetNodesByClass('vtkMRMLNode'):
          # Check whether the node name starts with "cluster"
          if node.GetName().startswith('cluster'):
              # Remove nodes from the scene
              scene.RemoveNode(node)
  ```
  Suggestion: Track the node IDs created by this run and remove only those, or skip the removal entirely.

### D5. Depends on SlicerDMRI's FiberTractMeasurements module without declaring it
single; category soundness; raised by haiku; outcome after cross-examination: **not re-checked**
- **haiku** (major, high confidence, quote verified) [`AnatomicalTractParcellation/AnatomicalTractParcellation.py:1123`](https://github.com/SlicerDMRI/SlicerTractParcellation/blob/b00b37f293c698e028a0b399d82f4eec9b1eb9c3/AnatomicalTractParcellation/AnatomicalTractParcellation.py#L1123): The pipeline calls slicer.modules.fibertractmeasurements.path, which exists only if the SlicerDMRI extension is installed. The extension declares no dependencies in CMake (EXTENSION_DEPENDS 'NA') or in the catalog entry (build_dependencies []), so users get an AttributeError at the diffusion-measurement stage after the expensive registration and clustering steps have already run.
  ```
  FiberTractMeasurementsCLI = slicer.modules.fibertractmeasurements.path #find and store the path of cli-module "FiberTractMeasurements"
  ```
  Suggestion: Declare SlicerDMRI in EXTENSION_DEPENDS and build_dependencies (and self.parent.dependencies), or check for the module before starting the pipeline.

### D6. Module class name does not match the registered module name
single; category packaging; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`AnatomicalTractParcellation/AnatomicalTractParcellation.py:21`](https://github.com/SlicerDMRI/SlicerTractParcellation/blob/b00b37f293c698e028a0b399d82f4eec9b1eb9c3/AnatomicalTractParcellation/AnatomicalTractParcellation.py#L21): Slicer's scripted-module loader instantiates the class whose name equals the module name. The script defines `class AnatomicalTractParcellation(ScriptedLoadableModule)` and `class AnatomicalTractParcellationWidget`, while the module is registered as `AnatomcalTractParcellation`; even after fixing the file name, the module would fail to load with 'no module class found'.
  ```
  class AnatomicalTractParcellation(ScriptedLoadableModule):
  ```
  Suggestion: Make the CMake `MODULE_NAME`, the script file name, the UI file name and the Python class names all identical.

### D7. Undefined names `run_registration` and `location`
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`AnatomicalTractParcellation/AnatomicalTractParcellation.py:956`](https://github.com/SlicerDMRI/SlicerTractParcellation/blob/b00b37f293c698e028a0b399d82f4eec9b1eb9c3/AnatomicalTractParcellation/AnatomicalTractParcellation.py#L956): In the 'affine + nonlinear' branch, `registration_output = run_registration(commandLine)` calls a function that is never defined, so that registration mode always raises `NameError` after the first affine step. In `downloadAtlas()`, `location` is undefined on line 537; the resulting `NameError` is swallowed by the broad `except`, leaving the metadata-derived path in place, which hides the defect and makes the behaviour accidental.
  ```
      elif RegMode == "affine + nonlinear":
          RegTractography = os.path.join(RegistrationFolder, caseID+"_reg", "output_tractography", caseID+"_reg_reg.vtk")
          if not os.path.isfile(RegTractography):
              if input_tractography_path:
                  commandLine = [pythonSlicerExecutablePath, wm_register_to_atlas_new, "-mode", "affine", input_tractography_path, os.path.join(RegAtlasFolder, "registration_atlas.vtk"), RegistrationFolder]
                  registration_output = run_registration(commandLine)
  ```
  Suggestion: Remove the undefined call (use `launchConsoleProcess`/`logProcessOutput` like the other steps) and define `location` before use in `downloadAtlas()`.

### D8. Unpinned pip install from a git branch plus global git config changes
partial; category environment; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`AnatomicalTractParcellation/AnatomicalTractParcellation.py:521`](https://github.com/SlicerDMRI/SlicerTractParcellation/blob/b00b37f293c698e028a0b399d82f4eec9b1eb9c3/AnatomicalTractParcellation/AnatomicalTractParcellation.py#L521): `installWMA()` installs `git+https://github.com/SlicerDMRI/whitematteranalysis.git` (branch tip, no version/hash) into Slicer's shared Python, so every user gets whatever code is on that branch at install time and the result is not reproducible; WMA's own dependencies (numpy/scipy/dipy etc.) are installed into the same environment and may conflict with or downgrade packages Slicer bundles. The same function also permanently rewrites the user's global git configuration (`http.version`, `http.postBuffer`) outside Slicer.
  ```
    def installWMA():
      if os.name == 'posix':
        # Modify the http.version configuration
        subprocess.run(["git", "config", "--global", "http.version", "HTTP/1.1"])
        # Modify the http.postBuffer configuration
        subprocess.run(["git", "config", "--global", "http.postBuffer", "524288000"])
  ```
  Suggestion: Pin a released WMA version (or a commit hash), show the user the resolved requirements before installing, and avoid modifying the user's global git config (use `-c` options on the single git invocation instead).
- **haiku** (major, high confidence, quote verified) [`AnatomicalTractParcellation/AnatomicalTractParcellation.py:524`](https://github.com/SlicerDMRI/SlicerTractParcellation/blob/b00b37f293c698e028a0b399d82f4eec9b1eb9c3/AnatomicalTractParcellation/AnatomicalTractParcellation.py#L524): Clicking 'Install WMA' runs 'git config --global' to change http.version and http.postBuffer for the user's entire git setup, not only for this extension. This persists after the module is used and affects other git operations on the machine.
  ```
  subprocess.run(["git", "config", "--global", "http.version", "HTTP/1.1"])
          # Modify the http.postBuffer configuration
          subprocess.run(["git", "config", "--global", "http.postBuffer", "524288000"])
  ```
  Suggestion: Pass the settings per command via environment (GIT_CONFIG_* variables) or only in the process that needs them; do not write to the global config, or ask the user first.

### D9. Unpinned pip install of WMA from GitHub HEAD into Slicer's Python
single; category safety; raised by haiku; outcome after cross-examination: **not re-checked**
- **haiku** (major, medium confidence, quote verified) [`AnatomicalTractParcellation/AnatomicalTractParcellation.py:527`](https://github.com/SlicerDMRI/SlicerTractParcellation/blob/b00b37f293c698e028a0b399d82f4eec9b1eb9c3/AnatomicalTractParcellation/AnatomicalTractParcellation.py#L527): WMA is installed from the moving master branch of a GitHub repository with no version pin or hash. Whatever is at HEAD is executed in Slicer's Python, and its dependencies can change or downgrade packages Slicer bundles. The user confirms via a dialog, but the dialog does not disclose the source or version.
  ```
  slicer.util.pip_install('git+https://github.com/SlicerDMRI/whitematteranalysis.git')
  ```
  Suggestion: Pin to a tagged release or commit, and check that its requirements do not downgrade Slicer-bundled packages (numpy, vtk, etc.).

### D10. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D11. Rating of packaging
rating dispute; category packaging; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: blocking (2 of 3)**
Ratings: deepseek blocking, flash-lite ok, haiku blocking


## Findings all reviewers agree on

### Unquoted `rm -rf` shell command built from a user-chosen path
major; safety; raised by deepseek, flash-lite, haiku
- **deepseek** (major, high confidence, quote verified) [`AnatomicalTractParcellation/AnatomicalTractParcellation.py:1197`](https://github.com/SlicerDMRI/SlicerTractParcellation/blob/b00b37f293c698e028a0b399d82f4eec9b1eb9c3/AnatomicalTractParcellation/AnatomicalTractParcellation.py#L1197): Cleanup is done with `os.system` on an f-string containing `outputFolderPath`, which comes from the output-folder selector. A path containing shell metacharacters (`;`, `$(...)`, backticks, spaces) is executed by the shell, and the deletion targets directories inside whatever folder the user picked (e.g. a pre-existing `FiberClustering` tree in that folder is removed without a per-file confirmation). On Windows `rm -rf` does not exist, so the cleanup silently fails and multi-GB intermediates are left behind.
  ```
      if not CleanMode:
          print("<wm_apply_ORG_atlas_to_subject> Clean files using maximal removal.")
          os.system(f"rm -rf {outputFolderPath}/TractRegistration/*/output_tractography/*vtk")
          os.system(f"rm -rf {outputFolderPath}/TractRegistration/*/iteration*")
          os.system(f"rm -rf {outputFolderPath}/FiberClustering/InitialClusters/*")
  ```
  Suggestion: Use `shutil.rmtree`/`os.remove` on explicit, validated paths (no shell), refuse to run when the output folder is empty, and implement the Windows path separately.
- **flash-lite** (major, high confidence, quote verified) [`AnatomicalTractParcellation/AnatomicalTractParcellation.py:1199`](https://github.com/SlicerDMRI/SlicerTractParcellation/blob/b00b37f293c698e028a0b399d82f4eec9b1eb9c3/AnatomicalTractParcellation/AnatomicalTractParcellation.py#L1199): The extension uses `os.system()` with formatted shell command strings containing `outputFolderPath`, which is chosen via `qt.QFileDialog.getExistingDirectory`. If an output folder path contains shell metacharacters or spaces (despite a warning prompt), this can lead to arbitrary command injection or unintended deletion/overwriting of files outside the target directory. Instead, standard library functions like `shutil.rmtree` or `pathlib` should be used.
  ```
  os.system(f"rm -rf {outputFolderPath}/TractRegistration/*/output_tractography/*vtk")
  ```
  Suggestion: Replace `os.system("rm -rf ...")` with safe Python file/directory deletion methods such as `shutil.rmtree` or iterating and calling `os.remove`.
- **haiku** (major, medium confidence, quote verified) [`AnatomicalTractParcellation/AnatomicalTractParcellation.py:1199`](https://github.com/SlicerDMRI/SlicerTractParcellation/blob/b00b37f293c698e028a0b399d82f4eec9b1eb9c3/AnatomicalTractParcellation/AnatomicalTractParcellation.py#L1199): Cleanup builds 'rm -rf' commands with string formatting and runs them via os.system (a shell). outputFolderPath comes from a user-selected folder. Paths containing shell metacharacters (for example '$', ';', backticks, or quotes) can break the command or run unintended commands; the space-to-underscore replacement only applies in one browse handler and does not cover directory-mode subfolders. The wildcard deletions also depend on the path being correct.
  ```
  os.system(f"rm -rf {outputFolderPath}/TractRegistration/*/output_tractography/*vtk")
          os.system(f"rm -rf {outputFolderPath}/TractRegistration/*/iteration*")
          os.system(f"rm -rf {outputFolderPath}/FiberClustering/InitialClusters/*")
  ```
  Suggestion: Use shutil.rmtree / glob with Python path operations rather than os.system; never build shell strings from user paths.


## Findings from some reviewers

### 'Save intermediate result' checkbox does not preserve intermediates
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified, other lines) [`AnatomicalTractParcellation/AnatomicalTractParcellation.py:264`](https://github.com/SlicerDMRI/SlicerTractParcellation/blob/b00b37f293c698e028a0b399d82f4eec9b1eb9c3/AnatomicalTractParcellation/AnatomicalTractParcellation.py#L264): `CleanMode` is set from the checkbox labelled 'Save intermediate result', but both branches of the cleanup delete `FiberClustering/InitialClusters` and `FiberClustering/TransformedClusters`; only the extra deletions differ. Checking the box therefore still destroys the intermediate clustering results the user asked to keep.
  ```
      else:
          print("<wm_apply_ORG_atlas_to_subject> Clean files using minimal removal.")
          os.system(f"rm -rf {outputFolderPath}/FiberClustering/InitialClusters")
          os.system(f"rm -rf {outputFolderPath}/FiberClustering/TransformedClusters")
  ```
  Suggestion: Skip all deletions when the user asked to keep intermediates, and fix the inverted naming.

### Apply button enabled by default; `onSelect` references a nonexistent widget
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`AnatomicalTractParcellation/AnatomicalTractParcellation.py:431`](https://github.com/SlicerDMRI/SlicerTractParcellation/blob/b00b37f293c698e028a0b399d82f4eec9b1eb9c3/AnatomicalTractParcellation/AnatomicalTractParcellation.py#L431): `onSelect` uses `self.outputSelector`, which is never created, and it is never connected to any signal, so the Apply button stays enabled from the start. Clicking Apply with no input mode selected silently does nothing, and with no output folder selected the run writes into the current working directory and then fails in `os.makedirs('')`.
  ```
    def onSelect(self):
      self.applyButton.enabled = self.inputSelector.currentNode() and self.outputSelector.currentNode()
  ```
  Suggestion: Validate loadmode, input and output folder in `onApplyButton` and report a clear message; remove or fix `onSelect`.

### Blanket `os.rename` over the output folder can overwrite files
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`AnatomicalTractParcellation/AnatomicalTractParcellation.py:1235`](https://github.com/SlicerDMRI/SlicerTractParcellation/blob/b00b37f293c698e028a0b399d82f4eec9b1eb9c3/AnatomicalTractParcellation/AnatomicalTractParcellation.py#L1235): Every file in `AnatomicalTractsFolder` is renamed with '&' replaced by '_', including non-.vtp files; on POSIX `os.rename` silently overwrites an existing target, so a pre-existing file with the normalized name is destroyed.
  ```
          for filename in os.listdir(AnatomicalTractsFolder):
            file_path = os.path.join(AnatomicalTractsFolder, filename)
            new_filename = filename.replace("&", "_")
            new_file_path = os.path.join(AnatomicalTractsFolder, new_filename)
            os.rename(file_path, new_file_path)
  ```
  Suggestion: Only rename .vtp files and skip when the target already exists.

### Malformed icon/screenshot URLs pointing at a different repository
minor; packaging; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`CMakeLists.txt:11`](https://github.com/SlicerDMRI/SlicerTractParcellation/blob/b00b37f293c698e028a0b399d82f4eec9b1eb9c3/CMakeLists.txt#L11): The icon and screenshot URLs contain an encoded space in the repository name (`SlicerTractParcellation%20/main/...`) and point to `JoshuaKening/SlicerTractParcellation` rather than the catalog's `SlicerDMRI/SlicerTractParcellation`, so the extension manager will not display the icon/screenshots.
  ```
  set(EXTENSION_ICONURL "https://raw.githubusercontent.com/JoshuaKening/SlicerTractParcellation%20/main/image.png")
  set(EXTENSION_SCREENSHOTURLS "https://raw.githubusercontent.com/JoshuaKening/SlicerTractParcellation%20/main/Screenshot.png")
  ```
  Suggestion: Point the URLs at the canonical SlicerDMRI repository without the stray `%20`.

### Multi-hour processing on the GUI thread; failures only printed
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified, other lines) [`AnatomicalTractParcellation/AnatomicalTractParcellation.py:947`](https://github.com/SlicerDMRI/SlicerTractParcellation/blob/b00b37f293c698e028a0b399d82f4eec9b1eb9c3/AnatomicalTractParcellation/AnatomicalTractParcellation.py#L947): `launchConsoleProcess` + `logProcessOutput` block the main thread for the whole registration/clustering pipeline (the dialogs themselves warn 'Slicer will be freezing'), and every failure path (registration, clustering, outlier removal, measurements) only prints to the Python console rather than showing an error dialog or progress bar, so a user can end up with an incomplete result and no visible error.
  ```
      if not os.path.isfile(RegTractography):
          print("")
          print("ERROR: Tractography registration failed. The output registered tractography data can not be found.")
          print("")
  ```
  Suggestion: Run the pipeline in a `cli`/`qt.QTimer`-driven worker with progress reporting, and surface failures with `slicer.util.errorDisplay`.
- **haiku** (minor, medium confidence, quote verified) [`AnatomicalTractParcellation/AnatomicalTractParcellation.py:943`](https://github.com/SlicerDMRI/SlicerTractParcellation/blob/b00b37f293c698e028a0b399d82f4eec9b1eb9c3/AnatomicalTractParcellation/AnatomicalTractParcellation.py#L943): Several steps first compute a script path by indexing into importlib.metadata.files(...)[0], which raises IndexError if the file is missing. The result is then overwritten by a hard-coded path, so the lookup is pointless and the import-time crash is a hazard.
  ```
  wm_register_to_atlas_new = [str(p) for p in importlib.metadata.files('whitematteranalysis') if "wm_register_to_atlas_new.py" in str(p)][0]
        wm_register_to_atlas_new = os.path.join(os.path.dirname(pythonSlicerExecutablePath), '..', 'lib', 'Python', location, 'wm_register_to_atlas_new.py')
  ```
  Suggestion: Remove the dead lookups, or use the lookup result consistently; validate the script exists before launching.

### No automated tests and no sample data
minor; utility; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`AnatomicalTractParcellation/Testing/Python/CMakeLists.txt:2`](https://github.com/SlicerDMRI/SlicerTractParcellation/blob/b00b37f293c698e028a0b399d82f4eec9b1eb9c3/AnatomicalTractParcellation/Testing/Python/CMakeLists.txt#L2): `Testing/Python/CMakeLists.txt` has the only test registration commented out, and `slicer_add_python_unittest(SCRIPT ${MODULE_NAME}.py)` expects a test class in the module script that does not exist, so nothing verifies that the pipeline runs. There is no sample tractography dataset, and the tutorial exists only as a PowerPoint in releases.
  ```
  
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Add a minimal test (e.g. widget creation plus a small synthetic tractography run) and a small sample dataset.
- **haiku** (minor, high confidence, quote verified) [`AnatomicalTractParcellation/Testing/Python/CMakeLists.txt:2`](https://github.com/SlicerDMRI/SlicerTractParcellation/blob/b00b37f293c698e028a0b399d82f4eec9b1eb9c3/AnatomicalTractParcellation/Testing/Python/CMakeLists.txt#L2): The only test hook is commented out, so the pipeline and the Qt UI have no automated coverage; regressions like the undefined 'location' and the missing file would not be caught.
  ```
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Add at least a smoke test that loads the module and checks the WMA/atlas status helpers without network access.

### Third-party WMA and ORG atlas terms not documented
minor; license; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`README.md:44`](https://github.com/SlicerDMRI/SlicerTractParcellation/blob/b00b37f293c698e028a0b399d82f4eec9b1eb9c3/README.md#L44): The repository ships the Slicer BSD license and README states 'The contents of this repository are released under a Slicer license', but the extension installs the third-party `whitematteranalysis` package from GitHub and downloads the ~4 GB ORG-800FC-100HCP atlas at runtime; neither the WMA license nor the atlas usage terms are reproduced or referenced in the repository, so users are not told what terms apply to the data they download.
  ```
  # License
  The contents of this repository are released under a [Slicer license](https://github.com/Slicer/Slicer/blob/main/License.txt).
  ```
  Suggestion: State the license of whitematteranalysis and the terms of use for the ORG atlas (with a link) in the README and in the download confirmation dialog.

### Unassigned variable on Windows/POSIX core-count failure, and literal placeholder in message
minor; soundness; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`AnatomicalTractParcellation/AnatomicalTractParcellation.py:1119`](https://github.com/SlicerDMRI/SlicerTractParcellation/blob/b00b37f293c698e028a0b399d82f4eec9b1eb9c3/AnatomicalTractParcellation/AnatomicalTractParcellation.py#L1119): available_cores is only set if the wmic output contains a digit line; otherwise line 353 raises NameError when building the thread slider. The error message on line 1119 contains a literal '$numfiles' because the f-prefix is missing.
  ```
  print("ERROR: Appending clusters into anatomical tracts failed. There should be 73 resulting fiber clusters, but only $numfiles generated.")
  ```
  Suggestion: Initialize available_cores with a default (e.g., os.cpu_count()), and use an f-string on line 1119.

### `exit()` called inside library code
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`AnatomicalTractParcellation/AnatomicalTractParcellation.py:762`](https://github.com/SlicerDMRI/SlicerTractParcellation/blob/b00b37f293c698e028a0b399d82f4eec9b1eb9c3/AnatomicalTractParcellation/AnatomicalTractParcellation.py#L762): `python_harden_transform` calls `exit()` on missing input directory, missing transform file, etc. In Slicer's embedded interpreter this raises `SystemExit` from a Qt slot, which can terminate the application instead of reporting the problem to the user.
  ```
      if not os.path.isdir(inputDirectory):
          print("Error: Input directory", inputDirectory, "does not exist.")                
          exit()
  ```
  Suggestion: Raise a normal exception or return an error and show it with `slicer.util.errorDisplay`.

### Licenses for WMA and ORG atlas not stated
info; license; raised by haiku
- **haiku** (info, medium confidence, quote verified) [`License.txt:10`](https://github.com/SlicerDMRI/SlicerTractParcellation/blob/b00b37f293c698e028a0b399d82f4eec9b1eb9c3/License.txt#L10): The repo license is the 3D Slicer BSD-style agreement, which allows redistribution. The WMA package and the ~4 GB ORG atlas that the module downloads at runtime have no license statement in the repo; users should be told the terms.
  ```
  3D Slicer Contribution and Software License Agreement ("Agreement")
  Version 1.0 (December 20, 2005)
  ```
  Suggestion: Document the terms of WMA and the ORG atlas in the README and the module help text.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
The extension's purpose is legitimate and I found no data exfiltration, telemetry, obfuscation, or reviewer-directed text. However the catalog entry cannot produce a working module: `AnatomicalTractParcellation/CMakeLists.txt` sets `MODULE_NAME AnatomcalTractParcellation` (typo) while the only script is `AnatomicalTractParcellation.py`, so the build references a nonexistent file and the class name would not match the registered module name. There are also real safety/soundness problems: unquoted `os.system("rm -rf ...")` on a user-chosen path, deletion of any scene node whose name starts with `cluster`, an unpinned `pip_install` from a git branch plus `git config --global` changes, and a Linux/Windows core-count probe that raises during widget setup.
Not checked: The exact source revision b00b37f293c698e028a0b399d82f4eec9b1eb9c3 could not be resolved or diffed; I reviewed the files as provided in the repository snapshot.; The `whitematteranalysis` package itself (installed at runtime from a git branch) was not inspected: its dependency list, whether it pins/downgrades numpy/scipy, and its license are unknown.; The ORG-800FC-100HCP atlas contents and its terms of use (dmri.slicer.org/atlases) were not accessible.; No build or Slicer run was performed, so the CMake failure and the Linux `sysctl` failure are inferred from the source, not observed.; Binary assets (Screenshot.png, image.png, icon files) were not inspected beyond their sizes.
Questions for the author: Is the `AnatomcalTractParcellation` spelling in CMakeLists.txt intentional, and how is the module expected to load given the script is named `AnatomicalTractParcellation.py`?; Which version/commit of `whitematteranalysis` is supported, and what are its license and dependency constraints?; What are the terms of use for the ORG atlas that the module downloads, and where should it be stored for non-admin Slicer installs?; Why is cleanup implemented with `os.system('rm -rf ...')` rather than Python file APIs, and how is it supposed to work on Windows?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): needs fixes
`SlicerTractParcellation` is a well-structured 3D Slicer extension for automated white matter tractography parcellation. However, it contains a major security and robustness issue: it executes `os.system("rm -rf ...")` using formatted paths derived from user-selected output directories, which creates a command injection and unintended file deletion hazard. Replacing these shell calls with Python's built-in file operations (`shutil.rmtree`, `os.remove`) will resolve this concern. Additionally, CPU core detection can be simplified and made safer using `os.cpu_count()`.
Not checked: Runtime execution of external whitematteranalysis command-line tools and 4GB atlas download from remote server.
Questions for the author: Could you replace the `os.system` rm -rf calls with safe Python file system APIs to prevent command injection risks?

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
The extension will not build as submitted. The module CMake file names AnatomcalTractParcellation.py, but the actual script is AnatomicalTractParcellation.py, so slicerMacroBuildScriptedModule fails. Beyond that, the code has several concerns: it modifies the user's global git config, pip-installs WMA unpinned from GitHub HEAD, and runs os.system("rm -rf ...") with unquoted user-chosen paths. It also has an undefined variable that breaks atlas download, and it depends on the SlicerDMRI fibertractmeasurements module without declaring it. I did not inspect the build_subdirectory "inner-build" or the source revision, so those remain unverified.
Not checked: The catalog entry's build_subdirectory 'inner-build' was not present in the provided file list; I could not confirm it exists in the source repo.; scm_revision 'main' is a moving branch; I did not resolve it or inspect the commit actually built.; The .ui file and icons were not read; I only confirmed their names exist.; Runtime behavior of WMA scripts, the atlas server, and the SlicerDMRI CLI was not verified; nothing was executed.; The WMA package source on GitHub was not inspected.; Slicer API behavior (e.g., slicer.util.loadScene clearing the scene) was not verified against the target Slicer version.

