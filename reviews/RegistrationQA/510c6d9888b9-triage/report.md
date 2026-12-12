# AI review: RegistrationQA

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/gsi-biomotion/SlicerRegistrationQA.git at commit `510c6d9888b9beea0cfc5be786a6b03f11657276`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-04T20:02:23Z; cost $0.05

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | minor |
| environment | ok | ok | ok |
| packaging | minor | ok | minor |
| license | ok | ok | ok |
| soundness | concern | ok | concern |
| utility | minor | ok | minor |
| **overall** | minor issues | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: RegistrationQA is a 3D Slicer extension (C++ loadable module plus three CLI modules and one scripted module) that lets radiotherapy/imaging users assess the quality of image registrations: overlay/flicker/checkerboard inspection, absolute difference, fiducial distance, contour (Dice/Hausdorff) measures, Jacobian determinant and inverse consistency, with results collected in a table and screenshots saved for documentation. It is aimed at researchers and clinicians doing deformable image registration QA, and depends on SlicerRT.
- **flash-lite**: RegistrationQA is a 3D Slicer extension providing tools and quality assurance metrics (such as Jacobian determinant filters, inverse consistency error analysis, absolute difference calculation, and subject hierarchy organization) for evaluating image registrations.
- **haiku**: RegistrationQA is a Slicer extension (C++ Qt module, CLI tools, subject-hierarchy plugin, and one scripted helper module) for quality assurance of image registrations, such as absolute difference, Jacobian determinant, inverse consistency, and fiducial/contour measures. It is aimed at medical physics and radiotherapy researchers who compare deformable registrations.

## Disagreements (start here)

