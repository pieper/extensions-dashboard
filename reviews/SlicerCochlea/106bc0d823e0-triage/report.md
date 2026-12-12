# AI review: SlicerCochlea

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/MedicalImageAnalysisTutorials/SlicerCochlea at commit `106bc0d823e08832732215b4692fe752de1b92a9`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-06T01:30:03Z; cost $0.05

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | ok | concern |
| environment | concern | ok | minor |
| packaging | ok | ok | ok |
| license | minor | ok | minor |
| soundness | concern | ok | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: SlicerCochlea provides two Slicer modules for the inner ear: Cochlea Registration (rigid/non-rigid registration and fusion of multimodal cochlea images via elastix) and Cochlea Segmentation (atlas-model-based segmentation of the cochlea/scalae plus length and volume measurements). It targets clinicians and researchers working with cochlear CT/CBCT/MRI images.
- **flash-lite**: SlicerCochlea is a 3D Slicer extension providing two main modules (Cochlea Registration and Cochlea Segmentation) for automated multimodal registration, segmentation, and anatomical analysis of cochlea 3D clinical images using Elastix and atlas models.
- **haiku**: SlicerCochlea provides two ScriptedLoadableModules for cochlea image registration (ACIR, via elastix) and atlas-based cochlea segmentation with length and volume measurements, for researchers using 3D Slicer. A shared helper module (VisSimCommon) handles cropping, elastix/transformix calls, and a first-run download of atlas models.

## Disagreements (start here)

