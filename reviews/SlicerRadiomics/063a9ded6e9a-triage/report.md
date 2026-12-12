# AI review: SlicerRadiomics

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/AIM-Harvard/SlicerRadiomics.git at commit `063a9ded6e9a8a5af3f0dea209321e9e30237c0d`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-06T09:35:46Z; cost $0.04
- Could not read the submission of haiku (a garbled tool call), so its ratings and findings are missing; its answers when re-checking disagreements are still used.

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | unknown |
| environment | concern | ok | unknown |
| packaging | ok | ok | unknown |
| license | ok | ok | unknown |
| soundness | concern | ok | unknown |
| utility | ok | ok | unknown |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: SlicerRadiomics exposes the pyradiomics library inside 3D Slicer: a scripted module plus a CLI wrapper that compute radiomics feature classes (firstorder, GLCM, wavelet, LoG, ...) from an image volume and a labelmap/segmentation ROI, writing results into a Slicer table node. It targets researchers extracting quantitative imaging features, not clinical decision making.
- **flash-lite**: SlicerRadiomics is a 3D Slicer extension that provides an interface to the pyradiomics library for extracting radiomics features from medical images and segmentations.
- **haiku**: SlicerRadiomics is a Slicer scripted module (plus a command-line wrapper) that exposes the pyradiomics feature-extraction library to Slicer users, installed through the Extensions Manager. It builds pyradiomics from a pinned commit in a SuperBuild and runs extraction on image and label/segmentation nodes.

## Disagreements (start here)

