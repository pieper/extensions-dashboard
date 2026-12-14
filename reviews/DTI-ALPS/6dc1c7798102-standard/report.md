# AI review: DTI-ALPS

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/LOAMRI/Slicer-DTI-ALPS.git at commit `6dc1c779810275fedfb2a16cd131c8955e4d5534`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2026-12-14T09:28:28Z; cost $0.04

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | ok | ok | ok |
| packaging | minor | ok | minor |
| license | minor | ok | minor |
| soundness | concern | minor | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | minor issues | minor issues |

## What each reviewer says the extension does

- **deepseek**: A 3D Slicer scripted module that computes the DTI-ALPS index (diffusion tensor image analysis along the perivascular space) from a reconstructed DTI tensor volume plus Projection/Association ROI label maps, or from bundled MNI-2mm label maps. It targets neuroimaging researchers studying perivascular clearance (e.g. NMO patients), via a GUI panel and a `runDTIALPS.py` CLI.
- **flash-lite**: Provides a 3D Slicer scripted module to calculate the Diffusion Tensor Image Analysis Along the Perivascular Space (DTI-ALPS) index from DTI images and label maps.
- **haiku**: DTI-ALPS is a 3D Slicer module that computes the DTI-ALPS index (a diffusion-tensor measure of perivascular space) from a DTI volume and Projection/Association ROI labels, or from bundled MNI 2 mm labels. It is for neuroimaging researchers, through a GUI and a command-line script (runDTIALPS.py).

## Automatic checks (no AI; no vote removes these)

- **check**: Archive committed, [`DTI_ALPS/Resources/MNI/Association-label-2mm-MNI.nii.gz`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/Resources/MNI/Association-label-2mm-MNI.nii.gz)
- **check**: Archive committed, [`DTI_ALPS/Resources/MNI/Projection-label-2mm-MNI.nii.gz`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/Resources/MNI/Projection-label-2mm-MNI.nii.gz)

## Disagreements (start here)

### D1. All three node comboboxes use the same SlicerParameterName 'inputVolume'
single; category soundness; raised by deepseek; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`DTI_ALPS/Resources/UI/DTI_ALPS.ui:46`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/Resources/UI/DTI_ALPS.ui#L46): The same property/value is repeated for inputProjLabelSelector (lines 78-80) and inputAssocLabelSelector (lines 110-112), while DTI_ALPSParameterNode declares three distinct parameters inputVolume, inputProjectionLabel, inputAssociationLabel (DTI_ALPS.py:134-136). connectGui (DTI_ALPS.py:251) therefore binds three widgets to one parameter and leaves two parameters without a widget, so scene save/restore of the ROI selections does not work and selecting a label map in a label combobox writes a label node into the tensor-typed inputVolume parameter, which the wrapper rejects.
  ```
           <property name="SlicerParameterName" stdset="0">
            <string>inputVolume</string>
           </property>
  ```
  Suggestion: Give each combobox its own SlicerParameterName matching the parameter node fields (inputVolume, inputProjectionLabel, inputAssociationLabel).
