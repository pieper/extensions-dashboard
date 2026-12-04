# AI review: RawImageGuess

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/acetylsalicyl/SlicerRawImageGuess at commit `b67fc693d98fef7e8c483552cffe5e64aba4dbc7`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-04T20:01:40Z; cost $0.04

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | ok | ok | ok |
| packaging | ok | ok | minor |
| license | ok | ok | ok |
| soundness | concern | minor | concern |
| utility | ok | ok | minor |
| **overall** | needs fixes | no concerns | minor issues |

## What each reviewer says the extension does

- **deepseek**: RawImageGuess helps a Slicer user load images stored in unknown/raw file formats by interactively guessing pixel type, endianness, dimensions, header offset and spacing with a live preview, and can write an NRRD .nhdr header next to the raw file. It targets researchers/clinical imaging users who receive undocumented raw image dumps.
- **flash-lite**: RawImageGuess is a 3D Slicer extension that provides an interactive module to load raw binary image data with unknown formats by adjusting dimensions, bit depth, spacing, and header offsets with a live preview.
- **haiku**: RawImageGuess is a Slicer scripted module that loads raw binary images with unknown formats by letting the user set voxel type, endianness, dimensions, header skip and spacing with a live preview. It can also write an NRRD header file next to the input so the data can be loaded directly. It is aimed at researchers who have headerless image files.

## Findings all reviewers agree on

