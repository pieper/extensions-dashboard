# AI review: SegmentationAidedRegistration

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/gaoyi/SegmentationAidedRegistration.git at commit `21824aee103404753bcff3c3e2fcd1126401abca`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-05T02:51:31Z; cost $0.03

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | ok | ok | ok |
| packaging | concern | ok | concern |
| license | concern | ok | concern |
| soundness | concern | ok | concern |
| utility | minor | ok | concern |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: A Slicer CLI (C++/ITK) module that registers a moving grayscale volume to a fixed one using a user-supplied binary segmentation of each: an affine MSE registration on the segmented (cropped) regions followed by demons deformable registration, optionally restricted to the segmented ROI. It targets researchers doing image registration where a segmentation is available to guide the alignment.
- **flash-lite**: SegmentationAidedRegistration is a C++ Slicer CLI module that performs image registration with the aid of segmentations so that segmented regions have a close match.
- **haiku**: A C++ command-line module (SegmentationAidedRegistration) that affinely registers a moving grayscale volume to a fixed one using segmentation masks as guidance, then refines with ITK Demons registration. It is intended for Slicer users doing segmentation-aided MRI registration, built as a CLI extension in the Registration category.

## Disagreements (start here)

### D1. Default (local) mode writes the result in the cropped segmentation ROI, not in the fixed-image space
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`SegmentationAidedRegistration/SegmentationAidedRegistration.cxx:74`](https://github.com/gaoyi/SegmentationAidedRegistration/blob/21824aee103404753bcff3c3e2fcd1126401abca/SegmentationAidedRegistration/SegmentationAidedRegistration.cxx#L74): In the default branch (`deformableRegistrationLocally` defaults to true, XML line 51) the moving MRI is resampled onto `preEndo` - a region cropped to the nonzero segmentation plus 1/5 margin - and the final output is also warped onto `preEndo`. The node the user receives as 'Registered and warped Moving Grayscale-image' therefore has the geometry/size of a small cropped ROI, with fillInValue 0 outside it, instead of the fixed image's geometry. A user comparing it to the fixed image, or reusing it downstream, gets an apparently valid but truncated volume with no warning.
  ```
      ImageType::Pointer postToPreMRIAffine = gth818n::transformImage<ImageType, ImageType>(trans, postMRIFull, preEndo, fillInValue);
  ```
  Suggestion: Warp into the fixed-image reference (`preMRIFull`) using the composed affine+demons field restricted to the ROI, or clearly label/document the output as ROI-cropped (e.g. write both a full-volume and an ROI result).

### D2. Geometry mismatches between the paired grayscale/segmentation inputs only print to stderr and processing continues
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`SegmentationAidedRegistration/SegmentationAidedRegistration.cxx:33`](https://github.com/gaoyi/SegmentationAidedRegistration/blob/21824aee103404753bcff3c3e2fcd1126401abca/SegmentationAidedRegistration/SegmentationAidedRegistration.cxx#L33): Only the largest possible region is compared (origin, spacing and direction are not), and even on mismatch no exit status is set and no error is returned - the program keeps registering and writes an output volume. A user who loads the wrong segmentation or an image with a different orientation silently receives a meaningless 'registered' volume presented as a valid result, which is exactly the kind of silent wrong output that matters for registration used in analysis.
  ```
    if (preMRIFull->GetLargestPossibleRegion() != preEndoFull->GetLargestPossibleRegion() )
      {
        std::cerr<<"Error: 1st grayscale-binary pair should have the same region.\n";
      }
  ```
  Suggestion: Compare full geometry (origin/spacing/direction/size) and return a non-zero exit status (or throw an itk exception reported through the CLI) instead of continuing; validate both pairs.
- **haiku** (minor, high confidence, quote verified) [`SegmentationAidedRegistration/SegmentationAidedRegistration.cxx:33`](https://github.com/gaoyi/SegmentationAidedRegistration/blob/21824aee103404753bcff3c3e2fcd1126401abca/SegmentationAidedRegistration/SegmentationAidedRegistration.cxx#L33): If the grayscale and binary volumes differ in region, the code prints an error but still runs registration and writes output, which may yield silently wrong results or an ITK exception. Errors should stop execution with a clear message.
  ```
  if (preMRIFull->GetLargestPossibleRegion() != preEndoFull->GetLargestPossibleRegion() )
    {
      std::cerr<<"Error: 1st grayscale-binary pair should have the same region.\n";
  ```
  Suggestion: Return a non-zero exit code after reporting the error.

### D3. No license text in the repository; only a `<license>Slicer</license>` placeholder
partial; category license; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`SegmentationAidedRegistration/SegmentationAidedRegistration.xml:8`](https://github.com/gaoyi/SegmentationAidedRegistration/blob/21824aee103404753bcff3c3e2fcd1126401abca/SegmentationAidedRegistration/SegmentationAidedRegistration.xml#L8): The repository (as listed in this submission) contains no LICENSE/COPYING file and no copyright headers in the C++ sources; the single word 'Slicer' in the CLI description is the only license statement. Distribution permission for the extension is therefore not evidenced in the source repository itself, and users/packagers cannot tell which terms apply. No bundled third-party binaries, weights or datasets were found (test data are only ExternalData .md5 references), so nothing else needs clearing.
  ```
      <license>Slicer</license>
  ```
  Suggestion: Add an explicit LICENSE file (e.g. the Slicer BSD-3-Clause license) to the repository and reference its name/version in the `<license>` field.
- **haiku** (major, high confidence, quote verified) [`SegmentationAidedRegistration/SegmentationAidedRegistration.xml:8`](https://github.com/gaoyi/SegmentationAidedRegistration/blob/21824aee103404753bcff3c3e2fcd1126401abca/SegmentationAidedRegistration/SegmentationAidedRegistration.xml#L8): The repository file listing has no LICENSE/COPYING file. SegmentationAidedRegistration.xml declares '<license>Slicer</license>' without a license text or link. Users and the index cannot verify that redistribution of the extension and its bundled ITK-derived headers is permitted. Adding an explicit license file with terms is needed.
  ```
  <license>Slicer</license>
  ```
  Suggestion: Add a LICENSE file to the source repository with explicit terms and reference it from the XML and the .s4ext.

### D4. Registered test does not match the CLI interface
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (minor, high confidence, quote verified) [`SegmentationAidedRegistration/Testing/Cxx/CMakeLists.txt:16`](https://github.com/gaoyi/SegmentationAidedRegistration/blob/21824aee103404753bcff3c3e2fcd1126401abca/SegmentationAidedRegistration/Testing/Cxx/CMakeLists.txt#L16): The module's parameter list (SegmentationAidedRegistration.xml lines 11-64) has no `sigma` parameter, so the generated CLI parser rejects `--sigma 2.5`; the test also passes only two positional arguments, mapping a scalar CT head volume to the `preEndoFileName` label input and supplying no moving image or output at all. The test therefore appears copy-pasted from another module and provides no actual regression coverage of this extension. Non-blocking per index policy, but it means CI green/red on this extension is uninformative.
  ```
  ExternalData_add_test(${CLP}Data NAME ${testname} COMMAND ${SEM_LAUNCH_COMMAND} $<TARGET_FILE:${CLP}Test>
    --compare DATA{${BASELINE}/${CLP}Test.nhdr,${CLP}Test.raw}
    ${TEMP}/${CLP}Test.nhdr
    ModuleEntryPoint
    --sigma 2.5 DATA{${INPUT}/CTHeadAxial.nhdr,CTHeadAxial.raw.gz} ${TEMP}/${CLP}Test.nhdr
  ```
  Suggestion: Rewrite the test invocation with the four real input volumes (two grayscale + two binary), an output path, and matching baseline data; or drop the test target until it can be made to pass.
- **haiku** (major, high confidence, quote verified) [`SegmentationAidedRegistration/Testing/Cxx/CMakeLists.txt:20`](https://github.com/gaoyi/SegmentationAidedRegistration/blob/21824aee103404753bcff3c3e2fcd1126401abca/SegmentationAidedRegistration/Testing/Cxx/CMakeLists.txt#L20): The test invokes the module with '--sigma 2.5' and only two positional paths, but the XML defines no 'sigma' parameter and requires four image inputs and one output. The ExternalData test will fail or test nothing, so the test suite gives no regression protection.
  ```
  --sigma 2.5 DATA{${INPUT}/CTHeadAxial.nhdr,CTHeadAxial.raw.gz} ${TEMP}/${CLP}Test.nhdr
  ```
  Suggestion: Rewrite the test to pass the four inputs and the output parameter, and remove the unknown --sigma flag. Also make SegmentationAidedRegistrationTest.cxx implement the test function, since the shown file only fills the function map.

### D5. cmake_minimum_required(VERSION 2.8.9) breaks configuration with modern CMake
single; category packaging; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote verified) [`CMakeLists.txt:1`](https://github.com/gaoyi/SegmentationAidedRegistration/blob/21824aee103404753bcff3c3e2fcd1126401abca/CMakeLists.txt#L1): CMake 4.x removes compatibility with versions < 3.5 and fails with 'Compatibility with CMake < 3.5 has been removed' unless CMAKE_POLICY_VERSION_MINIMUM is set. Since the extension is built from this top-level CMakeLists.txt by the extension build system, the entry risks not configuring at all on current toolchains. I could not build here, so this is a reasoned risk rather than an observed failure.
  ```
  cmake_minimum_required(VERSION 2.8.9)
  ```
  Suggestion: Raise the minimum to a supported version (e.g. `cmake_minimum_required(VERSION 3.16...3.31)`).

### D6. Rating of packaging
rating dispute; category packaging; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D7. Rating of license
rating dispute; category license; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D8. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D9. Rating of utility
rating dispute; category utility; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: minor (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern


## Findings from some reviewers

### Catalog revision is a moving branch while the source metadata pins a different commit
minor; packaging; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`SegmentationAidedRegistration.s4ext:8`](https://github.com/gaoyi/SegmentationAidedRegistration/blob/21824aee103404753bcff3c3e2fcd1126401abca/SegmentationAidedRegistration.s4ext#L8): The catalog entry builds `scm_revision: "master"` while the in-repo .s4ext pins b923d12 (and uses a git:// URL). Branch tracking is permitted, but the stale .s4ext misleads anyone building the extension manually; I could not resolve either revision.
  ```
  scm git
  scmurl git://github.com/gaoyi/SegmentationAidedRegistration.git
  scmrevision b923d122bc4e1eb8ea74887153152c4bfdabe33c
  ```
  Suggestion: Update or remove the legacy .s4ext so it does not contradict the catalog entry.
- **haiku** (minor, medium confidence, quote verified) [`SegmentationAidedRegistration.s4ext:9`](https://github.com/gaoyi/SegmentationAidedRegistration/blob/21824aee103404753bcff3c3e2fcd1126401abca/SegmentationAidedRegistration.s4ext#L9): The catalog entry uses scm_revision 'master', which can change without review. The .s4ext in the repository pins commit b923d122bc4e1eb8ea74887153152c4bfdabe33c, and the entry's scm_url uses https while the .s4ext uses the obsolete git:// protocol. Reviewed source is therefore not tied to a fixed revision.
  ```
  scmurl git://github.com/gaoyi/SegmentationAidedRegistration.git
  scmrevision b923d122bc4e1eb8ea74887153152c4bfdabe33c
  ```
  Suggestion: Pin scm_revision to a specific commit hash in the catalog entry and drop or update the legacy .s4ext file.

### Failure paths abort the process (raise(SIGABRT)/exit(-1)/abort) instead of reporting an ITK/CLI error
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`SegmentationAidedRegistration/lib/utilities.hxx:43`](https://github.com/gaoyi/SegmentationAidedRegistration/blob/21824aee103404753bcff3c3e2fcd1126401abca/SegmentationAidedRegistration/lib/utilities.hxx#L43): readImage/writeImage/readImageSeries raise SIGABRT (and reg_3d_affine_mse.hxx line 144 calls exit(-1), writeVectorImage calls abort()). After a caught exception readImage even returns an uninitialized/null image pointer. A crash of the CLI is reported by Slicer as a generic failure with no useful message, and an unreadable or missing input file yields an abort rather than a clear error dialog; the same pattern exists at lines 70-75, 131-136, 170-172.
  ```
    catch ( itk::ExceptionObject &err)
      {
        std::cerr<< "ExceptionObject caught !" << std::endl;
        std::cerr<< err << std::endl;
        raise(SIGABRT);
      }
  ```
  Suggestion: Let the exception propagate out of main or catch it in main and print the ITK error message before returning non-zero; remove the signal/abort calls.
- **haiku** (minor, high confidence, quote verified) [`SegmentationAidedRegistration/lib/reg_3d_affine_mse.hxx:140`](https://github.com/gaoyi/SegmentationAidedRegistration/blob/21824aee103404753bcff3c3e2fcd1126401abca/SegmentationAidedRegistration/lib/reg_3d_affine_mse.hxx#L140): readImage and writeImage call raise(SIGABRT) on error, and the affine registration calls exit(-1). This kills the whole host process when the module is run in-process, and the caller gets no exception to handle or report.
  ```
  catch( itk::ExceptionObject & err )
          {
            std::cerr << "ExceptionObject caught !" << std::endl;
            std::cerr << err << std::endl;
            exit(-1);
  ```
  Suggestion: Propagate errors to main() and return a non-zero exit status instead of exit/abort.

### Module appears under 'Examples' and the extension ships no in-repo documentation
minor; utility; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`SegmentationAidedRegistration/SegmentationAidedRegistration.xml:3`](https://github.com/gaoyi/SegmentationAidedRegistration/blob/21824aee103404753bcff3c3e2fcd1126401abca/SegmentationAidedRegistration/SegmentationAidedRegistration.xml#L3): The catalog/s4ext category is Registration but the XML category is Examples, so the module is listed in the wrong module-menu group; there is no README, no tutorial and no sample data in the repository, and the only documentation link is a Slicer wiki nightly URL I could not verify. Nothing tells the user that the binary inputs must be 0/1 label maps in the same geometry as their grayscale partner, which is the main precondition for a sensible result. There is also no statement on research use only.
  ```
      <category>Examples</category>
      <title>SegmentationAidedRegistration</title>
      <description><![CDATA[Performe the registration with the aid from segmentation so that the segmented regions have close match.]]></description>
  ```
  Suggestion: Set the XML category to Registration, add a short README with usage/preconditions and a research-use disclaimer, and link working documentation.
- **haiku** (minor, high confidence, quote verified) [`SegmentationAidedRegistration/SegmentationAidedRegistration.xml:3`](https://github.com/gaoyi/SegmentationAidedRegistration/blob/21824aee103404753bcff3c3e2fcd1126401abca/SegmentationAidedRegistration/SegmentationAidedRegistration.xml#L3): The XML sets category 'Examples' while the catalog and CMake use 'Registration'. The homepage and documentation URLs point to the legacy slicerWiki Nightly page. Users may find the module in the wrong menu or lack current docs.
  ```
  <category>Examples</category>
      <title>SegmentationAidedRegistration</title>
  ```
  Suggestion: Align the XML category with 'Registration' and update the documentation URL.

### ROI computation is off by one and clamps to index 0 instead of the image's real start index
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`SegmentationAidedRegistration/lib/utilities.hxx:410`](https://github.com/gaoyi/SegmentationAidedRegistration/blob/21824aee103404753bcff3c3e2fcd1126401abca/SegmentationAidedRegistration/lib/utilities.hxx#L410): The size should be (max - min + 1); as written the computed region excludes the outermost nonzero voxel along each axis, so the segmentation used for the affine registration is slightly smaller than the actual object. Additionally enlargeNonZeroRegion clamps with `std::max(0l, ...)` (lines 457-459), which is wrong for images whose buffered region does not start at index 0 (e.g. a loaded ROI).
  ```
      imageSize_t size;
      size[0] = maxX - minX;
      size[1] = maxY - minY;
      size[2] = maxZ - minZ;
  ```
  Suggestion: Use max-min+1 and clamp against `entireRegion.GetIndex()`; add a unit test for computeNonZeroRegion/enlargeNonZeroRegion.
- **haiku** (minor, medium confidence, quote verified) [`SegmentationAidedRegistration/lib/utilities.hxx:411`](https://github.com/gaoyi/SegmentationAidedRegistration/blob/21824aee103404753bcff3c3e2fcd1126401abca/SegmentationAidedRegistration/lib/utilities.hxx#L411): computeNonZeroRegion sets size to max - min, which omits the last voxel. The crop can drop the outermost non-zero voxel of the mask before enlargement, so the bounding box may be too small when the margin is zero.
  ```
  size[0] = maxX - minX;
          size[1] = maxY - minY;
          size[2] = maxZ - minZ;
  ```
  Suggestion: Use maxX - minX + 1 (and the same for Y and Z), and check the result against a test.

### Dead and debug code left in the library headers
info; soundness; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`SegmentationAidedRegistration/lib/utilities.hxx:466`](https://github.com/gaoyi/SegmentationAidedRegistration/blob/21824aee103404753bcff3c3e2fcd1126401abca/SegmentationAidedRegistration/lib/utilities.hxx#L466): Several helpers (antiExtractROI, writeVectorImage, postProcessProbabilityMap, binarilizeImage, readTextLineToListOfString) are never used by the CLI, and commented-out debug blocks remain (also lines 214-217, 528-537, 119-121 in transformImage.hxx). Harmless but increases the audit surface; antiExtractROI's iterator loop would overrun if roiRegion is smaller than roiImg, which matters if anyone reuses it.
  ```
  /**********************************************************************************
  {
    //tst
    std::cout<<"\t\t start =    "<<start<<std::endl<<std::flush;
  ```
  Suggestion: Remove unused helpers and debug blocks, or add assertions where the ROI sizes must match.

### Deprecated ITK registration API and possible missing <fstream> include
info; soundness; raised by deepseek
- **deepseek** (info, low confidence, quote verified, other lines) [`SegmentationAidedRegistration/lib/reg_3d_affine_mse.hxx:43`](https://github.com/gaoyi/SegmentationAidedRegistration/blob/21824aee103404753bcff3c3e2fcd1126401abca/SegmentationAidedRegistration/lib/reg_3d_affine_mse.hxx#L43): The code relies on ITK v3-era registration classes (`itk::ImageRegistrationMethod`, `MeanSquaresImageToImageMetric`, `GetLastTransformParameters`) that are deprecated in ITK 5 and print deprecation warnings or may disappear; utilities.hxx line 158 uses std::ifstream without any explicit <fstream> include (only <csignal> is included), which can fail to compile with stricter standard libraries. I could not build here to confirm.
  ```
    typedef itk::RegularStepGradientDescentOptimizer OptimizerType;
    typedef itk::MeanSquaresImageToImageMetric< fix_image_t, moving_image_t >  MetricType;
    typedef itk::LinearInterpolateImageFunction< moving_image_t, double >    InterpolatorType;
    typedef itk::ImageRegistrationMethod< fix_image_t, moving_image_t >    RegistrationType;
  ```
  Suggestion: Port to itk::ImageRegistrationMethodv4 or ITKv4 metrics, and add the missing standard headers explicitly.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Small, self-contained ITK CLI extension with no Python, no network access, no downloads and no data leaving the machine; the C++ sources are readable and contain no obfuscation or reviewer-directed text. The main problems are quality/robustness rather than safety: the default "local" mode writes an output volume whose geometry is the cropped segmentation ROI rather than the fixed image, geometry mismatches between paired inputs are only printed to stderr and execution continues, the shipped test is copy-pasted from another module and cannot pass, and no license text exists in the repository beyond a `<license>Slicer</license>` placeholder. `cmake_minimum_required(VERSION 2.8.9)` also risks configure failure on modern CMake.
Not checked: Could not resolve https://github.com/gaoyi/SegmentationAidedRegistration.git at commit 21824aee103404753bcff3c3e2fcd1126401abca or branch master (no network); the code shown in this submission was reviewed but its correspondence to that exact revision is unverified.; Could not build the extension, so the CMake 2.8.9 / ITK deprecation issues are reasoned risks, not observed build results.; Could not verify that ${ITK_LIBRARIES} is populated in the Slicer extension build context, nor that the ExternalData objects referenced by the four .md5 files are still hosted and retrievable.; Could not open the Slicer wiki documentation, icon and screenshot URLs, nor the binary SegmentationAidedRegistration.png.; No git history / commit dates available, so maintenance activity and the age of the code relative to current Slicer/ITK could not be assessed.; No CI reports or build logs for this extension were available.
Questions for the author: Is the intended output of the default (local) mode a full fixed-image-space volume or a cropped ROI? Please clarify and make the written output consistent with the description.; Which license applies to the extension, and can a LICENSE file be added to the repository?; Can the shipped test be fixed to use the module's real four inputs and an output path (the current invocation passes --sigma, which the module does not define)?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
SegmentationAidedRegistration is a C++ Slicer CLI extension that performs registration with the aid of segmentations. The code is structured properly using ITK and Slicer build macros, includes C++ tests, has valid metadata, and poses no safety, packaging, or environment concerns. Recommend merge.
Not checked: Full runtime behavior inside 3D Slicer due to lack of a running Slicer instance in this review environment.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I reviewed the catalog entry, the .s4ext file, CMake files, the CLI entry point and the ITK library headers from the files provided. I found no malicious or network behavior and no Python environment changes. The main problems are unclear distribution terms (no LICENSE file; the XML only says "Slicer"), a test that does not match the CLI interface, and a catalog entry pinned to a branch while the .s4ext pins a different commit. Error handling calls abort/exit inside library code. I could not fetch the source repository, so these findings rest on the snapshot shown here.
Not checked: The source repository at 'master' or commit b923d122... was not fetched; the review relies on the snapshot provided.; The Data/Input and Data/Baseline contents (ExternalData .sha512 files) were not inspected, so test data provenance and hashes are unverified.; Whether SEMMacroBuildCLI provides the ${CLP}Lib target used by the test CMake was not verified.; The CI build and test results were not available.; The PNG icon and the screenshot URLs were not checked.; No ITK or Slicer version compatibility was verified; the code uses old ITK APIs (e.g. itkNewMacro, ImageRegistrationMethod) that may not build on current Slicer.