### D1. Scripted module uses Python 2 APIs and legacy hardcoded HTTP download
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (minor, high confidence, quote verified) [`CreateRegistrationHierarchy/CreateRegistrationHierarchy.py:725`](https://github.com/gsi-biomotion/SlicerRegistrationQA/blob/510c6d9888b9beea0cfc5be786a6b03f11657276/CreateRegistrationHierarchy/CreateRegistrationHierarchy.py#L725): The test uses urllib.urlretrieve (removed in Python 3, which current Slicer uses) and then asserts logic.hasImageData(volumeNode), but CreateRegistrationHierarchyLogic defines no hasImageData method. The module's self-test therefore cannot pass on any supported Slicer version, so it provides no regression protection.
  ```
        import urllib
        downloads = (
            ('http://slicer.kitware.com/midas3/download?items=5767', 'FA.nrrd', slicer.util.loadVolume),
            )
  ```
  Suggestion: Use slicer.util.downloadFile/urllib.request and assert on real logic behaviour (e.g. that the hierarchy items were created).
- **haiku** (major, high confidence, quote partly verified) [`CreateRegistrationHierarchy/CreateRegistrationHierarchy.py:727`](https://github.com/gsi-biomotion/SlicerRegistrationQA/blob/510c6d9888b9beea0cfc5be786a6b03f11657276/CreateRegistrationHierarchy/CreateRegistrationHierarchy.py#L727): The shipped CreateRegistrationHierarchy.py calls urllib.urlretrieve, which does not exist in Python 3 (Slicer 5 runtime), and fetches test data over plain HTTP from a legacy Midas URL. If the self-test runs, it downloads and loads an unverified file from an unencrypted endpoint; on current Slicer the module's test will fail and the module's Python code may not load cleanly.
  ```
  ('http://slicer.kitware.com/midas3/download?items=5767', 'FA.nrrd', slicer.util.loadVolume),
   urllib.urlretrieve(url, filePath)
  ```
  Suggestion: Port to urllib.request.urlretrieve, use https and a pinned checksum, or use SampleData / the Slicer download utilities; remove the legacy-URL fetch from the module file.

### D2. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern


## Findings from some reviewers

### CLI longflags are malformed and duplicated
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`JacobianFilter/JacobianFilter.xml:44`](https://github.com/gsi-biomotion/SlicerRegistrationQA/blob/510c6d9888b9beea0cfc5be786a6b03f11657276/JacobianFilter/JacobianFilter.xml#L44): The longflag includes a leading '--' and is a copy-paste of an unrelated parameter name; InverseConsistency.xml:47 uses the same '--enablestage0' for its 'normalize' option. Generated command lines therefore do not match the documented option names, making the log-Jacobian and normalize options awkward or impossible to set from the CLI/scripting interface.
  ```
        <boolean>
          <name>enable_log</name>
          <label>Calculate logarithm of Jacobian?</label>
          <default>false</default>
          <longflag>--enablestage0</longflag>
  ```
  Suggestion: Use plain longflags such as 'enable_log' and 'normalize'.

### Committed .svn metadata with copies of SlicerRT sources
minor; packaging; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`RegistrationQA/SubjectHierarchyPlugins/.svn/entries:5`](https://github.com/gsi-biomotion/SlicerRegistrationQA/blob/510c6d9888b9beea0cfc5be786a6b03f11657276/RegistrationQA/SubjectHierarchyPlugins/.svn/entries#L5): Subversion working-copy metadata (including .svn/text-base copies of SlicerRT plugin sources and icons) is committed in three directories. It is dead weight in the source package and in the extension build, and it makes the provenance of the copied SlicerRT files harder to audit.
  ```
  https://subversion.assembla.com/svn/slicerrt/trunk/SlicerRt/src/DicomRtImportExport/SubjectHierarchyPlugins
  https://subversion.assembla.com/svn/slicerrt
  ```
  Suggestion: Remove the .svn directories from the repository.
- **haiku** (minor, high confidence, quote verified) [`RegistrationQA/SubjectHierarchyPlugins/.svn/entries:5`](https://github.com/gsi-biomotion/SlicerRegistrationQA/blob/510c6d9888b9beea0cfc5be786a6b03f11657276/RegistrationQA/SubjectHierarchyPlugins/.svn/entries#L5): Several .svn directories (from an old Subversion checkout of SlicerRT sources) are committed, and a 1.3 MB PDF plus a 3 MB DOCX introduction are in the repo. This bloats the source and leaks old upstream paths and URLs; SVN text-base copies may also carry third-party license headers not reflected in LICENSE.
  ```
  https://subversion.assembla.com/svn/slicerrt/trunk/SlicerRt/src/DicomRtImportExport/SubjectHierarchyPlugins
  ```
  Suggestion: Remove .svn directories from the repository; host the large introduction document externally or via release assets.

### Exceptions caught by value and reported through error label only
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`RegistrationQA/qSlicerRegistrationQAModuleWidget.cxx:732`](https://github.com/gsi-biomotion/SlicerRegistrationQA/blob/510c6d9888b9beea0cfc5be786a6b03f11657276/RegistrationQA/qSlicerRegistrationQAModuleWidget.cxx#L732): catch (std::runtime_error e) catches by value (slicing and copying) and the functions called (SaveScreenshot) use vtkErrorMacro and return without throwing, so the catch blocks are effectively dead and failures are not reported to the user.
  ```
  try {
   d->logic()->SaveScreenshot(text.toLatin1().constData());
   } catch (std::runtime_error e) {
  ```
  Suggestion: Check the return status from logic calls and surface errors via the StillErrorLabel; catch by const reference if exceptions are actually thrown.

### Hard-coded developer paths in the hierarchy templates
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`CreateRegistrationHierarchy/CreateRegistrationHierarchy.py:766`](https://github.com/gsi-biomotion/SlicerRegistrationQA/blob/510c6d9888b9beea0cfc5be786a6b03f11657276/CreateRegistrationHierarchy/CreateRegistrationHierarchy.py#L766): The 'FC', '4DCT', 'SingleFC', 'Example' and 'MDACC' templates all point at the author's private filesystem (/u/kanderle/..., /u/motion/...). A user selecting a template gets unusable paths and must overwrite every field; the documentation acknowledges this ('you should modify it to serve your needs'), but shipping personal paths is confusing and leaks the author's directory layout.
  ```
             patientDirectory = '/u/kanderle/AIXd/Data/FC/' + patName + '/'
  ```
  Suggestion: Ship templates with empty or relative paths, or derive them from a user-selected base directory.
- **haiku** (minor, high confidence, quote verified) [`CreateRegistrationHierarchy/CreateRegistrationHierarchy.py:783`](https://github.com/gsi-biomotion/SlicerRegistrationQA/blob/510c6d9888b9beea0cfc5be786a6b03f11657276/CreateRegistrationHierarchy/CreateRegistrationHierarchy.py#L783): createFromTemplate sets paths under /u/kanderle/ and /u/motion/ (lab-specific filesystem layouts). Selecting a template in the UI points the hierarchy at non-existent paths on other machines, and the code silently prints errors instead of informing the user.
  ```
  patientDirectory = '/u/kanderle/Documents/' + patName + '/'
  ```
  Suggestion: Remove developer-specific templates or make them configurable; report missing directories to the user through the GUI.

### Module help text is a TODO list
minor; utility; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`RegistrationQA/qSlicerRegistrationQAModule.cxx:75`](https://github.com/gsi-biomotion/SlicerRegistrationQA/blob/510c6d9888b9beea0cfc5be786a6b03f11657276/RegistrationQA/qSlicerRegistrationQAModule.cxx#L75): The module's helpText returns a TODO list rather than usage guidance, so users opening the module help get no description of how to run the QA checks.
  ```
  return "TODO:\n-FalseColour\n-Flicker\n-Checkerboard\n-Movie\n-CURL\n-Jacobian\n-InverseConsistencyError";
  ```
  Suggestion: Replace with real help text and link to the wiki or Documentation.md.

### Movie loop runs on the GUI thread with processEvents()
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`RegistrationQA/Logic/vtkSlicerRegistrationQALogic.cxx:945`](https://github.com/gsi-biomotion/SlicerRegistrationQA/blob/510c6d9888b9beea0cfc5be786a6b03f11657276/RegistrationQA/Logic/vtkSlicerRegistrationQALogic.cxx#L945): The slice-scrolling loop spins inside the logic call and pumps the event loop with qSlicerApplication::application()->processEvents() (line 995). This re-enters the GUI from inside a slot, so the user can trigger other module actions (including stopping/restarting the movie or changing the scene) while the loop is running, which can leave stale node pointers in use.
  ```
      while(pNode->GetMovieRun() && foundSlice) {
  ```
  Suggestion: Drive the animation from a QTimer in the widget instead of a blocking loop with processEvents().

### Null dereferences before validity checks in the logic
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote partly verified) [`RegistrationQA/Logic/vtkSlicerRegistrationQALogic.cxx:743`](https://github.com/gsi-biomotion/SlicerRegistrationQA/blob/510c6d9888b9beea0cfc5be786a6b03f11657276/RegistrationQA/Logic/vtkSlicerRegistrationQALogic.cxx#L743): FalseColor() dereferences referenceVolume at line 743 before the null check at line 765, so clicking the overlay/contrast-colour button with no reference image assigned crashes Slicer instead of reporting an error. Similar patterns exist in Movie() (pNode dereferenced at line 889 after the null check, and scn->GetBackgroundVolumeID() at line 936 where scn may be NULL) and in CalculateRegQAFrom (absoluteDiffVolume->GetScalarVolumeDisplayNode() at line 389 without a null check).
  ```
          referenceVolumeDisplayNode = referenceVolume->GetScalarVolumeDisplayNode();
  ...
  	if (!referenceVolume || !foregroundVolume) {
  ```
  Suggestion: Move the null checks to the top of each function and report missing inputs with vtkErrorMacro before touching nodes.

### Possible null dereference of registration QA node in widget handlers
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified, other lines) [`RegistrationQA/qSlicerRegistrationQAModuleWidget.cxx:145`](https://github.com/gsi-biomotion/SlicerRegistrationQA/blob/510c6d9888b9beea0cfc5be786a6b03f11657276/RegistrationQA/qSlicerRegistrationQAModuleWidget.cxx#L145): pNode is obtained from the logic and dereferenced without a null check before GetOutputDirectory() in the screenshot and output-file handlers; if no node is selected, the module crashes instead of showing an error.
  ```
  vtkMRMLRegistrationQANode* pNode = d->logic()->GetRegistrationQANode();
  
   if (! pNode->GetOutputDirectory() ) {
  ```
  Suggestion: Check pNode for NULL and return early with a message to the user, as the other handlers in this file do.

### Unbounded sprintf into fixed 512-byte buffer when saving screenshots
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`RegistrationQA/Logic/vtkSlicerRegistrationQALogic.cxx:335`](https://github.com/gsi-biomotion/SlicerRegistrationQA/blob/510c6d9888b9beea0cfc5be786a6b03f11657276/RegistrationQA/Logic/vtkSlicerRegistrationQALogic.cxx#L335): The output directory comes from a user-chosen folder (qSlicerRegistrationQAModuleWidget.cxx:510, QFileDialog::getExistingDirectory) and is concatenated with sprintf into a 512-byte stack buffer with no length check. A deep directory path (easily >500 characters on Windows or with long network paths) overflows the stack and can crash or corrupt Slicer while the user is saving QA documentation.
  ```
  	char fileName[512];
  	sprintf(fileName, "%s/%s.png", directory.c_str(), outSS.c_str());
  ```
  Suggestion: Use std::string concatenation or snprintf with sizeof(fileName), or better, build the path with QDir/QFileInfo and pass it as a std::string.
- **haiku** (minor, high confidence, quote verified) [`RegistrationQA/Logic/vtkSlicerRegistrationQALogic.cxx:335`](https://github.com/gsi-biomotion/SlicerRegistrationQA/blob/510c6d9888b9beea0cfc5be786a6b03f11657276/RegistrationQA/Logic/vtkSlicerRegistrationQALogic.cxx#L335): The output file name is built with sprintf into a 512-byte stack buffer from a user-chosen directory path. A long output directory path overflows the buffer, which is undefined behavior and a potential crash.
  ```
  char fileName[512];
   sprintf(fileName, "%s/%s.png", directory.c_str(), outSS.c_str());
  ```
  Suggestion: Use std::string concatenation (or snprintf with sizeof) and pass fileName.c_str() to fileParameters.

### Undefined names in checkDirqaFile make that code path raise NameError
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`CreateRegistrationHierarchy/CreateRegistrationHierarchy.py:612`](https://github.com/gsi-biomotion/SlicerRegistrationQA/blob/510c6d9888b9beea0cfc5be786a6b03f11657276/CreateRegistrationHierarchy/CreateRegistrationHierarchy.py#L612): INVVECTOR_FIELD and INVABSOLUTEDIFFERENCE are never defined in the module, so any call to checkDirqaFile raises NameError. The call site is currently commented out (line 493-494), so the failure is latent, but the DIRQA-file import feature advertised in the documentation cannot work.
  ```
        checks = [VECTOR_FIELD, INVVECTOR_FIELD,NAME_INVCONSIST, NAME_JACOBIAN,
                  NAME_INVJACOBIAN, ABSOLUTEDIFFERENCE, INVABSOLUTEDIFFERENCE, NAME_DEFABS,
  ```
  Suggestion: Define the missing constants (or remove the dead function) and re-enable the call if the feature is intended to work.

### Wrong pixel type in the USHORT branch of AbsoluteDifference
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`AbsoluteDifference/AbsoluteDifference.cxx:194`](https://github.com/gsi-biomotion/SlicerRegistrationQA/blob/510c6d9888b9beea0cfc5be786a6b03f11657276/AbsoluteDifference/AbsoluteDifference.cxx#L194): The USHORT case instantiates the filter with unsigned int instead of unsigned short (copy-paste from the UINT case below). For 16-bit CT input the difference is computed in a wider type than intended, which changes the output type and can alter the reported absolute-difference statistics.
  ```
          case itk::ImageIOBase::USHORT:
            return DoIt( argc, argv, static_cast<unsigned int>(0) );
            break;
  ```
  Suggestion: Use static_cast<unsigned short>(0) in the USHORT case.

### eval() in developer reload helper
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`CreateRegistrationHierarchy/CreateRegistrationHierarchy.py:291`](https://github.com/gsi-biomotion/SlicerRegistrationQA/blob/510c6d9888b9beea0cfc5be786a6b03f11657276/CreateRegistrationHierarchy/CreateRegistrationHierarchy.py#L291): onReloadAndTest builds a string and evaluates it. The default argument is a constant module name and the slot is not connected to any widget (the reload buttons are commented out), so there is no reachable injection path today; it is still an unnecessary eval in shipped code that would become dangerous if the helper were re-enabled with a user-supplied name.
  ```
        evalString = 'globals()["%s"].%sTest()' % (moduleName, moduleName)
        tester = eval(evalString)
  ```
  Suggestion: Replace the eval with a direct call, e.g. globals()[moduleName].CreateRegistrationHierarchyTest().runTest(), or delete the unused reload helpers.

### itemID used before assignment in the 4DCT fiducial branch
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`CreateRegistrationHierarchy/CreateRegistrationHierarchy.py:510`](https://github.com/gsi-biomotion/SlicerRegistrationQA/blob/510c6d9888b9beea0cfc5be786a6b03f11657276/CreateRegistrationHierarchy/CreateRegistrationHierarchy.py#L510): In the fourD fiducial loop, SetItemAttribute is called with itemID before itemID is created at line 516. For a 4DCT hierarchy build with .fcsv fiducials this raises NameError (or, if a stale itemID from a previous loop iteration exists, silently writes the attribute to the wrong item).
  ```
                   phase = '0' + phaseStr
                   shNode.SetItemAttribute(itemID,FIXEDIMAGEID,str(phaseDictID[phase]))
  ```
  Suggestion: Move the createChild() call above the SetItemAttribute call.

### Catalog revision is a moving branch
info; packaging; raised by haiku
- **haiku** (info, high confidence, quote verified) [`RegQAExtension.s4ext:10`](https://github.com/gsi-biomotion/SlicerRegistrationQA/blob/510c6d9888b9beea0cfc5be786a6b03f11657276/RegQAExtension.s4ext#L10): scm_revision is 'master' rather than a commit hash, so the built extension can change without a catalog update. Policy accepts branch references, but this reduces reproducibility of the reviewed source.
  ```
  scmrevision master
  ```
  Suggestion: Pin scm_revision to the reviewed commit (510c6d9888b9beea0cfc5be786a6b03f11657276) in the catalog entry.

### Hard-coded Plastimatch link directory and stale metadata files
info; packaging; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`CMakeLists.txt:24`](https://github.com/gsi-biomotion/SlicerRegistrationQA/blob/510c6d9888b9beea0cfc5be786a6b03f11657276/CMakeLists.txt#L24): The build assumes a sibling 'Plastimatch-build' directory next to the SlicerRT build tree, which is not guaranteed by the extension build system and can break configuration on some platforms. Additionally EXTENSION_HOMEPAGE points to a differently named repository (Slicer-RegQA/wiki) and a legacy RegQAExtension.s4ext file is still present.
  ```
  # SlicerRT does not add Plastimatch library path to additional link directories
  # or target properties, so we need to add it here.
  LINK_DIRECTORIES("${SlicerRT_DIR}/../Plastimatch-build")
  ```
  Suggestion: Link against the Plastimatch target/imported library exported by SlicerRT if available, and update the homepage URL.

### No clinical-use disclaimer for a radiotherapy QA tool
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`Documentation.md:10`](https://github.com/gsi-biomotion/SlicerRegistrationQA/blob/510c6d9888b9beea0cfc5be786a6b03f11657276/Documentation.md#L10): The extension is explicitly aimed at registration QA in radiotherapy (AAPM TG-132 workflow) but neither the documentation nor the module help text states that results are not a substitute for clinical judgement or regulatory-approved QA software.
  ```
  Slicer RegQA extension enables quality assurance (QA) for image registration. It can perform different test, both qualitative and quantitative to estimate registration quality.
  ```
  Suggestion: Add a short research-use/not-for-clinical-decision-making disclaimer to README/Documentation and the module help text.

### Tutorial dataset provenance and terms not stated
info; license; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`Documentation.md:58`](https://github.com/gsi-biomotion/SlicerRegistrationQA/blob/510c6d9888b9beea0cfc5be786a6b03f11657276/Documentation.md#L58): The tutorial data is hosted in the project's own release and is described as derived from AAPM MPPG TPS data. It is not bundled in the extension, so this does not block distribution, but users are not told under which terms the sample data may be used.
  ```
  Download the data from [here](https://github.com/gsi-biomotion/SlicerRegistrationQA/releases/download/0.0.1/RegistrationData.zip) (data downloaded and modified from [2])
  ```
  Suggestion: State the license/terms of the sample dataset next to the download link.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): minor issues
No malicious or concealed behavior found: no telemetry, no data upload, no package installation, no pip/PyTorch, no obfuscation, and no text aimed at reviewers. Licensing is clear (BSD-3-Clause, with Slicer-derived helper files under the Slicer license) and the catalog entry is mechanically usable (SlicerRT declared in both EXTENSION_DEPENDS and build_dependencies). The main weaknesses are ordinary code-quality bugs: undefined names and a use-before-assignment in the scripted module, a self-test that cannot pass, several unchecked null dereferences and a fixed-size sprintf buffer in the logic, and developer-specific hard-coded paths. None of these give a concrete path to data loss or exposure, so they are non-blocking.
Not checked: The catalog entry pins scm_revision 'master'; I could not resolve the branch to the stated commit 510c6d9888b9beea0cfc5be786a6b03f11657276 or verify that the files shown correspond to that exact revision.; RegistrationQA/Logic/vtkSlicerRegistrationQALogic.cxx beyond line ~1100 (checkerboard, CLI invocation, table handling, transform/vector conversion) was not read.; RegistrationQA/qSlicerRegistrationQAModuleWidget.cxx (43 KB) and qSlicerSubjectHierarchyRegistrationQAPlugin.cxx (77 KB) were only searched, not read in full; observer cleanup and file-writing paths there are unverified.; RegistrationQA/Logic/vtkMRMLRegistrationQANode.cxx/.h and RegistrationQA/Testing/Python/RegistrationQATest.py were not read.; Binary/opaque content: Introduction/RegistrationQA Introduction.pdf (1.3 MB), the 3 MB DOCX flagged by the scanner, screenshots and icons were not inspected.; No build or test was run; whether the extension configures and compiles against current Slicer/SlicerRT (including the Plastimatch link directory) is unverified.; Repository activity/maintenance history and the upstream wiki were not accessible.
Questions for the author: Is the DIRQA-file import (checkDirqaFile) still intended to work? It references undefined constants and its call site is commented out.; Should the 'Create Registration Hierarchy' templates keep the author's private paths (/u/kanderle/..., /u/motion/...), or can they be replaced with user-selectable base directories?; Under what terms may the tutorial dataset (RegistrationData.zip, derived from AAPM MPPG TPS data) be redistributed and used?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
RegistrationQA is a comprehensive image registration quality assurance extension for 3D Slicer, developed by GSI and the University Clinic of Erlangen. It features C++ CLI modules for calculating Jacobian filters, inverse consistency errors, and absolute image differences, alongside Python scripted modules and custom subject hierarchy plugins. The repository is properly packaged under a BSD 3-Clause license with valid metadata and dependencies. Inspection reveals no security concerns, environment side-effects, or packaging flaws. \n\n🟢 Recommend merge
Not checked: Full dynamic execution of the C++ compiled extension and GUI interaction in Slicer (verified source structure, CMakeLists, Python modules, and C++ code statically)

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I found no malicious, concealed, or data-exfiltrating behavior in the inspected code. The catalog entry is structurally consistent (SlicerRT dependency matches EXTENSION_DEPENDS and the .s4ext; scm_revision is a branch, not a pinned commit). Main concerns are soundness issues: a legacy Python 2-style scripted module with an unauthenticated HTTP download inside its self-test, hardcoded developer-specific absolute paths, unchecked pointer dereferences in the screenshot/output paths, fixed-size sprintf buffers, and committed .svn metadata. Several referenced assets and the test data were not inspectable.
Not checked: Source code of the catalog-referenced commit was read only in the working checkout provided; I did not resolve scm_revision or fetch the GitHub repo.; vtkMRMLRegistrationQANode.cxx/.h, vtkSlicerRegistrationQALogic.cxx/.h (most of it), qSlicerSubjectHierarchyRegistrationQAPlugin.cxx (76 KB), and qSlicerRegistrationQAModuleWidget.cxx (beyond the excerpts) were not fully read; no network calls or external process execution were confirmed or excluded; RegistrationQATest.py and the InverseConsistency ExternalData test data (.sha512 or data files) were not inspected.; Icon/resource files in qrc (e.g., CURLIcon.png) and their presence were not verified.; Introduction PDF/DOCX contents and any license terms within them were not reviewed.; Did not build or load the extension; behaviour on Slicer 5.x is unverified.; No CI results were available.

