# AI review: ImpactReg

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/vboussot/SlicerImpactReg at commit `0103b37caabcb4431f7cc4570156b5b627dd4249`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2026-12-16T15:08:23Z; cost $0.05

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | minor |
| environment | concern | ok | minor |
| packaging | minor | ok | ok |
| license | ok | ok | ok |
| soundness | minor | ok | minor |
| utility | minor | ok | minor |
| **overall** | needs fixes | no concerns | minor issues |

## What each reviewer says the extension does

- **deepseek**: ImpactReg is a 3D Slicer module that performs multimodal (CT/CBCT/MR) deformable image registration by driving the external `impact-reg-konfai` command line, which runs elastix, ConvexAdam and FireANTs presets with the IMPACT deep-similarity metric, plus evaluation (image/segmentation/landmark) and ensemble-uncertainty panels. It targets researchers and clinicians doing image-guided radiotherapy/registration work in Slicer.
- **flash-lite**: ImpactReg is a 3D Slicer extension for multimodal medical image registration that drives the IMPACT similarity metric across multiple registration engines (elastix, ConvexAdam, FireANTs), supports presets, ensembling, evaluation, and uncertainty estimation, powered by KonfAI.
- **haiku**: ImpactReg is a 3D Slicer module for multimodal medical image registration using the IMPACT similarity metric, with elastix, ConvexAdam and FireANTs presets, ensembles, evaluation against images, segmentations or landmarks, and ensemble-spread uncertainty. It is aimed at researchers working on CT, CBCT and MRI registration, and it runs through the KonfAI extension and the `impact-reg-konfai` CLI.

## Found only when comments and documentation were hidden

A reviewer that saw the code without comments, docstrings or documentation raised these; the others did not. Prose that contradicts the code is a warning sign.

