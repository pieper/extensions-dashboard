# AI review: SNRMeasurement

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/SNRLab/SNRMeasurement at commit `b1693e2175f6c33184ab078e70ccb5f9dd82cb69`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-05T02:47:46Z; cost $0.02

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | ok | ok | ok |
| packaging | ok | ok | minor |
| license | concern | ok | blocking |
| soundness | concern | ok | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: A C++ Slicer CLI module that computes the signal-to-noise ratio of MR images using the "difference image" method: it resamples two identically acquired volumes, adds/subtracts them, and reports the mean signal and noise standard deviation inside a user-painted label-map ROI. It targets researchers measuring MRI SNR, e.g. for MRI-compatible robotics/phantom work.
- **flash-lite**: SNRMeasurement is a C++ Slicer CLI module (extension) that calculates the signal-to-noise ratio (SNR) of medical images using the difference image method with ITK.
- **haiku**: A 3D Slicer CLI module (SNRMeasurement) that computes the signal-to-noise ratio of MR images with the difference-image method, using two input volumes and a label map ROI. It is intended for MR researchers, including those working on MRI-compatible robotics.

## Disagreements (start here)

### D1. No license file; XML license field is not a distribution grant
partial; category license; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`SNRMeasurement/SNRMeasurement.xml:8`](https://github.com/SNRLab/SNRMeasurement/blob/b1693e2175f6c33184ab078e70ccb5f9dd82cb69/SNRMeasurement/SNRMeasurement.xml#L8): The repository contains no LICENSE/COPYING file (a repository-wide search for 'license|copyright' returns only this XML line) and README.md has no license section. "Slicer" is not a license text and grants no redistribution rights, so the index has no evidence that the extension may be built and distributed to users. This is the one admission requirement that is not met.
  ```
      <license>Slicer</license>
  ```
  Suggestion: Add a LICENSE file (e.g. the standard Slicer/Apache-2.0 or BSD-3-Clause text used by Slicer extensions) and set <license> in SNRMeasurement.xml to match, plus a short license section in README.md.
- **haiku** (blocking, high confidence, quote verified) [`SNRMeasurement/SNRMeasurement.xml:8`](https://github.com/SNRLab/SNRMeasurement/blob/b1693e2175f6c33184ab078e70ccb5f9dd82cb69/SNRMeasurement/SNRMeasurement.xml#L8): The repository has no LICENSE/COPYING file (search for license/copyright found only the XML line). The `<license>Slicer</license>` tag in SNRMeasurement.xml is a label, not terms, so users and the index cannot confirm the code may be redistributed or modified.
  ```
  <license>Slicer</license>
  ```
  Suggestion: Add a LICENSE file at the repository root with explicit terms (for example, Apache-2.0 or BSD as used by other Slicer extensions) and reference it from the README and the CMake metadata.

### D2. Integer accumulation truncates ROI sums and corrupts SNR
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (minor, high confidence, quote verified) [`SNRMeasurement/SNRMeasurement.cxx:135`](https://github.com/SNRLab/SNRMeasurement/blob/b1693e2175f6c33184ab078e70ccb5f9dd82cb69/SNRMeasurement/SNRMeasurement.cxx#L135): The first entry of the label-value list is dropped unconditionally, which is only correct if label 0 (background) is present and sorted first. If the user's label map has no background label, or the ROI is empty, the vectors can be empty and `begin()+1` is past-the-end (undefined behaviour) or the sums are 0, producing a meaningless or NaN SNR without any diagnostic.
  ```
         double sumMean = std::accumulate(lAddMean.begin()+1, lAddMean.end(),0);
         double subStdv = std::accumulate(lSubStdv.begin()+1, lSubStdv.end(),0);
  ```
  Suggestion: Skip label 0 explicitly (compare the label value) instead of dropping the first element, and report an error to the user when fewer than two labels or an empty ROI are found.
- **haiku** (major, high confidence, quote verified) [`SNRMeasurement/SNRMeasurement.cxx:135`](https://github.com/SNRLab/SNRMeasurement/blob/b1693e2175f6c33184ab078e70ccb5f9dd82cb69/SNRMeasurement/SNRMeasurement.cxx#L135): std::accumulate is called with an int literal 0 as its initial value, so the accumulator type is int. Each double mean or sigma is added and truncated to an int, so sumMean and subStdv are integer-valued. The SNR is then computed from truncated values, which can give large errors, or an inf value when subStdv truncates to 0. Users would get wrong SNR numbers without any warning.
  ```
  double sumMean = std::accumulate(lAddMean.begin()+1, lAddMean.end(),0);
    double subStdv = std::accumulate(lSubStdv.begin()+1, lSubStdv.end(),0);
  ```
  Suggestion: Use 0.0 as the initial value (std::accumulate(..., 0.0)), and verify the result against the baseline test data.

### D3. Rating of license
rating dispute; category license; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (concern, ok, blocking)**
Ratings: deepseek concern, flash-lite ok, haiku blocking

### D4. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern


## Findings from some reviewers

### Catalog entry tracks moving branch 'master'
minor; packaging; raised by haiku; **quote not found in source**
- **haiku** (minor, medium confidence, quote file not found) [`SNRMeasurement.json:1`](https://github.com/SNRLab/SNRMeasurement/blob/b1693e2175f6c33184ab078e70ccb5f9dd82cb69/SNRMeasurement.json#L1): scm_revision is 'master', so the code built by the index can change without a catalog update, and the reviewed source may differ from what users get. This is acceptable but weakens reproducibility.
  ```
  "scm_revision": "master",
  ```
  Suggestion: Pin scm_revision to a specific commit hash or tag.

### Module metadata is stale and copied from a template
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`SNRMeasurement/SNRMeasurement.xml:5`](https://github.com/SNRLab/SNRMeasurement/blob/b1693e2175f6c33184ab078e70ccb5f9dd82cb69/SNRMeasurement/SNRMeasurement.xml#L5): The description claims the module is based on GaussianBlurImageFilter (it is not), and the documentation URL points to a Slicer 4.2 wiki page that does not describe this module. Users looking for help from inside Slicer are sent to irrelevant or dead documentation.
  ```
      <description><![CDATA[This is a CLI module (based on GaussianBlurImageFilter) bundled in an extension]]></description>
      <version>0.0.1</version>
      <documentation-url>http://www.slicer.org/slicerWiki/index.php/Documentation/4.2/Modules/SNRMeasurement</documentation-url>
  ```
  Suggestion: Describe the actual difference-image SNR method and point documentation-url at the GitHub README.

### Test is a stub with no real assertions
minor; utility; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`SNRMeasurement/Testing/Cxx/SNRMeasurementTest.cxx:24`](https://github.com/SNRLab/SNRMeasurement/blob/b1693e2175f6c33184ab078e70ccb5f9dd82cb69/SNRMeasurement/Testing/Cxx/SNRMeasurementTest.cxx#L24): SNRMeasurementTest.cxx only registers the ModuleEntryPoint function. The ExternalData test compares an output against a baseline, but the baseline's expected SNR value and tolerance are not documented, and the test would not catch the truncation bug above if the baseline was generated with the same code.
  ```
  StringToTestFunctionMap["ModuleEntryPoint"] = ModuleEntryPoint;
  ```
  Suggestion: Document the expected SNR for the test data, check it against an independent calculation, and check the regression output in the test.

### Unchecked empty ROI and skipped first element
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote partly verified) [`SNRMeasurement/SNRMeasurement.cxx:138`](https://github.com/SNRLab/SNRMeasurement/blob/b1693e2175f6c33184ab078e70ccb5f9dd82cb69/SNRMeasurement/SNRMeasurement.cxx#L138): If subStdv is 0 (e.g. a single-pixel or uniform ROI) the division yields inf/NaN and the module writes the non-numeric text "SNR = ERROR" into the output parameter and returns EXIT_SUCCESS, so Slicer shows no error dialog and the user cannot tell a failed measurement from a valid one. The output parameter is also declared as a plain string with default 'na', so a numeric result is not machine-readable.
  ```
         float snr = 10*log10((1.0/sqrt(2.0))*sumMean/subStdv);
  ...
   	  rts << "SNR = ERROR "<<std::endl;
  ```
  Suggestion: Validate subStdv > 0 and sumMean > 0, return EXIT_FAILURE with a descriptive message (or use itkGenericExceptionMacro) so Slicer reports the failure, and consider a float output parameter for SNR.
- **haiku** (minor, medium confidence, quote verified) [`SNRMeasurement/SNRMeasurement.cxx:136`](https://github.com/SNRLab/SNRMeasurement/blob/b1693e2175f6c33184ab078e70ccb5f9dd82cb69/SNRMeasurement/SNRMeasurement.cxx#L136): begin()+1 is applied with no check that the vector has at least one element, so an empty ROI makes the iterator arithmetic undefined behavior. The code also silently skips the first label entry without documenting why, and a zero or NaN sigma gives 'inf' or 'ERROR' with no message to the user.
  ```
  double subStdv = std::accumulate(lSubStdv.begin()+1, lSubStdv.end(),0);
  
    float snr = 10*log10((1.0/sqrt(2.0))*sumMean/subStdv);
  ```
  Suggestion: Check the vector sizes before slicing, report an error to stderr and return EXIT_FAILURE when the ROI is empty or sigma is zero, and document the background-label assumption.

### Unused variables and unused ITK includes; no progress reporting for the resample/statistics steps
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote partly verified) [`SNRMeasurement/SNRMeasurement.cxx:110`](https://github.com/SNRLab/SNRMeasurement/blob/b1693e2175f6c33184ab078e70ccb5f9dd82cb69/SNRMeasurement/SNRMeasurement.cxx#L110): lAddStdv and lSubMean are never used, and itkImageFileWriter.h / itkPluginUtilities.h are included but unused. The heavy resample and label-statistics filters run without a PluginFilterWatcher on the statistics filters, so the GUI progress bar does not reflect the actual work on large volumes.
  ```
         std::vector<double> lAddMean;
         std::vector<double> lAddStdv;
  ...
         std::vector<double> lSubMean;
  ```
  Suggestion: Remove the unused vectors/includes and attach PluginFilterWatcher to the LabelStatistics filters.

### No clinical/research-use disclaimer or validation statement for the reported SNR
info; utility; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`README.md:15`](https://github.com/SNRLab/SNRMeasurement/blob/b1693e2175f6c33184ab078e70ccb5f9dd82cb69/README.md#L15): The README explains the method and cites the literature but does not state that the tool is for research use and not for clinical decisions, nor does it describe any validation of the implementation against the cited NEMA method. This is informational for a measurement tool.
  ```
  The SNR module is created to compute the SNR for MR sequences based on the difference image method. In this method, two MR images are acquired under identical conditions. These images are then added and subtracted from each other pixel by pixel. In the resulting images, a region of interest is defined and the mean and standard deviation of the ROI is computed. SNR is computed as:
  ```
  Suggestion: Add a short 'not for clinical use' note and, if available, a validation comparison against the NEMA difference-image reference values.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Small, self-contained C++ CLI extension (one .cxx, one XML, CMake + ExternalData tests). No Python, no network access, no downloads, no data transmission, no installs — nothing that touches Slicer's shared environment. The catalog entry is mechanically usable (build_subdirectory ".", no dependencies, tier 3). The main gap is licensing: there is no LICENSE file and the XML declares `<license>Slicer</license>`, which is not a distribution grant; the README also has no license statement. Soundness issues are ordinary bugs (label-0 assumption, no ROI validation, divide-by-zero producing a misleading "SNR = ERROR", unused variables, stale documentation URL).
Not checked: The exact source revision: the catalog entry pins scm_revision 'master' (a moving branch), so the reviewed content is the snapshot provided for commit b1693e2175f6c33184ab078e70ccb5f9dd82cb69; I could not confirm that this commit is the current tip of master.; Binary files (SNRFormula.png, SNRMeasurement.png, SNRRegions.png) were not inspected for embedded content.; The ExternalData objects referenced by the .md5 sidecars (CTHeadAxial.nhdr/raw.gz, SNRMeasurementTest.nhdr/raw) were not downloaded, so the test data content and provenance are unverified.; No build or test run was possible; compilation against current Slicer/ITK versions and the ExternalData test result are unverified.; Repository-level metadata (GitHub topics, releases, maintenance activity) was not accessible.
Questions for the author: Which license applies to this extension? Please add a LICENSE file and make the <license> field in SNRMeasurement.xml match it.; Should the module fail loudly (EXIT_FAILURE with a message) when the ROI is empty or the noise standard deviation is zero, instead of writing "SNR = ERROR" and exiting successfully?; Is the ROI expected to always contain a background label 0? If not, the label-0 skipping logic at SNRMeasurement.cxx:135-136 needs to change.

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
SNRMeasurement is a well-structured C++ CLI extension for 3D Slicer that calculates image SNR using the difference image method. Static analysis of its source code, CMake configuration, and metadata shows adherence to Slicer development guidelines, proper ITK usage, robust error handling, and complete documentation and testing. There are no safety, packaging, or environmental concerns. 🟢 Recommend merge
Not checked: Testing execution against a live Slicer build (verified via static inspection of CMake and C++ source code).

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
The repository contains no LICENSE file. The only license statement is `<license>Slicer</license>` in the CLI XML, which is not a distribution grant. The C++ code has a real numerical bug: std::accumulate with an int initial value truncates the ROI sums to integers, so the reported SNR is wrong. The entry also tracks the moving `master` branch and has no source-level tests with real assertions. I could not build or run anything, so the numeric impact is inferred from the code. Overall: needs fixes.
Not checked: Did not build the module or run the ExternalData test; the truncation impact is inferred from the C++ semantics of std::accumulate with an int initial value.; Baseline and input data (Data/Baseline, Data/Input) were listed but not readable in this review, so their content and provenance are unverified.; Did not verify that the scm_url repository and the 'master' revision exist or match the reviewed source.; Did not inspect the README image assets beyond their listing; they are binary files that appear to be screenshots or icons.