- haiku on re-check: **rating concern**: Checked DTI_ALPS/Resources/UI/DTI_ALPS.ui lines 46-48, 78-80 and 110-112: all three qMRMLNodeComboBox widgets (inputDTISelector, inputProjLabelSelector, inputAssocLabelSelector) carry `<string>inputVolume</string>` as SlicerParameterName. DTI_ALPS.py lines 134-136 declare three distinct parameters (inputVolume, inputProjectionLabel, inputAssociationLabel), and setParameterNode (line 251) calls connectGui(self.ui). So the two label parameters have no bound widget, and the label selectors write into the tensor-typed inputVolume parameter. The mismatch is real. I did not verify the exact runtime effect (whether the wrapper raises a TypeError on the label node). The computation path is not affected: onApplyButton (lines 266-267) passes widget currentNode() values directly to logic.process, so the calculation still runs. The harm is broken scene save/restore of the ROI selections and a clobbered inputVolume parameter. That is a real soundness defect but not a safety issue, so I'd put it at major severity and concern for soundness.
- flash-lite on re-check: **real: yes, major**: Inspected DTI_ALPS/Resources/UI/DTI_ALPS.ui lines 46, 78, 110: all three qMRMLNodeComboBox widgets have SlicerParameterName set to 'inputVolume', whereas DTI_ALPSParameterNode declares inputVolume, inputProjectionLabel, and inputAssociationLabel. This is a real major soundness issue breaking parameter binding and GUI saving/restoring.
- deepseek on re-check: **rating concern**: Verified in DTI_ALPS/Resources/UI/DTI_ALPS.ui: the DTI combobox uses `<string>inputVolume</string>` (lines 46-48) and both label comboboxes repeat the identical property: lines 78-80 `          <property name="SlicerParameterName" stdset="0">` / `          <string>inputVolume</string>` and lines 110-112 the same. DTI_ALPS/DTI_ALPS.py:134-136 declares three distinct parameters (`inputVolume: vtkMRMLDiffusionTensorVolumeNode`, `inputProjectionLabel: vtkMRMLLabelMapVolumeNode`, `inputAssociationLabel: vtkMRMLLabelMapVolumeNode`), and DTI_ALPS.py:251 `self._parameterNodeGuiTag = self._parameterNode.connectGui(self.ui)` binds widgets by that name, so three widgets write one parameter and two parameters have no widget. Consequence: scene save/restore of the ROI selections does not work, and picking a label map in the projection/association comboboxes tries to assign a vtkMRMLLabelMapVolumeNode to the tensor-typed inputVolume parameter, which the parameterNodeWrapper type check rejects (traceback in the console). The computation itself still runs because onApplyButton (DTI_ALPS.py:266-267) reads `currentNode()` directly, so this is a real functional/state-persistence defect, not a safety 

### D2. GUI DTI selector only allows scalar volumes, but the module requires a diffusion tensor volume
single; category soundness; raised by deepseek; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`DTI_ALPS/Resources/UI/DTI_ALPS.ui:32`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/Resources/UI/DTI_ALPS.ui#L32): inputDTISelector is limited to vtkMRMLScalarVolumeNode, while DTI_ALPSParameterNode declares `inputVolume: vtkMRMLDiffusionTensorVolumeNode` (DTI_ALPS.py:134) and calculateDTIALPS indexes the array as `voxel[0][0]`, `voxel[1][1]`, `voxel[2][2]` (DTI_ALPS.py:346-353), which only works for a 5-D tensor array. A user with a reconstructed DTI tensor volume therefore cannot select it in the GUI, and if a scalar volume is selected the parameter-node type check or the tensor indexing fails. The module's advertised primary workflow is unusable from the GUI.
  ```
           <property name="nodeTypes" stdset="0">
            <stringlist notr="true">
             <string>vtkMRMLScalarVolumeNode</string>
            </stringlist>
  ```
  Suggestion: Set the DTI selector's nodeTypes to vtkMRMLDiffusionTensorVolumeNode (and keep label selectors as vtkMRMLLabelMapVolumeNode).