### D1. Downloaded zip is extracted into the user's home directory without verification or consent
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`VisSimCommon/VisSimCommon.py:209`](https://github.com/MedicalImageAnalysisTutorials/SlicerCochlea/blob/106bc0d823e08832732215b4692fe752de1b92a9/VisSimCommon/VisSimCommon.py#L209): checkVisSimTools() is reached from setGlobalVariables(), which every widget calls in setup(), so simply opening Cochlea Registration or Cochlea Segmentation downloads https://github.com/MedicalImageAnalysisTutorials/VisSimData/raw/master/VisSimToolsCochlea.zip (a mutable master branch) and extracts it directly into the user's home directory. The published OthersSHA256 is only used to decide whether to re-download an existing folder (line 195); the freshly downloaded archive is never checked, so tampered or unexpected content is written into $HOME, potentially overwriting existing files there. There is no confirmation dialog and no progress indication for what the description itself calls a multi-minute download.
  ```
  uFile = urlretrieve(othersWebLink, vissimZip)
  print ("     Extracting to user home ")
  zip_ref = zipfile.ZipFile(vissimZip, 'r')
  zip_ref.extractall(os.path.expanduser("~"))
  ```
  Suggestion: Download to a temporary file, verify it against a pinned SHA256 before extraction, extract into a dedicated subfolder (e.g. ~/VisSimTools) with member-path validation, and ask the user for confirmation before the first download.
- **haiku** (major, high confidence, quote verified) [`VisSimCommon/VisSimCommon.py:209`](https://github.com/MedicalImageAnalysisTutorials/SlicerCochlea/blob/106bc0d823e08832732215b4692fe752de1b92a9/VisSimCommon/VisSimCommon.py#L209): setGlobalVariables is called from the widget setup of both modules (CochleaReg.py line 82, CochleaSeg.py line 90). If the model folder hash does not match, checkVisSimTools downloads a zip from GitHub and extracts it into the user's home directory. This happens with no user prompt and no size disclosure, on the GUI thread, and the zip itself is not verified against a hash; only TLS protects it. The extraction can overwrite existing files under ~/VisSimTools.
  ```
  uFile = urlretrieve(othersWebLink, vissimZip)
  print ("     Extracting to user home ")
  zip_ref = zipfile.ZipFile(vissimZip, 'r')
  zip_ref.extractall(os.path.expanduser("~"))
  ```
  Suggestion: Ask for explicit user confirmation before downloading, show the size, run the download in a progress-reporting or background context, verify the SHA256 of the zip before extraction, and extract into a dedicated subfolder rather than the home directory root.

### D2. External elastix/transformix failures are never detected
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`VisSimCommon/VisSimCommon.py:540`](https://github.com/MedicalImageAnalysisTutorials/SlicerCochlea/blob/106bc0d823e08832732215b4692fe752de1b92a9/VisSimCommon/VisSimCommon.py#L540): communicate() returns stderr as an empty string (never None) when no output was captured, so cTI is always 0 and chkElxER() never reports a failure. The callers then rely on cTI==0 (CochleaReg.py:332, CochleaSeg.py:488) and immediately os.rename() result files that may not exist, so a failed registration produces an unhandled exception or a silently wrong result instead of a user-visible error. The same construct is repeated in runTransformix (lines 584-587, 592-595).
  ```
  cTI=  subprocess.Popen(CmdList, env=self.elastixEnv,  stdout=subprocess.PIPE, universal_newlines=True)
  cTI.wait()
  out, err = cTI.communicate()
  cTI=int(not err==None)
  ```
  Suggestion: Use the process return code (process.returncode after wait(), or subprocess.run(..., check=False).returncode) and surface failures with a message box or exception.
- **haiku** (major, high confidence, quote verified) [`VisSimCommon/VisSimCommon.py:540`](https://github.com/MedicalImageAnalysisTutorials/SlicerCochlea/blob/106bc0d823e08832732215b4692fe752de1b92a9/VisSimCommon/VisSimCommon.py#L540): On Linux and macOS, elastix and transformix are launched with Popen(stdout=PIPE) only, so stderr is not captured and communicate() returns err=None. The expression int(not err==None) therefore evaluates to 0 whatever the exit status. The return code is never checked, so a failed registration or segmentation is reported as success. Downstream code then fails with an unrelated exception, for example os.rename on a missing deformationField file in CochleaReg.py line 315 or CochleaSeg.py line 364.
  ```
  cTI=  subprocess.Popen(CmdList, env=self.elastixEnv,  stdout=subprocess.PIPE, universal_newlines=True)
              cTI.wait()
              out, err = cTI.communicate()
              cTI=int(not err==None)
  ```
  Suggestion: Use cTI.returncode after communicate(), capture stdout and stderr, and report the stderr text to the user. Do not call wait() before reading the pipes, which can deadlock when the child fills the pipe buffer.

### D3. Long elastix runs block the GUI thread and results are used without checking success
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`CochleaReg/CochleaReg.py:215`](https://github.com/MedicalImageAnalysisTutorials/SlicerCochlea/blob/106bc0d823e08832732215b4692fe752de1b92a9/CochleaReg/CochleaReg.py#L215): onApplyBtnClick runs the whole cropping/registration/transformix pipeline synchronously in the GUI thread (only a single processEvents() before it), so Slicer freezes for the duration with no progress bar or cancel. logic.run() returns -1/False on missing points or errors, and that value is passed straight to fuseTwoImages(), which will raise on a non-node. Also self.fixedFiducialNode does not exist at all if the user presses Run before picking points (line 213 raises AttributeError).
  ```
  registeredMovingVolumeNode =self.logic.run( self.fixedSelectorCoBx.currentNode(),self.fixedFiducialNode, self.movingSelectorCoBx.currentNode(),self.movingFiducialNode )
  self.vsc.fuseTwoImages(self.fixedSelectorCoBx.currentNode(), registeredMovingVolumeNode, True)
  ```
  Suggestion: Run the pipeline in a slicer.util.ProgressDialog / CLI-style worker thread, check the return value and show an error dialog, and validate that fiducial nodes exist before starting.

### D4. Model integrity check hashes chunk digests with an unsorted directory walk
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (minor, high confidence, quote partly verified) [`VisSimCommon/VisSimCommon.py:226`](https://github.com/MedicalImageAnalysisTutorials/SlicerCochlea/blob/106bc0d823e08832732215b4692fe752de1b92a9/VisSimCommon/VisSimCommon.py#L226): chkSHA256Sum hashes per-chunk digests rather than the file bytes, so the published OthersSHA256 cannot be reproduced with standard tools and the check is fragile (also depends on os.walk order). Related dead code: line 480 'ResampleBinPath + ".exe"' has no effect, and line 503 '#inputCropPath = inputCropIsoPath' means the resampled isotropic image produced by the ResampleScalarVolume call is never used.
  ```
  f1 = open(os.path.join(root,names), 'rb')
  while 1:
     buf = f1.read(4096)
     if not buf : break
     sha256_hash.update(hashlib.sha256(buf).digest())
  ```
  Suggestion: Hash the archive bytes with a standard sha256 over the downloaded file, and either use the resampled output or drop the resampling step.
- **haiku** (major, medium confidence, quote partly verified) [`VisSimCommon/VisSimCommon.py:224`](https://github.com/MedicalImageAnalysisTutorials/SlicerCochlea/blob/106bc0d823e08832732215b4692fe752de1b92a9/VisSimCommon/VisSimCommon.py#L224): chkSHA256Sum does not compute the SHA256 of the file contents. It feeds the digest of each 4 KiB chunk into a running hash, and it walks the directory with os.walk, whose order is filesystem-dependent. The result is not a standard SHA256 of the files. It can differ across platforms or filesystems, which would trigger a re-download on every module load, or it can fail to detect modified files in a way a reader would expect from a checksum.
  ```
  for root, dirs, files in os.walk(folderPath):
  ...
                   sha256_hash.update(hashlib.sha256(buf).digest())
  ```
  Suggestion: Compute a manifest of per-file SHA256 values over sorted relative paths, or hash the downloaded zip before extraction. Document the procedure so the constants can be regenerated.

### D5. Shell command strings built from volume node names executed with shell=True
single; category safety; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote partly verified) [`VisSimCommon/VisSimCommon.py:519`](https://github.com/MedicalImageAnalysisTutorials/SlicerCochlea/blob/106bc0d823e08832732215b4692fe752de1b92a9/VisSimCommon/VisSimCommon.py#L519): fixed/moving/output/parameters are file paths derived from MRML volume node names (e.g. CochleaReg.py:247 movingVolumeNode.GetName()+"_dFld"). A node name containing a double quote or shell metacharacter (possible when a user loads a file with such a name, or via a scene created by someone else) breaks out of the quoting and executes arbitrary commands on Windows. The same pattern appears in runCropping (line 497, shell=(sys.platform == currentOS) is always True) and openResultsFolder (line 626, os.system('xdg-open ' + path)).
  ```
  Cmd = elastixBinPath + " -f " +fixed+" -m "+ moving +" -out "+ output +" -p "+ parameters
  Cmd = f'"{elastixBinPath}" -f "{fixed}" -m "{moving}" -out "{output}" -p "{parameters}"'
  process = subprocess.Popen(Cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, shell=True, startupinfo=si)
  ```
  Suggestion: Pass argument lists to subprocess without shell=True on all platforms (as already done for Linux/Mac in runElastix), and use subprocess with a list for xdg-open/open/explorer.

### D6. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D7. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (concern, ok, minor)**
Ratings: deepseek concern, flash-lite ok, haiku minor

### D8. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern


## Findings from some reviewers

### Blocking GUI-thread work during widget setup
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`CochleaReg/CochleaReg.py:81`](https://github.com/MedicalImageAnalysisTutorials/SlicerCochlea/blob/106bc0d823e08832732215b4692fe752de1b92a9/CochleaReg/CochleaReg.py#L81): The first-run download, the checksum over the model folder (which can be large), and the elastix runs all run synchronously in the Qt GUI thread. Slicer appears to hang for the whole download or registration, with no progress indicator or cancel option.
  ```
  self.vsc   = VisSimCommon.VisSimCommonLogic()
        self.vsc.setGlobalVariables(0)
  ```
  Suggestion: Move the model check and download out of widget setup into an explicit, user-triggered action with progress reporting.

### Cleanup routines delete files by substring/regex in the user's home folder
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`VisSimCommon/VisSimCommon.py:710`](https://github.com/MedicalImageAnalysisTutorials/SlicerCochlea/blob/106bc0d823e08832732215b4692fe752de1b92a9/VisSimCommon/VisSimCommon.py#L710): removeTmpsFiles() deletes every file in ~/VisSimTools whose name contains 'Crop' or matches C1..C7 anywhere, and removeOtputsFolderContents() (lines 678-686) deletes every file in ~/VisSimTools/outputs. The scope is the extension's own folder, but any user file placed there (e.g. a saved result or a renamed dataset) is removed without confirmation.
  ```
  vissimPath = self.vtVars['vissimPath']
  cropfiles = os.listdir(vissimPath)
  try:
     for fnm in cropfiles:
         if "Crop" in fnm:
             os.remove(os.path.join(vissimPath, fnm))
  ```
  Suggestion: Write intermediates to a dedicated temporary directory (slicer.util.tempDirectory or a per-run subfolder) and delete only files the extension created in the current run.
- **haiku** (minor, medium confidence, quote verified) [`VisSimCommon/VisSimCommon.py:711`](https://github.com/MedicalImageAnalysisTutorials/SlicerCochlea/blob/106bc0d823e08832732215b4692fe752de1b92a9/VisSimCommon/VisSimCommon.py#L711): removeTmpsFiles deletes any file in ~/VisSimTools whose name contains 'Crop' or any substring matching C1-C7. These files are not necessarily tool-generated. A user's own file in that folder whose name contains, for example, 'C3' would be deleted on each run. Deletion is limited to the VisSimTools folder.
  ```
  cropfiles = os.listdir(vissimPath)
          try:
             for fnm in cropfiles:
                 if "Crop" in fnm:
                     os.remove(os.path.join(vissimPath, fnm))
                 if re.search('[C][1-7]', fnm):
  ```
  Suggestion: Limit deletion to files the module created, for example by tracking their names in a list, or by matching a strict pattern such as the module's own suffixes.

### Copy-paste bug: moving point is never validated
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote partly verified) [`CochleaReg/CochleaReg.py:274`](https://github.com/MedicalImageAnalysisTutorials/SlicerCochlea/blob/106bc0d823e08832732215b4692fe752de1b92a9/CochleaReg/CochleaReg.py#L274): The check after computing movingPoint tests fixedPoint again, so a missing moving fiducial is not detected and the code proceeds to crop around an invalid point. Additionally, using np.sum(point)==0 as the 'no point selected' test misfires for legitimate points whose coordinates sum to zero.
  ```
  movingPoint = self.vsc.ptRAS2IJK(movingFiducialNode,movingVolumeNode,0)
  ...
  if  np.sum(fixedPoint)== 0 :
        print("Error: select cochlea moving point")
  ```
  Suggestion: Test movingPoint here, and use an explicit 'no point selected' flag (e.g. number of control points == 0) instead of a coordinate sum.

### Description overstates what the extension installs
minor; utility; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`CMakeLists.txt:22`](https://github.com/MedicalImageAnalysisTutorials/SlicerCochlea/blob/106bc0d823e08832732215b4692fe752de1b92a9/CMakeLists.txt#L22): The extension description says it 'will download elastix binaries and other necessary files'. The code does not download elastix; it requires the SlicerElastix extension and only reports an error when the binary is missing (VisSimCommon.py lines 178-183). The user-visible description therefore misstates the first-run behavior.
  ```
  The extension will download elastix binaries and other necessary files so it will take some minutes when use first time.
  ```
  Suggestion: Correct the description to say the extension requires SlicerElastix and downloads the atlas models on first use, with the size stated.

### Global side effect: default model storage format forced to STL in the shared scene
minor; soundness; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`CochleaSeg/CochleaSeg.py:490`](https://github.com/MedicalImageAnalysisTutorials/SlicerCochlea/blob/106bc0d823e08832732215b4692fe752de1b92a9/CochleaSeg/CochleaSeg.py#L490): Each widget setup and each segmentation run adds a default vtkMRMLModelStorageNode with the STL write extension to the scene. This changes the default save format for all models in the user's session, including models created by other extensions, and the nodes accumulate on every call.
  ```
  msn=slicer.vtkMRMLModelStorageNode()
            msn.SetDefaultWriteFileExtension('stl')
            slicer.mrmlScene.AddDefaultNode(msn)
  ```
  Suggestion: Set the write format on the specific storage node used for the output, instead of adding a scene-wide default node. The same pattern appears in VisSimCommon.py lines 110-112.

### Global side effects at import and in the MRML scene
minor; environment; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`VisSimCommon/VisSimCommon.py:69`](https://github.com/MedicalImageAnalysisTutorials/SlicerCochlea/blob/106bc0d823e08832732215b4692fe752de1b92a9/VisSimCommon/VisSimCommon.py#L69): The Elastix logic object is created in the class body, i.e. at module import, and setGlobalVariables() (lines 110-112) adds a vtkMRMLModelStorageNode with default write extension 'stl' to the scene, which changes the default model export format for all modules in that session. Neither is needed for users who never open the module, but both run as soon as the module is imported/opened.
  ```
  ElastixLogic = Elastix.ElastixLogic()
  ElastixBinFolder = ElastixLogic.getElastixBinDir()+"/"
  ```
  Suggestion: Instantiate Elastix logic lazily inside the functions that need it, and avoid registering a scene-wide default storage node (set the extension on the specific node instead).

### No clinical-use disclaimer for measurement output
minor; utility; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`README.md:57`](https://github.com/MedicalImageAnalysisTutorials/SlicerCochlea/blob/106bc0d823e08832732215b4692fe752de1b92a9/README.md#L57): The module reports cochlear lengths and A-value-derived estimates that are relevant to cochlear implant electrode selection, but neither the README nor the module UI states that results are research output requiring clinical verification. The atlas-model provenance and validation are only referenced through publications.
  ```
  Copyright 2019, [Dr. Ibraheem AL-Dhamari](https://idhamari.com).
  
  Licensed under the [Apache License, Version 2.0](http://www.apache.org/licenses/LICENSE-2.0).
  ```
  Suggestion: Add a short disclaimer in the module help text and README, and describe the atlas training data and reported accuracy.

### No stated license for the downloaded atlas models and parameter files
minor; license; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`VisSimCommon/VisSimCommon.py:115`](https://github.com/MedicalImageAnalysisTutorials/SlicerCochlea/blob/106bc0d823e08832732215b4692fe752de1b92a9/VisSimCommon/VisSimCommon.py#L115): The extension code is Apache-2.0 (LICENSE-2.0.txt, README.md:57-59), but the atlas models, segmentation and fiducial files it downloads at runtime come from a separate VisSimData repository whose terms are not stated anywhere in this repository. Users therefore receive redistributed model data with unknown permissions; I could not inspect the VisSimData repository to confirm whether a license exists there.
  ```
  self.vtVars['othersWebLink']       = ("https://github.com/MedicalImageAnalysisTutorials/VisSimData/raw/master/VisSimToolsCochlea.zip")
  self.OthersSHA256 = "645e55b1f4ffcfdd5cf4722e89e51eb53a72a146986164a53c7d490c9a544881"
  ```
  Suggestion: State the license of the downloaded model/atlas data (and of the sample datasets) in the README and module documentation, or link to the license in the VisSimData repository.
- **haiku** (minor, medium confidence, quote verified) [`VisSimCommon/VisSimCommon.py:115`](https://github.com/MedicalImageAnalysisTutorials/SlicerCochlea/blob/106bc0d823e08832732215b4692fe752de1b92a9/VisSimCommon/VisSimCommon.py#L115): The extension downloads the atlas model zip (VisSimToolsCochlea.zip) and sample datasets from the VisSimData repository. The Apache-2.0 license in this repository covers only the code. The redistribution and use terms of the downloaded models are not stated in the files reviewed, so users and the index cannot confirm they may use or redistribute them.
  ```
  self.vtVars['othersWebLink']       = ("https://github.com/MedicalImageAnalysisTutorials/VisSimData/raw/master/VisSimToolsCochlea.zip")
  ```
  Suggestion: Add a license or terms statement for the VisSimData models and sample data, either in that repository or in this extension's README.

### Node removal loop passes names instead of nodes
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`CochleaSeg/CochleaSeg.py:340`](https://github.com/MedicalImageAnalysisTutorials/SlicerCochlea/blob/106bc0d823e08832732215b4692fe752de1b92a9/CochleaSeg/CochleaSeg.py#L340): slicer.util.getNodes() returns a name->node dictionary, so iterating yields strings; RemoveNode() is then called with a name string, which does not remove the node (and may raise). Old result nodes therefore accumulate in the scene on repeated runs.
  ```
  for node in slicer.util.getNodes():
       if ( segNodeName   == node): slicer.mrmlScene.RemoveNode(node)
  ```
  Suggestion: Iterate over slicer.util.getNodes().values() or use slicer.util.getNode(name) and remove the node object.

### Segmentation widget dereferences results that only exist on success
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`CochleaSeg/CochleaSeg.py:239`](https://github.com/MedicalImageAnalysisTutorials/SlicerCochlea/blob/106bc0d823e08832732215b4692fe752de1b92a9/CochleaSeg/CochleaSeg.py#L239): self.logic.spTblNode is only assigned inside the success branch of CochleaSegLogic.run (line 549); if the model is missing, the point is invalid, or elastix fails, the widget raises AttributeError instead of telling the user what went wrong. Similarly onUpdateLengthBtnClick (lines 172-204) uses spTblNode without checking that a table was found.
  ```
  self.logic.run( self.inputSelectorCoBx.currentNode(),self.logic.inputFiducialNode, self.vsc.vtVars['cochleaSide'] )
  
  slicer.app.layoutManager().setLayout( slicer.modules.tables.logic().GetLayoutWithTable(slicer.app.layoutManager().layout))
  slicer.app.applicationLogic().GetSelectionNode().SetActiveTableID(self.logic.spTblNode.GetID())
  ```
  Suggestion: Check the return value of run() and guard spTblNode for None, reporting failures with a message box.

### String-input branch of ptRAS2IJK is unreachable
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`VisSimCommon/VisSimCommon.py:307`](https://github.com/MedicalImageAnalysisTutorials/SlicerCochlea/blob/106bc0d823e08832732215b4692fe752de1b92a9/VisSimCommon/VisSimCommon.py#L307): type(ptRAS) returns a type object, which is never equal to the string 'str', so the condition is always true and the documented string-input path (self.t2v(ptRAS)) is dead. Passing a string point therefore raises AttributeError instead of being parsed.
  ```
  if not type(ptRAS) =='str':
     #TODO: add option for printing
     if not i is None:
        print(i)
        print(type(ptRAS))
        ptRAS.GetNthControlPointPosition(i,ras)
  ```
  Suggestion: Use isinstance(ptRAS, str) and invert the branches accordingly.

### shell=True command built from file-name-derived paths
minor; safety; raised by haiku
- **haiku** (minor, medium confidence, quote partly verified) [`VisSimCommon/VisSimCommon.py:486`](https://github.com/MedicalImageAnalysisTutorials/SlicerCochlea/blob/106bc0d823e08832732215b4692fe752de1b92a9/VisSimCommon/VisSimCommon.py#L486): The resampling command is built by string concatenation. The paths include the volume name, taken from the user's loaded file name, and the command runs with shell=True on every platform. On Linux or macOS, a file name containing shell metacharacters (for example ';' or '$(...)') injected into the crop-path string would run as a shell command with the user's privileges. Exploiting this requires the user to load a file with a crafted name, so the risk is conditional.
  ```
  cmdPars = " -i linear -s "+ resampleSpacing + inputCropPath +" "+inputCropIsoPath
              Cmd = resamplingCommand  + cmdPars
  ...
                  cRs = subprocess.call(Cmd , shell = (sys.platform == currentOS) , startupinfo=si )
  ```
  Suggestion: Pass an argument list with shell=False, as the elastix path already does on Linux. Alternatively, sanitize the volume name before building paths.

### Large screenshots committed and a missing stylesheet in the docs
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`docs/index.html:16`](https://github.com/MedicalImageAnalysisTutorials/SlicerCochlea/blob/106bc0d823e08832732215b4692fe752de1b92a9/docs/index.html#L16): docs/index.html references style.css, which is not in the repository, so the published documentation page renders unstyled. About 5 MB of PNG screenshots are committed (Cochlea.png and Screenshots/c.png are byte-identical at 806811 bytes), which is cosmetic but bloats the extension package.
  ```
  <link rel="stylesheet" href="style.css">
  ```
  Suggestion: Add or remove the stylesheet reference and drop the duplicated screenshot.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Reviewed the catalog entry, CMake files, all three Python modules (CochleaReg.py, CochleaSeg.py, VisSimCommon.py), the elastix parameter files, docs and license at the given commit. The extension is Apache-2.0, declares SlicerElastix consistently, installs all Python files via CMake, and has documentation, video tutorials and tests. Main problems are safety/robustness: an unverified zip is downloaded and extracted into the user's home directory when the module is opened, elastix/transformix are launched through shell command strings built from volume node names (shell=True), and error detection of the external processes is effectively broken. No telemetry, no pip installs, no PyTorch, no obfuscation, and no reviewer-directed instructions were found.
Not checked: The VisSimData repository (downloaded zip, atlas models, sample datasets) and its license terms — no network access.; The SlicerElastix extension source and the elastix binaries it provides; I only verified that the dependency is declared in both the catalog entry and CMakeLists.txt.; Whether the exact commit 106bc0d823e08832732215b4692fe752de1b92a9 builds on the Slicer build farm (no CI reports available).; Runtime behavior of the elastix/transformix calls and the ResampleScalarVolume subprocess (cannot execute code).; Binary files (PNG icons, screenshots) were not inspected beyond their sizes.
Questions for the author: Is the VisSimToolsCochlea.zip content (atlas models, parameter files) licensed for redistribution, and can the license be stated in the repository?; Why is the downloaded archive extracted into the user's home directory rather than a dedicated ~/VisSimTools subfolder, and why is the download not verified against OthersSHA256?; Can the Windows elastix/transformix invocations be switched from shell=True command strings to argument lists?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
SlicerCochlea is a well-structured 3D Slicer extension for cochlea image registration and segmentation. All source files, CMake configurations, module implementations, tests, and licensing were thoroughly inspected and adhere to Slicer extension development standards. No blocking or major issues were found.
Not checked: Full execution of tests requiring external dataset downloads and Elastix binaries in a live 3D Slicer runtime environment.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
No malicious or concealed behavior found, and no pip installs, telemetry, or open ports. However, the first-run model download is unconfirmed and runs on GUI load, with a non-standard integrity check that does not cover the zip itself. On Linux/macOS, elastix failures are masked by a check that can never fire. The resampling subprocess call uses shell=True with file-name-derived paths. Global scene side effects and licensing of the downloaded models also need attention. The code is Apache-2.0, and CMake installs the Python modules. Overall: needs fixes (major issues, none blocking).
Not checked: Resource icon files under CochleaReg/Resources/Icons, CochleaSeg/Resources/Icons and VisSimCommon/Resources/Icons were listed but not opened, so the CMake RESOURCES references were not verified.; The remainder of CochleaSeg.py and CochleaReg.py was read; VisSimCommon.py lines 1-80 (imports, VisSimCommonLogic class setup) and the tail of the file were partly read; the ElastixLogic environment helpers (getElastixEnv, getStartupInfo) were not inspected.; The contents of the VisSimToolsCochlea.zip model archive and the sample NRRD datasets were not accessible, so model provenance and the SHA256 values were not verified.; The pinned source revision is the branch 'master'; the exact commit at the catalog entry was not resolved, and no network checks or builds were run.; No CI reports or build logs were available to confirm that the extension builds and that the tests pass.; The docs/index.html content was not read.
Questions for the author: Why is elastix's return code not used on Linux and macOS (VisSimCommon.py lines 539-543), and can the check be switched to returncode with stderr captured?; Can the first-run model download ask the user for consent, state its size, and verify the zip's SHA256 before extraction?; Is the checksum in chkSHA256Sum intended to be a standard SHA256 over the files? If so, which procedure generated the constants?; What license covers the VisSimToolsCochlea.zip models and the sample datasets?; Why does the model zip extract into the home directory root rather than a dedicated folder?

