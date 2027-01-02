# AI review: MicroViewVFF

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/UBC-Ford-lab/SlicerMicroView.git at commit `57edba5da6814570e73fd6f84347299aa65dfe2e`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2027-01-02T02:02:52Z; cost $0.05

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | ok | ok | ok |
| packaging | minor | ok | ok |
| license | ok | ok | ok |
| soundness | minor | ok | minor |
| utility | ok | ok | minor |
| **overall** | minor issues | no concerns | minor issues |

## What each reviewer says the extension does

- **deepseek**: MicroViewVFF (module MicroViewIO) adds a 3D Slicer file reader and writer for GE eXplore / MicroView micro-CT volumes in VFF format, plus a small panel to preview headers, load with optional centering/Y-flip, and export volumes as 16-bit VFF. It targets researchers working with GE Locus micro-CT data.
- **flash-lite**: MicroViewVFF is a 3D Slicer extension that provides reader, writer, and a scripted module UI for GE eXplore / MicroView micro-CT volumes in VFF (Sun Visualization File Format).
- **haiku**: MicroViewVFF is a Slicer scripted-module extension that reads and writes GE eXplore / MicroView micro-CT volumes in VFF format, registering a file reader and writer plus a small import/export panel. It is aimed at micro-CT researchers who work with GE Locus or MicroView data.

## Findings from some reviewers

