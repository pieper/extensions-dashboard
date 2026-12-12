# AI review: MicroViewVFF

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/UBC-Ford-lab/SlicerMicroView.git at commit `57edba5da6814570e73fd6f84347299aa65dfe2e`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-08T20:59:47Z; cost $0.07

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | ok | ok | ok |
| packaging | ok | ok | ok |
| license | ok | ok | ok |
| soundness | minor | ok | concern |
| utility | ok | ok | minor |
| **overall** | minor issues | no concerns | minor issues |

## What each reviewer says the extension does

- **deepseek**: A file-IO extension for 3D Slicer that reads and writes GE eXplore / MicroView micro-CT volumes in VFF format (GE "ncaa" headers and minimal reconstruction-toolkit headers), registering a reader/writer plugin plus a small panel with Center volume / Flip Y options. It targets micro-CT researchers working with GE Locus / MicroView data.
- **flash-lite**: MicroViewVFF is a 3D Slicer extension that provides import and export functionality for GE eXplore and MicroView micro-CT volumes in VFF (Sun Visualization File Format) format, including header parsing, custom volume loading/saving plugins, and a user interface panel.
- **haiku**: MicroViewVFF is a scripted 3D Slicer extension that reads and writes GE eXplore / MicroView micro-CT volumes in VFF format. It registers a file reader and writer (File > Add Data and File > Save) and adds a small module panel for import, export, and header preview.

## Disagreements (start here)

### D1. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: minor (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern


## Findings from some reviewers

