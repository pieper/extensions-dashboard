# AI review: DTI-ALPS

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/LOAMRI/Slicer-DTI-ALPS.git at commit `6dc1c779810275fedfb2a16cd131c8955e4d5534`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-08T08:56:07Z; cost $0.03

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | ok | ok | ok |
| packaging | ok | ok | minor |
| license | minor | ok | minor |
| soundness | concern | minor | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: A 3D Slicer scripted module that computes the DTI-ALPS index (diffusion tensor image analysis along the perivascular space) from a reconstructed DTI tensor volume plus Projection/Association ROI labels, either user-drawn or bundled 2 mm MNI labels, for researchers studying perivascular clearance (e.g. NMO patients).
- **flash-lite**: DTI-ALPS is a 3D Slicer scripted extension that calculates the Diffusion Tensor Image Analysis Along the Perivascular Space (DTI-ALPS) index from diffusion tensor imaging (DTI) data and ROI label maps, supporting both native space and standard MNI space workflows.
- **haiku**: Provides a Slicer module (DTI_ALPS) that computes the DTI-ALPS index, a diffusion-tensor metric for perivascular space, from a DTI volume and two user-drawn label maps (projection and association ROIs), or from bundled MNI 2 mm labels. It also ships a command-line wrapper (runDTIALPS.py) and two sample datasets for researchers working with diffusion MRI.

## Disagreements (start here)