### D1. Widget silently pip-installs python-dateutil and pywavelets into Slicer's shared Python environment
partial; category environment; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`SlicerRadiomics/SlicerRadiomics.py:55`](https://github.com/AIM-Harvard/SlicerRadiomics/blob/063a9ded6e9a8a5af3f0dea209321e9e30237c0d/SlicerRadiomics/SlicerRadiomics.py#L55): Opening the Radiomics module runs pip_install into Slicer's own site-packages with no user confirmation and no version constraint. pywavelets is a compiled wheel that depends on numpy, so pip may resolve and install a numpy that differs from the one Slicer bundles, shadowing it for every extension in that Slicer installation; the install also blocks the GUI thread and, without network access, raises inside __init__ so the module fails to load. Users who never open the module are unaffected, but anyone who does gets an unannounced environment mutation.
  ```
    try:
      import dateutil
    except ModuleNotFoundError as e:
      slicer.util.pip_install('python-dateutil')
      import dateutil
  ```
  Suggestion: Remove the runtime pip_install calls and declare python-dateutil/pywavelets as build-time dependencies of the pyradiomics superbuild (or install them into the extension's own python-packages prefix), or at minimum prompt the user with slicer.util.confirmOkCancelDisplay before installing.
- **haiku** (major, high confidence, quote verified) [`SlicerRadiomics/SlicerRadiomics.py:55`](https://github.com/AIM-Harvard/SlicerRadiomics/blob/063a9ded6e9a8a5af3f0dea209321e9e30237c0d/SlicerRadiomics/SlicerRadiomics.py#L55): SlicerRadiomicsWidget.__init__ silently pip-installs python-dateutil and pywavelets (unpinned) into Slicer's shared Python environment whenever they are missing, with no user prompt. This happens when the module is first opened and affects the shared environment for all modules and extensions. Per the review policy, package installation without user confirmation should be requested to change.
  ```
  try:
          import dateutil
        except ModuleNotFoundError as e:
          slicer.util.pip_install('python-dateutil')
  ```
  Suggestion: Declare these dependencies in the extension build (e.g. via pyradiomics/PyPI installation into the extension's python-packages directory) or ask the user for confirmation before calling pip_install; pin versions compatible with Slicer's bundled packages; move the import checks out of __init__ into setup() with an error shown to the user instead of a print to stdout.

### D2. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (concern, ok)**
Ratings: deepseek concern, flash-lite ok, haiku unknown

### D3. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: minor (concern, ok)**
Ratings: deepseek concern, flash-lite ok, haiku unknown


## Findings from some reviewers

### Apply button stays disabled forever when extraction never starts
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`SlicerRadiomics/SlicerRadiomics.py:385`](https://github.com/AIM-Harvard/SlicerRadiomics/blob/063a9ded6e9a8a5af3f0dea209321e9e30237c0d/SlicerRadiomics/SlicerRadiomics.py#L385): The button is only re-enabled by the onFinished callback. If runCLIWithParameterFile returns early ('Already running an extraction!', line 784, or 'Invalid maskNode', line 798) or raises before the CLI starts, the callback never fires and the module is stuck showing 'Working...' with a disabled Apply button until the module is reloaded.
  ```
      self.applyButton.text = _('Working...')
      self.applyButton.setEnabled(False)
      slicer.app.processEvents()
  ```
  Suggestion: Re-enable the button in the except branches of onApplyButton and when runCLI/runCLIWithParameterFile returns without starting a CLI.

### CLI failures are printed to the console but never reported to the user
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`SlicerRadiomics/SlicerRadiomics.py:616`](https://github.com/AIM-Harvard/SlicerRadiomics/blob/063a9ded6e9a8a5af3f0dea209321e9e30237c0d/SlicerRadiomics/SlicerRadiomics.py#L616): For any other status (Failed, Cancelled, CompletedWithErrors) the error text is only printed (lines 611-614) and _startCLI immediately moves on to the next ROI. The user sees a results table that silently lacks a column for the failed region, with no dialog or status message, so a failed extraction can be mistaken for a successful one.
  ```
      if status == 'Completed':  # Completed without errors
        # Read the results out of the temp table and store them in the output table
        self._processResults()
  ```
  Suggestion: Surface non-Completed statuses with slicer.util.errorDisplay or a warning in the module UI, and stop or clearly mark the affected ROI.

### CLI status observer is removed from the scene instead of from the CLI node
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`SlicerRadiomics/SlicerRadiomics.py:627`](https://github.com/AIM-Harvard/SlicerRadiomics/blob/063a9ded6e9a8a5af3f0dea209321e9e30237c0d/SlicerRadiomics/SlicerRadiomics.py#L627): The tag was obtained from self.cliNode.AddObserver('ModifiedEvent', self._onStatus) (line 591), but cleanup calls RemoveObserver on slicer.mrmlScene. The observer on the CLI node is therefore never removed, and the scene call may remove an unrelated scene observer that happens to share the same integer tag. Repeated extractions accumulate observers on CLI nodes.
  ```
      if self._onStatusObserverTag is not None:
        slicer.mrmlScene.RemoveObserver(self._onStatusObserverTag)
        self._onStatusObserverTag = None
  ```
  Suggestion: Call self.cliNode.RemoveObserver(self._onStatusObserverTag) before setting self.cliNode = None.
- **haiku** (minor, medium confidence, quote verified) [`SlicerRadiomics/SlicerRadiomics.py:591`](https://github.com/AIM-Harvard/SlicerRadiomics/blob/063a9ded6e9a8a5af3f0dea209321e9e30237c0d/SlicerRadiomics/SlicerRadiomics.py#L591): The observer is registered on self.cliNode, but _onFinished removes it with slicer.mrmlScene.RemoveObserver(self._onStatusObserverTag). Removing an observer tag from a different object is wrong and leaves the CLI node observer attached; also cliNode is set to None before the observer is removed on the right object. Stale callbacks may fire on a later run. cleanup() (line 339-340) does nothing.
  ```
  self._onStatusObserverTag = self.cliNode.AddObserver('ModifiedEvent', self._onStatus)
  ```
  Suggestion: Store the node that owns the observer and call node.RemoveObserver(tag) before setting cliNode=None; implement cleanup() to remove any remaining observers.

### Documentation references missing screenshot and contains placeholder text
minor; utility; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`USAGE.md:3`](https://github.com/AIM-Harvard/SlicerRadiomics/blob/063a9ded6e9a8a5af3f0dea209321e9e30237c0d/USAGE.md#L3): USAGE.md has an unfilled placeholder and references screenshots/verify_installation.png, which is not in the repository. The user instructions are otherwise incomplete (line 43: 'More extensive instructions on the usage will be added soon'). Documentation gaps are non-blocking.
  ```
  `Radiomics` should be available as an extension in the nightly version of 3D Slicer, starting <date to be inserted>.
  ```
  Suggestion: Fill in the placeholder, add the missing screenshot or remove the reference, and document the feature set and expected outputs.

### Fixed-name temporary parameter file can collide and is deleted after use
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`SlicerRadiomics/SlicerRadiomics.py:764`](https://github.com/AIM-Harvard/SlicerRadiomics/blob/063a9ded6e9a8a5af3f0dea209321e9e30237c0d/SlicerRadiomics/SlicerRadiomics.py#L764): A fixed filename in the shared Slicer temporary directory is overwritten and later deleted with os.remove. Two Slicer instances or another process using the same name can have files overwritten or removed. Impact is limited to temp files, but it is a path-based write/delete of a predictable name.
  ```
  parameterFile = os.path.join(tempDir, 'RadiomicsLogicParams.json')
        self._delete_parameterFile = True  # Delete this file once we're done
  ```
  Suggestion: Use tempfile.mkstemp / a unique name, and only delete files this process created.

### Heavy third-party imports at module top level run at Slicer startup
minor; environment; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`SlicerRadiomics/SlicerRadiomics.py:5`](https://github.com/AIM-Harvard/SlicerRadiomics/blob/063a9ded6e9a8a5af3f0dea209321e9e30237c0d/SlicerRadiomics/SlicerRadiomics.py#L5): Scripted module files are imported by Slicer at startup to register the module, so numpy, SimpleITK and sitkUtils are loaded for every user even if the Radiomics module is never opened. These are bundled with Slicer so nothing is installed, but the import cost is paid globally.
  ```
  import vtk, qt, ctk, slicer, logging
  import numpy
  from slicer.i18n import tr as _
  from slicer.i18n import translate
  from slicer.ScriptedLoadableModule import *
  import SimpleITK as sitk
  ```
  Suggestion: Move numpy/SimpleITK/sitkUtils imports into the logic methods that use them.

### Missing pyradiomics is only printed, then re-imported unguarded in setup()
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified, other lines) [`SlicerRadiomics/SlicerRadiomics.py:55`](https://github.com/AIM-Harvard/SlicerRadiomics/blob/063a9ded6e9a8a5af3f0dea209321e9e30237c0d/SlicerRadiomics/SlicerRadiomics.py#L55): The failure is swallowed with a print, but setup() then executes 'from radiomics import getFeatureClasses' (line 215) without protection, so the widget construction raises an ImportError traceback instead of a clear message. The user gets an unhelpful module-load failure.
  ```
    try:
      from radiomics import getFeatureClasses
    except ModuleNotFoundError as e:
      print("FATAL ERROR: Failed to load radiomics module!")
  ```
  Suggestion: Store the import failure and show slicer.util.errorDisplay in setup(), or re-raise with a clear message.
- **haiku** (minor, high confidence, quote verified, other lines) [`SlicerRadiomics/SlicerRadiomics.py:55`](https://github.com/AIM-Harvard/SlicerRadiomics/blob/063a9ded6e9a8a5af3f0dea209321e9e30237c0d/SlicerRadiomics/SlicerRadiomics.py#L55): If pyradiomics fails to import, the widget continues and later fails at line 215 (from radiomics import getFeatureClasses) with an unhandled exception, while the user sees only a console print. Errors are not reported in the GUI.
  ```
  try:
          from radiomics import getFeatureClasses
        except ModuleNotFoundError as e:
          print("FATAL ERROR: Failed to load radiomics module!")
  ```
  Suggestion: Report the error via slicer.util.errorDisplay or a logger, and disable the module UI when pyradiomics is unavailable.

### Segmentation label-map nodes leak on error and generator cleanup depends on full consumption
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`SlicerRadiomics/SlicerRadiomics.py:538`](https://github.com/AIM-Harvard/SlicerRadiomics/blob/063a9ded6e9a8a5af3f0dea209321e9e30237c0d/SlicerRadiomics/SlicerRadiomics.py#L538): Temporary labelmap nodes are added to the scene and only removed after the generator is fully exhausted. If extraction is aborted or an exception is raised, the temporary nodes remain in the user's scene. The same generator is also lazily driven by the CLI loop, so cleanup depends on _startCLI reaching StopIteration.
  ```
  segmentLabelmapNode = slicer.vtkMRMLLabelMapVolumeNode()
        slicer.mrmlScene.AddNode(segmentLabelmapNode)
  ```
  Suggestion: Use try/finally around the generator body and remove the temporary nodes in all paths.

### Source pinned to branch reference 'master' in catalog entry
minor; packaging; raised by haiku; **quote not found in source**
- **haiku** (minor, medium confidence, quote file not found) [`SlicerRadiomics/../SlicerRadiomics.py`](https://github.com/AIM-Harvard/SlicerRadiomics/blob/063a9ded6e9a8a5af3f0dea209321e9e30237c0d/SlicerRadiomics/../SlicerRadiomics.py): The catalog entry tracks the moving master branch of the extension source, so the code users receive is not the code reviewed (commit 063a9ded...). Per policy branch references are not by themselves security findings, but the reviewed revision cannot be fixed from the entry. Note the file path in this finding is the catalog entry, not the module script.
  ```
  "scm_revision": "master",
  ```
  Suggestion: Pin scm_revision to a reviewed commit or release tag for admission, and update it on each reviewed change.

### Temporary segmentation labelmap node leaks if the generator is not exhausted
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`SlicerRadiomics/SlicerRadiomics.py:555`](https://github.com/AIM-Harvard/SlicerRadiomics/blob/063a9ded6e9a8a5af3f0dea209321e9e30237c0d/SlicerRadiomics/SlicerRadiomics.py#L555): The cleanup statements sit after the for-loop inside the generator, so they run only when the generator is driven to StopIteration. If extraction is aborted (CLI error path, logic object discarded, exception in _startCLI) the temporary vtkMRMLLabelMapVolumeNode stays in the MRML scene and is saved with the scene.
  ```
      displayNode = segmentLabelmapNode.GetDisplayNode()
      if displayNode:
        slicer.mrmlScene.RemoveNode(displayNode)
      slicer.mrmlScene.RemoveNode(segmentLabelmapNode)
  ```
  Suggestion: Create and remove the temporary labelmap node in the caller (runCLIWithParameterFile) with a try/finally, rather than inside the generator.

### pyradiomics is pip-installed without --no-deps into a prefix prepended to PYTHONPATH
minor; environment; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`SuperBuild/External_python-pyradiomics.cmake:55`](https://github.com/AIM-Harvard/SlicerRadiomics/blob/063a9ded6e9a8a5af3f0dea209321e9e30237c0d/SuperBuild/External_python-pyradiomics.cmake#L55): _no_binary is set to an empty string and no --no-deps is passed, so pyradiomics' declared requirements (numpy, SimpleITK, PyWavelets, six, python-dateutil, pykwalify) are installed into python-packages-install. That directory is placed ahead of Slicer's own site-packages in the launcher PYTHONPATH (lines 78-82), so any duplicated package shadows the Slicer-bundled copy for the whole session. I could not inspect pyradiomics' setup.py at the pinned commit to confirm which versions it requires.
  ```
          ${wrapper_script} ${PYTHON_EXECUTABLE} -m pip install . ${_no_binary}
            --prefix ${python_packages_DIR_NATIVE_DIR}
  ```
  Suggestion: Install with --no-deps and rely on Slicer-bundled numpy/SimpleITK, adding only the genuinely missing pure-Python packages explicitly.

### Hard-coded CLI settings and fragile filename slicing
info; soundness; raised by haiku
- **haiku** (info, medium confidence, quote verified) [`SlicerRadiomicsCLI/SlicerRadiomicsCLI.py:11`](https://github.com/AIM-Harvard/SlicerRadiomics/blob/063a9ded6e9a8a5af3f0dea209321e9e30237c0d/SlicerRadiomicsCLI/SlicerRadiomicsCLI.py#L11): The CLI forces correctMask:True and format=csv and derives the XML path by slicing 6 characters from the filename. This works for the shipped name but is brittle; the forced correctMask setting silently changes results relative to the pyradiomics default. Non-blocking.
  ```
  with open(__file__[:-6] + '.xml', 'r') as xmlFP:  # Cut off "Script" from filename
  ```
  Suggestion: Use os.path.splitext and document the forced settings in the XML and USAGE.

### Leftover DCMQI variable names in the superbuild
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`SuperBuild.cmake:40`](https://github.com/AIM-Harvard/SlicerRadiomics/blob/063a9ded6e9a8a5af3f0dea209321e9e30237c0d/SuperBuild.cmake#L40): Copy-paste from the DCMQI superbuild; the variable name is misleading but the code still forwards GIT_EXECUTABLE correctly, so builds are not affected.
  ```
  foreach(varname IN ITEMS GIT_EXECUTABLE Subversion_SVN_EXECUTABLE)
    if(EXISTS "${${varname}}")
      list(APPEND DCMQI_EP_CMAKE_CACHE_ARGS -D${varname}:FILEPATH=${${varname}})
    endif()
  endforeach()
  ```
  Suggestion: Rename DCMQI_EP_CMAKE_CACHE_ARGS to a project-specific name.

### No research-use disclaimer and usage documentation is a placeholder
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`USAGE.md:43`](https://github.com/AIM-Harvard/SlicerRadiomics/blob/063a9ded6e9a8a5af3f0dea209321e9e30237c0d/USAGE.md#L43): Radiomics features are research quantities, but neither README.md nor USAGE.md states that the output is not validated for clinical decision making, and the usage section is a four-line sketch. This affects user expectations rather than safety.
  ```
  More extensive instructions on the usage will be added soon - stay tuned!
  ```
  Suggestion: Add a short research-use-only note and document the parameter-file format and output table layout.

### Test downloads sample data from GitHub releases without integrity check
info; safety; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified, other lines) [`SlicerRadiomics/SlicerRadiomics.py:865`](https://github.com/AIM-Harvard/SlicerRadiomics/blob/063a9ded6e9a8a5af3f0dea209321e9e30237c0d/SlicerRadiomics/SlicerRadiomics.py#L865): Only the self-test fetches lung1_* files over HTTPS from the project's own GitHub release into slicer.app.temporaryPath; nothing is executed from them and no user data is sent. There is no checksum verification, so a tampered release asset would be loaded as image data during tests.
  ```
        self.assertTrue(urlretrieve(url, filePath), 'Failed to download from ' + url)
  ```
  Suggestion: Optionally verify a published SHA256 of the test data before loading.
- **haiku** (info, high confidence, quote verified) [`SlicerRadiomics/SlicerRadiomics.py:865`](https://github.com/AIM-Harvard/SlicerRadiomics/blob/063a9ded6e9a8a5af3f0dea209321e9e30237c0d/SlicerRadiomics/SlicerRadiomics.py#L865): The only test downloads data from GitHub releases at test time without integrity checks. The Testing/Python CMake registration of the unittest is commented out (SlicerRadiomics/Testing/Python/CMakeLists.txt line 2). Tests are therefore not run in the build by default. Non-blocking.
  ```
  self.assertTrue(urlretrieve(url, filePath), 'Failed to download from ' + url)
  ```
  Suggestion: Add checksums for test data and enable the test registration.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
No malicious or concealed behavior found: no telemetry, no network servers, no eval/exec/pickle, no secrets, and the only download is test data from the project's own GitHub release. BSD-3-Clause LICENSE.txt permits distribution, and the catalog entry (build_subdirectory inner-build, EXTENSION_DEPENDS "NA" vs build_dependencies []) is consistent with the CMake files, which install both the scripted module and the CLI script/XML. Main problems are environmental and robustness: the widget calls slicer.util.pip_install for python-dateutil and pywavelets into Slicer's shared environment without asking, the pyradiomics superbuild pip-installs without --no-deps into a PYTHONPATH-prepended prefix, and the observer is removed from the wrong object while error paths leave the Apply button permanently disabled. 🔴 Do not merge yet: fix the unconfirmed pip_install calls.
Not checked: pyradiomics source at the pinned commit 146e3bd0971336913f9c9f49ce535bc4663ca5c2 (no network access) - its setup.py requirements and whether they would shadow Slicer-bundled numpy/SimpleITK; Whether the catalog scm_revision 'master' currently resolves to the stated commit 063a9ded6e9a8a5af3f0dea209321e9e30237c0d; CI/build results for this extension on any platform; Contents of the committed binary resources (PNG/JPEG) beyond their sizes; Runtime behavior of the CLI wrapper with pyradiomics' parse_args, and whether the CSV output table round-trips into vtkMRMLTableNode as expected
Questions for the author: Why are python-dateutil and pywavelets installed at module-open time instead of being installed into the extension's own python-packages prefix by the superbuild?; Could the pyradiomics install use --no-deps so Slicer's bundled numpy/SimpleITK are not shadowed by copies in the extension prefix?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
SlicerRadiomics is a mature and well-structured 3D Slicer extension that integrates pyradiomics for feature extraction. The source code follows Slicer conventions, includes proper license terms, and is mechanically sound. 🟢 Recommend merge
Not checked: Complete verification of all pyradiomics sub-dependencies against Slicer's bundled python package versions.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
The extension is a fairly standard wrapper: pyradiomics is pinned to a commit (146e3bd) in SuperBuild/External_python-pyradiomics.cmake, the CLI is a thin pyradiomics entry point, and no network telemetry or obfuscation was seen. The main concerns are runtime pip installs in the widget constructor without user confirmation, a branch-based scm_revision ("master") that is not reproducible, and some soundness issues (observer removed from the wrong object, fixed-name temp file). The license (BSD-3 in LICENSE.txt) is acceptable. I did not verify the pinned pyradiomics commit or its transitive dependencies. Overall: needs fixes.
Not checked: Pinned pyradiomics commit 146e3bd0971336913f9c9f49ce535bc4663ca5c2 in Radiomics/pyradiomics was not fetched; its transitive dependencies (numpy, SimpleITK, pywavelets etc.) and whether pip --prefix installs shadow Slicer-bundled packages were not verified.; The SuperBuild source repository at scm_url and revision 'master' was not fetched; I only reviewed the files listed in the prompt.; The ScriptedLoadableModule test data at GitHub releases (TestData-v1.0.0) was not downloaded or inspected.; The Testing/Python directory contents and Icons directory were listed only, not read.; No CI or build results were available; no build or Slicer run was performed.; Binary resources (PNG, JPEG) were not inspected for content.

