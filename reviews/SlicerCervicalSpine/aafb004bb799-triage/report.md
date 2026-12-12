# AI review: SlicerCervicalSpine

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/MedicalImageAnalysisTutorials/SlicerCervicalSpine at commit `aafb004bb799f1bbc88c8c3958b5b730f4c56dcd`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-06T01:28:44Z; cost $0.04

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | minor |
| environment | ok | ok | ok |
| packaging | minor | ok | concern |
| license | ok | ok | ok |
| soundness | concern | ok | concern |
| utility | ok | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: SlicerCervicalSpine provides two VisSimTools modules (Cervical Vertebra Tools, Cervical Spine Tools) that use elastix atlas registration to segment cervical vertebrae C1-C7 and to place ligament origin/insertion points, for researchers doing cervical-spine image analysis and biomechanical simulation.
- **flash-lite**: SlicerCervicalSpine provides scripted 3D Slicer modules (CervicalSpineTools and CervicalVertebraTools) for multi-modal cervical spine image segmentation, vertebra location, and ligament origin/insertion point detection using the elastix toolbox.
- **haiku**: Provides two scripted Slicer modules (Cervical Vertebra Tools and Cervical Spine Tools) that register an elastix atlas model to a cropped MR/CT volume to segment cervical vertebrae C1-C7 and extract ligament origin/insertion points, aimed at spine researchers. It is distributed as a Slicer extension under Apache-2.0 and built from a git source repository.

## Disagreements (start here)