- haiku on re-check: **rating concern**: DTI_ALPS.ui lines 32-36 restrict inputDTISelector to `<string>vtkMRMLScalarVolumeNode</string>`. DTI_ALPS.py line 134 declares `inputVolume: vtkMRMLDiffusionTensorVolumeNode`, and calculateDTIALPS (lines 345-353) indexes voxel[0][0], voxel[1][1] and voxel[2][2], which requires the 3x3 tensor shape. A diffusion tensor node will not appear in the scalar-only combobox, so the advertised primary input cannot be selected in the GUI. Selecting a scalar volume would fail at the tensor indexing (voxel is a scalar, so voxel[0] raises). I did not verify the MRML class hierarchy in this repo (I believe the DTI node is not a ScalarVolumeNode subclass), so the 'cannot select' claim rests on that belief. The rest is verified from the code. This is a functional blocker for the main workflow, not a safety issue, so major severity and concern for soundness.
- flash-lite on re-check: **real: yes, major**: Inspected DTI_ALPS/Resources/UI/DTI_ALPS.ui lines 32-36: inputDTISelector limits nodeTypes to vtkMRMLScalarVolumeNode, but DTI_ALPSParameterNode expects vtkMRMLDiffusionTensorVolumeNode (line 134) and logic indexes tensor arrays. This is a real major soundness issue making the UI unusable for DTI volumes.
- deepseek on re-check: **rating concern**: Verified: DTI_ALPS/Resources/UI/DTI_ALPS.ui:32-36 restricts inputDTISelector to `          <property name="nodeTypes" stdset="0">` / `           <stringlist notr="true">` / `            <string>vtkMRMLScalarVolumeNode</string>` with showChildNodeTypes false (lines 37-39), while DTI_ALPS.py:134 declares `inputVolume: vtkMRMLDiffusionTensorVolumeNode` and DTI_ALPS.py:345-353 indexes each voxel as `voxel[0][0]`, `voxel[1][1]`, `voxel[2][2]`, which requires the 5-D tensor array from a diffusion tensor volume. vtkMRMLDiffusionTensorVolumeNode is not a child of vtkMRMLScalarVolumeNode, so a reconstructed tensor volume is not offered in the combobox; and if a scalar volume is chosen, arrayFromVolume returns a 3-D array and `voxel[0][0]` raises a TypeError. The advertised GUI workflow (docs/index.md:37 'it only requires a DTI image (using the tensorial orientation space)') is therefore not usable as written. Real defect, major; soundness = concern (ordinary correctness bug, no path to harm).


## Findings all reviewers agree on