### Default centering silently alters file geometry on Add Data
minor; soundness; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`MicroViewIO/MicroViewIO.py:495`](https://github.com/UBC-Ford-lab/SlicerMicroView/blob/57edba5da6814570e73fd6f84347299aa65dfe2e/MicroViewIO/MicroViewIO.py#L495): Files opened through File > Add Data are centred on the scene origin unless the user has unticked the panel checkbox, so a VFF volume will not be spatially co-located with DICOM data of the same subject. This is documented in the tooltip (lines 591-595) and README line 16, and the choice is recorded in the MicroViewVFF.Centered attribute, so it is a deliberate, disclosed default rather than a defect.
  ```
              centerVolume = _optionFromPropertiesOrSettings(properties, "centerVolume", "MicroViewIO/centerVolume", default=True)
  ```
  Suggestion: Consider surfacing the applied centring in the status bar or node name so users notice the origin was overridden.
- **haiku** (minor, medium confidence, quote verified) [`MicroViewIO/MicroViewIO.py:495`](https://github.com/UBC-Ford-lab/SlicerMicroView/blob/57edba5da6814570e73fd6f84347299aa65dfe2e/MicroViewIO/MicroViewIO.py#L495): centerVolume defaults to True for the file reader, so files opened by File > Add Data have their stored origin discarded and recentered. This is documented in the UI and README, but it is a surprising default for users comparing with MicroView coordinates.
  ```
  centerVolume = _optionFromPropertiesOrSettings(properties, "centerVolume", "MicroViewIO/centerVolume", default=True)
  ```
  Suggestion: Consider defaulting to False so that the reader keeps the stored origin, or keep the current default but state it prominently in the reader's documentation.

### Header is parsed twice per load and isVffFile only inspects the first 4096 bytes
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`MicroViewIO/MicroViewIO.py:507`](https://github.com/UBC-Ford-lab/SlicerMicroView/blob/57edba5da6814570e73fd6f84347299aa65dfe2e/MicroViewIO/MicroViewIO.py#L507): loadVolume already parsed the header (line 497) but the reader re-reads and re-parses the file just to check hasPhysicalSpacing, doubling header I/O for every load. Separately, isVffFile (lines 194-204) reads only 4096 bytes, so a VFF file whose 'size=' field appears later in a long header is reported as non-VFF and gets confidence 0.2, letting another .vff reader (e.g. SlicerRT's dose reader) win the Add Data selection.
  ```
              if not parseVffHeader(filePath).hasPhysicalSpacing:
  ```
  Suggestion: Return the parsed header from loadVolume (or expose it) instead of re-parsing, and raise the isVffFile read window to MAX_HEADER_BYTES.

### README statement about written calibration constants contradicts the code
minor; utility; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`README.md:25`](https://github.com/UBC-Ford-lab/SlicerMicroView/blob/57edba5da6814570e73fd6f84347299aa65dfe2e/README.md#L25): writeVolume only emits water/air/boneHU when the node carries MicroViewVFF.* attributes (lines 417-421); for a volume that did not come from a VFF file no calibration fields are written at all, and for a loaded VFF the original values are preserved (as test_ScannerCalibrationNotApplied asserts). Users relying on the README may expect calibration constants that are not there.
  ```
  - The writer needs an axis-aligned volume and always writes 16-bit integers with `water=0`, `air=-1000`.
  ```
  Suggestion: Correct the README to describe the actual behaviour (calibration fields carried over from a loaded VFF, otherwise omitted).
- **haiku** (minor, high confidence, quote verified) [`README.md:25`](https://github.com/UBC-Ford-lab/SlicerMicroView/blob/57edba5da6814570e73fd6f84347299aa65dfe2e/README.md#L25): README says the writer 'always writes 16-bit integers with water=0, air=-1000'. The header template only writes water/air/boneHU when those attributes exist on the node, and it never writes default water=0 or air=-1000. Users relying on the README will get different headers from the ones described.
  ```
  - The writer needs an axis-aligned volume and always writes 16-bit integers with `water=0`, `air=-1000`.
  ```
  Suggestion: Correct the README to say calibration keys are carried over only when present on the node, or make the writer emit the documented defaults.

### Unit test deletes a user QSettings preference
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`MicroViewIO/MicroViewIO.py:920`](https://github.com/UBC-Ford-lab/SlicerMicroView/blob/57edba5da6814570e73fd6f84347299aa65dfe2e/MicroViewIO/MicroViewIO.py#L920): Running the module's self-test (or the ctest registered in MicroViewIO/CMakeLists.txt line 26) removes the persisted 'MicroViewIO/centerVolume' setting, silently resetting the user's saved Center-volume preference. The test also leaves the setting absent rather than restoring it.
  ```
          qt.QSettings().remove("MicroViewIO/centerVolume")
          default = slicer.util.loadNodeFromFile(path, "MicroViewVFF")
          self.assertEqual(default.GetAttribute("MicroViewVFF.Centered"), "1")
  ```
  Suggestion: Save the previous value and restore it in tearDown, or pass the property explicitly instead of relying on the default.
- **haiku** (minor, medium confidence, quote verified) [`MicroViewIO/MicroViewIO.py:919`](https://github.com/UBC-Ford-lab/SlicerMicroView/blob/57edba5da6814570e73fd6f84347299aa65dfe2e/MicroViewIO/MicroViewIO.py#L919): test_CenterVolume removes the MicroViewIO/centerVolume key from the user's QSettings. Running the test on a workstation alters the user's saved 'Center volume' preference without restoring it.
  ```
  # default (no property, no setting) is to centre
  qt.QSettings().remove("MicroViewIO/centerVolume")
  default = slicer.util.loadNodeFromFile(path, "MicroViewVFF")
  ```
  Suggestion: Save the previous value and restore it in tearDown, or run the test against an isolated settings organization.

### VFF header is encoded as latin-1, so export fails for non-Latin-1 filenames or modality values
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`MicroViewIO/MicroViewIO.py:436`](https://github.com/UBC-Ford-lab/SlicerMicroView/blob/57edba5da6814570e73fd6f84347299aa65dfe2e/MicroViewIO/MicroViewIO.py#L436): The header embeds the output file's basename and the node's MicroViewVFF.modality attribute verbatim and then encodes the whole string as latin-1. A user saving to a path with e.g. Chinese, Cyrillic or Greek characters (or a modality attribute containing such characters) gets UnicodeEncodeError; the export aborts with 'Failed to write VFF file' after the file has already been opened for writing, leaving a truncated/empty .vff behind.
  ```
              + f"title={os.path.basename(filePath)};\n"
              "comment=Written by 3D Slicer MicroViewIO;\n"
              "\x0c\n"
          )
          with open(filePath, "wb") as fh:
              fh.write(header.encode("latin-1"))
  ```
  Suggestion: Encode with errors='replace' (or transliterate the title/modality) and write to a temporary file that is renamed on success, so a failure cannot leave a partial .vff.

### Writer silently clips non-int16 data to int16 range
minor; soundness; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`MicroViewIO/MicroViewIO.py:445`](https://github.com/UBC-Ford-lab/SlicerMicroView/blob/57edba5da6814570e73fd6f84347299aa65dfe2e/MicroViewIO/MicroViewIO.py#L445): For non-int16 volumes, writeVolume converts values with np.clip(np.round(...), -32768, 32767) and writes no warning. Float or 32-bit data outside that range is silently altered on export, and the user is not told that values were clamped.
  ```
  if chunk.dtype != np.int16:
      chunk = np.clip(np.round(chunk.astype(np.float64)), -32768, 32767)
  ```
  Suggestion: Warn the user, or refuse export, when values fall outside the int16 range or when the source dtype is not int16, and report how many voxels were clipped.

### min/max header fields are computed before int16 clipping
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`MicroViewIO/MicroViewIO.py:409`](https://github.com/UBC-Ford-lab/SlicerMicroView/blob/57edba5da6814570e73fd6f84347299aa65dfe2e/MicroViewIO/MicroViewIO.py#L409): For float or 32-bit input volumes the header records the pre-clipping range (e.g. max=5000) while the stored voxels are clipped to [-32768, 32767] (line 446). Tools that trust min/max for windowing or scaling (MicroView itself uses these fields) will display the exported volume with a wrong window/level.
  ```
          vmin, vmax = float(np.min(array)), float(np.max(array))
  ```
  Suggestion: Compute vmin/vmax from the clipped int16 values that are actually written.

### Catalog entry tracks the moving branch 'main' rather than a fixed commit
info; packaging; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`MicroViewVFF.json:6`](https://github.com/UBC-Ford-lab/SlicerMicroView/blob/57edba5da6814570e73fd6f84347299aa65dfe2e/MicroViewVFF.json#L6): The index will build whatever 'main' points to at build time, so the reviewed snapshot (commit 57edba5da6814570e73fd6f84347299aa65dfe2e per the submission) is not pinned. Branch references are supported by the index policy, so this is informational; it does mean future commits are not covered by this review.
  ```
    "scm_revision": "main",
    "scm_url": "https://github.com/UBC-Ford-lab/SlicerMicroView.git",
  ```
  Suggestion: Optionally pin scm_revision to a commit or tag for reproducible builds.
- **haiku** (info, high confidence, quote verified, other file) [`MicroViewVFF.json:6`](https://github.com/UBC-Ford-lab/SlicerMicroView/blob/57edba5da6814570e73fd6f84347299aa65dfe2e/MicroViewVFF.json#L6): scm_revision is "main", so the index builds whatever is on main at build time. The reviewed source is commit 57edba5, and later commits could change the code without another review. This is a branch reference and not a defect by itself, but the approval covers only the reviewed commit.
  ```
  "scm_revision": "main",
  ```
  Suggestion: Pin scm_revision to a reviewed commit SHA, or accept that future main commits require re-review.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): minor issues
Small, self-contained VFF reader/writer. No network access, no downloads, no pip installs, no eval/exec/pickle, no telemetry; only files the user picks are read or written. MIT license present; CMake installs the single Python module and icon; EXTENSION_DEPENDS "NA" matches empty build_dependencies. Tests cover GE/minimal headers, calibration, round trip, flip and centering. Remaining issues are ordinary correctness/robustness items (latin-1 header encoding can fail on non-Latin-1 filenames, min/max written pre-clipping, README/code mismatch on water/air, a test mutating a user QSettings key). No blocking admission issue found; recommend merge.
Not checked: Could not resolve the source repository or the commit 57edba5da6814570e73fd6f84347299aa65dfe2e over the network; review is based on the file snapshot supplied in the submission, which I assume corresponds to that commit.; Could not run the extension's unit tests, ctest, or the extension build, so runtime behaviour (memmap reading, VTK array lifetime, writer round trip) is assessed by reading code only.; Did not inspect the binary files MicroViewVFF.png, MicroViewIO/Resources/Icons/MicroViewIO.png and Screenshots/1.png beyond their sizes.; Could not verify the extension's behaviour against real GE eXplore/MicroView VFF files or MicroView 2.x itself; the header conventions (spacing x elementsize, voxel-unit origin, LPS axes) are taken from the code comments and README.
Questions for the author: Should the writer emit water/air defaults (README says water=0, air=-1000) or only carry over calibration from a loaded VFF, as the code does?; Would you consider pinning scm_revision to a commit so the reviewed code matches what the index builds?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
MicroViewVFF is a clean, well-implemented 3D Slicer extension for reading and writing VFF micro-CT volumes. All inspection criteria (safety, environment, packaging, license, soundness, and utility) are fully satisfied with no blocking or major concerns. The code includes comprehensive unit tests and follows Slicer best practices. Recommendation: 🟢 Recommend merge.
Not checked: Full test suite execution in a running 3D Slicer environment (the code contains comprehensive unit tests under MicroViewIOTest).

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
I reviewed the catalog entry, the top-level and module CMakeLists, and all of MicroViewIO/MicroViewIO.py, the README, and the LICENSE. I found no malicious code, no network access, no environment changes, and no unsafe deserialization. The MIT license permits distribution. Packaging looks consistent: EXTENSION_DEPENDS "NA" matches the empty build_dependencies. The issues are minor: README/code mismatch on writer calibration, silent int16 clipping on export, a test that modifies user settings, and the catalog entry tracking the moving "main" branch. The extension appears acceptable with minor fixes.
Not checked: The remote repository at commit 57edba5 was not fetched. The review is based on the file contents shown in the prompt, and I did not confirm that the revision exists or that the shown files match it.; MicroViewVFF.json (the index-side catalog copy) and the icon/screenshot binaries were not inspected.; The extension was not built, loaded in Slicer, or tested. The unit tests were not run.; Slicer API usage (qMRMLNodeComboBox, ctkPathLineEdit, IO plugin registration by name convention) was reviewed from code only, not against the targeted Slicer version.

