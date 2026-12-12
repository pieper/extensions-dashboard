# AI review: SlicerPRISMRendering

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/ETS-vis-interactive/SlicerPRISMRendering at commit `38dec396ab67a673ffffef9b12a0553352cbbc75`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-09T06:15:51Z; cost $0.06

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | ok | ok |
| environment | minor | ok | ok |
| packaging | concern | ok | minor |
| license | ok | ok | ok |
| soundness | concern | ok | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | no concerns | minor issues |

## What each reviewer says the extension does

- **deepseek**: SlicerPRISMRendering exposes the PRISM framework for customizable GPU volume rendering: it lets a Slicer user pick from several advanced volume-rendering effects (Outline, Sphere Carving, Echo Volume, ChromaDepth, Opacity Peeling, Plane Intersecting) or write their own fragment-shader replacements, with parameter widgets and sample data. It targets researchers and developers exploring non-standard volume rendering, not routine clinical use.
- **flash-lite**: SlicerPRISMRendering is a 3D Slicer scripted loadable module providing an implementation of the PRISM customizable volume rendering framework with various custom shaders (Outline, Sphere Carving, Chroma Depth, etc.).
- **haiku**: SlicerPRISMRendering is a Slicer scripted module that adds a set of GPU volume-rendering shader effects (outline, opacity peeling, sphere carving, echo volume, chroma depth, plane intersecting) on top of the built-in Volume Rendering module. It is aimed at researchers who want to prototype custom volume-rendering shaders, and it can download sample volumes from the ETS database on user request.

## Disagreements (start here)