### D1. All three node selectors are bound to the same parameter name inputVolume
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified, other lines) [`DTI_ALPS/Resources/UI/DTI_ALPS.ui:46`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/Resources/UI/DTI_ALPS.ui#L46): inputDTISelector (lines 46-48), inputProjLabelSelector (78-80) and inputAssocLabelSelector (110-112) all declare SlicerParameterName inputVolume, while DTI_ALPSParameterNode declares inputVolume, inputProjectionLabel and inputAssociationLabel (DTI_ALPS.py:134-136). connectGui therefore binds three widgets to one parameter, so the saved scene state is wrong and the two label parameters are never populated; the computation only works because onApplyButton reads currentNode() directly.
  ```
            <property name="SlicerParameterName" stdset="0">
             <string>inputVolume</string>
            </property>
  ```
  Suggestion: Give each combo its own SlicerParameterName matching the parameter node fields, and drive process() from the parameter node.

### D2. Documented CLI loads the DTI as a scalar volume, so the calculation cannot work
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote verified) [`DTI_ALPS/Resources/runDTIALPS.py:54`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/Resources/runDTIALPS.py#L54): loadVolume creates a vtkMRMLScalarVolumeNode; arrayFromVolume then yields a 3-D array and calculateDTIALPS (line 87) indexes voxel[0][0], raising TypeError. The CLI advertised in docs/index.md:47-90 therefore cannot compute an index. The script also uses the name slicer at line 41 without importing it, relying on Slicer's injected globals, and instantiates the widget representation (line 45) in --no-main-window mode.
  ```
  inputDTI = slicer.util.loadVolume(args.inputDTI)
  ```
  Suggestion: Load with slicer.util.loadDiffusionTensorVolume (or loadNodeFromFile with the tensor file type), import slicer explicitly, and call the logic class directly instead of going through widgetRepresentation().

### D3. GUI cannot select a DTI tensor volume; logic then indexes a 3-D array as if it were 4-D
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`DTI_ALPS/Resources/UI/DTI_ALPS.ui:32`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/Resources/UI/DTI_ALPS.ui#L32): vtkMRMLDiffusionTensorVolumeNode derives from vtkMRMLVolumeNode, not from vtkMRMLScalarVolumeNode, so a tensor volume never appears in inputDTISelector. If the user picks a scalar volume instead, slicer.util.arrayFromVolume returns a 3-D array and calculateDTIALPS does voxel[0][0] (DTI_ALPS.py:346), which raises TypeError. The module's advertised GUI workflow therefore cannot produce an index. The parameter node also declares inputVolume as vtkMRMLDiffusionTensorVolumeNode (DTI_ALPS.py:134), contradicting the UI.
  ```
           <property name="nodeTypes" stdset="0">
            <stringlist notr="true">
             <string>vtkMRMLScalarVolumeNode</string>
            </stringlist>
  ```
  Suggestion: Set nodeTypes to vtkMRMLDiffusionTensorVolumeNode for inputDTISelector (and vtkMRMLLabelMapVolumeNode for the two label selectors), and validate the array rank before indexing.

### D4. MNI option uses the boolean return value of loadNodeFromFile as a node
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`DTI_ALPS/DTI_ALPS.py:390`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/DTI_ALPS.py#L390): slicer.util.loadNodeFromFile returns a success boolean unless returnNode=True is passed, so proj_mni_label/assoc_mni_label become True. checkMNISpaceInput then calls slicer.util.arrayFromVolume(True) (line 304) and calculateDTIALPS receives booleans, so the documented 'Input is in MNI space (2 mm resolution)' workflow fails for every user who checks the box.
  ```
            if not self.checkLabelNode("Projection-label-2mm-MNI"):
                proj_mni_label = slicer.util.loadNodeFromFile(module_path+os.path.sep+"Resources"+os.path.sep+"MNI"+os.path.sep+"Projection-label-2mm-MNI.nii.gz")
  ```
  Suggestion: Use slicer.util.loadNodeFromFile(path, 'VolumeFile', properties={}, returnNode=True)[1] or slicer.util.loadLabelVolume(path), and raise a clear error if loading fails.

### D5. Native-space ROIs are never checked against the DTI grid
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (minor, high confidence, quote verified) [`DTI_ALPS/DTI_ALPS.py:308`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/DTI_ALPS.py#L308): A DTI volume with the same matrix size as the 2 mm MNI template but different spacing, origin or orientation passes the check, and the bundled MNI ROIs are then applied to the wrong anatomy, silently producing a meaningless index. The docstring/UI promise a 2 mm MNI space check.
  ```
            if in_array.shape[:3]==ref_array.shape:
                return True
  ```
  Suggestion: Compare spacing, origin and direction matrix (or use a proper registration/transform check) in addition to shape.
- **haiku** (major, medium confidence, quote verified) [`DTI_ALPS/DTI_ALPS.py:314`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/DTI_ALPS.py#L314): In native space, calculateDTIALPS indexes the DTI array with the label masks' np.where indices without checking that the DTI and label volumes share shape or geometry. Labels on a different grid give a shape IndexError or, if the shapes match by coincidence, silently wrong ROI values and a wrong index. The MNI path does check shape, but the native path does not.
  ```
          dti_vol = slicer.util.arrayFromVolume(inputDTIVolume)
          proj_vol = slicer.util.arrayFromVolume(inputProjLabel)
          assoc_vol = slicer.util.arrayFromVolume(inputAssocLabel)
  
          proj_points = np.where( proj_vol != 0 )
  ```
  Suggestion: Before computing, verify that the label arrays' shapes match dti_vol.shape[:3] and that the node geometries match (for example with vtkMRMLVolumeNode.GetImageData extents or a matrix comparison). Raise a clear ValueError otherwise. Also check for empty ROIs and report them instead of letting ZeroDivisionError surface.

### D6. Sample-data thumbnails reference files that are not shipped
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (minor, medium confidence, quote verified) [`DTI_ALPS/DTI_ALPS.py:95`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/DTI_ALPS.py#L95): Resources/Icons contains only DTI_ALPS.png, so DTI_ALPS1.png/DTI_ALPS2.png thumbnails referenced at lines 95 and 111 do not exist, and the URIs are the unmodified Slicer module-template hashes rather than DTI data. Users opening Sample Data > DTI_ALPS get a broken entry, and the unit test downloads the same placeholder file.
  ```
            thumbnailFileName=os.path.join(iconsPath, 'DTI_ALPS1.png'),
            # Download URL and target file name
            uris="https://github.com/Slicer/SlicerTestingData/releases/download/SHA256/998cb522173839c78657f4bc0ea907cea09fd04e44601f17c82ea27927937b95",
            fileNames='DTI_ALPS1.nrrd',
  ```
  Suggestion: Publish a real DTI sample (e.g. in a GitHub release) with matching thumbnails and checksums, or remove the sample-data registration.
- **haiku** (major, high confidence, quote verified) [`DTI_ALPS/DTI_ALPS.py:95`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/DTI_ALPS.py#L95): registerSampleData points thumbnailFileName at Resources/Icons/DTI_ALPS1.png and DTI_ALPS2.png, but the repository only contains Resources/Icons/DTI_ALPS.png (confirmed by the file listing). The Sample Data module will show a missing or broken thumbnail for both datasets, and the comment in the code asks for these files.
  ```
          thumbnailFileName=os.path.join(iconsPath, 'DTI_ALPS1.png'),
          # Download URL and target file name
          uris="https://github.com/Slicer/SlicerTestingData/releases/download/SHA256/998cb522173839c78657f4bc0ea907cea09fd04e44601f17c82ea27927937b95",
  ```
  Suggestion: Add DTI_ALPS1.png and DTI_ALPS2.png to Resources/Icons (and install them via DTI_ALPS/CMakeLists.txt), or point the thumbnails at the existing icon.


## Findings all reviewers agree on

### Registered unit test is template leftover and cannot pass
major; soundness; raised by deepseek, flash-lite, haiku
- **deepseek** (major, high confidence, quote verified) [`DTI_ALPS/DTI_ALPS.py:484`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/DTI_ALPS.py#L484): process() expects (DTI tensor volume, projection label, association label, bool), but the test passes a scalar volume, a scalar volume and an int threshold, and asserts a scalar range of 695 (line 474) on downloaded sample data. DTI_ALPS/CMakeLists.txt:30 registers this test with slicer_add_python_unittest, so the extension's own ctest fails and gives no regression coverage for the actual index computation.
  ```
            logic.process(inputVolume, outputVolume, threshold, True)
            outputScalarRange = outputVolume.GetImageData().GetScalarRange()
            self.assertEqual(outputScalarRange[0], inputScalarRange[0])
            self.assertEqual(outputScalarRange[1], threshold)
  ```
  Suggestion: Replace the test with a real DTI tensor input plus two small label maps and assert the computed index against a hand-computed value.
- **flash-lite** (minor, high confidence, quote partly verified) [`DTI_ALPS/DTI_ALPS.py:451`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/DTI_ALPS.py#L451): The unit test DTI_ALPSTest in DTI_ALPS.py still contains template/boilerplate code from the Slicer scripted module wizard (testing scalar thresholding on a scalar volume node rather than tensor volumes and label maps for DTI-ALPS calculation). While this does not cause a security risk or crash the extension at runtime, it fails to exercise the actual DTI-ALPS logic.
  ```
      def test_DTI_ALPS1(self):
  ...
            outputVolume = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLScalarVolumeNode")
            threshold = 100
  
            # Test the module logic
  ```
  Suggestion: Update test_DTI_ALPS1 to correctly test DTI-ALPS index calculation using tensor volumes and label maps rather than template boilerplate scalar thresholding code.
- **haiku** (major, high confidence, quote verified) [`DTI_ALPS/DTI_ALPS.py:476`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/DTI_ALPS.py#L476): test_DTI_ALPS1 calls logic.process with a template signature (inputVolume, outputVolume, threshold, True), where process expects (DTI, projLabel, assocLabel, MNISpaceCheck). It then asserts thresholded scalar ranges that this module never produces. Because CMake registers this file with slicer_add_python_unittest, BUILD_TESTING runs will fail and the module has no working regression test of the DTI-ALPS computation.
  ```
          outputVolume = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLScalarVolumeNode")
          threshold = 100
  
          # Test the module logic
  
          logic = DTI_ALPSLogic()
  ```
  Suggestion: Replace the template test with one that builds a small synthetic tensor volume and label maps with known Dxx/Dyy/Dzz values, then asserts the expected DTI-ALPS index from calculateDTIALPS. Remove the threshold assertions and the unused runTest/setUp stubs. Also remove the unused sample-data download from the test, or make it skip when offline.


## Findings from some reviewers

### Apply button is always enabled and the result is not stored in the scene
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`DTI_ALPS/DTI_ALPS.py:255`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/DTI_ALPS.py#L255): The button is enabled even with no inputs selected, so users hit an error dialog instead of a disabled button; the computed index lives in a class attribute (line 283, dti_alps = 0.0) and is not written to the parameter node or scene, so it is lost when the scene is saved/reloaded. The MNI checkbox tooltip (DTI_ALPS.ui:137) is also leftover threshold text that misdescribes the option.
  ```
        def _checkCanApply(self, caller=None, event=None) -> None:
            # TODO: Mudar logica quando tiver o checkbox que a imagem está no espaço MNI padrão
            self.ui.applyButton.enabled = True
  ```
  Suggestion: Enable Apply only when required inputs are set, store the result in the parameter node, and fix the tooltip.

### Bundled MNI ROI label files have no documented source or license
minor; license; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`DTI_ALPS/CMakeLists.txt:9`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/CMakeLists.txt#L9): Projection-label-2mm-MNI.nii.gz and Association-label-2mm-MNI.nii.gz are committed binary label maps derived from some MNI 2 mm template, but neither the repository nor docs/index.md states which template/atlas they come from or under what terms they may be redistributed. The MIT LICENSE covers the code only, so the distribution permission for these bundled files cannot be verified from the repository.
  ```
  file(GLOB DTIALPS_MNI RELATIVE "${CMAKE_CURRENT_SOURCE_DIR}" "Resources/MNI/*.nii.gz")
  ```
  Suggestion: Document the template/atlas of origin, the derivation method and the applicable license/attribution for the two label files (and add a NOTICE if required).
- **haiku** (minor, medium confidence, quote verified) [`DTI_ALPS/CMakeLists.txt:9`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/CMakeLists.txt#L9): Two NIfTI label files (Projection-label-2mm-MNI and Association-label-2mm-MNI) are shipped in the extension, but nothing in the repo says where they came from or under what terms they may be redistributed. The MIT license covers the code only.
  ```
  file(GLOB DTIALPS_MNI RELATIVE "${CMAKE_CURRENT_SOURCE_DIR}" "Resources/MNI/*.nii.gz")
  set(MODULE_PYTHON_RESOURCES
    Resources/Icons/${MODULE_NAME}.png
  ```
  Suggestion: Document the source atlas or ROI derivation and its license (for example in the README or a NOTICE file), or confirm that the authors created the labels and are releasing them under MIT.

### Catalog points to a moving branch rather than a reviewed commit
minor; packaging; raised by haiku; **quote not found in source**
- **haiku** (minor, high confidence, quote file not found) [`DTI-ALPS.json:1`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI-ALPS.json#L1): scm_revision is 'main', so the code a user installs can change after this review without any new catalog review. The reviewed commit was 6dc1c77.
  ```
  "scm_revision": "main",
  ```
  Suggestion: Pin scm_revision to a tagged release or a specific commit hash, and update it when the module changes.

### Help text link is malformed
minor; soundness; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`DTI_ALPS/DTI_ALPS.py:61`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/DTI_ALPS.py#L61): The href attribute opens without a quote, so the documentation link in the module help may not render as a clickable link in Slicer's help panel.
  ```
  This is a module that calculates the DTI-ALPS index from DTI images. More details are found at the <a href=https://slicer-dti-alps.readthedocs.io/en/latest">documentation page</a>
  ```
  Suggestion: Use <a href="https://slicer-dti-alps.readthedocs.io/en/latest/">documentation page</a>.

### Logic stores results on a class attribute and prints to stdout
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`DTI_ALPS/DTI_ALPS.py:283`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/DTI_ALPS.py#L283): dti_alps = 0.0 is a class attribute, so state is shared across logic instances. process() also prints to stdout alongside logging. This is minor, but it makes the batch and CLI paths harder to rely on.
  ```
      dti_alps = 0.0
  ```
  Suggestion: Set self.dti_alps in __init__ and return the value from process(). Use logging rather than print.

### No research-use/clinical disclaimer and no validation of the index
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`docs/index.md:132`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/docs/index.md#L132): The documentation presents the index as usable for evaluating NMO patients (docs/index.md:15, 130) without any statement that it is a research tool not validated for clinical decision-making, and without reporting validation of the implementation against the original Taoka et al. method. Users could over-interpret a single scalar output.
  ```
  ## License
  
  This project is under MIT license and following details are given at the [LICENSE](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/main/LICENSE) file in the project repository.
  ```
  Suggestion: Add a short research-use disclaimer and a note on how the implementation was validated against the published DTI-ALPS definition.

### No validation that label maps match the DTI grid; empty labels cause ZeroDivisionError
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`DTI_ALPS/DTI_ALPS.py:318`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/DTI_ALPS.py#L318): If a label map has a different matrix size than the DTI volume, the np.where indices are out of bounds and indexing raises IndexError; if a label is empty, dxx_proj["points"] stays 0 and line 358 divides by zero. Both surface as a generic 'Failed to compute results.' dialog rather than an actionable message.
  ```
            proj_points = np.where( proj_vol != 0 )
            assoc_points = np.where( assoc_vol != 0)
  
            dti_proj_vals = dti_vol[proj_points]
  ```
  Suggestion: Check shapes and non-empty labels up front and raise ValueError with a specific message.

### runDTIALPS.py relies on an undeclared slicer name and mishandles missing label arguments
minor; utility; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`DTI_ALPS/Resources/runDTIALPS.py:41`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/Resources/runDTIALPS.py#L41): The script uses slicer.modules and slicer.util without importing slicer. It only works when run through Slicer's --python-script, where the global is provided. Without the optional label arguments in native mode, loadLabelVolume(None) is called, which fails with an unclear error.
  ```
  module_path = os.path.dirname(slicer.modules.dti_alps.path)
  ```
  Suggestion: Add 'import slicer' at the top. Check that inputProjLabel and inputAssocLabel are given when --MNISpace is not set, and exit with a clear message otherwise.

### Documentation-only requirements file is not installed into Slicer
info; environment; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`requirements.txt:1`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/requirements.txt#L1): These pins are consumed only by .readthedocs.yaml (line 10) for the mkdocs build; the module itself imports only numpy/vtk/slicer, so no package is installed into Slicer's shared Python environment and nothing Slicer bundles is pinned or downgraded.
  ```
  mkdocstrings==0.26.1
  mkdocstrings-python==1.11.1
  ```
  Suggestion: None required.

### No user data leaves the machine; only user-initiated sample-data download
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`DTI_ALPS/DTI_ALPS.py:97`](https://github.com/LOAMRI/Slicer-DTI-ALPS/blob/6dc1c779810275fedfb2a16cd131c8955e4d5534/DTI_ALPS/DTI_ALPS.py#L97): The only outbound request is the standard Sample Data download, triggered by the user and verified by SHA256; no images, identifiers or telemetry are sent anywhere, and no code or binaries are downloaded and executed.
  ```
            uris="https://github.com/Slicer/SlicerTestingData/releases/download/SHA256/998cb522173839c78657f4bc0ea907cea09fd04e44601f17c82ea27927937b95",
            fileNames='DTI_ALPS1.nrrd',
            # Checksum to ensure file integrity. Can be computed by this command:
            #  import hashlib; print(hashlib.sha256(open(filename, "rb").read()).hexdigest())
            checksums='SHA256:998cb522173839c78657f4bc0ea907cea09fd04e44601f17c82ea27927937b95',
  ```
  Suggestion: None required.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Security, environment and packaging are clean: no network transmission of user data, no pip installs, no eval/exec, MIT license, CMake installs every Python file and resource, and EXTENSION_DEPENDS "NA" matches an empty build_dependencies. The three index admission requirements are met, so per the Extensions Index policy I would recommend merge. However, the module's core paths look functionally broken (non-blocking correctness issues): the DTI selector only lists vtkMRMLScalarVolumeNode so a tensor volume cannot be chosen, the MNI option uses the boolean return of loadNodeFromFile as a node, and the documented CLI loads the DTI as a scalar volume. Bundled MNI ROI labels also lack provenance/license documentation.
Not checked: Could not run Slicer or the module, so the runtime failures (node-type filtering, loadNodeFromFile return value, CLI tensor loading) are derived from reading the code and Slicer API semantics, not from execution.; Could not inspect the binary contents or provenance of DTI_ALPS/Resources/MNI/*.nii.gz, DTI_ALPS.png, Resources/Icons/DTI_ALPS.png or the docs screenshots.; Could not verify that the SampleData URLs resolve or what data they contain (no network access).; Could not verify the repository's git history, maintenance activity, issue tracker or whether commit 6dc1c779810275fedfb2a16cd131c8955e4d5534 is the current tip of main.; Could not verify the ReadTheDocs build or the YouTube tutorials.; Could not check CI/build results for the extension on any platform.
Questions for the author: Which MNI template/atlas and derivation method produced Resources/MNI/Projection-label-2mm-MNI.nii.gz and Association-label-2mm-MNI.nii.gz, and under what license may they be redistributed?; Was the GUI intended to accept vtkMRMLDiffusionTensorVolumeNode? The .ui currently lists only vtkMRMLScalarVolumeNode for the DTI selector.; Has the MNI checkbox path and the runDTIALPS.py CLI been tested end-to-end? Both appear to pass non-node values into calculateDTIALPS.; Are the SampleData entries (DTI_ALPS1/DTI_ALPS2) real DTI datasets, and where are the referenced thumbnail files DTI_ALPS1.png/DTI_ALPS2.png?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
The DTI-ALPS extension is well-structured, follows 3D Slicer conventions, includes clear documentation and tutorials, uses the MIT license, and presents no safety, environment, or packaging concerns. Its unit test contains template boilerplate code that does not test the actual DTI-ALPS logic, which is a minor soundness issue but does not block merging. 🟢 Recommend merge.
Not checked: Execution of unit tests and GUI functionality inside an active 3D Slicer runtime environment.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
Small, readable scripted module with no network calls, no pip installs, no shared-environment changes, and no unsafe deserialization. The MIT license is present and the catalog entry is valid. Main problems are soundness and utility: the built-in unit test is a copied template that calls process() with a wrong signature and asserts intensity-threshold values, so it will fail. Sample-data thumbnails point to files that are not in the repository, native-space ROI geometry is never checked against the DTI grid, and the help-text link is malformed. Recommend fixing the test and the missing assets before wider release.
Not checked: The exact scm_revision 'main' and the upstream repository were not resolved, so the reviewed commit is taken from the task statement only.; The .ui file (DTI_ALPS/Resources/UI/DTI_ALPS.ui) and the MNI NIfTI contents were not read beyond their listing.; Build, CTest and CI status were not available and could not be run.; The docs and the YouTube tutorials were not opened, and the docs mkdocs configuration was not checked.; Slicer API behavior (for example, whether slicer is in scope for --python-script) was not verified against a running Slicer.
Questions for the author: Who created the MNI 2 mm projection and association labels, and under what license can they be redistributed?; Is the Sample Data thumbnail set intended to be added as DTI_ALPS1.png and DTI_ALPS2.png, or should it be removed?; Could you pin scm_revision to a release tag or commit?; Does the unit test pass in a current Slicer build with BUILD_TESTING on? The template test as written appears not to.