### Unit test calls process() with an incompatible signature and will fail
major; soundness; raised by deepseek, flash-lite, haiku
- **deepseek** (minor, high confidence, quote verified) [`DTI_ALPS/DTI_ALPS.py:484`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/DTI_ALPS.py#L484): DTI_ALPS/CMakeLists.txt:30 registers this test via slicer_add_python_unittest, but the test calls process() with a scalar volume and an int threshold, which does not match `process(inputDTIVolume, inputProjLabel, inputAssocLabel, MNISpaceCheck)` (DTI_ALPS.py:363-367); it also asserts a scalar range of 695 from a placeholder SlicerTestingData download. The test will error rather than exercise the DTI-ALPS computation, so CI gives no real coverage.
  ```
          logic.process(inputVolume, outputVolume, threshold, True)
          outputScalarRange = outputVolume.GetImageData().GetScalarRange()
          self.assertEqual(outputScalarRange[0], inputScalarRange[0])
          self.assertEqual(outputScalarRange[1], threshold)
  ```
  Suggestion: Rewrite the test to load a tensor volume plus Projection/Association labels and assert a plausible DTI-ALPS value, or remove the test registration.
- **flash-lite** (minor, high confidence, quote verified) [`DTI_ALPS/DTI_ALPS.py:476`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/DTI_ALPS.py#L476): 
  ```
          outputVolume = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLScalarVolumeNode")
          threshold = 100
  
          # Test the module logic
  
          logic = DTI_ALPSLogic()
  ```
  Suggestion: Update the unit test to correctly test DTI_ALPSLogic.calculateDTIALPS or process with proper diffusion tensor nodes and labels.
- **haiku** (major, high confidence, quote verified) [`DTI_ALPS/DTI_ALPS.py:484`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/DTI_ALPS.py#L484): process() is defined as process(inputDTIVolume, inputProjLabel, inputAssocLabel, MNISpaceCheck). The test passes a scalar output node and an integer threshold, copied from a template. The test also asserts image-scalar ranges that do not describe DTI-ALPS output. It fails whenever run, and the module's slicer_add_python_unittest makes this a CTest failure. It does not affect user runs, but it is a maintenance and CI problem.
  ```
  logic.process(inputVolume, outputVolume, threshold, True)
  ```
  Suggestion: Replace the test with a real check: load DTI_ALPS1 and the bundled MNI labels, run calculateDTIALPS or process, and assert the returned index against a reference value within tolerance.


## Findings from some reviewers

### Bundled MNI label maps have no documented provenance or license
minor; license; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`DTI_ALPS/CMakeLists.txt:9`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/CMakeLists.txt#L9): The extension redistributes two NIfTI label maps derived from the MNI 2 mm template (Resources/MNI/Projection-label-2mm-MNI.nii.gz, Association-label-2mm-MNI.nii.gz) without stating their origin or terms, while LICENSE covers only the MIT-licensed code. MNI template derivatives often carry attribution requirements, so users/distributors cannot tell whether redistribution is permitted.
  ```
  file(GLOB DTIALPS_MNI RELATIVE "${CMAKE_CURRENT_SOURCE_DIR}" "Resources/MNI/*.nii.gz")
  ```
  Suggestion: Document the source of the MNI label maps and their license/attribution in the README or docs.

### CLI script loads the DTI input as a scalar volume and depends on a widget instance
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`DTI_ALPS/Resources/runDTIALPS.py:54`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/Resources/runDTIALPS.py#L54): loadVolume creates a scalar volume node, so arrayFromVolume returns a 4-D array without the 3x3 tensor and calculateDTIALPS (line 87) will fail on `voxel[0][0]`. The script also obtains logic via `slicer.modules.dti_alps.widgetRepresentation().self()` (line 45), which requires the module widget to be instantiated in a headless `--no-main-window` run, and uses `slicer` without importing it. The documented CLI workflow is therefore likely to fail for users.
  ```
  inputDTI = slicer.util.loadVolume(args.inputDTI)
  ```
  Suggestion: Load the tensor with slicer.util.loadVolume(..., properties={'labelmap': False}) / loadNodeFromFile for a diffusion tensor volume, and instantiate DTI_ALPSLogic directly instead of going through the widget.

### MNI label lookup reuses any scene node with the same name and leaves loaded labels in the scene
minor; soundness; raised by deepseek, haiku
- **deepseek** (info, medium confidence, quote verified) [`DTI_ALPS/DTI_ALPS.py:391`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/DTI_ALPS.py#L391): The two flagged archives are ~2 KB each, are installed by the CMake glob (DTI_ALPS/CMakeLists.txt:9-14) and are loaded as label volumes by the MNI workflow (also runDTIALPS.py:65-66). They are ordinary NIfTI resources, not obfuscated payloads; I could not decompress them to verify voxel contents. Looks like a harmless, intended resource commit.
  ```
              proj_mni_label = slicer.util.loadNodeFromFile(module_path+os.path.sep+"Resources"+os.path.sep+"MNI"+os.path.sep+"Projection-label-2mm-MNI.nii.gz")
  ```
  Suggestion: No action needed beyond documenting provenance (see license finding).
- **haiku** (minor, medium confidence, quote verified) [`DTI_ALPS/DTI_ALPS.py:390`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/DTI_ALPS.py#L390): The code picks up any scene node named Projection-label-2mm-MNI, regardless of its content, and otherwise loads a new copy that stays in the scene. A user-created node with that name would silently be used as the reference. The space check also compares only array shape, not affine or origin, so a volume with the same voxel grid but a different physical placement passes.
  ```
  if not self.checkLabelNode("Projection-label-2mm-MNI"):
  ```
  Suggestion: Load the bundled labels into a private or temporary node, or check the node's content and geometry before reusing it.

### Malformed help link in module help text
minor; utility; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`DTI_ALPS/DTI_ALPS.py:61`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/DTI_ALPS.py#L61): The href attribute is missing its opening quote, so the documentation link in the module help may not render as a link.
  ```
  This is a module that calculates the DTI-ALPS index from DTI images. More details are found at the <a href=https://slicer-dti-alps.readthedocs.io/en/latest">documentation page</a>
  ```
  Suggestion: Write the link as <a href="https://slicer-dti-alps.readthedocs.io/en/latest/">.

### No research/clinical-use disclaimer for a quantitative imaging biomarker
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`docs/index.md:126`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/docs/index.md#L126): The docs present the index as usable for evaluating NMO patients (docs/index.md:15) and cite a preliminary ISMRM abstract, but nowhere state that the output is a research index, not a validated diagnostic measure, and that the ROI placement/MNI assumption affects the value. Users could over-interpret a single number.
  ```
  ## Cite this tool
  
  We hope that the `DTI-ALPS` can be helpful for your applications. If possible, recall to cite at least one of the following publications:
  ```
  Suggestion: Add a short disclaimer that DTI-ALPS is a research metric and not intended for clinical diagnosis.

### Provenance and license of bundled MNI ROI labels is undocumented
minor; license; raised by haiku; **quote not found in source**
- **haiku** (minor, medium confidence, quote quote not found) [`DTI_ALPS/Resources/MNI/Association-label-2mm-MNI.nii.gz:1`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/Resources/MNI/Association-label-2mm-MNI.nii.gz#L1): The label volumes are derived atlas ROIs that the module distributes. Neither the repository nor the LICENSE says where they came from or whether their terms allow redistribution. The MIT LICENSE covers the author's code only.
  ```
  file: DTI_ALPS/Resources/MNI/Association-label-2mm-MNI.nii.gz (1952 bytes, binary)
  ```
  Suggestion: State the origin of the MNI ROI labels and confirm that their terms allow redistribution, for example in the README or a NOTICE file.

### Sample-data thumbnails referenced by code are not present in Resources/Icons
minor; packaging; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`DTI_ALPS/DTI_ALPS.py:95`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/DTI_ALPS.py#L95): Resources/Icons contains only DTI_ALPS.png, so the Sample Data entries DTI_ALPS1/DTI_ALPS2 (lines 89-118) point at nonexistent thumbnails, and their URIs are the template's placeholder SlicerTestingData SHA256 links rather than real DTI data. Users opening Sample Data will see broken entries and downloads that fail.
  ```
          thumbnailFileName=os.path.join(iconsPath, 'DTI_ALPS1.png'),
  ```
  Suggestion: Either ship the thumbnails and real sample DTI data (e.g. in a GitHub release) or remove the registerSampleData boilerplate.
- **haiku** (minor, high confidence, quote verified) [`DTI_ALPS/DTI_ALPS.py:95`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/DTI_ALPS.py#L95): Resources/Icons contains only DTI_ALPS.png (per the file listing). The sample-data entries DTI_ALPS1 and DTI_ALPS2 point to thumbnails that do not exist, so the Sample Data module shows a missing or broken thumbnail. The download and load still work.
  ```
  thumbnailFileName=os.path.join(iconsPath, 'DTI_ALPS1.png'),
  ```
  Suggestion: Add DTI_ALPS1.png and DTI_ALPS2.png to Resources/Icons, or remove the thumbnailFileName argument.

### Automatic check: committed MNI label archives (flagged)
info; packaging; raised by haiku; **quote not found in source**
- **haiku** (info, high confidence, quote quote not found) [`DTI_ALPS/Resources/MNI/Projection-label-2mm-MNI.nii.gz:1`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/Resources/MNI/Projection-label-2mm-MNI.nii.gz#L1): These are small (about 2 KB) binary label volumes that the module loads on purpose through loadNodeFromFile and loadLabelVolume (DTI_ALPS.py lines 391 and 396; runDTIALPS.py lines 65-66). They are not large, so committing them is reasonable. They are flagged only because they are binary. The same applies to Association-label-2mm-MNI.nii.gz. This looks like a harmless, deliberate choice, not concealment.
  ```
  file: DTI_ALPS/Resources/MNI/Projection-label-2mm-MNI.nii.gz (1960 bytes, binary)
  ```
  Suggestion: Document the source and provenance of the two MNI label files in the repository, next to their license terms.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
No safety, environment, license or packaging blockers: no network transmission of user data, no pip installs, no eval/pickle/subprocess, MIT license, CMake installs every imported Python file, EXTENSION_DEPENDS "NA" matches empty build_dependencies. The two committed .nii.gz files are small (~2 KB) MNI ROI label maps actually used by the code — not obfuscated payloads. However the GUI is functionally broken: the DTI selector only offers scalar volumes while the module needs a tensor volume, and all three comboboxes share the same SlicerParameterName. The bundled test is unmodified template boilerplate that cannot pass. These are ordinary bugs (non-blocking for merge per index policy) but should be fixed.
Not checked: Contents of the two committed .nii.gz files (binary; only size and code usage verified); Whether the SlicerTestingData placeholder URLs at DTI_ALPS.py:97 and :113 resolve to real data (no network access); Whether the extension builds and the registered unit test runs in CI (no execution environment); Whether parameterNodeWrapper raises at connectGui time for the duplicate SlicerParameterName / missing defaults (reasoned from code, not executed); Runtime behavior of runDTIALPS.py under Slicer --python-script
Questions for the author: Why is the DTI input selector restricted to vtkMRMLScalarVolumeNode when the parameter node expects a vtkMRMLDiffusionTensorVolumeNode?; All three comboboxes declare SlicerParameterName 'inputVolume' — was the parameter-node wiring ever tested with scene save/reload?; Are the Sample Data entries DTI_ALPS1/DTI_ALPS2 real datasets, or leftover template placeholders?; What is the source and license of the bundled MNI 2 mm Projection/Association label maps?; Does runDTIALPS.py work end-to-end, given it loads the DTI input with slicer.util.loadVolume (scalar)?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): minor issues
The Slicer-DTI-ALPS extension provides a well-structured scripted module and command-line helper script to calculate the DTI-ALPS index from diffusion tensor images. The code is safe, uses standard Slicer patterns, has a valid MIT license, and is properly packaged via CMake. The only noted issue is that the unit test template was left with unrelated thresholding logic and does not actually test the DTI-ALPS calculation method. Overall, it merits a recommendation to merge.
Not checked: External documentation links; YouTube video content

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
I found no malicious or concealed behavior, no network access beyond checksummed sample-data downloads, and no environment changes. The two flagged archives are small, expected MNI ROI labels that the code loads on purpose. Issues are soundness and packaging: the unit test calls process() with a wrong signature and would fail, the sample-data thumbnails referenced in code are missing from the repo, and the MNI label provenance and license are not documented. Overall the entry looks usable with minor fixes.
Not checked: The Qt UI file DTI_ALPS/Resources/UI/DTI_ALPS.ui was not read, so widget names and the MNISpaceCheckBox wiring were not verified.; The MNI NIfTI contents, their geometry, and their provenance were not inspected; I did not run any code.; I did not run the test suite, the CLI, or any build. The test failure is inferred from reading the code.; The sample-data SHA256 targets and the external download URLs were not fetched or verified.; The Testing/Python test file referenced in the listing was not readable with the tool, so its contents are unknown.; The docs assets and DTI_ALPS.png were not inspected beyond their listed sizes.; The remote repository state at commit 6dc1c779810275fedfb2a16cd131c8955e4d5534 was not fetched; I reviewed the file contents supplied in the prompt and the listing.
Questions for the author: Where did the two MNI 2 mm ROI label files come from, and what license covers them?; Are DTI_ALPS1.png and DTI_ALPS2.png intended to be in Resources/Icons? They are referenced in code but absent.; Is the unit test in DTI_ALPS.py meant to be replaced? The current one calls process() with a wrong signature.