### Bundled test assertions appear inconsistent with volume bounds
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`MicroViewIO/MicroViewIO.py:909`](https://github.com/UBC-Ford-lab/SlicerMicroView/blob/57edba5da6814570e73fd6f84347299aa65dfe2e/MicroViewIO/MicroViewIO.py#L909): vtkMRMLVolumeNode::GetRASBounds spans (dim-1)*spacing, so for nx=8, nz=4 and spacing 0.5 the extents are 3.5 and 1.5, not the asserted 4.0 and 2.0. If so, test_CenterVolume fails and the module's own ctest is red, which also hides real regressions. I could not execute the test to confirm.
  ```
  node.GetRASBounds(b)
          for i in range(3):
              self.assertAlmostEqual(b[2 * i] + b[2 * i + 1], 0.0, places=9)
          self.assertAlmostEqual(b[1] - b[0], nx * 0.5)
          self.assertAlmostEqual(b[5] - b[4], nz * 0.5)
  ```
  Suggestion: Assert (nx-1)*0.5 and (nz-1)*0.5, or compare against the node's own spacing/dimensions.

### CMake minimum pinned to exactly 3.28.0 may break local builds
minor; packaging; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`CMakeLists.txt:1`](https://github.com/UBC-Ford-lab/SlicerMicroView/blob/57edba5da6814570e73fd6f84347299aa65dfe2e/CMakeLists.txt#L1): The extension refuses to configure with any CMake older than 3.28.0. Slicer's own build only requires a lower minimum, and common developer systems (e.g. Ubuntu 22.04 ships CMake 3.22) would get a fatal configure error even though nothing in this extension needs 3.28 features. The catalog build image is likely new enough, so this is a local-build usability issue rather than a broken entry.
  ```
  cmake_minimum_required(VERSION 3.28.0...3.28.0 FATAL_ERROR)
  ```
  Suggestion: Use the range Slicer itself uses (e.g. cmake_minimum_required(VERSION 3.16.4...3.28.0)) so older CMake can still configure.

### Catalog tracks a moving branch rather than a pinned revision
minor; packaging; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`MicroViewVFF.json:6`](https://github.com/UBC-Ford-lab/SlicerMicroView/blob/57edba5da6814570e73fd6f84347299aa65dfe2e/MicroViewVFF.json#L6): Branch references are supported by the index, but the reviewed source (commit 57edba5) is not what the catalog pins, so future builds may include unreviewed changes. Not a defect by itself.
  ```
  "scm_revision": "main",
    "scm_url": "https://github.com/UBC-Ford-lab/SlicerMicroView.git",
  ```
  Suggestion: Optionally pin a tag or commit for reproducibility.
- **haiku** (minor, high confidence, quote verified) [`MicroViewVFF.json:6`](https://github.com/UBC-Ford-lab/SlicerMicroView/blob/57edba5da6814570e73fd6f84347299aa65dfe2e/MicroViewVFF.json#L6): Each index build fetches whatever is on main, so the code a user installs can change without any catalog review. This is the reproducibility and review-baseline gap the policy describes for branch references, not a defect in the code itself.
  ```
  "scm_revision": "main",
  ```
  Suggestion: Pin scm_revision to a reviewed commit SHA, and update it on each release.

### Filename and modality text written into the VFF header without sanitization
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`MicroViewIO/MicroViewIO.py:426`](https://github.com/UBC-Ford-lab/SlicerMicroView/blob/57edba5da6814570e73fd6f84347299aa65dfe2e/MicroViewIO/MicroViewIO.py#L426): title comes from os.path.basename(filePath) and modality from the node attribute MicroViewVFF.modality; neither is checked for ';', newlines or '='. A file name or attribute containing those characters produces a malformed or field-injecting header in the file the user writes, which MicroView or this reader may then misparse (e.g. a bogus size= line). Only the user's own output file is affected, so this is a correctness issue, not a safety one.
  ```
  f"modality={modality};\n"
              f"size={nx} {ny} {nz};\n"
              f"origin={originVox[0]:.6f} {originVox[1]:.6f} {originVox[2]:.6f};\n"
              "bands=1;\n"
              "bits=16;\n"
  ```
  Suggestion: Strip/replace ';', CR/LF and '=' in title and modality (or omit them) before writing the header.

### Float data silently clipped to int16 on export
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`MicroViewIO/MicroViewIO.py:445`](https://github.com/UBC-Ford-lab/SlicerMicroView/blob/57edba5da6814570e73fd6f84347299aa65dfe2e/MicroViewIO/MicroViewIO.py#L445): Values outside the int16 range are clipped without any warning to the user, so the exported file can silently differ from the Slicer volume. The docstring does mention clipping, but the UI shows no message.
  ```
  if chunk.dtype != np.int16:
                        chunk = np.clip(np.round(chunk.astype(np.float64)), -32768, 32767)
  ```
  Suggestion: Warn the user when clipping occurs, or refuse the export and explain why.

### Header min/max computed before int16 clipping
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`MicroViewIO/MicroViewIO.py:409`](https://github.com/UBC-Ford-lab/SlicerMicroView/blob/57edba5da6814570e73fd6f84347299aa65dfe2e/MicroViewIO/MicroViewIO.py#L409): For float or wide-integer volumes the header records the pre-clipping min/max, while the voxel data is clipped to [-32768, 32767] at line 446. MicroView uses these fields for display windowing, so exported files can advertise a range that does not match the stored data.
  ```
  vmin, vmax = float(np.min(array)), float(np.max(array))
  ```
  Suggestion: Compute min/max from the clipped values actually written.

### Header/data size mismatch silently re-anchored
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`MicroViewIO/MicroViewIO.py:234`](https://github.com/UBC-Ford-lab/SlicerMicroView/blob/57edba5da6814570e73fd6f84347299aa65dfe2e/MicroViewIO/MicroViewIO.py#L234): When the header-implied data offset is wrong, the reader moves to an end-anchored offset and logs only through logging.warning. The user gets no message in the GUI, so a mis-parsed volume can load without notice.
  ```
  if offset + nbytes != fileSize:
          # Some writers pad the header; the data is always the last nbytes of the file.
          endAnchored = fileSize - nbytes
  ```
  Suggestion: Surface this as a user-visible warning, for example through userMessages or the panel header box.

### README describes writer behaviour that the code does not implement
minor; utility; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`README.md:25`](https://github.com/UBC-Ford-lab/SlicerMicroView/blob/57edba5da6814570e73fd6f84347299aa65dfe2e/README.md#L25): writeVolume only emits water/air/boneHU when the node carries MicroViewVFF.* attributes (MicroViewIO.py:417-421) and never writes water=0/air=-1000 by default, so the documented behaviour differs from what users get.
  ```
  - The writer needs an axis-aligned volume and always writes 16-bit integers with `water=0`, `air=-1000`.
  ```
  Suggestion: Update the README sentence to describe the actual behaviour.
- **haiku** (minor, high confidence, quote verified) [`README.md:25`](https://github.com/UBC-Ford-lab/SlicerMicroView/blob/57edba5da6814570e73fd6f84347299aa65dfe2e/README.md#L25): writeVolume writes water/air/boneHU only from existing node attributes (MicroViewIO.py:418-421) and writes no default water=0 or air=-1000. Users relying on the README would get different calibration fields than documented.
  ```
  - The writer needs an axis-aligned volume and always writes 16-bit integers with `water=0`, `air=-1000`.
  ```
  Suggestion: Correct the README to describe the carry-over behaviour.

### Test mutates and removes a user QSettings key
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`MicroViewIO/MicroViewIO.py:920`](https://github.com/UBC-Ford-lab/SlicerMicroView/blob/57edba5da6814570e73fd6f84347299aa65dfe2e/MicroViewIO/MicroViewIO.py#L920): Running the module test deletes the user's persisted MicroViewIO/centerVolume preference instead of saving and restoring it, so a user's panel setting is silently reset after running the self-test.
  ```
  qt.QSettings().remove("MicroViewIO/centerVolume")
          default = slicer.util.loadNodeFromFile(path, "MicroViewVFF")
          self.assertEqual(default.GetAttribute("MicroViewVFF.Centered"), "1")
  ```
  Suggestion: Save the previous value and restore it in tearDown.

### Whole volume read/written on the GUI thread without progress
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`MicroViewIO/MicroViewIO.py:683`](https://github.com/UBC-Ford-lab/SlicerMicroView/blob/57edba5da6814570e73fd6f84347299aa65dfe2e/MicroViewIO/MicroViewIO.py#L683): readVolumeArray allocates a full (nz,ny,nx) array and copies it slab by slab, and writeVolume does the same on export; both run synchronously in the GUI thread with only a wait cursor and no progress reporting (progressCallback is never passed by the reader/writer plugins or the panel). Multi-GB micro-CT volumes will freeze Slicer with no feedback and no way to cancel.
  ```
  with slicer.util.tryWithErrorDisplay(_("Failed to load VFF file."), waitCursor=True):
              self.inputPathEdit.addCurrentPathToHistory()
              node = slicer.util.loadNodeFromFile(
                  path, "MicroViewVFF", {"flipY": self.flipYCheckBox.checked, "centerVolume": self.centerCheckBox.checked}
              )
  ```
  Suggestion: Run load/export in a slicer.util.ProgressDialog or background task and pass progressCallback through.

### Reader silently ignores the file origin by default
info; soundness; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`MicroViewIO/MicroViewIO.py:495`](https://github.com/UBC-Ford-lab/SlicerMicroView/blob/57edba5da6814570e73fd6f84347299aa65dfe2e/MicroViewIO/MicroViewIO.py#L495): Files opened through Add Data are centred on the scene origin unless the user changes the panel setting, so a VFF volume will not be in the scanner coordinate frame and will not align with DICOM data from the same acquisition. This is documented in the tooltip and README, but it is a geometry change applied by default that users may not notice.
  ```
  centerVolume = _optionFromPropertiesOrSettings(properties, "centerVolume", "MicroViewIO/centerVolume", default=True)
  ```
  Suggestion: Consider defaulting to keeping the file origin, or show a status message when centering is applied.

### runTest calls setUp() a second time, leaking the first temp directory
info; soundness; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`MicroViewIO/MicroViewIO.py:723`](https://github.com/UBC-Ford-lab/SlicerMicroView/blob/57edba5da6814570e73fd6f84347299aa65dfe2e/MicroViewIO/MicroViewIO.py#L723): Slicer already calls setUp before runTest, so slicer.util.tempDirectory is created twice and only the second one is removed in tearDown; the first empty temp folder is left behind. Harmless but untidy.
  ```
  def runTest(self):
          self.setUp()
          try:
              self.test_GEHeader()
  ```
  Suggestion: Drop the explicit self.setUp() in runTest.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): minor issues
Pure local file I/O: no network, no downloads, no pip installs, no eval/pickle/subprocess, no global side effects at import; only numpy/vtk/qt/ctk/slicer are imported. MIT license, CMake installs the single module script and icon, catalog entry is consistent (EXTENSION_DEPENDS "NA" vs empty build_dependencies). Remaining issues are ordinary: a CMake minimum of 3.28.0 that may exceed local build machines, unsanitized filename/modality text written into the VFF header, min/max written before int16 clipping, whole-volume load on the GUI thread, and test assertions that appear to assume bounds span nx*spacing rather than (nx-1)*spacing. Nothing malicious or concealed; no reviewer-directed text found.
Not checked: Could not run the module's unittest suite or Slicer itself, so the suspected test_CenterVolume bounds failure and the overall test status are unverified.; Could not verify the remote repository state at commit 57edba5da6814570e73fd6f84347299aa65dfe2e or whether the catalog's 'main' branch currently equals it (no network access).; Could not inspect the binary files MicroViewVFF.png, MicroViewIO/Resources/Icons/MicroViewIO.png and Screenshots/1.png beyond their sizes.; Could not verify whether the extension factory build image provides CMake >= 3.28.0, so the impact of the CMake minimum is estimated, not confirmed.; Did not test actual VFF files from GE MicroView, so the LPS/origin conventions and the end-anchored data-offset fallback were only reasoned about, not validated against real data.
Questions for the author: Does the bundled test suite currently pass (in particular test_CenterVolume, which asserts bounds extents of nx*spacing)?; Is CMake 3.28.0 really required, or could the minimum be lowered to match Slicer's own range?; Should the writer sanitize the title/modality strings before embedding them in the VFF header?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
MicroViewVFF is a clean, well-crafted 3D Slicer extension for reading and writing VFF format micro-CT datasets. Static analysis reveals proper adherence to Slicer scripted module patterns, robust parsing of VFF and GE ncaa headers, proper use of vtk and numpy, a clear MIT license, correct CMake packaging, and thorough unit testing. There are no blocking or major issues; recommending merge.
Not checked: Execution in a running 3D Slicer instance (relies on static analysis of CMake and Python code).

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
I read the catalog entry, CMakeLists, the single Python module (MicroViewIO.py, 40 KB), the README and the MIT LICENSE. I found no network access, subprocess use, dynamic code execution, package installation, or startup side effects. The only deletion is rmtree on the test's own temp directory. Packaging is consistent: the module script and icon exist and EXTENSION_DEPENDS "NA" matches the empty build_dependencies. Remaining issues are minor: the catalog tracks the moving branch `main` rather than a pinned commit, the writer clips floats silently, and the README's writer description does not match the code. I did not fetch the upstream repository or its CI results.
Not checked: Upstream repository at scm_revision 'main': I did not fetch it or resolve a commit, so the reviewed source is the snapshot provided in this prompt.; Binary assets (MicroViewVFF.png, Screenshots/1.png, Resources/Icons/MicroViewIO.png) were not decoded; only their presence and sizes were seen.; CI/build results, Slicer runtime behaviour, and the SlicerRT reader-confidence interaction were not verified.; Whether 'Informatics' is the appropriate category and whether the tier-1 setting is justified were not assessed.
Questions for the author: Would you pin scm_revision to a tagged release commit so the index builds a reviewed revision?; Should the writer warn or refuse when float values are clipped to the int16 range?