### D1. C2 point is never computed and the -1 failure return of getAllVertebraePoints is ignored
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`CervicalSpineTools/CervicalSpineTools.py:305`](https://github.com/MedicalImageAnalysisTutorials/SlicerCervicalSpine/blob/aafb004bb799f1bbc88c8c3958b5b730f4c56dcd/CervicalSpineTools/CervicalSpineTools.py#L305): getAllVertebraePoints requires C1, C2, C4 and C7 to be non-zero (line 239) but the C2 computation is commented out (lines 251-254), so whenever C2 is not placed by the user the function prints an error and returns -1. The caller assigns -1 to vtIDsLst without checking it and continues into the seven-vertebra loop, which then hits the fall-through bug above for C2. The documented workflow (docs/index.html:70 'select 4 vertebrae C1,C2,C3 and C4') also does not match the required C1/C2/C4/C7 set.
  ```
          if sum(missingVt)>0:         
             vtIDsLst =  self.getAllVertebraePoints(vtIDsLst,inputFiducialNode)
  ```
  Suggestion: Check the return value and stop with a clear message; compute C2 (or require it explicitly) and align the documentation with the required points.

### D2. Elastix dependency is undeclared and inconsistent with the .s4ext text
severity dispute; category packaging; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (info, high confidence, quote verified) [`SlicerCervicalSpine.s4ext:9`](https://github.com/MedicalImageAnalysisTutorials/SlicerCervicalSpine/blob/aafb004bb799f1bbc88c8c3958b5b730f4c56dcd/SlicerCervicalSpine.s4ext#L9): The catalog entry uses scm_revision 'master', so the code users receive is whatever the branch tip is at build time; this review covers commit aafb004bb799f1bbc88c8c3958b5b730f4c56dcd only. Branch references are supported by the index, so this is informational.
  ```
  scmrevision master
  ```
  Suggestion: Consider pinning a tag or commit for reproducible builds.
- **haiku** (major, medium confidence, quote verified) [`SlicerCervicalSpine.s4ext:13`](https://github.com/MedicalImageAnalysisTutorials/SlicerCervicalSpine/blob/aafb004bb799f1bbc88c8c3958b5b730f4c56dcd/SlicerCervicalSpine.s4ext#L13): The pipeline runs elastix and transformix binaries (vtVars['elastixBinPath'], vtVars['transformixBinPath']) and the s4ext description says it depends on SlicerElastix. Neither depends SlicerElastix nor a build dependency is declared, so a user may get a module that fails at runtime when the binaries are missing.
  ```
  # - The dependencies will be built first
  depends SlicerCochlea
  ```
  Suggestion: Declare the real runtime dependencies (SlicerElastix if that is what provides the binaries) and make the s4ext description and CMake agree.

### D3. Missing vertebra label silently crops the wrong vertebra and reports it under the requested name
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`CervicalSpineTools/CervicalSpineTools.py:415`](https://github.com/MedicalImageAnalysisTutorials/SlicerCervicalSpine/blob/aafb004bb799f1bbc88c8c3958b5b730f4c56dcd/CervicalSpineTools/CervicalSpineTools.py#L415): If no control point is labelled 'C<vtID>', the loop ends without break and j keeps the index of the last control point, so the crop is centred on the last placed point (typically C7) while the resulting segmentation, transform and table row are named C<vtID>. The user gets a plausible-looking but anatomically wrong segmentation with no warning, which is then used for ligament points and volume/centre-of-mass measurements.
  ```
          for j in range (self.inputFiducialNode.GetNumberOfControlPoints() ):
              if self.inputFiducialNode.GetNthControlPointLabel(j)==("C"+str(vtID)):
                 break
  
          self.inputPoints[i]=self.vsc.ptRAS2IJK(self.inputFiducialNode,self.inputVolumeNode,j)
  ```
  Suggestion: Track whether the label was found (e.g. j = None before the loop) and abort with a user-visible error instead of cropping around an unrelated point.

### D4. Undeclared dependency on VisSimCommon helper module
single; category packaging; raised by haiku; outcome after cross-examination: **not re-checked**
- **haiku** (major, medium confidence, quote verified) [`CervicalSpineTools/CervicalSpineTools.py:43`](https://github.com/MedicalImageAnalysisTutorials/SlicerCervicalSpine/blob/aafb004bb799f1bbc88c8c3958b5b730f4c56dcd/CervicalSpineTools/CervicalSpineTools.py#L43): Both modules import VisSimCommon at load time and create VisSimCommonLogic for all work (cropping, elastix/transformix calls, table generation, display). The file is not in the repository and no CMake or catalog entry supplies it. Unless SlicerCochlea happens to ship it (unverified), the modules fail to load with ImportError on a clean install. This is a blocking loading failure if the dependency is wrong.
  ```
  import VisSimCommon
  
  
  #===================================================================
  #                           Main Class
  ```
  Suggestion: Confirm which extension provides VisSimCommon and list it in build_dependencies, EXTENSION_DEPENDS, and parent.dependencies. Document the provider in the README.

### D5. Rating of packaging
rating dispute; category packaging; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern

### D6. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern


## Findings from some reviewers

### Crash when the input volume has no storage node
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`CervicalVertebraTools/CervicalVertebraTools.py:263`](https://github.com/MedicalImageAnalysisTutorials/SlicerCervicalSpine/blob/aafb004bb799f1bbc88c8c3958b5b730f4c56dcd/CervicalVertebraTools/CervicalVertebraTools.py#L263): GetStorageNode() returns None for volumes created in the scene or loaded without a storage node (e.g. some DICOM or in-memory volumes), so this raises AttributeError before any processing starts. The computed value is not used anywhere else in the file, so the line is dead code that can only fail.
  ```
          inputImgName  = inputVolumeNode.GetStorageNode().GetFileName()
          inputImgName  = basename(os.path.splitext(inputImgName)[0])
  ```
  Suggestion: Remove the unused lines or guard with `if inputVolumeNode.GetStorageNode():`.

### Documented SlicerElastix dependency is not declared
minor; packaging; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`SlicerCervicalSpine.s4ext:39`](https://github.com/MedicalImageAnalysisTutorials/SlicerCervicalSpine/blob/aafb004bb799f1bbc88c8c3958b5b730f4c56dcd/SlicerCervicalSpine.s4ext#L39): The submission text states a SlicerElastix dependency, and the code calls self.vsc.runElastix(...) with elastixBinPath from VisSimCommon, but CMakeLists.txt:32 declares only `set(EXTENSION_DEPENDS SlicerCochlea)`. If SlicerCochlea does not itself depend on SlicerElastix, users installing only this extension get a runtime failure because the elastix binaries are absent.
  ```
  The extension depends on SlicerElastix extension.
  ```
  Suggestion: Add SlicerElastix to EXTENSION_DEPENDS/build_dependencies if it is not already a transitive dependency of SlicerCochlea, or remove the claim from the description.

### Inverted 'pointSelected' check and possibly missing attribute hide input errors
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`CervicalSpineTools/CervicalSpineTools.py:207`](https://github.com/MedicalImageAnalysisTutorials/SlicerCervicalSpine/blob/aafb004bb799f1bbc88c8c3958b5b730f4c56dcd/CervicalSpineTools/CervicalSpineTools.py#L207): pointSelected is True when the edit box still holds the default '[0,0,0]', so the run is blocked until the user types something into the text box even though the documented workflow is to place a fiducial. self.inputFiducialNode is only created in onVtIDCoBxChange, so pressing Run before changing the combo box raises AttributeError, which is caught and reduced to a printed message the user may never see.
  ```
          pointSelected = self.inputPointEdt.text =="[0,0,0]"
          try: 
             if (not inputVolumeNode is None) and (not pointSelected) and (not self.inputFiducialNode is None):
  ```
  Suggestion: Initialise self.inputFiducialNode = None in setup and report input problems through slicer.util.errorDisplay / warningDisplay.

### Multi-minute elastix pipeline runs synchronously on the GUI thread without progress or cancel
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`CervicalSpineTools/CervicalSpineTools.py:200`](https://github.com/MedicalImageAnalysisTutorials/SlicerCervicalSpine/blob/aafb004bb799f1bbc88c8c3958b5b730f4c56dcd/CervicalSpineTools/CervicalSpineTools.py#L200): onApplyBtnClick calls logic.run() directly, which loops over seven vertebrae running elastix and transformix subprocesses (lines 348-400). Slicer's UI is frozen for the whole run with no progress bar, no cancel button and no CLI node, so users may force-quit and leave partial output; the 'around 5 seconds' claim in the description is not representative of the seven-vertebra path.
  ```
          slicer.app.processEvents()
          self.stm=time.time()
          print("time:" + str(self.stm))
          self.timeLbl.setText("                 Time: 00:00")
          methodID = 0
  ```
  Suggestion: Run the pipeline in a worker thread or as a CLI node with progress reporting and cancellation, or at minimum call processEvents inside the per-vertebra loop.
- **haiku** (minor, medium confidence, quote verified) [`CervicalSpineTools/CervicalSpineTools.py:207`](https://github.com/MedicalImageAnalysisTutorials/SlicerCervicalSpine/blob/aafb004bb799f1bbc88c8c3958b5b730f4c56dcd/CervicalSpineTools/CervicalSpineTools.py#L207): onApplyBtnClick reads self.inputFiducialNode, but setup() never initialises it. If Run is pressed before a vertebra combo change has set it, an AttributeError occurs. The broad try/except then hides the failure as a generic 'error in input' message in the Cervical Spine module.
  ```
  pointSelected = self.inputPointEdt.text =="[0,0,0]"
          try: 
             if (not inputVolumeNode is None) and (not pointSelected) and (not self.inputFiducialNode is None):
  ```
  Suggestion: Initialise self.inputFiducialNode = None in setup() and report errors to the user through a message box or the status bar.

### Output-folder cleanup is delegated to an uninspected helper that removes folder contents
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, low confidence, quote verified) [`CervicalVertebraTools/CervicalVertebraTools.py:270`](https://github.com/MedicalImageAnalysisTutorials/SlicerCervicalSpine/blob/aafb004bb799f1bbc88c8c3958b5b730f4c56dcd/CervicalVertebraTools/CervicalVertebraTools.py#L270): The comment says 'only for this vertebra' but the called helper is named removeOtputsFolderContents and lives in VisSimCommon (SlicerCochlea), which is not part of this repository. If outputPath is a user-selectable folder, every run would delete unrelated files in it; I could not verify the implementation, so this is flagged for confirmation rather than as a confirmed defect.
  ```
          print("removeOtputsFolderContents ........................ ")  
          #only for this vertebra
          self.vsc.removeOtputsFolderContents()
  ```
  Suggestion: Confirm in VisSimCommon that only files created by this extension under a dedicated subfolder are deleted, and document the output location in the module UI.
- **haiku** (info, low confidence, quote verified) [`CervicalVertebraTools/CervicalVertebraTools.py:272`](https://github.com/MedicalImageAnalysisTutorials/SlicerCervicalSpine/blob/aafb004bb799f1bbc88c8c3958b5b730f4c56dcd/CervicalVertebraTools/CervicalVertebraTools.py#L272): The modules call removeOtputsFolderContents() and removeTmpsFiles() and os.remove on paths built from vtVars. Where these helpers point and what they delete depends on VisSimCommon, which I could not inspect. If the output path is a user folder, wiping its contents would destroy user files.
  ```
  self.vsc.removeOtputsFolderContents()
  ```
  Suggestion: Review VisSimCommon's deletion logic, confirm it is limited to the module's own output directory, and document the output location for users.

### Python 2 print statement breaks the model-not-found error path
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`CervicalVertebraTools/CervicalVertebraTools.py:274`](https://github.com/MedicalImageAnalysisTutorials/SlicerCervicalSpine/blob/aafb004bb799f1bbc88c8c3958b5b730f4c56dcd/CervicalVertebraTools/CervicalVertebraTools.py#L274): Under Python 3 (Slicer 5.x) `print >> sys.stderr, "..."` is parsed as a tuple expression whose first element is a bit-shift of the builtin function, raising TypeError instead of printing. When the atlas model file is missing, the user sees an unrelated TypeError traceback rather than the intended error message.
  ```
          if not isfile(modelPath): 
                print >> sys.stderr, "ERROR: model is not found"            
                print("modelPath: " + modelPath)
                return -1
  ```
  Suggestion: Replace with print("ERROR: model is not found", file=sys.stderr) or raise a descriptive exception.
- **haiku** (minor, high confidence, quote verified) [`CervicalVertebraTools/CervicalVertebraTools.py:274`](https://github.com/MedicalImageAnalysisTutorials/SlicerCervicalSpine/blob/aafb004bb799f1bbc88c8c3958b5b730f4c56dcd/CervicalVertebraTools/CervicalVertebraTools.py#L274): On the missing-model path, the code calls print with >> redirection. In Python 3 this raises TypeError instead of printing the error, so the intended error message is never shown and the function raises out of the GUI handler.
  ```
  if not isfile(modelPath): 
                print >> sys.stderr, "ERROR: model is not found"            
                print("modelPath: " + modelPath)
  ```
  Suggestion: Replace with print(..., file=sys.stderr) or logging.error.

### Scm revision is a moving branch
minor; soundness; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`SlicerCervicalSpine.s4ext:9`](https://github.com/MedicalImageAnalysisTutorials/SlicerCervicalSpine/blob/aafb004bb799f1bbc88c8c3958b5b730f4c56dcd/SlicerCervicalSpine.s4ext#L9): scm_revision is 'master' in the catalog and 'master' in the .s4ext, so the index builds whatever commit is on master at build time. The reviewed commit aafb004 is not what the index will build, and later changes will not be reviewed.
  ```
  scmrevision master
  ```
  Suggestion: Pin scm_revision to a reviewed commit hash, or accept the branch reference with awareness that updates need re-review.

### Tests assign vtVars from the return value of setGlobalVariables
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified, other lines) [`CervicalSpineTools/CervicalSpineTools.py:75`](https://github.com/MedicalImageAnalysisTutorials/SlicerCervicalSpine/blob/aafb004bb799f1bbc88c8c3958b5b730f4c56dcd/CervicalSpineTools/CervicalSpineTools.py#L75): The widget code calls setGlobalVariables(1) without using a return value (line 181), while the tests assign its result to vtVars (also CervicalVertebraTools.py:394). If the helper returns None, the tests fail with AttributeError on vtVars['outputPath'] and the automated tests never exercise the pipeline.
  ```
          self.vsc   = VisSimCommon.VisSimCommonLogic()   
          self.vsc.vtVars = self.vsc.setGlobalVariables(1)
  ```
  Suggestion: Use the same call pattern as the widget and assert that vtVars is populated.

### Vertebra label parsing assumes a single-digit 'C<n>' label
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`CervicalSpineTools/CervicalSpineTools.py:299`](https://github.com/MedicalImageAnalysisTutorials/SlicerCervicalSpine/blob/aafb004bb799f1bbc88c8c3958b5b730f4c56dcd/CervicalSpineTools/CervicalSpineTools.py#L299): Any control point in the selected markup node whose label does not start with 'C<digit>' (for example a user-added 'Lig1' or an empty label) raises ValueError, and a label such as 'C10' or 'C1_lig' is silently mapped to vertebra 1. The whole run then aborts inside the try/except in the widget with only a printed message.
  ```
          for j in range(inputFiducialNode.GetNumberOfControlPoints()):
              l= inputFiducialNode.GetNthControlPointLabel(j)
              k = int(l[1])
              missingVt[k-1]= 0 
              inputFiducialNode.GetNthControlPointPosition(j,vtIDsLst[k-1])
  ```
  Suggestion: Validate labels with a regex and skip or report unrecognised points explicitly.

### Atlas models and sample data downloaded at runtime have unverified provenance
info; license; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`CervicalSpineTools/CervicalSpineTools.py:332`](https://github.com/MedicalImageAnalysisTutorials/SlicerCervicalSpine/blob/aafb004bb799f1bbc88c8c3958b5b730f4c56dcd/CervicalSpineTools/CervicalSpineTools.py#L332): The extension's function depends on atlas images, segmentations and .fcsv ligament point files fetched by VisSimCommon from a modelPath outside this repository, plus sample volumes from the VisSimData GitHub repository. Their license and redistribution terms could not be checked here, so distribution permission for the bundled payload is only partially established.
  ```
              modelCropPath       = self.vsc.vtVars['modelPath']+ ',Default' +",Mdl" + self.vsc.vtVars['Styp']+ str(vtID)        +self.vsc.vtVars['imgType'] 
              modelCropPath       = os.path.join(*modelCropPath.split(","))
              self.modelPaths.append(modelCropPath)
  ```
  Suggestion: Document the source and license of the atlas models and sample datasets in the README.

### Documentation page has a copy-pasted title and a missing stylesheet
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`docs/index.html:16`](https://github.com/MedicalImageAnalysisTutorials/SlicerCervicalSpine/blob/aafb004bb799f1bbc88c8c3958b5b730f4c56dcd/docs/index.html#L16): The published documentation page is titled 'Slicer Cochlea Documentation' and references style.css, which is not in the repository, so the page renders unstyled and looks like another extension's docs. Cosmetic only.
  ```
  <link rel="stylesheet" href="style.css">
  
  <title>Slicer Cochlea Documentation</title>
  ```
  Suggestion: Retitle the page and either add style.css or drop the link.

### Module setup overrides the user's layout
info; environment; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`CervicalSpineTools/CervicalSpineTools.py:159`](https://github.com/MedicalImageAnalysisTutorials/SlicerCervicalSpine/blob/aafb004bb799f1bbc88c8c3958b5b730f4c56dcd/CervicalSpineTools/CervicalSpineTools.py#L159): Opening either module immediately switches the application layout to the 4-up view (same at CervicalVertebraTools.py:159), discarding the layout the user had chosen. This is a UI side effect only, not an environment change.
  ```
      self.layout.addStretch(1) # Collapsible button is held in place when collapsing/expanding.
      lm = slicer.app.layoutManager();    lm.setLayout(2)
  ```
  Suggestion: Set the layout when the user runs the analysis rather than in setup().


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Apache-2.0 licensed, no telemetry, no pip installs, no eval/exec; CMake installs both modules and the declared SlicerCochlea dependency matches the catalog entry. Main problems are correctness: a missing vertebra label silently falls through to the last control point so the wrong vertebra is cropped and reported under the requested name, the C2 point is never computed and the -1 error return is ignored, and a Python-2 print statement breaks the model-not-found error path. The whole 7-vertebra elastix pipeline also runs on the GUI thread. Non-blocking: docs title, layout override, unused imports.
Not checked: VisSimCommon (provided by the SlicerCochlea extension) could not be read: the scope of removeOtputsFolderContents/removeTmpsFiles, the elastix/transformix binary paths, the model download URLs and their licenses, and the meaning of setGlobalVariables' return value are unverified.; Whether SlicerCochlea itself declares SlicerElastix as a dependency (would make the missing declaration harmless).; The exact source at commit aafb004bb799f1bbc88c8c3958b5b730f4c56dcd versus the branch tip 'master' used by the catalog entry; no network access to resolve either.; License and provenance of the VisSimData sample volumes and of the atlas model files downloaded at runtime.; CI/build results for this extension and whether the modules load in a real Slicer 5.6 installation.; Binary contents of the PNG icons and screenshots (not inspected).
Questions for the author: Does SlicerCochlea already depend on SlicerElastix, or should SlicerElastix be added to EXTENSION_DEPENDS?; What exactly does VisSimCommon.removeOtputsFolderContents delete, and is the output folder user-selectable?; Why is the C2 point computation commented out while getAllVertebraePoints requires C2 to be present?; Which four points must the user actually place for Cervical Spine Tools: C1/C2/C4/C7 as in the code, or C1/C2/C3/C4 as in docs/index.html?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
SlicerCervicalSpine is a well-structured 3D Slicer extension providing cervical spine and vertebra segmentation and analysis tools using elastix. The catalog entry, build files, Python source code, and license (Apache 2.0) are complete and adhere to Slicer standards. 🟢 Recommend merge.
Not checked: Execution of extension code in 3D Slicer runtime (relying on static analysis of python modules, cmake configuration, and schema validation).

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I read the CMake files, the .s4ext and catalog entry, both scripted modules, the README and the Apache-2.0 license. No network exfiltration, obfuscation, or shared-environment changes were found; downloads are limited to checksummed test data. The main gap is that both modules import a helper module, VisSimCommon, and call elastix/transformix binaries, yet neither is declared as a dependency (the catalog lists only SlicerCochlea, and the .s4ext text mentions SlicerElastix without a depends line). Also, the Python 2 `print >>` syntax will raise at runtime, and the source ref is the moving branch 'master'. Needs fixes before admission, pending confirmation of the dependency chain.
Not checked: VisSimCommon source (not in the repository); its setGlobalVariables, runElastix, runTransformix, removeOtputsFolderContents, and removeTmpsFiles behaviour, including the outputPath, and whether it downloads or runs anything.; Whether SlicerCochlea actually provides VisSimCommon and whether SlicerElastix is needed; no network access to the catalog or to the source repository at aafb004 or master.; The elastix parameter files' provenance beyond the text in pars/*.txt, and the test-data files on GitHub (VisSimData), including their checksums.; Icon and screenshot content, docs/index.html, and CI/build results; no Slicer runtime was available.

