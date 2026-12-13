# AI review: BoneReconstructionPlanner

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/SlicerIGT/SlicerBoneReconstructionPlanner.git at commit `0ddb42405c7d2f2b512a06550220f7a8cbedc9a6`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2026-12-13T05:04:17Z; cost $0.26

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | minor |
| environment | minor | ok | minor |
| packaging | minor | ok | ok |
| license | ok | ok | ok |
| soundness | minor | ok | minor |
| utility | ok | ok | minor |
| **overall** | minor issues | no concerns | minor issues |

## What each reviewer says the extension does

- **deepseek**: A 3D Slicer module for virtual surgical planning of mandibular reconstruction with a vascularized fibula free flap: it cuts the mandible and fibula with user-placed planes, assembles the fibula pieces into a neomandible, and generates patient-specific surgical guides, plus an optional AI segmentation workflow and an animated/exportable presentation of the plan. It targets oral and maxillofacial surgeons and clinical engineers doing pre-operative planning.
- **flash-lite**: The BoneReconstructionPlanner extension provides virtual surgical planning for mandibular reconstruction using vascularized fibula free flaps, including AI segmentation helpers, cutting plane placement, surgical guide generation, and animation/video export.
- **haiku**: BoneReconstructionPlanner is a 3D Slicer module for virtual surgical planning of mandibular reconstruction with a vascularized fibula free flap, including fibula segment cutting, surgical guide design, and plan animation. It is intended for surgeons, engineers and researchers who plan these reconstructions from CT data.

## Automatic checks (no AI; no vote removes these)