### Registered unit test calls updateImage with a stale signature and will fail
major; soundness; raised by deepseek, flash-lite, haiku
- **deepseek** (major, high confidence, quote verified) [`RawImageGuess/RawImageGuess.py:586`](https://github.com/acetylsalicyl/SlicerRawImageGuess/blob/b67fc693d98fef7e8c483552cffe5e64aba4dbc7/RawImageGuess/RawImageGuess.py#L586): updateImage (line 376) requires 14 arguments (outputVolumeNode, imageFilePath, scalarType, numberOfComponents, bigEndian, lsbFirst, sizeX, sizeY, sizeZ, headerSize, skipSlices, spacingX, spacingY, spacingZ) but the test passes only 12, and passes strings ("float", "Little endian") where vtk constants/booleans are expected. Because RawImageGuess/CMakeLists.txt line 27 registers this class via slicer_add_python_unittest(SCRIPT ${MODULE_NAME}.py), the extension's ctest fails with TypeError on every build, so the test provides no regression protection and marks the build as failing.
  ```
      logic.updateImage(outputVolumeNode, inputFileName,
        "float", "Little endian", 256, 256, 51,
        361, 0,
        1.0, 1.0, 2.6)
  ```
  Suggestion: Update the test to the current signature (vtk.VTK_FLOAT, numberOfComponents=1, bigEndian=False, lsbFirst=False) and assert on the resulting volume; remove the unused pixelTypeString = "floar" line.
- **flash-lite** (minor, high confidence, quote verified) [`RawImageGuess/RawImageGuess.py:586`](https://github.com/acetylsalicyl/SlicerRawImageGuess/blob/b67fc693d98fef7e8c483552cffe5e64aba4dbc7/RawImageGuess/RawImageGuess.py#L586): In RawImageGuess/RawImageGuess.py, the test `test_RawImageGuess1` calls `logic.updateImage` with 11 positional arguments (excluding `self`), but `updateImage` expects 14 positional arguments (`outputVolumeNode, imageFilePath, scalarType, numberOfComponents, bigEndian, lsbFirst, sizeX, sizeY, sizeZ, headerSize, skipSlices, spacingX, spacingY, spacingZ`). This argument mismatch will cause the test to fail when executed in Slicer.
  ```
      logic.updateImage(outputVolumeNode, inputFileName,
        "float", "Little endian", 256, 256, 51,
        361, 0,
        1.0, 1.0, 2.6)
  ```
  Suggestion: Fix the arguments passed to `logic.updateImage` in the test method to match the signature of `updateImage`.
- **haiku** (major, high confidence, quote verified) [`RawImageGuess/RawImageGuess.py:586`](https://github.com/acetylsalicyl/SlicerRawImageGuess/blob/b67fc693d98fef7e8c483552cffe5e64aba4dbc7/RawImageGuess/RawImageGuess.py#L586): updateImage expects scalarType as a VTK integer constant and bigEndian/lsbFirst as booleans, but the test passes the strings "float" and "Little endian". The scalarType comparison and vtk.vtkDataArray.GetDataTypeSize(scalarType) will raise a TypeError, so the test cannot pass. The module's CMake (RawImageGuess/CMakeLists.txt) registers this test via slicer_add_python_unittest, so the failure appears in ctest. The test also does not exercise the real widget path.
  ```
  logic.updateImage(outputVolumeNode, inputFileName,
   "float", "Little endian", 256, 256, 51,
   361, 0,
   1.0, 1.0, 2.6)
  ```
  Suggestion: Pass vtk.VTK_FLOAT, False/True for bigEndian and lsbFirst, and the correct 14-argument order. Remove the unused 'floar' variable. Use a local fixture file instead of the remote download.


## Findings from some reviewers

### Auto-update reads the whole file on the GUI thread on every parameter change
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`RawImageGuess/RawImageGuess.py:199`](https://github.com/acetylsalicyl/SlicerRawImageGuess/blob/b67fc693d98fef7e8c483552cffe5e64aba4dbc7/RawImageGuess/RawImageGuess.py#L199): With the Update button's checkbox enabled, every slider tick triggers onUpdate -> logic.updateImage, which calls self.reader.Update() (line 440) or reads the whole bit-packed volume (line 401) synchronously in the GUI thread. For large raw files this freezes the Slicer UI while the user drags a slider, with no progress indication or cancellation.
  ```
      def onImageSizeChanged(self, value):
        # Keep bit-order controls visible only for 1bpp
        self.updateBitOrderControlsVisibility()
        if self.ui.updateButton.checkState == qt.Qt.Checked:
          self.onUpdate()
  ```
  Suggestion: Debounce the auto-update (e.g. a short QTimer) and/or show a busy cursor/progress and allow cancelling long reads.

### Catalog entry tracks a moving branch rather than a pinned revision
minor; packaging; raised by haiku; **quote not found in source**
- **haiku** (minor, medium confidence, quote file not found) [`RawImageGuess.json:1`](https://github.com/acetylsalicyl/SlicerRawImageGuess/blob/b67fc693d98fef7e8c483552cffe5e64aba4dbc7/RawImageGuess.json#L1): The index builds whatever is at master at build time, so the reviewed source (b67fc693...) is not guaranteed to be what users receive. This is a branch reference and not a defect by itself, but it means the review applies only to the commit examined.
  ```
  "scm_revision": "master",
  ```
  Suggestion: Pin scm_revision to a commit hash or release tag that has been reviewed.

### Generated .nhdr silently overwrites an existing file in the input directory
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`RawImageGuess/RawImageGuess.py:475`](https://github.com/acetylsalicyl/SlicerRawImageGuess/blob/b67fc693d98fef7e8c483552cffe5e64aba4dbc7/RawImageGuess/RawImageGuess.py#L475): The header is written with open(nhdrFilename, "w") into the directory of the input file, so a pre-existing <name>.nhdr (for example one the user created earlier or received with the data) is replaced without confirmation; if the directory is read-only the write raises an unhandled IOError. The user is not asked where to save the file.
  ```
        filename, file_extension = os.path.splitext(imageFilePath)
        if finalNumberOfVolumes > 1:
          nhdrFilename = filename + ".seq.nhdr"
        else:
          nhdrFilename = filename + ".nhdr"
  ```
  Suggestion: Ask for the output file with a save dialog (or at least confirm overwrite) and catch write errors to report them to the user.
- **haiku** (minor, medium confidence, quote verified) [`RawImageGuess/RawImageGuess.py:479`](https://github.com/acetylsalicyl/SlicerRawImageGuess/blob/b67fc693d98fef7e8c483552cffe5e64aba4dbc7/RawImageGuess/RawImageGuess.py#L479): The header is written next to the input file with the same base name, and any existing .nhdr or .seq.nhdr with that name is truncated without warning. If the user already has a header for another file with the same base name, its content is lost. This is a small risk of unintended overwriting of user files.
  ```
  nhdrFilename = filename + ".nhdr"
   with open(nhdrFilename, "w") as headerFile:
  ```
  Suggestion: Check for an existing file and ask for confirmation, or let the user choose the output path with a file dialog.

### Settings values may be None on first run when assigned to combo boxes
minor; soundness; raised by deepseek
- **deepseek** (minor, low confidence, quote verified) [`RawImageGuess/RawImageGuess.py:240`](https://github.com/acetylsalicyl/SlicerRawImageGuess/blob/b67fc693d98fef7e8c483552cffe5e64aba4dbc7/RawImageGuess/RawImageGuess.py#L240): Unlike the numeric settings above, these three calls pass no default, so on a fresh profile QSettings.value returns None; assigning None to a QString property can raise a conversion error during widget setup, which would leave the module panel half-initialized. I could not run Slicer to confirm how PythonQt handles None here, so this is reported as a robustness risk rather than a confirmed failure.
  ```
        self.ui.pixelTypeComboBox.currentText = settings.value('RawImageGuess/pixelType')
        self.ui.endiannessComboBox.currentText = settings.value('RawImageGuess/endianness')
        self.ui.bitOrderComboBox.currentText = settings.value('RawImageGuess/bitOrder')
  ```
  Suggestion: Pass explicit defaults, e.g. settings.value('RawImageGuess/pixelType', '8 bit unsigned'), and guard against values that are no longer in the combo box.

### Typo in contributor names and metadata
minor; utility; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`RawImageGuess/RawImageGuess.py:21`](https://github.com/acetylsalicyl/SlicerRawImageGuess/blob/b67fc693d98fef7e8c483552cffe5e64aba4dbc7/RawImageGuess/RawImageGuess.py#L21): 'Queens's' should be "Queen's". This is cosmetic and non-blocking, but it appears in the module's displayed contributors.
  ```
  "Csaba Pinter (Queens's University, Kingston, Ontario, Canada)"
  ```
  Suggestion: Correct the spelling in both the module and CMakeLists.txt.

### Unguarded division and negative slice count when dimensions are 0 or header exceeds file size
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`RawImageGuess/RawImageGuess.py:389`](https://github.com/acetylsalicyl/SlicerRawImageGuess/blob/b67fc693d98fef7e8c483552cffe5e64aba4dbc7/RawImageGuess/RawImageGuess.py#L389): The X/Y/Z sliders allow 0 (loadParametersFromSettings defaults imageSizeMin to 0, line 233), so bytesPerSlice or sliceSize (line 421) can be 0 and 'voxelDataSize // bytesPerSlice' / 'voxelDataSize/sliceSize' raises ZeroDivisionError. If headerSize+skipSlices*sliceSize exceeds the file size, maxNumberOfSlices becomes negative and finalSizeZ is negative, so SetDataExtent(0, sizeX-1, 0, sizeY-1, 0, finalSizeZ-1) (line 431) is invalid and VTK errors out. With auto-update enabled this happens on every slider move and surfaces as an unhandled Python traceback rather than a user-facing message.
  ```
          bytesPerRow = (sizeX + 7) // 8
          bytesPerSlice = bytesPerRow * sizeY
          totalHeaderSize = headerSize + skipSlices * bytesPerSlice
  
          totalFilesize = os.path.getsize(imageFilePath)
          voxelDataSize = max(0, totalFilesize - totalHeaderSize)
  ```
  Suggestion: Validate sizeX/sizeY/sizeZ > 0 and headerSize < file size before computing, and report the problem with slicer.util.errorDisplay instead of letting the exception escape.

### Unit test downloads sample data over plain HTTP without integrity check
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`RawImageGuess/RawImageGuess.py:568`](https://github.com/acetylsalicyl/SlicerRawImageGuess/blob/b67fc693d98fef7e8c483552cffe5e64aba4dbc7/RawImageGuess/RawImageGuess.py#L568): The registered test fetches a file over unencrypted HTTP with no checksum, so a network attacker could substitute content that is then parsed by Slicer during CI or a developer's local test run. Impact is limited to test runs (the module itself never downloads anything), but it is an avoidable supply-chain weakness.
  ```
        volumeNode = SampleData.downloadFromURL(
          nodeNames='FA',
          fileNames='FA.nrrd',
          uris='http://slicer.kitware.com/midas3/download?items=5767')[0]
  ```
  Suggestion: Use an https:// URL and verify a checksum, or ship a small synthetic raw file in the test instead of downloading.
- **haiku** (minor, medium confidence, quote verified) [`RawImageGuess/RawImageGuess.py:571`](https://github.com/acetylsalicyl/SlicerRawImageGuess/blob/b67fc693d98fef7e8c483552cffe5e64aba4dbc7/RawImageGuess/RawImageGuess.py#L571): The test fetches data over unencrypted HTTP, so the content is not authenticated. This only affects developers or CI running the test, not end users, and the module itself makes no network calls. The URL is a legacy midas item that may no longer exist.
  ```
  uris='http://slicer.kitware.com/midas3/download?items=5767')[0]
  ```
  Suggestion: Use HTTPS, or better, a SampleData source that is still maintained, or a small bundled test file.

### Unknown pixel-type text leads to UnboundLocalError
minor; soundness; raised by haiku
- **haiku** (minor, low confidence, quote verified, other lines) [`RawImageGuess/RawImageGuess.py:144`](https://github.com/acetylsalicyl/SlicerRawImageGuess/blob/b67fc693d98fef7e8c483552cffe5e64aba4dbc7/RawImageGuess/RawImageGuess.py#L144): If the combo box text does not match any branch (for example, during restoration of the saved setting in loadParametersFromSettings at line 240, when the setting is missing or was saved from another version), scalarType is never assigned and the function raises UnboundLocalError. This is called from updateBitOrderControlsVisibility during setup, so the module could fail to initialise.
  ```
  elif scalarTypeStr == "1 bit":
   scalarType = vtk.VTK_BIT
  
   bigEndian = self.ui.endiannessComboBox.currentText.lower() == "big endian"
  ```
  Suggestion: Add an else branch that falls back to a default type or raises a clear error, and guard the saved-setting restore.

### generateImageHeader divides by finalSizeZ which can be zero
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified, other lines) [`RawImageGuess/RawImageGuess.py:426`](https://github.com/acetylsalicyl/SlicerRawImageGuess/blob/b67fc693d98fef7e8c483552cffe5e64aba4dbc7/RawImageGuess/RawImageGuess.py#L426): If the chosen header offset/slice size leaves no complete slice in the file (or sizeZ is 0), finalSizeZ is 0 and the next line raises ZeroDivisionError; the user clicked 'Generate NRRD header' and gets a traceback instead of an explanation. The same expression also divides by sliceSize, which is 0 when sizeX or sizeY is 0.
  ```
        maxNumberOfSlices = int(voxelDataSize/sliceSize)
        finalSizeZ = min(sizeZ, maxNumberOfSlices)
        maxNumberOfVolumes = int(voxelDataSize/sliceSize/finalSizeZ)
  ```
  Suggestion: Guard finalSizeZ > 0 and sliceSize > 0 and show an error dialog explaining that the parameters do not match the file size.
- **haiku** (minor, high confidence, quote verified, other lines) [`RawImageGuess/RawImageGuess.py:426`](https://github.com/acetylsalicyl/SlicerRawImageGuess/blob/b67fc693d98fef7e8c483552cffe5e64aba4dbc7/RawImageGuess/RawImageGuess.py#L426): If the file is smaller than the header offset, or sizeZ is 0, finalSizeZ becomes 0 or negative, and the division on line 471 raises ZeroDivisionError (or produces a nonsense volume count). The Qt slot does not catch this, so the user gets a Python traceback in the console and no message. The non-bit path in updateImage has the same unguarded division at line 426.
  ```
  maxNumberOfSlices = int(voxelDataSize/sliceSize)
   finalSizeZ = min(sizeZ, maxNumberOfSlices)
   maxNumberOfVolumes = int(voxelDataSize/sliceSize/finalSizeZ)
  ```
  Suggestion: Validate that the voxel data size is positive and finalSizeZ >= 1 before dividing, and show a slicer.util.errorDisplay message as the 1-bit path does.

### No sample data in the repository; help text has typos
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`README.md:5`](https://github.com/acetylsalicyl/SlicerRawImageGuess/blob/b67fc693d98fef7e8c483552cffe5e64aba4dbc7/README.md#L5): The README gives a clear step-by-step workflow and a video, but there is no bundled example raw file, so a new user cannot try the module without their own data; the module help text also contains typos ('unkwnon', 'Queens's University'). Neither affects correctness.
  ```
  Short video tutorial on YouTube: https://youtu.be/ajpOQEAyWkA
  ```
  Suggestion: Add a small synthetic raw test image (or a download link) and fix the help-text typos.

### Testing/Python/CMakeLists.txt contains only a commented-out test registration
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`RawImageGuess/Testing/Python/CMakeLists.txt:2`](https://github.com/acetylsalicyl/SlicerRawImageGuess/blob/b67fc693d98fef7e8c483552cffe5e64aba4dbc7/RawImageGuess/Testing/Python/CMakeLists.txt#L2): The file is effectively empty and the referenced ModuleTest.py does not exist; the only real test is the one registered from RawImageGuess.py. This is harmless but dead configuration that suggests a test file was removed without cleaning up.
  ```
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Either add the intended test file or drop the empty Testing/Python directory.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Small, self-contained scripted module: no network use, no package installation, no eval/exec, no telemetry; it only reads a user-selected file and writes an .nhdr next to it. BSD-2-Clause LICENSE present, CMake installs the .py, .ui and icon, EXTENSION_DEPENDS "NA" matches empty build_dependencies. Main defects are ordinary correctness issues: the registered ctest calls updateImage with a stale signature (TypeError, so the test fails), and several unguarded divisions/negative extents when dimensions are 0 or the header offset exceeds the file size. Admission requirements (security, license, usable catalog entry) appear met; the test fix is a non-blocking follow-up. 🟢 Recommend merge.
Not checked: Could not resolve the source repository or the exact revision (no network access); the catalog entry pins scm_revision "master", so the reviewed code is whatever the provided snapshot contains, not a verified commit.; Could not build the extension or run its ctest, so the predicted TypeError in RawImageGuessTest and the division-by-zero paths are reasoned from the code, not observed.; Could not run Slicer to confirm how PythonQt handles assigning None to ctkComboBox.currentText on a fresh profile.; The scan hints mention two ~7 MB testdata/*.pan files, but no testdata directory appears in the repository listing I could inspect; I could not verify whether they exist on another branch.; Read RawImageGuess/Resources/UI/RawImageGuess.ui only partially (lines 1-120 plus targeted searches for widget names); widget ranges/defaults were inferred from the Python code and the searched property blocks.; Did not inspect the binary PNG/SVG assets beyond searching the SVG for script/remote references (none found).
Questions for the author: Was the unit test in RawImageGuess.py intentionally left with the old updateImage signature, and does the extension's ctest currently pass in your build?; Would you consider asking the user where to save the generated .nhdr instead of writing it next to the input file, and confirming before overwriting an existing file?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
RawImageGuess is a well-structured and useful 3D Slicer extension that helps users load raw image data of unknown formats through interactive parameter tuning and live previews. The codebase is clean, follows Slicer conventions, and carries a clear 2-Clause BSD license. A minor issue was noted in the unit test where `logic.updateImage` is called with fewer arguments than its signature requires, which should be corrected but does not present any safety or blocking concern.
Not checked: Interactive GUI behavior and Qt widget interactions in 3D Slicer.; Building and packing via CMake/CPack in a real Slicer build environment.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
The module is small, BSD-2 licensed, has no network access, no package installation and no import-time side effects in the code I read. The main defect is the only test: it passes a string ("float", "Little endian") where the logic expects a VTK scalar type and a boolean, so the test will fail, and it downloads data over plain HTTP. There are also minor robustness issues (divide-by-zero in the header generator, silent overwrite of an existing .nhdr). I could not inspect the referenced testdata files or the .ui file. Overall: minor issues, not a safety concern.
Not checked: The testdata/ files named in the automated hints (two ~7 MB binary files) are not present in the file listing or the repository I could read, so I could not inspect them or confirm they exist.; RawImageGuess/Resources/UI/RawImageGuess.ui and the icon file were not opened; widget names used in the Python code were not checked against the .ui file.; The module was not run and the Slicer API usage (slicer.util.loadUI, childWidgetVariables, updateVolumeFromArray, setSliceViewerLayers) was not checked against a specific Slicer version.; The source was not resolved at the remote repository; I reviewed the content supplied in the prompt, which is attributed to commit b67fc693.; No CI results or build logs were available, so build and test status is unknown.
Questions for the author: Does the module test in RawImageGuess.py (test_RawImageGuess1) pass in CI? As written it passes string arguments where the logic expects VTK constants and booleans.; Can scm_revision be pinned to a tagged release or commit rather than 'master'?; Is the testdata/ folder meant to be in the repository? The automated scan reports two large files there that are not in the listing.