- **haiku-code** (major, medium confidence, quote partly verified) [`ImpactReg/ImpactReg.py:471`](https://github.com/vboussot/SlicerImpactReg/blob/0103b37caabcb4431f7cc4570156b5b627dd4249/ImpactReg/ImpactReg.py#L471): Entering the module installs `impact-reg-konfai` into Slicer's shared Python environment. Its dependencies may include large packages such as PyTorch, which should come through the PyTorch extension. I could not confirm whether KonfAI's install_package asks the user first.
  ```
  if self.konfai_core is not None:
  
  
  
              install_package("impact-reg-konfai", "IMPACT-Reg")
  ```
  Suggestion: Confirm in KonfAI that install_package requests consent before large downloads and that torch is installed via PyTorchUtils. Document the dependency footprint.

## Disagreements (start here)

### D1. Module entry installs/pins konfai and konfai-apps into Slicer's shared Python on every open
partial; category environment; raised by deepseek, haiku; outcome after cross-examination: **real, minor (3 of 3)**
- **deepseek** (major, medium confidence, quote verified) [`ImpactReg/ImpactReg.py:479`](https://github.com/vboussot/SlicerImpactReg/blob/0103b37caabcb4431f7cc4570156b5b627dd4249/ImpactReg/ImpactReg.py#L479): Every time the user opens the Impact Reg module, enter() runs a PyPI install into Slicer's shared Python environment. The code's own comment says the package 'pins and pulls the matching konfai / konfai-apps', so installing it can pin or downgrade the `konfai` package that the separate KonfAI extension depends on, breaking KonfAI and any other extension using it, for all users of that Slicer installation. The installer implementation lives in the KonfAI extension and could not be inspected, so whether it prompts the user and whether the pin can downgrade an existing konfai is unverified; README.md:141 confirms the behaviour ('impact-reg-konfai is installed into Slicer's Python with the matching konfai and konfai-apps').
  ```
              # The registration panels shell out to the ``impact-reg-konfai`` CLI; ensure that package is
              # installed (it pins and pulls the matching konfai / konfai-apps). Shared installer from the
              # KonfAI extension: it checks PyPI and offers the upgrade when a newer release exists.
              install_package("impact-reg-konfai", "IMPACT-Reg")
  ```
  Suggestion: Do not pin/downgrade `konfai`/`konfai-apps` from this module; rely on the KonfAI extension's own versioning (the API-version check at lines 451-458 already exists), and make the install an explicit, user-confirmed one-time action rather than a side effect of opening the module.
- **haiku** (minor, medium confidence, quote verified) [`ImpactReg/ImpactReg.py:482`](https://github.com/vboussot/SlicerImpactReg/blob/0103b37caabcb4431f7cc4570156b5b627dd4249/ImpactReg/ImpactReg.py#L482): Opening the module installs a PyPI package and its dependencies (konfai, konfai-apps) into the shared Slicer Python environment. This affects the whole Slicer session. The code comment says the installer 'checks PyPI and offers the upgrade', which suggests a prompt, but the shared helper was not inspected, so it is unclear whether a first install needs confirmation or whether the transitive dependencies can pull torch or pin Slicer-bundled packages.
  ```
  install_package("impact-reg-konfai", "IMPACT-Reg")
  ```
  Suggestion: Confirm the install with the user before the first install, and document the transitive dependencies. Check that impact-reg-konfai does not install torch or pin numpy/SimpleITK outside the PyTorch extension.
- haiku on re-check: **rating minor**: ImpactReg/ImpactReg.py:474-483 shows `enter()` calls `install_package("impact-reg-konfai", "IMPACT-Reg")` on every module open, before `self.konfai_core.enter()`. So the shared-environment install does run each time the module is opened, not once. The helper is imported from the KonfAI extension (ImpactReg/ImpactReg.py:30-38), and its source is not in this repo, so I could not verify whether it prompts before a first install, whether it can downgrade an existing `konfai`, or whether transitive dependencies (e.g., torch) get pulled in. The deepseek claim that it 'can pin or downgrade konfai' is therefore unverified, not shown. The install is disclosed in README.md:141 ('On the first opening, `impact-reg-konfai` is installed into Slicer's Python with the matching `konfai` and `konfai-apps`') and TUTORIAL.md:16-17, and the comment says the helper 'offers the upgrade when a newer release exists'. That supports a minor rating: a real, undisclosed-to-the-user-at-the-time behavior with an unverified pin risk, not a demonstrated defect. Note the README says 'first opening' while the code runs on every enter. That is a small documentation mismatch. Escalate to major only if the KonfAI insta
- flash-lite on re-check: **rating minor**: ImpactReg/ImpactReg.py lines 474-483 show enter() calling install_package(\"impact-reg-konfai\", \"IMPACT-Reg\") every time the module is entered. The behavior is real, but under Slicer policies and the shared KonfAI installer design (which prompts/checks PyPI), minor severity is appropriate.
- deepseek on re-check: **real: yes, major**: ImpactReg/ImpactReg.py:474-483: enter() (called each time the user opens the module) unconditionally runs install_package("impact-reg-konfai", "IMPACT-Reg") before self.konfai_core.enter(). The code's own comment states the package 'pins and pulls the matching konfai / konfai-apps' and that the shared installer 'checks PyPI and offers the upgrade when a newer release exists'. So a PyPI install into Slicer's shared Python does happen on every module open, and by the author's own description it pins konfai/konfai-apps, which the separate KonfAI extension (declared in EXTENSION_DEPENDS, CMakeLists.txt:13, and self.parent.dependencies = ["KonfAI"], ImpactReg.py:70) also uses. That is a real change to the shared environment affecting users who never open Impact Reg. Severity major rather than blocking: the installer lives in the KonfAI extension (not in this repository), so I could not verify whether it prompts the user, whether the pin can actually downgrade an existing konfai, or whether it pulls torch; README.md:141 documents the first-open install ('On the first opening, `impact-reg-konfai` is installed into Slicer's Python with the matching `konfai` and `konfai-apps`'), so it is di

### D2. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: minor (minor, minor, concern)**
Ratings: deepseek concern, flash-lite ok, haiku minor
- haiku on re-check: **rating minor**: The only environment-relevant behavior in the code I could read is the per-open `install_package` call at ImpactReg/ImpactReg.py:482 (D1). It is a shared-environment install, but it is documented in README.md:141 and TUTORIAL.md:16-17, and the actual installer and its consent logic live in the KonfAI extension, which I could not inspect. Nothing in ImpactReg/ImpactReg.py changes sys.path, silences warnings, monkey-patches Slicer/VTK, or installs packages at import or startup. Torch is handled via SlicerPyTorch per TUTORIAL.md:17. I rate it minor, not concern: 'concern' would need evidence that the installer forces a downgrade or installs torch or Qt/VTK-bundling packages without asking. The 'ok' from flash-lite is too lenient given the unverified installer and the every-open PyPI call. The 'concern' from deepseek overstates what can be verified here.
- flash-lite on re-check: **rating minor**: The environment criterion is rated minor corresponding to D1, as package installation happens on module enter via an external shared helper package.
- deepseek on re-check: **rating concern**: Rating follows D1: ImpactReg/ImpactReg.py:482 installs a PyPI package and its stated konfai/konfai-apps pins into Slicer's shared Python every time the module is opened, which can affect the KonfAI extension and other users of the same Slicer installation. I found no import-time or startup-time installation and no global side effects at import in ImpactReg/ImpactReg.py (imports at lines 27-42 are Slicer-bundled SimpleITK/sitkUtils/slicer/qt plus the declared KonfAI dependency). Because the shared installer implementation (KonfAI extension) and the impact-reg-konfai dependency metadata were not accessible to me, I cannot confirm prompting or the absence of a torch pull, so 'concern' rather than 'blocking'.


## Findings from some reviewers

### A python unittest is registered for a script that defines no test class
minor; packaging; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`ImpactReg/CMakeLists.txt:24`](https://github.com/vboussot/SlicerImpactReg/blob/0103b37caabcb4431f7cc4570156b5b627dd4249/ImpactReg/CMakeLists.txt#L24): ImpactReg.py contains no unittest.TestCase subclass (searched for 'unittest'/'Test' — no matches), and ImpactReg/Testing/Python/CMakeLists.txt is entirely commented out ('#slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)'). The registered ctest therefore has nothing to run and may report a failure or a vacuous pass, giving a false impression of test coverage.
  ```
    # Register the unittest subclass in the main script as a ctest.
    # Note that the test will also be available at runtime.
    slicer_add_python_unittest(SCRIPT ${MODULE_NAME}.py)
  ```
  Suggestion: Either add a real module test (e.g. a ScriptedLoadableModuleTest that checks the widget builds) or remove the slicer_add_python_unittest line.

### Clearing the selected sequence node can delete data the module did not create
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`ImpactReg/ImpactReg.py:233`](https://github.com/vboussot/SlicerImpactReg/blob/0103b37caabcb4431f7cc4570156b5b627dd4249/ImpactReg/ImpactReg.py#L233): If the user has selected their own sequence node in the DVF selector, a new registration run wipes all of its data nodes. The module only creates the node when the selector is empty, so it cannot tell its own node from a user's; this is data loss for a node the module did not create (minor per the calibration, but worth fixing).
  ```
              sequence_node = self.template.ui.inputVolumeSequenceSelector.currentNode()
              if sequence_node is None:
                  sequence_node = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLSequenceNode", "RegistrationDVFSequence")
                  self.template.ui.inputVolumeSequenceSelector.setCurrentNode(sequence_node)
              else:
                  sequence_node.RemoveAllDataNodes()
  ```
  Suggestion: Only clear a node the module created (tag it, or always create a fresh node and select it), and leave user-selected sequences untouched.

### KonfAI imported at module import time, i.e. at Slicer startup
minor; environment; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`ImpactReg/ImpactReg.py:30`](https://github.com/vboussot/SlicerImpactReg/blob/0103b37caabcb4431f7cc4570156b5b627dd4249/ImpactReg/ImpactReg.py#L30): Slicer imports every scripted module at startup, so this top-level import pulls in the whole KonfAI stack (and whatever it imports, e.g. torch) for every user who has both extensions installed, even if they never open Impact Reg. Slicer convention is to keep heavy imports inside setup()/functions; the module already does this for `import KonfAI as konfai_module` at line 449.
  ```
  from KonfAI import (
      KonfAIAppInferencePanel,
      KonfAIAppQAPanel,
      KonfAIAppTemplateWidget,
      KonfAICoreWidget,
  ```
  Suggestion: Move the KonfAI imports into setup() (or a helper) and store the needed classes on the widget, as done for the API-version check.

### No automated tests, sample data, or clinical-use disclaimer
minor; utility; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`ImpactReg/Testing/Python/CMakeLists.txt:2`](https://github.com/vboussot/SlicerImpactReg/blob/0103b37caabcb4431f7cc4570156b5b627dd4249/ImpactReg/Testing/Python/CMakeLists.txt#L2): The only test hook is commented out, so nothing verifies that the module loads or that the CLI round-trip works after a KonfAI API change (the module already guards against API drift at lines 451-458). README.md and TUTORIAL.md are otherwise strong, but neither states that the registration results are for research use and must be verified before clinical use, which matters for a tool that warps patient images.
  ```
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Add a minimal module test and a short 'research use only / verify results' note in the README and module help text.
- **haiku** (minor, high confidence, quote verified) [`ImpactReg/Testing/Python/CMakeLists.txt:2`](https://github.com/vboussot/SlicerImpactReg/blob/0103b37caabcb4431f7cc4570156b5b627dd4249/ImpactReg/Testing/Python/CMakeLists.txt#L2): The test registration is commented out, and ImpactReg.py contains no unittest class, so the ctest entry from ImpactReg/CMakeLists.txt only runs the generic tests. Regressions in the CLI argument construction or result loading would not be caught.
  ```
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Add a small test that builds CLI argument lists for register/eval/uncertainty without running the CLI, and a test that checks the output-file handling.

### None can be appended to the CLI argument list when an evaluation input is missing
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`ImpactReg/ImpactReg.py:304`](https://github.com/vboussot/SlicerImpactReg/blob/0103b37caabcb4431f7cc4570156b5b627dd4249/ImpactReg/ImpactReg.py#L304): _export_node returns None when the selector is empty (lines 267-268), and this fallback branch appends the None values directly into `args`. The list is then handed to KonfAI's process runner, which will fail with a TypeError/argument error instead of telling the user that a reference image is missing. The manifest branch below (lines 320-323) handles None correctly, so the fallback is inconsistent.
  ```
              fixed_file = self._export_node(self.ui.referenceVolumeSelector.currentNode(), "FixedImage")
              moving_file = self._export_node(self.ui.inputVolumeEvaluationSelector.currentNode(), "MovingImage")
              args += [fixed_flag, fixed_file, moving_flag, moving_file]
  ```
  Suggestion: Validate that both nodes are selected before building args and report a clear message (as done at lines 170-173 for registration).

### Presets download and execute binaries (elastix-IMPACT, fireants) at first use without documented integrity check
minor; safety; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`README.md:103`](https://github.com/vboussot/SlicerImpactReg/blob/0103b37caabcb4431f7cc4570156b5b627dd4249/README.md#L103): The module's presets fetch a compiled elastix-IMPACT executable and pip-install `fireants` on first run (README.md:103, TUTORIAL.md:51) and then run them on the user's images. This is documented and comes from the author's own Hugging Face/PyPI namespace, so it is not concealed, but no checksum or signature verification is mentioned, and the download/install logic lives in `impact-reg-konfai`, which I could not inspect. If `fireants` is pip-installed it may also pull torch from PyPI, which the index policy forbids.
  ```
  The elastix + IMPACT presets download the elastix-IMPACT binary built for the CUDA of the installed PyTorch.
  ```
  Suggestion: State in the README whether downloads are hash-verified, and confirm that `impact-reg-konfai` installs torch only through the Slicer PyTorch extension (PyTorchUtils) rather than as a pip dependency of `fireants`.

### Remote server token is passed as a command-line argument
minor; safety; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`ImpactReg/ImpactReg.py:203`](https://github.com/vboussot/SlicerImpactReg/blob/0103b37caabcb4431f7cc4570156b5b627dd4249/ImpactReg/ImpactReg.py#L203): When the user selects a KonfAI remote server, the fixed/moving images are processed on that server, i.e. patient data leaves the machine. This is opt-in (the user must configure and select the server) and documented in README.md:81, so it is not a hidden transmission; note only that the token is passed on the command line and is therefore visible in the local process list.
  ```
          if remote_server is not None:
              args += ["--host", remote_server.host, "--port", str(remote_server.port)]
              if remote_server.token:
                  args += ["--token", remote_server.token]
  ```
  Suggestion: Mention in the module help text that selecting a remote server uploads the images to it, and prefer passing the token via an environment variable or file rather than argv.
- **haiku** (minor, medium confidence, quote verified) [`ImpactReg/ImpactReg.py:205`](https://github.com/vboussot/SlicerImpactReg/blob/0103b37caabcb4431f7cc4570156b5b627dd4249/ImpactReg/ImpactReg.py#L205): On a shared machine, other local users can read the token from the process table while the CLI runs. This is a credential-exposure risk, not a remote-code path. The token is only sent to the server the user chose.
  ```
  if remote_server.token:
                  args += ["--token", remote_server.token]
  ```
  Suggestion: Pass the token through an environment variable or a token file with restricted permissions, instead of a command-line argument.

### Results of loadTransform / ReadImage are not checked in the completion callback
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`ImpactReg/ImpactReg.py:219`](https://github.com/vboussot/SlicerImpactReg/blob/0103b37caabcb4431f7cc4570156b5b627dd4249/ImpactReg/ImpactReg.py#L219): Only the existence of Transform.h5 is checked (line 210); if the file is corrupt or Moved.mha is missing, loadTransform returns None and SetName raises AttributeError, or sitk.ReadImage raises, inside the process-completion callback. The user then sees a traceback in the log rather than a clear error, and the partially loaded state (transform selected, no moved image) is left behind.
  ```
              transform_node = slicer.util.loadTransform(str(case_dir / "Transform.h5"))
              transform_node.SetName(f"{moving_node.GetName()}_to_{fixed_node.GetName()}")
              self.template.ui.inputTransformSelector.setCurrentNode(transform_node)
  
              # Moved image: load and overlay it on the fixed image.
              moved_node = sitkUtils.PushVolumeToSlicer(
  ```
  Suggestion: Check the return values and wrap the loading block in try/except, reporting failures through _update_logs(..., False).

### Catalog entry tracks the moving branch 'main' rather than a fixed revision
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote no quote) no file cited: The catalog entry sets scm_revision to 'main', so the code users build is whatever is on the branch at build time; this review covers commit 0103b37caabcb4431f7cc4570156b5b627dd4249 as stated in the submission. Branch references are supported by the index, but the approval only covers the source actually reviewed.
  Suggestion: Consider pinning a tag or commit in the catalog entry so the reviewed code is what gets built.

### Icon binary committed twice
info; packaging; raised by deepseek
- **deepseek** (info, medium confidence, quote no quote) [`ImpactReg.png:1`](https://github.com/vboussot/SlicerImpactReg/blob/0103b37caabcb4431f7cc4570156b5b627dd4249/ImpactReg.png#L1): ImpactReg.png (837281 bytes) at the repository root and ImpactReg/Resources/Icons/ImpactReg.png (837281 bytes) appear to be the same file; only the Resources copy is installed by CMake. Harmless, but it doubles the repository size for the icon.
  Suggestion: Keep one copy and point EXTENSION_ICONURL at it.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
The extension itself is a thin, readable wrapper: it exports the selected nodes to a temporary work folder, shells out to `impact-reg-konfai` in a separate process, and loads the results back. I found no concealed behaviour, no eval/pickle/exec, no telemetry, and no reviewer-directed text; the Apache-2.0 license and CMake/EXTENSION_DEPENDS wiring are consistent. The main concern is environment: opening the module calls `install_package("impact-reg-konfai", ...)`, which per its own comment "pins and pulls the matching konfai / konfai-apps" into Slicer's shared Python, and the presets download and run binaries (elastix-IMPACT, fireants) at first use. Several unchecked-result and test-registration issues are minor.
Not checked: The KonfAI extension source (SlicerKonfAI): install_package, KonfAICoreWidget, process.run, the panels' _write_volume/_param_override_set_args/_current_evaluation_key, and RemoteServer — none of it is in this repository, so the install/prompt behaviour and the remote-server data flow could not be ve; The `impact-reg-konfai` package on PyPI: its dependency pins (konfai, konfai-apps, torch), whether it pip-installs `fireants`/`itk-impact`, and how it downloads the elastix-IMPACT binary (checksums, source URL).; The Hugging Face preset apps (VBoussot/ImpactReg) and the TorchScript feature models (VBoussot/impact-torchscript-models): their contents, provenance and licenses.; Licenses of the bundled/downloaded third-party components (FireANTs, elastix-IMPACT, itk-impact, TotalSegmentator/anatomix weights) — README.md:103 only states FireANTs ships its own NOTICE.; The 9 MB Screenshots/SlicerImpactReg-tutorial.mp4 referenced by README.md:39 and TUTORIAL.md:3 could not be read, so its content was not reviewed.; Build/CI results and whether the catalog revision 'main' currently resolves to the reviewed commit 0103b37.
Questions for the author: Does KonfAI's install_package() ask the user before installing, and can installing `impact-reg-konfai` downgrade the `konfai`/`konfai-apps` packages that the KonfAI extension provides?; Does `impact-reg-konfai` install torch itself (e.g. as a dependency of `fireants`) instead of using the Slicer PyTorch extension's PyTorchUtils?; Are the downloaded elastix-IMPACT binary and feature models integrity-checked (hash/signature) before being executed?; Why is slicer_add_python_unittest registered for ImpactReg.py when the file defines no unittest class?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
ImpactReg is a well-structured and documented 3D Slicer extension for multimodal image registration using the IMPACT metric and KonfAI framework. All files, license terms, CMake build configuration, and Python module code adhere to Slicer conventions and safety standards. 🟢 Recommend merge
Not checked: Execution of the extension inside 3D Slicer (requires Slicer runtime and GPU/downloaded models)

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
I found no blocking safety, packaging, or license defects in the files I read. The module shells out to `impact-reg-konfai` with user-chosen inputs in a temporary work folder, and it sends data only to a remote server the user explicitly selects. The main issues are minor: the CLI is installed into Slicer's Python from `enter()` (not startup), the remote token is passed on the command line, and the repository has no effective unit tests. The Hugging Face presets, feature models and the `impact-reg-konfai` package were not inspected, so the supply chain and licensing of downloaded payloads remain unverified.
Not checked: The KonfAI extension source (`install_package`, `KonfAICoreWidget`, `KonfAIAppTemplateWidget`, `_is_reload_setup`, `KONFAI_SLICER_API_VERSION`) was not available, so the install prompt and the API-version gate could not be verified.; The `impact-reg-konfai` PyPI package and its dependency tree (torch, pins of Slicer-bundled packages) were not inspected.; The Hugging Face presets (VBoussot/ImpactReg) and the feature models (VBoussot/impact-torchscript-models) that are downloaded at runtime were not inspected; their code, licenses and checksums are unknown.; The GitHub source was not resolved at scm_revision 'main', so the exact commit reviewed is unknown.; The 9 MB tutorial video (Screenshots/SlicerImpactReg-tutorial.mp4) was not inspected; the text scan notes it, and the README links to it.; Nothing was run: no build, no module load, and no CLI execution.
Questions for the author: Does the KonfAI `install_package` helper ask for confirmation before the first installation of impact-reg-konfai, and which transitive dependencies does impact-reg-konfai install into Slicer's Python?; Can the remote-server token be passed by environment variable or file rather than on the command line?; Can a minimal non-GUI test be added to ImpactReg/Testing/Python so the ctest entry does something?; Which license applies to the Hugging Face presets and the TotalSegmentator, MIND and anatomix feature models that are downloaded on first use?