- **defect**: Invisible or direction-changing Unicode characters (U+200B), [`BoneReconstructionPlanner/BoneReconstructionPlanner.py:38`](https://github.com/SlicerIGT/SlicerBoneReconstructionPlanner/blob/0ddb42405c7d2f2b512a06550220f7a8cbedc9a6/BoneReconstructionPlanner/BoneReconstructionPlanner.py#L38): `Mauro I. Dominguez developed this module for his final project of engineering studies <U+200B>at FCEIA-UNR under the supervision and advice of PhD. Andras Lasso`

## Findings all reviewers agree on

### Zero-width space in acknowledgement text is a harmless typo
info; safety; raised by deepseek, flash-lite, haiku
- **deepseek** (info, high confidence, quote verified) [`BoneReconstructionPlanner/BoneReconstructionPlanner.py:38`](https://github.com/SlicerIGT/SlicerBoneReconstructionPlanner/blob/0ddb42405c7d2f2b512a06550220f7a8cbedc9a6/BoneReconstructionPlanner/BoneReconstructionPlanner.py#L38): The automated scan flagged a U+200B zero-width space inside the acknowledgement string. It sits in the middle of an ordinary English sentence in a user-visible help text and has no effect on execution; it looks like a copy/paste artifact from a word processor, not obfuscation. No other invisible or direction-changing characters were seen in the files I read.
  ```
  Mauro I. Dominguez developed this module for his final project of engineering studies ​at FCEIA-UNR under the supervision and advice of PhD. Andras Lasso at PerkLab, and the clinical inputs of Dr. Manjula Herath.
  ```
  Suggestion: Delete the stray zero-width space.
- **flash-lite** (info, high confidence, quote verified) [`BoneReconstructionPlanner/BoneReconstructionPlanner.py:38`](https://github.com/SlicerIGT/SlicerBoneReconstructionPlanner/blob/0ddb42405c7d2f2b512a06550220f7a8cbedc9a6/BoneReconstructionPlanner/BoneReconstructionPlanner.py#L38): An invisible zero-width space character (U+200B) is present in the author credit string in BoneReconstructionPlanner/BoneReconstructionPlanner.py line 38, likely left over from copy-pasting text. This triggers automated warnings about invisible Unicode characters. However, it has no security impact, execution effect, or hidden payload.
  ```
  Mauro I. Dominguez developed this module for his final project of engineering studies ​at FCEIA-UNR under the supervision and advice of PhD. Andras Lasso at PerkLab, and the clinical inputs of Dr. Manjula Herath.
  ```
  Suggestion: Remove the zero-width space character from line 38.
- **haiku** (info, high confidence, quote verified) [`BoneReconstructionPlanner/BoneReconstructionPlanner.py:38`](https://github.com/SlicerIGT/SlicerBoneReconstructionPlanner/blob/0ddb42405c7d2f2b512a06550220f7a8cbedc9a6/BoneReconstructionPlanner/BoneReconstructionPlanner.py#L38): A U+200B zero-width space sits between 'studies' and 'at'. It is invisible and has no functional effect. It looks like a copy-paste artifact rather than deliberate concealment.
  ```
  Mauro I. Dominguez developed this module for his final project of engineering studies ​at FCEIA-UNR under the supervision and advice of PhD. Andras Lasso
  ```
  Suggestion: Remove the stray character.


## Findings from some reviewers

### AI segmentation blocks the GUI thread and the stop function is broken
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`BoneReconstructionPlanner/BRPLib/DentalSegmentatorHelper.py:162`](https://github.com/SlicerIGT/SlicerBoneReconstructionPlanner/blob/0ddb42405c7d2f2b512a06550220f7a8cbedc9a6/BoneReconstructionPlanner/BRPLib/DentalSegmentatorHelper.py#L162): stopSegmentationAI is declared without `self` in both MOOSEHelper.py (line 182) and DentalSegmentatorHelper.py (line 162), so calling it on an instance raises TypeError. More importantly, the message confirms the AI inference runs synchronously on the GUI thread: runHeadSegmentation/runLegsSegmentation call doFullAIWorkflow() directly, and the progress dialog they create (maximum=100) is never updated, so Slicer appears frozen for the whole nnUNet/MOOSE run with no way to cancel.
  ```
    def stopSegmentationAI():
        print("Not possible to stop the AI segmentation once started because it runs on SlicerPython")
  ```
  Suggestion: Add `self` to stopSegmentationAI, and run the inference in a worker (e.g. a CLI node or a separate process) with a real progress dialog and a cancel button.
- **haiku** (minor, high confidence, quote verified) [`BoneReconstructionPlanner/BRPLib/MOOSEHelper.py:182`](https://github.com/SlicerIGT/SlicerBoneReconstructionPlanner/blob/0ddb42405c7d2f2b512a06550220f7a8cbedc9a6/BoneReconstructionPlanner/BRPLib/MOOSEHelper.py#L182): The method takes no self argument, so calling it on an instance raises a TypeError. The same pattern appears at DentalSegmentatorHelper.py line 162. Neither method is called from the code I read, so the impact is small.
  ```
      def stopSegmentationAI():
          print("Not possible to stop the AI segmentation once started because it runs on SlicerPython")
  ```
  Suggestion: Add self as the first parameter or make the method a @​staticmethod.

### BRPLib/__init__.py is not installed by CMake
minor; packaging; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`BoneReconstructionPlanner/CMakeLists.txt:5`](https://github.com/SlicerIGT/SlicerBoneReconstructionPlanner/blob/0ddb42405c7d2f2b512a06550220f7a8cbedc9a6/BoneReconstructionPlanner/CMakeLists.txt#L5): BRPLib/__init__.py exists in the repository but is not in MODULE_PYTHON_SCRIPTS, so it is not installed. The module still loads because Python 3 treats the installed BRPLib directory as a namespace package and BoneReconstructionPlanner.py imports the submodules directly, but the package's own __init__ (which re-exports helperFunctions, guiWidgets, MOOSEHelper, DentalSegmentatorHelper) is silently skipped, so `import BRPLib` behaves differently in a build than in the source tree.
  ```
  set(MODULE_PYTHON_SCRIPTS
    ${MODULE_NAME}.py
    BRPLib/guiWidgets.py
    BRPLib/helperFunctions.py
    BRPLib/MOOSEHelper.py
    BRPLib/DentalSegmentatorHelper.py
  ```
  Suggestion: Add BRPLib/__init__.py to MODULE_PYTHON_SCRIPTS.

### Clearing pydicom/dicom2nifti/moosez from sys.modules affects the whole Slicer process
minor; environment; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`BoneReconstructionPlanner/BRPLib/MOOSEHelper.py:77`](https://github.com/SlicerIGT/SlicerBoneReconstructionPlanner/blob/0ddb42405c7d2f2b512a06550220f7a8cbedc9a6/BoneReconstructionPlanner/BRPLib/MOOSEHelper.py#L77): After installing AI dependencies, MOOSEHelper deletes every sys.modules entry whose name starts with pydicom, dicom2nifti or moosez. This is a process-wide side effect: any other extension or Slicer module that already holds references to the old pydicom objects keeps using them while new imports get the new version, which can produce confusing mixed-version behaviour in the same session.
  ```
          prefixes_to_clear = ["pydicom", "dicom2nifti", "moosez"]
  ```
  Suggestion: Prefer asking the user to restart Slicer after installing dependencies instead of mutating sys.modules.

### Forced reinstall recursively deletes the AI model folder
minor; soundness; raised by deepseek, haiku
- **deepseek** (info, medium confidence, quote verified) [`BoneReconstructionPlanner/BRPLib/DentalSegmentatorHelper.py:53`](https://github.com/SlicerIGT/SlicerBoneReconstructionPlanner/blob/0ddb42405c7d2f2b512a06550220f7a8cbedc9a6/BoneReconstructionPlanner/BRPLib/DentalSegmentatorHelper.py#L53): The 'install AI dependencies' button installs torch/nnUNet and MOOSE dependencies into Slicer's environment. This is user-initiated and delegates to the NNUNet extension's InstallLogic, which is the sanctioned path, so it is not a policy violation; but it is a large, unconfirmed download and it calls the private method _uninstallNNUnetIfNeeded(), which removes packages from the shared environment and can break the NNUNet/DentalSegmentator extensions themselves.
  ```
          NNUnetlogic._uninstallNNUnetIfNeeded()
        NNUnetlogic.progressInfo.connect(self.showProgressFunction)
        NNUnetlogic.setupPythonRequirements()
  ```
  Suggestion: Show the download size and ask for confirmation before installing, and avoid private APIs of the NNUNet extension.
- **haiku** (minor, medium confidence, quote verified) [`BoneReconstructionPlanner/BRPLib/DentalSegmentatorHelper.py:57`](https://github.com/SlicerIGT/SlicerBoneReconstructionPlanner/blob/0ddb42405c7d2f2b512a06550220f7a8cbedc9a6/BoneReconstructionPlanner/BRPLib/DentalSegmentatorHelper.py#L57): On forced reinstall the code recursively deletes DENTAL_SEGMENTATOR_AI_MODEL_DIR. The default is Resources/ML under the extension folder, so the deletion stays inside the extension's own files. The risk would grow if the path became user-chosen. The caller forceReinstallAIDependencies is not wired to any UI control that I found, so the path is unlikely to run.
  ```
          modelDir = qt.QDir(self.DENTAL_SEGMENTATOR_AI_MODEL_DIR)
          if modelDir.exists() and forceReinstall:
              modelDir.removeRecursively()
  ```
  Suggestion: Keep deletion confined to extension-owned folders and confirm with the user before deleting.

### Large photos committed to the repository
minor; packaging; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`README.md:41`](https://github.com/SlicerIGT/SlicerBoneReconstructionPlanner/blob/0ddb42405c7d2f2b512a06550220f7a8cbedc9a6/README.md#L41): The README links to two full-size photos, photo3DPrintedFibulaGuideUse.png (3 MB) and photoNeoMandible.png (2 MB), which are stored in the source tree. They are used only as README links, not by module code, and they add to the download size. I did not open them.
  ```
  <a href="BoneReconstructionPlanner/Resources/Pictures/photo3DPrintedFibulaGuideUse.pn
  ```
  Suggestion: Host the full-size photos in a release asset or resize them.

### Module monkey-patches the global slicer namespace and adds a layout at startup
minor; environment; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`BoneReconstructionPlanner/BoneReconstructionPlanner.py:416`](https://github.com/SlicerIGT/SlicerBoneReconstructionPlanner/blob/0ddb42405c7d2f2b512a06550220f7a8cbedc9a6/BoneReconstructionPlanner/BoneReconstructionPlanner.py#L416): At import time the module adds a dozen new attributes to the shared `slicer` module object (view singleton tags, view IDs, BRPLayoutId, PLANE_SIDE_SIZE, ...), and on startupCompleted it registers a custom layout and inserts a menu action into the View toolbar. These are global changes to Slicer's process and UI that happen for every user who has the extension installed, even if they never open the module. They are benign in practice but pollute the shared namespace with generic names.
  ```
  slicer.MANDIBLE_VIEW_SINGLETON_TAG = "1"
  slicer.FIBULA_VIEW_SINGLETON_TAG = "2"
  ```
  Suggestion: Keep these constants in the module's own namespace (e.g. a BRPConstants class or module-level names in BoneReconstructionPlanner.py) instead of attaching them to `slicer`.

### Progress dialog is leaked when the AI workflow fails
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`BoneReconstructionPlanner/BoneReconstructionPlanner.py:3786`](https://github.com/SlicerIGT/SlicerBoneReconstructionPlanner/blob/0ddb42405c7d2f2b512a06550220f7a8cbedc9a6/BoneReconstructionPlanner/BoneReconstructionPlanner.py#L3786): If doFullAIWorkflow() raises (missing model weights, no torch, out-of-memory, bad FOV), the exception propagates out of the slot and progressDialog.close() is never reached, leaving a modal 'Running AI Workflow' dialog on screen that the user has to dismiss manually. The same pattern is used in runLegsSegmentation.
  ```
      progressDialog = slicer.util.createProgressDialog(
        windowTitle = "Running AI Workflow", 
        labelText = "Processing...", 
        value = 0, 
        maximum = 100
      )
  ```
  Suggestion: Wrap the workflow in try/finally so the progress dialog is always closed, and report the error with slicer.util.errorDisplay.

### Two sample-data thumbnails referenced by the code are not in the CMake resource list
minor; packaging; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`BoneReconstructionPlanner/BoneReconstructionPlanner.py:174`](https://github.com/SlicerIGT/SlicerBoneReconstructionPlanner/blob/0ddb42405c7d2f2b512a06550220f7a8cbedc9a6/BoneReconstructionPlanner/BoneReconstructionPlanner.py#L174): registerSampleData references Resources/Icons/iconFibulaGuide.png (sample 'personalizedFibulaGuide') and Resources/Icons/iconNeoMandible.png (sample 'neoMandible'), but the MODULE_PYTHON_RESOURCES list in BoneReconstructionPlanner/CMakeLists.txt (lines 14-43) does not include either file. If they are not installed, the Sample Data module shows those two entries without a thumbnail in an installed build.
  ```
      thumbnailFileName=os.path.join(iconsPath, 'iconFibulaGuide.png'),
  ```
  Suggestion: Add Resources/Icons/iconFibulaGuide.png and Resources/Icons/iconNeoMandible.png to MODULE_PYTHON_RESOURCES (or point the sample data at an installed icon).

### matplotlib is pip-installed into Slicer's environment without asking
minor; environment; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`BoneReconstructionPlanner/BRPLib/helperFunctions.py:1841`](https://github.com/SlicerIGT/SlicerBoneReconstructionPlanner/blob/0ddb42405c7d2f2b512a06550220f7a8cbedc9a6/BoneReconstructionPlanner/BRPLib/helperFunctions.py#L1841): The first time a user creates text labels on a surgical guide, matplotlib and its dependency chain (contourpy, fonttools, pillow, kiwisolver, ...) are installed into Slicer's shared Python environment with no confirmation dialog and no version constraint. This permanently modifies the interpreter used by every other extension in that Slicer installation, and a future matplotlib release could pull a numpy/pillow version that conflicts with what Slicer bundles. It is not at import or startup, so users who never use the label feature are unaffected, but the install should be announced and confirmed.
  ```
        logging.info("matplotlib is needed to create the text labels, installing it")
        slicer.util.pip_install("matplotlib")
  ```
  Suggestion: Ask the user before installing (e.g. slicer.util.confirmOkCancelDisplay with the package name and size), and consider constraining the version so numpy/pillow are not upgraded.

### Documentation, sample data and automated tests are present
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`BoneReconstructionPlanner/BoneReconstructionPlanner.py:8435`](https://github.com/SlicerIGT/SlicerBoneReconstructionPlanner/blob/0ddb42405c7d2f2b512a06550220f7a8cbedc9a6/BoneReconstructionPlanner/BoneReconstructionPlanner.py#L8435): The extension is well documented and testable: a 32 KB README with a step-by-step tutorial, ten Sample Data entries with SHA256 checksums, a published paper and CITATION.bib, and CDash tests (test_CheckDependencies, test_FullWorkflow, test_GetOuterLoopAtPlaneOriginOfIntersection) that exercise the full planning workflow. The catalog entry's build_dependencies match EXTENSION_DEPENDS in CMakeLists.txt.
  ```
      def test_CheckDependencies(self):
  ```
  Suggestion: No action needed.

### Usage logging goes through Slicer's opt-in telemetry only
info; safety; raised by deepseek, haiku
- **deepseek** (info, medium confidence, quote verified) [`BoneReconstructionPlanner/BRPLib/helperFunctions.py:765`](https://github.com/SlicerIGT/SlicerBoneReconstructionPlanner/blob/0ddb42405c7d2f2b512a06550220f7a8cbedc9a6/BoneReconstructionPlanner/BRPLib/helperFunctions.py#L765): The @​saveExecutedMethodWithTelemetry decorator (used on ~14 methods) reports the name of the executed method through Slicer's own usage-logging API. This goes through Slicer's built-in telemetry, which is disabled unless the user opts in in Application Settings, and only method names are sent, never image data or identifiers. No other network transmission of user data was found: the AI segmentation (MOOSE/nnUNet) runs on local models, and the only URLs are SampleData downloads with SHA256 checksums.
  ```
  slicer.app.logUsageEvent("BoneReconstructionPlanner", method.__name__)
  ```
  Suggestion: No change needed; keep relying on Slicer's opt-in telemetry rather than any custom endpoint.
- **haiku** (info, medium confidence, quote verified) [`BoneReconstructionPlanner/BRPLib/helperFunctions.py:765`](https://github.com/SlicerIGT/SlicerBoneReconstructionPlanner/blob/0ddb42405c7d2f2b512a06550220f7a8cbedc9a6/BoneReconstructionPlanner/BRPLib/helperFunctions.py#L765): The decorator sends the decorated method's name to Slicer's usage-event logger, gated on the Slicer revision. It sends no image data or identifiers. Whether this is opt-in depends on Slicer's own usage-logging setting, which I did not verify. The README does not describe it.
  ```
              slicer.app.logUsageEvent("BoneReconstructionPlanner", method.__name__)
  ```
  Suggestion: Document the usage logging so users know it exists.

### scm_revision tracks a moving branch
info; packaging; raised by haiku
- **haiku** (info, high confidence, quote verified) [`CMakeLists.txt:16`](https://github.com/SlicerIGT/SlicerBoneReconstructionPlanner/blob/0ddb42405c7d2f2b512a06550220f7a8cbedc9a6/CMakeLists.txt#L16): The entry follows 'main' instead of a commit hash, so builds can pick up unreviewed changes. The policy allows branch references, so this is noted only.
  ```
  set(EXTENSION_SCMREVISION "main")
  ```
  Suggestion: Pin a reviewed commit for future releases.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): minor issues
A mature, well-documented planning extension (BSD-3-Clause, checksummed sample data, CDash tests, published paper). No malicious or concealed behaviour: no eval/exec/pickle, no upload of images or identifiers, no open ports; the only telemetry is Slicer's opt-in logUsageEvent, and the flagged U+200B is a harmless typo in a help string. The issues are environmental and packaging-level: matplotlib is pip-installed into Slicer's shared environment without asking, pydicom/dicom2nifti/moosez are purged from sys.modules, the `slicer` module is monkey-patched at import, BRPLib/__init__.py and two sample-data icons are not installed, and the AI segmentation blocks the GUI thread. None of these is a blocking safety or distribution problem.
Not checked: The exact commit 0ddb42405c7d2f2b512a06550220f7a8cbedc9a6 could not be resolved; the catalog entry selects the moving branch scm_revision 'main', so the reviewed source is the tip of main as provided in this task.; Most of BoneReconstructionPlanner.py (650 KB, ~12000 lines) was not read line by line; I inspected the module header, startup hooks, widget setup/exit, the AI workflow entry points, the test class and searched the whole tree for pip_install/subprocess/urllib/eval/exec/pickle/rmtree.; shutil.rmtree(exportFolderPath) at BoneReconstructionPlanner.py:11920 and :11940 was not inspected; I could not confirm whether exportFolderPath is a temporary folder created by the module or a user-chosen folder.; The caller of installVESPA() (helperFunctions.py:733-758) was not inspected, so I could not verify that the user is asked for confirmation before the VESPA extension is installed from the extension server with interactive=False.; The contents of Resources/Icons (27 files) and Resources/Pictures were not listed, so I could not confirm whether iconFibulaGuide.png and iconNeoMandible.png exist in the repository at all.; The license/provenance of the sample data hosted in the GitHub 'TestingData' release and of the AI model weights downloaded by the MOOSE/DentalSegmentator helpers was not verified.; No build, test run or Slicer session was possible, so the CMake configuration, the CDash tests and the runtime behaviour of the AI dependency installation were not executed.

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
The BoneReconstructionPlanner extension is well-structured, follows Slicer conventions, provides clear documentation and licensing, and contains no security or environment concerns. A minor cosmetic zero-width space character in a docstring string is the only flagged issue. 🟢 Recommend merge.
Not checked: Full execution of all complex GUI workflows and AI segmentation tools without Slicer runtime environment.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
I found no malicious, concealed or data-exfiltrating behavior in the files I read. AI dependency installation runs only from a user button click (installAISegmentationsButton), not at import or startup. Telemetry is a Slicer usage-event log of method names, gated on the core revision. Remaining issues are minor: a stray zero-width space in acknowledgementText, two large PNGs committed to the repo, a branch-based revision ("main"), a missing self in stopSegmentationAI (present in both helpers), and a recursive directory delete on forced reinstall that only targets the extension's own ML folder. The README's license section confirms BSD-3-Clause and states that the GPL VESPA binaries are not distributed. Overall rating: minor issues.
Not checked: The contents of the large PNGs and the PDF, PPTX and paper files in Docs/ were not opened.; Only the install, telemetry, sample-data and VSP paths of the 12,700-line BoneReconstructionPlanner.py were read.; The external NNUNet, MOOSE, DentalSegmentator, Sandbox, SurfaceWrapSolidify and MarkupsToModel dependencies were not inspected.; Whether Slicer's usage-logging setting is opt-in was not verified.; README coverage is partial. I did not confirm a clinical or research-use disclaimer.; The 'main' revision was not resolved to a commit, and no CI or build results were available.; Test data on GitHub releases was not downloaded; only the checksums in the code were seen.
Questions for the author: Is the usage event logged by saveExecutedMethodWithTelemetry documented for users, and does it follow Slicer's opt-in usage-logging setting?; Should the catalog entry pin a commit hash rather than 'main'?; Does the module show a research-use-only or not-for-clinical-use disclaimer?