### D1. Deprecated/removed Python modules `imp` and `distutils` break on newer Python
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (minor, medium confidence, quote verified) [`PRISMRendering/PRISMRendering.py:9`](https://github.com/ETS-vis-interactive/SlicerPRISMRendering/blob/38dec396ab67a673ffffef9b12a0553352cbbc75/PRISMRendering/PRISMRendering.py#L9): `imp` was removed in Python 3.12 and `distutils` is no longer bundled from 3.12 on; the same imports appear in PRISMRenderingLogic.py:6 and :12. On a Slicer build using Python 3.12+ the module fails at import time, so the extension does not load at all. Neither symbol appears to be used in the code.
  ```
  import imp
  import shutil
  import textwrap
  import importlib.util
  import inspect
  from pathlib import Path
  ```
  Suggestion: Delete the unused `imp` and `distutils.util.strtobool` imports (and the other unused imports) so the module imports cleanly on current Slicer versions.
- **haiku** (major, high confidence, quote verified) [`PRISMRendering/PRISMRendering.py:9`](https://github.com/ETS-vis-interactive/SlicerPRISMRendering/blob/38dec396ab67a673ffffef9b12a0553352cbbc75/PRISMRendering/PRISMRendering.py#L9): The module imports `imp` and `distutils.util.strtobool` at import time. Both are removed in Python 3.12, and distutils is deprecated earlier. When Slicer moves to a Python version without these modules, the module fails to load. The imports are unused in the code I read, so removing them is low-risk.
  ```
  import imp
  import shutil
  import textwrap
  import importlib.util
  import inspect
  from pathlib import Path
  ```
  Suggestion: Remove the unused `imp` and `distutils` imports. Also check PRISMRenderingLogic.py lines 6 and 12, which have the same imports.

### D2. EchoVolumeShader.py is not installed by CMake, so the Echo Volume shader is missing from the packaged extension
single; category packaging; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`PRISMRendering/CMakeLists.txt:5`](https://github.com/ETS-vis-interactive/SlicerPRISMRendering/blob/38dec396ab67a673ffffef9b12a0553352cbbc75/PRISMRendering/CMakeLists.txt#L5): The list installs ChromaDepthShader, CustomShader, OpacityPeelingShader, OutlineShader, PlaneIntersectingShader and SphereCarvingShader but not PRISMRenderingShaders/EchoVolumeShader.py. CustomShader.GetAllShaderClassNames() discovers shaders by walking the installed PRISMRenderingShaders directory (CustomShader.py:90-100), so in an installed extension the 'Echo Volume' entry silently disappears from the shader combobox even though it is documented (docs/source/images/tutorials/allShaders/EchoVolume/). Resources/shaderTags.json is likewise not listed in MODULE_PYTHON_RESOURCES.
  ```
  set(MODULE_PYTHON_SCRIPTS
    ${MODULE_NAME}.py
    PRISMRenderingLogic/__init__.py
    PRISMRenderingLogic/PRISMRenderingLogic.py
    PRISMRenderingShaders/__init__.py
    PRISMRenderingShaders/ChromaDepthShader.py
  ```
  Suggestion: Add PRISMRenderingShaders/EchoVolumeShader.py (and Resources/shaderTags.json if it is meant to ship) to the CMake lists, and prefer an explicit shader registry over directory walking so omissions fail loudly.

### D3. Module deletes any scene node named 'Volume', including the user's own volume
single; category safety; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`PRISMRendering/PRISMRendering.py:466`](https://github.com/ETS-vis-interactive/SlicerPRISMRendering/blob/38dec396ab67a673ffffef9b12a0553352cbbc75/PRISMRendering/PRISMRendering.py#L466): The same name-based removal is repeated at lines 478 and 609-610 (onSampleDataButtonClicked and onVolumeRenderingCheckBoxToggled). 'Volume' is a very common default node name in Slicer (e.g. a file loaded as Volume.nrrd, or a node created by another module). Toggling the volume-rendering checkbox or pressing the sample-data button therefore removes the first node with that name from the scene without confirmation, discarding any unsaved in-scene work that referenced it. The intent is only to remove the module's own test volume created in createTestVolume (line 442, nodeName = "Volume").
  ```
          if slicer.mrmlScene.GetFirstNodeByName('Volume'):
              slicer.mrmlScene.RemoveNode(slicer.mrmlScene.GetFirstNodeByName('Volume'))
  ```
  Suggestion: Keep a reference/ID to the test volume node the module creates and remove exactly that node (or give it a unique name such as 'PRISMTestVolume'), never a node looked up by a generic name.

### D4. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: ok (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku ok

### D5. Rating of packaging
rating dispute; category packaging; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (concern, ok, minor)**
Ratings: deepseek concern, flash-lite ok, haiku minor

### D6. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern


## Findings from some reviewers

### Build artifacts committed to the source repository
minor; packaging; raised by deepseek, haiku; **quote not found in source**
- **deepseek** (minor, high confidence, quote quote not found) [`PRISMRendering/build/CMakeCache.txt:1`](https://github.com/ETS-vis-interactive/SlicerPRISMRendering/blob/38dec396ab67a673ffffef9b12a0553352cbbc75/PRISMRendering/build/CMakeCache.txt#L1): PRISMRendering/build/ contains CMakeCache.txt, CMakeConfigureLog.yaml and compiler-identification sources (CMakeCCompilerId.c, CMakeCXXCompilerId.cpp) generated by a local configure. These are machine-specific artifacts that leak local paths and add noise to the extension source; .gitignore does not exclude build/.
  ```
  PRISMRendering/build/CMakeCache.txt  (14195 bytes)
  ```
  Suggestion: Remove PRISMRendering/build/ from the repository and add 'build/' to .gitignore.
- **haiku** (minor, high confidence, quote no quote) [`PRISMRendering/build/CMakeCache.txt:1`](https://github.com/ETS-vis-interactive/SlicerPRISMRendering/blob/38dec396ab67a673ffffef9b12a0553352cbbc75/PRISMRendering/build/CMakeCache.txt#L1): PRISMRendering/build/ contains CMakeCache.txt and CMakeFiles from a local configure run. These are machine-specific build artifacts that should not be in source control. They can confuse CMake and inflate the repository.
  Suggestion: Delete PRISMRendering/build/ from the repository and add it to .gitignore.

### Duplicate method definition and missing call parentheses
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`PRISMRendering/PRISMRendering.py:686`](https://github.com/ETS-vis-interactive/SlicerPRISMRendering/blob/38dec396ab67a673ffffef9b12a0553352cbbc75/PRISMRendering/PRISMRendering.py#L686): `currentNode` is a method, so the test is always true and the view-setup widgets are shown even with no volume selected. In addition, onEnableRotationCheckBoxToggled is defined twice (lines 545 and 647), the second definition silently replacing the first, and onApplyButton (line 720) references self.ui.inputSelector/outputSelector widgets that do not exist in this module's UI.
  ```
              if self.ui.imageSelector.currentNode is not None:
                  self.ui.viewSetupCollapsibleButton.show()
                  self.ui.volumeRenderingCheckBox.show()
  ```
  Suggestion: Call currentNode(), remove the duplicated slot, and delete the leftover template onApplyButton code.

### Echo Volume shader changes a global view-node setting
minor; environment; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`PRISMRendering/PRISMRenderingShaders/EchoVolumeShader.py:146`](https://github.com/ETS-vis-interactive/SlicerPRISMRendering/blob/38dec396ab67a673ffffef9b12a0553352cbbc75/PRISMRendering/PRISMRenderingShaders/EchoVolumeShader.py#L146): Selecting the Echo Volume shader turns on volume-rendering surface smoothing for the first view node in the scene (and resetVolumeProperty at line 202 turns it off again), which changes rendering of all volumes in that view, not just the one being edited. The original value is not saved/restored, so a user's prior setting can be lost.
  ```
      slicer.mrmlScene.GetFirstNodeByClass("vtkMRMLViewNode").SetVolumeRenderingSurfaceSmoothing(True)
  ```
  Suggestion: Save the previous value and restore it in resetVolumeProperty, or avoid touching the view node.

### FloatParam.setValue discards out-of-range values instead of clamping
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`PRISMRendering/PRISMRenderingParams/FloatParam.py:38`](https://github.com/ETS-vis-interactive/SlicerPRISMRendering/blob/38dec396ab67a673ffffef9b12a0553352cbbc75/PRISMRendering/PRISMRenderingParams/FloatParam.py#L38): Only the else branch assigns self.value, so a value outside [min, max] leaves the parameter at its previous value while the local variable is clamped and discarded. Restoring parameters from a saved scene with values outside the slider range silently keeps stale values.
  ```
      if value < self.minValue:
        value = self.minValue
      elif value > self.maxValue:
        value = self.maxValue
      else:
        self.value = value
  ```
  Suggestion: Assign self.value = clamped value in all branches (as IntParam does).

### Icon path built relative to the script directory is fragile
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`PRISMRendering/PRISMRendering.py:332`](https://github.com/ETS-vis-interactive/SlicerPRISMRendering/blob/38dec396ab67a673ffffef9b12a0553352cbbc75/PRISMRendering/PRISMRendering.py#L332): loadIcons joins '../PRISMRendering/Resources/Icons' onto the script directory. That path resolves only if the module is installed in a specific layout. Otherwise icons silently fail to load and only a print is emitted. `reloadIconPath` also contains an acknowledged TODO ('this is not working').
  ```
  script_dir = os.path.dirname(__file__)
          resources_dir = os.path.join(script_dir, "../PRISMRendering/Resources/Icons")
  ```
  Suggestion: Use self.resourcePath(...) or a path relative to the module's own directory, and report missing icons through logging rather than print.

### License copyright holder does not match the extension authors
minor; license; raised by deepseek, haiku
- **deepseek** (info, medium confidence, quote verified) [`LICENSE.txt:1`](https://github.com/ETS-vis-interactive/SlicerPRISMRendering/blob/38dec396ab67a673ffffef9b12a0553352cbbc75/LICENSE.txt#L1): The BSD-3 text permits distribution, but the copyright line still names PerkLab from the extension template rather than the ÉTS authors listed in README.md and CMakeLists.txt, which makes the provenance of the license grant ambiguous for downstream redistributors.
  ```
  BSD 3-Clause License
  
  Copyright (c) 2018, PerkLab
  All rights reserved.
  ```
  Suggestion: Update the copyright holder line to the actual authors/institution.
- **haiku** (minor, medium confidence, quote verified) [`LICENSE.txt:3`](https://github.com/ETS-vis-interactive/SlicerPRISMRendering/blob/38dec396ab67a673ffffef9b12a0553352cbbc75/LICENSE.txt#L3): The BSD-3 text names 'PerkLab' (2018) as copyright holder, which looks copied from the Slicer extension template. The authors listed in README and CMake are ETS researchers. Distribution is still permitted under BSD-3, but the attribution is inconsistent and could mislead users about provenance.
  ```
  Copyright (c) 2018, PerkLab
  ```
  Suggestion: Update the copyright line to the actual copyright holder(s) and year, or confirm that PerkLab holds the rights.

### Malformed homepage URL in CMake metadata
minor; packaging; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`CMakeLists.txt:7`](https://github.com/ETS-vis-interactive/SlicerPRISMRendering/blob/38dec396ab67a673ffffef9b12a0553352cbbc75/CMakeLists.txt#L7): Dots were stripped from the URL, so the extension homepage link is broken; README.md:25 has the same malformed link. This is descriptive metadata only and does not affect building or loading.
  ```
  set(EXTENSION_HOMEPAGE "https://githubcomets-vis-interactiveslicerprismrendering.readthedocs.io")
  ```
  Suggestion: Use https://ets-vis-interactive.github.io/SlicerPRISM/ (as in PRISMRendering.py:52) or the readthedocs URL with dots restored.
- **haiku** (minor, high confidence, quote verified) [`CMakeLists.txt:7`](https://github.com/ETS-vis-interactive/SlicerPRISMRendering/blob/38dec396ab67a673ffffef9b12a0553352cbbc75/CMakeLists.txt#L7): EXTENSION_HOMEPAGE is missing the '/' separators, so it points to a non-existent host. The same host string appears in the README link. Users following the Extension Manager homepage link will get a broken page.
  ```
  set(EXTENSION_HOMEPAGE "https://githubcomets-vis-interactiveslicerprismrendering.readthedocs.io")
  ```
  Suggestion: Set EXTENSION_HOMEPAGE to the real documentation URL, for example https://ets-vis-interactive.github.io/SlicerPRISM/ or the readthedocs URL with correct separators.

### Mis-indented elif prevents restoring the volume selector from the parameter node
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified, other lines) [`PRISMRendering/PRISMRendering.py:1017`](https://github.com/ETS-vis-interactive/SlicerPRISMRendering/blob/38dec396ab67a673ffffef9b12a0553352cbbc75/PRISMRendering/PRISMRendering.py#L1017): This elif is attached to `if value != ''` (line 1068) instead of the widgetClassName chain, so the node combobox is only restored when the parameter value is empty, and the branch is unreachable for the intended case. Saved volume selection is therefore not restored reliably when the scene is reopened.
  ```
          elif widgetClassName == "qMRMLNodeComboBox":
              w.setCurrentNodeID(parameterNode.GetNodeReferenceID(w.name))
  ```
  Suggestion: Move the qMRMLNodeComboBox branch into the widgetClassName if/elif chain.

### No active automated tests
minor; utility; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`PRISMRendering/Testing/Python/CMakeLists.txt:2`](https://github.com/ETS-vis-interactive/SlicerPRISMRendering/blob/38dec396ab67a673ffffef9b12a0553352cbbc75/PRISMRendering/Testing/Python/CMakeLists.txt#L2): The only test registration is commented out and there is no ModuleTest file, so the extension ships with no automated coverage of shader setup, parameter-node round-tripping or sample-data loading, which is where most of the fragile code lives.
  ```
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Add at least a smoke test that opens the module, selects a volume and each shader, and verifies the parameter node round-trip.
- **haiku** (minor, high confidence, quote verified) [`PRISMRendering/Testing/Python/CMakeLists.txt:2`](https://github.com/ETS-vis-interactive/SlicerPRISMRendering/blob/38dec396ab67a673ffffef9b12a0553352cbbc75/PRISMRendering/Testing/Python/CMakeLists.txt#L2): The only test registration is commented out, and the module has no unittest test case that exercises the shaders or the parameter node. Regressions in the GUI/parameter-node logic, which is complex, would not be caught.
  ```
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Add a basic test that instantiates the logic, sets up a volume and checks that each shader's parameters are created without error.

### Opening the module hides all volume-rendering display nodes in the user's scene
minor; environment; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`PRISMRendering/PRISMRenderingLogic/PRISMRenderingLogic.py:40`](https://github.com/ETS-vis-interactive/SlicerPRISMRendering/blob/38dec396ab67a673ffffef9b12a0553352cbbc75/PRISMRendering/PRISMRenderingLogic/PRISMRenderingLogic.py#L40): The logic constructor runs when the user first opens the module and switches off volume rendering for every volume in the scene, including renderings set up by the user or by other modules. This is a scene-wide side effect the user did not request and is not undone when the module is closed.
  ```
        renderingDisplayNodes = slicer.util.getNodesByClass("vtkMRMLVolumeRenderingDisplayNode")
        for displayNode in renderingDisplayNodes:
            displayNode.SetVisibility(False)
  ```
  Suggestion: Only hide display nodes the module itself created, or ask/limit the change to the currently selected volume.

### Scene-close handler removes the first scalar volume node and uses undefined attributes
minor; safety; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`PRISMRendering/PRISMRenderingLogic/PRISMRenderingLogic.py:66`](https://github.com/ETS-vis-interactive/SlicerPRISMRendering/blob/38dec396ab67a673ffffef9b12a0553352cbbc75/PRISMRendering/PRISMRenderingLogic/PRISMRenderingLogic.py#L66): deleteNodes() runs on every scene EndCloseEvent (observer added in __init__, line 58, never removed) and unconditionally removes the first scalar volume node in the scene, regardless of whether the module created it. It then dereferences self.shaderPropertyNode, which is never set on the logic object, and calls CustomShader.clear() on the class rather than an instance, so the handler raises AttributeError/TypeError partway through. Because a new logic instance is created each time the widget is set up, observers accumulate and the handler runs several times.
  ```
        node = slicer.util.getNodesByClass("vtkMRMLScalarVolumeNode")
        if node:
          slicer.mrmlScene.RemoveNode(node[0])
          slicer.mrmlScene.RemoveNode(self.shaderPropertyNode)
  ```
  Suggestion: Track the nodes the module creates and remove only those; guard the handler, and remove the scene observer in the widget's cleanup().

### Catalog pins a branch (`master`) instead of a reviewed commit
info; soundness; raised by haiku
- **haiku** (info, high confidence, quote no quote) no file cited: scm_revision is 'master', so the code users install can change without a catalog update. Policy treats branch references as not a finding by themselves, but the reviewed commit (38dec39...) cannot be tied to the catalog entry.
  Suggestion: Pin scm_revision to a specific commit or tag that has been reviewed.

### Every .py file in the shaders directory is executed at module open
info; safety; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`PRISMRendering/PRISMRenderingShaders/CustomShader.py:90`](https://github.com/ETS-vis-interactive/SlicerPRISMRendering/blob/38dec396ab67a673ffffef9b12a0553352cbbc75/PRISMRendering/PRISMRenderingShaders/CustomShader.py#L90): GetAllShaderClassNames() imports and executes every Python file found in the installed PRISMRenderingShaders directory via importlib.util.spec_from_file_location/exec_module. The directory is part of the installed extension, so this is not user-controlled input, but it means any file dropped there (by the user or another process) runs with Slicer privileges when the module is opened.
  ```
          for dirpath, _, filenames in os.walk(csPath):
              for filename in filenames:
                  filename, file_extension = os.path.splitext(filename)
                  if file_extension == ".py":
  ```
  Suggestion: Use an explicit list of shader modules to import rather than executing everything in the directory.

### No clinical-use disclaimer and no stated provenance/license for the sample volumes
info; utility; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`README.md:19`](https://github.com/ETS-vis-interactive/SlicerPRISMRendering/blob/38dec396ab67a673ffffef9b12a0553352cbbc75/README.md#L19): The module is research/visualization oriented and the README does not state that it is not for clinical use, nor where the sample volumes (MRI_Head.mnc, CTA_Brain.mnc downloaded from ets-vis-interactive.github.io) come from or under what terms they may be redistributed.
  ```
  The goal of the PRISM Rendering module is to provide a set of examples of advanced volume rendering techniques not implemented in the standard volume rendering module.
  ```
  Suggestion: Add a short research-use disclaimer and document the origin and license of the sample datasets.

### Sample-data downloads go to a third-party host on user request
info; safety; raised by haiku
- **haiku** (info, medium confidence, quote verified) [`PRISMRendering/PRISMRendering.py:80`](https://github.com/ETS-vis-interactive/SlicerPRISMRendering/blob/38dec396ab67a673ffffef9b12a0553352cbbc75/PRISMRendering/PRISMRendering.py#L80): registerSampleData registers MRI/CTA volumes hosted at ets-vis-interactive.github.io, with SHA256 checksums. Downloads happen only when the user clicks the Sample Data button, so there is no silent network use. Sample data licensing is not documented.
  ```
  uris="https://ets-vis-interactive.github.io/SlicerPRISMRenderingDatabase/Volumes/MRI_Head.mnc",
          fileNames='SphereCarvingSampleData.mnc',
  ```
  Suggestion: Document the license and provenance of the sample volumes, and confirm that they may be redistributed or downloaded from the hosted location.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
No malicious behavior found: no pip installs, no torch, no telemetry, no data upload; sample data is downloaded only on user click from a GitHub Pages host with SHA256 checksums, and the only subprocess use passes an argument list (no shell). Two real problems: (1) the module deletes any scene node literally named "Volume" when the user toggles volume rendering or loads sample data, which can remove a user's own volume node; (2) PRISMRendering/CMakeLists.txt does not install PRISMRenderingShaders/EchoVolumeShader.py, so the documented Echo Volume shader is missing from the packaged extension. Also deprecated `imp`/`distutils` imports, a committed build/ directory, and several ordinary bugs. BSD-3 license permits distribution.
Not checked: The exact source revision: the catalog entry pins the branch 'master'; I inspected the snapshot provided (commit 38dec396ab67a673ffffef9b12a0553352cbbc75) but could not verify it against the remote repository.; The .ui file (PRISMRendering/Resources/UI/PRISMRendering.ui) and the icon files were not read, so widget names used by the code were not cross-checked.; The large tutorial GIFs and other binary documentation images were not readable.; Whether Resources/shaderTags.json and Resources/Template are used anywhere (no code reference found, but usage outside the inspected files was not excluded).; Runtime behaviour: I could not run Slicer, so shader compilation, the Echo Volume shader, and the parameter-node round-trip were not executed.; The hosting, integrity and licensing of the sample volumes at ets-vis-interactive.github.io/SlicerPRISMRenderingDatabase were not verified beyond the SHA256 checksums in the code.; CI/build status for this revision and behaviour on specific Slicer/Python versions (relevant to the imp/distutils finding) were not available.; The remaining shader files (ChromaDepthShader.py, OpacityPeelingShader.py, PlaneIntersectingShader.py) were not read in full.
Questions for the author: Why does the module remove scene nodes by the generic name 'Volume' (PRISMRendering.py:466-467, 478, 609-610) instead of tracking the test volume it created?; Is PRISMRenderingShaders/EchoVolumeShader.py intentionally left out of MODULE_PYTHON_SCRIPTS in PRISMRendering/CMakeLists.txt, or is the Echo Volume shader missing from the packaged extension by mistake?; Which Slicer/Python versions are targeted? The top-level `import imp` and `from distutils.util import strtobool` fail on Python 3.12+.; Under what terms are the sample volumes (MRI_Head.mnc, CTA_Brain.mnc) hosted on ets-vis-interactive.github.io redistributed?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
SlicerPRISMRendering is a well-structured 3D Slicer extension implementing the PRISM customizable volume rendering framework. Code inspection reveals clean adherence to Slicer's scripted loadable module architecture, correct CMake packaging of all Python scripts and resources, appropriate use of parameter nodes and VTK observers, clear BSD 3-Clause licensing, and no security or environment concerns. 🟢 Recommend merge.
Not checked: Large binary files (GIF animations and screenshots in docs/source/images/)

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
I found no malicious, concealed, or data-exfiltrating behavior and no package installs at import. Network access is limited to user-initiated sample-data downloads with SHA256 checksums. The main concerns are maintainability and packaging: the module uses `imp` and `distutils`, which are removed in recent Python versions, a build directory is committed to the repo, the CMake homepage URL is malformed, and the license copyright holder does not match the authors. The catalog pins `master` rather than a commit. None of these is a blocking admission issue. I did not run anything, and I did not read several shader files in full.
Not checked: Did not read EchoVolumeShader.py, ChromaDepthShader.py, OpacityPeelingShader.py, PlaneIntersectingShader.py, PRISMRenderingVolume.py, TransferFunctionParam.py in full; only the file list and the grep results were used.; Did not fetch the source repository at scm_revision master, so the exact reviewed commit is unknown and the content may differ from the local snapshot.; Did not verify the SHA256 checksums against the downloaded files or check that the remote URLs are reachable.; Did not verify runtime behavior in Slicer; no code was executed.; Did not review the full PRISMRendering.py (only lines 1-203 of the visible content plus the included remainder), and the docs tutorials/Sphinx build were not checked.

